"""九上 3-2 三角形的外心、內心與重心：從學用版課本 PDF 截圖（學用版沒有紅字解答）。

在工作樹（math-classroom-kit）根目錄執行：
  python scripts/textbook-crops/crop_g9_3_2.py
可加參數：<2026數學課 根目錄> <boxes.json> <輸出的相對座標 json>（預設：工作樹上兩層、同資料夾的 g9-3-2-boxes.json、不輸出）。
boxes：{檔名: [PDF 頁, x0, y0, x1, y1]}，座標以 953×1180 的頁面預覽圖（1.6 倍）為準；輸出 2.5 倍 PNG 到 public/lesson-assets/g9-3-2/。
PDF 第 n 頁＝課本 p.(n + 147)。課本截圖有著作權，public/lesson-assets/ 不進 git。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT.parents[1]
BOXES = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'g9-3-2-boxes.json'
PDF = ROOT / '九年級/01_115國中數學3上課本PDF/02_115國中數學3上課本PDF(學)/10_115國中數學3上課本_3-2 三角形的外心、內心與重心(學).pdf'
OUT = KIT / 'public/lesson-assets/g9-3-2'
W, H = 953.0, 1180.0
os.makedirs(OUT, exist_ok=True)
crops = json.loads(BOXES.read_text(encoding='utf-8'))
doc = pymupdf.open(str(PDF))
rel = {}
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    r = page.rect
    box = [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)]
    clip = pymupdf.Rect(r.x0 + box[0] * r.width, r.y0 + box[1] * r.height, r.x0 + box[2] * r.width, r.y0 + box[3] * r.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=clip)
    pix.save(str(OUT / f'{name}.png'))
    rel[name] = box
    print(name, pix.width, pix.height)
if len(sys.argv) > 3:
    json.dump(rel, open(sys.argv[3], 'w', encoding='utf-8'), indent=1)
