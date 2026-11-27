r"""八上 4-3 應用問題：題庫共用工具（課後檢核、魔王戰、回家作業共用）。

每一題由「情境＋方程式＋題意限制＋所求」產生，word() 用 SymPy：
  解出方程式的全部實數解 → 依題意限制篩選（必須剛好剩一個，不然 assert）→ 算出所求（近似值依要求四捨五入）。
題目文字、正確答案、詳解都由同一組數字產生；錯誤選項（常見錯法）也由同一組數字算出，npick 保證四個值互不相同。
載入方式（檔名有連字號）：見各產生器開頭的 importlib。
"""
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from sympy import Poly, Rational, expand, nsimplify, solve, sqrt, symbols

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fac import pt as _pt  # noqa: E402
from quizlib import raw, statement, value, with_figure  # noqa: E402

x = symbols('x')
R = Rational


# ───────── 數字與 LaTeX ─────────
def rt(v):
    r"""有理數的 LaTeX：-\dfrac{1}{3}、5、1.236（有限小數照寫）。"""
    v = nsimplify(v)
    if v.q == 1:
        return str(v.p)
    return ('-' if v < 0 else '') + rf'\dfrac{{{abs(v.p)}}}{{{v.q}}}'


def _primes(n):
    out, d = [], 2
    while n > 1:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    return out


def dec(v):
    """有限小數的字串（不帶多餘的 0）。"""
    s = format(Decimal(v.p) / Decimal(v.q), 'f')
    return s.rstrip('0').rstrip('.') if '.' in s else s


def plain(v):
    """numeric 題的標準答案字串。"""
    v = nsimplify(v)
    return str(v.p) if v.q == 1 else (dec(v) if all(p in (2, 5) for p in _primes(v.q)) else f'{v.p}/{v.q}')


def rnd(v, digits):
    """四捨五入到小數點後 digits 位（ROUND_HALF_UP，50 位精度），回傳 Rational。"""
    d = Decimal(str(nsimplify(v).evalf(50)))
    return Rational(str(d.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)))


def approx(v, digits=3):
    return dec(rnd(v, digits))


def pt(e):
    """整係數多項式（x）依降冪寫。"""
    return _pt(expand(e))


def eq_tex(lhs, rhs=0):
    return f'{pt(lhs)}={pt(rhs)}'


def lin(a, b):
    head = 'x' if a == 1 else '-x' if a == -1 else f'{a}x'
    return head if b == 0 else head + (f'+{b}' if b > 0 else f'-{-b}')


def par(a, b):
    return f'({lin(a, b)})'


# ───────── 解應用問題 ─────────
def tidy(e):
    """移項後的式子：同除以係數的最大公因數，首項為正。回傳 (整理後, 除了幾)。"""
    p = Poly(expand(e), x)
    c = p.content() * (1 if p.LC() > 0 else -1)
    return expand(e / c), c


def factor_tex(e):
    """整係數、有理根的二次式寫成 k(ax+b)(cx+d) 或 k(ax+b)^2。"""
    rs = sorted({nsimplify(r) for r in solve(e, x)}, key=float)
    lc = Poly(e, x).LC()
    if len(rs) == 1:
        a_, b_ = rs[0].q, -rs[0].p
        k_ = lc / a_**2
        assert expand(k_ * (a_ * x + b_)**2 - e) == 0
        return ('' if k_ == 1 else str(k_)) + f'{par(a_, b_)}^2'
    l1, l2 = (rs[0].q, -rs[0].p), (rs[1].q, -rs[1].p)
    k_ = lc / (l1[0] * l2[0])
    assert k_.is_integer and expand(k_ * (l1[0] * x + l1[1]) * (l2[0] * x + l2[1]) - e) == 0
    head = '' if k_ == 1 else str(k_)
    f = lambda l: 'x' if l == (1, 0) else par(*l)  # noqa: E731
    return head + f(l1) + f(l2)


