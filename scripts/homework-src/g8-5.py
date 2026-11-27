r"""八上第 5 章 統計資料處理：回家作業手寫題庫（g8-5a～d），每個題位至少 5 題。

用法：python -X utf8 scripts/homework-src/g8-5.py
輸出：content/homework/g8-5a.json … g8-5d.json（格式見 docs/HOMEWORK.md）、scripts/homework-src/g8-5-hwsig.json（每一題的資料指紋，
      洩答自查與抽卷檢查用：同一份作業不可以有兩題用同一組資料）。

題位和課後檢核題庫（content/quizzes/g8-5a..d.json）一一對應：同 id、同 topic；用同一套出題函式（scripts/quiz-src/g8-5qb.py），
換種子出新的資料，改成手寫題（拿掉選項，改成「求…」「寫出…」「說明…」）。課本自我評量第 1、2、3、4 題與備課用書會考觀測站的
題目放進對應的題位（solution 註明出處）；每一組課本資料在整章作業裡只出現在一個題位。範圍累積：第 1 堂只用 5-1，依此類推。
核算：答案都由資料用 SymPy Rational 算出（g8-5qb.py 的出題函式），課本題的答案另外和備課用書紅字比對（見下方 TEXTBOOK）。
"""
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))
_s = importlib.util.spec_from_file_location('g85qb', QS / 'g8-5qb.py')
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)
L = Q.L
from sympy import Rational  # noqa: E402

R = Rational
num, pct, cum, g, mid = L.num, L.pct, L.cum, L.g, L.mid
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.36–37（教學活動連結分析表第 5 章：學習表現 d-IV-1，學習內容 D-8-1）'
GUIDE_P = '備課用書 06-115國中數學2上-備課-L05(115f231514).pdf'
CODES = {
    'd-IV-1': ('performance', '理解常用統計圖表，並能運用簡單統計量分析資料的特性及使用統計軟體的資訊表徵，與人溝通。'),
    'D-8-1': ('content', '統計資料處理：累積次數、相對次數、累積相對次數折線圖。'),
}
P = ['d-IV-1']
CC = ['D-8-1']


def hw(q, space=2, src=''):
    out = Q.hw_item(q, space=space, src=src)
    assert not DIAG.search(out['stem']), f'像選擇題：{out["stem"]}'
    return out


def gen(lesson, sid, fn, n, used, space=2):
    """用課後檢核同一個出題函式、不同種子出 n 題手寫題（資料指紋不重複）。"""
    out, k = [], 0
    while len(out) < n:
        rng = random.Random(f'hw-{lesson}-{sid}-{k}')
        k += 1
        q = fn(rng)
        if q.get('sig') in used or any(o['stem'] == Q.hw_item(q)['stem'] for o in out):
            continue
        # 第 1 次複審：整章作業同卷時，這一題要算的點／組中點不可以畫在別題的附圖上，也不可以和別題要算的相同（反之亦然）
        if q['asks'] & (ASKED | SHOWN) or q['shows'] & ASKED:
            continue
        ASKED.update(q['asks'])
        SHOWN.update(q['shows'])
        used.add(q.get('sig'))
        out.append(hw(q, space))
    return out


# ───────── 課本題（自我評量、會考觀測站）：答案和備課用書紅字比對 ─────────
def tb_hongda():
    """自評 1(1)：宏達班上 25 人身高次數分配折線圖，160～170 公分占全班的百分比（16%）。"""
    cs = [3, 7, 10, 4, 1]
    rngs = L.ranges(130, 10, 5)
    fig = L.svg_chart([130, 140, 150, 160, 170, 180], [dict(pts=[(mid(a, b), c) for (a, b), c in zip(rngs, cs)], name='')], '次數（人）', '身高（公分）', xbreak=True, ystep=4, ymax=20)
    ans = pct(cs[3], 25)
    assert ans == 16
    return dict(stem='附圖是宏達班上 25 位同學身高的次數分配折線圖。身高 160～170 公分的人數占全班的百分比是多少？', answer='16%',
                solution=r'讀折點 $(165,4)$：這一組 $4$ 人，$\dfrac{4}{25}\times100\%=16\%$。（課本 p.208 自我評量第 1 題 (1)；備課用書 p.300 紅字 16%）',
                space=1, figure=fig, sig=('tb', 'hongda'))


