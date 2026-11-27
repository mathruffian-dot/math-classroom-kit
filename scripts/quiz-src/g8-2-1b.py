r"""2-1(2) √(a²) 的值與完全平方數：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1b.py
範圍：先備 2-1(1)（√a 的意義、(√a)²＝a、比大小）；這一堂：a＞0 時 √(a²)＝a、√((−a)²)＝a（只出數字）、
根號內是平方數（整數、分數、小數、帶分數）、完全平方數。不用 2-1(3) 的質因數分解（根號內的數都可以由 1～30 的平方直接看出）、
十分逼近法、平方根（±、負平方根）、2-2 的化簡；不出 √(a²)＝|a| 的結論。
題目的數字都避開這一堂課堂頁面用過的（scripts/quiz-src/g8-2-1-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import sqrt  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g821lib', HERE / 'g8-2-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, T, o, val, tex, dec, show = L.R, L.T, L.o, L.val, L.tex, L.dec, L.show


def num_t(v, d=1):
    """整數、分數照 show；有限小數題用 dec。"""
    v = L.nsimplify(v)
    return tex(show(v))


def sq_of(n):
    """√(n²)：n 是整數或小數字串。"""
    v = val(n)
    isdec = '.' in str(n)
    sq2, dbl = (dec(v * v, 2), dec(2 * v)) if isdec else (show(v * v), show(2 * v))
    return value(rf'$\sqrt{{{tex(n)}^2}}$ 等於多少？', v,
                 [o(str(n)), o((sq2, v * v)), o((rf'\sqrt{{{tex(n)}}}', sqrt(v))), o((dbl, 2 * v))],
                 rf'$a>0$ 時 $\sqrt{{a^2}}=a$：$\sqrt{{{tex(n)}^2}}={tex(n)}$。（平方、開根號一來一回，回到原來的數。）')


def sq_frac(p, q):
    v = R(p, q)
    return value(rf'$\sqrt{{\left(\dfrac{{{p}}}{{{q}}}\right)^2}}$ 等於多少？', v,
                 [o(f'{p}/{q}'), o(f'{p * p}/{q * q}'), o(f'{2 * p}/{q}' if (2 * p) % q else str(2 * p // q)), o(f'{q}/{p}')],
                 rf'$\sqrt{{\left(\dfrac{{{p}}}{{{q}}}\right)^2}}=\dfrac{{{p}}}{{{q}}}$。')


def frac_sq(p, q):
    """√(p²/q²)：先寫成 (p/q)²。"""
    v = R(p, q)
    return value(rf'$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 等於多少？', v,
                 [o(f'{p}/{q}'), o(f'{p * p}/{q * q}'), o(f'{p}/{q * q}'), o(f'{p * p}/{q}')],
                 rf'${p * p}={p}^2$、${q * q}={q}^2$，$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\sqrt{{\left(\dfrac{{{p}}}{{{q}}}\right)^2}}=\dfrac{{{p}}}{{{q}}}$。')


def neg_sq(n):
    """√((−n)²)。"""
    v = val(n)
    isdec = '.' in str(n)
    sq = dec(v * v, 2) if isdec else show(v * v)
    return value(rf'$\sqrt{{(-{tex(n)})^2}}$ 等於多少？', v,
                 [o(str(n)), o(f'-{n}'), o((sq, v * v)), o((f'-{sq}', -v * v))],
                 rf'$(-{tex(n)})^2={tex(sq)}={tex(n)}^2$，所以 $\sqrt{{(-{tex(n)})^2}}=\sqrt{{{tex(n)}^2}}={tex(n)}$（開出來是正數）。')


def perfect(n):
    r = int(sqrt(n))
    assert r * r == n
    return value(rf'$\sqrt{{{n}}}$ 等於多少？', r,
                 [o(str(r)), o((show(R(n, 2)), R(n, 2))), o(str(r + 1)), o(str(r - 1))],
                 rf'${r}^2={n}$，所以 $\sqrt{{{n}}}=\sqrt{{{r}^2}}={r}$。（試平方：${n}$ 的個位數是 ${n % 10}$，平方後個位數是 ${n % 10}$ 的整數，個位數只可能是 ' + '、'.join(f'${d}$' for d in range(10) if d * d % 10 == n % 10) + '。）')


def which_square(good, bads):
    opts = [(f'${good}$', True)] + [(f'${b}$', False) for b in bads]
    for t, ok in opts:
        k = int(t.strip('$'))
        assert (int(sqrt(k)) ** 2 == k) == ok, t
    r = int(sqrt(good))
    return statement('下列哪一個是完全平方數？', opts, rf'${good}={r}^2$ 是完全平方數；其他三個都不是任何整數的平方（夾在兩個相鄰的完全平方數之間）。')


def tile(n, what='一塊正方形地磚的面積是 {n} 平方公分', unit='公分'):
    r = int(sqrt(n))
    assert r * r == n
    return value(what.format(n=f'${n}$') + f'，它的邊長是多少{unit}？', r,
                 [o(str(r)), o((show(R(n, 2)), R(n, 2))), o((show(R(n, 4)), R(n, 4))), o(str(r + 2))],
                 rf'邊長是 $\sqrt{{{n}}}=\sqrt{{{r}^2}}={r}$ ' + unit + '。（邊長要由面積開根號；周長除以 4 才是邊長，面積除以 4 不是。）')


def mixed(m, p, q):
    """√(m p/q)：帶分數先化成假分數。"""
    num = m * q + p
    r = sqrt(R(num, q))
    a, b = int(sqrt(num)), int(sqrt(q))
    assert a * a == num and b * b == q
    return value(rf'$\sqrt{{{m}\dfrac{{{p}}}{{{q}}}}}$ 等於多少？', r,
                 [o(f'{a}/{b}'), o((rf'{m}+\dfrac{{\sqrt{{{p}}}}}{{{b}}}', m + sqrt(p) / b)), o(f'{num}/{q}'), o(f'{a}/{q}')],
                 rf'$\sqrt{{{m}\dfrac{{{p}}}{{{q}}}}}=\sqrt{{\dfrac{{{num}}}{{{q}}}}}=\sqrt{{\left(\dfrac{{{a}}}{{{b}}}\right)^2}}=\dfrac{{{a}}}{{{b}}}$。帶分數要先化成假分數，不能拆成整數部分和分數部分分別開根號。')


def neg_out(p, q):
    """−√(p²/q²)。"""
    v = -R(p, q)
    return value(rf'$-\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 等於多少？', v,
                 [o(f'-{p}/{q}'), o(f'{p}/{q}'), o(f'-{p * p}/{q * q}'), o(f'{p * p}/{q * q}')],
                 rf'先算根號：$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\dfrac{{{p}}}{{{q}}}$，前面的負號留著：$-\dfrac{{{p}}}{{{q}}}$。')


def add2(a, b):
    """√(a²)＋√(b²)，其中一個是負數的平方。"""
    A, B = abs(a), abs(b)
    v = A + B
    ta = f'({a})^2' if a < 0 else f'{a}^2'
    tb = f'({b})^2' if b < 0 else f'{b}^2'
    s = a + b
    opts = [o(str(v)), o(str(s)), o(str(-s)), o((rf'\sqrt{{{a * a + b * b}}}', sqrt(a * a + b * b)))]
    return value(rf'$\sqrt{{{ta}}}+\sqrt{{{tb}}}$ 等於多少？', v, opts,
                 rf'$\sqrt{{{ta}}}={A}$、$\sqrt{{{tb}}}={B}$（根號開出來是正數），和是 ${v}$。')


SLOTS = [
    slot(1, '√(a²) 的值', [sq_of(37), sq_of(38), sq_of('0.9')]),
    slot(2, '√(分數²) 的值', [sq_frac(6, 13), sq_frac(5, 9), sq_frac(2, 11)]),
    slot(3, '根號內是平方分數', [frac_sq(6, 11), frac_sq(9, 20), frac_sq(8, 13)]),
    slot(4, '√((−a)²) 的值', [neg_sq(57), neg_sq(41), neg_sq('1.9')]),
    slot(5, '完全平方數的根號', [perfect(441), perfect(484), perfect(625)]),
    slot(6, '認識完全平方數', [which_square(1681, [1680, 1620, 1690]), which_square(1089, [1000, 1090, 1100]), which_square(2601, [2600, 2610, 2620])]),
    slot(7, '由面積求邊長（應用）', [tile(676), tile(729, '一個正方形花圃的面積是 {n} 平方公尺', '公尺'), tile(1024, '一張正方形色紙的面積是 {n} 平方公分')]),
    slot(8, '帶分數的根號', [mixed(2, 7, 9), mixed(1, 13, 36), mixed(3, 6, 25)]),
    slot(9, '根號前面有負號', [neg_out(5, 8), neg_out(3, 7), neg_out(7, 4)]),
    slot(10, '√(a²) 的加法', [add2(-107, 116), add2(119, -101), add2(-124, 109)]),
]

if __name__ == '__main__':
    export('g8-2-1b', '2-1 平方根的意義（2）√(a²) 的值與完全平方數 課後檢核',
           '依課本 2-1 p.61–62（例 2、補給站、完全平方數與隨堂）、p.71 自我評量第 3 題、備課用書 p.123–124 會考觀測站題型自編換數字題', SLOTS)
