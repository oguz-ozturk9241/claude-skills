# Profesyonel Tema Paneli

Bu dosya temanın yönetim arayüzünü (Tema Paneli) **tam kodla** tanımlar. Kodu olduğu gibi kullan. Sadece:
- `tema_` önekini ve `'tema'` text domain'i temanın kendi değerleriyle değiştir,
- `inc/admin/config.php` içeriğini tasarımın envanterine ve `plan.md`'deki Tema Paneli haritasına göre doldur.

## Mimari

```
inc/options.php            ← tema_opt(), tema_defaults(), tema_img(), tema_panel_config() yüklemesi
inc/admin/config.php       ← TÜM sekmeler ve alanlar (tek dizi, tek doğru kaynak)
inc/admin/panel.php        ← menü, ayar kaydı, sayfa çizimi, bildirimler, varlık yükleme
inc/admin/fields.php       ← alan türlerinin HTML çizimi
inc/admin/sanitize.php     ← alan türüne göre temizleme
inc/admin/import-export.php← dışa aktar, içe aktar, sıfırla
inc/admin/system-info.php  ← Sistem Bilgisi sekmesi + demo sayfaları + varsayılan menüler
inc/admin/araclar.php      ← SEO ve Araçlar: llms.txt, robots.txt, .htaccess, toplu SEO, SMTP testi (seo-llms-dosyalar.md)
inc/admin/seo-box.php      ← yazı/sayfa altındaki "SEO ve Şema" kutusu (seo-llms-dosyalar.md)
inc/form-definitions.php   ← hazır formların alan tanımları + Formlar/SMTP sekmelerinin alanları (formlar-smtp.md)
assets/admin/panel.css
assets/admin/panel.js
```

- Tüm değerler **tek bir seçenekte** saklanır: `tema_options` (dizi).
- Panel, `config.php`'deki diziden **otomatik çizilir**. Yeni bir alan eklemek için sadece config'e bir satır eklenir.
- Her alanın `default` değeri **orijinal HTML'deki içeriktir**. Tema kurulduğu anda site orijinal tasarımla birebir görünür.
- Kayıt Settings API (`options.php`) üzerinden yapılır. Nonce kontrolünü WordPress yapar, yetki `manage_options`.
- Ön yüzde her değer `tema_opt( 'anahtar' )` ile okunur.

## Alan türleri

