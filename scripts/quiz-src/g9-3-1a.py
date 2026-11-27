r"""3-1(1) 幾何證明的意義與寫法：課後形成性評量題庫（10 個題位 × 3 題換數字或換情境，四選一，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1a.py
範圍：這一堂的已知條件／求證結論、逆推分析（要證什麼先證哪兩個三角形全等）、證明的書寫順序與理由
（已知、共用邊、共用角、對頂角、對應邊相等）、例 1 等腰三角形兩腰上的高（含 Hint 的面積法）、隨堂兩腰的中點；
先備：八年級三角形全等性質（SSS、SAS、ASA、AAS、RHS）、等腰三角形、平行線截角性質、畢氏定理。
不用相似（3-1(2) 例 3）、平行四邊形的判別（3-1(3)）、代數證明（3-1(4)(5)）。
核算：全等性質由條件的位置判定（lib.criterion）；「哪兩個三角形全等」「對應邊」用座標數值核對；書寫順序用步驟的依賴關係核對；
數值題由題目的同一組數字算出答案。附圖都用題目的數字照比例畫。
"""
import importlib.util
import sys
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, nsimplify, sqrt  # noqa: E402

from quizlib import export, raw, slot, statement, value, with_figure  # noqa: E402

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location('g931lib', HERE / 'g9-3-1-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
from geom import BLUE, LILAC, PEACH, YELLOW  # noqa: E402


def OL(s):
    return rf'\overline{{{s}}}'


def T(s):
    return rf'\triangle {s}'


def N(x):
    """數值選項：整數或有限小數。"""
    v = nsimplify(x)
    t = str(v) if v.q == 1 else f'{float(v):g}'
    return raw(f'${t}$', v)


def pick(correct, cands):
    out, seen = [N(correct)], [nsimplify(correct)]
    for c in cands:
        c = nsimplify(c)
        if c > 0 and all(c != s for s in seen):
            out.append(N(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


# ───────── 1. 已知條件與求證結論 ─────────
def given_q(kind):
    if kind == 'mid':
        q = L.iso_pts(10, 12)
        q['M'] = (0.0, 0.0)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AM'], ticks=[('AB', 1), ('AC', 1), ('BM', 2), ('CM', 2)])
        stem = rf'如圖，$\triangle ABC$ 中 ${OL("AB")}={OL("AC")}$，$M$ 是 ${OL("BC")}$ 的中點。求證：${OL("AM")}\perp{OL("BC")}$。下列哪一組是這一題的「已知條件」？'
        given = {'AB=AC', 'BM=CM'}
        opts = [({'AB=AC', 'BM=CM'}, rf'${OL("AB")}={OL("AC")}$、${OL("BM")}={OL("CM")}$'),
                ({'AM⊥BC'}, rf'${OL("AM")}\perp{OL("BC")}$'),
                ({'∠BAM=∠CAM'}, r'$\angle BAM=\angle CAM$'),
                ({'△ABM≅△ACM'}, rf'${T("ABM")}\cong{T("ACM")}$')]
        exp = '題目給的才是已知條件：AB＝AC，M 是中點所以 BM＝CM。AM⊥BC 是要證的結論；∠BAM＝∠CAM、△ABM≅△ACM 是推理過程中才得到的。'
    elif kind == 'par':
        q = {'A': (0, 4), 'B': (7, 4), 'C': (9, 0), 'D': (2, 0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['BD'], ticks=[('AB', 1), ('CD', 1)])
        stem = rf'如圖，四邊形 $ABCD$ 中 ${OL("AB")}\,//\,{OL("CD")}$ 且 ${OL("AB")}={OL("CD")}$。求證：${OL("AD")}={OL("BC")}$。下列哪一組是這一題的「已知條件」？'
        given = {'AB//CD', 'AB=CD'}
        opts = [({'AB//CD', 'AB=CD'}, rf'${OL("AB")}\,//\,{OL("CD")}$、${OL("AB")}={OL("CD")}$'),
                ({'AD=BC'}, rf'${OL("AD")}={OL("BC")}$'),
                ({'AD//BC'}, rf'${OL("AD")}\,//\,{OL("BC")}$'),
                ({'△ABD≅△CDB'}, rf'${T("ABD")}\cong{T("CDB")}$')]
        exp = '題目給的是 AB // CD、AB＝CD。AD＝BC 是要證的結論；AD // BC、△ABD≅△CDB 都要推理之後才知道。'
    else:
        q = {'E': (0, 0), 'A': (-3.2, -1.4), 'B': (3.2, 1.4), 'C': (-2.6, 1.6), 'D': (2.6, -1.6)}
        fig = L.draw(q, segs=['AB', 'CD', 'AC', 'BD'], ticks=[('AE', 1), ('BE', 1), ('CE', 2), ('DE', 2)])
        stem = rf'如圖，${OL("AB")}$ 與 ${OL("CD")}$ 互相平分於 $E$ 點。求證：$\angle A=\angle B$。下列哪一組是這一題的「已知條件」？'
        given = {'AE=BE', 'CE=DE'}
        opts = [({'AE=BE', 'CE=DE'}, rf'${OL("AE")}={OL("BE")}$、${OL("CE")}={OL("DE")}$'),
                ({'∠A=∠B'}, r'$\angle A=\angle B$'),
                ({'∠AEC=∠BED'}, r'$\angle AEC=\angle BED$'),
                ({'AC=BD'}, rf'${OL("AC")}={OL("BD")}$')]
        exp = '互相平分就是 AE＝BE、CE＝DE（課本 p.145 自我檢核 1）。∠A＝∠B 是要證的結論；∠AEC＝∠BED 是對頂角，是「已確認性質」不是題目給的；AC＝BD 要證明才知道。'
    return with_figure(statement(stem, [(t, s == given) for s, t in opts], exp), fig)


# ───────── 2. 判斷全等性質（由條件的位置） ─────────
POOL = ['SSS', 'SAS', 'ASA', 'AAS', 'RHS']


def crit_q(kind):
    if kind == 'SAS':
        A, B, C = (1.0, 3.4), (0.0, 0.0), (4.2, 0.0)
        tri = dict(sides=['AB', 'AC'], angles=['A'])
        marks = dict(ticks=[('AB', 1), ('DE', 1), ('AC', 2), ('DF', 2)], arcs=[('BAC', None), ('EDF', None)])
        words = rf'${OL("AB")}={OL("DE")}$、${OL("AC")}={OL("DF")}$、$\angle A=\angle D$'
    elif kind == 'AAS':
        A, B, C = (1.2, 3.2), (0.0, 0.0), (4.4, 0.0)
        tri = dict(sides=['AC'], angles=['A', 'B'])
        marks = dict(ticks=[('AC', 1), ('DF', 1)], arcs=[('BAC', None), ('EDF', None), ('ABC', None, 16), ('ABC', None, 21), ('DEF', None, 16), ('DEF', None, 21)])
        words = rf'$\angle A=\angle D$、$\angle B=\angle E$、${OL("AC")}={OL("DF")}$'
    else:
        A, B, C = (4.0, 3.0), (0.0, 0.0), (4.0, 0.0)
        tri = dict(sides=['AB', 'AC'], angles=['C'], right='C')
        marks = dict(ticks=[('AB', 1), ('DE', 1), ('AC', 2), ('DF', 2)], rights=['ACB', 'DFE'])
        words = rf'$\angle C=\angle F=90^\circ$、${OL("AB")}={OL("DE")}$、${OL("AC")}={OL("DF")}$'
    sh = 6.2
    q = {'A': A, 'B': B, 'C': C, 'D': (A[0] + sh, A[1]), 'E': (B[0] + sh, B[1]), 'F': (C[0] + sh, C[1])}
    assert L.congruent(q, 'ABC', 'DEF')
    ans = L.criterion('ABC', **tri)
    assert ans == kind
    fig = L.draw(q, polys=[('ABC', YELLOW), ('DEF', YELLOW)], **marks)
    others = [x for x in POOL if x != ans][:3] if ans != 'SAS' else ['ASA', 'AAS', 'RHS']
    opts = [(ans, True)] + [(x, x == ans) for x in others]
    reason = {'SAS': '兩邊和它們的夾角 ∠A 對應相等', 'AAS': '兩角和其中一角的對邊對應相等（AC 不在 ∠A、∠B 之間，不是 ASA）', 'RHS': '兩個直角三角形的斜邊和一股對應相等'}[kind]
    return with_figure(statement(rf'如圖，$\triangle ABC$ 和 $\triangle DEF$ 中，{words}。直接使用這三個條件，可以用哪一個全等性質說明 $\triangle ABC\cong\triangle DEF$？', opts,
                                 f'{reason}，所以是 {ans} 全等性質。判斷時先看相等的角是不是夾在兩邊之間，或相等的邊是不是夾在兩角之間。'), fig)


# ───────── 3. 每一行的理由 ─────────
REASONS = ['共用邊', '共用角', '對頂角相等', '已知', '對應邊相等']


def reason_q(kind):
    if kind == 'side':
        # 第 6 次複審：不用課堂 a-analyze 的等腰三角形與 AD＝AD（課堂選項已印「AD＝AD（共用邊）」），換成四邊形 GHJK 的對角線
        q = {'G': (0.0, 4.2), 'H': (-2.6, 1.2), 'J': (0.0, -1.4), 'K': (2.6, 1.2)}
        fig = L.draw(q, polys=[('GHJK', PEACH)], segs=['GJ'], ticks=[('GH', 1), ('GK', 1), ('HJ', 2), ('KJ', 2)])
        stem = rf'如圖，四邊形 $GHJK$ 中 ${OL("GH")}={OL("GK")}$、${OL("HJ")}={OL("KJ")}$。證明時寫「在 $\triangle GHJ$ 和 $\triangle GKJ$ 中，${OL("GJ")}={OL("GJ")}$」，這一行直接引用的理由是？'
        ans, line = '共用邊', 'GJ 是兩個三角形共有的一邊'
        assert L.has_side('GHJ', 'GJ') and L.has_side('GKJ', 'GJ') and L.congruent(q, 'GHJ', 'GKJ')
    elif kind == 'angle':
        # 用自己的字母（K、L、M、U、V）：題位 q4 會問「△ABD 和 △ACE」，這裡不能印出同名的兩個三角形（第三輪複審）
        q = {'K': (0.0, 5.0), 'L': (-3.0, 0.0), 'M': (3.0, 0.0)}
        q['U'] = (q['K'][0] + 0.45 * (q['L'][0] - q['K'][0]), q['K'][1] + 0.45 * (q['L'][1] - q['K'][1]))
        q['V'] = (-q['U'][0], q['U'][1])
        fig = L.draw(q, polys=[('KLM', YELLOW)], segs=['LV', 'MU'], ticks=[('KL', 1), ('KM', 1)], arcs=[('KLV', None, 20), ('KMU', None, 20)])
        stem = r'如圖，$U$、$V$ 分別在 $\overline{KL}$、$\overline{KM}$ 上，$\overline{KL}=\overline{KM}$，$\angle KLV=\angle KMU$。證明時寫「在 $\triangle KLV$ 和 $\triangle KMU$ 中，$\angle K=\angle K$」，這一行直接引用的理由是？'
        ans, line = '共用角', '∠LKV 和 ∠MKU 是同一個角'
        assert L.close(L.ang(q['L'], q['K'], q['V']), L.ang(q['M'], q['K'], q['U'])) and L.congruent(q, 'KLV', 'KMU')
    else:
        q = {'A': (1, 9), 'B': (2, 2), 'C': (9, 9), 'D': (8, 2), 'E': (5, 5)}
        fig = L.draw(q, polys=[('ABE', BLUE), ('CDE', PEACH)], arcs=[('AEB', None), ('CED', None)])
        stem = r'如圖，$\overline{AD}$ 與 $\overline{BC}$ 交於 $E$。證明時寫「在 $\triangle ABE$ 和 $\triangle DCE$ 中，$\angle AEB=\angle DEC$」，這一行直接引用的理由是？'
        ans, line = '對頂角相等', 'A、E、D 和 B、E、C 各在一直線上，∠AEB 和 ∠DEC 是對頂角'
        assert L.close(L.ang(q['A'], q['E'], q['D']), 180) and L.close(L.ang(q['B'], q['E'], q['C']), 180)
    opts = [(ans, True)] + [(r, False) for r in REASONS if r != ans][:3]
    return with_figure(statement(stem, opts, f'{line}，理由寫「{ans}」。「已知」只用在題目給的條件；「對應邊相等」要先有全等才能用。'), fig)


# ───────── 4. 逆推：先證哪兩個三角形全等 ─────────
def tri_ok(q, t1, t2, s1, s2):
    """t1、t2 有沒有一種對應，使 s1↔s2 是對應邊而且兩三角形全等。"""
    return any(L.congruent(q, t1, ''.join(perm)) and L.corresponding(t1, ''.join(perm), s1, s2) for perm in permutations(t2))


def back_q(kind):
    if kind == 'mid':
        q = L.frac_iso(0.5, 10, 9)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)])
        stem = rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}$，$D$、$E$ 分別是兩腰的中點。要證明 ${OL("BE")}={OL("CD")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('BE', 'CD'), [('ABE', 'ACD'), ('ADE', 'ABC'), ('ABE', 'ABC'), ('ADC', 'ABC')]
    elif kind == 'alt':
        q = L.alt_iso(10, 9)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)])
        stem = rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}$，$\overline{{BD}}$、$\overline{{CE}}$ 是兩腰上的高。要證明 ${OL("BD")}={OL("CE")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('BD', 'CE'), [('ABD', 'ACE'), ('ABD', 'ABC'), ('ADE', 'ABC'), ('BCD', 'ABC')]
    elif kind == 'sq':
        q = L.squares(5, 2.4)
        fig = L.draw(q, polys=[('ABCD', YELLOW), ('AEFG', PEACH)], segs=['DE', 'BG'])
        stem = rf'如圖，四邊形 $ABCD$、$AEFG$ 都是正方形，$E$ 在 ${OL("AB")}$ 上。要證明 ${OL("DE")}={OL("BG")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('DE', 'BG'), [('ADE', 'ABG'), ('ADE', 'AEF'), ('ABD', 'AEG'), ('BCD', 'AFG')]
    elif kind == 'cross':
        q = {'E': (0, 0), 'A': (-3.2, -1.4), 'B': (3.2, 1.4), 'C': (-2.6, 1.6), 'D': (2.6, -1.6)}
        fig = L.draw(q, segs=['AB', 'CD', 'AC', 'BD'], ticks=[('AE', 1), ('BE', 1), ('CE', 2), ('DE', 2)])
        stem = rf'如圖，${OL("AB")}$ 與 ${OL("CD")}$ 互相平分於 $E$。要證明 ${OL("AC")}={OL("BD")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('AC', 'BD'), [('AEC', 'BED'), ('AEC', 'CED'), ('ACD', 'ABC'), ('BED', 'CED')]
    elif kind == 'base':
        q = L.iso_pts(10, 12)
        q['D'], q['E'] = (-2.0, 0.0), (2.0, 0.0)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD', 'AE'], ticks=[('AB', 1), ('AC', 1), ('BD', 2), ('EC', 2)])
        stem = rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}$，$D$、$E$ 在 ${OL("BC")}$ 上且 ${OL("BD")}={OL("CE")}$。要證明 ${OL("AD")}={OL("AE")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('AD', 'AE'), [('ABD', 'ACE'), ('ADE', 'ABC'), ('ABD', 'ADE'), ('ACE', 'ADE')]
    elif kind == 'pgO':
        # 第 7 次複審：課堂 a-error 用的是「互相平分證 AC＝BD」（△AEC、△BED），這裡換成平行四邊形的對角線
        q = {'A': (1.6, 3.6), 'B': (0.0, 0.0), 'C': (6.4, 0.0), 'D': (8.0, 3.6)}
        q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
        stem = rf'如圖，平行四邊形 $ABCD$ 的對角線交於 $O$。要證明 ${OL("AO")}={OL("CO")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('AO', 'CO'), [('AOB', 'COD'), ('AOB', 'BOC'), ('ABC', 'ACD'), ('ABD', 'CDB')]
    elif kind == 'baseP':
        # 課後檢核用自己的字母（P、Q、R、S、T）：同卷的 q5-2 會印出「△ABD≅△ACE」（例 1 的兩腰上的高），不能和這題的答案同名（第三輪複審）
        q = {'P': (0.0, 8.0), 'Q': (-6.0, 0.0), 'R': (6.0, 0.0), 'S': (-2.0, 0.0), 'T': (2.0, 0.0)}
        fig = L.draw(q, polys=[('PQR', YELLOW)], segs=['PS', 'PT'], ticks=[('PQ', 1), ('PR', 1), ('QS', 2), ('TR', 2)])
        stem = rf'如圖，等腰 $\triangle PQR$ 中 ${OL("PQ")}={OL("PR")}$，$S$、$T$ 在 ${OL("QR")}$ 上且 ${OL("QS")}={OL("RT")}$。要證明 ${OL("PS")}={OL("PT")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('PS', 'PT'), [('PQS', 'PRT'), ('PST', 'PQR'), ('PQS', 'PST'), ('PRT', 'PST')]
    elif kind == 'kiteE':
        # 同上：單元總測驗會和 b、c 的四邊形 ABCD 題同卷（「△ABC 和 △ACD」），這裡改用 E、F、G、H
        q = {'E': (0.0, 3.0), 'F': (-2.2, 0.0), 'G': (0.0, -2.6), 'H': (2.2, 0.0)}
        fig = L.draw(q, polys=[('EFGH', PEACH)], segs=['EG'], ticks=[('EF', 1), ('EH', 1)], arcs=[('FEG', None, 24), ('GEH', None, 30)])
        stem = rf'如圖，四邊形 $EFGH$ 中 ${OL("EF")}={OL("EH")}$，$\overline{{EG}}$ 平分 $\angle FEH$。要證明 ${OL("FG")}={OL("HG")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('FG', 'HG'), [('EFG', 'EHG'), ('EFH', 'GFH'), ('EFG', 'EFH'), ('FGH', 'EGH')]
    else:
        q = {'A': (0.0, 3.0), 'B': (-2.2, 0.0), 'C': (0.0, -2.6), 'D': (2.2, 0.0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC'], ticks=[('AB', 1), ('AD', 1)], arcs=[('BAC', None, 24), ('CAD', None, 30)])
        stem = rf'如圖，四邊形 $ABCD$ 中 ${OL("AB")}={OL("AD")}$，$\overline{{AC}}$ 平分 $\angle BAD$。要證明 ${OL("BC")}={OL("DC")}$，可以先證明哪兩個三角形全等？'
        goal, pairs = ('BC', 'DC'), [('ABC', 'ADC'), ('ABD', 'CBD'), ('ABC', 'ABD'), ('BCD', 'ACD')]
    opts = [(rf'${T(t1)}$ 和 ${T(t2)}$', tri_ok(q, t1, t2, *goal)) for t1, t2 in pairs]
    return with_figure(statement(stem, opts,
                                 f'找分別包含 {goal[0]}、{goal[1]} 的兩個三角形，而且兩線段剛好是對應邊：△{pairs[0][0]} 和 △{pairs[0][1]}。其他選項的三角形不是沒有包含這兩條線段，就是不全等。'), fig)


# ───────── 5. 證明的書寫順序（依賴關係） ─────────
def order_ok(seq, deps, last):
    seen = set()
    for s in seq:
        if not deps.get(s, set()) <= seen:
            return False
        seen.add(s)
    return seq[-1] == last and len(seq) == len(deps)


def order_q(kind):
    if kind == 'bis':
        q = L.iso_pts(10, 9)
        q['D'] = (0.0, 0.0)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], ticks=[('AB', 1), ('AC', 1)], arcs=[('BAD', None, 26), ('DAC', None, 32)])
        # 第三輪複審：三行的先後只由「用到的事要先寫出來」決定（不再在題幹指定「先寫全等…」，那等於把答案寫出來）
        steps = {'①': rf'${OL("BD")}={OL("CD")}$', '②': rf'${T("ABD")}\cong{T("ACD")}$', '③': rf'${OL("AD")}={OL("AD")}$'}
        deps, last = {'③': set(), '②': {'③'}, '①': {'②'}}, '①'
        cand = ['③②①', '②③①', '①②③', '②①③']
        head = r'如圖，等腰 $\triangle ABC$ 中，$\overline{AD}$ 平分 $\angle BAC$。'
    elif kind == 'zx':
        # 第 8 次複審：a-write 公布後列出 bis 的三行順序；檢核改用課堂沒有的構圖（KL // MN、KL＝MN，KN 與 LM 交於 X，證 KX＝NX）
        q = {'K': (0.0, 3.0), 'L': (4.0, 3.0), 'M': (2.0, 0.0), 'N': (6.0, 0.0)}
        q['X'] = L.meet(q['K'], q['N'], q['L'], q['M'])
        assert L.congruent(q, 'KLX', 'NMX')
        fig = L.draw(q, segs=['KL', 'MN', 'KN', 'LM'], ticks=[('KL', 1), ('MN', 1)])
        steps = {'①': rf'${OL("KX")}={OL("NX")}$', '②': rf'${T("KLX")}\cong{T("NMX")}$（ASA）', '③': r'$\angle LKX=\angle MNX$、$\angle KLX=\angle NMX$（內錯角）'}
        deps, last = {'③': set(), '②': {'③'}, '①': {'②'}}, '①'
        cand = ['③②①', '②③①', '①②③', '②①③']
        head = r'如圖，$\overline{KL}\,//\,\overline{MN}$ 且 $\overline{KL}=\overline{MN}$，$\overline{KN}$ 與 $\overline{LM}$ 交於 $X$。'
    elif kind == 'rectW':
        # 第 8 次複審：例 1（alt）的三行順序已在 a-ex1 公布；檢核改用長方形 WXYZ 的對角線
        q = {'W': (0.0, 3.0), 'X': (0.0, 0.0), 'Y': (5.0, 0.0), 'Z': (5.0, 3.0)}
        assert L.congruent(q, 'WXY', 'XWZ')
        fig = L.draw(q, polys=[('WXYZ', PEACH)], segs=['WY', 'XZ'], rights=['WXY', 'XWZ'])
        steps = {'①': rf'${OL("WY")}={OL("XZ")}$', '②': rf'${T("WXY")}\cong{T("XWZ")}$（SAS）', '③': rf'${OL("WX")}={OL("XW")}$、$\angle WXY=\angle XWZ=90^\circ$、${OL("XY")}={OL("WZ")}$'}
        deps, last = {'③': set(), '②': {'③'}, '①': {'②'}}, '①'
        cand = ['③②①', '②③①', '①②③', '②①③']
        head = r'如圖，四邊形 $WXYZ$ 是長方形，要證明對角線 $\overline{WY}=\overline{XZ}$。'
    elif kind == 'alt':
        q = L.alt_iso(10, 9)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)])
        steps = {'①': rf'${T("ABD")}\cong{T("ACE")}$', '②': rf'${OL("BD")}={OL("CE")}$', '③': r'$\angle ADB=\angle AEC=90^\circ$'}
        deps, last = {'③': set(), '①': {'③'}, '②': {'①'}}, '②'
        cand = ['③①②', '①③②', '②①③', '③②①']
        head = r'如圖（課本例 1），$\overline{BD}$、$\overline{CE}$ 是等腰 $\triangle ABC$ 兩腰上的高。'
    else:
        q = L.frac_iso(0.5, 10, 9)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)])
        steps = {'①': rf'${OL("AD")}={OL("AE")}$', '②': rf'${T("ABE")}\cong{T("ACD")}$', '③': rf'${OL("AD")}=\frac{{1}}{{2}}{OL("AB")}$、${OL("AE")}=\frac{{1}}{{2}}{OL("AC")}$', '④': rf'${OL("BE")}={OL("CD")}$'}
        deps, last = {'③': set(), '①': {'③'}, '②': {'①'}, '④': {'②'}}, '④'
        cand = ['③①②④', '①③②④', '③②①④', '④②①③']
        head = r'如圖，$D$、$E$ 是等腰 $\triangle ABC$ 兩腰的中點（課本 p.135 隨堂）。'
    listing = '　'.join(f'{k}{v}' for k, v in steps.items())
    opts = [('→'.join(c), order_ok(list(c), deps, last)) for c in cand]
    # 三個變體的要求都一樣：每一行用到的事要先寫出來（每題的依賴關係只有一種合法順序，order_ok 核對）
    rule = '寫證明時，每一行用到的事要先寫出來'
    assert sum(order_ok(list(c), deps, last) for c in cand) == 1
    stem = f'{head}{rule}，下面幾行應該依什麼順序寫？\n{listing}'
    return with_figure(statement(stem, opts, f'寫證明要從已知往結論推：每一行用到的事要先寫出來。正確順序是 {opts[0][0]}；倒過來是逆推分析的順序。'), fig)


