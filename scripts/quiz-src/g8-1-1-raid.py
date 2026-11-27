r"""1-1 乘法公式：魔王戰題庫（三類題目＋分析題，全部用 SymPy 核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-1-raid.py
掛在這一節最後一堂（1-1(4)）後面，放在 g8-1-1d 的最後。
範圍：1-1(1)～(4) 全部（分配律與 (a＋b)(c＋d)、和的平方、差的平方、平方差公式、面積應用），加上先備七年級分配律；
不用 1-2 以後的多項式（題目都是數的計算）。舊課 g8-sum-square（和的平方）的內容也包含在 1-1(2)。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：分配律拆數、和／差的平方求值、合成平方、平方差求值。
- shield（理解）：判斷：哪一個寫法相等、哪一個展開式正確、找出 a、b、比較 (a＋b)² 與 a²＋b²。
- ultimate（應用）：多步驟：面積圖、剪色紙、剪角、邊框、三角板、比較面積、小數與帶分數、和差平方的綜合。
- analysis（分析）：破盾題。找錯步驟（5 種題型 × 3 組數字，第一個錯誤分散在 ①②③，也有全對的）。
  每一步「對不對」的定義：這一行的值和題目的值相同（SymPy 精確計算），錯的那一步的改法必須正確，對的那一步的誘答改法必須是錯的。
題庫＝四堂課後檢核題（依類型分配）＋新增換數字題、應用題與分析題。題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-1-1lib')
A, B, C, D = load('g8-1-1a'), load('g8-1-1b'), load('g8-1-1c'), load('g8-1-1d')
LESSON_MOD = {'g8-1-1a': A, 'g8-1-1b': B, 'g8-1-1c': C, 'g8-1-1d': D}
R, Q, tex = L.R, L.Q, L.tex

# 課後檢核依類型分配（記憶／理解／應用）；每個題位剛好出現在一類
FROM_LESSONS = {
    'g8-1-1a': {'attack': ['q1', 'q2', 'q7', 'q9'], 'shield': ['q3', 'q4'], 'ultimate': ['q5', 'q6', 'q8', 'q10']},
    'g8-1-1b': {'attack': ['q1', 'q2', 'q6'], 'shield': ['q3', 'q5', 'q9'], 'ultimate': ['q4', 'q7', 'q8', 'q10']},
    'g8-1-1c': {'attack': ['q1', 'q2', 'q5'], 'shield': ['q4', 'q6', 'q9'], 'ultimate': ['q3', 'q7', 'q8', 'q10']},
    'g8-1-1d': {'attack': ['q1', 'q2'], 'shield': ['q3', 'q9'], 'ultimate': ['q4', 'q5', 'q6', 'q7', 'q8', 'q10']},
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


a, b, c, d = 'g8-1-1a', 'g8-1-1b', 'g8-1-1c', 'g8-1-1d'


# ───────── 新增：攻擊（一步完成） ─────────
def new_attack():
    it = []
    it += [new(a, 'q1', A.dist_plus(26, 100, 1)), new(a, 'q1', A.dist_plus(53, 100, 2)), new(a, 'q1', A.dist_plus(17, 200, 1))]
    it += [new(a, 'q2', A.dist_minus(100, 1, 47)), new(a, 'q2', A.dist_minus(400, 1, 15)), new(a, 'q2', A.dist_minus(100, 3, 21))]
    it += [new(b, 'q1', B.sq_sum(300, 8)), new(b, 'q1', B.sq_sum(90, 1)), new(b, 'q1', B.sq_sum(1000, 4))]
    it += [new(b, 'q6', B.middle(400, 6)), new(b, 'q6', B.middle(30, 9)), new(b, 'q6', B.middle(800, 5))]
    it += [new(c, 'q1', C.sq_diff(300, 3)), new(c, 'q1', C.sq_diff(60, 2)), new(c, 'q1', C.sq_diff(1000, 2))]
    it += [new(c, 'q2', C.combine(305, 5)), new(c, 'q2', C.combine(64, 4)), new(c, 'q2', C.combine(706, 6))]
    it += [new(d, 'q1', D.mul(200, 1)), new(d, 'q1', D.mul(80, 3)), new(d, 'q1', D.mul(500, 4))]
    it += [new(d, 'q2', D.sqsub(64, 36)), new(d, 'q2', D.sqsub(115, 15)), new(d, 'q2', D.sqsub(81, 19))]
    return it


# ───────── 新增：防護罩（理解） ─────────
def new_shield():
    it = []
    it += [new(a, 'q4', A.four_terms(50, 3, 20, 6)), new(a, 'q4', A.four_terms(40, 1, 30, 8)), new(a, 'q4', A.four_terms(70, 2, 10, 9))]
    it += [new(a, 'q3', A.split_way(299, 12, 300, 1)), new(a, 'q3', A.split_way(48, 25, 50, 2)), new(a, 'q3', A.split_way(995, 4, 1000, 5))]
    it += [new(b, 'q3', B.which_eq(400, 9)), new(b, 'q3', B.which_eq(70, 6)), new(b, 'q3', B.which_eq(2000, 1))]
    it += [new(b, 'q9', B.more(40, 9)), new(b, 'q9', B.more(500, 2)), new(b, 'q9', B.more(90, 7))]
    it += [new(c, 'q4', C.which_eq(500, 4)), new(c, 'q4', C.which_eq(90, 2)), new(c, 'q4', C.which_eq(3000, 1))]
    it += [new(d, 'q9', D.same(406, 394, 400)), new(d, 'q9', D.same(76, 24, 50)), new(d, 'q9', D.same(1002, 998, 1000))]
    it += [new(d, 'q3', D.find_ab(304, 296, 'a')), new(d, 'q3', D.find_ab(68, 52, 'b')), new(d, 'q3', D.find_ab(Q('10.3'), Q('9.7'), 'b'))]
    it += [new(c, 'q9', C.judge(C.eqn(305, r'300^2+2\times300\times5+5^2', 300**2 + 3000 + 25), C.eqn(295, r'300^2-2\times300\times5-5^2', 300**2 - 3000 - 25),
                                C.eqn(302, r'300^2+2^2', 300**2 + 4), C.eqn(297, r'300^2-300\times3+3^2', 300**2 - 900 + 9),
                                r'$305=300+5$，和的平方：$300^2+2\times300\times5+5^2$。$295^2$ 的最後一項是 $+5^2$；$302^2$ 漏了中間項；$297^2$ 的中間項要乘 $2$。')),
           # 第 1 次複審：原本 39²＝40²−2×40×1＋1² 就是 c-error 公布的正解，換成課堂沒有出現過的底數
           new(c, 'q9', C.judge(C.eqn(59, r'60^2-2\times60\times1+1^2', 3600 - 120 + 1), C.eqn(61, r'60^2+60\times1+1^2', 3600 + 60 + 1),
                                C.eqn(58, r'60^2-2^2', 3600 - 4), C.eqn(63, r'60^2+2\times60\times3-3^2', 3600 + 360 - 9),
                                r'$59=60-1$，差的平方：$60^2-2\times60\times1+1^2$。$61^2$ 的中間項要乘 $2$；$58^2$ 漏了中間項，最後一項也要是 $+2^2$；$63^2$ 的最後一項是 $+3^2$。')),
           new(c, 'q9', C.judge(C.eqn(1001, r'1000^2+2\times1000\times1+1^2', 1000**2 + 2000 + 1), C.eqn(999, r'1000^2-1^2', 1000**2 - 1),
                                C.eqn(1003, r'1000^2+1000\times3+3^2', 1000**2 + 3000 + 9), C.eqn(997, r'1000^2-2\times1000\times3-3^2', 1000**2 - 6000 - 9),
                                r'$1001=1000+1$，和的平方：$1000^2+2\times1000\times1+1^2$。$999^2$ 漏了中間項；$1003^2$ 的中間項要乘 $2$；$997^2$ 的最後一項是 $+3^2$。'))]
    return it


# ───────── 新增：大招（應用） ─────────
def new_ultimate():
    it = []
    it += [new(d, 'q5', D.corner('14.5', '3.5')), new(d, 'q5', D.corner('11.5', '1.5'))]
    it += [new(d, 'q6', D.frame(65, 35)), new(d, 'q6', D.frame(44, 36))]
    it += [new(d, 'q10', D.tri('13.5', '6.5')), new(d, 'q10', D.tri('8.5', '1.5'))]
    it += [new(d, 'q4', D.compare(50, 14)), new(d, 'q4', D.compare(200, 7))]
    it += [new(c, 'q8', C.paper(24, 3)), new(c, 'q8', C.paper(35, 5))]
    it += [new(a, 'q6', A.four_area(30, 4, 20, 3, 'total')), new(a, 'q6', A.four_area(35, 8, 16, 4, 'bc'))]
    it += [new(c, 'q7', C.sum_two(200, 2)), new(c, 'q10', C.sum_minus(500, 7))]
    return it


# ───────── 分析題（找錯） ─────────
def analysis(stem, options, explanation, hint):
    return dict(kind='analysis', stem=stem, options=options, reason=None, explanation=explanation, hint=hint)


def check_analysis(v, where):
    texts = [o[0] for o in v['options']]
    assert len(texts) == 4 and len(set(texts)) == 4, f'{where}：選項要有 4 個不同的 {texts}'
    truth = [bool(o[1]) for o in v['options']]
    assert truth == [True, False, False, False], f'{where}：正確答案必須剛好一個而且排第一（{truth}）'
    assert v['hint'] and v['explanation']
    assert hint_ok(v['hint']), f'{where}：提示不能先給判斷依據或改法：{v["hint"]}'


# 第 2 次複審：困難模式卡關 3 分鐘的提示（例「平方差公式減的是 b²」）直接對到正解選項的改法。
# 提示只引導檢查的順序，不寫公式、算式或哪一步錯。
HINT = '一步一步檢查：先看拆數對不對，再看套用的公式對不對，最後看計算對不對；可以用另一種方法驗算結果。'


def hint_ok(h):
    return not re.search(r'[\$²^×÷＝=+−\-]|\d|減的是|要乘|負負|中間項|最後一項|正負號|和乘以差', h)


assert hint_ok(HINT) and not hint_ok('a 是兩數的中間、b 是相差的一半；平方差公式減的是 b²。'), '回歸：第 2 次複審 d-q1-7 的提示'


def analysis_json(v):
    return dict(stem=v['stem'], options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])


STEP = '①②③'


def S(text, val, why, fix, fixval):
    """一個步驟：學生看到的這一行（＝之後的算式）、這一行的值、說明、選項裡「應改成」的寫法與那個寫法的值。
    這一行對的時候，fix 是一個看起來合理、其實錯的改法（誘答）；這一行錯的時候，fix 是正確的改法。"""
    return dict(text=text, val=Q(val), why=why, fix=fix, fixval=Q(fixval))


def step_item(name, show, target, steps, hint, expect_first, lead=None):
    """找錯題（三個步驟＋「每一步都對」）。每一步對不對＝這一行的值是否等於題目的值（SymPy 精確計算）。"""
    target = Q(target)
    assert len(steps) == 3
    oks = [s['val'] == target for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (show, oks)
    for i, s in enumerate(steps):
        # 錯的那一步：改法必須正確；對的那一步：誘答的改法必須是錯的（才不會變成兩個正解）
        assert (s['fixval'] == target) == (not oks[i]), (show, i, s['fix'])
    stem = (lead or f'{name}計算 ${show}$：') + '\n' +'\n'.join(f'{STEP[i]} $={s["text"]}$' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 ${s["fix"]}$', i == first) for i, s in enumerate(steps)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 ${steps[first]["fix"]}$' if first is not None else '每一步都對') + f'。正確的值是 ${tex(target)}$。')
    return analysis(stem, opts, expl, HINT)  # 各題型原本的提示會給判斷依據（第 2 次複審），一律換成只引導檢查順序的提示


def sq_sum_find(name, a_, b_, err):
    """(a＋b)²：① 拆數 ② 套公式 ③ 算出各項並加起來。err：1＝拆錯（a＋b≠n）、2＝中間項沒乘 2、3＝加錯、None＝全對。"""
    n = a_ + b_
    t = n * n
    if err == 1:
        a2 = a_ + 1  # 拆成 (a+1)+b
        s1 = S(rf'({a2}+{b_})^2', (a2 + b_) ** 2, f'${a2}+{b_}={a2 + b_}$，不是 ${n}$', rf'({a_}+{b_})^2', t)
        s2 = S(rf'{a2}^2+2\times{a2}\times{b_}+{b_}^2', (a2 + b_) ** 2, '沿用第①步的錯誤（公式本身用對了）', rf'{a_}^2+2\times{a_}\times{b_}+{b_}^2', t)
        s3 = S(rf'{a2 * a2}+{2 * a2 * b_}+{b_ * b_}={(a2 + b_) ** 2}', (a2 + b_) ** 2, '沿用前面的錯誤', rf'{a_ * a_}+{2 * a_ * b_}+{b_ * b_}={t}', t)
    else:
        s1 = S(rf'({a_}+{b_})^2', t, '拆數正確', rf'({a_}+{b_ + 1})^2', (a_ + b_ + 1) ** 2)
        if err == 2:
            s2 = S(rf'{a_}^2+{a_}\times{b_}+{b_}^2', a_ * a_ + a_ * b_ + b_ * b_, '中間項是 $2ab$，少乘了 $2$', rf'{a_}^2+2\times{a_}\times{b_}+{b_}^2', t)
            s3 = S(rf'{a_ * a_}+{a_ * b_}+{b_ * b_}={a_ * a_ + a_ * b_ + b_ * b_}', a_ * a_ + a_ * b_ + b_ * b_, '沿用第②步的錯誤', rf'{a_ * a_}+{2 * a_ * b_}+{b_ * b_}={t}', t)
        else:
            s2 = S(rf'{a_}^2+2\times{a_}\times{b_}+{b_}^2', t, '套用和的平方公式正確', rf'{a_}^2+{b_}^2', a_ * a_ + b_ * b_)
            wrong = t + 100 if err == 3 else t
            s3 = S(rf'{a_ * a_}+{2 * a_ * b_}+{b_ * b_}={wrong}', wrong, '三項加起來算錯了' if err == 3 else '各項與總和都對',
                   rf'{a_ * a_}+{2 * a_ * b_}+{b_ * b_}={t}' if err == 3 else rf'{a_ * a_}+{a_ * b_}+{b_ * b_}={a_ * a_ + a_ * b_ + b_ * b_}',
                   t if err == 3 else a_ * a_ + a_ * b_ + b_ * b_)
    return step_item(name, f'{n}^2', t, [s1, s2, s3], '拆出來的兩個數加起來等於原數嗎？中間項是不是 2 倍？最後用另一種拆法驗算。', None if err is None else err - 1)


def sq_diff_find(name, a_, b_, err):
    """(a−b)²（b 可以是小數）：① 拆數 ② 套公式 ③ 算出各項。err：2＝最後一項寫成 −b²、3＝b² 的小數位數錯、None＝全對。"""
    a_, b_ = Q(a_), Q(b_)
    n = a_ - b_
    t = n * n
    A_, B_, AB2, BB = tex(a_), tex(b_), tex(2 * a_ * b_), tex(b_ * b_)
    s1 = S(rf'({A_}-{B_})^2', t, '拆數正確', rf'({A_}+{B_})^2', (a_ + b_) ** 2)
    if err == 2:
        s2 = S(rf'{A_}^2-2\times{A_}\times{B_}-{B_}^2', a_ * a_ - 2 * a_ * b_ - b_ * b_, rf'最後一項是 $(-{B_})\times(-{B_})=+{B_}^2$', rf'{A_}^2-2\times{A_}\times{B_}+{B_}^2', t)
        w = a_ * a_ - 2 * a_ * b_ - b_ * b_
        s3 = S(rf'{tex(a_ * a_)}-{AB2}-{BB}={tex(w)}', w, '沿用第②步的錯誤', rf'{tex(a_ * a_)}-{AB2}+{BB}={tex(t)}', t)
    else:
        s2 = S(rf'{A_}^2-2\times{A_}\times{B_}+{B_}^2', t, '套用差的平方公式正確', rf'{A_}^2-{B_}^2', a_ * a_ - b_ * b_)
        if err == 3:
            wb = b_ * 10 * b_  # 0.1² 寫成 0.1、0.2² 寫成 0.4：少了一位小數
            w = a_ * a_ - 2 * a_ * b_ + wb
            s3 = S(rf'{tex(a_ * a_)}-{AB2}+{tex(wb)}={tex(w)}', w, rf'$({B_})^2={BB}$，小數點位數錯了', rf'{tex(a_ * a_)}-{AB2}+{BB}={tex(t)}', t)
        else:
            s3 = S(rf'{tex(a_ * a_)}-{AB2}+{BB}={tex(t)}', t, '各項與結果都對', rf'{tex(a_ * a_)}-{AB2}-{BB}={tex(a_ * a_ - 2 * a_ * b_ - b_ * b_)}', a_ * a_ - 2 * a_ * b_ - b_ * b_)
    return step_item(name, f'{tex(n)}^2' if n.q == 1 else f'({tex(n)})^2', t, [s1, s2, s3], '差的平方最後一項的正負號是什麼？小數平方後有幾位小數？', None if err is None else err - 1)


def diff_mul_find(name, a_, b_, err):
    """(a＋b)(a−b)：① 拆數 ② 平方差公式 ③ 算出來。err：1＝a、b 找錯、2＝寫成 a²＋b²、3＝減 b 沒有平方。"""
    p, q = a_ + b_, a_ - b_
    t = p * q
    if err == 1:
        a2, b2 = a_ + b_, b_  # 誤把較大的數當 a
        s1 = S(rf'({a2}+{b2})({a2}-{b2})', (a2 + b2) * (a2 - b2), f'${a2}+{b2}={a2 + b2}$，不是 ${p}$；$a$ 應該是兩數的中間 ${a_}$', rf'({a_}+{b_})({a_}-{b_})', t)
        s2 = S(rf'{a2}^2-{b2}^2', (a2 + b2) * (a2 - b2), '沿用第①步的錯誤（公式本身用對了）', rf'{a_}^2-{b_}^2', t)
        s3 = S(rf'{a2 * a2}-{b2 * b2}={a2 * a2 - b2 * b2}', a2 * a2 - b2 * b2, '沿用前面的錯誤', rf'{a_ * a_}-{b_ * b_}={t}', t)
    else:
        s1 = S(rf'({a_}+{b_})({a_}-{b_})', t, '拆數正確', rf'({a_}+{b_})({a_}+{b_})', p * p)
        if err == 2:
            s2 = S(rf'{a_}^2+{b_}^2', a_ * a_ + b_ * b_, '平方差公式是 $a^2-b^2$，中間是減號', rf'{a_}^2-{b_}^2', t)
            s3 = S(rf'{a_ * a_}+{b_ * b_}={a_ * a_ + b_ * b_}', a_ * a_ + b_ * b_, '沿用第②步的錯誤', rf'{a_ * a_}-{b_ * b_}={t}', t)
        else:
            s2 = S(rf'{a_}^2-{b_}^2', t, '套用平方差公式正確', rf'{a_}^2-2\times{a_}\times{b_}+{b_}^2', (a_ - b_) ** 2)
            w = a_ * a_ - b_ if err == 3 else t
            s3 = S(rf'{a_ * a_}-{b_ if err == 3 else b_ * b_}={w}', w, f'${b_}^2={b_ * b_}$，不是 ${b_}$' if err == 3 else '計算正確',
                   rf'{a_ * a_}-{b_ * b_}={t}' if err == 3 else rf'{a_ * a_}-{b_}={a_ * a_ - b_}', t if err == 3 else a_ * a_ - b_)
    return step_item(name, rf'{p}\times{q}', t, [s1, s2, s3], 'a 是兩數的中間、b 是相差的一半；平方差公式減的是 b²。', None if err is None else err - 1)


def dist_find(name, a_, b_, c_, d_, err):
    """(a＋b)(c＋d)，b、d 是負數：① 拆數 ② 四個乘積 ③ 算出來。err：2＝最後一個乘積正負號錯、3＝加減算錯、None＝全對。"""
    t = (a_ + b_) * (c_ + d_)
    sg = lambda v: f'+{v}' if v >= 0 else f'-{-v}'  # noqa: E731
    p0, p1, p2, p3 = a_ * c_, a_ * d_, b_ * c_, b_ * d_
    prods = lambda q3: f'{p0}{sg(p1)}{sg(p2)}{sg(q3)}'  # noqa: E731
    s1 = S(rf'({a_}{sg(b_)})({c_}{sg(d_)})', t, '拆數正確', rf'({a_}{sg(b_)})({c_}{sg(-d_)})', (a_ + b_) * (c_ - d_))
    if err == 2:
        w = p0 + p1 + p2 - p3
        s2 = S(prods(-p3), w, rf'最後一項是 $({b_})\times({d_})={p3}$，負負得正', prods(p3), t)
        s3 = S(f'{w}', w, '沿用第②步的錯誤', f'{t}', t)
    else:
        s2 = S(prods(p3), t, '四個乘積都對，正負號也對', f'{p0}{sg(p1)}{sg(-p2)}{sg(p3)}', p0 + p1 - p2 + p3)
        w = t + 10 if err == 3 else t
        s3 = S(f'{w}', w, '加減算錯了' if err == 3 else '計算正確', f'{t}' if err == 3 else f'{t - 10}', t if err == 3 else t - 10)
    return step_item(name, rf'{a_ + b_}\times{c_ + d_}', t, [s1, s2, s3], '兩個括號相乘要有四項，每一項帶著自己的正負號；負數乘負數得正數。', None if err is None else err - 1)


def corner_find(name, s_, t_, err):
    """正方形剪去兩個等腰直角三角形：① 列式 ② 平方差 ③ 算出來。err：1＝兩個三角形寫成 2t²、3＝和乘差算錯、None＝全對。"""
    s_, t_ = Q(s_), Q(t_)
    T = s_ * s_ - t_ * t_
    Ss, Ts = tex(s_), tex(t_)
    lead = f'{name}計算「邊長 ${Ss}$ 的正方形，剪去兩個腰長 ${Ts}$ 的等腰直角三角形，剩下的面積」：'
    if err == 1:
        w = s_ * s_ - 2 * t_ * t_
        s1 = S(rf'({Ss})^2-2\times({Ts})^2', w, rf'兩個等腰直角三角形合起來是一個邊長 ${Ts}$ 的正方形，面積 $({Ts})^2$', rf'({Ss})^2-({Ts})^2', T)
        s2 = S(rf'{tex(s_ * s_)}-{tex(2 * t_ * t_)}', w, '沿用第①步的錯誤', rf'({Ss}+{Ts})({Ss}-{Ts})', T)
        s3 = S(rf'{tex(w)}', w, '沿用前面的錯誤', rf'{tex(s_ + t_)}\times{tex(s_ - t_)}={tex(T)}', T)
    else:
        s1 = S(rf'({Ss})^2-({Ts})^2', T, '兩個三角形拼成邊長 ' + f'${Ts}$' + ' 的正方形，列式正確', rf'({Ss})^2-\dfrac{{1}}{{2}}\times({Ts})^2', s_ * s_ - t_ * t_ / 2)
        s2 = S(rf'({Ss}+{Ts})({Ss}-{Ts})', T, '平方差公式正確', rf'({Ss}-{Ts})^2', (s_ - t_) ** 2)
        w = (s_ + t_) * (s_ - t_) + (10 if err == 3 else 0)
        s3 = S(rf'{tex(s_ + t_)}\times{tex(s_ - t_)}={tex(w)}', w, '乘法算錯了' if err == 3 else '計算正確',
               rf'{tex(s_ + t_)}\times{tex(s_ - t_)}={tex(T)}' if err == 3 else rf'{tex(s_ + t_)}\times{tex(s_ - t_)}={tex(T + 10)}', T if err == 3 else T + 10)
    return step_item(name, '', T, [s1, s2, s3], '兩個等腰直角三角形可以拼成什麼？平方差公式是和乘以差。', None if err is None else err - 1, lead)


ANALYSIS = [
    (b, 'q1', '找錯：和的平方求值', [sq_sum_find('小明', 300, 7, 2), sq_sum_find('小華', 50, 4, 1), sq_sum_find('小美', 700, 3, None)]),
    (c, 'q1', '找錯：差的平方求值', [sq_diff_find('小強', 60, 3, 2), sq_diff_find('小安', 70, '0.1', 3), sq_diff_find('小芳', 20, '0.2', None)]),
    (d, 'q1', '找錯：平方差求值', [diff_mul_find('小明', 50, 4, 2), diff_mul_find('小華', 70, 3, 1), diff_mul_find('小美', 300, 6, 3)]),
    (a, 'q8', '找錯：分配律求值', [dist_find('小強', 40, -1, 100, -3, 2), dist_find('小安', 30, -2, 200, -1, 3), dist_find('小芳', 60, -1, 100, -4, None)]),
    (d, 'q5', '找錯：剪角的面積', [corner_find('小明', '17.5', '2.5', 1), corner_find('小華', '19.5', '5.5', 3), corner_find('小美', '13.5', '1.5', None)]),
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

    firsts = []
    for lesson, sid, topic, items in ANALYSIS:
        for v in items:
            qid = nid(lesson, sid)
            check_analysis(v, qid)
            firsts.append(v['options'][0][0][:4])
            pools['analysis'].append(dict(id=qid, topic=topic, **analysis_json(v)))
    # 第一個錯誤的步驟要分散：①②③ 與「每一步都對」都要有
    assert set(firsts) >= {'從第①步', '從第②步', '從第③步', '每一步都'}, firsts

    ids = [it['id'] for p in pools.values() for it in p]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    stems = [it['stem'] for p in pools.values() for it in p]
    generic = ('下列哪一個等式成立', '如圖，大長方形被切成四塊')
    near = {s for s in stems if stems.count(s) > 1 and not s.startswith(generic)}
    assert not near, f'題幹重複：{list(near)[:3]}'
    keys = [(it['stem'], tuple(sorted(it['options']))) for p in pools.values() for it in p]
    assert len(keys) == len(set(keys)), '有完全相同的題目'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4

    out = dict(
        hostLesson='g8-1-1d',
        title='1-1 乘法公式：魔王戰',
        section='1-1',
        source='八年級 1-1(1)～(4) 課後檢核題（依類型分配）＋新增換數字題、面積應用題與分析題（自編）；答案已用 SymPy 核算',
        pools=pools,
    )
    path = ROOT / 'content/raids' / 'g8-1-1d.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-1 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')
    print('  分析題第一個錯誤：' + '、'.join(firsts))


if __name__ == '__main__':
    main()