def word(stem, lhs, rhs, cond, ans, eqtex, digits=None, setup='', unit='', why=''):
    """一題應用問題。cond(r)：r 這個解合不合題意；ans：所求（x 的式子）；digits：四捨五入位數。
    回傳 dict：stem、lhs、rhs、roots、kept、rejected、answer（Rational）、steps（詳解的每一行）。"""
    e = expand(lhs - rhs)
    t, _ = tidy(e)
    sols = sorted({nsimplify(s) for s in solve(t, x) if s.is_real}, key=float)
    kept = [s for s in sols if cond(s)]
    assert len(kept) == 1, f'{stem}：合題意的解 {kept}（全部 {sols}）'
    k0 = kept[0]
    val = nsimplify(expand(ans.subs(x, k0)))
    answer = rnd(val, digits) if digits is not None else val
    # 精確答案的情境題：所求（錢、人數、個數、長度、歲數、整數）都設計成整數，確定題目說的情況真的做得到
    assert digits is not None or stem == 't' or (answer.is_integer and k0.is_rational), f'{stem}：答案 {answer} 不是整數'
    rational = all(s.is_rational for s in sols)
    steps = []
    if setup:
        steps.append(setup)
    steps.append(f'${eqtex}$')
    steps.append(f'整理：${eq_tex(t)}$')
    if rational:
        steps.append(f'${factor_tex(t)}=0$，' + ('$x=' + rt(sols[0]) + '$（重根）' if len(sols) == 1 else f'$x={rt(sols[0])}$ 或 $x={rt(sols[1])}$'))
    else:
        a_, b_, c_ = [t.coeff(x, d) for d in (2, 1, 0)]
        D = b_**2 - 4 * a_ * c_
        steps.append(rf'公式解：$x=\dfrac{{{-b_}\pm\sqrt{{{D}}}}}{{{2 * a_}}}$，$x\approx{approx(sols[-1])}$ 或 $x\approx{approx(sols[0])}$')
    rej = [s for s in sols if s != k0]
    if rej:
        steps.append('、'.join(f'$x{"=" if s.is_rational else r"\approx"}{rt(s) if s.is_rational else approx(s)}$' for s in rej) + f' 不合{"（" + why + "）" if why else ""}')
    return dict(stem=stem, lhs=lhs, rhs=rhs, e=e, tidy=t, roots=sols, kept=k0, rejected=rej, value=val, answer=answer, digits=digits,
                steps=steps, unit=unit, rational=rational)


def explain(p, tail):
    return '；'.join(p['steps']) + f'；{tail}。'


def nv(v):
    v = nsimplify(v)
    return raw(f'${rt(v)}$', v)