# ───────── 6. 例 1 的數字：兩腰上的高（面積法） ─────────
def alt_len(leg, base):
    h = sqrt(leg ** 2 - Rational(base, 2) ** 2)
    ce = base * h / leg
    q = L.alt_iso(leg, base)
    assert L.close(L.dist(q['C'], q['E']), float(ce)) and L.close(L.dist(q['B'], q['D']), float(ce))
    fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)], sides=[('BC', str(base)), ('AB', str(leg), 0.75)])
    return with_figure(value(
        rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}={leg}$，${OL("BC")}={base}$，$\overline{{BD}}$、$\overline{{CE}}$ 分別是 ${OL("AC")}$、${OL("AB")}$ 上的高。${OL("CE")}$ 的長是多少？',
        ce, pick(ce, [h, Rational(base, 2), base, leg - 1, h + 1]),
        rf'底邊上的高 $=\sqrt{{{leg}^2-{Rational(base, 2)}^2}}={h}$，$\triangle ABC$ 面積 $=\frac{{1}}{{2}}\times{base}\times{h}={base * h / 2}$。'
        rf'又面積 $=\frac{{1}}{{2}}\times{OL("AB")}\times{OL("CE")}$，${OL("CE")}={float(ce):g}$（例 1 證過 ${OL("BD")}={OL("CE")}$，兩條高一樣長）。'), fig)


