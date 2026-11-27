r"""4-2(3) 配方法解一元二次方程式（二次項係數為 1）：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2c.py
範圍：4-2(1)(2)＋這一堂：x²＋bx＋c＝0 移項、兩邊同加 (b/2)²、配成 (x＋h)²＝k（k＞0）再開平方（例 4、例 5）；
由「可配方化成 (x－p)²＝k」反推係數（例 6）；會考觀測站的題型。不出二次項係數不為 1（4-2(4)）、重根與無解、公式解。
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
rt, npick, pt, eq_tex, xh = L.rt, L.npick, L.pt, L.eq_tex, L.xh


def find_p(b_, h, kk):
    """x²＋bx＋p＝0 可配方化成 (x＋h)²＝k，求 p。"""
    assert b_ == 2 * h
    want = h * h - kk
    return value(rf'若方程式 $x^2{"+" if b_ > 0 else "-"}{abs(b_)}x+p=0$ 可配方化成 $({xh(h)})^2={kk}$ 的形式，則 $p$ 的值是多少？', want,
                 npick(want, [h * h + kk, kk - h * h, -want, kk]),
                 rf'解一：$x^2{"+" if b_ > 0 else "-"}{abs(b_)}x=-p$，兩邊同加 ${rt(h * h)}$：$({xh(h)})^2={rt(h * h)}-p$，和 $({xh(h)})^2={kk}$ 對照，${rt(h * h)}-p={kk}$，$p={rt(want)}$。'
                 rf'解二：展開 $({xh(h)})^2={kk}$ 得 ${eq_tex(expand((x + h)**2 - kk))}$，對照得 $p={rt(want)}$。')


def p_plus_k(e):
    """x²＋bx＋c＝0 可配方化成 (x－p)²＝k，求 p＋k。"""
    h, kk = L.completed(e)
    p_ = -h
    want = p_ + kk
    return value(rf'若方程式 ${eq_tex(e)}$ 可配方化成 $(x-p)^2=k$ 的形式，則 $p+k$ 是多少？', want,
                 npick(want, [-p_ + kk, p_ - kk, p_ + kk + 2 * L.abc(e)[2], kk]),
                 L.explain(e, 'cs').split('，')[0] + rf'，所以 $p={rt(p_)}$、$k={rt(kk)}$，$p+k={rt(want)}$。')


def from_sol(h, kk):
    """x²＋px＋q＝0 用配方法化簡得 x＋h＝±√k，求 p＋q。（備課 p.245 會考觀測站的型）"""
    e = expand((x + h)**2 - kk)
    pp, qq = e.coeff(x, 1), e.coeff(x, 0)
    want = pp + qq
    return value(rf'若方程式 $x^2+px+q=0$ 可用配方法化簡得 ${xh(h)}=\pm{L.sqrt_tex(kk)}$，則 $p+q$ 是多少？', want,
                 npick(want, [-pp + qq, pp - qq, pp + h * h, qq]),
                 rf'$({xh(h)})^2={rt(kk)}$，展開：${eq_tex(e)}$，所以 $p={rt(pp)}$、$q={rt(qq)}$，$p+q={rt(want)}$。（備課用書 p.245 會考觀測站的型）')


def first_step(b_, c_):
    """x²＋bx＋c＝0（c＜0）配方時，哪一個式子正確。"""
    h = R(b_, 2)
    rhs = -c_
    good = rf'$x^2{pt(b_ * x)[0] if b_ < 0 else "+"}{abs(b_)}x+{rt(h * h)}={rt(rhs)}+{rt(h * h)}$'
    sgn = '-' if b_ < 0 else '+'
    opts = [(good, True),
            (rf'$x^2{sgn}{abs(b_)}x+{rt(h * h)}={rt(rhs)}$', False),
            (rf'$x^2{sgn}{abs(b_)}x+{rt(b_ * b_)}={rt(rhs)}+{rt(b_ * b_)}$', False),
            (rf'$x^2{sgn}{abs(b_)}x+{rt(h * h)}={rt(-rhs)}+{rt(h * h)}$', False)]
    e = x**2 + b_ * x + c_
    return statement(rf'用配方法解 ${eq_tex(e)}$，先把常數項移到右邊、兩邊同加一個數。下列哪一個式子既保持等號成立，又使左邊成為完全平方式？', opts,
                     rf'移項：$x^2{sgn}{abs(b_)}x={rt(rhs)}$；一次項係數一半的平方是 ${rt(h * h)}$，等號兩邊都要加：{good}，即 $({xh(h)})^2={rt(rhs + h * h)}$。')


def big(b_, c_):
    """x²＋bx＋c＝0 的兩根 a＞b，求 2a－b（101 基測第 31 題的型）。"""
    e = x**2 + b_ * x + c_
    lo, hi = L.roots(e)
    want = 2 * hi - lo
    return value(rf'已知方程式 ${eq_tex(e)}$ 的兩根為 $a$、$b$，且 $a>b$，則 $2a-b$ 是多少？', want,
                 npick(want, [2 * hi + lo, 2 * lo - hi, hi - lo, 2 * hi]),
                 L.explain(e, 'cs') + rf'。$a={rt(hi)}$、$b={rt(lo)}$，$2a-b={rt(want)}$。（備課用書 p.250 101 基測第 31 題的型）')


S = L.solve_item
SLOTS = [
    slot(1, '配方後右邊的數', [L.k_item(x**2 + 6 * x - 19), L.k_item(x**2 - 4 * x - 17), L.k_item(x**2 + 12 * x + 30)]),
    slot(2, '配方法：較大的解', [S(x**2 + 8 * x + 3, '大', 'cs'), S(x**2 - 2 * x - 11, '大', 'cs'), S(x**2 - 12 * x + 26, '大', 'cs')]),
    slot(3, '配方法：較小的解', [S(x**2 + 2 * x - 7, '小', 'cs'), S(x**2 - 4 * x - 2, '小', 'cs'), S(x**2 + 10 * x + 13, '小', 'cs')]),
    slot(4, '一次項係數是奇數', [S(x**2 - 7 * x + 11, '大', 'cs'), S(x**2 + 3 * x - 3, '小', 'cs'), S(x**2 - 5 * x + 5, '大', 'cs')]),
    slot(5, '常數項很大的方程式', [S(x**2 - 2 * x - 1599, '大', 'cs'), S(x**2 + 6 * x - 391, '小', 'cs'), S(x**2 - 4 * x - 621, '大', 'cs')]),
    slot(6, '由配方的結果反推 p', [find_p(-10, -5, 6), find_p(8, 4, 10), find_p(-6, -3, 17)]),
    slot(7, '配方成 (x－p)²＝k', [p_plus_k(x**2 - 6 * x + 5), p_plus_k(x**2 - 10 * x + 16), p_plus_k(x**2 - 4 * x - 32)]),
    slot(8, '由配方的過程反推係數', [from_sol(-R(1, 2), 2), from_sol(2, 6), from_sol(-1, 7)]),
    slot(9, '配方時兩邊同加', [first_step(6, -5), first_step(-8, -3), first_step(2, -23)]),
    slot(10, '兩根的組合', [big(-2, -3599), big(4, -1365), big(-6, -1591)]),
]

if __name__ == '__main__':
    export('g8-4-2c', '4-2 配方法與公式解（3）配方法解方程式（二次項係數為 1） 課後檢核',
           '依課本 4-2 p.166–169（配方法、例 4、例 5、例 6 與隨堂）、備課用書 p.245、p.248–251 會考觀測站題型自編換數字題', SLOTS)
