r"""八上 1-1 乘法公式：題庫共用的小工具（數字的 LaTeX、選項、附圖 SVG）。

課後檢核（g8-1-1a..d.py）、魔王戰（g8-1-1-raid.py）、回家作業（scripts/homework-src/g8-1-1.py）共用。
數一律用 SymPy 的 Rational 運算（小數也轉成分數），寫成 LaTeX 時：
- 整數照寫；有限小數（分母只有 2、5）寫成小數；其他寫成帶分數（mixed=True）或假分數。
附圖：純 SVG（沒有 script），數字和題目同一組、照實際比例畫；課本樣式（斜體字母、淺色填色、尺寸標示）。
"""
import importlib.util
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, nsimplify  # noqa: E402

from quizlib import raw  # noqa: E402

R = Rational


def Q(v):
    """任何數（int、float、字串、Rational）→ Rational（小數照字面轉，不會有二進位誤差）。"""
    if isinstance(v, float):
        v = repr(v)
    return nsimplify(v, rational=True) if not isinstance(v, Rational) else v


def is_decimal(r):
    q = Fraction(int(r.p), int(r.q)).denominator
    for p in (2, 5):
        while q % p == 0:
            q //= p
    return q == 1


def dec(r):
    """有限小數的字串（不帶多餘的 0）。"""
    f = Fraction(int(r.p), int(r.q))
    sign = '-' if f < 0 else ''
    f = abs(f)
    ip = f.numerator // f.denominator
    frac = f - ip
    if frac == 0:
        return f'{sign}{ip}'
    digits = ''
    while frac and len(digits) < 12:
        frac *= 10
        d = frac.numerator // frac.denominator
        digits += str(d)
        frac -= d
    return f'{sign}{ip}.{digits}'


def tex(v, mixed=True):
    """數 → LaTeX（不含 $）。mixed：True＝有限小數寫小數、其他寫帶分數；'mixed'＝一律帶分數；'frac'＝一律分數（真分數或假分數）。"""
    r = Q(v)
    if r.q == 1:
        return str(r.p)
    if is_decimal(r) and mixed is True:
        return dec(r)
    sign = '-' if r < 0 else ''
    a = abs(r)
    ip = a.p // a.q
    rem = a - ip
    if mixed != 'frac' and ip:
        return rf'{sign}{ip}\dfrac{{{rem.p}}}{{{rem.q}}}'
    return rf'{sign}\dfrac{{{a.p}}}{{{a.q}}}'


def plain(v):
    """平台答案字串（整數、小數或 a/b）。"""
    r = Q(v)
    if r.q == 1:
        return str(r.p)
    if is_decimal(r):
        return dec(r)
    return f'{r.p}/{r.q}'


def opt(v, unit='', mixed=True):
    return raw(f'${tex(v, mixed)}${unit}', Q(v))


def npick(want, wrongs, unit='', mixed=True):
    """正確選項放第一個，後面三個錯誤選項（值都要不同，由 quizlib 核算）。"""
    assert len(wrongs) == 3, wrongs
    return [opt(want, unit, mixed)] + [opt(w, unit, mixed) for w in wrongs]


def mixed_tex(whole, n, d):
    r"""帶分數的題目寫法：100\frac{1}{2}。"""
    return rf'{whole}\frac{{{n}}}{{{d}}}'


# ───────── 附圖（SVG） ─────────
def lab(v):
    """圖上的數字標籤：有限小數寫小數。"""
    r = Q(v)
    return dec(r) if is_decimal(r) else str(r)


FONT = 'font-family="Times New Roman, serif"'
INK = '#1f2a56'


def _svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" {FONT} font-size="17">{body}</svg>'


def _t(x, y, s, anchor='middle', italic=False, size=None, color=INK):
    it = ' font-style="italic"' if italic else ''
    sz = f' font-size="{size}"' if size else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}"{it}{sz}>{s}</text>'


