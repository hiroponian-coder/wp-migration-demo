<?php
/**
 * 子テーマの設定。
 *  1. 旧サイトの URL → 新サイトの URL の 301 リダイレクト（inc/redirects.php）
 *  2. meta description の出力（プラグインなしの最小の実装。本番では SEO プラグインを使う想定）
 *  3. 「デモ（架空）」の表示
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

require_once get_stylesheet_directory() . '/inc/redirects.php';

// 子テーマの style.css を読み込む（ブロックテーマでは自動で読まれないため）
add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'hoshinoki-wp', get_stylesheet_uri(), array(), wp_get_theme()->get( 'Version' ) );
} );

// ---- meta description ----
// 固定ページ・投稿のカスタムフィールド「meta_description」を <meta name="description"> に出す。
add_action( 'init', function () {
	foreach ( array( 'page', 'post' ) as $type ) {
		add_post_type_support( $type, 'custom-fields' );
		register_post_meta( $type, 'meta_description', array(
			'single' => true, 'type' => 'string', 'show_in_rest' => true,
		) );
	}
} );
add_action( 'wp_head', function () {
	$desc = '';
	if ( is_singular() ) {
		$desc = (string) get_post_meta( get_queried_object_id(), 'meta_description', true );
	} elseif ( is_home() || is_front_page() ) {
		$desc = (string) get_bloginfo( 'description' );
	}
	if ( $desc !== '' ) {
		echo '<meta name="description" content="' . esc_attr( $desc ) . '">' . "\n";
	}
}, 1 );

// ---- デモ表示 ----
add_action( 'wp_footer', function () {
	echo '<div class="demo-bar">デモサイト（架空の学習塾です。実在の団体とは関係ありません）</div>';
} );
