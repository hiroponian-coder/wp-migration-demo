# 移行の確認表（tools/check_migration.py が自動で作る）

確かめた新サイト: `http://127.0.0.1:9411/`（実行時のもの。デモは Playground のローカル版）

| 旧URL | 新URL | ページ | タイトル（旧） | タイトル | meta description | 画像（旧→新） | 本文の抜け | 301 |
|---|---|---|---|---|---|---|---|---|
| /index.html | / | OK | ほしの木学習塾 - 地域の小・中学生のための学習塾 | OK | OK（同じ） | 1→1 OK | なし | OK |
| /about.html | /about/ | OK | 塾について | OK | 要確認（旧に無く、新規に作成） | 0→0 OK | なし | OK |
| /course.html | /courses/ | OK | コース案内 | OK | OK（同じ） | 0→0 OK | なし | OK |
| /price.html | /fees/ | OK | 授業料のご案内 | OK | 要確認（旧に無く、新規に作成） | 0→0 OK | なし | OK |
| /teacher.html | /teachers/ | OK | 講師紹介 | OK | OK（同じ） | 2→2 OK | なし | OK |
| /news.html | /news/ | OK | お知らせ | OK | OK（同じ） | 0→0 OK（旧サイトで campaign_summer.jpg がリンク切れ → 要対応） | なし | OK |
| /access.html | /access/ | OK | アクセス | OK | 要確認（旧に無く、新規に作成） | 1→1 OK | なし | OK |
| /contact.html | /contact/ | OK | お問い合わせ | OK | OK（同じ） | 0→0 OK | なし | OK |

お知らせ 5 件 → 新サイトの一覧に 5 件

- 判定の見かた: OK = 一致。要確認/要対応 = 旧サイトの側に原因がある（元から無い・壊れている）。NG = 新サイトの抜け漏れ。
- 本文の確認は「旧サイトの文の先頭20文字が、新サイトの本文に含まれるか」。言い換え・レイアウトの違いは見つけられないので、最後は目で見る（docs/ の画面写真）。
