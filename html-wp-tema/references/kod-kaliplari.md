# Kod kalıpları

`tema_` öneki, `TEMA_` sabit öneki ve `'tema'` text domain her yerde temanın kendi değerleriyle değiştirilir.
Tüm PHP dosyaları `<?php` ile başlar, `defined( 'ABSPATH' ) || exit;` içerir ve **`?>` ile bitmez**.

## functions.php

```php
<?php
/**
 * Tema fonksiyonları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

define( 'TEMA_VERSION', wp_get_theme( get_template() )->get( 'Version' ) );
define( 'TEMA_DIR', get_template_directory() );
define( 'TEMA_URI', get_template_directory_uri() );

$tema_includes = array(
	'inc/options.php',
	'inc/setup.php',
	'inc/classic-editor.php',
	'inc/enqueue.php',
	'inc/dynamic-css.php',
	'inc/template-tags.php',
	'inc/nav-walker.php',
	'inc/forms.php',      // formlar-smtp.md
	'inc/smtp.php',       // formlar-smtp.md
	'inc/seo.php',        // seo-llms-dosyalar.md (başlık, meta, OG, şema, favicon)
	'inc/llms.php',       // seo-llms-dosyalar.md
	'inc/cleanup.php',
);

if ( is_admin() ) {
	$tema_includes[] = 'inc/admin/panel.php';
}

foreach ( $tema_includes as $tema_file ) {
	require_once TEMA_DIR . '/' . $tema_file;
}
unset( $tema_includes, $tema_file );
```

> `inc/admin/system-info.php` içindeki `after_switch_theme` kancası panel dosyasıyla yüklenir; tema etkinleştirme her zaman yönetim panelinde olduğu için sorun olmaz.

## inc/setup.php

```php
<?php
/**
 * Tema kurulumu.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Tema destekleri, menüler, görsel boyutları.
 */
function tema_setup() {
	load_theme_textdomain( 'tema', TEMA_DIR . '/languages' );

	add_theme_support( 'title-tag' );
	add_theme_support( 'automatic-feed-links' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'customize-selective-refresh-widgets' );
	add_theme_support(
		'html5',
		array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script', 'navigation-widgets' )
	);
	add_theme_support(
		'custom-logo',
		array(
			'width'       => 180, // Tasarımdaki logo boyutu.
			'height'      => 48,
			'flex-width'  => true,
			'flex-height' => true,
		)
	);

	register_nav_menus(
		array(
			'primary' => __( 'Ana menü', 'tema' ),
			'footer'  => __( 'Footer menü', 'tema' ),
			'mobile'  => __( 'Mobil menü (boşsa ana menü kullanılır)', 'tema' ),
		)
	);

	// Tasarımdaki görsel oranları.
	add_image_size( 'tema-card', 600, 400, true );
	add_image_size( 'tema-hero', 1920, 900, true );
}
add_action( 'after_setup_theme', 'tema_setup' );

/**
 * İçerik genişliği (embed ve büyük görseller için).
 */
function tema_content_width() {
	$GLOBALS['content_width'] = apply_filters( 'tema_content_width', 780 ); // Tasarımın içerik sütunu genişliği.
}
add_action( 'after_setup_theme', 'tema_content_width', 0 );

/**
 * Widget alanları. Markup tasarım diline göre ayarlanır.
 */
function tema_widgets_init() {
	register_sidebar(
		array(
			'name'          => __( 'Blog sidebar', 'tema' ),
			'id'            => 'sidebar-blog',
			'description'   => __( 'Blog, arşiv ve yazı sayfalarında görünür.', 'tema' ),
			'before_widget' => '<section id="%1$s" class="widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h3 class="widget-title">',
			'after_title'   => '</h3>',
		)
	);
	register_sidebar(
		array(
			'name'          => __( 'Sayfa sidebar', 'tema' ),
			'id'            => 'sidebar-page',
			'description'   => __( '"Sidebar\'lı sayfa" şablonunda görünür.', 'tema' ),
			'before_widget' => '<section id="%1$s" class="widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h3 class="widget-title">',
			'after_title'   => '</h3>',
		)
	);

	// Footer sütunları: tasarımdaki footer kolon markup'ı.
	for ( $i = 1; $i <= 4; $i++ ) {
		register_sidebar(
			array(
				/* translators: %d: sütun numarası */
				'name'          => sprintf( __( 'Footer %d. sütun', 'tema' ), $i ),
				'id'            => 'footer-' . $i,
				'before_widget' => '<div id="%1$s" class="footer-widget widget %2$s">',
				'after_widget'  => '</div>',
				'before_title'  => '<h4 class="footer-title widget-title">',
				'after_title'   => '</h4>',
			)
		);
	}
}
add_action( 'widgets_init', 'tema_widgets_init' );

/**
 * Orijinal HTML'deki body class'ları + düzen class'ları.
 *
 * @param array $classes Class'lar.
 * @return array
 */
function tema_body_classes( $classes ) {
	// Orijinal <body class="..."> değerleri (envanterden).
	// $classes[] = 'home-page';

	if ( ( is_home() || is_archive() || is_search() || is_single() ) && 'none' !== tema_opt( 'blog_sidebar' ) && is_active_sidebar( 'sidebar-blog' ) ) {
		$classes[] = 'has-sidebar';
		$classes[] = 'sidebar-' . sanitize_html_class( tema_opt( 'blog_sidebar' ) );
	}
	if ( '1' === tema_opt( 'header_sticky' ) ) {
		$classes[] = 'header-sticky';
	}
	return $classes;
}
add_filter( 'body_class', 'tema_body_classes' );

/**
 * Özet uzunluğu (panelden).
 *
 * @return int
 */
function tema_excerpt_length() {
	return absint( tema_opt( 'excerpt_length', 25 ) );
}
add_filter( 'excerpt_length', 'tema_excerpt_length', 999 );

/**
 * Özet sonu.
 *
 * @return string
 */
function tema_excerpt_more() {
	return '…';
}
add_filter( 'excerpt_more', 'tema_excerpt_more' );
```

