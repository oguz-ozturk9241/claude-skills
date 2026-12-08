# WordPress bileşenleri: tasarımla birleştirme

WordPress, temanın şablonlarından bağımsız olarak içerik, widget, yorum, galeri ve form HTML'i üretir. Bunların **hepsi** temanın tasarım diliyle görünmelidir: aynı renkler, fontlar, boşluklar, köşe yuvarlaklıkları, buton ve form stilleri. Stiller `assets/css/wp-bilesenleri.css` dosyasına yazılır. Bu dosya tasarımın ana CSS'inden **sonra** yüklenir.

## Yöntem

1. Tasarımdan bir **stil sözlüğü** çıkar ve `plan.md`'ye yaz:
   - ana/ikincil renk, metin rengi, açık zemin, kenarlık rengi
   - gövde ve başlık fontları, temel boyut, satır yüksekliği
   - boşluk ölçeği (ör. 8/16/24/32/48)
   - köşe yuvarlaklığı, gölge
   - buton (normal/hover/focus), input/textarea/select (normal/focus/hata), kart, rozet/etiket, uyarı kutusu, tablo stilleri
2. Her WordPress bileşenini sözlükteki en yakın öğeyle eşleştir. Örneğin:
   - `.widget` = tasarımdaki kart
   - `.comment-form input` = iletişim formu input'u
   - `.page-numbers` = küçük buton
3. Mümkün olduğunca **tasarımın CSS değişkenlerini** veya aynı değerleri kullan. Yeni bir renk veya font uydurma.
4. Stilleri yaz, sonra **Bileşen Testi** sayfasında ve Theme Unit Test verisiyle kontrol et.

## Zorunlu seçiciler

`scripts/dogrula.py` aşağıdaki listenin `wp-bilesenleri.css` (veya temanın başka bir CSS dosyası) içinde stillenip stillenmediğini kontrol eder. Bir seçici tasarımda gerçekten gereksizse (ör. site yorumları tamamen kapalıysa) `plan.md`'ye gerekçesini yaz.

<!-- ZORUNLU-SECICILER-BASLA -->
```
.entry-content
.entry-content h2
.entry-content h3
.entry-content h4
.entry-content ul
.entry-content ol
.entry-content blockquote
.entry-content table
.entry-content pre
.entry-content code
.entry-content hr
.entry-content img
.entry-content a
.alignleft
.alignright
.aligncenter
.alignnone
.wp-caption
.wp-caption-text
.gallery
.gallery-item
.gallery-caption
.gallery-columns-2
.gallery-columns-3
.gallery-columns-4
.sticky
.bypostauthor
.screen-reader-text
.skip-link
.widget
.widget-title
.widget_search
.widget_recent_entries
.widget_categories
.widget_archive
.widget_tag_cloud
.tag-cloud-link
.widget_calendar
.wp-calendar-table
.widget_nav_menu
.widget_pages
.widget_meta
.widget_recent_comments
.widget_rss
.widget_text
.widget_media_image
.search-form
.search-field
.search-submit
.comments-area
.comment-list
.comment-body
.comment-author
.comment-metadata
.comment-content
.reply
.comment-reply-link
.children
.comment-respond
.comment-reply-title
.comment-form
.comment-form-comment
.comment-notes
.form-submit
.comment-awaiting-moderation
.no-comments
.page-numbers
.page-numbers.current
.nav-links
.post-navigation
.page-links
.post-password-form
.wp-video
.wp-audio-shortcode
.wp-embed-responsive
.tema-pagination
```
<!-- ZORUNLU-SECICILER-BITIR -->

## Bileşen bileşen ayrıntılar

