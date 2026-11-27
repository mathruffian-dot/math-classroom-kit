r"""1-3(2) 直式乘法與乘法公式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3b.py
範圍：1-3(1)（單項式的乘法、一次式乘以一次式）與這一堂：二次式乘以一次式（橫式、直式，降冪排列、缺項補 0，乘積最高三次）、
乘法公式 (ax±b)²、(ax＋b)(ax−b)。不出周長面積、乘除互逆與除法（1-3(3) 以後）。
題目的式子都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-1-3-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import expand  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402

_s = importlib.util.spec_from_file_location('g813lib', HERE / 'g8-1-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, ptex, d = L.x, L.ptex, L.d


def tri_wrong(f, g):
    """(ax²＋bx＋c)(dx＋e) 的常見錯誤：只乘頭頭尾尾、漏掉一個乘積、正負號、同次項沒對齊（x² 與 x 項對調）。"""
    a, b, c = (L.coeff(f, k) for k in (2, 1, 0))
    dd, e = L.coeff(g, 1), L.coeff(g, 0)
    want = expand(f * g)
    return [a * dd * x**3 + c * e, want - b * dd * x**2, want - c * dd * x, want - 2 * b * e * x,
            a * dd * x**3 + L.coeff(want, 1) * x**2 + L.coeff(want, 2) * x + c * e]


def tri(f, g, ft, gt):
    want = expand(f * g)
    return L.expand_q(f'({ft})({gt})', want, tri_wrong(f, g), L.partial_expl(f, g))


def tri_coef(f, g, ft, gt, k):
    want = L.coeff(f * g, k)
    parts = [expand(a * b) for a in L.terms_of(f) for b in L.terms_of(g) if L.coeff(a * b, k) != 0]
    ks = [L.coeff(p_, k) for p_ in parts]
    xs = 'x' if k == 1 else f'x^{k}'
    return L.coef_q(f'$({ft})({gt})$ 乘開、合併同類項後，${xs}$ 項的係數是多少？', f * g, k, ks + [-want, sum(abs(v) for v in ks)],
                    f'乘出 ${xs}$ 的乘積有 ' + '、'.join(d(ptex(p_)) for p_ in parts) + f'，合起來是 ${ptex(want * x**k)}$；乘積是 ${ptex(expand(f * g))}$。')


def row(f, g, ft, gt):
    """直式從常數項開始算：常數項 × 被乘式 那一列。"""
    e = L.coeff(g, 0)
    dd = L.coeff(g, 1)
    want = expand(e * f)
    return L.poly_answer_q(f'用直式計算 $({ft})({gt})$（從常數項開始算），常數項 ${e}$ 乘上去的那一列是什麼？', want,
                           [expand(dd * x * f), expand(-e * f), want - 2 * L.coeff(want, 0)],
                           f'${e}\\times({ft})={ptex(want)}$；下一列是 ${ptex(dd * x)}$ 乘上去的 ${ptex(expand(dd * x * f))}$，要往左移一格（次數多 1）。')


def lead(f, g, ft, gt):
    want = L.coeff(f, 2) * L.coeff(g, 1) * x**3
    a, dd = L.coeff(f, 2), L.coeff(g, 1)
    return L.poly_answer_q(f'$({ft})({gt})$ 乘開後，次數最高的那一項是什麼？', want, [a * dd * x**2, (a + dd) * x**3, L.coeff(f, 0) * L.coeff(g, 0), -want],
                           f'最高次項是兩式的最高次項相乘：${ptex(a * x**2)}\\cdot {ptex(dd * x)}={ptex(want)}$（次數 $2+1=3$）。')


def sq(a, b, show):
    """(ax＋b)²，b 可以是負數。"""
    want = expand((a * x + b)**2)
    return L.expand_q(show, want, L.wrong_square(a, b), f'{"和" if b > 0 else "差"}的平方公式：$({ptex(a * x)})^2{"+" if b > 0 else "-"}2\\cdot {ptex(a * x)}\\cdot {abs(b)}+{abs(b)}^2$')


def diff(a, b, show):
    want = expand((a * x + b) * (a * x - b))
    return L.expand_q(show, want, [a * a * x**2 + b * b, a * x**2 - b * b, a * a * x**2 - 2 * a * b * x - b * b, a * a * x**2 - 2 * b], f'平方差公式：$({ptex(a * x)})^2-{b}^2$')


def sq_coef(a, b, k, show):
    want = L.coeff((a * x + b)**2, k)
    xs = '$x$ 項的係數' if k == 1 else '常數項'
    return L.coef_q(f'${show}$ 乘開後，{xs}是多少？', (a * x + b)**2, k, [a * b, -want, 2 * b, b * b if k == 1 else 2 * b * b, -b * b],
                    f'${show}={ptex(expand((a * x + b)**2))}$（中間項 $2ab$ 的 $2$ 不能漏）。')


def tf(stmts, why):
    return statement('下列哪一個等式成立？', [(d(t), expand(l_), expand(r_)) for t, l_, r_ in stmts], why)


SLOTS = [
    slot(1, '二次式乘以一次式', [tri(x**2 + 2 * x - 3, x + 4, 'x^2+2x-3', 'x+4'), tri(2 * x**2 - x + 5, x - 3, '2x^2-x+5', 'x-3'), tri(3 * x**2 + 4 * x - 2, 2 * x + 1, '3x^2+4x-2', '2x+1')]),
    slot(2, '乘積某一項的係數', [tri_coef(2 * x**2 - x + 3, 3 * x - 2, '2x^2-x+3', '3x-2', 2), tri_coef(x**2 + 5 * x - 4, 2 * x + 3, 'x^2+5x-4', '2x+3', 2),
                            tri_coef(4 * x**2 - 3 * x + 1, x - 5, '4x^2-3x+1', 'x-5', 1)]),
    slot(3, '缺項補 0 的乘法', [tri(3 * x**2 - 4, 2 * x + 1, '3x^2-4', '2x+1'), tri(x**2 + 5, 3 * x - 2, 'x^2+5', '3x-2'), tri(2 * x**2 - 7, x + 3, '2x^2-7', 'x+3')]),
    slot(4, '直式乘法的一列', [row(2 * x**2 + 3 * x - 1, x - 2, '2x^2+3x-1', 'x-2'), row(x**2 - 4 * x + 3, x + 5, 'x^2-4x+3', 'x+5'), row(3 * x**2 + 2 * x - 5, x - 3, '3x^2+2x-5', 'x-3')]),
    slot(5, '乘積的最高次項', [lead(3 * x**2 - x + 2, 4 * x - 5, '3x^2-x+2', '4x-5'), lead(-2 * x**2 + 5 * x + 1, 3 * x + 4, '-2x^2+5x+1', '3x+4'), lead(x**2 - 6 * x + 7, -5 * x + 2, 'x^2-6x+7', '-5x+2')]),
    slot(6, '和的平方', [sq(3, 5, '(3x+5)^2'), sq(2, 7, '(2x+7)^2'), sq(5, 4, '(5x+4)^2')]),
    slot(7, '差的平方', [sq(2, -9, '(2x-9)^2'), sq(7, -2, '(7x-2)^2'), sq(3, -8, '(3x-8)^2')]),
    slot(8, '平方差', [diff(3, 8, '(3x+8)(3x-8)'), diff(6, 5, '(6x+5)(6x-5)'), diff(4, 9, '(4x+9)(4x-9)')]),
    slot(9, '乘法公式中的一項', [sq_coef(7, -1, 1, '(7x-1)^2'), sq_coef(4, 5, 1, '(4x+5)^2'), sq_coef(1, -12, 0, '(x-12)^2')]),
    slot(10, '判斷乘開是否相等', [
        tf([(r'(1-4x)^2=(4x-1)^2', (1 - 4 * x)**2, (4 * x - 1)**2), (r'(x-3)^2=x^2-9', (x - 3)**2, x**2 - 9), (r'(2x+1)^2=4x^2+1', (2 * x + 1)**2, 4 * x**2 + 1),
            (r'(x+5)(x-5)=x^2-10x-25', (x + 5) * (x - 5), x**2 - 10 * x - 25)],
           r'$(1-4x)^2$ 和 $(4x-1)^2$ 乘開都是 $16x^2-8x+1$；$(x-3)^2=x^2-6x+9$；$(2x+1)^2=4x^2+4x+1$；$(x+5)(x-5)=x^2-25$。'),
        tf([(r'(5-x)^2=(x-5)^2', (5 - x)**2, (x - 5)**2), (r'(3x)^2=3x^2', (3 * x)**2, 3 * x**2), (r'(x+4)^2=x^2+16', (x + 4)**2, x**2 + 16), (r'(x-1)(x+1)=x^2-2x-1', (x - 1) * (x + 1), x**2 - 2 * x - 1)],
           r'$(5-x)^2$ 和 $(x-5)^2$ 都是 $x^2-10x+25$；$(3x)^2=9x^2$；$(x+4)^2=x^2+8x+16$；$(x-1)(x+1)=x^2-1$。'),
        tf([(r'(x^2+1)(x-1)=x^3-x^2+x-1', (x**2 + 1) * (x - 1), x**3 - x**2 + x - 1), (r'(x^2+2)(x+3)=x^3+6', (x**2 + 2) * (x + 3), x**3 + 6), (r'(2x)^3=2x^3', (2 * x)**3, 2 * x**3),
            (r'(x+2)^2=x^2+2x+4', (x + 2)**2, x**2 + 2 * x + 4)],
           r'$(x^2+1)(x-1)=x^3-x^2+x-1$ 成立；$(x^2+2)(x+3)=x^3+3x^2+2x+6$；$(2x)^3=8x^3$；$(x+2)^2=x^2+4x+4$。'),
    ]),
]

if __name__ == '__main__':
    export('g8-1-3b', '1-3 多項式的乘除（2）直式乘法與乘法公式 課後檢核',
           '依課本 1-3 p.36–37（例 3、例 4 與隨堂）自編換數字題', SLOTS)
