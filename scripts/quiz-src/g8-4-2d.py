r"""4-2(4) 二次項係數不為 1、重根與無解：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2d.py
範圍：4-2(1)～(3)＋這一堂：二次項係數不為 1 時先同除（等量公理）再配方（例 7）；配方後 (x＋h)²＝k，
k＞0 兩個解、k＝0 重根、k＜0 無解（例 8）；自我評量第 3、4 題與會考觀測站的題型。不用公式解與「判別式」這個名詞（4-2(5)）。
題目的方程式都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-4-2-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, Symbol, expand, nsimplify, solve  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g842lib', HERE / 'g8-4-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
rt, npick, pt, eq_tex, xh = L.rt, L.npick, L.pt, L.eq_tex, L.xh
CS_KINDS = ['有兩個不同的解', '有重根（只有一個解）', '無解', '有無限多個解']


def kind_cs(e):
    """用配方判斷解的情形（這一堂還沒教判別式）。"""
    h, kk = L.completed(e)
    t = 0 if kk > 0 else 1 if kk == 0 else 2
    opts = [(CS_KINDS[t], True)] + [(CS_KINDS[i], False) for i in range(4) if i != t]
    word = '是正數' if kk > 0 else '是 $0$' if kk == 0 else '是負數'
    return statement(rf'方程式 ${eq_tex(e)}$ 的解是什麼情形？', opts, L.explain(e, 'cs').split('，')[0] + rf'，右邊{word}，所以{CS_KINDS[t].split("（")[0]}。')


def which_none(none_, others):
    opts = [(f'${eq_tex(none_)}$', True)] + [(f'${eq_tex(o)}$', False) for o in others]
    for e, want in [(none_, True)] + [(o, False) for o in others]:
        assert (L.completed(e)[1] < 0) == want, e
    h, kk = L.completed(none_)
    return statement('下列哪一個方程式無解？', opts,
                     rf'配方：${eq_tex(none_)}$ 化成 ${L.sq_tex(h, kk)}$，右邊是負數，任何數的平方都不是負數，所以無解。其他三個配方後右邊都不是負數。')


def find_p(a, b_, h, kk, sign):
    """a x²＋b x＋sign·p＝0 可配方化成 (x＋h)²＝k，求 p。"""
    p = Symbol('p')
    sol = solve(expand(a * x**2 + b_ * x + sign * p - a * ((x + h)**2 - kk)).coeff(x, 0), p)
    assert len(sol) == 1 and expand(a * x**2 + b_ * x - a * (x + h)**2).coeff(x, 1) == 0
    want = sol[0]
    ptex = '+p' if sign > 0 else '-p'
    return value(rf'若方程式 ${pt(a * x**2 + b_ * x)}{ptex}=0$ 可配方化成 $({xh(h)})^2={kk}$ 的形式，則 $p$ 的值是多少？', want,
                 npick(want, [-want, want / a, want * a, kk - h * h]),
                 rf'同除以 ${a}$ 後配方，或把 $({xh(h)})^2={kk}$ 展開再乘以 ${a}$：${eq_tex(expand(a * ((x + h)**2 - kk)))}$，對照得 $p={rt(want)}$。（課本 p.179 自我評量第 3 題的型）')


def abc_sum(a, h, five):
    """a x²＋b' x＋A 化成 B(x＋C)²＋five，求 A＋B＋C（備課 p.251 會考觀測站的型）。"""
    e = expand(a * (x + h)**2 + five)
    A_ = e.coeff(x, 0)
    want = A_ + a + h
    return value(rf'利用配方法將 ${pt(a * x**2 + e.coeff(x, 1) * x)}+a$ 化成 $b(x+c)^2+{five}$ 的形式，則 $a+b+c$ 是多少？', want,
                 npick(want, [A_ + a - h, want - five, a + h + five, want + a * h * h, want + 2]),
                 rf'${pt(a * x**2 + e.coeff(x, 1) * x)}+a={a}({pt(x**2 + e.coeff(x, 1) / a * x)})+a={a}({xh(h)})^2-{a * h * h}+a$，所以 $b={a}$、$c={rt(h)}$，$a-{a * h * h}={five}$，$a={rt(A_)}$；$a+b+c={rt(want)}$。（備課用書 p.251 會考觀測站的型）')


