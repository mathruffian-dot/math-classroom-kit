r"""九上 3-2 三角形的外心、內心與重心：回家作業手寫題庫（g9-3-2a～f），每個題位 5 題。

用法：python -B -X utf8 scripts/homework-src/g9-3-2.py
輸出：content/homework/g9-3-2a.json … g9-3-2f.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g9-3-2a..f.json）一一對應：同 id、同 topic。
每一題由 scripts/quiz-src/g9-3-2-lib.py 的同一個出題函式產生（item['hw']：手寫版題幹、答案、詳解），
所以答案、附圖和課後檢核用同一套 SymPy 核算與座標量測（函式裡的 assert）；換數字或換情境，不用選項。
課本自我評量 p.169–170 第 1、2、3、5 題放進對應的題位（題目標註）；第 4、6 題只在盤點表。
範圍累積：3-2(1) 只用這一堂與先備，依此類推。幾何題每一題附圖（概念題、情境題除外）。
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

_spec = importlib.util.spec_from_file_location('g932lib_hw', QSRC / 'g9-3-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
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


SA = '課本 p.169 自我評量'
A_SLOTS = [
    ('q1', 0, [H(L.a_def('lines')), H(L.a_def('equal')), H(L.a_def('min')),
               M('外心一定在三角形的內部嗎？說明理由並舉例。', '不一定',
                 '銳角三角形的外心在內部；直角三角形的外心在斜邊中點；鈍角三角形的外心在外部。', 1),
               M('外接圓的圓心是三角形的什麼心？外接圓通過三角形的哪幾個點？', '外心；三個頂點',
                 '外心到三頂點等距，以外心為圓心、外心到頂點的距離為半徑畫圓，圓通過三個頂點，就是外接圓。', 1)]),
    ('q2', 0, [H(L.a_alg(5, -8, 3, 8), f'{SA} 1'), H(L.a_alg(4, -3, 2, 9)), H(L.a_alg(7, -4, 3, 12)), H(L.a_alg(3, 1, 1, 11)), H(L.a_alg(5, -6, 2, 15))]),
    ('q3', 1, [H(L.a_pos(a)) for a in [(54, 62, 64), (105, 40, 35), (90, 28, 62), (75, 70, 35), (40, 30, 110)]]),
    ('q4', 2, [H(L.a_boc(a, b)) for a, b in [(62, 60), (66, 54), (52, 70), (74, 46), (46, 76)]]),
    ('q5', 2, [H(L.a_inv(a, b)) for a, b in [(44, 70), (64, 50), (78, 46), (48, 70), (40, 70)]]),
    ('q6', 2, [H(L.a_iso(k)) for k in (24, 26, 42, 22, 36)]),
    ('q7', 2, [H(L.a_obc(a, b)) for a, b in [(54, 64), (56, 60), (46, 72), (68, 50), (76, 48)]]),
    ('q8', 2, [H(L.a_acb(aoc, k)) for aoc, k in [(98, 31), (90, 27), (116, 32), (104, 34), (80, 28)]]),
    ('q9', 2, [H(L.a_aob(a, b)) for a, b in [(62, 60), (68, 50), (58, 64), (74, 46), (52, 70)]]),
    ('q10', 0, [H(L.a_diam(n)) for n in (5, 8, 10, 11, 15)]),
]
# 等腰三角形的外接圓半徑：q7 題位是「外心在內部」（銳角：2×腰² ＞ 底²），q8 是「外心在外部」（鈍角）
B_ACUTE = [(15, 18), (10, 12), (25, 30), (17, 16), (25, 14)]
B_OBTUSE = [(15, 24), (5, 8), (10, 16), (17, 30), (25, 48)]
assert all(2 * l * l > b * b for l, b in B_ACUTE) and all(2 * l * l < b * b for l, b in B_OBTUSE), '等腰三角形的銳角／鈍角分到錯的題位'
B_SLOTS = [
    ('q1', 0, [H(L.b_obtuse(a, b)) for a, b in [(108, 40), (122, 28), (100, 45), (128, 24), (118, 30)]]),
    ('q2', 0, [H(L.b_obt_inv(a, b)) for a, b in [(124, 30), (126, 26), (106, 40), (132, 22), (102, 44)]]),
    ('q3', 0, [H(L.b_two(m)) for m in (134, 94, 146, 74, 86)]),
    ('q4', 1, [H(L.b_right(a, b)) for a, b in [(9, 12), (8, 15), (12, 16), (7, 24), (20, 21)]]),
    ('q5', 1, [H(L.b_leg(r, a)) for r, a in [(13, 24), (17, 16), (25, 14), (37, 24), (41, 18)]]),
    ('q6', 1, [H(L.b_ocbc(k)) for k in (3, 5, 9, 7, 12)]),
    ('q7', 2, [H(L.b_isoR(leg, base)) for leg, base in B_ACUTE]),
    ('q8', 2, [H(L.b_isoR(leg, base)) for leg, base in B_OBTUSE]),
    ('q9', 1, [H(L.b_median_right(c)) for c in (13, 39, 68, 58, 40)]),
    ('q10', 1, [H(L.b_right_angle(a)) for a in (30, 33, 22, 28, 38)]),
]
C_SLOTS = [
    # 「到三邊等距的點」的情境題放在 q8（同一概念不在兩個題位重複出現，避免同卷互答）
    ('q1', 0, [H(L.c_def('lines')), H(L.c_def('dist')),
               M('在紙上找三角形的內心，最少要作幾條角平分線？說明理由。', '兩條',
                 '兩條角平分線的交點 $I$ 到三邊等距，由角平分線判別性質，$I$ 也在第三個角的平分線上，所以作兩條就夠。', 2),
               M('內心一定在三角形的內部嗎？說明理由。', '一定在內部',
                 '內心是三內角平分線的交點，每一條內角平分線都在三角形內部，所以交點也在內部（和外心不同）。', 1),
               M('內切圓的圓心是三角形的什麼心？內切圓和三角形的三邊有什麼關係？', '內心；和三邊都相切',
                 '內心到三邊等距，以內心為圓心、內心到邊的距離為半徑畫圓，圓和三邊各只碰一點（相切），就是內切圓。', 1)]),
    ('q2', 0, [H(L.c_dist(d)) for d in (2, 6, 7, 3, 8)]),
    ('q3', 1, [H(L.c_cmp('obt')), H(L.c_right_centers()), H(L.c_cmp('fact')),
               M('「三角形的內心到其三頂點等距離」這個說法正確嗎？說明理由（課本 p.168 自我檢核 3）。', '不正確', '內心到三「邊」等距；到三頂點等距的是外心。', 1),
               M('「不論是何種三角形，其內心一定在三角形內部」這個說法正確嗎？說明理由（課本 p.168 自我檢核 4）。', '正確', '內心是三內角平分線的交點，角平分線都在三角形內部，交點也在內部。', 1)]),
    ('q4', 2, [H(L.c_bic(a, b)) for a, b in [(62, 58), (76, 50), (104, 40), (48, 66), (118, 30)]]),
    ('q5', 2, [H(L.c_inv(a, b)) for a, b in [(38, 76), (66, 56), (94, 50), (112, 36), (46, 70)]]),
    ('q6', 2, [H(L.c_half(b, c)) for b, c in [(60, 50), (72, 44), (40, 80), (66, 64), (54, 70)]]),
    ('q7', 2, [H(L.c_par(5, 7, 8), f'{SA} 3'), H(L.c_par(6, 8, 9)), H(L.c_par(9, 7, 8)), H(L.c_par(10, 11, 9)), H(L.c_par(7, 10, 12))]),
    ('q8', 0, [H(L.c_stage('road')), H(L.c_stage('well')),
               M('外心和內心可能是同一點嗎？什麼樣的三角形會這樣？說明理由。', '可能；正三角形',
                 '正三角形的中垂線、角平分線、中線都重合，所以外心、內心（和重心）是同一點。', 1),
               M('直角三角形的外心在哪裡？它的外接圓半徑和斜邊有什麼關係？說明理由。', '斜邊的中點；半徑是斜邊的一半',
                 '直角所對的弦是外接圓的直徑，圓心（外心）在斜邊的中點，外接圓半徑＝斜邊÷2。', 1),
               M('一個三角形的內切圓半徑是 $r$。內心到三邊的距離各是多少？說明理由。', '都是 r',
                 '內切圓和三邊相切，切點和圓心的連線垂直於邊、長度是半徑，所以內心到三邊的距離都是 $r$。', 1)]),
    ('q9', 2, [H(L.c_diff(a, b)) for a, b in [(72, 58), (84, 50), (82, 50), (86, 50), (88, 46)]]),
    ('q10', 2, [H(L.c_bc(b, c)) for b, c in [(50, 70), (64, 48), (80, 40), (30, 70), (56, 88)]]),
]
D_SLOTS = [
    ('q1', 0, [H(L.d_ratio(a, b, c)) for a, b, c in [(7, 6, 5), (11, 10, 6), (13, 11, 9), (11, 9, 7), (15, 12, 9)]]),
    ('q2', 0, [H(L.d_part(a, b, c, S)) for a, b, c, S in [(14, 15, 13, 84), (21, 10, 17, 84), (10, 17, 9, 36), (5, 5, 6, 12), (16, 10, 10, 48)]]),
    ('q3', 0, [H(L.d_right_part(c, a)) for c, a in [(20, 16), (13, 12), (17, 8), (25, 7), (26, 24)]]),
    ('q4', 1, [H(L.d_area(a, b, c)) for a, b, c in [(13, 20, 21), (24, 45, 51), (18, 24, 30), (39, 80, 89), (30, 40, 50)]]),
    ('q5', 1, [H(L.d_r(a, b, c)) for a, b, c in [(25, 25, 14), (17, 10, 9), (6, 5, 5), (20, 21, 29), (7, 24, 25)]]),
    ('q6', 1, [H(L.d_iso(leg, base)) for leg, base in [(17, 16), (29, 42), (5, 8), (25, 14), (15, 18)]]),
    ('q7', 2, [H(L.d_right_r(a, b)) for a, b in [(7, 24), (12, 16), (20, 21), (9, 12), (11, 60)]]),
    ('q8', 2, [H(L.d_right_r(a, b, 'hyp')) for a, b in [(16, 30), (8, 15), (9, 40), (15, 20), (12, 35)]]),
    ('q9', 2, [H(L.d_Rr(6, 8), f'{SA} 2'), H(L.d_Rr(20, 48)), H(L.d_Rr(33, 56)), H(L.d_Rr(28, 45)), H(L.d_Rr(24, 32))]),
    ('q10', 2, [H(L.d_per(c, r)) for c, r in [(65, 7), (85, 14), (39, 6), (75, 9), (58, 12)]]),
]
E_SLOTS = [
    ('q1', 2, [H(L.e_ag('ag', n)) for n in (42, 27, 75, 48, 54)]),
    ('q2', 2, [H(L.e_ag('gd', n)) for n in (46, 48, 44, 20, 38)]),
    ('q3', 2, [H(L.e_ag('ad', n)) for n in (34, 11, 13, 35, 21)]),
    ('q4', 2, [H(L.e_sum(a, b, c)) for a, b, c in [(60, 54, 48), (66, 57, 48), (12, 9, 6), (72, 63, 54), (78, 72, 66)]]),
    ('q5', 1, [H(L.e_fact('ratio')), H(L.e_fact('inside')), H(L.e_fact('point')),
               M('「若 $G$ 是 $\\triangle ABC$ 的重心，則 $\\overline{AG}=\\overline{BG}=\\overline{CG}$」這個說法正確嗎？說明理由（課本 p.168 自我檢核 5）。', '不一定正確（正三角形才成立）', '重心把中線分成 2：1，但三條中線不一定等長；正三角形時三條中線等長，才有 $\\overline{AG}=\\overline{BG}=\\overline{CG}$。', 1),
               M('用針線吊起三角形紙板的一個頂點，鉛直線會通過對邊的哪一點？三次懸吊的鉛直線交於哪一點？（課本 p.161 問題探索）', '對邊的中點；重心', '鉛直線把紙板分成重量相等的兩半，是中線；三條中線交於重心，頂住重心可以平衡。', 1)]),
    ('q6', 2, [H(L.e_alg(p, q)) for p, q in [(6, 21), (7, 21), (8, 21), (9, 21), (11, 20)]]),
    ('q7', 2, [H(L.e_iso(leg, base)) for leg, base in [(10, 12), (25, 14), (15, 18), (17, 30), (13, 24)]]),
    ('q8', 2, [H(L.e_eq(s)) for s in (3, 15, 18, 24, 30)]),
    ('q9', 2, [H(L.e_two(gd, ge)) for gd, ge in [(3, 2), (15, 4), (2, 6), (8, 13), (12, 3)]]),
    ('q10', 1, [H(L.e_de(n)) for n in (10, 16, 20, 15, 9)]),
]
F_SLOTS = [
    ('q1', 0, [H(L.f_third(S, w)) for S, w in [(90, 'ABG'), (78, 'BCG'), (69, 'ACG'), (102, 'ABG'), (114, 'BCG')]]),
    ('q2', 0, [H(L.f_six(s, p)) for s, p in [(8, 'GBD'), (11, 'AGF'), (12, 'GCE'), (3, 'GDC'), (9, 'AGE')]]),
    ('q3', 0, [H(L.f_six(S, p, 'part')) for S, p in [(108, 'GBD'), (84, 'AGE'), (42, 'GDC'), (126, 'GCE'), (36, 'AGF')]]),
    ('q4', 1, [H(L.f_right(ab, ac)) for ab, ac in [(16, 20), (9, 41), (15, 17), (7, 25), (20, 25)]]),
    ('q5', 1, [H(L.f_iso(leg, base)) for leg, base in [(25, 14), (17, 16), (15, 18), (13, 24), (10, 16)]]),
    ('q6', 1, [H(L.f_pg_len(og)) for og in (7, 2, 6, 8, 11)]),
    ('q7', 1, [H(L.f_pg_area(s)) for s in (6, 5, 9, 8, 10)]),
    ('q8', 1, [H(L.f_eg(ac)) for ac in (84, 12, 42, 90, 102)]),
    ('q9', 1, [H(L.f_eg(ac, True)) for ac in (78, 36, 114, 54, 66)]),
    ('q10', 1, [H(L.f_quad(12, 9), '課本 p.170 自我評量 5(1)'), H(L.f_quad(6, 8)), H(L.f_quad(10, 12)), H(L.f_quad(9, 14)), H(L.f_quad(12, 5))]),
]

# ═════════════════ 課綱、對應與匯出 ═════════════════
TEXTBOOK = '九年級/01_115國中數學3上課本PDF/01_115國中數學3上課本PDF(教)/10_115國中數學3上課本_3-2 三角形的外心、內心與重心(教).pdf'
# 學習內容代碼抄自教用課本頁邊（S-9-8 外心、S-9-9 內心、S-9-10 重心）；敘述與學習表現 s-IV-11 依國家教育研究院數學領綱（待老師以九上備課用書核對）。
CODES = {
    's-IV-11': ('performance', '理解三角形重心、外心、內心的意義和其相關性質。'),
    's-IV-7': ('performance', '理解畢氏定理與其逆敘述，並能應用於數學解題與日常生活的問題。'),
    'S-9-8': ('content', '三角形的外心：外心的意義與外接圓；三角形的外心到三角形的三個頂點等距；直角三角形的外心即斜邊的中點。'),
    'S-9-9': ('content', '三角形的內心：內心的意義與內切圓；三角形的內心到三角形的三邊等距；三角形的面積＝周長×內切圓半徑÷2。'),
    'S-9-10': ('content', '三角形的重心：重心的意義與中線；三角形的三條中線將三角形面積六等份；重心到頂點的距離等於它到對邊中點的兩倍；重心的物理意義。'),
}
PERF = {
    'g9-3-2a': (['s-IV-11'], {}, ['S-9-8'], {}),
    'g9-3-2b': (['s-IV-11'], {'q4': ['s-IV-11', 's-IV-7'], 'q5': ['s-IV-11', 's-IV-7'], 'q6': ['s-IV-11', 's-IV-7'], 'q7': ['s-IV-11', 's-IV-7'], 'q8': ['s-IV-11', 's-IV-7']}, ['S-9-8'], {}),
    'g9-3-2c': (['s-IV-11'], {}, ['S-9-9'], {'q3': ['S-9-8', 'S-9-9'], 'q8': ['S-9-8', 'S-9-9'], 'q9': ['S-9-8', 'S-9-9']}),
    'g9-3-2d': (['s-IV-11'], {'q3': ['s-IV-11', 's-IV-7'], 'q6': ['s-IV-11', 's-IV-7'], 'q7': ['s-IV-11', 's-IV-7'], 'q8': ['s-IV-11', 's-IV-7']}, ['S-9-9'], {'q9': ['S-9-8', 'S-9-9']}),
    'g9-3-2e': (['s-IV-11'], {'q7': ['s-IV-11', 's-IV-7'], 'q8': ['s-IV-11', 's-IV-7']}, ['S-9-10'], {'q5': ['S-9-8', 'S-9-9', 'S-9-10']}),
    'g9-3-2f': (['s-IV-11'], {'q4': ['s-IV-11', 's-IV-7'], 'q5': ['s-IV-11', 's-IV-7']}, ['S-9-10'], {'q8': ['S-9-8', 'S-9-10'], 'q9': ['S-9-8', 'S-9-10']}),
}
# 課堂 IRS 頁（slide.id）→ 題位；多小題頁逐小題對應
ACTS = {
    'g9-3-2a': {'a-retrieve': ['q1', 'q4'], 'a-predict': ['q1'], 'a-explore': ['q3'], 'a-concur': ['q1'], 'a-circum': ['q3'], 'a-ex1': ['q4'], 'a-semi': ['q7'], 'a-ex1-practice': ['q5', 'q6', 'q8'], 'a-error': ['q4'], 'a-exit': ['q1']},
    'g9-3-2b': {'b-retrieve': ['q4', 'q7'], 'b-predict': ['q1'], 'b-ex2': ['q1'], 'b-ex2-practice': ['q3'], 'b-explore': ['q9'], 'b-ex3': ['q4'], 'b-ex3-practice': ['q6'], 'b-ex4': ['q8'], 'b-semi': ['q7'], 'b-ex4-practice': ['q7'], 'b-error': ['q3'], 'b-exit': ['q3']},
    'g9-3-2c': {'c-retrieve': ['q2', 'q4'], 'c-predict': ['q1'], 'c-explore': ['q3'], 'c-concur': ['q1'], 'c-compare': ['q2'], 'c-ex5': ['q4'], 'c-semi': ['q4'], 'c-ex5-practice': ['q4', 'q5'], 'c-error': ['q8'], 'c-exit': ['q3']},
    'g9-3-2d': {'d-retrieve': ['q7'], 'd-predict': ['q1'], 'd-ex6': ['q1'], 'd-ex6-practice': ['q3'], 'd-ex7': ['q4'], 'd-semi': ['q5'], 'd-ex7-practice': ['q6'], 'd-explore': ['q7'], 'd-ex8': ['q7'], 'd-ex8-practice': ['q8'], 'd-error': ['q7'], 'd-exit': ['q1']},
    'g9-3-2e': {'e-retrieve': ['q10', 'q1'], 'e-predict': ['q5'], 'e-explore': ['q1'], 'e-median': ['q1', 'q2'], 'e-proof': ['q3'], 'e-compare': ['q5'], 'e-ex': ['q2', 'q3'], 'e-semi': ['q2', 'q3'], 'e-practice': ['q4'], 'e-error': ['q1'], 'e-exit': ['q5']},
    'g9-3-2f': {'f-retrieve': ['q1'], 'f-predict': ['q1'], 'f-ex9': ['q1'], 'f-explore': ['q3'], 'f-ex9-practice': ['q3'], 'f-ex10': ['q4'], 'f-ex10-practice': ['q5'], 'f-ex11': ['q6', 'q7'], 'f-ex11-practice': ['q7'], 'f-ex12': ['q8'], 'f-ex12-practice': ['q9'], 'f-error': ['q2']},
}
ITEM_LINKS = {
    'g9-3-2a': {'a-retrieve': [['q1'], ['q4']], 'a-ex1-practice': [['q5'], ['q6'], ['q8']]},
    'g9-3-2b': {'b-retrieve': [[], ['q4'], ['q7']]},
    'g9-3-2c': {'c-retrieve': [['q2'], ['q4'], ['q4']], 'c-compare': [['q2'], []], 'c-ex5-practice': [['q4'], ['q5']]},
    'g9-3-2d': {'d-retrieve': [[], [], ['q7']]},
    'g9-3-2e': {'e-retrieve': [['q10'], ['q1']], 'e-median': [['q1'], ['q2']], 'e-ex': [['q2'], ['q3']], 'e-semi': [['q2'], ['q3']]},
    'g9-3-2f': {'f-retrieve': [[], ['q1']], 'f-ex11': [['q6'], ['q7']]},
}
RAID_MANUAL = {
    '找錯：外心與 ∠BOC': 'g9-3-2a:q4',
    '找錯：鈍角三角形的 ∠BOC': 'g9-3-2b:q1',
    '找錯：內心與 ∠BIC': 'g9-3-2c:q4',
    '找錯：直角三角形的內切圓半徑': 'g9-3-2d:q7',
    '找錯：重心與面積': 'g9-3-2f:q3',
    '判斷＋理由：三個「心」的位置': 'g9-3-2c:q3',
    '三個「心」的性質': 'g9-3-2e:q5',
    '等腰三角形的外接圓半徑': 'g9-3-2b:q7',
    '角平分線分成的兩塊面積比': 'g9-3-2d:q1',
    '素養題：牌堆的位置': 'g9-3-2b:q4',
}
LESSONS = [
    ('g9-3-2a', '3-2(1) 外心的意義與性質', 'p.148–150、p.169 自我評量 1', A_SLOTS),
    ('g9-3-2b', '3-2(2) 鈍角、直角、等腰三角形的外心', 'p.151–153', B_SLOTS),
    ('g9-3-2c', '3-2(3) 內心的意義與性質', 'p.154–156、p.169 自我評量 3、p.171 挑錯題', C_SLOTS),
    ('g9-3-2d', '3-2(4) 內心與面積、內切圓半徑', 'p.157–159、p.169 自我評量 2', D_SLOTS),
    ('g9-3-2e', '3-2(5) 重心的意義與性質', 'p.160–163', E_SLOTS),
    ('g9-3-2f', '3-2(6) 重心與面積、應用', 'p.164–168、p.170 自我評量 5', F_SLOTS),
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
        qstems = {v['stem'] for s in quiz['slots'] for v in s['variants']}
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
        out = dict(lessonId=lid, section='9-3-2', title=title,
                   source=f'九上教用課本 3-2 {pages}（{TEXTBOOK}；頁邊標「學習內容 S-9-8／S-9-9／S-9-10」）。學習表現與學習內容的敘述依數學領綱（待以九上備課用書核對）。題目自編或改寫自課本，答案已核算',
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p], content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid], **(raid_links(lid, banks) if lid == 'g9-3-2f' else {})))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
