r"""1-2(1) 多項式、項與係數：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-2a.py
範圍：七年級式子的運算（同類項、代入）＋這一堂：x 的多項式的意義（數和 x 只做乘法、加法；x 在分母、絕對值裡不是）、
項、二次項／一次項的係數、常數項、係數 0 的項與係數 1 的省略寫法、x²／x／1 瓷磚的面積。
不用次數、升冪降冪、同類項的名詞（1-2(2)），不用多項式的加減（1-2(3)(4)）。
每一題的正確答案由 SymPy 從題目的多項式算出；「哪一個」題的每個選項都用 SymPy 判斷真假（恰好一個為真）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
_s = importlib.util.spec_from_file_location('g812lib', HERE / 'g8-1-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

from fac import npick  # noqa: E402
from quizlib import export, slot, statement, value, with_figure  # noqa: E402

x, T, pl, E, coef = L.x, L.T, L.pl, L.E, L.coef
NAME = {2: '二次項的係數', 1: '一次項的係數', 0: '常數項'}


def split_tex(terms):
    """改寫成各項相加：5x^2+(-2x)+(-4)。"""
    return ''.join(('' if i == 0 else '+') + (f'({L.tt(c, d, True)})' if c < 0 and i else L.tt(c, d, True)) for i, (c, d) in enumerate(terms))


# ───────── 1、2. 判斷 x 的多項式 ─────────
def which_poly(cands, want=True):
    """cands：[(LaTeX, SymPy 字串)]；want＝True 問「哪一個是」，False 問「哪一個不是」。"""
    opts = [(f'${t}$', L.is_poly(e) == want) for t, e in cands]
    right = next(t for (t, ok) in opts if ok)
    stem = '下列哪一個是 $x$ 的多項式？' if want else '下列哪一個不是 $x$ 的多項式？'
    why = '只由數和 $x$ 做乘法、加法組成的才是 $x$ 的多項式；這一題中 $x$ 在分母的式子、$x$ 在絕對值裡的式子（要看絕對值裡面的式子是正還是負，用不同的式子表示），都不是。'
    return statement(stem, sorted(opts, key=lambda o: not o[1]), f'{right} {"是" if want else "不是"} $x$ 的多項式。{why}')


# ───────── 3～6. 係數與常數項 ─────────
def coef_q(s, d, wrongs, note=''):
    terms = T(s)
    v = coef(E(terms), d)
    return value(
        f'多項式 ${pl(terms)}$ 的{NAME[d]}是多少？',
        v,
        npick(int(v), wrongs),
        f'${pl(terms)}={split_tex(terms)}$，{NAME[d]}是 ${v}$。{note}')


# ───────── 7. 省略的寫法 ─────────
def omit_q(cases):
    """cases：[(原式 LaTeX（照寫，保留 1 與 0）, 簡寫 LaTeX)]，第一個是唯一正確的簡寫（SymPy 判斷：簡寫和原式相等）。"""
    opts = [(f'${orig}$ 簡寫成 ${short}$', L.same(L.parse_tex(orig), L.parse_tex(short))) for orig, short in cases]
    o0, s0 = cases[0]
    return statement('下列哪一個簡寫是正確的？', opts,
                     f'${o0}$ 簡寫成 ${s0}$ 正確：係數 0 的項整項省略，係數 1（不是常數項）只省略 1，負號要留著。')


# ───────── 8. 由係數寫出多項式 ─────────
def build_q(a, b, c, wrong_polys):
    target = a * x**2 + b * x + c
    opts = [(f'${L.pt(target)}$', True)] + [(f'${L.pt(w)}$', L.same(w, target)) for w in wrong_polys]
    return statement(
        f'一個 $x$ 的多項式只有二次項、一次項和常數項，二次項的係數是 ${a}$、一次項的係數是 ${b}$、常數項是 ${c}$。這個多項式是？',
        opts,
        f'${a}x^2+({b})x+({c})$ 省略係數 0 的項與係數 1，寫成 ${L.pt(target)}$。')


# ───────── 9. 瓷磚的面積 ─────────
def tiles_q(a, b, c, wrong_polys):
    target = a * x**2 + b * x + c
    opts = [(f'${L.pt(target)}$', True)] + [(f'${L.pt(w)}$', L.same(w, target)) for w in wrong_polys]
    return with_figure(statement(
        f'用 ${a}$ 塊 $x^2$ 磚（邊長 $x$ 的正方形）、${b}$ 塊 $x$ 磚（長 $x$、寬 $1$）、${c}$ 塊 $1$ 磚（邊長 $1$ 的正方形）拼成的圖形（如圖），面積是？',
        opts,
        f'面積＝${a}\\cdot x^2+{b}\\cdot x+{c}={L.pt(target)}$。$x^2$ 磚和 $x$ 磚的面積不同，不能合在一起算。'), L.tiles_svg([(None, [a, b, c])]))


# ───────── 10. 係數的計算 ─────────
def combo_q(s, what, f, wrongs):
    terms = T(s)
    e = E(terms)
    a, b, c = coef(e, 2), coef(e, 1), coef(e, 0)
    v = f(a, b, c)
    return value(
        f'多項式 ${pl(terms)}$ 中，{what}是多少？',
        v,
        npick(int(v), wrongs),
        f'二次項係數 ${a}$、一次項係數 ${b}$、常數項 ${c}$，所以{what}是 ${v}$。')


SLOTS = [
    slot(1, '判斷是不是 x 的多項式', [
        which_poly([(r'\dfrac{1}{4}x^2-x', 'x**2/4-x'), (r'\dfrac{4}{x}+1', '4/x+1'), ('|2x-3|', 'Abs(2*x-3)'), (r'\dfrac{5}{x-2}', '5/(x-2)')]),
        which_poly([('-2x+7', '-2*x+7'), (r'x+\dfrac{1}{x}', 'x+1/x'), ('|x|+1', 'Abs(x)+1'), (r'\dfrac{x+1}{x}', '(x+1)/x')]),
        which_poly([(r'3x^2-\dfrac{x}{2}', '3*x**2-x/2'), (r'\dfrac{6}{x^2}', '6/x**2'), ('|x^2-1|', 'Abs(x**2-1)'), (r'\dfrac{1}{3x}', '1/(3*x)')]),
    ]),
    slot(2, '找出不是 x 的多項式', [
        which_poly([(r'\dfrac{2}{x}-3', '2/x-3'), ('x^2-9', 'x**2-9'), (r'\dfrac{x}{3}+1', 'x/3+1'), ('-4x', '-4*x')], want=False),
        which_poly([('|x+5|', 'Abs(x+5)'), ('5x-x^2', '5*x-x**2'), (r'\dfrac{1}{2}x^2', 'x**2/2'), ('x-8', 'x-8')], want=False),
        which_poly([(r'\dfrac{7}{x+3}', '7/(x+3)'), ('2x^2+x', '2*x**2+x'), (r'\dfrac{2x-1}{5}', '(2*x-1)/5'), ('-x^2+6', '-x**2+6')], want=False),
    ]),
    slot(3, '二次項的係數', [
        coef_q('8-3x+5x^2', 2, [8, -3, 2, 3]),
        coef_q('6x-2x^2+5', 2, [2, 6, 5, -6]),
        coef_q('-x^2+9x-4', 2, [1, 0, 9, -4], '$-x^2$ 的係數是 $-1$。'),
    ]),
    slot(4, '一次項的係數', [
        coef_q('3x^2+x-6', 1, [0, 3, -6, 6], '$x$ 前面省略的係數是 $1$。'),
        coef_q('5-x-2x^2', 1, [1, 0, 5, -2], '$-x$ 的係數是 $-1$。'),
        coef_q('-2x^2-7x+1', 1, [7, -2, 1, -1]),
    ]),
    slot(5, '常數項', [
        coef_q('2x^2-5x-9', 0, [9, 2, -5, 0]),
        coef_q('7-x^2+4x', 0, [-7, -1, 4, 0]),
        coef_q('-6+x^2+3x', 0, [6, 1, 3, 0]),
    ]),
    slot(6, '係數與常數項（省略的寫法）', [
        coef_q('5x^2-8', 1, [1, 5, -8, 8], '沒有一次項，一次項的係數是 $0$（$5x^2+0x-8$）。'),
        coef_q('9-x^2', 2, [1, 9, 0, -9], '$-x^2$ 的係數是 $-1$（係數 1 省略，負號留著）。'),
        coef_q('-6x^2+1', 1, [1, -6, 6, -1], '沒有一次項，一次項的係數是 $0$（$-6x^2+0x+1$）。'),
    ]),
    slot(7, '係數 0 與係數 1 的省略', [
        omit_q([('3x^2+0x-5', '3x^2-5'), ('x^2+1x+0', 'x^2+1'), ('2x^2-1x+4', '2x^2+x+4'), ('0x^2+3x-2', 'x^2+3x-2')]),
        omit_q([('-1x^2+2x+0', '-x^2+2x'), ('4x^2+0x+1', '4x^2+x+1'), ('1x^2-1x+3', 'x^2+x+3'), ('5x^2+0x-1', '5x^2-x')]),
        omit_q([('6x^2-1x+0', '6x^2-x'), ('2x^2+1x-1', '2x^2+x'), ('-1x^2+0x+7', 'x^2+7'), ('3x^2+0x+0', '3x')]),
    ]),
    slot(8, '由係數寫出多項式', [
        build_q(2, -1, 0, [2 * x**2 + x, 2 * x**2 - 1, -x**2 + 2 * x]),
        build_q(-3, 0, 5, [-3 * x**2 + 5 * x, 3 * x**2 + 5, -3 * x + 5]),
        build_q(1, 4, -6, [4 * x**2 - 6 * x + 1, x**2 + 4 * x + 6, x**2 - 4 * x - 6]),
    ]),
    slot(9, '瓷磚的面積寫成多項式', [
        tiles_q(3, 4, 2, [4 * x**2 + 3 * x + 2, 7 * x + 2, 3 * x**2 + 4 * x**2 + 2]),
        tiles_q(1, 5, 6, [5 * x**2 + x + 6, x**2 + 11, 6 * x + 6]),
        tiles_q(2, 1, 6, [x**2 + 2 * x + 6, 3 * x + 6, 2 * x**2 + 7]),
    ]),
    slot(10, '用係數做計算', [
        combo_q('2x^2-7x+4', '二次項係數與常數項的和', lambda a, b, c: a + c, [-5, 2, -1, 13]),
        combo_q('-x^2+5x-2', '一次項係數減去常數項', lambda a, b, c: b - c, [3, -7, 6, 2]),
        combo_q('4-3x^2+x', '二次項係數、一次項係數與常數項三個數的和', lambda a, b, c: a + b + c, [8, -2, 6, 0]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-2a', '1-2 多項式的加減（1）多項式、項與係數 課後檢核',
           '依課本 1-2 p.22–23（多項式的意義、瓷磚面積、項與係數、係數 0 與係數 1 的省略、隨堂）自編換數字題', SLOTS)
