r"""八上 1-3 多項式的乘除：回家作業手寫題庫（g8-1-3a～f），每個題位 5 題。

用法：python -X utf8 scripts/homework-src/g8-1-3.py
輸出：content/homework/g8-1-3a.json … g8-1-3f.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-1-3a..f.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「計算…」「求…的商式和餘式」「判斷…並改正」），每個題位再補 2 題；
課本自我評量 p.48–49 與備課用書會考觀測站的題目放進對應的題位（solution 註明出處）。範圍累積：1-3(1) 只用先備與這一堂，依此類推。
周長、面積、相框、已知面積求邊長的題目附 SVG 圖（用題目自己的長度在 x＝3 或 x＝2 的比例畫）。

核算（每一題都做）：答案由 SymPy 算出（展開、相除、求 A、周長面積），詳解用同一組式子產生；
判斷題的對錯也由 SymPy 判斷。同一題位 5 題互不相同，同一課不同題位不共用題目（scripts/quiz-src/g8-1-3-dupcheck.py 另外檢查作業同卷互給答案）。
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


L = _load('g8-1-3lib')
from sympy import Poly, Rational, cancel, expand  # noqa: E402

x, ptex, d = L.x, L.ptex, L.d
R = Rational
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.25–26（教學活動連結分析表 1-3：學習表現 a-IV-5，學習內容 A-8-1、A-8-3）'
GUIDE_P = '備課用書 02-115國中數學2上-備課-L01(115f231510).pdf'
CODES = {
    'a-IV-5': ('performance', '認識多項式及相關名詞，並熟練多項式的四則運算及運用乘法公式。'),
    'A-8-1': ('content', '二次式的乘法公式：(a＋b)²＝a²＋2ab＋b²；(a－b)²＝a²－2ab＋b²；(a＋b)(a－b)＝a²－b²；(a＋b)(c＋d)＝ac＋ad＋bc＋bd。'),
    'A-8-3': ('content', '多項式的四則運算：直式、橫式的多項式加法與減法；直式的多項式乘法（乘積最高至三次）；被除式為二次之多項式的除法運算。'),
}
P5 = ['a-IV-5']
C1, C3, C13 = ['A-8-1'], ['A-8-3'], ['A-8-1', 'A-8-3']
XV = 3


def V(stem, answer, solution, space=2, figure=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


def src(p, what):
    return f'（課本 1-3 p.{p} {what}）'


EXAM = f'（{GUIDE_P} 會考觀測站）'


def par(e):
    e = expand(e)
    return ptex(e) if len(L.terms_of(e)) == 1 and Poly(e, x).LC() > 0 else f'({ptex(e)})'


# ───────── 乘法 ─────────
def mul(f, g, show, note=''):
    """計算 show（f×g）。"""
    want = expand(f * g)
    return V(f'計算 ${show}$。', d(ptex(want)), L.partial_expl(f, g) + '。' + note, 1)


def coef(f, g, show, k, note=''):
    want = L.coeff(f * g, k)
    xs = '常數項' if k == 0 else ('$x$ 項的係數' if k == 1 else f'$x^{k}$ 項的係數')
    return V(f'${show}$ 乘開、合併同類項後，{xs}是多少？', d(ptex(want)), L.partial_expl(f, g) + f'，{xs}是 ${ptex(want)}$。' + note, 1)


def row(f, g, show):
    e = L.coeff(g, 0)
    want = expand(e * f)
    return V(f'用直式計算 ${show}$（從常數項開始算），寫出常數項 ${e}$ 乘上去的那一列。', d(ptex(want)),
             f'${e}\\times{par(f)}={ptex(want)}$；下一列是 ${ptex(L.coeff(g, 1) * x)}$ 乘上去的 ${ptex(expand(L.coeff(g, 1) * x * f))}$，往左移一格。乘積是 ${ptex(expand(f * g))}$。', 1)


def lead(f, g, show, note=''):
    want = L.coeff(f, 2) * L.coeff(g, 1) * x**3
    return V(f'${show}$ 乘開後，次數最高的那一項是什麼？', d(ptex(want)), f'最高次項是兩式的最高次項相乘：${ptex(L.coeff(f, 2) * x**2)}\\cdot {ptex(L.coeff(g, 1) * x)}={ptex(want)}$。乘積是 ${ptex(expand(f * g))}$。' + note, 1)


def judge(text, lhs, rhs, fix):
    """判斷等式是否成立，不成立就改正。對錯由 SymPy 判斷。"""
    ok = expand(lhs - rhs) == 0
    return V(f'判斷「${text}$」是否正確；不正確的話，寫出正確的結果。', '正確' if ok else f'不正確，{fix}', ('兩邊乘開相同，' if ok else '') + f'{fix}。', 1)


def rect_fig(f, g, xv=XV, center=None):
    return L.svg_rect(float(f.subs(x, xv)), float(g.subs(x, xv)), ptex(f), ptex(g), center=center)


def rect_area(f, g, note=''):
    want = expand(f * g)
    return V(f'右圖長方形的長是 ${ptex(f)}$、寬是 ${ptex(g)}$，求面積。', d(ptex(want)), f'面積＝長×寬＝$({ptex(f)})({ptex(g)})={ptex(want)}$。' + note, 1, rect_fig(f, g))


def rect_perim(f, g):
    want = expand(2 * f + 2 * g)
    return V(f'右圖長方形的長是 ${ptex(f)}$、寬是 ${ptex(g)}$，求周長。', d(ptex(want)), f'周長＝$2({ptex(f)})+2({ptex(g)})={ptex(want)}$。', 1, rect_fig(f, g))


LSTEM = '右圖是一個長方形挖掉右上角的一個長方形（各角都是直角），'


def l_perim(b_, l_, v_, h_):
    p, _, _ = L.lshape_data(b_, l_, v_, h_, XV)
    return V(LSTEM + '求藍色區域的周長。', d(ptex(p)), f'缺口的兩段推出去，周長和大長方形一樣：$2({ptex(b_)})+2({ptex(l_)})={ptex(p)}$。', 2, L.lshape_fig(b_, l_, v_, h_, XV))


def l_area(b_, l_, v_, h_, two=False):
    _, a, _ = L.lshape_data(b_, l_, v_, h_, XV)
    big, small = expand(b_ * l_), expand(v_ * h_)
    stem = LSTEM + ('用兩種方法列式（大長方形減去缺口、切成兩個長方形相加）求藍色區域的面積。' if two else '求藍色區域的面積。')
    sol = f'大減小：$({ptex(b_)})({ptex(l_)})-({ptex(v_)})({ptex(h_)})=({ptex(big)})-({ptex(small)})={ptex(a)}$。'
    if two:
        low = expand(l_ - v_)  # 右下直邊
        sol += f'切成兩塊：左邊 $({ptex(b_ - h_)})({ptex(l_)})$、右下 $({ptex(h_)})({ptex(low)})$，相加也是 ${ptex(a)}$。'
        assert expand((b_ - h_) * l_ + h_ * low - a) == 0
    return V(stem, d(ptex(a)), sol, 3 if two else 2, L.lshape_fig(b_, l_, v_, h_, XV))


def frame(ow, oh, iw, ih):
    want = expand(ow * oh - iw * ih)
    fig = L.svg_rect(float(ow.subs(x, XV)), float(oh.subs(x, XV)), ptex(ow), ptex(oh), inner=(float(iw.subs(x, XV)), float(ih.subs(x, XV)), ptex(iw), ptex(ih)))
    return V('右圖是一個相框：外面的長方形和裡面的白色長方形中心相同、邊都平行。求藍色相框的面積。', d(ptex(want)),
             f'外面減裡面：$({ptex(ow)})({ptex(oh)})-({ptex(iw)})({ptex(ih)})=({ptex(expand(ow * oh))})-({ptex(expand(iw * ih))})={ptex(want)}$。', 2, fig)


# ───────── 乘除互逆 ─────────
def fill(known, product, kt, prt, note=''):
    want = cancel(product / known)
    return V(f'在空格中填入適當的單項式：${kt}\\times(\\quad)={prt}$。', d(ptex(want)),
             f'$(\\quad)={prt}\\div{par(known)}={ptex(want)}$；乘回去檢查：${kt}\\times {par(want)}={prt}$。' + note, 1)


def mdiv(n_, d_, nt, dt):
    want = cancel(n_ / d_)
    return V(f'計算 $({nt})\\div({dt})$。', d(ptex(want)), f'係數相除、文字約分：$({nt})\\div({dt})={ptex(want)}$。', 1)


def side(area_, w, at, wt):
    want = cancel(area_ / w)
    return V(f'右圖長方形的面積是 ${at}$，一邊是 ${wt}$，求另一邊（標 ?）。', d(ptex(want)), f'另一邊＝${at}\\div({wt})={ptex(want)}$；檢查：${wt}\\times {ptex(want)}={at}$。', 1,
             L.svg_rect(float(want.subs(x, 2)), float(w.subs(x, 2)), '?', wt, center=f'面積 {at.replace("^2", "²").replace("^3", "³")}'))


def names(n_, d_, nt, dt):
    q, r = L.divide(n_, d_)
    return V(f'用直式計算 $({nt})\\div({dt})$，寫出被除式、除式、商式、餘式，並判斷是不是整除。',
             f'被除式 ${nt}$，除式 ${dt}$，商式 ${ptex(q)}$，餘式 ${ptex(r)}$，' + ('是整除' if r == 0 else '不是整除'),
             f'${dt}\\cdot {ptex(q)}={ptex(expand(d_ * q))}$，相減得 ${ptex(r)}$。' + ('餘式為 0，是整除。' if r == 0 else ''), 1)


# ───────── 除法 ─────────
def divq(n, dv, nt, dt, pad=False, note=''):
    q, r = L.divide(n, dv)
    stem = f'$({nt})\\div x$' if dt == 'x' else f'$({nt})\\div({dt})$'
    return V(f'用直式求 {stem} 的商式和餘式。', f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', L.div_expl(n, dv, pad) + note, 2)


def rem(n, dv, nt, dt, pad=False, note=''):
    q, r = L.divide(n, dv)
    return V(f'用直式求 $({nt})\\div({dt})$ 的餘式。', d(ptex(r)), L.div_expl(n, dv, pad) + note, 2)


def qconst(n, dv, nt, dt):
    q, r = L.divide(n, dv)
    return V(f'用直式計算 $({nt})\\div({dt})$，商式的常數項是多少？', d(ptex(L.coeff(q, 0))), L.div_expl(n, dv), 2)


def first_after(n, dv, nt, dt, pad=False):
    pn, pd = Poly(expand(n), x), Poly(expand(dv), x)
    q1 = (pn.LC() / pd.LC()) * x
    want = expand(n - q1 * dv)
    lead_ = f'被除式補 0 寫成 ${ptex(n, pad=True)}$，' if pad else ''
    return V(f'用直式計算 $({nt})\\div({dt})$：{lead_}第一次商 ${ptex(q1)}$、乘回去相減以後，剩下的式子是什麼？', d(ptex(want)),
             f'${ptex(q1)}\\cdot({dt})={ptex(expand(q1 * dv))}$，相減得 ${ptex(want)}$（每一項都要變號）。', 1)


def stop(n, dv, nt, dt):
    q, r = L.divide(n, dv)
    return V(f'用直式計算 $({nt})\\div({dt})$，寫出商式和餘式，並說明為什麼算到餘式就可以停。',
             f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$；餘式的次數比除式低（或餘式為 0）就停',
             L.div_expl(n, dv) + f'餘式 ${ptex(r)}$ 的次數是 0，比除式 ${dt}$ 的次數 1 低，所以停。' if r != 0 else L.div_expl(n, dv) + '餘式為 0，整除，所以停。', 2)


def exact(n, dv, nt, dt):
    q, r = L.divide(n, dv)
    return V(f'判斷 $({nt})\\div({dt})$ 是不是整除，並寫出商式和餘式。', ('是整除' if r == 0 else '不是整除') + f'，商式 ${ptex(q)}$，餘式 ${ptex(r)}$', L.div_expl(n, dv), 2)


# ───────── 被除式＝除式×商式＋餘式 ─────────
def dividend(dv, q, r, note=''):
    want = expand(dv * q + r)
    rt = f'+{ptex(r)}' if r >= 0 else ptex(r)
    return V(f'已知多項式 $A$ 除以 ${ptex(dv)}$ 得商式 ${ptex(q)}$，餘式 ${ptex(r)}$，求多項式 $A$。', f'$A={ptex(want)}$',
             f'被除式＝除式×商式＋餘式：$A={par(dv)}{par(q)}{rt}={ptex(want)}$。' + note, 2)


def divisor(n, q, r, note=''):
    rest = expand(n - r)
    want = cancel(rest / q)
    assert L.divide(rest, q)[1] == 0
    rt = f'+{ptex(r)}' if r >= 0 else ptex(r)
    return V(f'已知 ${ptex(n)}$ 除以多項式 $A$ 得商式 ${ptex(q)}$，餘式 ${ptex(r)}$，求多項式 $A$。', f'$A={ptex(want)}$',
             f'${ptex(n)}=A\\times{par(q)}{rt}$，餘式移到左邊：${ptex(rest)}=A\\times{par(q)}$，$A=({ptex(rest)})\\div{par(q)}={ptex(want)}$（整除）。' + note, 2)


def relation(n, dv, r, note=''):
    rest = expand(n - r)
    want = cancel(rest / dv)
    assert L.divide(rest, dv)[1] == 0
    rt = f'+{ptex(r)}' if r >= 0 else ptex(r)
    return V(f'已知 ${ptex(n)}={par(dv)}\\times A{rt}$，求多項式 $A$。', f'$A={ptex(want)}$', f'${ptex(rest)}={par(dv)}\\times A$，$A=({ptex(rest)})\\div{par(dv)}={ptex(want)}$。' + note, 2)


def shifted(k, dv, q, add=True, note=''):
    want = expand(dv * q - k) if add else expand(dv * q + k)
    verb = '加' if add else '減'
    return V(f'一個多項式{verb} ${k}$ 後可被 ${ptex(dv)}$ 整除，商式為 ${ptex(q)}$，求這個多項式。', d(ptex(want)),
             f'這個多項式{verb} ${k}$ 等於 ${par(dv)}{par(q)}={ptex(expand(dv * q))}$，所以它是 ${ptex(want)}$。' + note, 2)


def verify(n, dv, q, r):
    ok = expand(dv * q + r - n) == 0
    qq, rr = L.divide(n, dv)
    rt = f'+{ptex(r)}' if r >= 0 else ptex(r)
    return V(f'小華算出 $({ptex(n)})\\div{par(dv)}$ 的商式是 ${ptex(q)}$、餘式是 ${ptex(r)}$。用「被除式＝除式×商式＋餘式」驗算他算得對不對。',
             '正確' if ok else f'不正確，商式 ${ptex(qq)}$，餘式 ${ptex(rr)}$',
             f'${par(dv)}{par(q)}{rt}={ptex(expand(dv * q + r))}$，' + ('和被除式相同，所以正確。' if ok else f'和被除式 ${ptex(n)}$ 不同，所以不正確；重算得商式 ${ptex(qq)}$、餘式 ${ptex(rr)}$。'), 2)


def remdeg(dv, cand):
    deg = Poly(dv, x).degree()
    cdeg = Poly(expand(cand), x).degree()
    can = cdeg < deg
    return V(f'多項式 $A$ 除以 ${ptex(dv)}$，餘式有可能是 ${ptex(cand)}$ 嗎？說明理由。', '有可能' if can else '不可能',
             f'餘式不為 0 時，次數要比除式 ${ptex(dv)}$ 的次數 {deg} 低；${ptex(cand)}$ 的次數是 {cdeg}，' + ('比較低，有可能。' if can else '沒有比較低，不可能（還可以再除）。'), 1)


def claim(n, dv, q, r):
    qq, rr = L.divide(n, dv)
    holds = expand(dv * q + r - n) == 0
    right = expand(q - qq) == 0 and expand(r - rr) == 0
    why = ('等於被除式，而且餘式的次數比除式低，所以對。' if right else '雖然等於被除式，但餘式的次數沒有比除式低，還要繼續除。' if holds else '不等於被除式。')
    return V(f'小美說：「$({ptex(n)})\\div{par(dv)}$ 的商式是 ${ptex(q)}$、餘式是 ${ptex(r)}$。」她說得對嗎？若不對，寫出正確的商式和餘式。',
             '對' if right else f'不對，商式 ${ptex(qq)}$，餘式 ${ptex(rr)}$',
             f'${par(dv)}{par(q)}+({ptex(r)})$ ' + why + L.div_expl(n, dv), 2)


# ───────── 題位 ─────────
A_SLOTS = [
    ('q1', 0, C3, [mul(-4 * x, 3 * x**2, '(-4x)\\cdot 3x^2'), mul(5 * x**2, -4 * x, '5x^2\\cdot(-4x)'), mul(-7 * x, -2 * x, '(-7x)\\cdot(-2x)'), mul(7 * x, -2 * x**2, '7x\\cdot(-2x^2)'),
                   mul(-x, (6 * x)**2, '-x\\cdot(6x)^2', EXAM)]),
    ('q2', 0, C3, [mul(-9 * x, -9 * x, '(-9x)^2'), mul(4 * x**2, 4 * x**2, '(4x^2)^2'), mul(-5 * x, -5 * x, '(-5x)^2'), mul(7 * x, 7 * x, '(7x)^2'), mul(-2 * x**3, -2 * x**3, '(-2x^3)^2')]),
    ('q3', 1, C3, [mul(2 * x, 4 * x - 5, '2x(4x-5)'), mul(-3 * x, 2 * x + 7, '-3x(2x+7)'), mul(5 * x, x**2 - 2 * x + 3, '5x(x^2-2x+3)'), mul(5 * x, -2 * x + 1, '5x\\cdot(-2x+1)', EXAM),
                   mul(-4 * x, x**2 + 3 * x - 2, '-4x(x^2+3x-2)')]),
    ('q4', 1, C3, [mul(3 * x - 7, -2 * x, '(3x-7)\\cdot(-2x)'), mul(x**2 + 4 * x - 1, 3 * x, '(x^2+4x-1)\\cdot 3x'), mul(-2 * x + 9, 4 * x, '(-2x+9)\\cdot 4x'),
                   mul(x + 5, -2 * x, '(x+5)\\cdot(-2x)', src(48, '自我評量第 1 題 (1)')), mul(8 * x - 3, 7 * x, '(8x-3)\\cdot 7x', EXAM)]),
    ('q5', 1, C3, [coef(-4 * x, 2 * x**2 - 3 * x + 1, '-4x(2x^2-3x+1)', 2), coef(6 * x, x**2 + 5 * x - 2, '6x(x^2+5x-2)', 2), coef(-x, 3 * x**2 - 8 * x + 4, '-x(3x^2-8x+4)', 1),
                   coef(-2 * x, 3 * x**2 + x - 5, '-2x(3x^2+x-5)', 1), coef(7 * x, 2 * x**2 - 4 * x + 1, '7x(2x^2-4x+1)', 2)]),
    ('q6', 1, C13, [mul(x + 3, 2 * x - 5, '(x+3)(2x-5)'), mul(3 * x - 4, x + 6, '(3x-4)(x+6)'), mul(2 * x + 7, 3 * x - 1, '(2x+7)(3x-1)'),
                    mul(2 * x + 1, 3 * x - 8, '(2x+1)(3x-8)', src(48, '自我評量第 1 題 (2)')), mul(x - 4, 2 * x + 7, '(x-4)(2x+7)', EXAM)]),
    ('q7', 2, C13, [coef(3 * x - 2, 4 * x + 5, '(3x-2)(4x+5)', 1), coef(2 * x + 9, x - 4, '(2x+9)(x-4)', 1), coef(5 * x - 1, 2 * x - 3, '(5x-1)(2x-3)', 1), coef(3 * x + 4, 2 * x - 5, '(3x+4)(2x-5)', 1),
                    coef(x - 9, 4 * x + 1, '(x-9)(4x+1)', 1)]),
    ('q8', 2, C13, [coef(5 * x - 4, x - 6, '(5x-4)(x-6)', 0), coef(2 * x + 3, 7 * x - 5, '(2x+3)(7x-5)', 0), coef(x - 8, 3 * x - 2, '(x-8)(3x-2)', 0), coef(6 * x + 5, x - 2, '(6x+5)(x-2)', 0),
                    coef(3 * x - 7, 2 * x - 3, '(3x-7)(2x-3)', 0)]),
    ('q9', 1, C13, [rect_area(3 * x + 2, 2 * x + 1), rect_area(4 * x + 1, x + 3), rect_area(2 * x + 5, 2 * x + 3), rect_area(5 * x + 2, x + 4), rect_area(3 * x + 1, 3 * x + 5)]),
    ('q10', 0, C3, [judge('(2x)^3=2x^3', (2 * x)**3, 2 * x**3, '$(2x)^3=8x^3$'), judge('3x\\cdot4x=12x', 12 * x**2, 12 * x, '$3x\\cdot4x=12x^2$'), judge('x(x+1)=x^2+1', x * (x + 1), x**2 + 1, '$x(x+1)=x^2+x$'),
                    judge('x^2\\cdot x^3=x^6', x**5, x**6, '$x^2\\cdot x^3=x^5$'), judge('(-2x)\\cdot(-x)=2x^2', 2 * x**2, 2 * x**2, '$(-2x)\\cdot(-x)=2x^2$')]),
]
B_SLOTS = [
    ('q1', 0, C3, [mul(x**2 + 2 * x - 3, x + 4, '(x^2+2x-3)(x+4)'), mul(2 * x**2 - x + 5, x - 3, '(2x^2-x+5)(x-3)'), mul(3 * x**2 + 4 * x - 2, 2 * x + 1, '(3x^2+4x-2)(2x+1)'),
                   mul(x + 1, x**2 - x + 1, '(x+1)(x^2-x+1)', EXAM), mul(2 * x + 1, 4 * x**2 - 2 * x + 1, '(2x+1)(4x^2-2x+1)', EXAM)]),
    ('q2', 0, C3, [coef(2 * x**2 - x + 3, 3 * x - 2, '(2x^2-x+3)(3x-2)', 2), coef(x**2 + 5 * x - 4, 2 * x + 3, '(x^2+5x-4)(2x+3)', 2), coef(4 * x**2 - 3 * x + 1, x - 5, '(4x^2-3x+1)(x-5)', 1),
                   coef(x**2 - 4 * x + 6, 3 * x + 2, '(x^2-4x+6)(3x+2)', 2), coef(2 * x**2 + 5 * x - 3, x - 4, '(2x^2+5x-3)(x-4)', 1)]),
    ('q3', 0, C3, [mul(3 * x**2 - 4, 2 * x + 1, '(3x^2-4)(2x+1)'), mul(x**2 + 5, 3 * x - 2, '(x^2+5)(3x-2)'), mul(2 * x**2 - 7, x + 3, '(2x^2-7)(x+3)'),
                   mul(3 * x**2 - 2, x - 4, '(3x^2-2)(x-4)', src(48, '自我評量第 1 題 (3)')), mul(2 * x**2 + 1, 3 * x - 5, '(2x^2+1)(3x-5)', EXAM)]),
    ('q4', 2, C3, [row(2 * x**2 + 3 * x - 1, x - 2, '(2x^2+3x-1)(x-2)'), row(x**2 - 4 * x + 3, x + 5, '(x^2-4x+3)(x+5)'), row(3 * x**2 + 2 * x - 5, x - 3, '(3x^2+2x-5)(x-3)'),
                   row(4 * x**2 - x + 2, x + 3, '(4x^2-x+2)(x+3)'), row(x**2 + 6 * x - 4, 2 * x - 5, '(x^2+6x-4)(2x-5)')]),
    ('q5', 0, C3, [lead(3 * x**2 - x + 2, 4 * x - 5, '(3x^2-x+2)(4x-5)'), lead(-2 * x**2 + 5 * x + 1, 3 * x + 4, '(-2x^2+5x+1)(3x+4)'), lead(x**2 - 6 * x + 7, -5 * x + 2, '(x^2-6x+7)(-5x+2)'),
                   lead(-3 * x**2 + 7, -x + 6, '(-3x^2+7)(-x+6)', EXAM), lead(5 * x**2 + 2 * x - 1, 2 * x + 3, '(5x^2+2x-1)(2x+3)')]),
    ('q6', 1, C1, [mul(3 * x + 5, 3 * x + 5, '(3x+5)^2'), mul(2 * x + 7, 2 * x + 7, '(2x+7)^2'), mul(5 * x + 4, 5 * x + 4, '(5x+4)^2'), mul(5 * x + 9, 5 * x + 9, '(5x+9)^2', EXAM), mul(x + 11, x + 11, '(x+11)^2')]),
    ('q7', 1, C1, [mul(2 * x - 9, 2 * x - 9, '(2x-9)^2'), mul(7 * x - 2, 7 * x - 2, '(7x-2)^2'), mul(3 * x - 8, 3 * x - 8, '(3x-8)^2'), mul(2 * x - 7, 2 * x - 7, '(2x-7)^2', src(48, '自我評量第 1 題 (4)')),
                   mul(6 * x - 5, 6 * x - 5, '(6x-5)^2')]),
    ('q8', 1, C1, [mul(3 * x + 8, 3 * x - 8, '(3x+8)(3x-8)'), mul(6 * x + 5, 6 * x - 5, '(6x+5)(6x-5)'), mul(4 * x + 9, 4 * x - 9, '(4x+9)(4x-9)'), mul(2 + 7 * x, 2 - 7 * x, '(2+7x)(2-7x)', EXAM),
                   mul(5 * x - 1, 5 * x + 1, '(5x-1)(5x+1)')]),
    ('q9', 1, C1, [coef(7 * x - 1, 7 * x - 1, '(7x-1)^2', 1), coef(4 * x + 5, 4 * x + 5, '(4x+5)^2', 1), coef(x - 12, x - 12, '(x-12)^2', 0), coef(8 * x + 3, 8 * x + 3, '(8x+3)^2', 1),
                   coef(x - 15, x - 15, '(x-15)^2', 0)]),
    ('q10', 2, C1, [judge('(1-4x)^2=(4x-1)^2', (1 - 4 * x)**2, (4 * x - 1)**2, '兩邊都是 $16x^2-8x+1$'), judge('(x-3)^2=x^2-9', (x - 3)**2, x**2 - 9, '$(x-3)^2=x^2-6x+9$'),
                    judge('(2x+1)^2=4x^2+1', (2 * x + 1)**2, 4 * x**2 + 1, '$(2x+1)^2=4x^2+4x+1$'), judge('(x+5)(x-5)=x^2-10x-25', (x + 5) * (x - 5), x**2 - 10 * x - 25, '$(x+5)(x-5)=x^2-25$'),
                    judge('(x^2+2)(x+3)=x^3+6', (x**2 + 2) * (x + 3), x**3 + 6, '$(x^2+2)(x+3)=x^3+3x^2+2x+6$')]),
]
C_SLOTS = [
    ('q1', 0, C3, [l_perim(3 * x + 2, x + 5, x, x - 1), l_perim(4 * x - 1, 2 * x + 3, x + 1, 2 * x - 3), l_perim(2 * x + 5, 3 * x + 1, x + 2, x), l_perim(5 * x - 2, 2 * x + 1, x, x - 1),
                   l_perim(3 * x + 3, 3 * x - 1, x + 1, x)]),
    ('q2', 0, C3, [l_area(2 * x + 3, x + 5, x + 1, x), l_area(3 * x + 4, 2 * x + 1, x, x + 2), l_area(4 * x, x + 6, x + 2, 2 * x - 1), l_area(2 * x + 6, x + 4, x + 1, x + 2), l_area(4 * x - 1, 2 * x + 1, x, 2 * x - 3)]),
    ('q3', 0, C3, [frame(2 * x + 3, x + 4, 2 * x + 1, x + 2), frame(x + 6, x + 4, x + 2, x), frame(4 * x + 2, 2 * x + 3, 4 * x - 2, 2 * x - 1), frame(x + 8, x + 5, x + 4, x + 1), frame(3 * x + 4, 2 * x + 4, 3 * x, 2 * x)]),
    ('q4', 1, C3, [fill(3 * x**2, -21 * x**4, '3x^2', '-21x^4'), fill(-4 * x, 52 * x**3, '-4x', '52x^3'), fill(9 * x**3, 117 * x**5, '9x^3', '117x^5'), fill(7 * x, 28 * x**2, '7x', '28x^2', EXAM),
                   fill(-3 * x**2, 24 * x**3, '-3x^2', '24x^3', EXAM)]),
    ('q5', 1, C3, [fill(6 * x, 4 * x**2, '6x', '4x^2'), fill(8 * x**2, 6 * x**3, '8x^2', '6x^3'), fill(-10 * x, 6 * x**2, '-10x', '6x^2'), fill(x, R(5, 4) * x**2, 'x', '\\dfrac{5}{4}x^2', EXAM),
                   fill(12 * x, 10 * x**2, '12x', '10x^2')]),
    ('q6', 1, C3, [mdiv(-26 * x**3, 2 * x, '-26x^3', '2x'), mdiv(34 * x**4, -2 * x**2, '34x^4', '-2x^2'), mdiv(-36 * x**2, -9 * x, '-36x^2', '-9x'), mdiv(57 * x**3, -3 * x, '57x^3', '-3x'),
                   mdiv(-14 * x**2, -4 * x, '-14x^2', '-4x')]),
    ('q7', 2, C3, [names(42 * x**2, 7 * x, '42x^2', '7x'), names(56 * x**2, 8 * x, '56x^2', '8x'), names(30 * x**2, 6 * x, '30x^2', '6x'), names(27 * x**2, 3 * x, '27x^2', '3x'), names(64 * x**2, 4 * x, '64x^2', '4x')]),
    ('q8', 1, C3, [side(16 * x**2, 2 * x, '16x^2', '2x'), side(44 * x**3, 4 * x, '44x^3', '4x'), side(21 * x**2, 7 * x, '21x^2', '7x'), side(30 * x**3, 6 * x**2, '30x^3', '6x^2'), side(40 * x**2, 8 * x, '40x^2', '8x')]),
    ('q9', 0, C3, [rect_perim(3 * x - 1, x + 4), rect_perim(2 * x + 5, 3 * x - 2), rect_perim(5 * x + 1, x + 3), rect_perim(4 * x - 3, 2 * x + 5), rect_perim(x + 7, 3 * x)]),
    ('q10', 0, C3, [l_area(2 * x + 4, x + 5, x + 1, x, True), l_area(3 * x + 2, 2 * x + 2, x, x + 2, True), l_area(4 * x + 1, 2 * x + 3, x + 2, 2 * x, True), l_area(3 * x + 3, 2 * x + 1, x, x + 2, True),
                    l_area(5 * x, x + 4, x + 2, 2 * x - 1, True)]),
]
D_SLOTS = [
    ('q1', 0, C3, [divq(8 * x**2 - 12 * x + 5, 4 * x, '8x^2-12x+5', '4x'), divq(6 * x**2 + 9 * x - 2, 3 * x, '6x^2+9x-2', '3x'), divq(10 * x**2 - 5 * x + 7, 5 * x, '10x^2-5x+7', '5x'),
                   divq(4 * x**2 - 6 * x + 8, 2 * x, '4x^2-6x+8', '2x', note=src(48, '自我評量第 3 題 (1)')), divq(6 * x**2 - 2 * x - 5, 2 * x, '6x^2-2x-5', '2x', note=EXAM)]),
    ('q2', 0, C3, [divq(-6 * x**2 + 9 * x, -3 * x, '-6x^2+9x', '-3x'), divq(8 * x**2 - 4 * x + 3, -2 * x, '8x^2-4x+3', '-2x'), divq(-10 * x**2 - 15 * x, -5 * x, '-10x^2-15x', '-5x'),
                   divq(3 * x**2 - 12 * x + 4, -3 * x, '3x^2-12x+4', '-3x', note=EXAM), divq(-12 * x**2 + 8 * x - 3, -4 * x, '-12x^2+8x-3', '-4x')]),
    ('q3', 0, C3, [divq(7 * x**2 + 2 * x - 9, x, '7x^2+2x-9', 'x'), divq(-3 * x**2 + 8 * x + 4, x, '-3x^2+8x+4', 'x'), divq(x**2 - 6 * x + 11, x, 'x^2-6x+11', 'x'), divq(4 * x**2 + 9 * x - 1, x, '4x^2+9x-1', 'x'),
                   divq(-x**2 + 5 * x + 8, x, '-x^2+5x+8', 'x')]),
    ('q4', 1, C3, [rem(2 * x**2 + 5 * x - 4, x + 3, '2x^2+5x-4', 'x+3'), rem(x**2 - 7 * x + 5, x - 2, 'x^2-7x+5', 'x-2'), rem(3 * x**2 + x + 6, x + 1, '3x^2+x+6', 'x+1'),
                   rem(x**2 + 5 * x + 6, x + 2, 'x^2+5x+6', 'x+2', note=src(48, '自我評量第 3 題 (2)')), rem(2 * x**2 - 9 * x + 4, x - 5, '2x^2-9x+4', 'x-5')]),
    ('q5', 1, C3, [divq(3 * x**2 - 10 * x + 9, x - 2, '3x^2-10x+9', 'x-2'), divq(2 * x**2 + 3 * x - 7, x + 3, '2x^2+3x-7', 'x+3'), divq(x**2 + 8 * x + 20, x + 5, 'x^2+8x+20', 'x+5'),
                   divq(x**2 + 2 * x - 7, x - 3, 'x^2+2x-7', 'x-3'), divq(4 * x**2 + x + 2, x + 1, '4x^2+x+2', 'x+1')]),
    ('q6', 1, C3, [divq(6 * x**2 + 7 * x - 2, 2 * x + 3, '6x^2+7x-2', '2x+3'), divq(4 * x**2 - 8 * x + 7, 2 * x - 1, '4x^2-8x+7', '2x-1'), divq(9 * x**2 + 3 * x - 5, 3 * x + 2, '9x^2+3x-5', '3x+2'),
                   divq(6 * x**2 + 13 * x - 9, 3 * x - 1, '6x^2+13x-9', '3x-1', note=EXAM), divq(10 * x**2 - x - 4, 5 * x + 2, '10x^2-x-4', '5x+2')]),
    ('q7', 1, C3, [divq(-6 * x**2 + 5 * x + 4, -3 * x + 1, '-6x^2+5x+4', '-3x+1'), divq(-2 * x**2 - 7 * x + 3, -x - 2, '-2x^2-7x+3', '-x-2'), divq(-4 * x**2 + 2 * x + 5, -2 * x + 3, '-4x^2+2x+5', '-2x+3'),
                   divq(-8 * x**2 + 6 * x + 8, -2 * x - 1, '-8x^2+6x+8', '-2x-1', note=EXAM), divq(-9 * x**2 + 3 * x + 7, -3 * x + 2, '-9x^2+3x+7', '-3x+2')]),
    ('q8', 2, C3, [stop(x**2 + 3 * x + 7, x + 1, 'x^2+3x+7', 'x+1'), stop(2 * x**2 - x + 5, x - 2, '2x^2-x+5', 'x-2'), stop(x**2 - 5 * x + 1, x - 4, 'x^2-5x+1', 'x-4'), stop(3 * x**2 + 8 * x + 2, x + 3, '3x^2+8x+2', 'x+3'),
                   stop(2 * x**2 + 9 * x + 6, 2 * x + 1, '2x^2+9x+6', '2x+1')]),
    ('q9', 1, C3, [first_after(4 * x**2 - 3 * x + 6, 2 * x - 1, '4x^2-3x+6', '2x-1'), first_after(3 * x**2 + 7 * x - 2, x + 2, '3x^2+7x-2', 'x+2'), first_after(6 * x**2 - x + 4, 3 * x + 1, '6x^2-x+4', '3x+1'),
                   first_after(2 * x**2 + 7 * x - 3, x + 4, '2x^2+7x-3', 'x+4'), first_after(5 * x**2 - 2 * x + 1, 5 * x + 3, '5x^2-2x+1', '5x+3')]),
    ('q10', 1, C3, [exact(x**2 - x - 12, x - 4, 'x^2-x-12', 'x-4'), exact(2 * x**2 + 7 * x + 3, 2 * x + 1, '2x^2+7x+3', '2x+1'), exact(3 * x**2 - 10 * x - 8, x - 4, '3x^2-10x-8', 'x-4'),
                    exact(x**2 + x - 5, x + 3, 'x^2+x-5', 'x+3'), exact(4 * x**2 + 4 * x + 3, 2 * x + 1, '4x^2+4x+3', '2x+1')]),
]
E_SLOTS = [
    ('q1', 0, C3, [divq(3 * x**2 + 5 * x + 2, 3 * x + 1, '3x^2+5x+2', '3x+1'), divq(2 * x**2 + 4 * x + 1, 2 * x + 1, '2x^2+4x+1', '2x+1'), divq(5 * x**2 + 3 * x - 1, 5 * x + 2, '5x^2+3x-1', '5x+2'),
                   divq(6 * x**2 + 4 * x + 1, 2 * x + 1, '6x^2+4x+1', '2x+1', note=src(49, '自我評量第 3 題 (3)')), divq(4 * x**2 - 3 * x + 2, 2 * x + 1, '4x^2-3x+2', '2x+1', note=EXAM)]),
    ('q2', 0, C3, [rem(4 * x**2 + 3 * x - 1, 4 * x + 1, '4x^2+3x-1', '4x+1'), rem(3 * x**2 + 4 * x + 1, 3 * x - 1, '3x^2+4x+1', '3x-1'), rem(x**2 + 3 * x + 2, 2 * x + 1, 'x^2+3x+2', '2x+1'),
                   rem(5 * x**2 + 6 * x - 3, 2 * x - 1, '5x^2+6x-3', '2x-1', note=EXAM), rem(3 * x**2 + x - 2, 3 * x + 2, '3x^2+x-2', '3x+2')]),
    ('q3', 0, C3, [divq(x**2 + 6 * x + 3, 2 * x + 4, 'x^2+6x+3', '2x+4'), divq(x**2 - 4 * x + 6, 3 * x - 3, 'x^2-4x+6', '3x-3'), divq(2 * x**2 + 5 * x - 1, 4 * x + 2, '2x^2+5x-1', '4x+2'),
                   divq(x**2 + 5 * x - 1, 2 * x + 2, 'x^2+5x-1', '2x+2'), divq(x**2 - 3 * x + 4, 3 * x + 3, 'x^2-3x+4', '3x+3')]),
    ('q4', 1, C3, [divq(2 * x**2 - 7, x - 2, '2x^2-7', 'x-2', True), divq(3 * x**2 + 2, x - 1, '3x^2+2', 'x-1', True), divq(5 * x**2 - 8, x + 2, '5x^2-8', 'x+2', True),
                   divq(2 * x**2 - 3, x + 1, '2x^2-3', 'x+1', True, note=f'（{GUIDE_P} p.92 109 會考第 7 題）'), divq(4 * x**2 + 5, x - 2, '4x^2+5', 'x-2', True)]),
    ('q5', 1, C3, [divq(6 * x**2 - 1, 3 * x + 2, '6x^2-1', '3x+2', True), divq(8 * x**2 + 1, 4 * x + 3, '8x^2+1', '4x+3', True), divq(4 * x**2 - 5, 4 * x + 2, '4x^2-5', '4x+2', True),
                   divq(3 * x**2 + 4, 2 * x + 1, '3x^2+4', '2x+1', True), divq(6 * x**2 + 1, 4 * x - 2, '6x^2+1', '4x-2', True)]),
    ('q6', 1, C3, [divq(4 * x**2 + 6 * x, 2 * x - 1, '4x^2+6x', '2x-1'), divq(3 * x**2 - 5 * x, x + 2, '3x^2-5x', 'x+2'), divq(6 * x**2 + x, 3 * x + 2, '6x^2+x', '3x+2'), divq(2 * x**2 - 7 * x, x - 3, '2x^2-7x', 'x-3'),
                   divq(9 * x**2 + 6 * x, 3 * x - 1, '9x^2+6x', '3x-1')]),
    ('q7', 1, C3, [first_after(5 * x**2 - 3, x + 2, '5x^2-3', 'x+2', True), first_after(2 * x**2 + 7, x - 3, '2x^2+7', 'x-3', True), first_after(4 * x**2 - 1, 2 * x + 3, '4x^2-1', '2x+3', True),
                   first_after(6 * x**2 + 5, 2 * x - 1, '6x^2+5', '2x-1', True), first_after(x**2 - 8, x + 5, 'x^2-8', 'x+5', True)]),
    ('q8', 2, C3, [rem(3 * x**2 + 2 * x + 1, 3 * x - 1, '3x^2+2x+1', '3x-1'), rem(2 * x**2 + x - 3, 2 * x - 1, '2x^2+x-3', '2x-1'), rem(4 * x**2 - 2 * x + 1, 2 * x - 3, '4x^2-2x+1', '2x-3'),
                   rem(5 * x**2 + 3 * x - 4, 5 * x - 2, '5x^2+3x-4', '5x-2'), rem(6 * x**2 - x + 3, 3 * x - 2, '6x^2-x+3', '3x-2')]),
    ('q9', 0, C3, [qconst(2 * x**2 - x + 4, 2 * x + 3, '2x^2-x+4', '2x+3'), qconst(3 * x**2 + 7 * x - 1, 3 * x - 2, '3x^2+7x-1', '3x-2'), qconst(4 * x**2 + x + 5, 4 * x + 5, '4x^2+x+5', '4x+5'),
                   qconst(4 * x**2 - 3 * x + 1, 4 * x + 1, '4x^2-3x+1', '4x+1'), qconst(2 * x**2 + 9 * x - 4, 2 * x - 3, '2x^2+9x-4', '2x-3')]),
    ('q10', 1, C3, [divq(8 * x**2 - 5, 4 * x + 2, '8x^2-5', '4x+2', True), divq(6 * x**2 + 4, 2 * x - 1, '6x^2+4', '2x-1', True), divq(9 * x**2 - 4, 3 * x + 1, '9x^2-4', '3x+1', True),
                    divq(16 * x**2 - 10, 4 * x - 1, '16x^2-10', '4x-1', True, note=src(49, '自我評量第 3 題 (4)')), divq(9 * x**2 + 5, 3 * x + 2, '9x^2+5', '3x+2', True)]),
]
F_SLOTS = [
    ('q1', 1, C3, [dividend(x + 3, 2 * x - 1, 4), dividend(x - 4, 3 * x + 2, 5), dividend(2 * x + 1, x - 5, -3), dividend(3 * x - 5, 2 * x + 4, 6, src(49, '自我評量第 4 題')),
                   dividend(x - 2, 3 * x + 4, 9, EXAM)]),
    ('q2', 1, C3, [dividend(-2 * x + 3, x + 4, -5), dividend(-x + 5, 2 * x + 1, 3), dividend(-3 * x - 1, x - 2, 4), dividend(-x + 3, x - 5, -6, EXAM), dividend(-4 * x + 1, x + 2, 3)]),
    ('q3', 2, C3, [divisor(3 * x**2 + 11 * x + 13, x + 2, 3), divisor(3 * x**2 - 5 * x + 4, x - 2, 6), divisor(4 * x**2 + 4 * x - 1, 2 * x + 3, 2), divisor(x**2 - 2 * x + 3, x + 2, 11, EXAM),
                   divisor(4 * x**2 - 4 * x + 2, 2 * x - 3, 5)]),
    ('q4', 2, C3, [divisor(3 * x**2 + x - 7, x - 1, -3), divisor(2 * x**2 + 9 * x - 7, 2 * x - 1, -2), divisor(4 * x**2 + 7 * x - 8, x + 2, -6), divisor(3 * x**2 + 10 * x - 13, 3 * x - 2, -5),
                   divisor(2 * x**2 + 3 * x - 6, x - 1, -1)]),
    ('q5', 0, C3, [verify(x**2 + 2 * x + 7, x - 1, x + 3, 10), verify(2 * x**2 - 3 * x + 4, x + 1, 2 * x - 5, 9), verify(3 * x**2 + x - 4, x - 2, 3 * x + 7, 10), verify(2 * x**2 + 7 * x + 2, x + 3, 2 * x + 1, -1),
                   verify(3 * x**2 - x + 4, x - 1, 3 * x + 2, 5)]),
    ('q6', 2, C3, [relation(6 * x**2 + x - 6, 2 * x - 1, -4), relation(4 * x**2 - 3 * x + 5, x - 1, 6), relation(-2 * x**2 + 7 * x + 1, 2 * x - 1, 4),
                   relation(3 * x**2 + 5 * x + 10, x + 2, 12, src(49, '自我評量第 5 題')), relation(6 * x**2 + 19 * x - 4, 3 * x - 1, 3)]),
    ('q7', 2, C3, [shifted(3, x + 2, 2 * x - 5), shifted(4, 2 * x - 1, x + 4, add=False), shifted(5, 3 * x + 1, x - 2), shifted(6, 2 * x + 5, 3 * x - 1, note=EXAM), shifted(2, x + 4, 3 * x - 1, add=False)]),
    ('q8', 1, C3, [dividend(3 * x, 2 * x - 5, 4), dividend(-2 * x, x + 3, -1), dividend(4 * x, 3 * x + 1, -5), dividend(5 * x, x - 3, 2), dividend(-3 * x, 2 * x + 1, 4)]),
    ('q9', 0, C3, [remdeg(2 * x + 1, x), remdeg(x - 4, 2 * x + 1), remdeg(3 * x - 2, -x + 0 * x), remdeg(x + 5, 0 * x + 7), remdeg(2 * x**2, 3 * x)]),
    ('q10', 2, C3, [claim(3 * x**2 - 4 * x + 5, x - 2, 3 * x, 2 * x + 5), claim(2 * x**2 + x + 6, x + 1, 2 * x, -x + 6), claim(4 * x**2 + 2 * x - 3, 2 * x - 1, 2 * x, 4 * x - 3),
                    claim(x**2 + 5 * x + 2, x + 3, x + 2, -4), claim(3 * x**2 + 7 * x + 1, x + 2, 3 * x + 1, -1)]),
]

# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-1-3a': {'a-recall': [[], [], []], 'a-rule': [['q1'], ['q1'], ['q1']], 'a-ex1': [['q2'], ['q3'], ['q4']], 'a-ex1-practice': [['q2'], ['q3'], ['q4']], 'a-ex2': [['q7'], ['q8']],
                'a-ex2-practice': [['q7'], ['q7'], ['q7']]},
    'g8-1-3b': {'b-recall': [['q9'], ['q8'], []], 'b-ex3': [['q2'], ['q2'], ['q2']], 'b-ex3-practice': [['q2'], ['q2'], ['q2']], 'b-formula': [[], ['q9'], ['q8']], 'b-ex4': [['q9'], ['q9'], ['q8']],
                'b-ex4-practice': [['q9'], ['q8'], ['q9']]},
    'g8-1-3c': {'c-recall': [['q9'], [], []], 'c-ex5': [['q1'], ['q2']], 'c-ex5-practice': [['q1'], ['q2']], 'c-ex6': [['q4'], ['q5']], 'c-ex6-practice': [['q4'], ['q5'], ['q4']], 'c-terms': [['q7'], ['q7']]},
    'g8-1-3d': {'d-recall': [[], [], []], 'd-steps': [['q1'], ['q1']], 'd-ex7': [['q1'], ['q1'], ['q1']], 'd-ex7-practice': [['q3'], ['q3'], ['q2']], 'd-ex8': [['q6'], ['q6'], ['q6']],
                'd-ex8-faded': [['q6'], ['q6']], 'd-ex8-practice': [['q6'], ['q6'], ['q7']]},
    'g8-1-3e': {'e-recall': [[], [], []], 'e-ex9': [['q1'], ['q2']], 'e-ex9-faded': [['q1'], ['q2']], 'e-ex9-practice': [['q1'], ['q2'], ['q3']], 'e-ex10': [['q10'], ['q10']], 'e-ex10-faded': [['q4'], ['q4']],
                'e-ex10-practice': [['q4'], ['q4'], ['q10']]},
    'g8-1-3f': {'f-recall': [[], [], []], 'f-ex11': [['q1'], ['q1']], 'f-ex11-practice': [['q2'], ['q2'], ['q2']], 'f-ex12': [['q3'], ['q3']], 'f-ex12-practice': [['q4'], ['q4'], ['q3']]},
}
ACTS = {
    'g8-1-3a': {'a-predict': ['q1'], 'a-tiles': ['q1'], 'a-rule': ['q1'], 'a-ex1': ['q2', 'q3', 'q4'], 'a-ex1-faded': ['q4'], 'a-ex1-practice': ['q2', 'q3', 'q4'], 'a-ex2': ['q7', 'q8'],
                'a-ex2-faded': ['q7'], 'a-ex2-practice': ['q7'], 'a-error': ['q6'], 'a-exit': ['q6']},
    'g8-1-3b': {'b-recall': ['q9', 'q8'], 'b-predict': ['q1'], 'b-align': ['q4'], 'b-ex3': ['q2'], 'b-ex3-faded': ['q2'], 'b-ex3-practice': ['q2'], 'b-formula': ['q9', 'q8'], 'b-ex4': ['q9', 'q8'],
                'b-ex4-faded': ['q9'], 'b-ex4-practice': ['q9', 'q8'], 'b-error': ['q7'], 'b-exit': ['q4']},
    'g8-1-3c': {'c-recall': ['q9'], 'c-ex5': ['q1', 'q2'], 'c-ex5-practice': ['q1', 'q2'], 'c-predict': ['q6'], 'c-area': ['q8'], 'c-ex6': ['q4', 'q5'], 'c-ex6-faded': ['q5'], 'c-ex6-practice': ['q4', 'q5'],
                'c-terms': ['q7'], 'c-error': ['q5'], 'c-exit': ['q4']},
    'g8-1-3d': {'d-predict': ['q8'], 'd-tiles': ['q5'], 'd-steps': ['q1'], 'd-ex7': ['q1'], 'd-ex7-practice': ['q3', 'q2'], 'd-ex8': ['q6'], 'd-ex8-faded': ['q6'], 'd-ex8-practice': ['q6', 'q7'],
                'd-error': ['q5'], 'd-exit': ['q8']},
    'g8-1-3e': {'e-predict': ['q4'], 'e-frac': ['q3'], 'e-ex9': ['q1', 'q2'], 'e-ex9-faded': ['q1', 'q2'], 'e-ex9-practice': ['q1', 'q2', 'q3'], 'e-ex10': ['q10'], 'e-ex10-faded': ['q4'],
                'e-ex10-practice': ['q4', 'q10'], 'e-error': ['q8'], 'e-exit': ['q5']},
    'g8-1-3f': {'f-predict': ['q1'], 'f-identity': ['q5'], 'f-relation': ['q5'], 'f-ex11': ['q1'], 'f-ex11-faded': ['q1'], 'f-ex11-practice': ['q2'], 'f-ex12': ['q3'], 'f-ex12-faded': ['q4'],
                'f-ex12-practice': ['q4', 'q3'], 'f-error': ['q1'], 'f-exit': ['q5']},
}
LESSONS = [
    ('g8-1-3a', '1-3(1) 單項式的乘法與一次式相乘', f'八上課本 1-3 p.34–35（例 1、例 2 與隨堂）、p.48 自我評量第 1 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 37–38 頁（會考觀測站）', A_SLOTS),
    ('g8-1-3b', '1-3(2) 直式乘法與乘法公式', f'八上課本 1-3 p.36–37（例 3、例 4 與隨堂）、p.48 自我評量第 1 題 (3)(4)；{GUIDE}；{GUIDE_P} 第 39–40 頁（會考觀測站）', B_SLOTS),
    ('g8-1-3c', '1-3(3) 周長與面積、乘除互逆', f'八上課本 1-3 p.38–39（例 5、例 6 與隨堂、直式除法的名稱）；{GUIDE}；{GUIDE_P} 第 41–42 頁（會考觀測站）', C_SLOTS),
    ('g8-1-3d', '1-3(4) 多項式的直式除法', f'八上課本 1-3 p.40–42（除法步驟、例 7、例 8 與隨堂）、p.48 自我評量第 3 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 43–45 頁（會考觀測站）', D_SLOTS),
    ('g8-1-3e', '1-3(5) 商式有分數、缺項補零', f'八上課本 1-3 p.43–44（例 9、例 10 與隨堂）、p.49 自我評量第 3 題 (3)(4)；{GUIDE}；{GUIDE_P} 第 46–47 頁（會考觀測站、109 會考第 7 題）', E_SLOTS),
    ('g8-1-3f', '1-3(6) 被除式＝除式×商式＋餘式', f'八上課本 1-3 p.45–46（例 11、例 12 與隨堂）、p.49 自我評量第 4、5 題；{GUIDE}；{GUIDE_P} 第 48–52 頁（會考觀測站）', F_SLOTS),
]


def build():
    total = 0
    for lid, title, source, slots in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        out_slots = []
        stems_all = []
        for sid, obj, content, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] + v.get('figure', '') for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            stems_all += stems
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=P5, content=content, variants=variants))
        assert len(set(stems_all)) == len(stems_all), f'{lid}：不同題位有相同的題目'
        codes = P5 + sorted({c for s in slots for c in s[2]})
        out = dict(lessonId=lid, section='8-1-3', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in P5], content=[dict(code=c, text=CODES[c][1]) for c in codes if CODES[c][0] == 'content']),
                   slots=out_slots, links=dict(activities=ACTS[lid], items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[3]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
