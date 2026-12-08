# Dosya haritası ve eşleştirme kararları

## Şablon hiyerarşisi (klasik tema)

WordPress bir istek geldiğinde şablonu soldan sağa arar, ilk bulduğunu kullanır.

| İstek | Aranan şablonlar (sırayla) |
|---|---|
| Ana sayfa (statik sayfa seçiliyse) | `front-page.php` → `page-{slug}.php` → `page.php` → `index.php` |
| Yazılar sayfası (blog) | `home.php` → `index.php` |
| Tekil yazı | `single-{post_type}-{slug}.php` → `single-{post_type}.php` → `single.php` → `singular.php` → `index.php` |
| Sayfa | Özel şablon (`Template Name`) → `page-{slug}.php` → `page-{id}.php` → `page.php` → `singular.php` → `index.php` |
| Kategori | `category-{slug}.php` → `category-{id}.php` → `category.php` → `archive.php` → `index.php` |
| Etiket | `tag-{slug}.php` → `tag.php` → `archive.php` → `index.php` |
| Yazar | `author-{nicename}.php` → `author.php` → `archive.php` → `index.php` |
| Tarih | `date.php` → `archive.php` → `index.php` |
| CPT arşivi | `archive-{post_type}.php` → `archive.php` → `index.php` |
| Taksonomi | `taxonomy-{tax}-{term}.php` → `taxonomy-{tax}.php` → `taxonomy.php` → `archive.php` → `index.php` |
| Arama | `search.php` → `index.php` |
| 404 | `404.php` → `index.php` |
| Ek dosya | `attachment.php` → `single.php` → `index.php` |

`index.php` zorunludur ve her durumda çalışabilecek genel bir döngü içermelidir.

## HTML → WordPress karar tablosu

| HTML'de gördüğün | WordPress karşılığı | Not |
|---|---|---|
| `index.html` (ana sayfa) | `front-page.php` + `template-parts/front/*.php` | Bölümler panelden aç/kapat + sırala |
| Kurumsal sayfa (`hakkimizda.html`) | `page-templates/hakkimizda.php` (`Template Name: Hakkımızda`) | `page-{slug}.php` yerine şablon tercih et: slug değişince bozulmaz |
| Yapısı aynı birçok sayfa | Tek `page.php` + sayfa içeriği | Ortak başlık alanı `template-parts/page-hero.php` |
| `blog.html` | `home.php` | Ayarlar → Okuma'dan "Yazılar sayfası" atanır |
| `blog-detay.html` | `single.php` + `template-parts/content-single.php` | |
| Kategori listesi | `archive.php` | `the_archive_title()` + tasarımdaki hero |
| `iletisim.html` | `page-templates/iletisim.php` | Form: `formlar-smtp.md` (orijinal markup + yardımcılar), bilgiler panel > İletişim |
| Teklif / randevu formu (tasarımda olsun olmasın) | `teklif-al` sayfası + `[tema_form id="teklif"]` | `formlar-smtp.md`; tasarımda yoksa tasarımın form stiliyle üretilir |
| Hizmet listesi + her hizmetin detay sayfası | CPT `hizmet` + `archive-hizmet.php` + `single-hizmet.php` | Sadece kullanıcı "her öğenin kendi sayfası olsun" derse |
| Hizmet listesi (detay sayfası yok) | Panel repeater alanı | Varsayılan tercih |
| `404.html` | `404.php` | Yoksa tasarım diliyle üret |
| Header (her sayfada aynı) | `header.php` | Farklı header varyasyonları → `get_header('alt')` → `header-alt.php` |
| Footer | `footer.php` | Footer widget alanları + panel > Footer |
| Sidebar | `sidebar.php` + `register_sidebar` | Tasarımda yoksa blog için tasarım diliyle üret |
| Tekrarlayan kart, buton, CTA | `template-parts/components/*.php` | `get_template_part( 'template-parts/components/kart', null, $args )` |
| Modal/popup | `template-parts/components/modal-*.php` + footer'da çağrı | Aç/kapat ve içerik panelden |
| Çerez bandı | `template-parts/components/cerez-bandi.php` | Panel > Genel: aç/kapat, metin, politika sayfası |

