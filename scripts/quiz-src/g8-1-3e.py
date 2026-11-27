r"""1-3(5) 商式有分數、缺項補零：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3e.py
範圍：1-3(1)～(4) 與這一堂：直式除法中商式的係數是分數、被除式缺項時補 0（缺 x 項或缺常數項），
減去負數的餘式計算。被除式最高二次、除式一次。不出「被除式＝除式×商式＋餘式」求被除式、除式（1-3(6)）。
分數的係數都是簡單的分數（備課用書：命題時各項係數不宜過於複雜）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Poly, expand  # noqa: E402

from quizlib import export, slot  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d


def dq(n, dd, nt, dt, pad=False):
    return L.div_q(f'({nt})\\div({dt})', n, dd, L.misdiv(n, dd), pad=pad)


def rem(n, dd, nt, dt, pad=False):
    q, r = L.divide(n, dd)
    wrong = [b for _, b in L.misdiv(n, dd) if not expand(b).has(x)] + [-r, L.coeff(n, 0)]
    return L.coef_q(f'$({nt})\\div({dt})$ 的餘式是多少？（分數寫成最簡分數）', r, 0, wrong, L.div_expl(n, dd, pad))


def qconst(n, dd, nt, dt, k=0):
    q, r = L.divide(n, dd)
    want = L.coeff(q, k)
    wrong = [L.coeff(a, k) for a, _ in L.misdiv(n, dd)] + [-want, r, 1 / want if want != 0 else 2]
    xs = '常數項' if k == 0 else '$x$ 項的係數'
    return L.coef_q(f'$({nt})\\div({dt})$ 的商式中，{xs}是多少？', q, k, wrong, L.div_expl(n, dd))


def first_pad(n, dd, nt, dt):
    """缺 x 項：補 0 後第一次商、相減剩下的式子。"""
    pn, pd = Poly(expand(n), x), Poly(expand(dd), x)
    q1 = (pn.LC() / pd.LC()) * x
    prod = expand(q1 * dd)
    want = expand(n - prod)
    c0 = L.coeff(n, 0)
    wrong = [expand(n - pd.LC() * q1 * x + L.coeff(prod, 1) * x), want - L.coeff(want, 0), expand(L.coeff(want, 1) * x - c0 + 2 * c0) - 2 * c0, expand(c0 - L.coeff(prod, 1) * 1)]
    return L.poly_answer_q(f'用直式計算 $({nt})\\div({dt})$：被除式補 0 寫成 ${ptex(n, pad=True)}$，第一次商 ${ptex(q1)}$、乘回去相減以後，剩下的式子是什麼？', want, wrong,
                           f'${ptex(q1)}\\cdot({dt})={ptex(prod)}$，$({ptex(n, pad=True)})-({ptex(prod)})={ptex(want)}$：$0x$ 減 ${ptex(L.coeff(prod, 1) * x)}$ 要變號。')


SLOTS = [
    slot(1, '商式的係數有分數', [dq(3 * x**2 + 5 * x + 2, 3 * x + 1, '3x^2+5x+2', '3x+1'), dq(2 * x**2 + 4 * x + 1, 2 * x + 1, '2x^2+4x+1', '2x+1'), dq(5 * x**2 + 3 * x - 1, 5 * x + 2, '5x^2+3x-1', '5x+2')]),
    slot(2, '餘式是分數', [rem(4 * x**2 + 3 * x - 1, 4 * x + 1, '4x^2+3x-1', '4x+1'), rem(3 * x**2 + 4 * x + 1, 3 * x - 1, '3x^2+4x+1', '3x-1'), rem(x**2 + 3 * x + 2, 2 * x + 1, 'x^2+3x+2', '2x+1')]),
    slot(3, '第一次的商就是分數', [dq(x**2 + 6 * x + 3, 2 * x + 4, 'x^2+6x+3', '2x+4'), dq(x**2 - 4 * x + 6, 3 * x - 3, 'x^2-4x+6', '3x-3'), dq(2 * x**2 + 5 * x - 1, 4 * x + 2, '2x^2+5x-1', '4x+2')]),
    slot(4, '缺項補 0（除式首項為 1）', [dq(2 * x**2 - 7, x - 2, '2x^2-7', 'x-2', True), dq(3 * x**2 + 2, x - 1, '3x^2+2', 'x-1', True), dq(5 * x**2 - 8, x + 2, '5x^2-8', 'x+2', True)]),
    slot(5, '缺項補 0、商有分數', [dq(6 * x**2 - 1, 3 * x + 2, '6x^2-1', '3x+2', True), dq(8 * x**2 + 1, 4 * x + 3, '8x^2+1', '4x+3', True), dq(4 * x**2 - 5, 4 * x + 2, '4x^2-5', '4x+2', True)]),
    slot(6, '被除式沒有常數項', [dq(4 * x**2 + 6 * x, 2 * x - 1, '4x^2+6x', '2x-1'), dq(3 * x**2 - 5 * x, x + 2, '3x^2-5x', 'x+2'), dq(6 * x**2 + x, 3 * x + 2, '6x^2+x', '3x+2')]),
    slot(7, '補 0 後的第一次相減', [first_pad(5 * x**2 - 3, x + 2, '5x^2-3', 'x+2'), first_pad(2 * x**2 + 7, x - 3, '2x^2+7', 'x-3'), first_pad(4 * x**2 - 1, 2 * x + 3, '4x^2-1', '2x+3')]),
    slot(8, '最後一次相減的餘式', [rem(3 * x**2 + 2 * x + 1, 3 * x - 1, '3x^2+2x+1', '3x-1'), rem(2 * x**2 + x - 3, 2 * x - 1, '2x^2+x-3', '2x-1'), rem(4 * x**2 - 2 * x + 1, 2 * x - 3, '4x^2-2x+1', '2x-3')]),
    slot(9, '商式的常數項', [qconst(2 * x**2 - x + 4, 2 * x + 3, '2x^2-x+4', '2x+3'), qconst(3 * x**2 + 7 * x - 1, 3 * x - 2, '3x^2+7x-1', '3x-2'), qconst(4 * x**2 + x + 5, 4 * x + 5, '4x^2+x+5', '4x+5')]),
    slot(10, '缺項補 0（除式首項不為 1）', [dq(8 * x**2 - 5, 4 * x + 2, '8x^2-5', '4x+2', True), dq(6 * x**2 + 4, 2 * x - 1, '6x^2+4', '2x-1', True), dq(9 * x**2 - 4, 3 * x + 1, '9x^2-4', '3x+1', True)]),
]

if __name__ == '__main__':
    export('g8-1-3e', '1-3 多項式的乘除（5）商式有分數、缺項補零 課後檢核',
           '依課本 1-3 p.43–44（例 9、例 10 與隨堂）自編換數字題', SLOTS)
