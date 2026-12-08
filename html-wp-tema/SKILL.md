---
name: html-wp-tema
description: Statik HTML/CSS/JS tasarımını hiçbir detayı kaybetmeden orijinal, klasik bir WordPress temasına dönüştürür. Gutenberg kapalı, tam Klasik Editör dahil. Sekmeli Tema Paneli; ana sayfadaki her yazı ve görsel panelden düzenlenir. Eklentisiz SEO: meta title/description, ilk yayında bir kez üretilen düzenlenebilir JSON-LD şema, otomatik fiziksel llms.txt, panelden robots.txt ve .htaccess editörü. Hazır İletişim ve Teklif Al formları, Gelen Mesajlar ve SMTP ayarları (eklenti gerekmez). Tüm WP bileşenleri (widget, yorum, arama, sayfalama, galeri, arşiv, 404) tasarıma uyarlanır. Kullanıcı "HTML'i WordPress temasına çevir", "bu tasarımdan tema yap", "statik siteyi WordPress yap" dediğinde veya HTML klasörü verip tema istediğinde kullan.
---

# HTML tasarımını orijinal WordPress temasına dönüştürme

Bu skill bir HTML tasarımını **hiçbir detayı kaybetmeden** şu özelliklere sahip **orijinal bir klasik WordPress temasına** çevirir:
- çalışır, güvenlidir
- tam Klasik Editör'lü ve Gutenberg'siz çalışır
- profesyonel bir Tema Paneli ile yönetilir; ana sayfanın tamamı panelden düzenlenir
- WordPress'in tüm bileşenleriyle görsel olarak bütünleşir
- eklentisiz SEO (meta, şema, llms.txt, robots.txt, .htaccess) ve hazır formlar + SMTP içerir

Kullanıcı bu skill'i verdiğinde süreci yeniden anlatmaz. Aşağıdaki aşamaları **sırayla ve eksiksiz** uygula. Hiçbir aşamayı atlama ya da kısaltma. "Benzer şekilde devam eder" diyerek geçiştirme. Her dosyayı tam yaz.

## Değişmez ilkeler

1. **Görsel birebirlik.** Tema ön yüzde orijinal HTML ile piksel düzeyinde aynı görünmeli. HTML yapısı, class/id adları, öğe sırası, CSS, JS davranışı ve responsive kırılımlar aynı kalmalı. Markup'ı "iyileştirmek" için değiştirme. Sadece WordPress'in zorunlu kıldığı yerleri değiştir.
2. **Hiçbir şey kaybolmaz.** Şunların her biri envantere girer ve temada karşılığı bulunur: sayfalar, bölümler, metinler, görseller, ikonlar, SVG'ler, fontlar, videolar, animasyonlar, script'ler, formlar, meta etiketleri, favicon, JSON-LD ve dış bağımlılıklar. Envanterdeki her satır sonunda ya "✅ karşılandı" ya da gerekçesiyle "⚠️ bilinçli karar" olarak işaretlenir.
3. **Orijinal tema.** Hazır bir temanın (Astra, Hello, Underscores vb.) üzerine kurma, alt tema (child theme) yapma. Sayfa oluşturucu (Elementor, WPBakery, Divi), blok teması, FSE veya `theme.json` bağımlılığı ekleme. Temayı sıfırdan, kendi dosyalarıyla, klasik PHP teması olarak yaz.
4. **Gutenberg yok, tam Klasik Editör var.** Tema blok düzenleyiciyi yazılar, sayfalar, özel yazı türleri ve widget'lar için **tamamen kapatır** ve ön yüzdeki blok CSS'ini kaldırır. Klasik Editör'ü eklentiye gerek kalmadan **tam sürümüyle** getirir:
   - tüm TinyMCE düğmeleri açık
   - temanın tasarımından gelen "Biçimler" (Formats) menüsü
   - tablo ekleme
   - yazı tipi boyutu, renk, hizalama
   - Görsel/Metin sekmeleri
   - klasik widget ekranı

   Ayrıntı: `references/klasik-editor.md`.
5. **Profesyonel Tema Paneli.** Profesyonel temalardaki gibi, WordPress yönetim menüsünde kendi menüsü olan sekmeli bir **Tema Paneli** vardır. Müşterinin değiştirmek isteyeceği her şey kod bilmeden bu panelden yönetilir:
   - global metinler, logo, renkler, tipografi
   - iletişim bilgileri ve sosyal medya
   - header ve footer
   - her ana sayfa bölümü
   - tekrarlayan öğeler (hizmetler, ekip, referanslar, SSS)
   - kod ekleme, yedekleme ve sıfırlama

   Panel ayarların **tek doğru kaynağıdır**. Customizer'a aynı ayarları ikinci kez koyma. Ayrıntı: `references/tema-paneli.md`.
6. **WordPress bileşenleri tasarımla birleşir.** WordPress'in çıkardığı her öğe temanın kendi renk, tipografi, boşluk, buton ve form stilleriyle görünür: widget, yorum, arama, sayfalama, galeri, hizalama, tablo, şifre formu, embed, arşiv, 404 vb. Tarayıcının varsayılan görünümünde kalan tek bir WordPress öğesi bırakma. Ayrıntı: `references/wp-bilesenleri.md`.
7. **Eklentisiz çalışır.** Tema hiçbir eklenti olmadan eksiksiz çalışır: SEO, form ve SMTP eklentisine gerek kalmaz. Bir SEO eklentisi kurulursa tema kendi SEO çıktısını kapatır (çakışma olmaz).
8. **Ana sayfanın tamamı panelden düzenlenir.** Ana sayfada en tepeden en alta görünen her yazı ve her görsel (header, her bölüm, form metinleri, footer dahil) wp-admin'den değiştirilebilir. Şablonda sabit metin veya sabit `<img>` kalmaz. Menüler Görünüm > Menüler'den düzenlenir ve tema kurulurken orijinal öğeleriyle otomatik oluşturulur. Ayrıntı: `references/tema-paneli.md` §Ana sayfanın tamamı panelden düzenlenir.
9. **Eklentisiz SEO.** Ayrıntı ve tam kod: `references/seo-llms-dosyalar.md`.
   - **Ana sayfa:** Tema Paneli > SEO'da meta title, meta description ve schema (JSON-LD) alanları. Varsayılanlar orijinal HTML'den gelir.
   - **Her yazı ve sayfa:** içeriğin altında "SEO ve Şema" kutusu (meta title, meta description, şema kodu, noindex).
     - İlk yayımlamada **bir kez** otomatik dolar: title boşsa sayfanın H1'i, description boşsa içerikten üretilen metin, şema içerikten üretilir.
     - Sonraki güncellemelerde **asla yeniden üretilmez**; kullanıcının düzeltmeleri korunur. Yeniden üretim sadece kullanıcı "Şemayı yeniden oluştur" kutucuğunu işaretlerse olur.
   - **llms.txt:** site kökünde (public_html) fiziksel dosya. Her içerik yayımlandığında, güncellendiğinde veya silindiğinde otomatik yenilenir.
   - **robots.txt ve .htaccess:** Tema Paneli > SEO ve Araçlar'da düzenlenir. .htaccess her kayıttan önce yedeklenir; site 500 hatası verirse otomatik geri alınır.