def tb_hospital():
    """自評 2(2)：家和醫院 11 月 1000 個病人，住院 20～25 天的有 50 人。"""
    rs = [35, 25, 10, 20, 5, 5]
    rngs = L.ranges(0, 5, 6)
    fig = L.svg_chart([0, 5, 10, 15, 20, 25, 30], [dict(pts=[(mid(a, b), r) for (a, b), r in zip(rngs, rs)], name='')], '相對次數（%）', '住院天數（天）', ystep=5, ymax=45)
    ans = R(1000 * rs[4], 100)
    assert sum(rs) == 100 and ans == 50
    return dict(stem='附圖是家和醫院住院部統計今年 11 月病人住院天數的相對次數分配折線圖。如果 11 月共有 1000 個病人住院，住院 20～25 天的病人有多少人？', answer='50 人',
                solution=r'讀折點 $(22.5,5)$：20～25 天占 $5\%$，$1000\times5\%=50$（人）。（課本 p.208 自我評量第 2 題 (2)；備課用書 p.300 紅字 50 人）',
                space=1, figure=fig, sig=('tb', 'hospital'))


def tb_badminton():
    """備課用書會考觀測站（搭配自評 2）：200 人，30～40 與 50～60 歲的相對次數 a%＋b%＝51。"""
    cs = [13, 50, None, 28, None, 7]
    known = sum(c for c in cs if c is not None)
    ans = pct(200 - known, 200)
    assert ans == 51
    fig = L.svg_table([['年齡（歲）', '10～20', '20～30', '30～40', '40～50', '50～60', '60～70'], ['次數（人）'] + ['?' if c is None else str(c) for c in cs]])
    return dict(stem='樂活羽球俱樂部 200 名會員年齡的次數分配表如附表，其中 30～40 歲及 50～60 歲的次數因汙損看不出來（?）。若這兩組的相對次數分別為 a%、b%，求 a＋b。',
                answer='51', solution=r'兩組合計 $200-(13+50+28+7)=102$ 人，$a+b=\dfrac{102}{200}\times100=51$。（備課用書 p.300 會考觀測站，紅字 (C) 51）',
                space=2, figure=fig, sig=('tb', 'badminton'))


def tb_huiwen():
    """自評 3：惠雯班上身高累積次數折線圖 → 次數分配表（2、3、8、5、2）。"""
    cu = [2, 5, 13, 18, 20]
    rngs = L.ranges(140, 10, 5)
    fig = L.chart_cum('身高（公分）', rngs, cu)
    d = L.diffs(cu)
    assert d == [2, 3, 8, 5, 2]
    return dict(stem='附圖是惠雯班上同學身高的累積次數分配折線圖。完成班上同學身高的次數分配表（寫出 140～150、150～160、160～170、170～180、180～190 公分各組的人數與合計）。',
                answer='2、3、8、5、2 人，合計 20 人', solution=r'相鄰兩點相減：$2-0=2$、$5-2=3$、$13-5=8$、$18-13=5$、$20-18=2$，合計 $20$。（課本 p.209 自我評量第 3 題；備課用書 p.301 紅字）',
                space=2, figure=fig, sig=('tb', 'huiwen'))


def tb_mrt():
    """自評 4(3)：1 月與 2 月哪一個範圍的相對次數差距最大（10～20 次）。"""
    rngs = L.ranges(0, 10, 6)
    a = [24, 36, 48, 62, 88, 100]
    b = [10, 48, 52, 58, 84, 100]
    fig = L.chart_cum('搭乘次數（次）', rngs, [a, b], ylabel='累積相對次數（%）', ystep=10, ymax=100, series_names=['1 月', '2 月'])
    da, db = L.diffs(a), L.diffs(b)
    gaps = [abs(x - y) for x, y in zip(da, db)][:4]
    assert gaps.index(max(gaps)) == 1 and gaps.count(max(gaps)) == 1
    return dict(stem='附圖是捷運公司統計 1 月及 2 月旅客使用悠遊卡搭乘捷運次數的累積相對次數分配折線圖。在 0～10、10～20、20～30、30～40 次這四組中，1 月和 2 月在哪一組的相對次數差距最大？相差百分之幾？',
                answer='10～20 次，相差 26%', solution=r'各組相對次數＝相鄰兩點相減。1 月：$24、12、12、14$；2 月：$10、38、4、6$（%）。差距 $14、26、8、8$，10～20 次最大，相差 $26\%$。（課本 p.209 自我評量第 4 題 (3)；備課用書 p.301 紅字 (B)）',
                space=2, figure=fig, sig=('tb', 'mrt'))


