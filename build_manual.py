"""docs/manual.md から docs/manual.pdf を作る。
Markdown を HTML にして、Edge の印刷機能（headless）で A4 の PDF にする。
使い方: python build_manual.py   （python-markdown と Edge が要る）"""
import markdown, pathlib, subprocess, sys, tempfile, shutil
root = pathlib.Path(__file__).parent
md = (root / "docs" / "manual.md").read_text(encoding="utf-8")
body = markdown.markdown(md, extensions=["tables"])
css = """
@page { size: A4; margin: 16mm 15mm; }
body { font-family: 'Yu Gothic','Meiryo',sans-serif; font-size: 11pt; line-height: 1.75; color: #222; }
h1 { font-size: 20pt; border-bottom: 3px solid #3a5fa8; padding-bottom: 6px; }
h2 { font-size: 15pt; background: #e9eef8; padding: 5px 10px; border-left: 6px solid #3a5fa8; margin-top: 22px; page-break-after: avoid; page-break-inside: avoid; }
img { max-width: 100%; border: 1px solid #ccc; margin: 8px 0; max-height: 62mm; page-break-inside: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 10.5pt; }
th, td { border: 1px solid #bbb; padding: 4px 8px; text-align: left; }
th { background: #e9eef8; }
hr { border: 0; border-top: 1px dashed #bbb; margin: 14px 0; }
code { background: #f3f3f3; padding: 1px 4px; }
h2, p, ol, ul { orphans: 3; widows: 3; }
p > strong:only-child { page-break-after: avoid; }
tr { page-break-inside: avoid; }
"""
html = f"<!doctype html><html lang='ja'><meta charset='utf-8'><title>更新マニュアル（デモ）</title><style>{css}</style><body>{body}</body></html>"
tmp = root / "docs" / "_manual.html"        # 画像の相対パスのため docs の中に一時ファイルを作る
tmp.write_text(html, encoding="utf-8")
edge = shutil.which("msedge") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
out = root / "docs" / "manual.pdf"
prof = tempfile.mkdtemp()
subprocess.run([edge, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-pdf-header-footer",
                f"--print-to-pdf={out}", tmp.as_uri()], check=True, timeout=120)
tmp.unlink()
print("wrote", out)