## inc/enqueue.php

```php
<?php
/**
 * Ön yüz varlıkları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Dosya sürümü: dosya değiştikçe değişir (önbellek kırma).
 *
 * @param string $rel Tema içi yol.
 * @return string
 */
function tema_asset_ver( $rel ) {
	$path = get_theme_file_path( $rel );
	return file_exists( $path ) ? (string) filemtime( $path ) : TEMA_VERSION;
}

/**
 * Stil ve script'ler. Sıra ve bağımlılıklar orijinal HTML'deki <link>/<script> sırasıyla aynı.
 */
function tema_enqueue_assets() {
	// 1) Fontlar (yerel).
	wp_enqueue_style( 'tema-fonts', get_theme_file_uri( 'assets/fonts/fonts.css' ), array(), tema_asset_ver( 'assets/fonts/fonts.css' ) );

	// 2) Vendor CSS (orijinaldeki sırayla).
	wp_enqueue_style( 'tema-swiper', get_theme_file_uri( 'assets/vendor/swiper/swiper-bundle.min.css' ), array(), '11.1.4' );

	// 3) Tasarımın ana CSS dosyaları (orijinal sırayla).
	wp_enqueue_style( 'tema-main', get_theme_file_uri( 'assets/css/style.css' ), array( 'tema-fonts' ), tema_asset_ver( 'assets/css/style.css' ) );

	// 4) WordPress bileşen stilleri (her zaman tasarım CSS'inden sonra).
	wp_enqueue_style( 'tema-wp', get_theme_file_uri( 'assets/css/wp-bilesenleri.css' ), array( 'tema-main' ), tema_asset_ver( 'assets/css/wp-bilesenleri.css' ) );

	// 5) Vendor JS.
	wp_enqueue_script( 'tema-swiper', get_theme_file_uri( 'assets/vendor/swiper/swiper-bundle.min.js' ), array(), '11.1.4', array( 'in_footer' => true, 'strategy' => 'defer' ) );

	// 6) Tasarımın JS'i. jQuery kullanıyorsa bağımlılığa 'jquery' eklenir.
	wp_enqueue_script( 'tema-main', get_theme_file_uri( 'assets/js/main.js' ), array( 'tema-swiper' ), tema_asset_ver( 'assets/js/main.js' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );

	// Panelden JS'e veri.
	wp_localize_script(
		'tema-main',
		'temaData',
		array(
			'ajaxUrl'       => admin_url( 'admin-ajax.php' ),
			'homeUrl'       => home_url( '/' ),
			'sliderSpeed'   => absint( tema_opt( 'slider_speed', 5000 ) ),
		)
	);

	// Yorum yanıtlama.
	if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
		wp_enqueue_script( 'comment-reply' );
	}
}
add_action( 'wp_enqueue_scripts', 'tema_enqueue_assets' );

/**
 * Google Fonts kullanılıyorsa preconnect (yerel font tercih edilir).
 *
 * @param array  $urls          URL'ler.
 * @param string $relation_type İlişki türü.
 * @return array
 */
function tema_resource_hints( $urls, $relation_type ) {
	if ( 'preconnect' === $relation_type && wp_style_is( 'tema-google-fonts', 'queue' ) ) {
		$urls[] = array( 'href' => 'https://fonts.gstatic.com', 'crossorigin' );
	}
	return $urls;
}
add_filter( 'wp_resource_hints', 'tema_resource_hints', 10, 2 );
```

