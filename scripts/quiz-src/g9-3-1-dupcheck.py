r"""九上 3-1：近重複／互給答案檢查（課後檢核 a～e 合成的單元總測驗、魔王戰、課堂 IRS）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1-dupcheck.py
1. 單元總測驗會從五堂各抽題位、再抽變式：不同題位的兩題，題幹幾乎一樣（相似度 ≥ 0.9）就列出來。
2. 互給答案：不同題位的兩題用同一張附圖（同一組數字），而且其中一題的題幹寫出另一題的正確答案，就列出來。
3. 課堂 IRS 的題目文字和課後檢核的題幹一樣，就列出來（課堂先練過原題，課後檢核要換數字或換情境）。
4. 魔王戰的新題（new-…）不能和課後檢核的題目一模一樣（產生器已檢查），這裡再看相似度 ≥ 0.97 的。
有列出的項目時結束碼為 1。
"""
import json
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = ['g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e']
items = []
for lid in IDS:
    q = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for i, v in enumerate(s['variants'], 1):
            items.append(dict(id=f"{lid}-{s['id']}-{i}", slot=f"{lid}-{s['id']}", **v))
problems = []


def plain(t):
    return re.sub(r'\s+', '', t)


# 1. 近重複
for x, y in combinations(items, 2):
    if x['slot'] == y['slot']:
        continue
    r = SequenceMatcher(None, plain(x['stem']), plain(y['stem'])).ratio()
    if r >= 0.9:
        problems.append(f"近重複 {r:.2f}：{x['id']} ／ {y['id']}")

# 2. 互給答案：同一張附圖、不同題位，一題的題幹含另一題的正確答案（數字）
for x, y in combinations(items, 2):
    if x['slot'] == y['slot'] or not x.get('figure') or x.get('figure') != y.get('figure'):
        continue
    for u, w in ((x, y), (y, x)):
        ans = w['options'][w['answer']]
        nums = re.findall(r'\d+(?:\.\d+)?', ans)
        if nums and all(nn in re.findall(r'\d+(?:\.\d+)?', u['stem']) for nn in nums):
            problems.append(f"可能互給答案：{u['id']} 的題幹含 {w['id']} 的答案 {ans}")

# 3. 課堂 IRS 與課後檢核
for lid in IDS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
    prompts = []
    for s in lesson['slides']:
        a = s.get('activity') or {}
        prompts += [a.get('prompt', '')] + [it['prompt'] for it in a.get('items', [])]
    for it in items:
        if not it['id'].startswith(lid):
            continue
        for pr in prompts:
            if pr and SequenceMatcher(None, plain(pr), plain(it['stem'])).ratio() >= 0.9:
                problems.append(f"課堂 IRS 與課後檢核太像：{it['id']}「{pr[:30]}」")

# 4. 魔王戰新題
raid = json.loads((ROOT / 'content/raids/g9-3-1e.json').read_text(encoding='utf8'))
news = [q for pool in raid['pools'].values() for q in pool if q['id'].startswith('new-')]
for q in news:
    for it in items:
        if q['stem'] == it['stem'] and q['options'] == it['options']:
            problems.append(f"魔王戰新題和課後檢核一樣：{q['id']} ／ {it['id']}")

# 5. 答案是一個寫法（全等的三角形組、相似式、代數式）的題位：正確答案不能出現在同一份卷（同一單元）其他題位的題幹或選項裡。
#    這是 Codex 2026-11-26 審核第 6 項：同圖不同題位、或答案是「寫法」而不是數字時，第 2 項抓不到。
def text_of(v):
    return v['stem'] + ' '.join(v.get('options', []))


def tri_names(t):
    return re.findall(r'triangle\s*([A-Z]{3})', t)


CONG = re.compile(r'triangle ([A-Z]{3})\\cong\\triangle ([A-Z]{3})')


def same_pair(pair, names):
    return len(names) == 2 and sorted(sorted(x) for x in pair) == sorted(sorted(x) for x in names)


def leaks_pair(it, other, names):
    """other 和 it 是同一個圖（附圖相同或寫著同一個求證），而且 other 寫出這兩個三角形全等。"""
    t = text_of(other)
    goal = re.findall(r'要證明 (\$.*?\$)', it['stem'])
    same_fig = bool(it.get('figure')) and it.get('figure') == other.get('figure')
    return (same_fig or (goal and goal[0] in t)) and any(same_pair(pr, names) for pr in CONG.findall(t))


ANSWER_SLOTS = {'g9-3-1a-q4': 'tri', 'g9-3-1b-q9': 'exact', 'g9-3-1d-q2': 'exact'}
for it in items:
    kind = ANSWER_SLOTS.get(it['slot'])
    if not kind:
        continue
    ans = it['options'][it['answer']]
    for other in items:
        if other['slot'] == it['slot']:
            continue
        t = text_of(other)
        if kind == 'tri':
            # 同一個圖（同一個求證）在別題寫出這兩個三角形全等，才算給出答案
            names = tri_names(ans)
            goal = re.findall(r'要證明 (\$.*?\$)', it['stem'])
            hit = leaks_pair(it, other, names)
        else:
            core = re.sub(r'（.*?）', '', ans).replace('$', '').replace(' ', '')
            hit = core and core in t.replace('$', '').replace(' ', '')
        if hit:
            problems.append(f"同卷給出寫法答案：{other['id']} 的題幹或選項含 {it['id']} 的答案 {ans}")

