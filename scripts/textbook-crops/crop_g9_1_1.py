"""九上 1-1 連比例：從學用版課本 PDF 截圖（只截題目框、重點框與附圖，不截解答；教用版紅字不得入圖）。

用法（任何目錄皆可）：
  python -I scripts/textbook-crops/crop_g9_1_1.py <2026數學課根目錄>
boxes：同資料夾的 g9-1-1-boxes.json，{檔名: [PDF 頁, x0, y0, x1, y1, (遮蓋區塊…)]}，座標以 110 dpi 的頁面預覽圖（約 909×1126）為準；
第 6 項（選用）是要塗白的區塊（例如「解答詳見 P.14」這類指向解答的字），只改輸出的圖，不動 PDF。
截完會檢查：截圖範圍內（扣掉遮蓋區塊）的 PDF 文字不能有「解答、答案、詳見」，有就報錯（第 3 次複審：猜猜我是誰的截圖寫著解答頁碼）。
輸出 2.5 倍 PNG 到本專案的 public/lesson-assets/g9-1-1/（著作權，不進 git）。
PDF 第 n 頁＝課本 p.(n＋3)。
"""
import json
import os
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3])
PDF = ROOT + '/九年級/01_115國中數學3上課本PDF/02_115國中數學3上課本PDF(學)/01_115國中數學3上課本_1-1 連比例(學).pdf'
OUT = HERE.parents[1] / 'public/lesson-assets/g9-1-1'
os.makedirs(OUT, exist_ok=True)
crops = json.loads((HERE / 'g9-1-1-boxes.json').read_text(encoding='utf-8'))
doc = pymupdf.open(PDF)
FORBID = ('解答', '答案', '詳見')
bad = []
for name, (pg, x0, y0, x1, y1, *rest) in crops.items():
    masks = rest[0] if rest else []
    page = doc[pg - 1]
    k = 72 / 110  # 110 dpi 預覽圖的像素 → PDF 點
    clip = pymupdf.Rect(x0 * k, y0 * k, x1 * k, y1 * k)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=clip)
    words = [w for w in page.get_text('words', clip=clip)
             if not any(pymupdf.Rect(w[:4]).intersects(pymupdf.Rect(a * k, b * k, c * k, d * k)) for a, b, c, d in masks)]
    text = ''.join(w[4] for w in words)
    if any(t in text for t in FORBID):
        bad.append(f'{name}：截圖內有指向解答的字（{text[:40]}…）')
    pix.save(str(OUT / f'{name}.png'))
    if masks:  # 塗白遮蓋區塊（用 PIL 改輸出的 PNG）
        from PIL import Image, ImageDraw
        im = Image.open(OUT / f'{name}.png').convert('RGB')
        dr = ImageDraw.Draw(im)
        f = pix.width / ((x1 - x0) * 1.0)
        for mx0, my0, mx1, my1 in masks:
            dr.rectangle([(mx0 - x0) * f, (my0 - y0) * f, (mx1 - x0) * f, (my1 - y0) * f], fill=(255, 255, 255))
        im.save(OUT / f'{name}.png')
    print(name, pix.width, pix.height)
for b_ in bad:
    print('✗', b_)
if bad:
    sys.exit(1)
