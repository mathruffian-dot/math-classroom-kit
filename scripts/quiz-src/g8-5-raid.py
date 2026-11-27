r"""第 5 章 統計資料處理：魔王戰題庫（三類題目＋分析題，全部核算）。

用法：python -B -X utf8 scripts/quiz-src/g8-5-raid.py
掛在這一章最後一堂（g8-5d）後面。範圍：第 5 章全部（相對次數、累積次數、累積次數折線圖判讀、累積相對次數）＋先備 7 下統計圖表。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步完成：相對次數、組中點、累積次數、未達某個值、讀圖、由相對次數累加。
- shield（理解）：判斷：折點的坐標與意義、起點、兩班比較、哪一組最多／最少、性質敘述、多條折線比較。
- ultimate（應用）：多步驟：讀圖後再相減或乘總人數、兩值之間、以上（含）的百分比、缺兩組的相對次數和。
- analysis（分析）：破盾題。找錯步驟（4 種題型 × 3 組數字，第一個錯誤分散在 ①②③ 與「每一步都對」）＋判斷＋理由（人數不同的兩班）。
  每一步「對不對」由資料算出：學生這一步寫的值和正確的值相同才算對；選項「第幾步錯，應改成…」只有「第一個錯的步驟＋正確的改法」為真。
題庫＝四堂課後檢核題（依類型分配）＋新增換資料題（同一套出題函式、不同種子、資料指紋不重複）＋分析題。
題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編），回家作業的題型對照靠這個 ID。
"""
import importlib.util
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Q = load('g8-5qb')
L = Q.L
A, B, C, D = load('g8-5a'), load('g8-5b'), load('g8-5c'), load('g8-5d')
LESSON_MOD = {'g8-5a': A, 'g8-5b': B, 'g8-5c': C, 'g8-5d': D}
R = Rational
num, pct, cum, g = L.num, L.pct, L.cum, L.g

FROM_LESSONS = {
    'g8-5a': {'attack': ['q1', 'q2', 'q3', 'q4'], 'shield': ['q5', 'q8', 'q9'], 'ultimate': ['q6', 'q7', 'q10']},
    'g8-5b': {'attack': ['q1', 'q2', 'q3', 'q4'], 'shield': ['q5', 'q6', 'q7', 'q10'], 'ultimate': ['q8', 'q9']},
    'g8-5c': {'attack': ['q1', 'q8'], 'shield': ['q4', 'q5', 'q7', 'q9'], 'ultimate': ['q2', 'q3', 'q6', 'q10']},
    'g8-5d': {'attack': ['q1', 'q3', 'q5'], 'shield': ['q7', 'q8', 'q9'], 'ultimate': ['q2', 'q4', 'q6', 'q10']},
}
# 新增換資料題：(課程, 題位, 類型, 出題函式, 題數)
NEW = [
    ('g8-5a', 'q1', 'attack', Q.rel_of_group, 4), ('g8-5a', 'q3', 'attack', Q.midpoint, 3), ('g8-5a', 'q2', 'attack', Q.count_from_rel, 3),
    ('g8-5b', 'q1', 'attack', Q.cum_of_group, 4), ('g8-5b', 'q2', 'attack', Q.below_from_table, 3),
    ('g8-5c', 'q1', 'attack', Q.read_group, 4), ('g8-5d', 'q3', 'attack', Q.cr_below, 3), ('g8-5d', 'q1', 'attack', Q.cumrel_from_rel, 3),
    ('g8-5a', 'q5', 'shield', Q.point_of_group, 3), ('g8-5a', 'q8', 'shield', Q.compare_classes, 3), ('g8-5b', 'q6', 'shield', Q.cum_meaning, 3),
    ('g8-5c', 'q4', 'shield', lambda r: Q.most_group(r, True), 3), ('g8-5c', 'q7', 'shield', Q.two_compare, 3), ('g8-5d', 'q7', 'shield', Q.cr_compare_above, 3),
    ('g8-5b', 'q9', 'ultimate', Q.read_above, 3), ('g8-5c', 'q2', 'ultimate', Q.read_between, 3), ('g8-5c', 'q3', 'ultimate', Q.above_pct, 3),
    ('g8-5c', 'q6', 'ultimate', Q.two_diff, 3), ('g8-5c', 'q10', 'ultimate', Q.group_pct_from_cum, 3), ('g8-5d', 'q6', 'ultimate', Q.cr_count, 4),
    ('g8-5d', 'q10', 'ultimate', Q.cr_between, 3), ('g8-5a', 'q7', 'ultimate', Q.count_from_rel_chart, 3), ('g8-5d', 'q4', 'ultimate', Q.cr_above, 3),
]

