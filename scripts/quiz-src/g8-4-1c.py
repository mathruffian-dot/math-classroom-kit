r"""4-1(3) 用乘法公式與十字交乘法解一元二次方程式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-1c.py
範圍：4-1(1)(2)、先備 1-1 乘法公式、3-1、3-2（提公因式、乘法公式、十字交乘法因式分解）＋這一堂：
平方差 (x＋a)²－b²＝0（例 4(1)）、完全平方 → 重根（例 4(2)）、十字交乘法解方程式（例 5(1)）、
右邊不是 0 先展開、移項合併（例 5(2)）。
不用係數化簡（同乘、同除整個方程式）、求另一解（4-1(4)），也不用 4-2 的平方根解法（題目都用因式分解解）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Poly, Rational, discriminant, expand  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g841lib', HERE / 'g8-4-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
pt, rt, eq_tex, npick, prod_tex, roots = L.pt, L.rt, L.eq_tex, L.npick, L.prod_tex, L.roots


def pick(rs, which):
    return rs[0] if which == '小' else rs[-1]


def ask(which):
    return '的解' if which == '重' else f'較{which}的解'


def two(rs):
    return rf'$x={rt(rs[0])}$ 或 $x={rt(rs[-1])}$'


# ───────── 1. 平方差 (x＋a)²－b²＝0 ─────────
def diff_sq(a, b, which, wrongs):
    e = expand((x + a)**2 - b**2)
    l1, l2 = (1, a + b), (1, a - b)
    tex = L.factor_check(e, 1, l1, l2)
    rs = roots(e)
    want = pick(rs, which)
    return value(rf'解方程式 $(x{a:+d})^2-{b}^2=0$，{ask(which)}是多少？', want, npick(want, wrongs),
                 rf'平方差公式 $a^2-b^2=(a+b)(a-b)$：$[(x{a:+d})+{b}][(x{a:+d})-{b}]=0$，${tex}=0$，{two(rs)}，{ask(which)}是 ${rt(want)}$。')


# ───────── 2. a²x²－b²＝0 ─────────
def diff_sq2(p, q, wrongs):
    e = p**2 * x**2 - q**2
    tex = L.factor_check(e, 1, (p, q), (p, -q))
    want = R(q, p)
    return value(rf'解方程式 ${eq_tex(e)}$，正的解是多少？', want, npick(want, wrongs),
                 rf'${pt(e)}=({p}x)^2-{q}^2={tex}=0$，$x=-{rt(want)}$ 或 $x={rt(want)}$，正的解是 ${rt(want)}$。')


# ───────── 3. 完全平方 → 重根 ─────────
def perfect(p, q, wrongs):
    e = expand((p * x + q)**2)
    tex = L.factor_check(e, 1, (p, q), (p, q))
    rs = roots(e)
    assert len(rs) == 1
    want = rs[0]
    a_ = f'{p}x' if p != 1 else 'x'
    return value(rf'解方程式 ${eq_tex(e)}$，解是多少？', want, npick(want, wrongs),
                 rf'${pt(e)}=({a_})^2{"+" if q > 0 else "-"}2\cdot {a_}\cdot {abs(q)}+{abs(q)}^2={tex}=0$，所以 $x={rt(want)}$（重根）。')


# ───────── 4. 哪一個有重根 ─────────
def which_double(eqs):
    opts = [(f'${eq_tex(e)}$', discriminant(Poly(e, x)) == 0) for e in eqs]
    e0 = eqs[0]
    rs = roots(e0)
    return statement('下列哪一個方程式的兩個解相等（重根）？', opts,
                     rf'${eq_tex(e0)}$ 的左式是完全平方式，分解成兩個相同的一次式，$x={rt(rs[0])}$（重根）。其他三個都有兩個不同的解。')


# ───────── 5、6. 十字交乘 ─────────
def cross(l1, l2, which, wrongs, k_=1):
    e = expand(k_ * (l1[0] * x + l1[1]) * (l2[0] * x + l2[1]))
    tex = L.factor_check(e, k_, l1, l2)
    rs = roots(e)
    want = pick(rs, which)
    return value(rf'解方程式 ${eq_tex(e)}$，{ask(which)}是多少？', want, npick(want, wrongs),
                 rf'十字交乘：${tex}=0$，${L.lin(*l1)}=0$ 或 ${L.lin(*l2)}=0$，{two(rs)}，{ask(which)}是 ${rt(want)}$。')


# ───────── 7. 右邊不是 0：先展開移項 ─────────
def tidy_first(l1, l2, kk, wrong_polys):
    lhs = (x + l1) * (x + l2)
    e = expand(lhs - kk)
    show = rf'{L.par(1, l1)}{L.par(1, l2)}={kk}'
    opts = [(f'${eq_tex(e)}$', True), (rf'${L.lin(1, l1)}={kk}$ 或 ${L.lin(1, l2)}={kk}$', False)]
    opts += [(f'${eq_tex(w)}$', expand(w - e) == 0) for w in wrong_polys]
    return statement(rf'解方程式 ${show}$ 時，先展開、移項合併，會整理成哪一個方程式？', opts,
                     rf'展開：${pt(lhs)}={kk}$，把 ${kk}$ 移到左邊：${eq_tex(e)}$。右邊不是 $0$，不能直接令每個因式等於 ${kk}$。')


# ───────── 8. (x＋p)(x＋q)＝k ─────────
def prod_k(p, q, kk, which, wrongs):
    lhs = (x + p) * (x + q)
    e = expand(lhs - kk)
    rs = roots(e)
    want = pick(rs, which)
    fl = [(1, -r) for r in rs] if len(rs) == 2 else None
    tex = L.factor_check(e, 1, *fl)
    return value(rf'解方程式 ${L.par(1, p)}{L.par(1, q)}={kk}$，{ask(which)}是多少？', want, npick(want, wrongs),
                 rf'展開：${pt(lhs)}={kk}$；移項合併：${eq_tex(e)}$；十字交乘：${tex}=0$，{two(rs)}，{ask(which)}是 ${rt(want)}$。')


# ───────── 9. 哪一個方程式的解是 r、s ─────────
def which_has(r, s, eqs):
    opts = [(f'${eq_tex(e)}$', L.is_root(e, r) and L.is_root(e, s)) for e in eqs]
    return statement(rf'下列哪一個方程式的兩個解是 $x={rt(r)}$ 和 $x={rt(s)}$？', opts,
                     rf'${eq_tex(eqs[0])}$ 分解成 ${L.factor_check(eqs[0], int(expand(eqs[0]).coeff(x, 2) / (R(r).q * R(s).q)), (R(r).q, -R(r).p), (R(s).q, -R(s).p))}=0$，解是 $x={rt(r)}$ 或 $x={rt(s)}$。也可以把兩個數分別代入檢驗。')


# ───────── 10. 常見錯誤：右邊不是 0 就令因式等於右邊 ─────────
def wrong_way(name, p, q, kk):
    e = expand((x + p) * (x + q) - kk)
    rs = roots(e)
    bad = [kk - p, kk - q]
    zero = sorted([-p, -q])
    assert sorted(bad) != rs and zero != rs
    assert not any(L.is_root(e, b) for b in bad), '誤解的數不能剛好是解（會讓學生誤會）'
    opts = [(rf'不對，要先展開、移項讓右邊是 $0$，解是 {two(rs)}', True),
            (rf'對，解是 $x={rt(bad[0])}$ 或 $x={rt(bad[1])}$', False),
            (rf'不對，解是 $x={rt(zero[0])}$ 或 $x={rt(zero[1])}$', False),
            (rf'不對，只有 $x={rt(bad[0])}$ 這一個解', False)]
    return statement(rf'{name}解 ${L.par(1, p)}{L.par(1, q)}={kk}$：令 ${L.lin(1, p)}={kk}$ 或 ${L.lin(1, q)}={kk}$，得 $x={rt(bad[0])}$ 或 $x={rt(bad[1])}$。這樣做對嗎？',
                     opts,
                     rf'「$A\times B=0$，則 $A=0$ 或 $B=0$」只在右邊是 $0$ 時成立。代入檢驗：$x={rt(bad[0])}$ 時左式是 ${rt(((x + p) * (x + q)).subs(x, bad[0]))}$，不是 ${kk}$。'
                     rf'正確作法：${eq_tex(e)}$，${prod_tex(1, *[(1, -r) for r in rs])}=0$，{two(rs)}。')


SLOTS = [
    slot(1, '平方差：(x＋a)²－b²＝0', [diff_sq(3, 8, '大', [-11, 11, -5]), diff_sq(-2, 3, '小', [5, 1, -5]), diff_sq(4, 1, '大', [-5, 3, 5])]),
    slot(2, '平方差：a²x²－b²＝0', [diff_sq2(2, 3, [R(9, 4), R(2, 3), 3]), diff_sq2(5, 1, [R(1, 25), 5, 1]), diff_sq2(3, 4, [R(16, 9), R(3, 4), 4])]),
    slot(3, '完全平方式：重根', [perfect(1, 5, [5, 25, -10]), perfect(3, -1, [-R(1, 3), 3, 1]), perfect(2, 3, [R(3, 2), -R(2, 3), -3])]),
    slot(4, '判斷重根', [
        which_double([x**2 - 14 * x + 49, x**2 - 49, x**2 - 14 * x + 48, x**2 + 14 * x + 48]),
        which_double([4 * x**2 + 4 * x + 1, 4 * x**2 - 1, 4 * x**2 + 5 * x + 1, 4 * x**2 + 4 * x]),
        which_double([x**2 + 16 * x + 64, x**2 - 64, x**2 + 16 * x + 63, x**2 + 16 * x]),
    ]),
    slot(5, '十字交乘（二次項係數為 1）', [
        cross((1, 8), (1, -3), '小', [8, -3, 3]),
        cross((1, -4), (1, -5), '小', [5, -5, -4]),
        cross((1, 7), (1, -6), '小', [6, 7, -6]),
    ]),
    slot(6, '十字交乘（二次項係數不為 1）', [
        cross((2, 1), (1, -4), '大', [-R(1, 2), -4, R(1, 2)]),
        cross((3, -4), (1, -2), '小', [2, R(3, 4), -R(4, 3)]),
        cross((3, -2), (2, 1), '大', [-R(1, 2), R(3, 2), R(1, 2)]),
    ]),
    slot(7, '右邊不是 0：先展開移項', [
        tidy_first(3, -1, 5, [x**2 + 2 * x - 3, x**2 + 2 * x + 2]),
        tidy_first(-2, -4, 3, [x**2 - 6 * x + 8, x**2 - 6 * x + 11]),
        tidy_first(5, -2, 4, [x**2 + 3 * x - 10, x**2 + 3 * x - 6]),
    ]),
    slot(8, '(x＋p)(x＋q)＝k 的解', [
        prod_k(1, -3, 32, '大', [35, 31, -5]),
        prod_k(-2, 5, 8, '小', [10, 3, 6]),
        prod_k(4, -1, 6, '大', [-5, 7, 5]),
    ]),
    slot(9, '已知兩解，找方程式', [
        which_has(2, -9, [x**2 + 7 * x - 18, x**2 - 7 * x - 18, x**2 - 11 * x + 18, x**2 + 11 * x + 18]),
        which_has(-3, 7, [x**2 - 4 * x - 21, x**2 + 4 * x - 21, x**2 - 10 * x + 21, x**2 + 10 * x + 21]),
        which_has(4, 7, [x**2 - 11 * x + 28, x**2 + 11 * x + 28, x**2 - 3 * x - 28, x**2 + 3 * x - 28]),
    ]),
    slot(10, '檢查別人的解法', [wrong_way('小明', -2, 1, 10), wrong_way('小華', 4, -1, 24), wrong_way('小美', -5, 2, 30)]),
]

if __name__ == '__main__':
    export('g8-4-1c', '4-1 因式分解法解一元二次方程式（3）乘法公式與十字交乘法 課後檢核',
           '依課本 4-1 p.153–154（例 4、例 5、重根與隨堂）自編換數字題', SLOTS)
