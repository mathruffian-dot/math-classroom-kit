r"""1-3(1) 單項式的乘法與一次式相乘：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3a.py
範圍：先備七上指數記法、分配律、1-1 乘法公式、1-2 多項式；這一堂：單項式乘以單項式（係數乘係數、文字乘文字）、
單項式乘以多項式、一次式乘以一次式（分配律、面積圖）。不出直式乘法、二次式乘以一次式（1-3(2)），也不出除法。
題目的式子都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-1-3-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import expand  # noqa: E402

from quizlib import export, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d


def xp(k):
    return 'x' if k == 1 else f'x^{{{k}}}'


def pp(v):
    """負數加括號。"""
    return f'({v})' if v < 0 else f'{v}'


def mono(a, ak, b, bk, at, bt):
    """單項式乘以單項式：(a x^ak)·(b x^bk)，at、bt 是題目上的寫法。"""
    want = a * b * x**(ak + bk)
    wrong = [(a + b) * x**(ak + bk), a * b * x**(ak * bk) if ak * bk != ak + bk else a * b * x**(ak + bk + 1), -a * b * x**(ak + bk), a * b * x**max(ak, bk)]
    return L.expand_q(rf'{at}\cdot {bt}', want, wrong, rf'係數 ${a}\times{pp(b)}={a * b}$，文字 ${xp(ak)}\cdot {xp(bk)}={xp(ak + bk)}$')


def square(a, k, tex):
    """(a x^k)²。"""
    want = a * a * x**(2 * k)
    return L.expand_q(f'{tex}^2', want, [-a * a * x**(2 * k), 2 * a * x**(2 * k), a * a * x**k, a * x**(2 * k)],
                      rf'${tex}^2={tex}\cdot{tex}$，係數 ${a}\times{pp(a)}={a * a}$，文字 ${xp(k)}\cdot {xp(k)}={xp(2 * k)}$')


def dist(m, mt, poly, pt, front=True):
    """單項式乘以多項式：front＝單項式在前。"""
    want = expand(m * poly)
    stem = f'{mt}({pt})' if front else f'({pt})\\cdot {mt}'
    return L.expand_q(stem, want, L.wrong_dist(m, poly), L.partial_expl(m, poly))


def coef_dist(m, mt, poly, pt, k):
    want = L.coeff(m * poly, k)
    p = expand(poly)
    single = [L.coeff(p, j) for j in range(3)]
    return L.coef_q(f'${mt}({pt})$ 乘開後，$x^{k}$ 項的係數是多少？' if k > 1 else f'${mt}({pt})$ 乘開後，$x$ 項的係數是多少？', m * poly, k,
                    [-want, want + 1] + [c for c in single if c != 0], f'只要找乘出來是 $x^{k if k > 1 else 1}$ 的那一項：${ptex(expand(m * poly))}$，係數是 ${want}$。')


def binom(f, ft, g, gt):
    want = expand(f * g)
    return L.expand_q(f'({ft})({gt})', want, L.wrong_binom(f, g), L.partial_expl(f, g))


def cross(f, ft, g, gt):
    a, b = L.lin_terms(f)
    c, dd = L.lin_terms(g)
    want = a * dd + b * c
    return L.coef_q(f'$({ft})({gt})$ 乘開、合併同類項後，$x$ 項的係數是多少？', f * g, 1, [a * dd - b * c, -want, b * dd, a * dd, b * c],
                    rf'$x$ 項來自兩個交叉乘積：${ptex(a * x)}\cdot{pp(dd)}+{pp(b)}\cdot {ptex(c * x)}={ptex(want * x)}$，結果是 ${ptex(expand(f * g))}$。')


def const(f, ft, g, gt):
    a, b = L.lin_terms(f)
    c, dd = L.lin_terms(g)
    want = b * dd
    return L.coef_q(f'$({ft})({gt})$ 乘開、合併同類項後，常數項是多少？', f * g, 0, [-want, b + dd, a * c, a * dd + b * c],
                    rf'常數項是兩個常數相乘：${pp(b)}\times{pp(dd)}={want}$，結果是 ${ptex(expand(f * g))}$。')


def rect_area(f, g, xv):
    """長方形長 f、寬 g（附圖用 x＝xv 的實際比例）。"""
    want = expand(f * g)
    item = L.poly_answer_q(f'右圖長方形的長是 ${ptex(f)}$、寬是 ${ptex(g)}$，面積是多少？', want, L.wrong_binom(f, g) + [2 * f + 2 * g, f + g],
                           f'面積＝長×寬＝$({ptex(f)})({ptex(g)})={ptex(want)}$。')
    return with_figure(item, L.svg_rect(float(f.subs(x, xv)), float(g.subs(x, xv)), ptex(f), ptex(g)))


def tf(stmts, why):
    """判斷敘述：stmts＝[(LaTeX, 左式, 右式)…]，用 SymPy 判斷相等；第一個是唯一正確的。"""
    return statement('下列哪一個計算正確？', [(d(t), expand(l_), expand(r_)) for t, l_, r_ in stmts], why)


SLOTS = [
    slot(1, '單項式乘以單項式', [mono(-4, 1, 3, 2, '(-4x)', '3x^2'), mono(5, 2, -4, 1, '5x^2', '(-4x)'), mono(-7, 1, -2, 1, '(-7x)', '(-2x)')]),
    slot(2, '單項式的平方', [square(-9, 1, '(-9x)'), square(4, 2, '(4x^2)'), square(-5, 1, '(-5x)')]),
    slot(3, '單項式乘以多項式', [dist(2 * x, '2x', 4 * x - 5, '4x-5'), dist(-3 * x, '-3x', 2 * x + 7, '2x+7'), dist(5 * x, '5x', x**2 - 2 * x + 3, 'x^2-2x+3')]),
    slot(4, '多項式乘以單項式', [dist(-2 * x, '(-2x)', 3 * x - 7, '3x-7', False), dist(3 * x, '3x', x**2 + 4 * x - 1, 'x^2+4x-1', False), dist(4 * x, '4x', -2 * x + 9, '-2x+9', False)]),
    slot(5, '乘開後某一項的係數', [coef_dist(-4 * x, '-4x', 2 * x**2 - 3 * x + 1, '2x^2-3x+1', 2), coef_dist(6 * x, '6x', x**2 + 5 * x - 2, 'x^2+5x-2', 2),
                              coef_dist(-x, '-x', 3 * x**2 - 8 * x + 4, '3x^2-8x+4', 1)]),
    slot(6, '一次式乘以一次式', [binom(x + 3, 'x+3', 2 * x - 5, '2x-5'), binom(3 * x - 4, '3x-4', x + 6, 'x+6'), binom(2 * x + 7, '2x+7', 3 * x - 1, '3x-1')]),
    slot(7, '乘積的 x 項係數', [cross(3 * x - 2, '3x-2', 4 * x + 5, '4x+5'), cross(2 * x + 9, '2x+9', x - 4, 'x-4'), cross(5 * x - 1, '5x-1', 2 * x - 3, '2x-3')]),
    slot(8, '乘積的常數項', [const(5 * x - 4, '5x-4', x - 6, 'x-6'), const(2 * x + 3, '2x+3', 7 * x - 5, '7x-5'), const(x - 8, 'x-8', 3 * x - 2, '3x-2')]),
    slot(9, '長方形的面積', [rect_area(3 * x + 2, 2 * x + 1, 3), rect_area(4 * x + 1, x + 3, 3), rect_area(2 * x + 5, 2 * x + 3, 3)]),
    slot(10, '判斷計算的對錯', [
        tf([(r'(-x)\cdot(-5x)=5x^2', -x * -5 * x, 5 * x**2), (r'(2x)^2=2x^2', (2 * x)**2, 2 * x**2), (r'3x\cdot4x=12x', 12 * x**2, 12 * x), (r'x(x+1)=x^2+1', x * (x + 1), x**2 + 1)],
           r'$(-x)\cdot(-5x)=5x^2$ 正確；$(2x)^2=4x^2$；$3x\cdot4x=12x^2$；$x(x+1)=x^2+x$。'),
        tf([(r'-2x\cdot3x^2=-6x^3', -6 * x**3, -6 * x**3), (r'x^2\cdot x^3=x^6', x**5, x**6), (r'(3x)^2=6x^2', 9 * x**2, 6 * x**2), (r'2x(x-4)=2x^2-4', 2 * x * (x - 4), 2 * x**2 - 4)],
           r'$-2x\cdot3x^2=-6x^3$ 正確；$x^2\cdot x^3=x^5$；$(3x)^2=9x^2$；$2x(x-4)=2x^2-8x$。'),
        tf([(r'(x+2)(x+5)=x^2+7x+10', (x + 2) * (x + 5), x**2 + 7 * x + 10), (r'(x-3)(x+4)=x^2-12', (x - 3) * (x + 4), x**2 - 12), (r'4x\cdot(-x)=4x^2', -4 * x**2, 4 * x**2),
            (r'(x+1)(x-6)=x^2+5x-6', (x + 1) * (x - 6), x**2 + 5 * x - 6)],
           r'$(x+2)(x+5)=x^2+7x+10$ 正確；$(x-3)(x+4)=x^2+x-12$；$4x\cdot(-x)=-4x^2$；$(x+1)(x-6)=x^2-5x-6$。'),
    ]),
]

if __name__ == '__main__':
    export('g8-1-3a', '1-3 多項式的乘除（1）單項式的乘法與一次式相乘 課後檢核',
           '依課本 1-3 p.34–35（例 1、例 2 與隨堂）自編換數字題', SLOTS)
