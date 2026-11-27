r"""4-1(4) 係數化簡、求另一解與綜合練習：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-1d.py
範圍：4-1(1)～(3) 全部＋這一堂：先用等量公理化簡係數（同乘去分母、同除公因數，例 6）、
已知一解求未知係數再求另一解（例 7、自我評量第 3 題）、自我評量的綜合題、會考觀測站的題型（已知兩解求係數、
選出兩根）。p.157 補給站「代換法」是教師視班級情況補充，不放進題庫。不用 4-2 的配方法、公式解。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, latex, solve, symbols  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g841lib', HERE / 'g8-4-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, m, n = L.x, L.m, L.n
a_, b_ = symbols('a b')
R = Rational
pt, rt, eq_tex, npick, prod_tex, roots = L.pt, L.rt, L.eq_tex, L.npick, L.prod_tex, L.roots


def pick(rs, which):
    return rs[0] if which == '小' else rs[-1]


def two(rs):
    return rf'$x={rt(rs[0])}$ 或 $x={rt(rs[-1])}$'


def fac_tex(e):
    """e（整係數、有理根）分解的 LaTeX，並核對。"""
    rs = roots(e)
    lead = expand(e).coeff(x, 2)
    lins = []
    for r in rs if len(rs) == 2 else rs * 2:
        lins.append((r.q, -r.p))
    k_ = lead / (lins[0][0] * lins[1][0])
    assert k_.is_integer
    return L.factor_check(e, int(k_), *lins)


# ───────── 1、2. 係數化簡後解 ─────────
def scale(e, c, which, wrongs, how):
    """e＝0（係數可能有分數），兩邊同乘（或同除）c 後整理成整係數。"""
    e2 = expand(e * c)
    assert all(t.is_integer for t in [e2.coeff(x, d) for d in range(3)])
    rs = roots(e)
    want = pick(rs, which)
    word = f'同乘以 ${c}$' if c >= 1 else f'同除以 ${rt(1 / c)}$'
    return value(rf'解方程式 ${eq_tex(e)}$，較{which}的解是多少？', want, npick(want, wrongs),
                 rf'{how}：等號的左右兩邊{word}，得 ${eq_tex(e2)}$；${fac_tex(e2)}=0$，{two(rs)}，較{which}的是 ${rt(want)}$。')


# ───────── 3. 化簡後的方程式 ─────────
def equivalent(e, c, wrong_polys):
    e2 = expand(e * c)
    opts = [(f'${eq_tex(e2)}$', True)] + [(f'${eq_tex(w)}$', expand(w - e2) == 0) for w in wrong_polys]
    word = f'同乘以 ${c}$' if c >= 1 else f'同除以 ${rt(1 / c)}$'
    return statement(rf'方程式 ${eq_tex(e)}$ 等號的左右兩邊{word}，會得到哪一個方程式？', opts,
                     rf'每一項都要{word[:2]} ${rt(c) if c >= 1 else rt(1 / c)}$（常數項和右邊的 $0$ 也是）：${eq_tex(e2)}$。等量公理：解不會改變。')


# ───────── 4. 已知一解，求另一解（例 7） ─────────
def other_root(template, ttex, v, wrongs):
    mv = solve(template.subs(x, v), m)
    assert len(mv) == 1
    e = expand(template.subs(m, mv[0]))
    rs = roots(e)
    assert v in rs and len(rs) == 2
    want = [r for r in rs if r != v][0]
    return value(rf'若 $x={rt(v)}$ 為一元二次方程式 ${ttex}=0$ 的一個解，此方程式的另外一個解是多少？', want, npick(want, wrongs),
                 rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，$m={rt(mv[0])}$。方程式為 ${eq_tex(e)}$，${fac_tex(e)}=0$，{two(rs)}，另外一個解是 ${rt(want)}$。')


# ───────── 5. 已知一解求 m（m 出現在好幾項） ─────────
def find_m(template, ttex, v, wrongs):
    sub = expand(template.subs(x, v))
    mv = solve(sub, m)
    assert len(mv) == 1
    e = expand(template.subs(m, mv[0]))
    assert L.degree2(e)
    return value(rf'若 $x={rt(v)}$ 為一元二次方程式 ${ttex}=0$ 的一個解，求 $m$ 的值。', mv[0], npick(mv[0], wrongs),
                 rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，整理得 ${latex(sub)}=0$，$m={rt(mv[0])}$（此時方程式是 ${eq_tex(e)}$，二次項係數不是 $0$）。')


# ───────── 6. 已知兩解，求係數 ─────────
def from_roots(r, s, lead, ask, wrongs):
    """lead x² ＋ m x ＋ n ＝ 0 的兩解是 r、s。"""
    e = expand(lead * (x - r) * (x - s))
    want = e.coeff(x, 1) if ask == 'm' else e.coeff(x, 0)
    assert want.is_integer
    lt = '' if lead == 1 else str(lead)
    sol = solve([(lead * x**2 + m * x + n).subs(x, r), (lead * x**2 + m * x + n).subs(x, s)], [m, n], dict=True)
    assert sol[0][{'m': m, 'n': n}[ask]] == want
    return value(rf'若 $x={rt(r)}$ 與 $x={rt(s)}$ 是一元二次方程式 ${lt}x^2+mx+n=0$ 的兩個解，求 ${ask}$ 的值。', want, npick(want, wrongs),
                 rf'兩個解是 ${rt(r)}$、${rt(s)}$，方程式可以寫成 ${fac_tex(e)}=0$，展開得 ${eq_tex(e)}$，所以 $m={rt(e.coeff(x, 1))}$、$n={rt(e.coeff(x, 0))}$。'
                 rf'（也可以把兩個解分別代入，解聯立方程式。）')


# ───────── 7. 選出兩根 ─────────
def pick_roots(e):
    rs = roots(e)
    p, q = rs
    sets = [[p, q], [-p, -q], [p, -q], [-p, q]]
    opts = [(f'${rt(u)}$、${rt(w)}$', sorted([u, w]) == rs) for u, w in sets]
    return statement(rf'下列哪一組是方程式 ${eq_tex(e)}$ 的兩根？', opts,
                     rf'十字交乘：${fac_tex(e)}=0$，{two(rs)}。正負號容易弄反，可以代入檢驗。')


# ───────── 8. 解代入求式子的值 ─────────
def root_value(e, target, ttex, wrongs, how):
    """a 是 e＝0 的一個解（不必求出 a），求 target(a)。"""
    a = symbols('a')
    want = None
    for r in solve(e, x):
        v = expand(target.subs(x, r))
        want = v if want is None else want
        assert expand(v - want) == 0, '每一個解代入的值都要一樣'
    return value(rf'若 $a$ 是方程式 ${eq_tex(e)}$ 的一個解，求 ${ttex}$ 的值。', want, npick(want, wrongs),
                 rf'$a$ 是解，代入方程式：${how.replace("，", "$，$")}$。所以 ${ttex}={rt(want)}$。（不必真的求出 $a$。）')


# ───────── 9. 平方差（係數不為 1） ─────────
def diff_sq(p, q, s, which, wrongs):
    """(p x ＋ q)² － s² ＝ 0。"""
    e = expand((p * x + q)**2 - s**2)
    rs = roots(e)
    want = pick(rs, which)
    inner = L.lin(p, q)
    return value(rf'解方程式 $({inner})^2-{s**2}=0$，較{which}的解是多少？', want, npick(want, wrongs),
                 rf'$({inner})^2-{s}^2=[({inner})+{s}][({inner})-{s}]=({L.lin(p, q + s)})({L.lin(p, q - s)})=0$，{two(rs)}，較{which}的是 ${rt(want)}$。')


# ───────── 10. 代入後求係數的組合 ─────────
def combo(template, ttex, v, target, ttarget, wrongs):
    sub = expand(template.subs(x, v))
    # sub＝0 是關於 a、b 的一次式：target 必須能由它直接決定
    k_ = sub.coeff(a_) / target.coeff(a_) if target.coeff(a_) else sub.coeff(b_) / target.coeff(b_)
    rest = expand(sub - k_ * target)
    assert rest.is_number
    want = -rest / k_
    return value(rf'若 $x={rt(v)}$ 是方程式 ${ttex}=0$ 的一個解，求 ${ttarget}$ 的值。', want, npick(want, wrongs),
                 rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，即 ${latex(sub)}=0$，所以 ${ttarget}={rt(want)}$。')


SLOTS = [
    slot(1, '係數有分數：兩邊同乘', [
        scale(R(1, 2) * x**2 + R(1, 2) * x - 15, 2, '大', [-5, 6, 15], '係數有分數'),
        scale(R(1, 4) * x**2 + R(7, 4) * x + 3, 4, '小', [4, -3, -12], '係數有分數'),
        scale(R(2, 3) * x**2 - R(1, 3) * x - 1, 3, '大', [-R(3, 2), -1, R(2, 3)], '係數有分數'),
    ]),
    slot(2, '係數有公因數：兩邊同除', [
        scale(3 * x**2 + 3 * x - 18, R(1, 3), '小', [3, -2, -6], '三項都是 $3$ 的倍數'),
        scale(5 * x**2 - 45 * x + 90, R(1, 5), '小', [6, -3, 18], '三項都是 $5$ 的倍數'),
        scale(3 * x**2 - 27 * x + 42, R(1, 3), '大', [2, -7, 14], '三項都是 $3$ 的倍數'),
    ]),
    slot(3, '化簡係數後的方程式', [
        equivalent(R(1, 2) * x**2 + R(1, 3) * x - 1, 6, [3 * x**2 + 2 * x - 1, x**2 + x - 6, 6 * x**2 + 2 * x - 6]),
        equivalent(9 * x**2 + 9 * x - 36, R(1, 9), [x**2 + x - 36, x**2 + 9 * x - 4, 9 * x**2 + x - 4]),
        equivalent(R(3, 4) * x**2 - R(1, 2) * x - 1, 4, [3 * x**2 - 2 * x - 1, 3 * x**2 - x - 4, 3 * x**2 - 2 * x + 4]),
    ]),
    slot(4, '已知一解，求另一解', [
        other_root(x**2 - x + m, 'x^2-x+m', 10, [9, -10, 90]),
        other_root(x**2 - 5 * x + m, 'x^2-5x+m', -2, [-7, 2, 14]),
        other_root(2 * x**2 + x + m, '2x^2+x+m', 1, [R(3, 2), -3, 3]),
    ]),
    slot(5, '已知一解，求 m（m 在好幾項）', [
        find_m(x**2 + (m + 1) * x - 2 * m, 'x^2+(m+1)x-2m', 3, [12, -6, 6]),
        find_m(2 * x**2 + (m - 1) * x - m, '2x^2+(m-1)x-m', 2, [6, -2, 2]),
        find_m(m * x**2 - 5 * x + (m - 1), 'mx^2-5x+(m-1)', 1, [-3, 2, 6]),
    ]),
    slot(6, '已知兩解，求係數', [
        from_roots(-3, 8, 1, 'm', [5, -24, 24]),
        from_roots(2, -6, 1, 'n', [12, 4, -4]),
        from_roots(R(1, 2), -4, 2, 'm', [-7, -4, 4]),
    ]),
    slot(7, '選出方程式的兩根', [pick_roots(12 * x**2 - 8 * x - 15), pick_roots(10 * x**2 - x - 3), pick_roots(6 * x**2 + 5 * x - 4)]),
    slot(8, '解代入方程式求值', [
        root_value(x**2 - 3 * x - 1, x**2 - 3 * x + 5, 'a^2-3a+5', [5, 4, -6], r'a^2-3a-1=0，a^2-3a=1'),
        root_value(2 * x**2 + x - 4, 2 * x**2 + x + 1, '2a^2+a+1', [1, -3, 4], r'2a^2+a-4=0，2a^2+a=4'),
        root_value(x**2 - 5 * x + 2, x**2 - 5 * x, 'a^2-5a', [2, 5, 0], r'a^2-5a+2=0，a^2-5a=-2'),
    ]),
    slot(9, '平方差：(px＋q)²－s²＝0', [
        diff_sq(2, -5, 1, '大', [2, -3, 5]),
        diff_sq(3, 1, 4, '小', [1, R(5, 3), -5]),
        diff_sq(2, 5, 3, '大', [-4, 1, 4]),
    ]),
    slot(10, '代入求係數的組合', [
        combo(a_ * x**2 + b_ * x - 3, 'ax^2+bx-3', 1, a_ + b_, 'a+b', [-3, 0, 2]),
        combo(a_ * x**2 + b_ * x + 5, 'ax^2+bx+5', -1, a_ - b_, 'a-b', [5, -4, 4]),
        combo(x**2 + a_ * x + b_, 'x^2+ax+b', 2, 2 * a_ + b_, '2a+b', [4, 2, -2]),
    ]),
]

if __name__ == '__main__':
    export('g8-4-1d', '4-1 因式分解法解一元二次方程式（4）係數化簡、求另一解與綜合 課後檢核',
           '依課本 4-1 p.155–160（例 6、例 7、隨堂與自我評量）、備課用書會考觀測站題型自編換數字題', SLOTS)
