"""第 5 章：近重複／換皮重出檢查（只讀檔）。

用法：python -B -X utf8 scripts/quiz-src/g8-5-dupcheck.py
比對單位是「資料指紋」：各組次數（或折線圖相鄰兩點的差＝各組次數）、沒有附圖的題目用題目給的數（例如組界、人數與百分比）。
D1 課後檢核、魔王戰新增題、回家作業的資料，不可以等於課堂任何一頁的資料（課本例題、隨堂、自編示範都算），只換情境不算新題。
D2 課後檢核的題目之間、課後檢核與魔王戰新增題、與回家作業之間，資料都不重複（魔王戰原樣收錄課後檢核題是設計，不算）。
D3 組中點題：題目給的組界不可和課堂 IRS 問的相同（例如課堂問 140～150 的組中點，題庫就不能再問 140～150）。
D4 每一份題庫的題幹不重複；同一題型的三題不可只差情境名稱。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = json.loads((ROOT / 'scripts/lessons-src/g8-5-checks.json').read_text(encoding='utf8'))


def load(name):
    s = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# 課堂資料
lesson = set()
for d in spec['data'].values():
    if 'counts' in d:
        lesson.add(tuple(d['counts']))
    for ys in d.get('graph', {}).get('ys', {}).values():
        lesson.add(tuple(ys[i] - ys[i - 1] for i in range(1, len(ys))))
lesson_mid = load('g8-5lib').LESSON_MIDS  # 課堂問過或公布過組中點的每一組（第 1 次審核：作業問了妙麗 55～60 的組中點）
lesson_pct = {(c['c'], c['n']) for c in spec['checks'] if c['kind'] == 'pct'}


def parts(sig):
    """指紋裡的各組次數（tuple 裡的整數序列）。"""
    if not isinstance(sig, tuple):
        return set()
    if all(isinstance(x, int) for x in sig):
        return {sig}
    return set()


# 課後檢核
quiz = {}
for l in 'abcd':
    m = load(f'g8-5{l}')
    for s in m.SLOTS:
        for k, v in enumerate(s['variants'], 1):
            quiz[f'g8-5{l}-{s["id"]}-{k}'] = (v.get('sig'), v['stem'], s['topic'])
raid = {k: eval(v) for k, v in json.loads((HERE / 'g8-5-raidsig.json').read_text(encoding='utf8')).items()}  # noqa: S307（自己寫出的 repr）
hw = {k: eval(v) for k, v in json.loads((ROOT / 'scripts/homework-src/g8-5-hwsig.json').read_text(encoding='utf8')).items()}  # noqa: S307

# D1
n1 = 0
for name, items in (('課後檢核', {k: v[0] for k, v in quiz.items()}), ('魔王戰新增', raid), ('回家作業', hw)):
    for k, sig in items.items():
        n1 += 1
        if isinstance(sig, tuple) and sig and sig[0] == 'tb':
            continue  # 回家作業裡的課本自我評量／會考觀測站原題（不在課堂上出現）
        cs = sig[:-1] if isinstance(sig, tuple) and len(sig) > 5 and all(isinstance(x, int) for x in sig) and sig[-1] in (200, 300, 400, 500, 600, 800, 1000) else sig
        for p in parts(cs) | parts(sig):
            if p in lesson:
                fail(f'D1 {name} {k} 用了課堂的資料 {p}')
        if isinstance(sig, tuple) and len(sig) == 2 and sig in lesson_mid:
            fail(f'D3 {name} {k} 的組界 {sig} 是課堂 IRS 問過的組中點')
# D2
seen = {}
for name, items in (('課後檢核', {k: v[0] for k, v in quiz.items()}), ('魔王戰新增', raid), ('回家作業', hw)):
    for k, sig in items.items():
        if not isinstance(sig, tuple) or sig[:1] in (('fact',), ('judge',)):
            continue
        key = repr(sig)
        if key in seen:
            fail(f'D2 {name} {k} 和 {seen[key]} 用同一組資料 {sig}')
        seen[key] = f'{name} {k}'
# D4
for l in 'abcd':
    bank = json.loads((ROOT / 'content/quizzes' / f'g8-5{l}.json').read_text(encoding='utf8'))
    stems = [(v['stem'], v.get('figure', ''), tuple(v['options'])) for s in bank['slots'] for v in s['variants']]
    if len(set(stems)) != len(stems):
        fail(f'D4 g8-5{l} 有完全相同的題目')
    for s in bank['slots']:
        bare = [re.sub(r'[一-鿿]+', '', v['stem']) for v in s['variants']]
        figs = [v.get('figure', '') for v in s['variants']]
        for i in range(3):
            for j in range(i + 1, 3):
                if bare[i] == bare[j] and figs[i] == figs[j] and not s['topic'].endswith('意義') and not s['topic'].endswith('性質'):
                    fail(f'D4 g8-5{l} {s["id"]} 第 {i + 1}、{j + 1} 題只差文字')
# D6（第 1 次複審）：同卷互給答案的「局部」比對。每一題記下附圖上看得到的折點（shows）與要學生算的點、組中點（asks）；
# 單元總測驗（整章題庫）與整章作業都可能同卷，所以任兩題之間：A 要算的不可以畫在 B 的圖上，也不可以和 B 要算的相同。
def d6(name, items):
    keys = list(items)
    for i, ka in enumerate(keys):
        for kb in keys:
            if ka == kb:
                continue
            hit = set(items[ka]['asks']) & (set(items[kb]['shows']) | (set(items[kb]['asks']) if kb > ka else set()))
            if hit:
                fail(f'D6 {name} {ka} 要算的 {sorted(hit)[:2]} 在 {kb} 看得到或也要算')


quiz_pts = {}
for l in 'abcd':
    m = load(f'g8-5{l}')
    for s_ in m.SLOTS:
        for k, v in enumerate(s_['variants'], 1):
            quiz_pts[f'g8-5{l}-{s_["id"]}-{k}'] = dict(shows=[repr(x) for x in v.get('shows', ())], asks=[repr(x) for x in v.get('asks', ())])
d6('課後檢核（單元總測驗）', quiz_pts)
d6('回家作業（整章）', json.loads((ROOT / 'scripts/homework-src/g8-5-hwpts.json').read_text(encoding='utf8')))
assert any(quiz_pts[k]['asks'] for k in quiz_pts), '回歸：描點、組中點題要有 asks'

# D5（第 1 次審核）：性質／意義敘述題的選項與題幹不可寫出資料數值（例如「5 人、全體 20 人記為 0.25」，同卷另一題就是 5/20）
OKNUM = {'100', '0'}
FACT_TOPICS = {'相對次數的意義', '累積次數的性質', '累積相對次數的性質'}
for l in 'abcd':
    bank = json.loads((ROOT / 'content/quizzes' / f'g8-5{l}.json').read_text(encoding='utf8'))
    for s_ in bank['slots']:
        if s_['topic'] not in FACT_TOPICS:
            continue
        for v in s_['variants']:
            nums = set(re.findall(r'\d+(?:\.\d+)?', v['stem'] + ' '.join(v['options']))) - OKNUM
            if nums:
                fail(f'D5 g8-5{l} {s_["id"]} 的敘述寫出數值 {sorted(nums)}')
    hw_ = json.loads((ROOT / 'content/homework' / f'g8-5{l}.json').read_text(encoding='utf8'))
    for s_ in hw_['slots']:
        if s_['topic'] in FACT_TOPICS:
            for v in s_['variants']:
                nums = set(re.findall(r'\d+(?:\.\d+)?', v['stem'])) - OKNUM
                if nums:
                    fail(f'D5 作業 g8-5{l} {s_["id"]} 的敘述寫出數值 {sorted(nums)}')
print(f"{'✓' if not bad else '✗'} 第 5 章近重複檢查：課後檢核 {len(quiz)} 題、魔王戰新增 {len(raid)} 題、回家作業 {len(hw)} 題（共比對 {n1} 筆資料指紋），{bad} 筆")
sys.exit(1 if bad else 0)