`in_footer`/`strategy` dizi biçimi WordPress 6.3+ gerektirir. Daha eski sürüm destekleniyorsa beşinci parametreyi `true` yap.

## inc/dynamic-css.php

Config'te `css_var` anahtarı olan her alan otomatik CSS değişkeni olur. Orijinal CSS'te ana renkler `var(--tema-renk-ana, #E94560)` biçimine çevrilir.

```php
<?php
/**
 * Panel değerlerinden CSS değişkenleri.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * :root { --değişken: değer; } metni.
 *
 * @return string
 */
function tema_dynamic_css_vars() {
	$vars = array();
	foreach ( tema_panel_config() as $tab ) {
		foreach ( $tab['fields'] as $field ) {
			if ( empty( $field['id'] ) || empty( $field['css_var'] ) ) {
				continue;
			}
			$value = tema_opt( $field['id'] );
			if ( '' === $value || null === $value ) {
				continue;
			}
			if ( 'color' === $field['type'] ) {
				$value = sanitize_hex_color( $value );
			} elseif ( in_array( $field['type'], array( 'number', 'range' ), true ) ) {
				$value = floatval( $value ) . ( isset( $field['unit'] ) ? $field['unit'] : '' );
			} elseif ( 'font' === $field['type'] ) {
				$value = preg_replace( '/[^a-zA-Z0-9\s,\'"\-]/', '', (string) $value );
			} else {
				$value = preg_replace( '/[;{}<>]/', '', (string) $value );
			}
			if ( $value && preg_match( '/^--[a-zA-Z0-9\-]+$/', $field['css_var'] ) ) {
				$vars[] = $field['css_var'] . ':' . $value . ';';
			}
		}
	}
	$vars = array_filter( $vars );
	return $vars ? ':root{' . implode( '', $vars ) . '}' : '';
}

/**
 * Değişkenleri ana stilin arkasına ekler.
 */
function tema_print_dynamic_css() {
	$css = tema_dynamic_css_vars();
	if ( $css ) {
		wp_add_inline_style( 'tema-main', $css );
	}
}
add_action( 'wp_enqueue_scripts', 'tema_print_dynamic_css', 20 );
```

## inc/nav-walker.php

Orijinal menü markup'ını birebir üretir. Class adları orijinal HTML'den alınır ve `wp_nav_menu` çağrısında parametre olarak verilir.

