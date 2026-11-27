r"""2-1(3) 利用質因數分解求根號的值：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1c.py
範圍：先備 2-1(1)(2)、七上質因數分解（標準分解式）；這一堂：用質因數分解把根號內的數寫成某數的平方再求值，
根號內是標準分解式、四位數、小數、大的分數或帶分數，根號前面有負號。不用 2-1(4) 以後的十分逼近法、平方根（±）、
2-2 的化簡（根號內一定是完全平方數，答案都是整數、分數或有限小數）。
題目的數字都避開這一堂課堂頁面用過的（scripts/quiz-src/g8-2-1-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import factorint, sqrt  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g821lib', HERE / 'g8-2-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, T, o, val, tex, dec, show = L.R, L.T, L.o, L.val, L.tex, L.dec, L.show
SUP = {2: '²', 3: '³', 4: '⁴', 6: '⁶'}


def ftex(fs):
    """{2:4, 3:2} → 2^4\times3^2（LaTeX）。"""
    return r'\times'.join(f'{p}^{{{e}}}' if e > 1 else f'{p}' for p, e in sorted(fs.items()))


def half(fs):
    return {p: e // 2 for p, e in fs.items()}


def prod(fs):
    v = 1
    for p, e in fs.items():
        v *= p ** e
    return v


def std(fs):
    """√(標準分解式)。"""
    assert all(e % 2 == 0 for e in fs.values())
    N, r = prod(fs), prod(half(fs))
    return value(rf'$\sqrt{{{ftex(fs)}}}$ 等於多少？', r,
                 [o(str(r)), o(str(2 * r)), o((show(R(r, 2)), R(r, 2))), o(str(N))],
                 rf'$\sqrt{{{ftex(fs)}}}=\sqrt{{({ftex(half(fs))})^2}}={ftex(half(fs))}={r}$：每個質因數的指數除以 $2$。')


def big(N):
    fs = factorint(N)
    r = prod(half(fs))
    assert r * r == N
    return value(rf'$\sqrt{{{N}}}$ 等於多少？', r,
                 [o(str(r)), o(str(r - 1)), o(str(2 * r)), o((show(R(N, 2)), R(N, 2)))],
                 rf'質因數分解：${N}={ftex(fs)}=({ftex(half(fs))})^2$，所以 $\sqrt{{{N}}}={ftex(half(fs))}={r}$。')


def decimal(s):
    """√(小數)：化成分母是 100 的分數。"""
    v = val(s)
    r = sqrt(v)
    n100 = int(v * 100)
    a = int(sqrt(n100))
    assert a * a == n100
    return value(rf'$\sqrt{{{s}}}$ 等於多少？', r,
                 [o(dec(r)), o(dec(r / 10, 2)), o(str(a)), o(dec(v / 2, 3) if (v * 2000) % 1 == 0 else (show(v / 2), v / 2))],
                 rf'$\sqrt{{{s}}}=\sqrt{{\dfrac{{{n100}}}{{100}}}}=\sqrt{{\left(\dfrac{{{a}}}{{10}}\right)^2}}=\dfrac{{{a}}}{{10}}={dec(r)}$。分母 $100$ 開根號是 $10$。')


def group(fs, wrongs):
    """√(標準分解式) 寫成哪一個：判斷正確的分組。"""
    good = ftex(half(fs))
    N = prod(fs)
    opts = [(f'${good}$', prod(half(fs)), sqrt(N))] + [(f'${ftex(w)}$', prod(w), sqrt(N)) for w in wrongs]
    return statement(rf'$\sqrt{{{ftex(fs)}}}$ 等於下列哪一個？', opts,
                     rf'把質因數平分成一模一樣的兩組：$\sqrt{{{ftex(fs)}}}=\sqrt{{({good})^2}}={good}$。每個指數都要除以 $2$。')


def which_sq(good, bads):
    opts = [(f'${ftex(good)}$', True)] + [(f'${ftex(b)}$', False) for b in bads]
    for t, ok in [(good, True)] + [(b, False) for b in bads]:
        n = prod(t)
        assert (int(sqrt(n)) ** 2 == n) == ok
    return statement('下列哪一個是完全平方數？', opts, rf'每個質因數的指數都是偶數，才能平分成一模一樣的兩組：${ftex(good)}=({ftex(half(good))})^2$。其他選項都有指數是奇數。')


def frac(p, q):
    v = R(p, q)
    return value(rf'$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 等於多少？', v,
                 [o(f'{p}/{q}'), o(f'{p * p}/{q * q}'), o(f'{p}/{q * q}'), o(f'{p * p}/{q}')],
                 rf'${p * p}={ftex(factorint(p * p))}=({p})^2$，${q * q}={ftex(factorint(q * q))}=({q})^2$，所以 $\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\dfrac{{{p}}}{{{q}}}$。')


def mixed(m, p, q):
    num = m * q + p
    a, b = int(sqrt(num)), int(sqrt(q))
    assert a * a == num and b * b == q
    r = R(a, b)
    return value(rf'$\sqrt{{{m}\dfrac{{{p}}}{{{q}}}}}$ 等於多少？', r,
                 [o(f'{a}/{b}'), o((rf'{m}+\dfrac{{\sqrt{{{p}}}}}{{{b}}}', m + sqrt(p) / b)), o(f'{num}/{q}'), o(f'{a}/{q}')],
                 rf'帶分數先化成假分數：$\sqrt{{\dfrac{{{num}}}{{{q}}}}}=\sqrt{{\left(\dfrac{{{a}}}{{{b}}}\right)^2}}=\dfrac{{{a}}}{{{b}}}$（${num}={a}^2$、${q}={b}^2$）。')


def neg_dec(s):
    v = val(s)
    r = sqrt(v)
    return value(rf'$-\sqrt{{{s}}}$ 等於多少？', -r,
                 [o('-' + dec(r)), o(dec(r)), o('-' + dec(r / 10, 2)), o('-' + str(int(r * 10)))],
                 rf'$\sqrt{{{s}}}=\sqrt{{\dfrac{{{int(v * 100)}}}{{100}}}}={dec(r)}$，前面的負號留著：$-{dec(r)}$。')


def find_exp(p, q, r_):
    """√(p^a × q²)＝r_，求 a。"""
    fs = factorint(r_)
    a = 2 * fs.get(p, 0)
    assert set(fs) <= {p, q} and fs.get(q, 0) == 1 and a > 0
    opts = [o(str(a)), o(str(a // 2)), o(str(a + 2)), o(str(2 * a))]
    return value(rf'若 $\sqrt{{{p}^a\times{q}^2}}={r_}$，則 $a$ 是多少？', a, opts,
                 rf'${r_}={ftex(fs)}$，平方後是 ${r_}^2={ftex({k: 2 * e for k, e in fs.items()})}$，所以 $a={a}$。')


SLOTS = [
    slot(1, '√(標準分解式) 的值', [std({2: 4, 3: 2, 5: 2}), std({2: 2, 5: 4}), std({3: 2, 7: 4})]),
    slot(2, '質因數分解求根號', [big(1764), big(2304), big(3969)]),
    slot(3, '√(小數) 的值', [decimal('2.89'), decimal('5.29'), decimal('0.64')]),
    slot(4, '分成兩組寫成平方', [group({2: 6, 7: 2}, [{2: 6, 7: 1}, {2: 3, 7: 2}, {2: 4, 7: 1}]),
                         group({2: 2, 3: 6}, [{2: 2, 3: 3}, {2: 1, 3: 6}, {2: 1, 3: 2}]),
                         group({2: 2, 3: 2, 11: 2}, [{2: 2, 3: 2, 11: 1}, {2: 1, 3: 1, 11: 2}, {2: 1, 3: 2, 11: 1}])]),
    slot(5, '由標準分解式判斷完全平方數', [which_sq({2: 4, 3: 2}, [{2: 3, 3: 2}, {2: 4, 3: 1}, {2: 1, 3: 4}]),
                              which_sq({3: 2, 5: 4}, [{3: 3, 5: 4}, {3: 2, 5: 3}, {3: 1, 5: 1}]),
                              which_sq({2: 2, 7: 2}, [{2: 1, 7: 2}, {2: 2, 7: 1}, {2: 3, 7: 3}])]),
    slot(6, '四位數的根號', [big(2116), big(3364), big(4225)]),
    slot(7, '大分數的根號', [frac(18, 25), frac(14, 17), frac(20, 27)]),
    slot(8, '帶分數的根號', [mixed(1, 57, 64), mixed(2, 14, 25), mixed(1, 17, 64)]),
    slot(9, '根號前有負號的小數', [neg_dec('20.25'), neg_dec('12.96'), neg_dec('1.69')]),
    slot(10, '反推指數', [find_exp(2, 11, 44), find_exp(2, 3, 96), find_exp(7, 2, 98)]),
]

if __name__ == '__main__':
    export('g8-2-1c', '2-1 平方根的意義（3）利用質因數分解求根號的值 課後檢核',
           '依課本 2-1 p.63（例 3 與隨堂）、p.71 自我評量第 3 題、備課用書 p.125、p.133 會考觀測站題型自編換數字題', SLOTS)
