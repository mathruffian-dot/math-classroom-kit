r"""4-2(1) 平方根解法：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2a.py
範圍：先備 2-1 平方根、2-2 最簡根式與分母有理化、4-1 因式分解法；這一堂：用平方根的概念解 ax²＝b、(ax＋b)²＝c（c≥0），
解要化成最簡根式。不用 4-2(2) 以後的配方、配方法、公式解、判別式，也不出「無解」（例 8 才教）。
題目的方程式都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-4-2-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, nsimplify, sqrt  # noqa: E402

from areafig import split_square  # noqa: E402
from quizlib import export, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g842lib', HERE / 'g8-4-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
rt, roots, npick, pm_tex, lin = L.rt, L.roots, L.npick, L.pm_tex, L.lin


def sq(A, B, C, which, wrongs=()):
    """(Ax＋B)²＝C。"""
    e = expand((A * x + B)**2 - C)
    tex = f'${A * A if A != 1 else ""}x^2={C}$' if B == 0 else f'$({lin(A, B)})^2={C}$'
    return L.solve_item(e, which, 'sqrt', (A, B, C), stem=tex, wrongs=wrongs)


def which_set(A, B, C):
    e = expand((A * x + B)**2 - C)
    rs = roots(e)
    good = pm_tex(rs)
    P, Q, r, d = L.parts(rs[-1])
    flip = [(R(-P, d) + R(abs(Q), d) * sqrt(r)), (R(-P, d) - R(abs(Q), d) * sqrt(r))]
    one = [rs[-1]]
    nosq = [R(P - abs(Q) * r, d), R(P + abs(Q) * r, d)]
    opts = [(good, True), (pm_tex(sorted(flip, key=float)), False), (f'只有 $x={rt(rs[-1])}$', False),
            (pm_tex(sorted(nosq, key=float)), False)]
    for t, ok in opts[1:]:
        assert t != good
    tex = f'$({lin(A, B)})^2={C}$'
    return statement(rf'方程式 {tex} 的解是哪一個？', opts, L.explain(e, 'sqrt', (A, B, C)) + '。開平方要寫「±」，兩個解都要寫。')


def root_sum(A, B, C):
    e = expand((A * x + B)**2 - C)
    rs = roots(e)
    s = sum(rs)
    tex = f'$({lin(A, B)})^2={C}$'
    return value(rf'方程式 {tex} 的兩個解相加是多少？', s, npick(s, [-s, rs[-1], 2 * rs[-1], s / 2, s + 1]),
                 L.explain(e, 'sqrt', (A, B, C)) + rf'。兩個解的 $\pm$ 部分相加會抵消，和是 ${rt(s)}$。')


def two_pos(r1, k1, c2, k2):
    """(x−√r1)²＝k1² 的正根 a、(y−c2)²＝r1 的正根 b（99 基測第 26 題的型），求 a−b。"""
    a = sqrt(r1) + k1
    b = c2 + sqrt(r1)
    assert float(sqrt(r1) - k1) < 0 and float(c2 - sqrt(r1)) < 0
    want = nsimplify(a - b)
    return value(rf'若 $a$ 為方程式 $(x-\sqrt{{{r1}}})^2={k1 * k1}$ 的一根，$b$ 為方程式 $(y-{c2})^2={r1}$ 的一根，且 $a$、$b$ 都是正數，則 $a-b$ 是多少？',
                 want, npick(want, [k1 + c2, 2 * sqrt(r1), k1 - c2 + 2 * sqrt(r1), -want]),
                 rf'$x-\sqrt{{{r1}}}=\pm{k1}$，$x=\sqrt{{{r1}}}\pm{k1}$，正的是 $a=\sqrt{{{r1}}}+{k1}$（$\sqrt{{{r1}}}-{k1}<0$）；'
                 rf'$y-{c2}=\pm\sqrt{{{r1}}}$，正的是 $b={c2}+\sqrt{{{r1}}}$。$a-b={rt(want)}$。（備課用書 p.244 99 基測第 26 題的型）')


def side(k_add, area):
    """正方形邊長 x，每邊增加 k_add 後面積 area，求 x（正的）。"""
    e = expand((x + k_add)**2 - area)
    rs = roots(e)
    want = rs[-1]
    assert want > 0 and rs[0] < 0
    # 附圖：原來的正方形（藍，邊長 x）每邊加長 k_add；只標 x、k_add 與題目給的面積。
    # 比例固定（不照實際長度畫），免得量圖就猜出 x
    return with_figure(value(rf'如圖，一個正方形的邊長是 $x$ 公分，每一邊增加 ${k_add}$ 公分後，面積變成 ${area}$ 平方公分。$x$ 是多少？', want,
                 npick(want, [rs[0], sqrt(area), sqrt(area) + k_add, R(area, 1) - k_add]),
                 rf'$(x+{k_add})^2={area}$，$x+{k_add}=\pm{L.sqrt_tex(area)}$，$x=-{k_add}\pm{L.sqrt_tex(area)}$；邊長是正數，所以 $x={rt(want)}$。'),
                       split_square('x', str(k_add), 0.68, note=f'加長後的大正方形面積是 {area}'))


SLOTS = [
    slot(1, '解 x²＝k', [sq(1, 0, 13, '大', [13, R(13, 2)]), sq(1, 0, 50, '小', [-25, 5 * sqrt(2)]), sq(1, 0, 45, '大', [R(45, 2), 5 * sqrt(3)])]),
    slot(2, '解 ax²＝b', [sq(3, 0, 5, '大', [R(5, 9), sqrt(5) / 9, sqrt(5)]), sq(2, 0, 27, '大', [R(27, 4), 3 * sqrt(3)]), sq(4, 0, 3, '小', [-R(3, 16), -R(3, 4)])]),
    slot(3, '解 ax²＝b（二）', [sq(5, 0, 16, '小', [-R(16, 25), -R(16, 5)]), sq(6, 0, 49, '大', [R(49, 36), R(49, 6)]), sq(2, 0, 81, '小', [-R(81, 4), -R(81, 2)])]),
    slot(4, '解 (x＋h)²＝k', [sq(1, -5, 17, '大'), sq(1, 4, 11, '小'), sq(1, -1, 18, '大')]),
    slot(5, '解 (x＋h)²＝k（二）', [sq(1, -3, 16, '小'), sq(1, 6, 81, '大'), sq(1, 2, 100, '小')]),
    slot(6, '解 (ax＋b)²＝c', [sq(2, 3, 7, '大'), sq(3, -1, 12, '大'), sq(5, 2, 18, '小')]),
    slot(7, '(x＋h)²＝k 的解', [which_set(1, -2, 19), which_set(1, 5, 13), which_set(2, -1, 5)]),
    slot(8, '兩個解的和', [root_sum(1, -5, 3), root_sum(1, 4, 6), root_sum(2, -3, 5)]),
    slot(9, '兩個方程式的正根', [two_pos(10, 7, 3, 0), two_pos(13, 5, 3, 0), two_pos(20, 6, 4, 0)]),
    slot(10, '正方形的邊長', [side(3, 50), side(2, 20), side(1, 12)]),
]

if __name__ == '__main__':
    export('g8-4-2a', '4-2 配方法與公式解（1）平方根解法 課後檢核',
           '依課本 4-2 p.161–162（例 1、例 2 與隨堂）、備課用書 p.243–244 會考觀測站題型自編換數字題', SLOTS)
