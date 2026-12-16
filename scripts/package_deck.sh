#!/bin/zsh
# package_deck.sh — 交付打包：工作目录里的 deck → 交付目录（剔除 QA 产物、备份和未引用的下划线工作文件），注入审阅批注层与提词编辑层，可选导 PDF。
# 用法：scripts/package_deck.sh <工作 deck 目录> <交付目录> [--pdf <输出.pdf> --playwright <root>]
# 为什么单独成脚本：把 _qa_* 截图、*.before-* 备份、_sync_test.html 一起交出去是通病；两层 overlay 的 <script> 顺序也常被漏。
# 交付后别忘了：① 上一版挪进归档目录；② 同一路径重打包后，浏览器里已开的旧标签页不会自动重载——先刷新再判「改了没生效」（案例 C 查过一轮「左箭头不隐藏」，根因就是旧标签页）。
set -e
SRC="$1"; DST="$2"; shift 2 || { echo "usage: package_deck.sh <src> <dst> [--pdf out.pdf --playwright root]"; exit 2; }
PDF=""; PW=""
while [ $# -gt 0 ]; do case "$1" in --pdf) PDF="$2"; shift 2;; --playwright) PW="$2"; shift 2;; *) shift;; esac; done
HERE="$(cd "$(dirname "$0")/.." && pwd)"          # skill 根
# Resolve both paths before clearing an existing delivery directory.
python3 - "$SRC" "$DST" <<'PYTHON'
from pathlib import Path
import sys

src, dst = (Path(value).resolve() for value in sys.argv[1:])
if not (src / 'index.html').is_file():
    sys.exit(f'源目录缺少 index.html：{src}')
if src.is_relative_to(dst) or dst.is_relative_to(src):
    sys.exit(f'源目录与交付目录不能重叠：{src} / {dst}')
PYTHON
EXCLUDES="$(mktemp)"
trap 'rm -f "$EXCLUDES"' EXIT
python3 "$HERE/scripts/package_excludes.py" "$SRC" > "$EXCLUDES"
rm -rf "$DST"; mkdir -p "$DST"
rsync -a --from0 --exclude-from="$EXCLUDES" --exclude '_qa_*' --exclude '_render_qa*' --exclude '*.before-*' --exclude 'index.before-*.html' --exclude '_sync_test.html' --exclude '*.probe-*' --exclude '*.bak' --exclude '*.bak.*' --exclude '.DS_Store' "$SRC/" "$DST/"
python3 "$HERE/scripts/inject_edit_ids.py" "$DST/index.html"
mkdir -p "$DST/assets"
cp "$HERE/assets/deck_edit_overlay.js" "$DST/assets/deck_edit_overlay.js"
grep -q 'deck_edit_overlay.js' "$DST/index.html" || sed -i '' 's|  <script src="assets/reveal_focus_patch.js"></script>|  <script src="assets/reveal_focus_patch.js"></script>\n  <script src="assets/deck_edit_overlay.js"></script>|' "$DST/index.html"
cp "$HERE/assets/deck_notes_editor.js" "$DST/assets/deck_notes_editor.js"
grep -q 'deck_notes_editor.js' "$DST/index.html" || sed -i '' 's|  <script src="assets/deck_edit_overlay.js"></script>|  <script src="assets/deck_edit_overlay.js"></script>\n  <script src="assets/deck_notes_editor.js"></script>|' "$DST/index.html"
echo "packaged → $DST"
if [ -n "$PDF" ]; then
  if [ -n "$PW" ]; then node "$HERE/scripts/export_pdf.mjs" --deck "$DST" --out "$PDF" --playwright "$PW"; else node "$HERE/scripts/export_pdf.mjs" --deck "$DST" --out "$PDF"; fi
fi