```php
<?php
/**
 * Orijinal menü markup'ını üreten walker.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Tasarım menüsü walker'ı.
 *
 * wp_nav_menu() içinde şu ek argümanlar kullanılır:
 * - li_class           Her <li> class'ı (ör. 'nav-item').
 * - li_parent_class    Alt menüsü olan <li> için ek class (ör. 'dropdown').
 * - a_class            Her <a> class'ı (ör. 'nav-link').
 * - a_parent_class     Alt menüsü olan <a> için ek class (ör. 'dropdown-toggle').
 * - active_class       Aktif öğe class'ı (ör. 'active'). <li> ve <a>'ya eklenir.
 * - sub_ul_class       Alt menü <ul> class'ı (ör. 'dropdown-menu').
 * - sub_li_class       Alt menü <li> class'ı.
 * - sub_a_class        Alt menü <a> class'ı (ör. 'dropdown-item').
 * - toggle_html        Alt menüsü olan öğeden sonra basılacak HTML (ör. ok ikonu / mobil aç-kapa düğmesi).
 */
class Tema_Nav_Walker extends Walker_Nav_Menu {

	/**
	 * Alt menü açılışı.
	 *
	 * @param string   $output Çıktı.
	 * @param int      $depth  Derinlik.
	 * @param stdClass $args   Argümanlar.
	 */
	public function start_lvl( &$output, $depth = 0, $args = null ) {
		$class   = isset( $args->sub_ul_class ) ? $args->sub_ul_class : 'sub-menu';
		$output .= '<ul class="' . esc_attr( $class ) . '">';
	}

	/**
	 * Alt menü kapanışı.
	 *
	 * @param string   $output Çıktı.
	 * @param int      $depth  Derinlik.
	 * @param stdClass $args   Argümanlar.
	 */
	public function end_lvl( &$output, $depth = 0, $args = null ) {
		$output .= '</ul>';
	}

	/**
	 * Öğe açılışı.
	 *
	 * @param string   $output Çıktı.
	 * @param WP_Post  $item   Menü öğesi.
	 * @param int      $depth  Derinlik.
	 * @param stdClass $args   Argümanlar.
	 * @param int      $id     ID.
	 */
	public function start_el( &$output, $item, $depth = 0, $args = null, $id = 0 ) {
		$item_classes = empty( $item->classes ) ? array() : (array) $item->classes;
		$has_children = in_array( 'menu-item-has-children', $item_classes, true );
		$is_active    = (bool) array_intersect( $item_classes, array( 'current-menu-item', 'current-menu-ancestor', 'current-menu-parent', 'current_page_item', 'current_page_parent', 'current_page_ancestor' ) );

		$li = array();
		$li[] = $depth > 0 ? ( isset( $args->sub_li_class ) ? $args->sub_li_class : '' ) : ( isset( $args->li_class ) ? $args->li_class : '' );
		if ( $has_children && ! empty( $args->li_parent_class ) ) {
			$li[] = $args->li_parent_class;
		}
		if ( $is_active && ! empty( $args->active_class ) ) {
			$li[] = $args->active_class;
		}
		// Kullanıcının menü ekranında girdiği özel CSS class'ları.
		foreach ( $item_classes as $c ) {
			if ( $c && 0 !== strpos( $c, 'menu-item' ) && 0 !== strpos( $c, 'current' ) && 0 !== strpos( $c, 'page_item' ) && 0 !== strpos( $c, 'page-item' ) ) {
				$li[] = $c;
			}
		}
		$li = array_filter( array_map( 'trim', $li ) );

		$output .= '<li' . ( $li ? ' class="' . esc_attr( implode( ' ', array_unique( $li ) ) ) . '"' : '' ) . '>';

		$a = array();
		$a[] = $depth > 0 ? ( isset( $args->sub_a_class ) ? $args->sub_a_class : '' ) : ( isset( $args->a_class ) ? $args->a_class : '' );
		if ( $has_children && ! empty( $args->a_parent_class ) && 0 === $depth ) {
			$a[] = $args->a_parent_class;
		}
		if ( $is_active && ! empty( $args->active_class ) ) {
			$a[] = $args->active_class;
		}
		$a = array_filter( array_map( 'trim', $a ) );

		$atts = array(
			'href'         => ! empty( $item->url ) ? $item->url : '',
			'class'        => $a ? implode( ' ', $a ) : '',
			'title'        => ! empty( $item->attr_title ) ? $item->attr_title : '',
			'target'       => ! empty( $item->target ) ? $item->target : '',
			'rel'          => ! empty( $item->xfn ) ? $item->xfn : ( '_blank' === $item->target ? 'noopener' : '' ),
			'aria-current' => in_array( 'current-menu-item', $item_classes, true ) ? 'page' : '',
		);
		$atts = apply_filters( 'nav_menu_link_attributes', $atts, $item, $args, $depth );

		$attr_html = '';
		foreach ( $atts as $name => $value ) {
			if ( '' === $value || null === $value ) {
				continue;
			}
			$value      = 'href' === $name ? esc_url( $value ) : esc_attr( $value );
			$attr_html .= ' ' . $name . '="' . $value . '"';
		}

		$title = apply_filters( 'the_title', $item->title, $item->ID );
		$title = apply_filters( 'nav_menu_item_title', $title, $item, $args, $depth );

		$item_output  = isset( $args->before ) ? $args->before : '';
		$item_output .= '<a' . $attr_html . '>';
		$item_output .= ( isset( $args->link_before ) ? $args->link_before : '' ) . $title . ( isset( $args->link_after ) ? $args->link_after : '' );
		$item_output .= '</a>';
		if ( $has_children && ! empty( $args->toggle_html ) ) {
			$item_output .= $args->toggle_html;
		}
		$item_output .= isset( $args->after ) ? $args->after : '';

		$output .= apply_filters( 'walker_nav_menu_start_el', $item_output, $item, $depth, $args );
	}

	/**
	 * Öğe kapanışı.
	 *
	 * @param string   $output Çıktı.
	 * @param WP_Post  $item   Menü öğesi.
	 * @param int      $depth  Derinlik.
	 * @param stdClass $args   Argümanlar.
	 */
	public function end_el( &$output, $item, $depth = 0, $args = null ) {
		$output .= '</li>';
	}
}

/**
 * Menü atanmamışsa orijinal menüyü basar (kurulumun ilk anında site bozuk görünmesin).
 *
 * @param array $args wp_nav_menu argümanları.
 */
function tema_menu_fallback( $args ) {
	// Sadece ana menüde kullanılır (diğer konumlarda fallback_cb => false).
	// Orijinal HTML'deki menü öğeleri (envanterden). Linkler WordPress'e çevrilmiş halde.
	$items = array(
		array( __( 'Ana Sayfa', 'tema' ), home_url( '/' ) ),
		array( __( 'Hakkımızda', 'tema' ), home_url( '/hakkimizda/' ) ),
		array( __( 'Hizmetler', 'tema' ), home_url( '/#hizmetler' ) ),
		array( __( 'İletişim', 'tema' ), home_url( '/iletisim/' ) ),
	);
	$ul_class = isset( $args['menu_class'] ) ? $args['menu_class'] : '';
	echo '<ul class="' . esc_attr( $ul_class ) . '">';
	foreach ( $items as $item ) {
		printf(
			'<li class="%1$s"><a class="%2$s" href="%3$s">%4$s</a></li>',
			esc_attr( isset( $args['li_class'] ) ? $args['li_class'] : '' ),
			esc_attr( isset( $args['a_class'] ) ? $args['a_class'] : '' ),
			esc_url( $item[1] ),
			esc_html( $item[0] )
		);
	}
	echo '</ul>';
}
```

