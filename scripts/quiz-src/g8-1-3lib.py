r"""八上 1-3 多項式的乘除：課後檢核、魔王戰、回家作業共用的出題工具（只給 g8-1-3 系列用）。

- 多項式一律用 SymPy 表示、展開、相除；題目文字、選項、解析都由同一組式子產生。
- 選項的「值」是多項式（或「商式＋餘式·ρ」的組合，ρ 是虛擬符號，用來區分商式與餘式），交給 quizlib.check_item 核算：
  正確選項等於題目的值、錯誤選項都不相等、四個選項互不相等。
- 誘答選項由常見錯誤產生（漏交叉項、正負號、係數相加、沒有平方係數、相減沒變號、忘了加餘式…），不足時用係數擾動補齊。
- 附圖（缺一角的長方形、長方形、相框）用題目自己的長度在某個 x 值畫，比例照實際長度。
"""
import importlib.util
import sys
from pathlib import Path

from sympy import Poly, Rational, Symbol, cancel, div, expand, nsimplify, simplify, symbols

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import raw, statement, txt, value  # noqa: E402,F401

x = symbols('x')
RHO = Symbol('rho')  # 商式／餘式組合用的虛擬符號
R = Rational


# ───────── LaTeX ─────────
def _coef_tex(c, deg, first):
    c = nsimplify(c)
    sign = '-' if c < 0 else ('' if first else '+')
    a = abs(c)
    xs = '' if deg == 0 else ('x' if deg == 1 else f'x^{deg}')
    if a.q != 1:
        body = rf'\frac{{{a.p}}}{{{a.q}}}'
    else:
        body = '' if (a == 1 and deg > 0) else str(a.p)
    return f'{sign}{body}{xs}'


def ptex(e, pad=False):
    """多項式（展開、降冪）的 LaTeX（不含 $）。pad＝缺項補 0。"""
    e = expand(e)
    if e == 0:
        return '0'
    p = Poly(e, x)
    n = p.degree()
    out = ''
    for k in range(n, -1, -1):
        c = p.coeff_monomial(x**k)
        if c == 0 and not (pad and 0 < k < n):
            continue
        if c == 0:
            out += '+0x' if k == 1 else f'+0x^{k}'
            continue
        out += _coef_tex(c, k, out == '')
    return out


def d(t):
    """包成 $…$。"""
    return f'${t}$'


def P(e):
    """選項：多項式 e。"""
    return (d(ptex(e)), expand(e), True)


def N(v):
    """選項：數。"""
    v = nsimplify(v)
    return (d(ptex(v)), v, True)


def pair_val(q, r):
    return expand(q) + expand(r) * RHO


def PAIR(q, r):
    return (rf'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', pair_val(q, r), True)


def divide(n, dd):
    q, r = div(Poly(expand(n), x), Poly(expand(dd), x), domain='QQ')
    return q.as_expr(), r.as_expr()


def coeff(e, k):
    return Poly(expand(e), x).coeff_monomial(x**k)


# ───────── 誘答選項 ─────────
def perturb(e, n=12):
    """係數擾動（補齊用）：改一項的正負號、加減 1。"""
    e = expand(e)
    p = Poly(e, x) if e.has(x) else None
    out = []
    if p is None:
        v = nsimplify(e)
        return [-v, v + 1, v - 1, 2 * v, v + 2]
    for k in range(p.degree(), -1, -1):
        c = p.coeff_monomial(x**k)
        if c != 0:
            out.append(e - 2 * c * x**k)
        out.append(e + x**k)
        out.append(e - x**k)
    return out[:n]


def pick(correct, cands, k=3, extra=None):
    """從候選（多項式或數）挑 k 個和正解不同、彼此不同的誘答。"""
    seen = [expand(correct)]
    out = []
    for c in list(cands) + list(extra or []) + perturb(correct):
        c = expand(c)
        if any(simplify(c - s) == 0 for s in seen):
            continue
        seen.append(c)
        out.append(c)
        if len(out) == k:
            return out
    raise ValueError(f'{correct} 的誘答不足')


