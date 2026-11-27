"""八上第 5 章 統計資料處理：從學用版課本 PDF 截圖（只截題目框與題目附圖，不截解答）。

用法（任何目錄皆可）：
  python -I scripts/textbook-crops/crop_g8_5.py <2026數學課根目錄>
boxes：同資料夾的 g8-5-boxes.json，{檔名: [PDF 頁, x0, y0, x1, y1]}，座標是 PDF 的 pt（頁面 606.6×756.8；
以 72 dpi 渲染時 1 像素＝1 pt）；輸出 2.5 倍 PNG 到本專案的 public/lesson-assets/g8-5/（著作權，不進 git）。
PDF 第 n 頁＝課本 p.(n＋191)。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3])
PDF = ROOT + '/八年級/115上_國中_數學_教材資源_課本_學用PDF_二年級/12-115國中數學2上-課本-第5章-學用(115f231568).pdf'
OUT = HERE.parents[1] / 'public/lesson-assets/g8-5'
os.makedirs(OUT, exist_ok=True)
crops = json.loads((HERE / 'g8-5-boxes.json').read_text(encoding='utf-8'))
doc = pymupdf.open(PDF)
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=pymupdf.Rect(x0, y0, x1, y1))
    pix.save(str(OUT / f'{name}.png'))
    print(name, pix.width, pix.height)
