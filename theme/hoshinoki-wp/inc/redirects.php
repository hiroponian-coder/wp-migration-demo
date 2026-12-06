<?php
/**
 * 旧 URL → 新 URL の 301 リダイレクト（プラグインなし）。
 * 対応表は ../migration/url-map.csv と同じ内容の redirect-map.csv（build_zip.py がコピーする）。
 * 直し方: 行を足す・直すときは、migration/url-map.csv を直して build_zip.py を実行する。
 *
 * 仕組み: 存在しない URL へのアクセスは WordPress に渡る。template_redirect の時点で
 *         アクセスされたパスが表にあれば、新しい URL に 301 で飛ばす。
 *         ・大文字小文字は区別しない  ・?以降（クエリ）は見ない
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function hoshinoki_redirect_map() {
	static $map = null;
	if ( null !== $map ) {
		return $map;
	}
	$map  = array();
	$file = __DIR__ . '/redirect-map.csv';
	if ( ! is_readable( $file ) ) {
		return $map;
	}
	$fh = fopen( $file, 'r' );
	fgetcsv( $fh ); // 見出しの行
	while ( ( $row = fgetcsv( $fh ) ) !== false ) {
		if ( count( $row ) >= 2 && $row[0] !== '' && $row[0] !== '/' ) { // トップ（/）は動かさない
			$map[ strtolower( $row[0] ) ] = $row[1];
		}
	}
	fclose( $fh );
	return $map;
}

add_action( 'template_redirect', function () {
	$path = strtolower( wp_parse_url( $_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH ) ?? '' );
	// サイトが /sub/ のような下の階層にあるときは、その分を取り除く
	$base = strtolower( rtrim( wp_parse_url( home_url( '/' ), PHP_URL_PATH ) ?? '', '/' ) );
	if ( $base !== '' && strpos( $path, $base ) === 0 ) {
		$path = substr( $path, strlen( $base ) );
	}
	$map = hoshinoki_redirect_map();
	if ( isset( $map[ $path ] ) ) {
		wp_safe_redirect( home_url( $map[ $path ] ), 301 );
		exit;
	}
}, 0 );