def pick_pairs(q, r, cands, k=3):
    seen = [pair_val(q, r)]
    out = []
    pert = [(q, r + 1), (q, -r), (q + 1, r), (q - 1, r), (q, r - 1), (-q, r)]
    for qq, rr in list(cands) + pert:
        v = pair_val(qq, rr)
        if any(simplify(v - s) == 0 for s in seen):
            continue
        seen.append(v)
        out.append((qq, rr))
        if len(out) == k:
            return out
    raise ValueError('商式餘式誘答不足')


# ───────── 常見錯誤 ─────────
def lin_terms(e):
    """一次式（或單項式）ax＋b 的 (a, b)。"""
    p = Poly(expand(e), x)
    return p.coeff_monomial(x), p.coeff_monomial(1)


def wrong_binom(f, g):
    """(ax＋b)(cx＋d) 的常見錯誤：只乘頭頭尾尾、交叉項正負號、只算一個交叉項、常數項正負號。"""
    a, b = lin_terms(f)
    c, dd = lin_terms(g)
    return [a * c * x**2 + b * dd, a * c * x**2 + (a * dd - b * c) * x + b * dd, a * c * x**2 + (b * c - a * dd) * x + b * dd,
            a * c * x**2 + a * dd * x + b * dd, a * c * x**2 + (a * dd + b * c) * x - b * dd]


def wrong_square(a, b):
    """(ax＋b)²：漏 2ab、沒有平方係數、中間項只算 ab、b² 變號。"""
    return [a * a * x**2 + b * b, a * x**2 + 2 * a * b * x + b * b, a * a * x**2 + a * b * x + b * b, a * a * x**2 + 2 * a * b * x - b * b, a * a * x**2 - 2 * a * b * x + b * b]


def wrong_dist(m, poly):
    """單項式 m × 多項式：只乘第一項、某一項正負號錯、係數相加。"""
    p = Poly(expand(poly), x)
    terms = [p.coeff_monomial(x**k) * x**k for k in range(p.degree(), -1, -1) if p.coeff_monomial(x**k) != 0]
    out = [expand(m * terms[0] + sum(terms[1:]))]
    for i in range(len(terms)):
        out.append(expand(sum(m * t for t in terms) - 2 * m * terms[i]))
    return out


def terms_of(e):
    """多項式的各項（降冪）。"""
    p = Poly(expand(e), x)
    return [p.coeff_monomial(x**k) * x**k for k in range(p.degree(), -1, -1) if p.coeff_monomial(x**k) != 0]


def partial_expl(f, g):
    """分配律的每一個乘積，再合併。"""
    ps = [expand(a * b) for a in terms_of(f) for b in terms_of(g)]
    return '分配律乘出 ' + '、'.join(d(ptex(p_)) for p_ in ps) + f'，合併同類項得 ${ptex(expand(f * g))}$'


# ───────── 直式除法的步驟文字 ─────────
def div_steps(n, dd):
    """直式除法每一步的文字（解析用）：「商 3x，乘回 9x²，相減得 −6x＋5」。"""
    pn = Poly(expand(n), x)
    pd = Poly(expand(dd), x)
    cur = pn
    lead_d = pd.LC()
    dd_deg = pd.degree()
    out = []
    while not cur.is_zero and cur.degree() >= dd_deg:
        t = (cur.LC() / lead_d) * x**(cur.degree() - dd_deg)
        prod = expand(t * pd.as_expr())
        nxt = Poly(expand(cur.as_expr() - prod), x)
        out.append(rf'商 ${ptex(t)}$，乘回 ${ptex(prod)}$，相減得 ${ptex(nxt.as_expr())}$')
        cur = nxt
    return '；'.join(out)


def div_expl(n, dd, pad=False):
    q, r = divide(n, dd)
    lead = f'寫成 ${ptex(n, pad=True)}$（缺項補 0）。' if pad else ''
    return f'{lead}{div_steps(n, dd)}。商式 ${ptex(q)}$，餘式 ${ptex(r)}$。'


