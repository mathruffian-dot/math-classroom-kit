"""第 5 章：評量規準自查（錯誤分析畫布、出場券短答）。只讀檔。

用法：python -X utf8 scripts/quiz-src/g8-5-rubriccheck.py
R1 每一題 canvas／short 都有 rubric、reference、graderNotes；graderNotes 的每一個舉例寫成「向度 分數 分（公開等級描述）：作答舉例」，
   而且括號裡的描述和公開等級一字不差（批改提醒的舉例恰好落在某一個公開等級）。
R2 每個向度都有滿分舉例與 0 分舉例；0 分舉例裡要有「只重述題幹／只說方法」這一類（只寫「…」）。
R3 成功標準（向度名稱、等級描述）不含數字、算式、判斷結論（會在作答前送給學生）。
R4 計算向度（錯誤分析的更正、出場券的計算）滿分舉例裡「＝」後面算出的數，不可以出現在同一堂其他頁學生看得到（公布前或公布後）的文字裡：
   分數只給學生在本題自己算出、不在本堂其他頁出現過的值（照抄前頁的內容拿不到分）。0 與 100 不算。
R5 錯誤分析的「找出錯誤」向度：0 分＝沒有指出或只說有錯、1 分＝指出但沒說明、2 分＝指出並說明。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
LESSONS = ['g8-5a', 'g8-5b', 'g8-5c', 'g8-5d']
CALC = {'fix', 'calc', 'below', 'above', 'group', 'steps'}
VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '一定', '不可能']

src = (HERE / 'g8-5-leakcheck.py').read_text(encoding='utf8')
ns = {}
exec('import json\n' + src[src.index('def student_slide('):src.index('def numbers(')], ns)  # noqa: S102（只取 student_slide、visible、published 三個函式）
student_slide, visible, published = ns['student_slide'], ns['visible'], ns['published']

bad = 0
n_rub = n_ex = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def results(text):
    """「＝」或「≒」後面的數（算出來的值）。"""
    t = text.replace('＝', '=').replace('≒', '=').replace('－', '-')
    return {m for m in re.findall(r'=\s*(\d+(?:\.\d+)?)', t)} - {'0', '100'}


for l in LESSONS:
    les = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    warm = json.loads((ROOT / 'content/warmups' / f'{l}.json').read_text(encoding='utf8'))['slides']
    slides = warm + les['slides']
    for s in les['slides']:
        a = s.get('activity') or {}
        if a.get('type') not in ('canvas', 'short'):
            continue
        r = a.get('rubric')
        if not r or not r.get('reference') or not r.get('graderNotes'):
            fail(f'R1 {l}:{s["id"]} 缺 rubric／reference／graderNotes')
            continue
        n_rub += 1
        crit = {c['id']: c for c in r['criteria']}
        notes = [x.strip() for x in r['graderNotes'].rstrip('。').split('；') if x.strip()]
        have = {}
        for x in notes:
            m = re.match(r'^(\w+) (\d+) 分（(.+?)）：(.+)$', x)
            if not m:
                fail(f'R1 {l}:{s["id"]} 批改提醒格式不對：{x}')
                continue
            cid, sc, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            n_ex += 1
            lv = next((v for v in crit.get(cid, {}).get('levels', []) if v['score'] == sc), None)
            if not lv or lv['description'] != desc:
                fail(f'R1 {l}:{s["id"]} 舉例「{ex}」對不到公開等級 {cid} {sc}')
            have.setdefault(cid, []).append((sc, ex))
        for cid, c in crit.items():
            scores = [sc for sc, _ in have.get(cid, [])]
            if c['points'] not in scores or 0 not in scores and cid not in ('why', 'explain', 'judge'):
                fail(f'R2 {l}:{s["id"]} 向度 {cid} 缺滿分或 0 分的舉例（{scores}）')
            for text in [c['label']] + [v['description'] for v in c['levels']]:
                hit = [w for w in VERDICT if w in text] + re.findall(r'\d', text)
                if hit:
                    fail(f'R3 {l}:{s["id"]} 成功標準「{text}」含「{hit[0]}」')
            if cid in CALC:
                others = '\n'.join(visible(student_slide(t)) + '\n' + published(t) for t in slides if t['id'] != s['id'])
                for sc, ex in have.get(cid, []):
                    if sc != c['points']:
                        continue
                    for v in results(ex):
                        if re.search(rf'(?<![\d.]){re.escape(v)}(?![\d.])', others):
                            fail(f'R4 {l}:{s["id"]} 向度 {cid} 滿分舉例算出的 {v} 出現在本堂別頁（照抄就能得分）')
        if '錯誤分析' in (s.get('phase') or ''):
            f = crit.get('find')
            lv = {v['score']: v['description'] for v in (f or {}).get('levels', [])}
            if not f or '只說有錯' not in lv.get(0, '') or '沒有說明' not in lv.get(1, '') or '說明' not in lv.get(2, ''):
                fail(f'R5 {l}:{s["id"]} 「找出錯誤」的等級不是 0 只說有錯／1 指出未說明／2 指出並說明')
        # R7（第 1 次複審）：同一向度的兩個等級不可以有相同的條件句（例如 0 分「沒有算式」、1 分也「沒有算式」），同一份作答會同時落在兩級
        for cid, c in crit.items():
            seen_cl = {}
            for lv in c['levels']:
                for cl in re.split(r'[，、]|或', lv['description']):
                    cl = cl.strip()
                    if len(cl) >= 3 and cl.startswith(('沒有', '只')) and cl in seen_cl and seen_cl[cl] != lv['score']:
                        fail(f'R7 {l}:{s["id"]} 向度 {cid} 的 {seen_cl[cl]} 分與 {lv["score"]} 分都有「{cl}」')
                    seen_cl.setdefault(cl, lv['score'])
            # R9（第 2 次複審）：有等級專門給「方法對、算術算錯」時，0 分不可以再寫「算錯／錯誤」這類只看結果的條件（同一份作答會落在 0、1 兩級）
            lv0 = next(v['description'] for v in c['levels'] if v['score'] == 0)
            if any('算錯' in v['description'] for v in c['levels'] if v['score'] > 0) and re.search(r'算錯|錯誤|更正錯', lv0):
                fail(f'R9 {l}:{s["id"]} 向度 {cid} 的 0 分「{lv0}」和「方法對、算錯」的等級重疊')
            # R8：等級描述要求「數值」的，該等級的舉例一定要有本題的數（只寫一般方法不能得分）
            for lv in c['levels']:
                if '數值' in lv['description'] and '沒有' not in lv['description']:
                    for sc, ex in have.get(cid, []):
                        if sc == lv['score'] and not re.search(r'\d', ex):
                            fail(f'R8 {l}:{s["id"]} 向度 {cid} {sc} 分要求用到數值，舉例「{ex}」沒有數')
        # R6（第 1 次審核：c-error 舉「14 人」給 1 分）：給分（>0）的舉例裡的數，都要出現在參考解答或題目裡（不可以把錯的數值當成得分的作答）
        okn = set(re.findall(r'\d+(?:\.\d+)?', r['reference'] + a.get('prompt', '') + s.get('body', '')))
        for cid, exs in have.items():
            for sc, ex in exs:
                if sc > 0 and not any(w in ex for w in ('寫成', '算錯', '寫錯')):  # 「方法對、答案算錯」的部分分舉例本來就含錯的數
                    extra = set(re.findall(r'\d+(?:\.\d+)?', ex)) - okn
                    if extra:
                        fail(f'R6 {l}:{s["id"]} {cid} {sc} 分的舉例「{ex}」有參考解答裡沒有的數 {sorted(extra)}')
        zero_restate = any(sc == 0 and ('只寫' in ex or '只說' in ex) for exs in have.values() for sc, ex in exs)
        if not zero_restate:
            fail(f'R2 {l}:{s["id"]} 沒有「只重述題幹或只說方法給 0 分」的舉例')
print(f"{'✓' if not bad else '✗'} 第 5 章評量規準自查：{n_rub} 題、{n_ex} 個批改舉例，{bad} 筆問題")
sys.exit(1 if bad else 0)
