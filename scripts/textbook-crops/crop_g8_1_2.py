"""八上 1-2 多項式的加減：從學用版課本 PDF 截圖（只截題目框、定義框與附圖，不截解答）。

用法（任何目錄皆可）：python -I scripts/textbook-crops/crop_g8_1_2.py
boxes：scripts/textbook-crops/g8-1-2-boxes.json，{檔名: [PDF 頁（1 起算）, x0, y0, x1, y1]}，
座標以 100 dpi 的頁面預覽圖（842×1051）為準；PDF 第 1 頁＝課本 p.22（印刷頁碼＝PDF 頁＋21）。
輸出 2.5 倍 PNG 到 public/lesson-assets/g8-1-2/（著作權，不進 git）。
"""
import json
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
# 往上找「八年級」資料夾（主目錄 math-classroom-kit 與工作樹 _wt/mck-semester 都適用）
BASE = next(p for p in KIT.parents if (p / '八年級').is_dir())
PDF = BASE / '八年級/115上_國中_數學_教材資源_課本_學用PDF_二年級/02-115國中數學2上-課本-1-2-學用.pdf(115f231557).pdf'
OUT = KIT / 'public/lesson-assets/g8-1-2'
W, H = 842.0, 1051.0
OUT.mkdir(parents=True, exist_ok=True)
crops = json.loads((HERE / 'g8-1-2-boxes.json').read_text(encoding='utf-8'))
doc = pymupdf.open(PDF)
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    r = page.rect
    clip = pymupdf.Rect(r.x0 + x0 / W * r.width, r.y0 + y0 / H * r.height, r.x0 + x1 / W * r.width, r.y0 + y1 / H * r.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=clip)
    pix.save(str(OUT / f'{name}.png'))
    print(name, pix.width, pix.height)
sys.exit(0)
