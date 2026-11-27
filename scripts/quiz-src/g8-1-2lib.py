r"""八上 1-2 多項式的加減：課後檢核、魔王戰、回家作業共用的多項式工具（只給 g8-1-2*.py 用）。

多項式一律用「項的串列」[(係數, 次數), …]（依題目寫的順序）；運算題用 ops＝[('+', 項), ('-', 項), …]。
題目文字、詳解的每一行（去括號、同類項放一起、合併）都由同一組係數產生，並用 SymPy 核對（check_chain）。
    T('3x^2-2x^3+5')               → [(3, 2), (-2, 3), (5, 0)]
    Q('(x^2+6x+5)-(3x^2+2x+4)')     → [('+', …), ('-', …)]
    ops_tex(Q(...))                 → '(x^2+6x+5)-(3x^2+2x+4)'
    chain(Q(...))                   → ['(…)-(…)', '=…', '=(…)+(…)+(…)', '=-2x^2+4x+1']
"""
import re

from sympy import Abs, Integer, Poly, Rational, expand, nsimplify, symbols, sympify

x = symbols('x')
R = Rational


# ───────── 解析 ─────────
def T(s):
    s = s.replace(' ', '')
    out = []
    for tk in re.findall(r'[+-]?[^+-]+', s):
        m = re.fullmatch(r'([+-]?)(\d*)(x(?:\^(\d+))?)?', tk)
        assert m and (m.group(2) or m.group(3)), f'看不懂的項 {tk}（{s}）'
        sign = -1 if m.group(1) == '-' else 1
        d = (int(m.group(4)) if m.group(4) else 1) if m.group(3) else 0
        c = int(m.group(2)) if m.group(2) else 1
        out.append((sign * c, d))
    return out


def Q(s):
    s = s.replace(' ', '')
    out = [('-' if sg == '-' else '+', T(body)) for sg, body in re.findall(r'([+-]?)\(([^)]*)\)', s)]
    assert out, s
    return out


# ───────── LaTeX ─────────
def mono(d):
    return '' if d == 0 else 'x' if d == 1 else f'x^{d}'


def tt(c, d, first=False):
    a = abs(c)
    body = mono(d) if (a == 1 and d > 0) else f'{a}{mono(d)}'
    if first:
        return ('-' if c < 0 else '') + body
    return ('-' if c < 0 else '+') + body


def pl(terms):
    return ''.join(tt(c, d, i == 0) for i, (c, d) in enumerate(terms)) if terms else '0'


def E(terms):
    return sum((c * x**d for c, d in terms), Integer(0))


def ops_tex(ops):
    return ''.join(('' if i == 0 else s) + f'({pl(t)})' for i, (s, t) in enumerate(ops))


def ops_expr(ops):
    return expand(sum(((-1 if s == '-' else 1) * E(t) for s, t in ops), Integer(0)))


def open_terms(ops):
    return [((-c if s == '-' else c), d) for s, t in ops for c, d in t]


def combine(terms):
    m = {}
    for c, d in terms:
        m[d] = m.get(d, 0) + c
    return [(m[d], d) for d in sorted(m, reverse=True) if m[d] != 0]


def group_tex(terms):
    degs = sorted({d for _, d in terms}, reverse=True)
    out = ''
    for i, d in enumerate(degs):
        g = [t for t in terms if t[1] == d]
        if len(g) > 1:
            out += ('' if i == 0 else '+') + f'({pl(g)})'
        else:
            out += tt(g[0][0], d, i == 0)
    return out


def result(ops):
    return combine(open_terms(ops))


def chain(ops):
    o = open_terms(ops)
    return [ops_tex(ops), '=' + pl(o), '=' + group_tex(o), '=' + pl(combine(o))]


def chain_tex(ops):
    """詳解用：$(…)+(…)=…=…=…$（每一行都核對過）。"""
    lines = chain(ops)
    check_chain(lines)
    return '$' + ''.join(lines) + '$'


def pt(e):
    """SymPy 多項式 → 降冪的 LaTeX。"""
    e = expand(e)
    if e == 0:
        return '0'
    p = Poly(e, x)
    return pl([(int(c), m[0]) for m, c in sorted(p.terms(), key=lambda t: -t[0][0])])


