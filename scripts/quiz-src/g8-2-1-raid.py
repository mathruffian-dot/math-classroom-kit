r"""2-1 平方根的意義：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-2-1-raid.py（先跑 g8-2-1a..f.py 產生課後檢核題庫）
掛在這一節最後一堂（2-1(6)）後面，放在 g8-2-1f 的最後。
範圍：2-1(1)～(6) 全部（√a 的意義、比大小、√(a²) 的值、完全平方數、質因數分解、十分逼近法、計算機、平方根、平方根的應用），
加上先備七上指數記法、質因數分解、國小四捨五入。不用 2-2 的化簡與根式運算；不評量「負數沒有平方根」。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：(√a)²、√(a²)、完全平方數的根號、負平方根、由平方根求原數、整數部分、計算機。
- shield（理解）：判斷：比大小、介於哪兩個整數／一位小數、完全平方數、平方根的敘述、近似值反推。
- ultimate（應用）：多步驟：帶分數與大分數的根號、反推指數、由平方根求未知數、兩步驟、近似值。
- analysis（分析）：破盾題。找錯步驟（十分逼近法、質因數分解、平方根的應用 × 3 組數字，第一個錯誤分散在 ①②③ 與「每一步都對」）
  ＋判斷＋理由（√((−a)²) 的值、√a 的平方根）。每一步「對不對」由 SymPy 算出：這一行寫的數（或方程式的解）是否等於正確的值。
題庫＝六堂課後檢核題（依類型分配）＋新增換數字題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, Symbol, simplify, solve, sqrt  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-2-1lib')
A, B, C, D, E, F = (load(f'g8-2-1{c}') for c in 'abcdef')
LESSON_MOD = {'g8-2-1a': A, 'g8-2-1b': B, 'g8-2-1c': C, 'g8-2-1d': D, 'g8-2-1e': E, 'g8-2-1f': F}
R = Rational
x = Symbol('x')

FROM_LESSONS = {
    'g8-2-1a': {'attack': ['q1', 'q2', 'q3', 'q4', 'q5'], 'shield': ['q6', 'q7', 'q8', 'q10'], 'ultimate': ['q9']},
    'g8-2-1b': {'attack': ['q1', 'q2', 'q3', 'q4', 'q5'], 'shield': ['q6', 'q9'], 'ultimate': ['q7', 'q8', 'q10']},
    'g8-2-1c': {'attack': ['q1', 'q2', 'q3', 'q6'], 'shield': ['q4', 'q5'], 'ultimate': ['q7', 'q8', 'q9', 'q10']},
    'g8-2-1d': {'attack': ['q6', 'q8'], 'shield': ['q1', 'q2', 'q3', 'q5', 'q7'], 'ultimate': ['q4', 'q9', 'q10']},
    'g8-2-1e': {'attack': ['q2', 'q7'], 'shield': ['q1', 'q3', 'q4', 'q6', 'q8'], 'ultimate': ['q5', 'q9', 'q10']},
    'g8-2-1f': {'attack': ['q1', 'q2'], 'shield': ['q6', 'q7', 'q9'], 'ultimate': ['q3', 'q4', 'q5', 'q8', 'q10']},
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


a, b, c, d, e, f = (f'g8-2-1{k}' for k in 'abcdef')


def new_attack():
    return [new(a, 'q3', A.sq_int(53)), new(b, 'q1', B.sq_of(47)), new(c, 'q3', C.decimal('10.24')), new(e, 'q2', E.neg_root(41)),
            new(f, 'q1', F.from_pos('52')), new(b, 'q5', B.perfect(961))]


S_NEW = [(r'$\sqrt{49}$ 的平方根是 $\pm\sqrt{7}$', True), (r'$\sqrt{49}=\pm7$', False), (r'$49$ 的平方根只有 $7$', False), (r'$\sqrt{49}$ 的平方根是 $\pm7$', False)]
assert sqrt(49) == 7 and sqrt(7) ** 2 == sqrt(49) and 7 ** 2 != sqrt(49)
T_NEW = [(r'$(-\sqrt{2.5})^2=2.5$', True), (r'$\sqrt{(-2.5)^2}=-2.5$', False), (r'$\sqrt{6.25}=\pm2.5$', False), (r'$6.25$ 只有一個平方根', False)]
assert (-sqrt(R(5, 2))) ** 2 == R(5, 2) and sqrt(R(-5, 2) ** 2) == R(5, 2)


def new_shield():
    return [new(a, 'q6', A.cmp_int(77, 79)), new(a, 'q8', A.between(180)), new(d, 'q3', D.mid(52)), new(d, 'q2', D.tenths(24)),
            new(e, 'q6', E.is_root('7569', ['-87', '3784.5', '-3784.5', '43.5'])), new(c, 'q5', C.which_sq({5: 2, 7: 4}, [{5: 3, 7: 4}, {5: 2, 7: 3}, {5: 1, 7: 1}])),
            new(d, 'q7', D.nearest(83, ['9.1', '9.2', '9.0', '41.5'])),
            new(e, 'q8', E.statements(S_NEW, r'$\sqrt{49}=7$，$7$ 的平方根是 $\pm\sqrt{7}$。$\sqrt{49}$ 只等於 $7$；$49$ 的平方根是 $\pm7$；$7^2=49$，不是 $\sqrt{49}$。')),
            new(f, 'q6', F.tf4(T_NEW, r'$(-\sqrt{2.5})^2=2.5$ 正確。$\sqrt{(-2.5)^2}=2.5$；$\sqrt{6.25}=2.5$ 只有正的；$6.25$ 的平方根有 $\pm2.5$ 兩個。'))]


def new_ultimate():
    return [new(f, 'q3', F.from_lin(11, 3, 4, 'pos')), new(f, 'q4', F.from_lin(-7, 6, 1, 'neg')), new(f, 'q5', F.from_lin(13, 5, -1, 'pm')),
            new(f, 'q10', F.two_step(5, -4, 7)), new(c, 'q8', C.mixed(2, 34, 81)), new(b, 'q10', B.add2(-53, 39)),
            new(d, 'q10', D.calc_round(820)), new(c, 'q10', C.find_exp(2, 13, 104))]


# ───────── 分析題 ─────────
STEP = '①②③'


def analysis(stem, options, explanation, hint, reason=None):
    return dict(kind='analysis', stem=stem, options=options, reason=reason, explanation=explanation, hint=hint)


def check_analysis(v, where):
    if v['reason']:
        import re as _re
        assert not any(_re.search(r'\d', o_[0]) for o_ in v['reason']), f'{where}：理由選項不可寫出數字（會反推第一段）'
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o_[0] for o_ in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o_[1]) for o_ in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
    assert v['hint'] and v['explanation']


def analysis_json(v):
    out = dict(stem=v['stem'], options=[o_[0] for o_ in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o_[0] for o_ in v['reason']], answer=0)
    return out


def St(text, ok, why, fix, fix_ok=True):
    return dict(text=text, ok=bool(ok), why=why, fix=fix, fix_ok=bool(fix_ok))


def step_item(lead, steps, hint, expect_first, answer_tex):
    assert len(steps) == 3
    oks = [s['ok'] for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (lead, oks)
    for i, s in enumerate(steps):  # 正確步驟的改法一定是錯的（誘答）；第一個錯誤步驟的改法一定是對的（正解）
        if s['ok']:
            assert not s['fix_ok'], (lead, i, s['fix'])
        if i == first:
            assert s['fix_ok'], (lead, i, s['fix'])
    stem = lead + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'第{STEP[i]}步錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o_: not o_[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對') + f'。正確答案：{answer_tex}。')
    return analysis(stem, opts, expl, hint)


def tenth_err(n, err):
    """十分逼近法求 √n 到小數第一位：① 兩個連續整數 ② 兩個連續一位小數 ③ 和中點比、四捨五入。
    err：1＝把根號內的數除以 2 當成範圍；2＝一位小數夾錯（往下一段）；3＝中點比較的方向寫反；None。
    正確步驟的「改法」是看起來合理、其實錯的寫法（誘答）；第一個錯誤步驟的改法才是對的。"""
    v = sqrt(n)
    lo, hi = L.lohi(v)
    t = L.floor1(v)
    t2 = t + R(1, 10)
    m = t + R(5, 100)
    r = L.round1(v)
    other = t2 if r == t else t
    dt = L.dec
    rn = rf'\sqrt{{{n}}}'
    if err == 1:
        w = n // 2
        s1 = St(rf'${n}\div2={w}$，所以 ${rn}$ 在 ${w}$ 和 ${w + 1}$ 之間', w < v < w + 1, '開根號不是除以 2，要找平方把它夾住的兩個整數',
                rf'${lo}<{rn}<{hi}$', lo < v < hi)
    else:
        s1 = St(rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$，${lo}<{rn}<{hi}$', lo < v < hi, '兩個連續整數夾得對', rf'${hi}<{rn}<{hi + 1}$', hi < v < hi + 1)
    if err == 2:
        tw = t - R(1, 10)
        s2 = St(rf'$({dt(tw)})^2={dt(tw * tw, 2)}$、$({dt(t)})^2={dt(t * t, 2)}$，${dt(tw)}<{rn}<{dt(t)}$', tw < v < t,
                rf'${dt(t * t, 2)}<{n}$，${n}$ 不在這兩個平方數之間', rf'${dt(t)}<{rn}<{dt(t2)}$', t < v < t2)
    else:
        s2 = St(rf'$({dt(t)})^2={dt(t * t, 2)}$、$({dt(t2)})^2={dt(t2 * t2, 2)}$，${dt(t)}<{rn}<{dt(t2)}$', t < v < t2, '兩個連續一位小數夾得對',
                rf'${dt(t2)}<{rn}<{dt(t2 + R(1, 10))}$', t2 < v < t2 + R(1, 10))
    big = m * m > n  # 中點的平方比 n 大：√n 比中點小
    if err == 3:
        s3 = St(rf'$({dt(m, 2)})^2={dt(m * m, 4)}{">" if big else "<"}{n}$，所以 ${rn}{">" if big else "<"}{dt(m, 2)}$，${rn}\fallingdotseq{dt(other)}$',
                L.round1(v) == other, '平方大的那個數比較大：比較的方向寫反了', rf'${rn}{"<" if big else ">"}{dt(m, 2)}$，${rn}\fallingdotseq{dt(r)}$', True)
    else:
        s3 = St(rf'$({dt(m, 2)})^2={dt(m * m, 4)}{">" if big else "<"}{n}$，所以 ${rn}{"<" if big else ">"}{dt(m, 2)}$，${rn}\fallingdotseq{dt(r)}$', True,
                '和中點比較、四捨五入都對', rf'${rn}{">" if big else "<"}{dt(m, 2)}$，${rn}\fallingdotseq{dt(other)}$', L.round1(v) == other)
    lead = rf'小安用十分逼近法求 ${rn}$ 的近似值（四捨五入到小數點後第一位）：'
    return step_item(lead, [s1, s2, s3], '先找夾住的兩個整數，再找兩個一位小數；中點的平方比較大，表示中點比較大。', None if err is None else err - 1, rf'${rn}\fallingdotseq{dt(r)}$')


def ftex(fs):
    return r'\times'.join(f'{p}^{{{e_}}}' if e_ > 1 else f'{p}' for p, e_ in sorted(fs.items()))


def prod(fs):
    out = 1
    for p, e_ in fs.items():
        out *= p ** e_
    return out


def factor_err(kind):
    """質因數分解求根號：三組固定的步驟，第一個錯誤分別在 ①、③、②。每一步的對錯由數值算出。"""
    if kind == 1:  # √4900，① 分解少一個 7
        N, good, bad = 4900, {2: 2, 5: 2, 7: 2}, {2: 2, 5: 2, 7: 1}
        s1 = St(f'$4900={ftex(bad)}$', prod(bad) == N, f'${ftex(bad)}={prod(bad)}$，少了一個 $7$', f'$4900={ftex(good)}$', prod(good) == N)
        s2 = St(r'$\sqrt{4900}=2\times5\times7$', 2 * 5 * 7 == sqrt(N), '這一行本身的值是對的（第①步的分解式卻不是 4900）', r'$\sqrt{4900}=2^{2}\times5^{2}\times7$', 4 * 25 * 7 == sqrt(N))
        s3 = St(r'$=70$', 70 == sqrt(N), '值是對的', r'$=35$', 35 == sqrt(N))
        return step_item(r'小強用質因數分解求 $\sqrt{4900}$：', [s1, s2, s3], '分解完先乘回去檢查；每個質因數的指數都要是偶數才能平分成兩組。', 0, r'$\sqrt{4900}=70$')
    if kind == 2:  # √4.84，③ 分母沒開根號
        s1 = St(r'$4.84=\dfrac{484}{100}$', R(484, 100) == R(484, 100), '小數化成分數正確', r'$4.84=\dfrac{484}{10}$', R(484, 10) == R(484, 100))
        s2 = St(r'$\dfrac{484}{100}=\dfrac{(2\times11)^2}{(2\times5)^2}$', R(22 ** 2, 10 ** 2) == R(484, 100), '分子、分母都寫成平方，正確',
                r'$\dfrac{484}{100}=\dfrac{(2\times11)^2}{100^2}$', R(22 ** 2, 100 ** 2) == R(484, 100))
        s3 = St(r'$\sqrt{4.84}=\dfrac{22}{100}=0.22$', R(22, 100) == sqrt(R(484, 100)), '分母 $100$ 也要開根號，是 $10$', r'$\dfrac{22}{10}=2.2$', R(22, 10) == sqrt(R(484, 100)))
        return step_item(r'小強求 $\sqrt{4.84}$：', [s1, s2, s3], '分子、分母都要開根號；最後估一估：$2^2=4<4.84<9=3^2$。', 2, r'$\sqrt{4.84}=2.2$')
    # kind 3：√(2⁶×3²×7²)，② 只把部分指數除以 2
    fs = {2: 6, 3: 2, 7: 2}
    N = prod(fs)
    s1 = St(r'$2^{6}\times3^{2}\times7^{2}=(2^{3}\times3\times7)^2$', (2 ** 3 * 3 * 7) ** 2 == N, '指數都是偶數，平分成兩組正確', r'$(2^{6}\times3\times7)^2$', (2 ** 6 * 3 * 7) ** 2 == N)
    s2 = St(r'$\sqrt{2^{6}\times3^{2}\times7^{2}}=2^{3}\times3\times7^{2}$', 2 ** 3 * 3 * 7 ** 2 == sqrt(N), '每個指數都要除以 2，$7^2$ 要變成 $7$', r'$2^{3}\times3\times7$', 2 ** 3 * 3 * 7 == sqrt(N))
    s3 = St(r'$=1176$', 1176 == sqrt(N), '沿用第②步的錯誤', r'$=168$', 168 == sqrt(N))
    return step_item(r'小強求 $\sqrt{2^{6}\times3^{2}\times7^{2}}$：', [s1, s2, s3], '平分成兩組時，每個質因數的指數都要除以 2。', 1, r'$\sqrt{2^{6}\times3^{2}\times7^{2}}=2^{3}\times3\times7=168$')


def lin_tex(p, q):
    return f'{p if p != 1 else ""}x{"+" if q > 0 else "-"}{abs(q)}'


def app_err(root, p, q, kind, err):
    """root 是 p·x＋q 的（kind）平方根，求 x：① 列式 ② 移項 ③ 解出 x。err：1＝忘了平方；2＝移項沒變號；None。
    每一步的對錯：這一行（方程式或 x 的值）的解是否等於正確的 x。"""
    rv = abs(root)
    want = solve(p * x + q - rv * rv, x)[0]
    word = {'pos': '正平方根', 'neg': '負平方根', 'pm': '平方根'}[kind]
    rt = {'pos': str(root), 'neg': str(root), 'pm': rf'\pm{rv}'}[kind]
    L_ = lin_tex(p, q)
    px = f'{p if p != 1 else ""}x'
    X = lambda v_: L.tex(L.show(v_))  # noqa: E731

    def sol(rhs):  # p·x＝rhs 的解
        return R(rhs, p)
    if err == 1:
        s1 = St(f'${L_}={root}$', solve(p * x + q - root, x)[0] == want, f'${L_}$ 要等於 ${rt}$ 的平方', f'${L_}=({root})^2={rv * rv}$', True)
        s2 = St(f'${px}={root - q}$', sol(root - q) == want, '沿用第①步的錯誤（移項本身沒錯）', f'${px}={rv * rv - q}$', sol(rv * rv - q) == want)
        s3 = St(f'$x={X(sol(root - q))}$', sol(root - q) == want, '沿用前面的錯誤', f'$x={X(want)}$', True)
    else:
        wrong1 = f'${L_}={rv}$' if kind == 'pm' else f'${L_}=-({rt})^2=-{rv * rv}$'
        wrong1_ok = solve(p * x + q - (rv if kind == 'pm' else -rv * rv), x)[0] == want
        s1 = St(f'${L_}=({rt})^2={rv * rv}$', True, '列式正確', wrong1, wrong1_ok)
        if err == 2:
            s2 = St(f'${px}={rv * rv + q}$', sol(rv * rv + q) == want, f'${q:+d}$ 移到右邊要變號', f'${px}={rv * rv - q}$', sol(rv * rv - q) == want)
            s3 = St(f'$x={X(sol(rv * rv + q))}$', sol(rv * rv + q) == want, '沿用第②步的錯誤', f'$x={X(want)}$', True)
        else:
            s2 = St(f'${px}={rv * rv - q}$', True, '移項正確', f'${px}={rv * rv + q}$', sol(rv * rv + q) == want)
            s3 = St(f'$x={X(want)}$', True, '解對了', f'$x={X(rv * rv - q - p)}$', rv * rv - q - p == want)
    lead = rf'小婷解「${rt}$ 是 ${L_}$ 的{word}，求 $x$」：'
    return step_item(lead, [s1, s2, s3], 'b 是 a 的平方根，就是 b²＝a；移項要變號。最後把 x 代回去檢查。', None if err is None else err - 1, f'$x={X(want)}$')


def judge_neg_sq(s):
    v = L.val(s)
    t = L.tex(s)
    sq = L.dec(v * v, 2) if '.' in s else L.show(v * v)
    assert simplify(sqrt(v * v) - v) == 0 and v > 0 and v * v > 0
    if '/' in s:  # 分數加大括號：\left(-\dfrac{3}{4}\right)^2
        return _judge_neg_sq_frac(s, v, t, sq)
    stem = rf'小華說：「$\sqrt{{(-{t})^2}}=-{t}$，因為根號和平方抵消了。」他說得對嗎？'
    opts = [(f'不對，等於 ${t}$', True), ('對', False), (f'不對，等於 ${L.tex(sq)}$', False)]
    reason = [('負數的平方是正數；正數開根號，取的是正的那一個', True),
              ('根號和平方抵消，負號留下來', False),
              ('負數的平方是負數，負數不能開根號', False)]
    return analysis(stem, opts, rf'$(-{t})^2={L.tex(sq)}$ 是正數，$\sqrt{{{L.tex(sq)}}}={t}$。根號開出來是正數，所以 $\sqrt{{(-{t})^2}}={t}$，不是 $-{t}$。',
                    '把小華的答案平方，看看是不是等於根號裡面的數；再想想根號的值會不會是負數。', reason=reason)


def _judge_neg_sq_frac(s, v, t, sq):
    P = rf'\left(-{t}\right)^2'
    Q = rf'\left({t}\right)^2'
    stem = rf'小華說：「$\sqrt{{{P}}}=-{t}$，因為根號和平方抵消了。」他說得對嗎？'
    opts = [(f'不對，等於 ${t}$', True), ('對', False), (f'不對，等於 ${L.tex(sq)}$', False)]
    reason = [('負數的平方是正數；正數開根號，取的是正的那一個', True),
              ('根號和平方抵消，負號留下來', False),
              ('負數的平方是負數，負數不能開根號', False)]
    return analysis(stem, opts, rf'${P}={L.tex(sq)}$ 是正數，$\sqrt{{{L.tex(sq)}}}={t}$。根號開出來是正數，所以 $\sqrt{{{P}}}={t}$，不是 $-{t}$。',
                    '把小華的答案平方，看看是不是等於根號裡面的數；再想想根號的值會不會是負數。', reason=reason)


def judge_root_of_root(nt, rt, st):
    """√n 的平方根：√n＝r，r 的平方根是 ±s（顯示字串由呼叫端給，這裡用 SymPy 核對）。"""
    n_, r_, s_ = L.val(nt), L.val(rt), L.val(st)
    assert sqrt(n_) == r_ and s_ * s_ == r_ and r_ * r_ == n_ and s_ != r_
    stem = rf'小美說：「$\sqrt{{{nt}}}$ 的平方根是 $\pm{rt}$。」她說得對嗎？'
    opts = [(rf'不對，是 $\pm{st}$', True), ('對', False), (f'不對，只有 ${rt}$', False)]
    reason = [('先算出根號的值，再找平方後等於這個值的兩個數', True),
              ('一個數開根號後的平方根，就是原來那個數的平方根', False),
              ('根號只有一個值，所以它的平方根也只有一個', False)]
    return analysis(stem, opts, rf'$\sqrt{{{nt}}}={rt}$，${rt}$ 的平方根是 $\pm{st}$（$({st})^2={rt}$、$(-{st})^2={rt}$）。$\pm{rt}$ 是 ${nt}$ 的平方根，不是 $\sqrt{{{nt}}}$ 的平方根。',
                    '把小美說的兩個數各自平方，看看平方後等於題目裡的哪一個數。', reason=reason)


ANALYSIS = [
    (d, 'q4', '找錯：十分逼近法', [tenth_err(47, None), tenth_err(57, 2), tenth_err(62, 3)]),
    (c, 'q2', '找錯：質因數分解求根號', [factor_err(1), factor_err(2), factor_err(3)]),
    (f, 'q3', '找錯：由平方根求未知數', [app_err(-6, 2, 4, 'neg', 1), app_err(5, 3, -2, 'pm', 2), app_err(13, 4, -3, 'pos', None)]),
    (b, 'q4', '判斷＋理由：√((−a)²) 的值', [judge_neg_sq('39'), judge_neg_sq('3.2'), judge_neg_sq('5/7')]),
    (e, 'q8', '判斷＋理由：√a 的平方根', [judge_root_of_root('4096', '64', '8'), judge_root_of_root('2401', '49', '7'), judge_root_of_root('0.0081', '0.09', '0.3')]),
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
    firsts = [it['options'][0] for it in pools['analysis'] if it['options'][0].startswith('第') or it['options'][0] == '每一步都對']
    assert {s_[1] for s_ in firsts if s_.startswith('第')} == set('①②③') and '每一步都對' in firsts, f'找錯題的第一個錯誤沒有分散：{firsts}'
    out = dict(hostLesson='g8-2-1f', title='2-1 平方根的意義：魔王戰', section='2-1',
               source='八年級 2-1(1)～(6) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；範圍含七上指數、質因數分解與國小四捨五入；答案已用 SymPy 核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g8-2-1f.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 2-1 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
