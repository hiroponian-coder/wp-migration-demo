# wp-migration-demo

**WordPress の仕事の見本（2つ）です。登場する塾・整体院は、どちらも架空です。** 実在の団体・人物・電話番号とは関係ありません。画面の下には、いつも「デモサイト（架空）」と出ます。

制作：ミハトWEB制作 ／ English summary is below.

**この見本で分かること：** 古い HTML サイトを、**旧 URL を失わずに** WordPress へ移して引き渡す流れ（対応表・301・抜け漏れの確認表・担当者向けマニュアル）と、既存テーマを**親を触らず子テーマだけ**で直す流れ（スマホの崩れ・ボタン・一覧・フォーム）を、実際に動くサイトと Before/After の画面写真で見られます。

| | 見本 | 解決すること |
|---|---|---|
| 1 | **古い静的 HTML サイトを WordPress に移す** | 旧サイトの URL を引き継ぐ（301）、抜け漏れを確認表で確かめる、担当者が自分で更新できるようにする |
| 2 | **既存テーマ（Twenty Twenty-Four）を子テーマで直す** | スマホの表示崩れ、ヘッダーの電話・予約ボタン、お知らせ一覧の見た目、フォームの見た目 |

## 開き方（インストール不要・無料）

リンクを開くと、ブラウザの中で WordPress が立ち上がります（WordPress Playground）。**初回は1〜2分かかります。** 管理者としてログイン済みで開きます。直した内容は、そのブラウザの中にだけ残ります（他の人には見えません）。

- **見本1：移行したサイト** — [開く](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-migration.json)
- **見本2：直す前（Before）** — [開く](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-themefix-before.json)
- **見本2：直した後（After）** — [開く](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-themefix-after.json)

画面の幅を狭めると、スマホの表示になります。

---

## 見本1：古いサイトを WordPress に移す

架空の学習塾「ほしの木学習塾」の、2000年代風の静的 HTML サイト（[`old-site/`](old-site/)、8ページ）を WordPress に移した結果です。

| 旧サイト（Before） | 移行後（After） |
|---|---|
| ![旧サイトのトップ](docs/old-index.png) | ![移行後のトップ](docs/new-top.png) |

### 成果物

| 何 | どこ |
|---|---|
| URL の対応表（旧 → 新） | [`migration/url-map.csv`](migration/url-map.csv) ／ 表：[`migration/url-map.md`](migration/url-map.md) |
| 301 リダイレクト（Apache の `.htaccess` の例、Nginx の例つき） | [`migration/redirects.htaccess`](migration/redirects.htaccess) |
| 301 リダイレクト（**プラグインなし**、テーマの PHP） | [`theme/hoshinoki-wp/inc/redirects.php`](theme/hoshinoki-wp/inc/redirects.php)（Playground で動作を確認） |
| 移した内容の確認表（ページ・画像・タイトル・meta description・本文・301） | [`migration/checklist.md`](migration/checklist.md) ／ [`checklist.csv`](migration/checklist.csv)（Excel で開ける） |
| 旧 HTML → ブロックへの変換スクリプトと、その記録 | [`tools/convert_to_blocks.py`](tools/convert_to_blocks.py) ／ [`migration/conversion-log.md`](migration/conversion-log.md) |
| 担当者向けの更新マニュアル（画面写真つき） | [`docs/manual.pdf`](docs/manual.pdf) ／ [`docs/manual.md`](docs/manual.md) |

### 確認表で見つかった「旧サイトの側の問題」（実際の移行でよくあること）

- 3ページに meta description が無かった → 新規に作成（要確認と明記）
- 1つの画像（`campaign_summer.jpg`）が、旧サイトでもリンク切れ → 移さず、差し替え待ちとして記録
- 2つの画像の alt（代替テキスト）が空 → 補った
- 旧メールフォーム（`mail.cgi`）は動かなくなっている → 案内ページへ 301、フォームは移していない

### 確かめたこと

WordPress Playground のローカル版（`@wp-playground/cli`、WordPress 最新・PHP 8.3）で、サイトを立ち上げ、次を確かめました。

- 8ページすべてが開く。旧 URL 8本（と旧フォームの URL）が、新しい URL に **301** で飛ぶ（大文字小文字の違いも）。`tools/check_migration.py` で自動で確認し、結果が [`migration/checklist.md`](migration/checklist.md)。
- 旧サイトの文章が新サイトに含まれる（本文の先頭20文字で照合）。お知らせ5件が投稿になっている。
- Playwright（Edge）で、画面写真を撮影。管理画面（更新マニュアルの写真）も同じ環境。

### 限界（正直に）

- **`.htaccess` の例は、実際の Apache では試していません。** 書き方は標準の `Redirect 301` です。Playground は Apache ではないため、確かめたのは PHP 版のリダイレクトだけです。
- Playground のローカル版では、**存在しない URL がトップに 301 で飛ぶ**ことを確認しました。原因（WordPress の標準か、Playground の仕様か）は切り分けていません。本番では「見つかりません（404）」を返すのが望ましいので、実案件では確かめます。
- 画像（`/images/…`）やページ内の `#` リンク（アンカー）の旧 URL は、対応表に入れていません。
- meta description の入力欄は、プラグインなしの最小の作り（カスタムフィールド）です。実案件では SEO プラグインを使う想定です。
- 公開の Playground（playground.wordpress.net）で、このリポジトリの Blueprint を開く確認は、**GitHub に公開してから**行います。
- お問い合わせフォーム、多言語、検索順位の維持の保証は、この見本の範囲外です。