def pa(e):
    """升冪的 LaTeX。"""
    e = expand(e)
    p = Poly(e, x)
    return pl([(int(c), m[0]) for m, c in sorted(p.terms(), key=lambda t: t[0][0])])


def coef(e, d):
    return Poly(expand(e), x).coeff_monomial(x**d)


def deg(e):
    return Poly(expand(e), x).degree()


def desc(terms):
    return sorted([t for t in terms if t[0] != 0], key=lambda t: -t[1])


def asc(terms):
    return sorted([t for t in terms if t[0] != 0], key=lambda t: t[1])


# ───────── LaTeX → SymPy（核對用：只處理本單元的寫法） ─────────
def parse_tex(s):
    s = s.replace('$', '').replace(r'\left', '').replace(r'\right', '').replace(' ', '').lstrip('=')
    s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
    s = s.replace(r'\cdot', '*').replace(r'\times', '*').replace('−', '-').replace('＋', '+').replace('，', '')
    s = s.replace('|', '')
    s = s.replace('^', '**').replace('{', '(').replace('}', ')')
    s = re.sub(r'(\d)(x|\()', r'\1*\2', s)
    s = re.sub(r'(x|\))(\(|x|\d)', r'\1*\2', s)
    return sympify(s, locals={'x': x})


def check_chain(lines):
    """詳解的每一個 ＝ 兩邊都要相等。"""
    vals = [expand(parse_tex(l.lstrip('='))) for l in lines]
    for a, b in zip(vals, vals[1:]):
        assert expand(a - b) == 0, f'算式鏈不相等：{lines}'


# ───────── 判斷 ─────────
def is_poly(e):
    e = sympify(e, locals={'x': x, 'Abs': Abs})
    return bool(e.is_polynomial(x)) and not e.has(Abs)


def same(a, b):
    return expand(sympify(a) - sympify(b)) == 0


def nk(v):
    return nsimplify(v)


# ───────── 瓷磚附圖（單純 SVG：x² 磚、x 磚、1 磚，依題目的塊數畫） ─────────
_X, _U, _G = 44, 15, 6  # x 的長、1 的長、間距（px）


def _tile_group(n2, n1, n0, ox, oy):
    out, x0 = [], ox
    for _ in range(n2):
        out.append(f'<rect x="{x0}" y="{oy}" width="{_X}" height="{_X}" fill="#ece6ff" stroke="#7b61ff" stroke-width="1.5"/>'
                   f'<text x="{x0 + _X / 2}" y="{oy + _X / 2 + 5}" font-size="14" text-anchor="middle" font-style="italic" font-family="Times New Roman,serif">x²</text>')
        x0 += _X + _G
    for _ in range(n1):
        out.append(f'<rect x="{x0}" y="{oy}" width="{_U}" height="{_X}" fill="#e3efff" stroke="#2f80ed" stroke-width="1.5"/>'
                   f'<text x="{x0 + _U / 2}" y="{oy + _X / 2 + 5}" font-size="12" text-anchor="middle" font-style="italic" font-family="Times New Roman,serif">x</text>')
        x0 += _U + _G
    for _ in range(n0):
        out.append(f'<rect x="{x0}" y="{oy + _X - _U}" width="{_U}" height="{_U}" fill="#dff5f2" stroke="#12a39a" stroke-width="1.5"/>'
                   f'<text x="{x0 + _U / 2}" y="{oy + _X - 3}" font-size="11" text-anchor="middle" font-family="Times New Roman,serif">1</text>')
        x0 += _U + _G
    return ''.join(out), x0 - _G


def tiles_svg(groups):
    """groups：[(標題或 None, [x² 塊數, x 塊數, 1 塊數])]，由左到右排；塊數與題目同一組數字。"""
    parts, ox, top = [], 8, 26 if any(g[0] for g in groups) else 8
    for title, (n2, n1, n0) in groups:
        body, right = _tile_group(n2, n1, n0, ox, top)
        if title:
            parts.append(f'<text x="{ox}" y="16" font-size="14" fill="#1d4fa3" font-family="sans-serif">{title}</text>')
        parts.append(body)
        ox = right + 28
    w, h = ox - 20, top + _X + 8
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">' + ''.join(parts) + '</svg>'
