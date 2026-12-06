"""移行後の確認表を作る。旧サイト（old-site/）と、動いている新サイトを見比べて、
  ページ・タイトル・meta description・画像・本文の抜け漏れと、301 リダイレクトを調べる。
出力: migration/checklist.csv と migration/checklist.md
使い方:  python tools/check_migration.py http://127.0.0.1:9400
         （引数は新サイトのトップの URL。Playground のローカル版でも、本番に近い環境でも同じ）
          requests と beautifulsoup4 が要る。
判定: OK = 一致、要対応 = 旧サイトの側に原因（元から無い・壊れている）、NG = 新サイトの抜け漏れ。"""
import csv, pathlib, re, sys
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
OLD = ROOT / "old-site"
base = sys.argv[1].rstrip("/") + "/"
sess = requests.Session()
sess.get(base, timeout=120)  # Playground が最初に cookie を出すことがあるので、先に1回開く


def norm(t):
    return re.sub(r"\s+", "", t)


def texts(soup):
    """本文の「文」を取り出す（段落・リスト・表のセル）"""
    out = []
    for el in soup.find_all(["p", "li", "td", "th", "dd", "dt", "h2", "h3"]):
        t = norm(el.get_text())
        if len(t) >= 6 and "デモ" not in t[:4]:
            out.append(t)
    return out


rows = []
with open(ROOT / "migration" / "url-map.csv", encoding="utf-8") as f:
    urlmap = list(csv.DictReader(f))
old_pages = {r["old_path"]: r for r in urlmap if r["old_path"].endswith(".html") and r["old_path"] != "/index.html"}
old_pages = {"/index.html": [r for r in urlmap if r["old_path"] == "/index.html"][0], **old_pages}

for old_path, r in old_pages.items():
    fn = old_path.lstrip("/")
    osoup = BeautifulSoup((OLD / fn).read_text(encoding="utf-8"), "html.parser")
    new_url = urljoin(base, r["new_path"].lstrip("/"))
    resp = sess.get(new_url, timeout=120)
    nsoup = BeautifulSoup(resp.text, "html.parser")
    # --- 表示される文章（旧サイトは #main の中だけ見る）
    omain = osoup.find(id="main")
    nmain = nsoup.find("main") or nsoup
    ntext = norm(nmain.get_text())
    o_sent = texts(omain)
    # 旧サイトの「お知らせ（最新）」など、投稿から自動で出す部分は、投稿の側で確かめる
    missing = [t for t in o_sent if t[:20] not in ntext and not t.startswith(("2026.", "→", "※"))]
    # --- タイトル
    otitle = osoup.title.get_text().strip().split(" | ")[0]
    ntitle = nsoup.title.get_text().strip().replace("\u2013", "-").split(" - ")[0].strip() if nsoup.title else ""
    h1 = nsoup.find("h1")
    title_ok = (h1 is not None and otitle in h1.get_text()) or otitle == ntitle or (old_path == "/index.html")
    # --- meta description
    om = osoup.find("meta", attrs={"name": "description"})
    nm = nsoup.find("meta", attrs={"name": "description"})
    odesc, ndesc = (om["content"] if om else ""), (nm["content"] if nm else "")
    if not ndesc:
        meta_state = "NG（新サイトに無い）"
    elif odesc and odesc == ndesc:
        meta_state = "OK（同じ）"
    elif not odesc:
        meta_state = "要確認（旧に無く、新規に作成）"
    else:
        meta_state = "NG（内容が違う）"
    # --- 画像
    o_imgs = [i for i in omain.find_all("img")]
    o_files = [pathlib.Path(i["src"]).name for i in o_imgs]
    o_broken = [fn_ for fn_ in o_files if not (OLD / "images" / fn_).exists()]
    o_ok = [x for x in o_files if x not in o_broken]
    n_imgs = [i for i in nmain.find_all("img") if "wp-content/uploads" in (i.get("src") or "")]
    n_names = [pathlib.Path(i["src"]).name for i in n_imgs]
    n_missing = [x for x in o_ok if not any(n.startswith(pathlib.Path(x).stem) for n in n_names)]
    n_dead = [i["src"] for i in n_imgs if sess.get(i["src"], timeout=120).status_code != 200]
    n_noalt = [i["src"] for i in n_imgs if not (i.get("alt") or "").strip()]
    img_state = "OK" if not (n_missing or n_dead or n_noalt) else "NG"
    if o_broken:
        img_state += f"（旧サイトで {', '.join(o_broken)} がリンク切れ → 要対応）" if img_state == "OK" else ""
    # --- リダイレクト
    rd = sess.get(urljoin(base, old_path.lstrip("/")), allow_redirects=False, timeout=120)
    loc = rd.headers.get("location", "")
    redir_ok = rd.status_code == 301 and loc.rstrip("/").endswith(r["new_path"].rstrip("/"))
    rows.append({
        "旧URL": old_path, "新URL": r["new_path"], "ページ": "OK" if resp.status_code == 200 else f"NG({resp.status_code})",
        "タイトル（旧）": otitle, "タイトル": "OK" if title_ok else f"NG（新: {ntitle}）",
        "meta description": meta_state,
        "画像（旧→新）": f"{len(o_ok)}→{len(n_imgs)} {img_state}",
        "本文の抜け": "なし" if not missing else f"{len(missing)}件: " + " / ".join(m[:15] for m in missing[:3]),
        "301": "OK" if redir_ok else f"NG({rd.status_code} {loc})",
    })

# --- お知らせ（投稿）
posts = BeautifulSoup(sess.get(urljoin(base, "news/"), timeout=120).text, "html.parser")
ptxt = norm(posts.get_text())
onews = BeautifulSoup((OLD / "news.html").read_text(encoding="utf-8"), "html.parser").find_all("dd")
missing_news = [d.get_text()[:15] for d in onews if norm(d.get_text())[:12] not in ptxt]
news_line = f"お知らせ {len(onews)} 件 → 新サイトの一覧に {len(onews) - len(missing_news)} 件" + ("" if not missing_news else "（抜け: " + ", ".join(missing_news) + "）")

fields = list(rows[0].keys())
with open(ROOT / "migration" / "checklist.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(rows)
md = ["# 移行の確認表（tools/check_migration.py が自動で作る）", "",
      f"確かめた新サイト: `{base}`（実行時のもの。デモは Playground のローカル版）", "",
      "| " + " | ".join(fields) + " |", "|" + "---|" * len(fields)]
for r in rows:
    md.append("| " + " | ".join(str(r[k]).replace("|", "/") for k in fields) + " |")
md += ["", news_line, "",
       "- 判定の見かた: OK = 一致。要確認/要対応 = 旧サイトの側に原因がある（元から無い・壊れている）。NG = 新サイトの抜け漏れ。",
       "- 本文の確認は「旧サイトの文の先頭20文字が、新サイトの本文に含まれるか」。言い換え・レイアウトの違いは見つけられないので、最後は目で見る（docs/ の画面写真）。"]
(ROOT / "migration" / "checklist.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
