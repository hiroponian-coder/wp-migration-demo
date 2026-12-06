<?php
/**
 * 子テーマの設定。親テーマ（Twenty Twenty-Four）のファイルは直接直さない。
 *  1. 子テーマの style.css を読み込む
 *  2. 予約ボタンのリンクに、サイトの場所を足す（Playground の scope の下でも動くように。普通のサイトでは不要）
 *  （「デモ（架空）」の帯は、Before でも出るよう blueprint の mu-plugin で出している）
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'naginoki-child', get_stylesheet_uri(), array(), wp_get_theme()->get( 'Version' ) );
} );

add_filter( 'render_block_core_button', function ( $html ) {
	return preg_replace( '#href="/(?!/)#', 'href="' . esc_url( home_url( '/' ) ), $html );
} );

