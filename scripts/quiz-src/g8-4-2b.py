r"""4-2(2) x²＋mx 的配方：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2b.py
範圍：4-2(1) 平方根解法＋這一堂：x²±mx 加上 (m/2)² 配成 (x±m/2)²（m 是整數或分數）、拼正方形（附件 8）、
完全平方式的意義、反推完全平方式缺的係數（會考觀測站）。不用「配方法解方程式」（4-2(3)）與公式解。
題目的式子都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-4-2-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, Symbol, expand, nsimplify  # noqa: E402

from quizlib import export, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g842lib', HERE / 'g8-4-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
B = Symbol('B')
R = Rational
rt, npick, pt = L.rt, L.npick, L.pt


def mono(m_):
    """x²＋mx 的 LaTeX（m 可為分數）。"""
    return pt(x**2 + m_ * x)


def box(m_, wrongs=()):
    """x²＋mx＋□ 是完全平方式，□＝？"""
    m_ = nsimplify(m_)
    h = m_ / 2
    want = h**2
    return L.box_item(x**2 + m_ * x + B, B, f'{mono(m_)}+\\square', list(wrongs) + [abs(m_), abs(h), m_**2, 2 * abs(m_), m_**2 / 2],
                      rf'一次項係數 ${rt(m_)}$ 的一半是 ${rt(h)}$，□＝$\left({rt(abs(h))}\right)^2={rt(want)}$：${mono(m_)}+{rt(want)}=({L.xh(h)})^2$。')


def half(m_, wrongs=()):
    """x²＋mx＋□＝(x±△)²，△＝？（△ 取正）"""
    m_ = nsimplify(m_)
    h = abs(m_) / 2
    sign = '+' if m_ > 0 else '-'
    return value(rf'${mono(m_)}+{rt(h * h)}=(x{sign}\triangle)^2$，$\triangle$ 是多少？', h, npick(h, list(wrongs) + [h * h, abs(m_), 2 * abs(m_), -h]),
                 rf'${mono(m_)}+{rt(h * h)}=x^2{sign}2\cdot x\cdot{rt(h)}+\left({rt(h)}\right)^2=(x{sign}{rt(h)})^2$，$\triangle={rt(h)}$。')


def find_m(c_):
    """x²＋mx＋c 是完全平方式，m 的正值。"""
    s = nsimplify(c_)**R(1, 2)
    want = 2 * s
    return value(rf'若 $x^2+mx+{rt(c_)}$ 是一個完全平方式，$m$ 的正值是多少？', want, npick(want, [s, c_, 2 * c_, c_ / 2]),
                 rf'${rt(c_)}=\left({rt(s)}\right)^2$，$x^2\pm2\cdot x\cdot{rt(s)}+\left({rt(s)}\right)^2=(x\pm{rt(s)})^2$，$m=\pm{rt(want)}$，正值是 ${rt(want)}$。')


def lead_sq(a, b_, wrongs=()):
    """ax²＋bx＋□（a 是平方數）是完全平方式。"""
    s = nsimplify(a)**R(1, 2)
    want = (nsimplify(b_) / (2 * s))**2
    return L.box_item(a * x**2 + b_ * x + B, B, f'{pt(a * x**2 + b_ * x)}+\\square', list(wrongs) + [abs(b_) / 2, (nsimplify(b_) / 2)**2, (nsimplify(b_) / (2 * a))**2, abs(b_) / (2 * s)],
                      rf'${pt(a * x**2)}=({rt(s)}x)^2$，${pt(b_ * x)}={"-" if b_ < 0 else ""}2\cdot{rt(s)}x\cdot{rt(abs(b_) / (2 * s))}$，□＝$\left({rt(abs(b_) / (2 * s))}\right)^2={rt(want)}$。')


def tiles(k_):
    want = R(k_, 2)**2
    item = value(rf'有 $1$ 個邊長為 $x$ 的正方形與 ${k_}$ 個長為 $x$、寬為 $1$ 的長方形。把長方形平分成兩組，分別排在正方形相鄰的兩邊（如課本 p.163 的拼法），還需要幾個邊長為 $1$ 的小正方形，才能把角落補成一個大的正方形？',
                 want, npick(want, [k_, R(k_, 2), k_ * k_, 2 * k_]),
                 rf'長方形平分成兩組，每組 ${k_ // 2}$ 個放在正方形的兩側，角落缺 ${k_ // 2}\times{k_ // 2}={want}$ 個小正方形：$x^2+{k_}x+{want}=(x+{k_ // 2})^2$。')
    return with_figure(item, L.svg_tiles(k_))


def add_k(b_, c_):
    """x²＋bx＋c 再加上 k 配成完全平方式。"""
    want = R(b_, 2)**2 - c_
    return value(rf'若 ${pt(x**2 + b_ * x + c_)}$ 再加上常數 $k$ 後，可以配成完全平方式，$k$ 是多少？', want,
                 npick(want, [R(b_, 2)**2, R(b_, 2)**2 + c_, -want, c_]),
                 rf'${pt(x**2 + b_ * x)}+{rt(R(b_, 2)**2)}=({L.xh(R(b_, 2))})^2$，所以 ${c_}+k={rt(R(b_, 2)**2)}$，$k={rt(want)}$。（備課用書 p.247 會考觀測站的型）')


def which_square(true_, falses):
    opts = [(f'${pt(true_)}$', True)] + [(f'${pt(f)}$', False) for f in falses]
    for f in [true_] + falses:
        ok = L.disc(f) == 0
        assert ok == (f is true_), f
    return statement('下列哪一個是完全平方式？', opts,
                     rf'${pt(true_)}=({L.xh(L.completed(true_)[0])})^2$：常數項是一次項係數一半的平方。其他的常數項都不是一次項係數一半的平方。')


def pm(c_):
    s = nsimplify(c_)**R(1, 2)
    t = 2 * s
    opts = [(rf'$m=\pm{rt(t)}$', True), (rf'$m={rt(t)}$', False), (rf'$m=\pm{rt(s)}$', False), (rf'$m={rt(c_)}$', False)]
    return statement(rf'若 $x^2+mx+{rt(c_)}$ 可以配成完全平方式，則下列何者正確？', opts,
                     rf'$(x+{rt(s)})^2$ 與 $(x-{rt(s)})^2$ 都可以：$m={rt(t)}$ 或 $m=-{rt(t)}$，寫成 $m=\pm{rt(t)}$。（備課用書 p.259 數問速答的型）')


SLOTS = [
    slot(1, 'x²＋mx 配方（m 是偶數）', [box(74), box(-158), box(32)]),
    slot(2, 'x²＋mx 配方（m 是奇數）', [box(13), box(-15), box(17)]),
    slot(3, 'x²＋mx 配方（m 是分數）', [box(R(2, 11)), box(-R(1, 2)), box(R(6, 5))]),
    slot(4, '配成 (x±△)² 的 △', [half(40), half(-R(4, 5)), half(-R(8, 3))]),
    slot(5, '反推一次項係數', [find_m(196), find_m(324), find_m(R(25, 16))]),
    slot(6, 'x² 的係數不是 1 的完全平方式', [lead_sq(9, 198), lead_sq(25, -350), lead_sq(16, 200)]),
    slot(7, '拼成大正方形', [tiles(116), tiles(68), tiles(20)]),
    slot(8, '再加上一個數配方', [add_k(-58, 800), add_k(-62, 900), add_k(138, 4770)]),
    slot(9, '認出完全平方式', [
        which_square(x**2 + 34 * x + 289, [x**2 + 34 * x + 578, x**2 + 17 * x + 289, x**2 + 34 * x + 34]),
        which_square(x**2 + 16 * x + 64, [x**2 + 16 * x + 256, x**2 + 8 * x + 64, x**2 + 16 * x + 32]),
        which_square(x**2 - 38 * x + 361, [x**2 - 38 * x + 722, x**2 - 19 * x + 361, x**2 - 38 * x + 38]),
    ]),
    slot(10, '完全平方式的 m', [pm(484), pm(4489), pm(441)]),
]

if __name__ == '__main__':
    export('g8-4-2b', '4-2 配方法與公式解（2）x²＋mx 的配方 課後檢核',
           '依課本 4-2 p.163–165（拼正方形、例 3 與隨堂、結論）、p.178 自我評量第 2 題、備課用書 p.245–247、p.259 題型自編換數字題', SLOTS)
