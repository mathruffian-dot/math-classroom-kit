"""八上 1-1 乘法公式：從學用版課本 PDF 截圖（只截題目框、重點框與附圖，不截解答）。

用法（任何目錄皆可）：
  python -I scripts/textbook-crops/crop_g8_1_1.py <2026數學課根目錄>
boxes：同資料夾的 g8-1-1-boxes.json，{檔名: [PDF 頁, x0, y0, x1, y1]}，座標是 PDF 的點（pt，頁面 606.6×756.9）。
輸出 2.5 倍 PNG 到本專案的 public/lesson-assets/g8-1-1/（著作權，不進 git）。
PDF 第 n 頁＝課本 p.n（學用版 1-1 的 PDF 從封面目次算起，第 8 頁就是課本 p.8）。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3])
PDF = ROOT + '/八年級/115上_國中_數學_教材資源_課本_學用PDF_二年級/01-115國中數學2上-課本-1-1-學用.pdf(115f231556).pdf'
OUT = HERE.parents[1] / 'public/lesson-assets/g8-1-1'
os.makedirs(OUT, exist_ok=True)
crops = json.loads((HERE / 'g8-1-1-boxes.json').read_text(encoding='utf-8'))
doc = pymupdf.open(PDF)
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=pymupdf.Rect(x0, y0, x1, y1))
    pix.save(str(OUT / f'{name}.png'))
    print(name, pix.width, pix.height)
