r"""4-1(2) A×B＝0 與提公因式解一元二次方程式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-1b.py
範圍：4-1(1)（一元二次方程式的意義、代入檢驗）、先備 3-1 提公因式＋這一堂：
「如果 A×B＝0，則 A＝0 或 B＝0」、(ax＋b)(cx＋d)＝0 的解、提出公因式 x（例 2，含先移項）、
提出公因式 ax＋b（例 3）、缺常數項必有一解為 0、不能兩邊同除以含 x 的式子（Thinking）。
不用乘法公式、十字交乘解方程式（4-1(3)），也不用係數化簡、求另一解（4-1(4)）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g841lib', HERE / 'g8-4-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
pt, rt, eq_tex, npick, prod_tex, roots = L.pt, L.rt, L.eq_tex, L.npick, L.prod_tex, L.roots


def sol_opt(e, rs):
    """選項「x＝a 或 x＝b」：真假＝這組數剛好是 e＝0 的全部解。"""
    text = ' 或 '.join(f'$x={rt(r)}$' for r in rs)
    return (text, sorted(set(rs)) == roots(e))


def solve_steps(k_, l1, l2):
    """k(a x＋b)(c x＋d)＝0 的解法文字。"""
    (a1, b1), (a2, b2) = l1, l2
    r1, r2 = R(-b1, a1), R(-b2, a2)
    return rf'${L.lin(a1, b1)}=0$ 或 ${L.lin(a2, b2)}=0$，$x={rt(r1)}$ 或 $x={rt(r2)}$'


# ───────── 1. A×B＝0 → 解 ─────────
def zp_choice(l1, l2, wrong_sets):
    e = expand((l1[0] * x + l1[1]) * (l2[0] * x + l2[1]))
    rs = roots(e)
    opts = [sol_opt(e, rs)] + [sol_opt(e, w) for w in wrong_sets]
    return statement(rf'方程式 ${prod_tex(1, l1, l2)}=0$ 的解是？', opts,
                     r'如果 $A\times B=0$，則 $A=0$ 或 $B=0$：' + solve_steps(1, l1, l2) + '。')


# ───────── 2. (ax＋b)(cx＋d)＝0 的較小／較大解 ─────────
def zp_value(l1, l2, which, wrongs):
    e = expand((l1[0] * x + l1[1]) * (l2[0] * x + l2[1]))
    rs = roots(e)
    want = rs[0] if which == '小' else rs[-1]
    return value(rf'方程式 ${prod_tex(1, l1, l2)}=0$ 的兩個解中，較{which}的解是多少？', want, npick(want, wrongs),
                 solve_steps(1, l1, l2) + rf'，較{which}的是 ${rt(want)}$。')


# ───────── 3、10. 提出公因式 x：不為 0 的解 ─────────
def gcf_x(lhs, rhs, k_, a, b, wrongs, pre='', show=None):
    """lhs＝rhs 移項後＝k·x(a x＋b)。"""
    e = expand(lhs - rhs)
    tex = L.factor_check(e, k_, (1, 0), (a, b))
    want = R(-b, a)
    move = '' if rhs == 0 else (rf'展開、' if show else '') + rf'移項：${eq_tex(e)}$，'
    return value(rf'{pre}解方程式 ${show or eq_tex(lhs, rhs)}$，不為 $0$ 的解是多少？', want, npick(want, wrongs),
                 move + rf'提出公因式：${tex}=0$，$x=0$ 或 ${L.lin(a, b)}=0$，所以 $x=0$ 或 $x={rt(want)}$。')


# ───────── 4. x²＝kx（先移項，不能同除以 x） ─────────
def xsq(k_, a=1):
    e = a * x**2 - k_ * x
    rs = roots(e)
    other = R(k_, a)
    opts = [sol_opt(e, rs), sol_opt(e, [other]), sol_opt(e, [0, -other]), sol_opt(e, [-other])]
    return statement(rf'方程式 ${pt(a * x**2)}={pt(k_ * x)}$ 的解是？', opts,
                     rf'先移項：${eq_tex(e)}$，提出公因式：${prod_tex(1, (1, 0), (a, -k_))}=0$，$x=0$ 或 $x={rt(other)}$。'
                     r'不能兩邊同除以 $x$，否則會漏掉 $x=0$。')


# ───────── 5. 哪一個方程式必有一解為 0 ─────────
def has_zero(eqs):
    opts = [(f'${eq_tex(e)}$', L.is_root(e, 0)) for e in eqs]
    return statement('下列哪一個方程式一定有一個解是 $0$？', opts,
                     rf'${eq_tex(eqs[0])}$ 缺常數項，可以提出公因式 $x$，所以必有一個解是 $0$。其他三個代入 $x=0$，左式都不是 $0$。')


# ───────── 6、9. 提公因式 ax＋b ─────────
def gcf_lin(p, q, l, which, wrongs, sign=1):
    """p·x·(l) ＝ q·(l) 型（例 3）：寫成 (l)(p x − q)＝0。sign＝−1 時是 (x＋p)(l)＝−q(l)（隨堂型）。"""
    a, b = l
    if sign == 1:
        lhs, rhs = p * x * (a * x + b), q * (a * x + b)
        ltx, rtx = rf'{p}x{L.par(a, b)}', rf'{q}{L.par(a, b)}'
        other = (p, -q)
    else:
        lhs, rhs = (x + p) * (a * x + b), -q * (a * x + b)
        ltx, rtx = rf'{L.par(1, p)}{L.par(a, b)}', rf'-{q}{L.par(a, b)}'
        other = (1, p + q)
    e = expand(lhs - rhs)
    tex = L.factor_check(e, 1, (a, b), other)
    rs = roots(e)
    want = rs[0] if which == '小' else rs[-1]
    return value(rf'解方程式 ${ltx}={rtx}$，較{which}的解是多少？', want, npick(want, wrongs),
                 rf'移項後提出公因式 ${L.lin(a, b)}$：${tex}=0$，' + solve_steps(1, (a, b), other) + rf'，較{which}的是 ${rt(want)}$。不能兩邊同除以 ${L.lin(a, b)}$。')


# ───────── 7. 同除漏根 ─────────
def divide_trap(name, a, k_):
    other = R(k_, a)
    opts = [(rf'漏了 $x=0$ 這個解', True), (rf'$x={rt(other)}$ 不是解', False), ('答案正確，沒有漏解', False), (rf'應該是 $x={rt(-other)}$', False)]
    return statement(rf'{name}解 ${pt(a * x**2)}={pt(k_ * x)}$ 時，兩邊同除以 $x$，得到 $x={rt(other)}$。下列敘述何者正確？', opts,
                     rf'$x=0$ 代入：兩邊都是 $0$，也是解。同除以 $x$ 時沒有考慮 $x=0$ 的情形。正確作法：移項 ${eq_tex(a * x**2 - k_ * x)}$，${prod_tex(1, (1, 0), (a, -k_))}=0$，$x=0$ 或 $x={rt(other)}$。')


# ───────── 8. A×B＝0 的意義 ─────────
def meaning(l1, l2):
    A_, B_ = L.lin(*l1), L.lin(*l2)
    opts = [(f'${A_}=0$ 或 ${B_}=0$', True), (f'${A_}=0$ 而且 ${B_}=0$', False), (f'${A_}={B_}$', False), (f'${A_}=1$ 或 ${B_}=1$', False)]
    r1, r2 = R(-l1[1], l1[0]), R(-l2[1], l2[0])
    return statement(rf'若 ${prod_tex(1, l1, l2)}=0$，下列敘述何者一定正確？', opts,
                     rf'兩數相乘等於 $0$，至少有一個是 $0$（兩個不為 $0$ 的數相乘不可能是 $0$），所以 ${A_}=0$ 或 ${B_}=0$。兩個不必同時為 $0$：$x={rt(r1)}$ 時只有 ${A_}=0$，$x={rt(r2)}$ 時只有 ${B_}=0$。')


SLOTS = [
    slot(1, 'A×B＝0：寫出解', [
        zp_choice((1, 1), (1, -10), [[1, -10], [-1, -10], [-11]]),
        zp_choice((1, -4), (1, -6), [[-4, -6], [-4, 6], [24]]),
        zp_choice((1, 7), (1, -2), [[-7, -2], [7, -2], [-14]]),
    ]),
    slot(2, '(ax＋b)(cx＋d)＝0 的解', [
        zp_value((2, -3), (1, 4), '大', [-R(3, 2), R(2, 3), 4]),
        zp_value((3, 1), (1, -2), '小', [R(1, 3), -3, -2]),
        zp_value((4, -1), (2, 5), '小', [R(5, 2), -2, R(1, 4)]),
    ]),
    slot(3, '提出公因式 x 解方程式', [
        gcf_x(3 * x**2 - 21 * x, 0, 3, 1, -7, [-7, R(1, 7), 21]),
        gcf_x(5 * x**2 + 2 * x, 0, 1, 5, 2, [R(2, 5), -R(5, 2), -2]),
        gcf_x(4 * x**2 - 14 * x, 0, 2, 2, -7, [-R(7, 2), R(2, 7), 14]),
    ]),
    slot(4, '先移項再提公因式', [xsq(5), xsq(-7), xsq(11, 2)]),
    slot(5, '找出有解 0 的方程式', [
        has_zero([x**2 - 9 * x, x**2 - 9, (x - 9) * (x + 1), x**2 - 9 * x + 8]),
        has_zero([3 * x**2 + 10 * x, 3 * x**2 + 10, (3 * x + 1) * (x + 10), 3 * x**2 + 10 * x - 1]),
        has_zero([2 * x**2 - x, 2 * x**2 - 1, (2 * x - 1) * (x - 1), 2 * x**2 - x + 2]),
    ]),
    slot(6, '提公因式 ax＋b 解方程式', [
        gcf_lin(3, 4, (2, -1), '小', [R(4, 3), -R(1, 2), 2]),
        gcf_lin(2, 5, (3, 1), '大', [-R(1, 3), R(2, 5), 3]),
        gcf_lin(4, 3, (5, -2), '大', [R(2, 5), -R(3, 4), R(5, 2)]),
    ]),
    slot(7, '檢查同除的步驟', [divide_trap('小明', 1, 6), divide_trap('小華', 1, -9), divide_trap('小美', 3, 7)]),
    slot(8, '兩個因式的關係', [meaning((2, -1), (1, 5)), meaning((1, 5), (3, -2)), meaning((4, 1), (1, -6))]),
    slot(9, '(x＋p)(ax＋b)＝−q(ax＋b)', [
        gcf_lin(-3, 2, (4, -1), '大', [R(1, 4), 3, 5], sign=-1),
        gcf_lin(-6, 4, (3, 2), '大', [-R(2, 3), 6, 10], sign=-1),
        gcf_lin(-5, 4, (2, -3), '小', [R(3, 2), 5, -1], sign=-1),
    ]),
    slot(10, '先整理再提公因式', [
        gcf_x(x * (x + 5), 2 * x, 1, 1, 3, [2, -5, 3], show='x(x+5)=2x'),
        gcf_x(x * (2 * x - 1), 3 * x, 2, 1, -2, [3, R(1, 2), -2], show='x(2x-1)=3x'),
        gcf_x(x * (x - 4), -10 * x, 1, 1, 6, [-10, 4, 6], show='x(x-4)=-10x'),
    ]),
]

if __name__ == '__main__':
    export('g8-4-1b', '4-1 因式分解法解一元二次方程式（2）A×B＝0 與提公因式 課後檢核',
           '依課本 4-1 p.150–152（A×B＝0 的性質、例 2、例 3、Thinking 與隨堂）自編換數字題', SLOTS)
