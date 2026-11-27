r"""八上 4-1 因式分解法解一元二次方程式：回家作業手寫題庫（g8-4-1a～d），每個題位至少 5 題。

用法：python -X utf8 scripts/homework-src/g8-4-1.py
輸出：content/homework/g8-4-1a.json … g8-4-1d.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-4-1a..d.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「解…」「判別…」「求…」「說明…」），再補新題；
課本例題、隨堂、自我評量 p.159–160 第 1～3 題分別放進對應的題位（solution 註明出處）。範圍累積：4-1(1) 只用先備與這一堂，依此類推。
長方形面積列式的題目附 SVG 圖（用題目自己的數字、照實際比例畫）。

核算（每一題都做）：
1. 解方程式：答案由 SymPy solve 算出；詳解的每一個等號（移項、同乘同除、分解）都用 SymPy 展開核對。
2. 由解求係數、另一解、代入求值：答案由 SymPy 代入、解一次方程式算出。
3. 判別是不是解、是不是一元二次方程式：由 SymPy 代入或整理後的次數判斷。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))
_s = importlib.util.spec_from_file_location('g841lib', QS / 'g8-4-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

from sympy import Poly, Rational, expand, ilcm, latex, nsimplify, solve, symbols  # noqa: E402

x, m, n = L.x, L.m, L.n
a_, b_ = symbols('a b')
R = Rational
rt, pr, pt, eq_tex, roots, sol_tex, prod_tex = L.rt, L.pr, L.pt, L.eq_tex, L.roots, L.sol_tex, L.prod_tex
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.34–35（教學活動連結分析表 4-1：學習表現 a-IV-6，學習內容 A-8-6、A-8-7）'
GUIDE_P = '備課用書 05-115國中數學2上-備課-L04(115f231513).pdf'
CODES = {
    'a-IV-6': ('performance', '理解一元二次方程式及其解的意義，能以因式分解和配方法求解和驗算，並能運用到日常生活的情境解決問題。'),
    'A-8-6': ('content', '一元二次方程式的意義：一元二次方程式及其解，具體情境中列出一元二次方程式。'),
    'A-8-7': ('content', '一元二次方程式的解法與應用：利用因式分解、配方法、公式解一元二次方程式；應用問題；使用計算機計算一元二次方程式根的近似值。'),
    'A-8-5': ('content', '因式分解的方法：提公因式法；利用乘法公式與十字交乘法因式分解。'),
}
P6 = ['a-IV-6']
C6 = ['A-8-6']
C7 = ['A-8-7']
C57 = ['A-8-5', 'A-8-7']


def V(stem, answer, solution, space=2, figure=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


# ═════════ 共用：解方程式的詳解 ═════════
def factor_tex(e):
    """e（整係數）分解成 k·∏(一次式) 的 LaTeX，並核對。"""
    rs = roots(e)
    lins = [(r.q, -r.p) for r in rs] if len(rs) == 2 else [(rs[0].q, -rs[0].p)] * 2
    lins.sort(key=lambda t: t[1] != 0)  # 公因式 x 寫在前面：2x(x-4)
    lead = Poly(e, x).LC()
    k_ = lead / (lins[0][0] * lins[1][0])
    assert k_.is_integer
    return L.factor_check(e, int(k_), *lins)


def solve_steps(lhs, rhs, show, simplify=True, how='', direct=False):
    """解 lhs＝rhs：移項整理 →（化簡係數）→ 分解 → 兩個解。回傳 (答案, 詳解)。
    direct：不展開，直接寫分解的結果（題目已是乘積＝0、平方差、提公因式 ax＋b 的題型，how 寫用了什麼方法）。"""
    e = expand(lhs - rhs)
    steps = []
    if rhs == 0 and lhs.is_Mul:
        direct = True
    if not direct and (rhs != 0 or expand(lhs) != lhs):
        steps.append(rf'{"展開、" if expand(lhs) != lhs else ""}移項整理：${eq_tex(e)}$')
    cs = Poly(e, x).all_coeffs()
    den = ilcm(*[nsimplify(c).q for c in cs])
    if den > 1:
        e = expand(e * den)
        steps.append(rf'等號兩邊同乘以 ${den}$：${eq_tex(e)}$')
    cont = Poly(e, x).content()
    if simplify and not direct and cont > 1 and e.coeff(x, 0) != 0:
        e = expand(e / cont)
        steps.append(rf'等號兩邊同除以 ${cont}$：${eq_tex(e)}$')
    rs = roots(e)
    steps.append(rf'{how}${factor_tex(e)}=0$')
    steps.append(sol_tex(rs))
    assert roots(expand(lhs - rhs)) == rs
    return sol_tex(rs), '；'.join(steps) + '。'


def solve_q(show, lhs, rhs=0, note='', simplify=True, space=2, how='', direct=False):
    ans, sol = solve_steps(lhs, rhs, show, simplify, how, direct)
    return V(rf'解一元二次方程式 ${show}$。', ans, sol + note, space)


# ═════════ 4-1(1) ═════════
def judge_quad(show, lhs, rhs, note=''):
    ok = L.degree2(lhs, rhs)
    e = expand(lhs - rhs)
    deg = Poly(e, x).degree() if e != 0 and not e.is_number and not (e.free_symbols - {x}) else None
    why = rf'整理成 ${eq_tex(e)}$，' + ('只含一種未知數 $x$、最高次數是 $2$，是一元二次方程式' if ok else (f'最高次數是 ${deg}$，不是一元二次方程式' if deg else '不是一元二次方程式'))
    return V(rf'判斷 ${show}$ 是不是一元二次方程式，並說明理由。', '是' if ok else '不是', why + '。' + note, 1)


def tidy_q(show, lhs, rhs, note=''):
    e = expand(lhs - rhs)
    if e.coeff(x, 2) < 0:
        e = -e
    return V(rf'把 ${show}$ 展開、移項，整理成 $ax^2+bx+c=0$（$a>0$）的形式。', f'${eq_tex(e)}$',
             rf'展開：${pt(lhs)}={pt(rhs)}$；移項整理：${eq_tex(e)}$。' + note, 1)


def rect_q(k_, area, w):
    e = x * (x + k_) - area
    assert e.subs(x, w) == 0
    fig = L.svg_rect(f'x+{k_}', 'x', f'{area} 平方公分', ratio=float(R(w + k_, w)))
    return V(rf'長方形的長比寬多 ${k_}$ 公分，面積是 ${area}$ 平方公分。設寬為 $x$ 公分，列出一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式。',
             f'$x(x+{k_})={area}$，即 ${eq_tex(e)}$', rf'長是 $x+{k_}$，面積＝長×寬：$x(x+{k_})={area}$，展開移項：${eq_tex(e)}$。（寬是 ${w}$ 公分：${w}\times{w + k_}={area}$。）', 1, fig)


def rect_q2(l1, l2, area, w, note=''):
    """長 (x＋l1)、寬 (x＋l2)。"""
    e = expand((x + l1) * (x + l2) - area)
    assert e.subs(x, w) == 0
    fig = L.svg_rect(L.lin(1, l1), L.lin(1, l2), f'{area}', ratio=float(R(w + l1, w + l2)))
    return V(rf'長方形的長為 ${L.par(1, l1)}$，寬為 ${L.par(1, l2)}$，面積為 ${area}$。依長方形面積公式列出一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式。',
             f'${L.par(1, l1)}{L.par(1, l2)}={area}$，即 ${eq_tex(e)}$', rf'長×寬＝面積：${L.par(1, l1)}{L.par(1, l2)}={area}$，展開 ${pt((x + l1) * (x + l2))}={area}$，移項 ${eq_tex(e)}$。' + note, 1, fig)


def plug_q(expr, v):
    val = expr.subs(x, v)
    return V(rf'當 $x={rt(v)}$ 時，求 ${pt(expr)}$ 的值。', f'${rt(val)}$', rf'把 $x$ 換成 ${pr(v)}$：${L.plug_tex(pt(expr), v)}={rt(val)}$。', 1)


def isroot_q(v, lhs, rhs, show, note=''):
    e = expand(lhs - rhs)
    ok = e.subs(x, v) == 0
    lv = lhs.subs(x, v)
    return V(rf'判別 $x={rt(v)}$ 是不是方程式 ${show}$ 的解，並寫出代入的過程。', '是' if ok else '不是',
             rf'把 $x={rt(v)}$ 代入左式：${L.plug_tex(show.split("=")[0], v)}={rt(lv)}$' + (rf'，等於右邊的 ${rt(rhs)}$，等號成立，所以是解' if ok else rf'，不等於右邊的 ${rt(rhs)}$，等號不成立，所以不是解') + '。' + note, 1)


def two_eqs(v, e1, e2):
    o1, o2 = L.is_root(e1, v), L.is_root(e2, v)
    return V(rf'分別判別 $x={rt(v)}$ 是不是 (1) ${eq_tex(e1)}$、(2) ${eq_tex(e2)}$ 的解。', f'(1) {"是" if o1 else "不是"}；(2) {"是" if o2 else "不是"}',
             rf'(1) ${L.plug_tex(pt(e1), v)}={rt(e1.subs(x, v))}$；(2) ${L.plug_tex(pt(e2), v)}={rt(e2.subs(x, v))}$。值是 $0$ 才是解。', 1)


def coef_q(tmpl, ttex, v, unk, note=''):
    u = {'m': m, 'n': n}[unk]
    sub = expand(tmpl.subs(x, v))
    s = solve(sub, u)
    assert len(s) == 1
    return V(rf'若 $x={rt(v)}$ 為 ${ttex}=0$ 的一個解，求 ${unk}$ 的值。', f'${unk}={rt(s[0])}$',
             rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，${latex(sub)}=0$，${unk}={rt(s[0])}$。' + note, 1)


def word_q(stem, lhs, rhs, how, figure=None):
    e = expand(lhs - rhs)
    return V(stem + '列出一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式。', f'${eq_tex(e)}$', how + rf'整理成 ${eq_tex(e)}$。', 1, figure)


def square_fig(old, add, area):
    """正方形示意圖：原來的邊長 old（虛線小正方形），增加 add 後的大正方形，面積寫在中間（第 13 次複審：幾何題附圖）。"""
    S, s0 = 200, round(200 * 5 / 8)  # 依題目的數字：原邊長 5、新邊長 8
    x0, y0 = 70, 20
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x0 + S + 40} {y0 + S + 50}" width="{x0 + S + 40}" height="{y0 + S + 50}" font-family="Times New Roman, serif" font-size="18">'
            f'<rect x="{x0}" y="{y0}" width="{S}" height="{S}" fill="#e8f1fd" stroke="#1f2a56" stroke-width="2"/>'
            f'<rect x="{x0}" y="{y0 + S - s0}" width="{s0}" height="{s0}" fill="none" stroke="#1f2a56" stroke-width="1.5" stroke-dasharray="6 4"/>'
            f'<text x="{x0 + s0 / 2}" y="{y0 + S + 22}" text-anchor="middle" font-style="italic">{old}</text>'
            f'<text x="{x0 + s0 + (S - s0) / 2}" y="{y0 + S + 22}" text-anchor="middle">{add}</text>'
            f'<text x="{x0 - 10}" y="{y0 + S / 2 + 6}" text-anchor="end" font-style="italic">{old}+{add}</text>'
            f'<text x="{x0 + S / 2 + 20}" y="{y0 + 40}" text-anchor="middle">{area}</text></svg>')


# ═════════ 4-1(2) ═════════
def meaning_q(l1, l2):
    A_, B_ = L.lin(*l1), L.lin(*l2)
    e = expand((l1[0] * x + l1[1]) * (l2[0] * x + l2[1]))
    rs = roots(e)
    return V(rf'說明為什麼由 $({A_})({B_})=0$ 可以得到 ${A_}=0$ 或 ${B_}=0$，並寫出方程式的解。', sol_tex(rs),
             rf'兩數相乘等於 $0$，至少有一個是 $0$（兩個不為 $0$ 的數相乘不可能是 $0$），所以 ${A_}=0$ 或 ${B_}=0$，{sol_tex(rs)}。', 2)


def zero_q(lhs, show):
    e = expand(lhs)
    rs = roots(e)
    assert 0 in rs
    return V(rf'不用解，說明方程式 ${show}$ 為什麼一定有一個解是 $0$；再解出另一個解。', f'另一個解 $x={rt([r for r in rs if r != 0][0])}$',
             rf'缺常數項，可以提出公因式 $x$：${factor_tex(e)}=0$，所以 $x=0$ 一定是解；另一個解 $x={rt([r for r in rs if r != 0][0])}$。', 2)


def divide_q(show, lhs, rhs, divisor, got, name='小明'):
    rs = roots(expand(lhs - rhs))
    lost = [r for r in rs if r != got]
    ans, sol = solve_steps(lhs, rhs, show, False)
    return V(rf'{name}解 ${show}$ 時，等號兩邊同除以 ${divisor}$，只得到 $x={rt(got)}$。他的作法對嗎？寫出正確的解。', f'不對；{ans}',
             rf'${divisor}$ 可能是 $0$，不能同除；$x={rt(lost[0])}$ 也滿足原式，同除會漏掉它。正確作法：{sol}', 2)


# ═════════ 4-1(3) ═════════
def double_q(e):
    rs = roots(e)
    yes = len(rs) == 1
    return V(rf'解方程式 ${eq_tex(e)}$，並判斷它的兩個解是否相等（重根）。', sol_tex(rs) + ('；是重根' if yes else '；不是重根'),
             rf'${factor_tex(e)}=0$，{sol_tex(rs)}，' + ('兩個因式相同，兩個解相等，是重根。' if yes else '兩個解不相等。'), 2)


def tidy2_q(show, lhs, rhs):
    e = expand(lhs - rhs)
    return V(rf'解 ${show}$ 時，第一步要把方程式展開、移項，整理成右邊為 $0$ 的形式。寫出整理後的方程式。', f'${eq_tex(e)}$',
             rf'展開：${pt(lhs)}={rt(rhs)}$，把 ${rt(rhs)}$ 移到左邊：${eq_tex(e)}$。', 1)


def build_q(r, s):
    e = expand((x - nsimplify(r)) * (x - nsimplify(s)) * nsimplify(r).q * nsimplify(s).q)
    return V(rf'寫出一個兩個解是 $x={rt(r)}$ 和 $x={rt(s)}$ 的一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式（係數是整數）。', f'${eq_tex(e)}$（或它的非零整數倍）',
             rf'兩個解是 ${rt(r)}$、${rt(s)}$，可以寫成 ${factor_tex(e)}=0$，展開得 ${eq_tex(e)}$。驗算：兩個數代入都等於 $0$。', 2)


def wrong_k_q(p, q, kk, name='小明'):
    e = expand((x + p) * (x + q) - kk)
    bad = [kk - p, kk - q]
    assert not any(L.is_root(e, b) for b in bad)
    ans, sol = solve_steps((x + p) * (x + q), kk, '', True)
    return V(rf'{name}解 ${L.par(1, p)}{L.par(1, q)}={kk}$：令 ${L.lin(1, p)}={kk}$ 或 ${L.lin(1, q)}={kk}$，得 $x={rt(bad[0])}$ 或 $x={rt(bad[1])}$。他的作法對嗎？寫出正確的解。',
             f'不對；{ans}', rf'右邊不是 $0$，不能令每個因式等於 ${kk}$（代入 $x={rt(bad[0])}$，左式是 ${rt(((x + p) * (x + q)).subs(x, bad[0]))}$）。正確作法：{sol}', 2)


# ═════════ 4-1(4) ═════════
def simplify_q(e):
    cs = Poly(e, x).all_coeffs()
    den = ilcm(*[nsimplify(c).q for c in cs])
    e2 = expand(e * den)
    cont = Poly(e2, x).content()
    e3 = expand(e2 / cont)
    k_ = R(den, cont)
    word = f'同乘以 ${rt(k_)}$' if k_.q == 1 else (f'同除以 ${rt(1 / k_)}$' if k_.p == 1 else f'同乘以 ${den}$ 再同除以 ${cont}$')
    return V(rf'把方程式 ${eq_tex(e)}$ 等號的左右兩邊同乘（或同除）以適當的數，化成係數都是整數、而且各整數係數的最大公因數為 $1$ 的方程式。', f'${eq_tex(e3)}$（整個方程式乘以 $-1$ 的寫法也對）',
             rf'等號兩邊{word}：${eq_tex(e3)}$。等量公理：解不會改變。', 1)


def other_q(tmpl, ttex, v, note=''):
    mv = solve(tmpl.subs(x, v), m)
    assert len(mv) == 1
    e = expand(tmpl.subs(m, mv[0]))
    rs = roots(e)
    oth = [r for r in rs if r != v]
    assert len(oth) == 1
    ans, sol = solve_steps(e, 0, '', True)
    return V(rf'若 $x={rt(v)}$ 為一元二次方程式 ${ttex}=0$ 的一個解，求 $m$ 的值及此方程式的另外一個解。', rf'$m={rt(mv[0])}$，另一解 $x={rt(oth[0])}$',
             rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，$m={rt(mv[0])}$。方程式為 ${eq_tex(e)}$；{sol}另一解是 $x={rt(oth[0])}$。' + note, 2)


def from_roots_q(r, s, lead):
    e = expand(lead * (x - r) * (x - s))
    lt = '' if lead == 1 else str(lead)
    return V(rf'若 $x={rt(r)}$ 與 $x={rt(s)}$ 是一元二次方程式 ${lt}x^2+mx+n=0$ 的兩個解，求 $m$、$n$ 的值。', rf'$m={rt(e.coeff(x, 1))}$，$n={rt(e.coeff(x, 0))}$',
             rf'方程式可以寫成 ${factor_tex(e)}=0$，展開 ${eq_tex(e)}$，所以 $m={rt(e.coeff(x, 1))}$、$n={rt(e.coeff(x, 0))}$。（也可以把兩個解分別代入，解聯立方程式。）', 2)


def root_value_q(e, target, ttex, how):
    want = None
    for r in solve(e, x):
        v = expand(target.subs(x, r))
        want = v if want is None else want
        assert expand(v - want) == 0
    return V(rf'若 $a$ 是方程式 ${eq_tex(e)}$ 的一個解，求 ${ttex}$ 的值（不必求出 $a$）。', f'${rt(want)}$',
             rf'$a$ 是解，代入方程式：' + '，'.join(f'${h}$' for h in how) + rf'，所以 ${ttex}={rt(want)}$。', 1)


def combo_q(tmpl, ttex, v, target, ttarget):
    sub = expand(tmpl.subs(x, v))
    k_ = sub.coeff(a_) / target.coeff(a_) if target.coeff(a_) else sub.coeff(b_) / target.coeff(b_)
    rest = expand(sub - k_ * target)
    assert rest.is_number
    want = -rest / k_
    return V(rf'若 $x={rt(v)}$ 是方程式 ${ttex}=0$ 的一個解，求 ${ttarget}$ 的值。', f'${rt(want)}$',
             rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，即 ${latex(sub)}=0$，所以 ${ttarget}={rt(want)}$。', 1)


def find_m_q(tmpl, ttex, v):
    sub = expand(tmpl.subs(x, v))
    s = solve(sub, m)
    assert len(s) == 1
    e = expand(tmpl.subs(m, s[0]))
    assert L.degree2(e)
    return V(rf'若 $x={rt(v)}$ 為一元二次方程式 ${ttex}=0$ 的一個解，求 $m$ 的值。', f'$m={rt(s[0])}$',
             rf'將 $x={rt(v)}$ 代入：${L.plug_tex(ttex, v)}=0$，整理得 ${latex(sub)}=0$，$m={rt(s[0])}$（此時方程式是 ${eq_tex(e)}$）。', 1)


T = '（課本 p.{}{}）'


def src(p, what):
    return T.format(p, what)


A_SLOTS = [
    ('q1', 0, P6, C6, [judge_quad('-4x+7=x^2', -4 * x + 7, x**2, ''), judge_quad('5x^2-x^3=2', 5 * x**2 - x**3, 2, ''),
                       judge_quad('3x^2-2x+1=3x^2+4x-5', 3 * x**2 - 2 * x + 1, 3 * x**2 + 4 * x - 5, ''),
                       judge_quad('x(x+1)=x(x+2)', x * (x + 1), x * (x + 2), '（備課用書 p.230 教學眉批）'), judge_quad('(x+2)^2=3x', (x + 2)**2, 3 * x, '')]),
    ('q2', 0, P6, C6, [tidy_q('4x(x-1)=3', 4 * x * (x - 1), 3, ''), tidy_q('x(x+9)=52', x * (x + 9), 52, ''),
                       tidy_q('(x+4)(x-3)=3x', (x + 4) * (x - 3), 3 * x), tidy_q('2x(x+1)=x+6', 2 * x * (x + 1), x + 6), tidy_q('(2x-1)^2=x^2+3', (2 * x - 1)**2, x**2 + 3)]),
    ('q3', 1, P6, C6, [rect_q2(8, -1, 36, 4), rect_q(5, 66, 6), rect_q(2, 35, 5), rect_q(7, 60, 5), rect_q(4, 77, 7)]),
    ('q4', 2, P6, C6, [plug_q(x**2 - 5 * x + 3, -2), plug_q(2 * x**2 - x - 4, 3), plug_q(-x**2 + 4 * x - 3, 2), plug_q(x**2 + 6 * x + 1, -4), plug_q(3 * x**2 + 2 * x - 5, -1)]),
    ('q5', 2, P6, C6, [isroot_q(2, x**2 - 4 * x + 5, 0, 'x^2-4x+5=0', ''), isroot_q(-3, x**2 + 10 * x + 21, 0, 'x^2+10x+21=0', ''),
                       isroot_q(3, x**2 - 8 * x + 15, 0, 'x^2-8x+15=0'), isroot_q(-1, 2 * x**2 + 7 * x + 5, 0, '2x^2+7x+5=0'), isroot_q(4, x**2 - 7 * x + 12, 0, 'x^2-7x+12=0')]),
    ('q6', 2, P6, C6, [two_eqs(2, x**2 - 5 * x + 6, x**2 + 5 * x + 6), two_eqs(-3, 2 * x**2 + 7 * x + 3, 2 * x**2 - 7 * x + 3), two_eqs(1, 4 * x**2 - 3 * x - 1, 4 * x**2 + 3 * x - 1),
                       two_eqs(-4, 2 * x**2 + 7 * x - 4, 3 * x**2 + 11 * x - 4), two_eqs(5, 3 * x**2 - 14 * x - 5, 3 * x**2 + 14 * x - 5)]),
    ('q7', 2, P6, C6, [coef_q(x**2 + 7 * x + m, 'x^2+7x+m', 2, 'm'), coef_q(x**2 - 5 * x + m, 'x^2-5x+m', 4, 'm'), coef_q(x**2 + 2 * x + m, 'x^2+2x+m', -10, 'm'),
                       coef_q(2 * x**2 - 3 * x + m, '2x^2-3x+m', 3, 'm'), coef_q(x**2 - 6 * x + m, 'x^2-6x+m', -6, 'm')]),
    ('q8', 2, P6, C6, [coef_q(2 * x**2 + n * x + 9, '2x^2+nx+9', -1, 'n'), coef_q(x**2 + n * x - 8, 'x^2+nx-8', 2, 'n'), coef_q(3 * x**2 + n * x - 7, '3x^2+nx-7', 1, 'n'),
                       coef_q(x**2 + n * x + 8, 'x^2+nx+8', -4, 'n'), coef_q(4 * x**2 + n * x - 2, '4x^2+nx-2', -2, 'n')]),
    ('q9', 2, P6, C6, [isroot_q(1, 3 * x**2 - 5 * x - 4, 0, '3x^2-5x-4=0', src(159, ' 自我評量第 1 題 (1)')), isroot_q(-2, x**2 - 8 * x - 20, 0, 'x^2-8x-20=0', ''),
                       isroot_q(3, (x - 3) * (x + 2), 1, '(x-3)(x+2)=1', src(159, ' 自我評量第 1 題 (3)')), isroot_q(-R(2, 3), (x + 1) * (3 * x + 2), 0, '(x+1)(3x+2)=0', src(159, ' 自我評量第 1 題 (4)')),
                       isroot_q(-5, (x + 2) * (x - 1), 12, '(x+2)(x-1)=12')]),
    ('q10', 1, P6, C6, [word_q(r'兩個正整數相差 $6$，乘積是 $91$。設較小的數為 $x$，', x * (x + 6), 91, r'較大的數是 $x+6$，$x(x+6)=91$，'),
                        word_q(r'兩個連續正整數的乘積是 $110$。設較小的數為 $x$，', x * (x + 1), 110, r'較大的數是 $x+1$，$x(x+1)=110$，'),
                        word_q(r'一個數的平方比它的 $5$ 倍多 $14$。設這個數為 $x$，', x**2, 5 * x + 14, r'$x^2=5x+14$，'),
                        word_q(r'正方形的邊長增加 $3$ 公分後，面積是 $64$ 平方公分。設原來的邊長為 $x$ 公分，', (x + 3)**2, 64, r'$(x+3)^2=64$，展開 $x^2+6x+9=64$，', square_fig('x', '3', '64 平方公分')),
                        word_q(r'兩個連續正偶數的乘積是 $120$。設較小的數為 $x$，', x * (x + 2), 120, r'較大的數是 $x+2$，$x(x+2)=120$，')]),
]

B_SLOTS = [
    ('q1', 0, P6, C7, [solve_q('(x+1)(x-7)=0', (x + 1) * (x - 7), 0, '', space=1), solve_q('(x-4)(x+8)=0', (x - 4) * (x + 8), space=1),
                       solve_q('(x+1)(x+9)=0', (x + 1) * (x + 9), space=1), solve_q('x(x+15)=0', x * (x + 15), space=1), solve_q('(x-5)(x-8)=0', (x - 5) * (x - 8), space=1)]),
    ('q2', 0, P6, C7, [solve_q('(3x-4)(2x+7)=0', (3 * x - 4) * (2 * x + 7), 0, '', space=1), solve_q('(2x+3)(x-5)=0', (2 * x + 3) * (x - 5), space=1),
                       solve_q('(5x-3)(x+2)=0', (5 * x - 3) * (x + 2), space=1), solve_q('(4x+3)(3x-2)=0', (4 * x + 3) * (3 * x - 2), space=1), solve_q('(x-6)(2x-7)=0', (x - 6) * (2 * x - 7), space=1)]),
    ('q3', 1, P6, C7, [solve_q('3x^2-11x=0', 3 * x**2 - 11 * x, 0, '', False), solve_q('14x^2+4x=0', 14 * x**2 + 4 * x, 0, '', False),
                       solve_q('x^2+18x=0', x**2 + 18 * x, 0, '', False), solve_q('5x^2-45x=0', 5 * x**2 - 45 * x, 0, '', False), solve_q('9x^2+6x=0', 9 * x**2 + 6 * x, 0, '', False)]),
    ('q4', 1, P6, C7, [solve_q('x^2=16x', x**2, 16 * x, '' + '不能兩邊同除以 $x$。', False), solve_q('2x^2=-7x', 2 * x**2, -7 * x, '', False),
                       solve_q('x^2=8x', x**2, 8 * x, '', False), solve_q('3x^2=5x', 3 * x**2, 5 * x, '', False), solve_q('2x^2=-9x', 2 * x**2, -9 * x, '', False)]),
    ('q5', 1, P6, C7, [zero_q(x**2 - 21 * x, 'x^2-21x=0'), zero_q(3 * x**2 + 4 * x, '3x^2+4x=0'), zero_q(5 * x**2 - 2 * x, '5x^2-2x=0'), zero_q(x**2 + 11 * x, 'x^2+11x=0'),
                       zero_q(4 * x**2 + 10 * x, '4x^2+10x=0')]),
    ('q6', 1, P6, C7, [solve_q('4x(2x+1)=3(2x+1)', 4 * x * (2 * x + 1), 3 * (2 * x + 1), '', False, how='移項後提出公因式 $2x+1$：', direct=True),
                       solve_q('4x(3x-2)=3(3x-2)', 4 * x * (3 * x - 2), 3 * (3 * x - 2), src(159, ' 自我評量第 2 題 (2)'), False, how='移項後提出公因式 $3x-2$：', direct=True),
                       solve_q('2x(x+5)=3(x+5)', 2 * x * (x + 5), 3 * (x + 5), '', False, how='移項後提出公因式 $x+5$：', direct=True), solve_q('x(4x-1)=5(4x-1)', x * (4 * x - 1), 5 * (4 * x - 1), '', False, how='移項後提出公因式 $4x-1$：', direct=True),
                       solve_q('3x(2x+3)=2(2x+3)', 3 * x * (2 * x + 3), 2 * (2 * x + 3), '', False, how='移項後提出公因式 $2x+3$：', direct=True)]),
    ('q7', 2, P6, C7, [divide_q('5x(2x-1)=11(2x-1)', 5 * x * (2 * x - 1), 11 * (2 * x - 1), '2x-1', R(11, 5), '小敏'), divide_q('x^2=17x', x**2, 17 * x, 'x', 17),
                       divide_q('4x(x-5)=7(x-5)', 4 * x * (x - 5), 7 * (x - 5), 'x-5', R(7, 4)), divide_q('9x^2=2x', 9 * x**2, 2 * x, 'x', R(2, 9), '小華'),
                       divide_q('x(2x+5)=19(2x+5)', x * (2 * x + 5), 19 * (2 * x + 5), '2x+5', 19, '小美')]),
    ('q8', 0, P6, C7, [meaning_q((2, -1), (1, 6)), meaning_q((1, 7), (3, -2)), meaning_q((4, 1), (1, -9)), meaning_q((1, -2), (5, 4)), meaning_q((3, 7), (2, -3))]),
    ('q9', 1, P6, C7, [solve_q('(x-3)(4x-5)=-2(4x-5)', (x - 3) * (4 * x - 5), -2 * (4 * x - 5), '', False, how='移項後提出公因式 $4x-5$：', direct=True),
                       solve_q('(x+3)(2x-1)=-4(2x-1)', (x + 3) * (2 * x - 1), -4 * (2 * x - 1), '', False, how='移項後提出公因式 $2x-1$：', direct=True), solve_q('(x-2)(3x+4)=-5(3x+4)', (x - 2) * (3 * x + 4), -5 * (3 * x + 4), '', False, how='移項後提出公因式 $3x+4$：', direct=True),
                       solve_q('(x+1)(4x-3)=-2(4x-3)', (x + 1) * (4 * x - 3), -2 * (4 * x - 3), '', False, how='移項後提出公因式 $4x-3$：', direct=True), solve_q('(x-6)(x+5)=-3(x+5)', (x - 6) * (x + 5), -3 * (x + 5), '', False, how='移項後提出公因式 $x+5$：', direct=True)]),
    ('q10', 1, P6, C7, [solve_q('x(x+12)=4x', x * (x + 12), 4 * x, '', False), solve_q('x(2x-1)=12x', x * (2 * x - 1), 12 * x, '', False), solve_q('x(x-4)=-9x', x * (x - 4), -9 * x, '', False),
                        solve_q('2x(x+3)=3x', 2 * x * (x + 3), 3 * x, '', False), solve_q('x(3x+2)=5x', x * (3 * x + 2), 5 * x, '', False)]),
]

C_SLOTS = [
    ('q1', 0, P6, C57, [solve_q('(x+8)^2-3^2=0', (x + 8)**2 - 9, 0, '', how='平方差公式 $[(x+8)+3][(x+8)-3]=0$：', direct=True), solve_q('(x-6)^2-9^2=0', (x - 6)**2 - 81, 0, '', how='平方差公式 $[(x-6)+9][(x-6)-9]=0$：', direct=True),
                        solve_q('(x+5)^2=36', (x + 5)**2, 36, '', how='移項 $(x+5)^2-6^2=0$，平方差公式：', direct=True), solve_q('(x+4)^2-9=0', (x + 4)**2 - 9, how='平方差公式 $[(x+4)+3][(x+4)-3]=0$：', direct=True), solve_q('(x-5)^2=16', (x - 5)**2, 16, how='移項 $(x-5)^2-4^2=0$，平方差公式：', direct=True)]),
    ('q2', 0, P6, C57, [solve_q('49x^2-4=0', 49 * x**2 - 4), solve_q('25x^2-16=0', 25 * x**2 - 16), V(r'解一元二次方程式 $\dfrac{9}{4}x^2-1=0$。', r'$x=-\dfrac{2}{3}$ 或 $x=\dfrac{2}{3}$',
                          r'平方差公式：$\left(\dfrac{3}{2}x\right)^2-1^2=\left(\dfrac{3}{2}x+1\right)\left(\dfrac{3}{2}x-1\right)=0$；$x=-\dfrac{2}{3}$ 或 $x=\dfrac{2}{3}$。（備課用書 p.235 會考觀測站）', 2) if roots(R(9, 4) * x**2 - 1) == [-R(2, 3), R(2, 3)] else None,
                        solve_q('x^2-49=0', x**2 - 49), solve_q('16x^2=1', 16 * x**2, 1)]),
    ('q3', 0, P6, C57, [solve_q('x^2-18x+81=0', 1 * x**2 - 18 * x + 81, 0, ''), solve_q('16x^2-40x+25=0', 16 * x**2 - 40 * x + 25, 0, ''),
                        solve_q('x^2+28x+196=0', 1 * x**2 + 28 * x + 196, 0, ''), solve_q('9x^2+12x+4=0', 9 * x**2 + 12 * x + 4), solve_q('x^2+14x+49=0', x**2 + 14 * x + 49)]),
    ('q4', 0, P6, C57, [double_q(x**2 - 10 * x + 25), double_q(9 * x**2 + 42 * x + 49), double_q(x**2 - 15 * x + 56), double_q(25 * x**2 - 10 * x + 1), double_q(x**2 + 6 * x - 7)]),
    ('q5', 1, P6, C57, [solve_q('x^2+x-6=0', x**2 + x - 6), solve_q('x^2-9x+18=0', x**2 - 9 * x + 18), solve_q('x^2+4x-21=0', x**2 + 4 * x - 21), solve_q('x^2-x-30=0', x**2 - x - 30),
                        solve_q('x^2+11x+24=0', x**2 + 11 * x + 24)]),
    ('q6', 1, P6, C57, [solve_q(r'2x^2+11x+12=0', 2 * x**2 + 11 * x + 12, 0, ''), solve_q('7x^2+4x=11', 7 * x**2 + 4 * x, 11, ''),
                        solve_q('5x^2+9x-2=0', 5 * x**2 + 9 * x - 2), solve_q('3x^2-7x+2=0', 3 * x**2 - 7 * x + 2), solve_q('4x^2+4x-15=0', 4 * x**2 + 4 * x - 15)]),
    ('q7', 2, P6, C7, [tidy2_q('(x+3)(x-5)=6', (x + 3) * (x - 5), 6), tidy2_q('(x-4)(x+1)=14', (x - 4) * (x + 1), 14), tidy2_q('(2x-1)(x+2)=3', (2 * x - 1) * (x + 2), 3),
                       tidy2_q('(x+6)(x-2)=-7', (x + 6) * (x - 2), -7), tidy2_q('(2x+1)(x-3)=4', (2 * x + 1) * (x - 3), 4)]),
    ('q8', 2, P6, C7, [solve_q('(x+1)(x-7)=20', (x + 1) * (x - 7), 20, ''), solve_q('(x+1)(x-6)=120', (x + 1) * (x - 6), 120, ''),
                       solve_q('(x+1)(x-4)=150', (x + 1) * (x - 4), 150, ''), solve_q('(x-3)(x+6)=-14', (x - 3) * (x + 6), -14), solve_q('(x+4)(x-2)=55', (x + 4) * (x - 2), 55)]),
    ('q9', 1, P6, C7, [build_q(11, -12), build_q(11, -10), build_q(-12, R(7, 3)), build_q(-10, R(8, 3)), build_q(-13, R(10, 3))]),
    ('q10', 2, P6, C7, [wrong_k_q(-2, 1, 54), wrong_k_q(2, -6, 33), wrong_k_q(3, -5, 33, '小強'), wrong_k_q(4, -3, 44, '小華'), wrong_k_q(-5, 2, 60, '小美')]),
]

D_SLOTS = [
    ('q1', 0, P6, C7, [solve_q(r'x^2+\dfrac{5}{4}x-\dfrac{3}{2}=0', 1 * x**2 + R(5, 4) * x + R(-3, 2), 0, ''),
                       solve_q(r'x^2+\dfrac{10}{3}x-\dfrac{8}{3}=0', 1 * x**2 + R(10, 3) * x + R(-8, 3), 0, ''),
                       solve_q(r'x^2-\dfrac{1}{10}x-\dfrac{1}{5}=0', 1 * x**2 + R(-1, 10) * x + R(-1, 5), 0, ''),
                       solve_q(r'\dfrac{1}{2}x^2-5x-28=0', R(1, 2) * x**2 - 5 * x - 28), solve_q(r'\dfrac{1}{3}x^2+\dfrac{2}{3}x-16=0', R(1, 3) * x**2 + R(2, 3) * x - 16)]),
    ('q2', 0, P6, C7, [solve_q('5x^2-60x+100=0', 5 * x**2 - 60 * x + 100, 0, ''), solve_q('7x^2+56x-231=0', 7 * x**2 + 56 * x - 231, 0, ''),
                       solve_q('18x^2+51x-42=0', 18 * x**2 + 51 * x - 42, 0, ''), solve_q('4x^2-100=0', 4 * x**2 - 100, 0, ''),
                       solve_q('3x^2+18x-81=0', 3 * x**2 + 18 * x - 81)]),
    ('q3', 0, P6, C7, [simplify_q(R(5, 4) * x**2 - R(1, 2) * x - R(3, 4)), simplify_q(12 * x**2 - 30 * x + 12), simplify_q(-R(1, 2) * x**2 + R(7, 6) * x - R(1, 6)),
                       simplify_q(R(2, 3) * x**2 - 2 * x - 4), simplify_q(15 * x**2 + 20 * x - 5)]),
    ('q4', 1, P6, C7, [other_q(x**2 + 5 * x - m, 'x^2+5x-m', 9), other_q(2 * x**2 + (2 * m - 1) * x - m, '2x^2+(2m-1)x-m', -2),
                       other_q(m * x**2 + 3 * x - (m + 3), 'mx^2+3x-(m+3)', -2, src(160, ' 自我評量第 3 題')), other_q(x**2 + m * x - 88, 'x^2+mx-88', 8),
                       other_q(x**2 - 3 * x + m, 'x^2-3x+m', -6)]),
    ('q5', 1, P6, C7, [find_m_q(x**2 + (m + 1) * x - 2 * m, 'x^2+(m+1)x-2m', 3), find_m_q(2 * x**2 + (m - 1) * x - m, '2x^2+(m-1)x-m', 2), find_m_q(m * x**2 - 5 * x + (m - 1), 'mx^2-5x+(m-1)', 1),
                       find_m_q(x**2 + (m - 3) * x - 3 * m, 'x^2+(m-3)x-3m', 7), find_m_q(x**2 + (m + 2) * x - 3 * m, 'x^2+(m+2)x-3m', 4)]),
    ('q6', 1, P6, C7, [from_roots_q(12, -10, 1), from_roots_q(13, -10, 1), from_roots_q(R(9, 2), -10, 2), from_roots_q(-13, 11, 1), from_roots_q(11, -R(10, 3), 3)]),
    ('q7', 2, P6, C7, [solve_q('12x^2+16x-35=0', 12 * x**2 + 16 * x - 35, 0, ''), solve_q('4x^2-16x+15=0', 4 * x**2 - 16 * x + 15, 0, '（備課用書 p.241 會考觀測站）'),
                       solve_q('6x^2-41x-75=0', 6 * x**2 - 41 * x - 75, 0, '（備課用書 p.241 會考觀測站）'), solve_q('10x^2+x-21=0', 10 * x**2 + x - 21), solve_q('8x^2+10x-3=0', 8 * x**2 + 10 * x - 3)]),
    ('q8', 2, P6, C7, [root_value_q(x**2 - 3 * x - 1, x**2 - 3 * x + 5, 'a^2-3a+5', ['a^2-3a-1=0', 'a^2-3a=1']),
                       root_value_q(2 * x**2 + x - 4, 2 * x**2 + x + 1, '2a^2+a+1', ['2a^2+a-4=0', '2a^2+a=4']),
                       root_value_q(x**2 - 5 * x + 2, x**2 - 5 * x, 'a^2-5a', ['a^2-5a+2=0', 'a^2-5a=-2']),
                       root_value_q(x**2 + 2 * x - 7, 3 * x**2 + 6 * x, '3a^2+6a', ['a^2+2a-7=0', 'a^2+2a=7', r'3a^2+6a=3\times7']),
                       root_value_q(x**2 - x - 3, 10 - x**2 + x, '10-a^2+a', ['a^2-a-3=0', 'a^2-a=3', '10-(a^2-a)=10-3'])]),
    ('q9', 0, P6, C57, [solve_q('(2x-1)^2-9=0', (2 * x - 1)**2 - 9, how='平方差公式 $[(2x-1)+3][(2x-1)-3]=0$，整理：', direct=True), solve_q('(3x+1)^2-49=0', (3 * x + 1)**2 - 49, how='平方差公式 $[(3x+1)+7][(3x+1)-7]=0$，整理：', direct=True), solve_q('(2x+7)^2=25', (2 * x + 7)**2, 25, how='移項 $(2x+7)^2-5^2=0$，平方差公式 $[(2x+7)+5][(2x+7)-5]=0$，整理：', direct=True),
                        solve_q('(4x-3)^2-1=0', (4 * x - 3)**2 - 1, how='平方差公式 $[(4x-3)+1][(4x-3)-1]=0$，整理：', direct=True), solve_q('(3x-2)^2=4', (3 * x - 2)**2, 4, how='移項 $(3x-2)^2-2^2=0$，平方差公式 $[(3x-2)+2][(3x-2)-2]=0$，整理：', direct=True)]),
    ('q10', 2, P6, C7, [combo_q(a_ * x**2 + b_ * x - 3, 'ax^2+bx-3', 1, a_ + b_, 'a+b'), combo_q(a_ * x**2 + b_ * x + 5, 'ax^2+bx+5', -1, a_ - b_, 'a-b'),
                        combo_q(x**2 + a_ * x + b_, 'x^2+ax+b', 2, 2 * a_ + b_, '2a+b'), combo_q(x**2 + a_ * x + b_, 'x^2+ax+b', -3, 3 * a_ - b_, '3a-b'),
                        combo_q(a_ * x**2 - b_ * x + 4, 'ax^2-bx+4', 2, 2 * a_ - b_, '2a-b')]),
]

# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-4-1a': {'a-recall': [[], ['q4'], []], 'a-define': [['q2'], ['q1']], 'a-model': [['q3'], ['q3']], 'a-sol-practice': [['q5'], ['q5']], 'a-ex1-practice': [['q8'], ['q8']]},
    'g8-4-1b': {'b-recall': [[], [], []], 'b-zp-practice': [['q1'], ['q2']], 'b-ex2': [['q3'], ['q4']], 'b-ex2-practice': [['q3'], ['q4']], 'b-ex3': [['q6'], ['q6']],
                'b-ex3-practice': [['q9'], ['q9'], ['q6']]},
    'g8-4-1c': {'c-recall': [['q3'], ['q2'], ['q5']], 'c-ex4': [['q1'], ['q3']], 'c-ex4-practice': [['q1'], ['q3']], 'c-ex5-practice': [['q6'], ['q8']], 'c-mix': [['q1'], ['q3'], ['q8']]},
    'g8-4-1d': {'d-recall': [[], [], ['q3']], 'd-ex6': [['q1'], ['q2']], 'd-ex6-practice': [['q1'], ['q2']], 'd-ex7': [['q4'], ['q4']], 'd-ex7-practice': [['q5'], ['q4'], ['q4']],
                'd-mix': [['q7'], ['q1'], ['q2']]},
}
LESSONS = [
    ('g8-4-1a', '4-1(1) 一元二次方程式的意義與解',
     f'八上課本 4-1 p.148–149（定義、隨堂、代入檢驗、例 1 與隨堂）、p.158 重點回顧、p.159 自我評量第 1 題；{GUIDE}；{GUIDE_P} 第 11–12 頁（課本 p.148「對應學習內容 A-8-6」）',
     A_SLOTS,
     {'a-recall': ['q4'], 'a-predict': ['q3'], 'a-rect': ['q3'], 'a-define': ['q2', 'q1'], 'a-classify': ['q1'], 'a-model': ['q3'], 'a-table': ['q5'], 'a-sol-practice': ['q5'],
      'a-ex1': ['q7'], 'a-ex1-faded': ['q7'], 'a-ex1-practice': ['q8'], 'a-error': ['q9'], 'a-exit': ['q5', 'q7']}),
    ('g8-4-1b', '4-1(2) A×B＝0 與提公因式',
     f'八上課本 4-1 p.150–152（A×B＝0、例 2、例 3、Thinking 與隨堂）、p.159 自我評量第 2 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 13–15 頁（課本 p.151「對應學習內容 A-8-7」）',
     B_SLOTS,
     {'b-predict': ['q8'], 'b-machine': ['q1'], 'b-zero': ['q1'], 'b-zp-practice': ['q1', 'q2'], 'b-ex2': ['q3', 'q4'], 'b-ex2-faded': ['q3'], 'b-ex2-practice': ['q3', 'q4'],
      'b-ex3': ['q6'], 'b-think': ['q7'], 'b-ex3-practice': ['q9', 'q6'], 'b-error': ['q3'], 'b-exit': ['q7']}),
    ('g8-4-1c', '4-1(3) 乘法公式與十字交乘法',
     f'八上課本 4-1 p.153–154（例 4、例 5、重根與隨堂）、p.159–160 自我評量第 2 題 (3)～(6)；{GUIDE}；{GUIDE_P} 第 16–17 頁',
     C_SLOTS,
     {'c-recall': ['q3', 'q2', 'q5'], 'c-predict': ['q4'], 'c-ex4': ['q1', 'q3'], 'c-double': ['q3'], 'c-ex4-practice': ['q1', 'q3'], 'c-ex5': ['q6'], 'c-ex5b': ['q8'], 'c-faded': ['q8'],
      'c-ex5-practice': ['q6', 'q8'], 'c-mix': ['q1', 'q3', 'q8'], 'c-error': ['q10'], 'c-exit': ['q7', 'q4']}),
    ('g8-4-1d', '4-1(4) 係數化簡與求另一解',
     f'八上課本 4-1 p.155–156（例 6、例 7 與隨堂）、p.160 自我評量第 2 題 (7)(8)、第 3 題；{GUIDE_P} 會考觀測站 p.235–242；{GUIDE}；{GUIDE_P} 第 18–23 頁',
     D_SLOTS,
     {'d-recall': ['q3'], 'd-predict': ['q3'], 'd-scale': ['q3'], 'd-ex7-faded': ['q4'], 'd-ex6': ['q1', 'q2'], 'd-ex6-practice': ['q1', 'q2'], 'd-ex7': ['q4'], 'd-ex7-practice': ['q5', 'q4'], 'd-mix': ['q7', 'q1', 'q2'],
      'd-error': ['q4'], 'd-exit': ['q4']}),
]


def build():
    total = 0
    for lid, title, source, slots, acts in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        used_p = sorted({c for s in slots for c in s[2]}, key=list(CODES).index)
        used_c = sorted({c for s in slots for c in s[3]}, key=list(CODES).index)
        out_slots = []
        for sid, obj, perf, cont, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=perf, content=cont, variants=variants))
        out = dict(lessonId=lid, section='8-4-1', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p],
                                   content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=acts, items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[4]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
