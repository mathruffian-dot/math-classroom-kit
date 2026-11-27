r"""4-2 配方法與公式解：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2-raid.py（先跑 g8-4-2a..f.py 產生課後檢核題庫）
掛在這一節最後一堂（4-2(6)）後面，放在 g8-4-2f 的最後。
範圍：4-2(1)～(6) 全部（平方根解法、配方、配方法、二次項係數不為 1、重根與無解、公式解、判別式、分數與負數係數），
加上先備 2-1、2-2 根式與 4-1 因式分解法。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：開平方、填 □ 配成完全平方式、配方後的 k、判別式的值、重根。
- shield（理解）：判斷：解的寫法、完全平方式、兩邊同加的正確式子、解的情形、哪一個無解或有相異兩根、判別式與解的關係。
- ultimate（應用）：多步驟：配方法與公式解求解、反推係數、會考題型、k 的範圍。
- analysis（分析）：破盾題。找錯步驟（4 種解法 × 3 組數字，第一個錯誤分散在 ①②③ 與「每一步都對」）＋判斷＋理由。
  每一步「對不對」的定義：這一行和原方程式的實數解完全相同（SymPy 解出來比對），所以漏 ±、移項沒變號、只加一邊都會被抓到。
題庫＝六堂課後檢核題（依類型分配）＋新增換數字題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, sqrt  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-4-2lib')
A, B, C, D, E, F = (load(f'g8-4-2{c}') for c in 'abcdef')
LESSON_MOD = {'g8-4-2a': A, 'g8-4-2b': B, 'g8-4-2c': C, 'g8-4-2d': D, 'g8-4-2e': E, 'g8-4-2f': F}
x = L.x
R = Rational
rt, eq_tex, roots, pm_tex, xh, same = L.rt, L.eq_tex, L.roots, L.pm_tex, L.xh, L.same

FROM_LESSONS = {
    'g8-4-2a': {'attack': ['q1', 'q2', 'q3', 'q4', 'q5'], 'shield': ['q7', 'q8'], 'ultimate': ['q6', 'q9', 'q10']},
    'g8-4-2b': {'attack': ['q1', 'q2', 'q3', 'q7'], 'shield': ['q4', 'q9', 'q10'], 'ultimate': ['q5', 'q6', 'q8']},
    'g8-4-2c': {'attack': ['q1', 'q2', 'q3'], 'shield': ['q9'], 'ultimate': ['q4', 'q5', 'q6', 'q7', 'q8', 'q10']},
    'g8-4-2d': {'attack': ['q1', 'q4'], 'shield': ['q5', 'q6'], 'ultimate': ['q2', 'q3', 'q7', 'q8', 'q9', 'q10']},
    'g8-4-2e': {'attack': ['q1', 'q2'], 'shield': ['q5', 'q6', 'q8', 'q9'], 'ultimate': ['q3', 'q4', 'q7', 'q10']},
    'g8-4-2f': {'attack': ['q1', 'q2'], 'shield': ['q10'], 'ultimate': ['q3', 'q4', 'q5', 'q6', 'q7', 'q8', 'q9']},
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


a, b, c, d, e, f = (f'g8-4-2{k}' for k in 'abcdef')
S = L.solve_item


def new_attack():
    return [new(a, 'q4', A.sq(1, -6, 5, '大')), new(a, 'q2', A.sq(5, 0, 7, '小')), new(b, 'q1', B.box(-28)),
            new(c, 'q1', L.k_item(x**2 - 8 * x + 11)), new(e, 'q2', L.disc_item(2 * x**2 + 5 * x - 1)), new(f, 'q1', S(100 * x**2 - 20 * x + 1, '重', 'formula'))]


def new_shield():
    return [new(e, 'q6', L.kind_item(x**2 + 4 * x + 9)), new(e, 'q6', L.kind_item(9 * x**2 - 24 * x + 16)), new(e, 'q6', L.kind_item(2 * x**2 + x - 5)),
            new(d, 'q5', D.which_none(x**2 + 8 * x + 17, [x**2 + 8 * x + 16, x**2 + 8 * x + 15, x**2 + 8 * x - 1])),
            new(d, 'q5', D.which_none(3 * x**2 - 6 * x + 4, [3 * x**2 - 6 * x + 3, 3 * x**2 - 6 * x - 4, 3 * x**2 - 6 * x + 1])),
            new(e, 'q8', E.two_roots(x**2 - x - 3, [x**2 - x + 2, 16 * x**2 - 8 * x + 1, 2 * x**2 - x + 3])),
            new(b, 'q9', B.which_square(x**2 + 24 * x + 144, [x**2 + 24 * x + 288, x**2 + 12 * x + 144, x**2 + 24 * x + 48])),
            new(c, 'q9', C.first_step(10, -7)), new(c, 'q9', C.first_step(-4, -19)),
            new(a, 'q7', A.which_set(1, -3, 23)), new(a, 'q7', A.which_set(3, 2, 5)), new(d, 'q6', D.kind_cs(x**2 + 10 * x + 26))]


def new_ultimate():
    return [new(d, 'q2', S(2 * x**2 + 8 * x + 3, '大', 'cs')), new(f, 'q3', S(-x**2 + 6 * x + 4, '大', 'formula')), new(f, 'q4', F.frac(R(1, 4) * x**2 + x - 1, '大')),
            new(c, 'q10', C.big(-8, -1584)), new(e, 'q10', E.k_range(10, '兩解')), new(f, 'q9', F.double_b(4, 9))]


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


def same_sols(u, w):
    return len(u) == len(w) and all(any(same(p, q) for q in w) for p in u)


def step_ok(orig, spec):
    """這一行和原方程式的實數解是否完全相同。spec：('eq', lhs, rhs) 或 ('sol', [解])。"""
    want = roots(orig)
    got = roots(expand(spec[1] - spec[2])) if spec[0] == 'eq' else spec[1]
    return same_sols(got, want)


def St(text, spec, why, fix, fixspec):
    return dict(text=text, spec=spec, why=why, fix=fix, fixspec=fixspec)


def step_item(lead, orig, steps, hint, expect_first):
    assert len(steps) == 3
    oks = [step_ok(orig, s['spec']) for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (lead, oks)
    for i, s in enumerate(steps):
        assert step_ok(orig, s['fixspec']) == (not oks[i]), (lead, i, s['fix'])
    stem = lead + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對') + f'。正確的解：{pm_tex(roots(orig))}。')
    return analysis(stem, opts, expl, hint)


def sol_line(rs):
    return pm_tex(rs) if rs else '無解'


def sqrt_err(name, A_, B_, C_, err):
    """(Ax＋B)²＝C：① 開平方 ② 移項 ③ 同除。err：1＝漏了 ±；2＝移項沒變號；3＝只把根式部分除以 A；None。"""
    orig = expand((A_ * x + B_)**2 - C_)
    rs = roots(orig)
    r = sqrt(C_)
    inner = L.lin(A_, B_)
    ax = L.lin(A_, 0)
    good1 = rf'${inner}=\pm{rt(r)}$'
    bad1 = rf'${inner}={rt(r)}$'
    # 第②步：A x ＝ −B ± √C（錯：B ± √C）
    good2_rs = rs
    bad2_rs = [(-v) for v in rs] if A_ == 1 else [(B_ + s * r) / A_ for s in (1, -1)]
    s1 = St(bad1 if err == 1 else good1, ('sol', [(r - B_) / A_]) if err == 1 else ('sol', rs),
            '平方等於正數的數有兩個，要寫 ±' if err == 1 else '開平方正確', good1 if err == 1 else bad1, ('sol', rs) if err == 1 else ('sol', [(r - B_) / A_]))
    if err == 1:
        line2 = rf'${ax}={rt(-B_ + r)}$'
        s2 = St(line2, ('sol', [(r - B_) / A_]), '沿用第①步的錯誤（移項本身沒錯）', rf'${ax}={-B_}\pm{rt(r)}$', ('sol', rs))
        s3 = St(f'只有 $x={rt((r - B_) / A_)}$', ('sol', [(r - B_) / A_]), '漏了一個解', sol_line(rs), ('sol', rs))
    else:
        sign = '-' if B_ > 0 else ''
        line2_ok = rf'${ax}={-B_}\pm{rt(r)}$'
        line2_bad = rf'${ax}={B_}\pm{rt(r)}$'
        s2 = St(line2_bad if err == 2 else line2_ok, ('sol', sorted(bad2_rs, key=float)) if err == 2 else ('sol', rs),
                f'把 ${B_:+d}$ 移到右邊要變號' if err == 2 else '移項正確', line2_ok if err == 2 else line2_bad,
                ('sol', rs) if err == 2 else ('sol', sorted(bad2_rs, key=float)))
        if err == 3:
            wrong3 = [-B_ + s * r / A_ for s in (1, -1)]
            s3 = St(rf'$x={-B_}\pm{rt(r / A_)}$', ('sol', sorted(wrong3, key=float)), f'同除以 ${A_}$ 時，${-B_}$ 也要除', sol_line(rs), ('sol', rs))
        else:
            last = sorted(bad2_rs, key=float) if err == 2 else rs
            wrong3 = [-B_ + s * r / A_ for s in (1, -1)] if err is None else rs
            s3 = St(sol_line(last), ('sol', last), '沿用第②步的錯誤' if err == 2 else '同除正確',
                    sol_line(rs) if err == 2 else rf'$x={-B_}\pm{rt(r / A_)}$', ('sol', rs) if err == 2 else ('sol', sorted(wrong3, key=float)))
        _ = sign
    lead = rf'{name}用平方根的概念解 $({inner})^2={C_}$：'
    return step_item(lead, orig, [s1, s2, s3], '平方等於正數的數有幾個？移項有沒有變號？同除時每一項都除了嗎？', None if err is None else err - 1)


def cs_err(name, b_, c_, err):
    """x²＋bx＋c＝0：① 移項 ② 兩邊同加 (b/2)² 配方 ③ 開平方求解。err：1＝移項沒變號；2＝只有左邊加；3＝開平方後移項錯號；None。"""
    orig = expand(x**2 + b_ * x + c_)
    rs = roots(orig)
    h, kk = L.completed(orig)
    rhs1 = c_ if err == 1 else -c_
    s1 = St(rf'$x^2{b_:+d}x={rt(rhs1)}$', ('eq', x**2 + b_ * x, rhs1), '常數項移到右邊要變號' if err == 1 else '移項正確',
            rf'$x^2{b_:+d}x={rt(-c_)}$' if err == 1 else rf'$x^2{b_:+d}x={rt(c_)}$', ('eq', x**2 + b_ * x, -c_) if err == 1 else ('eq', x**2 + b_ * x, c_))
    k2 = rhs1 if err == 2 else rhs1 + h * h
    s2 = St(rf'$({xh(h)})^2={rt(k2)}$', ('eq', (x + h)**2, k2), '右邊也要加上 ' + rf'${rt(h * h)}$' if err == 2 else ('沿用第①步的錯誤（配方本身沒錯）' if err == 1 else '兩邊同加、配方正確'),
            rf'$({xh(h)})^2={rt(kk)}$' if err in (1, 2) else rf'$({xh(h)})^2={rt(rhs1)}$', ('eq', (x + h)**2, kk) if err in (1, 2) else ('eq', (x + h)**2, rhs1))
    r2 = roots(expand((x + h)**2 - k2))
    last = [2 * h + v for v in r2] if err == 3 else r2  # 錯：x＝h±√k（移項錯號）
    last = sorted(last, key=float)
    good3 = rs
    wrong3 = sorted([2 * h + v for v in rs], key=float)
    s3 = St(sol_line(last), ('sol', last), '開平方後移項要變號' if err == 3 else ('沿用前面的錯誤' if err in (1, 2) else '開平方、移項正確'),
            sol_line(good3) if err else sol_line(wrong3), ('sol', good3) if err else ('sol', wrong3))
    lead = rf'{name}用配方法解 ${eq_tex(orig)}$：'
    return step_item(lead, orig, [s1, s2, s3], '移項有沒有變號？兩邊有沒有加同一個數？最後的解代回去檢查。', None if err is None else err - 1)


def lead_err(name, a_, b_, c_, err):
    """a x²＋b x＋c＝0（a≠1）：① 同除以 a ② 配方 ③ 求解。err：1＝常數項沒除；2＝兩邊加了 (b/a)² 而不是 (b/2a)²（左邊不是完全平方）；3＝開平方漏 ±；None。"""
    orig = expand(a_ * x**2 + b_ * x + c_)
    rs = roots(orig)
    h, kk = L.completed(orig)
    q = R(b_, a_)
    cc = R(c_, 1) if err == 1 else R(c_, a_)
    e1 = x**2 + q * x + cc
    s1 = St(f'同除以 ${a_}$：${eq_tex(e1)}$', ('eq', e1, 0), '常數項也要除以 ' + f'${a_}$' if err == 1 else '每一項都除了',
            f'${eq_tex(x**2 + q * x + R(c_, a_))}$' if err == 1 else f'${eq_tex(x**2 + q * x + c_)}$', ('eq', x**2 + q * x + R(c_, a_), 0) if err == 1 else ('eq', x**2 + q * x + c_, 0))
    k1 = h * h - cc
    if err == 2:
        k2 = q * q - cc  # 兩邊加 q²，卻寫成 (x＋h)²＝q²－c
        s2 = St(rf'$({xh(h)})^2={rt(k2)}$', ('eq', (x + h)**2, k2), '兩邊同加的是一次項係數一半的平方 ' + rf'$\left({rt(abs(h))}\right)^2$', rf'$({xh(h)})^2={rt(kk)}$', ('eq', (x + h)**2, kk))
    else:
        s2 = St(rf'$({xh(h)})^2={rt(k1)}$', ('eq', (x + h)**2, k1), '沿用第①步的錯誤（配方本身沒錯）' if err == 1 else '配方正確',
                rf'$({xh(h)})^2={rt(kk)}$' if err == 1 else rf'$({xh(h)})^2={rt(q * q - cc)}$', ('eq', (x + h)**2, kk) if err == 1 else ('eq', (x + h)**2, q * q - cc))
    kk2 = k2 if err == 2 else k1
    r2 = roots(expand((x + h)**2 - kk2))
    if err == 3:
        last = [r2[-1]]
        s3 = St(f'只有 $x={rt(r2[-1])}$', ('sol', last), '開平方要寫 ±，漏了一個解', sol_line(rs), ('sol', rs))
    else:
        s3 = St(sol_line(r2), ('sol', r2), '沿用前面的錯誤' if err in (1, 2) else '開平方、移項正確',
                sol_line(rs) if err else f'只有 $x={rt(rs[-1])}$', ('sol', rs) if err else ('sol', [rs[-1]]))
    lead = rf'{name}用配方法解 ${eq_tex(orig)}$：'
    return step_item(lead, orig, [s1, s2, s3], '同除時常數項也要除；兩邊同加的是一次項係數一半的平方；開平方要寫 ±。', None if err is None else err - 1)


def formula_err(name, lhs, rhs, err):
    """公式解：① 對照 a、b、c ② 判別式 ③ 代入公式。err：1＝右邊沒移項就對照 c；2＝判別式 −4ac 的正負號算錯；3＝分母寫成 a；None。"""
    orig = expand(lhs - rhs)
    rs = roots(orig)
    a_, b_, c_ = L.abc(orig)
    cw = -c_ if err == 1 else c_  # 沒移項時把右邊的數當成 c
    e1 = a_ * x**2 + b_ * x + cw
    P_ = lambda v: f'({v})' if v < 0 else f'{v}'
    s1 = St(rf'$a={a_}$，$b={b_}$，$c={cw}$', ('eq', e1, 0), '要先移項寫成 $ax^2+bx+c=0$ 再對照' if err == 1 else '移項、對照正確',
            rf'$c={c_}$' if err == 1 else rf'$c={-c_}$', ('eq', orig, 0) if err == 1 else ('eq', a_ * x**2 + b_ * x - c_, 0))
    Dg = b_ * b_ - 4 * a_ * cw
    Dw = b_ * b_ + 4 * a_ * cw
    D2 = Dw if err == 2 else Dg
    s2 = St(rf'$b^2-4ac={P_(b_)}^2-4\times{P_(a_)}\times{P_(cw)}={D2}$', ('sol', roots(expand(e1)) if err != 2 else roots(expand(a_ * x**2 + b_ * x + (b_ * b_ - Dw) / (4 * a_))) ),
            '$-4ac$ 的正負號算錯了' if err == 2 else ('沿用第①步的錯誤（計算本身沒錯）' if err == 1 else '判別式正確'),
            rf'$b^2-4ac={L.disc(orig)}$' if err in (1, 2) else rf'$b^2-4ac={Dw}$', ('sol', rs) if err in (1, 2) else ('sol', roots(expand(a_ * x**2 + b_ * x + (b_ * b_ - Dw) / (4 * a_)))))
    rs2 = roots(expand(a_ * x**2 + b_ * x + (b_ * b_ - D2) / (4 * a_)))
    if err == 3:
        last = [2 * v for v in rs2]
        s3 = St(sol_line(sorted(last, key=float)), ('sol', sorted(last, key=float)), '分母是 $2a$，不是 $a$', sol_line(rs), ('sol', rs))
    else:
        s3 = St(sol_line(rs2), ('sol', rs2), '沿用前面的錯誤' if err in (1, 2) else '代入公式、化簡正確',
                sol_line(rs) if err else sol_line(sorted([2 * v for v in rs], key=float)), ('sol', rs) if err else ('sol', sorted([2 * v for v in rs], key=float)))
    lead = rf'{name}用公式解解 ${eq_tex(lhs, rhs)}$：'
    return step_item(lead, orig, [s1, s2, s3], '要先移項寫成 ax²＋bx＋c＝0；判別式的正負號；分母是 2a。', None if err is None else err - 1)


def judge_neg(h, kk, name):
    """配方後 (x＋h)²＝k（k＜0），某人說「x＋h＝±√|k|」：判斷＋理由。"""
    assert kk < 0
    e = expand((x + h)**2 - kk)
    s = sqrt(-kk)
    fake = sorted([-h + s, -h - s], key=float)
    stem = rf'{name}把 ${eq_tex(e)}$ 配方成 $({xh(h)})^2={rt(kk)}$，接著寫：「${xh(h)}=\pm{rt(s)}$，所以 {pm_tex(fake)}。」他做得對嗎？'
    opts = [('不對，方程式無解', True), ('對', False), ('不對，只有一個解（重根）', False)]
    reason = [('任何數的平方都不是負數，沒有數能讓等號成立', True),
              (rf'${rt(kk)}$ 的平方根是 $\pm{rt(s)}$，所以可以繼續開平方', False),
              ('判別式大於 0，所以有兩個不同的解', False)]
    return analysis(stem, opts, rf'右邊 ${rt(kk)}$ 是負數，任何數的平方都不是負數，所以 ${eq_tex(e)}$ 無解（判別式 ${L.disc(e)}<0$）。代入他寫的解，左邊會得到 ${rt(-kk)}$，不是 ${rt(kk)}$。',
                    '平方會不會是負數？把他寫的解代回去試試看。', reason=reason)


ANALYSIS = [
    (a, 'q6', '找錯：平方根解法', [sqrt_err('小明', 2, 3, 5, 1), sqrt_err('小明', 3, -2, 7, 2), sqrt_err('小明', 2, -1, 6, 3)]),
    (c, 'q2', '找錯：配方法（二次項係數為 1）', [cs_err('小華', -6, 4, 2), cs_err('小華', -10, 7, None), cs_err('小華', 4, -6, 3)]),
    (d, 'q2', '找錯：配方法（二次項係數不為 1）', [lead_err('小美', 2, 4, -3, 1), lead_err('小美', 3, 6, -2, 2), lead_err('小美', 2, -8, 3, None)]),
    (e, 'q3', '找錯：公式解', [formula_err('小傑', 2 * x**2 - x, 5 + 0 * x, 1), formula_err('小傑', 3 * x**2 + x - 5, 0 * x, 3), formula_err('小傑', x**2 - 5 * x + 2, 0 * x, 2)]),
    (d, 'q6', '判斷＋理由：配方後右邊是負數', [judge_neg(4, -3, '小安'), judge_neg(-3, -5, '小強'), judge_neg(R(1, 2), -2, '小婷')]),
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
    out = dict(hostLesson='g8-4-2f', title='4-2 配方法與公式解：魔王戰', section='4-2',
               source='八年級 4-2(1)～(6) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；範圍含 2-1、2-2 根式與 4-1 因式分解法；答案已用 SymPy 核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g8-4-2f.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 4-2 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
