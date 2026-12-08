# Hazır formlar (İletişim, Teklif Al) ve SMTP

Tema, form ve SMTP eklentilerine (Contact Form 7, WPForms, WP Mail SMTP) gerek bırakmaz. Bu dosya bunu **tam kodla** tanımlar. Kodu olduğu gibi kullan; sadece `tema_` önekini, `TEMA_` sabitini, `_tema_` meta anahtarlarını ve `'tema'` text domain'i temanın kendi değerleriyle değiştir.

Kapsam:
- **İki hazır form:** İletişim ve Teklif Al. Tema kurulduğunda sitede çalışır halde gelir:
  - "İletişim" ve "Teklif Al" sayfaları otomatik oluşturulur.
  - Formlar `[tema_form id="teklif"]` kısa koduyla Klasik Editör'de istenen her yere eklenebilir.
- **Tasarımla birebir:** tasarımda form varsa orijinal markup ve class'lar korunur. Yoksa form tasarımın input, buton ve uyarı class'larıyla üretilir.
- **Panelden yönetim (Tema Paneli > Formlar):**
  - her alanın etiketi ve placeholder'ı
  - alıcı adres(ler)i, konu, başarı ve hata mesajı, buton metni
  - Teklif formunun hizmet seçenekleri (repeater)
  - KVKK onayı
  - ziyaretçiye otomatik yanıt
  - kayıt saklama süresi
- **Gelen Mesajlar:** her gönderim yönetim panelinde listelenir. E-posta gitmese bile mesaj kaybolmaz. KVKK için saklama süresi dolunca otomatik silinir.
- **Spam koruması:** nonce, bal küpü (honeypot), 3 saniye süre kontrolü, IP başına hız sınırı.
- **JavaScript açıkken AJAX ile sayfa yenilenmeden gönderim.** JS kapalıyken normal POST + yönlendirme ile çalışır.
- **SMTP (Tema Paneli > E-posta (SMTP)):**
  - sunucu, port, şifreleme, kimlik doğrulama, kullanıcı adı, **şifrelenmiş** şifre, gönderen adı/adresi
  - test e-postası ve son hata gösterimi: SEO ve Araçlar > E-posta testi (`seo-llms-dosyalar.md`)

## Dosyalar

```
inc/form-definitions.php ← form alan tanımları + Formlar ve SMTP sekmelerinin alanları (config.php yükler)
inc/forms.php            ← çizim, kısa kod, işleyici, Gelen Mesajlar, saklama süresi
inc/smtp.php             ← phpmailer_init, gönderen, hata kaydı
assets/js/forms.js       ← AJAX gönderim
```

`functions.php`: `inc/forms.php` ve `inc/smtp.php` her istekte yüklenir (bkz. `kod-kaliplari.md` §functions.php).
`inc/enqueue.php`: `assets/js/forms.js` footer'da `defer` ile yüklenir:

```php
wp_enqueue_script( 'tema-forms', get_theme_file_uri( 'assets/js/forms.js' ), array(), filemtime( get_theme_file_path( 'assets/js/forms.js' ) ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
```

## Dönüştürme kuralları

1. **Envanterdeki her form** bir form tanımına eşlenir. İletişim formu `iletisim` olur, teklif/randevu/başvuru formu `teklif` olur. Başka türde form varsa üçüncü bir tanım eklenir: `tema_form_definitions()`'a yeni bir anahtar.
   - Alan anahtarları **orijinal formdaki `name` değerleridir**, ör. `ad`, `eposta`. Doğrulayıcı bunu arar.
   - Etiket ve placeholder varsayılanları orijinal metinlerdir.
