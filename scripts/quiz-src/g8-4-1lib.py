r"""八上 4-1 因式分解法解一元二次方程式：題庫共用工具（課後檢核、魔王戰、回家作業共用）。

所有方程式由同一組係數產生；解用 SymPy 的 solve 算出（不手算），選項真假也由 SymPy 判斷。
    eq_tex(x**2 - 3*x, 0)      → 'x^2-3x=0'
    roots(x**2 - 3*x)          → [0, 3]
    rt(Rational(-1, 3))        → '-\dfrac{1}{3}'
    plain(Rational(-1, 3))     → '-1/3'（numeric 題的標準答案）
載入方式（檔名有連字號）：lib = load('g8-4-1lib')，見各產生器開頭。
"""
import importlib.util
import sys
from pathlib import Path

from sympy import Poly, Rational, Symbol, expand, factor_list, nsimplify, solve, symbols

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fac import pt as _pt  # noqa: E402
from quizlib import raw  # noqa: E402

x, m, n, k, A = symbols('x m n k A')
R = Rational


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ───────── LaTeX ─────────
def rt(v):
    r"""有理數的 LaTeX：-\dfrac{1}{3}、5。"""
    v = nsimplify(v)
    if v.q == 1:
        return str(v.p)
    return ('-' if v < 0 else '') + rf'\dfrac{{{abs(v.p)}}}{{{v.q}}}'


def plain(v):
    """numeric 題的標準答案字串：-1/3、5。"""
    v = nsimplify(v)
    return str(v.p) if v.q == 1 else f'{v.p}/{v.q}'


def pr(v):
    """代入時的寫法：負數或分數加括號。"""
    v = nsimplify(v)
    return f'({rt(v)})' if v < 0 or v.q != 1 else rt(v)


def pt(e):
    r"""整係數多項式（x）依降冪寫；有分數係數時逐項寫成 \dfrac。"""
    e = expand(e)
    p = Poly(e, x)
    if all(c.q == 1 for c in p.all_coeffs()):
        return _pt(e)
    out = ''
    for (d,), c in sorted(p.terms(), key=lambda t: -t[0][0]):
        mono = '' if d == 0 else ('x' if d == 1 else f'x^{d}')
        a = abs(c)
        if mono and a == 1:
            body = mono
        elif a.q == 1:
            body = f'{a.p}{mono}'
        else:
            body = rf'\dfrac{{{a.p}}}{{{a.q}}}{mono}'
        out += ('-' if c < 0 else ('+' if out else '')) + body
    return out or '0'


def eq_tex(lhs, rhs=0):
    """一般方程式的 LaTeX（兩邊都是多項式）。"""
    return f'{pt(lhs)}={pt(rhs)}'


def lin(a, b, v='x'):
    """一次式 ax＋b（a、b 整數）。"""
    if a == 0:
        return str(b)
    head = ('' if a == 1 else '-' if a == -1 else str(a)) + v
    return head if b == 0 else head + (f'+{b}' if b > 0 else f'-{-b}')


def par(a, b, v='x'):
    return f'({lin(a, b, v)})'


def prod_tex(k_, *lins):
    """k·∏(a x＋b) 的 LaTeX；兩個因式相同時寫平方。"""
    head = '' if k_ == 1 else '-' if k_ == -1 else str(k_)
    if len(lins) == 2 and lins[0] == lins[1]:
        return f'{head}{par(*lins[0])}^2'
    return head + ''.join(par(a, b) if (a, b) != (1, 0) else 'x' for a, b in lins)


# ───────── 解 ─────────
def roots(e):
    """一元二次（或一次）方程式 e＝0 的實數解（由小到大，重根只列一次）。"""
    sol = solve(expand(e), x)
    assert all(s.is_rational for s in sol), f'{e} 的解不是有理數：{sol}'
    return sorted(set(nsimplify(s) for s in sol))


def degree2(lhs, rhs=0):
    """移項整理後是否為一元二次方程式（只含 x、最高次數 2）。"""
    e = expand(lhs - rhs)
    if e.free_symbols - {x}:
        return False
    if e == 0 or e.is_number:
        return False
    return Poly(e, x).degree() == 2


def sol_tex(rs):
    """解的寫法：x=a 或 x=b；重根寫 x=a（重根）。"""
    if len(rs) == 1:
        return rf'$x={rt(rs[0])}$（重根）'
    return ' 或 '.join(f'$x={rt(r)}$' for r in rs)


def same_set(e, rs):
    return roots(e) == sorted(nsimplify(r) for r in set(rs))


def is_root(e, v):
    return expand(e).subs(x, v) == 0


# ───────── 選項 ─────────
def nv(v):
    """數字選項（值, LaTeX）。"""
    v = nsimplify(v)
    return raw(f'${rt(v)}$', v)


def npick(correct, cands):
    """正確的數＋依序取 3 個不同的錯誤數（常見錯法排前面）。"""
    correct = nsimplify(correct)
    out, seen = [nv(correct)], [correct]
    for c in cands:
        c = nsimplify(c)
        if c not in seen:
            out.append(nv(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def factor_check(e, k_, *lins):
    """核對 e ＝ k∏(a x＋b)。"""
    f = k_
    for a, b in lins:
        f *= a * x + b
    assert expand(e - f) == 0, f'{e} ≠ {prod_tex(k_, *lins)}'
    return prod_tex(k_, *lins)


def integer_factorable(e):
    _, fl = factor_list(expand(e))
    return all(f.as_poly(x).degree() <= 1 for f, _ in fl)


def svg_rect(w_label, h_label, area_label, ratio=1.6):
    """長方形示意圖（長、寬寫在邊上，面積寫在中間）。純 SVG，比例 ratio＝長／寬（照題目的數字）。"""
    W = 260
    Hh = max(70, min(170, W / ratio))
    x0, y0 = 60, 20
    Hh = round(Hh)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x0 + W + 40} {y0 + Hh + 50}" width="{x0 + W + 40}" height="{y0 + Hh + 50}" font-family="Times New Roman, serif" font-size="18">'
            f'<rect x="{x0}" y="{y0}" width="{W}" height="{Hh:.0f}" fill="#e8f1fd" stroke="#1f2a56" stroke-width="2"/>'
            f'<text x="{x0 + W / 2}" y="{y0 + Hh + 32:.0f}" text-anchor="middle" font-style="italic">{w_label}</text>'
            f'<text x="{x0 - 10}" y="{y0 + Hh / 2 + 6:.0f}" text-anchor="end" font-style="italic">{h_label}</text>'
            f'<text x="{x0 + W / 2}" y="{y0 + Hh / 2 + 6:.0f}" text-anchor="middle">{area_label}</text></svg>')


def plug_tex(tex, v):
    r"""把 LaTeX 式子裡的 x 換成 (v)：3x^2+nx → 3\times 2^2+n\times 2。"""
    import re
    V = pr(v)
    t = re.sub(r'([0-9a-wyz\)])x', lambda mm: mm.group(1) + r'\times ' + V, tex)
    return t.replace('x', V)