# ───────── 7. 隨堂：兩腰上的中點、等分點 ─────────
def frac_q(kind):
    if kind == 'mid-be':
        leg = 12
        base = float(sqrt(128))  # 使中線 BE＝10
        q = L.frac_iso(0.5, leg, base)
        assert L.close(L.dist(q['B'], q['E']), 10)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)], sides=[('BE', '10')])
        return with_figure(value(rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}={leg}$，$D$、$E$ 分別是兩腰的中點，${OL("BE")}=10$。${OL("CD")}$ 的長是多少？',
                                 10, pick(10, [6, 12, 5, 8]), r'$\triangle ABE\cong\triangle ACD$（SAS：$\overline{AB}=\overline{AC}$、$\angle A$ 共用、$\overline{AE}=\overline{AD}=6$），對應邊 $\overline{CD}=\overline{BE}=10$。'), fig)
    if kind == 'third':
        q = L.frac_iso(Rational(1, 3), 12, 9)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], sides=[('AB', '12', 0.75)])
        return with_figure(value(rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}=12$，$D$、$E$ 在兩腰上，${OL("AD")}=\frac{{1}}{{3}}{OL("AB")}$、${OL("AE")}=\frac{{1}}{{3}}{OL("AC")}$。${OL("AE")}$ 的長是多少？',
                                 4, pick(4, [8, 6, 3, 12]), r'$\overline{AE}=\frac{1}{3}\times12=4$，和 $\overline{AD}$ 一樣長；所以 $\triangle ABE\cong\triangle ACD$（SAS），也能得到 $\overline{BE}=\overline{CD}$。'), fig)
    q = L.frac_iso(0.5, 14, 10)
    fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)], sides=[('AB', '14', 0.78)])
    return with_figure(value(rf'如圖，等腰 $\triangle ABC$ 中 ${OL("AB")}={OL("AC")}=14$，$D$、$E$ 分別是兩腰的中點。${OL("AD")}+{OL("AE")}$ 是多少？',
                             14, pick(14, [7, 28, 21, 10]), r'$\overline{AD}=\frac{1}{2}\overline{AB}=7$，$\overline{AE}=\frac{1}{2}\overline{AC}=7$，和是 $14$。$\overline{AD}=\overline{AE}$ 是隨堂第 (1) 步的結果。'), fig)