def find_m(a, h, kk, c_):
    """a x²＋m x＋c＝0 用配方法得 x＝－h ± √kk，求 m。"""
    e = expand(a * ((x + h)**2 - kk))
    assert e.coeff(x, 0) == c_
    want = e.coeff(x, 1)
    rs = L.roots(e)
    return value(rf'利用配方法解方程式 ${a}x^2+mx{"+" if c_ > 0 else "-"}{abs(c_)}=0$，得 {L.pm_tex(rs)}，$m$ 的值是多少？', want,
                 npick(want, [-want, want / a, 2 * h, -2 * h]),
                 rf'由 {L.pm_tex(rs)} 得 $({xh(h)})^2={rt(kk)}$，乘以 ${a}$ 展開：${eq_tex(e)}$，所以 $m={rt(want)}$。（備課用書 p.252 會考觀測站的型）')


def double_c(b_):
    """x²＋bx＋c＝0 有重根，求 c。"""
    want = R(b_, 2)**2
    return value(rf'若方程式 ${pt(x**2 + b_ * x)}+c=0$ 有重根，$c$ 的值是多少？', want, npick(want, [R(b_, 2), abs(b_), -want, b_ * b_]),
                 rf'配方：$({xh(R(b_, 2))})^2={rt(want)}-c$。有重根時右邊是 $0$，所以 $c={rt(want)}$。')


S = L.solve_item
SLOTS = [
    slot(1, '二次項係數不為 1：配方後的 k', [L.k_item(2 * x**2 - 6 * x - 7), L.k_item(3 * x**2 + 12 * x + 5), L.k_item(4 * x**2 + 4 * x - 13)]),
    slot(2, '二次項係數不為 1：較大的解', [S(2 * x**2 + 6 * x - 5, '大', 'cs'), S(3 * x**2 - 6 * x - 2, '大', 'cs'), S(2 * x**2 - 2 * x - 1, '大', 'cs')]),
    slot(3, '二次項係數不為 1：較小的解', [S(2 * x**2 + 7 * x + 3, '小', 'cs'), S(3 * x**2 - x - 2, '小', 'cs'), S(4 * x**2 + 4 * x - 3, '小', 'cs')]),
    slot(4, '配方法解方程式（三）', [S(x**2 + 130 * x + 4225, '重', 'cs'), S(16 * x**2 - 56 * x + 49, '重', 'cs'), S(2 * x**2 + 52 * x + 338, '重', 'cs')]),
    slot(5, '用配方判斷有沒有解', [
        which_none(x**2 + 6 * x + 11, [x**2 + 6 * x + 9, x**2 + 6 * x - 11, x**2 + 6 * x + 5]),
        which_none(x**2 - 2 * x + 6, [x**2 - 2 * x - 6, x**2 - 2 * x + 1, x**2 - 2 * x]),
        which_none(2 * x**2 + 4 * x + 5, [2 * x**2 + 4 * x - 5, 2 * x**2 + 4 * x + 2, 2 * x**2 + 4 * x + 1]),
    ]),
    slot(6, '由配方判斷解的情形', [kind_cs(x**2 - 6 * x + 10), kind_cs(x**2 + 2 * x - 14), kind_cs(x**2 - 178 * x + 7921)]),
    slot(7, '由配方的結果反推 p（二次項係數不為 1）', [find_p(2, 12, 3, 6, -1), find_p(3, -6, -1, 20, -1), find_p(2, -4, -1, 14, 1)]),
    slot(8, '化成 b(x＋c)²＋k 的形式', [abc_sum(2, 1, 5), abc_sum(3, -2, 5), abc_sum(2, -3, 5)]),
    slot(9, '由解反推一次項係數', [find_m(4, -R(1, 2), R(1, 2), -1), find_m(9, R(1, 3), R(5, 9), -4), find_m(4, -R(3, 2), R(11, 4), -2)]),
    slot(10, '有重根時的常數項', [double_c(-142), double_c(46), double_c(-21)]),
]

if __name__ == '__main__':
    export('g8-4-2d', '4-2 配方法與公式解（4）二次項係數不為 1、重根與無解 課後檢核',
           '依課本 4-2 p.170–171（例 7、例 8 與隨堂）、p.179 自我評量第 3、4 題、備課用書 p.251–253 會考觀測站題型自編換數字題', SLOTS)