# ───────── 敘述題的手寫版：判斷對錯並說明 ─────────
JUDGE = {
    'rel': [('各組相對次數的合計是 100%', '正確', '相對次數是各組占全體的百分比，全部加起來就是全體，100%。'),
            ('人數比較多的班級，各組的相對次數一定比較大', '錯誤', '相對次數要除以全班人數；人數多的班級，同一組的人數多，比率不一定高（例如 40 人中 6 人是 15%，20 人中 4 人是 20%）。'),
            ('相對次數分配折線圖的折點，橫坐標是各組的左端點', '錯誤', '折點的橫坐標是組中點，例如 70～80 分這一組的折點是 (75, 相對次數)。'),
            ('相對次數分配折線圖的縱軸單位是「人」', '錯誤', '縱軸是相對次數，單位是 %。'),
            ('相對次數可以用分數、小數或百分比表示', '正確', '相對次數是該組次數÷全體次數的比值，寫成分數、小數或百分比都可以（本單元多用百分比）。')],
    'cum': [('累積次數分配折線圖由左到右不會下降', '正確', '累積次數是一組一組加上去，每一組的次數都不是負的，所以不會變小。'),
            ('累積次數折線圖最後一點的縱坐標，等於最後一組的次數', '錯誤', '最後一點是全部加起來，等於全部的次數（合計）。'),
            ('累積次數分配折線圖的折點，橫坐標是組中點', '錯誤', '累積次數的折點在各組的右端點，才符合「未達右端點」的累積意義。'),
            ('累積次數折線圖的起點是（第一組右端點, 0）', '錯誤', '起點是（第一組左端點, 0），表示沒有人低於第一組的左端點。'),
            ('累積次數折線圖上，畫在組界的折點 (x, y) 表示未達 x 的有 y 個', '正確', '折點畫在組界（右端點），累加到這一組為止，所以是未達 x 的個數；兩個折點之間線段上的點不代表實際的人數。')],
    'cumrel': [('累積相對次數分配折線圖最後一點的縱坐標是 100%', '正確', '累積到最後一組是全部，占 100%。'),
               ('累積相對次數＝累積次數×全體次數', '錯誤', '累積相對次數＝累積次數÷全體次數×100%。'),
               ('各組的累積相對次數加起來是 100%', '錯誤', '是各組的相對次數加起來是 100%；累積相對次數已經是累加的結果，最後一組才是 100%。'),
               ('畫在組界的折點 (x, y) 表示 x 以上（含）的占 y%', '錯誤', '組界上的折點 (x, y) 表示未達 x 的占 y%，x 以上（含）占 100%－y%（折點之間線段上的點不是實際的資料）。'),
               ('累積相對次數也可以把相對次數一組一組加上去得到', '正確', '例如相對次數 10%、25%，前兩組的累積相對次數是 10%＋25%＝35%。')],
}


def judge_items(kind):
    return [dict(stem=f'判斷下面的敘述是否正確，並說明理由（錯的要改成正確的敘述）：「{t}」', answer=a, solution=why, space=2, sig=('judge', kind, i))
            for i, (t, a, why) in enumerate(JUDGE[kind])]


def _bank_sigs():
    """課後檢核與魔王戰新增題的資料指紋：作業不再用同一組資料。"""
    out = set()
    for l in 'abcd':
        s_ = importlib.util.spec_from_file_location(f'g85{l}', QS / f'g8-5{l}.py')
        m = importlib.util.module_from_spec(s_)
        s_.loader.exec_module(m)
        out |= {v.get('sig') for s in m.SLOTS for v in s['variants']}
    rs = QS / 'g8-5-raidsig.json'
    if rs.exists():
        out |= {eval(v) for v in json.loads(rs.read_text(encoding='utf8')).values()}  # noqa: S307（自己寫出的 repr）
    return out


USED = _bank_sigs()
ASKED, SHOWN = set(), set()
PTS = {}  # 每一題附圖看得到的折點（shows）與要學生算的點／組中點（asks），同卷互給答案檢查用


def build_slots(lesson, spec, extra):
    used = USED
    out = []
    for sid, (topic, obj, fn, space) in spec.items():
        pre = extra.get(sid, [])
        vs = list(pre) + (gen(lesson, sid, fn, max(0, 5 - len(pre)), used, space) if fn else [])
        assert len(vs) >= 5, f'{lesson} {sid} 只有 {len(vs)} 題'
        out.append((sid, topic, obj, vs))
    return out