10. **Hazır formlar ve SMTP.** İletişim ve Teklif Al formları tema kurulunca sayfalarıyla birlikte hazır gelir ve tasarımın form stilini kullanır. Ayrıntı ve tam kod: `references/formlar-smtp.md`.
    - Panel > Formlar: tüm etiketler, placeholder'lar, alıcılar, mesajlar, hizmet seçenekleri.
    - Her gönderim "Gelen Mesajlar"da saklanır; KVKK saklama süresi dolunca silinir.
    - Spam koruması ve AJAX ile gönderim.
    - Panel > E-posta (SMTP): sunucu, port, şifreleme, kullanıcı, şifrelenmiş şifre, gönderen; test e-postası.
11. **Güvenlik ve standart.** Şu kurallar her dosyada geçerli. Kalıplar: `references/kod-kaliplari.md`.
   - Her dinamik çıktı kaçışlanır: `esc_html`, `esc_attr`, `esc_url`, `wp_kses_post`.
   - Her form ve her panel kaydı nonce ve yetki kontrolüyle (`current_user_can`) korunur.
   - Her girdi sanitize edilir.
   - Tüm metinler çevrilebilir: `__()`, `esc_html_e()`.
   - Tüm fonksiyonlar, seçenekler ve handle'lar temanın önekini taşır.

## Çalışma klasörü

Kullanıcı bir klasör veya dosya vermediyse sor. Verdiyse şu düzeni kullan:

```
<proje>/
├── kaynak-html/          ← kullanıcının orijinal HTML tasarımı (DOKUNMA, sadece oku)
├── tema-calisma/
│   ├── envanter.md       ← Aşama 1 çıktısı (her şeyin listesi)
│   ├── envanter.json
│   ├── plan.md           ← Aşama 2 çıktısı (eşleştirme planı)
│   └── dogrulama.md      ← Aşama 9 çıktısı
└── <tema-slug>/          ← üretilen tema
```

Orijinal HTML dosyalarını asla değiştirme. Bütün çalışmayı kopyalar üzerinde yap.

## Aşama 0: Girdi ve kısa sorular

Önce kaynak klasörü incele: dosya listesi, sayfa sayısı, varlık klasörleri. Sonra **tek seferde ve sadece gerçekten gerekli** soruları sor. Cevap gelmezse parantez içindeki varsayılanı kullan:

1. Tema adı ve kısa adı (slug) ne olsun? *(varsayılan: site veya marka adından türet, ör. "Atlas" → `atlas`)*
2. Fonksiyon öneki? *(varsayılan: slug + alt çizgi, ör. `atlas_`)*
3. Blog (yazılar) kullanılacak mı? *(varsayılan: evet. Tasarımda blog yoksa bile blog, arşiv ve tekil yazı şablonları tasarım diline uygun üretilir)*
4. Formlar ne yapsın? *(varsayılan: İletişim ve Teklif Al formları hazır gelir. Tema kendi işleyicisiyle e-posta gönderir (panelden SMTP ile) ve her gönderimi Gelen Mesajlar'a kaydeder. Teklif formundaki hizmet seçenekleri tasarımdaki hizmetlerden alınır. Alıcı adresi Tema Paneli'nden ayarlanır)*
5. Tekrarlayan bloklar (hizmetler, ekip, referanslar, SSS) nasıl yönetilsin? *(varsayılan: Tema Paneli'nde sınırsız, sürükle-bırak sıralanabilir tekrarlayıcı (repeater) alanlar. Kullanıcı her öğenin kendi sayfası olsun derse özel yazı türü (CPT) kullanılır, bkz. `references/kod-kaliplari.md` §CPT)*
6. Panel ve site dili? *(varsayılan: HTML'deki `lang` değeri. Text domain slug ile aynı olur)*

Bunlar dışında soru sorma. Teknik kararları bu skill'deki kurallara göre kendin ver ve `plan.md`'ye yaz.

## Aşama 1: Envanter (hiçbir şey unutulmasın)

Envanter script'ini çalıştır:

```bash
py "<skill-klasörü>/scripts/envanter.py" "<kaynak-html-klasörü>" "<proje>/tema-calisma"
```

Windows'ta `py`, diğer sistemlerde `python3` kullan. Script yalnızca Python standart kütüphanesini kullanır.

Script `envanter.md` ve `envanter.json` üretir. İçerikleri:
- **Her HTML sayfası:** başlık, meta etiketleri, `lang`, `body` class'ları
- **Bölüm yapısı:** her sayfanın bölüm ağacı (`header`, `nav`, `section`, `footer`; id ve class'larıyla)
- **Ortak parçalar:** birden fazla sayfada aynı olan header/footer/nav blokları
- **CSS:** tüm CSS dosyaları, inline `<style>` blokları, `style=""` öznitelikleri
- **JS:** tüm JS dosyaları, inline script'ler, harici CDN bağımlılıkları (jQuery, Swiper, AOS, GSAP vb.)
- **Görsel ve medya:**
  - görseller: `img`, `srcset`, `picture/source`, CSS `url()`, `background-image`
  - SVG'ler ve ikon setleri
  - fontlar: `@font-face`, Google Fonts
  - videolar, favicon ve manifest
- **Linkler:** iç sayfa, çapa `#`, dış link, `tel:`, `mailto:`, WhatsApp
- **Formlar:** her form ve alanları (name, type, required, action)
- **Yapısal veri:** JSON-LD / schema blokları, Open Graph etiketleri
- **Metinler:** görünür metinlerin tam listesi (metin kapsamı doğrulaması için)
- **Renkler ve fontlar:** CSS'te kullanılan renkler ve font aileleri (Tema Paneli'nin renk ve tipografi sekmesi için)
- **Kırık referanslar:** dosyası olmayan varlıklar

Script'in kaçırabileceği şeyleri **elle de kontrol et** ve `envanter.md`'nin sonuna "Elle eklenenler" başlığıyla yaz:
- JS'nin çalışma anında eklediği DOM, class veya içerik (slider, sekme, akordeon, mobil menü, sayaç, modal/popup, çerez bandı)
- CSS'teki `:hover`, `:focus`, `@keyframes` animasyonları, `@media` kırılımları ve `prefers-reduced-motion`
- JS içinde geçen görsel ve dosya yolları
- Harita, video ve sosyal medya gömmeleri (iframe)
- Yazdırma stilleri (`@media print`)
- CSS değişkenleri (`--renk-ana` vb.). Bunlar Tema Paneli'ne bağlanacak.

Envanter tamamlanmadan Aşama 2'ye geçme.

## Aşama 2: Eşleştirme planı (`plan.md`)

Her HTML sayfası ve parçası için WordPress karşılığını belirle. Şablon hiyerarşisi ve karar tablosu: `references/dosya-haritasi.md`.

`plan.md` şunları içermeli:

1. **Sayfa → şablon tablosu.** Örnekler:
   - `index.html → front-page.php`
   - `hakkimizda.html → page-templates/hakkimizda.php` (`Template Name` ile)
   - `blog.html → home.php`
   - `blog-detay.html → single.php`
2. **Ortak parçalar.** `header.php`, `footer.php`, `sidebar.php` ve `template-parts/` altındaki parçalar (ör. `template-parts/front/hizmetler.php`).
3. **Tema Paneli haritası.** Her metin, görsel, link, renk ve bölüm için hangi sekmede, hangi alan türüyle yönetileceğini belirt. Alan türleri `references/tema-paneli.md` §Alan türleri'nde. Her alanın varsayılan değeri orijinal HTML'deki içeriktir. Panel en az şu sekmeleri içerir:
   - Genel
   - Header
   - Footer
   - İletişim
   - Sosyal Medya
   - Renkler ve Tipografi
   - Ana Sayfa (bölüm bölüm; her bölüm aç/kapat + sıralama). Bölüm sayısı 6'dan fazlaysa her bölüm ayrı sekmede ("Ana Sayfa › Hero" gibi). **Ana sayfadaki her metin ve görsel bir alandır**; plan.md'deki harita bunu satır satır gösterir.
   - Tasarımdaki diğer sayfaların bölümleri
   - Blog
   - SEO (ana sayfa meta title, description, schema; varsayılan paylaşım görseli; llms.txt ayarları)
   - Formlar (tanımlardan otomatik üretilen etiket, placeholder ve mesaj alanları)
   - E-posta (SMTP)
   - Kod Ekleme
   - Yedekleme
   - Sistem Bilgisi

   Ayrıca ayrı alt menü sayfası olarak **SEO ve Araçlar** bulunur: llms.txt, robots.txt, .htaccess, toplu SEO, e-posta testi.
4. **Sayfa içeriği haritası.** Hangi bölümlerin Klasik Editör'deki sayfa içeriğinden (`the_content()`) geleceği. İç sayfalarda uzun ve sayfaya özel metinler editöre, tasarımın yapısal bölümleri panele gider. **Ana sayfada her şey paneldedir** (uzun metinler `editor` alanı olur). Her iç sayfanın orijinal `<title>`, meta description ve JSON-LD'si, sayfa oluşturulurken o sayfanın SEO alanlarına yazılır (`tema_required_pages()` 4. öğesi).
5. **Varlık planı.** Hangi CSS ve JS'nin hangi sırayla, hangi bağımlılıkla ve hangi sayfada yükleneceği.
6. **WordPress bileşen planı.** `references/wp-bilesenleri.md`'deki her bileşenin hangi tasarım öğesinden stil alacağı. Örnekler:
   - "widget başlığı = tasarımdaki `.section-title` öğesinin küçük sürümü"
   - "yorum formu = iletişim formu stili"
   - "sayfalama = tasarımdaki buton stili"
7. **Bilinçli kararlar.** Orijinalden farklı olacak her şey ve gerekçesi.

## Aşama 3: Tema iskeleti

`references/dosya-haritasi.md` §İskelet'teki yapıyı oluştur:

```
<tema-slug>/
├── style.css               ← tema başlığı
├── functions.php           ← sadece sabitler ve require'lar; mantık inc/ altında
├── screenshot.png          ← 1200×900, tasarımın ana sayfa görünümü
├── readme.txt  KURULUM.md
├── index.php  header.php  footer.php  sidebar.php
├── front-page.php  home.php  page.php  single.php
├── archive.php  search.php  404.php  comments.php  searchform.php
├── page-templates/         ← "Template Name" ile sayfa şablonları
├── template-parts/
│   ├── front/              ← ana sayfa bölümleri (panelden aç/kapat + sırala)
│   ├── content.php  content-single.php  content-page.php  content-none.php
│   └── page-hero.php       ← tüm iç sayfaların ortak başlık alanı
├── inc/
│   ├── setup.php           ← theme supports, menüler, görsel boyutları, sidebar'lar
│   ├── enqueue.php         ← tüm ön yüz CSS/JS yüklemeleri
│   ├── classic-editor.php  ← Gutenberg'i kapatma + tam Klasik Editör
│   ├── options.php         ← <prefix>_opt() okuma yardımcısı + varsayılanlar
│   ├── template-tags.php   ← yardımcı çıktı fonksiyonları
│   ├── nav-walker.php      ← orijinal menü markup'ı
│   ├── dynamic-css.php     ← panel renk/tipografi → CSS değişkenleri
│   ├── form-definitions.php ← hazır form tanımları + Formlar/SMTP panel alanları
│   ├── forms.php           ← formlar, kısa kod, işleyici, Gelen Mesajlar
│   ├── smtp.php            ← SMTP ve gönderen ayarları
│   ├── seo.php             ← meta title/description, OG, noindex, JSON-LD, ilk yayın üretimi, favicon
│   ├── llms.php            ← site kökünde otomatik llms.txt
│   ├── cleanup.php         ← gereksiz head çıktıları, güvenlik sertleştirme
│   └── admin/
│       ├── panel.php       ← menü, sekmeler, sayfa çizimi
│       ├── fields.php      ← alan türlerinin çizimi
│       ├── sanitize.php    ← alan türüne göre temizleme
│       ├── config.php      ← TÜM sekmelerin ve alanların tanımı (tek dizi)
│       ├── import-export.php ← JSON dışa/içe aktarma, sıfırlama
│       ├── system-info.php ← sistem bilgisi sekmesi, demo sayfaları, varsayılan menüler
│       ├── seo-box.php     ← yazı/sayfa altındaki "SEO ve Şema" kutusu
│       └── araclar.php     ← SEO ve Araçlar: llms.txt, robots.txt, .htaccess, toplu SEO, e-posta testi
├── assets/
│   ├── css/  js/  images/  fonts/  icons/  vendor/
│   ├── css/wp-bilesenleri.css   ← WordPress bileşen stilleri
│   ├── js/forms.js         ← formların AJAX gönderimi
│   └── admin/
│       ├── panel.css       ← Tema Paneli arayüzü
│       ├── panel.js        ← sekmeler, medya seçici, renk seçici, repeater, sıralama, karakter sayacı
│       ├── seo-box.js      ← SEO kutusu: sayaçlar, Google önizlemesi, JSON editörü
│       └── editor-buttons.js ← (gerekirse) özel TinyMCE düğmeleri
├── assets/vendor/tinymce/table/plugin.min.js ← Klasik Editör tablo eklentisi
├── editor-style.css        ← editörde içeriğin ön yüzle aynı görünmesi
└── languages/<slug>.pot
```

Orijinal varlık klasör yapısını `assets/` altında **aynı göreli düzenle** koru. Böylece CSS içindeki `url(../images/...)` yolları değişmeden çalışır. Klasör yapısını değiştirmek zorunda kalırsan CSS'teki her `url()`'yi güncelle ve doğrulamada kontrol et.

## Aşama 4: Dönüştürme kuralları

Her sayfayı ve parçayı aşağıdaki kurallarla dönüştür. Kod örnekleri: `references/kod-kaliplari.md`.

### 4.1 Head ve body
- `<!DOCTYPE html>`, `<html <?php language_attributes(); ?>>`, `<meta charset="<?php bloginfo('charset'); ?>">` ve viewport etiketi bulunur.
- Sabit `<title>` etiketi kaldırılır, yerine `add_theme_support('title-tag')` kullanılır.
- Sabit `<link rel="stylesheet">` ve `<script>` etiketleri kaldırılır. Hepsi `inc/enqueue.php` içinden yüklenir.
- Zorunlu çağrılar:
  - `wp_head()`: `</head>`'den hemen önce
  - `body_class()`: `<body>` etiketinde. Orijinal body class'ları `body_class` filtresiyle eklenir.
  - `wp_body_open()`: `<body>`'den hemen sonra
  - `wp_footer()`: `</body>`'den hemen önce
- Meta description ve OG etiketleri sabit yazılmaz. `inc/seo.php` üretir: ana sayfada Tema Paneli > SEO'dan, içeriklerde "SEO ve Şema" kutusundan. Orijinal `<title>` ve meta description, `seo_home_title` / `seo_home_desc` varsayılanlarına taşınır. **Yalnızca bir SEO eklentisi etkin değilse** çıkar.
- Favicon: WordPress'in Site Simgesi (`site_icon`) ayarlıysa o kullanılır. Değilse panelde yüklenen veya temadaki orijinal favicon çıkar.
- JSON-LD: ana sayfadaki orijinal JSON-LD, Tema Paneli > SEO > `seo_home_schema` varsayılanına **olduğu gibi** taşınır (birden fazlaysa tek `@graph`). Organization ve WebSite düğümlerine `{site_url}/#organization` ve `{site_url}/#website` @id'leri eklenir. Orijinalde yoksa orijinal iletişim bilgileriyle LocalBusiness + WebSite yazılır. İç sayfalardaki orijinal JSON-LD, o sayfanın `_tema_schema` başlangıç değeri olur (sayfalar oluşturulurken yazılır, `_tema_seo_init` işaretlenir).
- Panel > Kod Ekleme'deki head ve body kodları (Analytics, Pixel vb.) uygun kancalarla basılır. Bu alana sadece `unfiltered_html` yetkisi olan kullanıcı kayıt yapabilir.

### 4.2 Varlıklar
- **CSS/JS yükleme:** her dosya `wp_enqueue_style/script` ile, `filemtime()` tabanlı sürümle ve doğru bağımlılık sırasıyla yüklenir.
- **JS yerleşimi:** dosyalar footer'da yüklenir (`in_footer => true`). Uygun olanlar `strategy => 'defer'` ile yüklenir.
- **CDN kütüphaneleri:** varsayılan olarak yerel kopyası indirilip `assets/vendor/` altına konur (performans, KVKK, kalıcılık). İndirilemiyorsa CDN'den sabit sürümle enqueue edilir ve bu karar `plan.md`'ye yazılır.
- **jQuery:** orijinal kod jQuery kullanıyorsa WordPress'in jQuery'si bağımlılık olarak kullanılır, ayrı bir kopya yüklenmez. `$` kullanan kod `jQuery(function($){ ... });` ile sarılır.
- **Inline `<script>`:** `assets/js/` altında bir dosyaya taşınır. PHP'den veri gerekiyorsa `wp_localize_script` veya `wp_add_inline_script` kullanılır.
- **Inline `<style>`:** ilgili CSS dosyasına taşınır. Panelden gelen dinamik değerler (renkler, fontlar) `inc/dynamic-css.php` ile **CSS değişkenleri** olarak `wp_add_inline_style` üzerinden basılır.
  - Orijinal CSS sabit renk kullanıyorsa: ana renkleri `var(--<prefix>-renk-ana, #orijinal)` biçimine çevir. Varsayılan değer orijinal renktir, böylece görünüm değişmez.
- **Google Fonts:** tercihen yerel `@font-face` kullanılır (KVKK). Değilse `wp_enqueue_style` ile yüklenir; `preconnect` `wp_resource_hints` filtresiyle eklenir.
- **Görseller:**
  - Tasarım görselleri (arka plan, ikon, dekor) temada kalır: `get_theme_file_uri('assets/images/...')`.
  - İçerik görselleri panelde medya alanı ya da öne çıkan görsel olur. Varsayılan değer temadaki orijinal görseldir.
  - Her `<img>`'de `width`, `height` ve `alt` korunur. İlk ekran dışındakilere `loading="lazy"` eklenir.
  - Medya kütüphanesinden gelen görseller `wp_get_attachment_image()` ile basılır (srcset otomatik gelir).
- **Blok CSS'i:** ön yüzde `wp-block-library`, `wp-block-library-theme`, `global-styles` ve `classic-theme-styles` kaldırılır (bkz. `references/klasik-editor.md`).

### 4.3 Linkler ve menüler
- **İç linkler:** `home_url('/')`, `get_permalink()` veya menü kullanılır. Temada hiçbir `.html` linki kalmaz.
- **Çapa linkleri** (ör. `#hizmetler`): ana sayfada `#hizmetler`, diğer sayfalarda `home_url('/#hizmetler')`.
- **Navigasyon:** `wp_nav_menu()` + `inc/nav-walker.php`. Walker şunları birebir üretir: orijinal `ul/li/a` class'ları, alt menü yapısı, dropdown class'ları ve aktif öğe class'ı (ör. `.active`).
- **Menü fallback'i:** menü atanmamışsa orijinal menü sabit linklerle basılır. Böylece site kurulumun ilk anında bozuk görünmez.
- **İletişim linkleri:** `tel:`, `mailto:` ve WhatsApp linkleri Tema Paneli > İletişim'deki değerlerden üretilir.

### 4.4 Metinler ve içerik
- Her görünür metin şu üç kaynaktan birinden gelir; hiçbir metin kaybolmaz ve doğrulama script'i bunu kontrol eder:
  - Tema Paneli alanı (varsayılanı orijinal metin)
  - çevrilebilir sabit: `esc_html_e( 'Metin', 'slug' )`
  - Klasik Editör'deki sayfa içeriği
- Panel değerleri her zaman `<prefix>_opt( 'anahtar' )` yardımcısıyla okunur. Değer boşsa varsayılan döner (bkz. `references/tema-paneli.md` §Okuma).
- Ana sayfa bölümleri `template-parts/front/` altında ayrı dosyalardır. `front-page.php` bunları panelde belirlenen **sırayla** ve sadece **etkin** olanları çağırır.
- **Ana sayfada sabit içerik yok:** `front-page.php` ve `template-parts/front/*.php` içinde görünür her metin `tema_opt()`'tan, her görsel `tema_img()` / `tema_img_url()`'den gelir. Burada `esc_html_e( 'Sabit' )`, sabit `<img src>` veya `get_theme_file_uri()` ile görsel kullanılmaz. Tekrarlayan her öğe bir repeater'dır. Ayrıntı: `references/tema-paneli.md` §Ana sayfanın tamamı panelden düzenlenir.
- Sayfa içeriğine taşınan bölümler için tema etkinleştirildiğinde sayfaları otomatik oluşturan bir kurulum fonksiyonu yaz. Fonksiyon `after_switch_theme` kancasına bağlanır, sadece sayfa yoksa oluşturur ve mevcut içeriğe asla dokunmaz. Ayrıca Tema Paneli > Sistem Bilgisi sekmesinde "Demo sayfalarını oluştur" düğmesi bulunur.

### 4.5 Formlar
`references/formlar-smtp.md` dosyasını **eksiksiz** uygula. Özet:
- Envanterdeki her form bir form tanımına eşlenir: İletişim → `iletisim`, teklif/randevu → `teklif`. Alan anahtarları orijinal `name` değerleri, etiket ve placeholder varsayılanları orijinal metinlerdir.
- Tasarımda form varsa orijinal markup ve class'lar korunur; metinler ve gizli alanlar yardımcı fonksiyonlarla basılır. Tasarımda Teklif Al formu yoksa tasarımın input, buton ve uyarı class'larıyla üretilir.
- "İletişim" ve "Teklif Al" sayfaları tema kurulunca oluşturulur. Formlar `[tema_form id="..."]` kısa koduyla her yere eklenebilir.
- İşleyici:
  - nonce, bal küpü, 3 sn kontrolü ve IP hız sınırı
  - türe göre doğrulama
  - Gelen Mesajlar'a kayıt
  - HTML e-posta ve Reply-To
  - isteğe bağlı otomatik yanıt
  - AJAX ve JS'siz gönderim
- KVKK onay kutusu ve aydınlatma metni linki: sayfa panelden seçilir.
- SMTP: Tema Paneli > E-posta (SMTP). Test: SEO ve Araçlar > E-posta testi.
- Arama formları `searchform.php` + `get_search_form()` ile.

### 4.6 JS davranışları
- Slider, sekme, akordeon, mobil menü, modal, sayaç ve kaydırma animasyonları birebir çalışmalı.
- Yönetici çubuğu (admin bar) sabit header'ı kaydırmamalı. `body.admin-bar` için `top` düzeltmesi ekle; 782px altı kırılımı da dahil.
- Dinamik WordPress içeriği (menü, widget, repeater öğeleri) JS'nin beklediği seçicileri üretmeli. JS bir class arıyorsa şablon o class'ı üretir.
- Panelden gelen JS ayarları (slider hızı, otomatik oynatma vb.) `wp_localize_script` ile JS'e aktarılır.

## Aşama 5: WordPress dinamik şablonları

Tasarımda olmasa bile şu şablonları **tasarım dilinde** üret:
- `home.php` ve `archive.php`: yazı listesi kartları tasarımdaki kart stilinden
- `single.php`: yazı detayı + yazar + tarih + kategori/etiket + önceki/sonraki + yorumlar
- `page.php`
- `search.php`: sonuç olmayan durum dahil
- `404.php`: tasarım diliyle, arama formu ve ana sayfa butonuyla
- `comments.php`
- `sidebar.php`

Blog listesi düzeni (grid/liste, sütun sayısı, sidebar sağda/solda/yok, özet uzunluğu) Tema Paneli > Blog'dan yönetilir.

Tasarımda sayfa başlığı/banner (page hero), içerik kartı, buton, form ve tipografi öğeleri varsa yeni şablonlarda bunları kullan. Yeni bir görsel dil uydurma, tasarımdaki mevcut öğeleri yeniden kullan.

## Aşama 6: Gutenberg'i kapat, tam Klasik Editör'ü kur

`references/klasik-editor.md` dosyasını **eksiksiz** uygula ve `inc/classic-editor.php`'ye yaz:
- **Blok düzenleyiciyi kapat:**
  - yazılar, sayfalar ve tüm yazı türleri: `use_block_editor_for_post`, `use_block_editor_for_post_type` → `false`
  - widget ekranı: `use_widgets_block_editor`, `gutenberg_use_widgets_block_editor` → `false`
  - blok desenleri ve blok dizini kaldırılır
- **Ön yüz:** blok CSS'leri ve global styles kaldırılır. SVG duotone filtreleri kaldırılır.
- **Tam TinyMCE:**
  - ikinci düğme satırı her zaman açık
  - tüm düğmeler: biçim, kalın, italik, altı çizili, üstü çizili, liste, alıntı, hizalama (4 yön), link/link kaldır, yatay çizgi, yazı rengi, arka plan rengi, yazı tipi boyutu, yapıştırma temizleme, özel karakter, girinti, geri al/yinele, tablo, tam ekran
- **"Biçimler" menüsü:** temanın tasarımından gelen stiller (buton, vurgulu kutu, uyarı kutusu, büyük başlık, renkli metin vb.).
- **Renk paleti:** tasarımın renkleri.
- **Yazı tipi boyutları:** tasarımın tipografi ölçeği.
- **Tablo düğmesi:** TinyMCE 4 table eklentisi `assets/vendor/tinymce/table/` altında. Sürüm WordPress'in içindeki TinyMCE sürümüyle (4.9.x) eşleşmeli.
- **Metin sekmesi (Quicktags)** ve medya ekleme korunur.
- **Editör görünümü:** `add_editor_style()` ile editörde içerik ön yüzle aynı fontta ve renkte görünür.

Kontrol: yeni yazı, yeni sayfa, CPT düzenleme ve Görünüm > Bileşenler ekranları açıldığında hiçbir blok arayüzü görünmemeli.

## Aşama 7: Profesyonel Tema Paneli

`references/tema-paneli.md` dosyasını **eksiksiz** uygula. Özet:

- **Menü:** WordPress yönetim menüsünde temanın adıyla üst düzey bir menü ve ikon. Alt menüleri: Tema Ayarları, Yedekleme, Sistem Bilgisi. Tema etkinleştirilince panele yönlendiren bir hoş geldin bildirimi gösterilir.
- **Arayüz:** sol dikey sekmeler, sağda alan grupları, üstte tema logosu ve sürümü, sabit "Değişiklikleri Kaydet" çubuğu, kaydedildi bildirimi, kaydedilmemiş değişiklik uyarısı. Tasarım temiz ve WordPress yönetim arayüzüyle uyumlu olmalı; mobilde de kullanılabilmeli.
- **Mimari:** tüm alanlar tek bir yapılandırma dizisinde (`inc/admin/config.php`) tanımlanır. Panel bu diziden otomatik çizilir. Değerler tek bir seçenekte (`<prefix>_options`) saklanır ve Settings API ile kaydedilir. Nonce ve `manage_options` yetkisi kontrol edilir; her alan türüne özel sanitize uygulanır.
- **Alan türleri:** text, textarea, editor (wp_editor, klasik), url, email, tel, number, range, select, radio, checkbox, switch (aç/kapat), color (wp-color-picker), image (wp.media), gallery, icon (tasarımdaki ikon setinden seçim), font (tasarımdaki fontlar + sistem fontları), page-select, menu-select, code (wp.codeEditor), repeater (sürükle-bırak sıralanabilir, çoğaltılabilir alt alanlar), sortable (bölüm sırası).
- **Sekmeler:** Aşama 2'deki Tema Paneli haritasının tamamı.
- **Yedekleme:** tüm ayarları JSON olarak dışa aktarma, JSON'dan içe aktarma (doğrulama ve sanitize ile), tek sekmeyi veya tümünü varsayılana sıfırlama (onay penceresiyle).
- **Sistem Bilgisi:** WordPress, PHP ve tema sürümü, etkin eklentiler, bellek limiti, kalıcı bağlantı yapısı, gerekli sayfaların durumu, menü atamaları ve "Demo sayfalarını oluştur" düğmesi.
- **Panel varlıkları** sadece panel sayfasında yüklenir. Hook adı kontrol edilir; panel CSS/JS'i başka yönetim sayfalarına sızmaz.
- **Ek alan türleri:** `password` (şifrelenmiş saklanır, ekrana basılmaz, dışa aktarılmaz) ve `code` için `json` modu (geçersiz JSON kaydedilmez).
- **SEO ve Araçlar** alt menüsü ile yazı/sayfa ekranındaki **SEO ve Şema** kutusu: `references/seo-llms-dosyalar.md` (Aşama 7.1).

### 7.1 SEO, llms.txt, robots.txt, .htaccess
`references/seo-llms-dosyalar.md` dosyasını **eksiksiz** uygula: `inc/seo.php`, `inc/llms.php`, `inc/admin/seo-box.php`, `inc/admin/araclar.php`, `assets/admin/seo-box.js`. Panelin `seo` sekmesi `tema-paneli.md` §config'tedir.

### 7.2 Formlar ve SMTP
`references/formlar-smtp.md` dosyasını **eksiksiz** uygula: `inc/form-definitions.php`, `inc/forms.php`, `inc/smtp.php`, `assets/js/forms.js`. Panelin `formlar` ve `smtp` sekmeleri bu tanımlardan otomatik üretilir.

## Aşama 8: WordPress bileşenlerini tasarımla birleştir

`references/wp-bilesenleri.md` dosyasındaki **tam listeyi** uygula. Her bileşen için tasarımdaki en yakın öğenin stilini kullan ve `assets/css/wp-bilesenleri.css` içine yaz. Özet:

- **Sidebar ve widget'lar:** `register_sidebar` ile tasarım diline uygun `before_widget`/`before_title` markup'ı. Tüm çekirdek klasik widget'lar stillenir: son yazılar, kategoriler, arşivler, etiket bulutu, arama, takvim, sayfalar, meta, son yorumlar, RSS, özel HTML, metin, görsel, galeri, video, ses, menü. Footer widget alanları tasarımdaki footer sütunlarıyla eşleşir. Footer sütun sayısı panelden seçilir.
- **İçerik (`.entry-content`):** h1–h6, paragraf, listeler (iç içe dahil), blockquote, `pre/code`, tablo, `hr`, `dl`, `mark`, `abbr`, `sup/sub`, satır içi linkler. Ayrıca Klasik Editör'ün ürettiği her şey: renkli metin `span`'leri, hizalı paragraflar, tablolar, "Biçimler" menüsündeki stiller.
- **WordPress class'ları:** `alignleft/alignright/aligncenter/alignnone`, `wp-caption`, `wp-caption-text`, `gallery` + `gallery-columns-1…9`, `gallery-caption`, `sticky`, `bypostauthor`, `screen-reader-text`, `wp-smiley`, `size-*`, `attachment-*`, `wp-post-image`, `wp-video`, `wp-audio-shortcode`, `wp-playlist`.
- **Yorumlar:** yorum listesi, iç içe yanıtlar, yazar rozeti, yorum formu (tasarımdaki form stiliyle), "yanıtla" linki, onay bekleyen yorum, yorum sayfalama.
- **Sayfalama:** `the_posts_pagination`, `wp_link_pages`, yorum sayfalama, önceki/sonraki yazı.
- **Diğer:** şifre korumalı içerik formu, arama formu, embed/oEmbed (responsive), yönetici çubuğu uyumu, `:focus-visible` stilleri, `skip-link`.
- **Eski içerik:** `wp-block-*` class'ları için temel uyum. Klasik Editör'e geçmeden önce yazılmış eski blok içeriği bozuk görünmesin.

## Aşama 9: Doğrulama (atlanamaz)

### 9.1 Otomatik doğrulama
```bash
py "<skill-klasörü>/scripts/dogrula.py" "<proje>/tema-calisma/envanter.json" "<proje>/<tema-slug>" "<proje>/tema-calisma/dogrulama.md" --anasayfa=index.html
```
`--anasayfa`: ana sayfaya karşılık gelen orijinal HTML dosyası (varsayılan `index.html`).
Script şunları kontrol eder ve rapor üretir:
- **Varlıklar:** envanterdeki her varlık temada mevcut mu, CSS `url()` yolları çözülüyor mu
- **Kapsam:**
  - orijinal class/id'lerin temadaki kapsamı (eksik class listesi)
  - orijinal görünür metinlerin temadaki kapsamı (eksik metin listesi)
- **Kalıntılar:** kalan `.html` linkleri, sabit `<link rel="stylesheet">` ve `<script src>` etiketleri
- **Zorunlu çağrılar:** `wp_head()`, `wp_footer()`, `body_class()`, `wp_body_open()`, `language_attributes()`, `style.css` başlığı, `screenshot.png`
- **Gutenberg:** blok düzenleyiciyi kapatan filtreler mevcut mu, blok CSS'i kaldırılıyor mu
- **Tema Paneli:** panel dosyaları, nonce, yetki kontrolü, sanitize, içe/dışa aktarma mevcut mu
- **Kod kalitesi:** kaçışlanmamış olası `echo $...` çıktıları, `?>` ile biten dosyalar, öneksiz fonksiyonlar, text domain tutarlılığı
- **Bileşenler:** `references/wp-bilesenleri.md` listesindeki class'ların `wp-bilesenleri.css` içindeki kapsamı
- **Ana sayfa düzenlenebilirliği:**
  - ana sayfa parçalarında sabit metin, sabit `<img>` veya `get_theme_file_uri()` görseli var mı
  - ana sayfanın her metni ve görseli panel varsayılanlarında mı
- **SEO, formlar, SMTP:**
  - gerekli dosyalar ve kancalar (`wp_after_insert_post`, `pre_get_document_title`, `JSON_HEX_TAG`, `phpmailer_init`, `llms.txt`, robots/.htaccess işleyicileri)
  - panelde `seo_home_*`, `smtp_*` alanları

Rapordaki her **HATA** düzeltilir ve script tekrar çalıştırılır. **UYARI**lar tek tek incelenir; bilinçli kararsa gerekçesi `plan.md`'ye yazılır. Hata kalmayana kadar devam et.

**Bilinçli istisnalar:** Bazı farklar kaçınılmazdır. Örneğin `© 2026` metni temada `© {yil}` olarak dinamikleşir; inline script'in eklediği bir class JS dosyasına taşınır. Bunları `tema-calisma/istisnalar.txt` dosyasına **gerekçesiyle** yaz:

```
metin: © 2026 Pati Dünyası | yıl dinamik: © {yil} Pati Dünyası (Tema Paneli > Footer)
class: is-ready | inline script assets/js/main.js içine taşındı
varlik: images/eski-banner.jpg | tasarımda hiçbir yerde kullanılmıyor
secici: .widget_rss | müşteri RSS widget'ı kullanmayacak (plan.md §bilinçli kararlar)
```

Türler: `metin`, `oznitelik`, `class`, `id`, `varlik`, `secici`. Gerekçesi olmayan satır HATA sayılır. İstisnaları **hata saklamak için kullanma**: sadece gerçekten bilinçli kararlar içindir ve raporda ayrı listelenir.

PHP kuruluysa her dosya için `php -l` çalıştır. Değilse PHP sözdizimini elle dikkatle gözden geçir: açılış/kapanış etiketleri, noktalı virgüller, parantez eşleşmesi. PHP'nin kurulu olmadığını raporda belirt.

### 9.2 Görsel ve işlevsel doğrulama
Bir tarayıcı aracı ve çalışan bir WordPress kurulumu (yerel veya test sunucusu) varsa:
- Orijinal HTML sayfasını ve temadaki karşılığını **375px, 768px ve 1440px** genişliklerinde yan yana karşılaştır.
- Etkileşimleri dene: mobil menü, dropdown, slider, sekme, akordeon, modal, form gönderimi (başarı ve hata), çapa kaydırma.
- **Tema Paneli'ni dene:**
  - her sekmede bir değer değiştir, kaydet, ön yüzde gör
  - repeater'a öğe ekle, sil, sırala
  - bölümleri aç/kapat ve yeniden sırala
  - dışa aktar → sıfırla → içe aktar ve değerlerin geri geldiğini gör
- **Klasik Editör'ü dene:** yeni yazı, yeni sayfa ve widget ekranında blok arayüzü yok. Tüm düğmeler, Biçimler menüsü ve tablo düğmesi çalışıyor.
- **Ana sayfayı dene:** her bölümde bir metni ve bir görseli panelden değiştir ve ön yüzde gör. Sayfada değiştirilemeyen metin veya görsel kalmamalı.
- **SEO'yu dene:**
  - yeni yazıyı taslak kaydet: şema yok
  - yayımla: title (H1), description ve şema dolu
  - şemayı elle değiştir ve güncelle: değişiklik korunuyor
  - kaynakta `<title>`, description ve JSON-LD doğru
  - `/llms.txt` yeni yazıyı içeriyor
  - robots.txt ve .htaccess kaydı ve yedekten geri yükleme çalışıyor
- **Formları dene:** İletişim ve Teklif Al gönderimi (başarı ve hata), Gelen Mesajlar kaydı, SMTP test e-postası.
- Konsol hatası kalmamalı; ön yüzde de panelde de.

WordPress kurulumu yoksa bunu kullanıcıya açıkça söyle ve `KURULUM.md`'deki test listesini teslim et. Görsel doğrulama yapılmış gibi davranma.

### 9.3 Bileşen test sayfası
`references/wp-bilesenleri.md` §Test içeriği'ndeki HTML'i "Bileşen Testi" sayfası olarak `KURULUM.md`'ye ekle. Bu sayfa her tipografi öğesini, hizalamayı, galeriyi ve tabloyu tek ekranda gösterir. WordPress'in resmi **Theme Unit Test** verisinin (`themeunittestdata.wordpress.xml`) içe aktarılarak da test edilebileceğini yaz.

### 9.4 Envanter kapanışı
`envanter.md`'deki her satırı ✅ ya da gerekçesiyle ⚠️ olarak işaretle. İşaretlenmemiş satır kalmamalı. Son kontrol için `references/kontrol-listesi.md`'yi baştan sona uygula.

## Aşama 10: Teslim

1. Tema klasörünü `<tema-slug>.zip` olarak paketle. Zip'in kökünde `<tema-slug>/` klasörü olmalı.
2. `<tema-slug>/KURULUM.md` dosyasını yaz:
   - temayı yükleme ve etkinleştirme
   - otomatik oluşturulan sayfalar ve şablonları
   - Ayarlar → Okuma: statik ana sayfa ve yazılar sayfası
   - menüleri oluşturup konumlara atama
   - Tema Paneli: her sekmenin ne işe yaradığı (ekran ekran)
   - widget alanları ve önerilen yerleşim
   - Formlar: alıcı adresleri, SMTP ayarı ve test e-postası, Gelen Mesajlar, saklama süresi, önbellek eklentisi notu
   - SEO: ana sayfa SEO sekmesi, içeriklerdeki "SEO ve Şema" kutusu (ilk yayında bir kez dolduğu), toplu SEO aracı, llms.txt, robots.txt ve .htaccess (yedek/geri alma)
   - Bileşen Testi sayfasının oluşturulması
   - kalıcı bağlantı (permalink) ayarı
   - ayarların yedeklenmesi ve taşınması
3. Kullanıcıya kısa bir özet ver:
   - üretilen dosya sayısı
   - envanter kapsamı (ör. "312/312 öğe ✅, 3 bilinçli karar")
   - Tema Paneli'ndeki sekme ve alan sayısı
   - doğrulama sonucu
   - yapılamayan veya test edilemeyen her şey, açıkça

## Kaçınılacaklar

- Markup'ı veya class adlarını "temizlemek" için değiştirmek
- Sayfa oluşturucu, blok teması, `theme.json` tabanlı FSE, alt tema veya herhangi bir Gutenberg özelliği kullanmak
- Aynı ayarı hem panele hem Customizer'a koymak
- CSS/JS'yi `header.php`'ye sabit etiketle yazmak
- Orijinal metinleri özetlemek, kısaltmak veya "lorem ipsum" ile değiştirmek
- Bir görseli, ikonu veya fontu "benzeriyle" değiştirmek
- Kaçışsız çıktı (ör. `echo $opt['x']`)
- Panel kaydında nonce, yetki veya sanitize atlamak
- Ana sayfa parçalarına sabit metin veya sabit görsel yazmak
- İçerik güncellenirken SEO alanlarını veya şemayı yeniden üretmek (sadece ilk yayında, bir kez)
- .htaccess'i yedeksiz yazmak
- SMTP şifresini düz metin saklamak, panelde göstermek veya dışa aktarmaya koymak
- Doğrulama yapmadan "tamamlandı" demek
- Test edilmeyen bir şeyi test edilmiş gibi raporlamak

## Referans dosyaları

- `references/dosya-haritasi.md`: şablon hiyerarşisi, HTML → WP eşleştirme kararları, iskelet
- `references/kod-kaliplari.md`: setup, enqueue, walker, sidebar, form, yorum, dinamik CSS, schema, CPT kod kalıpları
- `references/klasik-editor.md`: Gutenberg'i kapatma ve tam Klasik Editör kodu
- `references/tema-paneli.md`: Tema Paneli mimarisi, alan türleri, config yapısı ve tam kodu
- `references/wp-bilesenleri.md`: stillenecek tüm WordPress bileşenleri ve class'ları, bileşen test içeriği
- `references/seo-llms-dosyalar.md`: SEO kutusu, ilk yayında bir kez şema, ana sayfa SEO, llms.txt, robots.txt, .htaccess, toplu SEO (tam kod)
- `references/formlar-smtp.md`: hazır İletişim/Teklif Al formları, Gelen Mesajlar, AJAX, SMTP (tam kod)
- `references/kontrol-listesi.md`: teslim öncesi son kontrol listesi
- `scripts/envanter.py`: kaynak HTML envanteri
- `scripts/dogrula.py`: temanın envantere göre doğrulanması