Kullanım (`header.php`), orijinal markup `<ul class="navbar-nav"><li class="nav-item"><a class="nav-link active">` ise:

```php
<?php
wp_nav_menu(
	array(
		'theme_location'  => 'primary',
		'container'       => false,
		'menu_class'      => 'navbar-nav',
		'items_wrap'      => '<ul class="%2$s">%3$s</ul>',
		'depth'           => 2,
		'walker'          => new Tema_Nav_Walker(),
		'fallback_cb'     => 'tema_menu_fallback',
		'li_class'        => 'nav-item',
		'li_parent_class' => 'dropdown',
		'a_class'         => 'nav-link',
		'a_parent_class'  => 'dropdown-toggle',
		'active_class'    => 'active',
		'sub_ul_class'    => 'dropdown-menu',
		'sub_a_class'     => 'dropdown-item',
		'toggle_html'     => '<button class="submenu-toggle" aria-label="' . esc_attr__( 'Alt menüyü aç', 'tema' ) . '"></button>',
	)
);
```

> `items_wrap` ile WordPress'in `id="menu-..."` özniteliği kaldırılır; orijinalde `id` varsa `<ul id="..." class="%2$s">` yaz.

## header.php

```php
<?php
/**
 * Header.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;
?>
<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link screen-reader-text" href="#main"><?php esc_html_e( 'İçeriğe geç', 'tema' ); ?></a>

<?php if ( '1' === tema_opt( 'preloader' ) ) : ?>
	<!-- Orijinal preloader markup'ı -->
<?php endif; ?>

<?php if ( '1' === tema_opt( 'topbar' ) ) : ?>
	<!-- Orijinal üst çubuk markup'ı: telefon, e-posta, sosyal (panelden) -->
<?php endif; ?>

<header class="ORİJİNAL-HEADER-CLASSLARI">
	<!-- Orijinal header markup'ı birebir; logo tema_img('logo'), menü wp_nav_menu, buton tema_opt('header_cta_*') -->
</header>

<main id="main" class="ORİJİNAL-MAIN-CLASSI">
```

## footer.php

