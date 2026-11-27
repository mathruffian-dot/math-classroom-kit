r"""1-3(6) 被除式＝除式×商式＋餘式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3f.py
範圍：1-3 全部（乘法、乘除互逆、直式除法、商式有分數、缺項補 0）與這一堂：被除式＝除式×商式＋餘式，
求被除式、求除式（先把餘式移到另一邊再做整除的除法）、用乘法驗算除法、餘式的次數條件。
依備課用書教學眉批，題型不超出乘除互逆的概念（不出待定係數、餘式定理）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import cancel, expand  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d


def par(e):
    e = expand(e)
    return ptex(e) if len(L.terms_of(e)) == 1 and L.Poly(e, x).LC() > 0 else f'({ptex(e)})'


def dividend(dv, q, r):
    """A 除以 dv 得商式 q、餘式 r，求 A。"""
    want = expand(dv * q + r)
    prod = expand(dv * q)
    item = L.poly_answer_q(f'已知多項式 $A$ 除以 ${ptex(dv)}$ 得商式 ${ptex(q)}$，餘式 ${ptex(r)}$，$A$ 是什麼？', want,
                           [prod, prod - r, expand(want - 2 * L.coeff(prod, 1) * x), L.wrong_binom(dv, q)[0] + r if L.Poly(dv, x).degree() == 1 and L.Poly(q, x).degree() == 1 else prod + 2 * r],
                           f'被除式＝除式×商式＋餘式：$A={par(dv)}{par(q)}{"+" if r >= 0 else ""}{ptex(r)}=' +
                           (f'{ptex(prod)}{"+" if r >= 0 else ""}{ptex(r)}=' if f'{ptex(prod)}{"+" if r >= 0 else ""}{ptex(r)}' != ptex(want) else '') + f'{ptex(want)}$。')
    return item


def divisor(n, q, r):
    """n 除以 A 得商式 q、餘式 r，求 A（整除）。"""
    rest = expand(n - r)
    want = cancel(rest / q)
    assert L.divide(rest, q)[1] == 0
    wrong = [L.divide(expand(n + r), q)[0], expand(want - 2 * L.coeff(want, 0)), q, expand(want + 1)]
    return L.poly_answer_q(f'已知 ${ptex(n)}$ 除以多項式 $A$ 得商式 ${ptex(q)}$，餘式 ${ptex(r)}$，$A$ 是什麼？', want, wrong,
                           f'${ptex(n)}=A\\times{par(q)}{"+" if r >= 0 else ""}{ptex(r)}$，餘式移到左邊：${ptex(rest)}=A\\times{par(q)}$，$A=({ptex(rest)})\\div{par(q)}={ptex(want)}$（整除）。')


def check(n, dv, q, r):
    """用乘法驗算除法：哪一個等式說明商式 q、餘式 r 是對的。"""
    assert L.divide(n, dv) == (expand(q), expand(r))
    rows = [(rf'${par(dv)}{par(q)}+{ptex(r)}={ptex(n)}$' if r >= 0 else rf'${par(dv)}{par(q)}{ptex(r)}={ptex(n)}$', expand(dv * q + r), expand(n)),
            (rf'${par(dv)}{par(q)}={ptex(n)}$', expand(dv * q), expand(n)),
            (rf'${par(dv)}{par(q)}-{ptex(r)}={ptex(n)}$' if r >= 0 else rf'${par(dv)}{par(q)}+{ptex(-r)}={ptex(n)}$', expand(dv * q - r), expand(n)),
            (rf'${par(dv)}+{par(q)}+{ptex(r)}={ptex(n)}$', expand(dv + q + r), expand(n))]
    return statement(f'$({ptex(n)})\\div{par(dv)}$ 的商式是 ${ptex(q)}$、餘式是 ${ptex(r)}$。下列哪一個等式可以驗算這個結果？', rows,
                     f'被除式＝除式×商式＋餘式：${par(dv)}{par(q)}={ptex(expand(dv * q))}$，再加上餘式 ${ptex(r)}$ 得 ${ptex(n)}$。')


def relation(n, dv, r):
    """n ＝ dv × A ＋ r，求 A。"""
    rest = expand(n - r)
    want = cancel(rest / dv)
    assert L.divide(rest, dv)[1] == 0
    wrong = [L.divide(expand(n + r), dv)[0], expand(want - 2 * L.coeff(want, 0)), expand(-want), dv]
    rt = f'+{ptex(r)}' if r >= 0 else ptex(r)
    return L.poly_answer_q(f'已知 ${ptex(n)}={par(dv)}\\times A{rt}$，多項式 $A$ 是什麼？', want, wrong,
                           f'${ptex(rest)}={par(dv)}\\times A$，$A=({ptex(rest)})\\div{par(dv)}={ptex(want)}$。')


def shifted(k, dv, q, add=True):
    """一多項式加（減）k 後可被 dv 整除，商式 q，求此多項式。"""
    want = expand(dv * q - k) if add else expand(dv * q + k)
    prod = expand(dv * q)
    verb = '加' if add else '減'
    return L.poly_answer_q(f'一個多項式{verb} ${k}$ 後可被 ${ptex(dv)}$ 整除，商式為 ${ptex(q)}$，這個多項式是什麼？', want,
                           [prod, expand(prod + k) if add else expand(prod - k), expand(want - 2 * L.coeff(prod, 1) * x)],
                           f'這個多項式{verb} ${k}$ 等於 ${par(dv)}{par(q)}={ptex(prod)}$，所以它是 ${ptex(prod)}{"-" if add else "+"}{k}={ptex(want)}$。')


def remdeg(dv, good, bads):
    rows = [(d(ptex(good)), True)] + [(d(ptex(b)), False) for b in bads]
    # 真假：次數 ≥ 除式次數的「不可能」是餘式
    deg = L.Poly(dv, x).degree()
    for (t, ok), e in zip(rows, [good] + bads):
        cannot = expand(e) != 0 and L.Poly(expand(e), x).degree() >= deg if expand(e).has(x) else False
        assert cannot == ok, t
    return statement(f'多項式 $A$ 除以 ${ptex(dv)}$，下列哪一個「不可能」是餘式？', rows,
                     f'餘式不為 0 時，次數一定比除式 ${ptex(dv)}$ 的次數 {deg} 低，所以 ${ptex(good)}$（{L.Poly(good, x).degree()} 次）不可能是餘式；其他都是常數，可能是餘式。')


def judge(n, dv, opts):
    """哪一組是 n ÷ dv 正確的商式與餘式：等式要成立，而且餘式的次數要比除式低。"""
    q, r = L.divide(n, dv)
    rows = []
    for qq, rr in opts:
        holds = expand(dv * qq + rr - n) == 0
        lower = expand(rr) == 0 or not expand(rr).has(x) or L.Poly(expand(rr), x).degree() < L.Poly(dv, x).degree()
        rows.append((rf'商式 ${ptex(qq)}$，餘式 ${ptex(rr)}$', holds and lower))
    return statement(f'$({ptex(n)})\\div{par(dv)}$ 的商式和餘式，下列哪一組正確？', rows,
                     L.div_expl(n, dv) + f'注意：${par(dv)}\\cdot{par(opts[3][0])}+{par(opts[3][1])}$ 雖然也等於被除式，但餘式的次數沒有比除式低，還要繼續除。')


SLOTS = [
    slot(1, '求被除式', [dividend(x + 3, 2 * x - 1, 4), dividend(x - 4, 3 * x + 2, 5), dividend(2 * x + 1, x - 5, -3)]),
    slot(2, '求被除式（除式首項為負）', [dividend(-2 * x + 3, x + 4, -5), dividend(-x + 5, 2 * x + 1, 3), dividend(-3 * x - 1, x - 2, 4)]),
    slot(3, '求除式', [divisor(3 * x**2 + 11 * x + 13, x + 2, 3), divisor(3 * x**2 - 5 * x + 4, x - 2, 6), divisor(4 * x**2 + 4 * x - 1, 2 * x + 3, 2)]),
    slot(4, '求除式（餘式為負）', [divisor(3 * x**2 + x - 7, x - 1, -3), divisor(2 * x**2 + 9 * x - 7, 2 * x - 1, -2), divisor(4 * x**2 + 7 * x - 8, x + 2, -6)]),
    slot(5, '用乘法驗算除法', [check(x**2 + 2 * x + 7, x - 1, x + 3, 10), check(2 * x**2 - 3 * x + 4, x + 1, 2 * x - 5, 9), check(3 * x**2 + x - 4, x - 2, 3 * x + 7, 10)]),
    slot(6, '由等式求 A', [relation(6 * x**2 + x - 6, 2 * x - 1, -4), relation(4 * x**2 - 3 * x + 5, x - 1, 6), relation(-2 * x**2 + 7 * x + 1, 2 * x - 1, 4)]),
    slot(7, '加減一個數後整除', [shifted(3, x + 2, 2 * x - 5), shifted(4, 2 * x - 1, x + 4, add=False), shifted(5, 3 * x + 1, x - 2)]),
    slot(8, '求被除式（除式是單項式）', [dividend(3 * x, 2 * x - 5, 4), dividend(-2 * x, x + 3, -1), dividend(4 * x, 3 * x + 1, -5)]),
    slot(9, '餘式的次數', [remdeg(2 * x + 1, x, [0 * x + 3, 0 * x - 7, 0 * x + 1]), remdeg(x - 4, 2 * x + 1, [0 * x + 5, 0 * x - 2, 0 * x + 9]), remdeg(3 * x - 2, -x, [0 * x + 4, 0 * x + 6, 0 * x - 1])]),
    slot(10, '判斷商式與餘式', [
        judge(3 * x**2 - 4 * x + 5, x - 2, [(3 * x + 2, 9), (3 * x - 2, 1), (3 * x + 2, -9), (3 * x, 2 * x + 5)]),
        judge(2 * x**2 + x + 6, x + 1, [(2 * x - 1, 7), (2 * x + 1, 5), (2 * x - 1, 5), (2 * x, -x + 6)]),
        judge(4 * x**2 + 2 * x - 3, 2 * x - 1, [(2 * x + 2, -1), (2 * x + 2, 1), (2 * x - 2, -1), (2 * x, 4 * x - 3)]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-3f', '1-3 多項式的乘除（6）被除式＝除式×商式＋餘式 課後檢核',
           '依課本 1-3 p.45–46（例 11、例 12 與隨堂）、備課用書會考觀測站題型自編換數字題', SLOTS)