# ───────── 8. 舉例和證明 ─────────
def proof_vs_example(kind):
    q = L.iso_pts(10, 9)
    q['D'] = (0.0, 0.0)
    fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], ticks=[('AB', 1), ('AC', 1)], arcs=[('BAD', None, 26), ('DAC', None, 32)])
    head = r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{AD}$ 平分 $\angle BAC$。'
    if kind == 1:
        stem = head + r'要說明「$\overline{BD}=\overline{CD}$」，下列哪一個是「證明」？'
        opts = [(r'由 SAS 得 $\triangle ABD\cong\triangle ACD$，再由對應邊相等得到', True), ('用尺量 BD、CD，兩段都是 4.5 公分', False), ('畫了 10 個等腰三角形，每一個都成立', False), ('看起來 D 在 BC 的正中間', False)]
    elif kind == 2:
        stem = head + '下列哪一句話是正確的？'
        opts = [('量再多個例子，都還不是證明', True), ('量 100 個以上都成立，就是證明', False), ('只要量得夠準，量出來的就可以當理由', False), ('證明只能用題目給的已知條件，不能用學過的性質', False)]
    else:
        stem = head + '寫證明時，每一行括號裡可以寫的理由是？'
        opts = [('已知條件或已學過的性質（例如共用邊、SAS 全等性質）', True), ('用量角器量出來的角度', False), ('圖看起來的樣子', False), ('要證明的結論', False)]
    return with_figure(statement(stem, opts, '證明是運用「已知條件」或「已確認性質」推導「求證結論」的過程。量測與舉例只說明了某幾個圖形，而且有誤差；要證明的結論在證出來之前不能拿來用。'), fig)


