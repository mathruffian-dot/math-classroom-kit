r"""1-2(4) 多項式的減法與加減混合：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-2d.py
範圍：1-2(1)～(3) 全部＋這一堂：括號前是負號的去括號（括號內每一項都變號）、多項式的減法（橫式、直式、缺項補 0）、
三個多項式的加減混合、由兩式的和求另一個多項式。不用 1-3 多項式的乘除。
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
from quizlib import export, slot, statement, value  # noqa: E402

x, T, Q, pl, E = L.x, L.T, L.Q, L.pl, L.E
NAME = {3: '三次項的係數', 2: '二次項的係數', 1: '一次項的係數', 0: '常數項'}


# ───────── 1. 去括號 ─────────
def neg_q(s, wrong_term_lists):
    terms = T(s)
    right = [(-c, d) for c, d in terms]
    opts = [(f'${pl(right)}$', True)] + [(f'${pl(w)}$', L.same(E(w), -E(terms))) for w in wrong_term_lists]
    return statement(f'$-({pl(terms)})$ 去括號後是哪一個？', opts, f'括號前是負號，括號內每一項都變號：$-({pl(terms)})={pl(right)}$。')


# ───────── 2、3、4、6. 運算結果 ─────────
def ops_choice(s, wrong_polys):
    ops = Q(s)
    r = L.ops_expr(ops)
    opts = [(f'${L.pt(r)}$', True)] + [(f'${L.pt(w)}$', L.same(w, r)) for w in wrong_polys]
    return statement(f'${L.ops_tex(ops)}$ 的結果是？', opts, f'{L.chain_tex(ops)}。括號前是負號時，括號內每一項都要變號。')


def ops_coef(s, d, wrongs):
    ops = Q(s)
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(f'${L.ops_tex(ops)}$ 的結果（降冪排列）中，{NAME[d]}是多少？', v, npick(int(v), wrongs), f'{L.chain_tex(ops)}，{NAME[d]}是 ${v}$。')


# ───────── 5. 直式減法 ─────────
def vertical_q(top, bottom, d, wrongs):
    A, B = T(top), T(bottom)
    ops = [('+', A), ('-', B)]
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(f'用直式計算：上面一列 ${pl(A)}$，減去下面一列 ${pl(B)}$（同類項已對齊）。結果的{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'每一欄的係數相減：${L.ops_tex(ops)}={L.pt(r)}$，{NAME[d]}是 ${v}$。')


# ───────── 7. 已知和求另一式 ─────────
def inverse_q(known, total, d, wrongs):
    K, S_ = T(known), T(total)
    ops = [('+', S_), ('-', K)]
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(f'一個多項式與 ${pl(K)}$ 的和是 ${pl(S_)}$，這個多項式的{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'這個多項式＝和－已知的式子：{L.chain_tex(ops)}，{NAME[d]}是 ${v}$。')


# ───────── 8. 哪一個減法算對了 ─────────
def which_right(cases):
    opts = []
    for s, r in cases:
        ops = Q(s)
        opts.append((f'${L.ops_tex(ops)}={pl(T(r))}$', L.same(L.ops_expr(ops), E(T(r)))))
    return statement('下列哪一個計算正確？', opts, f'只有這一個正確：{L.chain_tex(Q(cases[0][0]))}。其他的去括號時只把第一項變號，或合併時算錯。')


# ───────── 9. B−A ─────────
def ba_coef(a, b, d, wrongs):
    A, B = T(a), T(b)
    ops = [('+', B), ('-', A)]
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    return value(f'若 $A={pl(A)}$，$B={pl(B)}$，則 $B-A$ 的{NAME[d]}是多少？', v, npick(int(v), wrongs),
                 f'$B-A={L.ops_tex(ops)}$，{L.chain_tex(ops)}，{NAME[d]}是 ${v}$。注意是 $B$ 減 $A$。')


# ───────── 10. 差的次數 ─────────
def diff_degree(s, wrongs):
    ops = Q(s)
    r = L.ops_expr(ops)
    dd = L.deg(r)
    return value(f'${L.ops_tex(ops)}$ 的結果是幾次多項式？', dd, npick(dd, wrongs),
                 f'{L.chain_tex(ops)}，最高次項是 ${L.tt(L.coef(r, dd), dd, True)}$，所以是 ${dd}$ 次多項式。')


SLOTS = [
    slot(1, '括號前是負號的去括號', [
        neg_q('3x^2-2x+5', [T('-3x^2-2x+5'), T('3x^2+2x-5'), T('-3x^2-2x-5')]),
        neg_q('-x^2+6x-4', [T('-x^2-6x+4'), T('x^2+6x-4'), T('x^2-6x-4')]),
        neg_q('5x^2+x-7', [T('-5x^2+x-7'), T('-5x^2-x-7'), T('5x^2-x+7')]),
    ]),
    slot(2, '多項式減法的結果', [
        ops_choice('(5x^2+2x-3)-(2x^2-4x+1)', [3 * x**2 - 2 * x - 2, 3 * x**2 - 2 * x - 4, 7 * x**2 - 2 * x - 2]),
        ops_choice('(x^2-3x+6)-(4x^2+x-2)', [-3 * x**2 - 2 * x + 4, -3 * x**2 - 4 * x + 4, 5 * x**2 - 2 * x + 4]),
        ops_choice('(-2x^2+7x-1)-(-3x^2+2x-5)', [-5 * x**2 + 9 * x - 6, x**2 + 9 * x + 4, -x**2 + 5 * x + 4]),
    ]),
    slot(3, '減法結果的係數', [
        ops_coef('(6x^2-5x+2)-(x^2-3x+8)', 1, [-8, 2, -2, 8]),
        ops_coef('(-x^2+4x+9)-(2x^2-x-3)', 0, [6, 12, -12, -6]),
        ops_coef('(3x^2+x-7)-(-4x^2+6x+2)', 2, [-1, 1, 7, 12]),
    ]),
    slot(4, '缺項的減法', [
        ops_coef('(2x^3-5x+1)-(x^2-3x+4)', 1, [-8, 2, -3, 8]),
        ops_coef('(4x^2-6)-(x^3+2x-5)', 3, [1, 3, -3, 0]),
        ops_coef('(x^3+3x^2-2)-(5x^3-x+6)', 0, [4, -4, 8, -6]),
    ]),
    slot(5, '直式減法', [
        vertical_q('6x^2-x+3', '2x^2-4x-5', 0, [-2, 8, 2, -8]),
        vertical_q('3x^2+5x-8', '7x^2-2x+1', 1, [3, -7, 9, 2]),
        vertical_q('-2x^2+x+6', '3x^2+4x-2', 2, [1, -1, 5, -6]),
    ]),
    slot(6, '三個多項式的加減', [
        ops_coef('(x^2+4x)-(3x-1)+(2x^2-5)', 1, [7, -1, -7, 3]),
        ops_coef('(4x^2-3)-(x^2+5x)-(2x^2-x+1)', 0, [-2, 4, -3, 2]),
        ops_coef('(2x^2-x+4)+(x-6)-(5x^2+3x)', 2, [-7, 3, 8, -1]),
    ]),
    slot(7, '已知和求另一式', [
        inverse_q('2x^2-x+7', '5x^2+x-4', 0, [2, -2, 10, -4]),
        inverse_q('-x^2+4x-2', '3x^2+x+8', 1, [5, 3, -5, 4]),
        inverse_q('3x^2-5x+1', 'x^2+2x-6', 2, [4, 2, -4, 3]),
    ]),
    slot(8, '哪一個減法算對了', [
        which_right([('(4x^2-x+3)-(x^2-2x+5)', '3x^2+x-2'), ('(4x^2-x+3)-(x^2-2x+5)', '3x^2-3x-2'), ('(2x^2+3x)-(x^2-4)', 'x^2+3x-4'), ('(5x^2-2)-(5x^2+x)', '-x-2+x^2')]),
        which_right([('(x^2+5x-2)-(3x^2-x-4)', '-2x^2+6x+2'), ('(x^2+5x-2)-(3x^2-x-4)', '-2x^2+4x-6'), ('(6x-1)-(2x^2+6x)', '2x^2-1'), ('(3x^2+x)-(x+3)', '3x^2+2x-3')]),
        which_right([('(2x^3-x+4)-(x^3+3x-1)', 'x^3-4x+5'), ('(2x^3-x+4)-(x^3+3x-1)', 'x^3+2x+3'), ('(x^2-7)-(-x^2+7)', '0'), ('(4x^2+2x)-(x^2-2x)', '3x^2')]),
    ]),
    slot(9, '注意誰減誰：B−A', [
        ba_coef('3x^2-2x+5', 'x^2+4x-1', 2, [2, 4, -4, 3]),
        ba_coef('-x^2+5x-3', '2x^2-x+9', 1, [6, 4, -4, 5]),
        ba_coef('4x^2+x-7', '-x^2+3x+2', 0, [-9, 5, -5, 7]),
    ]),
    slot(10, '減法結果的次數', [
        diff_degree('(3x^3+x^2-2)-(3x^3-4x+1)', [3, 0, 6, 1]),
        diff_degree('(2x^2-5x+1)-(2x^2+x-3)', [2, 0, 4, 3]),
        diff_degree('(x^3-x^2)-(x^2+x)', [2, 1, 5, 4]),
    ]),
]

if __name__ == '__main__':
    export('g8-1-2d', '1-2 多項式的加減（4）多項式的減法與加減混合 課後檢核',
           '依課本 1-2 p.28–30（減法的橫式與直式、例 3、例 4、例 5、隨堂）與 p.32–33 自我評量自編換數字題', SLOTS)
