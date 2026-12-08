# Gutenberg'i kapatma ve tam Klasik Editör

Bu dosyadaki kodun tamamı `inc/classic-editor.php` içine yazılır ve `functions.php`'den yüklenir.
`tema_` öneki ve `'tema'` text domain, temanın kendi önek ve slug'ıyla değiştirilir.

## Hedef

- Yazı, sayfa, tüm özel yazı türleri ve widget ekranında **hiçbir blok arayüzü yok**.
- Klasik Editör eklentisi **gerekmez**. Tema bu işi kendi yapar.
- Klasik Editör'ün **tam** sürümü kullanılır:
  - iki satır düğme her zaman açık
  - tasarımdan gelen Biçimler menüsü, renk paleti ve yazı boyutları
  - tablo düğmesi
  - Görsel/Metin sekmeleri
- Ön yüzde blok CSS'i yüklenmez. Sayfa daha hafif açılır.

## 1. Blok düzenleyiciyi kapat

```php
<?php
/**
 * Gutenberg'i tamamen kapatır, tam Klasik Editör'ü kurar.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

// Yazılar, sayfalar ve tüm yazı türleri için blok düzenleyici kapalı.
add_filter( 'use_block_editor_for_post', '__return_false', 100 );
add_filter( 'use_block_editor_for_post_type', '__return_false', 100 );

// Gutenberg eklentisi kuruluysa onun filtreleri de kapalı.
add_filter( 'gutenberg_can_edit_post', '__return_false', 100 );
add_filter( 'gutenberg_can_edit_post_type', '__return_false', 100 );

// Bileşenler (widget) ekranında klasik arayüz.
add_filter( 'use_widgets_block_editor', '__return_false', 100 );
add_filter( 'gutenberg_use_widgets_block_editor', '__return_false', 100 );

// Uzak blok desenleri ve blok dizini kapalı.
add_filter( 'should_load_remote_block_patterns', '__return_false' );
remove_action( 'enqueue_block_editor_assets', 'wp_enqueue_editor_block_directory_assets' );

/**
 * Tema desteklerinden blok özelliklerini çıkarır.
 */
function tema_remove_block_supports() {
	remove_theme_support( 'core-block-patterns' );
	remove_theme_support( 'block-templates' );
	remove_theme_support( 'block-template-parts' );
	remove_theme_support( 'widgets-block-editor' );
}
add_action( 'after_setup_theme', 'tema_remove_block_supports', 100 );

/**
 * Yönetim menüsündeki blok/desen ekranlarını gizler.
 */
function tema_remove_block_menus() {
	remove_submenu_page( 'themes.php', 'edit.php?post_type=wp_block' );
	remove_submenu_page( 'themes.php', 'site-editor.php?path=/patterns' );
	remove_submenu_page( 'themes.php', 'site-editor.php?p=/pattern' );
}
add_action( 'admin_menu', 'tema_remove_block_menus', 999 );
```

## 2. Ön yüzden blok CSS'ini kaldır

```php
/**
 * Ön yüzde blok kütüphanesi ve global styles yüklenmez.
 */
function tema_dequeue_block_assets() {
	wp_dequeue_style( 'wp-block-library' );
	wp_dequeue_style( 'wp-block-library-theme' );
	wp_dequeue_style( 'global-styles' );
	wp_dequeue_style( 'classic-theme-styles' );
	wp_dequeue_style( 'core-block-supports' );
}
add_action( 'wp_enqueue_scripts', 'tema_dequeue_block_assets', 100 );

remove_action( 'wp_enqueue_scripts', 'wp_enqueue_global_styles' );
remove_action( 'wp_footer', 'wp_enqueue_global_styles', 1 );
remove_action( 'wp_body_open', 'wp_global_styles_render_svg_filters' );
remove_action( 'wp_enqueue_scripts', 'wp_enqueue_classic_theme_styles' );
```

> Eski içerikte blok class'ları (`wp-block-*`) kalmış olabilir. Bunlar için temel uyum stilleri `assets/css/wp-bilesenleri.css` içinde bulunur (bkz. `wp-bilesenleri.md` §Eski blok içeriği). Blok kütüphanesini bu yüzden geri yükleme.

## 3. Tam TinyMCE araç çubuğu