```php
<?php
/**
 * Footer.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;
?>
</main>

<footer class="ORİJİNAL-FOOTER-CLASSLARI">
	<div class="ORİJİNAL-FOOTER-GRID footer-cols-<?php echo esc_attr( tema_opt( 'footer_columns' ) ); ?>">
		<?php
		$tema_cols = absint( tema_opt( 'footer_columns', 4 ) );
		for ( $i = 1; $i <= $tema_cols; $i++ ) {
			echo '<div class="ORİJİNAL-FOOTER-SÜTUN-CLASSI">';
			if ( is_active_sidebar( 'footer-' . $i ) ) {
				dynamic_sidebar( 'footer-' . $i );
			} else {
				// Widget yoksa orijinal footer sütununun içeriği (panel verisiyle).
				get_template_part( 'template-parts/footer/col', (string) $i );
			}
			echo '</div>';
		}
		?>
	</div>
	<div class="ORİJİNAL-ALT-BİLGİ">
		<p><?php echo esc_html( str_replace( '{yil}', wp_date( 'Y' ), tema_opt( 'copyright' ) ) ); ?></p>
		<?php
		wp_nav_menu(
			array(
				'theme_location' => 'footer',
				'container'      => false,
				'menu_class'     => 'ORİJİNAL-FOOTER-MENÜ-CLASSI',
				'depth'          => 1,
				'fallback_cb'    => false,
			)
		);
		?>
	</div>
</footer>

<?php if ( '1' === tema_opt( 'cookie_bar' ) ) : ?>
	<?php get_template_part( 'template-parts/components/cerez-bandi' ); ?>
<?php endif; ?>

<?php wp_footer(); ?>
</body>
</html>
```

> Footer widget alanı boşken orijinal içeriğin görünmesi önemlidir: tema kurulduğu anda footer tasarımdaki gibi dolu görünür. Müşteri widget eklediğinde onun içeriği geçerli olur.

## inc/template-tags.php

```php
<?php
/**
 * Şablon yardımcıları.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Yazı tarihi.
 */
function tema_posted_on() {
	printf(
		'<time class="entry-date" datetime="%1$s">%2$s</time>',
		esc_attr( get_the_date( DATE_W3C ) ),
		esc_html( get_the_date() )
	);
}

/**
 * Yazar.
 */
function tema_posted_by() {
	if ( '1' !== tema_opt( 'show_author' ) ) {
		return;
	}
	printf(
		'<span class="byline"><a class="url fn n" href="%1$s">%2$s</a></span>',
		esc_url( get_author_posts_url( get_the_author_meta( 'ID' ) ) ),
		esc_html( get_the_author() )
	);
}

/**
 * Kategori ve etiketler.
 */
function tema_entry_terms() {
	$cats = get_the_category_list( ', ' );
	if ( $cats ) {
		echo '<span class="cat-links">' . wp_kses_post( $cats ) . '</span>';
	}
	$tags = get_the_tag_list( '', ' ' );
	if ( $tags && ! is_wp_error( $tags ) ) {
		echo '<span class="tags-links">' . wp_kses_post( $tags ) . '</span>';
	}
}

/**
 * Öne çıkan görsel (yoksa tasarımdaki yer tutucu).
 *
 * @param string $size Boyut.
 */
function tema_post_thumbnail( $size = 'tema-card' ) {
	if ( post_password_required() ) {
		return;
	}
	if ( has_post_thumbnail() ) {
		the_post_thumbnail( $size, array( 'loading' => 'lazy' ) );
		return;
	}
	echo '<img src="' . esc_url( get_theme_file_uri( 'assets/images/placeholder.jpg' ) ) . '" alt="" loading="lazy" width="600" height="400">';
}

/**
 * Yazı listesi sayfalaması (tasarım buton stilinde).
 */
function tema_pagination() {
	the_posts_pagination(
		array(
			'mid_size'  => 1,
			'prev_text' => '<span aria-hidden="true">&larr;</span><span class="screen-reader-text">' . esc_html__( 'Önceki', 'tema' ) . '</span>',
			'next_text' => '<span class="screen-reader-text">' . esc_html__( 'Sonraki', 'tema' ) . '</span><span aria-hidden="true">&rarr;</span>',
			'class'     => 'tema-pagination',
		)
	);
}

/**
 * Sayfa başlığı (iç sayfaların ortak hero'su için).
 *
 * @return string
 */
function tema_page_title() {
	if ( is_home() && ! is_front_page() ) {
		return get_the_title( (int) get_option( 'page_for_posts' ) );
	}
	if ( is_search() ) {
		/* translators: %s: arama terimi */
		return sprintf( __( '"%s" için arama sonuçları', 'tema' ), get_search_query() );
	}
	if ( is_404() ) {
		return __( 'Sayfa bulunamadı', 'tema' );
	}
	if ( is_archive() ) {
		return wp_strip_all_tags( get_the_archive_title() );
	}
	return get_the_title();
}

/**
 * Basit breadcrumb (SEO eklentisinin breadcrumb'ı varsa onu kullanır).
 */
function tema_breadcrumb() {
	if ( function_exists( 'yoast_breadcrumb' ) ) {
		yoast_breadcrumb( '<nav class="breadcrumb" aria-label="breadcrumb">', '</nav>' );
		return;
	}
	if ( function_exists( 'rank_math_the_breadcrumbs' ) ) {
		rank_math_the_breadcrumbs();
		return;
	}
	echo '<nav class="breadcrumb" aria-label="' . esc_attr__( 'Konum', 'tema' ) . '"><a href="' . esc_url( home_url( '/' ) ) . '">' . esc_html__( 'Ana Sayfa', 'tema' ) . '</a> <span aria-hidden="true">/</span> <span aria-current="page">' . esc_html( tema_page_title() ) . '</span></nav>';
}

/**
 * Arşiv başlığındaki "Kategori:" öneklerini kaldır (tasarımda yoksa).
 *
 * @param string $title Başlık.
 * @return string
 */
function tema_archive_title( $title ) {
	if ( is_category() || is_tag() || is_tax() ) {
		return single_term_title( '', false );
	}
	if ( is_author() ) {
		return get_the_author();
	}
	return $title;
}
add_filter( 'get_the_archive_title', 'tema_archive_title' );
```

