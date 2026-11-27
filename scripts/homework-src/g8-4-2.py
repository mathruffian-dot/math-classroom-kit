r"""八上 4-2 配方法與公式解：回家作業手寫題庫（g8-4-2a～f），每個題位 5 題。

用法：python -X utf8 scripts/homework-src/g8-4-2.py
輸出：content/homework/g8-4-2a.json … g8-4-2f.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-4-2a..f.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「解…」「求…」「判斷…並說明」），再補新題；
課本例題、隨堂、自我評量 p.178–179 與備課用書會考觀測站的題目放進對應的題位（solution 註明出處）。範圍累積：4-2(1) 只用先備與這一堂，依此類推。
拼正方形的題目附 SVG 圖（用題目自己的條數）。

核算（每一題都做）：答案由 SymPy 算出（解、配方後的 (x＋h)²＝k、判別式、反推的係數），詳解用同一組數字產生；
同一題位 5 題的方程式互不相同，同一課不同題位也不共用方程式（g8-4-2-dupcheck.py 另外檢查作業同卷互給答案）。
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


def _load(name):
    s = importlib.util.spec_from_file_location(name.replace('-', '_'), QS / f'{name}.py')
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


L = _load('g8-4-2lib')
from sympy import Rational, Symbol, expand, gcd, ilcm, nsimplify, solve, sqrt  # noqa: E402

x = L.x
P_ = Symbol('p')
R = Rational
rt, pt, eq_tex, roots, pm_tex, xh = L.rt, L.pt, L.eq_tex, L.roots, L.pm_tex, L.xh
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.34–35（教學活動連結分析表 4-2：學習表現 a-IV-6、n-IV-9，學習內容 A-8-7）'
GUIDE_P = '備課用書 05-115國中數學2上-備課-L04(115f231513).pdf'
CODES = {
    'a-IV-6': ('performance', '理解一元二次方程式及其解的意義，能以因式分解和配方法求解和驗算，並能運用到日常生活的情境解決問題。'),
    'A-8-7': ('content', '一元二次方程式的解法與應用：利用因式分解、配方法、公式解一元二次方程式；應用問題；使用計算機計算一元二次方程式根的近似值。'),
}
P6, C7 = ['a-IV-6'], ['A-8-7']


def V(stem, answer, solution, space=2, figure=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


def src(p, what):
    return f'（課本 4-2 p.{p} {what}）'


def ans(e):
    rs = roots(e)
    return pm_tex(rs) if rs else '無解'


# ───────── 通用：解方程式 ─────────
def solve_hw(e, method, show=None, note='', show_sq=None):
    how = {'sqrt': '', 'cs': '利用配方法，', 'formula': '利用公式解，'}[method]
    tex = show or eq_tex(e)
    return V(rf'{how}解一元二次方程式 ${tex}$。', ans(e), L.explain(e, method, show_sq) + '。' + note, 2)


def sq_hw(A_, B_, C_, note=''):
    e = expand((A_ * x + B_)**2 - C_)
    tex = f'{A_ * A_ if A_ != 1 else ""}x^2={C_}' if B_ == 0 else f'({L.lin(A_, B_)})^2={C_}'
    return solve_hw(e, 'sqrt', tex, note, (A_, B_, C_))


def sum_hw(A_, B_, C_):
    e = expand((A_ * x + B_)**2 - C_)
    s = sum(roots(e))
    return V(rf'解方程式 $({L.lin(A_, B_)})^2={C_}$，並求兩個解的和。', f'{ans(e)}，和是 ${rt(s)}$',
             L.explain(e, 'sqrt', (A_, B_, C_)) + rf'；兩個解相加，$\pm$ 的部分抵消，和是 ${rt(s)}$。', 2)


def two_pos_hw(r1, k1, c2, note=''):
    a = sqrt(r1) + k1
    b = c2 + sqrt(r1)
    assert float(sqrt(r1) - k1) < 0 and float(c2 - sqrt(r1)) < 0
    return V(rf'若 $a$ 為方程式 $(x-\sqrt{{{r1}}})^2={k1 * k1}$ 的一根，$b$ 為方程式 $(y-{c2})^2={r1}$ 的一根，且 $a$、$b$ 都是正數，求 $a-b$ 的值。',
             f'${rt(a - b)}$', rf'$x=\sqrt{{{r1}}}\pm{k1}$，正的是 $a=\sqrt{{{r1}}}+{k1}$；$y={c2}\pm\sqrt{{{r1}}}$，正的是 $b={c2}+\sqrt{{{r1}}}$；$a-b={rt(a - b)}$。' + note, 2)


def side_hw(k_add, area):
    e = expand((x + k_add)**2 - area)
    rs = roots(e)
    assert rs[-1] > 0 and rs[0] < 0
    return V(rf'一個正方形的邊長是 $x$ 公分，每一邊增加 ${k_add}$ 公分後，面積變成 ${area}$ 平方公分。列出方程式並求 $x$。', f'$x={rt(rs[-1])}$',
             rf'$(x+{k_add})^2={area}$，$x+{k_add}=\pm{L.sqrt_tex(area)}$，$x=-{k_add}\pm{L.sqrt_tex(area)}$；邊長是正數，$x={rt(rs[-1])}$（另一個是負數，不合）。', 2)


# ───────── 配方 ─────────
def box_hw(m_, note=''):
    m_ = nsimplify(m_)
    h = m_ / 2
    return V(rf'在 □ 中填入適當的數，使 ${pt(x**2 + m_ * x)}+\square$ 成為完全平方式，並寫成完全平方的形式。', rf'□＝${rt(h * h)}$，$({xh(h)})^2$',
             rf'${pt(x**2 + m_ * x)}+\square=x^2{"+" if m_ > 0 else "-"}2\cdot x\cdot{rt(abs(h))}+\square$，□＝$\left({rt(abs(h))}\right)^2={rt(h * h)}$，配成 $({xh(h)})^2$。' + note, 1)


def tri_hw(m_, note=''):
    m_ = nsimplify(m_)
    h = abs(m_) / 2
    sg = '+' if m_ > 0 else '-'
    return V(rf'在空格中填入適當的數：${pt(x**2 + m_ * x)}+\underline{{\quad}}=(x{sg}\underline{{\quad}})^2$。', rf'${rt(h * h)}$、${rt(h)}$',
             rf'一次項係數 ${rt(m_)}$ 的一半是 ${rt(m_ / 2)}$，所以括號寫成 $x{sg}{rt(h)}$，第二格填 ${rt(h)}$；第一格是 $\left({rt(h)}\right)^2={rt(h * h)}$：${pt(x**2 + m_ * x)}+{rt(h * h)}=(x{sg}{rt(h)})^2$。' + note, 1)


def find_m_hw(c_, note=''):
    s = nsimplify(c_)**R(1, 2)
    return V(rf'若 $x^2+mx+{rt(c_)}$ 是一個完全平方式，求 $m$ 的值。', rf'$m=\pm{rt(2 * s)}$',
             rf'${rt(c_)}=\left({rt(s)}\right)^2$，$(x\pm{rt(s)})^2=x^2\pm{rt(2 * s)}x+{rt(c_)}$，$m=\pm{rt(2 * s)}$。' + note, 1)


def lead_sq_hw(a, b_, note=''):
    s = nsimplify(a)**R(1, 2)
    w = (nsimplify(b_) / (2 * s))**2
    return V(rf'若 ${pt(a * x**2 + b_ * x)}+m$ 是一個完全平方式，求 $m$ 的值，並寫成完全平方的形式。', rf'$m={rt(w)}$，$({rt(s)}x{"+" if b_ > 0 else "-"}{rt(abs(b_) / (2 * s))})^2$',
             rf'${pt(a * x**2)}=({rt(s)}x)^2$，${pt(b_ * x)}={"-" if b_ < 0 else ""}2\cdot{rt(s)}x\cdot{rt(abs(b_) / (2 * s))}$，$m=\left({rt(abs(b_) / (2 * s))}\right)^2={rt(w)}$。' + note, 1)


def tiles_hw(k_, note=''):
    w = R(k_, 2)**2
    return V(rf'有 $1$ 個邊長為 $x$ 的正方形與 ${k_}$ 個長為 $x$、寬為 $1$ 的長方形。把長方形平分成兩組，分別排在正方形相鄰的兩邊（如課本 p.163 的拼法），還需要幾個邊長為 $1$ 的小正方形，才能把角落補成一個大的正方形？說明理由。', f'${w}$ 個',
             rf'長方形平分成兩組，每組 ${k_ // 2}$ 個放在正方形兩側，角落缺 ${k_ // 2}\times{k_ // 2}={w}$ 個：$x^2+{k_}x+{w}=(x+{k_ // 2})^2$。' + note, 1, L.svg_tiles(k_))


def add_k_hw(b_, c_, note=''):
    w = R(b_, 2)**2 - c_
    return V(rf'若 ${pt(x**2 + b_ * x + c_)}$ 再加上常數 $k$ 後可以配成完全平方式，求 $k$ 的值。', f'$k={rt(w)}$',
             rf'${pt(x**2 + b_ * x)}+{rt(R(b_, 2)**2)}=({xh(R(b_, 2))})^2$，${c_}+k={rt(R(b_, 2)**2)}$，$k={rt(w)}$。' + note, 1)


def is_square_hw(e):
    ok = L.disc(e) == 0
    h = L.completed(e)[0]
    return V(rf'判斷 ${pt(e)}$ 是不是完全平方式；若是，寫成完全平方的形式；若不是，說明理由。', f'是，$({xh(h)})^2$' if ok else '不是',
             (rf'一次項係數一半的平方是 ${rt(h * h)}$，等於常數項：${pt(e)}=({xh(h)})^2$。' if ok else
              rf'一次項係數一半的平方是 ${rt(h * h)}$，不等於常數項 ${rt(e.coeff(x, 0))}$，所以不是完全平方式。'), 1)


def pm_hw(c_, note=''):
    return find_m_hw(c_, note)


# ───────── 配方法 ─────────
def k_hw(e, note=''):
    h, kk = L.completed(e)
    return V(rf'利用配方法，把 ${eq_tex(e)}$ 化成 $(x+h)^2=k$ 的形式，寫出過程。', f'${L.sq_tex(h, kk)}$', L.explain(e, 'cs').split('，')[0] + '。' + note, 2)


def find_p_hw(b_, h, kk, note=''):
    w = h * h - kk
    return V(rf'若方程式 $x^2{"+" if b_ > 0 else "-"}{abs(b_)}x+p=0$ 可配方化成 $({xh(h)})^2={kk}$ 的形式，求 $p$ 的值。', f'$p={rt(w)}$',
             rf'展開 $({xh(h)})^2={kk}$：${eq_tex(expand((x + h)**2 - kk))}$，對照得 $p={rt(w)}$（也可以把原方程式配方：$({xh(h)})^2={rt(h * h)}-p$）。' + note, 1)


def pk_hw(e, note=''):
    h, kk = L.completed(e)
    return V(rf'若方程式 ${eq_tex(e)}$ 可配方化成 $(x-p)^2=k$ 的形式，求 $p$ 與 $k$ 的值。', f'$p={rt(-h)}$，$k={rt(kk)}$',
             L.explain(e, 'cs').split('，')[0] + rf'，所以 $p={rt(-h)}$、$k={rt(kk)}$。' + note, 1)


def from_sol_hw(h, kk, note=''):
    e = expand((x + h)**2 - kk)
    return V(rf'若方程式 $x^2+px+q=0$ 可用配方法化簡得 ${xh(h)}=\pm{L.sqrt_tex(kk)}$，求 $p$、$q$ 的值。', f'$p={rt(e.coeff(x, 1))}$，$q={rt(e.coeff(x, 0))}$',
             rf'$({xh(h)})^2={rt(kk)}$，展開：${eq_tex(e)}$。' + note, 1)


def big_hw(b_, c_, note=''):
    e = x**2 + b_ * x + c_
    lo, hi = roots(e)
    return V(rf'已知方程式 ${eq_tex(e)}$ 的兩根為 $a$、$b$，且 $a>b$，求 $2a-b$ 的值。', f'${rt(2 * hi - lo)}$',
             L.explain(e, 'cs') + rf'；$a={rt(hi)}$、$b={rt(lo)}$，$2a-b={rt(2 * hi - lo)}$。' + note, 2)


# ───────── 二次項係數不為 1、重根與無解 ─────────
def has_sol_hw(e, note=''):
    h, kk = L.completed(e)
    word = '有兩個不同的解' if kk > 0 else '有重根' if kk == 0 else '無解'
    return V(rf'利用配方法判斷方程式 ${eq_tex(e)}$ 的解是什麼情形（兩個不同的解、重根或無解），並說明理由。', word,
             L.explain(e, 'cs').split('，')[0] + rf'，右邊{"是正數" if kk > 0 else "是 $0$" if kk == 0 else "是負數"}，所以{word}。' + note, 2)


def find_p2_hw(a, b_, h, kk, sign, note=''):
    sol = solve(expand(a * x**2 + b_ * x + sign * P_ - a * ((x + h)**2 - kk)).coeff(x, 0), P_)
    return V(rf'若方程式 ${pt(a * x**2 + b_ * x)}{"+" if sign > 0 else "-"}p=0$ 可配方化成 $({xh(h)})^2={kk}$ 的形式，求 $p$ 的值。', f'$p={rt(sol[0])}$',
             rf'把 $({xh(h)})^2={kk}$ 展開再乘以 ${a}$：${eq_tex(expand(a * ((x + h)**2 - kk)))}$，對照得 $p={rt(sol[0])}$。' + note, 1)


def abc_hw(a, h, five):
    e = expand(a * (x + h)**2 + five)
    A_ = e.coeff(x, 0)
    return V(rf'利用配方法將 ${pt(a * x**2 + e.coeff(x, 1) * x)}+a$ 化成 $b(x+c)^2+{five}$ 的形式，求 $a$、$b$、$c$ 的值。', f'$a={rt(A_)}$，$b={a}$，$c={rt(h)}$',
             rf'${pt(a * x**2 + e.coeff(x, 1) * x)}+a={a}({xh(h)})^2-{rt(a * h * h)}+a$，所以 $b={a}$、$c={rt(h)}$，$a-{rt(a * h * h)}={five}$，$a={rt(A_)}$。（{GUIDE_P} p.251 會考觀測站的型）', 2)


def find_m2_hw(a, h, kk, c_, note=''):
    e = expand(a * ((x + h)**2 - kk))
    assert e.coeff(x, 0) == c_
    return V(rf'利用配方法解方程式 ${a}x^2+mx{"+" if c_ > 0 else "-"}{abs(c_)}=0$，得 {pm_tex(roots(e))}，求 $m$ 的值。', f'$m={rt(e.coeff(x, 1))}$',
             rf'$({xh(h)})^2={rt(kk)}$，乘以 ${a}$ 展開：${eq_tex(e)}$，$m={rt(e.coeff(x, 1))}$。' + note, 2)


def double_c_hw(b_):
    w = R(b_, 2)**2
    return V(rf'若方程式 ${pt(x**2 + b_ * x)}+c=0$ 有重根，求 $c$ 的值與這個重根。', rf'$c={rt(w)}$，重根 $x={rt(-R(b_, 2))}$',
             rf'配方：$({xh(R(b_, 2))})^2={rt(w)}-c$，有重根時右邊是 $0$：$c={rt(w)}$，$x={rt(-R(b_, 2))}$。', 1)


# ───────── 公式解 ─────────
def c_hw(lhs, rhs, note=''):
    e = expand(lhs - rhs)
    a, b, c = L.abc(e)
    return V(rf'把方程式 ${eq_tex(lhs, rhs)}$ 右邊的各項移到左邊、合併同類項（不再同乘或同除），寫成 $ax^2+bx+c=0$ 的形式，寫出 $a$、$b$、$c$ 的值。', f'$a={a}$，$b={b}$，$c={c}$',
             rf'移項：${eq_tex(e)}$，$a={a}$、$b={b}$、$c={c}$。' + note, 1)


def disc_hw(e, show=None, note=''):
    D = L.disc(e)
    word = '兩個不同的解' if D > 0 else '重根' if D == 0 else '無解'
    return V(rf'求方程式 ${show or eq_tex(e)}$ 的判別式 $b^2-4ac$（{"展開、" if show else ""}右邊各項移到左邊、合併同類項後，不再同乘或同除），並判斷解的情形。', f'$b^2-4ac={D}$，{word}',
             ('展開、移項：' + f'${eq_tex(e)}$，' if show else '') + '，'.join(L.formula_steps(e)[:2]) + f'，所以{word}。' + note, 1)


def simp_hw(P, Q, r, d):
    v = (R(P) + Q * sqrt(r)) / d
    return V(rf'把 $\dfrac{{{P}+{Q}\sqrt{{{r}}}}}{{{d}}}$ 化成最簡。', f'${rt(v)}$', rf'分子、分母同除以 ${gcd(gcd(P, Q), d)}$：${rt(v)}$。分子的每一項都要除。', 1)


COND = {
    '有解': (r'$b^2-4ac\geq0$', '有解包含相異兩根（＞0）與重根（＝0）'),
    '無解': (r'$b^2-4ac<0$', '根號裡是負數，任何數的平方都不是負數'),
    '有重根': (r'$b^2-4ac=0$', r'此時 $x=-\dfrac{b}{2a}$，兩個解相同'),
    '有兩個不同的解': (r'$b^2-4ac>0$', r'開平方得到 $\pm$ 兩個不同的值'),
}


def cond_hw(kind):
    good, why = COND[kind]
    return V(rf'一元二次方程式 $ax^2+bx+c=0$（$a>0$）{kind}時，判別式 $b^2-4ac$ 要滿足什麼條件？說明理由。', good,
             rf'配方後 $\left(x+\dfrac{{b}}{{2a}}\right)^2=\dfrac{{b^2-4ac}}{{4a^2}}$，{why}，所以 {good}。', 1)


def root_inside_hw():
    return V('用配方法推導一元二次方程式 $ax^2+bx+c=0$（$a>0$）的公式解，寫出每一步。', r'$x=\dfrac{-b\pm\sqrt{b^2-4ac}}{2a}$（$b^2-4ac\geq0$）',
             r'同除以 $a$：$x^2+\dfrac{b}{a}x+\dfrac{c}{a}=0$；移項：$x^2+\dfrac{b}{a}x=-\dfrac{c}{a}$；兩邊同加 $\left(\dfrac{b}{2a}\right)^2$：$\left(x+\dfrac{b}{2a}\right)^2=\dfrac{b^2-4ac}{4a^2}$；開平方：$x+\dfrac{b}{2a}=\pm\dfrac{\sqrt{b^2-4ac}}{2a}$；移項得公式解。（課本 4-2 p.172）', 3)


def k_range_hw(b_, kind):
    lim = R(b_ * b_, 4)
    if kind == '兩解':
        w, ask = (lim - 1 if lim.q == 1 else int(lim)), '有兩個不同的解，求 $k$ 最大的整數值'
        why = rf'$b^2-4ac={b_ * b_}-4k>0$，$k<{rt(lim)}$'
    elif kind == '無解':
        w, ask = (lim + 1 if lim.q == 1 else int(lim) + 1), '無解，求 $k$ 最小的整數值'
        why = rf'$b^2-4ac={b_ * b_}-4k<0$，$k>{rt(lim)}$'
    else:
        w, ask = int(lim), '有解，求 $k$ 最大的整數值'
        why = rf'$b^2-4ac={b_ * b_}-4k\geq0$，$k\leq{rt(lim)}$'
    return V(rf'若方程式 ${pt(x**2 + b_ * x)}+k=0$ {ask}。', f'${w}$', why + rf'，所以是 ${w}$。', 1)


def frac_hw(e, note=''):
    a, b, c = L.abc(e)
    k_ = ilcm(ilcm(a.q, b.q), c.q) * (1 if a > 0 else -1)
    e2 = expand(e * k_)
    return V(rf'利用公式解，解一元二次方程式 ${eq_tex(e)}$。', ans(e), rf'等號兩邊同乘以 ${k_}$：${eq_tex(e2)}$，' + '，'.join(L.formula_steps(e2)) + '。' + note, 2)


def moved_hw(lhs, rhs, show=None, note=''):
    e = expand(lhs - rhs)
    if L.abc(e)[0] < 0:
        e = -e
    return V(rf'利用公式解，解一元二次方程式 ${show or eq_tex(lhs, rhs)}$。', ans(e), rf'{"展開、" if show else ""}移項整理：${eq_tex(e)}$，' + '，'.join(L.formula_steps(e)) + '。' + note, 2)


def double_b_hw(a, c_):
    w = nsimplify(4 * a * c_)**R(1, 2)
    return V(rf'若方程式 ${pt(a * x**2)}+bx+{c_}=0$ 有重根，求 $b$ 的值。', rf'$b=\pm{rt(w)}$',
             rf'判別式 $b^2-4\times{a}\times{c_}=b^2-{4 * a * c_}=0$，$b=\pm{rt(w)}$。', 1)


def tf_hw(stmt, ok, fix):
    return V(rf'判斷下列敘述是否正確；若不正確，寫出正確的敘述：{stmt}', '正確' if ok else f'不正確，{fix}', fix + f'（{GUIDE_P} p.259 數問速答的型）', 1)


S, F, Fm = solve_hw, 'formula', 'cs'
A_SLOTS = [
    ('q1', 0, [sq_hw(1, 0, 13), sq_hw(1, 0, 50), sq_hw(1, 0, 45), sq_hw(1, 0, 21, src(161, '隨堂 (1)')), sq_hw(1, 0, 75)]),
    ('q2', 0, [sq_hw(3, 0, 5), sq_hw(2, 0, 27), sq_hw(4, 0, 3), sq_hw(2, 0, 13), sq_hw(4, 0, 7, src(178, '自我評量第 1 題 (1)'))]),
    ('q3', 0, [sq_hw(5, 0, 16), sq_hw(6, 0, 49), sq_hw(2, 0, 81), sq_hw(3, 0, 4, src(161, '隨堂 (2)')), sq_hw(7, 0, 9)]),
    ('q4', 1, [sq_hw(1, -5, 17), sq_hw(1, 4, 11), sq_hw(1, -1, 18), sq_hw(1, 3, 22), sq_hw(1, 2, 3, src(162, '隨堂 (1)'))]),
    ('q5', 1, [sq_hw(1, -3, 16), sq_hw(1, 6, 81), sq_hw(1, 2, 100), sq_hw(1, 3, 64), sq_hw(1, -4, 25)]),
    ('q6', 1, [sq_hw(2, 3, 7), sq_hw(3, -1, 12), sq_hw(2, -1, 12, src(162, '例 2(2)')), sq_hw(3, -2, 8, src(162, '隨堂 (2)')), sq_hw(2, 6, 8, src(178, '自我評量第 1 題 (2)'))]),
    ('q7', 1, [sq_hw(1, -2, 19), sq_hw(1, 5, 13), sq_hw(2, -1, 21), sq_hw(1, -6, 11), sq_hw(3, 1, 6)]),
    ('q8', 1, [sum_hw(1, -5, 3), sum_hw(1, 4, 6), sum_hw(2, -3, 5), sum_hw(1, -7, 2), sum_hw(3, 2, 5)]),
    ('q9', 1, [two_pos_hw(10, 7, 3), two_pos_hw(13, 5, 3), two_pos_hw(20, 6, 4), two_pos_hw(17, 10, 4, f'（{GUIDE_P} p.244 99 基測第 26 題）'), two_pos_hw(6, 4, 2)]),
    ('q10', 1, [side_hw(3, 50), side_hw(2, 20), side_hw(1, 12), side_hw(4, 32), side_hw(5, 45)]),
]
B_SLOTS = [
    ('q1', 0, [box_hw(92), box_hw(-146), box_hw(32), box_hw(42), box_hw(-12, src(165, '隨堂 (1)'))]),
    ('q2', 0, [box_hw(13), box_hw(-15), box_hw(17), box_hw(5, src(164, '例 3(2)')), box_hw(9, src(165, '隨堂 (2)'))]),
    ('q3', 0, [box_hw(R(2, 7)), box_hw(-R(1, 2)), box_hw(R(6, 5)), box_hw(-R(4, 3), src(164, '例 3(3)')), box_hw(R(1, 4), src(165, '隨堂 (3)'))]),
    ('q4', 1, [tri_hw(40), tri_hw(-R(4, 5)), tri_hw(-R(8, 3)), tri_hw(-16, src(165, '第 2 個隨堂 (1)')), tri_hw(7, src(165, '第 2 個隨堂 (2)'))]),
    ('q5', 1, [find_m_hw(196), find_m_hw(324), find_m_hw(R(25, 16)), find_m_hw(169, f'（{GUIDE_P} p.247 會考觀測站）'), find_m_hw(784)]),
    ('q6', 1, [lead_sq_hw(4, 212), lead_sq_hw(25, -480), lead_sq_hw(16, 392), lead_sq_hw(9, -402), lead_sq_hw(36, 612)]),
    ('q7', 0, [tiles_hw(78), tiles_hw(116), tiles_hw(20), tiles_hw(8, src(178, '自我評量第 2 題')), tiles_hw(124)]),
    ('q8', 1, [add_k_hw(-94, 2000), add_k_hw(-50, 600), add_k_hw(158, 6250), add_k_hw(126, 3972), add_k_hw(66, 1000)]),
    ('q9', 2, [is_square_hw(x**2 - 44 * x + 484), is_square_hw(x**2 + 148 * x + 5476), is_square_hw(x**2 - 152 * x + 5776), is_square_hw(x**2 + 58 * x + 800), is_square_hw(x**2 - 62 * x + 900)]),
    ('q10', 1, [pm_hw(3136), pm_hw(1024), pm_hw(R(361, 4)), pm_hw(289), pm_hw(361)]),
]
C_SLOTS = [
    ('q1', 1, [k_hw(x**2 + 6 * x - 19), k_hw(x**2 - 4 * x - 17), k_hw(x**2 + 12 * x + 30), k_hw(x**2 - 8 * x + 13, src(167, '例 4')), k_hw(x**2 - 10 * x + 15, src(167, '隨堂 (1)'))]),
    ('q2', 0, [S(x**2 + 8 * x + 3, Fm), S(x**2 - 2 * x - 11, Fm), S(x**2 - 12 * x + 26, Fm), S(x**2 - 6 * x - 4, Fm), S(x**2 + 4 * x - 3, Fm, note=src(178, '自我評量第 1 題 (3)'))]),
    ('q3', 0, [S(x**2 + 2 * x - 7, Fm), S(x**2 - 4 * x - 2, Fm), S(x**2 + 10 * x + 13, Fm), S(x**2 + 6 * x + 3, Fm), S(x**2 - 2 * x - 5, Fm, note=f'（{GUIDE_P} p.249 會考觀測站）')]),
    ('q4', 0, [S(x**2 - 7 * x + 11, Fm, note=f'（{GUIDE_P} p.249 會考觀測站）'), S(x**2 + 3 * x - 3, Fm), S(x**2 - 5 * x + 5, Fm), S(x**2 + x - 1, Fm), S(x**2 - 3 * x - 5, Fm)]),
    ('q5', 0, [S(x**2 - 2 * x - 1599, Fm), S(x**2 + 6 * x - 391, Fm), S(x**2 - 4 * x - 621, Fm), S(x**2 - 2 * x - 899, Fm, note=src(168, '例 5')),
               S(x**2 - 8 * x - 384, Fm, show='x^2-8x=384', note=src(178, '自我評量第 1 題 (4)'))]),
    ('q6', 2, [find_p_hw(-10, -5, 6), find_p_hw(8, 4, 10), find_p_hw(-6, -3, 17), find_p_hw(-12, -6, 4, src(169, '例 6')), find_p_hw(4, 2, 15)]),
    ('q7', 2, [pk_hw(x**2 - 6 * x + 5), pk_hw(x**2 - 10 * x + 16), pk_hw(x**2 - 4 * x - 45), pk_hw(x**2 - 8 * x + 7), pk_hw(x**2 - 2 * x - 48)]),
    ('q8', 2, [from_sol_hw(-R(1, 2), 2, f'（{GUIDE_P} p.245 會考觀測站）'), from_sol_hw(2, 6), from_sol_hw(-1, 7), from_sol_hw(3, 8), from_sol_hw(-4, 2)]),
    ('q9', 0, [S(x**2 + 6 * x - 5, Fm), S(x**2 - 8 * x - 3, Fm), S(x**2 + 2 * x - 10, Fm), S(x**2 + 10 * x - 7, Fm), S(x**2 - 4 * x - 13, Fm)]),
    ('q10', 2, [big_hw(-2, -3599, f'（{GUIDE_P} p.250 101 基測第 31 題）'), big_hw(4, -1365), big_hw(-6, -1591), big_hw(-8, -1584), big_hw(2, -1224)]),
]
D_SLOTS = [
    ('q1', 0, [k_hw(2 * x**2 - 6 * x - 7), k_hw(3 * x**2 + 12 * x + 5), k_hw(4 * x**2 + 4 * x - 13), k_hw(2 * x**2 + 5 * x + 1, src(170, '例 7')), k_hw(3 * x**2 - 6 * x + 2, src(170, '隨堂 (1)'))]),
    ('q2', 0, [S(2 * x**2 + 6 * x - 5, Fm), S(3 * x**2 - 6 * x - 2, Fm), S(2 * x**2 - 2 * x - 1, Fm), S(2 * x**2 - 8 * x - 3, Fm, show='2x^2-8x=3'),
               S(3 * x**2 + 5 * x - 7, Fm)]),
    ('q3', 0, [S(2 * x**2 + 7 * x + 3, Fm), S(3 * x**2 - x - 2, Fm), S(4 * x**2 + 4 * x - 3, Fm), S(2 * x**2 + 3 * x + 1, Fm, show='2x^2+3x=-1', note=src(170, '隨堂 (2)')), S(5 * x**2 - 3 * x - 2, Fm)]),
    ('q4', 1, [S(x**2 + 100 * x + 2500, Fm), S(16 * x**2 - 72 * x + 81, Fm), S(2 * x**2 + 176 * x + 3872, Fm), S(x**2 - 10 * x + 25, Fm, note=src(171, '例 8(1)')), S(3 * x**2 + 6 * x + 3, Fm, note=src(171, '隨堂 (1)'))]),
    ('q5', 1, [has_sol_hw(x**2 + 6 * x + 11), has_sol_hw(x**2 - 2 * x + 6), has_sol_hw(2 * x**2 + 4 * x + 5), has_sol_hw(2 * x**2 + 6 * x + 11, src(171, '例 8(2)')), has_sol_hw(x**2 - 4 * x + 13, src(171, '隨堂 (2)'))]),
    ('q6', 1, [has_sol_hw(x**2 - 6 * x + 10), has_sol_hw(x**2 + 2 * x - 14), has_sol_hw(x**2 - 14 * x + 49), has_sol_hw(x**2 + 10 * x + 26), has_sol_hw(4 * x**2 - 36 * x + 83, f'（{GUIDE_P} p.253 會考觀測站）')]),
    ('q7', 0, [find_p2_hw(2, 12, 3, 19, -1), find_p2_hw(3, -6, -1, 13, -1), find_p2_hw(2, -4, -1, 14, 1), find_p2_hw(2, -8, -2, 9, -1, src(179, '自我評量第 3 題')), find_p2_hw(3, 12, 2, 10, 1)]),
    ('q8', 0, [abc_hw(2, 1, 5), abc_hw(3, -2, 5), abc_hw(2, -3, 5), abc_hw(4, 1, 5), abc_hw(3, 1, 5)]),
    ('q9', 0, [find_m2_hw(4, -R(1, 2), R(1, 2), -1), find_m2_hw(9, R(1, 3), R(5, 9), -4), find_m2_hw(4, -R(3, 2), R(11, 4), -2),
               find_m2_hw(9, -R(2, 3), R(24, 9), -20, f'（{GUIDE_P} p.252 會考觀測站）'), find_m2_hw(4, R(1, 2), R(7, 4), -6)]),
    ('q10', 1, [double_c_hw(-156), double_c_hw(72), double_c_hw(-76), double_c_hw(80), double_c_hw(-84)]),
]
E_SLOTS = [
    ('q1', 2, [c_hw(2 * x**2 - 5 * x, 3 + 0 * x), c_hw(4 * x**2, 7 * x - 2), c_hw(2 * x**2 + x, 6 + 0 * x), c_hw(3 * x**2 - 2 * x, 7 + 0 * x), c_hw(x**2 + 5, 4 * x)]),
    ('q2', 1, [disc_hw(x**2 - 7 * x + 3), disc_hw(2 * x**2 + 7 * x - 4), disc_hw(3 * x**2 - 4 * x + 2), disc_hw(2 * x**2 + 3 * x + 5), disc_hw(x**2 + x + 5)]),
    ('q3', 2, [S(x**2 + 5 * x + 2, F), S(2 * x**2 - x - 4, F), S(3 * x**2 + 2 * x - 5, F), S(x**2 - 3 * x - 7, F, note=src(175, '隨堂 (1)')), S(2 * x**2 - 5 * x - 1, F)]),
    ('q4', 2, [S(6 * x**2 - x - 2, F), S(2 * x**2 + 5 * x - 12, F), S(5 * x**2 - 13 * x + 6, F), S(x**2 + 3 * x - 28, F, note=src(174, '例 9(1)')), S(4 * x**2 - 11 * x + 6, F, note=src(175, '隨堂 (2)'))]),
    ('q5', 2, [simp_hw(6, 2, 15, 4), simp_hw(-4, 2, 6, 6), simp_hw(10, 4, 3, 6), simp_hw(2, 2, 13, 6), simp_hw(-6, 2, 10, 4)]),
    ('q6', 1, [disc_hw(2 * x**2 - 3 * x + 7), disc_hw(25 * x**2 - 40 * x + 16), disc_hw(3 * x**2 + x - 4), disc_hw(x**2 + 2 * x + 9), disc_hw(81 * x**2 - 18 * x + 1)]),
    ('q7', 2, [S(2 * x**2 - 9 * x - 1, F), S(5 * x**2 + 3 * x - 1, F), S(3 * x**2 + 7 * x + 1, F), S(3 * x**2 - 11 * x - 1, F, note=f'（{GUIDE_P} p.256 112 會考第 10 題）'), S(4 * x**2 - 9 * x + 3, F)]),
    ('q8', 1, [disc_hw(x**2 + 3 * x - 11), disc_hw(2 * x**2 - 4 * x + 7), disc_hw(3 * x**2 + 5 * x - 1), disc_hw(2 * x**2 - 4 * x + 9), disc_hw(9 * x**2 - 48 * x + 64)]),
    ('q9', 0, [cond_hw('有解'), cond_hw('無解'), cond_hw('有重根'), cond_hw('有兩個不同的解'), root_inside_hw()]),
    ('q10', 1, [k_range_hw(8, '兩解'), k_range_hw(-6, '無解'), k_range_hw(2, '有解'), k_range_hw(12, '無解'), k_range_hw(-10, '兩解')]),
]
F_SLOTS = [
    ('q1', 0, [S(9 * x**2 - 30 * x + 25, F), S(81 * x**2 + 36 * x + 4, F), S(144 * x**2 - 24 * x + 1, F), S(169 * x**2 + 26 * x + 1, F), S(121 * x**2 - 44 * x + 4, F)]),
    ('q2', 0, [disc_hw(2 * x**2 - x + 1), disc_hw(x**2 + 5 * x + 9), disc_hw(3 * x**2 - 2 * x + 2), disc_hw(x**2 - 3 * x + 4, note=src(175, '例 10(2)')), disc_hw(4 * x**2 + 8 * x + 5, note=src(175, '隨堂 (2)'))]),
    ('q3', 2, [S(-x**2 + 5 * x + 2, F), S(-2 * x**2 + 6 * x + 3, F), S(-x**2 - 3 * x + 13, F), S(-x**2 + 3 * x + 1, F, note=src(176, '隨堂')), S(-2 * x**2 + x + 5, F)]),
    ('q4', 1, [frac_hw(R(1, 2) * x**2 - x - 1), frac_hw(R(1, 3) * x**2 + R(1, 2) * x - 1), frac_hw(R(3, 4) * x**2 - x - R(1, 2)), frac_hw(-R(3, 2) * x**2 + x + 1, src(176, '例 11')),
               frac_hw(R(1, 2) * x**2 + R(1, 6) * x - 1, f'（{GUIDE_P} p.258 會考觀測站）')]),
    ('q5', 1, [moved_hw(49 * x**2 + 9, 42 * x), moved_hw(x**2 + 4356, 132 * x), moved_hw(121 * x**2 + 1, 22 * x), moved_hw(R(4, 3) * x**2 + 3, 4 * x, note=src(179, '自我評量第 5 題 (3)')), moved_hw(x**2 + 4096, 128 * x)]),
    ('q6', 2, [S(-x**2 + 2 * x + 24, F), S(-2 * x**2 + x + 10, F), S(-3 * x**2 + 7 * x + 6, F), S(-x**2 + 4 * x + 12, F, note=src(179, '自我評量第 5 題 (4)')), S(-x**2 + x + 6, F)]),
    ('q7', 2, [moved_hw(x * (5 * x + 108), (x + 27) * (x - 27), 'x(5x+108)=(x+27)(x-27)'), moved_hw(x * (2 * x + 110), (x + 55) * (x - 55), 'x(2x+110)=(x+55)(x-55)'),
               moved_hw(x * (5 * x + 116), (x + 29) * (x - 29), 'x(5x+116)=(x+29)(x-29)'), moved_hw(x * (2 * x + 118), (x + 59) * (x - 59), 'x(2x+118)=(x+59)(x-59)'), moved_hw(x * (5 * x - 104), (x + 26) * (x - 26), 'x(5x-104)=(x+26)(x-26)')]),
    ('q8', 1, [disc_hw(expand((x + 1)**2 + 7), '(x+1)^2=-7'), disc_hw(expand((x - 1)**2 + x + 6), '(x-1)^2=-x-6'), disc_hw(expand((2 * x + 1)**2 - x + 1), '(2x+1)^2=x-1'),
               disc_hw(expand((x + 1)**2 - x + 3), '(x+1)^2=x-3'), disc_hw(expand((x - 2)**2 - x + 7), '(x-2)^2=x-7')]),
    ('q9', 1, [double_b_hw(2, 8), double_b_hw(9, 3249), double_b_hw(1, 6889), double_b_hw(4, 3721), double_b_hw(1, 1849)]),
    ('q10', 2, [tf_hw(r'「若 $x^2=144$，則 $x=12$。」', False, r'$x^2=144$ 的解是 $x=\pm12$'),
                tf_hw(r'「若 $x^2+mx+6561$ 可配成完全平方式，則 $m=\pm162$。」', True, r'$(x\pm81)^2=x^2\pm162x+6561$，$m=\pm162$，敘述正確'),
                tf_hw(r'「若 $x^2+70x+m$ 可配成完全平方式，則 $m=\pm1225$。」', False, r'$x^2+70x+1225=(x+35)^2$，$m=1225$（只有一個值）'),
                tf_hw(r'「方程式 $5x^2+3x+2=0$ 無解。」', True, r'判別式 $9-40=-31<0$，無解，敘述正確'),
                tf_hw(r'「方程式 $x^2+90x+2025=0$ 有兩個不同的解。」', False, r'判別式 $8100-8100=0$，$x^2+90x+2025=0$ 有重根 $x=-45$')]),
]
# 第 10 題位的敘述用 SymPy 核對
assert roots(x**2 - 144) == [-12, 12] and L.square_box(x**2 + P_ * x + 6561, P_) == [-162, 162] and L.square_box(x**2 + 70 * x + P_, P_) == [1225]
assert L.disc(5 * x**2 + 3 * x + 2) < 0 and L.disc(x**2 + 90 * x + 2025) == 0

# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-4-2a': {'a-recall': [[], [], ['q5']], 'a-sqrt': [['q1'], ['q5']], 'a-ex1-practice': [['q1'], ['q3'], ['q2']], 'a-ex2': [['q4'], ['q6']], 'a-ex2-practice': [['q4'], ['q6'], ['q6']]},
    'g8-4-2b': {'b-recall': [['q1'], ['q3'], []], 'b-def': [['q1'], ['q4']], 'b-ex3': [['q1'], ['q2'], ['q3']], 'b-ex3-practice': [['q1'], ['q2'], ['q3']], 'b-rule': [['q1'], ['q2']],
                'b-rule-practice': [['q1'], ['q4'], ['q3']], 'b-mix': [['q6'], ['q5'], ['q8']]},
    'g8-4-2c': {'c-recall': [[], [], []], 'c-method': [['q1'], ['q2']], 'c-ex4': [['q1'], ['q2']], 'c-ex4-practice': [['q2'], ['q3'], ['q2']], 'c-ex5': [['q1'], ['q5']],
                'c-ex5-practice': [['q5'], ['q5']], 'c-ex6-practice': [['q7'], ['q7'], ['q6']]},
    'g8-4-2d': {'d-recall': [[], [], []], 'd-ex7': [['q1'], ['q2']], 'd-ex7-practice': [['q2'], ['q3'], ['q2']], 'd-ex8': [['q4'], ['q1']], 'd-ex8-practice': [['q4'], ['q6'], ['q4']],
                'd-mix': [['q7'], ['q2'], ['q9']]},
    'g8-4-2e': {'e-recall': [['q2'], [], []], 'e-formula': [['q2'], ['q2'], ['q2']], 'e-ex9': [['q4'], ['q2'], ['q3']], 'e-ex9-practice': [['q3'], ['q4'], ['q3']], 'e-mix': [['q7'], ['q2']]},
    'g8-4-2f': {'f-recall': [[], ['q1'], ['q4']], 'f-ex10': [['q1'], ['q2']], 'f-ex10-practice': [['q1'], ['q2'], ['q2']], 'f-ex11-practice': [['q3'], ['q5'], ['q6']], 'f-mix': [[], [], ['q8']]},
}
ACTS = {
    'g8-4-2a': {'a-recall': ['q5'], 'a-predict': ['q1'], 'a-square': ['q5'], 'a-sqrt': ['q1', 'q5'], 'a-ex1': ['q2'], 'a-ex1-faded': ['q2'], 'a-ex1-practice': ['q1', 'q3', 'q2'],
                'a-ex2': ['q4', 'q6'], 'a-ex2-faded': ['q6'], 'a-ex2-practice': ['q4', 'q6'], 'a-error': ['q5'], 'a-exit': ['q7']},
    'g8-4-2b': {'b-recall': ['q1', 'q3'], 'b-predict': ['q1'], 'b-tiles': ['q7'], 'b-def': ['q1', 'q4'], 'b-ex3': ['q1', 'q2', 'q3'], 'b-ex3-faded': ['q2'], 'b-ex3-practice': ['q1', 'q2', 'q3'],
                'b-rule': ['q1', 'q2'], 'b-rule-practice': ['q1', 'q4', 'q3'], 'b-mix': ['q6', 'q5', 'q8'], 'b-error': ['q1'], 'b-exit': ['q7']},
    'g8-4-2c': {'c-predict': ['q1'], 'c-balance': ['q9'], 'c-method': ['q1', 'q2'], 'c-ex4': ['q1', 'q2'], 'c-ex4-faded': ['q2'], 'c-ex4-practice': ['q2', 'q3'], 'c-ex5': ['q1', 'q5'],
                'c-ex5-practice': ['q5'], 'c-ex6': ['q6'], 'c-ex6-practice': ['q7', 'q6'], 'c-error': ['q9'], 'c-exit': ['q2']},
    'g8-4-2d': {'d-predict': ['q1'], 'd-divide': ['q1'], 'd-ex7': ['q1', 'q2'], 'd-ex7-faded': ['q2'], 'd-ex7-practice': ['q2', 'q3'], 'd-cases': ['q6'], 'd-ex8': ['q4', 'q1'],
                'd-ex8-practice': ['q4', 'q6'], 'd-mix': ['q7', 'q2', 'q9'], 'd-error': ['q2'], 'd-exit': ['q6']},
    'g8-4-2e': {'e-recall': ['q2'], 'e-predict': ['q6'], 'e-cases': ['q10'], 'e-formula': ['q2'], 'e-ex9': ['q4', 'q2', 'q3'], 'e-ex9-faded': ['q3'], 'e-ex9-practice': ['q3', 'q4'],
                'e-mix': ['q7', 'q2'], 'e-error': ['q1'], 'e-exit': ['q9']},
    'g8-4-2f': {'f-recall': ['q1', 'q4'], 'f-predict': ['q3'], 'f-scale': ['q4'], 'f-ex10': ['q1', 'q2'], 'f-ex10-practice': ['q1', 'q2'], 'f-ex11': ['q4'], 'f-ex11-faded': ['q4'],
                'f-ex11-practice': ['q3', 'q5', 'q6'], 'f-mix': ['q8'], 'f-error': ['q3']},
}
LESSONS = [
    ('g8-4-2a', '4-2(1) 平方根解法', f'八上課本 4-2 p.161–162（例 1、例 2 與隨堂）、p.178 自我評量第 1 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 24–25 頁（課本 p.161「對應學習內容 A-8-7」）', A_SLOTS),
    ('g8-4-2b', '4-2(2) x²＋mx 的配方', f'八上課本 4-2 p.163–165（拼正方形、例 3、隨堂、結論）、p.178 自我評量第 2 題；{GUIDE}；{GUIDE_P} 第 26–28 頁', B_SLOTS),
    ('g8-4-2c', '4-2(3) 配方法解方程式（二次項係數為 1）', f'八上課本 4-2 p.166–169（配方法、例 4、例 5、例 6 與隨堂）、p.178 自我評量第 1 題 (3)(4)；{GUIDE}；{GUIDE_P} 第 29–32 頁', C_SLOTS),
    ('g8-4-2d', '4-2(4) 二次項係數不為 1、重根與無解', f'八上課本 4-2 p.170–171（例 7、例 8 與隨堂）、p.179 自我評量第 3、4 題；{GUIDE}；{GUIDE_P} 第 33–34 頁', D_SLOTS),
    ('g8-4-2e', '4-2(5) 公式解與判別式', f'八上課本 4-2 p.172–175（公式解的推導、判別式、例 9 與隨堂）、p.179 自我評量第 5 題 (1)；{GUIDE}；{GUIDE_P} 第 35–38 頁', E_SLOTS),
    ('g8-4-2f', '4-2(6) 重根、無解與係數為分數或負數', f'八上課本 4-2 p.175–177（例 10、例 11 與隨堂、重點回顧）、p.179 自我評量第 5 題 (2)～(4)；{GUIDE}；{GUIDE_P} 第 38–42 頁', F_SLOTS),
]


def build():
    total = 0
    for lid, title, source, slots in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        out_slots = []
        stems_all = []
        for sid, obj, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            stems_all += stems
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=P6, content=C7, variants=variants))
        assert len(set(stems_all)) == len(stems_all), f'{lid}：不同題位有相同的題目'
        out = dict(lessonId=lid, section='8-4-2', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in P6], content=[dict(code=c, text=CODES[c][1]) for c in C7]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
