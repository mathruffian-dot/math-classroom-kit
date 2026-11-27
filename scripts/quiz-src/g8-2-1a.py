r"""2-1(1) 根號與 √a 的意義：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1a.py
範圍：先備七上指數記法、正方形面積；這一堂：面積 a 的正方形邊長記為 √a、(√a)²＝a、
a＞b＞0 則 √a＞√b、√a 介於哪兩個連續整數之間。不用 2-1(2) 以後的 √(a²)＝a、完全平方數的根號求值
（√16 這種寫法只出現在比大小）、十分逼近法、平方根（±、負平方根）、2-2 的化簡。
題目的數字都避開這一堂課堂頁面用過的（scripts/quiz-src/g8-2-1-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import sqrt  # noqa: E402

from quizlib import export, relation, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g821lib', HERE / 'g8-2-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, T, o, val, tex = L.R, L.T, L.o, L.val, L.tex


def side(n):
    """面積 n 的正方形，邊長記為 √n。"""
    a = f'√{n}' if '/' not in str(n) else f'√({n})'
    v = val(n)
    return value(f'面積為 {T(n)} 平方公分的正方形，邊長是多少公分？', sqrt(v),
                 [o(a), o((tex(L.show(v / 2)), v / 2)), o((tex(L.show(v / 4)), v / 4)), o((tex(L.show(v * v)), v * v))],
                 rf'面積為 ${tex(n)}$ 的正方形，邊長記為 ${tex(a)}$。（面積除以 2、面積的平方都不是邊長：邊長的平方才是面積。）')


def area(n):
    """邊長 √n 的正方形面積是 n。"""
    a = f'√{n}' if '/' not in str(n) else f'√({n})'
    v = val(n)
    return value(f'邊長為 {T(a)} 公分的正方形，面積是多少平方公分？', v,
                 [o(n), o((tex(L.show(v * v)), v * v)), o((tex(L.show(2 * v)), 2 * v)), o((tex(L.show(v / 2)), v / 2))],
                 rf'邊長 ${tex(a)}$ 的正方形面積是 $({tex(a)})^2={tex(n)}$。')


def sq_int(n, wrong_half=False):
    """(√n)²＝n（n 為整數或小數）。"""
    v = val(n)
    a = f'√{n}'
    return value(rf'$({tex(a)})^2$ 等於多少？', v,
                 [o(n), o((tex(L.show(v * v)) if v.is_Integer else L.dec(v * v, 2), v * v)), o((tex(L.show(2 * v)) if v.is_Integer else L.dec(2 * v), 2 * v)), o((tex(a), sqrt(v)))],
                 rf'${tex(a)}$ 是面積 ${tex(n)}$ 的正方形的邊長，邊長的平方就是面積：$({tex(a)})^2={tex(n)}$。')


def sq_frac(p, q):
    v = R(p, q)
    a = f'√({p}/{q})'
    return value(rf'$\left({tex(a)}\right)^2$ 等於多少？', v,
                 [o(f'{p}/{q}'), o(f'{p * p}/{q * q}'), o((tex(L.show(2 * v)), 2 * v)), o(f'{p}/{q * q}')],
                 rf'$\left({tex(a)}\right)^2=\dfrac{{{p}}}{{{q}}}$：根號內的分數直接是答案，不用再平方。')


def pos_a(n):
    return value(rf'若 $a>0$，且 $a^2={n}$，則 $a$ 是多少？', sqrt(n),
                 [o(f'√{n}'), o((tex(L.show(R(n, 2))), R(n, 2))), o(str(n * n)), o(str(n))],
                 rf'$a$ 是面積 ${n}$ 的正方形的邊長，記為 $\sqrt{{{n}}}$。')


def cmp_int(a, b):
    return relation(rf'比較 $\sqrt{{{a}}}$ 和 $\sqrt{{{b}}}$ 的大小，哪一個正確？', sqrt(a), sqrt(b),
                    [rf'$\sqrt{{{a}}}>\sqrt{{{b}}}$', rf'$\sqrt{{{a}}}<\sqrt{{{b}}}$', rf'$\sqrt{{{a}}}=\sqrt{{{b}}}$', '無法比較'],
                    rf'比較根號內的數：${a}{">" if a > b else "<"}{b}$，面積大的正方形邊長比較長，所以 $\sqrt{{{a}}}{">" if a > b else "<"}\sqrt{{{b}}}$。')


def cmp_frac(p1, q1, p2, q2):
    A, B = R(p1, q1), R(p2, q2)
    sa, sb = rf'\sqrt{{\dfrac{{{p1}}}{{{q1}}}}}', rf'\sqrt{{\dfrac{{{p2}}}{{{q2}}}}}'
    l = q1 * q2
    sign = '>' if A > B else '<'
    return relation(rf'比較 ${sa}$ 和 ${sb}$ 的大小，哪一個正確？', sqrt(A), sqrt(B),
                    [f'${sa}>{sb}$', f'${sa}<{sb}$', f'${sa}={sb}$', '無法比較'],
                    rf'通分：$\dfrac{{{p1}}}{{{q1}}}=\dfrac{{{p1 * q2}}}{{{l}}}$，$\dfrac{{{p2}}}{{{q2}}}=\dfrac{{{p2 * q1}}}{{{l}}}$，所以 ${sa}{sign}{sb}$。')


def between(n):
    lo, hi = L.lohi(sqrt(n))
    opts = [(f'${lo}$ 和 ${hi}$ 之間', True), (f'${hi}$ 和 ${hi + 1}$ 之間', False), (f'${lo - 1}$ 和 ${lo}$ 之間', False),
            (f'${lo * lo}$ 和 ${hi * hi}$ 之間', False)]
    for t, ok in opts:  # 用 SymPy 確認真假
        import re
        a_, b_ = map(int, re.findall(r'\$(\d+)\$', t))
        assert (a_ < sqrt(n) < b_) == ok, t
    return statement(rf'$\sqrt{{{n}}}$ 介於哪兩個連續整數之間？', opts,
                     rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$，所以 ${lo}<\sqrt{{{n}}}<{hi}$。（$\sqrt{{{n}}}$ 本身不在 ${lo * lo}$ 和 ${hi * hi}$ 之間，那是根號內的數。）')


def sum_side(a, b):
    c = a + b
    return value(rf'兩個正方形的面積分別是 ${a}$ 和 ${b}$ 平方公分。另一個正方形的面積是這兩個面積的和，它的邊長是多少公分？', sqrt(c),
                 [o(f'√{c}'), o((rf'\sqrt{{{a}}}+\sqrt{{{b}}}', sqrt(a) + sqrt(b))), o(str(c)), o((tex(L.show(R(c, 2))), R(c, 2)))],
                 rf'面積是 ${a}+{b}={c}$，邊長記為 $\sqrt{{{c}}}$。（$\sqrt{{{a}}}+\sqrt{{{b}}}$ 是把兩個邊長接起來，不是新正方形的邊長。）')


def vs_dec(n, d):
    """√n 和一位小數 d 比大小：d² 和 n 比。"""
    D = val(d)
    lo = int(sqrt(n))
    truth = [bool(sqrt(n) < D), bool(sqrt(n) > D), False, bool(sqrt(n) < lo)]
    opts = [(rf'$\sqrt{{{n}}}<{d}$', truth[0]), (rf'$\sqrt{{{n}}}>{d}$', truth[1]), (rf'$\sqrt{{{n}}}={d}$', truth[2]), (rf'$\sqrt{{{n}}}<{lo}$', truth[3])]
    assert sum(t for _, t in opts) == 1 and opts[0][1], opts
    return statement(rf'下列關於 $\sqrt{{{n}}}$ 的敘述，哪一個正確？', opts,
                     rf'${d}^2={L.dec(D * D, 2)}>{n}=(\sqrt{{{n}}})^2$，平方大的那個數比較大，所以 $\sqrt{{{n}}}<{d}$。')


SLOTS = [
    slot(1, '已知面積求邊長', [side(15), side(21), side('2/5')]),
    slot(2, '已知邊長求面積', [area(34), area(127), area('2/7')]),
    slot(3, '(√a)² 的值', [sq_int(37), sq_int(43), sq_int('0.6')]),
    slot(4, '(√分數)² 的值', [sq_frac(3, 7), sq_frac(4, 11), sq_frac(7, 10)]),
    slot(5, 'a²＝n 求正數 a', [pos_a(59), pos_a(26), pos_a(35)]),
    slot(6, '比大小（整數）', [cmp_int(46, 39), cmp_int(58, 85), cmp_int(101, 110)]),
    slot(7, '比大小（分數）', [cmp_frac(7, 8, 8, 9), cmp_frac(4, 5, 6, 7), cmp_frac(9, 10, 10, 11)]),
    slot(8, '介於哪兩個連續整數', [between(40), between(70), between(1400)]),
    slot(9, '面積相加後的邊長', [sum_side(11, 17), sum_side(12, 21), sum_side(17, 27)]),
    slot(10, '根號和小數比大小', [vs_dec(67, '8.2'), vs_dec(30, '5.5'), vs_dec(50, '7.1')]),
]

if __name__ == '__main__':
    export('g8-2-1a', '2-1 平方根的意義（1）根號與 √a 的意義 課後檢核',
           '依課本 2-1 p.58–60（探索活動、√a 的意義、例 1、比大小與隨堂）、備課用書 p.120–122 會考觀測站題型自編換數字題', SLOTS)
