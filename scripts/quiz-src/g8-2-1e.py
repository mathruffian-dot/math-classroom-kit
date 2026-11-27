r"""2-1(5) 平方根的意義：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1e.py
範圍：先備 2-1(1)～(4)；這一堂：b²＝a 則 b 是 a 的平方根、正數有兩個互為相反數的平方根 ±√a、0 的平方根只有 0、
求整數、分數、小數、帶分數、標準分解式的平方根，區分 √a 與 a 的平方根。不用 2-1(6) 的「由平方根反求未知數」、2-2 的化簡；
依備課用書教學眉批，不評量「負數沒有平方根」。根式答案的根號內都沒有平方因數。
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


def roots_of(s, wrong_extra):
    """s 的平方根：±r。wrong_extra：第四個錯誤選項（顯示字串，前面自動加 ±）。"""
    v = val(s)
    r = sqrt(v)
    isdec = '.' in s
    rs = dec(r) if isdec else show(r)
    opts = [(f'${tex("±" + rs)}$', True), (f'${tex(rs)}$', False), (f'${tex("-" + rs)}$', False), (f'${tex("±" + wrong_extra)}$', False)]
    for t, ok in opts[3:]:
        assert not L.same(val(wrong_extra) ** 2, v)
    return statement(rf'${tex(s)}$ 的平方根是下列哪一個？', opts,
                     rf'$({tex(rs)})^2={tex(s)}$、$(-{tex(rs)})^2={tex(s)}$，正數有兩個平方根，合併記為 ${tex("±" + rs)}$。')


def neg_root(n):
    return value(rf'${n}$ 的負平方根是多少？', -sqrt(n),
                 [o(f'-√{n}'), o(f'√{n}'), o(f'-{n}'), o(f'-{n * n}')],
                 rf'${n}$ 的平方根是 $\pm\sqrt{{{n}}}$，負的那一個是 $-\sqrt{{{n}}}$。')


def pos_mixed(m, p, q):
    num = m * q + p
    a, b = int(sqrt(num)), int(sqrt(q))
    assert a * a == num and b * b == q
    return value(rf'${m}\dfrac{{{p}}}{{{q}}}$ 的正平方根是多少？', R(a, b),
                 [o(f'{a}/{b}'), o((rf'{m}+\dfrac{{\sqrt{{{p}}}}}{{{b}}}', m + sqrt(p) / b)), o(f'{num}/{q}'), o(f'-{a}/{b}')],
                 rf'${m}\dfrac{{{p}}}{{{q}}}=\dfrac{{{num}}}{{{q}}}=\left(\dfrac{{{a}}}{{{b}}}\right)^2$，平方根是 $\pm\dfrac{{{a}}}{{{b}}}$，正的是 $\dfrac{{{a}}}{{{b}}}$。')


def is_root(n, cands):
    """下列哪一個是 n 的平方根（第一個是負的平方根）。"""
    v = val(n)
    opts = [(f'${tex(c)}$', L.same(val(c) ** 2, v)) for c in cands]
    assert [ok for _, ok in opts] == [True, False, False, False], opts
    return statement(rf'下列哪一個是 ${tex(n)}$ 的平方根？', opts,
                     rf'$({tex(cands[0])})^2={tex(n)}$，所以 ${tex(cands[0])}$ 是 ${tex(n)}$ 的平方根（負平方根）；其他選項平方後都不是 ${tex(n)}$。')


def neg_sq(s):
    v = val(s)
    isdec = '.' in s
    sq = dec(v * v, 2) if isdec else show(v * v)
    return value(rf'$(-\sqrt{{{s}}})^2$ 等於多少？', v,
                 [o(s), o(f'-{s}'), o((sq, v * v)), o(f'-√{s}')],
                 rf'$(-\sqrt{{{s}}})^2=(-\sqrt{{{s}}})\times(-\sqrt{{{s}}})={tex(s)}$：負平方根的平方也等於原來的數。')


def statements(opts, expl):
    assert [ok for _, ok in opts] == [True, False, False, False], opts
    return statement('下列敘述何者正確？', opts, expl)


def diff(s):
    v = val(s)
    r = sqrt(v)
    isdec = '.' in s
    f = (lambda x: dec(x)) if isdec else show
    return value(rf'${tex(s)}$ 的兩個平方根，大的減去小的，差是多少？', 2 * r,
                 [o(f(2 * r)), o('0'), o(f(r)), o((dec(2 * v) if isdec else show(2 * v), 2 * v))],
                 rf'${tex(s)}$ 的平方根是 $\pm{tex(f(r))}$，${tex(f(r))}-(-{tex(f(r))})={tex(f(2 * r))}$。')


def ftex(fs):
    return r'\times'.join(f'{p}^{{{e}}}' if e > 1 else f'{p}' for p, e in sorted(fs.items()))


def std_roots(fs, wrong):
    N = 1
    for p, e in fs.items():
        N *= p ** e
    r = int(sqrt(N))
    opts = [(rf'$\pm{r}$', True), (f'${r}$', False), (rf'$\pm{wrong}$', False), (rf'$\pm{N}$', False)]
    assert wrong * wrong != N
    hf = {p: e // 2 for p, e in fs.items()}
    return statement(rf'${ftex(fs)}$ 的平方根是下列哪一個？', opts,
                     rf'${ftex(fs)}=({ftex(hf)})^2={r}^2$，平方根是 $\pm{r}$（正、負兩個）。')


# 第 8 題位：敘述判斷（每一個敘述的真假都用 SymPy 核對）
S1 = [(r'$-\sqrt{11}$ 是 $11$ 的平方根', True), (r'$9$ 的平方根只有 $3$', False), (r'$\sqrt{16}=\pm4$', False), (r'$1$ 的平方根只有 $1$', False)]
assert sqrt(16) == 4 and (-3) ** 2 == 9 and (-1) ** 2 == 1 and (-sqrt(11)) ** 2 == 11
S2 = [(r'$-54$ 是 $2916$ 的平方根', True), (r'$2916$ 的平方根只有 $54$', False), (r'$\sqrt{2916}=\pm54$', False), (r'$54$ 是 $1458$ 的平方根', False)]
assert (-54) ** 2 == 2916 and sqrt(2916) == 54 and 54 ** 2 != 1458
S3 = [(r'$\sqrt{36}$ 的平方根是 $\pm\sqrt{6}$', True), (r'$\sqrt{36}=\pm6$', False), (r'$36$ 的平方根只有 $6$', False), (r'$\sqrt{36}$ 的平方根是 $\pm6$', False)]
assert sqrt(36) == 6 and sqrt(6) ** 2 == sqrt(36) and 6 ** 2 != sqrt(36)

SLOTS = [
    slot(1, '正數的平方根', [roots_of('6400', '3200'), roots_of('8100', '4050'), roots_of('27.04', '0.52')]),
    slot(2, '負平方根', [neg_root(39), neg_root(22), neg_root(38)]),
    slot(3, '分數的平方根', [roots_of('36/49', '6/49'), roots_of('16/81', '4/81'), roots_of('49/64', '7/32')]),
    slot(4, '小數的平方根', [roots_of('0.09', '0.03'), roots_of('10.89', '0.33'), roots_of('7.84', '0.28')]),
    slot(5, '帶分數的正平方根', [pos_mixed(1, 40, 81), pos_mixed(3, 13, 36), pos_mixed(1, 15, 49)]),
    slot(6, '判別平方根', [is_root('6561', ['-81', '3280.5', '-3280.5', '40.5']), is_root('4761', ['-69', '2380.5', '-2380.5', '34.5']), is_root('0.0121', ['-0.11', '0.00605', '-0.0011', '0.0011'])]),
    slot(7, '(−√a)² 的值', [neg_sq('123'), neg_sq('122'), neg_sq('0.3')]),
    slot(8, '平方根的敘述', [statements(S1, r'$(-\sqrt{11})^2=11$，$-\sqrt{11}$ 是 $11$ 的負平方根。$9$ 的平方根是 $\pm3$，不只 $3$；$\sqrt{16}$ 只表示正的 $4$；$1$ 的平方根是 $\pm1$。'),
                         statements(S2, r'$(-54)^2=2916$，$-54$ 是 $2916$ 的負平方根。$2916$ 的平方根是 $\pm54$，不只 $54$；$\sqrt{2916}=54$ 只有正的；$54^2=2916$，不是 $1458$。'),
                         statements(S3, r'$\sqrt{36}=6$，$6$ 的平方根是 $\pm\sqrt{6}$。$\sqrt{36}$ 只等於 $6$；$36$ 的平方根是 $\pm6$，不只 $6$；$6^2=36$，不是 $\sqrt{36}$。')]),
    slot(9, '兩個平方根的差', [diff('81'), diff('49'), diff('6.25')]),
    slot(10, '標準分解式的平方根', [std_roots({2: 2, 3: 2, 5: 2}, 450), std_roots({3: 2, 5: 4}, 375), std_roots({2: 2, 7: 2, 11: 2}, 11858)]),
]

if __name__ == '__main__':
    export('g8-2-1e', '2-1 平方根的意義（5）平方根的意義 課後檢核',
           '依課本 2-1 p.67–68（平方根的意義、例 4 與隨堂）、p.72 自我評量第 6 題、備課用書 p.130 會考觀測站、p.132 數問速答題型自編換數字題', SLOTS)
