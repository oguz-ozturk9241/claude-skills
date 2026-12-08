# SEO, şema, llms.txt, robots.txt ve .htaccess

Bu dosya temanın eklentisiz SEO altyapısını **tam kodla** tanımlar. Kodu olduğu gibi kullan; sadece `tema_` önekini, `TEMA_` sabitini, `_tema_` meta anahtarlarını ve `'tema'` text domain'i temanın kendi değerleriyle değiştir.

Kapsam:
1. **Ana sayfa SEO'su:** Tema Paneli > SEO sekmesinde meta title, meta description ve schema (JSON-LD) alanları. Bu sekmenin alanları `tema-paneli.md` §config içindeki `'seo'` sekmesidir.
2. **Her yazı ve sayfanın altında "SEO ve Şema" kutusu:** meta title, meta description, schema kodu, noindex.
   - **İlk yayımlamada bir kez** otomatik doldurulur:
     - title boşsa sayfanın H1'i yazılır
     - description boşsa içerikten üretilir
     - schema içerikten üretilir
   - Sonraki her "Güncelle"de **hiçbir şey yeniden üretilmez.** Kullanıcının düzeltmeleri korunur.
   - Yeniden üretim sadece kullanıcı kutudaki "Şemayı yeniden oluştur" kutucuğunu işaretlerse olur.
3. **llms.txt:** site kökünde (public_html) **fiziksel dosya**. Her içerik yayımlandığında, güncellendiğinde, yayından kaldırıldığında veya silindiğinde otomatik yenilenir.
4. **SEO ve Araçlar sayfası** (Tema Paneli alt menüsü):
   - llms.txt durumu ve önizlemesi
   - robots.txt düzenleyici
   - .htaccess düzenleyici (yedekli ve otomatik geri almalı)
   - toplu SEO üretimi
   - SMTP testi (bkz. `formlar-smtp.md`)

SEO eklentisi (Yoast, Rank Math, AIOSEO, SEOPress) etkinse tema; title, meta, OG, robots ve schema çıktılarını **kapatır**, kutu bunu bildirir. llms.txt, robots.txt ve .htaccess araçları her durumda çalışır.

## Dosyalar

```
inc/seo.php              ← her istekte yüklenir: başlık, meta, OG, şema çıktısı, ilk yayın üretimi, favicon
inc/llms.php             ← her istekte yüklenir: llms.txt üretimi, otomatik yenileme, sanal yedek
inc/admin/seo-box.php    ← yazı/sayfa ekranındaki "SEO ve Şema" kutusu (panel.php'den yüklenir)
inc/admin/araclar.php    ← SEO ve Araçlar sayfası (panel.php'den yüklenir)
assets/admin/seo-box.js  ← sayaçlar, Google önizlemesi, JSON kod editörü
```

`functions.php` dahil listesinde `inc/schema.php` yerine `inc/seo.php` ve `inc/llms.php` bulunur (bkz. `kod-kaliplari.md` §functions.php).

## Meta anahtarları

