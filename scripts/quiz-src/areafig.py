"""正方形切塊的面積圖（課後檢核附圖用）：只標邊長，不標各塊面積，免得洩答。

split_square(first, second)：大正方形邊長 first＋second，在兩個方向都切在 first 處（和的平方公式的面積圖、
邊長增加後的正方形）。左上是邊長 first 的正方形。標籤只用題目給的字（例如 a、b 或 x、3）。
"""

INK = '#1b1b1b'
FONT_TC = "'Noto Sans TC','Microsoft JhengHei',sans-serif"
FONT_IT = "'Times New Roman',Times,serif"


def _label(x, y, text, italic):
    font = f'font-family="{FONT_IT}" font-style="italic" font-size="20"' if italic else f'font-family="{FONT_TC}" font-size="18"'
    return (f'<text stroke="#ffffff" stroke-width="4" stroke-linejoin="round" paint-order="stroke" x="{x:.1f}" y="{y:.1f}" '
            f'{font} text-anchor="middle" dominant-baseline="middle" fill="{INK}">{text}</text>')


def _is_var(t):
    return t.isalpha() and len(t) == 1


def split_square(first, second, ratio, shade_first=True, note=None):
    """first、second：兩段的標籤（字串）；ratio：first 占整邊的比例（畫圖用，夾在 0.55～0.8）。"""
    ratio = min(0.8, max(0.55, ratio))
    W, H = 360, 300 if note else 280
    side = 200
    x0, y0 = 90, 40
    s1 = side * ratio
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
             '<rect width="100%" height="100%" fill="#ffffff"/>']
    # 四塊
    parts.append(f'<rect x="{x0}" y="{y0}" width="{s1:.1f}" height="{s1:.1f}" fill="{"#cfd8ee" if shade_first else "#ffffff"}" stroke="{INK}" stroke-width="1.6"/>')
    parts.append(f'<rect x="{x0 + s1:.1f}" y="{y0}" width="{side - s1:.1f}" height="{s1:.1f}" fill="#fbf3c4" stroke="{INK}" stroke-width="1.6"/>')
    parts.append(f'<rect x="{x0}" y="{y0 + s1:.1f}" width="{s1:.1f}" height="{side - s1:.1f}" fill="#fbf3c4" stroke="{INK}" stroke-width="1.6"/>')
    parts.append(f'<rect x="{x0 + s1:.1f}" y="{y0 + s1:.1f}" width="{side - s1:.1f}" height="{side - s1:.1f}" fill="#e2d3ec" stroke="{INK}" stroke-width="1.6"/>')
    # 上方、左方的邊長標示（括號線）
    def brace_h(xa, xb, y, text):
        parts.append(f'<path d="M{xa + 2:.1f},{y + 6:.1f} L{xa + 2:.1f},{y:.1f} L{xb - 2:.1f},{y:.1f} L{xb - 2:.1f},{y + 6:.1f}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
        parts.append(_label((xa + xb) / 2, y - 12, text, _is_var(text)))

    def brace_v(ya, yb, x, text):
        parts.append(f'<path d="M{x + 6:.1f},{ya + 2:.1f} L{x:.1f},{ya + 2:.1f} L{x:.1f},{yb - 2:.1f} L{x + 6:.1f},{yb - 2:.1f}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
        parts.append(_label(x - 16, (ya + yb) / 2, text, _is_var(text)))

    brace_h(x0, x0 + s1, y0 - 10, first)
    brace_h(x0 + s1, x0 + side, y0 - 10, second)
    brace_v(y0, y0 + s1, x0 - 10, first)
    brace_v(y0 + s1, y0 + side, x0 - 10, second)
    if note:
        parts.append(_label(x0 + side / 2, y0 + side + 30, note, False))
    parts.append('</svg>')
    return ''.join(parts)