def npick(correct, cands, fmt=None):
    """正確的數＋依序取 3 個不同的錯誤數（常見錯法排前面）。fmt：選項文字（預設 $數$）。"""
    correct = nsimplify(correct)
    mk = (lambda v: raw(fmt(v), v)) if fmt else nv
    out, seen = [mk(correct)], [correct]
    for c in cands:
        if c is None:
            continue
        c = nsimplify(c)
        if c not in seen and (c.is_rational):
            out.append(mk(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def unit_fmt(u, decimal=False):
    f = (lambda v: dec(nsimplify(v))) if decimal else rt
    return lambda v: f'${f(v)}$ {u}' if u else f'${f(v)}$'


def as_value(p, wrongs, tail=None):
    """課後檢核的數值單選題。"""
    a = p['answer']
    step = Rational(1, 10**p['digits']) if p.get('digits') else 1
    item = value(p['stem'], a, npick(a, list(wrongs) + [a + step, a - step, 2 * a], unit_fmt(p['unit'], p.get('digits') is not None)),
                 explain(p, tail or f'答：約 ${dec(a)}$ {p["unit"]}'.rstrip() if p.get('digits') is not None else tail or f'答：${rt(a)}$ {p["unit"]}'.rstrip()))
    if p.get('figure'):
        with_figure(item, p['figure'])
    return item


def as_eq_choice(stem, correct_lhs, correct_rhs, options, note, figure=None):
    """「可以列出哪一個方程式？」：每個選項 (LaTeX, lhs, rhs)；和正確方程式同解（移項後成比例）才算對，必須剛好一個。"""
    target, _ = tidy(expand(correct_lhs - correct_rhs))
    opts = []
    for tex, l_, r_ in options:
        e = expand(l_ - r_)
        ok = e != 0 and not e.is_number and Poly(e, x).degree() >= 1 and expand(tidy(e)[0] - target) == 0
        opts.append((f'${tex}$', ok))
    item = statement(stem, opts, note)
    if figure:
        with_figure(item, figure)
    return item


# ───────── SVG 附圖（照題目的數字等比例畫，課本樣式） ─────────
SVG_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Times New Roman, Microsoft JhengHei, serif" font-size="15">'
ROADC, GRASS, INK = '#d9b38c', '#a5d6a7', '#1f2a56'


def _fit(W, H, box_w=300, box_h=190):
    s = min(box_w / W, box_h / H)
    return s


def _labels(x0, y0, w, h, wl, hl):
    return (f'<text x="{x0 + w / 2:.1f}" y="{y0 - 8:.1f}" text-anchor="middle">{wl}</text>'
            f'<text x="{x0 + w + 8:.1f}" y="{y0 + h / 2 + 5:.1f}">{hl}</text>')


def svg_roads(W, H, xw, nv=1, nh=1, layout='cross', unit='公尺'):
    """長 W、寬 H 的土地與等寬道路（路寬 xw，只用來決定畫圖比例；圖上標 x）。
    layout：cross＝十字（各 1 條，在中間）；grid＝nv 條直的、nh 條橫的平均分布在內部；
    border＝路圍在四周與中間（例 3 的樣子，nv、nh 條含兩邊）。"""
    s = _fit(W, H)
    w, h, r = W * s, H * s, xw * s
    x0, y0 = 30, 34
    out = [SVG_HEAD.format(w=round(x0 + w + 80), h=round(y0 + h + 34)),
           f'<rect x="{x0}" y="{y0}" width="{w:.1f}" height="{h:.1f}" fill="{GRASS}" stroke="{INK}" stroke-width="1.6"/>']
    vs, hs = [], []
    if layout == 'cross':
        vs, hs = [(W - xw) / 2], [(H - xw) / 2]
    elif layout == 'grid':
        vs = [(W - nv * xw) / (nv + 1) * (i + 1) + xw * i for i in range(nv)]
        hs = [(H - nh * xw) / (nh + 1) * (i + 1) + xw * i for i in range(nh)]
    elif layout == 'border':
        vs = [(W - nv * xw) / (nv - 1) * i + xw * i for i in range(nv)]
        hs = [(H - nh * xw) / (nh - 1) * i + xw * i for i in range(nh)]
    for v in vs:
        out.append(f'<rect x="{x0 + v * s:.1f}" y="{y0}" width="{r:.1f}" height="{h:.1f}" fill="{ROADC}"/>')
    for u in hs:
        out.append(f'<rect x="{x0}" y="{y0 + u * s:.1f}" width="{w:.1f}" height="{r:.1f}" fill="{ROADC}"/>')
    out.append(f'<rect x="{x0}" y="{y0}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    if vs:
        v = vs[len(vs) // 2]
        out.append(f'<text x="{x0 + v * s + r / 2:.1f}" y="{y0 + h + 20:.1f}" text-anchor="middle" font-style="italic">x</text>')
    out.append(_labels(x0, y0, w, h, f'{W} {unit}', f'{H} {unit}'))
    out.append('</svg>')
    return ''.join(out)


def svg_frame(W, H, xw, inner=True, unit='公分', inner_label='', outer_label=''):
    """邊框：inner＝True 時 W×H 是外框（中間挖水池，四周寬 x）；False 時 W×H 是內部（照片），外加寬 x 的框。"""
    OW, OH = (W, H) if inner else (W + 2 * xw, H + 2 * xw)
    s = _fit(OW, OH)
    x0, y0 = 30, 34
    w, h, r = OW * s, OH * s, xw * s
    out = [SVG_HEAD.format(w=round(x0 + w + 80), h=round(y0 + h + 34)),
           f'<rect x="{x0}" y="{y0}" width="{w:.1f}" height="{h:.1f}" fill="#e9d8c4" stroke="{INK}" stroke-width="1.6"/>',
           f'<rect x="{x0 + r:.1f}" y="{y0 + r:.1f}" width="{w - 2 * r:.1f}" height="{h - 2 * r:.1f}" fill="#bfe3f7" stroke="{INK}" stroke-width="1.2"/>',
           f'<text x="{x0 + w / 2:.1f}" y="{y0 + h / 2 + 5:.1f}" text-anchor="middle">{inner_label}</text>',
           f'<text x="{x0 + r / 2:.1f}" y="{y0 + h / 2 + 5:.1f}" text-anchor="middle" font-style="italic">x</text>',
           f'<text x="{x0 + w / 2:.1f}" y="{y0 + r / 2 + 5:.1f}" text-anchor="middle" font-style="italic">x</text>']
    if inner:
        out.append(_labels(x0, y0, w, h, f'{W} {unit}', f'{H} {unit}'))
    else:
        out.append(f'<text x="{x0 + w / 2:.1f}" y="{y0 + h - r - 6:.1f}" text-anchor="middle" font-size="13">{W}×{H}</text>')
        out.append(f'<text x="{x0 + w / 2:.1f}" y="{y0 - 8:.1f}" text-anchor="middle">{outer_label}</text>')
    out.append('</svg>')
    return ''.join(out)


def svg_pool_half(k_, d, xw):
    """自評 3 型：長比寬多 k，中間挖長方形水池，四周寬 d。xw：實際的寬（只決定比例）。"""
    W, H = xw + k_, xw
    s = _fit(W, H, 280, 170)
    x0, y0 = 40, 34
    w, h, r = W * s, H * s, d * s
    return (SVG_HEAD.format(w=round(x0 + w + 70), h=round(y0 + h + 34))
            + f'<rect x="{x0}" y="{y0}" width="{w:.1f}" height="{h:.1f}" fill="#e9d8c4" stroke="{INK}" stroke-width="1.6"/>'
            + f'<rect x="{x0 + r:.1f}" y="{y0 + r:.1f}" width="{w - 2 * r:.1f}" height="{h - 2 * r:.1f}" fill="#bfe3f7" stroke="{INK}" stroke-width="1.2"/>'
            + f'<text x="{x0 + w / 2:.1f}" y="{y0 + h / 2 + 5:.1f}" text-anchor="middle">水池</text>'
            + f'<text x="{x0 + w / 2:.1f}" y="{y0 - 8:.1f}" text-anchor="middle"><tspan font-style="italic">x</tspan>+{k_}</text>'
            + f'<text x="{x0 + w + 8:.1f}" y="{y0 + h / 2 + 5:.1f}" font-style="italic">x</text>'
            + f'<text x="{x0 + w - r / 2:.1f}" y="{y0 + h / 2 + 5:.1f}" text-anchor="middle" font-size="12">{d}</text>'
            + f'<text x="{x0 + w / 2:.1f}" y="{y0 + h - r / 2 + 4:.1f}" text-anchor="middle" font-size="12">{d}</text>'
            + '</svg>')


def svg_squares(sq, xw):
    """自評 5 型：邊長 sq 的正方形甲疊在長方形乙（長 x＋sq、寬 x）上，乙露出的部分是正方形丙。"""
    s = 150 / (sq + xw)
    x0, y0 = 30, 26
    a, b = sq * s, xw * s
    base = y0 + a
    return (SVG_HEAD.format(w=round(x0 + a + b + 60), h=round(base + 40))
            + f'<rect x="{x0}" y="{y0}" width="{a:.1f}" height="{a:.1f}" fill="#fde7c8" stroke="{INK}" stroke-width="1.5"/>'
            + f'<rect x="{x0 + a:.1f}" y="{base - b:.1f}" width="{b:.1f}" height="{b:.1f}" fill="#d4eedd" stroke="{INK}" stroke-width="1.5"/>'
            + f'<line x1="{x0}" y1="{base - b:.1f}" x2="{x0 + a:.1f}" y2="{base - b:.1f}" stroke="{INK}" stroke-dasharray="4 3"/>'
            + f'<text x="{x0 + a / 2:.1f}" y="{y0 + (a - b) / 2 + 5:.1f}" text-anchor="middle">甲</text>'
            + f'<text x="{x0 + a + b / 2:.1f}" y="{base - b / 2 + 5:.1f}" text-anchor="middle">丙</text>'
            + f'<text x="{x0 + a / 2:.1f}" y="{base + 20:.1f}" text-anchor="middle">{sq}</text>'
            + f'<text x="{x0 - 8:.1f}" y="{y0 + a / 2 + 5:.1f}" text-anchor="end">{sq}</text>'
            + f'<text x="{x0 + a + b / 2:.1f}" y="{base + 20:.1f}" text-anchor="middle" font-style="italic">x</text>'
            + f'<text x="{x0 + a + b + 8:.1f}" y="{base - b / 2 + 5:.1f}" font-style="italic">x</text>'
            + '</svg>')


def svg_rect_k(k, w, area_label, unit='公分'):
    """長比寬多 k 的長方形：寬標 x、長標 x＋k，中間寫面積。w：實際的寬（只決定比例）。"""
    W, H = float(w) + k, float(w)
    s = _fit(W, H, 260, 150)
    x0, y0 = 40, 34
    ww, hh = W * s, H * s
    return (SVG_HEAD.format(w=round(x0 + ww + 60), h=round(y0 + hh + 34))
            + f'<rect x="{x0}" y="{y0}" width="{ww:.1f}" height="{hh:.1f}" fill="#e8f1fd" stroke="{INK}" stroke-width="1.6"/>'
            + f'<text x="{x0 + ww / 2:.1f}" y="{y0 - 8:.1f}" text-anchor="middle"><tspan font-style="italic">x</tspan>+{k}</text>'
            + f'<text x="{x0 + ww + 8:.1f}" y="{y0 + hh / 2 + 5:.1f}" font-style="italic">x</text>'
            + f'<text x="{x0 + ww / 2:.1f}" y="{y0 + hh / 2 + 5:.1f}" text-anchor="middle">{area_label}</text>'
            + '</svg>')


def svg_right_tri(k, h, xv, unit='公分'):
    """直角三角形：兩股 x、x＋k，斜邊 h，直角記號。xv：實際的短股（只決定比例）。"""
    a, b = float(xv), float(xv) + k  # a：直立的股、b：水平的股
    s = min(220 / b, 170 / a)
    x0, y0 = 50, 24
    A_ = (x0, y0)
    C_ = (x0, y0 + a * s)
    B_ = (x0 + b * s, y0 + a * s)
    r = 12
    return (SVG_HEAD.format(w=round(B_[0] + 40), h=round(C_[1] + 36))
            + f'<polygon points="{A_[0]},{A_[1]:.1f} {C_[0]},{C_[1]:.1f} {B_[0]:.1f},{B_[1]:.1f}" fill="#e8f1fd" stroke="{INK}" stroke-width="1.6"/>'
            + f'<polyline points="{C_[0]},{C_[1] - r:.1f} {C_[0] + r},{C_[1] - r:.1f} {C_[0] + r},{C_[1]:.1f}" fill="none" stroke="{INK}" stroke-width="1.2"/>'
            + f'<text x="{C_[0] - 10}" y="{(A_[1] + C_[1]) / 2 + 5:.1f}" text-anchor="end" font-style="italic">x</text>'
            + f'<text x="{(C_[0] + B_[0]) / 2:.1f}" y="{C_[1] + 22:.1f}" text-anchor="middle"><tspan font-style="italic">x</tspan>+{k}</text>'
            + f'<text x="{(A_[0] + B_[0]) / 2 + 12:.1f}" y="{(A_[1] + B_[1]) / 2 - 6:.1f}">{h}</text>'
            + '</svg>')


def svg_square(A, side, unit='公尺'):
    """正方形：邊長標 x，中間寫面積。"""
    s = 150
    x0, y0 = 40, 20
    return (SVG_HEAD.format(w=x0 + s + 50, h=y0 + s + 34)
            + f'<rect x="{x0}" y="{y0}" width="{s}" height="{s}" fill="#d4eedd" stroke="{INK}" stroke-width="1.6"/>'
            + f'<text x="{x0 + s / 2}" y="{y0 + s + 22}" text-anchor="middle" font-style="italic">x</text>'
            + f'<text x="{x0 + s + 8}" y="{y0 + s / 2 + 5}" font-style="italic">x</text>'
            + f'<text x="{x0 + s / 2}" y="{y0 + s / 2 + 5}" text-anchor="middle">{A} 平方{unit}</text>'
            + '</svg>')


__all__ = ['x', 'R', 'sqrt', 'rt', 'plain', 'rnd', 'approx', 'pt', 'eq_tex', 'lin', 'par', 'tidy', 'factor_tex', 'word', 'explain',
           'npick', 'nv', 'as_value', 'as_eq_choice', 'svg_roads', 'svg_frame', 'svg_pool_half', 'svg_squares', 'dec']
