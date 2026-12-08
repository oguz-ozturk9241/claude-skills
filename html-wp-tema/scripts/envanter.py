#!/usr/bin/env python3
"""
HTML tasarım envanteri.

Kullanım:
    py envanter.py <kaynak-html-klasoru> <cikti-klasoru>

Çıktı:
    <cikti-klasoru>/envanter.json   (dogrula.py bunu okur)
    <cikti-klasoru>/envanter.md     (insan için kontrol listesi)

Yalnızca Python standart kütüphanesi kullanılır.
"""

import hashlib
import html
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

HTML_EXT = (".html", ".htm")
CSS_EXT = (".css",)
JS_EXT = (".js", ".mjs")
IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg", ".ico", ".bmp")
FONT_EXT = (".woff", ".woff2", ".ttf", ".otf", ".eot")
MEDIA_EXT = (".mp4", ".webm", ".ogg", ".mp3", ".wav", ".m4a", ".mov")
DOC_EXT = (".pdf", ".json", ".webmanifest", ".xml", ".txt")

LANDMARKS = {"header", "nav", "main", "section", "footer", "aside", "article"}
SKIP_TEXT_TAGS = {"script", "style", "noscript", "template", "svg", "code", "pre"}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}
TEXT_ATTRS = ("alt", "title", "placeholder", "aria-label")

URL_RE = re.compile(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", re.I)
IMPORT_RE = re.compile(r"@import\s+(?:url\()?\s*['\"]?([^'\")\s;]+)", re.I)
HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
FUNC_COLOR_RE = re.compile(r"\b(?:rgba?|hsla?)\([^)]*\)", re.I)
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}{]+)", re.I)
CSS_VAR_DEF_RE = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+)")
MEDIA_RE = re.compile(r"@media\s*([^{]+)\{", re.I)
KEYFRAMES_RE = re.compile(r"@(?:-webkit-)?keyframes\s+([a-zA-Z0-9_-]+)", re.I)
FONT_FACE_RE = re.compile(r"@font-face\s*\{[^}]*\}", re.I | re.S)
JS_ASSET_RE = re.compile(
    r"['\"`]([^'\"`\s]+\.(?:png|jpe?g|gif|webp|avif|svg|mp4|webm|json|mp3|woff2?|ttf|pdf))['\"`]",
    re.I,
)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)


def norm_ws(text):
    return re.sub(r"\s+", " ", text).strip()


def is_external(url):
    u = url.strip().lower()
    return u.startswith(("http://", "https://", "//"))


def is_special(url):
    u = url.strip().lower()
    return (
        not u
        or u.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "sms:", "whatsapp:", "{{", "about:"))
    )


def classify_link(href):
    h = href.strip()
    hl = h.lower()
    if not h:
        return "bos"
    if hl.startswith("#"):
        return "capa"
    if hl.startswith("mailto:"):
        return "mailto"
    if hl.startswith("tel:"):
        return "tel"
    if "wa.me" in hl or "whatsapp" in hl:
        return "whatsapp"
    if hl.startswith("javascript:"):
        return "javascript"
    if is_external(h):
        return "dis"
    return "ic"


def asset_kind(path):
    p = path.lower().split("?")[0].split("#")[0]
    if p.endswith(CSS_EXT):
        return "css"
    if p.endswith(JS_EXT):
        return "js"
    if p.endswith(IMG_EXT):
        return "gorsel"
    if p.endswith(FONT_EXT):
        return "font"
    if p.endswith(MEDIA_EXT):
        return "medya"
    if p.endswith(DOC_EXT):
        return "dosya"
    if p.endswith(HTML_EXT):
        return "sayfa"
    return "diger"


def resolve_local(base_file, ref, root):
    """Göreli bir referansı kök klasöre göre çözer. (rel_path, var_mi) döner."""
    ref = unquote(ref.split("?")[0].split("#")[0]).strip()
    if not ref:
        return None, False
    if ref.startswith("/"):
        full = os.path.normpath(os.path.join(root, ref.lstrip("/")))
    else:
        full = os.path.normpath(os.path.join(os.path.dirname(base_file), ref))
    rel = os.path.relpath(full, root).replace("\\", "/")
    return rel, os.path.isfile(full)