# ───────── 9. 找出證明的錯誤 ─────────
def find_err(kind):
    if kind == 'circular':
        q = L.frac_iso(0.5, 10, 9)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], ticks=[('AD', 1), ('DB', 1), ('AE', 2), ('EC', 2)])
        stem = (r'如圖，$D$、$E$ 是等腰 $\triangle ABC$ 兩腰的中點。小明證明 $\overline{BE}=\overline{CD}$：' + '\n'
                + r'① $\overline{AB}=\overline{AC}$（已知）' + '\n' + r'② $\angle A=\angle A$（共用角）' + '\n'
                + r'③ $\overline{BE}=\overline{CD}$（已知）' + '\n' + r'④ $\triangle ABE\cong\triangle ACD$（SAS），故 $\overline{BE}=\overline{CD}$' + '\n' + '哪一步有問題？')
        goal = 'BE=CD'
        opts = [(r'第③步：$\overline{BE}=\overline{CD}$ 是要證的結論，不能當條件', goal == 'BE=CD'), (r'第①步：$\overline{AB}=\overline{AC}$ 要先證明', False), (r'第②步：$\angle A$ 不是共用角', False), ('四步都沒有問題', False)]
        exp = r'第③步用了要證的結論（循環論證）。應該寫 $\overline{AE}=\overline{AD}$：兩腰相等，一半也相等。再用 SAS 得全等，對應邊 $\overline{BE}=\overline{CD}$。'
    elif kind == 'ssa':
        # 用自己的字母（G、H、I、J、K、L）：題位 q2 的「△ABC 和 △DEF 中 AB＝DE、AC＝DF、∠A＝∠D」問的是 SAS，
        # 同卷時兩題同名的三角形會互相提示（第三輪洩答檢查 Q1）
        G, H, I = (1.6, 3.0), (0.0, 0.0), (4.6, 0.0)
        q = {'G': G, 'H': H, 'I': I, 'J': (G[0] + 6.2, G[1]), 'K': (H[0] + 6.2, 0.0), 'L': (I[0] + 6.2, 0.0)}
        fig = L.draw(q, polys=[('GHI', YELLOW), ('JKL', YELLOW)], ticks=[('GH', 1), ('JK', 1), ('GI', 2), ('JL', 2)], arcs=[('GHI', None), ('JKL', None)])
        assert L.criterion('GHI', sides=['GH', 'GI'], angles=['H']) is None
        stem = (r'小華寫：「在 $\triangle GHI$ 和 $\triangle JKL$ 中，$\overline{GH}=\overline{JK}$、$\overline{GI}=\overline{JL}$、$\angle H=\angle K$，' + '\n'
                + r'所以 $\triangle GHI\cong\triangle JKL$（SAS）。」這樣寫對嗎？')
        opts = [(r'不對：$\angle H$ 不是 $\overline{GH}$、$\overline{GI}$ 的夾角，不能用 SAS', True), ('對，兩邊一角相等就是 SAS', False), ('不對，應該寫 SSS', False), ('不對，應該寫 ASA', False)]
        exp = r'SAS 的角要夾在兩邊之間。$\overline{GH}$、$\overline{GI}$ 的夾角是 $\angle G$，不是 $\angle H$；兩邊和其中一邊的對角相等，不一定全等（不是全等性質）。'
    elif kind == 'corr-alt':
        # 回家作業用（例 1 的圖）；課後檢核不用，避免和逆推題同卷互給答案
        q = L.alt_iso(10, 9)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)])
        assert L.corresponding('ABD', 'ACE', 'BD', 'CE') and not L.corresponding('ABD', 'ACE', 'BD', 'AE')
        stem = (r'如圖（例 1）。小安證明：' + '\n' + r'① $\angle A=\angle A$（共用角）② $\angle ADB=\angle AEC=90^\circ$ ③ $\overline{AB}=\overline{AC}$（已知）' + '\n'
                + r'④ $\triangle ABD\cong\triangle ACE$（AAS）⑤ 故 $\overline{BD}=\overline{AE}$（對應邊相等）' + '\n' + '哪一步有問題？')
        opts = [(r'第⑤步：$\overline{BD}$ 的對應邊是 $\overline{CE}$，不是 $\overline{AE}$', True), ('第④步：應該是 SAS', False), (r'第①步：$\angle A$ 不是共用角', False), ('五步都沒有問題', False)]
        exp = r'依 $\triangle ABD\cong\triangle ACE$ 的寫法，$A\leftrightarrow A$、$B\leftrightarrow C$、$D\leftrightarrow E$，所以 $\overline{BD}$ 對應 $\overline{CE}$。$\overline{AE}$ 對應的是 $\overline{AD}$。'
    else:
        P, Q, R = (0.0, 3.0), (-1.0, 0.0), (3.4, 0.0)
        q = {'P': P, 'Q': Q, 'R': R, 'X': (9.6, 0.4), 'Y': (6.2, 3.4), 'Z': (5.6, -0.6)}
        # XYZ 是 PQR 轉過去的全等三角形：P↔X、Q↔Y、R↔Z
        import math
        th = math.radians(-100)
        rot = lambda u: (7.4 + (u[0] - 1.0) * math.cos(th) - (u[1] - 1.0) * math.sin(th), 1.6 + (u[0] - 1.0) * math.sin(th) + (u[1] - 1.0) * math.cos(th))  # noqa: E731
        q['X'], q['Y'], q['Z'] = rot(P), rot(Q), rot(R)
        assert L.congruent(q, 'PQR', 'XYZ') and L.corresponding('PQR', 'XYZ', 'PQ', 'XY') and not L.corresponding('PQR', 'XYZ', 'PQ', 'XZ')
        fig = L.draw(q, polys=[('PQR', YELLOW), ('XYZ', BLUE)], ticks=[('PQ', 1), ('XY', 1), ('PR', 2), ('XZ', 2)], arcs=[('QPR', None), ('YXZ', None)])
        stem = (r'如圖，已知 $\overline{PQ}=\overline{XY}$、$\angle P=\angle X$、$\overline{PR}=\overline{XZ}$。小安寫：' + '\n'
                + r'① $\triangle PQR\cong\triangle XYZ$（SAS）　② 故 $\overline{QR}=\overline{YZ}$、$\overline{PQ}=\overline{XZ}$（對應邊相等）' + '\n' + '哪裡有問題？')
        opts = [(r'第②步：$\overline{PQ}$ 的對應邊是 $\overline{XY}$，不是 $\overline{XZ}$', True), ('第①步：應該是 ASA', False), (r'第②步：$\overline{QR}$ 和 $\overline{YZ}$ 不是對應邊', False), ('沒有問題', False)]
        exp = r'依 $\triangle PQR\cong\triangle XYZ$ 的寫法，$P\leftrightarrow X$、$Q\leftrightarrow Y$、$R\leftrightarrow Z$：$\overline{PQ}$ 對應 $\overline{XY}$，$\overline{QR}$ 對應 $\overline{YZ}$。寫的順序就是對應的順序。'
    return with_figure(statement(stem, opts, exp), fig)


