<?php
/**
 * 「移行した結果」のサイトを作る。WordPress Playground の blueprint.json から1回だけ呼ばれる。
 * 本番の移行では使わない（本番は、管理画面の入力や WP-CLI・インポートで同じことをする）。
 * 材料: seed/pages.json・seed/posts.json（tools/convert_to_blocks.py が old-site/ から作った）と seed/images/
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
if ( get_option( 'hoshinoki_seeded' ) ) {
	return;
}
// blueprint は未ログインで動くため、HTML の自動除去（kses）を止める。さもないと form・input が消える
kses_remove_filters();
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
require_once ABSPATH . 'wp-admin/includes/image.php';

$seed = get_stylesheet_directory() . '/seed';

// ---- サイトの基本設定 ----
update_option( 'blogname', 'ほしの木学習塾（デモ）' );
update_option( 'blogdescription', '小学生・中学生のための少人数制の学習塾（デモ・架空）' );
update_option( 'timezone_string', 'Asia/Tokyo' );
update_option( 'permalink_structure', '/%postname%/' ); // 新 URL を /about/ の形にする

// ---- 画像をメディアに入れる（旧サイトの画像ファイルをそのまま移す） ----
$img_url = array();
foreach ( glob( $seed . '/images/*' ) as $path ) {
	$tmp = wp_tempnam( basename( $path ) );
	copy( $path, $tmp );
	$id = media_handle_sideload( array( 'name' => basename( $path ), 'tmp_name' => $tmp ), 0 );
	if ( ! is_wp_error( $id ) ) {
		$img_url[ basename( $path ) ] = wp_get_attachment_url( $id );
	}
}

// ---- お知らせの最新3件（ホーム用）と一覧（お知らせページ用） ----
$news_cat = wp_insert_term( 'お知らせ', 'category' );
$news_cat = is_wp_error( $news_cat ) ? get_cat_ID( 'お知らせ' ) : $news_cat['term_id'];
$latest   = '<!-- wp:heading --><h2 class="wp-block-heading">お知らせ（最新）</h2><!-- /wp:heading -->'
	. hoshinoki_query( 3 )
	. '<!-- wp:paragraph --><p><a href="' . esc_url( home_url( '/news/' ) ) . '">お知らせの一覧へ</a></p><!-- /wp:paragraph -->';

function hoshinoki_query( $per_page, $excerpt = false ) {
	return '<!-- wp:query {"queryId":' . $per_page . ',"query":{"perPage":' . $per_page . ',"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false}} -->'
		. '<div class="wp-block-query"><!-- wp:post-template -->'
		. '<!-- wp:group {"layout":{"type":"flex","flexWrap":"wrap"}} --><div class="wp-block-group">'
		. '<!-- wp:post-date {"format":"Y.m.d"} /--><!-- wp:post-title {"isLink":true} /--></div><!-- /wp:group -->'
		. ( $excerpt ? '<!-- wp:post-excerpt {"moreText":""} /-->' : '' )
		. '<!-- /wp:post-template --></div><!-- /wp:query -->';
}

// ---- 固定ページ ----
$meta_add = array();
$fh = fopen( $seed . '/meta-additions.csv', 'r' );
fgetcsv( $fh );
while ( ( $r = fgetcsv( $fh ) ) !== false ) {
	$meta_add[ $r[0] ] = $r[1];
}
fclose( $fh );

$home_id = 0;
foreach ( json_decode( file_get_contents( $seed . '/pages.json' ), true ) as $p ) {
	$content = str_replace( '<!--NEWS_LATEST-->', $latest, $p['content'] );
	$content = str_replace( '<!--NEWS_LIST-->', hoshinoki_query( 10, true ), $content );
	// サイト内リンク（/about/ のような形）に、サイトの場所を足す（Playground の「scope」の下でも動くように）
	$content = preg_replace( '#href="/(?!/)#', 'href="' . home_url( '/' ), $content );
	$content = preg_replace_callback( '/\{\{img:([^}]+)\}\}/', function ( $m ) use ( $img_url ) {
		return $img_url[ $m[1] ] ?? '';
	}, $content );
	$id = wp_insert_post( array(
		'post_type' => 'page', 'post_status' => 'publish', 'post_title' => $p['title'],
		'post_name' => $p['slug'], 'post_content' => $content, 'menu_order' => $p['order'],
	) );
	$desc = $p['meta_description'] !== '' ? $p['meta_description'] : ( $meta_add[ $p['slug'] ] ?? '' );
	if ( $desc !== '' ) {
		update_post_meta( $id, 'meta_description', $desc );
	}
	if ( 'home' === $p['slug'] ) {
		$home_id = $id;
	}
}
update_option( 'show_on_front', 'page' );
update_option( 'page_on_front', $home_id );

// ---- お知らせ（投稿） ----
foreach ( json_decode( file_get_contents( $seed . '/posts.json' ), true ) as $n ) {
	wp_insert_post( array(
		'post_type' => 'post', 'post_status' => 'publish', 'post_title' => $n['title'],
		'post_content' => $n['content'], 'post_date' => $n['date'], 'post_category' => array( $news_cat ),
	) );
}

// 最初から入っているサンプルの投稿・ページを消す
wp_delete_post( 1, true );
wp_delete_post( (int) get_option( 'wp_page_for_privacy_policy' ), true ); // 下書きのプライバシーポリシーも消す
foreach ( get_posts( array( 'post_type' => 'page', 'name' => 'sample-page', 'numberposts' => 1 ) ) as $s ) {
	wp_delete_post( $s->ID, true );
}

flush_rewrite_rules();
update_option( 'hoshinoki_seeded', 1 );
