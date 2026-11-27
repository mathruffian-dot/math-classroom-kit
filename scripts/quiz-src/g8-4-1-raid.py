r"""4-1 因式分解法解一元二次方程式：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-1-raid.py
掛在這一節最後一堂（4-1(4)）後面，放在 g8-4-1d 的最後。
範圍：4-1(1)～(4) 全部（一元二次方程式的意義、代入檢驗、由解求係數、A×B＝0、提公因式、乘法公式、十字交乘、
右邊不是 0 先整理、重根、係數化簡、求另一解），加上先備 3-1、3-2 因式分解與七年級一元一次方程式；
不用 p.157 補給站的代換法，不用 4-2 的配方法與公式解。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：代入求值、由解求常數項、(ax＋b)(cx＋d)＝0 的解、提公因式 x、平方差與完全平方、十字交乘（係數 1）。
- shield（理解）：判斷：哪一個是一元二次方程式、哪一個數是解、哪一個有重根、A×B＝0 的意義、同除漏根、化簡後的方程式。
- ultimate（應用）：多步驟：右邊不是 0 先整理、係數化簡後解、求另一解、已知兩解求係數、解代入求值、情境列式。
- analysis（分析）：破盾題。找錯步驟（5 種錯誤 × 3 組數字，第一個錯誤分散在不同步驟，也有全對的）＋判斷＋理由。
  每一步「對不對」的定義：這一行和原方程式的解完全相同（SymPy 解出來比對），所以漏根、多根、正負號錯都會被抓到。
題庫＝四堂課後檢核題（依類型分配）＋新增換數字題、應用題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Poly, Rational, expand  # noqa: E402

from quizlib import ROOT, check_item, item_json, statement, value  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-4-1lib')
A, B, C, D = load('g8-4-1a'), load('g8-4-1b'), load('g8-4-1c'), load('g8-4-1d')
LESSON_MOD = {'g8-4-1a': A, 'g8-4-1b': B, 'g8-4-1c': C, 'g8-4-1d': D}
x, m = L.x, L.m
R = Rational
rt, eq_tex, roots, prod_tex = L.rt, L.eq_tex, L.roots, L.prod_tex

# 課後檢核依類型分配（記憶／理解／應用）；每個題位剛好出現在一類
FROM_LESSONS = {
    'g8-4-1a': {'attack': ['q2', 'q4', 'q7', 'q8'], 'shield': ['q1', 'q3', 'q5', 'q6', 'q9'], 'ultimate': ['q10']},
    'g8-4-1b': {'attack': ['q1', 'q2', 'q3'], 'shield': ['q4', 'q5', 'q7', 'q8'], 'ultimate': ['q6', 'q9', 'q10']},
    'g8-4-1c': {'attack': ['q1', 'q2', 'q3', 'q5'], 'shield': ['q4', 'q7', 'q9', 'q10'], 'ultimate': ['q6', 'q8']},
    'g8-4-1d': {'attack': ['q2'], 'shield': ['q3', 'q8'], 'ultimate': ['q1', 'q4', 'q5', 'q6', 'q7', 'q9', 'q10']},
}

_next = defaultdict(lambda: 4)


def nid(lesson, sid):
    n = _next[(lesson, sid)]
    _next[(lesson, sid)] += 1
    return f'{lesson}-{sid}-{n}'


def topic_of(lesson, sid):
    return next(s['topic'] for s in LESSON_MOD[lesson].SLOTS if s['id'] == sid)


def new(lesson, sid, item):
    return (nid(lesson, sid), topic_of(lesson, sid), item)


a, b, c, d = 'g8-4-1a', 'g8-4-1b', 'g8-4-1c', 'g8-4-1d'


# ───────── 新增：攻擊（一步完成） ─────────
def new_attack():
    it = []
    it += [new(a, 'q4', A.plug(x**2 - 2 * x + 5, 3, [20, 2, 14])), new(a, 'q4', A.plug(x**2 + 4 * x - 3, -1, [2, -8, 0])),
           new(a, 'q4', A.plug(3 * x**2 - x + 2, 2, [36, 16, 8]))]
    it += [new(a, 'q7', A.find_coef(x**2 - 6 * x + m, m, -1, [7, 5, -5], 'x^2-6x+m')),
           new(a, 'q7', A.find_coef(x**2 - 8 * x + m, m, -2, [20, 12, -12], 'x^2-8x+m')),
           new(a, 'q7', A.find_coef(2 * x**2 - x + m, m, 1, [1, -3, 3], '2x^2-x+m'))]
    it += [new(b, 'q2', B.zp_value((1, -6), (1, 9), '大', [-6, -9, 9])), new(b, 'q2', B.zp_value((5, 2), (1, -1), '小', [R(2, 5), -R(5, 2), -1])),
           new(b, 'q2', B.zp_value((2, 7), (3, -1), '大', [-R(7, 2), 3, -R(1, 3)]))]
    it += [new(b, 'q3', B.gcf_x(2 * x**2 + 16 * x, 0, 2, 1, 8, [8, -R(1, 8), 16])), new(b, 'q3', B.gcf_x(7 * x**2 - 3 * x, 0, 1, 7, -3, [-R(3, 7), R(7, 3), 3])),
           new(b, 'q3', B.gcf_x(9 * x**2 + 6 * x, 0, 3, 3, 2, [R(2, 3), -R(3, 2), -2]))]
    it += [new(c, 'q5', C.cross((1, 2), (1, -9), '大', [-2, 2, -9])), new(c, 'q5', C.cross((1, -2), (1, -9), '大', [2, -9, 11])),
           new(c, 'q5', C.cross((1, 6), (1, 4), '小', [6, 4, -4]))]
    it += [new(c, 'q3', C.perfect(1, -6, [-6, 36, 12])), new(c, 'q3', C.perfect(5, 2, [R(2, 5), -R(5, 2), -2])), new(c, 'q3', C.perfect(4, -3, [-R(3, 4), R(4, 3), 3]))]
    it += [new(c, 'q1', C.diff_sq(-1, 9, '大', [-8, 8, 9])), new(c, 'q1', C.diff_sq(5, 2, '小', [-3, 7, 3])), new(c, 'q1', C.diff_sq(-4, 1, '大', [3, -5, -3]))]
    return it


# ───────── 新增：防護罩（理解） ─────────
def new_shield():
    it = []
    it += [new(a, 'q5', A.which_root(x**2 - 7 * x + 10, [5, -5, -2, 1])), new(a, 'q5', A.which_root(x**2 - x - 30, [-5, 5, -6, 1])),
           new(a, 'q5', A.which_root(3 * x**2 + 5 * x - 2, [-2, 2, -1, 1]))]
    it += [new(a, 'q1', A.which_quadratic([('(2x-1)(x+3)=x', (2 * x - 1) * (x + 3), x), ('x(x+1)=x^2+4', x * (x + 1), x**2 + 4), ('5x-2=3', 5 * x - 2, 3), ('x^2-2x+1', x**2 - 2 * x + 1, None)],
                                          r'$(2x-1)(x+3)=x$ 展開是 $2x^2+5x-3=x$，整理成 $2x^2+4x-3=0$，是一元二次方程式。$x(x+1)=x^2+4$ 的 $x^2$ 會消去；$5x-2=3$ 是一次；$x^2-2x+1$ 沒有等號。')),
           new(a, 'q1', A.which_quadratic([('x^2=3x+28', x**2, 3 * x + 28), ('x^2+3x=x^2-5', x**2 + 3 * x, x**2 - 5), ('x^3=8', x**3, 8), ('x+y^2=4', x + L.k**2, 4)],
                                          r'$x^2=3x+28$ 整理成 $x^2-3x-28=0$，是一元二次方程式。$x^2+3x=x^2-5$ 的 $x^2$ 消去；$x^3=8$ 是三次；$x+y^2=4$ 有兩種未知數。'))]
    it += [new(b, 'q4', B.xsq(12)), new(b, 'q4', B.xsq(-3, 4)), new(b, 'q4', B.xsq(8, 5))]
    it += [new(b, 'q5', B.has_zero([5 * x**2 - 3 * x, 5 * x**2 - 3, (5 * x - 3) * (x - 1), 5 * x**2 - 3 * x + 2])),
           new(b, 'q5', B.has_zero([x**2 + 11 * x, x**2 + 11, (x + 11) * (x + 1), x**2 + 11 * x + 10]))]
    it += [new(b, 'q8', B.meaning((3, 1), (1, -4))), new(b, 'q8', B.meaning((1, -7), (2, 5)))]
    it += [new(b, 'q7', B.divide_trap('小安', 1, 10)), new(b, 'q7', B.divide_trap('小強', 3, 5))]
    it += [new(c, 'q4', C.which_double([9 * x**2 - 12 * x + 4, 9 * x**2 - 4, 9 * x**2 - 12 * x + 3, 9 * x**2 + 12 * x]))]
    it += [new(c, 'q9', C.which_has(-1, 8, [x**2 - 7 * x - 8, x**2 + 7 * x - 8, x**2 - 9 * x + 8, x**2 + 9 * x + 8])),
           new(c, 'q9', C.which_has(-R(1, 3), 5, [3 * x**2 - 14 * x - 5, 3 * x**2 + 14 * x - 5, 3 * x**2 - 16 * x + 5, 3 * x**2 + 16 * x + 5]))]
    it += [new(c, 'q7', C.tidy_first(-3, 1, 9, [x**2 - 2 * x - 3, x**2 - 2 * x + 6])), new(c, 'q7', C.tidy_first(6, -2, 5, [x**2 + 4 * x - 12, x**2 + 4 * x - 7]))]
    it += [new(d, 'q3', D.equivalent(R(1, 3) * x**2 - R(1, 2) * x - 2, 6, [2 * x**2 - 3 * x - 2, x**2 - x - 12, 2 * x**2 - 3 * x + 12])),
           new(d, 'q3', D.equivalent(6 * x**2 - 12 * x - 30, R(1, 6), [x**2 - 12 * x - 30, x**2 - 2 * x - 30, 6 * x**2 - 2 * x - 5]))]
    return it


# ───────── 新增：大招（應用） ─────────
def new_ultimate():
    it = []
    it += [new(c, 'q8', C.prod_k(3, -7, 11, '大', [18, 4, -8])), new(c, 'q8', C.prod_k(-1, 6, 44, '小', [45, 38, 10])), new(c, 'q8', C.prod_k(3, 4, 20, '小', [17, 16, 8]))]
    it += [new(c, 'q6', C.cross((2, 3), (1, -4), '小', [R(3, 2), 4, -R(2, 3)])), new(c, 'q6', C.cross((5, -1), (1, 2), '大', [5, -R(1, 5), -2])),
           new(c, 'q6', C.cross((3, 5), (2, -1), '大', [-R(1, 2), 2, -R(5, 3)]))]
    it += [new(d, 'q4', D.other_root(x**2 + 4 * x + m, 'x^2+4x+m', 3, [7, -3, 21])), new(d, 'q4', D.other_root(x**2 - 4 * x + m, 'x^2-4x+m', -5, [-9, 5, 45])),
           new(d, 'q4', D.other_root(3 * x**2 - x + m, '3x^2-x+m', -1, [-R(4, 3), 1, -4]))]
    it += [new(d, 'q1', D.scale(R(1, 3) * x**2 - x - 18, 3, '大', [-6, 6, 54], '係數有分數')), new(d, 'q1', D.scale(R(1, 2) * x**2 + R(7, 2) * x + 5, 2, '小', [5, -2, 2], '係數有分數')),
           new(d, 'q2', D.scale(4 * x**2 - 28 * x + 48, R(1, 4), '大', [3, -4, 12], '三項都是 $4$ 的倍數'))]
    it += [new(d, 'q6', D.from_roots(4, -9, 1, 'm', [-5, 36, -36])), new(d, 'q6', D.from_roots(-2, -7, 1, 'n', [-14, 9, -9]))]
    it += [new(d, 'q7', D.pick_roots(8 * x**2 - 2 * x - 15)), new(d, 'q7', D.pick_roots(15 * x**2 + 7 * x - 2))]
    it += [new(d, 'q8', D.root_value(x**2 + 4 * x - 2, x**2 + 4 * x + 3, 'a^2+4a+3', [3, 1, -5], r'a^2+4a-2=0，a^2+4a=2')),
           new(d, 'q8', D.root_value(3 * x**2 - x - 5, 6 * x**2 - 2 * x, '6a^2-2a', [5, -10, 15], r'3a^2-a-5=0，3a^2-a=5，6a^2-2a=2\times5'))]
    it += [new(b, 'q6', B.gcf_lin(2, 7, (4, 3), '大', [-R(3, 4), R(2, 7), 7])), new(b, 'q6', B.gcf_lin(6, 1, (2, 5), '小', [R(1, 6), R(5, 2), -R(1, 6)]))]
    it += [new(d, 'q5', D.find_m(x**2 + (m - 3) * x - 3 * m, 'x^2+(m-3)x-3m', 7, [7, 3, -3])),
           new(d, 'q5', D.find_m(x**2 - (m + 1) * x + m, 'x^2-(m+1)x+m', 4, [-4, 1, 5]))]
    it += [new(a, 'q10', A.word(r'一個正方形的邊長增加 $4$ 公分後，面積變成 $81$ 平方公分。設原來的邊長為 $x$ 公分，列出方程式並', (x + 4)**2, 81, 'b', [4, 81, -65], r'新的邊長是 $x+4$，$(x+4)^2=81$，展開 $x^2+8x+16=81$，')),
           new(a, 'q10', A.word(r'兩個連續正偶數的乘積是 $80$。設較小的數為 $x$，列出方程式並', x * (x + 2), 80, 'c', [80, 2, -78], r'較大的數是 $x+2$，$x(x+2)=80$，'))]
    return it


# ───────── 分析題 ─────────
def analysis(stem, options, explanation, hint, reason=None):
    return dict(kind='analysis', stem=stem, options=options, reason=reason, explanation=explanation, hint=hint)


def check_analysis(v, where):
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o[0] for o in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o[1]) for o in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
    assert v['hint'] and v['explanation']


def analysis_json(v):
    out = dict(stem=v['stem'], options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


STEP = '①②③'


def step_ok(orig, step):
    """這一行和原方程式的解是否完全相同。step：('eq', lhs, rhs) 或 ('sol', [解])。"""
    from sympy import nsimplify, solve
    want = roots(orig)
    if step[0] == 'eq':
        return sorted({nsimplify(r) for r in solve(expand(step[1] - step[2]), x)}, key=str) == sorted(want, key=str)
    return sorted(set(step[1])) == want


def S(text, spec, why, fix, fixspec):
    """一個步驟：學生看到的這一行、它的規格、說明、選項裡「應改成」的寫法與那個寫法的規格。
    這一行對的時候，fix 是一個看起來合理、其實錯的改法（誘答）；這一行錯的時候，fix 是正確的改法。"""
    return dict(text=text, spec=spec, why=why, fix=fix, fixspec=fixspec)


def step_item(name, show, orig, steps, hint, expect_first, lead=None):
    """找錯題（三個步驟＋「每一步都對」）。選項是「第幾步錯，應改成……」：
    正解＝第一個不成立的步驟＋正確的改法；每一步對不對、每個改法對不對都由 SymPy 判斷（和原方程式的解是否相同）。"""
    assert len(steps) == 3
    oks = [step_ok(orig, s['spec']) for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (show, oks)
    for i, s in enumerate(steps):
        fixed = step_ok(orig, s['fixspec'])
        # 錯的那一步：改法必須正確；對的那一步：誘答的改法必須是錯的（才不會變成兩個正解）
        assert fixed == (not oks[i]), (show, i, s['fix'])
    stem = (lead or f'{name}解 ${show}$：') + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n' + '哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對')
             + rf'。正確的解：{L.sol_tex(roots(orig))}。')
    return analysis(stem, opts, expl, hint)


def sols(rs):
    return rf'$x={rt(rs[0])}$ 或 $x={rt(rs[-1])}$'


def ftex(e):
    rs = roots(e)
    fl = [(r.q, -r.p) for r in rs]
    return L.factor_check(e, int(Poly(e, x).LC() / (fl[0][0] * fl[1][0])), *fl)


def rhs_k(name, p, q, kk, err):
    """(x＋p)(x＋q)＝k：① 展開 ② 移項 ③ 分解並寫出解。err：2＝移項沒變號；3＝解的正負號寫反；None＝全對。"""
    lhs = (x + p) * (x + q)
    orig = expand(lhs - kk)
    show = f'{L.par(1, p)}{L.par(1, q)}={kk}'
    ex = expand(lhs)
    wrong2 = expand(ex + kk)
    rs = roots(orig)
    base = wrong2 if err == 2 else orig
    br = roots(base)
    last = [-r for r in br] if err == 3 else br
    steps = [
        S(f'展開：${eq_tex(ex, kk)}$', ('eq', ex, kk), '展開正確', f'${eq_tex(ex + 2 * p * x, kk)}$', ('eq', ex + 2 * p * x, kk)),
        S(f'移項：${eq_tex(base)}$', ('eq', base, 0), rf'把 ${kk}$ 移到左邊要變號' if err == 2 else '移項合併正確',
          f'${eq_tex(orig)}$' if err == 2 else f'${eq_tex(wrong2)}$', ('eq', orig, 0) if err == 2 else ('eq', wrong2, 0)),
        S(f'${ftex(base)}=0$，{sols(last)}', ('sol', last),
          '解的正負號寫反了' if err == 3 else ('沿用第②步的錯誤' if err == 2 else '分解與兩個解都對'),
          sols(rs) if err in (2, 3) else sols([-r for r in rs]), ('sol', rs) if err in (2, 3) else ('sol', [-r for r in rs])),
    ]
    return step_item(name, show, orig, steps, '右邊是 0 了嗎？移項有沒有變號？把最後的解代回原方程式檢查。', None if err is None else err - 1)


def divide(name, p, q, l, err):
    """p·x·(l)＝q·(l)：① 移項（或同除）② 提出公因式 ③ 兩個解。err：1＝兩邊同除以 (l)；2＝提公因式後正負號錯；None＝全對。"""
    a_, b_ = l
    lhs, rhs = p * x * (a_ * x + b_), q * (a_ * x + b_)
    orig = expand(lhs - rhs)
    show = rf'{p}x{L.par(a_, b_)}={q}{L.par(a_, b_)}'
    r1, r2 = R(-b_, a_), R(q, p)
    good2 = expand((a_ * x + b_) * (p * x - q))
    bad2 = expand((a_ * x + b_) * (p * x + q))
    move = (rf'${p}x{L.par(a_, b_)}-{q}{L.par(a_, b_)}=0$', ('eq', orig, 0))
    if err == 1:
        steps = [
            S(rf'兩邊同除以 ${L.lin(a_, b_)}$：${p}x={q}$', ('sol', [r2]), rf'${L.lin(a_, b_)}$ 可能是 $0$，同除會漏掉 $x={rt(r1)}$', '移項：' + move[0], move[1]),
            S(rf'$x={rt(r2)}$', ('sol', [r2]), '沿用第①步的錯誤', rf'${L.par(a_, b_)}({p}x-{q})=0$', ('eq', good2, 0)),
            S(rf'所以方程式只有一個解 $x={rt(r2)}$', ('sol', [r2]), '漏掉一個解', sols(sorted([r1, r2])), ('sol', [r1, r2])),
        ]
    else:
        second = bad2 if err == 2 else good2
        sr = roots(second)
        steps = [
            S('移項：' + move[0], move[1], '移項正確', rf'兩邊同除以 ${L.lin(a_, b_)}$：${p}x={q}$', ('sol', [r2])),
            S(rf'${L.par(a_, b_)}({p}x{"+" if err == 2 else "-"}{q})=0$', ('eq', second, 0), '提出公因式後，第二個因式應該是 ' + rf'${p}x-{q}$' if err == 2 else '提出公因式正確',
              rf'${L.par(a_, b_)}({p}x-{q})=0$' if err == 2 else rf'${L.par(a_, b_)}({p}x+{q})=0$', ('eq', good2, 0) if err == 2 else ('eq', bad2, 0)),
            S(sols(sr), ('sol', sr), '沿用第②步的錯誤' if err == 2 else '兩個一次方程式都解對',
              sols(sorted([r1, r2])) if err == 2 else sols(sorted([-r1, r2])), ('sol', [r1, r2]) if err == 2 else ('sol', [-r1, r2])),
        ]
    return step_item(name, show, orig, steps, '兩邊同除的式子會不會是 0？提出公因式後乘回去，和移項後的式子一樣嗎？', None if err is None else err - 1)


def coef(name, e, mult, err):
    """係數有分數，同乘 mult：① 同乘 ② 分解 ③ 兩個解。err：1＝常數項忘了乘；2＝分解錯號；3＝解的正負號寫反；None＝全對。"""
    good = expand(e * mult)
    forgot = expand(good - good.coeff(x, 0) + e.coeff(x, 0))
    base = forgot if err == 1 else good
    rs = roots(good)
    br = roots(base)
    neg = expand(base.subs(x, -x))  # 分解時兩個因式的正負號放反（解變成相反數）
    f2 = neg if err == 2 else base
    r2 = roots(f2)
    last = [-r for r in r2] if err == 3 else r2
    steps = [
        S(rf'同乘以 ${mult}$：${eq_tex(base)}$', ('eq', base, 0), '常數項也要乘' if err == 1 else '每一項都乘了',
          f'${eq_tex(good)}$' if err == 1 else f'${eq_tex(forgot)}$', ('eq', good, 0) if err == 1 else ('eq', forgot, 0)),
        S(f'${ftex(f2)}=0$', ('eq', f2, 0), '因式的正負號放反了，乘開和上一行不同' if err == 2 else ('沿用第①步的錯誤（分解本身沒錯）' if err == 1 else '十字交乘正確'),
          f'${ftex(good)}=0$' if err in (1, 2) else f'${ftex(expand(good.subs(x, -x)))}=0$', ('eq', good, 0) if err in (1, 2) else ('eq', expand(good.subs(x, -x)), 0)),
        S(sols(last), ('sol', last), '解的正負號寫反了' if err == 3 else ('沿用前面的錯誤' if err in (1, 2) else '兩個解都對'),
          sols(rs) if err else sols([-r for r in rs]), ('sol', rs) if err else ('sol', [-r for r in rs])),
    ]
    return step_item(name, f'{eq_tex(e)}', e, steps, '同乘以一個數時，每一項（含常數項）都要乘；分解後乘回去檢查；最後的解代回去檢查。', None if err is None else err - 1)


def other(name, tmpl, ttex, v, err):
    """已知 x＝v 是解：① 代入求 m ② 寫出方程式並分解 ③ 另一解。err：1＝解 m 時移項沒變號；2＝分解錯號；None＝全對。"""
    from sympy import solve as _solve
    sub = expand(tmpl.subs(x, v))
    mv = _solve(sub, m)[0]
    mw = -mv if err == 1 else mv
    e = expand(tmpl.subs(m, mw))
    full = expand(tmpl.subs(m, mv))
    rs = roots(full)
    oth = [r for r in rs if r != v][0]
    e2 = expand(e.subs(x, -x)) if err == 2 else e
    r2 = roots(e2)
    shown3 = [r for r in r2 if r != v][0] if v in r2 else r2[-1]
    steps = [
        S(rf'代入 $x={rt(v)}$ 得 $m={rt(mw)}$', ('eq', e, 0), rf'代入後得 $m={rt(mv)}$' if err == 1 else '代入求 m 正確',
          rf'$m={rt(mv)}$' if err == 1 else rf'$m={rt(-mv)}$', ('eq', full, 0) if err == 1 else ('eq', expand(tmpl.subs(m, -mv)), 0)),
        S(f'方程式為 ${eq_tex(e)}$，${ftex(e2)}=0$', ('eq', e2, 0), '因式的正負號放反了，乘開和方程式不同' if err == 2 else ('沿用第①步的錯誤' if err == 1 else '分解正確'),
          f'${ftex(full)}=0$' if err else f'${ftex(expand(full.subs(x, -x)))}=0$', ('eq', full, 0) if err else ('eq', expand(full.subs(x, -x)), 0)),
        S(rf'另一解 $x={rt(shown3)}$', ('sol', sorted({v, shown3})), '沿用前面的錯誤（分解結果裡沒有已知的解，就知道前面錯了）' if err else '另一個解正確',
          rf'另一解 $x={rt(oth)}$' if err else rf'另一解 $x={rt(-oth)}$', ('sol', sorted({v, oth})) if err else ('sol', sorted({v, -oth}))),
    ]
    lead = rf'已知 $x={rt(v)}$ 為 ${ttex}=0$ 的一個解，{name}求 $m$ 與另一解：'
    return step_item(name, ttex + '=0', full, steps, '分解出來的解，一定要包含已知的那一個解。', None if err is None else err - 1, lead=lead)


def judge_xsq(k_, lead=1):
    """小明說 lead·x²＝k x 只有一個解（同除以 x）：判斷＋理由。"""
    e = lead * x**2 - k_ * x
    rs = roots(e)
    assert rs == sorted([0, R(k_, lead)])
    stem = rf'小明說：「${L.pt(lead * x**2)}={L.pt(k_ * x)}$ 兩邊同除以 $x$，得 $x={rt(R(k_, lead))}$，所以方程式只有一個解。」他說得對嗎？'
    opts = [('不對，還有另一個解', True), ('對，只有一個解', False), ('不對，方程式沒有解', False)]
    reason = [(r'$x=0$ 時不能同除以 $x$，而 $x=0$ 代入原式兩邊都是 $0$，也是解', True),
              (rf'同除以 $x$ 時要變號，另一個解是 $x={rt(-R(k_, lead))}$', False),
              ('一元二次方程式一定有兩個不同的解', False)]
    return analysis(stem, opts,
                    rf'移項：${eq_tex(e)}$，${prod_tex(1, (1, 0), (lead, -k_))}=0$，$x=0$ 或 $x={rt(R(k_, lead))}$。同除以 $x$ 會漏掉 $x=0$。注意：一元二次方程式也可能只有一個解（重根），所以「一定有兩個不同的解」不是理由。',
                    'x＝0 代入原式，等號成立嗎？', reason=reason)


# 找錯題的第一個錯誤分散在 ①②③ 與「每一步都對」；每一類都有一題從第②步開始錯（審核意見 10）
ANALYSIS = [
    (b, 'q7', '找錯：提公因式解方程式', [divide('小明', 3, 4, (2, 1), 1), divide('小明', 2, 5, (3, -2), 2), divide('小明', 4, 3, (5, 2), None)]),
    (c, 'q10', '找錯：(x＋p)(x＋q)＝k 的解法', [rhs_k('小華', 2, 7, 6, 2), rhs_k('小華', 4, 5, 42, 3), rhs_k('小華', -7, 2, 22, None)]),
    (d, 'q1', '找錯：係數有分數的方程式', [coef('小美', R(1, 2) * x**2 - x - 24, 2, 1), coef('小美', R(1, 3) * x**2 + R(2, 3) * x - 21, 3, 2),
                                    coef('小美', R(1, 4) * x**2 + x - 8, 4, None)]),
    (d, 'q4', '找錯：已知一解求另一解', [other('小安', x**2 + m * x - 110, 'x^2+mx-110', 10, 1), other('小安', x**2 + m * x - 24, 'x^2+mx-24', 12, None),
                                  other('小安', x**2 + m * x - 16, 'x^2+mx-16', 2, 2)]),
    (b, 'q4', '判斷＋理由：小明的說法', [judge_xsq(13), judge_xsq(-5), judge_xsq(9, 2)]),
]


def main():
    pools = {'attack': [], 'shield': [], 'ultimate': [], 'analysis': []}
    used = {}
    for lesson, kinds in FROM_LESSONS.items():
        slots = {s['id']: s for s in LESSON_MOD[lesson].SLOTS}
        for kind, ids in kinds.items():
            for sid in ids:
                assert (lesson, sid) not in used, f'{lesson}-{sid} 分配到兩類'
                used[(lesson, sid)] = kind
                s = slots[sid]
                for k, v in enumerate(s['variants'], 1):
                    where = f'{lesson}-{sid}-{k}'
                    check_item(v, where)
                    pools[kind].append(dict(id=where, topic=s['topic'], **item_json(v)))
        assert len(kinds['attack'] + kinds['shield'] + kinds['ultimate']) == len(slots) == 10, f'{lesson}：每個題位都要分配'
    for lesson in FROM_LESSONS:
        bank = json.loads((ROOT / 'content/quizzes' / f'{lesson}.json').read_text(encoding='utf8'))
        for s in bank['slots']:
            for k, v in enumerate(s['variants'], 1):
                mine = next((it for p in pools.values() for it in p if it['id'] == f"{lesson}-{s['id']}-{k}"), None)
                assert mine, f"{lesson}-{s['id']}-{k} 沒有放進魔王戰"
                assert {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 的題目不一樣（先重跑課後檢核產生器）"

    for kind, items in (('attack', new_attack()), ('shield', new_shield()), ('ultimate', new_ultimate())):
        for qid, topic, v in items:
            check_item(v, qid)
            pools[kind].append(dict(id=qid, topic=topic, **item_json(v)))

    for lesson, sid, topic, items in ANALYSIS:
        for v in items:
            qid = nid(lesson, sid)
            check_analysis(v, qid)
            pools['analysis'].append(dict(id=qid, topic=topic, **analysis_json(v)))

    ids = [it['id'] for p in pools.values() for it in p]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    stems = [it['stem'] for p in pools.values() for it in p]
    generic = ('下列哪一個是一元二次方程式', '下列敘述何者正確', '下列哪一個方程式一定有一個解是', '下列哪一個方程式的兩個解相等')
    near = {s for s in stems if stems.count(s) > 1 and not s.startswith(generic)}
    assert not near, f'題幹重複：{list(near)[:3]}'
    keys = [(it['stem'], tuple(sorted(it['options']))) for p in pools.values() for it in p]
    assert len(keys) == len(set(keys)), '有完全相同的題目'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4

    out = dict(
        hostLesson='g8-4-1d',
        title='4-1 因式分解法解一元二次方程式：魔王戰',
        section='4-1',
        source='八年級 4-1(1)～(4) 課後檢核題（依類型分配）＋新增換數字題、綜合應用題與分析題（自編）；範圍含 3-1、3-2 因式分解；答案已用 SymPy 核算',
        pools=pools,
    )
    path = ROOT / 'content/raids' / 'g8-4-1d.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 4-1 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
