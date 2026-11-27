r"""1-2 多項式的加減：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-2-raid.py
掛在這一節最後一堂（1-2(4)）後面，放在 g8-1-2d 的最後。
範圍：1-2(1)～(4) 全部（多項式的意義、項與係數、次數、升冪降冪、同類項、加法、減法、加減混合、由和求另一式），
加上先備七年級式子的運算；不用 1-3 多項式的乘除。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：普通攻擊。一步就能完成：讀出係數、常數項、次數、排列後第幾項、合併一組同類項、去括號。
- shield（理解）：防護罩。判斷是不是多項式、省略寫法、瓷磚面積、常數多項式／一次多項式、降冪升冪的寫法、同類項、直式對齊、和與差的次數、哪一個算對。
- ultimate（應用）：大招。多步驟的加減（缺項、三個多項式）、由和求另一式、B−A、周長、常數多項式求參數。
- analysis（分析）：破盾題。找錯步驟（加法、減法、次數、直式 × 3 組數字，第一個錯誤分散在不同步驟，也有全對的）、
  判斷＋理由（A−B 與 B−A）、反推缺少的係數。
題庫＝四堂課後檢核題（依類型分配）＋新增的換數字題、應用題與分析題。
題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編），學習紀錄直接對到回家作業的題型。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from fac import npick  # noqa: E402
from quizlib import ROOT, check_item, item_json, value  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-1-2lib')
A, B, C, D = load('g8-1-2a'), load('g8-1-2b'), load('g8-1-2c'), load('g8-1-2d')
LESSON_MOD = {'g8-1-2a': A, 'g8-1-2b': B, 'g8-1-2c': C, 'g8-1-2d': D}
x, T, Q, pl, E = L.x, L.T, L.Q, L.pl, L.E

# 課後檢核依類型分配（記憶／理解／應用）；每個題位剛好出現在一類
FROM_LESSONS = {
    'g8-1-2a': {'attack': ['q3', 'q4', 'q5', 'q6'], 'shield': ['q1', 'q2', 'q7', 'q8', 'q9'], 'ultimate': ['q10']},
    'g8-1-2b': {'attack': ['q1', 'q7'], 'shield': ['q3', 'q4', 'q5', 'q6', 'q8', 'q9'], 'ultimate': ['q2', 'q10']},
    'g8-1-2c': {'attack': ['q1'], 'shield': ['q2', 'q5', 'q7', 'q10'], 'ultimate': ['q3', 'q4', 'q6', 'q8', 'q9']},
    'g8-1-2d': {'attack': ['q1'], 'shield': ['q8', 'q10'], 'ultimate': ['q2', 'q3', 'q4', 'q5', 'q6', 'q7', 'q9']},
}

_next = defaultdict(lambda: 4)


def nid(lesson, sid):
    n = _next[(lesson, sid)]
    _next[(lesson, sid)] += 1
    return f'{lesson}-{sid}-{n}'


def topic_of(lesson, sid):
    return next(s['topic'] for s in LESSON_MOD[lesson].SLOTS if s['id'] == sid)


def new(lesson, sid, item, topic=None):
    return (nid(lesson, sid), topic or topic_of(lesson, sid), item)


a_, b_, c_, d_ = 'g8-1-2a', 'g8-1-2b', 'g8-1-2c', 'g8-1-2d'


# ───────── 新增：攻擊（一步完成） ─────────
def new_attack():
    it = []
    it += [new(a_, 'q3', A.coef_q(*t)) for t in [('2x+9x^2-1', 2, [2, -1, 1, 11]), ('-7x^2+x', 2, [7, 1, 0, -6]), ('3-4x^2+6x', 2, [4, 3, 6, -1])]]
    it += [new(a_, 'q4', A.coef_q(*t)) for t in [('4x^2+x+8', 1, [0, 4, 8, -1]), ('-x-3x^2+2', 1, [1, -3, 0, 2]), ('6x^2-5x', 1, [5, 6, 0, 1])]]
    it += [new(a_, 'q5', A.coef_q(*t)) for t in [('3x^2+7x-2', 0, [2, 3, 7, 0]), ('-5+x-x^2', 0, [5, 1, -1, 0]), ('8x-x^2+11', 0, [-11, 8, -1, 0])]]
    it += [new(a_, 'q6', A.coef_q(*t)) for t in [('4x^2+9', 1, [4, 9, 1, -9]), ('2x^2+3x', 0, [3, 2, 1, -3]), ('-x^2-5', 1, [-1, -5, 1, 5])]]
    it += [new(b_, 'q1', B.degree_q(*t)) for t in [('5x^2-x^3', [2, 5, 1, 0]), ('6x+1', [6, 0, 2, 3]), ('2-x^2+5x', [3, 0, 1, 4])]]
    it += [new(b_, 'q7', B.nth_q(*t)) for t in [('x^2-6+4x^3-x', 'desc', 2, [-6, 4, -1, 6]), ('3x-2x^2+7-x^3', 'asc', 2, [-2, 7, -1, 2]), ('-5x^2+2x^3-x+8', 'desc', 4, [2, -1, -5, -8])]]
    it += [new(c_, 'q1', C.merge_q(*t)) for t in [('6x-2x^2+x^2-3x', 2, [3, -3, 1, 2]), ('5x^3-x+x^3+3', 3, [5, 4, 1, 6]), ('3x^2-7+x-2', 0, [-5, 5, 9, 2])]]
    it += [new(d_, 'q1', D.neg_q(*t)) for t in [('2x^2+7x-3', [T('-2x^2+7x-3'), T('2x^2-7x+3'), T('-2x^2-7x-3')]),
                                                ('-4x^2-x+1', [T('-4x^2+x-1'), T('4x^2-x+1'), T('4x^2+x+1')]),
                                                ('x^2-3x-8', [T('-x^2-3x-8'), T('-x^2+3x-8'), T('x^2+3x+8')])]]
    return it


# ───────── 新增：防護罩（理解） ─────────
def new_shield():
    it = []
    it += [new(a_, 'q1', A.which_poly([('5x-\\dfrac{x^2}{6}', '5*x-x**2/6'), ('\\dfrac{3}{x}-x', '3/x-x'), ('|4-x|', 'Abs(4-x)'), ('\\dfrac{2}{x+5}', '2/(x+5)')])),
           new(a_, 'q1', A.which_poly([('\\dfrac{8}{x}', '8/x'), ('x^2+\\dfrac{2}{3}', 'x**2+2/3'), ('|3x|-1', 'Abs(3*x)-1'), ('\\dfrac{x}{x-1}', 'x/(x-1)')]))]
    it += [new(a_, 'q7', A.omit_q([('-1x^2+3x+0', '-x^2+3x'), ('2x^2+0x-1', '2x^2-x'), ('1x^2+5x-2', '1+5x-2'), ('4x^2-1x+0', '4x^2+x')]))]
    it += [new(a_, 'q9', A.tiles_q(4, 3, 1, [3 * x**2 + 4 * x + 1, 4 * x**2 + 4, 8 * x**2])), new(a_, 'q9', A.tiles_q(2, 6, 5, [6 * x**2 + 2 * x + 5, 2 * x**2 + 11, 8 * x + 5]))]
    it += [new(b_, 'q3', B.kind_q('下列哪一個是常數多項式？', [('-15', '-15'), ('-15x', '-15*x'), ('x-15', 'x-15'), ('15x^2', '15*x**2')], B.is_const, '只有常數項，是常數多項式（零次多項式）。'))]
    it += [new(b_, 'q5', B.arrange_q('5x^2-x^3+2-4x', 'desc', [T('x^3+5x^2-4x+2'), T('2-4x+5x^2-x^3'), T('-x^3+5x^2+2-4x')])),
           new(b_, 'q5', B.arrange_q('-6x+3x^3+1-2x^2', 'desc', [T('3x^3+2x^2-6x+1'), T('1-6x-2x^2+3x^3'), T('3x^3-6x-2x^2+1')]))]
    it += [new(b_, 'q6', B.arrange_q('x^3-8x+3x^2-5', 'asc', [T('5-8x+3x^2+x^3'), T('x^3+3x^2-8x-5'), T('-5+3x^2-8x+x^3')]))]
    it += [new(b_, 'q8', B.like_q('7x', '7*x', [('-2x', '-2*x'), ('7x^2', '7*x**2'), ('7', '7'), ('x^3', 'x**3')])),
           new(b_, 'q8', B.like_q('-x^3', '-x**3', [('\\dfrac{2}{5}x^3', '2*x**3/5'), ('-x^2', '-x**2'), ('-3x', '-3*x'), ('3', '3')]))]
    it += [new(c_, 'q5', C.align_q('4x^3-x+2', '-x^2+3x-6', '上', [T('4x^3-x+2'), T('4x^3-x^2+2'), T('2-x+4x^3')])),
           new(c_, 'q5', C.align_q('x^3+2x^2-7', '3x^3-5x+4', '下', [T('3x^3-5x+4'), T('3x^3-5x^2+4'), T('4-5x+3x^3')]))]
    it += [new(c_, 'q10', C.sum_degree('(2x^3-x+1)+(-2x^3+x^2)', [3, 6, 1, 0])), new(c_, 'q10', C.sum_degree('(x^2-5x)+(-x^2+5x+3)', [2, 1, 4, 3]))]
    it += [new(d_, 'q8', D.which_right([('(3x^2+2x-1)-(x^2-x+4)', '2x^2+3x-5'), ('(3x^2+2x-1)-(x^2-x+4)', '2x^2+x+3'), ('(x^2-4)-(x+2)', 'x^2-x-2'), ('(5x-3)-(2x^2-3)', '-2x^2+5x-6')])),
           new(d_, 'q8', D.which_right([('(6x^2-x)-(2x^2+3x-5)', '4x^2-4x+5'), ('(6x^2-x)-(2x^2+3x-5)', '4x^2+2x-5'), ('(x^2+1)-(x^2-1)', '0'), ('(2x^3+x)-(x^3+x)', 'x^3+2x')]))]
    it += [new(d_, 'q10', D.diff_degree('(x^3+2x)-(x^3-x^2+1)', [3, 0, 1, 6])), new(d_, 'q10', D.diff_degree('(4x^2-3x+2)-(4x^2+x)', [2, 0, 4, 3]))]
    return it


# ───────── 新增：大招（應用） ─────────
def perimeter_q(sides, d, wrongs, shape='繩子'):
    """長度相加的情境。三段繩子接成一條（不必構成三角形）；長方形是兩組對邊。x＞1 時每一段都是正的（SymPy 核對）。"""
    ts = [T(s) for s in sides]
    from sympy import Symbol
    t_ = Symbol('t', positive=True)
    for t in ts:  # x＝1＋t（t＞0）代入後展開，係數全部非負且常數項為正 → x＞1 時一定是正的
        e = L.expand(E(t).subs(x, 1 + t_))
        cs = L.Poly(e, t_).all_coeffs()
        assert all(c >= 0 for c in cs) and e.subs(t_, 0) > 0, (sides, t)
    ops = [('+', t) for t in ts]
    r = L.ops_expr(ops)
    v = L.coef(r, d)
    listing = '、'.join(f'${pl(t)}$' for t in ts)
    if shape == '長方形':
        stem = f'一個長方形的四邊長依序是 {listing}（$x>1$）。周長寫成多項式，{C.NAME[d]}是多少？'
        expl = f'周長是四邊的和：{L.chain_tex(ops)}，{C.NAME[d]}是 ${v}$。'
    else:
        stem = f'三段繩子的長依序是 {listing}（$x>1$，每一段都是正的），把它們接成一條、不重疊。總長寫成多項式，{C.NAME[d]}是多少？'
        expl = f'總長是三段的和：{L.chain_tex(ops)}，{C.NAME[d]}是 ${v}$。'
    return value(stem, v, npick(int(v), wrongs), expl)


def new_ultimate():
    it = []
    it += [new(b_, 'q2', B.degree_q('-3x^3+x-1+3x^3+2x^2', [3, 1, 0, 5], simplify=True)), new(b_, 'q2', B.degree_q('5x-x^2+x^2+2', [2, 0, 5, 3], simplify=True))]
    it += [new(b_, 'q10', B.const_param_q(5, -2, 4, 'a+b', lambda a, b: a + b, [3, 7, -7, 4])), new(b_, 'q10', B.const_param_q(-4, 1, -9, 'a-b', lambda a, b: a - b, [3, -5, 4, 9]))]
    it += [new(c_, 'q3', C.sum_coef('(-x^2+6x-3)+(4x^2-2x+8)', 1, [8, -4, 4, 3])), new(c_, 'q3', C.sum_coef('(5x^2-3x+2)+(-2x^2-5x+7)', 2, [7, -3, 2, -8]))]
    it += [new(c_, 'q4', C.sum_choice('(3x^3-x+2)+(2x^2+5x-9)', [5 * x**3 + 4 * x - 7, 3 * x**3 + 2 * x**2 - 6 * x - 7, 5 * x**2 + 4 * x - 7], missing=True)),
           new(c_, 'q4', C.sum_choice('(-x^3+4x^2)+(2x^3-3x+5)', [x**3 + x**2 + 5, x**3 + 4 * x**2 + 3 * x + 5, 3 * x**3 + 4 * x**2 - 3 * x + 5], missing=True))]
    it += [new(c_, 'q8', perimeter_q(['x^2+2', '2x+5', 'x^2-x+4'], 2, [1, 4, 3, 0]), '周長寫成多項式'),
           new(c_, 'q8', perimeter_q(['3x-1', 'x^2+4x', '2x^2-x+8'], 1, [5, 7, 3, 2]), '周長寫成多項式'),
           new(c_, 'q8', perimeter_q(['2x+1', 'x+6', '2x+1', 'x+6'], 0, [7, 12, 10, 3], shape='長方形'), '周長寫成多項式')]
    it += [new(c_, 'q9', C.tiles_sum([4, 2, 3], [1, 3, 6], 0, [3, 6, 18, 5])), new(c_, 'q9', C.tiles_sum([2, 7, 1], [3, 1, 2], 1, [7, 9, 3, 5]))]
    it += [new(d_, 'q2', D.ops_choice('(7x^2-2x+5)-(3x^2+4x-1)', [4 * x**2 + 2 * x + 6, 4 * x**2 - 6 * x + 4, 10 * x**2 - 6 * x + 6])),
           new(d_, 'q2', D.ops_choice('(-x^2+x+6)-(2x^2-5x+4)', [-3 * x**2 - 4 * x + 2, -3 * x**2 + 6 * x + 10, x**2 + 6 * x + 2]))]
    it += [new(d_, 'q3', D.ops_coef('(2x^2+5x-4)-(6x^2-x+3)', 1, [4, -6, 6, 5])), new(d_, 'q3', D.ops_coef('(-3x^2-x+8)-(-x^2+2x-2)', 0, [6, 10, -10, -6]))]
    it += [new(d_, 'q6', D.ops_coef(*t)) for t in [('(3x^2-1)-(2x^2+x)+(x-4)', 0, [-3, 5, 3, -4]), ('(x^2+4x)+(2x-3)-(4x^2-x+2)', 1, [5, 6, -7, 3]),
                                                   ('(5x^2-2x)-(x^2+3)-(2x^2-x+1)', 2, [8, 6, 4, -2])]]
    it += [new(d_, 'q7', D.inverse_q(*t)) for t in [('4x^2-x+2', '6x^2+3x-1', 1, [2, 4, -4, 3]), ('x^2+5x-3', '-2x^2+x+4', 0, [1, -7, -1, 4]),
                                                    ('-2x^2+3x+7', '3x^2-x+1', 2, [1, -5, 3, 5])]]
    it += [new(d_, 'q9', D.ba_coef('2x^2+6x-1', '5x^2-x+3', 1, [5, 7, -5, 6])), new(d_, 'q9', D.ba_coef('-3x^2+x+5', 'x^2-2x+9', 0, [-4, 14, -14, 9]))]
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


def step_item(name, what, steps, expect_first, hint, right_answer):
    """找錯題（三個步驟＋「每一步都對」）。steps＝[dict(text, ok, fix, fix_ok, why)]：
    ok＝這一行是否成立、fix＝選項裡的改法、fix_ok＝改法是否正確，都由呼叫端用 SymPy 算出。
    錯的第一步：改法必須正確；其他步：選項裡的改法必須是錯的（才不會出現兩個正解）。選項是「從第幾步開始錯，應改成……」。"""
    oks = [s['ok'] for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (what, oks)
    for i, s in enumerate(steps):
        if i == first:
            assert s['fix_ok'], (what, i, s['fix'])
        else:
            assert not s['fix_ok'], (what, i, s['fix'])
        assert s['fix'] != s['text'].replace('化簡：', ''), ('改法和同學原本的那一行一樣', what, i, s['fix'])
    stem = f'{name}{what}：' + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n' + '哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    def say(i, s):
        if first is None or i < first:
            return f'{STEP[i]} 對：{s["why"]}'
        if i == first:
            return f'{STEP[i]} 錯：{s["why"]}'
        if s.get('indep') and s['ok']:  # 直式的上下兩列互不影響
            return f'{STEP[i]} 對：{s["why"]}'
        return f'{STEP[i]} 沿用第{STEP[first]}步的錯誤'
    expl = '；'.join(say(i, s) for i, s in enumerate(steps)) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對') + f'。正確的結果：{right_answer}。')
    return analysis(stem, opts, expl, hint)


def eq0(tex_a, e):
    return L.same(L.parse_tex(tex_a), e)


def horiz_steps(name, s, err):
    """加法或減法的橫式：① 去括號 ② 同類項放在一起 ③ 合併。err：1、2、3＝第幾步開始錯，None＝全對。
    錯法：① 括號前是 − 只變第一項（減法）或把第二個括號的第一項變號（加法）；② 搬動時掉了一個負號；③ 常數項算錯。"""
    ops = Q(s)
    truth = L.ops_expr(ops)
    good = L.open_terms(ops)
    sub = ops[1][0] == '-'
    # ① 去括號
    if err == 1:
        if sub:
            bad = [t for t in ops[0][1]] + [(-ops[1][1][0][0], ops[1][1][0][1])] + list(ops[1][1][1:])
        else:
            bad = [t for t in ops[0][1]] + [(-ops[1][1][0][0], ops[1][1][0][1])] + list(ops[1][1][1:])
        l1 = bad
    else:
        l1 = good
    # ② 同類項放在一起（沿用第①行的項）
    l2_terms = list(l1)
    if err == 2:
        # 搬動時把一次項的某一個負號弄丟
        k = next(i for i, (c, d) in enumerate(l2_terms) if d == 1 and c < 0)
        l2_terms[k] = (-l2_terms[k][0], 1)
    g2 = L.group_tex(l2_terms)
    # ③ 合併
    comb = L.combine(l2_terms)
    if err == 3:
        comb = [(c + (2 if d == 0 else 0), d) for c, d in comb]
        if not any(d == 0 for _, d in comb):
            comb = comb + [(2, 0)]
    oks = [L.same(E(l1), truth), L.same(E(l2_terms), truth), L.same(E(comb), truth)]
    # 每一步的「改法」：錯的那一步給正確的行；其他步給一個錯誤的改法
    t1, t2, t3 = '$=' + pl(l1) + '$', '$=' + g2 + '$', '$=' + pl(comb) + '$'
    right1, right2, right3 = '$=' + pl(good) + '$', '$=' + L.group_tex(good) + '$', '$=' + L.pt(truth) + '$'
    wrong1 = '$=' + pl([(-c, d) for c, d in good[:1]] + good[1:]) + '$'
    wrong2 = '$=' + L.group_tex([(-c, d) if d == 0 else (c, d) for c, d in good]) + '$'
    wrong3 = next(w for w in ('$=' + L.pt(truth + k * x) + '$' for k in (2, -2, 4)) if w != t3)  # 錯的改法不能和同學原本寫的一樣
    fixes = [right1 if err == 1 else wrong1, right2 if err == 2 else wrong2, right3 if err == 3 else wrong3]
    assert all(f != t for f, t in zip(fixes, [t1, t2, t3])), ('改法和原本的那一行一樣', s)
    whys = [
        '括號前是 −，括號內每一項都要變號' if (err == 1 and sub) else ('括號前是 ＋，括號內的項照抄，不變號' if err == 1 else '去括號正確'),
        '搬動時一次項的負號不見了' if err == 2 else '同類項放在一起，每一項的正負號都沒變',
        '常數項算錯了' if err == 3 else '每一組同類項的係數都算對',
    ]
    steps = []
    for i, (t, ok, fx, why) in enumerate(zip([t1, t2, t3], oks, fixes, whys)):
        steps.append(dict(text=t, ok=ok, fix=fx, fix_ok=eq0(fx, truth) and (i != 0 or True), why=why))
    # 改法對不對：錯的那一步，改法要和原式相等；其他步的改法要和原式不相等
    for i, st in enumerate(steps):
        st['fix_ok'] = eq0(st['fix'], truth)
    what = f'計算 ${L.ops_tex(ops)}$'
    item = step_item(name, what, steps, None if err is None else err - 1,
                     '把每一行展開或代一個數（例如 x＝1）檢查，看哪一行開始和原式不相等。', f'${L.ops_tex(ops)}={L.pt(truth)}$')
    return item


def degree_steps(name, s, err):
    """判斷次數：① 合併同類項 ② 找出最高次項 ③ 寫出次數。err：1、2、3 或 None。"""
    terms = T(s)
    e = L.expand(E(terms))
    dd = L.deg(e)
    lead = (L.coef(e, dd), dd)
    if err == 1:
        # 把相消的兩項加成兩倍（例如 2x³−2x³ 寫成 4x³）
        k = next(dk for dk in sorted({d for _, d in terms}, reverse=True) if L.coef(e, dk) == 0)
        cs = [c for c, d in terms if d == k]
        l1 = L.combine([(c, d) for c, d in terms if d != k] + [(sum(abs(v) for v in cs), k)])
    else:
        l1 = L.combine(terms)
    l1e = E(l1)
    ldeg = L.deg(l1e)
    if err == 2:
        lt = (L.coef(l1e, ldeg - 1) or 1, ldeg - 1)
    else:
        lt = (L.coef(l1e, ldeg), ldeg)
    stated = lt[1] + (1 if err == 3 else 0)
    t1 = f'化簡：${pl(terms)}={pl(l1)}$'
    t2 = f'最高次項是 ${L.tt(lt[0], lt[1], True)}$'
    t3 = f'是 ${stated}$ 次多項式'
    ok1 = L.same(l1e, e)
    ok2 = ok1 and lt == lead
    ok3 = ok2 and stated == dd
    # 只看「第一個不成立的步驟」：第②、③步是在前一步正確時才判斷
    oks = [ok1, ok2 if ok1 else True, ok3 if (ok1 and ok2) else True]
    fixes_right = [f'${pl(terms)}={L.pt(e)}$', f'最高次項是 ${L.tt(lead[0], lead[1], True)}$', f'是 ${dd}$ 次多項式']
    wrong_deg = next(k for k in (dd + 1, dd - 1, dd + 2) if k >= 0 and k != stated)  # 錯的改法不能和同學原本寫的一樣
    fixes_wrong = [f'${pl(terms)}={L.pt(e + x**(dd + 1))}$', f'最高次項是 ${L.tt(1, dd + 1, True)}$', f'是 ${wrong_deg}$ 次多項式']
    steps = []
    for i in range(3):
        is_err = (err == i + 1)
        fx = fixes_right[i] if is_err else fixes_wrong[i]
        fx_ok = [L.same(L.parse_tex(fx.split('=')[-1]), e) if i == 0 else None, fx == fixes_right[1], fx == fixes_right[2]][i]
        steps.append(dict(text=[t1, t2, t3][i], ok=oks[i], fix=fx, fix_ok=bool(fx_ok),
                          why=[('合併時相消的兩項算錯了' if err == 1 else '合併同類項正確'),
                               ('最高次項要找次數最高、係數不為 0 的項' if err == 2 else '最高次項正確'),
                               ('次數就是最高次項的次數' if err == 3 else '次數正確')][i]))
    return step_item(name, f'判斷 ${pl(terms)}$ 是幾次多項式', steps, None if err is None else err - 1,
                     '先化簡，再看係數不為 0 的最高次項；每一步都要和前一步一致。', f'${pl(terms)}={L.pt(e)}$，是 ${dd}$ 次多項式')


def vertical_steps(name, top, bottom, op, err):
    """直式：① 上列（降冪、補 0）② 下列（降冪、補 0）③ 結果列。err：1、2、3 或 None。"""
    At, Bt = T(top), T(bottom)
    ops = [('+', At), (op, Bt)]
    truth = L.ops_expr(ops)
    maxd = max(d for _, t in ops for _, d in t)
    full = lambda ts: [(L.coef(E(ts), d), d) for d in range(maxd, -1, -1)]  # noqa: E731
    fa, fb = full(At), full(Bt)

    def shift(ts):
        """沒有補 0：係數往左擠（把缺的那一欄的係數放錯欄）。"""
        cs = [c for c, _ in ts if c != 0]
        cs = cs + [0] * (maxd + 1 - len(cs))
        return [(c, maxd - i) for i, c in enumerate(cs)]
    ra = shift(fa) if err == 1 else fa
    rb = shift(fb) if err == 2 else fb
    sign = -1 if op == '-' else 1
    res = [(ca + sign * cb, d) for (ca, d), (cb, _) in zip(ra, rb)]
    if err == 3:
        res = [(c if d != 1 else c + 2, d) for c, d in res]
    def row(ts):
        return pl(ts)
    t1, t2 = f'上列：${row(ra)}$', f'下列：${row(rb)}$'
    t3 = f'結果：${L.pt(E(res))}$'
    ok1 = L.same(E(ra), E(At))
    ok2 = L.same(E(rb), E(Bt))
    ok3 = L.same(E(res), truth) if ok1 and ok2 else True
    rights = [f'上列：${row(fa)}$', f'下列：${row(fb)}$', f'結果：${L.pt(truth)}$']
    wrongs = [f'上列：${row(shift(fa))}$', f'下列：${row(shift(fb))}$', next(w for w in (f'結果：${L.pt(truth + k * x)}$' for k in (2, -2, 4)) if w != t3)]
    assert rights[0] != wrongs[0] and rights[1] != wrongs[1], '這一題的上下列都不缺項，沒辦法出「沒補 0」的錯'
    steps = []
    for i in range(3):
        is_err = (err == i + 1)
        fx = rights[i] if is_err else wrongs[i]
        fx_ok = fx == rights[i]
        steps.append(dict(text=[t1, t2, t3][i], ok=[ok1, ok2, ok3][i], fix=fx, fix_ok=fx_ok, indep=i < 2,
                          why=[('上列缺項沒有補 0，係數放錯欄' if err == 1 else '上列依降冪排列、缺項補 0'),
                               ('下列缺項沒有補 0，係數放錯欄' if err == 2 else '下列依降冪排列、缺項補 0'),
                               ('一次項那一欄算錯了' if err == 3 else ('每一欄的係數都算對' if ok1 and ok2 else '沿用前面對錯的欄位'))][i]))
    opname = '加' if op == '+' else '減'
    return step_item(name, f'用直式計算 ${L.ops_tex(ops)}$（每一列都寫成 $x^{maxd}$ 到常數項）', steps, None if err is None else err - 1,
                     f'每一欄都要是同類項：檢查上下兩列是不是都依降冪排列、缺項補 0，再逐欄{opname}。', f'${L.ops_tex(ops)}={L.pt(truth)}$')


def judge_swap(a, b, alt=False):
    """小明：(A)−(B) 和 (B)−(A) 的結果一樣。判斷＋理由。"""
    At, Bt = T(a), T(b)
    d1, d2 = L.expand(E(At) - E(Bt)), L.expand(E(Bt) - E(At))
    same_ = L.same(d1, d2)
    opts = [('不一樣', not same_), ('一樣', same_), ('要看 $x$ 是多少才知道', False)]
    opts.sort(key=lambda o: not o[1])
    if same_:
        # A、B 整理後是同一個多項式：兩個結果都是 0（理由選項不放「係數互為相反數」，避免 0 與 −0 也算成立）
        reason = [
            ('$A$ 和 $B$ 整理後是同一個多項式，兩個結果都是 $0$', L.same(E(At), E(Bt))),
            ('減法和加法一樣可以交換前後順序', False),
            ('兩個結果只有常數項不一樣', False),
        ]
        expl = f'$A$ 依降冪排列是 ${L.pt(E(At))}$，和 $B$ 相同，所以 $A-B=0$、$B-A=0$，這一次真的一樣。但這是因為 $A$、$B$ 相同，一般來說減法不能交換前後順序。'
    elif alt:
        # 另一組理由文字（同一場不會遇到同樣的理由選項）；真假仍由 SymPy 判斷
        reason = [
            ('$B-A$ 等於 $-(A-B)$，而 $A-B$ 不是 $0$', L.same(d2, -d1) and d1 != 0),
            ('兩式的二次項係數不同，所以只有二次項不一樣', all(L.coef(d1, k) == L.coef(d2, k) for k in (0, 1, 3)) and L.coef(d1, 2) != L.coef(d2, 2)),
            ('減法可以交換前後順序，只是正負號會亂掉', False),
        ]
        expl = f'$A-B={L.pt(d1)}$，$B-A={L.pt(d2)}$：$B-A=-(A-B)$，而 $A-B$ 不是 $0$，所以兩個結果不一樣。'
    else:
        reason = [
            ('兩個結果的每一項係數都互為相反數', L.same(d1, -d2)),
            ('減法和加法一樣可以交換前後順序', False),
            ('只有常數項不一樣，其他項都相同', all(L.coef(d1, k) == L.coef(d2, k) for k in (1, 2, 3)) and L.coef(d1, 0) != L.coef(d2, 0)),
        ]
        expl = f'$A-B={L.pt(d1)}$，$B-A={L.pt(d2)}$：每一項的係數都互為相反數，所以不一樣（$B-A=-(A-B)$）。減法不能交換前後順序。'
    return analysis(f'$A={pl(At)}$，$B={pl(Bt)}$。小明說：「$A-B$ 和 $B-A$ 的結果一樣。」他說得對嗎？為什麼？', opts, expl,
                    '把 $A-B$ 和 $B-A$ 都算出來比一比。', reason=reason)


def missing_coef(s, d, target, cands):
    """(… □ …)＋/−(…) 的結果中 x^d 的係數是 target，□ 是多少？選項由 SymPy 判斷（剛好一個使結果成立）。"""
    from sympy import Symbol, solve
    k = Symbol('k')
    ops = Q(s.replace('□', '0'))
    # □ 放在第一個括號的 x^d 項
    base = L.ops_expr(ops)
    e = base + k * x**d
    sol = solve(L.coef(e, d) - target, k)
    assert len(sol) == 1
    ans = sol[0]
    opts = [(f'${ans}$', True)] + [(f'${c}$', c == ans) for c in cands if c != ans][:3]
    stem_tex = s.replace('□', '\\square ')
    return analysis(f'${stem_tex}$ 的結果中，{C.NAME[d]}是 ${target}$。□ 是多少？', opts,
                    f'只看{C.NAME[d][:-3] if d else "常數項"}：□ 和其他同類項合併後要等於 ${target}$，所以 □＝${ans}$。'
                    + ('括號前是 −，後面那一項要變號再合併。' if ')-(' in s else ''),
                    '其他項不用管，只把那一次的同類項列出來合併。')


ANALYSIS = [
    # 找錯題的第一個錯誤分散在不同步驟（也有全對的）；選項是「從第幾步開始錯，應改成……」
    (c_, 'q7', '找錯：多項式加法的橫式', [horiz_steps('小明', '(2x^2-x+7)+(-x^2+4x-5)', 2), horiz_steps('小明', '(3x^2+5x-2)+(-4x^2-2x+6)', 3),
                                    horiz_steps('小明', '(x^2-6x+1)+(5x^2+x-3)', None)]),
    (d_, 'q8', '找錯：多項式減法的橫式', [horiz_steps('小華', '(4x^2-3x+2)-(x^2-5x+7)', 1), horiz_steps('小華', '(2x^2+x-6)-(3x^2+4x-1)', 2),
                                    horiz_steps('小華', '(-x^2+2x+5)-(2x^2-3x+7)', 3)]),
    (b_, 'q2', '找錯：化簡後判斷次數', [degree_steps('小美', '3x^3-x^2+5-3x^3+4x', 1), degree_steps('小美', '2x^3+x^2-2x^3-6x+1', 2),
                                  degree_steps('小美', '-4x^3+x+4x^3-7', 3)]),
    (c_, 'q5', '找錯：直式的對齊與補 0', [vertical_steps('小安', '3x^3-2x+5', 'x^3+4x^2-1', '+', 1), vertical_steps('小安', '4x^3+x-3', '2x^2-5x+6', '+', None)]),
    (d_, 'q5', '找錯：直式的對齊與補 0', [vertical_steps('小安', '2x^3+x^2-4', '5x^3-3x+2', '-', 2)]),
    (d_, 'q9', '判斷＋理由：A−B 與 B−A', [judge_swap('3x^2-x+8', 'x^2+2x-5'), judge_swap('-2x^2+5x-1', '-x+3-2x^2+6x-4'), judge_swap('x^2+6x', '-3x^2+x-2', alt=True)]),
    (c_, 'q3', '反推缺少的係數', [missing_coef('(3x^2+□x-2)+(x^2-5x+4)', 1, 1, [-4, 4, -6, 1]), missing_coef('(□x^2-2x+1)+(-3x^2+x+6)', 2, 2, [-1, 1, 5, -5])]),
    (d_, 'q3', '反推缺少的係數', [missing_coef('(4x^2+x+□)-(2x^2-3x+5)', 0, -2, [-7, 7, 3, -3])]),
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
                assert {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 的題目不一樣"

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
    near = {s for s in stems if stems.count(s) > 1 and '下列哪一個' not in s}
    assert not near, f'題幹重複：{list(near)[:3]}'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4
    # 找錯題的正解分散：統計正確選項是第幾步
    firsts = [it['options'][0][:5] for it in pools['analysis'] if it['options'][0].startswith('從第') or it['options'][0] == '每一步都對']
    out = dict(
        hostLesson='g8-1-2d',
        title='1-2 多項式的加減：魔王戰',
        section='1-2',
        source='八年級 1-2(1)～(4) 課後檢核題（依類型分配）＋新增換數字題、周長應用題與分析題（自編）；答案已用 SymPy 核算',
        pools=pools,
    )
    path = ROOT / 'content/raids' / 'g8-1-2d.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-2 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')
    print('  找錯題的正解：' + '、'.join(sorted(firsts)))


if __name__ == '__main__':
    main()