---

## 見本2：既存テーマを子テーマで直す

架空の整体院「凪ノ木整体院」を、Twenty Twenty-Four の**子テーマ**で直しました。**親テーマのファイルは一切直していません。**（理由は [`docs/changes.md`](docs/changes.md)）

| | Before（直す前） | After（直した後） |
|---|---|---|
| スマホ：ホーム（固定幅の画像がはみ出す） | ![](docs/themefix/home-sp-before.png) | ![](docs/themefix/home-sp-after.png) |
| スマホ：料金（表がはみ出す） | ![](docs/themefix/price-sp-before.png) | ![](docs/themefix/price-sp-after.png) |
| スマホ：お問い合わせ（フォームがはみ出す） | ![](docs/themefix/contact-sp-before.png) | ![](docs/themefix/contact-sp-after.png) |
| PC：ホーム（ヘッダーのボタン、お知らせの一覧） | ![](docs/themefix/home-pc-before.png) | ![](docs/themefix/home-pc-after.png) |

どのファイルの何を直したかは、**[`docs/changes.md`](docs/changes.md)**（変更点の表）。直した所は、すべて [`theme/naginoki-child/`](theme/naginoki-child/) の中です。

### 限界（正直に）

- 原因は、よくある4つ（固定幅・初期のクエリループ・素のフォーム・ボタンが無い）を取り出したもの。本物の案件では、プラグインの CSS・古い PHP の警告などが混ざります。
- スマホの確認は、Edge の画面幅を 390px にした表示のみ。実機では見ていません。
- 予約ボタンはお問い合わせページへのリンク、フォームは見た目だけ（送信されません）。

---

## フォルダの中身

```
blueprint-migration.json            見本1を Playground で開く設定
blueprint-themefix-before.json      見本2（直す前）
blueprint-themefix-after.json       見本2（直した後）
hoshinoki-wp.zip / naginoki-child.zip   テーマ（blueprint が読み込む。build_zip.py で作る）
old-site/                           見本1：旧サイト（架空の静的 HTML）
migration/                          対応表・リダイレクト・確認表・変換の記録
theme/hoshinoki-wp/                 見本1のテーマ（子テーマ。リダイレクトを含む）
theme/naginoki-child/               見本2の子テーマ
docs/                               マニュアル・画面写真・変更点
tools/                              変換・確認・リダイレクト生成のスクリプト
build_zip.py / build_manual.py      zip とマニュアル PDF を作り直す
```

### 手元で作り直す

```
pip install beautifulsoup4 requests markdown
python build_zip.py                         # 旧サイト → ブロック変換、zip 作成
python tools/gen_redirects.py               # .htaccess と対応表
npx @wp-playground/cli server --blueprint=blueprint-migration.json   # ローカルで確認（GitHub 上の zip を読む）
python tools/check_migration.py http://127.0.0.1:9400                # 確認表を作る
```

---

## ライセンス

テーマ・コードは GPL v2 以降（親の Twenty Twenty-Four の派生のため）。画像・画面写真・マニュアルは、このデモのために作った架空のものです。詳しくは [`LICENSE`](LICENSE)。

---

## English summary

Open in your browser (WordPress Playground, no install; first load takes 1–2 minutes):
[Migration demo](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-migration.json) · [Theme fix: Before](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-themefix-before.json) · [Theme fix: After](https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/hiroponian-coder/wp-migration-demo/main/blueprint-themefix-after.json)

Two WordPress sample projects for a **fictional** cram school and a **fictional** clinic (no real companies, people or contacts; a "demo" bar is always shown). Both open in your browser via WordPress Playground (links above, ~1–2 min on first load, no install).

1. **Static HTML → WordPress migration.** An old 8-page HTML site ([`old-site/`](old-site/)) moved to WordPress: old-to-new URL map (CSV + table), 301 redirects (Apache `.htaccess` example, plus a plugin-free PHP implementation verified in Playground), a migration checklist (pages, images, titles, meta descriptions, body text, redirects) generated by a script, and an editor manual (PDF, Japanese, with screenshots). The check found real-world issues in the old site: missing meta descriptions, a broken image, empty alt text, a dead mail form.
2. **Fixing an existing theme with a child theme** (Twenty Twenty-Four, parent untouched): mobile overflow from fixed-width images/tables/forms, a phone + booking button in the header, a news-list restyle. Before/After screenshots and a per-file change list are in [`docs/changes.md`](docs/changes.md) (Japanese).

Verified with `@wp-playground/cli` (WordPress latest, PHP 8.3) and Playwright (Edge, 390px viewport). **Not verified:** the `.htaccess` rules on a real Apache server, real phones, and opening the blueprints through the public Playground URL (done after publishing the repo). The documentation is in Japanese; the code comments are Japanese as well.
