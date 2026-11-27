r"""1-3(4) 多項式的直式除法：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3d.py
範圍：1-3(1)～(3)（乘法、乘除互逆、除法名稱）與這一堂：多項式除以單項式、二次式除以一次式（係數都是整數、被除式不缺項），
直式除法的步驟與停止時機（餘式為 0 或次數比除式低）。不出商式有分數、缺項補 0（1-3(5)），也不出「被除式＝除式×商式＋餘式」求被除式、除式（1-3(6)）。
依備課用書注意事項，不出被除式次數低於除式（例如 2÷(3x)）的題目。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Poly, expand  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d


def misdiv(n, dd):
    """直式除法常見錯誤的商式／餘式組合：忘了餘式、第二步相減變成相加、只除首項、商的常數項正負號。"""
    q, r = L.divide(n, dd)
    pn, pd = Poly(expand(n), x), Poly(expand(dd), x)
    q1 = (pn.LC() / pd.LC()) * x**(pn.degree() - pd.degree())
    after1 = expand(n - q1 * dd)
    add1 = expand(n - q1 * pd.LC() * x**pd.degree() + q1 * (dd - pd.LC() * x**pd.degree()))  # 第一步只減首項、其他項變號
    out = [(q, 0), (q, -r)]
    if Poly(after1, x).degree() >= pd.degree() and after1 != 0:
        q0 = L.coeff(q, 0)
        out.append((q - 2 * q0, r + 2 * q0 * L.coeff(dd, 0)))
    if add1.has(x):
        q2, r2 = L.divide(add1, dd) if Poly(add1, x).degree() >= pd.degree() else (0, add1)
        out.append((expand(q1 + q2), r2))
    out.append((q1, after1))
    return out


def dq(n, dd, nt, dt):
    return L.div_q(f'({nt})\\div x' if dt == 'x' else f'({nt})\\div({dt})', n, dd, misdiv(n, dd))


def rem(n, dd, nt, dt):
    q, r = L.divide(n, dd)
    wrong = [b for _, b in misdiv(n, dd) if not expand(b).has(x)] + [-r, r + 2, L.coeff(n, 0)]
    return L.coef_q(f'$({nt})\\div({dt})$ 的餘式是多少？', r, 0, wrong, L.div_expl(n, dd))


def tf_bool(stem, rows, why):
    return statement(stem, rows, why)


def first_step(n, dd, nt, dt):
    pn, pd = Poly(expand(n), x), Poly(expand(dd), x)
    q1 = (pn.LC() / pd.LC()) * x**(pn.degree() - pd.degree())
    want = expand(n - q1 * dd)
    wrong = [expand(n - q1 * pd.LC() * x**pd.degree() + q1 * (dd - pd.LC() * x**pd.degree())), want - L.coeff(want, 0), expand(want - 2 * L.coeff(want, 1) * x), expand(n + q1 * dd - 2 * q1 * pd.LC() * x**pd.degree())]
    return L.poly_answer_q(f'用直式計算 $({nt})\\div({dt})$，第一次商 ${ptex(q1)}$、乘回去相減以後，剩下的式子是什麼？', want, wrong,
                           f'${ptex(q1)}\\cdot({dt})={ptex(expand(q1 * dd))}$，$({nt})-({ptex(expand(q1 * dd))})={ptex(want)}$（每一項都要變號再相加）。')


def exact(opts):
    """哪一個是整除：opts＝[(被除式, 除式, LaTeX)…]，真假由 SymPy 的餘式判斷。"""
    rows = []
    notes = []
    for n, dd, t in opts:
        q, r = L.divide(n, dd)
        rows.append((d(t), r == 0))
        notes.append(f'${t}$：商式 ${ptex(q)}$，餘式 ${ptex(r)}$')
    return statement('下列哪一個除法是整除（餘式為 0）？', rows, '；'.join(notes) + '。')


SLOTS = [
    slot(1, '多項式除以單項式', [dq(8 * x**2 - 12 * x + 5, 4 * x, '8x^2-12x+5', '4x'), dq(6 * x**2 + 9 * x - 2, 3 * x, '6x^2+9x-2', '3x'), dq(10 * x**2 - 5 * x + 7, 5 * x, '10x^2-5x+7', '5x')]),
    slot(2, '除以負的單項式', [dq(-6 * x**2 + 9 * x, -3 * x, '-6x^2+9x', '-3x'), dq(8 * x**2 - 4 * x + 3, -2 * x, '8x^2-4x+3', '-2x'), dq(-10 * x**2 - 15 * x, -5 * x, '-10x^2-15x', '-5x')]),
    slot(3, '除以 x', [dq(7 * x**2 + 2 * x - 9, x, '7x^2+2x-9', 'x'), dq(-3 * x**2 + 8 * x + 4, x, '-3x^2+8x+4', 'x'), dq(x**2 - 6 * x + 11, x, 'x^2-6x+11', 'x')]),
    slot(4, '二次式除以一次式的餘式', [rem(2 * x**2 + 5 * x - 4, x + 3, '2x^2+5x-4', 'x+3'), rem(x**2 - 7 * x + 5, x - 2, 'x^2-7x+5', 'x-2'), rem(3 * x**2 + x + 6, x + 1, '3x^2+x+6', 'x+1')]),
    slot(5, '二次式除以一次式', [dq(3 * x**2 - 10 * x + 9, x - 2, '3x^2-10x+9', 'x-2'), dq(2 * x**2 + 3 * x - 7, x + 3, '2x^2+3x-7', 'x+3'), dq(x**2 + 8 * x + 20, x + 5, 'x^2+8x+20', 'x+5')]),
    slot(6, '除式首項係數不是 1', [dq(6 * x**2 + 7 * x - 2, 2 * x + 3, '6x^2+7x-2', '2x+3'), dq(4 * x**2 - 8 * x + 7, 2 * x - 1, '4x^2-8x+7', '2x-1'), dq(9 * x**2 + 3 * x - 5, 3 * x + 2, '9x^2+3x-5', '3x+2')]),
    slot(7, '除式首項是負的', [dq(-6 * x**2 + 5 * x + 4, -3 * x + 1, '-6x^2+5x+4', '-3x+1'), dq(-2 * x**2 - 7 * x + 3, -x - 2, '-2x^2-7x+3', '-x-2'), dq(-4 * x**2 + 2 * x + 5, -2 * x + 3, '-4x^2+2x+5', '-2x+3')]),
    slot(8, '什麼時候停', [
        tf_bool(r'計算 $(2x^2+3x+4)\div(x+2)$，商 $2x$、相減後剩下 $-x+4$ 的時候，下列敘述何者正確？',
                [(r'還要繼續除：$-x+4$ 的次數和除式 $x+2$ 一樣', L.Poly(-x + 4, x).degree() >= L.Poly(x + 2, x).degree()), (r'可以停，餘式是 $-x+4$', False), (r'可以停，餘式是 $4$', False),
                 ('還要繼續除，一直除到餘式為 0', False)],
                r'$-x+4$ 是一次，和除式 $x+2$ 一樣，還要再商 $-1$：減去 $-x-2$ 得 $6$，$6$ 的次數比 $x+2$ 低才停。商式 $2x-1$，餘式 $6$（不是 0 也停）。'),
        tf_bool(r'計算 $(x^2+3x+7)\div(x+1)$，做到剩下 $5$ 的時候，下列敘述何者正確？',
                [(r'$5$ 的次數比 $x+1$ 低，所以停，餘式是 $5$', L.divide(x**2 + 3 * x + 7, x + 1)[1] == 5), ('還要繼續除，直到餘式為 0', False), (r'餘式要寫成 $5x$', False), (r'商式是 $x+7$', L.divide(x**2 + 3 * x + 7, x + 1)[0] == x + 7)],
                r'商 $x$ 剩 $2x+7$，商 $2$ 剩 $5$：$5$ 的次數是 $0$，比 $x+1$ 的次數 $1$ 低，所以停。商式 $x+2$，餘式 $5$。'),
        tf_bool(r'某個二次式除以 $2x-3$，下列哪一個可能是它的餘式？', [(r'$-4$', True), (r'$x+1$', False), (r'$2x$', False), (r'$x^2$', False)],
                r'餘式不為 0 時，次數要比除式 $2x-3$（一次）低，所以只能是常數，例如 $-4$。'),
    ]),
    slot(9, '第一次商之後', [first_step(4 * x**2 - 3 * x + 6, 2 * x - 1, '4x^2-3x+6', '2x-1'), first_step(3 * x**2 + 7 * x - 2, x + 2, '3x^2+7x-2', 'x+2'), first_step(6 * x**2 - x + 4, 3 * x + 1, '6x^2-x+4', '3x+1')]),
    slot(10, '哪一個是整除', [
        exact([(x**2 - x - 12, x - 4, r'(x^2-x-12)\div(x-4)'), (x**2 + x - 5, x + 3, r'(x^2+x-5)\div(x+3)'), (2 * x**2 + x - 3, x + 2, r'(2x^2+x-3)\div(x+2)'), (x**2 + 4 * x + 1, x + 1, r'(x^2+4x+1)\div(x+1)')]),
        exact([(2 * x**2 + 7 * x + 3, 2 * x + 1, r'(2x^2+7x+3)\div(2x+1)'), (x**2 + 2 * x + 3, x + 1, r'(x^2+2x+3)\div(x+1)'), (3 * x**2 - x + 2, x - 1, r'(3x^2-x+2)\div(x-1)'), (x**2 - 9 * x + 8, x + 1, r'(x^2-9x+8)\div(x+1)')]),
        exact([(3 * x**2 - 10 * x - 8, x - 4, r'(3x^2-10x-8)\div(x-4)'), (x**2 + 6 * x + 5, x + 2, r'(x^2+6x+5)\div(x+2)'), (2 * x**2 - 5 * x + 1, x - 2, r'(2x^2-5x+1)\div(x-2)'), (4 * x**2 + 4 * x + 3, 2 * x + 1, r'(4x^2+4x+3)\div(2x+1)')]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-3d', '1-3 多項式的乘除（4）多項式的直式除法 課後檢核',
           '依課本 1-3 p.40–42（除法步驟、例 7、例 8 與隨堂）自編換數字題', SLOTS)