# ───────── 10. 平行線截角（證明常用的理由） ─────────
def par_angle(x, kind):
    import math
    q = {'P1': (3.0, 3.0), 'P2': (3.0 - 3.0 / math.tan(math.radians(x)), 0.0)}
    t = math.radians(x)
    q['T1'] = (q['P1'][0] + 1.6 * math.cos(t), 3.0 + 1.6 * math.sin(t))
    q['T2'] = (q['P2'][0] - 1.6 * math.cos(t), -1.6 * math.sin(t))
    q['L1a'], q['L1b'], q['L2a'], q['L2b'] = (-1.5, 3.0), (7.5, 3.0), (-1.5, 0.0), (7.5, 0.0)
    hide = list(q)
    # ∠1：P1 的右下（截線往下與 L1 往右之間）
    arcs = [('L1bP1P2', '1')]
    if kind == 'corr':  # 同位角：P2 的右下
        arcs.append(('L2bP2T2', '?'))
        ans, name = x, '同位角相等'
    elif kind == 'alt':  # 內錯角：P2 的左上
        arcs.append(('L2aP2P1', '?'))
        ans, name = x, '內錯角相等'
    else:  # 同側內角：P2 的右上
        arcs.append(('L2bP2P1', '?'))
        ans, name = 180 - x, '同側內角互補'
    import geom
    f = geom.Fig(420, 250)
    P_ = {nm: f.pt(nm, *xy, label=False) for nm, xy in q.items()}
    f.seg(P_['L1a'], P_['L1b'])
    f.seg(P_['L2a'], P_['L2b'])
    f.seg(P_['T1'], P_['T2'])
    f.text(7.9, 3.0, 'L₁', 15)
    f.text(7.9, 0.0, 'L₂', 15)
    real = {'corr': ('L2b', 'P2', 'T2'), 'alt': ('L2a', 'P2', 'P1'), 'co': ('L2b', 'P2', 'P1')}[kind]
    f.arc(P_['P1'], P_['L1b'], P_['P2'], '1', r=20)
    f.arc(P_[real[1]], P_[real[0]], P_[real[2]], '?', r=20, color='#d2541b')
    # 核對：∠1＝x（截線與 L1 的夾角），所求角的實際大小
    got = L.ang(q[real[0]], q[real[1]], q[real[2]])
    assert L.close(L.ang(q['L1b'], q['P1'], q['P2']), 180 - x) or L.close(L.ang(q['L1b'], q['P1'], q['P2']), x)
    one = L.ang(q['L1b'], q['P1'], q['P2'])
    assert L.close(got, {'corr': one, 'alt': one, 'co': 180 - one}[kind])
    x1 = round(one)
    ans = {'corr': x1, 'alt': x1, 'co': 180 - x1}[kind]
    return with_figure(value(rf'如圖，$L_1\,//\,L_2$，$\angle 1={x1}^\circ$。標「?」的角是多少度？', ans, pick(ans, [180 - ans, 90 - ans if ans < 90 else ans - 90, ans + 20, ans - 20, 2 * ans]),
                             f'兩平行線被一直線所截，{name}：? $={ans}^\\circ$。'), f.svg())


