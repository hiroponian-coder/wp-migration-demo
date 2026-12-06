<?php
/**
 * 「直す前の」サイトの内容を作る。WordPress Playground の blueprint から1回だけ呼ばれる。
 * わざと、よくある崩れの原因（固定幅の画像・表、クラスだけ付いたフォームなど）を入れてある。
 * 本番サイトでは使わない。
 */
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}
if ( get_option( 'soyokaze_seeded' ) ) {
	return;
}
// blueprint は未ログインで動くため、HTML の自動除去（kses）を止める。さもないと form・input が消える
kses_remove_filters();
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
require_once ABSPATH . 'wp-admin/includes/image.php';

update_option( 'blogname', 'そよかぜ整体院（デモ）' );
update_option( 'blogdescription', '' );
update_option( 'timezone_string', 'Asia/Tokyo' );
update_option( 'permalink_structure', '/%postname%/' );

// ヒーロー画像
$src = get_theme_root() . '/soyokaze-child/seed/hero.jpg';
$tmp = wp_tempnam( 'hero.jpg' );
copy( $src, $tmp );
$att  = media_handle_sideload( array( 'name' => 'hero.jpg', 'tmp_name' => $tmp ), 0 );
$hero = is_wp_error( $att ) ? '' : wp_get_attachment_url( $att );

// お知らせ（投稿）
$news = array(
	array( '2026-12-01 10:00:00', '年末年始の営業についてのお知らせ（12月30日〜1月3日はお休みします）' ),
	array( '2026-11-15 10:00:00', '冬の肩こり・腰痛ケアのコースを始めました' ),
	array( '2026-11-01 10:00:00', 'ホームページをリニューアルしました' ),
	array( '2026-10-10 10:00:00', '初めての方向けの体験メニューを用意しました' ),
);
foreach ( $news as $n ) {
	wp_insert_post( array( 'post_type' => 'post', 'post_status' => 'publish', 'post_title' => $n[1],
		'post_content' => '<!-- wp:paragraph --><p>くわしくは、お電話でお問い合わせください。（デモの文章です）</p><!-- /wp:paragraph -->',
		'post_date' => $n[0] ) );
}

// 古いサイトからコピーして貼った、という想定の HTML（固定幅の画像・表）
$hero_html = '<!-- wp:html --><p><img src="' . esc_url( $hero ) . '" width="800" height="300" style="width:800px;height:300px" alt="からだを、ゆるめる"></p><!-- /wp:html -->';

$query = '<!-- wp:query {"queryId":1,"className":"news-list","query":{"perPage":4,"pages":0,"offset":0,"postType":"post","order":"desc","orderBy":"date","inherit":false}} -->'
	. '<div class="wp-block-query news-list"><!-- wp:post-template -->'
	. '<!-- wp:post-title {"isLink":true} /--><!-- wp:post-date {"format":"Y.m.d"} /-->'
	. '<!-- /wp:post-template --></div><!-- /wp:query -->';

$home = '<!-- wp:paragraph --><p>肩こり・腰痛・姿勢のお悩みを、一人ひとりに合わせてやさしくほぐします。初めての方も、お気軽にどうぞ。</p><!-- /wp:paragraph -->'
	. $hero_html
	. '<!-- wp:heading --><h2 class="wp-block-heading">お知らせ</h2><!-- /wp:heading -->' . $query
	. '<!-- wp:paragraph --><p>電話でのご予約： 000-0000-0000（架空の番号です）　受付時間 平日 10:00〜20:00 ／ 土 10:00〜17:00 ／ 日・祝 休み</p><!-- /wp:paragraph -->';

$price = '<!-- wp:paragraph --><p>主なメニューと料金です。（金額は架空の例です）</p><!-- /wp:paragraph -->'
	. '<!-- wp:html --><table width="720" border="1" cellpadding="6" cellspacing="0" style="width:720px">'
	. '<tr><th>メニュー</th><th>時間</th><th>通常料金</th><th>初回料金</th><th>備考</th></tr>'
	. '<tr><td>全身調整</td><td>60分</td><td>6,000円</td><td>4,800円</td><td>初めての方におすすめ</td></tr>'
	. '<tr><td>肩・首のケア</td><td>30分</td><td>3,500円</td><td>2,800円</td><td>デスクワークの方に</td></tr>'
	. '<tr><td>腰のケア</td><td>30分</td><td>3,500円</td><td>2,800円</td><td>立ち仕事の方に</td></tr>'
	. '<tr><td>姿勢の見直し</td><td>45分</td><td>4,800円</td><td>3,900円</td><td>予約制</td></tr>'
	. '</table><!-- /wp:html -->';

$form = '<!-- wp:paragraph --><p>ご予約・ご相談はこちらから。（デモのため、送信されません）</p><!-- /wp:paragraph -->'
	. '<!-- wp:html --><form class="contact-form" onsubmit="return false">'
	. '<label for="n">お名前</label><input type="text" id="n" size="60">'
	. '<label for="t">電話番号</label><input type="tel" id="t" size="60">'
	. '<label for="m">メールアドレス</label><input type="email" id="m" size="60">'
	. '<label for="b">ご相談の内容</label><textarea id="b" cols="70" rows="6"></textarea>'
	. '<br><button type="submit">送信する（デモ）</button></form><!-- /wp:html -->';

$ids = array();
foreach ( array( array( 'ホーム', 'home', $home, 0 ), array( '料金', 'price', $price, 1 ), array( 'お問い合わせ', 'contact', $form, 2 ) ) as $p ) {
	$ids[ $p[1] ] = wp_insert_post( array( 'post_type' => 'page', 'post_status' => 'publish', 'post_title' => $p[0],
		'post_name' => $p[1], 'post_content' => $p[2], 'menu_order' => $p[3] ) );
}
update_option( 'show_on_front', 'page' );
update_option( 'page_on_front', $ids['home'] );
wp_delete_post( 1, true );
wp_delete_post( (int) get_option( 'wp_page_for_privacy_policy' ), true ); // 下書きのプライバシーポリシーも消す
foreach ( get_posts( array( 'post_type' => 'page', 'name' => 'sample-page', 'numberposts' => 1 ) ) as $s ) {
	wp_delete_post( $s->ID, true );
}
flush_rewrite_rules();
update_option( 'soyokaze_seeded', 1 );
