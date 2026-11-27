r"""1-2(2) 次數、升冪與降冪、同類項：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-2b.py
範圍：1-2(1)（多項式、項、係數、常數項）＋這一堂：最高次項與多項式的次數（化簡後判斷）、單項式、常數多項式、零次多項式、
降冪排列與升冪排列、同類項的判斷；七年級的同類項合併（化簡後判斷次數用）。
不用多項式的加減（1-2(3)(4)）；不探討零多項式（教學眉批），常數多項式的選項不用 0。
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
from quizlib import export, slot, statement, value  # noqa: E402

x, T, pl, E = L.x, L.T, L.pl, L.E
ORD = ['第 1 項', '第 2 項', '第 3 項', '第 4 項']


# ───────── 1、2. 次數 ─────────
def degree_q(s, wrongs, simplify=False):
    terms = T(s)
    e = L.expand(E(terms))
    d = L.deg(e)
    if simplify:
        expl = f'先合併同類項：${pl(terms)}={L.pt(e)}$，最高次項是 ${L.tt(L.coef(e, d), d, True)}$，所以是 ${d}$ 次多項式。'
        stem = f'多項式 ${pl(terms)}$ 化簡後是幾次多項式？'
    else:
        expl = f'最高次項是 ${L.tt(L.coef(e, d), d, True)}$，所以是 ${d}$ 次多項式。'
        stem = f'多項式 ${pl(terms)}$ 是幾次多項式？'
    return value(stem, d, npick(d, wrongs), expl)


# ───────── 3、4. 依次數分類 ─────────
def kind_q(stem, cands, pred, why):
    """cands：[(LaTeX, SymPy 字串)]；pred(SymPy 式) 為真的剛好一個。"""
    opts = [(f'${t}$', pred(L.sympify(e))) for t, e in cands]
    opts.sort(key=lambda o: not o[1])
    return statement(stem, opts, f'{opts[0][0]}：{why}')


def is_const(e):
    return L.Poly(e, x).degree() == 0 and e != 0


def is_linear(e):
    return L.deg(e) == 1


# ───────── 5、6. 降冪、升冪 ─────────
def arrange_q(s, direction, wrong_term_lists):
    """選項：正確的排列＋三個錯誤（掉負號、方向相反、順序亂）；每個選項的真假＝和原式相等而且次數依指定方向排列。"""
    terms = T(s)
    right = L.desc(terms) if direction == 'desc' else L.asc(terms)

    def ok(ts):
        degs = [d for _, d in ts]
        good_order = degs == sorted(degs, reverse=(direction == 'desc'))
        return L.same(E(ts), E(terms)) and good_order and len(ts) == len(terms)

    opts = [(f'${pl(right)}$', ok(right))] + [(f'${pl(w)}$', ok(w)) for w in wrong_term_lists]
    name = '降冪' if direction == 'desc' else '升冪'
    rule = '次數由高到低' if direction == 'desc' else '次數由低到高'
    return statement(f'把多項式 ${pl(terms)}$ 依{name}排列，正確的是？', opts, f'{name}排列是{rule}，每一項連同正負號一起搬：${pl(right)}$。')


# ───────── 7. 排列後第幾項的係數 ─────────
def nth_q(s, direction, k, wrongs):
    terms = T(s)
    arr = L.desc(terms) if direction == 'desc' else L.asc(terms)
    v = arr[k - 1][0]
    name = '降冪' if direction == 'desc' else '升冪'
    return value(f'把多項式 ${pl(terms)}$ 依{name}排列後，{ORD[k - 1]}的係數是多少？', v, npick(v, wrongs),
                 f'{name}排列：${pl(arr)}$，{ORD[k - 1]}是 ${L.tt(arr[k - 1][0], arr[k - 1][1], True)}$，係數 ${v}$。')


# ───────── 8. 同類項 ─────────
def like_q(ref_tex, ref, cands):
    """cands：[(LaTeX, SymPy 字串)]，和 ref 次數相同的單項式剛好一個。"""
    r = L.deg(L.sympify(ref))
    opts = []
    for t, e in cands:
        ee = L.sympify(e)
        opts.append((f'${t}$', len(L.Poly(ee, x).terms()) == 1 and L.deg(ee) == r))
    opts.sort(key=lambda o: not o[1])
    return statement(f'下列哪一個和 ${ref_tex}$ 是同類項？', opts, f'{opts[0][0]} 和 ${ref_tex}$ 的文字符號都是 $x$、次數都是 ${r}$，是同類項；係數不同沒有關係。')


def like_count_q(ref_tex, ref, cands, wrongs):
    r = L.deg(L.sympify(ref))
    n = sum(1 for t, e in cands if len(L.Poly(L.sympify(e), x).terms()) == 1 and L.deg(L.sympify(e)) == r)
    listing = '、'.join(f'${t}$' for t, _ in cands)
    hits = '、'.join(f'${t}$' for t, e in cands if L.deg(L.sympify(e)) == r)
    return value(f'{listing} 中，和 ${ref_tex}$ 是同類項的有幾個？', n, npick(n, wrongs), f'次數是 ${r}$ 的有 {hits}，共 ${n}$ 個。')


# ───────── 10. 常數多項式求參數 ─────────
def const_param_q(p2, q1, c0, what, f, wrongs):
    """(a+p2)x²＋(b+q1)x＋c0 是常數多項式：a＝−p2、b＝−q1。"""
    a, b = -p2, -q1
    v = f(a, b)

    def lin(sym, k):
        return f'({sym}{"+" if k > 0 else "-"}{abs(k)})'
    stem = f'已知 $a$、$b$ 為常數，若 ${lin("a", p2)}x^2+{lin("b", q1)}x{"+" if c0 > 0 else "-"}{abs(c0)}$ 是常數多項式，則 ${what}$ 是多少？'
    return value(stem, v, npick(v, wrongs),
                 f'常數多項式只有常數項：$a{"+" if p2 > 0 else "-"}{abs(p2)}=0$、$b{"+" if q1 > 0 else "-"}{abs(q1)}=0$，$a={a}$、$b={b}$，${what}={v}$。')


SLOTS = [
    slot(1, '多項式的次數', [
        degree_q('3x-x^2+5', [3, 1, 5, 0]),
        degree_q('x^2-4x^3+7', [2, 4, 7, 1]),
        degree_q('9-2x', [2, 0, 9, 3]),
    ]),
    slot(2, '化簡後才判斷次數', [
        degree_q('2x^3+x^2-2x^3+4', [3, 4, 1, 0], simplify=True),
        degree_q('x^2+3x-x^2', [2, 0, 3, 4], simplify=True),
        degree_q('4x^2-1-4x^2', [2, 1, 4, 3], simplify=True),
    ]),
    slot(3, '常數多項式', [
        kind_q('下列哪一個是常數多項式？', [('-7', '-7'), ('7x', '7*x'), ('x^2-7', 'x**2-7'), ('x+7', 'x+7')], is_const, '只有常數項，是常數多項式（零次多項式）。'),
        kind_q('下列哪一個是常數多項式？', [(r'\dfrac{3}{5}', '3/5'), (r'\dfrac{3}{5}x', '3*x/5'), ('5x^2+3', '5*x**2+3'), ('3-x', '3-x')], is_const, '只有常數項，是常數多項式（零次多項式）。'),
        kind_q('下列哪一個是零次多項式？', [('12', '12'), ('12x', '12*x'), ('x^2+12', 'x**2+12'), ('x-12', 'x-12')], is_const, '不為 0 的常數多項式，次數是 0。'),
    ]),
    slot(4, '找出一次多項式', [
        kind_q('下列哪一個是一次多項式？', [('5-2x', '5-2*x'), ('5x^2-2x', '5*x**2-2*x'), ('-2', '-2'), ('x^3', 'x**3')], is_linear, '最高次項是一次項，是一次多項式。'),
        kind_q('下列哪一個是一次多項式？', [('-x+8', '-x+8'), ('8x^2', '8*x**2'), ('x^2-x', 'x**2-x'), ('8', '8')], is_linear, '最高次項是一次項，是一次多項式。'),
        kind_q('下列哪一個是一次多項式？', [(r'\dfrac{x}{4}-1', 'x/4-1'), ('4x^3-x', '4*x**3-x'), ('-x^2+4', '-x**2+4'), ('-4', '-4')], is_linear, '最高次項是一次項，是一次多項式。'),
    ]),
    slot(5, '降冪排列', [
        arrange_q('4x-2x^3+7-x^2', 'desc', [T('2x^3-x^2+4x+7'), T('7+4x-x^2-2x^3'), T('-2x^3+4x-x^2+7')]),
        arrange_q('6-x^2+4x^3-2x', 'desc', [T('4x^3+x^2-2x+6'), T('6-2x-x^2+4x^3'), T('4x^3-2x-x^2+6')]),
        arrange_q('x-7+5x^2-3x^3', 'desc', [T('3x^3+5x^2+x-7'), T('-7+x+5x^2-3x^3'), T('-3x^3+x+5x^2-7')]),
    ]),
    slot(6, '升冪排列', [
        arrange_q('2x^2-5+x^3-4x', 'asc', [T('5-4x+2x^2+x^3'), T('x^3+2x^2-4x-5'), T('-5+2x^2-4x+x^3')]),
        arrange_q('-3x^3+8x-x^2+2', 'asc', [T('2+8x+x^2-3x^3'), T('-3x^3-x^2+8x+2'), T('2-x^2+8x-3x^3')]),
        arrange_q('4x-x^3+6x^2-9', 'asc', [T('9+4x+6x^2-x^3'), T('-x^3+6x^2+4x-9'), T('-9+6x^2+4x-x^3')]),
    ]),
    slot(7, '排列後第幾項的係數', [
        nth_q('7x-x^3+3-6x^2', 'desc', 2, [6, 7, -1, 3]),
        nth_q('-2x^2+9-5x+x^3', 'asc', 3, [2, -5, 9, 1]),
        nth_q('4-3x^3+x-8x^2', 'desc', 3, [-1, -8, 4, -3]),
    ]),
    slot(8, '判斷同類項', [
        like_q('-5x^2', '-5*x**2', [(r'\dfrac{x^2}{3}', 'x**2/3'), ('-5x', '-5*x'), ('5x^3', '5*x**3'), ('-5', '-5')]),
        like_q('3x', '3*x', [('-x', '-x'), ('3x^2', '3*x**2'), ('3', '3'), ('x^3', 'x**3')]),
        like_q('2x^3', '2*x**3', [('-7x^3', '-7*x**3'), ('2x^2', '2*x**2'), ('3x^2', '3*x**2'), ('2x', '2*x')]),
    ]),
    slot(9, '數出同類項的個數', [
        like_count_q('4x', '4*x', [('2x', '2*x'), ('-x^2', '-x**2'), ('x', 'x'), ('4x^2', '4*x**2'), ('-3x', '-3*x')], [2, 4, 5, 1]),
        like_count_q('-x^2', '-x**2', [('x^2', 'x**2'), ('-x', '-x'), ('2x^2', '2*x**2'), ('x^3', 'x**3'), (r'\dfrac{x^2}{5}', 'x**2/5'), ('-2', '-2')], [2, 4, 1, 6]),
        like_count_q('6', '6', [('6x', '6*x'), ('-1', '-1'), ('x^2', 'x**2'), (r'\dfrac{1}{6}', '1/6'), ('-6x', '-6*x')], [1, 3, 4, 0]),
    ]),
    slot(10, '常數多項式求未知係數', [
        const_param_q(-2, 4, -1, 'a+b', lambda a, b: a + b, [2, 6, -6, 0]),
        const_param_q(1, -3, 7, 'a-b', lambda a, b: a - b, [4, 2, -2, 7]),
        const_param_q(-6, -5, 3, 'a+b', lambda a, b: a + b, [-11, 1, 3, 30]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-2b', '1-2 多項式的加減（2）次數、升冪與降冪、同類項 課後檢核',
           '依課本 1-2 p.24–25（多項式的次數、常數多項式、降冪與升冪、同類項、隨堂）與備課用書 p.72 會考觀測站自編換數字題', SLOTS)
