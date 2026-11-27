r"""九上 1-3 縮放與相似：回家作業手寫題庫（g9-1-3a～d），每個題位 5 題。

用法：python -B -X utf8 scripts/homework-src/g9-1-3.py
輸出：content/homework/g9-1-3a.json … g9-1-3d.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g9-1-3a..d.json）一一對應：同 id、同 topic。
每一題由 scripts/quiz-src/g9-1-3-lib.py 的同一個出題函式產生（item['hw']：手寫版題幹、答案、詳解），
答案、附圖和課後檢核用同一套 SymPy 核算與座標建圖（函式裡的 assert；座標紀錄由 g9-1-3-geomcheck.py 驗證）；換數字或換情境，不用選項。
課本自我評量 p.60–61 第 2、4、5 題放進對應的題位（題目標註）。數字避開課堂 IRS 已講解過的組合。
範圍累積：1-3(1) 只用這一堂與先備，依此類推。幾何題每一題附圖（概念題除外）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QSRC = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QSRC))

_spec = importlib.util.spec_from_file_location('g913lib_hw', QSRC / 'g9-1-3-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
R = L.R
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者|哪一組')


def H(item, note=''):
    h = item['hw']
    stem = h['stem'] + (f'（{note}）' if note else '')
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    return dict(stem=stem, **({'figure': item['figure']} if item.get('figure') else {}), answer=h['answer'], solution=h['solution'], space=h['space'])


def M(stem, answer, solution, space=1):
    """概念題（手寫說明）：沒有計算，答案是敘述。"""
    assert not DIAG.search(stem), stem
    return dict(stem=stem, answer=answer, solution=solution, space=space)


def NF(d):
    """第 3 次複審：要舉例的題目不附圖（附圖就是反例）。"""
    d.pop('figure', None)
    return d


SA = '課本 p.60–61 自我評量'
A_SLOTS = [
    ('q1', 0, [H(L.a_seg(a, r)) for a, r in [(3, 4), (8, R(1, 2)), (10, R(3, 5)), (7, 3), (12, R(5, 4))]]),
    ('q2', 0, [H(L.a_ratio(a, b)) for a, b in [(5, 10), (2, 4), (6, 3), (4, 12), (3, 2)]]),
    ('q3', 1, [H(L.a_angle(d, r)) for d, r in [(48, 3), (66, 2), (105, R(1, 2)), (30, 4), (84, R(3, 2))]]),
    ('q4', 2, [H(L.a_perim(*x)) for x in [(4, 5, 6, 3), (6, 7, 9, R(1, 3)), (5, 5, 8, 2), (7, 8, 10, R(3, 2)), (9, 10, 12, R(2, 3))]]),
    ('q5', 2, [H(L.a_back(i, r)) for i, r in [(18, 3), (14, R(7, 2)), (9, R(3, 4)), (20, 4), (8, R(2, 5))]]),
    ('q6', 2, [H(L.a_reg_angle(*x)) for x in [(12, 1, 3), (15, 2, 2), (20, 1, R(1, 2)), (9, 2, 3), (24, 1, 2)]]),
    ('q7', 2, [H(L.a_reg_side(*x)) for x in [(4, 3, 2), (6, R(1, 2), 4), (9, 2, R(3, 2)), (10, 1, 5), (7, 3, R(2, 3))]]),
    ('q8', 1, [H(L.a_fact('par')), H(L.a_fact('line')), H(L.a_fact('poly')),
               M('「若 $\\angle A=45^\\circ$，則 $\\angle A$ 縮放 $2$ 倍後得到的 $\\angle A^{\\prime}=90^\\circ$」這個說法正確嗎？說明理由（課本 p.59 自我檢核 1）。', '不正確，$\\angle A^{\\prime}=45^\\circ$', '角縮放後，兩邊各自平行於原來的邊，同位角相等，度數不變。', 1),
               M('以 $O$ 為中心把線段 $\\overline{AB}$ 縮放 $3$ 倍得到 $\\overline{A^{\\prime}B^{\\prime}}$。寫出 $\\overline{A^{\\prime}B^{\\prime}}$ 和 $\\overline{AB}$ 的位置關係與長度關係，並說明 $O$、$A$、$A^{\\prime}$ 的位置關係。', '平行（或在同一直線上），$\\overline{A^{\\prime}B^{\\prime}}=3\\overline{AB}$；$O$、$A$、$A^{\\prime}$ 共線', '對應點在由中心出發的同一條射線上，$\\overline{OA^{\\prime}}=3\\overline{OA}$；縮放後的線段平行原線段、長度 3 倍（課本 p.41）。', 2)]),
    ('q9', 1, [H(L.a_center(r, w)) for r, w in [(2, ('頂點', '外部')), (R(1, 3), ('邊上', '內部')), (4, ('外部', '內部')), (R(2, 3), ('內部', '邊上')), (3, ('頂點', '邊上'))]]),
    ('q10', 0, [H(L.a_grid(*x)) for x in [(8, 6, R(1, 2), 'y'), (5, -7, 2, 'x'), (-9, 4, R(1, 3), 'x'), (7, -5, 3, 'y'), (6, 11, 2, 'x')]]),
]
B_SLOTS = [
    ('q1', 0, [H(L.b_def('sq')), H(L.b_def('tri')), H(L.b_def('hex')),
               M('「兩個正五邊形必定相似」這個說法正確嗎？說明理由（課本 p.59 自我檢核 3）。', '正確', '兩個正五邊形每一邊的比都相同、每個內角都是 $108^\\circ$，對應邊成比例、對應角相等，所以相似。', 1),
               M('多邊形丙、丁都是正多邊形，而且邊數相同。這兩個多邊形會相似嗎？說明理由（課本 p.48 隨堂 2）。', '會相似', '對應邊的比都相同，每個內角都是 $180^\\circ\\times(n-2)\\div n$，對應邊成比例、對應角相等。', 1)]),
    ('q2', 2, [H(L.b_angle(*x)) for x in [(85, 105, 60), (70, 90, 120), (110, 80, 75), (65, 125, 100), (75, 100, 105)]]),
    ('q3', 2, [H(L.b_side(*x)) for x in [(6, 9, 10), (10, 4, 6), (8, 12, 9), (12, 8, 15), (4, 6, 7)]]),
    ('q4', 2, [H(L.b_pent(ab, k)) for ab, k in [(6, R(5, 2)), (8, R(3, 4)), (3, 5), (9, R(4, 3)), (10, R(1, 2))]]),
    ('q5', 2, [H(L.b_rect(3, 6, 2), f'{SA} 2 換數字'), H(L.b_rect(4, 8, 2)), H(L.b_rect(6, 9, 3)), H(L.b_rect(2, 5, 5)), H(L.b_rect(9, 12, 4))]),
    ('q6', 2, [H(L.b_alg(*x)) for x in [(3, 5, 4), (6, 9, 5), (5, 7, 4), (3, 8, 10), (8, 12, 2)]]),
    ('q7', 1, [H(L.b_rects(*x)) for x in [(12, 8, 9, 6), (9, 4, 12, 5), (14, 6, 21, 9), (10, 6, 15, 8), (8, 3, 16, 6)]]),
    # 第 3 次複審：q7 的長方形（長寬比不同）就是「四組對應角相等卻不相似」的現成反例；q8-3 的菱形與正方形是「四組對應邊成比例」的反例；
    # 原本 q8-1～3 還附上反例圖。所以要舉例的題目排除這些圖形、不附圖，自我檢核 2（對應角相等就相似？）換成兩個正方形。
    ('q8', 1, [M('四邊形 $ABCD$ 和四邊形 $EFGH$ 都不是長方形，而且四組對應角都相等。它們一定相似嗎？舉一個例子說明。', '不一定相似',
                 r'例如兩個平行四邊形，內角都是 $60^\circ$、$120^\circ$，一個鄰邊是 $2$、$4$，另一個四邊都是 $3$（菱形）：對應角都相等，但 $2:3\ne4:3$，對應邊不成比例，所以不相似。', 2),
               M('四邊形 $ABCD$ 和四邊形 $EFGH$ 都不是菱形，而且四組對應邊都成比例。它們一定相似嗎？舉一個例子說明。', '不一定相似',
                 r'例如鄰邊是 $2$、$3$、有一個 $60^\circ$ 角的平行四邊形，和長 $3$、寬 $2$ 的長方形：四組對應邊都相等（比是 $1$），但 $60^\circ\ne90^\circ$，對應角不相等，所以不相似。', 2),
               M('菱形 $ABCD$ 和正方形 $EFGH$ 一定相似嗎？說明理由。', '不一定相似', '菱形和正方形四邊都等長，對應邊成比例；但菱形的角可以不是 $90^\\circ$，對應角不一定相等，所以不一定相似。', 1),
               M('五邊形 $ABCDE$ 和五邊形 $FGHIJ$ 的五組對應邊都相等。它們一定相似嗎？說明理由。', '不一定相似（對應角可能不相等）',
                 '例如邊長 $1$ 的正五邊形，和在邊長 $1$ 的正方形上方接一個邊長 $1$ 的正三角形所成的五邊形：五邊都是 $1$，對應邊成比例；但前者內角都是 $108^\\circ$，後者有 $90^\\circ$ 的角，對應角不相等，所以不相似。', 1),
               M('長方形 $ABCD$ 的長、寬是 $7$、$5$，長方形 $EFGH$ 的長、寬是 $14$、$10$。這兩個長方形相似嗎？用「對應邊」和「對應角」兩項條件說明。', '相似', '對應角都是 $90^\\circ$；寬÷長 $5\\div7=10\\div14=\\dfrac{5}{7}$，對應邊成比例，兩項都成立，所以相似。', 2)]),
    ('q9', 2, [H(L.b_pang(x)) for x in [(110, 100, 120, 105, 105), (95, 125, 100, 120, 100), (130, 90, 110, 100, 110), (100, 100, 115, 105, 120), (125, 115, 95, 105, 100)]]),
    ('q10', 0, [H(L.b_prop('a')), H(L.b_prop('b')), H(L.b_prop('c')),
                M('五邊形 $ABCDE\\sim$ 五邊形 $PQRST$（依對應順序）。寫出 $\\angle D$ 的對應角，以及和 $\\overline{AB}:\\overline{PQ}$ 相等的兩個比。', '$\\angle S$；$\\overline{BC}:\\overline{QR}$、$\\overline{CD}:\\overline{RS}$（等）', '依對應順序 $A\\leftrightarrow P$、$B\\leftrightarrow Q$、$C\\leftrightarrow R$、$D\\leftrightarrow S$、$E\\leftrightarrow T$。', 1),
                M('四邊形 $KLMN\\sim$ 四邊形 $PQRS$（依對應順序）。寫出全部四組對應角和一個連比形式的對應邊比例式。', '$\\angle K=\\angle P$、$\\angle L=\\angle Q$、$\\angle M=\\angle R$、$\\angle N=\\angle S$；$\\overline{KL}:\\overline{PQ}=\\overline{LM}:\\overline{QR}=\\overline{MN}:\\overline{RS}=\\overline{NK}:\\overline{SP}$', '依對應順序寫（課本 p.47）。', 2)]),
]
C_SLOTS = [
    ('q1', 0, [H(L.c_find(a, b)) for a, b in [(65, 45), (25, 120), (80, 55), (30, 70), (55, 90)]]),
    ('q2', 1, [H(L.c_corr(a, b)) for a, b in [(40, 65), (55, 80), (35, 105), (60, 50), (70, 45)]]),
    ('q3', 2, [H(L.c_par(*x)) for x in [(4, 5, 3, 3), (6, 4, 4, 2), (5, 7, 6, 6), (8, 6, 5, 5), (3, 4, 2, 4)]]),
    ('q4', 2, [H(L.c_par2(*x)) for x in [(5, 5, 8), (3, 2, 5), (4, 4, 5), (5, 1, 6), (2, 4, 3)]]),
    ('q5', 2, [H(L.c_cross(*x)) for x in [(5, 4, 4), (3, 5, 3), (6, 4, 6), (2, 4, 4), (4, 6, 7)]]),
    ('q6', 2, [H(L.c_cross2(*x)) for x in [(2, 9, 6), (4, 9, 12), (5, 8, 10), (3, 10, 6), (6, 9, 9)]]),
    ('q7', 2, [H(L.c_rect(6, 10), f'{SA} 4 換數字'), H(L.c_rect(5, 10)), H(L.c_rect(12, 16)), H(L.c_rect(10, 15)), H(L.c_rect(3, 9))]),
    ('q8', 1, [H(L.c_ratio('aed')), H(L.c_ratio('par')), H(L.c_ratio('ade', 'FGHIJ')), H(L.c_ratio('par', 'PQRST')), H(L.c_ratio('aed', 'KLMNO'))]),
    ('q9', 2, [H(L.c_bow(*x)) for x in [(6, 3, 8), (2, 5, 4), (4, 10, 6), (8, 6, 12), (5, 3, 15)]]),
    ('q10', 0, [NF(H(L.c_concept('one'))), H(L.c_concept('iso')), H(L.c_concept('right')),
                M('$\\triangle KLM$ 和 $\\triangle XYZ$ 的三個內角都是 $50^\\circ$、$60^\\circ$、$70^\\circ$。這兩個三角形有什麼關係？說明理由（改寫自課本 p.59 自我檢核 4）。', '相似（三組對應角相等）', '三組對應角相等的兩個三角形，對應邊也成比例，所以相似（AAA）。', 1),
                M('△PQR 中已知 ∠P 和 ∠Q 的大小，△STU 中已知 ∠S＝∠P、∠T＝∠Q。∠R 和 ∠U 有什麼關係？為什麼？', '∠R＝∠U', '三角形內角和 $180^\\circ$：∠R＝$180^\\circ$－∠P－∠Q，∠U＝$180^\\circ$－∠S－∠T，所以 ∠R＝∠U（課本 p.52 說明）。', 2)]),
]
D_SLOTS = [
    ('q1', 1, [H(L.d_nest(*x)) for x in [(2, 4, 3, 1), (3, 3, 4, 5), (2, 2, 3, 3), (6, 6, 4, 14), (5, 3, 4, 6)]]),
    ('q2', 2, [H(L.d_scissors(*x)) for x in [(15, 5, 4), (10, 2, 3), (14, 7, 5), (6, 3, 4), (12, 3, 5)]]),
    ('q3', 2, [H(L.d_nest_bc(10, 2, 8, 7, 4), f'{SA} 5 換數字'), H(L.d_nest_bc(3, 7, 5, 1, 3)), H(L.d_nest_bc(4, 8, 6, 2, 5)), H(L.d_nest_bc(4, 14, 6, 6, 5)), H(L.d_nest_bc(4, 11, 5, 7, 3))]),
    ('q4', 1, [H(L.d_sss_pick(b, c)) for b, c in [((3, 5, 6), [(9, 15, 18), (4, 6, 7), (6, 10, 11), (5, 7, 8)]), ((6, 7, 9), [(12, 14, 18), (7, 8, 10), (6, 8, 9), (12, 14, 20)]),
                                                ((4, 6, 9), [(8, 12, 18), (5, 7, 10), (4, 6, 8), (6, 9, 12)]), ((5, 8, 9), [(15, 24, 27), (6, 9, 10), (5, 8, 10), (10, 16, 20)]), ((3, 4, 6), [(9, 12, 18), (4, 5, 7), (3, 5, 6), (6, 8, 10)])]]),
    ('q5', 1, [H(L.d_sss_angle(*x)) for x in [(5, 7, 6, 2, ('BC', 'CA', 'AB')), (4, 5, 6, R(3, 2), ('CA', 'AB', 'BC')), (6, 9, 8, R(1, 2), ('AB', 'CA', 'BC')), (3, 6, 5, 2, ('BC', 'AB', 'CA')), (7, 8, 9, R(1, 2), ('BC', 'AB', 'CA'))]]),
    ('q6', 2, [H(L.d_sss_side(*x)) for x in [(6, 8, 9, 9), (2, 3, 4, 8), (5, 6, 9, 15), (4, 5, 6, 14), (3, 7, 8, 9)]]),
    ('q7', 0, [H(L.d_which('sas')), H(L.d_which('sss')), H(L.d_which('ssa')), H(L.d_which('aa')),
               M('兩個三角形目前只知道兩組對應邊成比例，第三組邊和角度都未知。這兩個三角形一定相似嗎？說明理由（課本 p.56 動動腦）。', '不一定相似', '第三組邊或夾角不知道，例如正三角形與等腰直角三角形，兩組腰成比例但角不相等。', 2)]),
    ('q8', 2, [H(L.d_sas_side(*x)) for x in [(6, 8, 9), (4, 10, 7), (4, 7, 12), (7, 5, 14), (5, 9, 15)]]),
    ('q9', 1, [H(L.d_angle_keep(a, b, k)) for a, b, k in [(55, 75, 2), (48, 66, R(1, 3)), (100, 35, 3), (75, 65, R(1, 2)), (62, 58, R(5, 2))]]),
    ('q10', 2, [H(L.d_need(*x)) for x in [(5, 3, 10), (2, 7, 6), (6, 5, 9), (4, 3, 10), (8, 6, 12)]]),
]

# ═════════════════ 課綱、對應與匯出 ═════════════════
TEXTBOOK = '九年級/01_115國中數學3上課本PDF/01_115國中數學3上課本PDF(教)/03_115國中數學3上課本_1-3 縮放與相似(教).pdf'
CODES = {
    's-IV-10': ('performance', '理解三角形相似的性質，利用對應角相等或對應邊成比例，判斷兩個三角形的相似，並能應用於解決幾何與日常生活的問題。'),
    'S-9-1': ('content', '相似形：平面圖形縮放的意義；多邊形相似的意義；對應角相等；對應邊長成比例。'),
    'S-9-2': ('content', '三角形的相似性質：三角形的相似判定（AA、SAS、SSS）；對應邊長之比＝對應高之比；對應面積之比＝對應邊長平方之比；利用三角形相似的概念解應用問題；相似符號（~）。'),
}
PERF = {
    'g9-1-3a': (['s-IV-10'], {}, ['S-9-1'], {}),
    'g9-1-3b': (['s-IV-10'], {}, ['S-9-1'], {}),
    'g9-1-3c': (['s-IV-10'], {}, ['S-9-2'], {}),
    'g9-1-3d': (['s-IV-10'], {}, ['S-9-2'], {}),
}
# 課堂 IRS 頁（slide.id）→ 題位；多小題頁逐小題對應
ACTS = {
    'g9-1-3a': {'a-retrieve': ['q6', 'q3'], 'a-predict': ['q3'], 'a-explore': ['q9'], 'a-segment': ['q1'], 'a-seg-practice': ['q10'], 'a-angle': ['q3'], 'a-ex1': ['q4'], 'a-center': ['q9'], 'a-ex2': ['q7', 'q6'], 'a-semi': ['q6'], 'a-ex2-practice': ['q8', 'q7', 'q6'], 'a-error': ['q3'], 'a-exit': ['q8']},
    'g9-1-3b': {'b-retrieve': ['q3', 'q2'], 'b-predict': ['q8'], 'b-explore': ['q8'], 'b-def': ['q10'], 'b-practice1': ['q3'], 'b-regular': ['q1'], 'b-ex3': ['q8'], 'b-ex3-practice': ['q7'], 'b-ex4': ['q2', 'q3'], 'b-semi': ['q3'], 'b-ex4-practice': ['q9', 'q4'], 'b-error': ['q3'], 'b-exit': ['q8']},
    'g9-1-3c': {'c-retrieve': ['q4'], 'c-predict': ['q10'], 'c-explore': ['q10'], 'c-aaa': ['q4'], 'c-aa': ['q10'], 'c-ex5': ['q3'], 'c-semi': ['q4'], 'c-ex5-practice': ['q5'], 'c-mix': ['q7'], 'c-error': ['q8'], 'c-exit': ['q10']},
    'g9-1-3d': {'d-retrieve': ['q6'], 'd-predict': ['q7'], 'd-explore': ['q8'], 'd-sas': ['q8'], 'd-ex6': ['q2'], 'd-semi': ['q3'], 'd-ex6-practice': ['q10'], 'd-sss': ['q6'], 'd-ex7': ['q5'], 'd-ex7-practice': ['q4'], 'd-mix': ['q7'], 'd-error': ['q9'], 'd-check': ['q7']},
}
ITEM_LINKS = {
    'g9-1-3a': {'a-retrieve': [['q4'], ['q6'], ['q3']], 'a-segment': [['q1'], ['q1']], 'a-seg-practice': [['q10'], ['q10'], ['q10']], 'a-ex2': [['q7'], ['q6']], 'a-ex2-practice': [['q8'], ['q7'], ['q6']]},
    'g9-1-3b': {'b-retrieve': [['q3'], ['q3'], ['q2']], 'b-ex4': [['q2'], ['q2'], ['q3']], 'b-ex4-practice': [['q9'], ['q4']]},
    'g9-1-3c': {'c-retrieve': [['q4'], ['q1'], ['q3']], 'c-ex5-practice': [['q5'], ['q5']]},
    'g9-1-3d': {'d-retrieve': [['q6'], ['q6'], ['q4']]},
}
RAID_MANUAL = {
    '找錯：正多邊形的縮放': 'g9-1-3a:q7',
    '找錯：相似多邊形的比例式': 'g9-1-3b:q3',
    '找錯：共用角的相似三角形': 'g9-1-3c:q5',
    '判斷＋理由：兩個三角形相似嗎': 'g9-1-3d:q7',
    '判斷＋理由：兩個多邊形相似嗎': 'g9-1-3b:q7',
    '相似三角形的對應角': 'g9-1-3d:q9',
}
LESSONS = [
    ('g9-1-3a', '1-3(1) 縮放圖形', 'p.39–46、p.59 自我檢核 1', A_SLOTS),
    ('g9-1-3b', '1-3(2) 相似多邊形', 'p.47–50、p.59 自我檢核 2、3、p.60 自我評量 2', B_SLOTS),
    ('g9-1-3c', '1-3(3) 相似三角形的判別：角', 'p.51–53、p.59 自我檢核 4、p.61 自我評量 4', C_SLOTS),
    ('g9-1-3d', '1-3(4) SAS 與 SSS 相似性質', 'p.54–57、p.60–61 自我評量 3、5', D_SLOTS),
]


def raid_links(lid, banks):
    path = ROOT / 'content/raids' / f'{lid}.json'
    if not path.exists():
        return {}
    qs = [q for pool in json.loads(path.read_text(encoding='utf8'))['pools'].values() for q in pool]
    seen, need = {}, []
    for q in qs:
        mm = re.match(r'^(g[\w-]+?)-(q\d+)-\d+$', q['id'])
        if mm and mm.group(2) in banks.get(mm.group(1), ()):
            seen.setdefault(q['topic'], f'{mm.group(1)}:{mm.group(2)}')
        elif q['topic'] not in need:
            need.append(q['topic'])
    used = {}
    for t in need:
        ref = seen.get(t) or RAID_MANUAL.get(t)
        assert ref, f'{lid} 魔王戰 topic「{t}」沒有對應題型（加進 RAID_MANUAL）'
        lid2, s = ref.split(':')
        assert s in banks.get(lid2, ()), f'{lid} 魔王戰 topic「{t}」對到不存在的 {ref}'
        used[t] = ref
    return dict(raidTopics=used) if used else {}


def build():
    total = 0
    banks = {lid: {s[0] for s in slots} for lid, _, _, slots in LESSONS}
    for lid, title, pages, slots in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        dperf, perf, dcont, cont = PERF[lid]
        out_slots = []
        for sid, obj, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=perf.get(sid, dperf), content=cont.get(sid, dcont), variants=variants))
        used_p = sorted({c for s in out_slots for c in s['performance']}, key=list(CODES).index)
        used_c = sorted({c for s in out_slots for c in s['content']}, key=list(CODES).index)
        out = dict(lessonId=lid, section='9-1-3', title=title,
                   source=f'九上教用課本 1-3 {pages}（{TEXTBOOK}；頁邊標「學習內容 S-9-1／S-9-2」）。學習表現與學習內容的敘述依數學領綱（待以九上備課用書核對）。題目自編或改寫自課本，答案已核算',
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p], content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid], **(raid_links(lid, banks) if lid == 'g9-1-3d' else {})))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