SLOTS = [
    slot(1, '已知條件與求證結論', [given_q('mid'), given_q('par'), given_q('bisect')]),
    slot(2, '由條件的位置判斷全等性質', [crit_q('SAS'), crit_q('AAS'), crit_q('RHS')]),
    slot(3, '證明每一行的理由', [reason_q('side'), reason_q('angle'), reason_q('vert')]),
    slot(4, '逆推：先證哪兩個三角形全等', [back_q('pgO'), back_q('baseP'), back_q('kiteE')]),
    slot(5, '證明的書寫順序', [order_q('zx'), order_q('rectW'), order_q('mid')]),
    slot(6, '例 1：等腰三角形兩腰上的高（面積）', [alt_len(10, 12), alt_len(5, 6), alt_len(25, 14)]),
    slot(7, '隨堂：兩腰上的中點與等分點', [frac_q('mid-be'), frac_q('third'), frac_q('mid-sum')]),
    slot(8, '舉例和證明的不同', [proof_vs_example(1), proof_vs_example(2), proof_vs_example(3)]),
    slot(9, '找出證明的錯誤', [find_err('circular'), find_err('ssa'), find_err('gen')]),
    slot(10, '平行線截角（證明的理由）', [par_angle(62, 'corr'), par_angle(55, 'alt'), par_angle(70, 'co')]),
]

if __name__ == '__main__':
    export('g9-3-1a', '3-1 證明與推理（1）幾何證明的意義與寫法 課後檢核', '依課本 3-1 p.131–135（Are You Ready、已知與求證、分析與書寫、例 1 與隨堂）自編換情境題；答案已核算', SLOTS)
