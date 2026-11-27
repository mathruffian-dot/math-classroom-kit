r"""4-2(5) 公式解與判別式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2e.py
範圍：4-2(1)～(4)＋這一堂：公式解 x＝(－b±√(b²－4ac))/(2a)（a＞0）與它的推導、判別式 b²－4ac 的三種情形、
先移項寫成 ax²＋bx＋c＝0 再對照 a、b、c（例 9、112 會考第 10 題、會考觀測站）。
不出 a＜0 或分數係數直接代公式（例 11，4-2(6)）；重根、無解只問判別式與解的情形。
題目的方程式都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-4-2-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, nsimplify, sqrt  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g842lib', HERE / 'g8-4-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
rt, npick, pt, eq_tex = L.rt, L.npick, L.pt, L.eq_tex


def c_after(lhs, rhs):
    """移項寫成 ax²＋bx＋c＝0（a＞0）後的 c。"""
    e = expand(lhs - rhs)
    a, b, c = L.abc(e)
    assert a > 0
    return value(rf'把方程式 ${eq_tex(lhs, rhs)}$ 右邊的各項移到左邊、合併同類項（不再同乘或同除），寫成 $ax^2+bx+c=0$ 的形式，$c$ 是多少？', c, npick(c, [-c, rhs.coeff(x, 0) if rhs.coeff(x, 0) else c + 1, b, a]),
                 rf'移項：${eq_tex(e)}$，所以 $a={a}$、$b={b}$、$c={c}$。要先寫成這個形式，才能對照係數代入公式。')


def simp(P, Q, r, d):
    """(P＋Q√r)/d 約分成最簡。"""
    v = (R(P) + Q * sqrt(r)) / d
    g = R(P, d)
    return value(rf'公式解算出 $x=\dfrac{{{P}+{Q}\sqrt{{{r}}}}}{{{d}}}$，化成最簡是多少？', v,
                 npick(v, [R(P, d) + Q * sqrt(r), (R(P) / 2 + Q * sqrt(r)) / (d / 2), R(P) + R(Q, d) * sqrt(r), -v]),
                 rf'分子、分母同除以 ${__import__("math").gcd(__import__("math").gcd(abs(P), abs(Q)), d)}$：$\dfrac{{{P}+{Q}\sqrt{{{r}}}}}{{{d}}}={rt(v)}$。分子的每一項都要除（例 9(2) 的約分）。')


def two_roots(true_, others):
    opts = [(f'${eq_tex(true_)}$', True)] + [(f'${eq_tex(o)}$', False) for o in others]
    for e, want in [(true_, True)] + [(o, False) for o in others]:
        assert (L.disc(e) > 0) == want, e
    return statement('下列哪一個方程式有兩個不同的解（相異兩根）？', opts,
                     rf'只有 ${eq_tex(true_)}$ 的判別式 $b^2-4ac={L.disc(true_)}>0$。其他三個：' +
                     '；'.join(f'${eq_tex(o)}$ 的判別式是 ${L.disc(o)}$' for o in others) + '，都不大於 $0$。')


COND = {
    '有解': ('$b^2-4ac\\geq0$', ['$b^2-4ac>0$', '$b^2-4ac<0$', '$b^2-4ac\\leq0$'], '有解包含相異兩根（＞0）與重根（＝0），所以是 $b^2-4ac\\geq0$。（備課用書 p.255 會考觀測站）'),
    '無解': ('$b^2-4ac<0$', ['$b^2-4ac\\leq0$', '$b^2-4ac>0$', '$b^2-4ac\\geq0$'], '判別式小於 $0$ 時無解；等於 $0$ 時還有重根，所以不能取等號。'),
    '有重根': ('$b^2-4ac=0$', ['$b^2-4ac>0$', '$b^2-4ac\\geq0$', '$b^2-4ac<0$'], '只有判別式等於 $0$ 時，$x=-\\dfrac{b}{2a}$，兩個解相同（重根）。'),
}


def cond(kind):
    good, bad, expl = COND[kind]
    return statement(rf'一元二次方程式 $ax^2+bx+c=0$（$a>0$）「{kind}」和下列哪一個條件等價（兩者同時成立、同時不成立）？', [(good, True)] + [(b_, False) for b_ in bad], expl)


def k_range(b_, kind):
    """x²＋bx＋k＝0：kind＝'兩解'（最大整數 k）／'無解'（最小整數 k）／'有解'（最大整數 k）。"""
    lim = R(b_ * b_, 4)  # 判別式 b²－4k 的零點
    if kind == '兩解':
        want = lim - 1 if lim.q == 1 else int(lim)
        ask, why = '有兩個不同的解，$k$ 最大的整數值', rf'$b^2-4ac={b_ * b_}-4k>0$，$k<{rt(lim)}$'
    elif kind == '無解':
        want = lim + 1 if lim.q == 1 else int(lim) + 1
        ask, why = '無解，$k$ 最小的整數值', rf'$b^2-4ac={b_ * b_}-4k<0$，$k>{rt(lim)}$'
    else:
        want = int(lim)
        ask, why = '有解，$k$ 最大的整數值', rf'$b^2-4ac={b_ * b_}-4k\geq0$，$k\leq{rt(lim)}$'
    return value(rf'若方程式 ${pt(x**2 + b_ * x)}+k=0$ {ask}是多少？', want, npick(want, [lim, want + 1, want - 1, -want, b_ * b_]),
                 why + rf'，所以是 ${want}$。')


S = L.solve_item
SLOTS = [
    slot(1, '寫成 ax²＋bx＋c＝0 對照係數', [c_after(2 * x**2 - 5 * x, 3 + 0 * x), c_after(4 * x**2, 7 * x - 2), c_after(2 * x**2 + x, 6 + 0 * x)]),
    slot(2, '判別式的值', [L.disc_item(x**2 - 7 * x + 3), L.disc_item(2 * x**2 + 7 * x - 4), L.disc_item(3 * x**2 - 4 * x + 2)]),
    slot(3, '公式解：較大的解', [S(x**2 + 5 * x + 2, '大', 'formula'), S(2 * x**2 - x - 4, '大', 'formula'), S(3 * x**2 + 2 * x - 5, '大', 'formula')]),
    slot(4, '公式解：較小的解', [S(6 * x**2 - x - 2, '小', 'formula'), S(2 * x**2 + 5 * x - 12, '小', 'formula'), S(5 * x**2 - 13 * x + 6, '小', 'formula')]),
    slot(5, '公式解的約分', [simp(6, 2, 15, 4), simp(-4, 2, 6, 6), simp(10, 4, 3, 6)]),
    slot(6, '由判別式判斷解的情形', [L.kind_item(2 * x**2 - 3 * x + 5), L.kind_item(25 * x**2 - 40 * x + 16), L.kind_item(3 * x**2 + x - 4)]),
    slot(7, '兩解中較大的一個', [S(2 * x**2 - 9 * x - 1, '大', 'formula'), S(5 * x**2 + 3 * x - 1, '大', 'formula'), S(3 * x**2 + 7 * x + 1, '大', 'formula')]),
    slot(8, '判別式與解的情形（二）', [
        two_roots(x**2 + 3 * x - 2, [x**2 + 3 * x + 3, 9 * x**2 + 12 * x + 4, 3 * x**2 + x + 2]),
        two_roots(2 * x**2 - 4 * x - 3, [2 * x**2 - 4 * x + 5, 2 * x**2 - 4 * x + 7, x**2 + x + 4]),
        two_roots(3 * x**2 + 5 * x - 2, [3 * x**2 + 2 * x + 1, 49 * x**2 + 42 * x + 9, x**2 - 3 * x + 5]),
    ]),
    slot(9, '判別式與解的關係', [cond('有解'), cond('無解'), cond('有重根')]),
    slot(10, '由解的情形求 k 的範圍', [k_range(8, '兩解'), k_range(-6, '無解'), k_range(2, '有解')]),
]

if __name__ == '__main__':
    export('g8-4-2e', '4-2 配方法與公式解（5）公式解與判別式 課後檢核',
           '依課本 4-2 p.172–175（公式解的推導、判別式、例 9 與隨堂）、備課用書 p.254–256 會考觀測站與 112 會考第 10 題題型自編換數字題', SLOTS)