| Anahtar | İçerik |
|---|---|
| `_tema_seo_title` | Meta title (boşsa sayfa H1'i + site adı) |
| `_tema_seo_desc` | Meta description (boşsa içerikten otomatik) |
| `_tema_schema` | JSON-LD metni (girintili) |
| `_tema_schema_auto_mod` | `'1'`: çıktıda `dateModified` güncel değişiklik tarihiyle basılır (kayıtlı kod değişmez) |
| `_tema_seo_noindex` | `'1'`: arama motorlarına kapalı + llms.txt'ye girmez |
| `_tema_seo_init` | İlk yayın üretimi yapıldı (tarih). **Varsa bir daha otomatik üretim yapılmaz.** |
| `_tema_schema_error` | Son kayıttaki JSON hatası (kutuda gösterilir) |

## inc/seo.php

```php
<?php
/**
 * SEO: başlık, meta, Open Graph, şema çıktısı ve ilk yayın üretimi.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Bir SEO eklentisi etkin mi? Etkinse tema SEO çıktısı vermez.
 *
 * @return bool
 */
function tema_seo_plugin_active() {
	$active = defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'AIOSEO_VERSION' ) || defined( 'SEOPRESS_VERSION' );
	return (bool) apply_filters( 'tema_seo_plugin_active', $active );
}

/**
 * SEO kutusu ve llms.txt'nin kapsadığı yazı türleri: herkese açık olanlar (ekler hariç).
 *
 * @return string[]
 */
function tema_seo_post_types() {
	$types = get_post_types( array( 'public' => true ), 'names' );
	unset( $types['attachment'] );
	return array_values( apply_filters( 'tema_seo_post_types', $types ) );
}

/**
 * Kısaltma: kelime sınırında, en fazla $max karakter.
 *
 * @param string $text Metin.
 * @param int    $max  Karakter sınırı.
 * @return string
 */
function tema_seo_trim( $text, $max = 160 ) {
	$text = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( (string) $text ) ) );
	if ( mb_strlen( $text ) <= $max ) {
		return $text;
	}
	$cut   = mb_substr( $text, 0, $max - 1 );
	$space = mb_strrpos( $cut, ' ' );
	if ( false !== $space && $space > $max * 0.6 ) {
		$cut = mb_substr( $cut, 0, $space );
	}
	return rtrim( $cut, " ,.;:-–" ) . '…';
}

/**
 * İçerikten otomatik meta açıklama: önce özet (excerpt), yoksa içeriğin başı.
 *
 * @param WP_Post $post Yazı.
 * @return string
 */
function tema_seo_auto_desc( $post ) {
	$post = get_post( $post );
	if ( ! $post ) {
		return '';
	}
	$source = has_excerpt( $post ) ? $post->post_excerpt : $post->post_content;
	$source = strip_shortcodes( $source );
	$source = preg_replace( '#<(script|style)[^>]*>.*?</\1>#is', '', $source );
	$source = preg_replace( '#<h[1-6][^>]*>.*?</h[1-6]>#is', ' ', $source ); // Başlıkları açıklamaya katma.
	$desc   = tema_seo_trim( $source, 158 );
	return '' !== $desc ? $desc : tema_seo_trim( tema_opt( 'meta_description' ), 158 );
}

/**
 * Varsayılan meta title: içerikte <h1> varsa o, yoksa sayfanın başlığı (temada H1 olarak basılır).
 *
 * @param WP_Post $post Yazı.
 * @return string
 */
function tema_seo_default_title( $post ) {
	$post = get_post( $post );
	if ( ! $post ) {
		return '';
	}
	if ( preg_match( '#<h1[^>]*>(.*?)</h1>#is', $post->post_content, $m ) ) {
		$h1 = trim( wp_strip_all_tags( $m[1] ) );
		if ( '' !== $h1 ) {
			return $h1;
		}
	}
	return trim( wp_strip_all_tags( get_the_title( $post ) ) );
}

/**
 * Bir içerik için şema dizisi (@graph): WebPage + (yazıysa) BlogPosting + BreadcrumbList.
 * Organization ve WebSite düğümleri ana sayfa şemasındadır; burada @id ile bağlanır.
 *
 * @param WP_Post $post Yazı.
 * @return array
 */
function tema_build_schema( $post ) {
	$post  = get_post( $post );
	$url   = get_permalink( $post );
	$home  = home_url( '/' );
	$title = get_post_meta( $post->ID, '_tema_seo_title', true );
	$title = '' !== $title ? $title : tema_seo_default_title( $post );
	$desc  = get_post_meta( $post->ID, '_tema_seo_desc', true );
	$desc  = '' !== $desc ? $desc : tema_seo_auto_desc( $post );
	$lang  = get_bloginfo( 'language' );
	$image = has_post_thumbnail( $post ) ? get_the_post_thumbnail_url( $post, 'full' ) : tema_img_url( 'og_image' );

	$webpage = array(
		'@type'         => 'WebPage',
		'@id'           => $url . '#webpage',
		'url'           => $url,
		'name'          => $title,
		'description'   => $desc,
		'inLanguage'    => $lang,
		'isPartOf'      => array( '@id' => $home . '#website' ),
		'datePublished' => get_post_time( 'c', true, $post ),
		'dateModified'  => get_post_modified_time( 'c', true, $post ),
		'breadcrumb'    => array( '@id' => $url . '#breadcrumb' ),
	);
	if ( $image ) {
		$webpage['primaryImageOfPage'] = array(
			'@type' => 'ImageObject',
			'url'   => $image,
		);
	}

	$graph = array( $webpage );

	if ( 'post' === $post->post_type ) {
		$author  = get_userdata( (int) $post->post_author );
		$article = array(
			'@type'            => 'BlogPosting',
			'@id'              => $url . '#article',
			'headline'         => mb_substr( $title, 0, 110 ),
			'description'      => $desc,
			'inLanguage'       => $lang,
			'mainEntityOfPage' => array( '@id' => $url . '#webpage' ),
			'datePublished'    => get_post_time( 'c', true, $post ),
			'dateModified'     => get_post_modified_time( 'c', true, $post ),
			'publisher'        => array( '@id' => $home . '#organization' ),
		);
		if ( $author ) {
			$article['author'] = array(
				'@type' => 'Person',
				'name'  => $author->display_name,
				'url'   => get_author_posts_url( $author->ID ),
			);
		}
		if ( $image ) {
			$article['image'] = $image;
		}
		$cats = get_the_category( $post->ID );
		if ( $cats ) {
			$article['articleSection'] = $cats[0]->name;
		}
		$graph[] = $article;
	}

	// İçerik ekmek kırıntısı: Ana sayfa → (kategori / üst sayfalar) → içerik.
	$crumbs = array( array( get_bloginfo( 'name' ), $home ) );
	if ( 'post' === $post->post_type ) {
		$cats = get_the_category( $post->ID );
		if ( $cats ) {
			$crumbs[] = array( $cats[0]->name, get_category_link( $cats[0] ) );
		}
	} elseif ( is_post_type_hierarchical( $post->post_type ) ) {
		foreach ( array_reverse( get_post_ancestors( $post ) ) as $ancestor ) {
			$crumbs[] = array( get_the_title( $ancestor ), get_permalink( $ancestor ) );
		}
	} else {
		$archive = get_post_type_archive_link( $post->post_type );
		$obj     = get_post_type_object( $post->post_type );
		if ( $archive && $obj ) {
			$crumbs[] = array( $obj->labels->name, $archive );
		}
	}
	$crumbs[] = array( $title, $url );

	$items = array();
	foreach ( $crumbs as $i => $crumb ) {
		$items[] = array(
			'@type'    => 'ListItem',
			'position' => $i + 1,
			'name'     => wp_strip_all_tags( $crumb[0] ),
			'item'     => $crumb[1],
		);
	}
	$graph[] = array(
		'@type'           => 'BreadcrumbList',
		'@id'             => $url . '#breadcrumb',
		'itemListElement' => $items,
	);

	$data = array(
		'@context' => 'https://schema.org',
		'@graph'   => $graph,
	);

	return apply_filters( 'tema_build_schema', $data, $post );
}

/**
 * Şema dizisini kutuda gösterilecek girintili JSON'a çevirir.
 *
 * @param array $data Şema.
 * @return string
 */
function tema_schema_to_json( $data ) {
	return (string) wp_json_encode( $data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES );
}

/**
 * Bir içeriğin SEO verisini üretir. Sadece BOŞ alanları doldurur; dolu alana asla dokunmaz.
 *
 * @param int  $post_id      Yazı ID'si.
 * @param bool $force_schema true: şemayı (kullanıcı istediği için) yeniden üret.
 */
function tema_seo_generate_for_post( $post_id, $force_schema = false ) {
	$post = get_post( $post_id );
	if ( ! $post ) {
		return;
	}
	if ( '' === (string) get_post_meta( $post_id, '_tema_seo_title', true ) ) {
		update_post_meta( $post_id, '_tema_seo_title', wp_slash( tema_seo_default_title( $post ) ) );
	}
	if ( '' === (string) get_post_meta( $post_id, '_tema_seo_desc', true ) ) {
		update_post_meta( $post_id, '_tema_seo_desc', wp_slash( tema_seo_auto_desc( $post ) ) );
	}
	if ( $force_schema || '' === trim( (string) get_post_meta( $post_id, '_tema_schema', true ) ) ) {
		// update_post_meta ters eğik çizgileri siler; JSON için wp_slash şart.
		update_post_meta( $post_id, '_tema_schema', wp_slash( tema_schema_to_json( tema_build_schema( $post ) ) ) );
		delete_post_meta( $post_id, '_tema_schema_error' );
	}
	if ( '' === (string) get_post_meta( $post_id, '_tema_schema_auto_mod', true ) ) {
		update_post_meta( $post_id, '_tema_schema_auto_mod', '1' );
	}
	if ( ! get_post_meta( $post_id, '_tema_seo_init', true ) ) {
		update_post_meta( $post_id, '_tema_seo_init', gmdate( 'c' ) );
	}
}

/**
 * Kullanıcının "Şemayı yeniden oluştur" isteği (seo-box kaydı bu kuyruğa ekler).
 *
 * @param int|null $post_id Eklenecek ID; null ise kuyruğu döndürür.
 * @return int[]
 */
function tema_seo_regen_queue( $post_id = null ) {
	static $queue = array();
	if ( null !== $post_id ) {
		$queue[] = (int) $post_id;
	}
	return $queue;
}

/**
 * İlk yayımlamada bir kez üretim.
 * wp_after_insert_post: meta kutusu kaydından (save_post) SONRA çalışır, böylece
 * kullanıcının ilk yayında yazdığı değerler korunur, sadece boş kalanlar doldurulur.
 * Zamanlanmış yazılar (cron ile yayımlanan) için de çalışır.
 *
 * @param int     $post_id Yazı ID'si.
 * @param WP_Post $post    Yazı.
 */
function tema_seo_on_publish( $post_id, $post ) {
	if ( wp_is_post_revision( $post_id ) || wp_is_post_autosave( $post_id ) ) {
		return;
	}
	if ( 'publish' !== $post->post_status || ! in_array( $post->post_type, tema_seo_post_types(), true ) ) {
		return;
	}
	if ( (int) get_option( 'page_on_front' ) === (int) $post_id ) {
		return; // Ana sayfanın SEO'su Tema Paneli > SEO'dadır.
	}
	$force = in_array( (int) $post_id, tema_seo_regen_queue(), true );
	if ( get_post_meta( $post_id, '_tema_seo_init', true ) && ! $force ) {
		return; // Bir kez üretildi: bir daha dokunma.
	}
	tema_seo_generate_for_post( $post_id, $force );
}
add_action( 'wp_after_insert_post', 'tema_seo_on_publish', 10, 2 );

/**
 * Geçerli istekte SEO verisi okunacak içerik ID'si (tekil içerik veya yazılar sayfası).
 *
 * @return int
 */
function tema_seo_current_id() {
	if ( is_singular() ) {
		return (int) get_queried_object_id();
	}
	if ( is_home() && ! is_front_page() && get_option( 'page_for_posts' ) ) {
		return (int) get_option( 'page_for_posts' );
	}
	return 0;
}

/**
 * Meta title.
 *
 * @param string $title Boş (WordPress kendisi üretsin) veya önceki filtre değeri.
 * @return string
 */
function tema_seo_document_title( $title ) {
	if ( tema_seo_plugin_active() ) {
		return $title;
	}
	if ( is_front_page() ) {
		$t = trim( (string) tema_opt( 'seo_home_title' ) );
		return '' !== $t ? $t : $title;
	}
	$id = tema_seo_current_id();
	if ( $id ) {
		$t = trim( (string) get_post_meta( $id, '_tema_seo_title', true ) );
		if ( '' !== $t ) {
			return $t;
		}
	}
	return $title; // Boş: WordPress "Sayfa başlığı (H1) – Site adı" üretir.
}
add_filter( 'pre_get_document_title', 'tema_seo_document_title', 20 );

/**
 * Başlık ayıracı.
 *
 * @param string $sep Ayıraç.
 * @return string
 */
function tema_seo_title_sep( $sep ) {
	$opt = tema_opt( 'seo_title_sep' );
	return $opt ? $opt : $sep;
}
add_filter( 'document_title_separator', 'tema_seo_title_sep' );

/**
 * Geçerli sayfanın meta açıklaması.
 *
 * @return string
 */
function tema_seo_description() {
	if ( is_front_page() ) {
		$d = tema_opt( 'seo_home_desc' );
	} elseif ( tema_seo_current_id() ) {
		$id = tema_seo_current_id();
		$d  = get_post_meta( $id, '_tema_seo_desc', true );
		if ( '' === trim( (string) $d ) ) {
			$d = tema_seo_auto_desc( $id );
		}
	} elseif ( is_category() || is_tag() || is_tax() ) {
		$d = term_description();
	} elseif ( is_author() ) {
		$d = get_the_author_meta( 'description', (int) get_query_var( 'author' ) );
	} else {
		$d = '';
	}
	if ( '' === trim( wp_strip_all_tags( (string) $d ) ) ) {
		$d = tema_opt( 'meta_description' );
	}
	return tema_seo_trim( $d, 160 );
}

/**
 * Meta açıklama, Open Graph, Twitter ve (gerekirse) canonical.
 */
function tema_seo_print_meta() {
	if ( tema_seo_plugin_active() ) {
		return;
	}
	$desc  = tema_seo_description();
	$title = wp_get_document_title();
	$id    = tema_seo_current_id();
	$url   = is_front_page() ? home_url( '/' ) : ( $id ? get_permalink( $id ) : '' );
	$image = ( $id && has_post_thumbnail( $id ) ) ? get_the_post_thumbnail_url( $id, 'large' ) : tema_img_url( 'og_image' );

	if ( $desc ) {
		echo '<meta name="description" content="' . esc_attr( $desc ) . '">' . "\n";
	}
	echo '<meta property="og:locale" content="' . esc_attr( str_replace( '-', '_', get_bloginfo( 'language' ) ) ) . '">' . "\n";
	echo '<meta property="og:type" content="' . esc_attr( is_singular( 'post' ) ? 'article' : 'website' ) . '">' . "\n";
	echo '<meta property="og:site_name" content="' . esc_attr( get_bloginfo( 'name' ) ) . '">' . "\n";
	echo '<meta property="og:title" content="' . esc_attr( $title ) . '">' . "\n";
	if ( $desc ) {
		echo '<meta property="og:description" content="' . esc_attr( $desc ) . '">' . "\n";
	}
	if ( $url ) {
		echo '<meta property="og:url" content="' . esc_url( $url ) . '">' . "\n";
	}
	if ( $image ) {
		echo '<meta property="og:image" content="' . esc_url( $image ) . '">' . "\n";
	}
	if ( is_singular( 'post' ) ) {
		echo '<meta property="article:published_time" content="' . esc_attr( get_post_time( 'c', true ) ) . '">' . "\n";
		echo '<meta property="article:modified_time" content="' . esc_attr( get_post_modified_time( 'c', true ) ) . '">' . "\n";
	}
	echo '<meta name="twitter:card" content="summary_large_image">' . "\n";

	// Son yazılar ana sayfadaysa WordPress canonical basmaz.
	if ( is_front_page() && ! is_singular() && ! is_paged() ) {
		echo '<link rel="canonical" href="' . esc_url( home_url( '/' ) ) . '">' . "\n";
	}
}
add_action( 'wp_head', 'tema_seo_print_meta', 1 );

/**
 * noindex işaretli içerikler.
 *
 * @param array $robots wp_robots dizisi.
 * @return array
 */
function tema_seo_robots( $robots ) {
	if ( tema_seo_plugin_active() ) {
		return $robots;
	}
	$id = tema_seo_current_id();
	if ( $id && '1' === get_post_meta( $id, '_tema_seo_noindex', true ) ) {
		$robots['noindex'] = true;
		$robots['follow']  = true;
		unset( $robots['max-image-preview'] );
	}
	return $robots;
}
add_filter( 'wp_robots', 'tema_seo_robots' );

/**
 * Şemadaki bu içeriğe ait düğümlerin dateModified değerini güncel tarihle değiştirir (sadece çıktıda).
 *
 * @param array $data    Şema.
 * @param int   $post_id Yazı ID'si.
 * @return array
 */
function tema_schema_refresh_modified( $data, $post_id ) {
	$url      = get_permalink( $post_id );
	$modified = get_post_modified_time( 'c', true, $post_id );
	$own      = array( $url . '#webpage', $url . '#article' );
	if ( isset( $data['@graph'] ) && is_array( $data['@graph'] ) ) {
		foreach ( $data['@graph'] as $i => $node ) {
			if ( is_array( $node ) && isset( $node['@id'], $node['dateModified'] ) && in_array( $node['@id'], $own, true ) ) {
				$data['@graph'][ $i ]['dateModified'] = $modified;
			}
		}
	} elseif ( isset( $data['dateModified'] ) ) {
		$data['dateModified'] = $modified;
	}
	return $data;
}

/**
 * JSON-LD çıktısı.
 * Kayıtlı metin çözülür ve yeniden kodlanır: geçersiz JSON basılmaz, JSON_HEX_TAG ile
 * içerikteki "</script>" etiketi kapatamaz (XSS koruması).
 */
function tema_seo_print_schema() {
	if ( tema_seo_plugin_active() ) {
		return;
	}
	$id = 0;
	if ( is_front_page() ) {
		// {site_url} yer tutucusu: varsayılan şema kurulumdan önce yazıldığı için alan adı bilinmez.
		$json = str_replace( '{site_url}', untrailingslashit( home_url() ), (string) tema_opt( 'seo_home_schema' ) );
	} elseif ( is_singular() ) {
		$id   = (int) get_queried_object_id();
		$json = get_post_meta( $id, '_tema_schema', true );
	} else {
		return;
	}
	if ( '' === trim( (string) $json ) ) {
		return;
	}
	$data = json_decode( (string) $json, true );
	if ( ! is_array( $data ) ) {
		return;
	}
	if ( $id && '1' === get_post_meta( $id, '_tema_schema_auto_mod', true ) ) {
		$data = tema_schema_refresh_modified( $data, $id );
	}
	echo '<script type="application/ld+json">' . wp_json_encode( $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG ) . '</script>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- JSON_HEX_TAG ile kodlandı.
}
add_action( 'wp_head', 'tema_seo_print_schema', 20 );

/**
 * Favicon: Site Simgesi yoksa panel/tema favicon'u.
 */
function tema_print_favicon() {
	if ( has_site_icon() ) {
		return;
	}
	$url = tema_img_url( 'favicon' );
	if ( $url ) {
		echo '<link rel="icon" href="' . esc_url( $url ) . '">' . "\n";
	}
}
add_action( 'wp_head', 'tema_print_favicon', 2 );
```

> **Ana sayfa şemasındaki @id'ler:** `seo_home_schema` varsayılanı yazılırken Organization (veya LocalBusiness) düğümüne `"@id": "{site_url}/#organization"`, WebSite düğümüne `"@id": "{site_url}/#website"` verilir; içerik şemaları bu @id'lere bağlanır. Orijinal HTML'deki JSON-LD'nin tüm alanları korunur, sadece bu iki @id eklenir ve orijinaldeki alan adı geçen URL'ler `{site_url}` ile değiştirilir. `tema_seo_print_schema()` çıktıda `{site_url}` yerine gerçek adresi koyar; kullanıcı panelde gerçek adresi de yazabilir.

Varsayılan JSON örneği (orijinalde JSON-LD yoksa):

```json
{
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "LocalBusiness",
            "@id": "{site_url}/#organization",
            "name": "ORİJİNAL FİRMA ADI",
            "url": "{site_url}/",
            "telephone": "ORİJİNAL TELEFON",
            "email": "ORİJİNAL E-POSTA",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "ORİJİNAL ADRES",
                "addressLocality": "ORİJİNAL İLÇE",
                "addressRegion": "ORİJİNAL İL",
                "addressCountry": "TR"
            }
        },
        {
            "@type": "WebSite",
            "@id": "{site_url}/#website",
            "url": "{site_url}/",
            "name": "ORİJİNAL SİTE ADI",
            "publisher": { "@id": "{site_url}/#organization" },
            "inLanguage": "tr-TR"
        }
    ]
}
```

PHP config'inde bu JSON tek tırnaklı dize olarak yazılır (`'default' => '{ ... }'`). İçindeki tek tırnaklar `\'` olarak kaçışlanır.

## inc/admin/seo-box.php

```php
<?php
/**
 * Yazı/sayfa ekranında içeriğin altındaki "SEO ve Şema" kutusu.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Kutuyu tüm herkese açık yazı türlerine ekle (içeriğin hemen altına).
 */
function tema_seo_add_box() {
	foreach ( tema_seo_post_types() as $type ) {
		add_meta_box( 'tema-seo-box', __( 'SEO ve Şema', 'tema' ), 'tema_seo_box_render', $type, 'normal', 'high' );
	}
}
add_action( 'add_meta_boxes', 'tema_seo_add_box' );

/**
 * Kutunun içeriği.
 *
 * @param WP_Post $post Yazı.
 */
function tema_seo_box_render( $post ) {
	if ( tema_seo_plugin_active() ) {
		echo '<p>' . esc_html__( 'Bir SEO eklentisi etkin. Meta ve şema çıktısını eklenti yönetiyor; bu kutu devre dışı.', 'tema' ) . '</p>';
		return;
	}
	if ( (int) get_option( 'page_on_front' ) === (int) $post->ID ) {
		printf(
			'<p>%1$s <a href="%2$s">%3$s</a></p>',
			esc_html__( 'Bu sayfa ana sayfa olarak ayarlı. Ana sayfanın meta title, description ve şeması Tema Paneli > SEO sekmesinden yönetilir.', 'tema' ),
			esc_url( admin_url( 'admin.php?page=tema-panel#seo' ) ),
			esc_html__( 'SEO sekmesini aç', 'tema' )
		);
		return;
	}

	wp_nonce_field( 'tema_seo_box', 'tema_seo_box_nonce' );

	$title    = (string) get_post_meta( $post->ID, '_tema_seo_title', true );
	$desc     = (string) get_post_meta( $post->ID, '_tema_seo_desc', true );
	$schema   = (string) get_post_meta( $post->ID, '_tema_schema', true );
	$auto_mod = get_post_meta( $post->ID, '_tema_schema_auto_mod', true );
	$noindex  = get_post_meta( $post->ID, '_tema_seo_noindex', true );
	$init     = get_post_meta( $post->ID, '_tema_seo_init', true );
	$error    = (string) get_post_meta( $post->ID, '_tema_schema_error', true );
	$is_pub   = 'publish' === $post->post_status;

	$ph_title = tema_seo_default_title( $post );
	$ph_desc  = tema_seo_auto_desc( $post );
	?>
	<div class="tema-seo-box">
		<div class="tema-seo-preview" aria-hidden="true">
			<span class="tema-seo-preview__url"><?php echo esc_html( $is_pub ? get_permalink( $post ) : home_url( '/' ) ); ?></span>
			<span class="tema-seo-preview__title" data-fallback="<?php echo esc_attr( $ph_title . ' ' . tema_opt( 'seo_title_sep' ) . ' ' . get_bloginfo( 'name' ) ); ?>"></span>
			<span class="tema-seo-preview__desc" data-fallback="<?php echo esc_attr( $ph_desc ); ?>"></span>
		</div>

		<p>
			<label for="tema-seo-title"><strong><?php esc_html_e( 'Meta title', 'tema' ); ?></strong></label><br>
			<input type="text" id="tema-seo-title" name="tema_seo_title" value="<?php echo esc_attr( $title ); ?>" placeholder="<?php echo esc_attr( $ph_title ); ?>" class="large-text" data-count="60">
			<span class="description"><?php esc_html_e( 'Boş bırakılırsa sayfanın H1 başlığı kullanılır. İlk yayımlamada H1 buraya yazılır; sonra istediğiniz gibi değiştirebilirsiniz.', 'tema' ); ?></span>
		</p>

		<p>
			<label for="tema-seo-desc"><strong><?php esc_html_e( 'Meta description', 'tema' ); ?></strong></label><br>
			<textarea id="tema-seo-desc" name="tema_seo_desc" rows="3" class="large-text" placeholder="<?php echo esc_attr( $ph_desc ); ?>" data-count="160"><?php echo esc_textarea( $desc ); ?></textarea>
			<span class="description"><?php esc_html_e( 'Boş bırakılırsa içerikten otomatik oluşturulur ve ilk yayımlamada buraya yazılır.', 'tema' ); ?></span>
		</p>

		<p>
			<label><input type="checkbox" name="tema_seo_noindex" value="1" <?php checked( '1', $noindex ); ?>> <?php esc_html_e( 'Arama motorlarında gösterme (noindex). İçerik llms.txt\'ye de eklenmez.', 'tema' ); ?></label>
		</p>

		<hr>

		<p><strong><?php esc_html_e( 'Schema (JSON-LD)', 'tema' ); ?></strong></p>
		<?php if ( ! $is_pub && ! $init ) : ?>
			<p class="description"><?php esc_html_e( 'Şema, içerik ilk kez yayımlandığında otomatik oluşturulur ve burada görünür. Sonraki güncellemelerde yeniden oluşturulmaz; düzenlemeleriniz korunur.', 'tema' ); ?></p>
		<?php else : ?>
			<?php if ( $error ) : ?>
				<div class="notice notice-error inline"><p><?php echo esc_html( sprintf( /* translators: %s: hata */ __( 'Şema JSON\'u geçersiz, sitede basılmıyor: %s', 'tema' ), $error ) ); ?></p></div>
			<?php endif; ?>
			<textarea id="tema-seo-schema" name="tema_seo_schema" rows="16" class="large-text code"><?php echo esc_textarea( $schema ); ?></textarea>
			<p>
				<label><input type="checkbox" name="tema_seo_auto_mod" value="1" <?php checked( '0' !== $auto_mod ); ?>> <?php esc_html_e( '"dateModified" değerini sitede güncel değişiklik tarihiyle göster (buradaki kod değişmez)', 'tema' ); ?></label><br>
				<label><input type="checkbox" name="tema_seo_regen" value="1"> <?php esc_html_e( 'Şemayı içerikten yeniden oluştur (buradaki düzenlemeler silinir)', 'tema' ); ?></label>
			</p>
			<?php if ( $init ) : ?>
				<p class="description"><?php echo esc_html( sprintf( /* translators: %s: tarih */ __( 'Otomatik oluşturuldu: %s. Güncellemelerde yeniden oluşturulmaz.', 'tema' ), wp_date( get_option( 'date_format' ) . ' ' . get_option( 'time_format' ), strtotime( $init ) ) ) ); ?></p>
			<?php endif; ?>
		<?php endif; ?>
	</div>
	<?php
}

/**
 * Kutunun kaydı. Otomatik üretim burada DEĞİL, wp_after_insert_post'ta (inc/seo.php) yapılır.
 *
 * @param int $post_id Yazı ID'si.
 */
function tema_seo_box_save( $post_id ) {
	if ( ! isset( $_POST['tema_seo_box_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['tema_seo_box_nonce'] ) ), 'tema_seo_box' ) ) {
		return; // Hızlı düzenleme, REST, cron: kutu verisi yok, dokunma.
	}
	if ( ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) || wp_is_post_revision( $post_id ) || ! current_user_can( 'edit_post', $post_id ) ) {
		return;
	}

	$title = isset( $_POST['tema_seo_title'] ) ? sanitize_text_field( wp_unslash( $_POST['tema_seo_title'] ) ) : '';
	$desc  = isset( $_POST['tema_seo_desc'] ) ? sanitize_textarea_field( wp_unslash( $_POST['tema_seo_desc'] ) ) : '';
	// update_post_meta değeri wp_unslash'ler; ters eğik çizgiler kaybolmasın diye wp_slash.
	update_post_meta( $post_id, '_tema_seo_title', wp_slash( $title ) );
	update_post_meta( $post_id, '_tema_seo_desc', wp_slash( $desc ) );
	update_post_meta( $post_id, '_tema_seo_noindex', empty( $_POST['tema_seo_noindex'] ) ? '0' : '1' );

	if ( isset( $_POST['tema_seo_schema'] ) ) {
		// Ham JSON: çıktıda çözülüp JSON_HEX_TAG ile yeniden kodlandığı için güvenli.
		$schema = trim( str_replace( "\r\n", "\n", wp_unslash( $_POST['tema_seo_schema'] ) ) ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
		update_post_meta( $post_id, '_tema_schema', wp_slash( $schema ) );
		update_post_meta( $post_id, '_tema_schema_auto_mod', empty( $_POST['tema_seo_auto_mod'] ) ? '0' : '1' );
		if ( '' !== $schema ) {
			json_decode( $schema );
			if ( JSON_ERROR_NONE !== json_last_error() ) {
				update_post_meta( $post_id, '_tema_schema_error', json_last_error_msg() );
			} else {
				delete_post_meta( $post_id, '_tema_schema_error' );
			}
		} else {
			delete_post_meta( $post_id, '_tema_schema_error' );
		}
	}

	if ( ! empty( $_POST['tema_seo_regen'] ) ) {
		tema_seo_regen_queue( $post_id );
	}
}
add_action( 'save_post', 'tema_seo_box_save', 10 );

/**
 * Kutunun varlıkları: sadece yazı düzenleme ekranlarında.
 *
 * @param string $hook Sayfa.
 */
function tema_seo_box_assets( $hook ) {
	if ( ! in_array( $hook, array( 'post.php', 'post-new.php' ), true ) ) {
		return;
	}
	$screen = get_current_screen();
	if ( ! $screen || ! in_array( $screen->post_type, tema_seo_post_types(), true ) ) {
		return;
	}
	$code = wp_enqueue_code_editor(
		array(
			'type'       => 'application/ld+json',
			'codemirror' => array(
				'lineWrapping' => true,
			),
		)
	);
	$js = 'assets/admin/seo-box.js';
	wp_enqueue_script( 'tema-seo-box', get_theme_file_uri( $js ), array( 'jquery' ), filemtime( get_theme_file_path( $js ) ), true );
	wp_localize_script(
		'tema-seo-box',
		'temaSeoBox',
		array(
			'codeEditor' => $code ? $code : false,
		)
	);
	wp_add_inline_style(
		'common',
		'.tema-seo-preview{display:block;max-width:600px;padding:12px 14px;margin:8px 0 16px;border:1px solid #dcdcde;border-radius:8px;background:#fff;font-family:arial,sans-serif}' .
		'.tema-seo-preview span{display:block}.tema-seo-preview__url{color:#202124;font-size:12px}' .
		'.tema-seo-preview__title{color:#1a0dab;font-size:19px;line-height:1.3;margin:2px 0}.tema-seo-preview__desc{color:#4d5156;font-size:13px;line-height:1.5}' .
		'.tema-seo-count{margin-left:6px;font-size:12px;color:#50575e}.tema-seo-count.is-over{color:#d63638;font-weight:600}' .
		'#tema-seo-box .CodeMirror{height:360px;border:1px solid #dcdcde}'
	);
}
add_action( 'admin_enqueue_scripts', 'tema_seo_box_assets' );
```

## assets/admin/seo-box.js

```js
/* SEO ve Şema kutusu: karakter sayaçları, Google önizlemesi, JSON kod editörü. */
( function ( $ ) {
	'use strict';

	var $box = $( '#tema-seo-box' );
	if ( ! $box.length ) {
		return;
	}

	var $title = $( '#tema-seo-title' );
	var $desc = $( '#tema-seo-desc' );
	var $pTitle = $box.find( '.tema-seo-preview__title' );
	var $pDesc = $box.find( '.tema-seo-preview__desc' );

	function counter( $input ) {
		var limit = parseInt( $input.data( 'count' ), 10 ) || 0;
		var $out = $( '<span class="tema-seo-count"></span>' );
		$input.after( $out );
		function update() {
			var n = $input.val().length;
			$out.text( n + ' / ' + limit ).toggleClass( 'is-over', n > limit );
		}
		$input.on( 'input', update );
		update();
	}

	function preview() {
		$pTitle.text( $title.val() || $pTitle.data( 'fallback' ) );
		$pDesc.text( $desc.val() || $pDesc.data( 'fallback' ) );
	}

	if ( $title.length ) {
		counter( $title );
		counter( $desc );
		$title.add( $desc ).on( 'input', preview );
		preview();
	}

	var $schema = $( '#tema-seo-schema' );
	if ( $schema.length && window.temaSeoBox && temaSeoBox.codeEditor && wp.codeEditor ) {
		var editor = wp.codeEditor.initialize( $schema[0], temaSeoBox.codeEditor );
		editor.codemirror.on( 'change', function ( cm ) {
			cm.save();
		} );
		// Kutu kapalıyken başlatılan editör açılınca yenilensin.
		$box.on( 'click', '.handlediv, .hndle', function () {
			setTimeout( function () {
				editor.codemirror.refresh();
			}, 50 );
		} );
	}
}( jQuery ) );
```

## inc/llms.php

```php
<?php
/**
 * llms.txt: site kökünde fiziksel dosya, içerik değiştikçe otomatik yenilenir.
 * Biçim: https://llmstxt.org (# başlık, > özet, ## bölümler, - [başlık](url): açıklama)
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Sitenin kök dizini (public_html). WordPress alt klasöre kurulup ana adres kökteyse kökü bulur.
 * get_home_path() ön yüzde ve cron'da güvenilir olmadığı için kullanılmaz.
 *
 * @return string Sonunda / olan yol.
 */
function tema_site_root_path() {
	$root    = ABSPATH;
	$home    = untrailingslashit( set_url_scheme( get_option( 'home' ), 'http' ) );
	$siteurl = untrailingslashit( set_url_scheme( get_option( 'siteurl' ), 'http' ) );
	if ( 0 !== strcasecmp( $home, $siteurl ) && 0 === stripos( $siteurl, $home ) ) {
		$rel  = trim( substr( $siteurl, strlen( $home ) ), '/' ); // ör. "wp"
		$norm = str_replace( '\\', '/', ABSPATH );
		if ( '' !== $rel && substr( $norm, -strlen( $rel ) - 1 ) === $rel . '/' ) {
			$root = substr( $norm, 0, -strlen( $rel ) - 1 );
		}
	}
	return trailingslashit( apply_filters( 'tema_site_root_path', str_replace( '\\', '/', $root ) ) );
}

/**
 * llms.txt dosya yolu.
 *
 * @return string
 */
function tema_llms_path() {
	return tema_site_root_path() . 'llms.txt';
}

/**
 * Tek satırlık temiz metin (Markdown bağlantısını bozacak karakterler olmadan).
 *
 * @param string $text Metin.
 * @return string
 */
function tema_llms_clean( $text ) {
	$text = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( html_entity_decode( (string) $text, ENT_QUOTES, 'UTF-8' ) ) ) );
	return str_replace( array( '[', ']' ), array( '(', ')' ), $text );
}

/**
 * İçerik llms.txt'ye girer mi?
 *
 * @param WP_Post $post Yazı.
 * @return bool
 */
function tema_llms_include_post( $post ) {
	return 'publish' === $post->post_status
		&& '' === $post->post_password
		&& '1' !== get_post_meta( $post->ID, '_tema_seo_noindex', true )
		&& (bool) apply_filters( 'tema_llms_include_post', true, $post );
}

/**
 * llms.txt içeriğini üretir.
 *
 * @return string
 */
function tema_llms_build() {
	$nl    = "\n";
	$out   = '# ' . tema_llms_clean( get_bloginfo( 'name' ) ) . $nl . $nl;
	$sum   = tema_llms_clean( tema_opt( 'llms_summary' ) );
	$sum   = '' !== $sum ? $sum : tema_llms_clean( tema_opt( 'seo_home_desc' ) );
	$out  .= '> ' . $sum . $nl . $nl;
	$extra = trim( (string) tema_opt( 'llms_details' ) );
	if ( '' !== $extra ) {
		$out .= wp_strip_all_tags( $extra ) . $nl . $nl;
	}

	$line = function ( $title, $url, $desc ) use ( $nl ) {
		$s = '- [' . tema_llms_clean( $title ) . '](' . esc_url_raw( $url ) . ')';
		$d = tema_llms_clean( $desc );
		return $s . ( '' !== $d ? ': ' . $d : '' ) . $nl;
	};
	$desc_of = function ( $post ) {
		$d = (string) get_post_meta( $post->ID, '_tema_seo_desc', true );
		return '' !== trim( $d ) ? $d : tema_seo_auto_desc( $post );
	};

	$max = max( 10, absint( tema_opt( 'llms_max_posts' ) ) );

	foreach ( tema_seo_post_types() as $type ) {
		$obj = get_post_type_object( $type );
		if ( ! $obj ) {
			continue;
		}
		$args = array(
			'post_type'              => $type,
			'post_status'            => 'publish',
			'posts_per_page'         => 'page' === $type ? 500 : $max,
			'orderby'                => 'page' === $type ? 'menu_order title' : 'date',
			'order'                  => 'page' === $type ? 'ASC' : 'DESC',
			'no_found_rows'          => true,
			'update_post_term_cache' => false,
			'suppress_filters'       => false,
		);
		$items = '';
		foreach ( get_posts( $args ) as $post ) {
			if ( ! tema_llms_include_post( $post ) ) {
				continue;
			}
			if ( (int) get_option( 'page_on_front' ) === (int) $post->ID ) {
				$items = $line( __( 'Ana Sayfa', 'tema' ), home_url( '/' ), tema_opt( 'seo_home_desc' ) ) . $items;
				continue;
			}
			$title = (string) get_post_meta( $post->ID, '_tema_seo_title', true );
			$title = '' !== trim( $title ) ? $title : get_the_title( $post );
			$items .= $line( $title, get_permalink( $post ), $desc_of( $post ) );
		}
		if ( '' !== $items ) {
			$label = 'post' === $type ? __( 'Blog yazıları', 'tema' ) : $obj->labels->name;
			$out  .= '## ' . tema_llms_clean( $label ) . $nl . $nl . $items . $nl;
		}
	}

	$contact = array_filter(
		array(
			__( 'Telefon', 'tema' ) => tema_opt( 'phone' ),
			__( 'E-posta', 'tema' ) => tema_opt( 'email' ),
			__( 'Adres', 'tema' )   => tema_opt( 'address' ),
			__( 'Çalışma saatleri', 'tema' ) => tema_opt( 'hours' ),
		)
	);
	if ( $contact ) {
		$out .= '## ' . __( 'İletişim', 'tema' ) . $nl . $nl;
		foreach ( $contact as $label => $value ) {
			$out .= '- ' . $label . ': ' . tema_llms_clean( $value ) . $nl;
		}
		$out .= $nl;
	}

	return apply_filters( 'tema_llms_content', rtrim( $out ) . $nl );
}

/**
 * Dosyayı yazar.
 *
 * @param bool $force Elle düzenlenmiş/yabancı dosyanın üzerine yaz.
 * @return string Durum: written | disabled | foreign | unwritable
 */
function tema_llms_write( $force = false ) {
	$state = get_option( 'tema_llms_state', array() );
	$state = is_array( $state ) ? $state : array();

	if ( '1' !== tema_opt( 'llms_enable' ) ) {
		$state['status'] = 'disabled';
		update_option( 'tema_llms_state', $state, false );
		return 'disabled';
	}

	$path    = tema_llms_path();
	$content = tema_llms_build();

	// Bizim yazmadığımız (veya elle değiştirilmiş) dosyayı izinsiz ezme.
	if ( file_exists( $path ) && ! $force ) {
		$current = md5_file( $path );
		if ( empty( $state['hash'] ) || $current !== $state['hash'] ) {
			$state['status'] = 'foreign';
			update_option( 'tema_llms_state', $state, false );
			return 'foreign';
		}
	}

	$writable = file_exists( $path ) ? is_writable( $path ) : is_writable( dirname( $path ) );
	$ok       = $writable && false !== file_put_contents( $path, $content, LOCK_EX ); // phpcs:ignore WordPress.WP.AlternativeFunctions

	$state['time']   = time();
	$state['count']  = substr_count( $content, "\n- [" );
	$state['status'] = $ok ? 'written' : 'unwritable';
	if ( $ok ) {
		$state['hash'] = md5( $content );
	}
	update_option( 'tema_llms_state', $state, false );
	return $state['status'];
}

/**
 * Bu istekte yenileme gerekiyor mu? (Toplu işlemlerde tek yazım: shutdown'da.)
 *
 * @param bool|null $set true: işaretle.
 * @return bool
 */
function tema_llms_dirty( $set = null ) {
	static $dirty = false;
	if ( true === $set && ! $dirty ) {
		$dirty = true;
		add_action( 'shutdown', 'tema_llms_on_shutdown' );
	}
	return $dirty;
}

/**
 * İstek sonunda bir kez yaz.
 */
function tema_llms_on_shutdown() {
	if ( tema_llms_dirty() ) {
		tema_llms_write();
	}
}

/**
 * Yayımlama, güncelleme, yayından kaldırma.
 *
 * @param int          $post_id     Yazı ID'si.
 * @param WP_Post      $post        Yazı.
 * @param bool         $update      Güncelleme mi.
 * @param WP_Post|null $post_before Önceki hali.
 */
function tema_llms_on_save( $post_id, $post, $update, $post_before ) {
	if ( wp_is_post_revision( $post_id ) || wp_is_post_autosave( $post_id ) || ! in_array( $post->post_type, tema_seo_post_types(), true ) ) {
		return;
	}
	$was_public = $post_before && 'publish' === $post_before->post_status;
	if ( 'publish' === $post->post_status || $was_public ) {
		tema_llms_dirty( true );
	}
}
add_action( 'wp_after_insert_post', 'tema_llms_on_save', 20, 4 );

/**
 * Çöpe atma, geri alma, silme.
 *
 * @param int $post_id Yazı ID'si.
 */
function tema_llms_on_delete( $post_id ) {
	$post = get_post( $post_id );
	if ( $post && in_array( $post->post_type, tema_seo_post_types(), true ) ) {
		tema_llms_dirty( true );
	}
}
add_action( 'trashed_post', 'tema_llms_on_delete' );
add_action( 'untrashed_post', 'tema_llms_on_delete' );
add_action( 'after_delete_post', 'tema_llms_on_delete' );

/**
 * Panel kaydı (özet, iletişim bilgileri değişebilir) ve tema etkinleştirme.
 */
function tema_llms_mark() {
	tema_llms_dirty( true );
}
add_action( 'update_option_tema_options', 'tema_llms_mark' );
add_action( 'add_option_tema_options', 'tema_llms_mark' );
add_action( 'after_switch_theme', 'tema_llms_mark' );
add_action( 'update_option_blogname', 'tema_llms_mark' );

/**
 * Yedek: dosya yazılamadıysa /llms.txt isteğini WordPress'ten sun.
 * (Nginx statik .txt isteklerini PHP'ye iletmiyorsa bu yedek çalışmaz; Araçlar sayfası uyarır.)
 */
function tema_llms_virtual() {
	if ( '1' !== tema_opt( 'llms_enable' ) || ! is_404() ) {
		return;
	}
	$req  = isset( $_SERVER['REQUEST_URI'] ) ? (string) wp_parse_url( esc_url_raw( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ) : '';
	$want = (string) wp_parse_url( home_url( '/llms.txt' ), PHP_URL_PATH );
	if ( $req !== $want ) {
		return;
	}
	status_header( 200 );
	header( 'Content-Type: text/plain; charset=utf-8' );
	header( 'X-Robots-Tag: noindex' );
	echo tema_llms_build(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- düz metin.
	exit;
}
add_action( 'template_redirect', 'tema_llms_virtual', 0 );
```

## inc/admin/araclar.php

```php
<?php
/**
 * SEO ve Araçlar sayfası: llms.txt, robots.txt, .htaccess, toplu SEO, SMTP testi.
 *
 * @package tema
 */

defined( 'ABSPATH' ) || exit;

/**
 * Dosya düzenleme izni: yönetici + unfiltered_html + dosya değişikliği yasaklı değil.
 *
 * @return bool
 */
function tema_can_edit_files() {
	if ( ! current_user_can( 'manage_options' ) || ! current_user_can( 'unfiltered_html' ) ) {
		return false;
	}
	if ( ( defined( 'DISALLOW_FILE_EDIT' ) && DISALLOW_FILE_EDIT ) || ( defined( 'DISALLOW_FILE_MODS' ) && DISALLOW_FILE_MODS ) ) {
		return false;
	}
	return ! is_multisite() || is_super_admin();
}

/**
 * Dosya yazılabilir mi (yoksa klasörü yazılabilir mi)?
 *
 * @param string $path Yol.
 * @return bool
 */
function tema_path_writable( $path ) {
	return file_exists( $path ) ? is_writable( $path ) : is_writable( dirname( $path ) );
}

/**
 * Kullanıcıya tek seferlik sonuç mesajı.
 *
 * @param string $type success|error|warning.
 * @param string $text Mesaj.
 */
function tema_tool_notice( $type, $text ) {
	set_transient( 'tema_tool_msg_' . get_current_user_id(), array( $type, $text ), 120 );
}

/**
 * WordPress'in sanal robots.txt çıktısı (do_robots ile aynı mantık, header göndermeden).
 *
 * @return string
 */
function tema_virtual_robots() {
	$public = (string) get_option( 'blog_public' );
	$out    = "User-agent: *\n";
	if ( '0' === $public ) {
		$out .= "Disallow: /\n";
	} else {
		$path = (string) wp_parse_url( site_url(), PHP_URL_PATH );
		$out .= "Disallow: $path/wp-admin/\n";
		$out .= "Allow: $path/wp-admin/admin-ajax.php\n";
	}
	return (string) apply_filters( 'robots_txt', $out, $public );
}

/**
 * Önerilen robots.txt şablonu.
 *
 * @return string
 */
function tema_robots_template() {
	$path = (string) wp_parse_url( site_url(), PHP_URL_PATH );
	return "User-agent: *\nDisallow: $path/wp-admin/\nAllow: $path/wp-admin/admin-ajax.php\nDisallow: /?s=\nDisallow: /search/\n\nSitemap: " . home_url( '/wp-sitemap.xml' ) . "\n";
}

/**
 * Sayfa.
 */
function tema_araclar_render() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	$tabs = array(
		'llms'     => 'llms.txt',
		'robots'   => 'robots.txt',
		'htaccess' => '.htaccess',
		'seo'      => __( 'Toplu SEO', 'tema' ),
		'smtp'     => __( 'E-posta testi', 'tema' ),
	);
	$tab = isset( $_GET['tab'] ) ? sanitize_key( $_GET['tab'] ) : 'llms'; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	$tab = isset( $tabs[ $tab ] ) ? $tab : 'llms';
	$msg = get_transient( 'tema_tool_msg_' . get_current_user_id() );
	if ( $msg ) {
		delete_transient( 'tema_tool_msg_' . get_current_user_id() );
	}
	$can_files = tema_can_edit_files();
	$post_url  = admin_url( 'admin-post.php' );
	?>
	<div class="wrap tema-panel tema-panel--simple">
		<h1><?php esc_html_e( 'SEO ve Araçlar', 'tema' ); ?></h1>
		<?php if ( $msg ) : ?>
			<div class="notice notice-<?php echo esc_attr( $msg[0] ); ?> is-dismissible"><p><?php echo esc_html( $msg[1] ); ?></p></div>
		<?php endif; ?>

		<nav class="tema-tool-tabs">
			<?php foreach ( $tabs as $id => $label ) : ?>
				<a href="<?php echo esc_url( admin_url( 'admin.php?page=tema-araclar&tab=' . $id ) ); ?>" class="<?php echo $tab === $id ? 'is-active' : ''; ?>"><?php echo esc_html( $label ); ?></a>
			<?php endforeach; ?>
		</nav>

		<?php if ( 'llms' === $tab ) : ?>
			<?php
			$state  = get_option( 'tema_llms_state', array() );
			$status = isset( $state['status'] ) ? $state['status'] : '';
			$labels = array(
				'written'    => array( 'ok', __( 'Fiziksel dosya güncel', 'tema' ) ),
				'foreign'    => array( 'warn', __( 'Kökte bu temanın yazmadığı veya elle değiştirilmiş bir llms.txt var; üzerine yazılmadı', 'tema' ) ),
				'unwritable' => array( 'err', __( 'Dosya yazılamadı (izin). Şimdilik WordPress üzerinden sanal olarak sunuluyor', 'tema' ) ),
				'disabled'   => array( 'warn', __( 'Kapalı (Tema Paneli > SEO)', 'tema' ) ),
			);
			$badge  = isset( $labels[ $status ] ) ? $labels[ $status ] : array( 'warn', __( 'Henüz oluşturulmadı', 'tema' ) );
			?>
			<div class="tema-card">
				<table class="widefat striped"><tbody>
					<tr><th><?php esc_html_e( 'Durum', 'tema' ); ?></th><td><span class="tema-status tema-status--<?php echo esc_attr( $badge[0] ); ?>"><?php echo esc_html( $badge[1] ); ?></span></td></tr>
					<tr><th><?php esc_html_e( 'Dosya yolu', 'tema' ); ?></th><td><code><?php echo esc_html( tema_llms_path() ); ?></code></td></tr>
					<tr><th><?php esc_html_e( 'Adres', 'tema' ); ?></th><td><a href="<?php echo esc_url( home_url( '/llms.txt' ) ); ?>" target="_blank" rel="noopener"><?php echo esc_html( home_url( '/llms.txt' ) ); ?></a></td></tr>
					<tr><th><?php esc_html_e( 'Son yazım', 'tema' ); ?></th><td><?php echo ! empty( $state['time'] ) ? esc_html( wp_date( 'd.m.Y H:i', (int) $state['time'] ) ) : '—'; ?></td></tr>
					<tr><th><?php esc_html_e( 'Listelenen içerik', 'tema' ); ?></th><td><?php echo isset( $state['count'] ) ? esc_html( (string) $state['count'] ) : '—'; ?></td></tr>
				</tbody></table>
				<form method="post" action="<?php echo esc_url( $post_url ); ?>" style="margin-top:12px">
					<input type="hidden" name="action" value="tema_llms_regen">
					<?php wp_nonce_field( 'tema_llms_regen', 'tema_llms_nonce' ); ?>
					<?php submit_button( __( 'Şimdi yeniden oluştur', 'tema' ), 'primary', 'submit', false ); ?>
					<?php if ( 'foreign' === $status ) : ?>
						<label style="margin-left:12px"><input type="checkbox" name="force" value="1"> <?php esc_html_e( 'Mevcut dosyanın üzerine yaz', 'tema' ); ?></label>
					<?php endif; ?>
				</form>
			</div>
			<div class="tema-card">
				<h2><?php esc_html_e( 'Önizleme (şu anki içerikten)', 'tema' ); ?></h2>
				<textarea class="tema-file-editor" readonly><?php echo esc_textarea( tema_llms_build() ); ?></textarea>
			</div>

		<?php elseif ( 'robots' === $tab ) : ?>
			<?php
			$path     = tema_site_root_path() . 'robots.txt';
			$exists   = file_exists( $path );
			$content  = $exists ? (string) file_get_contents( $path ) : tema_virtual_robots(); // phpcs:ignore WordPress.WP.AlternativeFunctions
			$editable = $can_files && tema_path_writable( $path );
			?>
			<div class="tema-card">
				<p>
					<span class="tema-status tema-status--<?php echo $exists ? 'ok' : 'warn'; ?>"><?php echo $exists ? esc_html__( 'Fiziksel dosya', 'tema' ) : esc_html__( 'Fiziksel dosya yok: WordPress\'in sanal robots.txt\'si gösteriliyor. Kaydedince fiziksel dosya oluşturulur.', 'tema' ); ?></span>
					<code><?php echo esc_html( $path ); ?></code>
				</p>
				<?php if ( '0' === (string) get_option( 'blog_public' ) ) : ?>
					<div class="notice notice-warning inline"><p><?php esc_html_e( 'Ayarlar > Okuma\'da "Arama motorlarının bu siteyi dizinlemesini engelle" işaretli.', 'tema' ); ?></p></div>
				<?php endif; ?>
				<form method="post" action="<?php echo esc_url( $post_url ); ?>">
					<input type="hidden" name="action" value="tema_save_robots">
					<?php wp_nonce_field( 'tema_save_robots', 'tema_robots_nonce' ); ?>
					<textarea name="robots" id="tema-robots" class="tema-file-editor" <?php disabled( ! $editable ); ?>><?php echo esc_textarea( $content ); ?></textarea>
					<?php if ( $editable ) : ?>
						<p>
							<?php submit_button( __( 'robots.txt dosyasını kaydet', 'tema' ), 'primary', 'submit', false ); ?>
							<button type="button" class="button" onclick="document.getElementById('tema-robots').value=<?php echo esc_attr( wp_json_encode( tema_robots_template() ) ); ?>;"><?php esc_html_e( 'Önerilen şablonu yükle', 'tema' ); ?></button>
							<?php if ( $exists ) : ?>
								<button type="submit" name="delete" value="1" class="button-link-delete" onclick="return confirm('<?php echo esc_js( __( 'Fiziksel robots.txt silinsin ve WordPress\'in sanal robots.txt\'sine dönülsün mü?', 'tema' ) ); ?>');"><?php esc_html_e( 'Fiziksel dosyayı sil', 'tema' ); ?></button>
							<?php endif; ?>
						</p>
					<?php else : ?>
						<p class="description"><?php esc_html_e( 'Düzenleme kapalı: dosya/klasör yazılabilir değil veya yetkiniz yok (DISALLOW_FILE_EDIT).', 'tema' ); ?></p>
					<?php endif; ?>
				</form>
			</div>

		<?php elseif ( 'htaccess' === $tab ) : ?>
			<?php
			global $is_apache;
			$path     = tema_site_root_path() . '.htaccess';
			$exists   = file_exists( $path );
			$content  = $exists ? (string) file_get_contents( $path ) : ''; // phpcs:ignore WordPress.WP.AlternativeFunctions
			$editable = $can_files && $is_apache && tema_path_writable( $path );
			$backups  = get_option( 'tema_htaccess_backups', array() );
			?>
			<div class="tema-card">
				<?php if ( ! $is_apache ) : ?>
					<div class="notice notice-warning inline"><p><?php esc_html_e( 'Sunucunuz Apache/LiteSpeed değil (ör. Nginx). .htaccess dosyası bu sunucuda etkisizdir; düzenleme kapalı.', 'tema' ); ?></p></div>
				<?php endif; ?>
				<div class="notice notice-info inline"><p><?php esc_html_e( 'Hatalı bir .htaccess siteyi açılmaz hale getirebilir. Her kayıttan önce yedek alınır; kayıttan sonra site otomatik test edilir ve 500 hatası alınırsa eski hali geri yüklenir.', 'tema' ); ?></p></div>
				<p><code><?php echo esc_html( $path ); ?></code></p>
				<form method="post" action="<?php echo esc_url( $post_url ); ?>">
					<input type="hidden" name="action" value="tema_save_htaccess">
					<?php wp_nonce_field( 'tema_save_htaccess', 'tema_htaccess_nonce' ); ?>
					<textarea name="htaccess" class="tema-file-editor" <?php disabled( ! $editable ); ?>><?php echo esc_textarea( $content ); ?></textarea>
					<?php if ( $editable ) : ?>
						<p><label><input type="checkbox" name="allow_no_wp" value="1"> <?php esc_html_e( '"# BEGIN WordPress … # END WordPress" bloğunu bilerek kaldırıyorum', 'tema' ); ?></label></p>
						<?php submit_button( __( '.htaccess dosyasını kaydet', 'tema' ), 'primary', 'submit', false ); ?>
					<?php endif; ?>
				</form>
			</div>
			<?php if ( $backups && $editable ) : ?>
				<div class="tema-card">
					<h2><?php esc_html_e( 'Yedekler (son 5)', 'tema' ); ?></h2>
					<table class="widefat striped"><tbody>
					<?php foreach ( array_reverse( $backups, true ) as $i => $b ) : ?>
						<tr>
							<td><?php echo esc_html( wp_date( 'd.m.Y H:i:s', (int) $b['time'] ) ); ?></td>
							<td><?php echo esc_html( size_format( strlen( $b['content'] ) ) ); ?></td>
							<td>
								<form method="post" action="<?php echo esc_url( $post_url ); ?>">
									<input type="hidden" name="action" value="tema_restore_htaccess">
									<input type="hidden" name="index" value="<?php echo esc_attr( (string) $i ); ?>">
									<?php wp_nonce_field( 'tema_restore_htaccess', 'tema_htaccess_nonce' ); ?>
									<button type="submit" class="button" onclick="return confirm('<?php echo esc_js( __( 'Bu yedek geri yüklensin mi?', 'tema' ) ); ?>');"><?php esc_html_e( 'Geri yükle', 'tema' ); ?></button>
								</form>
							</td>
						</tr>
					<?php endforeach; ?>
					</tbody></table>
				</div>
			<?php endif; ?>

		<?php elseif ( 'seo' === $tab ) : ?>
			<?php $missing = tema_seo_missing_ids( 1000 ); ?>
			<div class="tema-card">
				<p><?php esc_html_e( 'Tema etkinleştirilmeden önce yayımlanmış içeriklerin SEO verisi (meta title, description, şema) yoktur. Bu araç sadece eksik olanları oluşturur; dolu alanlara dokunmaz. Her tıklamada en fazla 200 içerik işlenir.', 'tema' ); ?></p>
				<p><strong><?php echo esc_html( sprintf( /* translators: %d: sayı */ __( 'SEO verisi eksik içerik: %d', 'tema' ), count( $missing ) ) ); ?></strong></p>
				<?php if ( $missing ) : ?>
					<form method="post" action="<?php echo esc_url( $post_url ); ?>">
						<input type="hidden" name="action" value="tema_seo_bulk">
						<?php wp_nonce_field( 'tema_seo_bulk', 'tema_seo_bulk_nonce' ); ?>
						<?php submit_button( __( 'Eksik SEO verilerini oluştur', 'tema' ), 'primary', 'submit', false ); ?>
					</form>
				<?php endif; ?>
			</div>

		<?php elseif ( 'smtp' === $tab ) : ?>
			<div class="tema-card">
				<table class="widefat striped"><tbody>
					<tr><th><?php esc_html_e( 'SMTP', 'tema' ); ?></th><td><?php echo '1' === tema_opt( 'smtp_enable' ) ? '<span class="tema-status tema-status--ok">' . esc_html__( 'Açık', 'tema' ) . '</span> ' . esc_html( tema_opt( 'smtp_host' ) . ':' . tema_opt( 'smtp_port' ) . ' (' . tema_opt( 'smtp_secure' ) . ')' ) : '<span class="tema-status tema-status--warn">' . esc_html__( 'Kapalı: sunucunun PHP mail() işlevi kullanılıyor', 'tema' ) . '</span>'; ?></td></tr>
					<tr><th><?php esc_html_e( 'Gönderen', 'tema' ); ?></th><td><?php echo esc_html( tema_mail_from_name( '' ) . ' <' . tema_mail_from_email( get_option( 'admin_email' ) ) . '>' ); ?></td></tr>
					<tr><th><?php esc_html_e( 'Son hata', 'tema' ); ?></th><td><?php echo esc_html( (string) get_option( 'tema_mail_last_error', '—' ) ); ?></td></tr>
				</tbody></table>
				<form method="post" action="<?php echo esc_url( $post_url ); ?>" style="margin-top:12px">
					<input type="hidden" name="action" value="tema_smtp_test">
					<?php wp_nonce_field( 'tema_smtp_test', 'tema_smtp_nonce' ); ?>
					<label><?php esc_html_e( 'Test e-postası gönderilecek adres', 'tema' ); ?>
						<input type="email" name="to" value="<?php echo esc_attr( wp_get_current_user()->user_email ); ?>" class="regular-text" required>
					</label>
					<?php submit_button( __( 'Test e-postası gönder', 'tema' ), 'primary', 'submit', false ); ?>
				</form>
				<p class="description"><?php esc_html_e( 'Ayarlar: Tema Paneli > E-posta (SMTP).', 'tema' ); ?></p>
			</div>
		<?php endif; ?>
	</div>
	<?php
}

/**
 * Ortak işleyici başlangıcı: yetki + nonce.
 *
 * @param string $action Nonce eylemi.
 * @param string $field  Nonce alanı.
 * @param bool   $files  Dosya düzenleme yetkisi gerekli mi.
 */
function tema_tool_guard( $action, $field, $files = false ) {
	if ( ! current_user_can( 'manage_options' ) || ( $files && ! tema_can_edit_files() ) ) {
		wp_die( esc_html__( 'Yetkiniz yok.', 'tema' ), 403 );
	}
	check_admin_referer( $action, $field );
}

/**
 * Araçlar sayfasına dön.
 *
 * @param string $tab Sekme.
 */
function tema_tool_back( $tab ) {
	wp_safe_redirect( admin_url( 'admin.php?page=tema-araclar&tab=' . $tab ) );
	exit;
}

/**
 * llms.txt'yi şimdi oluştur.
 */
function tema_handle_llms_regen() {
	tema_tool_guard( 'tema_llms_regen', 'tema_llms_nonce' );
	$status = tema_llms_write( ! empty( $_POST['force'] ) );
	$texts  = array(
		'written'    => array( 'success', __( 'llms.txt oluşturuldu.', 'tema' ) ),
		'foreign'    => array( 'warning', __( 'Mevcut dosyanın üzerine yazılmadı. "Mevcut dosyanın üzerine yaz" kutusunu işaretleyin.', 'tema' ) ),
		'unwritable' => array( 'error', __( 'Dosya yazılamadı: kök dizin yazma izni yok. Sanal llms.txt sunuluyor.', 'tema' ) ),
		'disabled'   => array( 'warning', __( 'llms.txt Tema Paneli > SEO\'dan kapalı.', 'tema' ) ),
	);
	tema_tool_notice( $texts[ $status ][0], $texts[ $status ][1] );
	tema_tool_back( 'llms' );
}
add_action( 'admin_post_tema_llms_regen', 'tema_handle_llms_regen' );

/**
 * robots.txt kaydet / sil.
 */
function tema_handle_save_robots() {
	tema_tool_guard( 'tema_save_robots', 'tema_robots_nonce', true );
	$path = tema_site_root_path() . 'robots.txt';
	if ( ! empty( $_POST['delete'] ) ) {
		if ( file_exists( $path ) ) {
			wp_delete_file( $path );
		}
		$ok = ! file_exists( $path );
		tema_tool_notice( $ok ? 'success' : 'error', $ok ? __( 'Fiziksel robots.txt silindi.', 'tema' ) : __( 'Dosya silinemedi.', 'tema' ) );
		tema_tool_back( 'robots' );
	}
	$content = isset( $_POST['robots'] ) ? wp_unslash( $_POST['robots'] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
	$content = str_replace( "\r\n", "\n", wp_check_invalid_utf8( (string) $content ) );
	$content = rtrim( wp_strip_all_tags( $content ) ) . "\n";
	if ( strlen( $content ) > 64 * KB_IN_BYTES ) {
		tema_tool_notice( 'error', __( 'robots.txt 64 KB\'tan büyük olamaz.', 'tema' ) );
		tema_tool_back( 'robots' );
	}
	$ok = tema_path_writable( $path ) && false !== file_put_contents( $path, $content, LOCK_EX ); // phpcs:ignore WordPress.WP.AlternativeFunctions
	tema_tool_notice( $ok ? 'success' : 'error', $ok ? __( 'robots.txt kaydedildi.', 'tema' ) : __( 'robots.txt yazılamadı (izin).', 'tema' ) );
	tema_tool_back( 'robots' );
}
add_action( 'admin_post_tema_save_robots', 'tema_handle_save_robots' );

/**
 * .htaccess yazar; önce yedekler, sonra siteyi test eder, 500 ise geri alır.
 *
 * @param string $content Yeni içerik.
 * @return array [ tür, mesaj ]
 */
function tema_write_htaccess( $content ) {
	$path = tema_site_root_path() . '.htaccess';
	$old  = file_exists( $path ) ? (string) file_get_contents( $path ) : ''; // phpcs:ignore WordPress.WP.AlternativeFunctions

	$backups   = get_option( 'tema_htaccess_backups', array() );
	$backups   = is_array( $backups ) ? $backups : array();
	$backups[] = array(
		'time'    => time(),
		'content' => $old,
	);
	update_option( 'tema_htaccess_backups', array_slice( $backups, -5 ), false );

	if ( ! tema_path_writable( $path ) || false === file_put_contents( $path, $content, LOCK_EX ) ) { // phpcs:ignore WordPress.WP.AlternativeFunctions
		return array( 'error', __( '.htaccess yazılamadı (izin).', 'tema' ) );
	}

	// Kendi kendine test: site 500 veriyorsa eski hali geri yükle.
	$res = wp_remote_get(
		add_query_arg( 'tema-htaccess-test', time(), home_url( '/' ) ),
		array(
			'timeout'     => 10,
			'redirection' => 0,
			'sslverify'   => apply_filters( 'https_local_ssl_verify', false ),
		)
	);
	if ( ! is_wp_error( $res ) && (int) wp_remote_retrieve_response_code( $res ) >= 500 ) {
		file_put_contents( $path, $old, LOCK_EX ); // phpcs:ignore WordPress.WP.AlternativeFunctions
		return array( 'error', sprintf( /* translators: %d: HTTP kodu */ __( 'Yeni .htaccess ile site %d hatası verdi; eski hali otomatik geri yüklendi.', 'tema' ), (int) wp_remote_retrieve_response_code( $res ) ) );
	}
	if ( is_wp_error( $res ) ) {
		return array( 'warning', __( '.htaccess kaydedildi ama site otomatik test edilemedi (sunucu kendi kendine bağlantıya izin vermiyor). Siteyi yeni sekmede kontrol edin.', 'tema' ) );
	}
	return array( 'success', __( '.htaccess kaydedildi ve site test edildi.', 'tema' ) );
}

/**
 * .htaccess kaydet.
 */
function tema_handle_save_htaccess() {
	global $is_apache;
	tema_tool_guard( 'tema_save_htaccess', 'tema_htaccess_nonce', true );
	if ( ! $is_apache ) {
		tema_tool_back( 'htaccess' );
	}
	$path    = tema_site_root_path() . '.htaccess';
	$old     = file_exists( $path ) ? (string) file_get_contents( $path ) : ''; // phpcs:ignore WordPress.WP.AlternativeFunctions
	$content = isset( $_POST['htaccess'] ) ? wp_unslash( $_POST['htaccess'] ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
	$content = rtrim( str_replace( "\r\n", "\n", wp_check_invalid_utf8( (string) $content ) ) ) . "\n";

	if ( strlen( $content ) > 256 * KB_IN_BYTES ) {
		tema_tool_notice( 'error', __( '.htaccess 256 KB\'tan büyük olamaz.', 'tema' ) );
		tema_tool_back( 'htaccess' );
	}
	$had_wp = false !== strpos( $old, '# BEGIN WordPress' );
	$has_wp = false !== strpos( $content, '# BEGIN WordPress' ) && false !== strpos( $content, '# END WordPress' );
	if ( $had_wp && ! $has_wp && empty( $_POST['allow_no_wp'] ) ) {
		tema_tool_notice( 'error', __( 'WordPress bloğu (# BEGIN WordPress … # END WordPress) kaldırılmış. Kalıcı bağlantılar bozulur. Bilerek yapıyorsanız onay kutusunu işaretleyin.', 'tema' ) );
		tema_tool_back( 'htaccess' );
	}
	$result = tema_write_htaccess( $content );
	tema_tool_notice( $result[0], $result[1] );
	tema_tool_back( 'htaccess' );
}
add_action( 'admin_post_tema_save_htaccess', 'tema_handle_save_htaccess' );

/**
 * .htaccess yedeğini geri yükle.
 */
function tema_handle_restore_htaccess() {
	tema_tool_guard( 'tema_restore_htaccess', 'tema_htaccess_nonce', true );
	$backups = get_option( 'tema_htaccess_backups', array() );
	$index   = isset( $_POST['index'] ) ? absint( $_POST['index'] ) : -1;
	if ( ! isset( $backups[ $index ] ) ) {
		tema_tool_back( 'htaccess' );
	}
	$result = tema_write_htaccess( (string) $backups[ $index ]['content'] );
	tema_tool_notice( $result[0], $result[1] );
	tema_tool_back( 'htaccess' );
}
add_action( 'admin_post_tema_restore_htaccess', 'tema_handle_restore_htaccess' );

/**
 * SEO verisi hiç üretilmemiş yayımlanmış içerikler.
 *
 * @param int $limit En fazla.
 * @return int[]
 */
function tema_seo_missing_ids( $limit ) {
	return get_posts(
		array(
			'post_type'      => tema_seo_post_types(),
			'post_status'    => 'publish',
			'posts_per_page' => $limit,
			'fields'         => 'ids',
			'post__not_in'   => array( (int) get_option( 'page_on_front' ) ),
			'meta_query'     => array( // phpcs:ignore WordPress.DB.SlowDBQuery.slow_db_query_meta_query
				array(
					'key'     => '_tema_seo_init',
					'compare' => 'NOT EXISTS',
				),
			),
		)
	);
}

/**
 * Toplu SEO üretimi (her seferde 200).
 */
function tema_handle_seo_bulk() {
	tema_tool_guard( 'tema_seo_bulk', 'tema_seo_bulk_nonce' );
	$ids = tema_seo_missing_ids( 200 );
	foreach ( $ids as $id ) {
		tema_seo_generate_for_post( $id );
	}
	tema_llms_dirty( true );
	tema_tool_notice( 'success', sprintf( /* translators: %d: sayı */ __( '%d içerik için SEO verisi oluşturuldu.', 'tema' ), count( $ids ) ) );
	tema_tool_back( 'seo' );
}
add_action( 'admin_post_tema_seo_bulk', 'tema_handle_seo_bulk' );

/**
 * SMTP test e-postası.
 */
function tema_handle_smtp_test() {
	tema_tool_guard( 'tema_smtp_test', 'tema_smtp_nonce' );
	$to = isset( $_POST['to'] ) ? sanitize_email( wp_unslash( $_POST['to'] ) ) : '';
	if ( ! is_email( $to ) ) {
		tema_tool_notice( 'error', __( 'Geçerli bir e-posta adresi girin.', 'tema' ) );
		tema_tool_back( 'smtp' );
	}
	delete_option( 'tema_mail_last_error' );
	$sent = wp_mail(
		$to,
		sprintf( /* translators: %s: site adı */ __( '%s: SMTP test e-postası', 'tema' ), get_bloginfo( 'name' ) ),
		__( 'Bu bir test e-postasıdır. Bu mesajı aldıysanız e-posta ayarlarınız çalışıyor.', 'tema' )
	);
	$err = (string) get_option( 'tema_mail_last_error', '' );
	tema_tool_notice( $sent ? 'success' : 'error', $sent ? __( 'Test e-postası gönderildi. Gelen kutunuzu (ve spam klasörünü) kontrol edin.', 'tema' ) : sprintf( /* translators: %s: hata */ __( 'Gönderilemedi: %s', 'tema' ), $err ? $err : __( 'bilinmeyen hata', 'tema' ) ) );
	tema_tool_back( 'smtp' );
}
add_action( 'admin_post_tema_smtp_test', 'tema_handle_smtp_test' );
```

> `tema_mail_from_name()`, `tema_mail_from_email()` ve `tema_mail_last_error` seçeneği `formlar-smtp.md` §inc/smtp.php'dedir.

## Kontrol listesi

- [ ] Tema Paneli > SEO: ana sayfa meta title, description ve schema alanları var; varsayılanları orijinal HTML'den (title, meta description, JSON-LD)
- [ ] Ana sayfa kaynağında: `<title>`, `<meta name="description">`, OG etiketleri ve şema paneldeki değerlerle aynı
- [ ] Geçersiz JSON ana sayfa şemasına kaydedilmiyor, uyarı çıkıyor
- [ ] Yeni yazı ekranında içeriğin altında "SEO ve Şema" kutusu var; sayaçlar ve Google önizlemesi çalışıyor
- [ ] Taslak kaydedince şema oluşmuyor; **ilk "Yayımla"da** title (H1), description ve şema dolu geliyor
- [ ] Title veya açıklama ilk yayından önce elle yazıldıysa korunuyor
- [ ] Şema elle değiştirilip "Güncelle"ye basılınca değişiklik **korunuyor**, yeniden üretilmiyor
- [ ] "Şemayı yeniden oluştur" işaretlenince (sadece o zaman) şema yeniden üretiliyor
- [ ] Zamanlanmış yazı yayımlandığında da üretim çalışıyor
- [ ] Hızlı Düzenleme SEO verisini silmiyor
- [ ] Geçersiz şema JSON'u sitede basılmıyor ve kutuda hata gösteriliyor
- [ ] Ana sayfa olarak ayarlı sayfanın kutusu panele yönlendiriyor
- [ ] noindex işaretli içerik `<meta name="robots" content="noindex, follow">` alıyor ve llms.txt'den çıkıyor
- [ ] SEO eklentisi etkinken tema title/meta/şema basmıyor
- [ ] llms.txt site kökünde fiziksel dosya; yazı yayımlanınca, güncellenince, çöpe atılınca güncelleniyor
- [ ] Elle oluşturulmuş eski llms.txt izinsiz ezilmiyor; "üzerine yaz" ile ezilebiliyor
- [ ] Yazma izni yokken /llms.txt sanal olarak sunuluyor ve Araçlar sayfası bunu söylüyor
- [ ] robots.txt: sanal içerik gösteriliyor, kaydedince fiziksel dosya oluşuyor, silince sanala dönülüyor
- [ ] .htaccess: Nginx'te düzenleme kapalı; kayıtta yedek alınıyor; WordPress bloğu silinirse onay isteniyor; 500 hatasında otomatik geri yükleniyor; yedekten geri yükleme çalışıyor
- [ ] `DISALLOW_FILE_EDIT` tanımlıysa robots/.htaccess düzenleme kapalı
- [ ] Toplu SEO yalnızca eksik içerikleri dolduruyor
