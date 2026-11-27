r"""3-1 證明與推理：魔王戰題庫（三類題目＋分析題，全部核算，幾何題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1-raid.py
掛在這一節最後一堂（3-1(5)）後面：content/raids/g9-3-1e.json。
範圍：3-1(1)～(5) 全部（已知／求證、逆推與書寫、全等與相似性質的應用、判別平行四邊形、30°－60°－90° 與摺紙、
奇偶數的代數證明、平方差公式證倍數與大小、挑錯題），加上先備八年級全等、平行線、平行四邊形、畢氏定理、乘法公式，九上 1-3 相似；
不用 3-2 以後（外心、內心、重心）。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能做完（寫理由、平行線截角、正方形／正三角形的角、奇偶判斷、平方差算數、30°－60°－90°）。
- shield（理解）：判斷已知與求證、全等性質、相似式對應、判別條件、反例、找錯。
- ultimate（應用）：多步驟（面積法求高、畢氏＋全等、相似求長、摺紙求長、化成倍數的形式、逆推與書寫順序）。
- analysis（分析）：破盾題。找錯步驟（循環論證、SSA、對應頂點、代數證明的假設）、判斷＋理由（平行四邊形判別、平方的大小）。
題庫＝五堂課後檢核題（依類型分配）＋新增換數字題與分析題。
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import symbols  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402

HERE = Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A, B, C, D, E = load('g9-3-1a'), load('g9-3-1b'), load('g9-3-1c'), load('g9-3-1d'), load('g9-3-1e')
L = A.L
LESSON_MOD = {'g9-3-1a': A, 'g9-3-1b': B, 'g9-3-1c': C, 'g9-3-1d': D, 'g9-3-1e': E}
k, m, n, p = symbols('k m n p', integer=True)
a = symbols('a', integer=True)

# 課後檢核依類型分配（記憶／理解／應用）；每個題位剛好出現在一類
FROM_LESSONS = {
    'g9-3-1a': {'attack': ['q3', 'q7', 'q10'], 'shield': ['q1', 'q2', 'q8', 'q9'], 'ultimate': ['q4', 'q5', 'q6']},
    'g9-3-1b': {'attack': ['q1', 'q4', 'q5'], 'shield': ['q3', 'q9', 'q10'], 'ultimate': ['q2', 'q6', 'q7', 'q8']},
    'g9-3-1c': {'attack': ['q3', 'q5', 'q7'], 'shield': ['q1', 'q9', 'q10'], 'ultimate': ['q2', 'q4', 'q6', 'q8']},
    'g9-3-1d': {'attack': ['q1', 'q3'], 'shield': ['q2', 'q4', 'q8', 'q10'], 'ultimate': ['q5', 'q6', 'q7', 'q9']},
    'g9-3-1e': {'attack': ['q1'], 'shield': ['q5', 'q6', 'q7', 'q8', 'q10'], 'ultimate': ['q2', 'q3', 'q4', 'q9']},
}


# ───────── 新增：換數字題（同一組產生器，數字不同） ─────────
def new_attack():
    items = []
    for args in [(48, 'alt'), (66, 'co'), (75, 'corr'), (40, 'corr')]:
        items.append(('平行線截角（證明的理由）', A.par_angle(*args)))
    for x in (35, 62, 80):
        items.append(('往外作正方形的角', B.sq_angle(x)))
    for x in (44, 66, 30):
        items.append(('隨堂：往外作正三角形的角', B.eq_angle(x)))
    for args in [(22, '3'), (50, '2'), (31, 'EFC')]:
        items.append(('例 3：長方形中的角', B.r3_angle(*args)))
    for args in [(2, 3, ('ABC', 30), 'ADC'), (1, 3, ('ABD', 7), 'ABC'), (4, 1, ('ADC', 9), 'ABD')]:
        items.append(('同一頂點的三角形面積', C.same_h(*args)))
    for e_, tex, form in [(2 * a + 7, '2a+7', '2a＋7＝2(a＋3)＋1，是 2×整數＋1'), (6 * a + 4, '6a+4', '6a＋4＝2(3a＋2)，是 2×整數'), (a + 5, 'a+5', 'a＝1 時是 6，a＝2 時是 7，一個偶一個奇'),
                          (2 * (3 * a + 1), '2(3a+1)', '2(3a＋1) 是 2×整數'), (4 * a + 3, '4a+3', '4a＋3＝2(2a＋1)＋1，是 2×整數＋1')]:
        items.append(('判斷式子的奇偶', D.parity_q(e_, tex, form)))
    for x, y in [(83, 17), (52, 48), (205, 195)]:
        items.append(('平方差公式算數', E.diff_sq(x, y)))
    return items


def new_shield():
    items = []
    items.append(('平行四邊形的判別條件', C.cond_q(['pe', 'perp', 'oneang', 'onepar'])))
    items.append(('平行四邊形的判別條件', C.cond_q(['bis', 'ab', 'adj', 'onepar'])))
    items.append(('平行四邊形的判別條件', C.cond_q(['twoang', 'deq', 'perp', 'ab'])))
    items.append(('奇偶的加法與乘法', D.op_q([('奇數＋奇數', 'even'), ('奇數×偶數', 'odd'), ('偶數＋偶數', 'odd'), ('奇數×奇數', 'even')])))
    items.append(('奇偶的加法與乘法', D.op_q([('奇數×偶數', 'even'), ('奇數＋奇數', 'odd'), ('奇數＋偶數', 'even'), ('偶數×偶數', 'odd')])))
    items.append(('用反例說明說法不一定成立', D.counter_q('兩個奇數的積是 3 的倍數', lambda x, y: x % 2 == 1 and y % 2 == 1 and (x * y) % 3 != 0, [(5, 7), (3, 5), (2, 4), (9, 3)], lambda q: f'${q[0]}$ 和 ${q[1]}$')))
    items.append(('用反例說明說法不一定成立', D.counter_q('若 a 是整數，則 3a＋1 是偶數', lambda x, _: (3 * x + 1) % 2 == 1, [(2, 0), (1, 0), (3, 0), (-1, 0)], lambda q: f'$a={q[0]}$')))
    items.append(('反例：若 a＞b，則 a²＞b²', E.counter([(-2, -5), (6, 2), (5, -2), (-5, -2)])))
    items.append(('反例：若 a＞b，則 a²＞b²', E.counter([(0, -1), (1, 0), (4, 3), (-1, 0)])))
    return items


def new_ultimate():
    items = []
    for args in [(25, 30), (20, 24)]:
        items.append(('例 1：等腰三角形兩腰上的高（面積）', A.alt_len(*args)))
    for args in [(8, 6), (7, 3), (9, 3)]:
        items.append(('例 2：兩個正方形的線段長', B.sq_len(*args)))
    for args in [(12, 4, 9), (10, 5, 6), (6, 3, 4)]:
        items.append(('例 3：相似三角形的對應邊', B.r3_len(*args)))
    for args in [(8, 2), (15, 5), (6, 2)]:
        items.append(('隨堂：正三角形中的相似與長度', B.eq_apq_len(*args)))
    for s in (8, 12, 22):
        items.append(('例 5：摺紙的長度', C.fold_qe(s)))
    for args in [(12, 'ER'), (15, 'BR'), (18, 'ER')]:
        items.append(('隨堂：BR＝2ER', C.fold_br(*args)))
    for args in [(33, 56, 65, 'times'), (7, 24, 25, 'box'), (28, 45, 53, 'times')]:
        items.append(('例 7：直角三角形三邊的倍數關係', E.ex7(*args)))
    items.append(('隨堂：(k＋n)²－k² 是倍數', E.mult_q((k + 5) ** 2 - k ** 2, '(k+5)^2-k^2', 5, wrong=(2 * k + 1, k + 5, 2 * k + 25))))
    items.append(('隨堂：(k＋n)²－k² 是倍數', E.mult_q((k + 6) ** 2 - k ** 2, '(k+6)^2-k^2', 12, wrong=(k + 6, 2 * k + 6, k + 1))))
    items.append(('自我評量 5：化簡後提出公因數', E.mult_q((6 * p + 1) ** 2 - 25, '(6p+1)^2-25', 12, var=p, cond='$p$ 是正整數', wrong=(3 * p ** 2 + p + 2, 3 * p ** 2 + p, 6 * p ** 2 + p - 2))))
    items.append(('例 6：奇數的平方化成 2(□)＋1', D.odd_square_q(5, '', '2k+5')))
    items.append(('奇數、偶數相乘的證明', D.product_q((2 * m + 3) * (2 * n + 1), '(2m+3)(2n+1)', True)))
    return items


# ───────── 分析題 ─────────
def analysis(stem, options, explanation, hint, reason=None, figure=None):
    return dict(kind='analysis', stem=stem, options=options, reason=reason, explanation=explanation, hint=hint, figure=figure)


def check_analysis(v, where, geo):
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o[0] for o in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o[1]) for o in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
    assert v['hint'] and v['explanation']
    if geo:
        assert v.get('figure'), f'{where}：幾何題要附圖'


def analysis_json(v):
    out = dict(stem=v['stem'], **({'figure': v['figure']} if v.get('figure') else {}), options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


def circular(kind):
    """幾何證明找錯（一）。"""
    if kind == 'mid':
        q = L.frac_iso(0.5, 10, 9)
        fig = L.draw(q, polys=[('ABC', A.PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)])
        stem = (r'$D$、$E$ 是等腰 $\triangle ABC$（$\overline{AB}=\overline{AC}$）兩腰的中點。小明證 $\overline{BE}=\overline{CD}$：' + '\n'
                + r'① $\overline{AB}=\overline{AC}$（已知）　② $\overline{BE}=\overline{CD}$（已知）　③ $\angle A=\angle A$（共用角）' + '\n'
                + r'④ $\triangle ABE\cong\triangle ACD$（SAS）' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [(r'第②步錯：$\overline{BE}=\overline{CD}$ 是要證的結論，應改成 $\overline{AE}=\overline{AD}$（兩腰的一半）', True),
                (r'第①步錯：$\overline{AB}=\overline{AC}$ 要先證明', False), (r'第③步錯：應改成 $\angle B=\angle C$', False), ('四步都對', False)]
        exp = r'要證的 $\overline{BE}=\overline{CD}$ 不能當條件。由中點：$\overline{AE}=\frac{1}{2}\overline{AC}=\frac{1}{2}\overline{AB}=\overline{AD}$，再配 $\overline{AB}=\overline{AC}$、$\angle A$ 共用，SAS。'
    elif kind == 'sq':
        q = L.squares(5, 2.4)
        fig = L.draw(q, polys=[('ABCD', A.YELLOW), ('AEFG', A.PEACH)], segs=['DE', 'BG'])
        stem = (r'正方形 $ABCD$、$AEFG$，$E$ 在 $\overline{AB}$ 上。小美證 $\overline{DE}=\overline{BG}$：' + '\n'
                + r'① $\overline{AE}=\overline{AG}$　② $\overline{AD}=\overline{AB}$　③ $\overline{DE}=\overline{BG}$' + '\n'
                + r'④ $\triangle ADE\cong\triangle ABG$（SSS），故 $\overline{DE}=\overline{BG}$' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [(r'第③步錯：用了要證的結論，應改成 $\angle DAE=\angle BAG=90^\circ$，再用 SAS', True),
                (r'第①步錯：$\overline{AE}$ 和 $\overline{AG}$ 不一定相等', False), ('第④步錯：SSS 改成 ASA 就對了', False), ('四步都對', False)]
        exp = r'第③步正是要證的事。正方形的內角都是 $90^\circ$：$\angle DAE=\angle BAG$，夾在兩組等邊之間，SAS 得全等，再由對應邊相等得到 $\overline{DE}=\overline{BG}$。'
    else:
        q = L.alt_iso(10, 9)
        fig = L.draw(q, polys=[('ABC', A.YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)])
        stem = (r'等腰 $\triangle ABC$（$\overline{AB}=\overline{AC}$），$\overline{BD}$、$\overline{CE}$ 是兩腰上的高。小安證 $\overline{BD}=\overline{CE}$：' + '\n'
                + r'① 直角 $\triangle ABD$、$\triangle ACE$ 中，斜邊 $\overline{AB}=\overline{AC}$　② 股 $\overline{BD}=\overline{CE}$' + '\n'
                + r'③ $\triangle ABD\cong\triangle ACE$（RHS），故 $\overline{BD}=\overline{CE}$' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [(r'第②步錯：用了要證的結論，應改用 $\angle A$ 共用、直角，以 AAS 證全等', True),
                (r'第①步錯：$\overline{AB}$ 不是斜邊', False), ('第③步錯：RHS 改成 SSS 就對了', False), ('三步都對', False)]
        exp = r'$\overline{BD}=\overline{CE}$ 是要證的。課本例 1：$\angle A=\angle A$（共用角）、$\angle ADB=\angle AEC=90^\circ$、$\overline{AB}=\overline{AC}$，AAS。'
    return analysis(stem, opts, exp, '這一行的「已知」是題目給的嗎？還是要證明的那一句？', figure=fig)


def ssa(kind):
    """找錯：兩邊和一個不是夾角的角，當成 SAS。"""
    if kind == 1:
        Aa, Bb, Cc = (1.6, 3.0), (0.0, 0.0), (4.6, 0.0)
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': (Aa[0] + 6.2, Aa[1]), 'E': (6.2, 0.0), 'F': (Cc[0] + 6.2, 0.0)}
        fig = L.draw(q, polys=[('ABC', A.YELLOW), ('DEF', A.YELLOW)], ticks=[('AB', 1), ('DE', 1), ('AC', 2), ('DF', 2)], arcs=[('ABC', None), ('DEF', None)])
        assert L.criterion('ABC', sides=['AB', 'AC'], angles=['B']) is None
        stem = (r'小華寫：① $\overline{AB}=\overline{DE}$　② $\overline{AC}=\overline{DF}$　③ $\angle B=\angle E$' + '\n' + r'④ 所以 $\triangle ABC\cong\triangle DEF$（SAS）' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第④步錯：$\angle B$ 不是 $\overline{AB}$、$\overline{AC}$ 的夾角；要 $\angle A=\angle D$ 才能用 SAS'
    elif kind == 2:
        Aa, Bb, Cc = (0.8, 3.2), (0.0, 0.0), (4.4, 0.0)
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': (Aa[0] + 6.2, Aa[1]), 'E': (6.2, 0.0), 'F': (Cc[0] + 6.2, 0.0)}
        fig = L.draw(q, polys=[('ABC', A.BLUE), ('DEF', A.BLUE)], ticks=[('BC', 1), ('EF', 1), ('AC', 2), ('DF', 2)], arcs=[('BAC', None), ('EDF', None)])
        assert L.criterion('ABC', sides=['BC', 'AC'], angles=['A']) is None
        stem = (r'小美寫：① $\overline{BC}=\overline{EF}$　② $\overline{AC}=\overline{DF}$　③ $\angle A=\angle D$' + '\n' + r'④ 所以 $\triangle ABC\cong\triangle DEF$（SAS）' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第④步錯：$\angle A$ 不是 $\overline{BC}$、$\overline{AC}$ 的夾角；要 $\angle C=\angle F$ 才能用 SAS'
    else:
        Aa, Bb, Cc = (1.2, 3.4), (0.0, 0.0), (4.8, 0.0)
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': (Aa[0] + 6.2, Aa[1]), 'E': (6.2, 0.0), 'F': (Cc[0] + 6.2, 0.0)}
        fig = L.draw(q, polys=[('ABC', A.PEACH), ('DEF', A.PEACH)], ticks=[('AB', 1), ('DE', 1), ('BC', 2), ('EF', 2)], arcs=[('BCA', None), ('EFD', None)])
        assert L.criterion('ABC', sides=['AB', 'BC'], angles=['C']) is None
        stem = (r'小安寫：① $\overline{AB}=\overline{DE}$　② $\overline{BC}=\overline{EF}$　③ $\angle C=\angle F$' + '\n' + r'④ 所以 $\triangle ABC\cong\triangle DEF$（SAS）' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第④步錯：$\angle C$ 不是 $\overline{AB}$、$\overline{BC}$ 的夾角；要 $\angle B=\angle E$ 才能用 SAS'
    opts = [(fix, True), ('第①步錯：兩邊要用 SSS 證明', False), ('第③步錯：角要寫成兩個', False), ('四步都對', False)]
    return analysis(stem, opts, 'SAS 的角一定要夾在兩組相等的邊之間。兩邊和其中一邊的對角相等（SSA）不一定全等，不是全等性質。', '找出兩組相等的邊共用的那個頂點：夾角在哪裡？', figure=fig)


def sim_corr(kind):
    """幾何證明找錯（三）。"""
    if kind == 'trap':
        q = {'A': (1.0, 3.0), 'D': (4.0, 3.0), 'B': (0.0, 0.0), 'C': (6.0, 0.0)}
        q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
        fig = L.draw(q, polys=[('ABCD', A.PEACH)], segs=['AC', 'BD'])
        wrong, right = ('AOD', 'BOC'), ('AOD', 'COB')
        stem = (r'梯形 $ABCD$ 中 $\overline{AD}\,//\,\overline{BC}$、$\overline{AB}\ne\overline{CD}$（不是等腰梯形），對角線交於 $O$。小華：① $\angle OAD=\angle OCB$（內錯角）' + '\n'
                + r'② $\angle AOD=\angle COB$（對頂角）　③ $\triangle AOD\sim\triangle BOC$（AA）' + '\n'
                + r'④ 所以 $\overline{AD}:\overline{BC}=\overline{OD}:\overline{OC}$' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第③步錯：$A$ 對 $C$、$D$ 對 $B$，應寫 $\triangle AOD\sim\triangle COB$，④ 改成 $\overline{AD}:\overline{CB}=\overline{OD}:\overline{OB}$'
    elif kind == 'share':
        P, Q, R = (2.0, 5.0), (0.0, 0.0), (7.0, 0.0)
        ps = L.dist(P, Q) ** 2 / L.dist(P, R)
        q = {'P': P, 'Q': Q, 'R': R, 'S': L.lerp(P, R, ps / L.dist(P, R))}
        assert L.close(L.ang(q['P'], q['Q'], q['S']), L.ang(q['P'], q['R'], q['Q']))
        fig = L.draw(q, polys=[('PQR', A.YELLOW)], segs=['QS'], arcs=[('PQS', None, 22), ('QRP', None, 22)])
        wrong, right = ('PQS', 'PQR'), ('PQS', 'PRQ')
        stem = (r'$S$ 在 $\triangle PQR$ 的 $\overline{PR}$ 上，$\angle PQS=\angle R$。小安：① $\angle P$ 共用　② $\angle PQS=\angle R$' + '\n'
                + r'③ $\triangle PQS\sim\triangle PQR$（AA）　④ 所以 $\overline{PS}:\overline{PR}=\overline{QS}:\overline{QR}$' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第③步錯：$Q$ 對 $R$，應寫 $\triangle PQS\sim\triangle PRQ$，④ 改成 $\overline{PS}:\overline{PQ}=\overline{QS}:\overline{RQ}$'
    else:
        Aa, Bb, Cc = (2.0, 5.0), (0.0, 0.0), (7.0, 0.0)
        AB, AC = L.dist(Aa, Bb), L.dist(Aa, Cc)
        ad = 0.45 * AC
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': L.lerp(Aa, Bb, ad / AB), 'E': L.lerp(Aa, Cc, ad * AB / AC / AC)}
        fig = L.draw(q, polys=[('ABC', A.YELLOW), ('ADE', A.PEACH)], arcs=[('ADE', None, 20), ('BCA', None, 20)])
        wrong, right = ('ADE', 'ABC'), ('ADE', 'ACB')
        stem = (r'$D$、$E$ 在 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 上，$\overline{AB}\ne\overline{AC}$，$\angle ADE=\angle C$。小安：① $\angle A$ 共用　② $\angle ADE=\angle C$' + '\n'
                + r'③ $\triangle ADE\sim\triangle ABC$（AA）　④ 所以 $\overline{AD}:\overline{AB}=\overline{AE}:\overline{AC}$' + '\n' + '哪一步開始錯、應該怎麼改？')
        fix = r'第③步錯：$D$ 對 $C$，應寫 $\triangle ADE\sim\triangle ACB$，④ 改成 $\overline{AD}:\overline{AC}=\overline{AE}:\overline{AB}$'
    assert not L.similar(q, *wrong) and L.similar(q, *right)
    # 第 8 次複審：等腰梯形、等腰三角形時原稿的相似式也成立，題幹要寫明排除（share 的錯式需要 ∠PQS＝∠PQR，S 在 PR 內部時不可能）
    assert kind == 'share' or chr(92) + 'ne' in stem, kind
    opts = [(fix, True), ('第①步錯：兩個角不相等', False), ('第②步錯：直角不能用', False), ('每一步都對', False)]
    return analysis(stem, opts, '相似式的頂點順序要照相等的角排；順序寫錯，後面寫的「對應邊成比例」也跟著錯。', '先找出哪一個頂點對哪一個頂點（看相等的角在哪裡）。', figure=fig)


def pgram_judge(kind):
    if kind == 'trap':
        Aq, Bq, Cq, Dq = C.TRAP
        q = {'A': Aq, 'B': Bq, 'C': Cq, 'D': Dq}
        assert C.parallel(Aq, Dq, Bq, Cq) and L.close(L.dist(Aq, Bq), L.dist(Cq, Dq)) and not C.is_pgram(C.TRAP)
        fig = L.draw(q, polys=[('ABCD', A.PEACH)])
        stem = r'四邊形 $ABCD$ 中，$\overline{AD}\,//\,\overline{BC}$ 而且 $\overline{AB}=\overline{CD}$。$ABCD$ 一定是平行四邊形嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [('不一定：只知道 AD // BC 和 AB＝CD，不是同一雙對邊又平行又相等', True),
                ('不一定：AB 和 CD 一定平行，只是長度不一定相等', False),
                ('一定是：一雙對邊平行、另一雙對邊相等就夠了', False),
                ('一定不是：兩雙對邊的條件不一樣，不可能是平行四邊形', False)]
        exp = '同一雙對邊平行且相等才是平行四邊形；等腰梯形 AD // BC、AB＝CD，卻不是平行四邊形（但平行四邊形也符合，所以不是「一定不是」）。'
    elif kind == 'ex4':
        q = {'A': (1.0, 3.0), 'B': (0.0, 0.0), 'C': (6.0, 0.0), 'D': (7.0, 3.0)}
        assert C.is_pgram([q['A'], q['B'], q['C'], q['D']])
        fig = L.draw(q, polys=[('ABC', A.BLUE), ('ACD', A.PEACH)], arcs=[('CAD', '1', 20), ('ACB', '2', 20)])
        stem = r'四邊形 $ABCD$ 中，$\angle 1=\angle 2$，而且 $\triangle ABC$ 的面積等於 $\triangle ACD$ 的面積。$ABCD$ 一定是平行四邊形嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [('一定是：AD // BC，兩三角形同高，面積相等推得 AD＝BC，一雙對邊平行且相等', True),
                ('一定是：∠1＝∠2 推得 AB // CD，再加上面積相等', False),
                ('一定是：面積相等的四邊形都是平行四邊形', False),
                ('不一定：只有一組角相等，推不出任何一雙對邊平行', False)]
        exp = '課本例 4：∠1＝∠2 是內錯角相等，所以 AD // BC；兩平行線間的距離 h 相同，½×BC×h＝½×AD×h，AD＝BC。同一雙對邊平行且相等。'
    else:
        q = {'A': (1.4, 3.6), 'B': (0.0, 0.0), 'C': (6.0, 0.0), 'D': (7.4, 3.6)}
        q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
        assert C.is_pgram([q['A'], q['B'], q['C'], q['D']])
        fig = L.draw(q, polys=[('ABCD', A.PEACH)], segs=['AC', 'BD'])
        stem = r'四邊形 $ABCD$ 的對角線交於 $O$，$\triangle AOB$、$\triangle BOC$、$\triangle COD$、$\triangle AOD$ 的面積都相等。$ABCD$ 一定是平行四邊形嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [('一定是：等高的三角形面積相等推得 AO＝CO、BO＝DO，兩對角線互相平分', True),
                ('一定是：四塊面積相等，所以四塊三角形全等', False),
                ('一定是：四塊面積相等，所以兩條對角線互相垂直', False),
                ('不一定：面積相等推不出任何線段相等', False)]
        exp = '課本 p.138 隨堂：△AOB 和 △AOD 同高（A 到 BD），面積相等推得 BO＝DO；△AOD 和 △COD 同高，推得 AO＝CO。兩對角線互相平分。'
    return analysis(stem, opts, exp, '先找出能用的判別性質：哪一雙對邊、或對角線的哪個關係？', figure=fig)


def alg_err(kind):
    if kind == 'same':
        stem = ('小華證明「奇數＋偶數＝奇數」：' + '\n' + r'① 設 $a=2k+1$、$b=2k$（$k$ 是整數）' + '\n' + r'② $a+b=4k+1=2(2k)+1$' + '\n' + r'③ $2k$ 是整數，所以 $a+b$ 是奇數' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [('第①步錯：兩數用同一個 k，只證到相鄰的兩數；應設 a＝2m＋1、b＝2n', True), ('第②步錯：4k＋1 不能寫成 2(2k)＋1', False), ('第③步錯：2k 不是整數', False), ('三步都對', False)]
        exp = '課本動動腦：任意的兩個數彼此沒有關係，要用不同的字母。正確：(2m＋1)＋2n＝2(m＋n)＋1。'
        assert L.same(4 * k + 1, 2 * (2 * k) + 1)
    elif kind == 'factor':
        # 第 7 次複審：(k＋2)²－k²＝4(k＋1) 已在 e-ex7-practice 公布，換成課堂沒出現的 (k＋8)²－k²
        stem = (r'小美證明「$k$ 是正整數，$(k+8)^2-k^2$ 是 16 的倍數」：' + '\n' + r'① $(k+8)^2-k^2=(k+8+k)(k+8-k)$' + '\n' + r'② $=(2k+8)\times8=16k+8$' + '\n' + '③ 所以是 16 的倍數' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [(r'第②步錯：$(2k+8)\times8=16k+64=16(k+4)$', True), (r'第①步錯：平方差公式用錯', False), ('第③步錯：應該是 8 的倍數', False), ('三步都對', False)]
        exp = r'$(2k+8)\times8=16k+64=16(k+4)$，$k+4$ 是正整數，所以是 $16$ 的倍數。$16k+8$ 反而不是 $16$ 的倍數。'
        assert L.same((k + 8) ** 2 - k ** 2, 16 * (k + 4)) and not L.same((k + 8) ** 2 - k ** 2, 16 * k + 8)
    else:
        stem = ('小安證明「奇數的平方是奇數」：' + '\n' + r'① 設 $a=2k+1$（$k$ 是整數）' + '\n' + r'② $a^2=4k^2+4k+1$' + '\n' + r'③ $=4(k^2+k)+1$，所以 $a^2$ 是 4 的倍數' + '\n' + '哪一步開始錯、應該怎麼改？')
        opts = [(r'第③步錯：$4(k^2+k)+1$ 是 4 的倍數加 1，應寫成 $2(2k^2+2k)+1$，是奇數', True), (r'第②步錯：展開少了 $2k$', False), ('第①步錯：奇數要設成 2k', False), ('三步都對', False)]
        exp = r'$4(k^2+k)+1=2(2k^2+2k)+1$，是 $2\times$整數 $+1$，所以是奇數（例 6）；它除以 $4$ 餘 $1$，不是 $4$ 的倍數。'
        assert L.same((2 * k + 1) ** 2, 2 * (2 * k ** 2 + 2 * k) + 1)
    return analysis(stem, opts, exp, '每一步都檢查：假設是不是「任意」？等號兩邊展開後一樣嗎？結論和式子的形式對得上嗎？')


def square_judge(kind):
    if kind == 'pos':
        stem = r'已知 $a$、$b$ 是正數，$a>b$。$a^2>b^2$ 一定成立嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [(r'一定成立：$a^2-b^2=(a+b)(a-b)$，兩個括號都是正數', True),
                (r'一定成立：$a^2-b^2=(a-b)^2>0$', False),
                (r'不一定：$a=-1$、$b=-2$ 是反例', False),
                ('一定成立：a、b 都是整數，平方後大小不變', False)]
        exp = r'例 8：$a+b>0$、$a-b>0$，$(a+b)(a-b)>0$，$a^2>b^2$。$a=-1$、$b=-2$ 不符合「正數」的條件；$a^2-b^2\ne(a-b)^2$。'
        assert not L.same(a ** 2 - k ** 2, (a - k) ** 2)
    elif kind == 'any':
        stem = r'已知 $a>b$（$a$、$b$ 可以是任何數）。$a^2>b^2$ 一定成立嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [(r'不一定：$a+b$ 可能是負數，這時 $(a+b)(a-b)$ 不一定是正的', True),
                (r'一定成立：$a-b>0$，所以 $(a+b)(a-b)$ 一定是正的', False),
                ('一定成立：較大的數平方一定較大', False),
                (r'一定不成立：$a+b$ 一定是負數', False)]
        exp = r'課本 p.145 自我檢核 3：反例 $a=-1$、$b=-2$。$a+b$ 可能是負數，乘積就不一定是正的。$a=3$、$b=2$ 時 $a^2>b^2$ 成立，不是反例。'
        assert -1 > -2 and (-1) ** 2 < (-2) ** 2
    else:
        stem = r'已知 $a$、$b$ 是正數，$a^2>b^2$。$a>b$ 一定成立嗎？'
        # 第 7 次複審：判斷和理由合併成一道單選（分兩段時，理由會連同首段一起送出、直接決定判斷）
        opts = [(r'一定成立：$(a+b)(a-b)>0$ 且 $a+b>0$，所以 $a-b>0$', True),
                (r'一定成立：$a^2>b^2$ 就是 $a>b$ 的意思', False),
                (r'不一定：$a=-3$、$b=2$ 是反例', False),
                (r'不一定：$a-b$ 可能是負數', False)]
        exp = r'例 8 隨堂：$a^2-b^2=(a+b)(a-b)>0$，又 $a+b>0$，所以 $a-b>0$，$a>b$。$a=-3$ 不符合「正數」。'
    return analysis(stem, opts, exp, r'把 $a^2-b^2$ 分解成 $(a+b)(a-b)$，看兩個括號的正負。')


ANALYSIS = [
    ('幾何證明找錯（一）', [circular('mid'), circular('sq'), circular('alt')], True),
    ('幾何證明找錯（二）', [ssa(1), ssa(2), ssa(3)], True),
    ('幾何證明找錯（三）', [sim_corr('trap'), sim_corr('share'), sim_corr('ade')], True),
    ('判斷＋理由（幾何）', [pgram_judge('trap'), pgram_judge('ex4'), pgram_judge('diag')], True),
    ('代數證明找錯', [alg_err('same'), alg_err('factor'), alg_err('square')], False),
    ('判斷＋理由（代數）', [square_judge('pos'), square_judge('any'), square_judge('inv')], False),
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
                for kk, v in enumerate(s['variants'], 1):
                    where = f'{lesson}-{sid}-{kk}'
                    check_item(v, where)
                    pools[kind].append(dict(id=where, topic=s['topic'], **item_json(v)))
        assert len(kinds['attack'] + kinds['shield'] + kinds['ultimate']) == len(slots) == 10, f'{lesson}：每個題位都要分配'
    for lesson in FROM_LESSONS:
        bank = json.loads((ROOT / 'content/quizzes' / f'{lesson}.json').read_text(encoding='utf8'))
        for s in bank['slots']:
            for kk, v in enumerate(s['variants'], 1):
                mine = next((x for pl in pools.values() for x in pl if x['id'] == f"{lesson}-{s['id']}-{kk}"), None)
                assert mine, f"{lesson}-{s['id']}-{kk} 沒有放進魔王戰"
                assert {key: mine[key] for key in v} == v, f"{lesson}-{s['id']}-{kk} 和 content/quizzes 的題目不一樣（先重跑課後檢核產生器）"

    GEO = {'平行線截角（證明的理由）', '往外作正方形的角', '隨堂：往外作正三角形的角', '例 3：長方形中的角', '同一頂點的三角形面積', '平行四邊形的判別條件',
           '例 1：等腰三角形兩腰上的高（面積）', '例 2：兩個正方形的線段長', '例 3：相似三角形的對應邊', '隨堂：正三角形中的相似與長度', '例 5：摺紙的長度', '隨堂：BR＝2ER', '例 7：直角三角形三邊的倍數關係'}
    NEW = {'attack': new_attack(), 'shield': new_shield(), 'ultimate': new_ultimate()}
    for kind, items in NEW.items():
        for i, (topic, v) in enumerate(items, 1):
            where = f'new-{kind}-{topic}-{i}'
            check_item(v, where)
            if topic in GEO:
                assert v.get('figure'), f'{where}：幾何題要附圖'
            pools[kind].append(dict(id=where, topic=topic, **item_json(v)))

    for topic, items, geo in ANALYSIS:
        for kk, v in enumerate(items, 1):
            where = f'new-analysis-{topic}-{kk}'
            check_analysis(v, where, geo)
            pools['analysis'].append(dict(id=where, topic=topic, **analysis_json(v)))

    ids = [x['id'] for pl in pools.values() for x in pl]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    keys = [(x['stem'], tuple(x['options'])) for pl in pools.values() for x in pl]
    dup = {kk for kk in keys if keys.count(kk) > 1}
    assert not dup, f'重複的題目：{list(dup)[:3]}'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4

    out = dict(
        hostLesson='g9-3-1e',
        title='3-1 證明與推理：魔王戰',
        section='3-1',
        source='九年級 3-1(1)～(5) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；範圍含八年級全等、平行四邊形、乘法公式與九上 1-3 相似；答案已核算',
        pools=pools,
    )
    path = ROOT / 'content/raids' / 'g9-3-1e.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 3-1 魔王戰題庫：' + '、'.join(f'{kk} {len(v)} 題' for kk, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