```php
/**
 * Birinci düğme satırı.
 *
 * @param array $buttons Varsayılan düğmeler.
 * @return array
 */
function tema_mce_buttons( $buttons ) {
	return array(
		'formatselect',
		'styleselect',
		'bold',
		'italic',
		'underline',
		'strikethrough',
		'bullist',
		'numlist',
		'blockquote',
		'hr',
		'alignleft',
		'aligncenter',
		'alignright',
		'alignjustify',
		'link',
		'unlink',
		'wp_more',
		'table',
		'fullscreen',
		'wp_adv',
	);
}
add_filter( 'mce_buttons', 'tema_mce_buttons' );

/**
 * İkinci düğme satırı.
 *
 * @param array $buttons Varsayılan düğmeler.
 * @return array
 */
function tema_mce_buttons_2( $buttons ) {
	return array(
		'fontsizeselect',
		'forecolor',
		'backcolor',
		'pastetext',
		'removeformat',
		'charmap',
		'outdent',
		'indent',
		'superscript',
		'subscript',
		'undo',
		'redo',
		'wp_help',
	);
}
add_filter( 'mce_buttons_2', 'tema_mce_buttons_2' );

/**
 * Tablo eklentisi. WordPress TinyMCE'nin tablo eklentisini içermez.
 * Eklenti temayla birlikte gelir: assets/vendor/tinymce/table/plugin.min.js
 *
 * @param array $plugins Harici eklentiler.
 * @return array
 */
function tema_mce_external_plugins( $plugins ) {
	$plugins['table'] = get_theme_file_uri( 'assets/vendor/tinymce/table/plugin.min.js' );
	return $plugins;
}
add_filter( 'mce_external_plugins', 'tema_mce_external_plugins' );
```

### Tablo eklentisini indirme