def _rect(x, y, w, h, fill, stroke=INK, sw=1.6, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def _poly(pts, fill, stroke=INK, sw=1.8, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ''
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def _dim_h(x0, x1, y, label, up=True):
    """水平尺寸線（課本的弧形標示改成直線＋端點短線），label 在線的上方或下方。"""
    dy = -6 if up else 6
    ty = y - 8 if up else y + 20
    return (f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            f'<line x1="{x0:.1f}" y1="{y - dy:.1f}" x2="{x0:.1f}" y2="{y + dy:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            f'<line x1="{x1:.1f}" y1="{y - dy:.1f}" x2="{x1:.1f}" y2="{y + dy:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            + _t((x0 + x1) / 2, ty, label))


def _dim_v(x, y0, y1, label, left=True):
    tx = x - 8 if left else x + 8
    return (f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            f'<line x1="{x - 6:.1f}" y1="{y0:.1f}" x2="{x + 6:.1f}" y2="{y0:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            f'<line x1="{x - 6:.1f}" y1="{y1:.1f}" x2="{x + 6:.1f}" y2="{y1:.1f}" stroke="#6b7394" stroke-width="1.2"/>'
            + _t(tx, (y0 + y1) / 2 + 6, label, anchor='end' if left else 'start'))


VIO, BLU, TEA, ORA = '#e6dff8', '#dbe8fb', '#d8f0ee', '#ffe6d3'


def svg_four(a, b, c, d, ask=None):
    """(a＋b)(c＋d) 的四塊長方形：橫 a|b、直 c|d，照實際比例（最長邊 240 px）。ask：在某一塊寫「?」。"""
    k = 240 / max(a + b, c + d)
    W, H = (a + b) * k, (c + d) * k
    x0, y0 = 60, 40
    body = [_rect(x0, y0, a * k, c * k, VIO), _rect(x0 + a * k, y0, b * k, c * k, TEA),
            _rect(x0, y0 + c * k, a * k, d * k, BLU), _rect(x0 + a * k, y0 + c * k, b * k, d * k, ORA)]
    body += [_dim_h(x0, x0 + a * k, y0 - 14, lab(a)), _dim_h(x0 + a * k, x0 + W, y0 - 14, lab(b)),
             _dim_v(x0 - 14, y0, y0 + c * k, lab(c)), _dim_v(x0 - 14, y0 + c * k, y0 + H, lab(d))]
    if ask:  # 問右上那一塊（b×c）
        body.append(_t(x0 + a * k + b * k / 2, y0 + c * k / 2 + 7, ask, size=22))
    return _svg(x0 + W + 30, y0 + H + 20, ''.join(body))


def svg_square_split(a, b, shade_ab=False, ask_center=None):
    """(a＋b)² 的正方形：左上 a²、右下 b²、兩塊 ab（shade_ab 時兩塊 ab 塗深色）。照實際比例（邊長 240 px）。"""
    k = 240 / (a + b)
    S = (a + b) * k
    x0, y0 = 60, 40
    ab = '#9fc3f2' if shade_ab else BLU
    body = [_rect(x0, y0, a * k, a * k, VIO), _rect(x0 + a * k, y0, b * k, a * k, ab),
            _rect(x0, y0 + a * k, a * k, b * k, ab), _rect(x0 + a * k, y0 + a * k, b * k, b * k, ORA)]
    body += [_dim_h(x0, x0 + a * k, y0 - 14, lab(a)), _dim_h(x0 + a * k, x0 + S, y0 - 14, lab(b)),
             _dim_v(x0 - 14, y0, y0 + a * k, lab(a)), _dim_v(x0 - 14, y0 + a * k, y0 + S, lab(b))]
    if ask_center:
        body.append(_t(x0 + a * k / 2, y0 + a * k / 2 + 6, ask_center, size=20))
    return _svg(x0 + S + 30, y0 + S + 20, ''.join(body))


def svg_paper(a, b):
    """(a−b)²：邊長 a 的正方形色紙，右邊剪去寬 b 的長方形、下面剪去寬 b 的長方形（虛線），剩下左上的正方形塗色。"""
    k = 240 / a
    S = a * k
    x0, y0 = 60, 40
    r = (a - b) * k
    body = [_rect(x0, y0, S, S, '#ffffff'), _rect(x0, y0, r, r, VIO),
            _rect(x0 + r, y0, S - r, S, BLU, dash=True), _rect(x0, y0 + r, r, S - r, ORA, dash=True)]
    body += [_dim_h(x0, x0 + S, y0 - 14, lab(a)), _dim_h(x0 + r, x0 + S, y0 + S + 16, lab(b), up=False),
             _dim_v(x0 - 14, y0, y0 + S, lab(a)), _dim_v(x0 + S + 14, y0 + r, y0 + S, lab(b), left=False),
             _t(x0 + r / 2, y0 + r / 2 + 6, '?', size=22)]
    return _svg(x0 + S + 60, y0 + S + 44, ''.join(body))


def svg_corner(s, t):
    """邊長 s 的正方形，剪去左下、右上兩個腰長 t 的等腰直角三角形（課本 p.18 例 5 的樣子）。"""
    k = 220 / s
    S, T = s * k, t * k
    x0, y0 = 60, 70
    pts = [(x0 + T, y0 + S), (x0 + S, y0 + S), (x0 + S, y0 + T), (x0 + S - T, y0), (x0, y0), (x0, y0 + S - T)]
    body = [_poly(pts, '#f0dcf0', '#8e4f8e'),
            _poly([(x0, y0 + S - T), (x0, y0 + S), (x0 + T, y0 + S)], 'none', '#8e4f8e', 1.2, True),
            _poly([(x0 + S - T, y0), (x0 + S, y0), (x0 + S, y0 + T)], 'none', '#8e4f8e', 1.2, True)]
    body += [_dim_h(x0, x0 + S, y0 - 14, lab(s)), _dim_h(x0, x0 + T, y0 + S + 16, lab(t), up=False),
             _dim_v(x0 - 14, y0 + S - T, y0 + S, lab(t)), _dim_h(x0 + S - T, x0 + S, y0 - 40, lab(t)),
             _dim_v(x0 + S + 14, y0, y0 + T, lab(t), left=False)]
    return _svg(x0 + S + 60, y0 + S + 44, ''.join(body))


def svg_frame(A, a):
    """邊長 A 的大正方形中間放邊長 a 的小正方形（置中），邊框塗色。"""
    k = 220 / A
    S, s = A * k, a * k
    x0, y0 = 60, 40
    o = (S - s) / 2
    body = [_rect(x0, y0, S, S, '#9fc3f2'), _rect(x0 + o, y0 + o, s, s, '#ffffff'),
            _dim_h(x0, x0 + S, y0 - 14, lab(A)), _dim_h(x0 + o + 8, x0 + o + s - 8, y0 + S / 2, lab(a))]
    return _svg(x0 + S + 30, y0 + S + 20, ''.join(body))


def svg_tri(L, l):
    """腰長 L 的等腰直角三角形，中間挖空腰長 l 的等腰直角三角形（課本 p.21 自我評量第 4 題的三角板）。"""
    k = 220 / L
    P, p = L * k, l * k
    x0, y0 = 60, 30
    # 直角在左下：(x0, y0+P)，上頂點 (x0, y0)，右頂點 (x0+P, y0+P)
    # 中空三角形的直角頂點：離外框左邊 26 px、下邊 36 px（下面留位置寫腰長）
    ix, iy = x0 + 26, y0 + P - 36
    body = [_poly([(x0, y0), (x0, y0 + P), (x0 + P, y0 + P)], '#cfe9dc', '#2e7d5b', 2),
            _poly([(ix, iy - p), (ix, iy), (ix + p, iy)], '#ffffff', '#2e7d5b', 1.6),
            f'<polyline points="{x0:.1f},{y0 + P - 10:.1f} {x0 + 10:.1f},{y0 + P - 10:.1f} {x0 + 10:.1f},{y0 + P:.1f}" fill="none" stroke="#2e7d5b" stroke-width="1.2"/>',
            f'<polyline points="{ix:.1f},{iy - 9:.1f} {ix + 9:.1f},{iy - 9:.1f} {ix + 9:.1f},{iy:.1f}" fill="none" stroke="#2e7d5b" stroke-width="1.2"/>',
            _dim_v(x0 - 14, y0, y0 + P, lab(L)), _dim_h(ix, ix + p, iy + 9, lab(l), up=False)]
    return _svg(x0 + P + 30, y0 + P + 24, ''.join(body))


def svg_compare(sq, w, h):
    """邊長 sq 的正方形（甲）與長 w、寬 h 的長方形（乙），同一個比例尺。"""
    k = 150 / max(sq, w, h)
    S, W, H = sq * k, w * k, h * k
    x0, y0 = 50, 40
    x1 = x0 + S + 70
    body = [_rect(x0, y0, S, S, VIO), _t(x0 + S / 2, y0 + S / 2 + 6, '甲'), _dim_h(x0, x0 + S, y0 - 14, lab(sq)), _dim_v(x0 - 14, y0, y0 + S, lab(sq)),
            _rect(x1, y0, W, H, ORA), _t(x1 + W / 2, y0 + H / 2 + 6, '乙'), _dim_h(x1, x1 + W, y0 - 14, lab(w)), _dim_v(x1 - 14, y0, y0 + H, lab(h))]
    return _svg(x1 + W + 30, y0 + max(S, H) + 20, ''.join(body))