# ───────── 題目：乘法 ─────────
def expand_q(stem_tex, e, cands, why='', ask='計算'):
    """計算 stem_tex（展開、合併同類項）。"""
    want = expand(e)
    opts = [P(want)] + [P(c) for c in pick(want, cands)]
    tail = '' if why and f'${ptex(want)}$' in why else f'結果是 ${ptex(want)}$。'
    return value(f'{ask} ${stem_tex}$ 的結果。' if ask == '計算' else f'{ask}', want, opts, (why + '。' if why else '') + tail)


def coef_q(stem, e, k, cands, why=''):
    want = coeff(e, k)
    opts = [N(want)] + [N(c) for c in pick(want, cands)]
    return value(stem, want, opts, why)


# ───────── 題目：除法 ─────────
def div_q(stem_tex, n, dd, cands=(), pad=False):
    q, r = divide(n, dd)
    opts = [PAIR(q, r)] + [PAIR(a, b) for a, b in pick_pairs(q, r, cands)]
    return value(f'${stem_tex}$ 的商式和餘式分別是什麼？', pair_val(q, r), opts, div_expl(n, dd, pad))


def misdiv(n, dd):
    """直式除法常見錯誤的商式／餘式組合：忘了餘式、餘式正負號、商的常數項正負號、第一步只減首項、只商一次就停。"""
    q, r = divide(n, dd)
    pn, pd = Poly(expand(n), x), Poly(expand(dd), x)
    q1 = (pn.LC() / pd.LC()) * x**(pn.degree() - pd.degree())
    after1 = expand(n - q1 * dd)
    rest = expand(dd - pd.LC() * x**pd.degree())
    add1 = expand(n - q1 * pd.LC() * x**pd.degree() + q1 * rest)
    out = [(q, 0), (q, -r)]
    if after1 != 0 and Poly(after1, x).degree() >= pd.degree():
        q0 = coeff(q, 0)
        out.append((q - 2 * q0, r + 2 * q0 * coeff(dd, 0)))
    if add1.has(x):
        q2, r2 = divide(add1, dd) if Poly(add1, x).degree() >= pd.degree() else (0, add1)
        out.append((expand(q1 + q2), r2))
    out.append((q1, after1))
    return out


def poly_answer_q(stem, want, cands, expl):
    want = expand(want)
    opts = [P(want)] + [P(c) for c in pick(want, cands)]
    return value(stem, want, opts, expl)


# ───────── 附圖（SVG） ─────────
def _lab(t, xx, yy, anchor='middle', size=15):
    """標籤：x 用斜體，減號用 −。"""
    parts = []
    for ch in t.replace('-', '−').replace('^2', '²').replace('^3', '³'):
        if ch == 'x':
            parts.append('<tspan font-style="italic">x</tspan>')
        else:
            parts.append(ch)
    return f'<text x="{xx:.1f}" y="{yy:.1f}" font-size="{size}" text-anchor="{anchor}" font-family="Times New Roman, serif" fill="#1f2a56">{"".join(parts)}</text>'


def _right(xx, yy, dx, dy, s=7):
    return f'<path d="M{xx + dx * s:.1f},{yy:.1f} L{xx + dx * s:.1f},{yy + dy * s:.1f} L{xx:.1f},{yy + dy * s:.1f}" fill="none" stroke="#1f2a56" stroke-width="1"/>'