WordPress'in içindeki TinyMCE sürümü 4.9.x'tir (WordPress 6.x'te 4.9.11). Eklenti **aynı ana sürümden** olmalı:

```
https://cdnjs.cloudflare.com/ajax/libs/tinymce/4.9.11/plugins/table/plugin.min.js
```

Dosyayı `assets/vendor/tinymce/table/plugin.min.js` yoluna kaydet. TinyMCE LGPL lisanslıdır; lisans notunu `assets/vendor/tinymce/LICENSE.txt` olarak ekle. İndirme mümkün değilse kullanıcıya söyle ve `table` düğmesini listeden çıkar. Düğmeyi eklentisi olmadan bırakma, editör hata verir.

WordPress'in TinyMCE sürümünü doğrulamak için: `wp-includes/js/tinymce/tinymce.min.js` dosyasının başındaki sürüm yorumu veya yönetim panelinde tarayıcı konsolunda `tinymce.majorVersion + '.' + tinymce.minorVersion`.

## 4. Editör ayarları: biçimler, renkler, boyutlar

Değerler **tasarımdan** gelir:
- renkler: envanterdeki ana renkler ve CSS değişkenleri
- boyutlar: tasarımın tipografi ölçeği
- biçimler: tasarımdaki buton, kutu, rozet ve vurgu stilleri

```php
/**
 * TinyMCE ayarları.
 *
 * @param array $init TinyMCE ayarları.
 * @return array
 */
function tema_tiny_mce_before_init( $init ) {
	// İkinci satır her zaman açık.
	$init['wordpress_adv_hidden'] = false;

	// Paragraf biçimleri (h1 sayfa başlığına aittir, içerikte h2'den başlar).
	$init['block_formats'] = 'Paragraf=p;Başlık 2=h2;Başlık 3=h3;Başlık 4=h4;Başlık 5=h5;Başlık 6=h6;Önceden biçimlendirilmiş=pre';

	// Tasarımın tipografi ölçeği.
	$init['fontsize_formats'] = '12px 14px 16px 18px 20px 24px 28px 32px 40px 48px';

	// Tasarımın renk paleti: "hex(#'siz)", "Ad" çiftleri.
	$init['textcolor_map'] = wp_json_encode(
		array(
			'1A1A2E', 'Koyu',
			'E94560', 'Ana renk',
			'0F3460', 'İkincil renk',
			'16213E', 'Lacivert',
			'FFFFFF', 'Beyaz',
			'6B7280', 'Gri',
		)
	);
	$init['textcolor_rows'] = 1;

	// Tasarımdaki stiller: "Biçimler" menüsü.
	$init['style_formats'] = wp_json_encode(
		array(
			array(
				'title'    => 'Buton (ana)',
				'selector' => 'a',
				'classes'  => 'btn btn-primary',
			),
			array(
				'title'    => 'Buton (çerçeveli)',
				'selector' => 'a',
				'classes'  => 'btn btn-outline',
			),
			array(
				'title'   => 'Vurgulu kutu',
				'block'   => 'div',
				'classes' => 'tema-kutu tema-kutu--vurgu',
				'wrapper' => true,
			),
			array(
				'title'   => 'Uyarı kutusu',
				'block'   => 'div',
				'classes' => 'tema-kutu tema-kutu--uyari',
				'wrapper' => true,
			),
			array(
				'title'   => 'Giriş paragrafı (büyük)',
				'block'   => 'p',
				'classes' => 'lead',
			),
			array(
				'title'   => 'Vurgulu metin',
				'inline'  => 'mark',
			),
			array(
				'title'   => 'Küçük not',
				'inline'  => 'small',
			),
		)
	);
	$init['style_formats_merge'] = false;

	// Tablo eklentisi ayarları.
	$init['table_default_attributes'] = wp_json_encode( array( 'class' => 'tema-tablo' ) );
	$init['table_class_list']         = wp_json_encode(
		array(
			array( 'title' => 'Standart', 'value' => 'tema-tablo' ),
			array( 'title' => 'Çizgili', 'value' => 'tema-tablo tema-tablo--cizgili' ),
		)
	);

	// Yapıştırırken Word/web stillerini temizle.
	$init['paste_as_text']                = false;
	$init['paste_remove_styles_if_webkit'] = true;
	$init['paste_webkit_styles']           = 'none';

	// Editör gövdesine tema class'ı (editor-style.css bunu hedefler).
	$init['body_class'] = ( isset( $init['body_class'] ) ? $init['body_class'] . ' ' : '' ) . 'entry-content tema-editor';

	return $init;
}
add_filter( 'tiny_mce_before_init', 'tema_tiny_mce_before_init' );
```

**Kural:** `style_formats` içindeki her class (`btn`, `tema-kutu`, `lead`, `tema-tablo` vb.) hem ön yüz CSS'inde hem `editor-style.css`'te stillenmelidir. Örnekteki class'ları **tasarımdaki gerçek class'larla** değiştir. Tasarımda buton class'ı `.button-main` ise `classes` değeri `button-main` olur.

## 5. Editör stili (editörde ön yüz görünümü)

```php
/**
 * Klasik Editör içeriği ön yüzle aynı görünsün.
 */
function tema_editor_styles() {
	add_theme_support( 'editor-styles' );
	add_editor_style(
		array(
			'assets/fonts/fonts.css', // Yerel fontlar (varsa).
			'editor-style.css',
		)
	);
}
add_action( 'after_setup_theme', 'tema_editor_styles' );
```

`editor-style.css` içeriği:
- Ön yüzdeki `.entry-content` tipografisinin kopyası: font ailesi, boyut, satır yüksekliği, renkler, başlıklar, listeler, blockquote, tablo, linkler.
- `style_formats`'taki tüm class'lar.
- Hizalama class'ları ve `wp-caption`.
- Gövde genişliği: `body.tema-editor { max-width: <içerik genişliği>; margin: 1rem auto; }`

Panel renkleri CSS değişkeni olarak kullanılıyorsa editörde de aynı değişkenleri tanımla:

```php
/**
 * Panel renklerini editöre aktarır.
 *
 * @param array $init TinyMCE ayarları.
 * @return array
 */
function tema_editor_dynamic_css( $init ) {
	$css = tema_dynamic_css_vars(); // inc/dynamic-css.php: ":root{--tema-renk-ana:#...;}"
	if ( $css ) {
		$css                  = str_replace( ':root', 'body.tema-editor', $css );
		$init['content_style'] = isset( $init['content_style'] ) ? $init['content_style'] . ' ' . $css : $css;
	}
	return $init;
}
add_filter( 'tiny_mce_before_init', 'tema_editor_dynamic_css', 20 );
```

## 6. Metin (HTML) sekmesi

Metin sekmesi (Quicktags) WordPress'te zaten vardır, kaldırma. İsteğe bağlı olarak tasarım stilleri için hızlı etiketler eklenebilir:

```php
/**
 * Metin sekmesine tasarım düğmeleri.
 */
function tema_quicktags() {
	if ( ! wp_script_is( 'quicktags' ) ) {
		return;
	}
	?>
	<script>
	QTags.addButton( 'tema_btn', 'buton', '<a class="btn btn-primary" href="#">', '</a>', '', 'Buton', 200 );
	QTags.addButton( 'tema_kutu', 'kutu', '<div class="tema-kutu tema-kutu--vurgu">', '</div>', '', 'Vurgulu kutu', 201 );
	</script>
	<?php
}
add_action( 'admin_print_footer_scripts', 'tema_quicktags', 100 );
```

## 7. Ek ayarlar

```php
// Yazı düzenleme ekranında "Görsel" sekmesi varsayılan.
add_filter( 'wp_default_editor', function () { return 'tinymce'; } );
```

Burada bir closure kullanılabilir. Tema kurallarına uymak için adlandırılmış fonksiyon tercih edilir:

```php
/**
 * Varsayılan editör sekmesi.
 *
 * @return string
 */
function tema_default_editor() {
	return 'tinymce';
}
add_filter( 'wp_default_editor', 'tema_default_editor' );
```

## Kontrol listesi

- [ ] Yazılar → Yeni Ekle: Klasik Editör açılıyor, blok arayüzü yok
- [ ] Sayfalar → Yeni Ekle: Klasik Editör açılıyor
- [ ] Varsa her CPT: Klasik Editör açılıyor
- [ ] Görünüm → Bileşenler: klasik sürükle-bırak widget ekranı
- [ ] Görünüm menüsünde "Desenler" ve blok ekranları yok
- [ ] İki satır düğme açık; Biçimler, renk, boyut ve tablo düğmeleri çalışıyor
- [ ] Biçimler menüsündeki her stil editörde ve ön yüzde tasarımdaki gibi görünüyor
- [ ] Editördeki içerik ön yüzle aynı fontta ve renkte
- [ ] Ön yüz kaynağında `wp-block-library` ve `global-styles` yok
- [ ] Tarayıcı konsolunda editör hatası yok