# 6. 回家作業：同一課不同題位，答案是寫法的題位（a q4、b q9）不能出現在別的題位題幹
for lid, sid in (('g9-3-1a', 'q4'), ('g9-3-1b', 'q9')):
    hw = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    keyslot = next(s for s in hw['slots'] if s['id'] == sid)
    for v in keyslot['variants']:
        names = tri_names(v['answer'])
        sim = re.findall(r'triangle ([A-Z]{3})\\sim\\triangle ([A-Z]{3})', v['answer'])
        for s in hw['slots']:
            if s['id'] == sid:
                continue
            for w in s['variants']:
                if sim and any(f'triangle {x}\\sim\\triangle {y}' in w['stem'] for x, y in sim):
                    problems.append(f"作業同卷給出答案：{lid} {s['id']} 的題幹含 {sid} 的答案 {v['answer'][:40]}")
                goals = re.findall(r'要證 (\$.*?\$)', v['stem'])
                if sid == 'q4' and goals and goals[0] in w['stem'] and any(same_pair(pr, names) for pr in CONG.findall(w['stem'])):
                    problems.append(f"作業同卷給出答案：{lid} {s['id']} 的題幹含 {sid} 的答案 {v['answer'][:40]}")

# 7. 固定回歸案例（Codex 2026-11-26 審核第 1、6 項）
by_id = {it['id']: it for it in items}
def q10_why_ok(it):
    m = re.search(r'四邊形 \$([A-Z]{4})\$', it['stem'])
    if not m:
        return False
    A, B, C, D = m.group(1)
    if f'\\overline{{O{D}}}:\\overline{{O{B}}}' in it['stem']:  # 條件 OA:OC＝OD:OB，錯的寫法 △AOB∼△COD 要比 OA:OC 和 OB:OD
        return f'\\overline{{O{A}}}:\\overline{{O{C}}}' in it['explanation'] and f'\\overline{{O{B}}}:\\overline{{O{D}}}' in it['explanation']
    return f'\\overline{{O{A}}}:\\overline{{O{B}}}' in it['explanation'] and f'\\overline{{O{D}}}:\\overline{{O{C}}}' in it['explanation']


REGRESSION = [
    ('a q9 的題幹不再寫出 a q4 例 1 圖的 △ABD≅△ACE', lambda: not any('triangle ABD\\cong\\triangle ACE' in text_of(it) for it in items if it['slot'] == 'g9-3-1a-q9')),
    ('d q3 的題幹不再給奇數、偶數的表示法', lambda: not any('2m+1' in it['stem'] for it in items if it['slot'] == 'g9-3-1d-q3')),
    ('d q2 的正解不是 2k+1、2k、2k-1（別的題位題幹都看得到）', lambda: all(it['options'][0] not in ('$2k+1$（$k$ 是整數）', '$2k$（$k$ 是整數）', '$2k-1$（$k$ 是整數）') for it in items if it['slot'] == 'g9-3-1d-q2')),
    ('b 作業 q10 不再寫出 q9 的 △ABE∼△ECF', lambda: not any('ABE\\sim\\triangle ECF' in w['stem'] for s in json.loads((ROOT / 'content/homework/g9-3-1b.json').read_text(encoding='utf8'))['slots'] if s['id'] == 'q10' for w in s['variants'])),
    # 第 7 次複審：檢核 q10 改用別的字母（e-error 已公布 △AOB∼△COD），也有一題條件改成 OA:OC＝OD:OB；解析仍要說明錯的寫法比的是哪兩組比
    ('e q10 的解析說明錯的寫法要比的兩組比（字母跟著題幹）', lambda: all(q10_why_ok(it) for it in items if it['slot'] == 'g9-3-1e-q10')),
]

# 偵測器本身的回歸：用審核時的舊題（a q4-2 例 1 的圖 ＋ q9-3 寫出 △ABD≅△ACE）重建，檢查第 5 項真的抓得到
def _old_pair_detected():
    import importlib.util
    spec = importlib.util.spec_from_file_location('g931a_dup', Path(__file__).parent / 'g9-3-1a.py')
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    from quizlib import item_json
    q4 = dict(item_json(A.back_q('alt')), id='old-q4-2')
    q9 = dict(item_json(A.find_err('corr-alt')), id='old-q9-3')
    return leaks_pair(q4, q9, tri_names(q4['options'][q4['answer']]))


sys.path.insert(0, str(Path(__file__).parent))
REGRESSION.append(('偵測器抓得到審核時的舊案例（a q4-2 ↔ q9-3）', _old_pair_detected))
for desc, ok in REGRESSION:
    if not ok():
        problems.append(f'回歸案例失敗：{desc}')

for pr in problems:
    print('✗', pr)
print(f'{len(items)} 題課後檢核、{len(news)} 題魔王戰新題：' + ('沒有近重複或互給答案' if not problems else f'{len(problems)} 項要檢查'))
sys.exit(1 if problems else 0)
