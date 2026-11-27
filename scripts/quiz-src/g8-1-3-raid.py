r"""1-3 多項式的乘除：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-3-raid.py（先跑 g8-1-3a..f.py 產生課後檢核題庫）
掛在這一節最後一堂（1-3(6)）後面，放在 g8-1-3f 的最後。
範圍：1-3(1)～(6) 全部（單項式與多項式的乘法、直式乘法、乘法公式、周長面積、乘除互逆、直式除法、商式有分數、缺項補 0、
被除式＝除式×商式＋餘式），加上先備 1-1 乘法公式、1-2 多項式。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：單項式相乘、平方、分配、常數項、最高次項、平方差、直式的一列、單項式相除、括號的單項式。
- shield（理解）：判斷與找某一項：某一項的係數、判斷等式、哪一個是整除、什麼時候停、餘式的次數、驗算的等式、面積的列式。
- ultimate（應用）：多步驟：完整乘開、周長面積、直式除法求商式與餘式、求被除式、求除式。
- analysis（分析）：破盾題。找錯步驟（4 種 × 3 組數字，第一個錯誤分散在 ①②③ 與「每一步都對」）＋判斷＋理由。
  每一步「對不對」的定義：這一行寫出的式子（或商式、餘式）和正確的值相同（SymPy 比較），所以沿用前面錯誤的步驟也算錯；
  每個「應改成」的改法也由 SymPy 判斷：錯的步驟配正確的改法，對的步驟配一個看似合理但錯的改法。
題庫＝六堂課後檢核題（依類型分配）＋新增換數字題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import expand  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-1-3lib')
A, B, C, D, E, F = (load(f'g8-1-3{c}') for c in 'abcdef')
LESSON_MOD = {'g8-1-3a': A, 'g8-1-3b': B, 'g8-1-3c': C, 'g8-1-3d': D, 'g8-1-3e': E, 'g8-1-3f': F}
x, ptex, d = L.x, L.ptex, L.d

FROM_LESSONS = {
    'g8-1-3a': {'attack': ['q1', 'q2', 'q3', 'q4', 'q8'], 'shield': ['q5', 'q7', 'q10'], 'ultimate': ['q6', 'q9']},
    'g8-1-3b': {'attack': ['q4', 'q5', 'q8'], 'shield': ['q2', 'q9', 'q10'], 'ultimate': ['q1', 'q3', 'q6', 'q7']},
    'g8-1-3c': {'attack': ['q4', 'q6'], 'shield': ['q5', 'q7', 'q10'], 'ultimate': ['q1', 'q2', 'q3', 'q8', 'q9']},
    'g8-1-3d': {'attack': ['q1', 'q3'], 'shield': ['q8', 'q9', 'q10'], 'ultimate': ['q2', 'q4', 'q5', 'q6', 'q7']},
    'g8-1-3e': {'attack': ['q7'], 'shield': ['q2', 'q8', 'q9'], 'ultimate': ['q1', 'q3', 'q4', 'q5', 'q6', 'q10']},
    'g8-1-3f': {'attack': ['q8'], 'shield': ['q5', 'q9', 'q10'], 'ultimate': ['q1', 'q2', 'q3', 'q4', 'q6', 'q7']},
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


a, b, c, dd_, e, f = (f'g8-1-3{k}' for k in 'abcdef')


def new_attack():
    return [new(a, 'q1', A.mono(7, 1, -2, 2, '7x', '(-2x^2)')), new(a, 'q2', A.square(7, 1, '(7x)')), new(a, 'q3', A.dist(-5 * x, '-5x', 3 * x - 2, '3x-2')),
            new(a, 'q8', A.const(4 * x + 7, '4x+7', x - 3, 'x-3')), new(b, 'q8', B.diff(5, 8, '(5x+8)(5x-8)')), new(c, 'q6', C.mdiv(28 * x**3, -7 * x, '28x^3', '-7x')),
            new(c, 'q4', C.fill(-2 * x, 16 * x**3, '-2x', '16x^3')), new(dd_, 'q1', D.dq(12 * x**2 - 8 * x + 3, 4 * x, '12x^2-8x+3', '4x')),
            new(f, 'q8', F.dividend(5 * x, x - 2, 3)), new(e, 'q7', E.first_pad(3 * x**2 - 7, x + 4, '3x^2-7', 'x+4'))]


def new_shield():
    return [new(a, 'q7', A.cross(6 * x - 1, '6x-1', x + 5, 'x+5')), new(b, 'q2', B.tri_coef(x**2 - 3 * x + 4, 2 * x + 5, 'x^2-3x+4', '2x+5', 1)),
            new(b, 'q9', B.sq_coef(9, -2, 1, '(9x-2)^2')), new(e, 'q9', E.qconst(6 * x**2 + 5 * x - 3, 3 * x + 1, '6x^2+5x-3', '3x+1')),
            new(dd_, 'q10', D.exact([(x**2 + 2 * x - 15, x + 5, r'(x^2+2x-15)\div(x+5)'), (x**2 + 5 * x + 3, x + 2, r'(x^2+5x+3)\div(x+2)'), (2 * x**2 - 3 * x + 4, x - 1, r'(2x^2-3x+4)\div(x-1)'),
                                     (3 * x**2 + 2 * x - 2, x + 1, r'(3x^2+2x-2)\div(x+1)')])),
            new(f, 'q5', F.check(x**2 - 4 * x + 9, x - 1, x - 3, 6))]


def new_ultimate():
    return [new(b, 'q1', B.tri(2 * x**2 - 3 * x + 1, x + 4, '2x^2-3x+1', 'x+4')), new(c, 'q2', C.area(3 * x + 5, 2 * x + 2, x + 1, 2 * x - 2)),
            new(dd_, 'q5', D.dq(5 * x**2 + 12 * x - 1, x + 3, '5x^2+12x-1', 'x+3')), new(e, 'q4', E.dq(9 * x**2 + 1, 3 * x - 1, '9x^2+1', '3x-1', True)),
            new(f, 'q3', F.divisor(6 * x**2 - 5 * x - 1, 2 * x + 1, 3)), new(f, 'q7', F.shifted(2, x - 3, 2 * x + 5))]


# ───────── 分析題 ─────────
STEP = '①②③'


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


def same(u, w):
    return expand(u - w) == 0


def St(text, val, why, fix, fixval):
    """一個步驟：顯示的式子 text、它的值 val（多項式，或商式＋餘式·ρ）、說明、改法與改法的值。"""
    return dict(text=text, val=val, why=why, fix=fix, fixval=fixval)


def step_item(lead, truths, steps, hint, expect_first, answer_text):
    """truths：每一步的正確值；一步「對」＝顯示的值等於正確值。"""
    assert len(steps) == 3
    oks = [same(s['val'], t) for s, t in zip(steps, truths)]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (lead, oks)
    for i, (s, t) in enumerate(zip(steps, truths)):
        assert same(s['fixval'], t) == (not oks[i]), (lead, i, s['fix'])
    stem = lead + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對') + f'。正確的結果：{answer_text}。')
    return analysis(stem, opts, expl, hint)


def binom_err(name, f_, g_, ft, gt, err):
    """(ax＋b)(cx＋d)：① 分配成四個乘積 ② 各自乘開 ③ 合併同類項。err：1＝只乘頭頭尾尾；2＝一個交叉乘積正負號錯；3＝合併時 x 項算錯；None。"""
    p, q = L.lin_terms(f_)
    r, s = L.lin_terms(g_)
    want = expand(f_ * g_)
    P_ = lambda v: f'({ptex(v)})' if v < 0 else ptex(v)  # noqa: E731
    four = f'{ptex(p * x)}\\cdot {ptex(r * x)}+{ptex(p * x)}\\cdot {P_(s)}+{P_(q)}\\cdot {ptex(r * x)}+{P_(q)}\\cdot {P_(s)}'
    two = f'{ptex(p * x)}\\cdot {ptex(r * x)}+{P_(q)}\\cdot {P_(s)}'
    if err == 1:
        s1 = St(f'$={two}$', p * r * x**2 + q * s, '只乘了頭×頭、尾×尾，少了兩個交叉乘積', f'${four}$', want)
        v2 = p * r * x**2 + q * s
        s2 = St(f'$={ptex(p * r * x**2)}{"+" if q * s >= 0 else ""}{ptex(q * s)}$', v2, '沿用第①步的錯誤', f'${ptex(want)}$', want)
        s3 = St(f'結果是 ${ptex(v2)}$', v2, '沿用前面的錯誤', f'${ptex(want)}$', want)
        return step_item(rf'{name}計算 $({ft})({gt})$：', [want, want, want], [s1, s2, s3], '兩項乘兩項要有幾個乘積？每一個乘積的正負號對嗎？', 0, f'${ptex(want)}$')
    s1 = St(f'$={four}$', want, '分配律寫出四個乘積', f'${two}$', p * r * x**2 + q * s)
    terms = [p * r * x**2, p * s * x, q * r * x, q * s]
    if err == 2:
        bad = [terms[0], terms[1], -terms[2], terms[3]]
        v2 = sum(bad)
        s2 = St('$=' + ptex(bad[0]) + ''.join(('+' if t > 0 else '') + ptex(t) if not t.has(x) or L.coeff(t, 1) == 0 else ('+' if L.coeff(t, 1) > 0 else '') + ptex(t) for t in bad[1:]) + '$',
                v2, f'$({ptex(q)})\\cdot {ptex(r * x)}={ptex(q * r * x)}$，正負號錯了', '$' + ptex(terms[0]) + ''.join(('+' if L.coeff(t, 1) > 0 or (not t.has(x) and t > 0) else '') + ptex(t) for t in terms[1:]) + '$', want)
        s3 = St(f'$={ptex(v2)}$', v2, '沿用第②步的錯誤', f'${ptex(want)}$', want)
        return step_item(rf'{name}計算 $({ft})({gt})$：', [want, want, want], [s1, s2, s3], '每一個乘積的正負號對嗎？負數乘正數是什麼號？', 1, f'${ptex(want)}$')
    line2 = '$=' + ptex(terms[0]) + ''.join(('+' if (L.coeff(t, 1) > 0 if t.has(x) else t > 0) else '') + ptex(t) for t in terms[1:]) + '$'
    wrong2 = [terms[0], terms[1], -terms[2], terms[3]]
    s2 = St(line2, want, '四個乘積都算對', '$' + ptex(wrong2[0]) + ''.join(('+' if (L.coeff(t, 1) > 0 if t.has(x) else t > 0) else '') + ptex(t) for t in wrong2[1:]) + '$', sum(wrong2))
    if err == 3:
        v3 = want - 2 * (p * s) * x
        s3 = St(f'$={ptex(v3)}$', v3, f'合併同類項：${ptex(p * s * x)}$ 和 ${ptex(q * r * x)}$ 相加，算錯了', f'${ptex(want)}$', want)
        return step_item(rf'{name}計算 $({ft})({gt})$：', [want, want, want], [s1, s2, s3], '合併同類項時，兩個 x 項的係數相加，正負號要看清楚。', 2, f'${ptex(want)}$')
    s3 = St(f'$={ptex(want)}$', want, '合併同類項正確', f'${ptex(want - 2 * L.coeff(want, 1) * x)}$', want - 2 * L.coeff(want, 1) * x)
    return step_item(rf'{name}計算 $({ft})({gt})$：', [want, want, want], [s1, s2, s3], '兩項乘兩項有四個乘積；每一個的正負號；同類項相加。', None, f'${ptex(want)}$')


def square_err(name, p, q, err):
    """(px＋q)²：① 代入公式 ② 各項算出來 ③ 結果。err：1＝漏了 2ab 的 2；2＝(px)² 沒有平方係數；None。"""
    want = expand((p * x + q)**2)
    sg = '+' if q > 0 else '-'
    full = f'({ptex(p * x)})^2{sg}2\\cdot {ptex(p * x)}\\cdot {abs(q)}+{abs(q)}^2'
    half = f'({ptex(p * x)})^2{sg}{ptex(p * x)}\\cdot {abs(q)}+{abs(q)}^2'
    v_half = expand(p * p * x**2 + p * q * x + q * q)
    ft = f'({ptex(p * x + q)})^2'
    if err == 1:
        s1 = St(f'$={half}$', v_half, '中間項是 $2ab$，漏了 2' if q > 0 else '中間項是 $-2ab$，漏了 2', f'${full}$', want)
        s2 = St(f'$={ptex(v_half)}$', v_half, '沿用第①步的錯誤', f'${ptex(want)}$', want)
        s3 = St(f'中間項是 ${ptex(p * q * x)}$', v_half, '沿用前面的錯誤', f'中間項是 ${ptex(2 * p * q * x)}$', want)
        return step_item(rf'{name}用乘法公式計算 ${ft}$：', [want, want, want], [s1, s2, s3], '(a＋b)² 的中間項是什麼？' if q > 0 else '(a−b)² 的中間項是什麼？', 0, f'${ptex(want)}$')
    s1 = St(f'$={full}$', want, '代入公式正確', f'${half}$', v_half)
    bad = expand(p * x**2 + 2 * p * q * x + q * q)
    if err == 2:
        s2 = St(f'$={ptex(bad)}$', bad, f'$({ptex(p * x)})^2={ptex(p * p * x**2)}$，係數也要平方', f'${ptex(want)}$', want)
        s3 = St(f'$x^2$ 項的係數是 ${p}$', bad, '沿用第②步的錯誤', f'$x^2$ 項的係數是 ${p * p}$', want)
        return step_item(rf'{name}用乘法公式計算 ${ft}$：', [want, want, want], [s1, s2, s3], '平方時，係數和文字各要怎麼處理？', 1, f'${ptex(want)}$')
    s2 = St(f'$={ptex(want)}$', want, '每一項都算對', f'${ptex(bad)}$', bad)
    s3 = St(f'$x$ 項的係數是 ${2 * p * q}$', want, '讀出係數正確', f'$x$ 項的係數是 ${p * q}$', v_half)
    return step_item(rf'{name}用乘法公式計算 ${ft}$：', [want, want, want], [s1, s2, s3], '中間項的 2 有沒有乘？係數有沒有平方？', None, f'${ptex(want)}$')


def div_err(name, n, dv, nt, dt, err):
    """直式除法：① 第一次商、相減 ② 第二次商、相減 ③ 結論。err：1＝第一次相減沒變號；2＝第二次的餘式算錯；3＝結論把餘式寫錯；None。"""
    q, r = L.divide(n, dv)
    pd = L.Poly(expand(dv), x)
    pn = L.Poly(expand(n), x)
    q1 = (pn.LC() / pd.LC()) * x
    d1 = expand(n - q1 * dv)
    q0 = L.coeff(q, 0)
    RHO = L.RHO
    T = [d1, expand(q0 + r * RHO), expand(q + r * RHO)]
    if err == 1:
        bad1 = expand(n - q1 * pd.LC() * x + q1 * L.coeff(dv, 0))  # 只減首項、第二項變成加
        s1 = St(f'商 ${ptex(q1)}$，相減得 ${ptex(bad1)}$', bad1, f'減去 ${ptex(expand(q1 * dv))}$ 時每一項都要變號', f'${ptex(d1)}$', d1)
        q0b = L.coeff(bad1, 1) / pd.LC()
        rb = expand(bad1 - q0b * dv)
        s2 = St(f'商 ${ptex(q0b)}$，相減得 ${ptex(rb)}$', expand(q0b + rb * RHO), '沿用第①步的錯誤', f'商 ${ptex(q0)}$，相減得 ${ptex(r)}$', T[1])
        s3 = St(f'商式 ${ptex(q1 + q0b)}$，餘式 ${ptex(rb)}$', expand(q1 + q0b + rb * RHO), '沿用前面的錯誤', f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', T[2])
        return step_item(rf'{name}算 $({nt})\div({dt})$：', T, [s1, s2, s3], '相減的時候，乘回去的每一項都要變號。', 0, f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$')
    wrong1 = expand(n - q1 * pd.LC() * x + q1 * L.coeff(dv, 0))
    s1 = St(f'商 ${ptex(q1)}$，相減得 ${ptex(d1)}$', d1, '第一次商、相減正確', f'${ptex(wrong1)}$', wrong1)
    if err == 2:
        rb = expand(r + 2 * q0 * L.coeff(dv, 0))  # 第二次相減時常數項沒變號
        s2 = St(f'商 ${ptex(q0)}$，相減得 ${ptex(rb)}$', expand(q0 + rb * RHO), f'${ptex(L.coeff(d1, 0))}-({ptex(q0 * L.coeff(dv, 0))})={ptex(r)}$，減去負數要變成加' if q0 * L.coeff(dv, 0) < 0 else f'${ptex(L.coeff(d1, 0))}-{ptex(q0 * L.coeff(dv, 0))}={ptex(r)}$，相減算錯了',
                f'商 ${ptex(q0)}$，相減得 ${ptex(r)}$', T[1])
        s3 = St(f'商式 ${ptex(q)}$，餘式 ${ptex(rb)}$', expand(q + rb * RHO), '沿用第②步的錯誤', f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', T[2])
        return step_item(rf'{name}算 $({nt})\div({dt})$：', T, [s1, s2, s3], '最後一次相減，常數項是「減去」乘回去的那個數。', 1, f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$')
    s2 = St(f'商 ${ptex(q0)}$，相減得 ${ptex(r)}$', T[1], '第二次商、相減正確', f'商 ${ptex(q0)}$，相減得 ${ptex(r + 2 * q0 * L.coeff(dv, 0))}$', expand(q0 + (r + 2 * q0 * L.coeff(dv, 0)) * RHO))
    if err == 3:
        s3 = St(f'商式 ${ptex(q + r)}$，餘式 $0$', expand(q + r), '餘式要另外寫，不能加進商式', f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', T[2])
        return step_item(rf'{name}算 $({nt})\div({dt})$：', T, [s1, s2, s3], '最後剩下的數是商式的一部分，還是餘式？', 2, f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$')
    s3 = St(f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$', T[2], '結論正確', f'商式 ${ptex(q + r)}$，餘式 $0$', expand(q + r))
    return step_item(rf'{name}算 $({nt})\div({dt})$：', T, [s1, s2, s3], '相減時每一項要變號；最後剩下的是餘式。', None, f'商式 ${ptex(q)}$，餘式 ${ptex(r)}$')


def dividend_err(name, dv, qq, r, err):
    """A 除以 dv 得商式 qq、餘式 r：① 列式 ② 乘開 ③ 合併。err：1＝餘式用減的；2＝乘開時一項正負號錯；3＝合併常數項算錯；None。"""
    want = expand(dv * qq + r)
    prod = expand(dv * qq)
    sg = lambda v: f'+{v}' if v >= 0 else f'{v}'  # noqa: E731
    lead = rf'{name}：多項式 $A$ 除以 ${ptex(dv)}$ 得商式 ${ptex(qq)}$，餘式 ${ptex(r)}$，求 $A$。'
    good1 = f'$A=({ptex(dv)})({ptex(qq)}){sg(r)}$'
    bad1v = expand(prod - r)
    if err == 1:
        s1 = St(f'$A=({ptex(dv)})({ptex(qq)}){sg(-r)}$', bad1v, '被除式＝除式×商式＋餘式，餘式要加上去', good1, want)
        s2 = St(f'$={ptex(prod)}{sg(-r)}$', bad1v, '沿用第①步的錯誤', f'$={ptex(prod)}{sg(r)}$', want)
        s3 = St(f'$={ptex(bad1v)}$', bad1v, '沿用前面的錯誤', f'$={ptex(want)}$', want)
        return step_item(lead, [want, want, want], [s1, s2, s3], '被除式和除式、商式、餘式的關係是什麼？', 0, f'$A={ptex(want)}$')
    s1 = St(good1, want, '列式正確', f'$A=({ptex(dv)})({ptex(qq)}){sg(-r)}$', bad1v)
    flip = expand(prod - 2 * L.coeff(prod, 1) * x)
    if err == 2:
        s2 = St(f'$={ptex(flip)}{sg(r)}$', flip + r, '乘開時 $x$ 項的正負號錯了', f'$={ptex(prod)}{sg(r)}$', want)
        s3 = St(f'$={ptex(flip + r)}$', flip + r, '沿用第②步的錯誤', f'$={ptex(want)}$', want)
        return step_item(lead, [want, want, want], [s1, s2, s3], '乘開後的每一項，正負號對嗎？', 1, f'$A={ptex(want)}$')
    s2 = St(f'$={ptex(prod)}{sg(r)}$', want, '乘開正確', f'$={ptex(flip)}{sg(r)}$', flip + r)
    if err == 3:
        bad3 = expand(prod - r)
        s3 = St(f'$={ptex(bad3)}$', bad3, f'常數項：${ptex(L.coeff(prod, 0))}{sg(r)}={ptex(L.coeff(want, 0))}$，算錯了', f'$={ptex(want)}$', want)
        return step_item(lead, [want, want, want], [s1, s2, s3], '最後合併常數項時，正負號要看清楚。', 2, f'$A={ptex(want)}$')
    s3 = St(f'$={ptex(want)}$', want, '合併正確', f'$={ptex(expand(prod - r))}$', expand(prod - r))
    return step_item(lead, [want, want, want], [s1, s2, s3], '列式、乘開、合併，三步都要檢查。', None, f'$A={ptex(want)}$')


def judge_rem(name, n, dv, qq, rr, nt, dt):
    """某人用 n＝dv×qq＋rr 說商式 qq、餘式 rr：判斷＋理由（等式是否成立、餘式次數是否比除式低，SymPy 判斷）。"""
    holds = same(dv * qq + rr, n)
    deg_ok = (not expand(rr).has(x)) or L.Poly(expand(rr), x).degree() < L.Poly(expand(dv), x).degree()
    right = holds and deg_ok
    q, r = L.divide(n, dv)
    stem = rf'{name}寫：「${nt}=({ptex(dv)})\cdot {"(" + ptex(qq) + ")" if len(L.terms_of(qq)) > 1 else ptex(qq)}+({ptex(rr)})$，所以 $({nt})\div({dt})$ 的商式是 ${ptex(qq)}$、餘式是 ${ptex(rr)}$。」這樣說對嗎？'
    opts = [('對', right), ('不對，還要繼續除', holds and not deg_ok), ('不對，等號兩邊不相等', not holds)]
    opts.sort(key=lambda o: not o[1])
    rdeg = L.Poly(expand(rr), x).degree() if expand(rr).has(x) else 0
    reasons = [(f'餘式 ${ptex(rr)}$ 的次數是 {rdeg}，{"比" if deg_ok else "沒有比"}除式 ${ptex(dv)}$ 的次數 {L.Poly(expand(dv), x).degree()} 低', True),
               (f'等號右邊乘開{"不" if holds else ""}等於 ${nt}$', False), ('餘式一定要是 0 才算除完', False)]
    expl = (f'右邊乘開：$({ptex(dv)})\\cdot{ptex(qq) if len(L.terms_of(qq)) == 1 else "(" + ptex(qq) + ")"}+({ptex(rr)})={ptex(expand(dv * qq + rr))}$，' + ('等式成立；' if holds else '不等於被除式；')
            + ('餘式的次數比除式低，所以這樣說是對的。' if right else f'但餘式的次數沒有比除式低，還要繼續除：正確的商式 ${ptex(q)}$、餘式 ${ptex(r)}$。'))
    return analysis(stem, opts, expl, '除到什麼時候才停？餘式的次數要和除式比一比。', reason=reasons)


ANALYSIS = [
    (a, 'q6', '找錯：一次式乘以一次式', [binom_err('小明', 2 * x + 5, 3 * x - 4, '2x+5', '3x-4', 1), binom_err('小明', 4 * x - 3, x + 6, '4x-3', 'x+6', 2), binom_err('小明', 5 * x + 2, 2 * x - 7, '5x+2', '2x-7', 3)]),
    (b, 'q7', '找錯：乘法公式', [square_err('小華', 4, -7, 1), square_err('小華', 6, 5, 2), square_err('小華', 3, -10, None)]),
    (dd_, 'q5', '找錯：直式除法', [div_err('小強', 2 * x**2 - 3 * x + 7, x - 4, '2x^2-3x+7', 'x-4', 1), div_err('小強', 3 * x**2 + 4 * x - 5, x + 2, '3x^2+4x-5', 'x+2', 2),
                              div_err('小強', 4 * x**2 - 5 * x + 3, x - 2, '4x^2-5x+3', 'x-2', 3)]),
    (f, 'q1', '找錯：求被除式', [dividend_err('小凱', x + 6, 2 * x - 3, 5, 1), dividend_err('小凱', 3 * x - 2, x + 4, -6, 2), dividend_err('小凱', x - 7, 4 * x + 1, 9, None)]),
    (f, 'q10', '判斷＋理由：商式與餘式', [judge_rem('小美', x**2 + 5 * x + 8, x + 2, x + 2, x + 4, 'x^2+5x+8', 'x+2'), judge_rem('小美', 2 * x**2 + x + 1, x + 1, 2 * x, -x + 1, '2x^2+x+1', 'x+1'),
                                    judge_rem('小美', 8 * x**2 + 6 * x, 2 * x**2, 4 + 0 * x, 6 * x, '8x^2+6x', '2x^2')]),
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
                assert mine and {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 不一樣（先重跑課後檢核產生器）"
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
    keys = [(it['stem'], tuple(sorted(it['options']))) for p in pools.values() for it in p]
    assert len(keys) == len(set(keys)), '有完全相同的題目'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    firsts = [it['options'][0] for it in pools['analysis'] if it['options'][0].startswith('從第')]
    assert {s[2] for s in firsts} == set('①②③'), f'找錯題的第一個錯誤沒有分散：{firsts}'
    assert sum(1 for it in pools['analysis'] if it['options'][0] == '每一步都對') >= 2
    out = dict(hostLesson='g8-1-3f', title='1-3 多項式的乘除：魔王戰', section='1-3',
               source='八年級 1-3(1)～(6) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；範圍含 1-1 乘法公式、1-2 多項式；答案已用 SymPy 核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g8-1-3f.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-3 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
