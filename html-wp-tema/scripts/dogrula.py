#!/usr/bin/env python3
"""
Üretilen WordPress temasını envantere ve skill kurallarına göre doğrular.

Kullanım:
    py dogrula.py <envanter.json> <tema-klasoru> <rapor.md> [--anasayfa=index.html]

--anasayfa: envanterde ana sayfaya karşılık gelen HTML dosyası (varsayılan: index.html).

Çıkış kodu: HATA varsa 1, yoksa 0.
Yalnızca Python standart kütüphanesi kullanılır.
"""

import html
import json
import os
import re
import struct
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILESEN_MD = os.path.join(SKILL_DIR, "references", "wp-bilesenleri.md")

REQUIRED_FILES = [
    "style.css", "functions.php", "index.php", "header.php", "footer.php",
    "front-page.php", "home.php", "page.php", "single.php", "archive.php",
    "search.php", "404.php", "comments.php", "searchform.php", "sidebar.php",
    "screenshot.png", "editor-style.css", "readme.txt", "KURULUM.md",
    "inc/setup.php", "inc/enqueue.php", "inc/classic-editor.php", "inc/options.php",
    "inc/nav-walker.php", "inc/template-tags.php", "inc/forms.php", "inc/dynamic-css.php",
    "inc/admin/panel.php", "inc/admin/fields.php", "inc/admin/sanitize.php",
    "inc/admin/config.php", "inc/admin/import-export.php", "inc/admin/system-info.php",
    "assets/admin/panel.css", "assets/admin/panel.js", "assets/css/wp-bilesenleri.css",
    # SEO, llms.txt, robots/.htaccess (seo-llms-dosyalar.md)
    "inc/seo.php", "inc/llms.php", "inc/admin/seo-box.php", "inc/admin/araclar.php", "assets/admin/seo-box.js",
    # Hazır formlar ve SMTP (formlar-smtp.md)
    "inc/form-definitions.php", "inc/smtp.php", "assets/js/forms.js",
]
FRONT_I18N_RE = re.compile(r"\b(esc_html_e|_e|esc_html__|__|esc_html_x|_x)\s*\(\s*(['\"])((?:\\.|(?!\2).)*)\2", re.S)
PHP_BLOCK_RE = re.compile(r"<\?(?:php|=).*?(?:\?>|\Z)", re.S)
STYLE_HEADERS = ["Theme Name", "Version", "Text Domain", "Requires PHP", "License", "Description", "Author"]
TEXT_EXT = (".php", ".css", ".js", ".md", ".txt", ".json", ".html", ".svg", ".pot")
MARKUP_EXT = (".php", ".js", ".md", ".html")
I18N_RE = re.compile(
    r"\b(?:__|_e|_x|_ex|_n|_nx|esc_html__|esc_html_e|esc_html_x|esc_attr__|esc_attr_e|esc_attr_x)\s*\((?P<args>(?:[^()]|\([^()]*\))*)\)",
    re.S,
)
PLACEHOLDERS = ["ORİJİNAL", "ORIJINAL", "BURAYA-", "tasarımın … stili", "tasarımın ... stili", "TODO:", "lorem ipsum", "Lorem ipsum"]


