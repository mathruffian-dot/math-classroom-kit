r"""2-1(4) 十分逼近法與計算機：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1d.py
範圍：先備 2-1(1)～(3)、國小四捨五入；這一堂：√a 的整數部分（介於哪兩個連續整數）、介於哪兩個連續一位小數、
用中點的平方決定四捨五入、用計算機求根號的值或近似值（取到小數點後第一位）。不用 2-1(5) 以後的平方根（±、負平方根）、
2-2 的化簡。近似值題一律寫明「四捨五入到小數點後第一位」，需要的平方數寫在題目裡（不必徒手算兩位小數的平方）。
題目的數字都避開這一堂課堂頁面用過的（√3、√5、√6、√7、√12、√13、√2 的近似值；scripts/quiz-src/g8-2-1-dupcheck.py 檢查）。
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import floor, sqrt  # noqa: E402

from quizlib import export, relation, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g821lib', HERE / 'g8-2-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, T, o, val, tex, dec, show = L.R, L.T, L.o, L.val, L.tex, L.dec, L.show


def check_between(opts, v):
    for t, ok in opts:
        a_, b_ = map(lambda z: val(z), re.findall(r'\$([\d.]+)\$', t))
        assert (a_ < v < b_) == ok, (t, v)


def ints(n):
    lo, hi = L.lohi(sqrt(n))
    opts = [(f'${lo}$ 和 ${hi}$ 之間', True), (f'${hi}$ 和 ${hi + 1}$ 之間', False), (f'${lo - 1}$ 和 ${lo}$ 之間', False),
            (f'${lo * lo}$ 和 ${hi * hi}$ 之間', False)]
    check_between(opts, sqrt(n))
    return statement(rf'$\sqrt{{{n}}}$ 介於哪兩個連續整數之間？', opts, rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$，所以 ${lo}<\sqrt{{{n}}}<{hi}$。')


def tenths(n):
    """給兩個一位小數的平方，判斷 √n 介於哪兩個連續一位小數之間。"""
    lo = L.floor1(sqrt(n))
    hi = lo + R(1, 10)
    sl, sh = dec(lo * lo, 2), dec(hi * hi, 2)
    up = hi + R(1, 10)
    dn = lo - R(1, 10)
    opts = [(f'${dec(lo)}$ 和 ${dec(hi)}$ 之間', True), (f'${dec(hi)}$ 和 ${dec(up)}$ 之間', False), (f'${dec(dn)}$ 和 ${dec(lo)}$ 之間', False),
            (f'${sl}$ 和 ${sh}$ 之間', False)]
    check_between(opts, sqrt(n))
    return statement(rf'已知 $({dec(lo)})^2={sl}$、$({dec(hi)})^2={sh}$，$\sqrt{{{n}}}$ 介於哪兩個連續一位小數之間？', opts,
                     rf'${sl}<{n}<{sh}$，也就是 $({dec(lo)})^2<(\sqrt{{{n}}})^2<({dec(hi)})^2$，所以 ${dec(lo)}<\sqrt{{{n}}}<{dec(hi)}$。')


def mid(n):
    lo = L.floor1(sqrt(n))
    m = lo + R(5, 100)
    return relation(rf'已知 $({dec(m, 2)})^2={dec(m * m, 4)}$，比較 $\sqrt{{{n}}}$ 和 ${dec(m, 2)}$ 的大小，哪一個正確？', sqrt(n), m,
                    [rf'$\sqrt{{{n}}}>{dec(m, 2)}$', rf'$\sqrt{{{n}}}<{dec(m, 2)}$', rf'$\sqrt{{{n}}}={dec(m, 2)}$', '無法比較'],
                    rf'${dec(m * m, 4)}{">" if m * m > n else "<"}{n}=(\sqrt{{{n}}})^2$，平方大的那個數比較大，所以 $\sqrt{{{n}}}{"<" if m * m > n else ">"}{dec(m, 2)}$。')


def round_given(n):
    """給夾住的一位小數與中點的平方，四捨五入到小數第一位。"""
    lo = L.floor1(sqrt(n))
    hi = lo + R(1, 10)
    m = lo + R(5, 100)
    r = L.round1(sqrt(n))
    other = hi if r == lo else lo
    opts = [o(dec(r)), o(dec(other)), o(dec(m, 2)), o(dec(r + R(1, 10)) if r == hi else dec(lo - R(1, 10)))]
    return value(rf'已知 ${dec(lo)}<\sqrt{{{n}}}<{dec(hi)}$，且 $({dec(m, 2)})^2={dec(m * m, 4)}$。$\sqrt{{{n}}}$ 四捨五入到小數點後第一位是多少？', r, opts,
                 rf'${dec(m * m, 4)}{">" if m * m > n else "<"}{n}$，所以 $\sqrt{{{n}}}{"<" if m * m > n else ">"}{dec(m, 2)}$，' + ('比較靠近 ' + f'${dec(lo)}$，第二位捨去' if r == lo else '比較靠近 ' + f'${dec(hi)}$，要進位') + rf'：$\sqrt{{{n}}}\fallingdotseq{dec(r)}$。')


def range5(n):
    """√n（大數）介於哪兩個 5 的倍數之間（111 會考第 6 題的型）。"""
    v = sqrt(n)
    lo = int(floor(v / 5)) * 5
    opts = [(f'${lo}$ 和 ${lo + 5}$ 之間', True), (f'${lo + 5}$ 和 ${lo + 10}$ 之間', False), (f'${lo - 5}$ 和 ${lo}$ 之間', False),
            (f'${n // 4}$ 和 ${n // 2}$ 之間', False)]
    check_between(opts, v)
    return statement(rf'$\sqrt{{{n}}}$ 的值介於下列哪兩個數之間？', opts,
                     rf'${lo}^2={lo * lo}<{n}<{(lo + 5) ** 2}={lo + 5}^2$，所以 ${lo}<\sqrt{{{n}}}<{lo + 5}$。（備課用書 p.126 111 會考第 6 題的型）')


def calc_exact(n):
    r = int(sqrt(n))
    assert r * r == n
    return value(rf'用計算機算 $\sqrt{{{n}}}$，螢幕顯示的是多少？', r,
                 [o(str(r)), o(str(r - 2)), o(str(r + 4)), o((show(R(n, 2)), R(n, 2)))],
                 rf'輸入 ${n}$、按 SHIFT、再按 $x^2$，螢幕顯示 ${r}$；驗算 ${r}^2={n}$，這是真值，不是近似值。')


def nearest(n, cands):
    v = sqrt(n)
    d = [abs(val(c) - v) for c in cands]
    best = min(range(4), key=lambda i: d[i])
    assert best == 0 and all(d[0] < d[i] for i in range(1, 4))
    opts = [(f'${c}$', i == 0) for i, c in enumerate(cands)]
    m = L.floor1(v) + R(5, 100)
    return statement(rf'下列哪一個數最接近 $\sqrt{{{n}}}$？', opts,
                     rf'${dec(L.floor1(v))}<\sqrt{{{n}}}<{dec(L.floor1(v) + R(1, 10))}$，又 $({dec(m, 2)})^2={dec(m * m, 4)}$，所以最接近 $\sqrt{{{n}}}$ 的是 ${cands[0]}$。')


def intpart(n):
    lo = int(floor(sqrt(n)))
    return value(rf'$\sqrt{{{n}}}$ 的整數部分是多少？', lo,
                 [o(str(lo)), o(str(lo + 1)), o((show(R(n, 2)), R(n, 2))), o(str(lo - 1))],
                 rf'${lo}^2={lo * lo}<{n}<{(lo + 1) ** 2}={lo + 1}^2$，$\sqrt{{{n}}}={lo}.\cdots$，整數部分是 ${lo}$。')


def trunc6(v):
    """小數點後 6 位截斷（後面接省略號，不能四捨五入）。"""
    t = floor(v * 10 ** 6)
    return f'{int(t) // 10 ** 6}.{int(t) % 10 ** 6:06d}'


def calc_round(n):
    v = sqrt(n)
    r = L.round1(v)
    f2 = R(int(floor(v * 100)), 100)
    other = r - R(1, 10) if r > L.floor1(v) else r + R(1, 10)
    return value(rf'用計算機求 $\sqrt{{{n}}}$ 的近似值，四捨五入到小數點後第一位是多少？', r,
                 [o(dec(r)), o(dec(other)), o(dec(f2, 2)), o(dec(R(n, 10)))],
                 rf'螢幕顯示 ${trunc6(v)}\cdots$，看小數點後第二位決定捨去或進位：$\sqrt{{{n}}}\fallingdotseq{dec(r)}$。')


def which_n(r, cands):
    """√N 四捨五入到小數第一位是 r：哪一個 N 可能？"""
    rv = val(r)
    lo, hi = rv - R(5, 100), rv + R(5, 100)
    opts = [(f'$N={c}$', L.round1(sqrt(c)) == rv) for c in cands]
    assert [ok for _, ok in opts] == [True, False, False, False], opts
    return statement(rf'若 $\sqrt{{N}}$ 四捨五入到小數點後第一位是 ${r}$（$N$ 是正整數），$N$ 可能是下列哪一個？', opts,
                     rf'$\sqrt{{N}}$ 要在 ${dec(lo, 2)}$ 和 ${dec(hi, 2)}$ 之間：$({dec(lo, 2)})^2={dec(lo * lo, 4)}$、$({dec(hi, 2)})^2={dec(hi * hi, 4)}$，所以 $N$ 在這兩個數之間，只有 ${cands[0]}$。')


SLOTS = [
    slot(1, '介於哪兩個連續整數', [ints(300), ints(500), ints(90)]),
    slot(2, '介於哪兩個連續一位小數', [tenths(39), tenths(40), tenths(15)]),
    slot(3, '和中點比大小', [mid(18), mid(45), mid(27)]),
    slot(4, '用中點決定近似值', [round_given(28), round_given(33), round_given(43)]),
    slot(5, '估計大數的根號', [range5(1500), range5(3000), range5(2000)]),
    slot(6, '計算機求真值', [calc_exact(1849), calc_exact(3481), calc_exact(5329)]),
    slot(7, '最接近的一位小數', [nearest(55, ['7.4', '7.5', '7.3', '27.5']), nearest(31, ['5.6', '5.5', '5.7', '15.5']), nearest(65, ['8.1', '8.2', '8.0', '32.5'])]),
    slot(8, '整數部分', [intpart(110), intpart(130), intpart(260)]),
    slot(9, '由近似值反推', [which_n('4.7', [22, 21, 23, 47]), which_n('3.2', [10, 9, 11, 32]), which_n('5.4', [29, 28, 30, 54])]),
    slot(10, '計算機求近似值', [calc_round(140), calc_round(370), calc_round(555)]),
]

if __name__ == '__main__':
    export('g8-2-1d', '2-1 平方根的意義（4）十分逼近法與計算機 課後檢核',
           '依課本 2-1 p.64–66（十分逼近法、隨堂、計算機）、p.71–72 自我評量第 4、5 題、備課用書 p.126 111 會考第 6 題、p.127 會考觀測站題型自編換數字題', SLOTS)
