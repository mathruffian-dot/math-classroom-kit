r"""1-3(3) 周長與面積、乘除互逆：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3c.py
範圍：1-3(1)(2)（多項式的乘法）與這一堂：用多項式表示缺一角長方形、相框、長方形的周長與面積；
乘除互逆求 a xᵐ × (　) ＝ b xⁿ 的單項式（係數可以是分數）；單項式除以單項式；直式除法的名稱（被除式、除式、商式、餘式、整除）。
不出多項式除以單項式、多項式除以多項式（1-3(4) 以後）。依備課用書注意事項，不出單項式相除有餘式的題目。
附圖用題目自己的長度在 x＝3 的比例畫。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, cancel, expand  # noqa: E402

from quizlib import export, slot, statement, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d
R = Rational
XV = 3


def par(e):
    """多項式加括號（單項式且係數為正時不加）。"""
    e = expand(e)
    return ptex(e) if len(L.terms_of(e)) == 1 and L.Poly(e, x).LC() > 0 else f'({ptex(e)})'


def perim(bottom, left, nv, nh):
    p, _, _ = L.lshape_data(bottom, left, nv, nh, XV)
    item = L.poly_answer_q('右圖是一個長方形挖掉右上角的一個長方形（各角都是直角），藍色區域的周長是多少？', p,
                           [bottom + left + nv + nh, 2 * bottom + 2 * left + 2 * nv + 2 * nh, 2 * bottom + 2 * left - 2 * nv, expand(bottom * left - nv * nh)],
                           f'缺口的兩段推出去，周長和大長方形一樣：$2({ptex(bottom)})+2({ptex(left)})={ptex(p)}$。')
    return with_figure(item, L.lshape_fig(bottom, left, nv, nh, XV))


def area(bottom, left, nv, nh):
    _, a, _ = L.lshape_data(bottom, left, nv, nh, XV)
    big = expand(bottom * left)
    small = expand(nv * nh)
    item = L.poly_answer_q('右圖是一個長方形挖掉右上角的一個長方形（各角都是直角），藍色區域的面積是多少？', a,
                           [big, big + small, big - small + 2 * L.coeff(small, 0), big - L.coeff(small, 2) * x**2],
                           f'大長方形減去缺口：$({ptex(bottom)})({ptex(left)})-({ptex(nv)})({ptex(nh)})=({ptex(big)})-({ptex(small)})={ptex(a)}$。')
    return with_figure(item, L.lshape_fig(bottom, left, nv, nh, XV))


def frame(ow, oh, iw, ih):
    want = expand(ow * oh - iw * ih)
    big, small = expand(ow * oh), expand(iw * ih)
    item = L.poly_answer_q('右圖是一個相框：外面的長方形和裡面的白色長方形中心相同、邊都平行。藍色相框的面積是多少？', want,
                           [big, big + small, want + 2 * L.coeff(small, 1) * x, want + 2 * L.coeff(small, 0)],
                           f'外面減裡面：$({ptex(ow)})({ptex(oh)})-({ptex(iw)})({ptex(ih)})=({ptex(big)})-({ptex(small)})={ptex(want)}$。')
    fig = L.svg_rect(float(ow.subs(x, XV)), float(oh.subs(x, XV)), ptex(ow), ptex(oh), inner=(float(iw.subs(x, XV)), float(ih.subs(x, XV)), ptex(iw), ptex(ih)))
    return with_figure(item, fig)


def fill(known, product, kt, prt):
    """known × (　) ＝ product。"""
    want = cancel(product / known)
    a, b = L.coeff(known, int(L.Poly(known, x).degree())), L.coeff(product, int(L.Poly(product, x).degree()))
    m, n = L.Poly(known, x).degree(), L.Poly(product, x).degree()
    return L.poly_answer_q(f'${kt}\\times(\\quad)={prt}$，括號裡的單項式是什麼？', want,
                           [-want, (b / a) * x**(m + n), (b - a) * x**(n - m), (a / b) * x**(n - m), b * x**(n - m)],
                           f'乘除互逆：$(\\quad)={prt}\\div({kt})$，係數 $\\dfrac{{{b}}}{{{a}}}$ 化簡，文字 $\\dfrac{{x^{n}}}{{x^{m}}}$ 約分，得 ${ptex(want)}$。乘回去檢查：${kt}\\times {par(want)}={prt}$。'
                           .replace('x^1}', 'x}'))


def mdiv(n_, d_, nt, dt):
    want = cancel(n_ / d_)
    a, b = L.coeff(d_, L.Poly(d_, x).degree()), L.coeff(n_, L.Poly(n_, x).degree())
    m, n = L.Poly(d_, x).degree(), L.Poly(n_, x).degree()
    return L.poly_answer_q(f'計算 $({nt})\\div({dt})$ 的結果。', want, [-want, (b / a) * x**n, (b - a) * x**(n - m), (b / a) * x**(n + m)],
                           f'係數 ${b}\\div{par(a)}={b / a}$，文字 $x^{{{n}}}\\div x^{{{m}}}$ 約分剩 ${ptex(x**(n - m))}$，結果是 ${ptex(want)}$。'.replace('x^{1}', 'x'))


def names(n_, d_, nt, dt, opts):
    """直式除法的名稱：opts＝[(敘述, 真假)…]，真假由這裡算的商式、餘式判斷。"""
    q, r = L.divide(n_, d_)
    facts = {'q': q, 'r': r, 'n': expand(n_), 'd': expand(d_)}
    rows = []
    for text, role, val in opts:
        rows.append((text, expand(facts[role] - val) == 0))
    return statement(f'在 $({nt})\\div({dt})$ 的直式除法中，下列敘述何者正確？', rows,
                     f'${nt}$ 是被除式，${dt}$ 是除式，商式是 ${ptex(q)}$，餘式是 ${ptex(r)}$' + ('，餘式為 0，所以是整除。' if r == 0 else '。'))


def side(areaE, w, at, wt):
    want = cancel(areaE / w)
    item = L.poly_answer_q(f'右圖長方形的面積是 ${at}$，一邊是 ${wt}$，另一邊（標 ?）是多少？', want,
                           [expand(areaE - w), expand(areaE * w), want / x if L.Poly(want, x).degree() > 0 else want * x, -want],
                           f'面積＝長×寬，乘除互逆：另一邊＝${at}\\div({wt})={ptex(want)}$。')
    fig = L.svg_rect(float(want.subs(x, 2)), float(w.subs(x, 2)), '?', wt, center=f'面積 {at.replace("^2", "²").replace("^3", "³")}')
    return with_figure(item, fig)


def rect_perim(f, g):
    want = expand(2 * f + 2 * g)
    item = L.poly_answer_q(f'右圖長方形的長是 ${ptex(f)}$、寬是 ${ptex(g)}$，周長是多少？', want, [expand(f + g), expand(f * g), expand(2 * f + g), expand(4 * f)],
                           f'周長＝$2\\times$長$+2\\times$寬＝$2({ptex(f)})+2({ptex(g)})={ptex(want)}$。')
    return with_figure(item, L.svg_rect(float(f.subs(x, XV)), float(g.subs(x, XV)), ptex(f), ptex(g)))


def setup(bottom, left, nv, nh, good, bads):
    """面積的列式：每一個選項（列式）用 SymPy 算出值，和實際面積相等的才是對的。"""
    _, a, _ = L.lshape_data(bottom, left, nv, nh, XV)
    rows = [(d(t), expand(e), a) for t, e in [good] + bads]
    item = statement('右圖是一個長方形挖掉右上角的一個長方形（各角都是直角），下列哪一個式子可以表示藍色區域的面積？', rows,
                     f'大長方形減去缺口：${good[0]}={ptex(a)}$；其他式子算出來都不等於 ${ptex(a)}$。')
    return with_figure(item, L.lshape_fig(bottom, left, nv, nh, XV))


SLOTS = [
    slot(1, '缺一角長方形的周長', [perim(3 * x + 2, x + 5, x, x - 1), perim(4 * x - 1, 2 * x + 3, x + 1, 2 * x - 3), perim(2 * x + 5, 3 * x + 1, x + 2, x)]),
    slot(2, '缺一角長方形的面積', [area(2 * x + 3, x + 5, x + 1, x), area(3 * x + 4, 2 * x + 1, x, x + 2), area(4 * x, x + 6, x + 2, 2 * x - 1)]),
    slot(3, '相框的面積', [frame(2 * x + 3, x + 4, 2 * x + 1, x + 2), frame(x + 6, x + 4, x + 2, x), frame(4 * x + 2, 2 * x + 3, 4 * x - 2, 2 * x - 1)]),
    slot(4, '乘除互逆求括號', [fill(3 * x**2, -21 * x**4, '3x^2', '-21x^4'), fill(-4 * x, 52 * x**3, '-4x', '52x^3'), fill(9 * x**3, 117 * x**5, '9x^3', '117x^5')]),
    slot(5, '括號的係數是分數', [fill(6 * x, 4 * x**2, '6x', '4x^2'), fill(8 * x**2, 6 * x**3, '8x^2', '6x^3'), fill(-10 * x, 6 * x**2, '-10x', '6x^2')]),
    slot(6, '單項式除以單項式', [mdiv(-26 * x**3, 2 * x, '-26x^3', '2x'), mdiv(34 * x**4, -2 * x**2, '34x^4', '-2x^2'), mdiv(-36 * x**2, -9 * x, '-36x^2', '-9x')]),
    slot(7, '直式除法的名稱', [
        names(42 * x**2, 7 * x, '42x^2', '7x', [('商式是 $6x$', 'q', 6 * x), ('除式是 $42x^2$', 'd', 42 * x**2), ('被除式是 $6x$', 'n', 6 * x), ('餘式是 $7x$', 'r', 7 * x)]),
        names(56 * x**2, 8 * x, '56x^2', '8x', [('除式是 $8x$', 'd', 8 * x), ('商式是 $8x$', 'q', 8 * x), ('被除式是 $7x$', 'n', 7 * x), ('餘式是 $8x$', 'r', 8 * x)]),
        names(30 * x**2, 6 * x, '30x^2', '6x', [('餘式是 $0$', 'r', 0), ('商式是 $6x$', 'q', 6 * x), ('除式是 $30x^2$', 'd', 30 * x**2), ('被除式是 $5x$', 'n', 5 * x)]),
    ]),
    slot(8, '已知面積求另一邊', [side(16 * x**2, 2 * x, '16x^2', '2x'), side(44 * x**3, 4 * x, '44x^3', '4x'), side(21 * x**2, 7 * x, '21x^2', '7x')]),
    slot(9, '長方形的周長', [rect_perim(3 * x - 1, x + 4), rect_perim(2 * x + 5, 3 * x - 2), rect_perim(5 * x + 1, x + 3)]),
    slot(10, '面積的列式', [
        setup(2 * x + 4, x + 5, x + 1, x, (r'(2x+4)(x+5)-x(x+1)', (2 * x + 4) * (x + 5) - x * (x + 1)),
              [(r'(2x+4)(x+5)-x(x+5)', (2 * x + 4) * (x + 5) - x * (x + 5)), (r'(2x+4)(x+5)+x(x+1)', (2 * x + 4) * (x + 5) + x * (x + 1)), (r'2(2x+4)+2(x+5)', 2 * (2 * x + 4) + 2 * (x + 5))]),
        setup(3 * x + 2, 2 * x + 2, x, x + 2, (r'(3x+2)(2x+2)-x(x+2)', (3 * x + 2) * (2 * x + 2) - x * (x + 2)),
              [(r'(3x+2)(2x+2)-(x+2)', (3 * x + 2) * (2 * x + 2) - (x + 2)), (r'(3x+2)(2x+2)-x(2x+2)', (3 * x + 2) * (2 * x + 2) - x * (2 * x + 2)), (r'(3x+2)(2x+2)-(x+x+2)', (3 * x + 2) * (2 * x + 2) - (2 * x + 2))]),
        setup(4 * x + 1, 2 * x + 3, x + 2, 2 * x, (r'(4x+1)(2x+3)-2x(x+2)', (4 * x + 1) * (2 * x + 3) - 2 * x * (x + 2)),
              [(r'(4x+1)(2x+3)-(2x+x+2)', (4 * x + 1) * (2 * x + 3) - (3 * x + 2)), (r'(4x+1)(2x+3)-2x(2x+3)', (4 * x + 1) * (2 * x + 3) - 2 * x * (2 * x + 3)), (r'(4x+1)(x+2)', (4 * x + 1) * (x + 2))]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-3c', '1-3 多項式的乘除（3）周長與面積、乘除互逆 課後檢核',
           '依課本 1-3 p.38–39（例 5、例 6 與隨堂、直式除法的名稱）自編換數字題；附圖照題目數字（x＝3）畫', SLOTS)
