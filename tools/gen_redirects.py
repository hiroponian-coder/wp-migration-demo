"""migration/url-map.csv から、.htaccess の 301 の設定（Apache）と URL 対応表（Markdown）を作る。
出力: migration/redirects.htaccess, migration/url-map.md
使い方:  python tools/gen_redirects.py"""
import csv, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / "migration"
rows = [r for r in csv.DictReader(open(root / "url-map.csv", encoding="utf-8")) if r["old_path"] != "/"]
ht = ["# 旧サイト → WordPress の 301 リダイレクト（url-map.csv から自動で作成）",
      "# 使い方: WordPress の .htaccess の「# BEGIN WordPress」より【前】に貼る。",
      "# ※ Apache（mod_alias）用。Nginx のときは server の設定に書く（下に例）。",
      "<IfModule mod_alias.c>"]
for r in rows:
    ht.append(f"Redirect 301 {r['old_path']} {r['new_path']}")
ht.append("</IfModule>")
ht += ["", "# --- Nginx の場合の例（server { } の中）---"]
for r in rows:
    ht.append(f"# rewrite ^{r['old_path'].replace('.', chr(92) + '.')}$ {r['new_path']} permanent;")
(root / "redirects.htaccess").write_text("\n".join(ht) + "\n", encoding="utf-8")
md = ["# URL 対応表（旧 URL → 新 URL）", "", "| 旧 URL | 新 URL | 種類 | メモ |", "|---|---|---|---|"]
for r in csv.DictReader(open(root / "url-map.csv", encoding="utf-8")):
    kind = "変更なし" if r["old_path"] == "/" else "301（恒久）"
    md.append(f"| `{r['old_path']}` | `{r['new_path']}` | {kind} | {r['note']} |")
(root / "url-map.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("ok")