### 1. İçerik tipografisi (`.entry-content`)
Klasik Editör'ün ürettiği her şey tasarım tipografisiyle görünür:
- **Başlıklar:** h2–h6 (sayfa başlığı h1'dir, içerikte h1 kullanılmaz ama yine de stillenir). Boyutlar tasarımın başlık ölçeğinden.
- **Paragraflar:** `p` arası boşluk tasarımdaki gibi. İlk/son öğenin dış boşluğu sıfırlanır (`> :first-child { margin-top: 0 }`).
- **Listeler:** `ul`, `ol`, iç içe listeler, `li` arası boşluk. Tasarımda özel madde işareti (ikon/renkli nokta) varsa içerik listelerinde de kullanılır.
- **Linkler:** renk, alt çizgi, hover, `:focus-visible`.
- **Alıntı:** `blockquote`, içindeki `p` ve `cite`. Tasarımda alıntı/testimonial stili varsa ondan türet.
- **Kod:** `code`, `pre`, `kbd`. Taşma durumunda `overflow-x: auto`.
- **Diğer:** `hr`, `dl/dt/dd`, `mark`, `abbr`, `sup`, `sub`, `small`, `strong`, `em`, `del`, `ins`.
- **Tablolar:** `table`, `thead`, `th`, `td`, `caption`, çizgili satırlar. Mobilde yatay kaydırma (`display:block; overflow-x:auto` veya sarmalayıcı).
- **Görseller ve medya:** `img`, `iframe`, `video` için `max-width: 100%; height: auto`.
- **Editör çıktıları:**
  - renkli metin (`span style="color"`), hizalı paragraflar (`style="text-align"`)
  - Biçimler menüsündeki tüm class'lar (bkz. `klasik-editor.md` §4)
  - TinyMCE tablolarının `tema-tablo` class'ı

### 2. Hizalama ve görsel altyazıları
```
.alignleft    { float: left;  margin: .5em 1.5em 1em 0; }
.alignright   { float: right; margin: .5em 0 1em 1.5em; }
.aligncenter  { display: block; margin-left: auto; margin-right: auto; }
.alignnone    { margin: .5em 0 1em; }
.wp-caption   { max-width: 100%; }
.wp-caption img { display: block; }
.wp-caption-text { tasarımın küçük metin stili: boyut, renk, üst boşluk }
@media (max-width: 600px) { .alignleft, .alignright { float: none; margin: 1em auto; display: block; } }
```
Float'ların taşmasını önlemek için `.entry-content::after { content:""; display:table; clear:both; }`.

### 3. Galeri (`[gallery]` kısa kodu)
- `.gallery` grid: `gallery-columns-1` … `gallery-columns-9` için sütun sayısı.
- `.gallery-item` boşlukları, `.gallery-icon img` tam genişlik + tasarımdaki köşe yuvarlaklığı.
- `.gallery-caption` küçük metin stili.
- Mobilde en fazla 2 sütun.

### 4. Sidebar ve widget'lar
- **`.widget`:** tasarımdaki kart (zemin, kenarlık, köşe, iç boşluk) veya sade blok. Widget'lar arası boşluk.
- **`.widget-title`:** tasarımdaki bölüm başlığı stilinin küçük sürümü (alt çizgi/aksan çizgisi varsa o da).
- **Listeler** (son yazılar, kategoriler, arşivler, sayfalar, meta, son yorumlar, menü):
  - madde işaretsiz liste, satır ayırıcıları, hover rengi
  - sayı rozetleri (`.cat-item` içindeki `(3)`)
  - alt kategoriler girintili (`.children`)
- **`.widget_search`:** tasarımdaki input + buton birleşik görünümü.
- **`.widget_tag_cloud .tag-cloud-link`:** tasarımdaki rozet/etiket stili. Satır içi `font-size` stillerini eşitlemek için `font-size: inherit !important` veya sabit boyut.
- **`.widget_calendar`:**
  - `.wp-calendar-table`: tablo stili, bugünün tarihi (`#today`) ana renkle
  - `.wp-calendar-nav`: önceki/sonraki linkleri
- **`.widget_rss`:** başlık ikonu gizlenebilir, tarih ve özet küçük metin.
- **`.widget_text`, `.widget_custom_html`:** içerik tipografisi (`.entry-content` kurallarının kısa sürümü).
- **`.widget_media_image`, `.widget_media_gallery`, `.widget_media_video`, `.widget_media_audio`:** responsive.
- **Footer widget'ları:**
  - koyu zeminde açık renkli metin ve linkler
  - footer başlık stili
  - footer liste stili
  - `footer-cols-2/3/4` sütun düzenleri

### 5. Arama
- `searchform.php` tasarım input'u ve butonuyla.
- `search.php`: sonuç kartları, sonuç yoksa mesaj + tekrar arama formu.

### 6. Yorumlar
- `.comments-area`, `.comments-title`
- `.comment-list`:
  - madde işaretsiz
  - her yorum `.comment-body` kart veya ayırıcılı blok
  - `.avatar` yuvarlak
  - `.comment-author .fn`, `.says` (gizle)
  - `.comment-metadata` küçük gri metin
  - `.comment-content` içerik tipografisi
- `.children`: iç içe yanıtlar girintili (mobilde azaltılmış girinti).
- `.bypostauthor > .comment-body`: yazar rozeti veya aksan kenarlık.
- `.reply .comment-reply-link`: küçük buton/link stili.
- `.comment-respond`, `.comment-reply-title`, `#cancel-comment-reply-link`.
- `.comment-form`:
  - etiketler, `input[type=text|email|url]`, `textarea` → tasarımın form stilleri
  - `.comment-form-cookies-consent` onay kutusu
  - `.form-submit .submit` → tasarımın ana butonu
  - `.comment-notes`, `.logged-in-as` küçük metin
- `.comment-awaiting-moderation`: uyarı kutusu stili.
- `.no-comments`.
- Yorum sayfalama: `.comments-pagination`.

### 7. Sayfalama ve gezinme
- `the_posts_pagination` → `.nav-links .page-numbers`, `.current`, `.dots`, `.prev`, `.next`: tasarımın küçük buton stili, aktif sayfa ana renk.
- `.post-navigation .nav-previous/.nav-next`: önceki/sonraki yazı kartları.
- `wp_link_pages` → `.page-links` (sayfalı yazılar `<!--nextpage-->`).

### 8. Şifre korumalı içerik
`.post-password-form`: açıklama metni, `input[type=password]` ve buton tasarımın form stilleriyle.

### 9. Medya ve gömmeler
- `.wp-video`, `.wp-video-shortcode`, `.wp-audio-shortcode`, `.mejs-container`: tam genişlik, tasarım renkleri (oynatıcı çubuğu ana renk).
- `.wp-playlist`: liste stili.
- oEmbed (YouTube, Vimeo vb.) ve `iframe`: 16:9 responsive kutu. `add_theme_support('responsive-embeds')` ile `.wp-embed-responsive` class'ı gelir; iframe için `aspect-ratio: 16/9; width: 100%; height: auto`.
- Emoji `img.wp-smiley`, `img.emoji`: satır içi, `height: 1em`.

### 10. Erişilebilirlik ve yönetici çubuğu
- `.screen-reader-text`: WordPress standardı (görsel olarak gizli, odaklanınca görünür).
- `.skip-link`: odaklanınca görünür, tasarımın buton stilinde.
- Tüm etkileşimli öğelerde `:focus-visible` görünür halka (tasarımın ana rengi).
- Yönetici çubuğu açıkken sabit/yapışkan header'ın `top` değeri düzeltilir (bkz. `kod-kaliplari.md` §cleanup).

### 11. Eski blok içeriği (Klasik Editör'e geçmeden önce yazılmış içerik)
Blok kütüphanesi yüklenmediği için eski içerikteki temel blok class'ları sade biçimde desteklenir:
```
.wp-block-image, .wp-block-image img           { max-width:100%; height:auto; }
.wp-block-image figcaption                    { = .wp-caption-text }
.wp-block-quote                               { = blockquote }
.wp-block-table table                         { = .entry-content table }
.wp-block-buttons                             { display:flex; flex-wrap:wrap; gap: … }
.wp-block-button__link                        { = tasarım ana butonu }
.wp-block-columns                             { display:flex; flex-wrap:wrap; gap: … }
.wp-block-column                              { flex:1 1 0; min-width: 240px; }
.wp-block-embed__wrapper iframe               { = responsive iframe }
.wp-block-separator                           { = hr }
.wp-block-gallery                             { = .gallery grid }
.has-text-align-center/left/right             { text-align: … }
```

## wp-bilesenleri.css başlangıç iskeleti

Değerleri **tasarımın stil sözlüğüne göre** doldur. Aşağıdaki `var(...)` adları örnek. Tasarımda zaten değişken varsa onları kullan, yoksa `:root`'ta orijinal değerlerle tanımla.

```css
/* =========================================================
   WordPress bileşenleri: <Tema Adı> tasarım diliyle
   ========================================================= */
:root {
	--wp-renk-ana: var(--tema-renk-ana, #E94560);
	--wp-renk-metin: var(--tema-renk-metin, #1A1A2E);
	--wp-renk-soluk: #6B7280;
	--wp-renk-kenar: #E5E7EB;
	--wp-renk-zemin-acik: #F9FAFB;
	--wp-radius: 8px;
	--wp-bosluk: 1.5rem;
}

/* 1. İçerik */
.entry-content > :first-child { margin-top: 0; }
.entry-content > :last-child { margin-bottom: 0; }
.entry-content::after { content: ""; display: table; clear: both; }
.entry-content h2, .entry-content h3, .entry-content h4,
.entry-content h5, .entry-content h6 { /* tasarımın başlık fontu, ağırlığı, rengi */ margin: 2em 0 .6em; line-height: 1.25; }
.entry-content p, .entry-content ul, .entry-content ol,
.entry-content dl, .entry-content table, .entry-content blockquote,
.entry-content pre { margin: 0 0 var(--wp-bosluk); }
.entry-content ul, .entry-content ol { padding-left: 1.4em; }
.entry-content li + li { margin-top: .35em; }
.entry-content a { color: var(--wp-renk-ana); text-decoration: underline; text-underline-offset: 2px; }
.entry-content a:hover { text-decoration: none; }
.entry-content blockquote { padding: 1rem 1.5rem; border-left: 4px solid var(--wp-renk-ana); background: var(--wp-renk-zemin-acik); border-radius: 0 var(--wp-radius) var(--wp-radius) 0; font-style: italic; }
.entry-content blockquote cite { display: block; margin-top: .5rem; font-size: .875em; font-style: normal; color: var(--wp-renk-soluk); }
.entry-content code, .entry-content kbd { padding: .1em .35em; background: var(--wp-renk-zemin-acik); border-radius: 4px; font-size: .9em; }
.entry-content pre { padding: 1rem; overflow-x: auto; background: #111827; color: #F9FAFB; border-radius: var(--wp-radius); }
.entry-content pre code { padding: 0; background: none; color: inherit; }
.entry-content hr { border: 0; border-top: 1px solid var(--wp-renk-kenar); margin: 2.5rem 0; }
.entry-content img, .entry-content video, .entry-content iframe { max-width: 100%; height: auto; }
.entry-content table { width: 100%; border-collapse: collapse; display: block; overflow-x: auto; }
.entry-content th, .entry-content td { padding: .75rem 1rem; border: 1px solid var(--wp-renk-kenar); text-align: left; }
.entry-content thead th { background: var(--wp-renk-zemin-acik); font-weight: 600; }
.entry-content mark { background: rgba(233, 69, 96, .15); padding: 0 .2em; }

/* 2. Hizalama */
.alignleft { float: left; margin: .5em 1.5em 1em 0; }
.alignright { float: right; margin: .5em 0 1em 1.5em; }
.aligncenter { display: block; margin-left: auto; margin-right: auto; }
.alignnone { margin: .5em 0 1em; }
.wp-caption { max-width: 100%; margin-bottom: var(--wp-bosluk); }
.wp-caption img { display: block; border-radius: var(--wp-radius); }
.wp-caption-text, .gallery-caption { margin-top: .5rem; font-size: .875rem; color: var(--wp-renk-soluk); text-align: center; }
@media (max-width: 600px) {
	.alignleft, .alignright { float: none; display: block; margin: 1em auto; }
}

/* 3. Galeri */
.gallery { display: grid; gap: 1rem; margin-bottom: var(--wp-bosluk); grid-template-columns: repeat(3, 1fr); }
.gallery-columns-1 { grid-template-columns: 1fr; }
.gallery-columns-2 { grid-template-columns: repeat(2, 1fr); }
.gallery-columns-3 { grid-template-columns: repeat(3, 1fr); }
.gallery-columns-4 { grid-template-columns: repeat(4, 1fr); }
.gallery-columns-5 { grid-template-columns: repeat(5, 1fr); }
.gallery-columns-6 { grid-template-columns: repeat(6, 1fr); }
.gallery-columns-7 { grid-template-columns: repeat(7, 1fr); }
.gallery-columns-8 { grid-template-columns: repeat(8, 1fr); }
.gallery-columns-9 { grid-template-columns: repeat(9, 1fr); }
.gallery-item { margin: 0; }
.gallery-icon img { width: 100%; height: auto; display: block; border-radius: var(--wp-radius); }
@media (max-width: 600px) { .gallery[class*="gallery-columns-"] { grid-template-columns: repeat(2, 1fr); } }

/* 4. Widget'lar */
.widget { margin-bottom: 2rem; }
.widget-title { /* tasarımın bölüm başlığının küçük sürümü */ margin: 0 0 1rem; }
.widget ul { list-style: none; margin: 0; padding: 0; }
.widget li { padding: .5rem 0; border-bottom: 1px solid var(--wp-renk-kenar); }
.widget li:last-child { border-bottom: 0; }
.widget li a { color: inherit; text-decoration: none; }
.widget li a:hover { color: var(--wp-renk-ana); }
.widget .children, .widget .sub-menu { padding-left: 1rem; margin-top: .5rem; }
.widget_recent_entries .post-date, .widget_recent_comments .comment-author-link { display: block; font-size: .8125rem; color: var(--wp-renk-soluk); }
.widget_categories li, .widget_archive li { display: flex; justify-content: space-between; flex-wrap: wrap; }
.widget_tag_cloud .tag-cloud-link, .tagcloud a { display: inline-block; margin: 0 .35rem .5rem 0; padding: .3rem .75rem; font-size: .8125rem !important; border: 1px solid var(--wp-renk-kenar); border-radius: 999px; color: inherit; text-decoration: none; }
.widget_tag_cloud .tag-cloud-link:hover { background: var(--wp-renk-ana); border-color: var(--wp-renk-ana); color: #fff; }
.widget_calendar .wp-calendar-table { width: 100%; border-collapse: collapse; text-align: center; }
.widget_calendar .wp-calendar-table th, .widget_calendar .wp-calendar-table td { padding: .4rem; }
.widget_calendar #today { background: var(--wp-renk-ana); color: #fff; border-radius: 50%; }
.widget_calendar .wp-calendar-nav { display: flex; justify-content: space-between; margin-top: .5rem; }
.widget_nav_menu .current-menu-item > a { color: var(--wp-renk-ana); font-weight: 600; }
.widget_pages .current_page_item > a { color: var(--wp-renk-ana); font-weight: 600; }
.widget_meta li a, .widget_rss li a { word-break: break-word; }
.widget_rss .rss-date, .widget_rss cite { display: block; font-size: .8125rem; color: var(--wp-renk-soluk); }
.widget_rss .rsswidget img { display: none; }
.widget_text p:last-child, .widget_custom_html p:last-child { margin-bottom: 0; }
.widget_media_image img, .widget_media_gallery img { max-width: 100%; height: auto; border-radius: var(--wp-radius); }

/* 5. Arama */
.search-form, .widget_search .search-form { display: flex; gap: .5rem; }
.search-form .search-field { flex: 1; min-width: 0; /* tasarımın input stili */ }
.search-form .search-submit { /* tasarımın buton stili */ }

/* 6. Yorumlar */
.comments-area { margin-top: 3rem; }
.comment-list, .comment-list .children { list-style: none; margin: 0; padding: 0; }
.comment-list .children { margin-left: 2rem; }
.comment-body { padding: 1.25rem 0; border-bottom: 1px solid var(--wp-renk-kenar); }
.comment-author { display: flex; align-items: center; gap: .75rem; font-weight: 600; }
.comment-author .avatar { border-radius: 50%; }
.comment-author .says { display: none; }
.comment-metadata { margin: .25rem 0 .75rem; font-size: .8125rem; }
.comment-metadata a { color: var(--wp-renk-soluk); text-decoration: none; }
.comment-content p:last-child { margin-bottom: 0; }
.reply { margin-top: .5rem; }
.comment-reply-link { font-size: .8125rem; font-weight: 600; color: var(--wp-renk-ana); text-decoration: none; }
.bypostauthor > .comment-body { border-left: 3px solid var(--wp-renk-ana); padding-left: 1rem; }
.comment-awaiting-moderation { display: block; padding: .5rem .75rem; background: #FEF3C7; border-radius: var(--wp-radius); font-size: .875rem; }
.comment-respond { margin-top: 2rem; }
.comment-reply-title small { margin-left: .5rem; font-size: .8125rem; }
.comment-form { display: grid; gap: 1rem; }
.comment-form label { display: block; margin-bottom: .35rem; font-weight: 500; }
.comment-form-comment textarea,
.comment-form input[type="text"], .comment-form input[type="email"], .comment-form input[type="url"] { width: 100%; /* tasarımın input stili */ }
.comment-form-cookies-consent { display: flex; gap: .5rem; align-items: flex-start; }
.comment-form-cookies-consent label { margin: 0; font-weight: 400; font-size: .875rem; }
.comment-notes, .logged-in-as { font-size: .875rem; color: var(--wp-renk-soluk); }
.form-submit .submit { /* tasarımın ana butonu */ }
.no-comments { color: var(--wp-renk-soluk); }
@media (max-width: 600px) { .comment-list .children { margin-left: 1rem; } }

/* 7. Sayfalama ve gezinme */
.tema-pagination .nav-links, .page-links { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: 2rem 0; }
.page-numbers { display: inline-flex; align-items: center; justify-content: center; min-width: 2.5rem; height: 2.5rem; padding: 0 .75rem; border: 1px solid var(--wp-renk-kenar); border-radius: var(--wp-radius); color: inherit; text-decoration: none; }
.page-numbers:hover { border-color: var(--wp-renk-ana); color: var(--wp-renk-ana); }
.page-numbers.current { background: var(--wp-renk-ana); border-color: var(--wp-renk-ana); color: #fff; }
.page-numbers.dots { border: 0; }
.post-navigation .nav-links { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin: 2.5rem 0; }
.post-navigation .nav-next { text-align: right; }
.post-navigation a { display: block; padding: 1rem; border: 1px solid var(--wp-renk-kenar); border-radius: var(--wp-radius); color: inherit; text-decoration: none; }
.post-navigation a:hover { border-color: var(--wp-renk-ana); }
.page-links > span, .page-links > a { /* = .page-numbers */ }

/* 8. Şifre formu */
.post-password-form { padding: 1.5rem; background: var(--wp-renk-zemin-acik); border-radius: var(--wp-radius); }
.post-password-form label { display: flex; flex-direction: column; gap: .35rem; }
.post-password-form input[type="password"] { /* tasarımın input stili */ }
.post-password-form input[type="submit"] { /* tasarımın ana butonu */ margin-top: .75rem; }

/* 9. Medya */
.wp-video, .wp-video-shortcode, .wp-audio-shortcode { max-width: 100%; }
.wp-embed-responsive iframe, .entry-content iframe[src*="youtube"], .entry-content iframe[src*="vimeo"] { width: 100%; height: auto; aspect-ratio: 16 / 9; }
img.wp-smiley, img.emoji { display: inline !important; width: 1em !important; height: 1em !important; margin: 0 .07em !important; vertical-align: -.1em !important; border: none !important; box-shadow: none !important; background: none !important; padding: 0 !important; }

/* 10. Erişilebilirlik */
.screen-reader-text { border: 0; clip: rect(1px, 1px, 1px, 1px); clip-path: inset(50%); height: 1px; margin: -1px; overflow: hidden; padding: 0; position: absolute !important; width: 1px; word-wrap: normal !important; }
.screen-reader-text:focus { background: #fff; clip: auto !important; clip-path: none; color: var(--wp-renk-metin); display: block; height: auto; left: 5px; padding: 15px 23px; top: 5px; width: auto; z-index: 100000; }
.skip-link:focus { /* tasarımın ana butonu */ }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible { outline: 2px solid var(--wp-renk-ana); outline-offset: 2px; }
.sticky { /* öne çıkarılmış yazı kartı: rozet veya aksan kenarlık */ }

/* 11. Eski blok içeriği */
.wp-block-image img { max-width: 100%; height: auto; }
.wp-block-image figcaption { margin-top: .5rem; font-size: .875rem; color: var(--wp-renk-soluk); text-align: center; }
.wp-block-buttons { display: flex; flex-wrap: wrap; gap: .75rem; }
.wp-block-columns { display: flex; flex-wrap: wrap; gap: 2rem; }
.wp-block-column { flex: 1 1 0; min-width: 240px; }
.wp-block-gallery { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); }
.wp-block-separator { border: 0; border-top: 1px solid var(--wp-renk-kenar); margin: 2.5rem 0; }
.wp-block-embed__wrapper iframe { width: 100%; height: auto; aspect-ratio: 16 / 9; }
.has-text-align-center { text-align: center; }
.has-text-align-right { text-align: right; }
.has-text-align-left { text-align: left; }
```

> **Kural:** Yorum satırındaki "tasarımın … stili" yazan her yer, tasarımdaki gerçek stilin değerleriyle doldurulur. Daha iyisi, tasarımın kendi class'ı bir CSS kuralıyla paylaştırılır. Örneğin `.form-submit .submit, .btn-primary { … }` ortak kuralı, ya da tasarım CSS'inde buton stili bir değişkendeyse o değişken kullanılır. Teslimde bu dosyada **"tasarımın … stili" yorumu kalmamalı.**

## Test içeriği

`KURULUM.md`'ye "Bileşen Testi" adlı bir sayfa için aşağıdaki HTML'i ekle. Kullanıcı sayfayı oluşturup Klasik Editör'ün **Metin** sekmesine yapıştırır. Ayrıca sayfaya bir galeri, bir yorum ve sidebar'a tüm widget'ları ekler.

```html
<p class="lead">Bu sayfa temanın tüm içerik bileşenlerini test eder. Giriş paragrafı.</p>
<h2>Başlık 2</h2>
<p>Normal paragraf: <strong>kalın</strong>, <em>italik</em>, <a href="#">link</a>, <mark>vurgulu</mark>, <code>kod</code>, <abbr title="Kısaltma">KSL</abbr>, H<sub>2</sub>O, x<sup>2</sup>, <del>silinmiş</del>, <small>küçük</small>.</p>
<h3>Başlık 3</h3>
<ul><li>Madde bir</li><li>Madde iki<ul><li>İç madde</li><li>İç madde</li></ul></li><li>Madde üç</li></ul>
<h4>Başlık 4</h4>
<ol><li>Birinci</li><li>İkinci<ol><li>İç sıra</li></ol></li><li>Üçüncü</li></ol>
<h5>Başlık 5</h5>
<blockquote><p>Bu bir alıntıdır. Tasarımın alıntı stiliyle görünmelidir.</p><cite>Alıntı Sahibi</cite></blockquote>
<h6>Başlık 6</h6>
<table class="tema-tablo"><thead><tr><th>Başlık</th><th>Değer</th><th>Not</th></tr></thead><tbody><tr><td>Satır 1</td><td>100</td><td>Açıklama</td></tr><tr><td>Satır 2</td><td>200</td><td>Açıklama</td></tr></tbody></table>
<pre><code>function ornek() {
  return 'Önceden biçimlendirilmiş kod';
}</code></pre>
<hr>
<dl><dt>Terim</dt><dd>Terimin açıklaması.</dd></dl>
<p><img class="alignleft size-medium" src="https://picsum.photos/300/200" alt="Sola hizalı" width="300" height="200">Sola hizalı görsel ve etrafından akan metin. Lorem ipsum yerine Türkçe uzun bir test paragrafı: Bu metin görselin sağından akmalı ve mobilde görsel tam genişliğe geçmelidir. Satır yüksekliği ve boşluklar tasarımdaki gibi olmalıdır.</p>
<p><img class="alignright size-medium" src="https://picsum.photos/300/200?2" alt="Sağa hizalı" width="300" height="200">Sağa hizalı görsel ve etrafından akan metin. Bu metin görselin solundan akmalı. Float temizliği doğru çalışmalı, sonraki başlık görselin altından başlamalıdır.</p>
<h2>Altyazılı görsel</h2>
[caption id="" align="aligncenter" width="600"]<img src="https://picsum.photos/600/300" alt="Ortalanmış" width="600" height="300"> Ortalanmış ve altyazılı görsel[/caption]
<h2>Galeri</h2>
[gallery columns="3" ids="BURAYA-3-6-GÖRSEL-ID"]
<h2>Video gömme</h2>
https://www.youtube.com/watch?v=aqz-KE-bpKQ
<h2>Biçimler menüsü</h2>
<p><a class="btn btn-primary" href="#">Ana buton</a> <a class="btn btn-outline" href="#">Çerçeveli buton</a></p>
<div class="tema-kutu tema-kutu--vurgu"><p>Vurgulu kutu içeriği.</p></div>
<div class="tema-kutu tema-kutu--uyari"><p>Uyarı kutusu içeriği.</p></div>
<p style="text-align: center;">Ortalanmış paragraf.</p>
<p><span style="color: #e94560;">Renkli metin</span> ve <span style="font-size: 24px;">büyük yazı</span>.</p>
<!--nextpage-->
<h2>İkinci sayfa</h2>
<p>Sayfalı içerik (wp_link_pages) testi.</p>
```

Biçimler menüsündeki class'ları (`btn`, `tema-kutu` vb.) temanın gerçek class'larıyla değiştir.

Ek testler:
- Bir yazıyı şifre korumalı yap → `.post-password-form`.
- Bir yazıyı "öne çıkar" (sticky) → `.sticky`.
- 3 seviye iç içe yorum + yazarın kendi yorumu → `.children`, `.bypostauthor`.
- 15+ yazı → sayfalama.
- Boş arama sonucu → `search.php` "sonuç yok" durumu.
- Var olmayan URL → `404.php`.
- **WordPress Theme Unit Test** verisi: `https://github.com/WordPress/theme-test-data` adresinden `themeunittestdata.wordpress.xml` indirilir, Araçlar → İçe Aktar → WordPress ile yüklenir.