## comments.php

```php
<?php
/**
 * Yorumlar.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

if ( post_password_required() ) {
	return;
}
?>
<div id="comments" class="comments-area">
	<?php if ( have_comments() ) : ?>
		<h2 class="comments-title">
			<?php
			$tema_count = get_comments_number();
			/* translators: %s: yorum sayısı */
			echo esc_html( sprintf( _n( '%s yorum', '%s yorum', $tema_count, 'tema' ), number_format_i18n( $tema_count ) ) );
			?>
		</h2>

		<ol class="comment-list">
			<?php
			wp_list_comments(
				array(
					'style'       => 'ol',
					'short_ping'  => true,
					'avatar_size' => 56,
				)
			);
			?>
		</ol>

		<?php the_comments_pagination( array( 'class' => 'tema-pagination comments-pagination' ) ); ?>

		<?php if ( ! comments_open() ) : ?>
			<p class="no-comments"><?php esc_html_e( 'Yorumlar kapatılmış.', 'tema' ); ?></p>
		<?php endif; ?>
	<?php endif; ?>

	<?php
	comment_form(
		array(
			'class_form'         => 'comment-form ORİJİNAL-FORM-CLASSI',
			'class_submit'       => 'ORİJİNAL-BUTON-CLASSLARI',
			'title_reply_before' => '<h3 id="reply-title" class="comment-reply-title">',
			'title_reply_after'  => '</h3>',
		)
	);
	?>
</div>
```

## inc/forms.php, inc/smtp.php

Hazır İletişim ve Teklif Al formları, Gelen Mesajlar, AJAX gönderim ve SMTP: **`formlar-smtp.md`** (tam kod). Eski tek formluk işleyici kullanılmaz.

## inc/seo.php (eski inc/schema.php)

Başlık, meta açıklama, Open Graph, noindex, JSON-LD (ana sayfa: panelden, içerikler: ilk yayında bir kez üretilen ve düzenlenebilen şema) ve favicon: **`seo-llms-dosyalar.md`** (tam kod). Ayrı bir `inc/schema.php` dosyası yoktur. Orijinal HTML'deki JSON-LD, Tema Paneli > SEO > `seo_home_schema` varsayılanına taşınır.

## inc/cleanup.php

```php
<?php
/**
 * Gereksiz head çıktıları ve sertleştirme.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

remove_action( 'wp_head', 'wp_generator' );
remove_action( 'wp_head', 'wlwmanifest_link' );
remove_action( 'wp_head', 'rsd_link' );
remove_action( 'wp_head', 'wp_shortlink_wp_head' );
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
remove_action( 'admin_print_scripts', 'print_emoji_detection_script' );
remove_action( 'admin_print_styles', 'print_emoji_styles' );
add_filter( 'the_generator', '__return_empty_string' );

/**
 * Yönetici çubuğu sabit header'ı kaydırmasın.
 */
function tema_admin_bar_css() {
	if ( ! is_admin_bar_showing() ) {
		return;
	}
	$css = 'body.admin-bar.header-sticky .ORİJİNAL-HEADER-SEÇİCİSİ{top:32px}@media (max-width:782px){body.admin-bar.header-sticky .ORİJİNAL-HEADER-SEÇİCİSİ{top:46px}}@media (max-width:600px){body.admin-bar.header-sticky .ORİJİNAL-HEADER-SEÇİCİSİ{top:0}}';
	wp_add_inline_style( 'tema-main', $css );
}
add_action( 'wp_enqueue_scripts', 'tema_admin_bar_css', 30 );
```

