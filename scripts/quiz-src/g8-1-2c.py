r"""1-2(3) 多項式的加法：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-2c.py
範圍：1-2(1)(2)（係數、次數、降冪升冪、同類項）＋這一堂：多項式的加法——橫式（去括號、合併同類項）、
直式（依降冪排列、同類項對齊、缺項補 0）、瓷磚的面積相加。
不用括號前是負號的去括號與多項式的減法（1-2(4)）。
每一題的答案由 SymPy 從題目的多項式算出；「哪一個」題的每個選項都用 SymPy 判斷真假（恰好一個為真）。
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

x, T, Q, pl, E = L.x, L.T, L.Q, L.pl, L.E
NAME = {3: '三次項的係數', 2: '二次項的係數', 1: '一次項的係數', 0: '常數項'}


# ───────── 1. 合併同類項 ─────────
def merge_q(s, d, wrongs):
    terms = T(s)
    e = E(terms)
    v = L.coef(e, d)
    return value(f'${pl(terms)}$ 合併同類項後，{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'${pl(terms)}={L.group_tex(terms)}={L.pt(e)}$，{NAME[d]}是 ${v}$。')


# ───────── 2、4. 加法的結果 ─────────
def sum_choice(s, wrong_polys, missing=False):
    ops = Q(s)
    r = L.ops_expr(ops)
    opts = [(f'${L.pt(r)}$', True)] + [(f'${L.pt(w)}$', L.same(w, r)) for w in wrong_polys]
    note = '缺項時，直式要補 0 才能把同類項對齊。' if missing else ''
    return statement(f'${L.ops_tex(ops)}$ 的結果是？', opts, f'{L.chain_tex(ops)}。{note}')


# ───────── 3、6、8. 加法結果的係數 ─────────
def sum_coef(s, d, wrongs, stem=None):
    ops = Q(s)
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(stem or f'${L.ops_tex(ops)}$ 的結果（降冪排列）中，{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'{L.chain_tex(ops)}，{NAME[d]}是 ${v}$。')


def ab_coef(a, b, d, wrongs):
    """A＝…、B＝…，A＋B 的係數（A、B 用中文說，題幹不寫成同一個括號式）。"""
    A, B = T(a), T(b)
    ops = [('+', A), ('+', B)]
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(f'若 $A={pl(A)}$，$B={pl(B)}$，則 $A+B$ 的{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'$A+B={L.ops_tex(ops)}$，{L.chain_tex(ops)}，{NAME[d]}是 ${v}$。')


# ───────── 5. 直式的對齊與補 0 ─────────
def align_q(top, bottom, which, wrong_rows):
    """直式第 which 列（'上'／'下'）要寫成哪一個；正確＝和原式相等、依降冪、次數 3～0 每一欄都有（缺項補 0）。"""
    ops = [('+', T(top)), ('+', T(bottom))]
    src = T(top) if which == '上' else T(bottom)
    maxd = max(d for _, t in ops for _, d in t)
    full = [(L.coef(E(src), d), d) for d in range(maxd, -1, -1)]

    def ok(ts):
        return L.same(E(ts), E(src)) and [d for _, d in ts] == list(range(maxd, -1, -1))
    opts = [(f'${pl(full)}$', ok(full))] + [(f'${pl(w)}$', ok(w)) for w in wrong_rows]
    return statement(f'用直式計算 ${L.ops_tex(ops)}$，每一列都從三次項到常數項逐欄寫出、缺項一律寫成係數 $0$ 的項。{which}面那一列要寫成哪一個？', opts,
                     f'依降冪排列，缺項補 0：${pl(full)}$。每一欄都是同類項，才能把係數相加。')


# ───────── 7. 哪一個計算正確 ─────────
def which_right(cases):
    """cases：[(題目字串, 結果字串)]，第一個是唯一正確的（SymPy 判斷）。"""
    opts = []
    for s, r in cases:
        ops = Q(s)
        rr = E(T(r))
        opts.append((f'${L.ops_tex(ops)}={pl(T(r))}$', L.same(L.ops_expr(ops), rr)))
    s0, _ = cases[0]
    return statement('下列哪一個計算正確？', opts, f'只有這一個正確：{L.chain_tex(Q(s0))}。其他的有把不是同類項的合併、次方相加或正負號算錯。')


# ───────── 9. 瓷磚的面積相加 ─────────
def tiles_sum(A, B, d, wrongs):
    """甲區 A＝[x² 塊數, x 塊數, 1 塊數]、乙區 B 同；兩區合起來的面積的係數。"""
    ta = [(A[0], 2), (A[1], 1), (A[2], 0)]
    tb = [(B[0], 2), (B[1], 1), (B[2], 0)]
    ops = [('+', ta), ('+', tb)]
    v = L.coef(L.ops_expr(ops), d)
    return with_figure(value(
        f'甲區用了 ${A[0]}$ 塊 $x^2$ 磚、${A[1]}$ 塊 $x$ 磚、${A[2]}$ 塊 $1$ 磚，乙區用了 ${B[0]}$ 塊 $x^2$ 磚、${B[1]}$ 塊 $x$ 磚、${B[2]}$ 塊 $1$ 磚（如圖）。兩區的總面積寫成多項式，{NAME[d]}是多少？',
        v, npick(int(v), wrongs),
        f'總面積 $={L.ops_tex(ops)}={L.pt(L.ops_expr(ops))}$：同一種瓷磚的塊數相加。'), L.tiles_svg([('甲區', A), ('乙區', B)]))


# ───────── 10. 和的次數 ─────────
def sum_degree(s, wrongs):
    ops = Q(s)
    r = L.ops_expr(ops)
    d = L.deg(r)
    return value(f'${L.ops_tex(ops)}$ 的結果是幾次多項式？', d, npick(d, wrongs),
                 f'{L.chain_tex(ops)}，最高次項是 ${L.tt(L.coef(r, d), d, True)}$，所以是 ${d}$ 次多項式。')


SLOTS = [
    slot(1, '合併同類項', [
        merge_q('4x^2-3x+x^2+7x', 1, [10, -4, 5, 3]),
        merge_q('-2x^3+5x+6x^3-x', 3, [8, -8, 6, 2]),
        merge_q('x^2+8-3x^2-2', 2, [-3, 4, 2, 6]),
    ]),
    slot(2, '多項式加法的結果', [
        sum_choice('(2x^2+5x-1)+(x^2-3x+4)', [3 * x**2 + 8 * x + 3, 3 * x**4 + 2 * x**2 + 3, 3 * x**2 + 2 * x + 5]),
        sum_choice('(4x^2-x+6)+(-3x^2+2x-1)', [7 * x**2 + x + 5, x**2 - 3 * x + 5, x**2 + x + 7]),
        sum_choice('(-x^2+3x+2)+(5x^2-4x+7)', [4 * x**2 + 7 * x + 9, 6 * x**2 - x + 9, 4 * x**2 - x + 5]),
    ]),
    slot(3, '加法結果的係數', [
        sum_coef('(3x^2-4x+6)+(-5x^2+x-2)', 2, [8, 2, -8, -15]),
        sum_coef('(6x^2+2x-7)+(x^2-9x+3)', 1, [11, 7, -11, -18]),
        sum_coef('(-2x^2+5x-4)+(7x^2-x-6)', 0, [2, 10, -2, 24]),
    ]),
    slot(4, '缺項的加法', [
        sum_choice('(4x^3-2x+5)+(x^2+3x-8)', [5 * x**3 + x - 3, 4 * x**3 + x**2 - 5 * x - 3, 5 * x**2 + x - 3], missing=True),
        sum_choice('(2x^2+7)+(-x^3+4x-1)', [x**3 + 4 * x + 6, -x**3 + 6 * x**2 + 6, x**2 + 4 * x + 6], missing=True),
        sum_choice('(-3x^3+x^2-6)+(5x^3-2x)', [2 * x**3 - x**2 - 6, 2 * x**3 + x**2 - 8, 2 * x**3 + x**2 + 2 * x - 6], missing=True),
    ]),
    slot(5, '直式的對齊與補 0', [
        align_q('x^3+5x-2', '2x^2-x+4', '上', [T('x^3+5x-2'), T('x^3+5x^2-2'), T('5x+x^3-2')]),
        align_q('3x^3-x^2+6', '-4x^3+2x-1', '上', [T('3x^3-x^2+6'), T('3x^3-x^2+6x'), T('6-x^2+3x^3')]),
        align_q('2x^3-x+7', '3x^3+5x^2+4', '下', [T('3x^3+5x^2+4'), T('3x^3+5x+4'), T('4+5x^2+3x^3')]),
    ]),
    slot(6, '三次式加法的係數', [
        sum_coef('(2x^3-x^2+4)+(-5x^3+3x-1)', 3, [-7, 7, 3, -10]),
        sum_coef('(x^3+6x^2-2x)+(4x^3-x^2+8)', 2, [7, -5, 5, -6]),
        sum_coef('(-4x^3+3x+9)+(x^3+2x^2-7x)', 1, [10, -10, 4, -21]),
    ]),
    slot(7, '哪一個加法算對了', [
        which_right([('(3x^2+x-5)+(x^2-4x+2)', '4x^2-3x-3'), ('(3x^2+x-5)+(x^2-4x+2)', '4x^4-3x^2-3'), ('(2x^2-6x+1)+(x+4)', '2x^2-x+5'), ('(x^2+2x)+(5x-3)', '8x^2-3')]),
        which_right([('(5x^2-2x+3)+(-x^2+7x)', '4x^2+5x+3'), ('(5x^2-2x+3)+(-x^2+7x)', '4x^2+5x+10'), ('(x^2+4)+(2x-1)', '3x^2+3'), ('(-2x^2+x+1)+(2x^2-x+6)', '4x^2+7')]),
        which_right([('(2x^3+x-4)+(x^2-3x+1)', '2x^3+x^2-2x-3'), ('(2x^3+x-4)+(x^2-3x+1)', '3x^3-2x-3'), ('(4x^2-x)+(2x+3)', '6x^2-x+3'), ('(x^2+3x)+(x^2-3x)', '2x^4')]),
    ]),
    slot(8, '兩式相加的係數', [
        ab_coef('2x^2-x+5', '-x^2+4x-9', 1, [5, -3, -5, 1]),
        ab_coef('-3x^2+5x+1', '7x^2-2x-9', 0, [10, -10, 8, 1]),
        ab_coef('x^3-2x^2+4', '3x^2+x-5', 2, [-5, 5, 3, -2]),
    ]),
    slot(9, '瓷磚的面積相加', [
        tiles_sum([2, 1, 4], [1, 5, 2], 1, [5, 4, 3, 7]),
        tiles_sum([3, 2, 1], [2, 4, 5], 0, [5, 4, 1, 11]),
        tiles_sum([1, 6, 3], [4, 2, 2], 2, [4, 1, 8, 9]),
    ]),
    slot(10, '和的次數', [
        sum_degree('(x^3+2x^2-1)+(-x^3+x+5)', [3, 6, 1, 0]),
        sum_degree('(2x^2+3x)+(-2x^2+x-4)', [2, 4, 0, 3]),
        sum_degree('(x^3-4x)+(x^2+4x)', [2, 5, 1, 6]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-2c', '1-2 多項式的加減（3）多項式的加法 課後檢核',
           '依課本 1-2 p.25–27（瓷磚合併、加法的橫式與直式、例 1、例 2、缺項補 0、隨堂）與 p.32–33 自我評量自編換數字題', SLOTS)