| Tür | Kullanım | Saklanan değer | Ön yüzde |
|---|---|---|---|
| `heading` | Bölüm başlığı (değer yok) | – | – |
| `info` | Açıklama kutusu (değer yok) | – | – |
| `text` | Kısa metin | string | `esc_html( tema_opt('x') )` |
| `textarea` | Çok satırlı düz metin | string | `nl2br( esc_html(...) )` |
| `editor` | Biçimli metin (klasik wp_editor) | HTML | `wp_kses_post(...)` |
| `url` | Link | URL | `esc_url(...)` |
| `email` | E-posta | string | `antispambot( sanitize_email(...) )` |
| `tel` | Telefon | string | görünen: `esc_html`, link: `tema_tel_href()` |
| `number` | Sayı (`min`, `max`, `step`) | int/float | `absint` / `floatval` |
| `range` | Kaydırıcı (`min`, `max`, `step`, `unit`) | int/float | |
| `select` | Açılır liste (`options`) | anahtar | `in_array` kontrolüyle |
| `radio` | Seçenek düğmeleri (`options`) | anahtar | |
| `image_select` | Görselli seçim (düzen seçimi) (`options` => [anahtar => görsel yolu]) | anahtar | |
| `checkbox` | Onay kutusu | `'1'` / `'0'` | `'1' === tema_opt('x')` |
| `switch` | Aç/kapat anahtarı | `'1'` / `'0'` | `'1' === tema_opt('x')` |
| `color` | Renk seçici (`css_var` isteğe bağlı) | `#rrggbb` | `esc_attr(...)` veya CSS değişkeni |
| `image` | Medya seçici | ek ID (int) | `tema_img( 'x', 'large', array( 'class' => '...' ) )` |
| `gallery` | Çoklu görsel | ID listesi `"1,2,3"` | `tema_gallery_ids('x')` |
| `icon` | İkon seçimi (`options`: tasarımdaki ikon class'ları) | class | `esc_attr(...)` |
| `font` | Font ailesi (`options`: tasarımdaki fontlar) (`css_var`) | anahtar | CSS değişkeni |
| `page` | Sayfa seçimi | sayfa ID | `get_permalink( absint(...) )` |
| `menu` | Menü seçimi | menü ID | `wp_nav_menu( array( 'menu' => ... ) )` |
| `code` | Kod alanı (`mode`: html, css, javascript, json) | ham kod | Sadece `unfiltered_html` yetkisi varsa kaydedilir. `json` modunda geçersiz JSON kaydedilmez (eski değer kalır, uyarı gösterilir) |
| `password` | Gizli değer (SMTP şifresi vb.) | şifrelenmiş metin (`tema_decrypt()` ile okunur) | Asla ekrana basılmaz. Boş gönderilirse eski değer kalır. Dışa aktarmaya girmez |
| `repeater` | Tekrarlanan öğeler (`fields`: alt alanlar, `title_field`) | satır dizisi | `foreach ( tema_opt('x') as $row )` |
| `sortable` | Bölüm sırası + aç/kapat (`options`) | `[ anahtar => '1'/'0' ]` (sıralı) | `tema_front_sections()` |

Repeater alt alanlarında kullanılabilen türler: `text`, `textarea`, `url`, `email`, `tel`, `number`, `select`, `checkbox`, `color`, `image`, `icon`. (`editor`, `code`, `gallery`, `repeater` alt alan olamaz.)

Ortak alan anahtarları: `id`, `type`, `label`, `desc` (alan altı açıklama), `default`, `placeholder`, `options`, `css_var`, `min`, `max`, `step`, `unit`, `mode`, `fields`, `title_field`, `button` (repeater "Ekle" metni), `class` (alan sarmalayıcıya ek class), `show_if` (`array( 'alan_id', 'deger' )` koşullu gösterim).

## inc/options.php

```php
<?php
/**
 * Tema seçeneklerini okuma yardımcıları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

require_once TEMA_DIR . '/inc/admin/config.php';

/**
 * Tüm alanların varsayılan değerleri.
 *
 * @return array
 */
function tema_defaults() {
	static $defaults = null;
	if ( null !== $defaults ) {
		return $defaults;
	}
	$defaults = array();
	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $field ) {
			if ( empty( $field['id'] ) ) {
				continue;
			}
			$defaults[ $field['id'] ] = isset( $field['default'] ) ? $field['default'] : '';
		}
	}
	return $defaults;
}

/**
 * Kayıtlı seçenekler (istek boyunca önbellekli).
 *
 * @param bool $refresh Önbelleği yenile.
 * @return array
 */
function tema_saved_options( $refresh = false ) {
	static $saved = null;
	if ( null === $saved || $refresh ) {
		$saved = get_option( 'tema_options', array() );
		if ( ! is_array( $saved ) ) {
			$saved = array();
		}
	}
	return $saved;
}

/**
 * Bir seçeneği okur. Hiç kaydedilmemişse varsayılanı döndürür.
 *
 * Kayıtlı değer boş olsa bile ('' , '0', boş dizi) kayıtlı değer döner:
 * kullanıcı bir alanı bilerek boşaltabilir, bir görseli kaldırabilir, tüm repeater öğelerini silebilir.
 * Varsayılanlar yalnızca hiç kaydedilmemiş (yeni eklenmiş veya sıfırlanmış) alanlar için geçerlidir.
 *
 * @param string $key      Alan ID'si.
 * @param mixed  $fallback Varsayılan da yoksa dönecek değer.
 * @return mixed
 */
function tema_opt( $key, $fallback = '' ) {
	$saved = tema_saved_options();
	if ( array_key_exists( $key, $saved ) && null !== $saved[ $key ] ) {
		return $saved[ $key ];
	}
	$defaults = tema_defaults();
	return array_key_exists( $key, $defaults ) ? $defaults[ $key ] : $fallback;
}

/**
 * Bir "image" alanını <img> olarak basar.
 * Değer ek ID'si ise medya kütüphanesinden (srcset ile), değilse temadaki varsayılan dosyadan.
 *
 * @param string|int $key_or_value Alan ID'si veya doğrudan değer (repeater satırı için).
 * @param string     $size         Görsel boyutu.
 * @param array      $attr         Ek öznitelikler (class, alt, loading, width, height).
 * @param bool       $is_value     true ise ilk parametre değerin kendisidir.
 * @return string
 */
function tema_img( $key_or_value, $size = 'full', $attr = array(), $is_value = false ) {
	$value = $is_value ? $key_or_value : tema_opt( $key_or_value );

	if ( is_numeric( $value ) && (int) $value > 0 && wp_attachment_is_image( (int) $value ) ) {
		return wp_get_attachment_image( (int) $value, $size, false, $attr );
	}

	if ( is_string( $value ) && '' !== $value ) {
		$src  = preg_match( '#^https?://#', $value ) ? $value : get_theme_file_uri( $value );
		$html = '<img src="' . esc_url( $src ) . '"';
		$attr = wp_parse_args( $attr, array( 'alt' => '' ) );
		foreach ( $attr as $name => $val ) {
			$html .= ' ' . esc_attr( $name ) . '="' . esc_attr( $val ) . '"';
		}
		return $html . '>';
	}

	return '';
}

/**
 * Bir "image" alanının URL'si (arka plan görselleri için).
 *
 * @param string|int $key_or_value Alan ID'si veya değer.
 * @param string     $size         Görsel boyutu.
 * @param bool       $is_value     true ise ilk parametre değerdir.
 * @return string
 */
function tema_img_url( $key_or_value, $size = 'full', $is_value = false ) {
	$value = $is_value ? $key_or_value : tema_opt( $key_or_value );
	if ( is_numeric( $value ) && (int) $value > 0 ) {
		$url = wp_get_attachment_image_url( (int) $value, $size );
		return $url ? $url : '';
	}
	if ( is_string( $value ) && '' !== $value ) {
		return preg_match( '#^https?://#', $value ) ? $value : get_theme_file_uri( $value );
	}
	return '';
}

/**
 * Galeri alanının ID listesi.
 *
 * @param string $key Alan ID'si.
 * @return int[]
 */
function tema_gallery_ids( $key ) {
	$value = tema_opt( $key );
	if ( is_array( $value ) ) {
		return array_filter( array_map( 'absint', $value ) );
	}
	return array_filter( array_map( 'absint', explode( ',', (string) $value ) ) );
}

/**
 * Telefon numarasından tel: linki.
 *
 * @param string $phone Telefon.
 * @return string
 */
function tema_tel_href( $phone ) {
	return 'tel:' . preg_replace( '/[^0-9+]/', '', (string) $phone );
}

/**
 * WhatsApp linki.
 *
 * @param string $phone   Telefon (ülke koduyla).
 * @param string $message İsteğe bağlı ön mesaj.
 * @return string
 */
function tema_whatsapp_href( $phone, $message = '' ) {
	$number = preg_replace( '/[^0-9]/', '', (string) $phone );
	$url    = 'https://wa.me/' . $number;
	if ( '' !== $message ) {
		$url .= '?text=' . rawurlencode( $message );
	}
	return $url;
}

/**
 * Gizli değeri şifreler (AUTH_KEY tabanlı). OpenSSL yoksa base64 ile saklar ve işaretler.
 *
 * @param string $plain Düz metin.
 * @return string
 */
function tema_encrypt( $plain ) {
	if ( function_exists( 'openssl_encrypt' ) ) {
		$key    = hash( 'sha256', wp_salt( 'auth' ), true );
		$iv     = random_bytes( 16 );
		$cipher = openssl_encrypt( $plain, 'aes-256-cbc', $key, OPENSSL_RAW_DATA, $iv );
		if ( false !== $cipher ) {
			return 'enc:' . base64_encode( $iv . $cipher ); // phpcs:ignore WordPress.PHP.DiscouragedPHPFunctions.obfuscation_base64_encode
		}
	}
	return 'b64:' . base64_encode( $plain ); // phpcs:ignore WordPress.PHP.DiscouragedPHPFunctions.obfuscation_base64_encode
}

/**
 * tema_encrypt() ile saklanan değeri çözer.
 *
 * @param string $stored Saklanan değer.
 * @return string
 */
function tema_decrypt( $stored ) {
	$stored = (string) $stored;
	if ( 0 === strpos( $stored, 'enc:' ) && function_exists( 'openssl_decrypt' ) ) {
		$raw   = base64_decode( substr( $stored, 4 ), true ); // phpcs:ignore WordPress.PHP.DiscouragedPHPFunctions.obfuscation_base64_decode
		$key   = hash( 'sha256', wp_salt( 'auth' ), true );
		$plain = ( false !== $raw && strlen( $raw ) > 16 ) ? openssl_decrypt( substr( $raw, 16 ), 'aes-256-cbc', $key, OPENSSL_RAW_DATA, substr( $raw, 0, 16 ) ) : false;
		return false === $plain ? '' : $plain;
	}
	if ( 0 === strpos( $stored, 'b64:' ) ) {
		$plain = base64_decode( substr( $stored, 4 ), true ); // phpcs:ignore WordPress.PHP.DiscouragedPHPFunctions.obfuscation_base64_decode
		return false === $plain ? '' : $plain;
	}
	return '';
}

/**
 * Ana sayfa bölümleri: panel sırasına göre, sadece etkin olanlar.
 *
 * @param string $field Sortable alan ID'si.
 * @return string[] Bölüm anahtarları.
 */
function tema_front_sections( $field = 'front_sections' ) {
	$value   = tema_opt( $field );
	$allowed = array();
	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $f ) {
			if ( isset( $f['id'] ) && $field === $f['id'] ) {
				$allowed = array_keys( $f['options'] );
			}
		}
	}
	$out = array();
	if ( is_array( $value ) ) {
		foreach ( $value as $key => $on ) {
			if ( '1' === (string) $on && in_array( $key, $allowed, true ) ) {
				$out[] = $key;
			}
		}
	}
	return $out;
}
```

## inc/admin/config.php (örnek yapı)

Bu dosya **tasarıma göre** doldurulur. Aşağıdaki örnek yapıyı ve sekme sırasını koru. Alanları envanterdeki her öğe için çoğalt. Her `default` orijinal HTML'den birebir alınır.

```php
<?php
/**
 * Tema Paneli yapılandırması: TÜM sekmeler ve alanlar.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

require_once TEMA_DIR . '/inc/form-definitions.php'; // tema_form_panel_fields(), tema_smtp_panel_fields()

/**
 * Panel yapılandırması.
 *
 * @return array
 */
function tema_panel_config() {
	static $config = null;
	if ( null !== $config ) {
		return $config;
	}

	$config = array(

		'genel'     => array(
			'title'  => __( 'Genel', 'tema' ),
			'icon'   => 'dashicons-admin-generic',
			'fields' => array(
				array( 'type' => 'heading', 'label' => __( 'Logo ve kimlik', 'tema' ) ),
				array(
					'id'      => 'logo',
					'type'    => 'image',
					'label'   => __( 'Logo', 'tema' ),
					'desc'    => __( 'Önerilen boyut: 180×48 px. SVG veya PNG.', 'tema' ),
					'default' => 'assets/images/logo.svg',
				),
				array(
					'id'      => 'logo_light',
					'type'    => 'image',
					'label'   => __( 'Açık renk logo (koyu zemin için)', 'tema' ),
					'default' => 'assets/images/logo-light.svg',
				),
				array(
					'id'      => 'favicon',
					'type'    => 'image',
					'label'   => __( 'Favicon', 'tema' ),
					'desc'    => __( 'Ayarlar > Genel > Site Simgesi doluysa o kullanılır.', 'tema' ),
					'default' => 'assets/images/favicon.png',
				),
				array( 'type' => 'heading', 'label' => __( 'Diğer', 'tema' ) ),
				array(
					'id'      => 'back_to_top',
					'type'    => 'switch',
					'label'   => __( 'Yukarı çık butonu', 'tema' ),
					'default' => '1',
				),
				array(
					'id'      => 'preloader',
					'type'    => 'switch',
					'label'   => __( 'Sayfa yükleniyor animasyonu', 'tema' ),
					'default' => '0',
				),
				array(
					'id'      => 'cookie_bar',
					'type'    => 'switch',
					'label'   => __( 'Çerez bandı', 'tema' ),
					'default' => '1',
				),
				array(
					'id'      => 'cookie_text',
					'type'    => 'textarea',
					'label'   => __( 'Çerez bandı metni', 'tema' ),
					'default' => 'ORİJİNAL ÇEREZ METNİ',
					'show_if' => array( 'cookie_bar', '1' ),
				),
				array(
					'id'      => 'cookie_page',
					'type'    => 'page',
					'label'   => __( 'Çerez politikası sayfası', 'tema' ),
					'default' => 0,
					'show_if' => array( 'cookie_bar', '1' ),
				),
			),
		),

		'header'    => array(
			'title'  => __( 'Header', 'tema' ),
			'icon'   => 'dashicons-table-row-before',
			'fields' => array(
				array(
					'id'      => 'header_sticky',
					'type'    => 'switch',
					'label'   => __( 'Yapışkan (sticky) header', 'tema' ),
					'default' => '1',
				),
				array(
					'id'      => 'topbar',
					'type'    => 'switch',
					'label'   => __( 'Üst bilgi çubuğu', 'tema' ),
					'default' => '1',
				),
				array(
					'id'      => 'header_cta_text',
					'type'    => 'text',
					'label'   => __( 'Header buton metni', 'tema' ),
					'default' => 'ORİJİNAL BUTON METNİ',
				),
				array(
					'id'      => 'header_cta_url',
					'type'    => 'url',
					'label'   => __( 'Header buton linki', 'tema' ),
					'default' => '#iletisim',
				),
			),
		),

		'footer'    => array(
			'title'  => __( 'Footer', 'tema' ),
			'icon'   => 'dashicons-table-row-after',
			'fields' => array(
				array(
					'id'      => 'footer_columns',
					'type'    => 'image_select',
					'label'   => __( 'Footer widget sütunları', 'tema' ),
					'options' => array(
						'2' => 'assets/admin/img/footer-2.svg',
						'3' => 'assets/admin/img/footer-3.svg',
						'4' => 'assets/admin/img/footer-4.svg',
					),
					'default' => '4',
				),
				array(
					'id'      => 'footer_about',
					'type'    => 'textarea',
					'label'   => __( 'Footer tanıtım metni', 'tema' ),
					'default' => 'ORİJİNAL FOOTER METNİ',
				),
				array(
					'id'      => 'copyright',
					'type'    => 'text',
					'label'   => __( 'Telif metni', 'tema' ),
					'desc'    => __( '{yil} yazarsanız güncel yıl gösterilir.', 'tema' ),
					'default' => '© {yil} ORİJİNAL TELİF METNİ',
				),
			),
		),

		'iletisim'  => array(
			'title'  => __( 'İletişim', 'tema' ),
			'icon'   => 'dashicons-phone',
			'fields' => array(
				array( 'id' => 'phone', 'type' => 'tel', 'label' => __( 'Telefon', 'tema' ), 'default' => 'ORİJİNAL TELEFON' ),
				array( 'id' => 'whatsapp', 'type' => 'tel', 'label' => __( 'WhatsApp (ülke koduyla, ör. 905xx)', 'tema' ), 'default' => '' ),
				array( 'id' => 'email', 'type' => 'email', 'label' => __( 'E-posta', 'tema' ), 'default' => 'ORİJİNAL E-POSTA' ),
				array( 'id' => 'address', 'type' => 'textarea', 'label' => __( 'Adres', 'tema' ), 'default' => 'ORİJİNAL ADRES' ),
				array( 'id' => 'hours', 'type' => 'textarea', 'label' => __( 'Çalışma saatleri', 'tema' ), 'default' => 'ORİJİNAL SAATLER' ),
				array( 'id' => 'map_embed', 'type' => 'code', 'mode' => 'html', 'label' => __( 'Harita gömme kodu', 'tema' ), 'default' => '' ),
			),
		),

		'sosyal'    => array(
			'title'  => __( 'Sosyal Medya', 'tema' ),
			'icon'   => 'dashicons-share',
			'fields' => array(
				array(
					'id'          => 'social',
					'type'        => 'repeater',
					'label'       => __( 'Sosyal medya hesapları', 'tema' ),
					'button'      => __( 'Hesap ekle', 'tema' ),
					'title_field' => 'name',
					'fields'      => array(
						array( 'id' => 'name', 'type' => 'text', 'label' => __( 'Ad', 'tema' ) ),
						array(
							'id'      => 'icon',
							'type'    => 'icon',
							'label'   => __( 'İkon', 'tema' ),
							'options' => array(
								'fab fa-instagram' => 'Instagram',
								'fab fa-facebook-f' => 'Facebook',
								'fab fa-x-twitter' => 'X',
								'fab fa-linkedin-in' => 'LinkedIn',
								'fab fa-youtube'   => 'YouTube',
							),
						),
						array( 'id' => 'url', 'type' => 'url', 'label' => __( 'Link', 'tema' ) ),
					),
					'default'     => array(
						array( 'name' => 'Instagram', 'icon' => 'fab fa-instagram', 'url' => 'https://instagram.com/...' ),
					),
				),
			),
		),

		'stil'      => array(
			'title'  => __( 'Renkler ve Tipografi', 'tema' ),
			'icon'   => 'dashicons-art',
			'fields' => array(
				array( 'type' => 'heading', 'label' => __( 'Renkler', 'tema' ) ),
				array( 'id' => 'color_primary', 'type' => 'color', 'label' => __( 'Ana renk', 'tema' ), 'css_var' => '--tema-renk-ana', 'default' => '#E94560' ),
				array( 'id' => 'color_secondary', 'type' => 'color', 'label' => __( 'İkincil renk', 'tema' ), 'css_var' => '--tema-renk-ikincil', 'default' => '#0F3460' ),
				array( 'id' => 'color_text', 'type' => 'color', 'label' => __( 'Metin rengi', 'tema' ), 'css_var' => '--tema-renk-metin', 'default' => '#1A1A2E' ),
				array( 'id' => 'color_bg', 'type' => 'color', 'label' => __( 'Arka plan', 'tema' ), 'css_var' => '--tema-renk-zemin', 'default' => '#FFFFFF' ),
				array( 'type' => 'heading', 'label' => __( 'Tipografi', 'tema' ) ),
				array(
					'id'      => 'font_body',
					'type'    => 'font',
					'label'   => __( 'Gövde fontu', 'tema' ),
					'css_var' => '--tema-font-govde',
					'options' => array(
						"'Inter', sans-serif"  => 'Inter (tasarım)',
						'system-ui, sans-serif' => 'Sistem fontu',
					),
					'default' => "'Inter', sans-serif",
				),
				array(
					'id'      => 'font_size_base',
					'type'    => 'range',
					'label'   => __( 'Temel yazı boyutu', 'tema' ),
					'css_var' => '--tema-yazi-boyutu',
					'min'     => 14,
					'max'     => 20,
					'step'    => 1,
					'unit'    => 'px',
					'default' => 16,
				),
			),
		),

		'anasayfa'  => array(
			'title'  => __( 'Ana Sayfa', 'tema' ),
			'icon'   => 'dashicons-admin-home',
			'fields' => array(
				array(
					'id'      => 'front_sections',
					'type'    => 'sortable',
					'label'   => __( 'Bölümler: sırala, aç/kapat', 'tema' ),
					'options' => array(
						'hero'      => __( 'Giriş (Hero)', 'tema' ),
						'hizmetler' => __( 'Hizmetler', 'tema' ),
						'sss'       => __( 'Sık Sorulan Sorular', 'tema' ),
					),
					'default' => array(
						'hero'      => '1',
						'hizmetler' => '1',
						'sss'       => '1',
					),
				),

				array( 'type' => 'heading', 'label' => __( 'Giriş (Hero)', 'tema' ) ),
				array( 'id' => 'hero_title', 'type' => 'text', 'label' => __( 'Başlık', 'tema' ), 'default' => 'ORİJİNAL HERO BAŞLIĞI' ),
				array( 'id' => 'hero_text', 'type' => 'textarea', 'label' => __( 'Açıklama', 'tema' ), 'default' => 'ORİJİNAL HERO METNİ' ),
				array( 'id' => 'hero_image', 'type' => 'image', 'label' => __( 'Görsel', 'tema' ), 'default' => 'assets/images/hero.jpg' ),
				array( 'id' => 'hero_btn_text', 'type' => 'text', 'label' => __( 'Buton metni', 'tema' ), 'default' => 'ORİJİNAL BUTON' ),
				array( 'id' => 'hero_btn_url', 'type' => 'url', 'label' => __( 'Buton linki', 'tema' ), 'default' => '#hizmetler' ),

				array( 'type' => 'heading', 'label' => __( 'Hizmetler', 'tema' ) ),
				array( 'id' => 'services_title', 'type' => 'text', 'label' => __( 'Bölüm başlığı', 'tema' ), 'default' => 'ORİJİNAL BAŞLIK' ),
				array(
					'id'          => 'services',
					'type'        => 'repeater',
					'label'       => __( 'Hizmet kartları', 'tema' ),
					'button'      => __( 'Hizmet ekle', 'tema' ),
					'title_field' => 'title',
					'fields'      => array(
						array( 'id' => 'icon', 'type' => 'image', 'label' => __( 'İkon', 'tema' ) ),
						array( 'id' => 'title', 'type' => 'text', 'label' => __( 'Başlık', 'tema' ) ),
						array( 'id' => 'text', 'type' => 'textarea', 'label' => __( 'Açıklama', 'tema' ) ),
						array( 'id' => 'url', 'type' => 'url', 'label' => __( 'Link', 'tema' ) ),
					),
					'default'     => array(
						array( 'icon' => 'assets/images/icon-1.svg', 'title' => 'ORİJİNAL KART 1', 'text' => 'ORİJİNAL METİN 1', 'url' => '#' ),
						array( 'icon' => 'assets/images/icon-2.svg', 'title' => 'ORİJİNAL KART 2', 'text' => 'ORİJİNAL METİN 2', 'url' => '#' ),
					),
				),
			),
		),

		'blog'      => array(
			'title'  => __( 'Blog', 'tema' ),
			'icon'   => 'dashicons-admin-post',
			'fields' => array(
				array(
					'id'      => 'blog_layout',
					'type'    => 'select',
					'label'   => __( 'Liste düzeni', 'tema' ),
					'options' => array(
						'grid' => __( 'Izgara', 'tema' ),
						'list' => __( 'Liste', 'tema' ),
					),
					'default' => 'grid',
				),
				array(
					'id'      => 'blog_sidebar',
					'type'    => 'select',
					'label'   => __( 'Sidebar konumu', 'tema' ),
					'options' => array(
						'right' => __( 'Sağda', 'tema' ),
						'left'  => __( 'Solda', 'tema' ),
						'none'  => __( 'Yok', 'tema' ),
					),
					'default' => 'right',
				),
				array( 'id' => 'excerpt_length', 'type' => 'number', 'label' => __( 'Özet uzunluğu (kelime)', 'tema' ), 'min' => 10, 'max' => 100, 'default' => 25 ),
				array( 'id' => 'show_author', 'type' => 'switch', 'label' => __( 'Yazarı göster', 'tema' ), 'default' => '1' ),
				array( 'id' => 'show_related', 'type' => 'switch', 'label' => __( 'Benzer yazılar', 'tema' ), 'default' => '1' ),
			),
		),

		'seo'       => array(
			'title'  => __( 'SEO', 'tema' ),
			'icon'   => 'dashicons-search',
			'fields' => array(
				array( 'type' => 'info', 'label' => __( 'Yazı ve sayfaların SEO alanları her içeriğin altındaki "SEO ve Şema" kutusundadır. Yoast, Rank Math, AIOSEO veya SEOPress etkinse tema kendi SEO çıktısını kapatır.', 'tema' ) ),
				array( 'type' => 'heading', 'label' => __( 'Ana sayfa', 'tema' ) ),
				array(
					'id'      => 'seo_home_title',
					'type'    => 'text',
					'label'   => __( 'Meta title', 'tema' ),
					'desc'    => __( 'Önerilen 50–60 karakter.', 'tema' ),
					'class'   => 'tema-count tema-count-60',
					'default' => 'ORİJİNAL HTML TITLE METNİ',
				),
				array(
					'id'      => 'seo_home_desc',
					'type'    => 'textarea',
					'label'   => __( 'Meta description', 'tema' ),
					'desc'    => __( 'Önerilen 140–160 karakter.', 'tema' ),
					'class'   => 'tema-count tema-count-160',
					'default' => 'ORİJİNAL HTML META DESCRIPTION',
				),
				array(
					'id'      => 'seo_home_schema',
					'type'    => 'code',
					'mode'    => 'json',
					'label'   => __( 'Schema (JSON-LD)', 'tema' ),
					'desc'    => __( 'Yalnızca JSON yazın; script etiketi eklemeyin. Birden çok şema için "@graph" kullanın. Geçersiz JSON kaydedilmez.', 'tema' ),
					// Orijinal HTML'deki JSON-LD (birden fazlaysa tek @graph içinde, girintili).
					// Orijinalde yoksa: Organization/LocalBusiness + WebSite, orijinal iletişim bilgileriyle.
					'default' => 'ORİJİNAL JSON-LD',
				),
				array( 'type' => 'heading', 'label' => __( 'Varsayılanlar', 'tema' ) ),
				array(
					'id'      => 'meta_description',
					'type'    => 'textarea',
					'label'   => __( 'Varsayılan meta açıklama', 'tema' ),
					'desc'    => __( 'Kendi açıklaması olmayan arşiv ve listeleme sayfalarında kullanılır.', 'tema' ),
					'default' => 'ORİJİNAL HTML META DESCRIPTION',
				),
				array(
					'id'      => 'og_image',
					'type'    => 'image',
					'label'   => __( 'Varsayılan paylaşım görseli', 'tema' ),
					'desc'    => __( '1200×630 px. Öne çıkan görseli olmayan içeriklerde kullanılır.', 'tema' ),
					'default' => 'assets/images/og.jpg',
				),
				array(
					'id'      => 'seo_title_sep',
					'type'    => 'select',
					'label'   => __( 'Başlık ayıracı', 'tema' ),
					'options' => array(
						'–' => '–',
						'|' => '|',
						'·' => '·',
						'-' => '-',
					),
					'default' => '–',
				),
				array( 'type' => 'heading', 'label' => __( 'llms.txt (yapay zekâ arama motorları için site özeti)', 'tema' ) ),
				array(
					'id'      => 'llms_enable',
					'type'    => 'switch',
					'label'   => __( 'llms.txt otomatik oluşturulsun', 'tema' ),
					'desc'    => __( 'Site kök dizinine (public_html) fiziksel dosya olarak yazılır; her içerik yayımlandığında, güncellendiğinde veya silindiğinde yenilenir. Durum ve önizleme: SEO ve Araçlar sayfası.', 'tema' ),
					'default' => '1',
				),
				array(
					'id'      => 'llms_summary',
					'type'    => 'textarea',
					'label'   => __( 'Kısa site özeti', 'tema' ),
					'desc'    => __( 'Dosyanın başındaki tek paragraflık özet.', 'tema' ),
					'default' => 'ORİJİNAL HTML META DESCRIPTION',
					'show_if' => array( 'llms_enable', '1' ),
				),
				array(
					'id'      => 'llms_details',
					'type'    => 'textarea',
					'label'   => __( 'Ek bilgiler', 'tema' ),
					'desc'    => __( 'Hizmet bölgesi, çalışma saatleri, uzmanlık alanları gibi yapay zekânın bilmesini istediğiniz bilgiler.', 'tema' ),
					'default' => '',
					'show_if' => array( 'llms_enable', '1' ),
				),
				array(
					'id'      => 'llms_max_posts',
					'type'    => 'number',
					'label'   => __( 'Listelenecek en fazla yazı', 'tema' ),
					'min'     => 10,
					'max'     => 5000,
					'default' => 500,
					'show_if' => array( 'llms_enable', '1' ),
				),
			),
		),

		// Form alanları formlar-smtp.md §inc/form-definitions.php içindeki tanımlardan otomatik üretilir.
		'formlar'   => array(
			'title'  => __( 'Formlar', 'tema' ),
			'icon'   => 'dashicons-feedback',
			'fields' => tema_form_panel_fields(),
		),

		'smtp'      => array(
			'title'  => __( 'E-posta (SMTP)', 'tema' ),
			'icon'   => 'dashicons-email-alt',
			'fields' => tema_smtp_panel_fields(),
		),

		'kod'       => array(
			'title'  => __( 'Kod Ekleme', 'tema' ),
			'icon'   => 'dashicons-editor-code',
			'fields' => array(
				array( 'type' => 'info', 'label' => __( 'Google Analytics, Meta Pixel, doğrulama kodları vb. Bu alanları sadece yönetici yetkisi olan kullanıcılar kaydedebilir.', 'tema' ) ),
				array( 'id' => 'code_head', 'type' => 'code', 'mode' => 'html', 'label' => __( '</head> öncesi', 'tema' ), 'default' => '' ),
				array( 'id' => 'code_body', 'type' => 'code', 'mode' => 'html', 'label' => __( '<body> sonrası', 'tema' ), 'default' => '' ),
				array( 'id' => 'code_footer', 'type' => 'code', 'mode' => 'html', 'label' => __( '</body> öncesi', 'tema' ), 'default' => '' ),
				array( 'id' => 'custom_css', 'type' => 'code', 'mode' => 'css', 'label' => __( 'Ek CSS', 'tema' ), 'default' => '' ),
			),
		),
	);

	/**
	 * Alt temaların veya eklentilerin panele alan eklemesine izin verir.
	 */
	$config = apply_filters( 'tema_panel_config', $config );

	return $config;
}
```

> Yedekleme ve Sistem Bilgisi config'te yer almaz. Bunlar ayrı alt menü sayfalarıdır (aşağıda).

## inc/admin/panel.php

```php
<?php
/**
 * Tema Paneli: menü, kayıt, sayfa.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

require_once TEMA_DIR . '/inc/admin/fields.php';
require_once TEMA_DIR . '/inc/admin/sanitize.php';
require_once TEMA_DIR . '/inc/admin/import-export.php';
require_once TEMA_DIR . '/inc/admin/system-info.php';
require_once TEMA_DIR . '/inc/admin/araclar.php';   // seo-llms-dosyalar.md
require_once TEMA_DIR . '/inc/admin/seo-box.php';   // seo-llms-dosyalar.md

/**
 * Yönetim menüsü.
 */
function tema_panel_menu() {
	$theme = wp_get_theme();
	$name  = $theme->get( 'Name' );

	add_menu_page(
		$name,
		$name,
		'manage_options',
		'tema-panel',
		'tema_panel_render',
		'dashicons-admin-appearance',
		59
	);
	add_submenu_page( 'tema-panel', __( 'Tema Ayarları', 'tema' ), __( 'Tema Ayarları', 'tema' ), 'manage_options', 'tema-panel', 'tema_panel_render' );
	add_submenu_page( 'tema-panel', __( 'Yedekleme', 'tema' ), __( 'Yedekleme', 'tema' ), 'manage_options', 'tema-yedek', 'tema_backup_render' );
	add_submenu_page( 'tema-panel', __( 'SEO ve Araçlar', 'tema' ), __( 'SEO ve Araçlar', 'tema' ), 'manage_options', 'tema-araclar', 'tema_araclar_render' );
	add_submenu_page( 'tema-panel', __( 'Sistem Bilgisi', 'tema' ), __( 'Sistem Bilgisi', 'tema' ), 'manage_options', 'tema-sistem', 'tema_system_render' );
}
add_action( 'admin_menu', 'tema_panel_menu' );

/**
 * Ayarın kaydı.
 */
function tema_panel_register_setting() {
	register_setting(
		'tema_options_group',
		'tema_options',
		array(
			'type'              => 'array',
			'sanitize_callback' => 'tema_sanitize_options',
			'default'           => array(),
			'show_in_rest'      => false,
		)
	);
}
add_action( 'admin_init', 'tema_panel_register_setting' );

/**
 * options.php'nin bu ayarı kaydetmesi için gereken yetki.
 *
 * @return string
 */
function tema_panel_capability() {
	return 'manage_options';
}
add_filter( 'option_page_capability_tema_options_group', 'tema_panel_capability' );

/**
 * Panel sayfasının hook adları.
 *
 * @return string[]
 */
function tema_panel_hooks() {
	return array(
		'toplevel_page_tema-panel',
		sanitize_title( wp_get_theme()->get( 'Name' ) ) . '_page_tema-yedek',
		sanitize_title( wp_get_theme()->get( 'Name' ) ) . '_page_tema-araclar',
		sanitize_title( wp_get_theme()->get( 'Name' ) ) . '_page_tema-sistem',
	);
}

/**
 * Panel varlıkları: sadece panel sayfalarında.
 *
 * @param string $hook Geçerli sayfa.
 */
function tema_panel_assets( $hook ) {
	$is_panel = in_array( $hook, tema_panel_hooks(), true )
		|| ( isset( $_GET['page'] ) && in_array( $_GET['page'], array( 'tema-panel', 'tema-yedek', 'tema-araclar', 'tema-sistem' ), true ) ); // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( ! $is_panel ) {
		return;
	}

	wp_enqueue_media();
	wp_enqueue_style( 'wp-color-picker' );
	wp_enqueue_script( 'wp-color-picker' );
	wp_enqueue_script( 'jquery-ui-sortable' );

	$code_settings = wp_enqueue_code_editor( array( 'type' => 'text/html' ) );

	$css = 'assets/admin/panel.css';
	$js  = 'assets/admin/panel.js';
	wp_enqueue_style( 'tema-panel', get_theme_file_uri( $css ), array( 'wp-color-picker' ), filemtime( get_theme_file_path( $css ) ) );
	wp_enqueue_script( 'tema-panel', get_theme_file_uri( $js ), array( 'jquery', 'wp-color-picker', 'jquery-ui-sortable' ), filemtime( get_theme_file_path( $js ) ), true );

	wp_localize_script(
		'tema-panel',
		'temaPanel',
		array(
			'codeEditor' => $code_settings ? $code_settings : false,
			'i18n'       => array(
				'select'      => __( 'Görsel seç', 'tema' ),
				'use'         => __( 'Bu görseli kullan', 'tema' ),
				'selectMany'  => __( 'Görselleri seç', 'tema' ),
				'confirmDel'  => __( 'Bu öğe silinsin mi?', 'tema' ),
				'confirmReset'=> __( 'Ayarlar varsayılana dönecek. Emin misiniz?', 'tema' ),
				'unsaved'     => __( 'Kaydedilmemiş değişiklikler var.', 'tema' ),
				'untitled'    => __( '(başlıksız)', 'tema' ),
			),
		)
	);
}
add_action( 'admin_enqueue_scripts', 'tema_panel_assets' );

/**
 * Panel sayfası.
 */
function tema_panel_render() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	$config = tema_panel_config();
	$theme  = wp_get_theme();
	$saved  = tema_saved_options( true );
	?>
	<div class="wrap tema-panel">
		<div class="tema-panel__header">
			<div class="tema-panel__brand">
				<h1><?php echo esc_html( $theme->get( 'Name' ) ); ?></h1>
				<span class="tema-panel__version"><?php echo esc_html( sprintf( /* translators: %s: sürüm */ __( 'Sürüm %s', 'tema' ), $theme->get( 'Version' ) ) ); ?></span>
			</div>
			<div class="tema-panel__links">
				<a href="<?php echo esc_url( home_url( '/' ) ); ?>" target="_blank" rel="noopener" class="button"><?php esc_html_e( 'Siteyi görüntüle', 'tema' ); ?></a>
			</div>
		</div>

		<?php
		// phpcs:ignore WordPress.Security.NonceVerification.Recommended
		if ( isset( $_GET['settings-updated'] ) && 'true' === $_GET['settings-updated'] ) {
			echo '<div class="notice notice-success is-dismissible tema-panel__notice"><p>' . esc_html__( 'Ayarlar kaydedildi.', 'tema' ) . '</p></div>';
		}
		settings_errors( 'tema_options' );
		?>

		<form method="post" action="options.php" class="tema-panel__form" id="tema-panel-form">
			<?php settings_fields( 'tema_options_group' ); ?>
			<input type="hidden" name="tema_options[__panel]" value="1">

			<div class="tema-panel__body">
				<nav class="tema-panel__tabs" role="tablist">
					<?php
					$first = true;
					foreach ( $config as $tab_id => $tab ) :
						?>
						<a href="#<?php echo esc_attr( $tab_id ); ?>" class="tema-panel__tab<?php echo $first ? ' is-active' : ''; ?>" role="tab" data-tab="<?php echo esc_attr( $tab_id ); ?>">
							<span class="dashicons <?php echo esc_attr( isset( $tab['icon'] ) ? $tab['icon'] : 'dashicons-admin-generic' ); ?>"></span>
							<?php echo esc_html( $tab['title'] ); ?>
						</a>
						<?php
						$first = false;
					endforeach;
					?>
				</nav>

				<div class="tema-panel__content">
					<?php
					$first = true;
					foreach ( $config as $tab_id => $tab ) :
						?>
						<section class="tema-panel__section<?php echo $first ? ' is-active' : ''; ?>" id="tema-tab-<?php echo esc_attr( $tab_id ); ?>" data-tab="<?php echo esc_attr( $tab_id ); ?>" role="tabpanel">
							<h2 class="tema-panel__section-title"><?php echo esc_html( $tab['title'] ); ?></h2>
							<?php
							foreach ( $tab['fields'] as $field ) {
								$value = null;
								if ( ! empty( $field['id'] ) ) {
									$value = array_key_exists( $field['id'], $saved ) ? $saved[ $field['id'] ] : ( isset( $field['default'] ) ? $field['default'] : '' );
								}
								tema_render_field( $field, $value );
							}
							?>
							<p class="tema-panel__reset-tab">
								<button type="submit" form="tema-reset-<?php echo esc_attr( $tab_id ); ?>" class="button-link tema-confirm-reset"><?php esc_html_e( 'Bu sekmeyi varsayılana döndür', 'tema' ); ?></button>
							</p>
						</section>
						<?php
						$first = false;
					endforeach;
					?>
				</div>
			</div>

			<div class="tema-panel__savebar">
				<span class="tema-panel__dirty" hidden><?php esc_html_e( 'Kaydedilmemiş değişiklikler var', 'tema' ); ?></span>
				<?php submit_button( __( 'Değişiklikleri Kaydet', 'tema' ), 'primary large', 'submit', false ); ?>
			</div>
		</form>

		<?php foreach ( array_keys( $config ) as $tab_id ) : ?>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" id="tema-reset-<?php echo esc_attr( $tab_id ); ?>" hidden>
				<input type="hidden" name="action" value="tema_reset">
				<input type="hidden" name="tab" value="<?php echo esc_attr( $tab_id ); ?>">
				<?php wp_nonce_field( 'tema_reset', 'tema_reset_nonce' ); ?>
			</form>
		<?php endforeach; ?>
	</div>
	<?php
}

/**
 * Tema etkinleştirilince hoş geldin bildirimi.
 */
function tema_after_switch() {
	set_transient( 'tema_welcome', 1, DAY_IN_SECONDS );
}
add_action( 'after_switch_theme', 'tema_after_switch' );

/**
 * Hoş geldin bildirimi.
 */
function tema_welcome_notice() {
	if ( ! current_user_can( 'manage_options' ) || ! get_transient( 'tema_welcome' ) ) {
		return;
	}
	delete_transient( 'tema_welcome' );
	printf(
		'<div class="notice notice-info is-dismissible"><p>%1$s <a href="%2$s" class="button button-primary">%3$s</a></p></div>',
		esc_html( sprintf( /* translators: %s: tema adı */ __( '%s etkinleştirildi. Logonuzu, iletişim bilgilerinizi ve bölümlerinizi Tema Paneli\'nden ayarlayın.', 'tema' ), wp_get_theme()->get( 'Name' ) ) ),
		esc_url( admin_url( 'admin.php?page=tema-panel' ) ),
		esc_html__( 'Tema Paneli\'ni aç', 'tema' )
	);
}
add_action( 'admin_notices', 'tema_welcome_notice' );

/**
 * Yönetici çubuğuna kısayol.
 *
 * @param WP_Admin_Bar $bar Yönetici çubuğu.
 */
function tema_admin_bar_link( $bar ) {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	$bar->add_node(
		array(
			'id'    => 'tema-panel',
			'title' => '<span class="ab-icon dashicons dashicons-admin-appearance" style="top:2px"></span>' . esc_html__( 'Tema Paneli', 'tema' ),
			'href'  => admin_url( 'admin.php?page=tema-panel' ),
		)
	);
}
add_action( 'admin_bar_menu', 'tema_admin_bar_link', 80 );
```

## inc/admin/fields.php

```php
<?php
/**
 * Alan türlerinin çizimi.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Bir alanı sarmalayıcısıyla çizer.
 *
 * @param array $field Alan tanımı.
 * @param mixed $value Değer.
 */
function tema_render_field( $field, $value ) {
	$type = $field['type'];

	if ( 'heading' === $type ) {
		echo '<h3 class="tema-field-heading">' . esc_html( $field['label'] ) . '</h3>';
		return;
	}
	if ( 'info' === $type ) {
		echo '<div class="tema-field-info">' . wp_kses_post( $field['label'] ) . '</div>';
		return;
	}

	$id    = $field['id'];
	$name  = 'tema_options[' . $id . ']';
	$attrs = '';
	if ( ! empty( $field['show_if'] ) ) {
		$attrs = ' data-show-if="' . esc_attr( $field['show_if'][0] ) . '" data-show-value="' . esc_attr( $field['show_if'][1] ) . '"';
	}
	$class = 'tema-field tema-field--' . $type . ( isset( $field['class'] ) ? ' ' . $field['class'] : '' );
	?>
	<div class="<?php echo esc_attr( $class ); ?>" data-field="<?php echo esc_attr( $id ); ?>"<?php echo $attrs; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- yukarıda kaçışlandı. ?>>
		<div class="tema-field__label">
			<label for="tema-<?php echo esc_attr( $id ); ?>"><?php echo esc_html( $field['label'] ); ?></label>
		</div>
		<div class="tema-field__control">
			<?php tema_render_control( $field, $value, $name, 'tema-' . $id ); ?>
			<?php if ( ! empty( $field['desc'] ) ) : ?>
				<p class="description"><?php echo wp_kses_post( $field['desc'] ); ?></p>
			<?php endif; ?>
		</div>
	</div>
	<?php
}

/**
 * Bir alanın kontrolünü (input) çizer. Repeater alt alanları da bunu kullanır.
 *
 * @param array  $field   Alan tanımı.
 * @param mixed  $value   Değer.
 * @param string $name    input name.
 * @param string $html_id input id.
 */
function tema_render_control( $field, $value, $name, $html_id ) {
	$type        = $field['type'];
	$placeholder = isset( $field['placeholder'] ) ? $field['placeholder'] : '';

	switch ( $type ) {

		case 'text':
		case 'url':
		case 'email':
		case 'tel':
			$input_type = 'text' === $type ? 'text' : $type;
			printf(
				'<input type="%1$s" id="%2$s" name="%3$s" value="%4$s" placeholder="%5$s" class="regular-text tema-input">',
				esc_attr( $input_type ),
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( (string) $value ),
				esc_attr( $placeholder )
			);
			break;

		case 'password':
			// Kayıtlı şifre asla geri basılmaz.
			printf(
				'<input type="password" id="%1$s" name="%2$s" value="" autocomplete="new-password" placeholder="%3$s" class="regular-text tema-input">',
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( '' !== (string) $value ? __( '•••••••• (kayıtlı; değiştirmek için yazın)', 'tema' ) : '' )
			);
			break;

		case 'textarea':
			printf(
				'<textarea id="%1$s" name="%2$s" rows="4" class="large-text tema-input" placeholder="%3$s">%4$s</textarea>',
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( $placeholder ),
				esc_textarea( (string) $value )
			);
			break;

		case 'editor':
			wp_editor(
				(string) $value,
				str_replace( '-', '_', $html_id ),
				array(
					'textarea_name' => $name,
					'textarea_rows' => 8,
					'media_buttons' => true,
					'teeny'         => false,
				)
			);
			break;

		case 'number':
		case 'range':
			$min  = isset( $field['min'] ) ? $field['min'] : '';
			$max  = isset( $field['max'] ) ? $field['max'] : '';
			$step = isset( $field['step'] ) ? $field['step'] : 1;
			printf(
				'<input type="%1$s" id="%2$s" name="%3$s" value="%4$s" min="%5$s" max="%6$s" step="%7$s" class="tema-input tema-%1$s">',
				esc_attr( $type ),
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( (string) $value ),
				esc_attr( (string) $min ),
				esc_attr( (string) $max ),
				esc_attr( (string) $step )
			);
			if ( 'range' === $type ) {
				printf( '<output class="tema-range-output">%s</output>%s', esc_html( (string) $value ), esc_html( isset( $field['unit'] ) ? $field['unit'] : '' ) );
			}
			break;

		case 'select':
		case 'icon':
		case 'font':
			printf( '<select id="%1$s" name="%2$s" class="tema-input tema-select">', esc_attr( $html_id ), esc_attr( $name ) );
			foreach ( $field['options'] as $key => $label ) {
				printf( '<option value="%1$s"%2$s>%3$s</option>', esc_attr( $key ), selected( (string) $value, (string) $key, false ), esc_html( $label ) );
			}
			echo '</select>';
			if ( 'icon' === $type ) {
				echo '<span class="tema-icon-preview"><i class="' . esc_attr( (string) $value ) . '"></i></span>';
			}
			break;

		case 'radio':
			echo '<fieldset class="tema-radio">';
			foreach ( $field['options'] as $key => $label ) {
				printf(
					'<label><input type="radio" name="%1$s" value="%2$s"%3$s> %4$s</label>',
					esc_attr( $name ),
					esc_attr( $key ),
					checked( (string) $value, (string) $key, false ),
					esc_html( $label )
				);
			}
			echo '</fieldset>';
			break;

		case 'image_select':
			echo '<fieldset class="tema-image-select">';
			foreach ( $field['options'] as $key => $img ) {
				printf(
					'<label class="%1$s"><input type="radio" name="%2$s" value="%3$s"%4$s><img src="%5$s" alt="%3$s"></label>',
					esc_attr( (string) $value === (string) $key ? 'is-selected' : '' ),
					esc_attr( $name ),
					esc_attr( $key ),
					checked( (string) $value, (string) $key, false ),
					esc_url( get_theme_file_uri( $img ) )
				);
			}
			echo '</fieldset>';
			break;

		case 'checkbox':
		case 'switch':
			printf( '<input type="hidden" name="%s" value="0">', esc_attr( $name ) );
			printf(
				'<label class="%1$s"><input type="checkbox" id="%2$s" name="%3$s" value="1"%4$s><span class="tema-switch__slider" aria-hidden="true"></span></label>',
				esc_attr( 'switch' === $type ? 'tema-switch' : 'tema-checkbox' ),
				esc_attr( $html_id ),
				esc_attr( $name ),
				checked( '1', (string) $value, false )
			);
			break;

		case 'color':
			$default = isset( $field['default'] ) ? $field['default'] : '';
			printf(
				'<input type="text" id="%1$s" name="%2$s" value="%3$s" class="tema-color" data-default-color="%4$s">',
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( (string) $value ),
				esc_attr( $default )
			);
			break;

		case 'image':
			$preview = tema_img_url( $value, 'medium', true );
			?>
			<div class="tema-media" data-type="image">
				<input type="hidden" class="tema-media__value" id="<?php echo esc_attr( $html_id ); ?>" name="<?php echo esc_attr( $name ); ?>" value="<?php echo esc_attr( (string) $value ); ?>">
				<div class="tema-media__preview"><?php echo $preview ? '<img src="' . esc_url( $preview ) . '" alt="">' : ''; ?></div>
				<button type="button" class="button tema-media__select"><?php esc_html_e( 'Görsel seç', 'tema' ); ?></button>
				<button type="button" class="button-link tema-media__remove"<?php echo $value ? '' : ' hidden'; ?>><?php esc_html_e( 'Kaldır', 'tema' ); ?></button>
			</div>
			<?php
			break;

		case 'gallery':
			$ids = is_array( $value ) ? $value : array_filter( array_map( 'absint', explode( ',', (string) $value ) ) );
			?>
			<div class="tema-media tema-media--gallery" data-type="gallery">
				<input type="hidden" class="tema-media__value" id="<?php echo esc_attr( $html_id ); ?>" name="<?php echo esc_attr( $name ); ?>" value="<?php echo esc_attr( implode( ',', $ids ) ); ?>">
				<div class="tema-media__preview">
					<?php
					foreach ( $ids as $img_id ) {
						$url = wp_get_attachment_image_url( $img_id, 'thumbnail' );
						if ( $url ) {
							echo '<img src="' . esc_url( $url ) . '" alt="">';
						}
					}
					?>
				</div>
				<button type="button" class="button tema-media__select"><?php esc_html_e( 'Galeri düzenle', 'tema' ); ?></button>
				<button type="button" class="button-link tema-media__remove"<?php echo $ids ? '' : ' hidden'; ?>><?php esc_html_e( 'Temizle', 'tema' ); ?></button>
			</div>
			<?php
			break;

		case 'page':
			wp_dropdown_pages(
				array(
					'name'              => esc_attr( $name ),
					'id'                => esc_attr( $html_id ),
					'selected'          => absint( $value ),
					'show_option_none'  => esc_html__( '— Seçin —', 'tema' ),
					'option_none_value' => '0',
					'class'             => 'tema-input',
				)
			);
			break;

		case 'menu':
			$menus = wp_get_nav_menus();
			printf( '<select id="%1$s" name="%2$s" class="tema-input"><option value="0">%3$s</option>', esc_attr( $html_id ), esc_attr( $name ), esc_html__( '— Seçin —', 'tema' ) );
			foreach ( $menus as $menu ) {
				printf( '<option value="%1$d"%2$s>%3$s</option>', (int) $menu->term_id, selected( absint( $value ), (int) $menu->term_id, false ), esc_html( $menu->name ) );
			}
			echo '</select>';
			break;

		case 'code':
			$can = current_user_can( 'unfiltered_html' );
			printf(
				'<textarea id="%1$s" name="%2$s" rows="8" class="large-text code tema-code" data-mode="%3$s"%4$s>%5$s</textarea>',
				esc_attr( $html_id ),
				esc_attr( $name ),
				esc_attr( isset( $field['mode'] ) ? $field['mode'] : 'html' ),
				$can ? '' : ' readonly',
				esc_textarea( (string) $value )
			);
			if ( ! $can ) {
				echo '<p class="description">' . esc_html__( 'Bu alanı düzenleme yetkiniz yok.', 'tema' ) . '</p>';
			}
			break;

		case 'sortable':
			$value = is_array( $value ) ? $value : array();
			// Config'e sonradan eklenen bölümler listenin sonuna (kapalı) eklenir.
			foreach ( $field['options'] as $key => $label ) {
				if ( ! array_key_exists( $key, $value ) ) {
					$value[ $key ] = '0';
				}
			}
			echo '<ul class="tema-sortable">';
			foreach ( $value as $key => $on ) {
				if ( ! isset( $field['options'][ $key ] ) ) {
					continue;
				}
				printf(
					'<li class="tema-sortable__item"><span class="dashicons dashicons-menu tema-sortable__handle" aria-hidden="true"></span><span class="tema-sortable__label">%1$s</span><input type="hidden" name="%2$s[%3$s]" value="0"><label class="tema-switch"><input type="checkbox" name="%2$s[%3$s]" value="1"%4$s><span class="tema-switch__slider" aria-hidden="true"></span></label></li>',
					esc_html( $field['options'][ $key ] ),
					esc_attr( $name ),
					esc_attr( $key ),
					checked( '1', (string) $on, false )
				);
			}
			echo '</ul>';
			break;

		case 'repeater':
			tema_render_repeater( $field, is_array( $value ) ? $value : array(), $name );
			break;
	}
}

/**
 * Repeater alanı.
 *
 * @param array  $field Alan tanımı.
 * @param array  $rows  Satırlar.
 * @param string $name  input name kökü.
 */
function tema_render_repeater( $field, $rows, $name ) {
	$title_field = isset( $field['title_field'] ) ? $field['title_field'] : '';
	?>
	<div class="tema-repeater" data-name="<?php echo esc_attr( $name ); ?>" data-title-field="<?php echo esc_attr( $title_field ); ?>">
		<input type="hidden" name="<?php echo esc_attr( $name ); ?>[__empty]" value="1">
		<div class="tema-repeater__rows">
			<?php
			foreach ( array_values( $rows ) as $i => $row ) {
				tema_render_repeater_row( $field, $row, $name, $i );
			}
			?>
		</div>
		<script type="text/html" class="tema-repeater__template">
			<?php tema_render_repeater_row( $field, array(), $name, '__i__' ); ?>
		</script>
		<button type="button" class="button tema-repeater__add">
			<span class="dashicons dashicons-plus-alt2" aria-hidden="true"></span>
			<?php echo esc_html( isset( $field['button'] ) ? $field['button'] : __( 'Öğe ekle', 'tema' ) ); ?>
		</button>
	</div>
	<?php
}

/**
 * Tek repeater satırı.
 *
 * @param array      $field Alan tanımı.
 * @param array      $row   Satır değerleri.
 * @param string     $name  input name kökü.
 * @param int|string $i     Satır indeksi veya şablon için "__i__".
 */
function tema_render_repeater_row( $field, $row, $name, $i ) {
	$title_field = isset( $field['title_field'] ) ? $field['title_field'] : '';
	$title       = ( $title_field && ! empty( $row[ $title_field ] ) ) ? $row[ $title_field ] : __( '(başlıksız)', 'tema' );
	?>
	<div class="tema-repeater__row is-collapsed">
		<div class="tema-repeater__head">
			<span class="dashicons dashicons-menu tema-repeater__handle" aria-hidden="true"></span>
			<button type="button" class="tema-repeater__toggle"><span class="tema-repeater__title"><?php echo esc_html( $title ); ?></span></button>
			<button type="button" class="button-link tema-repeater__clone" title="<?php esc_attr_e( 'Çoğalt', 'tema' ); ?>"><span class="dashicons dashicons-admin-page"></span></button>
			<button type="button" class="button-link tema-repeater__remove" title="<?php esc_attr_e( 'Sil', 'tema' ); ?>"><span class="dashicons dashicons-trash"></span></button>
		</div>
		<div class="tema-repeater__body">
			<?php
			foreach ( $field['fields'] as $sub ) {
				$sub_value = isset( $row[ $sub['id'] ] ) ? $row[ $sub['id'] ] : ( isset( $sub['default'] ) ? $sub['default'] : '' );
				$sub_name  = $name . '[' . $i . '][' . $sub['id'] . ']';
				$sub_id    = 'tema-' . $field['id'] . '-' . $i . '-' . $sub['id'];
				?>
				<div class="tema-subfield tema-field--<?php echo esc_attr( $sub['type'] ); ?>" data-sub="<?php echo esc_attr( $sub['id'] ); ?>">
					<label for="<?php echo esc_attr( $sub_id ); ?>"><?php echo esc_html( $sub['label'] ); ?></label>
					<?php tema_render_control( $sub, $sub_value, $sub_name, $sub_id ); ?>
				</div>
				<?php
			}
			?>
		</div>
	</div>
	<?php
}
```

## inc/admin/sanitize.php

```php
<?php
/**
 * Panel değerlerinin temizlenmesi.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Settings API sanitize callback.
 * - Sadece config'te tanımlı alanlar kaydedilir (bilinmeyen anahtarlar atılır).
 * - Panelden gelmeyen kayıtlarda (içe aktarma, sıfırlama) eksik alanlar varsayılana bırakılır.
 *
 * @param mixed $input Gelen değer.
 * @return array
 */
function tema_sanitize_options( $input ) {
	if ( ! is_array( $input ) ) {
		return tema_saved_options( true );
	}

	$from_panel = ! empty( $input['__panel'] );
	unset( $input['__panel'] );

	$old    = get_option( 'tema_options', array() );
	$old    = is_array( $old ) ? $old : array();
	$output = $from_panel ? $old : array();

	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $field ) {
			if ( empty( $field['id'] ) ) {
				continue;
			}
			$id = $field['id'];

			if ( ! array_key_exists( $id, $input ) ) {
				continue; // Panelde: eskisi kalır. İçe aktarmada: varsayılan kullanılır.
			}

			$old_value     = array_key_exists( $id, $old ) ? $old[ $id ] : null;
			$output[ $id ] = tema_sanitize_field( $field, $input[ $id ], $old_value );
		}
	}

	// Şifre alanları dışa aktarmaya girmez; içe aktarma ve sıfırlama dışında kayıtlı şifre korunur.
	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $field ) {
			if ( isset( $field['type'], $field['id'] ) && 'password' === $field['type'] && ! array_key_exists( $field['id'], $output ) && ! empty( $old[ $field['id'] ] ) && empty( $input['__reset'] ) ) {
				$output[ $field['id'] ] = $old[ $field['id'] ];
			}
		}
	}

	return $output;
}


/**
 * Tek bir alanı türüne göre temizler.
 *
 * @param array $field     Alan tanımı.
 * @param mixed $value     Gelen değer.
 * @param mixed $old_value Önceki değer.
 * @return mixed
 */
function tema_sanitize_field( $field, $value, $old_value = null ) {
	$default = isset( $field['default'] ) ? $field['default'] : '';

	switch ( $field['type'] ) {
		case 'text':
			return sanitize_text_field( (string) $value );

		case 'textarea':
			return sanitize_textarea_field( (string) $value );

		case 'editor':
			return wp_kses_post( (string) $value );

		case 'url':
			$value = trim( (string) $value );
			// Çapa (#bolum) ve göreli (/sayfa) linklere izin ver.
			if ( '' !== $value && ( '#' === $value[0] || '/' === $value[0] ) ) {
				return sanitize_text_field( $value );
			}
			return esc_url_raw( $value );

		case 'email':
			return sanitize_email( (string) $value );

		case 'tel':
			return trim( preg_replace( '/[^0-9+\s()\-]/', '', (string) $value ) );

		case 'number':
		case 'range':
			$step = isset( $field['step'] ) ? (float) $field['step'] : 1;
			$num  = ( floor( $step ) === $step ) ? (int) $value : (float) $value;
			if ( isset( $field['min'] ) ) {
				$num = max( $field['min'], $num );
			}
			if ( isset( $field['max'] ) ) {
				$num = min( $field['max'], $num );
			}
			return $num;

		case 'select':
		case 'radio':
		case 'image_select':
		case 'icon':
		case 'font':
			$value = (string) $value;
			return array_key_exists( $value, $field['options'] ) ? $value : $default;

		case 'checkbox':
		case 'switch':
			return '1' === (string) $value ? '1' : '0';

		case 'color':
			$color = sanitize_hex_color( (string) $value );
			return $color ? $color : $default;

		case 'image':
			// Ek ID'si veya (varsayılan) tema dosya yolu.
			if ( is_numeric( $value ) ) {
				return absint( $value );
			}
			$value = (string) $value;
			if ( '' === $value ) {
				return '';
			}
			return ( 0 === strpos( $value, 'assets/' ) ) ? sanitize_text_field( $value ) : esc_url_raw( $value );

		case 'gallery':
			$ids = is_array( $value ) ? $value : explode( ',', (string) $value );
			return implode( ',', array_filter( array_map( 'absint', $ids ) ) );

		case 'page':
		case 'menu':
			return absint( $value );

		case 'code':
			if ( ! current_user_can( 'unfiltered_html' ) ) {
				return null === $old_value ? '' : $old_value;
			}
			$value = (string) $value;
			if ( isset( $field['mode'] ) && 'json' === $field['mode'] && '' !== trim( $value ) ) {
				json_decode( $value );
				if ( JSON_ERROR_NONE !== json_last_error() ) {
					add_settings_error(
						'tema_options',
						'tema_json_' . $field['id'],
						/* translators: 1: alan adı, 2: JSON hata mesajı */
						sprintf( __( '%1$s: JSON geçersiz (%2$s). Eski değer korundu.', 'tema' ), $field['label'], json_last_error_msg() )
					);
					return null === $old_value ? '' : $old_value;
				}
			}
			return $value;

		case 'password':
			$value = (string) $value;
			if ( '' === $value ) {
				return null === $old_value ? '' : $old_value; // Boş = değiştirme.
			}
			if ( null !== $old_value && $value === $old_value ) {
				return $old_value; // Zaten şifreli kayıtlı değer (sıfırlama yolu): tekrar şifreleme.
			}
			return tema_encrypt( $value );

		case 'sortable':
			$out = array();
			if ( is_array( $value ) ) {
				foreach ( $value as $key => $on ) {
					if ( array_key_exists( $key, $field['options'] ) ) {
						$out[ $key ] = '1' === (string) $on ? '1' : '0';
					}
				}
			}
			foreach ( $field['options'] as $key => $label ) {
				if ( ! array_key_exists( $key, $out ) ) {
					$out[ $key ] = isset( $default[ $key ] ) ? $default[ $key ] : '0';
				}
			}
			return $out;

		case 'repeater':
			$rows = array();
			if ( is_array( $value ) ) {
				unset( $value['__empty'] );
				foreach ( $value as $row ) {
					if ( ! is_array( $row ) ) {
						continue;
					}
					$clean    = array();
					$has_data = false;
					foreach ( $field['fields'] as $sub ) {
						$sub_value          = isset( $row[ $sub['id'] ] ) ? $row[ $sub['id'] ] : '';
						$clean[ $sub['id'] ] = tema_sanitize_field( $sub, $sub_value );
						if ( '' !== $clean[ $sub['id'] ] && '0' !== $clean[ $sub['id'] ] && 0 !== $clean[ $sub['id'] ] ) {
							$has_data = true;
						}
					}
					if ( $has_data ) {
						$rows[] = $clean;
					}
				}
			}
			return $rows; // Boş dizi = kullanıcı tüm öğeleri sildi (geçerli değer).
	}

	return sanitize_text_field( (string) $value );
}
```

## inc/admin/import-export.php

```php
<?php
/**
 * Dışa aktarma, içe aktarma, sıfırlama.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Yedekleme sayfası.
 */
function tema_backup_render() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	// phpcs:ignore WordPress.Security.NonceVerification.Recommended
	$msg = isset( $_GET['tema_msg'] ) ? sanitize_key( $_GET['tema_msg'] ) : '';
	$messages = array(
		'imported' => array( 'success', __( 'Ayarlar içe aktarıldı.', 'tema' ) ),
		'reset'    => array( 'success', __( 'Ayarlar varsayılana döndürüldü.', 'tema' ) ),
		'invalid'  => array( 'error', __( 'Geçersiz dosya. Bu temadan dışa aktarılmış bir JSON dosyası yükleyin.', 'tema' ) ),
	);
	?>
	<div class="wrap tema-panel tema-panel--simple">
		<h1><?php esc_html_e( 'Yedekleme', 'tema' ); ?></h1>
		<?php
		if ( isset( $messages[ $msg ] ) ) {
			printf( '<div class="notice notice-%1$s is-dismissible"><p>%2$s</p></div>', esc_attr( $messages[ $msg ][0] ), esc_html( $messages[ $msg ][1] ) );
		}
		?>
		<div class="tema-card">
			<h2><?php esc_html_e( 'Dışa aktar', 'tema' ); ?></h2>
			<p><?php esc_html_e( 'Tüm tema ayarlarını bir JSON dosyası olarak indirin. Görseller medya kütüphanesi ID\'si olarak kaydedilir.', 'tema' ); ?></p>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<input type="hidden" name="action" value="tema_export">
				<?php wp_nonce_field( 'tema_export', 'tema_export_nonce' ); ?>
				<?php submit_button( __( 'Ayarları indir', 'tema' ), 'secondary', 'submit', false ); ?>
			</form>
		</div>

		<div class="tema-card">
			<h2><?php esc_html_e( 'İçe aktar', 'tema' ); ?></h2>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" enctype="multipart/form-data">
				<input type="hidden" name="action" value="tema_import">
				<?php wp_nonce_field( 'tema_import', 'tema_import_nonce' ); ?>
				<p><input type="file" name="tema_import_file" accept=".json,application/json" required></p>
				<?php submit_button( __( 'İçe aktar', 'tema' ), 'secondary', 'submit', false ); ?>
			</form>
		</div>

		<div class="tema-card tema-card--danger">
			<h2><?php esc_html_e( 'Tümünü sıfırla', 'tema' ); ?></h2>
			<p><?php esc_html_e( 'Tüm ayarlar temanın varsayılan değerlerine döner. Bu işlem geri alınamaz; önce dışa aktarmanız önerilir.', 'tema' ); ?></p>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<input type="hidden" name="action" value="tema_reset">
				<input type="hidden" name="tab" value="__all">
				<?php wp_nonce_field( 'tema_reset', 'tema_reset_nonce' ); ?>
				<button type="submit" class="button button-link-delete tema-confirm-reset"><?php esc_html_e( 'Tüm ayarları sıfırla', 'tema' ); ?></button>
			</form>
		</div>
	</div>
	<?php
}

/**
 * Dışa aktarma.
 */
function tema_handle_export() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Yetkiniz yok.', 'tema' ), 403 );
	}
	check_admin_referer( 'tema_export', 'tema_export_nonce' );

	$data = array(
		'_theme'   => get_template(),
		'_version' => wp_get_theme()->get( 'Version' ),
		'_date'    => gmdate( 'c' ),
		'options'  => tema_saved_options( true ),
	);
	// Şifreler (SMTP vb.) dışa aktarılmaz.
	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $field ) {
			if ( isset( $field['type'], $field['id'] ) && 'password' === $field['type'] ) {
				unset( $data['options'][ $field['id'] ] );
			}
		}
	}

	nocache_headers();
	header( 'Content-Type: application/json; charset=utf-8' );
	header( 'Content-Disposition: attachment; filename=' . get_template() . '-ayarlar-' . gmdate( 'Y-m-d' ) . '.json' );
	echo wp_json_encode( $data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	exit;
}
add_action( 'admin_post_tema_export', 'tema_handle_export' );

/**
 * İçe aktarma.
 */
function tema_handle_import() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Yetkiniz yok.', 'tema' ), 403 );
	}
	check_admin_referer( 'tema_import', 'tema_import_nonce' );

	$back = admin_url( 'admin.php?page=tema-yedek' );

	if ( empty( $_FILES['tema_import_file']['tmp_name'] ) || ! is_uploaded_file( $_FILES['tema_import_file']['tmp_name'] ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		wp_safe_redirect( add_query_arg( 'tema_msg', 'invalid', $back ) );
		exit;
	}
	if ( $_FILES['tema_import_file']['size'] > 2 * MB_IN_BYTES ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		wp_safe_redirect( add_query_arg( 'tema_msg', 'invalid', $back ) );
		exit;
	}

	$raw  = file_get_contents( $_FILES['tema_import_file']['tmp_name'] ); // phpcs:ignore WordPress.WP.AlternativeFunctions, WordPress.Security.ValidatedSanitizedInput
	$data = json_decode( (string) $raw, true );

	if ( ! is_array( $data ) || empty( $data['options'] ) || ! is_array( $data['options'] ) || ( isset( $data['_theme'] ) && get_template() !== $data['_theme'] ) ) {
		wp_safe_redirect( add_query_arg( 'tema_msg', 'invalid', $back ) );
		exit;
	}

	// update_option, register_setting'teki sanitize callback'i çalıştırır.
	update_option( 'tema_options', $data['options'] );

	wp_safe_redirect( add_query_arg( 'tema_msg', 'imported', $back ) );
	exit;
}
add_action( 'admin_post_tema_import', 'tema_handle_import' );

/**
 * Sıfırlama: tek sekme veya tümü.
 */
function tema_handle_reset() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Yetkiniz yok.', 'tema' ), 403 );
	}
	check_admin_referer( 'tema_reset', 'tema_reset_nonce' );

	$tab = isset( $_POST['tab'] ) ? sanitize_key( wp_unslash( $_POST['tab'] ) ) : '';

	if ( '__all' === $tab ) {
		delete_option( 'tema_options' );
		wp_safe_redirect( add_query_arg( 'tema_msg', 'reset', admin_url( 'admin.php?page=tema-yedek' ) ) );
		exit;
	}

	$config = tema_panel_config();
	if ( isset( $config[ $tab ] ) ) {
		$saved = get_option( 'tema_options', array() );
		$saved = is_array( $saved ) ? $saved : array();
		foreach ( $config[ $tab ]['fields'] as $field ) {
			if ( ! empty( $field['id'] ) ) {
				unset( $saved[ $field['id'] ] );
			}
		}
		$saved['__reset'] = 1; // Şifre alanları da sıfırlansın.
		// update_option sanitize callback'ten geçer. Panelden gelmeyen kayıtta callback
		// sadece gönderilen anahtarları yazar; silinen anahtarlar için tema_opt() varsayılanı döndürür.
		update_option( 'tema_options', $saved );
	}

	wp_safe_redirect( admin_url( 'admin.php?page=tema-panel&settings-updated=true#' . $tab ) );
	exit;
}
add_action( 'admin_post_tema_reset', 'tema_handle_reset' );
```

## inc/admin/system-info.php

```php
<?php
/**
 * Sistem Bilgisi ve demo sayfaları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Tema için gerekli sayfalar: slug => [başlık, şablon dosyası, içerik, SEO].
 * SEO (isteğe bağlı): orijinal HTML sayfasının <title>, meta description ve JSON-LD'si.
 * plan.md'deki sayfa listesine göre doldurulur.
 *
 * @return array
 */
function tema_required_pages() {
	return array(
		'anasayfa'   => array( __( 'Ana Sayfa', 'tema' ), '', '' ), // SEO'su Tema Paneli > SEO'da.
		'blog'       => array( __( 'Blog', 'tema' ), '', '' ),
		'hakkimizda' => array(
			__( 'Hakkımızda', 'tema' ),
			'page-templates/hakkimizda.php',
			'ORİJİNAL HAKKIMIZDA İÇERİĞİ (HTML)',
			array(
				'title'  => 'ORİJİNAL hakkimizda.html TITLE',
				'desc'   => 'ORİJİNAL hakkimizda.html META DESCRIPTION',
				'schema' => '', // Orijinal sayfada JSON-LD varsa girintili JSON; yoksa boş (ilk yayında üretilir).
			),
		),
		'iletisim'   => array( __( 'İletişim', 'tema' ), 'page-templates/iletisim.php', '' ), // Şablon formu basar.
		'teklif-al'  => array( __( 'Teklif Al', 'tema' ), '', '[tema_form id="teklif"]' ),
	);
}

/**
 * Eksik sayfaları oluşturur. Mevcut sayfalara asla dokunmaz.
 *
 * @return int Oluşturulan sayfa sayısı.
 */
function tema_create_pages() {
	$created = 0;
	foreach ( tema_required_pages() as $slug => $page ) {
		if ( get_page_by_path( $slug ) ) {
			continue;
		}
		$id = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_status'  => 'publish',
				'post_name'    => $slug,
				'post_title'   => $page[0],
				'post_content' => $page[2],
			)
		);
		if ( $id && ! is_wp_error( $id ) ) {
			if ( $page[1] ) {
				update_post_meta( $id, '_wp_page_template', $page[1] );
			}
			// Orijinal sayfanın SEO verisi (wp_insert_post sırasındaki otomatik üretimin üzerine yazılır).
			if ( ! empty( $page[3] ) && is_array( $page[3] ) ) {
				$map = array(
					'title'  => '_tema_seo_title',
					'desc'   => '_tema_seo_desc',
					'schema' => '_tema_schema',
				);
				foreach ( $map as $k => $meta ) {
					if ( ! empty( $page[3][ $k ] ) ) {
						update_post_meta( $id, $meta, wp_slash( $page[3][ $k ] ) );
					}
				}
				update_post_meta( $id, '_tema_seo_init', gmdate( 'c' ) );
			}
			++$created;
		}
	}

	// Okuma ayarları henüz yapılmamışsa ana sayfa / blog ata.
	if ( 'page' !== get_option( 'show_on_front' ) ) {
		$front = get_page_by_path( 'anasayfa' );
		$blog  = get_page_by_path( 'blog' );
		if ( $front ) {
			update_option( 'show_on_front', 'page' );
			update_option( 'page_on_front', $front->ID );
		}
		if ( $blog ) {
			update_option( 'page_for_posts', $blog->ID );
		}
	}

	return $created;
}

/**
 * Tema ilk etkinleştirildiğinde eksik sayfaları oluştur.
 */
function tema_maybe_create_pages() {
	if ( get_option( 'tema_pages_created' ) ) {
		return;
	}
	tema_create_pages();
	tema_create_default_menus();
	update_option( 'tema_pages_created', 1, false );
}
add_action( 'after_switch_theme', 'tema_maybe_create_pages' );

/**
 * "Demo sayfalarını oluştur" düğmesi.
 */
function tema_handle_create_pages() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Yetkiniz yok.', 'tema' ), 403 );
	}
	check_admin_referer( 'tema_pages', 'tema_pages_nonce' );
	$n = tema_create_pages();
	wp_safe_redirect( add_query_arg( 'tema_created', $n, admin_url( 'admin.php?page=tema-sistem' ) ) );
	exit;
}
add_action( 'admin_post_tema_pages', 'tema_handle_create_pages' );

/**
 * Sistem Bilgisi sayfası.
 */
function tema_system_render() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	global $wpdb;
	$theme   = wp_get_theme();
	$plugins = get_option( 'active_plugins', array() );
	$menus   = get_registered_nav_menus();
	$locs    = get_nav_menu_locations();

	$rows = array(
		__( 'Tema sürümü', 'tema' )        => $theme->get( 'Version' ),
		__( 'WordPress sürümü', 'tema' )   => get_bloginfo( 'version' ),
		__( 'PHP sürümü', 'tema' )         => PHP_VERSION,
		__( 'MySQL sürümü', 'tema' )       => $wpdb->db_version(),
		__( 'Bellek limiti', 'tema' )      => WP_MEMORY_LIMIT,
		__( 'Maks. yükleme', 'tema' )      => size_format( wp_max_upload_size() ),
		__( 'Kalıcı bağlantılar', 'tema' ) => get_option( 'permalink_structure' ) ? get_option( 'permalink_structure' ) : __( 'Düz (önerilmez)', 'tema' ),
		__( 'Ana sayfa', 'tema' )          => 'page' === get_option( 'show_on_front' ) ? get_the_title( (int) get_option( 'page_on_front' ) ) : __( 'Son yazılar', 'tema' ),
		__( 'Etkin eklentiler', 'tema' )   => count( $plugins ),
	);
	?>
	<div class="wrap tema-panel tema-panel--simple">
		<h1><?php esc_html_e( 'Sistem Bilgisi', 'tema' ); ?></h1>
		<?php
		// phpcs:ignore WordPress.Security.NonceVerification.Recommended
		if ( isset( $_GET['tema_created'] ) ) {
			// phpcs:ignore WordPress.Security.NonceVerification.Recommended
			printf( '<div class="notice notice-success is-dismissible"><p>%s</p></div>', esc_html( sprintf( /* translators: %d: sayı */ __( '%d sayfa oluşturuldu.', 'tema' ), absint( $_GET['tema_created'] ) ) ) );
		}
		?>
		<div class="tema-card">
			<table class="widefat striped">
				<tbody>
				<?php foreach ( $rows as $label => $val ) : ?>
					<tr><th><?php echo esc_html( $label ); ?></th><td><?php echo esc_html( (string) $val ); ?></td></tr>
				<?php endforeach; ?>
				</tbody>
			</table>
		</div>

		<div class="tema-card">
			<h2><?php esc_html_e( 'Gerekli sayfalar', 'tema' ); ?></h2>
			<table class="widefat striped">
				<tbody>
				<?php foreach ( tema_required_pages() as $slug => $page ) : ?>
					<?php $p = get_page_by_path( $slug ); ?>
					<tr>
						<th><?php echo esc_html( $page[0] ); ?></th>
						<td><?php echo $p ? '<span class="tema-ok">✓</span> <a href="' . esc_url( get_edit_post_link( $p->ID ) ) . '">' . esc_html__( 'Düzenle', 'tema' ) . '</a>' : '<span class="tema-missing">✗ ' . esc_html__( 'Yok', 'tema' ) . '</span>'; ?></td>
					</tr>
				<?php endforeach; ?>
				</tbody>
			</table>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<input type="hidden" name="action" value="tema_pages">
				<?php wp_nonce_field( 'tema_pages', 'tema_pages_nonce' ); ?>
				<?php submit_button( __( 'Eksik sayfaları oluştur', 'tema' ), 'secondary', 'submit', false ); ?>
			</form>
		</div>

		<div class="tema-card">
			<h2><?php esc_html_e( 'Menü konumları', 'tema' ); ?></h2>
			<table class="widefat striped">
				<tbody>
				<?php foreach ( $menus as $loc => $label ) : ?>
					<tr>
						<th><?php echo esc_html( $label ); ?></th>
						<td><?php echo ! empty( $locs[ $loc ] ) ? '<span class="tema-ok">✓</span> ' . esc_html( wp_get_nav_menu_object( $locs[ $loc ] )->name ) : '<span class="tema-missing">✗ ' . esc_html__( 'Atanmamış', 'tema' ) . '</span> <a href="' . esc_url( admin_url( 'nav-menus.php?action=locations' ) ) . '">' . esc_html__( 'Ata', 'tema' ) . '</a>'; ?></td>
					</tr>
				<?php endforeach; ?>
				</tbody>
			</table>
		</div>
	</div>
	<?php
}
```

## assets/admin/panel.js

```js
/* global jQuery, wp, temaPanel */
( function ( $ ) {
	'use strict';

	var $form = $( '#tema-panel-form' );
	var dirty = false;

	/* ---------- Sekmeler ---------- */
	function openTab( id ) {
		var $tab = $( '.tema-panel__tab[data-tab="' + id + '"]' );
		if ( ! $tab.length ) {
			return;
		}
		$( '.tema-panel__tab' ).removeClass( 'is-active' ).attr( 'aria-selected', 'false' );
		$tab.addClass( 'is-active' ).attr( 'aria-selected', 'true' );
		$( '.tema-panel__section' ).removeClass( 'is-active' );
		$( '#tema-tab-' + id ).addClass( 'is-active' );
		try { localStorage.setItem( 'temaPanelTab', id ); } catch ( e ) {}
		// Gizli sekmede başlatılan kod editörlerini yenile.
		$( '#tema-tab-' + id + ' .CodeMirror' ).each( function () {
			if ( this.CodeMirror ) { this.CodeMirror.refresh(); }
		} );
	}

	$( document ).on( 'click', '.tema-panel__tab', function ( e ) {
		e.preventDefault();
		var id = $( this ).data( 'tab' );
		history.replaceState( null, '', '#' + id );
		openTab( id );
	} );

	var initial = window.location.hash.replace( '#', '' );
	if ( ! initial ) {
		try { initial = localStorage.getItem( 'temaPanelTab' ) || ''; } catch ( e ) {}
	}
	if ( initial ) {
		openTab( initial );
	}

	// Kayıttan sonra aynı sekmeye dön.
	$form.on( 'submit', function () {
		dirty = false;
		var active = $( '.tema-panel__tab.is-active' ).data( 'tab' );
		var $ref = $form.find( 'input[name="_wp_http_referer"]' );
		if ( active && $ref.length ) {
			$ref.val( $ref.val().split( '#' )[0] + '#' + active );
		}
	} );

	/* ---------- Kaydedilmemiş değişiklik uyarısı ---------- */
	function markDirty() {
		dirty = true;
		$( '.tema-panel__dirty' ).prop( 'hidden', false );
	}
	$form.on( 'change input', ':input', markDirty );
	window.addEventListener( 'beforeunload', function ( e ) {
		if ( dirty ) {
			e.preventDefault();
			e.returnValue = temaPanel.i18n.unsaved;
		}
	} );

	/* ---------- Koşullu alanlar ---------- */
	function applyConditions() {
		$( '[data-show-if]' ).each( function () {
			var $f = $( this );
			var dep = $f.data( 'show-if' );
			var want = String( $f.data( 'show-value' ) );
			var $dep = $form.find( '[name="tema_options[' + dep + ']"]' ).not( '[type=hidden]' );
			var val;
			if ( $dep.is( ':checkbox' ) ) {
				val = $dep.is( ':checked' ) ? '1' : '0';
			} else if ( $dep.is( ':radio' ) ) {
				val = $dep.filter( ':checked' ).val();
			} else {
				val = $dep.val();
			}
			$f.toggle( String( val ) === want );
		} );
	}
	$form.on( 'change', ':input', applyConditions );
	applyConditions();

	/* ---------- Renk seçici ---------- */
	function initColors( $scope ) {
		$scope.find( '.tema-color' ).not( '.wp-color-picker' ).wpColorPicker( {
			change: markDirty,
			clear: markDirty
		} );
	}
	initColors( $( document ) );

	/* ---------- Kaydırıcı ---------- */
	$( document ).on( 'input', '.tema-range', function () {
		$( this ).siblings( '.tema-range-output' ).text( this.value );
	} );

	/* ---------- Görselli seçim ---------- */
	$( document ).on( 'change', '.tema-image-select input', function () {
		$( this ).closest( '.tema-image-select' ).find( 'label' ).removeClass( 'is-selected' );
		$( this ).closest( 'label' ).addClass( 'is-selected' );
	} );

	/* ---------- İkon önizleme ---------- */
	$( document ).on( 'change', '.tema-field--icon select', function () {
		$( this ).siblings( '.tema-icon-preview' ).find( 'i' ).attr( 'class', this.value );
	} );

	/* ---------- Medya seçici ---------- */
	$( document ).on( 'click', '.tema-media__select', function ( e ) {
		e.preventDefault();
		var $box = $( this ).closest( '.tema-media' );
		var isGallery = 'gallery' === $box.data( 'type' );
		var $input = $box.find( '.tema-media__value' );
		var $preview = $box.find( '.tema-media__preview' );

		var frame = wp.media( {
			title: isGallery ? temaPanel.i18n.selectMany : temaPanel.i18n.select,
			button: { text: temaPanel.i18n.use },
			library: { type: 'image' },
			multiple: isGallery ? 'add' : false
		} );

		frame.on( 'open', function () {
			var ids = String( $input.val() || '' ).split( ',' );
			var selection = frame.state().get( 'selection' );
			ids.forEach( function ( id ) {
				id = parseInt( id, 10 );
				if ( id ) {
					var att = wp.media.attachment( id );
					att.fetch();
					selection.add( att );
				}
			} );
		} );

		frame.on( 'select', function () {
			var items = frame.state().get( 'selection' ).toJSON();
			$preview.empty();
			var ids = items.map( function ( item ) {
				var url = ( item.sizes && ( item.sizes.thumbnail || item.sizes.medium ) || item ).url;
				$preview.append( $( '<img alt="">' ).attr( 'src', url ) );
				return item.id;
			} );
			$input.val( isGallery ? ids.join( ',' ) : ( ids[0] || '' ) ).trigger( 'change' );
			$box.find( '.tema-media__remove' ).prop( 'hidden', ! ids.length );
		} );

		frame.open();
	} );

	$( document ).on( 'click', '.tema-media__remove', function ( e ) {
		e.preventDefault();
		var $box = $( this ).closest( '.tema-media' );
		$box.find( '.tema-media__value' ).val( '' ).trigger( 'change' );
		$box.find( '.tema-media__preview' ).empty();
		$( this ).prop( 'hidden', true );
	} );

	/* ---------- Kod editörü ---------- */
	if ( temaPanel.codeEditor && wp.codeEditor ) {
		$( '.tema-code' ).not( '[readonly]' ).each( function () {
			var mode = $( this ).data( 'mode' );
			var settings = $.extend( true, {}, temaPanel.codeEditor );
			settings.codemirror = $.extend( {}, settings.codemirror, {
				mode: 'css' === mode ? 'css' : ( 'javascript' === mode ? 'javascript' : ( 'json' === mode ? { name: 'javascript', json: true } : 'htmlmixed' ) )
			} );
			var editor = wp.codeEditor.initialize( this, settings );
			editor.codemirror.on( 'change', function ( cm ) {
				cm.save();
				markDirty();
			} );
		} );
	}

	/* ---------- Sıralanabilir bölümler ---------- */
	$( '.tema-sortable' ).sortable( {
		handle: '.tema-sortable__handle',
		axis: 'y',
		update: markDirty
	} );

	/* ---------- Repeater ---------- */
	function reindex( $rep ) {
		var base = $rep.data( 'name' );
		var esc = base.replace( /[[\]]/g, '\\$&' );
		var re = new RegExp( '^' + esc + '\\[(\\d+|__i__)\\]' );
		$rep.find( '.tema-repeater__rows > .tema-repeater__row' ).each( function ( i ) {
			$( this ).find( '[name]' ).each( function () {
				this.name = this.name.replace( re, base + '[' + i + ']' );
			} );
			$( this ).find( '[id]' ).each( function () {
				this.id = this.id.replace( /-(\d+|__i__)-/, '-' + i + '-' );
			} );
			$( this ).find( 'label[for]' ).each( function () {
				this.htmlFor = this.htmlFor.replace( /-(\d+|__i__)-/, '-' + i + '-' );
			} );
		} );
	}

	function updateTitle( $row ) {
		var field = $row.closest( '.tema-repeater' ).data( 'title-field' );
		if ( ! field ) {
			return;
		}
		var val = $row.find( '[data-sub="' + field + '"] :input' ).first().val();
		$row.find( '.tema-repeater__title' ).text( val || temaPanel.i18n.untitled );
	}

	function initRepeater( $rep ) {
		$rep.find( '.tema-repeater__rows' ).sortable( {
			handle: '.tema-repeater__handle',
			axis: 'y',
			update: function () {
				reindex( $rep );
				markDirty();
			}
		} );
	}

	$( '.tema-repeater' ).each( function () {
		initRepeater( $( this ) );
	} );

	$( document ).on( 'click', '.tema-repeater__add', function () {
		var $rep = $( this ).closest( '.tema-repeater' );
		var html = $rep.children( '.tema-repeater__template' ).html();
		var $row = $( $.parseHTML( $.trim( html ) ) );
		$row.removeClass( 'is-collapsed' );
		$rep.find( '.tema-repeater__rows' ).append( $row );
		reindex( $rep );
		initColors( $row );
		markDirty();
	} );

	$( document ).on( 'click', '.tema-repeater__remove', function () {
		if ( ! window.confirm( temaPanel.i18n.confirmDel ) ) {
			return;
		}
		var $rep = $( this ).closest( '.tema-repeater' );
		$( this ).closest( '.tema-repeater__row' ).remove();
		reindex( $rep );
		markDirty();
	} );

	$( document ).on( 'click', '.tema-repeater__clone', function () {
		var $rep = $( this ).closest( '.tema-repeater' );
		var $row = $( this ).closest( '.tema-repeater__row' );
		// Renk seçici sarmalayıcısını kopyalamamak için şablondan yeni satır üretip değerleri aktar.
		var html = $rep.children( '.tema-repeater__template' ).html();
		var $copy = $( $.parseHTML( $.trim( html ) ) );
		$row.find( '.tema-subfield' ).each( function () {
			var sub = $( this ).data( 'sub' );
			var $src = $( this );
			var $dst = $copy.find( '[data-sub="' + sub + '"]' );
			$src.find( ':input[name]' ).each( function ( idx ) {
				var $d = $dst.find( ':input[name]' ).eq( idx );
				if ( $( this ).is( ':checkbox' ) ) {
					$d.prop( 'checked', this.checked );
				} else {
					$d.val( $( this ).val() );
				}
			} );
			$dst.find( '.tema-media__preview' ).html( $src.find( '.tema-media__preview' ).html() );
		} );
		$row.after( $copy );
		reindex( $rep );
		initColors( $copy );
		updateTitle( $copy );
		markDirty();
	} );

	$( document ).on( 'click', '.tema-repeater__toggle', function () {
		$( this ).closest( '.tema-repeater__row' ).toggleClass( 'is-collapsed' );
	} );

	$( document ).on( 'input change', '.tema-repeater__body :input', function () {
		updateTitle( $( this ).closest( '.tema-repeater__row' ) );
	} );

	/* ---------- Sıfırlama onayı ---------- */
	$( document ).on( 'click', '.tema-confirm-reset', function ( e ) {
		if ( ! window.confirm( temaPanel.i18n.confirmReset ) ) {
			e.preventDefault();
			return;
		}
		dirty = false;
	} );

	/* ---------- Karakter sayacı (SEO alanları: class "tema-count tema-count-60") ---------- */
	$( '.tema-field.tema-count' ).each( function () {
		var $wrap = $( this );
		var m = ( $wrap.attr( 'class' ) || '' ).match( /tema-count-(\d+)/ );
		var limit = m ? parseInt( m[1], 10 ) : 0;
		var $input = $wrap.find( 'input[type="text"], textarea' ).first();
		var $out = $( '<span class="tema-counter"></span>' ).insertAfter( $input );
		function update() {
			var n = $input.val().length;
			$out.text( n + ' / ' + limit ).toggleClass( 'is-over', limit > 0 && n > limit );
		}
		$input.on( 'input', update );
		update();
	} );
}( jQuery ) );
```

## assets/admin/panel.css

```css
/* Tema Paneli */
.tema-panel { max-width: 1200px; }
.tema-panel__header {
	display: flex; align-items: center; justify-content: space-between; gap: 16px;
	background: #fff; border: 1px solid #dcdcde; border-radius: 8px;
	padding: 16px 20px; margin: 16px 0;
}
.tema-panel__brand { display: flex; align-items: baseline; gap: 12px; }
.tema-panel__brand h1 { margin: 0; padding: 0; font-size: 22px; }
.tema-panel__version { color: #646970; font-size: 13px; }
.tema-panel__form { position: relative; }
.tema-panel__body {
	display: grid; grid-template-columns: 220px 1fr;
	background: #fff; border: 1px solid #dcdcde; border-radius: 8px; overflow: hidden;
}
.tema-panel__tabs { background: #f6f7f7; border-right: 1px solid #dcdcde; padding: 8px 0; }
.tema-panel__tab {
	display: flex; align-items: center; gap: 10px;
	padding: 12px 18px; color: #1d2327; text-decoration: none; font-weight: 500;
	border-left: 3px solid transparent;
}
.tema-panel__tab:hover { background: #fff; color: #2271b1; }
.tema-panel__tab:focus { box-shadow: none; outline: 2px solid #2271b1; outline-offset: -2px; }
.tema-panel__tab.is-active { background: #fff; color: #2271b1; border-left-color: #2271b1; }
.tema-panel__content { padding: 8px 28px 28px; min-height: 480px; }
.tema-panel__section { display: none; }
.tema-panel__section.is-active { display: block; }
.tema-panel__section-title { font-size: 18px; margin: 16px 0 8px; padding-bottom: 12px; border-bottom: 1px solid #f0f0f1; }
.tema-field-heading {
	margin: 28px 0 4px; padding: 8px 12px; font-size: 13px; text-transform: uppercase; letter-spacing: .04em;
	background: #f6f7f7; border-radius: 4px; color: #50575e;
}
.tema-field-info { margin: 16px 0; padding: 12px 14px; background: #f0f6fc; border-left: 4px solid #72aee6; }
.tema-field { display: grid; grid-template-columns: 240px 1fr; gap: 16px; padding: 16px 0; border-bottom: 1px solid #f0f0f1; }
.tema-field__label label { font-weight: 600; }
.tema-field__control .description { margin-top: 6px; }
.tema-input.regular-text { width: 100%; max-width: 480px; }
.tema-panel__savebar {
	position: sticky; bottom: 0; z-index: 10;
	display: flex; align-items: center; justify-content: flex-end; gap: 16px;
	margin-top: 16px; padding: 12px 20px;
	background: #fff; border: 1px solid #dcdcde; border-radius: 8px; box-shadow: 0 -2px 8px rgba(0,0,0,.04);
}
.tema-panel__dirty { color: #b32d2e; font-weight: 500; }
.tema-panel__reset-tab { margin-top: 24px; text-align: right; }
.tema-counter { display: inline-block; margin-left: 8px; font-size: 12px; color: #50575e; }
.tema-counter.is-over { color: #d63638; font-weight: 600; }
.tema-tool-tabs { display: flex; flex-wrap: wrap; gap: 4px; margin: 16px 0; }
.tema-tool-tabs a { padding: 8px 14px; border: 1px solid #c3c4c7; border-radius: 4px; background: #fff; text-decoration: none; }
.tema-tool-tabs a.is-active { background: #2271b1; border-color: #2271b1; color: #fff; }
.tema-file-editor { width: 100%; min-height: 360px; font-family: Consolas, Monaco, monospace; font-size: 13px; }
.tema-status { display: inline-block; padding: 2px 8px; border-radius: 3px; font-size: 12px; font-weight: 600; }
.tema-status--ok { background: #edfaef; color: #00a32a; }
.tema-status--warn { background: #fcf9e8; color: #996800; }
.tema-status--err { background: #fcf0f1; color: #d63638; }

/* Switch */
.tema-switch { position: relative; display: inline-block; width: 42px; height: 24px; }
.tema-switch input { opacity: 0; width: 0; height: 0; position: absolute; }
.tema-switch__slider { position: absolute; inset: 0; background: #c3c4c7; border-radius: 24px; transition: .2s; cursor: pointer; }
.tema-switch__slider::before { content: ""; position: absolute; width: 18px; height: 18px; left: 3px; top: 3px; background: #fff; border-radius: 50%; transition: .2s; }
.tema-switch input:checked + .tema-switch__slider { background: #2271b1; }
.tema-switch input:checked + .tema-switch__slider::before { transform: translateX(18px); }
.tema-switch input:focus-visible + .tema-switch__slider { outline: 2px solid #2271b1; outline-offset: 2px; }
.tema-checkbox .tema-switch__slider { display: none; }

/* Medya */
.tema-media__preview { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.tema-media__preview img { max-width: 160px; max-height: 120px; border: 1px solid #dcdcde; border-radius: 4px; background: #f6f7f7; padding: 4px; object-fit: contain; }
.tema-media--gallery .tema-media__preview img { width: 72px; height: 72px; object-fit: cover; padding: 0; }
.tema-media__remove { color: #b32d2e; margin-left: 8px; }

/* Görselli seçim */
.tema-image-select { display: flex; flex-wrap: wrap; gap: 12px; }
.tema-image-select label { border: 2px solid #dcdcde; border-radius: 6px; padding: 4px; cursor: pointer; }
.tema-image-select label.is-selected { border-color: #2271b1; }
.tema-image-select input { position: absolute; opacity: 0; }
.tema-image-select img { display: block; width: 96px; height: auto; }

/* Range */
.tema-range { vertical-align: middle; width: 240px; }
.tema-range-output { display: inline-block; min-width: 32px; margin: 0 4px 0 12px; font-weight: 600; }

/* İkon */
.tema-icon-preview { display: inline-flex; width: 32px; height: 32px; align-items: center; justify-content: center; margin-left: 8px; font-size: 18px; border: 1px solid #dcdcde; border-radius: 4px; vertical-align: middle; }

/* Sortable */
.tema-sortable { margin: 0; max-width: 480px; }
.tema-sortable__item {
	display: flex; align-items: center; gap: 10px; padding: 10px 12px; margin: 0 0 6px;
	background: #fff; border: 1px solid #dcdcde; border-radius: 6px;
}
.tema-sortable__handle, .tema-repeater__handle { cursor: move; color: #8c8f94; }
.tema-sortable__label { flex: 1; font-weight: 500; }

/* Repeater */
.tema-repeater__rows { max-width: 720px; }
.tema-repeater__row { border: 1px solid #dcdcde; border-radius: 6px; margin-bottom: 8px; background: #fff; }
.tema-repeater__head { display: flex; align-items: center; gap: 8px; padding: 8px 12px; background: #f6f7f7; border-radius: 6px 6px 0 0; }
.tema-repeater__row.is-collapsed .tema-repeater__head { border-radius: 6px; }
.tema-repeater__toggle { flex: 1; text-align: left; background: none; border: 0; padding: 4px 0; font-weight: 600; cursor: pointer; }
.tema-repeater__remove { color: #b32d2e; }
.tema-repeater__body { padding: 12px 16px; }
.tema-repeater__row.is-collapsed .tema-repeater__body { display: none; }
.tema-subfield { margin-bottom: 12px; }
.tema-subfield > label { display: block; font-weight: 600; margin-bottom: 4px; }
.tema-repeater__add .dashicons { vertical-align: text-bottom; }
.ui-sortable-placeholder { border: 2px dashed #c3c4c7; visibility: visible !important; border-radius: 6px; margin-bottom: 8px; }

/* Kod */
.tema-field--code .CodeMirror { height: 200px; border: 1px solid #dcdcde; border-radius: 4px; }

/* Basit sayfalar (Yedekleme / Sistem) */
.tema-card { background: #fff; border: 1px solid #dcdcde; border-radius: 8px; padding: 8px 20px 20px; margin: 16px 0; max-width: 860px; }
.tema-card--danger { border-color: #f0b7b7; }
.tema-ok { color: #008a20; font-weight: 700; }
.tema-missing { color: #b32d2e; font-weight: 600; }

/* Mobil */
@media (max-width: 960px) {
	.tema-panel__body { grid-template-columns: 1fr; }
	.tema-panel__tabs { display: flex; overflow-x: auto; border-right: 0; border-bottom: 1px solid #dcdcde; padding: 0; }
	.tema-panel__tab { white-space: nowrap; border-left: 0; border-bottom: 3px solid transparent; }
	.tema-panel__tab.is-active { border-bottom-color: #2271b1; }
	.tema-field { grid-template-columns: 1fr; gap: 8px; }
	.tema-panel__content { padding: 8px 16px 20px; }
}
```

## Ana sayfanın tamamı panelden düzenlenir (zorunlu)

Ana sayfada **en tepeden en alta** görünen her yazı ve her görsel wp-admin'den, kod bilmeden değiştirilebilmelidir. Şablonda sabit kalan tek bir metin veya görsel bırakılmaz.

**Kapsam:**
- header: üst bilgi çubuğu metinleri, logo, header butonu, menü (Görünüm > Menüler)
- her bölüm: üst etiket/rozet ("Neden biz?"), başlık, alt başlık, paragraflar, buton metinleri ve linkleri, sayaç değerleri ve etiketleri, kart başlıkları/metinleri, liste maddeleri, ikonlar, görseller, arka plan görselleri, video linkleri, "devamını oku" gibi küçük metinler
- form başlıkları, form etiketleri ve placeholder'ları (bkz. `formlar-smtp.md`, otomatik üretilen alanlar)
- footer: tanıtım metni, sütun başlıkları, iletişim bilgileri, telif metni, footer logosu, sosyal ikonlar
- ana sayfa SEO alanları: meta title, meta description, schema (Tema Paneli > SEO)

**Kurallar:**
1. Her bölüm için panelde bir alan grubu vardır. Ana sayfada 6'dan fazla bölüm varsa her bölüm **kendi sekmesinde** olur (`'ana-hero'`, `'ana-hizmetler'`… başlıkları "Ana Sayfa › Hero" biçiminde). Bölüm sırası ve aç/kapat `front_sections` alanıyla "Ana Sayfa" sekmesinde kalır.
2. `template-parts/front/*.php` ve `front-page.php` içinde:
   - Görünür metin **yalnızca** `tema_opt()` (veya repeater satırı) üzerinden basılır. `esc_html_e( 'Sabit metin' )` kullanılmaz.
   - Her `<img>` `tema_img()` ile, her arka plan görseli `tema_img_url()` ile basılır. Şablonda sabit `<img src="...">` kalmaz. Dekoratif görseller (dalga, nokta deseni vb.) bile `image` alanı olur. Kullanıcı "tüm resimler" dedi.
   - Tekrarlayan her öğe (kartlar, sayaçlar, logolar, yorumlar, SSS, adımlar, liste maddeleri) bir **repeater**'dır. Öğe sayısı sabitlenmez.
   - Satır içi vurgu içeren başlıklar (ör. `Evcil dostunuz için <span>en iyisi</span>`) için iki yol var: başlık ve vurgu iki ayrı `text` alanı olur, ya da alan `editor` türünde olur ve `wp_kses_post` ile basılır. Markup orijinal kalmalı.
3. Her alanın `default` değeri orijinal HTML'deki metin veya görsel yoludur. Tema kurulduğunda ana sayfa orijinalle birebir aynı görünür.
4. Panel alanlarının sırası, ana sayfadaki görünüm sırasıyla aynıdır. Kullanıcı paneli yukarıdan aşağı okurken sayfayı yukarıdan aşağı okumuş olur. Her alanın `desc` değerinde gerekirse önerilen görsel boyutu yazar (ör. "1920×800 px, JPG").
5. `dogrula.py` bunu denetler:
   - ana sayfa parçalarında PHP dışında kalan sabit metin, `esc_html_e`/`_e`/`__` ile basılan görünür sabit metin, sabit `<img src>` ve `get_theme_file_uri()` ile basılan görsel → **HATA**
   - ana sayfanın (envanterdeki `index.html`) her metni ve her görsel dosyası `inc/admin/config.php` varsayılanlarında değilse → **HATA**

Menü metinleri bu kuralın dışındadır: Görünüm > Menüler'den düzenlenir. Bunun için tema etkinleştirildiğinde orijinal menü, öğeleriyle birlikte otomatik oluşturulup konumuna atanır (`tema_create_default_menus()`, `inc/admin/system-info.php`):

```php
/**
 * Orijinal menüleri öğeleriyle oluşturur ve konumlara atar (yalnızca konum boşsa).
 * Metinler ve linkler envanterdeki orijinal menüden.
 */
function tema_create_default_menus() {
	$menus = array(
		// konum => array( menü adı, array( array( metin, link ), ... ) )
		'primary' => array(
			__( 'Ana Menü', 'tema' ),
			array(
				array( 'ORİJİNAL MENÜ METNİ 1', home_url( '/' ) ),
				array( 'ORİJİNAL MENÜ METNİ 2', home_url( '/#hizmetler' ) ),
			),
		),
	);
	$locations = get_theme_mod( 'nav_menu_locations', array() );
	foreach ( $menus as $location => $menu ) {
		if ( ! empty( $locations[ $location ] ) ) {
			continue;
		}
		$exists  = wp_get_nav_menu_object( $menu[0] );
		$menu_id = $exists ? $exists->term_id : wp_create_nav_menu( $menu[0] );
		if ( is_wp_error( $menu_id ) ) {
			continue;
		}
		if ( ! $exists ) {
			foreach ( $menu[1] as $item ) {
				wp_update_nav_menu_item(
					$menu_id,
					0,
					array(
						'menu-item-title'  => $item[0],
						'menu-item-url'    => $item[1],
						'menu-item-status' => 'publish',
						'menu-item-type'   => 'custom',
					)
				);
			}
		}
		$locations[ $location ] = $menu_id;
	}
	set_theme_mod( 'nav_menu_locations', $locations );
}
```

`tema_maybe_create_pages()` bu fonksiyonu `tema_create_pages()`'ten sonra çağırır (aşağıdaki §system-info koduna bakın).

## Ön yüzde kullanım örnekleri

```php
<!-- Logo -->
<a class="logo" href="<?php echo esc_url( home_url( '/' ) ); ?>">
	<?php echo tema_img( 'logo', 'full', array( 'alt' => get_bloginfo( 'name' ), 'class' => 'logo__img', 'width' => 180, 'height' => 48 ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- tema_img kaçışlar. ?>
</a>

<!-- Telefon -->
<a href="<?php echo esc_url( tema_tel_href( tema_opt( 'phone' ) ), array( 'tel' ) ); ?>"><?php echo esc_html( tema_opt( 'phone' ) ); ?></a>

<!-- Telif ({yil}) -->
<p><?php echo esc_html( str_replace( '{yil}', wp_date( 'Y' ), tema_opt( 'copyright' ) ) ); ?></p>

<!-- Repeater -->
<?php foreach ( (array) tema_opt( 'services' ) as $item ) : ?>
	<div class="service-card">
		<?php echo tema_img( $item['icon'], 'thumbnail', array( 'alt' => '' ), true ); // phpcs:ignore ?>
		<h3><?php echo esc_html( $item['title'] ); ?></h3>
		<p><?php echo esc_html( $item['text'] ); ?></p>
		<?php if ( ! empty( $item['url'] ) ) : ?>
			<a href="<?php echo esc_url( $item['url'] ); ?>"><?php esc_html_e( 'Detaylı bilgi', 'tema' ); ?></a>
		<?php endif; ?>
	</div>
<?php endforeach; ?>

<!-- Arka plan görseli -->
<section class="hero" style="background-image:url('<?php echo esc_url( tema_img_url( 'hero_image' ) ); ?>')">

<!-- Aç/kapat -->
<?php if ( '1' === tema_opt( 'back_to_top' ) ) : ?>
	<a href="#top" class="back-to-top">↑</a>
<?php endif; ?>
```

`front-page.php`:

```php
<?php
get_header();
foreach ( tema_front_sections() as $section ) {
	get_template_part( 'template-parts/front/' . sanitize_key( $section ) );
}
get_footer();
```

## Kod ekleme alanlarının basılması

```php
/**
 * Kod Ekleme sekmesindeki kodlar.
 */
function tema_print_head_code() {
	echo tema_opt( 'code_head' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- unfiltered_html yetkisiyle kaydedildi.
	$css = tema_opt( 'custom_css' );
	if ( $css ) {
		echo '<style id="tema-custom-css">' . wp_strip_all_tags( $css ) . '</style>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	}
}
add_action( 'wp_head', 'tema_print_head_code', 99 );

/**
 * <body> sonrası kod.
 */
function tema_print_body_code() {
	echo tema_opt( 'code_body' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
}
add_action( 'wp_body_open', 'tema_print_body_code', 1 );

/**
 * </body> öncesi kod.
 */
function tema_print_footer_code() {
	echo tema_opt( 'code_footer' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
}
add_action( 'wp_footer', 'tema_print_footer_code', 99 );
```

## Panel kontrol listesi

- [ ] Yönetim menüsünde tema adıyla menü; alt menüler: Tema Ayarları, Yedekleme, Sistem Bilgisi
- [ ] Yönetici çubuğunda "Tema Paneli" kısayolu
- [ ] Tema etkinleştirilince hoş geldin bildirimi
- [ ] Her sekme açılıyor; URL hash'i ve son sekme hatırlanıyor; kayıttan sonra aynı sekmeye dönülüyor
- [ ] Her alan türü çalışıyor: medya seçici, galeri, renk, kaydırıcı, kod editörü, sayfa/menü seçimi
- [ ] Repeater: ekle, sil, çoğalt, sürükle-sırala, daralt/aç; başlık canlı güncelleniyor; tümü silinince boş kalıyor
- [ ] Sortable: bölüm sırası ve aç/kapat ön yüze yansıyor
- [ ] Koşullu alanlar (`show_if`) doğru gizleniyor/gösteriliyor
- [ ] Kaydedilmemiş değişiklik uyarısı çalışıyor
- [ ] Sekme sıfırlama ve tüm sıfırlama onay istiyor ve varsayılanlara dönüyor
- [ ] Dışa aktar → JSON iniyor; içe aktar → değerler geri geliyor; yanlış dosya reddediliyor
- [ ] Sistem Bilgisi: sürümler, gerekli sayfalar, menü konumları; eksik sayfa oluşturma çalışıyor
- [ ] Panel CSS/JS'i başka yönetim sayfalarında yüklenmiyor
- [ ] Panel mobilde (960px altı) kullanılabilir
- [ ] Yönetici olmayan kullanıcı panele erişemiyor; `unfiltered_html` yetkisi olmayan kod alanını değiştiremiyor