A_SPEC = {
    'q1': ('相對次數（百分比）', 0, Q.rel_of_group, 1), 'q2': ('由相對次數求人數', 0, Q.count_from_rel, 1), 'q3': ('折點的橫坐標', 2, Q.midpoint, 1),
    'q4': ('相對次數合計 100%', 1, Q.rel_missing, 1), 'q5': ('描相對次數的折點', 2, Q.point_of_group, 2), 'q6': ('讀相對次數折線圖：合計', 2, Q.read_rel_sum, 2),
    'q7': ('讀相對次數折線圖：求人數', 2, Q.count_from_rel_chart, 2), 'q8': ('人數不同的兩班比較', 0, Q.compare_classes, 2), 'q9': ('相對次數的意義', 0, None, 2),
    'q10': ('兩組相對次數的和', 1, Q.two_missing, 2),
}
B_SPEC = {
    'q1': ('累積次數', 0, Q.cum_of_group, 1), 'q2': ('未達某個值的人數', 2, Q.below_from_table, 1), 'q3': ('某個值以上（含）的人數', 2, Q.above_from_table, 2),
    'q4': ('累積次數表補一格', 0, Q.cum_missing, 1), 'q5': ('描累積次數的折點', 1, Q.cum_point, 2), 'q6': ('折點的意義', 2, Q.cum_meaning, 2),
    'q7': ('累積次數折線圖的起點', 1, Q.cum_start, 2), 'q8': ('讀圖：未達某個值', 2, Q.read_below, 1), 'q9': ('讀圖：某個值以上（含）', 2, Q.read_above, 2),
    'q10': ('累積次數的性質', 1, None, 2),
}
C_SPEC = {
    'q1': ('讀圖：某一組的人數', 1, Q.read_group, 1), 'q2': ('讀圖：兩個值之間', 0, Q.read_between, 2), 'q3': ('讀圖：以上（含）占全班的百分比', 0, Q.above_pct, 2),
    'q4': ('人數最多的一組', 1, lambda r: Q.most_group(r, True), 2), 'q5': ('人數最少的一組', 1, lambda r: Q.most_group(r, False), 2),
    'q6': ('兩條折線：同一組相差多少', 2, Q.two_diff, 2), 'q7': ('兩條折線的比較', 2, Q.two_compare, 2), 'q8': ('由累積次數還原次數', 1, Q.from_cum_table, 2),
    'q9': ('水平的線段', 1, Q.flat_group, 2), 'q10': ('讀圖：某一組的相對次數', 1, Q.group_pct_from_cum, 2),
}
D_SPEC = {
    'q1': ('累積相對次數：相對次數累加', 0, Q.cumrel_from_rel, 1), 'q2': ('累積相對次數：累積次數÷全體', 0, Q.cumrel_from_cum, 2),
    'q3': ('讀圖：未達的百分比', 2, Q.cr_below, 1), 'q4': ('讀圖：以上（含）的百分比', 2, Q.cr_above, 2), 'q5': ('讀圖：某一組的相對次數', 2, Q.cr_group, 2),
    'q6': ('讀圖：由百分比求人數', 2, Q.cr_count, 2), 'q7': ('比較：以上（含）的百分比', 2, Q.cr_compare_above, 2), 'q8': ('累積相對次數的性質', 0, None, 2),
    'q9': ('相對次數差距最大的一組', 2, Q.cr_max_gap, 2), 'q10': ('讀圖：兩個值之間的百分比', 2, Q.cr_between, 2),
}
EXTRA = {
    'g8-5a': {'q1': [tb_hongda()], 'q7': [tb_hospital()], 'q10': [tb_badminton()], 'q9': judge_items('rel')},
    'g8-5b': {'q10': judge_items('cum')},
    'g8-5c': {},
    'g8-5d': {'q8': judge_items('cumrel')},
}
# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-5a': {'a-recall': [[], ['q3'], []], 'a-define': [['q1'], ['q1']], 'a-ex1': [['q1'], ['q1']], 'a-practice': [['q1'], ['q1'], ['q1']]},
    'g8-5b': {'b-ex1': [['q1'], ['q1']], 'b-ex2': [['q2'], ['q3']], 'b-practice': [['q1'], ['q1'], ['q1']]},
    'g8-5c': {'c-tongli': [['q1'], ['q1']], 'c-ex2': [[], [], ['q6']], 'c-practice': [[], [], ['q2']], 'c-self3': [['q1'], ['q1'], ['q1']]},
    'g8-5d': {'d-ex1': [['q1'], ['q1']], 'd-method': [['q2'], ['q2']], 'd-practice': [['q1'], ['q1'], ['q1']], 'd-bmi': [['q3'], ['q4'], ['q4']], 'd-self4': [['q4'], ['q4']]},
}
ACTS = {
    'g8-5a': {'a-recall': ['q3'], 'a-predict': ['q8'], 'a-define': ['q1'], 'a-manip': ['q5'], 'a-ex1': ['q1'], 'a-ex2': ['q5'], 'a-compare': ['q8'], 'a-faded': ['q4'],
              'a-practice': ['q1'], 'a-error': ['q5'], 'a-exit': ['q8']},
    'g8-5b': {'b-predict': ['q2'], 'b-ex1': ['q1'], 'b-manip': ['q5'], 'b-ex2': ['q2', 'q3'], 'b-point': ['q6'], 'b-faded': ['q4'], 'b-practice': ['q1'], 'b-error': ['q5'],
              'b-exit': ['q2', 'q3']},
    'g8-5c': {'c-predict': ['q4'], 'c-manip': ['q8'], 'c-tongli': ['q1'], 'c-ex2': ['q6'], 'c-ex2b': ['q4'], 'c-practice': ['q2'], 'c-self3': ['q1'], 'c-exit': ['q4']},
    'g8-5d': {'d-predict': ['q8'], 'd-ex1': ['q1'], 'd-manip': ['q1'], 'd-method': ['q2'], 'd-faded': ['q1'], 'd-practice': ['q1'], 'd-ex3a': ['q7'], 'd-ex3b': ['q7'],
              'd-bmi': ['q3', 'q4'], 'd-self4': ['q4'], 'd-error': ['q4'], 'd-exit': ['q4', 'q5']},
}
LESSONS = [
    ('g8-5a', '5 統計資料處理（1）相對次數分配表與折線圖', f'八上課本 5-1 p.196–198、p.208 自我評量第 1、2 題；{GUIDE_P} p.290、p.300 會考觀測站；{GUIDE}', A_SPEC),
    ('g8-5b', '5 統計資料處理（2）累積次數分配表與折線圖', f'八上課本 5-2 p.199–201；{GUIDE}', B_SPEC),
    ('g8-5c', '5 統計資料處理（3）累積次數分配折線圖的判讀', f'八上課本 5-3 p.202–203、p.209 自我評量第 3 題、p.211 一題多解；{GUIDE}', C_SPEC),
    ('g8-5d', '5 統計資料處理（4）累積相對次數分配表與折線圖', f'八上課本 5-3 p.204–207、p.209 自我評量第 4 題；{GUIDE}', D_SPEC),
]


