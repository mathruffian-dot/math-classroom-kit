r"""九上 1-2 比例線段：回家作業手寫題庫（g9-1-2a～d），每個題位 5 題。

用法：python -B -X utf8 scripts/homework-src/g9-1-2.py
輸出：content/homework/g9-1-2a.json … g9-1-2d.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g9-1-2a..d.json）一一對應：同 id、同 topic。
每一題由 scripts/quiz-src/g9-1-2-lib.py 的同一個出題函式產生（item['hw']：手寫版題幹、答案、詳解），
所以答案、附圖和課後檢核用同一套 SymPy 核算與座標量測（函式裡的 assert／close）；換數字，不用選項。
概念題（比例式寫法、面積相等、判斷平行的條件、中點連線性質、作法）手寫版改成「寫出／說明」，另補 2 題說明題。
課本自我評量 p.36–38 第 1～6 題與挑錯題：第 3 題 → c q3、第 4 題的線性版 → d q2、第 5 題 → d q6、第 6 題 → d q8、挑錯題 → d q10（題目標註）；
第 1、2 題只在盤點表與課堂。範圍累積：1-2(1) 只用這一堂與先備，依此類推。幾何題每一題附圖（說明題除外）。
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

_spec = importlib.util.spec_from_file_location('g912lib_hw', QSRC / 'g9-1-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
R = L.R
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者|哪一組|哪兩個')
# 第 4 次複審：平台批改以「末答和 answer 等價」判對。題幹要說明／理由的題，answer 沒有理由就把詳解接在後面（「；理由：…」），
# 只交末答（比、數值、照抄題幹的比）不再等價於標答。
WHY_ASK = re.compile(r'說明|理由')
REASON = re.compile(r'所以|因為|由|；理由')


def with_reason(stem, answer, solution):
    if WHY_ASK.search(stem) and not REASON.search(answer):
        return f'{answer}；理由：{solution}'
    return answer


def H(item, note=''):
    h = item['hw']
    stem = h['stem'] + (f'（{note}）' if note else '')
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    assert h['space'] in (1, 2, 3), f'space 只能是 1、2、3：{h["space"]}'
    return dict(stem=stem, **({'figure': item['figure']} if item.get('figure') else {}), answer=with_reason(stem, h['answer'], h['solution']), solution=h['solution'], space=h['space'])


def M(stem, answer, solution, space=1, fig=None):
    """說明題（手寫）：答案是敘述。幾何說明題附只畫已知條件的圖（fig＝L.concept_fig(...)）。"""
    assert not DIAG.search(stem), stem
    assert space in (1, 2, 3), f'space 只能是 1、2、3（作業資料契約與 PDF 樣式 s1～s3）：{space}'
    return dict(stem=stem, **({'figure': fig} if fig else {}), answer=with_reason(stem, answer, solution), solution=solution, space=space)


def sa5_both():
    '''課本 p.37 自我評量 5 的 (1)(2) 同一組資料：合成一題兩小題（Codex 複審：拆成兩題會同卷出現）。'''
    a, e = L.d_diag(15, 2, 3, 'AD'), L.d_diag(15, 2, 3, 'EF')
    assert a['figure'] == e['figure']
    stem = re.sub(r'求 \$\\overline\{AD\}\$ 的長。$', r'求：(1) $\\overline{AD}$ 的長；(2) $\\overline{EF}$ 的長。', a['hw']['stem'])
    assert stem != a['hw']['stem'], a['hw']['stem']
    return M(stem + '（課本 p.37 自我評量 5）', f"(1) {a['hw']['answer']}；(2) {e['hw']['answer']}", f"(1) {a['hw']['solution']}　(2) {e['hw']['solution']}", 3, a['figure'])


A_SLOTS = [
    ('q1', 0, [H(L.a_area_ratio(*v)) for v in [(2, 5), (6, 1), (7, 3), (4, 9), (5, 6)]]),
    ('q2', 0, [H(L.a_area_part(*v)) for v in [(28, 3, 4, 'ADC'), (40, 3, 5, 'DBC'), (54, 5, 4, 'ADC'), (33, 2, 9, 'DBC'), (60, 7, 5, 'ADC')]]),
    ('q3', 0, [H(L.a_same_base(*v)) for v in [(24, 5, 12), (18, 4, 7), (30, 6, 10), (14, 2, 9), (21, 8, 11)]]),
    ('q4', 0, [H(L.a_trap_mid(*v)) for v in [(6, 10), (3, 8), (7, 10), (5, 12), (8, 14)]]),
    ('q5', 0, [H(L.a_split3(*v)) for v in [(30, 1, 3, 2), (48, 2, 1, 3), (50, 3, 2, 5), (42, 1, 5, 1), (28, 2, 3, 2)]]),
    ('q6', 2, [H(L.a_ec(*v)) for v in [(3, 6, 5), (6, 8, 9), (2, 7, 4), (9, 6, 12), (10, 4, 15)]]),
    ('q7', 2, [H(L.a_ae(*v)) for v in [(8, 12, 2, 'AE'), (15, 20, 6, 'EC'), (10, 14, 5, 'AE'), (12, 9, 4, 'EC'), (16, 24, 10, 'AE')]]),
    ('q8', 2, [H(L.a_which(1)), H(L.a_which(2)), H(L.a_which(3)),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上，$\overline{DE}\,/\!/\,\overline{BC}$。若 $\overline{AD}：\overline{AB}=3：7$、$\overline{AC}=14$，求 $\overline{EC}$ 的長，並說明理由。',
                 r'$8$',
                 r'$\overline{DE}\,/\!/\,\overline{BC}$，所以 $\overline{AE}：\overline{AC}=\overline{AD}：\overline{AB}=3：7$，$\overline{AE}=14\times\frac{3}{7}=6$；$\overline{EC}=14-6=8$。', 2, L.concept_fig('pts', 4, R(3, 7), R(3, 7))),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上，$\overline{DE}\,/\!/\,\overline{BC}$。小宇寫「$\overline{AD}：\overline{DB}=\overline{AC}：\overline{AE}$」。這個式子是否一定成立？說明理由並改正。',
                 r'不一定成立；應為 $\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}$（或 $\overline{AD}：\overline{AB}=\overline{AE}：\overline{AC}$）',
                 '左邊是「部分：部分」，右邊也要是「部分：部分」；他把右邊寫成「全長：部分」，前後項的順序也和左邊不對應。', 2, L.concept_fig('de', 5))]),
    ('q9', 2, [H(L.a_alg(*v)) for v in [(3, 4, 2), (2, 3, 5), (5, 8, 6), (5, 7, 4), (6, 9, 4)]]),
    ('q10', 1, [H(L.a_equal(1)), H(L.a_equal(2)), H(L.a_equal(3)), H(L.a_area_to_ratio(6, 10, 2)), H(L.a_area_to_ratio(8, 6, 3))]),
]
B_SLOTS = [
    ('q1', 0, [H(L.b_de(*v)) for v in [(3, 2, 10), (1, 3, 12), (5, 5, 14), (2, 6, 20), (4, 3, 21)]]),
    ('q2', 0, [H(L.b_bc(*v)) for v in [(8, 4, 5), (6, 3, 5), (9, 6, 2), (5, 2, 3), (12, 8, 2)]]),
    ('q3', 0, [H(L.b_ad(*v)) for v in [(2, 6, 5), (6, 3, 8), (4, 10, 9), (3, 4, 7), (10, 6, 14)]]),
    ('q4', 0, [H(L.b_parts(*v)) for v in [(3, 9, 1), (4, 16, 1), (3, 24, 2), (4, 28, 2), (4, 24, 3)]]),
    ('q5', 1, [H(L.b_test(*v)) for v in [(2, 3, 4, 6), (3, 4, 6, 9), (5, 10, 3, 6), (6, 4, 9, 7), (4, 8, 7, 14)]]),
    ('q6', 1, [H(L.b_angle(*v)) for v in [(3, 6, 2, 4, 45), (6, 6, 4, 4, 60), (2, 6, 3, 9, 40), (5, 10, 4, 8, 65), (8, 4, 6, 3, 50)]]),
    ('q7', 2, [H(L.b_trap(1)),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上。若 $\overline{DB}：\overline{AB}=\overline{AE}：\overline{AC}=1：3$，$\overline{DE}$ 和 $\overline{BC}$ 平行嗎？說明理由。',
                 r'不平行：' + r'$\overline{DB}：\overline{AB}=1：3$，所以 $\overline{AD}：\overline{AB}=2：3$，而 $\overline{AE}：\overline{AC}=1：3$，兩個比不相等；若 $\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}：\overline{AB}$ 應該等於 $\overline{AE}：\overline{AC}$，所以不平行。', r'$\overline{DB}：\overline{AB}=1：3$，所以 $\overline{AD}：\overline{AB}=2：3$，而 $\overline{AE}：\overline{AC}=1：3$，兩個比不相等；若 $\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}：\overline{AB}$ 應該等於 $\overline{AE}：\overline{AC}$，所以不平行。', 2, L.concept_fig('pts', 2, R(2, 3), R(1, 3))),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上。若 $\overline{AE}：\overline{AC}=\overline{AD}：\overline{DB}=1：2$，$\overline{DE}$ 和 $\overline{BC}$ 平行嗎？說明理由。',
                 r'不平行：' + r'$\overline{AD}：\overline{DB}=1：2$，所以 $\overline{AD}：\overline{AB}=1：3$，而 $\overline{AE}：\overline{AC}=1：2$，兩個比不相等，所以不平行（左右兩邊一個是「部分：全長」、一個是「部分：部分」）。', r'$\overline{AD}：\overline{DB}=1：2$，所以 $\overline{AD}：\overline{AB}=1：3$，而 $\overline{AE}：\overline{AC}=1：2$，兩個比不相等，所以不平行（左右兩邊一個是「部分：全長」、一個是「部分：部分」）。', 2, L.concept_fig('pts', 3, R(1, 3), R(1, 2))),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上。若 $\overline{AD}：\overline{AB}=\overline{AE}：\overline{EC}$，$\overline{DE}$ 會平行 $\overline{BC}$ 嗎？說明理由。',
                 r'不會平行：' + r'設 $\overline{AD}：\overline{AB}=t$，則 $\overline{AE}：\overline{EC}=t$，$\overline{AE}：\overline{AC}=t：(1+t)\ne t$，和 $\overline{AD}：\overline{AB}$ 不相等，所以不平行（右邊混用了「部分：部分」）。', r'設 $\overline{AD}：\overline{AB}=t$，則 $\overline{AE}：\overline{EC}=t$，$\overline{AE}：\overline{AC}=t：(1+t)\ne t$，和 $\overline{AD}：\overline{AB}$ 不相等，所以不平行（右邊混用了「部分：部分」）。', 2, L.concept_fig('pts', 4, R(3, 5), R(3, 8))),
               M(r'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 $\overline{AB}$、$\overline{AC}$ 上。若 $\overline{AD}：\overline{DB}=2：3$、$\overline{AE}：\overline{AC}=2：3$，$\overline{DE}$ 和 $\overline{BC}$ 平行嗎？說明理由。',
                 r'不平行：' + r'$\overline{AD}：\overline{DB}=2：3$，所以 $\overline{AD}：\overline{AB}=2：5$，而 $\overline{AE}：\overline{AC}=2：3$，兩個比不相等，所以不平行（兩個「2：3」比的是不同的東西）。', r'$\overline{AD}：\overline{DB}=2：3$，所以 $\overline{AD}：\overline{AB}=2：5$，而 $\overline{AE}：\overline{AC}=2：3$，兩個比不相等，所以不平行（兩個「2：3」比的是不同的東西）。', 2, L.concept_fig('pts', 5, R(2, 5), R(2, 3)))]),
    ('q8', 0, [H(L.b_ratio_db(*v)) for v in [(1, 5), (2, 9), (3, 7), (5, 9), (3, 8)]]),
    ('q9', 0, [H(L.b_mix(*v)) for v in [(2, 2, 3, 5), (1, 2, 2, 7), (4, 2, 6, 8), (3, 3, 4, 9), (5, 5, 8, 12)]]),
    ('q10', 0, [H(L.b_de_ratio(*v)) for v in [(1, 3, 24), (2, 5, 21), (3, 2, 15), (4, 1, 20), (1, 1, 13)]]),
]
C_SLOTS = [
    ('q1', 0, [H(L.c_de(v, 'DE')) for v in (12, 15, 7, 20, 31)]),
    ('q2', 0, [H(L.c_de(v, 'BC')) for v in (5, 8, R(11, 2), 13, 9)]),
    ('q3', 2, [H(L.c_perim(8, 10, 12), '課本 p.37 自我評量 3')] + [H(L.c_perim(*v)) for v in [(6, 7, 9), (10, 13, 15), (5, 8, 9), (12, 14, 16)]]),
    ('q4', 0, [H(L.c_sum(*v)) for v in [(2, 3), (6, 4), (5, 5), (8, 7), (4, 9)]]),
    ('q5', 0, [H(L.c_diff(*v)) for v in [(8, 2), (14, 6), (11, 5), (16, 9), (7, 3)]]),
    ('q6', 1, [H(L.c_through(*v)) for v in [(10, 6, 4, 'AE'), (13, 5, 6, 'DE'), (25, 9, 12, 'AE'), (9, 8, 3, 'AE'), (17, 22, 4, 'DE')]]),
    ('q7', 0, [M(r'如圖，$D$、$E$ 分別是 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 的中點。四邊形 $DBCE$ 是什麼四邊形？說明理由。',
                 r'梯形：$\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}=1：1$，所以 $\overline{DE}\,/\!/\,\overline{BC}$；$\overline{DE}=\frac{1}{2}\overline{BC}\ne\overline{BC}$（或 $\overline{DB}$、$\overline{EC}$ 延長後交於 $A$），另一組對邊不平行，只有一組對邊平行', r'$D$、$E$ 是中點，$\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}=1：1$，利用截比例線段判斷 $\overline{DE}\,/\!/\,\overline{BC}$；$\overline{DE}=\frac{1}{2}\overline{BC}$，兩組對邊不會都平行（若都平行就是平行四邊形，$\overline{DE}$ 要等於 $\overline{BC}$），所以 $DBCE$ 是梯形。', 2, L.concept_fig('mid', 1)),
               M(r'如圖，$D$、$E$ 是 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 的中點。$\triangle ADE$ 的面積是 $\triangle ABC$ 的幾分之幾？用同高三角形的面積說明。',
                 r'$\frac{1}{4}$', r'連 $\overline{BE}$：$E$ 是中點，$\triangle ABE=\frac{1}{2}\triangle ABC$（同高、底是一半）；$D$ 是中點，$\triangle ADE=\frac{1}{2}\triangle ABE$；所以是 $\frac{1}{4}$。', 2, L.concept_fig('mid', 2)),
               M(r'如圖，$D$、$E$、$F$ 分別是 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$、$\overline{BC}$ 的中點。說明四邊形 $DBFE$ 是平行四邊形。',
                 r'$D$、$E$ 是 $\overline{AB}$、$\overline{AC}$ 的中點，所以 $\overline{DE}\,/\!/\,\overline{BF}$；$E$、$F$ 是 $\overline{AC}$、$\overline{BC}$ 的中點，所以 $\overline{EF}\,/\!/\,\overline{DB}$；兩組對邊分別平行，是平行四邊形', r'$D$、$E$ 是中點，$\overline{DE}\,/\!/\,\overline{BC}$，即 $\overline{DE}\,/\!/\,\overline{BF}$；$E$、$F$ 是中點，$\overline{EF}\,/\!/\,\overline{AB}$，即 $\overline{EF}\,/\!/\,\overline{DB}$；兩組對邊分別平行。', 2, L.concept_fig('medial', 3)),
               M(r'如圖，$D$、$E$ 分別是 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 的中點。「$\overline{BC}=\frac{1}{2}\overline{DE}$」這個說法正確嗎？說明理由並改正（課本 p.35 自我檢核 3）。',
                 r'不正確；應為 $\overline{DE}=\frac{1}{2}\overline{BC}$', r'$\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}=1：1$，$\overline{DE}\,/\!/\,\overline{BC}$；$\overline{DE}：\overline{BC}=\overline{AD}：\overline{AB}=1：2$。', 2, L.concept_fig('mid', 4)),
               M(r'如圖，$D$ 是 $\triangle ABC$ 的 $\overline{AB}$ 中點，過 $D$ 作 $\overline{BC}$ 的平行線交 $\overline{AC}$ 於 $E$。說明為什麼 $E$ 是 $\overline{AC}$ 的中點。',
                 r'$\overline{AE}：\overline{EC}=\overline{AD}：\overline{DB}=1：1$', r'平行線截比例線段性質①：$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AE}：\overline{EC}=\overline{AD}：\overline{DB}=1：1$，所以 $E$ 是中點（課本 p.30）。', 2, L.concept_fig('midpar', 5))]),
    ('q8', 0, [H(L.c_medial(*v)) for v in [(6, 8, 10), (5, 6, 7), (10, 10, 12), (8, 13, 15), (14, 15, 16)]]),
    ('q9', 0, [H(L.c_alg(*v)) for v in [(1, 1, 3, -1), (2, -1, 3, 2), (1, 4, 1, 12), (3, 1, 5, 4), (1, 5, 4, -2)]]),
    ('q10', 1, [H(L.c_alg(*v, 'par')) for v in [(1, 1, 2, -4), (2, 3, 3, -1), (1, 6, 3, -2), (4, -1, 3, 2), (2, 2, 1, 7)]]),
]
D_SLOTS = [
    ('q1', 0, [H(L.d_ef(*v)) for v in [(3, 5, 9), (4, 2, 10), (5, 10, 3), (2, 7, 4), (6, 4, 9)]]),
    ('q2', 0, [H(L.d_alg(*v)) for v in [(1, 3, 2, 1, 4, 6), (1, -1, 1, 1, 2, 3), (3, 1, 2, 4, 5, 4), (1, 2, 3, -2, 3, 7), (2, -3, 1, 1, 7, 4)]]),
    ('q3', 0, [H(L.d_total(*v)) for v in [(3, 8, 16), (2, 6, 9), (5, 9, 18), (4, 7, 21), (6, 10, 25)]]),
    ('q4', 1, [H(L.d_trap(*v)) for v in [(3, 9, 1, 2), (5, 14, 2, 1), (2, 8, 1, 1), (6, 18, 1, 3), (4, 13, 1, 2)]]),
    ('q5', 1, [H(L.d_trap_dn(*v)) for v in [(2, 9, 3, 4), (4, 12, 1, 3), (3, 13, 2, 3), (5, 11, 1, 2), (6, 14, 3, 1)]]),
    ('q6', 1, [sa5_both()] + [H(L.d_diag(*v)) for v in [(12, 1, 4, 'AD'), (24, 1, 2, 'EF'), (20, 3, 5, 'AD'), (18, 1, 2, 'AD')]]),
    ('q7', 2, [H(L.d_construct(*v)) for v in [(2, 5), (3, 5), (1, 3), (4, 5), (2, 7)]]),
    ('q8', 2, [H(L.d_how(3, 5), '課本 p.38 自我評量 6')] + [H(L.d_how(*v)) for v in [(1, 3), (2, 5), (5, 8), (3, 7)]]),
    ('q9', 1, [H(L.d_trap_inv(*v)) for v in [(2, 6, 1, 1), (3, 6, 1, 2), (4, 8, 1, 3), (6, 9, 2, 1), (5, 7, 1, 1)]]),
    ('q10', 0, [H(L.d_fix(2, 3, 3, 4), '課本 p.38 挑錯題')] + [H(L.d_fix(*v)) for v in [(3, 3, 2, 5), (4, 4, 1, 3), (2, 6, 5, 6), (5, 5, 4, 6)]]),
]

# ═════════════════ 課綱、對應與匯出 ═════════════════
TEXTBOOK = '九年級/01_115國中數學3上課本PDF/01_115國中數學3上課本PDF(教)/02_115國中數學3上課本_1-2 比例線段(教).pdf'
# 學習內容代碼抄自教用課本頁邊（S-9-3）；敘述與學習表現依國家教育研究院數學領綱（待老師以九上備課用書核對）。
CODES = {
    's-IV-10': ('performance', '理解三角形相似的性質，利用對應角相等或對應邊成比例，判斷兩個三角形的相似，並能應用於解決幾何與日常生活的問題。'),
    'S-9-3': ('content', '平行線截比例線段：連接三角形兩邊中點的線段必平行於第三邊（其長度等於第三邊的一半）；平行線截比例線段性質；利用截線段成比例判定兩直線平行；平行線截比例線段性質的應用。'),
}
PERF = {lid: (['s-IV-10'], {}, ['S-9-3'], {}) for lid in ('g9-1-2a', 'g9-1-2b', 'g9-1-2c', 'g9-1-2d')}
# 課堂 IRS 頁（slide.id）→ 題位（概念頁、複習頁沒有對應題型就不列）
ACTS = {
    'g9-1-2a': {'a-predict': ['q1'], 'a-explore': ['q1'], 'a-key': ['q1'], 'a-ex1': ['q1'], 'a-semi': ['q2'], 'a-ex1-practice': ['q4'], 'a-slide': ['q6'], 'a-why': ['q10'], 'a-ex2': ['q6'], 'a-ex2-practice': ['q7'], 'a-error': ['q6'], 'a-exit': ['q6', 'q10']},
    'g9-1-2b': {'b-predict': ['q1'], 'b-explore': ['q1'], 'b-derive': ['q1'], 'b-ex3': ['q3'], 'b-semi': ['q3'], 'b-ex3-practice': ['q4'], 'b-converse-explore': ['q5'], 'b-converse': ['q5'], 'b-converse-practice': ['q6'], 'b-trap': ['q7'], 'b-error': ['q1'], 'b-exit': ['q1', 'q5']},
    'g9-1-2c': {'c-predict': ['q1'], 'c-explore': ['q1'], 'c-midpoint': ['q7'], 'c-ex4': ['q4'], 'c-semi': ['q3'], 'c-ex4-practice': ['q5'], 'c-mid-converse': ['q6'], 'c-mid-practice': ['q6'], 'c-error': ['q3'], 'c-exit': ['q1', 'q3']},
    'g9-1-2d': {'d-predict': ['q1'], 'd-explore': ['q1'], 'd-transversal': ['q1'], 'd-transversal-practice': ['q2'], 'd-ex5': ['q4'], 'd-semi': ['q4'], 'd-ex5-practice': ['q5'], 'd-ex6': ['q7'], 'd-ex6-practice': ['q8'], 'd-error': ['q10'], 'd-exit': ['q4']},
}
ITEM_LINKS = {lid: {} for lid in ACTS}
RAID_MANUAL = {
    '梯形中面積相等的三角形': 'g9-1-2a:q3',
    '找錯：性質①求 EC': 'g9-1-2a:q6',
    '找錯：性質②列方程式': 'g9-1-2b:q3',
    '找錯：中點連成的三角形周長': 'g9-1-2c:q3',
    '找錯：梯形中的平行線': 'g9-1-2d:q4',
    '找錯：截線上的線段': 'g9-1-2d:q10',
    '判斷＋理由：是否平行': 'g9-1-2b:q5',
}
LESSONS = [
    ('g9-1-2a', '1-2(1) 面積與底邊、平行線截比例線段', 'p.20–24', A_SLOTS),
    ('g9-1-2b', '1-2(2) 性質②與判斷平行', 'p.25–28、p.35 自我檢核 2', B_SLOTS),
    ('g9-1-2c', '1-2(3) 三角形兩邊中點連線段', 'p.29–30、p.35 自我檢核 3、p.37 自我評量 3', C_SLOTS),
    ('g9-1-2d', '1-2(4) 平行線截比例線段的應用', 'p.31–33、p.37–38 自我評量 5、6、挑錯題', D_SLOTS),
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
        lesson = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
        sids = {s['id'] for s in lesson['slides']}
        for k in ACTS[lid]:
            assert k in sids, f'{lid}：links 的頁面 {k} 不存在'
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
        out = dict(lessonId=lid, section='9-1-2', title=title,
                   source=f'九上教用課本 1-2 {pages}（{TEXTBOOK}；頁邊標「學習內容 S-9-3」）。學習表現與學習內容的敘述依數學領綱（待以九上備課用書核對）。題目自編或改寫自課本，答案已核算',
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p], content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid], **(raid_links(lid, banks) if lid == 'g9-1-2d' else {})))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