_next = defaultdict(lambda: 4)
NEW_SIGS = {}  # 新增換資料題的資料指紋（g8-5-dupcheck.py 比對）


def nid(lesson, sid):
    n = _next[(lesson, sid)]
    _next[(lesson, sid)] += 1
    return f'{lesson}-{sid}-{n}'


def topic_of(lesson, sid):
    return next(s['topic'] for s in LESSON_MOD[lesson].SLOTS if s['id'] == sid)


# ───────── 分析題 ─────────
STEP = '①②③'


def analysis(stem, options, explanation, hint, reason=None, figure=None):
    return dict(stem=stem, options=options, reason=reason, explanation=explanation, hint=hint, figure=figure)


def check_analysis(v, where):
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o[0] for o in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o[1]) for o in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
        if part == '理由':
            # 第 1 次審核：理由選項不可寫出算好的百分比（學生送出前就看得到理由，會直接選出判斷的答案）
            assert not any(ch.isdigit() for t in texts for ch in t), f'{where}：理由選項不可含數字 {texts}'
        lens = [len(t) for t in texts]
        assert lens[0] <= max(lens[1:]) + 4, f'{where}：正確選項明顯比其他選項長 {lens}'
    assert v['hint'] and v['explanation']


def analysis_json(v):
    out = dict(stem=v['stem'], **({'figure': v['figure']} if v.get('figure') else {}), options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


def step_item(name, lead, steps, fixes, figure, hint, why):
    """找錯題：steps＝[(學生寫的這一行, 這一行對不對)]；fixes＝每一步的「應改成」（錯的那一步給正確改法，對的那一步給看似合理的誘答）。
    正解＝第一個不對的步驟＋它的改法；全部都對時正解是「每一步都對」。真假完全由 steps 的對錯算出。"""
    oks = [ok for _, ok in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    stem = f'{lead}\n' + '\n'.join(f'{STEP[i]} {t}' for i, (t, _) in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'第{STEP[i]}步錯，應改成 {fixes[i]}', first == i) for i in range(3)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}' for i, ok in enumerate(oks)) + '。' + why
    return analysis(stem, opts, expl, hint, figure=figure)


def f_rel_count(seed, err):
    """相對次數折線圖＋總人數 T：未滿 X 的有幾人（第 1 堂）。"""
    rng = random.Random(f'ana-relcount-{seed}')
    name, u, lo, w, who, n, k, cs, rngs, fig = Q.rel_chart(rng, n_choices=(20, 25, 50))
    T = rng.choice([200, 400, 500, 600])
    rs = [pct(c, n) for c in cs]
    x = rngs[2][0]
    s = rs[0] + rs[1]
    ans = T * s / 100
    read2 = rs[2] if err == 1 else rs[1]
    s_stu = rs[1] if err == 2 else rs[0] + read2
    ans_stu = T - T * s_stu / 100 if err == 3 else T * s_stu / 100
    steps = [(f'讀出前兩組的相對次數：{num(rs[0])}%、{num(read2)}%', read2 == rs[1]),
             (f'未滿 {x} {u}的占 {"" if err == 2 else num(rs[0]) + "%＋" + num(read2) + "%＝"}{num(s_stu)}%', s_stu == s),
             (f'人數：{num(ans_stu)} 人', ans_stu == ans)]
    fixes = [f'第 2 組讀 {num(rs[1])}%' if err == 1 else f'第 2 組讀 {num(rs[2])}%',
             f'{num(rs[0])}%＋{num(rs[1])}%＝{num(s)}%' if err == 2 else f'只算 {num(rs[1])}%',
             f'{T}×{num(s)}%＝{num(ans)} 人' if err == 3 else f'{T}－{T}×{num(s_stu)}%']
    return step_item('', f'右圖是{name}的相對次數分配折線圖，共調查 {T} 人。小明算「未滿 {x} {u}的有幾人」：', steps, fixes, fig,
                     '未滿某個值要包含前面的每一組；人數＝總人數×百分比。',
                     f'正確：前兩組 {num(rs[0])}%＋{num(rs[1])}%＝{num(s)}%，人數 {T}×{num(s)}%＝{num(ans)} 人。')


def f_above(seed, err):
    """累積次數折線圖：X 以上（含）的有幾人（第 2 堂）。"""
    rng = random.Random(f'ana-above-{seed}')
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = Q.cum_chart(rng)
    j = rng.randrange(1, k - 2)
    x = rngs[j][1]
    y = cu[j]
    ans = n - y
    y_stu = cu[j + 1] if err == 1 else y
    claim_above = err == 2
    ans_stu = y_stu if err == 2 else (n - y_stu - cs[j + 1] if err == 3 else n - y_stu)
    steps = [(f'讀出折點 ({x}, {y_stu})', y_stu == y),
             (f'所以{"" if claim_above else "未達 "}{x} {u}{"以上（含）" if claim_above else ""}的有 {y_stu} 人', not claim_above and y_stu == y),
             (f'{x} {u}以上（含）的有 {num(ans_stu)} 人', ans_stu == ans)]
    fixes = [f'讀折點 ({x}, {y})' if err == 1 else f'讀折點 ({x - w}, {cu[j - 1]})',
             f'未達 {x} 的有 {y} 人' if err == 2 else f'{x} 以上的有 {y} 人',
             f'{n}－{y}＝{ans} 人' if err == 3 else f'{n}＋{y_stu} 人']
    return step_item('', f'右圖是某班 {n} 人{name}的累積次數分配折線圖。小華算「{x} {u}以上（含）的有幾人」：', steps, fixes, fig,
                     '累積次數的折點 (x, y) 表示未達 x 的有 y 人；以上（含）＝全部－未達。',
                     f'正確：({x}, {y}) 表示未達 {x} {u}的有 {y} 人，{x} {u}以上（含）有 {n}－{y}＝{ans} 人。')


def f_group(seed, err):
    """累積次數折線圖：某一組有幾人（第 3 堂）。"""
    rng = random.Random(f'ana-group-{seed}')
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = Q.cum_chart(rng)
    j = rng.randrange(2, k)
    a, b = rngs[j]
    y2, y1 = cu[j], cu[j - 1]
    y1_stu = cu[j - 2] if err == 2 else y1
    y2_stu = cu[j + 1] if (err == 1 and j + 1 < k) else (n if err == 1 else y2)
    if err == 1 and y2_stu == y2:
        y2_stu = cu[j - 1]
    res = y2_stu + y1_stu if err == 3 else y2_stu - y1_stu
    steps = [(f'讀出右端點 ({b}, {y2_stu})', y2_stu == y2), (f'讀出左端點 ({a}, {y1_stu})', y1_stu == y1),
             (f'這一組有 {y2_stu}{"＋" if err == 3 else "－"}{y1_stu}＝{res} 人', res == cs[j])]
    fixes = [f'右端點讀 ({b}, {y2})' if err == 1 else f'右端點讀 ({b}, {cs[j]})',
             f'左端點讀 ({a}, {y1})' if err == 2 else f'左端點讀 ({a}, {cs[j - 1]})',
             f'{y2}－{y1}＝{cs[j]} 人' if err == 3 else f'{y2_stu}＋{y1_stu}＝{y2_stu + y1_stu} 人']
    return step_item('', f'右圖是某班 {n} 人{name}的累積次數分配折線圖。小安算「{g(a, b)} {u}這一組有幾人」：', steps, fixes, fig,
                     '某一組的人數＝右端點的累積次數－左端點的累積次數。',
                     f'正確：{y2}－{y1}＝{cs[j]} 人。')


def f_cr_count(seed, err):
    """累積相對次數折線圖＋總人數：某一組有幾人（第 4 堂）。"""
    rng = random.Random(f'ana-crcount-{seed}')
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = Q.cumrel_chart(rng)
    T = rng.choice([200, 300, 400, 500])
    j = rng.randrange(1, k)
    a, b = rngs[j]
    p = cr[j] - cr[j - 1]
    ans = T * p / 100
    p_read = cr[j] if err == 2 else p
    a_read = cr[j - 2] if (err == 1 and j >= 2) else (0 if err == 1 else cr[j - 1])
    if err == 1 and a_read == cr[j - 1]:
        a_read = cr[j + 1] if j + 1 < k else cr[j]
    p_stu = cr[j] - a_read if err == 1 else p_read
    ans_stu = T * p_stu / 100 if err != 3 else T * p_stu / 10
    steps = [(f'讀出 ({a}, {num(a_read)})、({b}, {num(cr[j])})', a_read == cr[j - 1]),
             (f'這一組的相對次數是 {num(p_stu)}%', p_stu == p), (f'人數 {T}×{num(p_stu)}%＝{num(ans_stu)} 人', ans_stu == ans)]
    fixes = [f'左端點讀 ({a}, {num(cr[j - 1])})' if err == 1 else f'右端點讀 ({b}, {num(cr[j] - cr[j - 1])})',
             f'{num(cr[j])}－{num(cr[j - 1])}＝{num(p)}（%）' if err == 2 else f'{num(cr[j])}＋{num(a_read)}＝{num(cr[j] + a_read)}（%）',
             f'{T}×{num(p)}%＝{num(ans)} 人' if err == 3 else f'{T}×{num(p_stu)}＝{num(T * p_stu)} 人']
    return step_item('', f'右圖是某校 {T} 人{name}的累積相對次數分配折線圖。小美算「{g(a, b)} {u}這一組有幾人」：', steps, fixes, fig,
                     '某一組的相對次數＝右端點的累積相對次數－左端點的；人數＝總人數×相對次數。',
                     f'正確：{num(cr[j])}%－{num(cr[j - 1])}%＝{num(p)}%，{T}×{num(p)}%＝{num(ans)} 人。')


USED_JUDGE = set()


def f_judge(seed):
    """判斷＋理由：人數多不等於比率高（第 1 堂）。"""
    rng = random.Random(f'ana-judge-{seed}')
    while True:  # 第 1 次複審建議：班級人數、哪一班人多但比率低都要換（三題不同）
        n1, n2 = rng.sample([20, 25, 40, 50], 2)
        c1, c2 = rng.randrange(3, n1 // 2), rng.randrange(3, n2 // 2)
        p1, p2 = pct(c1, n1), pct(c2, n2)
        if p1.q != 1 or p2.q != 1 or c1 == c2 or p1 == p2 or (c1 > c2) == (p1 > p2) or (c1 > c2) != (seed % 2 == 1):
            continue
        if (n1, n2, c1 > c2) in USED_JUDGE:
            continue
        USED_JUDGE.add((n1, n2, c1 > c2))
        break
    more, high = ('甲', '乙') if c1 > c2 else ('乙', '甲')
    stem = f'甲班 {n1} 人中有 {c1} 人 90 分以上（含），乙班 {n2} 人中有 {c2} 人 90 分以上（含）。小明說：「{more}班 90 分以上的人比較多，所以{more}班 90 分以上（含）的比率比較高。」他說得對嗎？'
    opts = [(f'不對，{high}班的比率比較高', True), (f'對，{more}班的比率比較高', False), ('不對，兩班的比率一樣', False)]
    reason = [('兩班人數不同，要各自除以全班人數再比', True), ('高分的人數比較多，比率就一定比較高', False),
              ('人數相差幾人，比率就相差幾個百分點', False)]
    return analysis(stem, opts, f'甲班 {c1}÷{n1}×100%＝{num(p1)}%，乙班 {c2}÷{n2}×100%＝{num(p2)}%，{high}班比較高。兩班人數不同時，只比人數會誤判，要比相對次數。',
                    '兩班的全班人數一樣嗎？把人數換成占全班的百分比再比。', reason=reason)


ANALYSIS = [
    ('g8-5a', 'q7', '找錯：由相對次數求人數', [f_rel_count(1, 1), f_rel_count(2, 2), f_rel_count(3, None)]),
    ('g8-5b', 'q9', '找錯：以上（含）的人數', [f_above(1, 2), f_above(2, 3), f_above(3, 1)]),
    ('g8-5c', 'q1', '找錯：某一組的人數', [f_group(1, 3), f_group(2, 1), f_group(3, None)]),
    ('g8-5d', 'q6', '找錯：由累積相對次數求人數', [f_cr_count(1, 2), f_cr_count(2, 3), f_cr_count(3, 1)]),
    ('g8-5a', 'q8', '判斷＋理由：人數多，比率就高嗎？', [f_judge(1), f_judge(2), f_judge(3)]),
]


def main():
    pools = {'attack': [], 'shield': [], 'ultimate': [], 'analysis': []}
    used = {}
    sigs = set()
    for lesson, kinds in FROM_LESSONS.items():
        slots = {s['id']: s for s in LESSON_MOD[lesson].SLOTS}
        for kind, ids in kinds.items():
            for sid in ids:
                assert (lesson, sid) not in used, f'{lesson}-{sid} 分配到兩類'
                used[(lesson, sid)] = kind
                for k, v in enumerate(slots[sid]['variants'], 1):
                    where = f'{lesson}-{sid}-{k}'
                    check_item(v, where)
                    sigs.add(v.get('sig'))
                    pools[kind].append(dict(id=where, topic=slots[sid]['topic'], **item_json(v)))
        assert len(kinds['attack'] + kinds['shield'] + kinds['ultimate']) == len(slots) == 10, f'{lesson}：每個題位都要分配'
    for lesson in FROM_LESSONS:
        bank = json.loads((ROOT / 'content/quizzes' / f'{lesson}.json').read_text(encoding='utf8'))
        for s in bank['slots']:
            for k, v in enumerate(s['variants'], 1):
                mine = next((it for p in pools.values() for it in p if it['id'] == f"{lesson}-{s['id']}-{k}"), None)
                assert mine and {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 的題目不一樣（先重跑課後檢核產生器）"
    for lesson, sid, kind, fn, count in NEW:
        assert used[(lesson, sid)] == kind, f'{lesson}-{sid} 的新增題類型和課後檢核的分配不一致'
        got = 0
        t = 0
        while got < count:
            rng = random.Random(f'raid-{lesson}-{sid}-{t}')
            t += 1
            q = fn(rng)
            if q.get('sig') in sigs or any(q['stem'] == it['stem'] for p in pools.values() for it in p):
                continue
            sigs.add(q.get('sig'))
            v = Q.quiz_item(q)
            qid = nid(lesson, sid)
            NEW_SIGS[qid] = repr(q.get('sig'))
            check_item(v, qid)
            pools[kind].append(dict(id=qid, topic=topic_of(lesson, sid), **item_json(v)))
            got += 1
    for lesson, sid, topic, items in ANALYSIS:
        for v in items:
            qid = nid(lesson, sid)
            check_analysis(v, qid)
            pools['analysis'].append(dict(id=qid, topic=topic, **analysis_json(v)))
    firsts = [it['options'][0][:4] for it in pools['analysis'] if it['options'][0].startswith('第')] + [it['options'][0] for it in pools['analysis'] if it['options'][0] == '每一步都對']
    assert len({f for f in firsts}) == 4, f'找錯題的第一個錯誤要分散在①②③與「每一步都對」：{firsts}'

    ids = [it['id'] for p in pools.values() for it in p]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    stems = [it['stem'] for p in pools.values() for it in p]
    generic = ('關於',)
    near = {s for s in stems if stems.count(s) > 1 and not s.startswith(generic)}
    assert not near, f'題幹重複：{list(near)[:3]}'
    keys = [(it['stem'], tuple(sorted(it['options'])), it.get('figure')) for p in pools.values() for it in p]
    assert len(keys) == len(set(keys)), '有完全相同的題目'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4
    out = dict(hostLesson='g8-5d', title='5 統計資料處理：魔王戰', section='5',
               source='八年級第 5 章(1)～(4) 課後檢核題（依類型分配）＋新增換資料題與分析題（自編；資料與附圖由程式產生，答案與選項真假由資料算出）',
               pools=pools)
    path = ROOT / 'content/raids' / 'g8-5d.json'
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    (HERE / 'g8-5-raidsig.json').write_text(json.dumps(NEW_SIGS, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print('✓ 第 5 章魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
