r"""2-1(6) 平方根的應用與總複習：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1f.py
範圍：2-1(1)～(5) 全部，加上這一堂：已知正（負）平方根反求被開方的數、式子中的未知數（一元一次方程式），
綜合判斷關於根號與平方根的敘述。不用 2-2 的化簡與根式運算；不評量「負數沒有平方根」。
題目的數字都避開這一堂課堂頁面用過的（scripts/quiz-src/g8-2-1-dupcheck.py 檢查）。
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Symbol, solve, sqrt  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g821lib', HERE / 'g8-2-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, T, o, val, tex, dec, show = L.R, L.T, L.o, L.val, L.tex, L.dec, L.show
x = Symbol('x')


def lin(p, q):
    return f'{p if p != 1 else ""}x{"+" if q > 0 else "-"}{abs(q)}'


def from_pos(s):
    """若 s 是 a 的正平方根，a＝？"""
    v = val(s)
    isdec = '.' in s
    sq = dec(v * v, 2) if isdec else show(v * v)
    return value(rf'若 ${tex(s)}$ 是 $a$ 的正平方根，則 $a$ 是多少？', v * v,
                 [o((sq, v * v)), o(f'√{s}' if '/' not in s else f'√({s})'), o((dec(2 * v) if isdec else show(2 * v), 2 * v)), o((f'-{sq}', -v * v))],
                 rf'${tex(s)}$ 是 $a$ 的平方根，就是 $({tex(s)})^2=a$，所以 $a={tex(sq)}$。')


def from_neg(s):
    """若 −s 是 a 的負平方根，a＝？"""
    v = val(s)
    isdec = '.' in s
    sq = dec(v * v, 2) if isdec else show(v * v)
    return value(rf'若 $-{tex(s)}$ 是 $a$ 的負平方根，則 $a$ 是多少？', v * v,
                 [o((sq, v * v)), o((f'-{sq}', -v * v)), o((dec(-2 * v) if isdec else show(-2 * v), -2 * v)), o(f'√{s}')],
                 rf'$(-{tex(s)})^2={tex(sq)}$，所以 $a={tex(sq)}$（負平方根是負的，原來的數 $a$ 是正的）。')


def from_lin(root, p, q, kind):
    """root 是 p·x＋q 的（正／負／±）平方根，求 x。錯誤選項：忘了平方、平方後移項沒變號、只除一部分。"""
    rv = abs(root)
    want = solve(p * x + q - rv * rv, x)[0]
    w1 = solve(p * x + q - root, x)[0]          # 忘了平方
    w2 = solve(p * x - q - rv * rv, x)[0]       # 移項沒變號
    w3 = solve(p * x + q + rv * rv, x)[0]       # 把平方寫成負的
    word = {'pos': '正平方根', 'neg': '負平方根', 'pm': '平方根'}[kind]
    rt = {'pos': str(root), 'neg': str(root), 'pm': rf'\pm{rv}'}[kind]
    opts = [o((show(want), want)), o((show(w1), w1)), o((show(w2), w2)), o((show(w3), w3))]
    return value(rf'若 ${rt}$ 是 ${lin(p, q)}$ 的{word}，則 $x$ 是多少？', want, opts,
                 rf'${lin(p, q)}=({rt if kind != "pm" else rf"\pm{rv}"})^2={rv * rv}$，${p if p != 1 else ""}x={rv * rv - q}$，$x={tex(show(want))}$。')


def tf4(opts, expl):
    assert [ok for _, ok in opts] == [True, False, False, False], opts
    return statement('下列敘述何者正確？', opts, expl)


def between(s):
    v = sqrt(val(s))
    lo, hi = L.lohi(v)
    opts = [(f'${lo}<a<{hi}$', True), (f'${hi}<a<{hi + 1}$', False), (f'${int(val(s))}<a<{int(val(s)) + 1}$', False), (f'${lo * 5}<a<{lo * 5 + 1}$', False)]
    for t, ok in opts:
        a_, b_ = map(int, re.findall(r'(\d+)', t.split('<')[0]) + re.findall(r'(\d+)', t.split('<')[-1]))
        assert (a_ < v < b_) == ok, t
    return statement(rf'若 $a$ 是 ${s}$ 的正平方根，則下列關係式何者正確？', opts,
                     rf'${lo}^2={lo * lo}<{s}<{hi * hi}={hi}^2$，所以 ${lo}<a<{hi}$。（備課用書 p.131 97 基測 II 第 12 題的型）')


def combo(m, k):
    """(−√m)² ＋ √((−k)²)。"""
    v = m + k
    return value(rf'$(-\sqrt{{{m}}})^2+\sqrt{{(-{k})^2}}$ 等於多少？', v,
                 [o(str(v)), o(str(m - k)), o(str(k - m)), o(str(-v))],
                 rf'$(-\sqrt{{{m}}})^2={m}$，$\sqrt{{(-{k})^2}}={k}$（開出來是正數），和是 ${v}$。')


def nearest(n, cands):
    v = sqrt(n)
    d = [abs(c - v) for c in cands]
    assert all(d[0] < d[i] for i in range(1, 4))
    lo = int(v)
    return statement(rf'下列哪一個數最接近 ${n}$ 的正平方根？', [(f'${c}$', i == 0) for i, c in enumerate(cands)],
                     rf'${lo}^2={lo * lo}$、${lo + 1}^2={(lo + 1) ** 2}$，又 $({lo}.5)^2={dec(R(2 * lo + 1, 2) ** 2, 2)}{">" if R(2 * lo + 1, 2) ** 2 > n else "<"}{n}$，所以 $\sqrt{{{n}}}$ 最接近 ${cands[0]}$。（備課用書 p.129 會考觀測站的型）')


def two_step(r, q1, q2):
    """若 r 是 x＋q1 的正平方根，則 x＋q2 的平方根是？"""
    xv = r * r - q1
    t = xv + q2
    s = int(sqrt(t))
    assert s * s == t
    opts = [(rf'$\pm{s}$', True), (f'${s}$', False), (rf'$\pm{t}$', False), (rf'$\pm{2 * s}$', False)]
    return statement(rf'若 ${r}$ 是 $x{"+" if q1 > 0 else "-"}{abs(q1)}$ 的正平方根，則 $x{"+" if q2 > 0 else "-"}{abs(q2)}$ 的平方根是下列哪一個？', opts,
                     rf'$x{"+" if q1 > 0 else "-"}{abs(q1)}={r}^2={r * r}$，$x={xv}$；$x{"+" if q2 > 0 else "-"}{abs(q2)}={t}$，平方根是 $\pm{s}$。')


# 第 6 題位：敘述判斷（每一個敘述都用 SymPy 核對）
A1 = [(r'$(\sqrt{70})^2=70$', True), (r'$\sqrt{144}=\pm12$', False), (r'$\sqrt{81}$ 的負平方根是 $-9$', False), (r'$2\dfrac{1}{4}$ 的平方根是 $\pm2\dfrac{1}{2}$', False)]
assert sqrt(70) ** 2 == 70 and sqrt(144) == 12 and (-9) ** 2 != sqrt(81) and (R(5, 2)) ** 2 != R(9, 4)
A2 = [(r'$-\sqrt{16}=-4$', True), (r'$\sqrt{(-4)^2}=-4$', False), (r'$(-4)^2=-16$', False), (r'$16$ 只有一個平方根', False)]
assert -sqrt(16) == -4 and sqrt((-4) ** 2) == 4 and (-4) ** 2 == 16
A3 = [(r'$0.0025$ 的平方根是 $\pm0.05$', True), (r'$\sqrt{0.0025}=\pm0.05$', False), (r'$0.0025$ 的平方根是 $\pm0.005$', False), (r'$(-\sqrt{0.0025})^2=-0.0025$', False)]
assert R(5, 100) ** 2 == R(25, 10000) and R(5, 1000) ** 2 != R(25, 10000) and (-sqrt(R(25, 10000))) ** 2 == R(25, 10000)

SLOTS = [
    slot(1, '由正平方根求原數', [from_pos('61'), from_pos('5.7'), from_pos('2/3')]),
    slot(2, '由負平方根求原數', [from_neg('77'), from_neg('35'), from_neg('0.6')]),
    slot(3, '正平方根求未知數', [from_lin(5, 2, 3, 'pos'), from_lin(8, 2, -4, 'pos'), from_lin(4, 5, 1, 'pos')]),
    slot(4, '負平方根求未知數', [from_lin(-6, 4, -8, 'neg'), from_lin(-4, 3, 1, 'neg'), from_lin(-10, 5, 25, 'neg')]),
    slot(5, '±平方根求未知數', [from_lin(7, 2, 5, 'pm'), from_lin(9, 3, -6, 'pm'), from_lin(12, 4, -4, 'pm')]),
    slot(6, '根號與平方根的敘述', [tf4(A1, r'$(\sqrt{70})^2=70$ 正確。$\sqrt{144}=12$ 只有正的；$\sqrt{81}=9$，負平方根是 $-3$；$2\dfrac{1}{4}=\dfrac{9}{4}$，平方根是 $\pm\dfrac{3}{2}$。'),
                             tf4(A2, r'$-\sqrt{16}=-4$ 正確。$\sqrt{(-4)^2}=\sqrt{16}=4$；$(-4)^2=16$；$16$ 的平方根有 $\pm4$ 兩個。'),
                             tf4(A3, r'$0.05^2=0.0025$，$0.0025$ 的平方根是 $\pm0.05$ 正確。$\sqrt{0.0025}=0.05$ 只有正的；$0.005^2=0.000025$；$(-\sqrt{0.0025})^2=0.0025$。')]),
    slot(7, '正平方根介於哪兩個整數', [between('120.5'), between('50.2'), between('300.8')]),
    slot(8, '根號與平方的綜合計算', [combo(7, 3), combo(5, 6), combo(10, 2)]),
    slot(9, '最接近的整數', [nearest(310, [18, 17, 19, 155]), nearest(200, [14, 15, 13, 100]), nearest(600, [24, 25, 23, 300])]),
    slot(10, '兩步驟：先求 x 再求平方根', [two_step(4, -3, 6), two_step(3, 1, 8), two_step(6, -5, 8)]),
]

if __name__ == '__main__':
    export('g8-2-1f', '2-1 平方根的意義（6）平方根的應用與總複習 課後檢核',
           '依課本 2-1 p.69（例 5 與隨堂）、p.70 重點回顧、p.71–72 自我評量、備課用書 p.129、p.131、p.132、p.134 題型自編換數字題', SLOTS)