def parse_srcset(value):
    out = []
    for part in value.split(","):
        part = part.strip()
        if part:
            out.append(part.split()[0])
    return out


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.lang = ""
        self.body_class = ""
        self.metas = []
        self.links = []
        self.scripts = []
        self.inline_scripts = []
        self.jsonld = []
        self.styles = []
        self.style_attrs = []
        self.images = []
        self.media = []
        self.iframes = []
        self.anchors = []
        self.forms = []
        self.classes = set()
        self.ids = set()
        self.texts = []
        self.attr_texts = []
        self.tree = []
        self.svg_count = 0
        self.icon_classes = set()

        self._stack = []
        self._skip_depth = 0
        self._in_title = False
        self._script = None
        self._style = None
        self._form = None
        self._a = None
        self._landmark_depth = 0
        self._landmark_collectors = []

    # --- yardımcılar ---
    def _attrs(self, attrs):
        return {k.lower(): (v if v is not None else "") for k, v in attrs}

    def _collect(self, token):
        for col in self._landmark_collectors:
            col["tokens"].append(token)

    # --- olaylar ---
    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        a = self._attrs(attrs)

        cls = a.get("class", "")
        for c in cls.split():
            self.classes.add(c)
            if re.match(r"^(fa[srlbdk]?|fa-|bi-|bi$|icon|ri-|la[srb]?|ti-|material-icons|ph-|lni-)", c):
                self.icon_classes.add(c)
        if a.get("id"):
            self.ids.add(a["id"])
        if "style" in a and a["style"].strip():
            self.style_attrs.append({"tag": tag, "class": cls, "style": a["style"].strip()})

        for ta in TEXT_ATTRS:
            if a.get(ta, "").strip():
                self.attr_texts.append({"attr": ta, "text": norm_ws(a[ta]), "tag": tag})
        if tag in ("input", "button") and a.get("type", "").lower() in ("submit", "button", "reset") and a.get("value", "").strip():
            self.attr_texts.append({"attr": "value", "text": norm_ws(a["value"]), "tag": tag})

        self._collect("<%s#%s.%s>" % (tag, a.get("id", ""), ".".join(sorted(cls.split()))))

        if tag in LANDMARKS:
            self.tree.append({
                "derinlik": self._landmark_depth,
                "etiket": tag,
                "id": a.get("id", ""),
                "class": cls,
            })
            self._landmark_collectors.append({"tag": tag, "id": a.get("id", ""), "class": cls, "tokens": [], "depth": self._landmark_depth})
            self._landmark_depth += 1

        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "body":
            self.body_class = cls
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "script":
            t = a.get("type", "").lower()
            if a.get("src"):
                self.scripts.append(a)
            self._script = {"type": t, "src": a.get("src", ""), "content": []}
        elif tag == "style":
            self._style = []
        elif tag == "img":
            self.images.append({
                "src": a.get("src", ""),
                "srcset": parse_srcset(a.get("srcset", "")),
                "data_src": a.get("data-src", "") or a.get("data-lazy", ""),
                "alt": a.get("alt", None) if "alt" in a else None,
                "width": a.get("width", ""),
                "height": a.get("height", ""),
                "class": cls,
            })
        elif tag == "source":
            if a.get("srcset"):
                self.images.append({"src": "", "srcset": parse_srcset(a["srcset"]), "data_src": "", "alt": "", "width": "", "height": "", "class": "source"})
            if a.get("src"):
                self.media.append({"tag": "source", "src": a["src"]})
        elif tag in ("video", "audio"):
            self.media.append({"tag": tag, "src": a.get("src", ""), "poster": a.get("poster", ""), "attrs": " ".join(k for k in a if k in ("autoplay", "loop", "muted", "playsinline", "controls"))})
        elif tag == "iframe":
            self.iframes.append({"src": a.get("src", ""), "title": a.get("title", "")})
        elif tag == "svg":
            self.svg_count += 1
        elif tag == "use":
            href = a.get("href") or a.get("xlink:href") or ""
            if href and not href.startswith("#"):
                self.images.append({"src": href, "srcset": [], "data_src": "", "alt": "", "width": "", "height": "", "class": "svg-use"})
        elif tag == "a":
            self._a = {"href": a.get("href", ""), "text": [], "target": a.get("target", ""), "class": cls}
        elif tag == "form":
            self._form = {"action": a.get("action", ""), "method": a.get("method", "get").lower(), "id": a.get("id", ""), "class": cls, "fields": []}
        elif tag in ("input", "select", "textarea", "button") and self._form is not None:
            self._form["fields"].append({
                "tag": tag,
                "type": a.get("type", "text" if tag == "input" else tag),
                "name": a.get("name", ""),
                "id": a.get("id", ""),
                "required": "required" in a,
                "placeholder": a.get("placeholder", ""),
            })

        if tag in SKIP_TEXT_TAGS:
            self._skip_depth += 1
        if tag not in VOID_TAGS:
            self._stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag.lower() not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        self._collect("</%s>" % tag)

        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._script is not None:
            content = "".join(self._script["content"]).strip()
            if self._script["type"] == "application/ld+json":
                self.jsonld.append(content)
            elif not self._script["src"] and content:
                self.inline_scripts.append(content)
            self._script = None
        elif tag == "style" and self._style is not None:
            css = "".join(self._style).strip()
            if css:
                self.styles.append(css)
            self._style = None
        elif tag == "a" and self._a is not None:
            self._a["text"] = norm_ws(" ".join(self._a["text"]))
            self.anchors.append(self._a)
            self._a = None
        elif tag == "form" and self._form is not None:
            self.forms.append(self._form)
            self._form = None

        if tag in LANDMARKS and self._landmark_collectors:
            # En içteki açık landmark'ı kapat.
            for i in range(len(self._landmark_collectors) - 1, -1, -1):
                if self._landmark_collectors[i]["tag"] == tag:
                    col = self._landmark_collectors.pop(i)
                    fp = hashlib.sha1("".join(col["tokens"]).encode("utf-8")).hexdigest()[:12]
                    for node in reversed(self.tree):
                        if node["etiket"] == tag and node["id"] == col["id"] and node["class"] == col["class"] and "parmak_izi" not in node:
                            node["parmak_izi"] = fp
                            break
                    self._landmark_depth = max(0, self._landmark_depth - 1)
                    break

        if tag in SKIP_TEXT_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        if tag in self._stack:
            while self._stack:
                if self._stack.pop() == tag:
                    break

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._script is not None:
            self._script["content"].append(data)
            return
        if self._style is not None:
            self._style.append(data)
            return
        text = norm_ws(data)
        if not text:
            return
        self._collect("T:" + text)
        if self._a is not None:
            self._a["text"].append(text)
        if self._skip_depth == 0 and not self._in_title:
            self.texts.append(text)