def build():
    total = 0
    sigs = {}
    for lid, title, source, spec in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert list(spec) == list(topics) and all(spec[k][0] == topics[k] for k in spec), f'{lid}：題位和課後檢核不一致'
        slots = build_slots(lid, spec, EXTRA[lid])
        out_slots = []
        for sid, topic, obj, vs in slots:
            stems = [v['stem'] for v in vs]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            for k, v in enumerate(vs):
                sigs[f'{lid}:{sid}#{k}'] = repr(v.pop('sig', None))
                PTS[f'{lid}:{sid}#{k}'] = dict(shows=sorted(map(repr, v.pop('shows', set()))), asks=sorted(map(repr, v.pop('asks', set()))))
            total += len(vs)
            out_slots.append(dict(id=sid, topic=topic, objective=obj, performance=P, content=CC, variants=vs))
        out = dict(lessonId=lid, section='8-5', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in P], content=[dict(code=c, text=CODES[c][1]) for c in CC]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid]))
        (ROOT / 'content/homework' / f'{lid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[3]) for s in slots)} 題 → content/homework/{lid}.json')
    (HERE / 'g8-5-hwpts.json').write_text(json.dumps(PTS, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    (HERE / 'g8-5-hwsig.json').write_text(json.dumps(sigs, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    # 資料指紋：整章作業裡不可以有兩題用同一組資料（同卷互給答案）
    vals = list(sigs.values())
    dup = {v for v in vals if vals.count(v) > 1}
    assert not dup, f'作業有兩題用同一組資料：{list(dup)[:3]}'
    print(f'{total} 題全部一致（答案由資料以 SymPy Rational 算出；課本題已和備課用書紅字比對）')


if __name__ == '__main__':
    build()
