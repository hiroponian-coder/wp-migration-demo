"""古い静的 HTML（old-site/）の本文を、WordPress のブロックの HTML に機械的に変換する。
出力: theme/hoshinoki-wp/seed/pages.json, posts.json と migration/conversion-log.md
変換の考え方:
  - 見出し・段落・リスト・表・画像を、対応するブロックにする
  - <font> や border 属性などの古い飾りは捨てる（見た目はテーマ側で統一する）
  - 内部リンク（xxx.html）は、url-map.csv で新しい URL に書き換える
  - 画像の alt が空のものは ALT_FIXES で補う。ファイルが無い画像は載せず、ログに残す
使い方:  python tools/convert_to_blocks.py     （beautifulsoup4 が要る）"""
import csv, json, pathlib, re
from bs4 import BeautifulSoup, NavigableString

ROOT = pathlib.Path(__file__).resolve().parent.parent
OLD = ROOT / "old-site"
SEED = ROOT / "theme" / "hoshinoki-wp" / "seed"
SITE_SUFFIX = " | ほしの木学習塾"

# 旧ファイル → (新しいスラッグ, 順番)。url-map.csv と同じ内容
PAGES = [("index.html", "home", 0), ("about.html", "about", 1), ("course.html", "courses", 2),
         ("price.html", "fees", 3), ("teacher.html", "teachers", 4), ("news.html", "news", 5),
         ("access.html", "access", 6), ("contact.html", "contact", 7)]
ALT_FIXES = {"teacher_a.jpg": "A先生の似顔絵（イラスト）", "teacher_b.jpg": "B先生の似顔絵（イラスト）"}

