r"""4-3 應用問題：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-3-raid.py
掛在這一節最後一堂（4-3(3)）後面，放在 g8-4-3c 的最後。
範圍：4-3(1)～(3) 全部（四步驟、檢查合理性、支付、整數、年齡、倍數、路寬、邊框與水池、收費、超過數量的優惠、
黃金比例、計算機求近似值），加上先備 4-1 因式分解法、4-2 公式解、2-1 平方根、2-3 畢氏定理。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一個關係就能列式、直接分解或開平方：兩數的差與積、數的平方與倍數、十字形路寬、判別式、正方形邊長近似值。
- shield（理解）：判斷：列出哪一個方程式、哪一個解要捨去、近似解在哪兩個整數之間。
- ultimate（應用）：多步驟：支付、連續整數、年齡、倍數、多條道路、邊框與水池、收費、黃金比例與鞋高、面積近似值、直角三角形。
- analysis（分析）：破盾題。找錯步驟（4 種情境 × 3 組數字，第一個錯誤分散在 ①②③ 與「每一步都對」）＋判斷＋理由。
  每一步「對不對」由 SymPy 判斷：列式與分解看「整理後是不是同一個方程式」，最後一步看「是不是題目要的答案」。
題庫＝三堂課後檢核題（依類型分配）＋新增換數字題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import expand, nsimplify  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-4-3lib')
A, B, C = load('g8-4-3a'), load('g8-4-3b'), load('g8-4-3c')
LESSON_MOD = {'g8-4-3a': A, 'g8-4-3b': B, 'g8-4-3c': C}
x, rt, R = L.x, L.rt, L.R

FROM_LESSONS = {
    'g8-4-3a': {'attack': ['q4', 'q5', 'q10'], 'shield': ['q1', 'q3'], 'ultimate': ['q2', 'q6', 'q7', 'q8', 'q9']},
    'g8-4-3b': {'attack': ['q2'], 'shield': ['q1', 'q6', 'q9'], 'ultimate': ['q3', 'q4', 'q5', 'q7', 'q8', 'q10']},
    'g8-4-3c': {'attack': ['q1', 'q10'], 'shield': ['q7', 'q8'], 'ultimate': ['q2', 'q3', 'q4', 'q5', 'q6', 'q9']},
}
a, b, c = 'g8-4-3a', 'g8-4-3b', 'g8-4-3c'
_next = defaultdict(lambda: 4)


def nid(lesson, sid):
    n = _next[(lesson, sid)]
    _next[(lesson, sid)] += 1
    return f'{lesson}-{sid}-{n}'


def topic_of(lesson, sid):
    return next(s['topic'] for s in LESSON_MOD[lesson].SLOTS if s['id'] == sid)


def new(lesson, sid, item):
    return (nid(lesson, sid), topic_of(lesson, sid), item)


def new_attack():
    it = [new(a, 'q4', A.twonum_v(1, d, p, 'big')) for d, p in [(2, 195), (3, 108), (8, 105), (10, 144), (4, 140)]]
    it += [new(a, 'q5', A.twonum_v(-1, d, p, 'small')) for d, p in [(2, 120), (6, 135), (3, 154), (7, 98), (9, 190)]]
    it += [new(a, 'q10', A.sqmul_v(k, m)) for k, m in [(4, 45), (6, 40), (2, 35), (5, 24)]]
    it += [new(b, 'q2', B.cross_v(W, H, Ar, r)) for W, H, Ar, r in [(32, 18, 480, 2), (28, 24, 480, 4), (45, 30, 1000, 5), (38, 26, 805, 3), (24, 15, 322, 1)]]
    it += [new(c, 'q1', C.disc(C.area(3, 25, 1), '設寬 $x$ 公分，')), new(c, 'q1', C.disc(C.golden(110), '設下半身長 $x$ 公分，')),
           new(c, 'q1', C.disc(C.sqmul(5, 2, 2), '設這個數為 $x$，')), new(c, 'q1', C.disc(C.area(8, 30, 1), '設寬 $x$ 公分，'))]
    it += [new(c, 'q10', C.square_side_v(A_)) for A_ in (20, 60, 90, 45)]
    it += [new(a, 'q4', A.twonum_v(1, d, p, 'big')) for d, p in [(5, 150), (6, 160), (12, 85)]]
    it += [new(a, 'q5', A.twonum_v(-1, d, p, 'small')) for d, p in [(11, 180), (12, 189)]]
    it += [new(a, 'q10', A.sqmul_v(k, m)) for k, m in [(3, 40), (8, 20)]]
    it += [new(b, 'q2', B.cross_v(W, H, Ar, r)) for W, H, Ar, r in [(50, 20, 864, 2), (33, 21, 640, 1), (60, 40, 2016, 4)]]
    return it


def new_shield():
    it = [new(a, 'q1', A.pay_eq('作業簿', '本', 3, 'more', 150, 20)), new(a, 'q1', A.pay_eq('色紙', '包', 8, 'less', 200, 20)),
          new(a, 'q1', A.pay_eq('原子筆', '枝', 5, 'less', 320, 20))]
    it += [new(a, 'q3', A.reject_v(A.pay('墨水', '瓶', 6, 'less', 100, 9, '小安'), '設單價 $x$ 元，')),
           new(a, 'q3', A.reject_v(A.consec(1, '連續正整數', 365, 1, 'mid'), '設三數為 $x-1$、$x$、$x+1$，')),
           new(a, 'q3', A.reject_v(A.age(12, 1), '設兒子現在 $x$ 歲，'))]
    it += [new(b, 'q1', B.road_eq(44, 30, 1040, 4)), new(b, 'q1', B.road_eq(35, 28, 800, 3))]
    it += [new(b, 'q6', B.fee_eq('布丁', 35, 60, 3, 5)), new(b, 'q6', B.fee_eq('甜甜圈', 25, 120, 6, 3))]
    it += [new(b, 'q9', B.reject_road(B.cross(42, 28, 975, 3))), new(b, 'q9', B.reject_road(B.frame(24, 16, 180, 3, True)))]
    it += [new(c, 'q8', C.golden_eq(152)), new(c, 'q8', C.golden_eq(164))]
    it += [new(a, 'q1', A.pay_eq('膠水', '瓶', 2, 'more', 150, 7)), new(a, 'q3', A.reject_v(A.twonum(-1, 7, 144, 'small'), '設較小的數為 $x$，')),
           new(b, 'q1', B.road_eq(60, 40, 1925, 5)), new(b, 'q6', B.fee_eq('三明治', 40, 50, 5, 6)), new(c, 'q8', C.golden_eq(186)),
           new(c, 'q7', C.interval(C.shoes(150, 88))), new(b, 'q9', B.reject_road(B.multi(36, 24, 2, 1, 630, 3, 'grid')))]
    it += [new(c, 'q7', C.interval(C.area(5, 20, 2))), new(c, 'q7', C.interval(C.sqmul(2, 10, 2))), new(c, 'q7', C.interval(C.right_tri(2, 9)))]
    return it


def new_ultimate():
    it = [new(a, 'q8', A.age_v(72, 3)), new(a, 'q8', A.age_v(20, 1))]
    it += [new(a, 'q6', A.consec_v(1, '連續正整數', 110, 1, 'max')), new(a, 'q6', A.consec_v(1, '連續負整數', 509, -1, 'min'))]
    it += [new(a, 'q9', A.mult_v(3, -2, 65, '小如', '小雅', 'big')), new(a, 'q9', A.mult_v(5, -4, 105, '小凱', '小宇', 'small'))]
    it += [new(b, 'q3', B.multi_v(40, 30, 2, 2, 704, 4, 'grid')), new(b, 'q3', B.multi_v(32, 26, 3, 3, 520, 2, 'border'))]
    it += [new(b, 'q7', B.fee_v('冰淇淋', 80, 60, 3, 40, 6300, 'price')), new(b, 'q7', B.fee_v('帽子', 150, 30, 1, 60, 6875, 'price', '頂', '每週'))]
    it += [new(b, 'q8', B.group_v(25, 780, 20, 20480, '參加', '人', '校外參訪')), new(b, 'q5', B.pool_half_v(10, 5, 'short'))]
    it += [new(c, 'q2', C.golden_v(155)), new(c, 'q2', C.golden_v(185)), new(c, 'q3', C.shoes_v(148, 89)), new(c, 'q3', C.shoes_v(152, 92)),
           new(c, 'q4', C.area_v(5, 40, 1)), new(c, 'q5', C.squares_v(5)), new(c, 'q9', C.right_tri_v(5, 15))]
    it += [new(a, 'q8', A.age_v(30, 3)), new(a, 'q7', A.consec_v(2, '連續正奇數', 875, 1, 'max')), new(b, 'q3', B.multi_v(28, 20, 2, 1, 432, 2, 'grid')),
           new(b, 'q10', B.fee_v('鳳梨酥', 60, 100, 5, 35, 7280, 'qty', '盒')), new(c, 'q2', C.golden_v(162)), new(c, 'q3', C.shoes_v(165, 100)),
           new(c, 'q4', C.area_v(3, 50, 2)), new(c, 'q9', C.right_tri_v(2, 13))]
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
    out = dict(stem=v['stem'], **({'figure': v['figure']} if v.get('figure') else {}), options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


STEP = '①②③'


def same_eq(l1, r1, l2, r2):
    return expand(L.tidy(expand(l1 - r1))[0] - L.tidy(expand(l2 - r2))[0]) == 0


def St(text, ok, why, fix, fix_ok):
    """一個步驟：學生看到的這一行、這一行對不對（由呼叫端用 SymPy 算出）、說明、選項裡的改法、改法對不對。
    這一行對的時候，fix 是看起來合理、其實錯的改法（誘答）；這一行錯的時候，fix 是正確的改法。"""
    assert fix_ok == (not ok), (text, fix)
    return dict(text=text, ok=ok, why=why, fix=fix)


def step_item(lead, steps, hint, expect_first, answer_tex):
    first = next((i for i, s in enumerate(steps) if not s['ok']), None)
    assert first == expect_first, (lead, [s['ok'] for s in steps])
    stem = lead + '\n' + '\n'.join(f'{STEP[i]} {s["text"]}' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'第{STEP[i]}步錯，應改成 {s["fix"]}', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if s["ok"] else "錯"}：{s["why"]}' for i, s in enumerate(steps)) + '。'
    expl += ('所以' + (f'第{STEP[first]}步開始錯，應改成 {steps[first]["fix"]}' if first is not None else '每一步都對') + f'。正確答案：{answer_tex}。')
    return analysis(stem, opts, expl, hint)


def roots_of(e):
    from sympy import solve
    return sorted({nsimplify(s) for s in solve(expand(e), x)}, key=float)


def fac_line(e):
    """分解並寫出解的那一行（e＝0，整係數、有理根）。"""
    t = L.tidy(expand(e))[0]
    rs = roots_of(t)
    sol = f'$x={rt(rs[0])}$（重根）' if len(rs) == 1 else f'$x={rt(rs[0])}$ 或 $x={rt(rs[1])}$'
    return f'${L.factor_tex(t)}=0$，' + sol


def pay_err(name, k, paid, change, err):
    """支付問題：① 列式 ② 分解並寫出解 ③ 寫答。err：1＝把找回的錢加上去；2＝分解正負號放反；3＝答成數量；None＝全對。"""
    good = x * (x - k) - (paid - change)
    P = L.word('t', x * (x - k), paid - change, lambda r: r - k > 0, x, '')['kept']
    wrong1 = x * (x - k) - (paid + change)
    s1 = wrong1 if err == 1 else good
    s2 = expand(s1.subs(x, -x)) if err == 2 else s1
    pos2 = max(roots_of(s2))
    shown = pos2 - k if err == 3 else pos2
    ok = lambda e: same_eq(e, 0, good, 0)  # noqa: E731
    flip = expand(good.subs(x, -x))
    steps = [
        St(rf'$x(x-{k})={paid}{"+" if err == 1 else "-"}{change}$', ok(s1), '找回的錢要減掉' if err == 1 else '實付金額是付的錢減找回的錢',
           rf'$x(x-{k})={paid}-{change}$' if err == 1 else rf'$x(x-{k})={paid}+{change}$', not ok(s1)),
        St(fac_line(s2), ok(s2), '因式的正負號放反了，乘開和上一行不同' if err == 2 else ('沿用第①步的錯誤' if err == 1 else '分解正確'),
           fac_line(good) if not ok(s2) else fac_line(flip), not ok(s2)),
        St(f'單價 ${rt(shown)}$ 元', shown == P, '把數量當成單價' if err == 3 else ('沿用前面的錯誤' if err in (1, 2) else '負的解不合，單價正確'),
           f'單價 ${rt(P)}$ 元' if shown != P else f'單價 ${rt(P - k)}$ 元', shown != P),
    ]
    return step_item(rf'{name}解「買的數量比單價少 ${k}$，付 ${paid}$ 元找回 ${change}$ 元，求單價」（設單價 $x$ 元）：', steps,
                     '實付金額怎麼算？分解後乘回去檢查；最後答的是單價還是數量？', None if err is None else err - 1, f'單價 ${rt(P)}$ 元')


def road_err(name, W, H, Ar, err):
    """十字路寬：① 列式 ② 分解並寫出解 ③ 寫答。err：1＝忘了加回重疊（WH−Wx−Hx）；3＝選了比寬還大的解；None＝全對。"""
    good = (W - x) * (H - x) - Ar
    p = L.word('t', (W - x) * (H - x), Ar, lambda r: 0 < r < min(W, H), x, '')
    r0, big = p['kept'], p['rejected'][0]
    if err == 1:
        bad = W * H - (W + H) * x - Ar
        lin_x = roots_of(bad)[0]
        assert not same_eq(bad, 0, good, 0)
        steps = [
            St(rf'${W * H}-{W}x-{H}x={Ar}$', False, '中間重疊的正方形扣了兩次，要加回 $x^2$', rf'$({W}-x)({H}-x)={Ar}$', True),
            St(rf'${W + H}x={W * H - Ar}$', False, '沿用第①步的錯誤', fac_line(good), True),
            St(rf'路寬 ${rt(lin_x)}$ 公尺', lin_x == r0, '沿用前面的錯誤', f'路寬 ${rt(r0)}$ 公尺', lin_x != r0),
        ]
        first = 0
    else:
        ans = big if err == 3 else r0
        flip = expand(good.subs(x, -x))
        steps = [
            St(rf'$({W}-x)({H}-x)={Ar}$', True, '道路移到邊上，草地拼成長方形', rf'${W * H}-{W}x-{H}x={Ar}$', same_eq(W * H - (W + H) * x, Ar, good, 0)),
            St(fac_line(good), True, '分解正確', fac_line(flip), same_eq(flip, 0, good, 0)),
            St(f'路寬 ${rt(ans)}$ 公尺', ans == r0, f'路寬 ${rt(big)}$ 公尺比草地的寬 ${H}$ 公尺還大，不合' if err == 3 else '另一個解比草地的寬還大，不合',
               f'路寬 ${rt(r0)}$ 公尺' if ans != r0 else f'路寬 ${rt(big)}$ 公尺', ans != r0),
        ]
        first = 2 if err == 3 else None
    v = step_item(rf'{name}解「長 ${W}$、寬 ${H}$ 公尺的草地開一條十字形道路，剩下 ${Ar}$ 平方公尺，求路寬」（設路寬 $x$ 公尺）：', steps,
                     '兩條路重疊的地方扣了幾次？路寬可以比草地還寬嗎？', first, f'路寬 ${rt(r0)}$ 公尺')
    v['figure'] = L.svg_roads(W, H, r0)  # 只標長、寬與 x（審核建議：讓學生能從圖上看出重疊的地方）
    return v


def fee_err(name, P, N, m, Cst, Rv, err):
    """收費：① 列式 ② 分解並寫出解 ③ 寫出售價。err：2＝分解正負號放反；3＝選了低於成本的解；None＝全對。"""
    good = (P - x) * (N + m * x) - Rv
    p = L.word('t', (P - x) * (N + m * x), Rv, lambda r: r >= 0 and P - r >= Cst, x, '')
    k0, rj = p['kept'], p['rejected'][0]
    flip = expand(good.subs(x, -x))
    s2 = flip if err == 2 else good
    rs2 = roots_of(s2)
    cut = {2: max(rs2), 3: rj}.get(err, k0)  # 第②步錯：拿分解出來的正根當降價
    shown = P - cut
    ok2 = same_eq(s2, 0, good, 0)
    steps = [
        St(rf'$({P}-x)({N}+{m}x)={Rv}$', True, '售價×數量＝收入', rf'$({P}-x)({N}+x)={Rv}$', same_eq((P - x) * (N + x), Rv, good, 0)),
        St(fac_line(s2), ok2, '因式的正負號放反了，兩個解變成相反數' if err == 2 else '分解正確', fac_line(good) if not ok2 else fac_line(flip), not ok2),
        St(f'售價 ${rt(shown)}$ 元', shown == P - k0, '沿用第②步的錯誤' if err == 2 else (f'降價 ${rt(rj)}$ 元後售價 ${rt(P - rj)}$ 元，低於成本 ${Cst}$ 元，不合' if err == 3 else '另一個解的售價低於成本，不合'),
           f'售價 ${rt(P - k0)}$ 元' if shown != P - k0 else f'售價 ${rt(P - rj)}$ 元', shown != P - k0),
    ]
    return step_item(rf'{name}解「一個賣 ${P}$ 元，每天賣 ${N}$ 個，每降 $1$ 元多賣 ${m}$ 個，成本 ${Cst}$ 元（售價不得低於成本），收入 ${Rv}$ 元，求售價」（設降價 $x$ 元）：',
                     steps, '分解後乘回去檢查；兩個解代表的售價都不低於成本嗎？', None if err is None else err - 1, f'售價 ${rt(P - k0)}$ 元')

def golden_err(name, H, err):
    """黃金比例：① 列方程式 ② 公式解 ③ 近似值。err：1＝比例式外項內項乘錯；2＝忘了除以 2；None＝全對。"""
    good = H * (H - x) - x**2
    p = L.word('t', H * (H - x), x**2, lambda r: 0 < r < H, x, '', digits=0)
    ans, val = p['answer'], p['value']
    D = 5 * H * H
    from sympy import sqrt as _sq
    nodiv = L.rnd(-H + _sq(D), 0)
    if err == 1:
        w = H * x - x * (H - x)  # Hx＝x(H−x)
        steps = [
            St(rf'${H}x=x({H}-x)$', False, '比例式要「外項乘積＝內項乘積」：$' + f'{H}({H}-x)=x^2' + '$', rf'${H}({H}-x)=x^2$', True),
            St(rf'$x^2=0$，$x=0$', False, '沿用第①步的錯誤', rf'$x=\dfrac{{-{H}\pm\sqrt{{{D}}}}}{{2}}$', True),
            St('無法求出下半身長', False, '沿用前面的錯誤', f'約 ${ans}$ 公分', True),
        ]
        first = 0
    else:
        steps = [
            St(rf'${H}({H}-x)=x^2$', True, '外項乘積＝內項乘積', rf'${H}x=x({H}-x)$', False),
            St(rf'$x=-{H}\pm\sqrt{{{D}}}$' if err == 2 else rf'$x=\dfrac{{-{H}\pm\sqrt{{{D}}}}}{{2}}$', err != 2, '公式解要除以 $2a=2$' if err == 2 else '公式解正確',
               rf'$x=\dfrac{{-{H}\pm\sqrt{{{D}}}}}{{2}}$' if err == 2 else rf'$x=-{H}\pm\sqrt{{{D}}}$', err == 2),
            St(f'約 ${nodiv if err == 2 else ans}$ 公分', err is None, f'沿用第②步的錯誤（比身高 ${H}$ 公分還長，不合理）' if err == 2 else '負的解不合，四捨五入正確',
               f'約 ${ans}$ 公分' if err == 2 else f'約 ${ans + 1}$ 公分', err == 2),
        ]
        first = 1 if err == 2 else None
    return step_item(rf'{name}算「身高 ${H}$ 公分、黃金比例身材的下半身長（四捨五入到整數位）」，設下半身長 $x$ 公分，${H}:x=x:({H}-x)$：', steps,
                     '比例式怎麼化成等式？公式解的分母是多少？答案比身高還長合理嗎？', first, f'約 ${ans}$ 公分')


# 判斷＋理由三題的數字核對
assert roots_of(x * (x + 1) - 132) == [-12, 11]
assert roots_of((30 - x) * (20 - x) - 416) == [4, 46]
assert roots_of((50 - x) * (40 + 4 * x) - 3200) == [10, 30] and 50 - 30 >= 20


def judge(stem, opts, reason, expl, hint):
    return analysis(stem, opts, expl, hint, reason=reason)


JUDGE = [
    judge('小明解「兩個連續正整數的乘積是 $132$」：$x(x+1)=132$，$(x+12)(x-11)=0$，他說「$x=11$ 或 $x=-12$，所以這兩個數是 $11,12$ 或 $-12,-11$」。他說得對嗎？',
          [('不對，只有 $11,12$', True), ('對，兩組都對', False), ('不對，只有 $-12,-11$', False)],
          [('題目說正整數，$-12,-11$ 不合', True), ('一元二次方程式一定只有一個答案', False), ('$x=-12$ 代入方程式不成立', False)],
          '$x=-12$ 代入 $x(x+1)$ 確實等於 $132$，方程式的解沒錯；但題目要正整數，$-12,-11$ 不合，答案只有 $11,12$。一元二次方程式也可能兩個解都合題意，要依題意判斷。',
          '方程式的解和題目的答案一樣嗎？題目對數有什麼限制？'),
    judge('小華解路寬：$(30-x)(20-x)=416$，$(x-4)(x-46)=0$。他說「兩個解都是正數，所以路寬是 $4$ 公尺或 $46$ 公尺」。他說得對嗎？',
          [('不對，只有 $4$ 公尺', True), ('對，兩個都可以', False), ('不對，只有 $46$ 公尺', False)],
          [('路寬 $46$ 公尺比草地的寬 $20$ 公尺還大，不合', True), ('路寬一定要是較小的那個解', False), ('$x=46$ 代入方程式不成立', False)],
          '$(30-46)(20-46)=(-16)(-26)=416$，方程式成立，但路寬比草地還寬不合理，只有 $4$ 公尺。「一定選較小的解」不是理由，要看題意的限制。',
          '路寬可以比草地的寬還大嗎？'),
    judge('小美解收費問題：每個 $50$ 元、每天賣 $40$ 個，每降 $1$ 元多賣 $4$ 個，成本 $20$ 元（售價不得低於成本），收入 $3200$ 元。她得到降價 $x=10$ 或 $x=30$，說「售價是 $40$ 元或 $20$ 元」。她說得對嗎？',
          [('對，兩個售價都合題意', True), ('不對，只有 $40$ 元', False), ('不對，只有 $20$ 元', False)],
          [('兩個售價都不低於成本 $20$ 元，收入也都是 $3200$ 元', True), ('應用問題一定要捨去一個解', False), ('售價等於成本時賺不到錢，所以不合', False)],
          '$(50-x)(40+4x)=3200$，$x^2-40x+300=0$，$x=10$ 或 $x=30$：售價 $40$ 元賣 $80$ 個、售價 $20$ 元賣 $160$ 個，收入都是 $3200$ 元，售價都不低於成本（$20$ 元等於成本，題目只要求不得低於），兩個都合。不是每一題都要捨去一個解。',
          '把兩個售價都和成本比一比；題目說「不得低於」，等於可以嗎？'),
]


def build_analysis():
    out = []
    out += [(a, 'q2', '找錯：支付問題', v) for v in [pay_err('小安', 4, 118, 22, 1), pay_err('小安', 6, 200, 13, 2), pay_err('小安', 3, 300, 30, 3)]]
    out += [(b, 'q2', '找錯：十字形道路', v) for v in [road_err('小華', 36, 24, 640, 1), road_err('小華', 30, 22, 560, 3), road_err('小華', 40, 28, 925, None)]]
    out += [(b, 'q7', '找錯：收費問題', v) for v in [fee_err('小美', 70, 40, 2, 35, 3712, 2), fee_err('小美', 100, 30, 3, 40, 7200, 3), fee_err('小美', 90, 20, 2, 45, 4200, None)]]
    out += [(c, 'q2', '找錯：黃金比例', v) for v in [golden_err('小傑', 158, 1), golden_err('小傑', 172, 2), golden_err('小傑', 178, None)]]
    out += [(a, 'q3', '判斷＋理由：解合不合題意', v) for v in JUDGE]
    return out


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
                assert mine and {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 的題目不一樣（先重跑課後檢核產生器）"
    for kind, items in (('attack', new_attack()), ('shield', new_shield()), ('ultimate', new_ultimate())):
        for qid, topic, v in items:
            check_item(v, qid)
            pools[kind].append(dict(id=qid, topic=topic, **item_json(v)))
    for lesson, sid, topic, v in build_analysis():
        qid = nid(lesson, sid)
        check_analysis(v, qid)
        pools['analysis'].append(dict(id=qid, topic=topic, **analysis_json(v)))

    ids = [it['id'] for p in pools.values() for it in p]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    stems = [it['stem'] for p in pools.values() for it in p]
    near = {s for s in stems if stems.count(s) > 1}
    assert not near, f'題幹重複：{list(near)[:3]}'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    out = dict(
        hostLesson='g8-4-3c',
        title='4-3 應用問題：魔王戰',
        section='4-3',
        source='八年級 4-3(1)～(3) 課後檢核題（依類型分配）＋新增換數字題、綜合應用題與分析題（自編）；範圍含 4-1、4-2；答案已用 SymPy 核算',
        pools=pools,
    )
    path = ROOT / 'content/raids' / 'g8-4-3c.json'
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 4-3 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
