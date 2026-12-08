# Teslim öncesi son kontrol listesi

Her maddeyi tek tek kontrol et. Kontrol edilemeyen maddeyi (ör. WordPress kurulumu yoksa görsel testler) teslim özetinde **açıkça "test edilmedi"** olarak belirt.

## A. Envanter ve birebirlik
- [ ] `envanter.md`'deki her satır ✅ veya gerekçeli ⚠️
- [ ] `dogrula.py` raporunda HATA yok; her UYARI incelendi
- [ ] Orijinaldeki her sayfanın WordPress karşılığı var (`plan.md` sayfa tablosu)
- [ ] Orijinaldeki her bölüm aynı sırada ve aynı markup'la
- [ ] Hiçbir metin, görsel, ikon, font, SVG, video eksik değil
- [ ] Tüm `@media` kırılımları, hover/focus durumları, animasyonlar çalışıyor
- [ ] Slider, sekme, akordeon, modal, mobil menü, sayaç, çapa kaydırma çalışıyor
- [ ] Hiçbir `.html` linki kalmadı; tüm iç linkler WordPress fonksiyonlarıyla
- [ ] Favicon, JSON-LD ve OG bilgileri korunmuş

## B. Tema yapısı
- [ ] `style.css` başlığı eksiksiz (Theme Name, Version, Text Domain, Requires PHP, License)
- [ ] `screenshot.png` 1200×900
- [ ] `index.php`, `header.php`, `footer.php`, `front-page.php`, `home.php`, `page.php`, `single.php`, `archive.php`, `search.php`, `404.php`, `comments.php`, `searchform.php`, `sidebar.php` mevcut
- [ ] `functions.php` sadece require'lar içeriyor
- [ ] Hiçbir PHP dosyası `?>` ile bitmiyor
- [ ] Tüm fonksiyonlar, sabitler, seçenekler, handle'lar önekli
- [ ] Tüm metinler çevrilebilir ve text domain tutarlı
- [ ] `languages/<slug>.pot` mevcut
- [ ] Varsa `php -l` tüm dosyalarda temiz; yoksa elle sözdizimi kontrolü yapıldı ve raporda belirtildi

## C. Güvenlik
- [ ] Her dinamik çıktı kaçışlı (`esc_html`, `esc_attr`, `esc_url`, `wp_kses_post`)
- [ ] Her form nonce + sanitize + honeypot ile korumalı
- [ ] Panel kaydı `manage_options` yetkisi ve Settings API nonce'u ile
- [ ] Kod ekleme alanları sadece `unfiltered_html` yetkisiyle kaydediliyor
- [ ] İçe aktarma: dosya boyutu sınırı, JSON doğrulama, tema adı kontrolü, sanitize
- [ ] Yönlendirmeler `wp_safe_redirect` + `wp_validate_redirect` ile

## D. Gutenberg yok, tam Klasik Editör
- [ ] Yazı, sayfa, CPT ve widget ekranlarında blok arayüzü yok
- [ ] Görünüm menüsünde Desenler / blok ekranları yok
- [ ] İki satır TinyMCE düğmesi açık; Biçimler, renk, boyut, tablo çalışıyor
- [ ] Tablo eklentisi dosyası mevcut ve TinyMCE 4.9.x ile uyumlu (yoksa düğme kaldırıldı)
- [ ] Editör içeriği ön yüzle aynı görünüyor (`editor-style.css`)
- [ ] Ön yüz kaynağında `wp-block-library` ve `global-styles` yok

## E. Tema Paneli
- [ ] `tema-paneli.md` §Panel kontrol listesi'nin tamamı
- [ ] `plan.md`'deki panel haritasındaki her alan config'te var
- [ ] Her alanın varsayılanı orijinal içerik; tema kurulur kurulmaz site orijinalle aynı
- [ ] Panelde yapılan her değişiklik ön yüze yansıyor

## F. WordPress bileşenleri
- [ ] `wp-bilesenleri.md` zorunlu seçicilerinin hepsi stillenmiş (`dogrula.py`)
- [ ] `wp-bilesenleri.css` içinde "tasarımın … stili" yorumu kalmadı
- [ ] Bileşen Testi sayfası tasarım diliyle eksiksiz görünüyor
- [ ] Sidebar ve tüm çekirdek widget'lar stillenmiş; footer widget'ları footer tasarımıyla uyumlu
- [ ] Yorumlar (iç içe, yazar, onay bekleyen, form) stillenmiş
- [ ] Sayfalama, önceki/sonraki, sayfalı içerik stillenmiş
- [ ] Şifre formu, arama, 404, boş sonuç stillenmiş
- [ ] Galeri, hizalamalar, altyazılar, embed'ler responsive

## F2. Ana sayfanın tamamı panelden
- [ ] `tema-paneli.md` §Ana sayfanın tamamı panelden düzenlenir kurallarının hepsi uygulandı
- [ ] Ana sayfadaki her metin (header, bölümler, form metinleri, footer) bir panel alanı veya menü öğesi
- [ ] Ana sayfadaki her görsel (dekoratif ve arka plan dahil) bir `image` alanı
- [ ] `dogrula.py` ana sayfa düzenlenebilirlik kontrolünde HATA yok
- [ ] Orijinal menüler tema kurulunca öğeleriyle oluşturulup konumlarına atanıyor

## F3. SEO, llms.txt, robots.txt, .htaccess
- [ ] `seo-llms-dosyalar.md` §Kontrol listesi'nin tamamı
- [ ] Ana sayfa SEO varsayılanları orijinal `<title>`, meta description ve JSON-LD
- [ ] İç sayfaların orijinal title/description/JSON-LD'si `tema_required_pages()` SEO öğesinde
- [ ] Orijinal sayfalardaki `<meta>` etiketlerinin (robots, OG, Twitter) hiçbiri kaybolmadı

## F4. Formlar ve SMTP
- [ ] `formlar-smtp.md` §Kontrol listesi'nin tamamı
- [ ] Envanterdeki her form bir form tanımında; alan adları orijinal `name` değerleri
- [ ] `tema_form_classes()` tasarımın class'larıyla dolduruldu (yer tutucu kalmadı)

## G. Performans ve erişilebilirlik
- [ ] JS footer'da ve uygun olanlar `defer`
- [ ] CDN bağımlılıkları yerel (veya gerekçesiyle CDN)
- [ ] Fontlar yerel (veya gerekçesiyle Google Fonts)
- [ ] Görsellerde `width/height/alt`; ilk ekran dışında `loading="lazy"`
- [ ] `skip-link`, `screen-reader-text`, `:focus-visible` mevcut
- [ ] Başlık hiyerarşisi (tek h1) korunmuş
- [ ] Yönetici çubuğu açıkken header kaymıyor

## H. Teslim
- [ ] `<tema-slug>.zip` kökünde `<tema-slug>/` klasörü
- [ ] `KURULUM.md` eksiksiz (sayfalar, okuma ayarları, menüler, panel sekmeleri, widget'lar, formlar ve Gelen Mesajlar, SMTP ve test e-postası, SEO kutusu ve toplu SEO, llms.txt, robots.txt, .htaccess yedeği, önbellek notu, test sayfası, permalink, yedekleme)
- [ ] `readme.txt` (tema adı, sürüm, lisans, üçüncü parti varlıkların lisansları: fontlar, ikonlar, vendor JS, TinyMCE table)
- [ ] Kullanıcıya özet: dosya sayısı, envanter kapsamı, panel sekme/alan sayısı, doğrulama sonucu, test edilmeyenler
