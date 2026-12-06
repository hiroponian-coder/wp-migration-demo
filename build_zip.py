"""theme/hoshinoki-wp を hoshinoki-wp.zip にまとめる。blueprint-*.json はこの zip を読み込む。
その前に、移行デモの元データから seed と redirect-map.csv を作り直す:
  1. tools/convert_to_blocks.py（old-site → seed/pages.json・posts.json）
  2. old-site/images を seed/images にコピー、migration/url-map.csv と meta-additions.csv をテーマの中にコピー
使い方:  python build_zip.py"""
import pathlib, shutil, subprocess, sys, zipfile
root = pathlib.Path(__file__).parent
theme = root / "theme" / "hoshinoki-wp"
subprocess.run([sys.executable, str(root / "tools" / "convert_to_blocks.py")], check=True)
shutil.rmtree(theme / "seed" / "images", ignore_errors=True)
shutil.copytree(root / "old-site" / "images", theme / "seed" / "images")
shutil.copy(root / "migration" / "url-map.csv", theme / "inc" / "redirect-map.csv")
shutil.copy(root / "migration" / "meta-additions.csv", theme / "seed" / "meta-additions.csv")
for name in ("hoshinoki-wp", "naginoki-child"):   # 移行デモのテーマ / 改修デモの子テーマ
    src = root / "theme" / name
    out = root / f"{name}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, (pathlib.Path(name) / p.relative_to(src)).as_posix())
    print("wrote", out, out.stat().st_size, "bytes")
