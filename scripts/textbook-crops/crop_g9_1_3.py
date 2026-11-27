"""九上 1-3 縮放與相似：從學用版課本 PDF 截圖（學用版沒有紅字解答）。

在工作樹（math-classroom-kit）根目錄執行：
  python scripts/textbook-crops/crop_g9_1_3.py
可加參數：<2026數學課 根目錄> <boxes.json>（預設：工作樹上兩層、同資料夾的 g9-1-3-boxes.json）。
boxes：{檔名: [PDF 頁, x0, y0, x1, y1]}，座標以 953×1180 的頁面預覽圖（寬 953 px）為準；輸出 2.5 倍 PNG 到 public/lesson-assets/g9-1-3/。
PDF 第 n 頁＝課本 p.(n + 38)。課本截圖有著作權，public/lesson-assets/ 不進 git。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT.parents[1]
BOXES = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'g9-1-3-boxes.json'
PDF = ROOT / '九年級/01_115國中數學3上課本PDF/02_115國中數學3上課本PDF(學)/03_115國中數學3上課本_1-3 縮放與相似(學).pdf'
OUT = KIT / 'public/lesson-assets/g9-1-3'
W, H = 953.0, 1180.0
os.makedirs(OUT, exist_ok=True)
crops = json.loads(BOXES.read_text(encoding='utf-8'))
doc = pymupdf.open(str(PDF))
for name, (pg, x0, y0, x1, y1) in crops.items():
    page = doc[pg - 1]
    r = page.rect
    clip = pymupdf.Rect(r.x0 + x0 / W * r.width, r.y0 + y0 / H * r.height, r.x0 + x1 / W * r.width, r.y0 + y1 / H * r.height)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=clip)
    pix.save(str(OUT / f'{name}.png'))
    print(name, pix.width, pix.height)
