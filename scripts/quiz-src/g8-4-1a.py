r"""4-1(1) 一元二次方程式的意義與解：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-1a.py
範圍：先備 7 上一元一次方程式（等量公理、移項、代入檢驗）、8 上 1-1 乘法公式（展開）＋這一堂：
一元二次方程式的意義（整理成 ax²＋bx＋c＝0，a≠0，只含一種未知數、最高次數 2）、具體情境列方程式、
代入檢驗一個數是不是解（解亦稱為根）、已知一解求方程式中的未知係數（例 1 與隨堂）。
不用 A×B＝0 與因式分解解方程式（4-1(2) 起），所以題目不要求「解方程式」，誘答選項也不出現解方程式的寫法。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, solve  # noqa: E402

from quizlib import export, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g841lib', HERE / 'g8-4-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, m, n = L.x, L.m, L.n
pt, rt, pr, eq_tex, npick = L.pt, L.rt, L.pr, L.eq_tex, L.npick


# ───────── 1. 判別一元二次方程式 ─────────
def which_quadratic(cands, note):
    """cands：[(lhs, rhs) 或 ('式子', None)]；第一個必須是唯一的一元二次方程式。"""
    opts = []
    for tex, lhs, rhs in cands:
        # rhs 是 None：只有式子、沒有等號，不是方程式
        opts.append((f'${tex}$', False if rhs is None else L.degree2(lhs, rhs)))
    return statement('下列哪一個是一元二次方程式？', opts, note)


# ───────── 2. 整理成 ax²＋bx＋c＝0 ─────────
def tidy(lhs_tex, lhs, rhs, ask, wrongs):
    e = expand(lhs - rhs)
    a_, b_, c_ = [e.coeff(x, d) for d in (2, 1, 0)]
    assert a_ > 0
    want = {'b': b_, 'c': c_}[ask]
    return value(
        rf'把 ${lhs_tex}={pt(rhs)}$ 展開、移項，整理成 ${pt(a_ * x**2) if a_ != 1 else "x^2"}+bx+c=0$ 的形式，${ask}$ 是多少？',
        want, npick(want, wrongs),
        rf'展開：${lhs_tex}={pt(lhs)}$，所以 ${pt(lhs)}={pt(rhs)}$；把 ${pt(rhs)}$ 移到左邊要變號：${pt(e)}=0$，${ask}={rt(want)}$。')


# ───────── 3. 長方形面積列方程式（附圖） ─────────
def rect_eq(k_, area):
    w = [s for s in solve(x * (x + k_) - area, x) if s > 0][0]
    right = x * (x + k_) - area
    cands = [(rf'$x(x+{k_})={area}$', x * (x + k_), area),
             (rf'$x+(x+{k_})={area}$', 2 * x + k_, area),
             (rf'$2[x+(x+{k_})]={area}$', 4 * x + 2 * k_, area),
             (rf'$x(x-{k_})={area}$', x * (x - k_), area)]
    opts = [(t, expand(l - r - right) == 0) for t, l, r in cands]
    item = statement(
        rf'長方形的長比寬多 ${k_}$ 公分，面積是 ${area}$ 平方公分。設寬為 $x$ 公分，可以列出哪一個方程式？',
        opts,
        rf'寬 $x$、長 $x+{k_}$，長方形面積＝長×寬：$x(x+{k_})={area}$，整理成 ${eq_tex(right)}$，是一元二次方程式。（寬其實是 ${w}$ 公分：${w}\times{w + k_}={area}$。）')
    return with_figure(item, L.svg_rect(f'x+{k_}', 'x', f'{area} 平方公分', ratio=float((w + k_) / w)))


# ───────── 4、9. 代入求值 ─────────
def plug(expr, v, wrongs, note=''):
    val = expr.subs(x, v)
    return value(
        rf'當 $x={rt(v)}$ 時，${pt(expr)}$ 的值是多少？',
        val, npick(val, wrongs),
        rf'把 $x$ 換成 ${pr(v)}$：' + substitute_tex(expr, v)[:-1] + rf'={rt(val)}$。' + note)


def substitute_tex(expr, v):
    """把 x 換成 (v) 的算式 LaTeX（a x² ＋ b x ＋ c）。"""
    e = expand(expr)
    a_, b_, c_ = [e.coeff(x, d) for d in (2, 1, 0)]
    parts = []
    if a_:
        parts.append(('' if a_ == 1 else '-' if a_ == -1 else rf'{a_}\times ') + f'{pr(v)}^2')
    if b_:
        parts.append(('+' if b_ > 0 and parts else '-' if b_ < 0 else '') + (rf'{abs(b_)}\times ' if abs(b_) != 1 else '') + pr(v))
    if c_:
        parts.append(('+' if c_ > 0 else '-') + str(abs(c_)))
    return '$' + ''.join(parts) + '$'


# ───────── 5. 哪一個數是解 ─────────
def which_root(e, nums):
    opts = [(f'$x={rt(v)}$', L.is_root(e, v)) for v in nums]
    return statement(
        rf'下列哪一個是方程式 ${eq_tex(e)}$ 的解？',
        opts,
        '逐一代入檢驗：' + '；'.join(substitute_tex(e, v)[:-1] + (r'=0$，是解' if L.is_root(e, v) else rf'={rt(e.subs(x, v))}\neq0$，不是解') for v in nums) + '。')


# ───────── 6. 哪一個方程式以 x＝v 為解 ─────────
def which_eq(v, eqs):
    opts = [(f'${eq_tex(e)}$', L.is_root(e, v)) for e in eqs]
    return statement(
        rf'$x={rt(v)}$ 是下列哪一個方程式的解？',
        opts,
        rf'把 $x={rt(v)}$ 代入左式，只有 ${eq_tex(eqs[0])}$ 的值是 $0$：' + substitute_tex(eqs[0], v)[:-1] + '=0$。')


# ───────── 7、8. 已知一解求未知係數 ─────────
def find_coef(template, unk, v, wrongs, ask_tex):
    """template 含未知數 unk（m 或 n）；x＝v 是解。"""
    sub = expand(template.subs(x, v))
    sol = solve(sub, unk)
    assert len(sol) == 1
    want = sol[0]
    return value(
        rf'若 $x={rt(v)}$ 為 ${ask_tex}=0$ 的一個解，求 ${unk}$ 的值。',
        want, npick(want, wrongs),
        rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ask_tex, v)}=0$，${pt_sym(sub)}=0$，所以 ${unk}={rt(want)}$。')


def pt_sym(e):
    """含 m 或 n 的一次式（整理後）。"""
    from sympy import latex
    return latex(expand(e))


# ───────── 9. 判斷敘述（自我評量第 1 題型） ─────────
def judge(cases):
    """cases：[(v, lhs, rhs)]，第一個是唯一正確的敘述「x＝v 是 lhs＝rhs 的一個解」。"""
    opts = []
    for v, lhs, rhs, tex in cases:
        opts.append((rf'$x={rt(v)}$ 是 ${tex}$ 的一個解', expand(lhs - rhs).subs(x, v) == 0))
    v0, l0, r0, t0 = cases[0]
    return statement(
        '下列敘述何者正確？',
        opts,
        rf'代入檢驗：$x={rt(v0)}$ 代入 ${t0}$，左右兩邊相等。注意右邊不是 $0$ 的方程式，要比較代入後左邊是不是等於右邊；其他三個代入後等號都不成立。')


# ───────── 10. 情境列方程式 ─────────
def word(stem, lhs, rhs, ask, wrongs, how):
    e = expand(lhs - rhs)
    want = {'b': e.coeff(x, 1), 'c': e.coeff(x, 0)}[ask]
    assert e.coeff(x, 2) == 1
    return value(stem + rf'整理成 $x^2+bx+c=0$ 的形式，${ask}$ 是多少？', want, npick(want, wrongs),
                 how + rf'整理成 ${eq_tex(e)}$，${ask}={rt(want)}$。')


SLOTS = [
    slot(1, '判別一元二次方程式', [
        which_quadratic([('x(x-3)=5', x * (x - 3), 5), ('3x-2=x+4', 3 * x - 2, x + 4), ('x^2+2x=x^2-1', x**2 + 2 * x, x**2 - 1), ('x^3-x^2=0', x**3 - x**2, 0)],
                        r'$x(x-3)=5$ 整理成 $x^2-3x-5=0$，是一元二次方程式。$3x-2=x+4$ 是一次；$x^2+2x=x^2-1$ 的 $x^2$ 會消去，整理成 $2x+1=0$；$x^3-x^2=0$ 最高次數是 $3$。'),
        which_quadratic([('(x+1)(x-2)=0', (x + 1) * (x - 2), 0), ('2x^2+x=2x^2-3', 2 * x**2 + x, 2 * x**2 - 3), ('x^2+x-5', x**2 + x - 5, None), ('4x=1', 4 * x, 1)],
                        r'$(x+1)(x-2)=0$ 展開是 $x^2-x-2=0$，是一元二次方程式。$2x^2+x=2x^2-3$ 的 $x^2$ 消去後是一次；$x^2+x-5$ 沒有等號，不是方程式；$4x=1$ 是一次。'),
        which_quadratic([('x^2=4x', x**2, 4 * x), ('(x+2)^2=x^2+1', (x + 2)**2, x**2 + 1), ('x^3+x=2', x**3 + x, 2), ('3x-1=0', 3 * x - 1, 0)],
                        r'$x^2=4x$ 移項是 $x^2-4x=0$，是一元二次方程式。$(x+2)^2=x^2+1$ 展開後 $x^2$ 消去，是 $4x+3=0$；$x^3+x=2$ 是三次；$3x-1=0$ 是一次。'),
    ]),
    slot(2, '整理成 ax²＋bx＋c＝0', [
        tidy('x(x+6)', x * (x + 6), 72, 'c', [72, 6, -6]),
        tidy('(x+3)(x-2)', (x + 3) * (x - 2), 10, 'c', [-6, 10, 4]),
        tidy('2x(x-4)', 2 * x * (x - 4), 3, 'b', [8, -4, 3]),
    ]),
    slot(3, '長方形面積列方程式', [rect_eq(4, 60), rect_eq(3, 70), rect_eq(6, 40)]),
    slot(4, '代入求值', [
        plug(x**2 + 3 * x - 1, 2, [7, 11, 5]),
        plug(2 * x**2 + x - 5, 3, [34, 10, 22]),
        plug(x**2 - 4 * x + 7, 5, [52, 2, -12]),
    ]),
    slot(5, '代入檢驗：哪一個數是解', [
        which_root(x**2 - 10 * x + 16, [2, -2, -8, 1]),
        which_root(x**2 + x - 12, [-4, 4, -3, 2]),
        which_root(2 * x**2 - 7 * x + 3, [3, -3, 1, -1]),
    ]),
    slot(6, '代入檢驗：哪一個方程式以它為解', [
        which_eq(-2, [x**2 + 5 * x + 6, x**2 - 5 * x + 6, x**2 + x + 2, x**2 - 4 * x - 4]),
        which_eq(3, [x**2 - 2 * x - 3, x**2 + 2 * x - 3, x**2 - 3 * x + 3, 2 * x**2 - 3 * x]),
        which_eq(-1, [3 * x**2 + 2 * x - 1, 3 * x**2 - 2 * x + 1, x**2 + x + 1, 2 * x**2 + 3 * x - 1]),
    ]),
    slot(7, '已知一解求常數項', [
        find_coef(x**2 - 4 * x + m, m, 10, [60, -20, 20], 'x^2-4x+m'),
        find_coef(x**2 + 4 * x + m, m, -3, [-3, 21, -21], 'x^2+4x+m'),
        find_coef(x**2 + x + m, m, 8, [72, -64, 64], 'x^2+x+m'),
    ]),
    slot(8, '已知一解求一次項係數', [
        find_coef(3 * x**2 + n * x + 2, n, -1, [-5, 1, -1], '3x^2+nx+2'),
        find_coef(x**2 + n * x - 6, n, 3, [1, -5, 5], 'x^2+nx-6'),
        find_coef(2 * x**2 + n * x - 3, n, -3, [-5, 7, 3], '2x^2+nx-3'),
    ]),
    slot(9, '判斷敘述：是不是解', [
        judge([(-2, (x - 1) * (x + 4), -6, '(x-1)(x+4)=-6'), (-3, x**2 + 2 * x, 15, 'x^2+2x=15'), (4, (x - 4) * (x + 1), 5, '(x-4)(x+1)=5'), (-1, 2 * x**2 + 3 * x, -5, '2x^2+3x=-5')]),
        judge([(-2, x**2 + 6 * x + 8, 0, 'x^2+6x+8=0'), (3, (x - 3) * (x + 2), 1, '(x-3)(x+2)=1'), (-2, x**2 - 3 * x, -2, 'x^2-3x=-2'), (2, 3 * x**2 - 5 * x, 4, '3x^2-5x=4')]),
        judge([(-4, x**2 + 3 * x - 4, 0, 'x^2+3x-4=0'), (-4, -x**2 + 4 * x, 0, '-x^2+4x=0'), (5, (x - 5) * (x + 1), 6, '(x-5)(x+1)=6'), (-1, x**2 - x, 0, 'x^2-x=0')]),
    ]),
    slot(10, '情境列方程式', [
        word(r'兩個正整數相差 $3$，乘積是 $40$。設較小的數為 $x$，列出方程式並', x * (x + 3), 40, 'c', [40, 3, -3], r'較大的數是 $x+3$，$x(x+3)=40$，'),
        word(r'兩個連續正整數的乘積是 $56$。設較小的數為 $x$，列出方程式並', x * (x + 1), 56, 'c', [56, 1, 57], r'較大的數是 $x+1$，$x(x+1)=56$，'),
        word(r'一個數的平方比它的 $3$ 倍多 $10$。設這個數為 $x$，列出方程式並', x**2, 3 * x + 10, 'b', [3, -10, 10], r'$x^2=3x+10$，把右邊移到左邊：'),
    ]),
]

if __name__ == '__main__':
    export('g8-4-1a', '4-1 因式分解法解一元二次方程式（1）一元二次方程式的意義與解 課後檢核',
           '依課本 4-1 p.148–149（一元二次方程式的意義、代入檢驗、例 1 與隨堂）自編換數字題', SLOTS)
