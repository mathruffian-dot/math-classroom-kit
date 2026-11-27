"""八上 2-1 平方根的意義：從學用版課本 PDF 截圖（只截題目框、重點框與附圖，不截解答）。

用法（任何目錄皆可）：
  python -I scripts/textbook-crops/crop_g8_2_1.py <2026數學課根目錄>
boxes：同資料夾的 g8-2-1-boxes.json，{檔名: [PDF 頁, x0, y0, x1, y1]}，座標以 927×1157 的頁面預覽圖
（八年級/115上_視覺化互動教學/textbook-pages/2-1/page-NN.png，NN＝PDF 頁）為準；
輸出 2.5 倍 PNG 到本專案的 public/lesson-assets/g8-2-1/（著作權，不進 git）。
PDF 第 n 頁＝課本 p.(n＋53)。
例外：def、def-box、sq-value、neg-box、perfect-def、sqroot-def、sqroot-box、summary 是課本的講解框（內文本來就寫出算式），
放在講解頁當圖式連結用。例題框只截題目，不截「解」；p.62 完全平方數表、p.65 整理框、p.66 計算機框（印著 √3 的近似值）不截。
explore10 只截 p.64 探索活動左半（放大鏡圖上標著 1.7、1.8，會給出隨堂的答案）。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3])
PDF = ROOT + '/八年級/115上_國中_數學_教材資源_課本_學用PDF_二年級/04-115國中數學2上-課本-2-1-學用(115f231559).pdf'
OUT = HERE.parents[1] / 'public/lesson-assets/g8-2-1'
W, H = 927.0, 1157.0
os.makedirs(OUT, exist_ok=True)
crops = json.loads((HERE / 'g8-2-1-boxes.json').read_text(encoding='utf-8'))
doc = pymupdf.open(PDF)
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    r = page.rect
    clip = pymupdf.Rect(r.x0 + x0 / W * r.width, r.y0 + y0 / H * r.height, r.x0 + x1 / W * r.width, r.y0 + y1 / H * r.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=clip)
    pix.save(str(OUT / f'{name}.png'))
    print(name, pix.width, pix.height)