2. **Tasarımda form varsa** orijinal markup şablonda kalır. Metinler ve gizli alanlar şu yardımcılarla basılır (§Tasarımın kendi form markup'ı):
   - `tema_form_open_attrs()`
   - `tema_form_fields()`
   - `tema_form_label()`
   - `tema_form_ph()`
   - `tema_form_message()`
3. **Tasarımda form yoksa** (genellikle Teklif Al) `tema_form_render()` formu `tema_form_classes()`'taki class'larla üretir. Bu class'lar tasarımdaki input, buton ve uyarı class'larından doldurulur. Tasarımda hiç form öğesi yoksa class'lar `tema-form…` olur ve `wp-bilesenleri.css`'te yorum formu stiliyle stillenir.
4. **Sayfalar:** `tema_required_pages()`'e (`tema-paneli.md` §system-info) şunlar eklenir:
   - `'iletisim'` → `[tema_form id="iletisim"]` (tasarımın iletişim sayfası şablonu formu zaten basıyorsa içerik boş kalır)
   - `'teklif-al'` → `[tema_form id="teklif"]`
5. **Header butonu:** Tasarımdaki "Teklif Al / Randevu" butonu varsayılan olarak teklif sayfasına bağlanır. Panelden değiştirilebilir.
6. **Sayfa önbelleği:** Önbellek eklentisi kullanılıyorsa form sayfaları önbellekten hariç tutulur. Tüm sayfalar 12 saatten uzun önbellekleniyorsa nonce süresi dolar. Bu not `KURULUM.md`'ye yazılır.

## inc/form-definitions.php

```php
<?php
/**
 * Hazır formların tanımları ve Formlar / SMTP panel sekmelerinin alanları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Form tanımları. Alan anahtarı = input name (tasarımda form varsa orijinal name değerleri).
 * label/placeholder: panel varsayılanı (orijinal metin). type: text|email|tel|textarea|select|number|date.
 * width: 'half' iki alan yan yana, 'full' tam satır.
 *
 * @return array
 */
function tema_form_definitions() {
	$defs = array(
		'iletisim' => array(
			'title'   => __( 'İletişim formu', 'tema' ),
			'subject' => __( 'Web sitesinden yeni iletişim mesajı', 'tema' ),
			'button'  => 'ORİJİNAL BUTON METNİ',
			'success' => 'ORİJİNAL BAŞARI MESAJI',
			'fields'  => array(
				'name'    => array( 'type' => 'text', 'label' => 'ORİJİNAL ETİKET', 'placeholder' => 'ORİJİNAL PLACEHOLDER', 'required' => true, 'width' => 'half', 'max' => 100 ),
				'email'   => array( 'type' => 'email', 'label' => 'ORİJİNAL ETİKET', 'placeholder' => 'ORİJİNAL PLACEHOLDER', 'required' => true, 'width' => 'half', 'max' => 150 ),
				'phone'   => array( 'type' => 'tel', 'label' => 'ORİJİNAL ETİKET', 'placeholder' => 'ORİJİNAL PLACEHOLDER', 'required' => false, 'width' => 'half', 'max' => 30 ),
				'subject' => array( 'type' => 'text', 'label' => 'ORİJİNAL ETİKET', 'placeholder' => 'ORİJİNAL PLACEHOLDER', 'required' => false, 'width' => 'half', 'max' => 150 ),
				'message' => array( 'type' => 'textarea', 'label' => 'ORİJİNAL ETİKET', 'placeholder' => 'ORİJİNAL PLACEHOLDER', 'required' => true, 'width' => 'full', 'max' => 5000 ),
			),
		),
		'teklif'   => array(
			'title'   => __( 'Teklif Al formu', 'tema' ),
			'subject' => __( 'Web sitesinden yeni teklif talebi', 'tema' ),
			'button'  => __( 'Teklif İste', 'tema' ),
			'success' => __( 'Teklif talebiniz alındı. En kısa sürede size dönüş yapacağız.', 'tema' ),
			'fields'  => array(
				'name'    => array( 'type' => 'text', 'label' => __( 'Ad Soyad', 'tema' ), 'placeholder' => __( 'Adınız ve soyadınız', 'tema' ), 'required' => true, 'width' => 'half', 'max' => 100 ),
				'company' => array( 'type' => 'text', 'label' => __( 'Firma', 'tema' ), 'placeholder' => __( 'Firma adı (isteğe bağlı)', 'tema' ), 'required' => false, 'width' => 'half', 'max' => 150 ),
				'email'   => array( 'type' => 'email', 'label' => __( 'E-posta', 'tema' ), 'placeholder' => __( 'ornek@alanadi.com', 'tema' ), 'required' => true, 'width' => 'half', 'max' => 150 ),
				'phone'   => array( 'type' => 'tel', 'label' => __( 'Telefon', 'tema' ), 'placeholder' => __( '05xx xxx xx xx', 'tema' ), 'required' => true, 'width' => 'half', 'max' => 30 ),
				'service' => array( 'type' => 'select', 'label' => __( 'Hizmet', 'tema' ), 'placeholder' => __( 'Hizmet seçin', 'tema' ), 'required' => true, 'width' => 'full', 'options_field' => 'form_teklif_services' ),
				'message' => array( 'type' => 'textarea', 'label' => __( 'Talebinizin detayları', 'tema' ), 'placeholder' => __( 'İhtiyacınızı kısaca anlatın', 'tema' ), 'required' => true, 'width' => 'full', 'max' => 5000 ),
			),
		),
	);
	return apply_filters( 'tema_form_definitions', $defs );
}

/**
 * Formlar sekmesinin alanları (tanımlardan otomatik).
 *
 * @return array
 */
function tema_form_panel_fields() {
	$fields = array(
		array( 'type' => 'info', 'label' => __( 'Formları sayfaya eklemek için Klasik Editör\'de kısa kod kullanın: [tema_form id="iletisim"] veya [tema_form id="teklif"]. Gönderimler "Gelen Mesajlar" menüsünde saklanır.', 'tema' ) ),
		array( 'type' => 'heading', 'label' => __( 'Genel', 'tema' ) ),
		array( 'id' => 'form_to', 'type' => 'text', 'label' => __( 'Alıcı e-posta adres(ler)i', 'tema' ), 'desc' => __( 'Virgülle birden fazla adres yazabilirsiniz. Boşsa site yönetici e-postası kullanılır.', 'tema' ), 'default' => '' ),
		array( 'id' => 'form_error', 'type' => 'text', 'label' => __( 'Hata mesajı', 'tema' ), 'default' => __( 'Mesajınız gönderilemedi. Lütfen alanları kontrol edip tekrar deneyin.', 'tema' ) ),
		array( 'id' => 'form_store', 'type' => 'switch', 'label' => __( 'Gönderimleri "Gelen Mesajlar"da sakla', 'tema' ), 'default' => '1' ),
		array( 'id' => 'form_retention', 'type' => 'number', 'label' => __( 'Saklama süresi (gün)', 'tema' ), 'desc' => __( 'KVKK: bu süreden eski mesajlar otomatik silinir. 0 = silme.', 'tema' ), 'min' => 0, 'max' => 3650, 'default' => 365, 'show_if' => array( 'form_store', '1' ) ),
		array( 'id' => 'form_rate', 'type' => 'number', 'label' => __( 'Aynı IP\'den 10 dakikada en fazla gönderim', 'tema' ), 'min' => 1, 'max' => 100, 'default' => 5 ),
		array( 'id' => 'kvkk_page', 'type' => 'page', 'label' => __( 'KVKK aydınlatma metni sayfası', 'tema' ), 'desc' => __( 'Seçilirse formlarda zorunlu onay kutusu çıkar.', 'tema' ), 'default' => 0 ),
		array( 'id' => 'form_kvkk_link', 'type' => 'text', 'label' => __( 'KVKK link metni', 'tema' ), 'default' => __( 'KVKK Aydınlatma Metni', 'tema' ) ),
		array( 'id' => 'form_kvkk_text', 'type' => 'text', 'label' => __( 'KVKK onay metni', 'tema' ), 'desc' => __( '{link} yazdığınız yere link gelir.', 'tema' ), 'default' => __( '{link}\'ni okudum, kişisel verilerimin işlenmesini kabul ediyorum.', 'tema' ) ),
	);

	foreach ( tema_form_definitions() as $form_id => $form ) {
		$fields[] = array( 'type' => 'heading', 'label' => $form['title'] );
		$fields[] = array( 'id' => 'form_' . $form_id . '_to', 'type' => 'text', 'label' => __( 'Bu formun alıcıları', 'tema' ), 'desc' => __( 'Boşsa genel alıcı adresleri kullanılır.', 'tema' ), 'default' => '' );
		$fields[] = array( 'id' => 'form_' . $form_id . '_subject', 'type' => 'text', 'label' => __( 'E-posta konusu', 'tema' ), 'default' => $form['subject'] );
		$fields[] = array( 'id' => 'form_' . $form_id . '_success', 'type' => 'text', 'label' => __( 'Başarı mesajı', 'tema' ), 'default' => $form['success'] );
		$fields[] = array( 'id' => 'form_' . $form_id . '_button', 'type' => 'text', 'label' => __( 'Buton metni', 'tema' ), 'default' => $form['button'] );

		foreach ( $form['fields'] as $key => $f ) {
			$fields[] = array( 'id' => 'form_' . $form_id . '_' . $key . '_label', 'type' => 'text', 'label' => sprintf( /* translators: %s: alan */ __( '"%s" etiketi', 'tema' ), $key ), 'default' => $f['label'] );
			$fields[] = array( 'id' => 'form_' . $form_id . '_' . $key . '_ph', 'type' => 'text', 'label' => sprintf( /* translators: %s: alan */ __( '"%s" placeholder', 'tema' ), $key ), 'default' => $f['placeholder'] );
			if ( ! empty( $f['options_field'] ) ) {
				$fields[] = array(
					'id'          => $f['options_field'],
					'type'        => 'repeater',
					'label'       => __( 'Seçenekler', 'tema' ),
					'button'      => __( 'Seçenek ekle', 'tema' ),
					'title_field' => 'title',
					'fields'      => array(
						array( 'id' => 'title', 'type' => 'text', 'label' => __( 'Seçenek', 'tema' ) ),
					),
					// Varsayılan: tasarımdaki hizmet adları (ana sayfa hizmetler bölümünden).
					'default'     => array(
						array( 'title' => 'ORİJİNAL HİZMET 1' ),
						array( 'title' => 'ORİJİNAL HİZMET 2' ),
					),
				);
			}
		}

		$fields[] = array( 'id' => 'form_' . $form_id . '_autoreply', 'type' => 'switch', 'label' => __( 'Ziyaretçiye otomatik yanıt gönder', 'tema' ), 'default' => '0' );
		$fields[] = array( 'id' => 'form_' . $form_id . '_autoreply_subject', 'type' => 'text', 'label' => __( 'Otomatik yanıt konusu', 'tema' ), 'default' => __( 'Mesajınızı aldık', 'tema' ), 'show_if' => array( 'form_' . $form_id . '_autoreply', '1' ) );
		$fields[] = array( 'id' => 'form_' . $form_id . '_autoreply_body', 'type' => 'textarea', 'label' => __( 'Otomatik yanıt metni', 'tema' ), 'desc' => __( '{name} yazdığınız yere ziyaretçinin adı gelir.', 'tema' ), 'default' => __( "Merhaba {name},\n\nMesajınız bize ulaştı. En kısa sürede size dönüş yapacağız.\n\nSaygılarımızla", 'tema' ), 'show_if' => array( 'form_' . $form_id . '_autoreply', '1' ) );
	}

	return $fields;
}

/**
 * E-posta (SMTP) sekmesinin alanları.
 *
 * @return array
 */
function tema_smtp_panel_fields() {
	return array(
		array( 'type' => 'info', 'label' => __( 'Sunucunun varsayılan e-posta gönderimi çoğu zaman spam klasörüne düşer veya hiç ulaşmaz. Alan adınızın e-posta hesabının SMTP bilgilerini girin. Ayarları kaydettikten sonra SEO ve Araçlar > E-posta testi\'nden deneyin.', 'tema' ) ),
		array( 'id' => 'smtp_enable', 'type' => 'switch', 'label' => __( 'SMTP ile gönder', 'tema' ), 'default' => '0' ),
		array( 'id' => 'smtp_host', 'type' => 'text', 'label' => __( 'SMTP sunucusu', 'tema' ), 'placeholder' => 'mail.alanadi.com', 'default' => '', 'show_if' => array( 'smtp_enable', '1' ) ),
		array( 'id' => 'smtp_port', 'type' => 'number', 'label' => __( 'Port', 'tema' ), 'desc' => __( 'TLS: 587 · SSL: 465 · Şifresiz: 25', 'tema' ), 'min' => 1, 'max' => 65535, 'default' => 587, 'show_if' => array( 'smtp_enable', '1' ) ),
		array(
			'id'      => 'smtp_secure',
			'type'    => 'select',
			'label'   => __( 'Şifreleme', 'tema' ),
			'options' => array(
				'tls'  => 'TLS (STARTTLS)',
				'ssl'  => 'SSL',
				'none' => __( 'Yok', 'tema' ),
			),
			'default' => 'tls',
			'show_if' => array( 'smtp_enable', '1' ),
		),
		array( 'id' => 'smtp_auth', 'type' => 'switch', 'label' => __( 'Kimlik doğrulama', 'tema' ), 'default' => '1', 'show_if' => array( 'smtp_enable', '1' ) ),
		array( 'id' => 'smtp_user', 'type' => 'text', 'label' => __( 'Kullanıcı adı', 'tema' ), 'desc' => __( 'Genellikle e-posta adresinin tamamı.', 'tema' ), 'default' => '', 'show_if' => array( 'smtp_enable', '1' ) ),
		array( 'id' => 'smtp_pass', 'type' => 'password', 'label' => __( 'Şifre', 'tema' ), 'desc' => __( 'Şifrelenerek saklanır ve dışa aktarılmaz. Daha güvenli seçenek: wp-config.php dosyasına define( \'TEMA_SMTP_PASS\', \'...\' ); yazarsanız o kullanılır.', 'tema' ), 'default' => '', 'show_if' => array( 'smtp_enable', '1' ) ),
		array( 'type' => 'heading', 'label' => __( 'Gönderen', 'tema' ) ),
		array( 'id' => 'mail_from_email', 'type' => 'email', 'label' => __( 'Gönderen e-posta', 'tema' ), 'desc' => __( 'Alan adınıza ait olmalı (SPF/DKIM). Boşsa SMTP kullanıcı adı kullanılır.', 'tema' ), 'default' => '' ),
		array( 'id' => 'mail_from_name', 'type' => 'text', 'label' => __( 'Gönderen adı', 'tema' ), 'desc' => __( 'Boşsa site adı.', 'tema' ), 'default' => '' ),
		array( 'id' => 'mail_force_from', 'type' => 'switch', 'label' => __( 'Tüm e-postalarda bu göndereni kullan', 'tema' ), 'desc' => __( 'Eklentilerin gönderdiği e-postalar dahil.', 'tema' ), 'default' => '1' ),
	);
}
```

> Tasarımda form varsa yukarıdaki `ORİJİNAL …` değerleri envanterdeki etiket, placeholder ve buton metinleriyle değiştirilir. Tasarımda olmayan alanlar tanımdan çıkarılır, tasarımdaki ek alanlar tanıma eklenir. Teklif formu tasarımda yoksa Türkçe varsayılanlar kalır.

## inc/forms.php

```php
<?php
/**
 * Hazır formlar: çizim, kısa kod, işleyici, Gelen Mesajlar.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Form öğelerinin class'ları: tasarımdaki form öğelerinden.
 * Tasarımda form öğesi yoksa tema-form… class'ları (wp-bilesenleri.css'te stillenir).
 *
 * @return array
 */
function tema_form_classes() {
	return apply_filters(
		'tema_form_classes',
		array(
			'form'     => 'ORİJİNAL-FORM-CLASSI',
			'grid'     => 'ORİJİNAL-SATIR-CLASSI',      // Alanları saran ızgara/satır.
			'group'    => 'ORİJİNAL-ALAN-GRUBU-CLASSI', // Etiket + input sarmalayıcı.
			'half'     => 'ORİJİNAL-YARIM-SÜTUN-CLASSI',
			'full'     => 'ORİJİNAL-TAM-SÜTUN-CLASSI',
			'label'    => 'ORİJİNAL-ETİKET-CLASSI',
			'input'    => 'ORİJİNAL-INPUT-CLASSI',
			'textarea' => 'ORİJİNAL-TEXTAREA-CLASSI',
			'select'   => 'ORİJİNAL-SELECT-CLASSI',
			'check'    => 'ORİJİNAL-CHECKBOX-CLASSI',
			'button'   => 'ORİJİNAL-BUTON-CLASSI',
			'success'  => 'ORİJİNAL-BAŞARI-UYARI-CLASSI',
			'error'    => 'ORİJİNAL-HATA-UYARI-CLASSI',
		)
	);
}

/**
 * Panelden okunan etiket.
 *
 * @param string $form_id Form.
 * @param string $key     Alan.
 * @return string
 */
function tema_form_label( $form_id, $key ) {
	return (string) tema_opt( 'form_' . $form_id . '_' . $key . '_label' );
}

/**
 * Panelden okunan placeholder.
 *
 * @param string $form_id Form.
 * @param string $key     Alan.
 * @return string
 */
function tema_form_ph( $form_id, $key ) {
	return (string) tema_opt( 'form_' . $form_id . '_' . $key . '_ph' );
}

/**
 * Bir select alanının seçenekleri.
 *
 * @param array $field Alan tanımı.
 * @return string[]
 */
function tema_form_options( $field ) {
	$out = array();
	if ( ! empty( $field['options_field'] ) ) {
		foreach ( (array) tema_opt( $field['options_field'] ) as $row ) {
			if ( ! empty( $row['title'] ) ) {
				$out[] = (string) $row['title'];
			}
		}
	} elseif ( ! empty( $field['options'] ) ) {
		$out = array_map( 'strval', (array) $field['options'] );
	}
	return $out;
}

/**
 * <form> etiketinin öznitelikleri (tasarımın kendi <form> etiketine eklenir).
 *
 * @param string $form_id Form.
 * @return string Kaçışlanmış öznitelikler.
 */
function tema_form_open_attrs( $form_id ) {
	$c = tema_form_classes();
	return sprintf(
		'method="post" action="%1$s" data-tema-form="%2$s" data-success-class="%3$s" data-error-class="%4$s" data-error-text="%5$s"',
		esc_url( admin_url( 'admin-post.php' ) ),
		esc_attr( $form_id ),
		esc_attr( $c['success'] ),
		esc_attr( $c['error'] ),
		esc_attr( tema_opt( 'form_error' ) )
	);
}

/**
 * Gizli alanlar: action, form kimliği, zaman damgası, dönüş adresi, bal küpü, nonce.
 *
 * @param string $form_id Form.
 */
function tema_form_fields( $form_id ) {
	echo '<input type="hidden" name="action" value="tema_form">';
	echo '<input type="hidden" name="tema_form_id" value="' . esc_attr( $form_id ) . '">';
	echo '<input type="hidden" name="tema_ts" value="' . esc_attr( (string) time() ) . '">';
	echo '<input type="hidden" name="tema_back" value="' . esc_url( is_singular() ? get_permalink() : home_url( '/' ) ) . '">';
	echo '<div class="tema-hp" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>Web sitesi<input type="text" name="tema_website" tabindex="-1" autocomplete="off"></label></div>';
	wp_nonce_field( 'tema_form_' . $form_id, 'tema_form_nonce', false );
}

/**
 * Mesaj kutusu: JS'in yazdığı alan + JS kapalıyken yönlendirme sonrası sunucu mesajı.
 *
 * @param string $form_id Form.
 */
function tema_form_message( $form_id ) {
	$c      = tema_form_classes();
	$status = '';
	// phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( isset( $_GET['tema_form'], $_GET['tema_status'] ) && sanitize_key( $_GET['tema_form'] ) === $form_id ) {
		$status = 'ok' === $_GET['tema_status'] ? 'ok' : 'err'; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	}
	if ( $status ) {
		$text = 'ok' === $status ? tema_opt( 'form_' . $form_id . '_success' ) : tema_opt( 'form_error' );
		printf( '<div class="tema-form-message %1$s" role="alert" aria-live="polite">%2$s</div>', esc_attr( 'ok' === $status ? $c['success'] : $c['error'] ), esc_html( $text ) );
	} else {
		echo '<div class="tema-form-message" role="alert" aria-live="polite" hidden></div>';
	}
}

/**
 * KVKK onay kutusu (KVKK sayfası seçiliyse).
 *
 * @param string $form_id Form.
 */
function tema_form_kvkk( $form_id ) {
	$page = absint( tema_opt( 'kvkk_page' ) );
	if ( ! $page ) {
		return;
	}
	$c    = tema_form_classes();
	$link = '<a href="' . esc_url( get_permalink( $page ) ) . '" target="_blank" rel="noopener">' . esc_html( tema_opt( 'form_kvkk_link' ) ) . '</a>';
	$text = str_replace( '{link}', $link, esc_html( tema_opt( 'form_kvkk_text' ) ) );
	printf(
		'<label class="%1$s"><input type="checkbox" name="kvkk" value="1" required> <span>%2$s</span></label>',
		esc_attr( $c['check'] ),
		wp_kses( $text, array( 'a' => array( 'href' => true, 'target' => true, 'rel' => true ) ) )
	);
}

/**
 * Formu tam olarak üretir (tasarımda karşılığı olmayan formlar ve kısa kod için).
 *
 * @param string $form_id Form.
 * @return string
 */
function tema_form_render( $form_id ) {
	$defs = tema_form_definitions();
	if ( ! isset( $defs[ $form_id ] ) ) {
		return '';
	}
	$c = tema_form_classes();
	ob_start();
	?>
	<form id="form-<?php echo esc_attr( $form_id ); ?>" class="<?php echo esc_attr( $c['form'] . ' tema-form tema-form--' . $form_id ); ?>" <?php echo tema_form_open_attrs( $form_id ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- içeride kaçışlandı. ?>>
		<?php tema_form_message( $form_id ); ?>
		<?php tema_form_fields( $form_id ); ?>
		<div class="<?php echo esc_attr( $c['grid'] ); ?>">
			<?php
			foreach ( $defs[ $form_id ]['fields'] as $key => $field ) :
				$html_id = 'tema-' . $form_id . '-' . $key;
				$label   = tema_form_label( $form_id, $key );
				$ph      = tema_form_ph( $form_id, $key );
				$req     = ! empty( $field['required'] );
				$width   = isset( $field['width'] ) && 'half' === $field['width'] ? $c['half'] : $c['full'];
				$max     = isset( $field['max'] ) ? (int) $field['max'] : 0;
				$autos   = array(
					'email' => 'email',
					'tel'   => 'tel',
				);
				$auto    = isset( $autos[ $field['type'] ] ) ? $autos[ $field['type'] ] : ( 'name' === $key ? 'name' : 'on' );
				?>
				<div class="<?php echo esc_attr( $c['group'] . ' ' . $width ); ?>">
					<?php if ( '' !== $label ) : ?>
						<label class="<?php echo esc_attr( $c['label'] ); ?>" for="<?php echo esc_attr( $html_id ); ?>"><?php echo esc_html( $label ); ?><?php echo $req ? ' <span aria-hidden="true">*</span>' : ''; ?></label>
					<?php endif; ?>
					<?php if ( 'textarea' === $field['type'] ) : ?>
						<textarea id="<?php echo esc_attr( $html_id ); ?>" name="<?php echo esc_attr( $key ); ?>" class="<?php echo esc_attr( $c['textarea'] ); ?>" rows="5" placeholder="<?php echo esc_attr( $ph ); ?>"<?php echo $req ? ' required' : ''; ?><?php echo $max ? ' maxlength="' . esc_attr( (string) $max ) . '"' : ''; ?>></textarea>
					<?php elseif ( 'select' === $field['type'] ) : ?>
						<select id="<?php echo esc_attr( $html_id ); ?>" name="<?php echo esc_attr( $key ); ?>" class="<?php echo esc_attr( $c['select'] ); ?>"<?php echo $req ? ' required' : ''; ?>>
							<option value=""><?php echo esc_html( $ph ); ?></option>
							<?php foreach ( tema_form_options( $field ) as $opt ) : ?>
								<option value="<?php echo esc_attr( $opt ); ?>"><?php echo esc_html( $opt ); ?></option>
							<?php endforeach; ?>
						</select>
					<?php else : ?>
						<input type="<?php echo esc_attr( $field['type'] ); ?>" id="<?php echo esc_attr( $html_id ); ?>" name="<?php echo esc_attr( $key ); ?>" class="<?php echo esc_attr( $c['input'] ); ?>" placeholder="<?php echo esc_attr( $ph ); ?>"<?php echo $req ? ' required' : ''; ?><?php echo $max ? ' maxlength="' . esc_attr( (string) $max ) . '"' : ''; ?> autocomplete="<?php echo esc_attr( $auto ); ?>">
					<?php endif; ?>
				</div>
			<?php endforeach; ?>
			<div class="<?php echo esc_attr( $c['group'] . ' ' . $c['full'] ); ?>">
				<?php tema_form_kvkk( $form_id ); ?>
				<button type="submit" class="<?php echo esc_attr( $c['button'] ); ?>"><?php echo esc_html( tema_opt( 'form_' . $form_id . '_button' ) ); ?></button>
			</div>
		</div>
	</form>
	<?php
	return (string) ob_get_clean();
}

/**
 * Kısa kod: [tema_form id="teklif"]
 *
 * @param array $atts Öznitelikler.
 * @return string
 */
function tema_form_shortcode( $atts ) {
	$atts = shortcode_atts( array( 'id' => 'iletisim' ), $atts, 'tema_form' );
	return tema_form_render( sanitize_key( $atts['id'] ) );
}
add_shortcode( 'tema_form', 'tema_form_shortcode' );

/**
 * İstemci IP'si (yalnızca hız sınırı için; saklanmaz).
 *
 * @return string
 */
function tema_form_ip() {
	return isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '0.0.0.0';
}

/**
 * Alıcı listesi.
 *
 * @param string $form_id Form.
 * @return string[]
 */
function tema_form_recipients( $form_id ) {
	$raw = trim( (string) tema_opt( 'form_' . $form_id . '_to' ) );
	$raw = '' !== $raw ? $raw : (string) tema_opt( 'form_to' );
	$out = array();
	foreach ( explode( ',', $raw ) as $addr ) {
		$addr = sanitize_email( trim( $addr ) );
		if ( is_email( $addr ) ) {
			$out[] = $addr;
		}
	}
	return $out ? $out : array( get_option( 'admin_email' ) );
}

/**
 * Gönderim işleyicisi (JS: AJAX/JSON, JS kapalı: yönlendirme).
 */
function tema_form_handle() {
	$is_ajax = ! empty( $_POST['tema_ajax'] ); // phpcs:ignore WordPress.Security.NonceVerification.Missing -- aşağıda doğrulanıyor.
	$form_id = isset( $_POST['tema_form_id'] ) ? sanitize_key( wp_unslash( $_POST['tema_form_id'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification.Missing
	$back    = isset( $_POST['tema_back'] ) ? esc_url_raw( wp_unslash( $_POST['tema_back'] ) ) : home_url( '/' ); // phpcs:ignore WordPress.Security.NonceVerification.Missing
	$back    = wp_validate_redirect( remove_query_arg( array( 'tema_form', 'tema_status' ), $back ), home_url( '/' ) );
	$defs    = tema_form_definitions();

	$respond = function ( $ok, $errors = array() ) use ( $is_ajax, $form_id, $back ) {
		$message = $ok ? tema_opt( 'form_' . $form_id . '_success' ) : tema_opt( 'form_error' );
		if ( $is_ajax ) {
			wp_send_json(
				array(
					'success' => $ok,
					'message' => $message,
					'errors'  => $errors,
				),
				$ok ? 200 : 400
			);
		}
		wp_safe_redirect( add_query_arg( array( 'tema_form' => $form_id, 'tema_status' => $ok ? 'ok' : 'err' ), $back ) . '#form-' . $form_id );
		exit;
	};

	if ( ! isset( $defs[ $form_id ] ) || ! isset( $_POST['tema_form_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['tema_form_nonce'] ) ), 'tema_form_' . $form_id ) ) {
		$respond( false );
	}

	// Bal küpü dolu veya 3 saniyeden hızlı: bot. Botu uyarmamak için başarı gibi davran.
	$ts = isset( $_POST['tema_ts'] ) ? absint( $_POST['tema_ts'] ) : 0;
	if ( ! empty( $_POST['tema_website'] ) || ( time() - $ts ) < 3 ) {
		$respond( true );
	}

	// Hız sınırı: IP başına 10 dakikada en fazla N gönderim.
	$rl_key = 'tema_rl_' . md5( tema_form_ip() . wp_salt( 'nonce' ) );
	$count  = (int) get_transient( $rl_key );
	if ( $count >= max( 1, absint( tema_opt( 'form_rate' ) ) ) ) {
		$respond( false );
	}
	set_transient( $rl_key, $count + 1, 10 * MINUTE_IN_SECONDS );

	// Doğrulama ve temizleme.
	$clean  = array();
	$errors = array();
	foreach ( $defs[ $form_id ]['fields'] as $key => $field ) {
		$raw = isset( $_POST[ $key ] ) ? wp_unslash( $_POST[ $key ] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized -- türe göre aşağıda.
		$raw = is_array( $raw ) ? '' : (string) $raw;
		switch ( $field['type'] ) {
			case 'email':
				$val = sanitize_email( $raw );
				if ( '' !== $val && ! is_email( $val ) ) {
					$errors[ $key ] = 'invalid';
				}
				break;
			case 'tel':
				$val = trim( preg_replace( '/[^0-9+\s()\-]/', '', $raw ) );
				if ( '' !== $val && strlen( preg_replace( '/\D/', '', $val ) ) < 7 ) {
					$errors[ $key ] = 'invalid';
				}
				break;
			case 'textarea':
				$val = sanitize_textarea_field( $raw );
				break;
			case 'select':
				$val = sanitize_text_field( $raw );
				if ( '' !== $val && ! in_array( $val, tema_form_options( $field ), true ) ) {
					$errors[ $key ] = 'invalid';
				}
				break;
			default:
				$val = sanitize_text_field( $raw );
		}
		if ( ! empty( $field['max'] ) && mb_strlen( $val ) > (int) $field['max'] ) {
			$val = mb_substr( $val, 0, (int) $field['max'] );
		}
		if ( ! empty( $field['required'] ) && '' === $val ) {
			$errors[ $key ] = 'required';
		}
		$clean[ $key ] = $val;
	}
	if ( absint( tema_opt( 'kvkk_page' ) ) && empty( $_POST['kvkk'] ) ) {
		$errors['kvkk'] = 'required';
	}
	if ( $errors ) {
		$respond( false, $errors );
	}

	$name  = isset( $clean['name'] ) ? $clean['name'] : '';
	$email = isset( $clean['email'] ) && is_email( $clean['email'] ) ? $clean['email'] : '';

	// 1) Kaydet (e-posta gitmese bile mesaj kaybolmasın).
	$message_id = 0;
	if ( '1' === tema_opt( 'form_store' ) ) {
		$lines = array();
		foreach ( $clean as $key => $val ) {
			$lines[] = tema_form_label( $form_id, $key ) . ': ' . $val;
		}
		$message_id = wp_insert_post(
			array(
				'post_type'    => 'tema_mesaj',
				'post_status'  => 'publish',
				'post_title'   => wp_strip_all_tags( ( '' !== $name ? $name : __( '(isimsiz)', 'tema' ) ) . ' – ' . $defs[ $form_id ]['title'] ),
				'post_content' => implode( "\n", $lines ),
			),
			false,
			false
		);
		if ( $message_id && ! is_wp_error( $message_id ) ) {
			update_post_meta( $message_id, '_tema_form', $form_id );
			update_post_meta( $message_id, '_tema_fields', wp_slash( $clean ) );
			update_post_meta( $message_id, '_tema_page', esc_url_raw( $back ) );
		} else {
			$message_id = 0;
		}
	}

	// 2) Yöneticiye e-posta.
	$rows = '';
	foreach ( $clean as $key => $val ) {
		$rows .= '<tr><th align="left" valign="top" style="padding:8px 12px;background:#f6f7f7;border-bottom:1px solid #e5e5e5;white-space:nowrap">' . esc_html( tema_form_label( $form_id, $key ) ) . '</th><td style="padding:8px 12px;border-bottom:1px solid #e5e5e5">' . nl2br( esc_html( $val ) ) . '</td></tr>';
	}
	$body  = '<div style="font-family:Arial,sans-serif;font-size:14px;color:#1d2327">';
	$body .= '<p><strong>' . esc_html( $defs[ $form_id ]['title'] ) . '</strong> · ' . esc_html( get_bloginfo( 'name' ) ) . '</p>';
	$body .= '<table cellspacing="0" cellpadding="0" style="border-collapse:collapse;width:100%;max-width:640px">' . $rows . '</table>';
	$body .= '<p style="color:#646970;font-size:12px">' . esc_html( $back ) . '</p></div>';

	$headers = array( 'Content-Type: text/html; charset=UTF-8' );
	if ( $email ) {
		$headers[] = 'Reply-To: ' . str_replace( array( "\r", "\n", '<', '>', ',' ), '', $name ) . ' <' . $email . '>';
	}
	$sent = wp_mail( tema_form_recipients( $form_id ), tema_opt( 'form_' . $form_id . '_subject' ), $body, $headers );

	if ( $message_id ) {
		update_post_meta( $message_id, '_tema_mail_status', $sent ? 'sent' : 'failed' );
	}

	// 3) Ziyaretçiye otomatik yanıt.
	if ( $sent && $email && '1' === tema_opt( 'form_' . $form_id . '_autoreply' ) ) {
		$reply = str_replace( '{name}', $name, (string) tema_opt( 'form_' . $form_id . '_autoreply_body' ) );
		wp_mail( $email, tema_opt( 'form_' . $form_id . '_autoreply_subject' ), $reply );
	}

	// E-posta gitmediyse ama mesaj kaydedildiyse ziyaretçiye başarı göster (yönetici panelde görür).
	$respond( $sent || $message_id > 0 );
}
add_action( 'admin_post_nopriv_tema_form', 'tema_form_handle' );
add_action( 'admin_post_tema_form', 'tema_form_handle' );

/**
 * Gelen Mesajlar (yönetimde görünür, sitede görünmez; sadece yöneticiler).
 */
function tema_register_messages() {
	$cap = 'manage_options';
	register_post_type(
		'tema_mesaj',
		array(
			'labels'              => array(
				'name'          => __( 'Gelen Mesajlar', 'tema' ),
				'singular_name' => __( 'Mesaj', 'tema' ),
				'menu_name'     => __( 'Gelen Mesajlar', 'tema' ),
				'all_items'     => __( 'Tüm mesajlar', 'tema' ),
				'edit_item'     => __( 'Mesaj', 'tema' ),
				'search_items'  => __( 'Mesaj ara', 'tema' ),
				'not_found'     => __( 'Henüz mesaj yok.', 'tema' ),
			),
			'public'              => false,
			'show_ui'             => true,
			'show_in_menu'        => true,
			'show_in_rest'        => false,
			'exclude_from_search' => true,
			'publicly_queryable'  => false,
			'menu_icon'           => 'dashicons-email',
			'menu_position'       => 26,
			'supports'            => array( 'title' ),
			'map_meta_cap'        => true,
			'capabilities'        => array(
				'create_posts'           => 'do_not_allow',
				'edit_posts'             => $cap,
				'edit_others_posts'      => $cap,
				'edit_published_posts'   => $cap,
				'edit_private_posts'     => $cap,
				'publish_posts'          => $cap,
				'read_private_posts'     => $cap,
				'delete_posts'           => $cap,
				'delete_others_posts'    => $cap,
				'delete_published_posts' => $cap,
				'delete_private_posts'   => $cap,
			),
		)
	);
}
add_action( 'init', 'tema_register_messages' );

/**
 * Liste sütunları.
 *
 * @param array $cols Sütunlar.
 * @return array
 */
function tema_messages_columns( $cols ) {
	return array(
		'cb'         => $cols['cb'],
		'title'      => __( 'Gönderen', 'tema' ),
		'tema_form'  => __( 'Form', 'tema' ),
		'tema_email' => __( 'E-posta', 'tema' ),
		'tema_phone' => __( 'Telefon', 'tema' ),
		'tema_mail'  => __( 'E-posta durumu', 'tema' ),
		'date'       => __( 'Tarih', 'tema' ),
	);
}
add_filter( 'manage_tema_mesaj_posts_columns', 'tema_messages_columns' );

/**
 * Sütun içerikleri.
 *
 * @param string $col     Sütun.
 * @param int    $post_id Mesaj.
 */
function tema_messages_column( $col, $post_id ) {
	$fields = (array) get_post_meta( $post_id, '_tema_fields', true );
	switch ( $col ) {
		case 'tema_form':
			$defs = tema_form_definitions();
			$form = (string) get_post_meta( $post_id, '_tema_form', true );
			echo esc_html( isset( $defs[ $form ] ) ? $defs[ $form ]['title'] : $form );
			break;
		case 'tema_email':
			if ( ! empty( $fields['email'] ) ) {
				echo '<a href="' . esc_url( 'mailto:' . $fields['email'] ) . '">' . esc_html( $fields['email'] ) . '</a>';
			}
			break;
		case 'tema_phone':
			if ( ! empty( $fields['phone'] ) ) {
				echo '<a href="' . esc_url( tema_tel_href( $fields['phone'] ), array( 'tel' ) ) . '">' . esc_html( $fields['phone'] ) . '</a>';
			}
			break;
		case 'tema_mail':
			$st = get_post_meta( $post_id, '_tema_mail_status', true );
			echo 'sent' === $st ? '<span style="color:#00a32a">✓ ' . esc_html__( 'Gönderildi', 'tema' ) . '</span>' : '<span style="color:#d63638">✗ ' . esc_html__( 'Gönderilemedi', 'tema' ) . '</span>';
			break;
	}
}
add_action( 'manage_tema_mesaj_posts_custom_column', 'tema_messages_column', 10, 2 );

/**
 * Mesaj detayı (salt okunur).
 */
function tema_message_box() {
	add_meta_box(
		'tema-mesaj-detay',
		__( 'Mesaj içeriği', 'tema' ),
		function ( $post ) {
			$fields = (array) get_post_meta( $post->ID, '_tema_fields', true );
			$form   = (string) get_post_meta( $post->ID, '_tema_form', true );
			echo '<table class="widefat striped"><tbody>';
			foreach ( $fields as $key => $val ) {
				echo '<tr><th style="width:180px">' . esc_html( tema_form_label( $form, $key ) ) . '</th><td>' . nl2br( esc_html( (string) $val ) ) . '</td></tr>';
			}
			echo '<tr><th>' . esc_html__( 'Gönderildiği sayfa', 'tema' ) . '</th><td>' . esc_html( (string) get_post_meta( $post->ID, '_tema_page', true ) ) . '</td></tr>';
			echo '</tbody></table>';
			if ( ! empty( $fields['email'] ) ) {
				echo '<p><a class="button button-primary" href="' . esc_url( 'mailto:' . $fields['email'] ) . '">' . esc_html__( 'E-postayla yanıtla', 'tema' ) . '</a></p>';
			}
		},
		'tema_mesaj',
		'normal',
		'high'
	);
}
add_action( 'add_meta_boxes_tema_mesaj', 'tema_message_box' );

/**
 * Saklama süresi dolan mesajları sil (günlük).
 */
function tema_messages_cleanup() {
	$days = absint( tema_opt( 'form_retention' ) );
	if ( ! $days ) {
		return;
	}
	$old = get_posts(
		array(
			'post_type'      => 'tema_mesaj',
			'post_status'    => 'any',
			'posts_per_page' => 200,
			'fields'         => 'ids',
			'date_query'     => array( array( 'before' => gmdate( 'Y-m-d H:i:s', time() - $days * DAY_IN_SECONDS ), 'column' => 'post_date_gmt' ) ),
		)
	);
	foreach ( $old as $id ) {
		wp_delete_post( $id, true );
	}
}
add_action( 'tema_messages_cleanup', 'tema_messages_cleanup' );

/**
 * Günlük temizliği zamanla; tema değişince kaldır.
 */
function tema_messages_schedule() {
	if ( ! wp_next_scheduled( 'tema_messages_cleanup' ) ) {
		wp_schedule_event( time() + HOUR_IN_SECONDS, 'daily', 'tema_messages_cleanup' );
	}
}
add_action( 'init', 'tema_messages_schedule' );

/**
 * Tema devre dışı kalınca zamanlanmış görevi kaldır.
 */
function tema_messages_unschedule() {
	wp_clear_scheduled_hook( 'tema_messages_cleanup' );
}
add_action( 'switch_theme', 'tema_messages_unschedule' );
```

## Tasarımın kendi form markup'ı

Tasarımda form varsa markup aynen kalır; sadece metinler, gizli alanlar ve öznitelikler yardımcılarla basılır:

```php
<form id="form-iletisim" class="ORİJİNAL-FORM-CLASSI" <?php echo tema_form_open_attrs( 'iletisim' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>>
	<?php tema_form_message( 'iletisim' ); ?>
	<?php tema_form_fields( 'iletisim' ); ?>
	<div class="ORİJİNAL-ALAN-GRUBU-CLASSI">
		<label for="ad"><?php echo esc_html( tema_form_label( 'iletisim', 'ad' ) ); ?></label>
		<input type="text" id="ad" name="ad" class="ORİJİNAL-INPUT-CLASSI" placeholder="<?php echo esc_attr( tema_form_ph( 'iletisim', 'ad' ) ); ?>" required>
	</div>
	<!-- … orijinal formdaki diğer alanlar aynı düzenle … -->
	<?php tema_form_kvkk( 'iletisim' ); ?>
	<button type="submit" class="ORİJİNAL-BUTON-CLASSI"><?php echo esc_html( tema_opt( 'form_iletisim_button' ) ); ?></button>
</form>
```

Orijinal `<form>` etiketindeki `action`, `method` ve `onsubmit` öznitelikleri kaldırılır. Bunların yerini `tema_form_open_attrs()` alır. Tasarımın kendi form JS'i varsa (ör. sahte "gönderildi" uyarısı) devre dışı bırakılır ve bu karar `plan.md`'ye yazılır.

## assets/js/forms.js

```js
/* Tema formları: sayfa yenilenmeden gönderim. JS kapalıysa form normal POST ile çalışır. */
( function () {
	'use strict';

	if ( ! window.fetch || ! window.FormData ) {
		return;
	}

	function show( form, ok, text ) {
		var box = form.querySelector( '.tema-form-message' );
		if ( ! box ) {
			return;
		}
		box.className = 'tema-form-message ' + ( ok ? form.getAttribute( 'data-success-class' ) : form.getAttribute( 'data-error-class' ) );
		box.textContent = text;
		box.hidden = false;
		box.scrollIntoView( { behavior: 'smooth', block: 'nearest' } );
	}

	function markErrors( form, errors ) {
		form.querySelectorAll( '[aria-invalid="true"]' ).forEach( function ( el ) {
			el.removeAttribute( 'aria-invalid' );
			el.classList.remove( 'is-invalid' );
		} );
		Object.keys( errors || {} ).forEach( function ( name ) {
			var el = form.querySelector( '[name="' + name + '"]' );
			if ( el ) {
				el.setAttribute( 'aria-invalid', 'true' );
				el.classList.add( 'is-invalid' );
			}
		} );
	}

	document.querySelectorAll( 'form[data-tema-form]' ).forEach( function ( form ) {
		form.addEventListener( 'submit', function ( e ) {
			e.preventDefault();
			var btn = form.querySelector( '[type="submit"]' );
			var data = new FormData( form );
			data.append( 'tema_ajax', '1' );
			if ( btn ) {
				btn.disabled = true;
				btn.setAttribute( 'aria-busy', 'true' );
			}
			fetch( form.getAttribute( 'action' ), { method: 'POST', body: data, credentials: 'same-origin' } )
				.then( function ( r ) {
					return r.json();
				} )
				.then( function ( res ) {
					show( form, !! res.success, res.message || '' );
					markErrors( form, res.errors );
					if ( res.success ) {
						form.reset();
					}
				} )
				.catch( function () {
					show( form, false, form.getAttribute( 'data-error-text' ) || '' );
				} )
				.then( function () {
					if ( btn ) {
						btn.disabled = false;
						btn.removeAttribute( 'aria-busy' );
					}
				} );
		} );
	} );
}() );
```

## inc/smtp.php

```php
<?php
/**
 * SMTP ve gönderen ayarları (eklentisiz).
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * PHPMailer'ı SMTP'ye çevirir.
 *
 * @param PHPMailer\PHPMailer\PHPMailer $phpmailer PHPMailer.
 */
function tema_smtp_init( $phpmailer ) {
	if ( '1' !== tema_opt( 'smtp_enable' ) || '' === trim( (string) tema_opt( 'smtp_host' ) ) ) {
		return;
	}
	$secure = (string) tema_opt( 'smtp_secure' );

	$phpmailer->isSMTP();
	$phpmailer->Host        = trim( (string) tema_opt( 'smtp_host' ) ); // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	$phpmailer->Port        = absint( tema_opt( 'smtp_port' ) ); // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	$phpmailer->SMTPSecure  = in_array( $secure, array( 'ssl', 'tls' ), true ) ? $secure : ''; // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	$phpmailer->SMTPAutoTLS = 'none' !== $secure; // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	$phpmailer->Timeout     = 15; // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	$phpmailer->CharSet     = 'UTF-8'; // phpcs:ignore WordPress.NamingConventions.ValidVariableName

	if ( '1' === tema_opt( 'smtp_auth' ) ) {
		$phpmailer->SMTPAuth = true; // phpcs:ignore WordPress.NamingConventions.ValidVariableName
		$phpmailer->Username = (string) tema_opt( 'smtp_user' ); // phpcs:ignore WordPress.NamingConventions.ValidVariableName
		$phpmailer->Password = defined( 'TEMA_SMTP_PASS' ) ? (string) TEMA_SMTP_PASS : tema_decrypt( tema_opt( 'smtp_pass' ) ); // phpcs:ignore WordPress.NamingConventions.ValidVariableName
	}
}
add_action( 'phpmailer_init', 'tema_smtp_init' );

/**
 * Gönderen e-posta.
 *
 * @param string $from WordPress varsayılanı (wordpress@alanadi).
 * @return string
 */
function tema_mail_from_email( $from ) {
	$opt = sanitize_email( (string) tema_opt( 'mail_from_email' ) );
	if ( ! is_email( $opt ) && is_email( (string) tema_opt( 'smtp_user' ) ) ) {
		$opt = (string) tema_opt( 'smtp_user' );
	}
	if ( ! is_email( $opt ) ) {
		return $from;
	}
	// Zorla kapalıysa sadece WordPress'in varsayılan adresini değiştir (eklentilerin göndereni korunur).
	if ( '1' !== tema_opt( 'mail_force_from' ) && 0 !== strpos( (string) $from, 'wordpress@' ) ) {
		return $from;
	}
	return $opt;
}
add_filter( 'wp_mail_from', 'tema_mail_from_email', 20 );

/**
 * Gönderen adı.
 *
 * @param string $name WordPress varsayılanı ("WordPress").
 * @return string
 */
function tema_mail_from_name( $name ) {
	$opt = trim( (string) tema_opt( 'mail_from_name' ) );
	$opt = '' !== $opt ? $opt : wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES );
	if ( '1' !== tema_opt( 'mail_force_from' ) && '' !== $name && 'WordPress' !== $name ) {
		return $name;
	}
	return $opt;
}
add_filter( 'wp_mail_from_name', 'tema_mail_from_name', 20 );

/**
 * Son gönderim hatasını sakla (SEO ve Araçlar > E-posta testi'nde gösterilir).
 *
 * @param WP_Error $error Hata.
 */
function tema_mail_failed( $error ) {
	update_option( 'tema_mail_last_error', wp_date( 'd.m.Y H:i' ) . ' – ' . $error->get_error_message(), false );
}
add_action( 'wp_mail_failed', 'tema_mail_failed' );
```

## Kontrol listesi

- [ ] Tema kurulunca "İletişim" ve "Teklif Al" sayfaları formlarıyla oluşuyor
- [ ] `[tema_form id="teklif"]` editörde istenen yerde formu basıyor
- [ ] Formların görünümü tasarımla birebir (tasarımda form yoksa tasarımın input/buton stiliyle)
- [ ] Panel > Formlar: tüm etiketler, placeholder'lar, buton metni, mesajlar, alıcılar, hizmet seçenekleri değişiyor ve sitede görünüyor
- [ ] Zorunlu alan boş / geçersiz e-posta: hata mesajı, ilgili alanda `aria-invalid`
- [ ] JS açık: sayfa yenilenmeden başarı mesajı, form temizleniyor. JS kapalı: yönlendirme sonrası mesaj
- [ ] Bal küpü dolu veya 3 sn'den hızlı gönderim e-posta üretmiyor; hız sınırı çalışıyor
- [ ] Gelen Mesajlar: her gönderim listede; sütunlar, detay, "E-postayla yanıtla"; yeni mesaj ekleme düğmesi yok; yönetici olmayan göremiyor
- [ ] E-posta HTML tablo, Reply-To ziyaretçinin adresi; otomatik yanıt açıkken ziyaretçiye gidiyor
- [ ] Saklama süresi dolan mesajlar günlük görevle siliniyor
- [ ] KVKK sayfası seçiliyken onay kutusu zorunlu
- [ ] SMTP: ayarlar kaydediliyor, şifre alanı boş görünüyor ve boş bırakılınca korunuyor; dışa aktarma JSON'unda şifre yok
- [ ] Test e-postası SMTP ile ulaşıyor; yanlış şifrede hata mesajı Araçlar sayfasında görünüyor
- [ ] Gönderen adı/adresi panelden; "tüm e-postalarda" kapalıyken eklentilerin göndereni korunuyor