def analyze_css(css_text):
    css = CSS_COMMENT_RE.sub("", css_text)
    return {
        "urls": [m.group(2).strip() for m in URL_RE.finditer(css)],
        "imports": IMPORT_RE.findall(css),
        "colors": sorted(set([c.lower() for c in HEX_RE.findall(css)] + [norm_ws(c.lower()) for c in FUNC_COLOR_RE.findall(css)])),
        "fonts": sorted(set(re.sub(r"\s*!important\s*$", "", norm_ws(f)) for f in FONT_FAMILY_RE.findall(css))),
        "vars": OrderedDict((k, norm_ws(v)) for k, v in CSS_VAR_DEF_RE.findall(css)),
        "media": sorted(set(norm_ws(m) for m in MEDIA_RE.findall(css))),
        "keyframes": sorted(set(KEYFRAMES_RE.findall(css))),
        "font_faces": len(FONT_FACE_RE.findall(css)),
        "has_hover": ":hover" in css,
        "has_focus": ":focus" in css,
        "has_print": "@media print" in css.lower(),
        "has_reduced_motion": "prefers-reduced-motion" in css,
    }


def read_text(path):
    for enc in ("utf-8", "utf-8-sig", "cp1254", "latin-1"):
        try:
            with open(path, "r", encoding=enc) as fh:
                return fh.read()
        except UnicodeDecodeError:
            continue
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)

    root = os.path.abspath(sys.argv[1])
    out_dir = os.path.abspath(sys.argv[2])
    if not os.path.isdir(root):
        print("Kaynak klasör bulunamadı:", root)
        sys.exit(2)
    os.makedirs(out_dir, exist_ok=True)

    all_files = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("node_modules", "__MACOSX")]
        for f in fn:
            all_files.append(os.path.join(dp, f))
    rel = lambda p: os.path.relpath(p, root).replace("\\", "/")  # noqa: E731

    html_files = sorted(p for p in all_files if p.lower().endswith(HTML_EXT))
    css_files = sorted(p for p in all_files if p.lower().endswith(CSS_EXT))
    js_files = sorted(p for p in all_files if p.lower().endswith(JS_EXT))

    inv = {
        "kaynak": root,
        "sayfalar": [],
        "varliklar": {},       # rel_path -> {tur, var, kullanildigi_yerler[]}
        "dis_bagimliliklar": [],
        "css": {},
        "js": {},
        "metinler": [],        # {metin, sayfalar[]}
        "oznitelik_metinleri": [],
        "classlar": [],
        "idler": [],
        "ikon_classlari": [],
        "ortak_parcalar": [],
        "kirik_referanslar": [],
        "renkler": [],
        "fontlar": [],
        "css_degiskenleri": {},
        "media_sorgulari": [],
        "keyframes": [],
        "tum_dosyalar": sorted(rel(p) for p in all_files),
    }

    def add_asset(ref, where, base_file, alt_base=None):
        if not ref or is_special(ref):
            return
        if is_external(ref):
            if ref not in [d["url"] for d in inv["dis_bagimliliklar"]]:
                inv["dis_bagimliliklar"].append({"url": ref, "tur": asset_kind(ref), "yer": where})
            return
        rp, exists = resolve_local(base_file, ref, root)
        if not exists and alt_base:
            rp2, exists2 = resolve_local(alt_base, ref, root)
            if exists2:
                rp, exists = rp2, exists2
        if rp is None:
            return
        entry = inv["varliklar"].setdefault(rp, {"tur": asset_kind(rp), "var": exists, "kullanildigi_yerler": []})
        if where not in entry["kullanildigi_yerler"]:
            entry["kullanildigi_yerler"].append(where)
        if not exists:
            if not any(k["yol"] == rp for k in inv["kirik_referanslar"]):
                inv["kirik_referanslar"].append({"yol": rp, "yer": where})

    text_pages = OrderedDict()
    attr_text_pages = OrderedDict()
    all_classes, all_ids, icon_classes = set(), set(), set()
    landmark_fp = defaultdict(list)

    for hf in html_files:
        page_rel = rel(hf)
        p = PageParser()
        p.feed(read_text(hf))
        p.close()

        for l in p.links:
            href = l.get("href", "")
            add_asset(href, page_rel + " <link rel=%s>" % l.get("rel", ""), hf)
        for s in p.scripts:
            add_asset(s.get("src", ""), page_rel + " <script>", hf)
        for img in p.images:
            for ref in [img["src"], img["data_src"]] + img["srcset"]:
                add_asset(ref, page_rel + " <img>", hf)
        for md in p.media:
            add_asset(md.get("src", ""), page_rel + " <%s>" % md["tag"], hf)
            add_asset(md.get("poster", ""), page_rel + " <%s poster>" % md["tag"], hf)
        for sa in p.style_attrs:
            for u in URL_RE.finditer(sa["style"]):
                add_asset(u.group(2), page_rel + " style=\"\"", hf)
        for css in p.styles:
            for u in analyze_css(css)["urls"]:
                add_asset(u, page_rel + " <style>", hf)
        inline_js_classes = set()
        for s in p.inline_scripts:
            inline_js_classes |= set(re.findall(r"classList\.(?:add|toggle|remove)\(\s*['\"]([^'\"]+)['\"]", s))
            inline_js_classes |= set(re.findall(r"(?:addClass|toggleClass|removeClass)\(\s*['\"]([^'\"]+)['\"]", s))
            for r in set(JS_ASSET_RE.findall(s)):
                add_asset(r, page_rel + " inline <script>", hf)
        if inline_js_classes:
            inv.setdefault("inline_js_classlari", {})[page_rel] = sorted(inline_js_classes)
        for a in p.anchors:
            if classify_link(a["href"]) == "ic":
                add_asset(a["href"], page_rel + " <a>", hf)
        for fr in p.iframes:
            if fr["src"] and is_external(fr["src"]):
                if fr["src"] not in [d["url"] for d in inv["dis_bagimliliklar"]]:
                    inv["dis_bagimliliklar"].append({"url": fr["src"], "tur": "iframe", "yer": page_rel})

        for t in p.texts:
            text_pages.setdefault(t, [])
            if page_rel not in text_pages[t]:
                text_pages[t].append(page_rel)
        for at in p.attr_texts:
            key = (at["attr"], at["text"])
            attr_text_pages.setdefault(key, [])
            if page_rel not in attr_text_pages[key]:
                attr_text_pages[key].append(page_rel)

        all_classes |= p.classes
        all_ids |= p.ids
        icon_classes |= p.icon_classes

        for node in p.tree:
            if node["etiket"] in ("header", "footer", "nav", "aside") and node.get("parmak_izi"):
                landmark_fp[(node["etiket"], node["id"], node["class"], node["parmak_izi"])].append(page_rel)

        metas = []
        for m in p.metas:
            if m.get("name") or m.get("property") or m.get("http-equiv"):
                metas.append({k: m[k] for k in ("name", "property", "http-equiv", "content") if k in m})
        icons = [l for l in p.links if any(x in l.get("rel", "").lower() for x in ("icon", "manifest", "apple-touch"))]

        inv["sayfalar"].append({
            "dosya": page_rel,
            "baslik": norm_ws(p.title),
            "lang": p.lang,
            "body_class": p.body_class,
            "meta": metas,
            "favicon_manifest": [{"rel": l.get("rel", ""), "href": l.get("href", ""), "sizes": l.get("sizes", "")} for l in icons],
            "stiller": [l.get("href", "") for l in p.links if "stylesheet" in l.get("rel", "").lower()],
            "preload_preconnect": [{"rel": l.get("rel", ""), "href": l.get("href", "")} for l in p.links if any(x in l.get("rel", "").lower() for x in ("preload", "preconnect", "dns-prefetch", "prefetch"))],
            "scriptler": [s.get("src", "") for s in p.scripts],
            "inline_script_sayisi": len(p.inline_scripts),
            "inline_scriptler": [s[:400] for s in p.inline_scripts],
            "inline_style_sayisi": len(p.styles),
            "style_oznitelikleri": p.style_attrs,
            "jsonld": p.jsonld,
            "bolumler": p.tree,
            "gorseller": p.images,
            "medya": p.media,
            "iframeler": p.iframes,
            "svg_sayisi": p.svg_count,
            "linkler": [{"href": a["href"], "metin": a["text"], "tur": classify_link(a["href"]), "target": a["target"]} for a in p.anchors],
            "formlar": p.forms,
            "eksik_alt": [i["src"] for i in p.images if i["alt"] is None and i["class"] not in ("source", "svg-use")],
        })

    # CSS dosyaları
    colors, fonts, media_q, keyframes = set(), set(), set(), set()
    css_vars = OrderedDict()
    for cf in css_files:
        txt = read_text(cf)
        info = analyze_css(txt)
        crel = rel(cf)
        inv["css"][crel] = {
            "url_sayisi": len(info["urls"]),
            "font_face": info["font_faces"],
            "keyframes": info["keyframes"],
            "media": info["media"],
            "hover": info["has_hover"],
            "focus": info["has_focus"],
            "print": info["has_print"],
            "reduced_motion": info["has_reduced_motion"],
            "degisken_sayisi": len(info["vars"]),
        }
        for u in info["urls"]:
            add_asset(u, crel + " url()", cf)
        for imp in info["imports"]:
            add_asset(imp, crel + " @import", cf)
        colors |= set(info["colors"])
        fonts |= set(info["fonts"])
        media_q |= set(info["media"])
        keyframes |= set(info["keyframes"])
        css_vars.update(info["vars"])
        entry = inv["varliklar"].setdefault(crel, {"tur": "css", "var": True, "kullanildigi_yerler": []})
        entry["var"] = True
    # JS dosyaları
    for jf in js_files:
        txt = read_text(jf)
        jrel = rel(jf)
        refs = sorted(set(JS_ASSET_RE.findall(txt)))
        libs = []
        for lib, pat in (
            ("jQuery", r"jQuery|\$\("),
            ("Swiper", r"new\s+Swiper"),
            ("Slick", r"\.slick\("),
            ("Owl Carousel", r"owlCarousel"),
            ("AOS", r"AOS\.init"),
            ("GSAP", r"gsap\."),
            ("Bootstrap", r"bootstrap\."),
            ("Isotope", r"isotope"),
            ("Lightbox/Fancybox", r"fancybox|lightbox|glightbox"),
            ("Counter", r"counterUp|countUp"),
            ("WOW", r"new\s+WOW"),
        ):
            if re.search(pat, txt):
                libs.append(lib)
        classes_in_js = sorted(set(re.findall(r"classList\.(?:add|toggle|remove)\(\s*['\"]([^'\"]+)['\"]", txt))
                               | set(re.findall(r"(?:addClass|toggleClass|removeClass)\(\s*['\"]([^'\"]+)['\"]", txt)))
        inv["js"][jrel] = {"varlik_referanslari": refs, "kutuphaneler": libs, "js_ile_eklenen_classlar": classes_in_js}
        # JS içindeki yollar genellikle sayfaya (köke) göredir; bulunamazsa JS dosyasına göre denenir.
        for r in refs:
            add_asset(r, jrel + " (JS)", os.path.join(root, "_sayfa.html"), alt_base=jf)
        entry = inv["varliklar"].setdefault(jrel, {"tur": "js", "var": True, "kullanildigi_yerler": []})
        entry["var"] = True

    # Kullanılmayan ama klasörde olan varlıklar (yine de envantere girer)
    for p_abs in all_files:
        r = rel(p_abs)
        k = asset_kind(r)
        if k in ("gorsel", "font", "medya", "dosya", "css", "js") and r not in inv["varliklar"]:
            inv["varliklar"][r] = {"tur": k, "var": True, "kullanildigi_yerler": [], "not": "klasörde var, referans bulunamadı"}

    inv["metinler"] = [{"metin": t, "sayfalar": pg} for t, pg in text_pages.items()]
    inv["oznitelik_metinleri"] = [{"oznitelik": k[0], "metin": k[1], "sayfalar": pg} for k, pg in attr_text_pages.items()]
    inv["classlar"] = sorted(all_classes)
    inv["idler"] = sorted(all_ids)
    inv["ikon_classlari"] = sorted(icon_classes)
    inv["renkler"] = sorted(colors)
    inv["fontlar"] = sorted(fonts)
    inv["css_degiskenleri"] = css_vars
    inv["media_sorgulari"] = sorted(media_q)
    inv["keyframes"] = sorted(keyframes)
    for (tag, id_, cls, fp), pages in landmark_fp.items():
        if len(pages) > 1:
            inv["ortak_parcalar"].append({"etiket": tag, "id": id_, "class": cls, "parmak_izi": fp, "sayfalar": pages})
    # Farklı içerikli ama aynı etiketli header/footer (varyasyon)
    by_tag = defaultdict(set)
    for (tag, id_, cls, fp), pages in landmark_fp.items():
        if tag in ("header", "footer"):
            by_tag[tag].add(fp)
    inv["varyasyonlar"] = {t: len(v) for t, v in by_tag.items()}

    with open(os.path.join(out_dir, "envanter.json"), "w", encoding="utf-8") as fh:
        json.dump(inv, fh, ensure_ascii=False, indent=2)

    write_md(inv, os.path.join(out_dir, "envanter.md"))

    print("Envanter tamam.")
    print("  Sayfa: %d | Varlık: %d | Kırık: %d | Dış bağımlılık: %d" % (
        len(inv["sayfalar"]), len(inv["varliklar"]), len(inv["kirik_referanslar"]), len(inv["dis_bagimliliklar"])))
    print("  Metin: %d | Öznitelik metni: %d | Class: %d | ID: %d | Form: %d" % (
        len(inv["metinler"]), len(inv["oznitelik_metinleri"]), len(inv["classlar"]), len(inv["idler"]),
        sum(len(p["formlar"]) for p in inv["sayfalar"])))
    print("  Çıktı:", os.path.join(out_dir, "envanter.md"))