## index.php (genel döngü)

```php
<?php
/**
 * Genel şablon.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

get_header();
get_template_part( 'template-parts/page-hero' );
?>
<div class="ORİJİNAL-CONTAINER">
	<?php if ( have_posts() ) : ?>
		<div class="tema-posts tema-posts--<?php echo esc_attr( tema_opt( 'blog_layout' ) ); ?>">
			<?php
			while ( have_posts() ) :
				the_post();
				get_template_part( 'template-parts/content', get_post_type() );
			endwhile;
			?>
		</div>
		<?php tema_pagination(); ?>
	<?php else : ?>
		<?php get_template_part( 'template-parts/content', 'none' ); ?>
	<?php endif; ?>
</div>
<?php
get_footer();
```

## page.php (sayfa içeriği + sayfalı içerik)

```php
<?php
/**
 * Sayfa.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

get_header();
get_template_part( 'template-parts/page-hero' );
?>
<div class="ORİJİNAL-CONTAINER">
	<?php
	while ( have_posts() ) :
		the_post();
		?>
		<article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
			<div class="entry-content">
				<?php
				the_content();
				wp_link_pages(
					array(
						'before' => '<nav class="page-links">' . esc_html__( 'Sayfalar:', 'tema' ),
						'after'  => '</nav>',
					)
				);
				?>
			</div>
		</article>
		<?php
		if ( comments_open() || get_comments_number() ) {
			comments_template();
		}
	endwhile;
	?>
</div>
<?php
get_footer();
```

## Sayfa şablonu başlığı

```php
<?php
/**
 * Template Name: Hakkımızda
 * Template Post Type: page
 *
 * @package tema
 */
```

## searchform.php

```php
<?php
/**
 * Arama formu (tasarımdaki input + buton stili).
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

$tema_uid = wp_unique_id( 'search-' );
?>
<form role="search" method="get" class="search-form" action="<?php echo esc_url( home_url( '/' ) ); ?>">
	<label for="<?php echo esc_attr( $tema_uid ); ?>" class="screen-reader-text"><?php esc_html_e( 'Ara:', 'tema' ); ?></label>
	<input type="search" id="<?php echo esc_attr( $tema_uid ); ?>" class="search-field ORİJİNAL-INPUT-CLASSI" placeholder="<?php esc_attr_e( 'Ara…', 'tema' ); ?>" value="<?php echo get_search_query(); ?>" name="s">
	<button type="submit" class="search-submit ORİJİNAL-BUTON-CLASSI"><?php esc_html_e( 'Ara', 'tema' ); ?></button>
</form>
```

## CPT (yalnızca kullanıcı "her öğenin kendi sayfası olsun" derse)

```php
/**
 * Hizmet yazı türü. Klasik Editör ile.
 */
function tema_register_cpt() {
	register_post_type(
		'hizmet',
		array(
			'labels'       => array(
				'name'          => __( 'Hizmetler', 'tema' ),
				'singular_name' => __( 'Hizmet', 'tema' ),
				'add_new_item'  => __( 'Yeni hizmet ekle', 'tema' ),
				'edit_item'     => __( 'Hizmeti düzenle', 'tema' ),
			),
			'public'       => true,
			'has_archive'  => true,
			'rewrite'      => array( 'slug' => 'hizmetler' ),
			'menu_icon'    => 'dashicons-portfolio',
			'supports'     => array( 'title', 'editor', 'thumbnail', 'excerpt', 'page-attributes' ),
			'show_in_rest' => false, // Klasik Editör: REST/blok düzenleyici kapalı.
		)
	);
}
add_action( 'init', 'tema_register_cpt' );

/**
 * Tema etkinleşince kalıcı bağlantıları yenile.
 */
function tema_flush_rewrite() {
	tema_register_cpt();
	flush_rewrite_rules();
}
add_action( 'after_switch_theme', 'tema_flush_rewrite' );
```

> Not: WordPress.org tema dizinine gönderilecek bir tema ise CPT "eklenti alanı" sayılır ve ayrı bir eklentiye taşınmalıdır. Müşteriye özel temada temada kalabilir.