def svg_lshape(W, H, w, h, labels, x0=None, fill='#d8ecfb', stroke='#2f80ed'):
    """右上角缺 w×h 的長方形（W×H，長度用某個 x 值算出的實際數值）。labels：bottom、left、notchV、notchH、right、top。"""
    S = 200 / max(W, H)
    pad = 46
    Wp, Hp, wp, hp = W * S, H * S, w * S, h * S
    ox, oy = max(pad, (300 - Wp) / 2), pad
    pts = [(0, Hp), (Wp, Hp), (Wp, hp), (Wp - wp, hp), (Wp - wp, 0), (0, 0)]
    poly = ' '.join(f'{ox + a:.1f},{oy + b:.1f}' for a, b in pts)
    els = [f'<polygon points="{poly}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    L = labels
    if L.get('bottom'):
        els.append(_lab(L['bottom'], ox + Wp / 2, oy + Hp + 20))
    if L.get('left'):
        els.append(_lab(L['left'], ox - 8, oy + Hp / 2 + 5, 'end'))
    if L.get('notchV'):
        els.append(_lab(L['notchV'], ox + Wp - wp + 6, oy + hp / 2 + 5, 'start'))
    if L.get('notchH'):
        els.append(_lab(L['notchH'], ox + Wp - wp / 2, oy + hp + 18))
    if L.get('right'):
        els.append(_lab(L['right'], ox + Wp + 8, oy + hp + (Hp - hp) / 2 + 5, 'start'))
    if L.get('top'):
        els.append(_lab(L['top'], ox + (Wp - wp) / 2, oy - 8))
    for (a, b), (dx, dy) in zip([(0, Hp), (Wp, Hp), (Wp, hp), (0, 0)], [(1, -1), (-1, -1), (-1, 1), (1, 1)]):
        els.append(_right(ox + a, oy + b, dx, dy))
    vw, vh = max(Wp + 2 * pad + 40, 300), Hp + 2 * pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}">' + ''.join(els) + '</svg>'


def svg_rect(W, H, wlab, hlab, fill='#d8ecfb', stroke='#2f80ed', inner=None, center=None):
    """長方形（可加一個置中的內框 inner＝(w, h, wlab, hlab)：相框；center：中間的文字，例如面積）。"""
    S = 200 / max(W, H)
    pad = 46
    Wp, Hp = W * S, H * S
    ox, oy = max(pad, (300 - Wp) / 2), pad
    els = [f'<rect x="{ox}" y="{oy}" width="{Wp:.1f}" height="{Hp:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    els.append(_lab(wlab, ox + Wp / 2, oy + Hp + 20))
    els.append(_lab(hlab, ox - 8, oy + Hp / 2 + 5, 'end'))
    for (a, b), (dx, dy) in zip([(0, Hp), (Wp, Hp), (Wp, 0), (0, 0)], [(1, -1), (-1, -1), (-1, 1), (1, 1)]):
        els.append(_right(ox + a, oy + b, dx, dy))
    if inner:
        w, h, iw, ih = inner
        wp, hp = w * S, h * S
        ix, iy = ox + (Wp - wp) / 2, oy + (Hp - hp) / 2
        els.append(f'<rect x="{ix:.1f}" y="{iy:.1f}" width="{wp:.1f}" height="{hp:.1f}" fill="#ffffff" stroke="{stroke}" stroke-width="1.5"/>')
        els.append(_lab(iw, ix + wp / 2, iy + hp - 8, size=14))
        els.append(_lab(ih, ix + 8, iy + hp / 2 + 5, 'start', size=14))
    if center:
        els.append(_lab(center, ox + Wp / 2, oy + Hp / 2 + 5, size=15))
    vw, vh = max(Wp + 2 * pad, 300), Hp + 2 * pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}">' + ''.join(els) + '</svg>'


def lshape_data(bottom, left, notchV, notchH, xv):
    """缺一角長方形：大長方形 bottom×left，右上缺 notchH×notchV（都是 x 的一次式）。回傳 (周長, 面積, 圖用的數值)。
    在 x＝xv 時所有長度都要是正數，而且缺口比大長方形小。"""
    B, Lf, V, Hn = (expand(t) for t in (bottom, left, notchV, notchH))
    vals = [t.subs(x, xv) for t in (B, Lf, V, Hn)]
    assert all(v > 0 for v in vals), f'x＝{xv} 時有長度不是正數：{vals}'
    assert vals[3] < vals[0] and vals[2] < vals[1], '缺口要比大長方形小'
    perim = expand(2 * B + 2 * Lf)
    area = expand(B * Lf - V * Hn)
    return perim, area, [float(v) for v in vals]


def lshape_fig(bottom, left, notchV, notchH, xv, **kw):
    _, _, (B, Lf, V, Hn) = lshape_data(bottom, left, notchV, notchH, xv)
    return svg_lshape(B, Lf, Hn, V, dict(bottom=ptex(bottom), left=ptex(left), notchV=ptex(notchV), notchH=ptex(notchH)), **kw)