def write_md(inv, path):
    L = []
    w = L.append
    w("# Envanter")
    w("")
    w("Kaynak: `%s`" % inv["kaynak"])
    w("")
    w("Her satır sonunda ✅ (karşılandı) veya ⚠️ (bilinçli karar + gerekçe) ile işaretlenir. İşaretsiz satır kalmamalı.")
    w("")
    w("## Özet")
    w("")
    w("| | Sayı |")
    w("|---|---|")
    w("| Sayfa | %d |" % len(inv["sayfalar"]))
    w("| Varlık (görsel, font, css, js, medya) | %d |" % len(inv["varliklar"]))
    w("| Kırık referans | %d |" % len(inv["kirik_referanslar"]))
    w("| Dış bağımlılık (CDN, iframe) | %d |" % len(inv["dis_bagimliliklar"]))
    w("| Görünür metin | %d |" % len(inv["metinler"]))
    w("| Öznitelik metni (alt, title, placeholder…) | %d |" % len(inv["oznitelik_metinleri"]))
    w("| Class / ID | %d / %d |" % (len(inv["classlar"]), len(inv["idler"])))
    w("| Form | %d |" % sum(len(p["formlar"]) for p in inv["sayfalar"]))
    w("| Ortak parça (birden fazla sayfada aynı) | %d |" % len(inv["ortak_parcalar"]))
    w("")

    w("## Sayfalar")
    for p in inv["sayfalar"]:
        w("")
        w("### `%s`" % p["dosya"])
        w("")
        w("- [ ] Şablon karşılığı belirlendi ve üretildi")
        w("- [ ] Başlık: %s" % (p["baslik"] or "_(yok)_"))
        w("- [ ] lang: `%s` · body class: `%s`" % (p["lang"] or "-", p["body_class"] or "-"))
        for m in p["meta"]:
            key = m.get("name") or m.get("property") or m.get("http-equiv")
            w("- [ ] meta `%s`: %s" % (key, (m.get("content", "") or "")[:160]))
        for f in p["favicon_manifest"]:
            w("- [ ] %s: `%s` %s" % (f["rel"], f["href"], f["sizes"]))
        for s in p["stiller"]:
            w("- [ ] CSS: `%s`" % s)
        for s in p["preload_preconnect"]:
            w("- [ ] %s: `%s`" % (s["rel"], s["href"]))
        for s in p["scriptler"]:
            w("- [ ] JS: `%s`" % s)
        if p["inline_script_sayisi"]:
            w("- [ ] Inline script: %d adet (dosyaya taşınacak)" % p["inline_script_sayisi"])
            for i, s in enumerate(p["inline_scriptler"], 1):
                w("  - %d. `%s…`" % (i, norm_ws(s)[:120].replace("`", "'")))
        if p["inline_style_sayisi"]:
            w("- [ ] Inline <style>: %d adet (CSS dosyasına taşınacak)" % p["inline_style_sayisi"])
        if p["style_oznitelikleri"]:
            w("- [ ] style=\"\" öznitelikleri: %d adet" % len(p["style_oznitelikleri"]))
        for j in p["jsonld"]:
            w("- [ ] JSON-LD: `%s…`" % norm_ws(j)[:140].replace("`", "'"))
        if p["svg_sayisi"]:
            w("- [ ] Satır içi SVG: %d adet" % p["svg_sayisi"])
        if p["eksik_alt"]:
            w("- [ ] ⚠️ alt özniteliği olmayan görseller: %s" % ", ".join("`%s`" % x for x in p["eksik_alt"][:20]))
        w("")
        w("**Bölümler**")
        w("")
        for n in p["bolumler"]:
            ident = ("#" + n["id"]) if n["id"] else ""
            cl = ("." + ".".join(n["class"].split())) if n["class"] else ""
            w("%s- [ ] `<%s%s%s>`" % ("  " * n["derinlik"], n["etiket"], ident, cl))
        if p["formlar"]:
            w("")
            w("**Formlar**")
            w("")
            for f in p["formlar"]:
                w("- [ ] form `%s` action=`%s` method=`%s`" % ((f["id"] or f["class"] or "-"), f["action"], f["method"]))
                for fld in f["fields"]:
                    w("  - [ ] %s[type=%s] name=`%s`%s" % (fld["tag"], fld["type"], fld["name"], " (zorunlu)" if fld["required"] else ""))
        links = p["linkler"]
        if links:
            w("")
            w("**Linkler** (%d)" % len(links))
            w("")
            seen = set()
            for a in links:
                key = (a["href"], a["metin"])
                if key in seen:
                    continue
                seen.add(key)
                w("- [ ] [%s] `%s` → %s" % (a["tur"], a["href"], a["metin"][:60] or "_(metinsiz)_"))
        if p["iframeler"]:
            w("")
            w("**Gömmeler**")
            w("")
            for fr in p["iframeler"]:
                w("- [ ] iframe `%s`" % fr["src"])

    w("")
    w("## Ortak parçalar (header.php / footer.php / template-parts adayları)")
    w("")
    if inv["ortak_parcalar"]:
        for o in inv["ortak_parcalar"]:
            w("- [ ] `<%s%s%s>` → %d sayfada aynı" % (o["etiket"], ("#" + o["id"]) if o["id"] else "", ("." + ".".join(o["class"].split())) if o["class"] else "", len(o["sayfalar"])))
    else:
        w("_(tek sayfa veya ortak parça yok)_")
    for t, n in inv.get("varyasyonlar", {}).items():
        if n > 1:
            w("- [ ] ⚠️ `%s` için %d farklı varyasyon var → `%s-<ad>.php` gerekebilir" % (t, n, t))

    w("")
    w("## Varlıklar")
    w("")
    by_kind = defaultdict(list)
    for k, v in inv["varliklar"].items():
        by_kind[v["tur"]].append((k, v))
    for kind in ("css", "js", "gorsel", "font", "medya", "dosya", "sayfa", "diger"):
        items = by_kind.get(kind)
        if not items:
            continue
        w("### %s (%d)" % (kind, len(items)))
        w("")
        for k, v in sorted(items):
            flag = "" if v["var"] else " ❌ DOSYA YOK"
            note = (" _(%s)_" % v["not"]) if v.get("not") else ""
            w("- [ ] `%s`%s%s" % (k, flag, note))
        w("")

    w("## Dış bağımlılıklar (yerele indirilecek veya gerekçeyle CDN)")
    w("")
    for d in inv["dis_bagimliliklar"] or []:
        w("- [ ] [%s] `%s`" % (d["tur"], d["url"]))
    if not inv["dis_bagimliliklar"]:
        w("_(yok)_")

    w("")
    w("## Kırık referanslar")
    w("")
    for k in inv["kirik_referanslar"] or []:
        w("- [ ] ❌ `%s` (%s)" % (k["yol"], k["yer"]))
    if not inv["kirik_referanslar"]:
        w("_(yok)_")

    w("")
    w("## CSS")
    w("")
    for c, info in inv["css"].items():
        w("- [ ] `%s`: url() %d, @font-face %d, @keyframes %s, hover %s, focus %s, print %s, reduced-motion %s" % (
            c, info["url_sayisi"], info["font_face"], ", ".join(info["keyframes"]) or "-",
            "✓" if info["hover"] else "-", "✓" if info["focus"] else "-",
            "✓" if info["print"] else "-", "✓" if info["reduced_motion"] else "-"))
    w("")
    w("**Media sorguları (kırılımlar)**")
    w("")
    for m in inv["media_sorgulari"]:
        w("- [ ] `@media %s`" % m)
    w("")
    w("**Renkler** (Tema Paneli > Renkler ve Tipografi + TinyMCE paleti için)")
    w("")
    w(" ".join("`%s`" % c for c in inv["renkler"][:80]) or "_(yok)_")
    w("")
    w("**Font aileleri**")
    w("")
    for f in inv["fontlar"]:
        w("- [ ] %s" % f)
    if inv["css_degiskenleri"]:
        w("")
        w("**CSS değişkenleri**")
        w("")
        for k, v in inv["css_degiskenleri"].items():
            w("- [ ] `%s: %s`" % (k, v))

    w("")
    w("## JS")
    w("")
    for pg, cls in inv.get("inline_js_classlari", {}).items():
        w("- [ ] `%s` inline script ile eklenen class'lar: %s" % (pg, ", ".join("`%s`" % c for c in cls)))
    for j, info in inv["js"].items():
        w("- [ ] `%s` · kütüphaneler: %s" % (j, ", ".join(info["kutuphaneler"]) or "-"))
        if info["js_ile_eklenen_classlar"]:
            w("  - JS ile eklenen class'lar: %s" % ", ".join("`%s`" % c for c in info["js_ile_eklenen_classlar"]))
        if info["varlik_referanslari"]:
            w("  - JS içindeki dosya yolları: %s" % ", ".join("`%s`" % r for r in info["varlik_referanslari"]))

    if inv["ikon_classlari"]:
        w("")
        w("## İkon class'ları (Tema Paneli ikon seçimi için)")
        w("")
        w(" ".join("`%s`" % c for c in inv["ikon_classlari"]))

    w("")
    w("## Görünür metinler (%d)" % len(inv["metinler"]))
    w("")
    w("Her metin temada ya panel varsayılanı, ya çevrilebilir sabit, ya da sayfa içeriği olarak bulunmalı.")
    w("")
    for t in inv["metinler"]:
        w("- [ ] %s _(%s)_" % (t["metin"][:200].replace("|", "\\|"), ", ".join(t["sayfalar"])))

    w("")
    w("## Öznitelik metinleri (%d)" % len(inv["oznitelik_metinleri"]))
    w("")
    for t in inv["oznitelik_metinleri"]:
        w("- [ ] %s: %s" % (t["oznitelik"], t["metin"][:200]))

    w("")
    w("## Elle eklenenler")
    w("")
    w("Script'in göremediği şeyleri buraya ekle: JS'nin çalışma anında eklediği DOM/içerik, slider/sekme/akordeon/modal/mobil menü davranışları, çerez bandı, animasyon tetikleyicileri, harita/video gömmeleri, yazdırma stilleri.")
    w("")
    w("- [ ] ")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