def load_exceptions(path):
    """
    istisnalar.txt biçimi (envanter.json ile aynı klasörde):
        metin: © 2026 Pati Dünyası | yıl dinamik: © {yil} Pati Dünyası
        class: is-ready | inline script ile eklenir, main.js'e taşındı
        id: hero | ...
        varlik: images/eski.png | tasarımda kullanılmıyor
        secici: .widget_rss | RSS widget'ı bu sitede kullanılmayacak
    Gerekçesi olmayan satır kabul edilmez.
    """
    exc = {"metin": {}, "class": {}, "id": {}, "varlik": {}, "secici": {}, "oznitelik": {}}
    bad = []
    if not os.path.isfile(path):
        return exc, bad
    for n, line in enumerate(read_text(path).splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(metin|class|id|varlik|secici|oznitelik)\s*:\s*(.+?)\s*\|\s*(.+)$", line)
        if not m:
            bad.append("satır %d: %s" % (n, line))
            continue
        exc[m.group(1)][norm_ws(m.group(2))] = m.group(3).strip()
    return exc, bad


class Rapor:
    def __init__(self):
        self.hatalar = []
        self.uyarilar = []
        self.bilgiler = []
        self.gecenler = []
        self.istisnalar = []

    def hata(self, baslik, ayrinti=None):
        self.hatalar.append((baslik, ayrinti or []))

    def uyari(self, baslik, ayrinti=None):
        self.uyarilar.append((baslik, ayrinti or []))

    def bilgi(self, metin):
        self.bilgiler.append(metin)

    def gecti(self, metin):
        self.gecenler.append(metin)


def read_text(path):
    for enc in ("utf-8", "utf-8-sig", "cp1254", "latin-1"):
        try:
            with open(path, "r", encoding=enc) as fh:
                return fh.read()
        except UnicodeDecodeError:
            continue
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def norm_ws(t):
    return re.sub(r"\s+", " ", t).strip()


def norm_theme_text(t):
    """PHP/JS kaçışlarını çöz, HTML entity'leri aç, boşlukları sadeleştir."""
    t = t.replace("\\'", "'").replace('\\"', '"').replace("\\n", " ")
    t = html.unescape(t)
    return norm_ws(t)


def png_size(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", head[16:24])
        return w, h
    except OSError:
        return None


def strip_php_comments(code):
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    code = re.sub(r"(?m)^\s*//.*$", "", code)
    code = re.sub(r"(?m)^\s*#.*$", "", code)
    return code


SAFE_FUNCS = (
    r"esc_html__|esc_html_x|esc_html|esc_attr__|esc_attr_x|esc_attr|esc_url_raw|esc_url|esc_textarea|esc_js|"
    r"wp_kses_post|wp_kses|absint|intval|floatval|number_format_i18n|wp_json_encode|sanitize_[a-z_]+|"
    r"wp_strip_all_tags|tag_escape|checked|selected|disabled|get_search_query|antispambot"
)


def _remove_safe_calls(expr):
    """esc_*( ... ) gibi güvenli sarmalayıcıları (dengeli parantezle) 'S' ile değiştirir."""
    out = expr
    pat = re.compile(r"\b(?:%s)\s*\(" % SAFE_FUNCS)
    while True:
        m = pat.search(out)
        if not m:
            return out
        i = m.end()
        depth = 1
        while i < len(out) and depth:
            if out[i] == "(":
                depth += 1
            elif out[i] == ")":
                depth -= 1
            i += 1
        out = out[: m.start()] + "S" + out[i:]


def is_unsafe_echo(expr):
    e = _remove_safe_calls(expr)
    e = re.sub(r"'(?:[^'\\]|\\.)*'", "S", e)
    e = re.sub(r'"(?:[^"\\]|\\.)*"', "S", e)
    e = re.sub(r"\((?:string|int|float)\)\s*", "", e)
    e = re.sub(r"\b(?:PHP_EOL)\b", "S", e)
    prev = None
    while prev != e:
        prev = e
        e = re.sub(r"S\s*\.\s*S", "S", e)
        e = re.sub(r"\(\s*S\s*\)", "S", e)
    e = e.strip()
    if e == "S":
        return False
    # Koşul ? güvenli : güvenli  (koşuldaki değişken çıktıya gitmez)
    if re.match(r"^[^?]+\?\s*S\s*:\s*S$", e):
        return False
    return bool(re.search(r"\$|_opt\(|get_option|get_post_meta|get_the_|\bget_[a-z_]+\(", e))


def load_required_selectors():
    if not os.path.isfile(BILESEN_MD):
        return []
    txt = read_text(BILESEN_MD)
    m = re.search(r"<!-- ZORUNLU-SECICILER-BASLA -->(.*?)<!-- ZORUNLU-SECICILER-BITIR -->", txt, re.S)
    if not m:
        return []
    block = m.group(1).replace("```", "")
    return [line.strip() for line in block.splitlines() if line.strip()]


def css_has_selector(css_all, sel):
    sel_n = norm_ws(sel)
    # Seçici, bir kuralın seçici listesinde geçmeli (ör. ".widget li" veya ".gallery," veya ".page-numbers.current {")
    pattern = r"(?<![\w-])" + re.escape(sel_n).replace(r"\ ", r"\s+") + r"(?![\w-])"
    return re.search(pattern, css_all) is not None


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)

    inv_path, theme_dir, out_path = [os.path.abspath(a) for a in sys.argv[1:4]]
    front_html = "index.html"
    for extra in sys.argv[4:]:
        if extra.startswith("--anasayfa="):
            front_html = extra.split("=", 1)[1].strip()
    with open(inv_path, "r", encoding="utf-8") as fh:
        inv = json.load(fh)
    if not os.path.isdir(theme_dir):
        print("Tema klasörü yok:", theme_dir)
        sys.exit(2)

    R = Rapor()
    EXC, exc_bad = load_exceptions(os.path.join(os.path.dirname(inv_path), "istisnalar.txt"))
    if exc_bad:
        R.hata("istisnalar.txt içinde geçersiz satırlar (biçim: `tur: deger | gerekce`)", exc_bad)

    def excepted(kind, value):
        reason = EXC.get(kind, {}).get(norm_ws(value))
        if reason:
            R.istisnalar.append("%s `%s` → %s" % (kind, value, reason))
            return True
        return False

    # ---- Tema dosyalarını oku ----
    files = {}
    all_paths = []
    for dp, dn, fn in os.walk(theme_dir):
        dn[:] = [d for d in dn if not d.startswith(".") and d != "node_modules"]
        for f in fn:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, theme_dir).replace("\\", "/")
            all_paths.append(rel)
            if f.lower().endswith(TEXT_EXT):
                files[rel] = read_text(full)
    basenames = {}
    for p in all_paths:
        basenames.setdefault(os.path.basename(p).lower(), []).append(p)

    php = {k: v for k, v in files.items() if k.endswith(".php")}
    css = {k: v for k, v in files.items() if k.endswith(".css")}
    js = {k: v for k, v in files.items() if k.endswith(".js") and "/vendor/" not in "/" + k}
    markup_text = "\n".join(v for k, v in files.items() if k.endswith(MARKUP_EXT) and "/vendor/" not in "/" + k)
    markup_norm = norm_theme_text(markup_text)
    php_all = "\n".join(php.values())
    css_all = norm_ws(re.sub(r"/\*.*?\*/", "", "\n".join(v for k, v in css.items() if "/vendor/" not in "/" + k), flags=re.S))

    # ---- 1. Zorunlu dosyalar ----
    missing = [f for f in REQUIRED_FILES if f not in all_paths]
    if missing:
        R.hata("Eksik zorunlu dosyalar", missing)
    else:
        R.gecti("Zorunlu dosyaların hepsi mevcut (%d)" % len(REQUIRED_FILES))
    if os.path.isfile(os.path.join(theme_dir, "theme.json")):
        R.hata("theme.json var: blok teması özelliği. Klasik temada olmamalı.")
    if any(p.startswith(("templates/", "parts/")) and p.endswith(".html") for p in all_paths):
        R.hata("Blok şablonu klasörü (templates/*.html veya parts/*.html) var. Klasik temada olmamalı.")

    # ---- 2. style.css başlığı ----
    style = files.get("style.css", "")
    header_vals = {}
    for h in STYLE_HEADERS:
        m = re.search(r"^\s*\*?\s*" + re.escape(h) + r"\s*:\s*(.+)$", style, re.M)
        if m:
            header_vals[h] = m.group(1).strip()
    miss_h = [h for h in STYLE_HEADERS if h not in header_vals]
    if miss_h:
        R.hata("style.css başlığında eksik alanlar", miss_h)
    else:
        R.gecti("style.css başlığı eksiksiz")
    text_domain = header_vals.get("Text Domain", "")

    # Önek: functions.php'deki define('XXX_VERSION') sabitinden.
    prefix = ""
    m = re.search(r"define\(\s*['\"]([A-Z0-9_]+)_VERSION['\"]", files.get("functions.php", ""))
    if m:
        prefix = m.group(1).lower() + "_"
    R.bilgi("Text domain: `%s` · Fonksiyon öneki: `%s`" % (text_domain or "?", prefix or "?"))

    # ---- 3. screenshot ----
    shot = os.path.join(theme_dir, "screenshot.png")
    if os.path.isfile(shot):
        size = png_size(shot)
        if size != (1200, 900):
            R.uyari("screenshot.png boyutu 1200×900 değil", [str(size)])
        else:
            R.gecti("screenshot.png 1200×900")

    # ---- 4. Zorunlu WordPress çağrıları ----
    calls = {
        "header.php": ["wp_head(", "body_class(", "wp_body_open(", "language_attributes(", "bloginfo( 'charset' )"],
        "footer.php": ["wp_footer("],
    }
    for f, needed in calls.items():
        src = re.sub(r"\s+", " ", files.get(f, ""))
        for n in needed:
            n_re = re.escape(n).replace(r"\ ", r"\s*").replace(r"\(", r"\(\s*").replace("'", "['\"]")
            if not re.search(n_re, src):
                R.hata("%s içinde `%s` yok" % (f, n))
    if "add_theme_support( 'title-tag' )" not in re.sub(r"\s+", " ", php_all).replace('"', "'") and "add_theme_support('title-tag')" not in php_all.replace('"', "'"):
        R.hata("`add_theme_support( 'title-tag' )` bulunamadı")

    # ---- 5. Kalıntılar: sabit link/script, .html linkleri, sabit <title> ----
    for rel, src in php.items():
        for i, line in enumerate(src.splitlines(), 1):
            if re.search(r"<link[^>]+rel=['\"]stylesheet", line, re.I):
                R.hata("Sabit <link rel=stylesheet> (enqueue kullanılmalı)", ["%s:%d" % (rel, i)])
            if re.search(r"<script[^>]+src=", line, re.I):
                R.hata("Sabit <script src> (enqueue kullanılmalı)", ["%s:%d" % (rel, i)])
            if re.search(r"<title>", line, re.I):
                R.hata("Sabit <title> (title-tag desteği kullanılmalı)", ["%s:%d" % (rel, i)])
            for hm in re.finditer(r"href=['\"]([^'\"]+\.html?)(?:[#?][^'\"]*)?['\"]", line, re.I):
                if not hm.group(1).startswith(("http://", "https://")):
                    R.hata("`.html` linki kalmış", ["%s:%d → %s" % (rel, i, hm.group(1))])

    # ---- 6. Varlıklar ----
    missing_assets, not_enqueued = [], []
    for path, info in inv.get("varliklar", {}).items():
        kind = info.get("tur")
        if kind in ("sayfa", "diger"):
            continue
        if not info.get("var", True):
            continue  # Kaynakta da yok: kırık referans (aşağıda bilgi).
        base = os.path.basename(path).lower()
        candidates = basenames.get(base, [])
        if not candidates:
            if not excepted("varlik", path):
                missing_assets.append(path)
            continue
        if kind in ("css", "js"):
            if not re.search(r"(?<![\w.-])" + re.escape(os.path.basename(path)) + r"(?![\w-])", php_all):
                not_enqueued.append(path)
    if missing_assets:
        R.hata("Envanterdeki varlıklar temada yok (%d)" % len(missing_assets), missing_assets)
    else:
        R.gecti("Envanterdeki tüm varlıklar temada mevcut")
    if not_enqueued:
        R.hata("CSS/JS dosyası temada var ama PHP'de yüklenmiyor (enqueue edilmemiş) (%d)" % len(not_enqueued), not_enqueued)

    for k in inv.get("kirik_referanslar", []):
        R.bilgi("Kaynakta kırık referans (orijinalde de dosya yok): `%s` (%s)" % (k["yol"], k["yer"]))

    ext_deps = inv.get("dis_bagimliliklar", [])
    if ext_deps:
        still_cdn = []
        for d in ext_deps:
            u = d["url"]
            if d["tur"] in ("css", "js", "font") and re.escape(u.split("?")[0]) and u.split("?")[0] in php_all:
                still_cdn.append(u)
        if still_cdn:
            R.uyari("CDN'den yüklenen dış bağımlılıklar (yerele indirilmesi önerilir; değilse plan.md'ye gerekçe)", still_cdn)

    # ---- 7. CSS url() yolları temada çözülüyor mu ----
    broken_urls = []
    for rel, src in css.items():
        if "/vendor/" in "/" + rel:
            continue
        clean = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        for um in re.finditer(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", clean):
            u = um.group(2).strip()
            if u.startswith(("data:", "http://", "https://", "//", "#", "var(")):
                continue
            target = os.path.normpath(os.path.join(theme_dir, os.path.dirname(rel), u.split("?")[0].split("#")[0]))
            if not os.path.isfile(target):
                broken_urls.append("%s → %s" % (rel, u))
    if broken_urls:
        R.hata("Temadaki CSS url() yolları çözülmüyor (%d)" % len(broken_urls), broken_urls)
    else:
        R.gecti("Temadaki tüm CSS url() yolları çözülüyor")

    # ---- 8. Class ve ID kapsamı ----
    js_classes = set()
    for jinfo in inv.get("js", {}).values():
        js_classes |= set(jinfo.get("js_ile_eklenen_classlar", []))
    miss_cls = []
    all_cls = set(inv.get("classlar", []))
    for cls_list in inv.get("inline_js_classlari", {}).values():
        all_cls |= set(cls_list)
    for c in sorted(all_cls):
        if not re.search(r"(?<![\w-])" + re.escape(c) + r"(?![\w-])", markup_text) and not excepted("class", c):
            miss_cls.append(c)
    if miss_cls:
        R.hata("Orijinal class'lar tema şablonlarında/JS'inde yok (%d). Markup birebir korunmalı." % len(miss_cls), miss_cls)
    else:
        R.gecti("Orijinal class'ların hepsi temada (%d)" % len(inv.get("classlar", [])))
    miss_ids = [i for i in inv.get("idler", []) if not re.search(r"(?<![\w-])" + re.escape(i) + r"(?![\w-])", markup_text) and not excepted("id", i)]
    if miss_ids:
        R.hata("Orijinal id'ler temada yok (%d)" % len(miss_ids), miss_ids)
    else:
        R.gecti("Orijinal id'lerin hepsi temada (%d)" % len(inv.get("idler", [])))

    # ---- 9. Metin kapsamı ----
    miss_txt = []
    for t in inv.get("metinler", []):
        txt = norm_ws(html.unescape(t["metin"]))
        if len(txt) < 2:
            continue
        if txt not in markup_norm and not excepted("metin", txt):
            miss_txt.append("%s  _(%s)_" % (txt[:160], ", ".join(t["sayfalar"])))
    if miss_txt:
        R.hata("Orijinal metinler temada yok (%d). Panel varsayılanı, çevrilebilir sabit veya kurulum içeriği olmalı." % len(miss_txt), miss_txt)
    else:
        R.gecti("Orijinal görünür metinlerin hepsi temada (%d)" % len(inv.get("metinler", [])))
    miss_attr = []
    for t in inv.get("oznitelik_metinleri", []):
        txt = norm_ws(html.unescape(t["metin"]))
        if len(txt) >= 2 and txt not in markup_norm and not excepted("oznitelik", txt):
            miss_attr.append("%s: %s" % (t["oznitelik"], txt[:160]))
    if miss_attr:
        R.hata("Öznitelik metinleri (alt/title/placeholder/aria-label/value) temada yok (%d)" % len(miss_attr), miss_attr)
    else:
        R.gecti("Öznitelik metinlerinin hepsi temada")

    # ---- 10. Gutenberg kapalı / Klasik Editör ----
    ce = re.sub(r"\s+", " ", files.get("inc/classic-editor.php", ""))
    for needle, label in (
        ("use_block_editor_for_post", "Yazılarda blok düzenleyici kapatılmamış"),
        ("use_block_editor_for_post_type", "Yazı türlerinde blok düzenleyici kapatılmamış"),
        ("use_widgets_block_editor", "Widget ekranında blok düzenleyici kapatılmamış"),
        ("wp-block-library", "Ön yüzde wp-block-library kaldırılmamış"),
        ("global-styles", "Ön yüzde global-styles kaldırılmamış"),
        ("mce_buttons_2", "TinyMCE ikinci satır düğmeleri tanımlanmamış"),
        ("tiny_mce_before_init", "TinyMCE ayarları (biçimler, renkler, boyutlar) yok"),
        ("wordpress_adv_hidden", "İkinci düğme satırı varsayılan açık değil"),
        ("style_formats", "Biçimler (style_formats) menüsü yok"),
        ("add_editor_style", "Editör stili (add_editor_style) yok"),
    ):
        if needle not in ce and needle not in php_all:
            R.hata(label)
    if "'table'" in ce or '"table"' in ce:
        if not any(p.endswith("tinymce/table/plugin.min.js") for p in all_paths):
            R.hata("TinyMCE 'table' düğmesi var ama assets/vendor/tinymce/table/plugin.min.js yok")
    if re.search(r"show_in_rest['\"]?\s*=>\s*true", php_all):
        R.uyari("show_in_rest => true olan kayıt var: CPT ise blok düzenleyiciyi açabilir, kontrol et")

    # ---- 11. Tema Paneli ----
    panel_checks = (
        ("add_menu_page", "Panel menüsü (add_menu_page) yok"),
        ("register_setting", "register_setting yok"),
        ("sanitize_callback", "Ayar sanitize callback'i yok"),
        ("check_admin_referer", "Yedekleme/sıfırlama işlemlerinde nonce kontrolü (check_admin_referer) yok"),
        ("current_user_can", "Yetki kontrolü (current_user_can) yok"),
        ("unfiltered_html", "Kod alanları için unfiltered_html kontrolü yok"),
        ("admin_post_", "admin-post işleyicileri (dışa/içe aktar, sıfırla) yok"),
        ("wp_enqueue_media", "Medya seçici (wp_enqueue_media) yok"),
        ("wp-color-picker", "Renk seçici yok"),
        ("jquery-ui-sortable", "Sürükle-bırak sıralama yok"),
        ("wp_enqueue_code_editor", "Kod editörü yok"),
    )
    for needle, label in panel_checks:
        if needle not in php_all:
            R.hata(label)
    cfg = files.get("inc/admin/config.php", "")
    tabs = re.findall(r"^\s*'([a-z0-9_-]+)'\s*=>\s*array\(\s*$", cfg, re.M)
    field_ids = re.findall(r"'id'\s*=>\s*'([a-z0-9_]+)'", cfg)
    R.bilgi("Tema Paneli: %d sekme, %d alan (alt alanlar dahil)" % (len(tabs), len(field_ids)))
    if tabs and len(tabs) < 6:
        R.uyari("Panelde 6'dan az sekme var; plan.md'deki panel haritasıyla karşılaştır", tabs)
    dup = sorted(set(i for i in field_ids if field_ids.count(i) > 1 and i not in ("title", "text", "url", "icon", "name", "image")))
    if dup:
        R.uyari("Config'te tekrar eden alan id'leri (repeater alt alanı değilse çakışır)", dup)

    # ---- 12. Kod kalitesi ----
    closing = [rel for rel, src in php.items() if src.rstrip().endswith("?>")]
    if closing:
        R.hata("`?>` ile biten PHP dosyaları (kaldırılmalı)", closing)
    no_abspath = [rel for rel, src in php.items() if rel.startswith("inc/") and "ABSPATH" not in src]
    if no_abspath:
        R.uyari("inc/ altında doğrudan erişim koruması (ABSPATH) olmayan dosyalar", no_abspath)

    unescaped = []
    for rel, src in php.items():
        for i, line in enumerate(src.splitlines(), 1):
            if "phpcs:ignore" in line:
                continue
            s = line.strip()
            for m2 in re.finditer(r"\becho\s+(.+?)\s*(?:;|\?>)", s):
                if is_unsafe_echo(m2.group(1)):
                    unescaped.append("%s:%d → %s" % (rel, i, s[:140]))
                    break
    if unescaped:
        R.uyari("Kaçışlanmamış olabilecek çıktılar (her birini kontrol et: esc_* veya wp_kses_post)", unescaped)

    if "$_GET" in php_all or "$_POST" in php_all:
        raw = []
        for rel, src in php.items():
            for i, line in enumerate(src.splitlines(), 1):
                if "phpcs:ignore" in line:
                    continue
                if re.search(r"\$_(GET|POST|REQUEST)\[", line) and not re.search(r"sanitize_|absint|wp_unslash|isset|empty|wp_verify_nonce|is_uploaded_file|esc_url_raw|\$_FILES", line):
                    raw.append("%s:%d → %s" % (rel, i, line.strip()[:140]))
        if raw:
            R.uyari("Temizlenmeden kullanılan olası $_GET/$_POST", raw)

    if prefix:
        bad_funcs = []
        for rel, src in php.items():
            code = strip_php_comments(src)
            for fm in re.finditer(r"(?m)^(?P<indent>[ \t]*)(?P<mod>(?:public|private|protected|static|abstract|final)\s+)*function\s+(?P<name>[A-Za-z_]\w*)\s*\(", code):
                if fm.group("mod") or fm.group("indent"):
                    continue  # sınıf metodu veya iç fonksiyon
                name = fm.group("name")
                if not name.lower().startswith(prefix):
                    bad_funcs.append("%s → %s()" % (rel, name))
            for cm in re.finditer(r"(?m)^\s*class\s+([A-Za-z_]\w*)", code):
                if not cm.group(1).lower().startswith(prefix):
                    bad_funcs.append("%s → class %s" % (rel, cm.group(1)))
        if bad_funcs:
            R.hata("Önek (%s) taşımayan global fonksiyon/sınıflar" % prefix, bad_funcs)
        else:
            R.gecti("Tüm global fonksiyon ve sınıflar önekli")

    if text_domain:
        bad_domains = []
        for rel, src in php.items():
            for im in I18N_RE.finditer(src):
                args = im.group("args")
                dm = re.search(r",\s*['\"]([a-z0-9_-]+)['\"]\s*$", args.strip())
                if dm and dm.group(1) != text_domain:
                    line = src[: im.start()].count("\n") + 1
                    bad_domains.append("%s:%d → '%s'" % (rel, line, dm.group(1)))
        if bad_domains:
            R.hata("Text domain `%s` olmayan çeviri çağrıları" % text_domain, bad_domains[:80])
        else:
            R.gecti("Text domain tutarlı (`%s`)" % text_domain)

    # ---- 13. Yer tutucular ----
    ph_hits = []
    for rel, src in files.items():
        if "/vendor/" in "/" + rel:
            continue
        for i, line in enumerate(src.splitlines(), 1):
            for ph in PLACEHOLDERS:
                if ph in line:
                    ph_hits.append("%s:%d → %s" % (rel, i, line.strip()[:120]))
                    break
    if ph_hits:
        R.hata("Doldurulmamış yer tutucular kalmış (ORİJİNAL…, BURAYA…, 'tasarımın … stili', lorem ipsum)", ph_hits)

    # ---- 14. WordPress bileşenleri ----
    selectors = load_required_selectors()
    if selectors:
        miss_sel = [s for s in selectors if not css_has_selector(css_all, s) and not excepted("secici", s)]
        if miss_sel:
            R.hata("Stillenmemiş zorunlu WordPress bileşen seçicileri (%d/%d)" % (len(miss_sel), len(selectors)), miss_sel)
        else:
            R.gecti("Zorunlu WordPress bileşen seçicilerinin hepsi stillenmiş (%d)" % len(selectors))
    else:
        R.uyari("wp-bilesenleri.md içinde zorunlu seçici listesi okunamadı")
    for needle, label in (("register_sidebar", "Widget alanı (register_sidebar) yok"),
                          ("comments_template", "comments_template() çağrısı yok"),
                          ("the_posts_pagination", "Sayfalama (the_posts_pagination) yok"),
                          ("wp_link_pages", "Sayfalı içerik (wp_link_pages) yok"),
                          ("get_search_form", "get_search_form() kullanılmıyor"),
                          ("register_nav_menus", "Menü konumları (register_nav_menus) yok"),
                          ("wp_nav_menu", "wp_nav_menu() kullanılmıyor")):
        if needle not in php_all:
            R.hata(label)

    # ---- 15. Formlar ----
    forms_total = sum(len(p.get("formlar", [])) for p in inv.get("sayfalar", []))
    if forms_total:
        if "wp_nonce_field" not in php_all or "wp_verify_nonce" not in php_all:
            R.hata("Envanterde %d form var ama nonce oluşturma/doğrulama eksik" % forms_total)
        if "wp_mail" not in php_all and "wpcf7" not in php_all.lower():
            R.uyari("Formlar için wp_mail işleyicisi veya form eklentisi entegrasyonu bulunamadı")
        for p in inv.get("sayfalar", []):
            for f in p.get("formlar", []):
                for fld in f.get("fields", []):
                    if fld.get("name") and not re.search(r"name=['\"]" + re.escape(fld["name"]) + r"['\"]", markup_text):
                        R.hata("Form alanı temada yok", ["%s → name=%s" % (p["dosya"], fld["name"])])


    # ---- 16. Ana sayfanın tamamı panelden düzenlenebilir mi ----
    front_tpls = {k: v for k, v in php.items() if k == "front-page.php" or k.startswith("template-parts/front/")}
    hard_text, hard_i18n, hard_img = [], [], []
    for rel, src in sorted(front_tpls.items()):
        code = strip_php_comments(src)
        # a) PHP dışında kalan görünür sabit metin
        outside = PHP_BLOCK_RE.sub(" ", code)
        outside = re.sub(r"<!--.*?-->", " ", outside, flags=re.S)
        outside = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", outside, flags=re.S | re.I)
        outside = re.sub(r"<[^>]+>", "\n", outside)
        for chunk in outside.split("\n"):
            chunk = norm_ws(html.unescape(chunk))
            if re.search(r"[^\W\d_]{2,}", chunk) and not excepted("metin", chunk):
                hard_text.append("%s → %s" % (rel, chunk[:100]))
        # b) PHP içinde çevrilebilir sabit görünür metin
        for m in FRONT_I18N_RE.finditer(code):
            literal = norm_theme_text(m.group(3))
            if re.search(r"[^\W\d_]{2,}", literal) and not excepted("metin", literal):
                hard_i18n.append("%s → %s( '%s' )" % (rel, m.group(1), literal[:80]))
        # c) sabit görsel
        for m in re.finditer(r"<img\b[^>]*?\ssrc\s*=\s*(['\"])(?!\s*<\?)", code, re.I):
            hard_img.append("%s:%d → sabit <img src>" % (rel, code[:m.start()].count("\n") + 1))
        uri_consts = ["get_theme_file_uri", "get_template_directory_uri", "get_stylesheet_directory_uri"]
        if prefix:
            uri_consts.append(prefix.upper() + "URI")
        for needle in uri_consts:
            for m in re.finditer(re.escape(needle), code):
                hard_img.append("%s:%d → %s (görsel panelden gelmeli: %simg / %simg_url)" % (rel, code[:m.start()].count("\n") + 1, needle, prefix or "tema_", prefix or "tema_"))
    if not front_tpls:
        R.hata("front-page.php / template-parts/front/ bulunamadı")
    if hard_text:
        R.hata("Ana sayfa şablonlarında panelden değiştirilemeyen sabit metin (%d). tema_opt() alanı olmalı." % len(hard_text), hard_text)
    if hard_i18n:
        R.hata("Ana sayfa şablonlarında çevrilebilir ama panelden değiştirilemeyen sabit metin (%d)" % len(hard_i18n), hard_i18n)
    if hard_img:
        R.hata("Ana sayfa şablonlarında panelden değiştirilemeyen görsel (%d)" % len(hard_img), hard_img)
    if front_tpls and not (hard_text or hard_i18n or hard_img):
        R.gecti("Ana sayfa şablonlarında sabit metin/görsel yok (%d dosya)" % len(front_tpls))

    # Envanterdeki ana sayfa metinleri ve görselleri panel varsayılanlarında mı?
    editable_src = norm_theme_text("\n".join(files.get(k, "") for k in ("inc/admin/config.php", "inc/form-definitions.php", "inc/admin/system-info.php")))
    front_page = next((pg for pg in inv.get("sayfalar", []) if pg["dosya"] == front_html or pg["dosya"].endswith("/" + front_html)), None)
    if not front_page:
        R.uyari("Envanterde ana sayfa (%s) bulunamadı; ana sayfa kapsam kontrolü yapılmadı (--anasayfa=dosya.html)" % front_html)
    else:
        fdosya = front_page["dosya"]
        miss_front_txt = []
        for t in inv.get("metinler", []):
            if fdosya not in t["sayfalar"]:
                continue
            txt = norm_ws(html.unescape(t["metin"]))
            if len(txt) >= 2 and txt not in editable_src and not excepted("metin", txt):
                miss_front_txt.append(txt[:160])
        if miss_front_txt:
            R.hata("Ana sayfa metinleri panelde (config varsayılanı, form tanımı veya varsayılan menü) yok (%d)" % len(miss_front_txt), miss_front_txt)
        else:
            R.gecti("Ana sayfanın tüm metinleri panelden düzenlenebilir")
        miss_front_img = []
        for rp, entry in (inv.get("varliklar") or {}).items():
            if entry.get("tur") != "gorsel":
                continue
            if not any(w.startswith(fdosya + " ") for w in entry.get("kullanildigi_yerler", [])):
                continue
            base = os.path.basename(rp)
            if base not in editable_src and not excepted("varlik", rp):
                miss_front_img.append(rp)
        if miss_front_img:
            R.hata("Ana sayfa görselleri panelde image alanı olarak yok (%d)" % len(miss_front_img), miss_front_img)
        css_bg = []
        for rp, entry in (inv.get("varliklar") or {}).items():
            if entry.get("tur") == "gorsel" and any("url()" in w for w in entry.get("kullanildigi_yerler", [])):
                if os.path.basename(rp) not in editable_src and not excepted("varlik", rp):
                    css_bg.append(rp)
        if css_bg:
            R.uyari("CSS'teki arka plan görselleri panelde değil. Ana sayfa bölüm arka planıysa image alanı + tema_img_url() yap; desen/doku ise istisnalar.txt'ye gerekçe yaz", css_bg)
        # Ana sayfa SEO varsayılanları
        if front_page.get("baslik") and norm_ws(front_page["baslik"]) not in editable_src:
            R.hata("Ana sayfanın orijinal <title> metni seo_home_title varsayılanı değil", [front_page["baslik"]])
        for meta in front_page.get("meta", []):
            if meta.get("name", "").lower() == "description" and meta.get("content"):
                if norm_ws(html.unescape(meta["content"])) not in editable_src:
                    R.hata("Ana sayfanın orijinal meta description'ı seo_home_desc varsayılanı değil", [meta["content"][:160]])
        if front_page.get("jsonld") and "'seo_home_schema'" in files.get("inc/admin/config.php", ""):
            R.bilgi("Ana sayfada %d JSON-LD bloğu var: seo_home_schema varsayılanına taşındığını kontrol et" % len(front_page["jsonld"]))

    # ---- 17. SEO, llms.txt, robots.txt, .htaccess ----
    seo_checks = [
        ("wp_after_insert_post", "İlk yayında bir kez SEO üretimi (wp_after_insert_post) yok"),
        ("pre_get_document_title", "Meta title filtresi (pre_get_document_title) yok"),
        ("add_meta_box", "Yazı/sayfa altındaki SEO ve Şema kutusu (add_meta_box) yok"),
        ("JSON_HEX_TAG", "JSON-LD çıktısı JSON_HEX_TAG ile kodlanmıyor (</script> ile XSS riski)"),
        ("wp_robots", "noindex için wp_robots filtresi yok"),
        ("llms.txt", "llms.txt üretimi yok"),
        ("LOCK_EX", "Fiziksel dosya yazımı (file_put_contents … LOCK_EX) yok"),
        ("robots.txt", "robots.txt düzenleyici yok"),
        (".htaccess", ".htaccess düzenleyici yok"),
        ("https_local_ssl_verify", ".htaccess kaydı sonrası site testi (loopback) yok"),
        ("htaccess_backups", ".htaccess yedekleme yok"),
        ("DISALLOW_FILE_EDIT", "Dosya düzenleme DISALLOW_FILE_EDIT'e uymuyor"),
        ("'seo_home_title'", "Panelde ana sayfa meta title alanı (seo_home_title) yok"),
        ("'seo_home_desc'", "Panelde ana sayfa meta description alanı (seo_home_desc) yok"),
        ("'seo_home_schema'", "Panelde ana sayfa schema alanı (seo_home_schema) yok"),
    ]
    if prefix:
        seo_checks.append(("_" + prefix + "seo_init", "Bir kez üretim bayrağı (_%sseo_init) yok: güncellemede şema yeniden üretilebilir" % prefix))
        seo_checks.append(("_" + prefix + "schema", "İçerik şeması meta anahtarı (_%sschema) yok" % prefix))
    for needle, label in seo_checks:
        if needle not in php_all:
            R.hata(label)
    # Üretim save_post'ta yapılırsa kullanıcının düzeltmeleri her güncellemede ezilir.
    for rel, src in php.items():
        for m in re.finditer(r"add_action\(\s*['\"]save_post['\"]\s*,\s*['\"]([a-z0-9_]+)['\"]", src):
            fn = m.group(1)
            body = re.search(r"function\s+" + re.escape(fn) + r"\s*\(.*?\n\}", php_all, re.S)
            if body and re.search(r"_generate_for_post|build_schema\(", body.group(0)):
                R.hata("save_post işleyicisi SEO/şema üretiyor: her güncellemede yeniden üretim olur", ["%s → %s()" % (rel, fn)])

    # ---- 18. Hazır formlar ve SMTP ----
    form_checks = [
        ("add_shortcode", "Form kısa kodu (add_shortcode) yok"),
        ("admin_post_nopriv_", "Ziyaretçi form işleyicisi (admin_post_nopriv_) yok"),
        ("wp_send_json", "AJAX form yanıtı (wp_send_json) yok"),
        ("register_post_type", "Gelen Mesajlar kayıt türü yok"),
        ("do_not_allow", "Gelen Mesajlar'da elle yeni kayıt kapatılmamış (create_posts => do_not_allow)"),
        ("wp_schedule_event", "Mesaj saklama süresi temizliği (wp_schedule_event) yok"),
        ("phpmailer_init", "SMTP (phpmailer_init) yok"),
        ("wp_mail_failed", "E-posta hata kaydı (wp_mail_failed) yok"),
        ("wp_mail_from", "Gönderen adresi filtresi (wp_mail_from) yok"),
        ("openssl_encrypt", "SMTP şifresi şifrelenmiyor"),
        ("'password'", "Panelde password alan türü yok"),
        ("'smtp_host'", "Panelde SMTP sunucusu alanı yok"),
        ("'smtp_pass'", "Panelde SMTP şifre alanı yok"),
        ("form id=", "Teklif/İletişim sayfaları kısa kodla oluşturulmuyor"),
    ]
    for needle, label in form_checks:
        if needle not in php_all:
            R.hata(label)
    if re.search(r"Content-Disposition.*?\n(?:(?!\n\}).)*smtp_pass", php_all, re.S):
        R.uyari("Dışa aktarmada smtp_pass geçiyor; şifre alanlarının dışa aktarmadan çıkarıldığını kontrol et")

    # ---- Rapor ----
    write_report(out_path, R, inv, theme_dir)
    print("Doğrulama tamam: %d HATA, %d UYARI, %d geçen kontrol." % (len(R.hatalar), len(R.uyarilar), len(R.gecenler)))
    print("Rapor:", out_path)
    sys.exit(1 if R.hatalar else 0)


def write_report(path, R, inv, theme_dir):
    L = []
    w = L.append
    w("# Doğrulama raporu")
    w("")
    w("Tema: `%s`" % theme_dir)
    w("")
    w("| Sonuç | Sayı |")
    w("|---|---|")
    w("| ❌ HATA | %d |" % len(R.hatalar))
    w("| ⚠️ UYARI | %d |" % len(R.uyarilar))
    w("| ✅ Geçen | %d |" % len(R.gecenler))
    w("")
    w("Her HATA düzeltilir ve script tekrar çalıştırılır. Her UYARI incelenir; bilinçli kararsa `plan.md`'ye gerekçesi yazılır.")
    w("")
    if R.bilgiler:
        w("## Bilgi")
        w("")
        for b in R.bilgiler:
            w("- " + b)
        w("")
    for title, items, icon in (("HATALAR", R.hatalar, "❌"), ("UYARILAR", R.uyarilar, "⚠️")):
        w("## %s" % title)
        w("")
        if not items:
            w("_(yok)_")
            w("")
            continue
        for baslik, ayrinti in items:
            w("### %s %s" % (icon, baslik))
            for a in ayrinti[:300]:
                w("- `%s`" % str(a).replace("`", "'"))
            if len(ayrinti) > 300:
                w("- … ve %d tane daha" % (len(ayrinti) - 300))
            w("")
    w("## Bilinçli istisnalar (istisnalar.txt)")
    w("")
    if R.istisnalar:
        for i in R.istisnalar:
            w("- ⚠️ " + i)
    else:
        w("_(yok)_")
    w("")
    w("## Geçen kontroller")
    w("")
    for g in R.gecenler:
        w("- ✅ " + g)
    w("")
    w("## Bu script'in kontrol EDEMEDİKLERİ")
    w("")
    w("- Görsel birebirlik (375/768/1440 px karşılaştırması) — tarayıcıyla yapılmalı")
    w("- JS davranışları (slider, menü, modal, form gönderimi) — tarayıcıyla denenmeli")
    w("- PHP sözdizimi — `php -l` ile (PHP kurulu değilse elle)")
    w("- Tema Paneli ve Klasik Editör'ün çalışan bir WordPress'te denenmesi")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