log = []
link_map = {}
with open(ROOT / "migration" / "url-map.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        link_map[r["old_path"].lstrip("/")] = r["new_path"]


def inline(node):
    """段落などの中身を、飾りを捨てた HTML にする"""
    out = ""
    for c in node.children:
        if isinstance(c, NavigableString):
            out += str(c).replace("&", "&amp;").replace("<", "&lt;")
        elif c.name == "br":
            out += "<br>"
        elif c.name in ("b", "strong"):
            out += "<strong>" + inline(c) + "</strong>"
        elif c.name == "a":
            href = c.get("href", "")
            new = link_map.get(href, href)
            if href.endswith(".html") and href not in link_map:
                log.append(f"- リンク先が url-map.csv に無い: {href}")
            out += f'<a href="{new}">' + inline(c) + "</a>"
        elif c.name == "img":
            pass  # 画像は別ブロックで扱う
        else:  # font など
            out += inline(c)
    return out


def image_block(img, page):
    fn = pathlib.Path(img["src"]).name
    if not (OLD / "images" / fn).exists():
        log.append(f"- {page}: 画像 {fn} は旧サイトにもファイルが無い（リンク切れ）。新サイトには載せず、差し替え待ち")
        return ""
    alt = img.get("alt", "").strip()
    if not alt:
        alt = ALT_FIXES.get(fn, "")
        log.append(f"- {page}: 画像 {fn} の alt が空 → 「{alt}」を補った")
    return (f'<!-- wp:image {{"sizeSlug":"large","linkDestination":"none"}} -->'
            f'<figure class="wp-block-image size-large"><img src="{{{{img:{fn}}}}}" alt="{alt}"/></figure><!-- /wp:image -->'), fn


def table_block(t, page):
    rows = []
    for tr in t.find_all("tr"):
        cells = []
        for td in tr.find_all(["td", "th"], recursive=False):
            tag = "th" if td.name == "th" else "td"
            cells.append(f"<{tag}>{inline(td)}</{tag}>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    head = ""
    if t.find("th"):
        head = "<thead>" + rows[0] + "</thead>"
        rows = rows[1:]
    return ('<!-- wp:table --><figure class="wp-block-table"><table>' + head + "<tbody>" + "".join(rows)
            + "</tbody></table></figure><!-- /wp:table -->")


def convert_main(main, page, page_title=""):
    blocks, images = [], []
    for el in main.children:
        if isinstance(el, NavigableString):
            continue
        n = el.name
        if n in ("h2", "h3"):
            txt = inline(el)
            if "お知らせ（最新）" in txt:
                blocks.append("<!--NEWS_LATEST-->")
                break  # この下は、投稿から自動で出すので変換しない
            lv = int(n[1])
            if lv == 2 and txt == page_title:
                continue  # ページの題名と同じ見出しは、WordPress がページタイトルとして出すので省く
            attr = "" if lv == 2 else f' {{"level":{lv}}}'
            blocks.append(f'<!-- wp:heading{attr} --><h{lv} class="wp-block-heading">{txt}</h{lv}><!-- /wp:heading -->')
        elif n == "p":
            imgs = el.find_all("img")
            for im in imgs:
                r = image_block(im, page)
                if r:
                    blocks.append(r[0]); images.append(r[1])
            text = inline(el).strip()
            if "mail.cgi" in text:
                log.append(f"- {page}: 旧メールフォームの案内の段落は、新サイトでは不要なので載せなかった")
                continue
            if text and not (imgs and not text):
                blocks.append(f"<!-- wp:paragraph --><p>{text}</p><!-- /wp:paragraph -->")
        elif n == "ul":
            items = "".join(f"<!-- wp:list-item --><li>{inline(li)}</li><!-- /wp:list-item -->" for li in el.find_all("li"))
            blocks.append(f"<!-- wp:list --><ul class=\"wp-block-list\">{items}</ul><!-- /wp:list -->")
        elif n == "table":
            if el.find("img"):  # 画像つきの配置用の表 → 「メディアと文章」ブロック
                for tr in el.find_all("tr"):
                    im = tr.find("img"); txt_td = tr.find_all("td")[-1]
                    r = image_block(im, page)
                    if not r:
                        continue
                    images.append(r[1])
                    alt = re.search(r'alt="([^"]*)"', r[0]).group(1)
                    paras = inline(txt_td).split("<br>")
                    inner = "".join(f"<!-- wp:paragraph --><p>{p.strip()}</p><!-- /wp:paragraph -->" for p in paras if p.strip())
                    blocks.append('<!-- wp:media-text {"mediaType":"image","mediaWidth":25,"isStackedOnMobile":true} -->'
                                  '<div class="wp-block-media-text is-stacked-on-mobile" style="grid-template-columns:25% auto">'
                                  f'<figure class="wp-block-media-text__media"><img src="{{{{img:{pathlib.Path(im["src"]).name}}}}}" alt="{alt}"/></figure>'
                                  f'<div class="wp-block-media-text__content">{inner}</div></div><!-- /wp:media-text -->')
            else:
                blocks.append(table_block(el, page))
        elif n == "dl":
            blocks.append("<!--NEWS_LIST-->")
        else:
            log.append(f"- {page}: 変換できなかった要素 <{n}>")
    return "\n".join(blocks), images


pages, posts = [], []
for fn, slug, order in PAGES:
    soup = BeautifulSoup((OLD / fn).read_text(encoding="utf-8"), "html.parser")
    title_full = soup.title.get_text().strip()
    title = title_full.split(" | ")[0] if " | " in title_full else title_full.split(" - ")[0]
    md = soup.find("meta", attrs={"name": "description"})
    main = soup.find(id="main")
    if fn == "index.html":
        title = "ホーム"
    content, images = convert_main(main, fn, title)
    if fn == "news.html":
        for dt in main.find_all("dt"):
            d = dt.get_text().strip().replace(".", "-")
            body = dt.find_next_sibling("dd").get_text().strip()
            posts.append({"date": d + " 10:00:00", "title": body.split("。")[0].rstrip("。"), "content": f"<!-- wp:paragraph --><p>{body}</p><!-- /wp:paragraph -->"})
    pages.append({"old": fn, "slug": slug, "order": order, "title": title, "old_title": title_full,
                  "meta_description": md["content"] if md else "", "content": content, "images": images})

SEED.mkdir(parents=True, exist_ok=True)
(SEED / "pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding="utf-8")
(SEED / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "migration" / "conversion-log.md").write_text(
    "# 変換スクリプトのログ（tools/convert_to_blocks.py が自動で作る）\n\n" + ("\n".join(dict.fromkeys(log)) or "（記録なし）") + "\n", encoding="utf-8")
print(len(pages), "pages,", len(posts), "posts")
print("\n".join(dict.fromkeys(log)))