## Bölüm içeriği: panel mi, editör mü?

| İçerik | Nereye | Neden |
|---|---|---|
| Kısa başlık, alt başlık, buton metni ve linki | Panel | Yapısal; tasarımı bozmadan değiştirilmeli |
| Bölüm arka plan görseli, ikon | Panel (image/icon) | |
| Tekrarlayan kartlar (hizmet, ekip, SSS, referans, sayaç, fiyat tablosu) | Panel (repeater) | Sürükle-bırak sıralama |
| **Ana sayfadaki her metin ve görsel** (uzun metinler dahil) | Panel (uzun/biçimli metin: `editor` alanı) | Kural: ana sayfa en tepeden en alta panelden düzenlenir (`tema-paneli.md` §Ana sayfanın tamamı) |
| İç sayfalardaki uzun, serbest metin (hakkımızda yazısı, KVKK metni, hizmet açıklaması) | Klasik Editör (sayfa içeriği) | Müşteri rahatça biçimlendirir |
| Ana sayfa meta title / description / schema | Panel > SEO | Diğer içeriklerinki her içeriğin altındaki "SEO ve Şema" kutusunda |
| Global bilgiler (telefon, adres, e-posta, sosyal medya, çalışma saatleri) | Panel > İletişim / Sosyal | Tek yerden değişir, her yerde güncellenir |
| Logo | Panel > Genel (image) | WordPress `custom-logo` desteği de açık kalır; panel boşsa `custom-logo` kullanılır |
| Renkler, fontlar | Panel > Renkler ve Tipografi | CSS değişkenlerine bağlanır |

## İskelet: dosyaların görevleri

| Dosya | Görevi |
|---|---|
| `style.css` | Sadece tema başlık yorumu (+ gerekirse küçük genel stiller). Asıl CSS `assets/css/` altında |
| `functions.php` | Sabitler (`TEMA_VERSION`, `TEMA_DIR`, `TEMA_URI`) ve `inc/` dosyalarının `require_once` ile yüklenmesi. Mantık yok |
| `index.php` | Genel döngü, her şeyin son çaresi |
| `header.php` | `<!DOCTYPE>`'tan ana içerik açılışına kadar |
| `footer.php` | Ana içerik kapanışından `</html>`'e kadar |
| `front-page.php` | Bölüm döngüsü |
| `home.php` | Blog listesi |
| `single.php` / `page.php` | Tekil içerik |
| `archive.php` / `search.php` / `404.php` | Listeleme ve özel durumlar |
| `comments.php` | Yorum listesi ve formu |
| `searchform.php` | Tasarım dilinde arama formu |
| `sidebar.php` | `dynamic_sidebar()` çağrısı |
| `template-parts/` | Tekrar kullanılan parçalar |
| `inc/` | Tüm PHP mantığı |
| `inc/admin/` | Tema Paneli, SEO ve Araçlar sayfası, SEO ve Şema kutusu |
| `inc/seo.php`, `inc/llms.php` | SEO çıktısı, ilk yayında şema üretimi, llms.txt (`seo-llms-dosyalar.md`) |
| `inc/forms.php`, `inc/smtp.php`, `inc/form-definitions.php` | Hazır formlar, Gelen Mesajlar, SMTP (`formlar-smtp.md`) |
| `assets/` | CSS, JS, görsel, font, vendor |
| `editor-style.css` | Klasik Editör içerik görünümü |
| `languages/` | `.pot` çeviri şablonu |

## `style.css` başlığı

```css
/*
Theme Name:        Tema Adı
Theme URI:         https://ornek.com
Author:            Yazar Adı
Author URI:        https://ornek.com
Description:       Tema açıklaması. Klasik Editör, Tema Paneli.
Version:           1.0.0
Requires at least: 6.0
Tested up to:      6.7
Requires PHP:      7.4
License:           GNU General Public License v2 or later
License URI:       https://www.gnu.org/licenses/gpl-2.0.html
Text Domain:       tema
Tags:              custom-menu, custom-logo, featured-images, threaded-comments, translation-ready
*/
```

`Tested up to` değerini teslim tarihindeki güncel WordPress sürümüne göre yaz.
