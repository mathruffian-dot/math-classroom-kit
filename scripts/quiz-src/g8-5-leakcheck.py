"""第 5 章 統計資料處理：學生視角的洩答自查（只讀檔，不寫入課程）。

用法：npm run lessons && python -X utf8 scripts/quiz-src/g8-5-leakcheck.py [--dump 輸出檔]

一、課堂（模擬未公布狀態送給學生的資料，照 worker/app.ts 的 sessionView、hideKeys、lockSteps）：
   - 拿掉 notes；有 IRS 的頁拿掉 correct、explanation、answer、check、tolerance、practice，小題只留 prompt，規準拿掉 reference、graderNotes；
   - 有 steps 又有 IRS 的視覺化只留第 0 步的圖形與第 1 句說明；暖身頁、課程層級欄位（title、subject、description、objectives）一起檢查。
   資料事實：產生器（scripts/lessons-src/g8-5.mjs）把每一頁「公布前看得到」與「公布後才看得到」的資料事實寫進 g8-5-checks.json（facts），
   例如「jia|rel|1」＝甲班第 2 組的相對次數；每一格 IRS 的驗算規格（checks）也換成同樣的事實（例如 below jia 3＝jia|cum|2）。
   本程式先核對 facts 沒有說謊：每一個事實的數值都真的出現在那一頁的文字（表格、標籤、解析）裡。
   規則：
   L1 一頁 IRS 問的事實，不能出現在同一堂其他頁「公布前」的事實裡；文字比對：其他頁公布前看得到同一組資料、而且寫出了答案的數字，也要列出。
   L2 同一個 c/N（未約分）的算式不能出現在其他頁公布前的文字（例如別頁寫了 7/25，就等於算好一半）。
   L3 單選題（有正解的）的正解選項文字與 FORBID 的關鍵詞，不能出現在同一堂其他頁學生看得到的文字。
   L4 某一頁「公布結果」後看得到的事實與文字，不能給出之後各頁 IRS 的答案（事實比對＋同一組資料的答案數字比對）。
   L5 成功標準（criteria 的 label 與等級描述）不能寫出判斷結論或數字。
   L6 public/lesson-assets/g8-5/ 每個檔都要被課程引用；每張截圖都人工看過（FIGURES 寫出圖上印了什麼）。
   例外列在 ALLOW，每一筆寫理由。
二、回家作業：
   H1 同一堂（或整章）作業的不同題，不能用同一組資料（scripts/homework-src/g8-5-hwsig.json 的指紋）；用平台的 pickItems 實際抽卷 2000 張（g8-5-hwsample.mjs）。
   H2 作業的隨機資料不能等於課堂任何一頁用過的資料（課本資料只放在它自己那一堂或之前沒用過的堂）。
"""
import json
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LESSONS = ['g8-5a', 'g8-5b', 'g8-5c', 'g8-5d']
SPEC = json.loads((ROOT / 'scripts/lessons-src/g8-5-checks.json').read_text(encoding='utf8'))
D = SPEC['data']
FACTS = SPEC['facts']

# 截圖人工檢查（2026-11-26 逐張開圖看過，學用版，沒有紅字答案）：檔名 → 圖上印了什麼
FIGURES = {
    'tables-ab': '甲、乙兩班英文成績次數分配表（只有次數與合計），已裁掉下方的不及格率對話框（3/25、3/30）',
    'miaoli-rel': '隨堂題目與空白的相對次數分配表（次數 1、4、7、6、2，相對次數欄空白）',
    'ex1': '例 1 題目框與次數分配表（200、800、600、400），已裁掉下方的解與累積次數表',
    'miaoli-cum': '隨堂題目與空白的累積次數分配表',
    'ex2': '例 2 題目、(1)(2)(3) 小題與 A、B 兩款累積次數折線圖（折點標數值），已裁掉解',
    'anwen': '隨堂題目與安文國中累積次數折線圖（折點標 10、40、70、100、150），沒有解',
    'miaoli-cumrel': '隨堂題目與表頭、次數一列（第 1 次審核後裁掉課本的相對次數一列：那是第 1 堂隨堂的答案，靜態截圖不依堂次鎖定）',
    'ex3': '例 3 題目與三個年級的累積相對次數折線圖（沒有標數值），已裁掉解',
    'bmi': '隨堂題目與男、女生 BMI 累積相對次數折線圖（折點標數值），沒有解',
    'self3': '自我評量第 3 題：惠雯班上累積次數折線圖（沒有標數值）與空白的次數分配表',
    'self4': '自我評量第 4 題：1、2 月累積相對次數折線圖（標數值）、回饋方案表、三個小題，沒有答案',
    'tongli': '一題多解的題目與同立國中累積次數折線圖（折點標數值），已裁掉傑克、妙麗的解法',
}
# 單選題的正解關鍵詞（L3）：頁 id → 不能在同一堂其他頁出現的詞
FORBID = {
    'b-point-q': ['未達 165', '165 公分以下'],
    'c-ex2b-q': ['30～40 歲這一組', '30～40 歲最多'],
    'd-ex3a-q': ['八年級最高'],
    'd-ex3b-q': ['七年級最高'],
}
# 例外：(堂, 問的頁, 出現的頁, 規則) → 理由
# 預測頁（不設正解）的結論關鍵詞：課程簡介、目標與同一堂任何頁公布前都不可寫出（第 1 次審核：d 堂簡介寫了「最後一點一定是 100%」）
PREDICT_FORBID = {
    'a-predict-q': ['甲班不及格的比率比較高', '甲班的不及格率比較高'],
    'b-predict-q': ['未滿 4 小時的有 1000', '0～4 小時的累積'],
    'c-predict-q': ['80～90 分最多', '80～90 分這一組最多'],
    'd-predict-q': ['10/40', '10÷40', '{10}{40}', '未達 60 分的占 25'],  # 第 1 次複審後改題（原題的末點 100 在各頁的圖上都看得到）
}
# 截圖上印的資料事實（跨堂比對：靜態截圖不依堂次鎖定，任何一堂的學生用網址都拿得到）
FIGFACTS = {
    'tables-ab': [f'{k}|freq|{i}' for k in ('jia', 'yi') for i in range(5)],
    'ex1': [f'forest|freq|{i}' for i in range(4)],
    'miaoli-rel': [f'miaoli|freq|{i}' for i in range(5)], 'miaoli-cum': [f'miaoli|freq|{i}' for i in range(5)], 'miaoli-cumrel': [f'miaoli|freq|{i}' for i in range(5)],
    'ex2': [f'ex2|gread|{i}' for i in range(5)], 'anwen': [f'anwen|gread|{i}' for i in range(6)], 'bmi': [f'bmi|gread|{i}' for i in range(8)],
    'self4': [f'mrt|gread|{i}' for i in range(7)], 'tongli': [f'tongli|gread|{i}' for i in range(9)], 'ex3': [], 'self3': [],
}
# 年級名稱是課程名稱與題目情境的一部分，不當成正解關鍵詞；例 3 的正解用 FORBID 的「八年級最高」「七年級最高」比對
GENERIC = {'七年級', '八年級', '九年級'}
ALLOW = {
    ('g8-5b', 'b-ex1', 'b-predict', 'TXT'): '預測頁是投票（不設正解），四個選項之一是 1000 人，頁面與公布後的解析都沒有說哪一個對',
    ('g8-5b', 'b-ex1', 'b-predict', 'L4'): '同上（預測頁公布後只多了「這一題不公布正解」的說明）',
    ('g8-5c', 'c-ex2', 'c-ex2b', 'L1'): '同一個例 2 的兩頁都附課本的題目圖（折點標數值）；(1) 是直接讀圖題，圖本身就是題目，不是別頁給的答案',
    ('g8-5c', 'c-ex2', 'c-ex2b', 'TXT'): '同上（例 2 題目圖的折點數值）',
    ('g8-5d', 'd-ex3a-q', 'd-ex3b', 'L3'): '例 3 (1)(2) 兩頁的選項都是「七／八／九年級」，正解文字當然出現在另一頁的選項裡；兩頁的解析都不寫出另一頁的答案',
    ('g8-5d', 'd-ex3b-q', 'd-ex3a', 'L3'): '同上',
}


def student_slide(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity')
    if a:
        for k in ('correct', 'explanation', 'answer', 'check', 'tolerance', 'practice'):
            a.pop(k, None)
        if a.get('items'):
            a['items'] = [{'prompt': it['prompt']} for it in a['items']]
        if a.get('rubric'):
            a['rubric'].pop('reference', None)
            a['rubric'].pop('graderNotes', None)
        it = s.get('interactive')
        if it and it.get('steps'):
            it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
            it['steps'] = it['steps'][:1]
    return s


TICK = '#4b5478'  # 座標軸刻度的顏色（viz-g8-5.mjs 的 frame）：刻度數字不是資料，TXT 比對時略過


def visible(s, include_options=True, ticks=True):
    parts = [s.get('eyebrow', ''), s.get('title', ''), s.get('body', ''), *s.get('bullets', []), s.get('source', '')]
    parts += [f.get('alt', '') for f in s.get('figures', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]
    if include_options:
        parts += a.get('options', [])
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', []) if ticks or sh.get('color') != TICK] + it.get('steps', []) + [it.get('caption', '')]
    parts += [r.get('label', '') for r in it.get('readouts', [])] + [p.get('label', '') for p in it.get('params', [])]
    return '\n'.join(p for p in parts if p)


def published(s):
    """公布後學生收到的這一頁（全部步驟、解析、答案、正解、規準參考解答）。"""
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), a.get('answer', '')]
    parts += [f"{it.get('prompt', '')} 答案 {it.get('answer', '')}" for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    return '\n'.join(str(p) for p in parts if p)


def numbers(text):
    t = text.replace('＋', '+').replace('－', '-').replace('（', '(').replace('）', ')')
    return {Fraction(m) for m in re.findall(r'(?<![\d.])\d+(?:\.\d+)?(?![\d.])', t)}


def fractions_in(text):
    """文字裡的 c/N 算式（\\frac{c}{N}、\\dfrac{c}{N}、c/N、c÷N），回傳 (c, N) 未約分。"""
    out = set()
    for a, b in re.findall(r'\\d?frac\{(\d+)\}\{(\d+)\}', text):
        out.add((int(a), int(b)))
    for a, b in re.findall(r'(?<![\d.])(\d+)\s*[/÷]\s*(\d+)(?![\d.])', text):
        out.add((int(a), int(b)))
    return out


def cum(a):
    s, o = 0, []
    for v in a:
        s += v
        o.append(s)
    return o


def fact_value(f):
    key, kind, i = f.split('|')
    i = int(i)
    d = D[key]
    if 'counts' in d:
        c = d['counts']
        n = sum(c)
        return {'freq': lambda: c[i], 'rel': lambda: Fraction(c[i] * 100, n), 'cum': lambda: cum(c)[i], 'cumrel': lambda: Fraction(cum(c)[i] * 100, n),
                'above': lambda: n - sum(c[:i])}[kind]()
    ys = list(d['graph']['ys'].values())
    return {'gread': lambda: [y[i] for y in ys], 'gdiff': lambda: [y[i] - y[i - 1] for y in ys], 'gabove': lambda: [y[-1] - y[i] for y in ys]}[kind]()


def asked_facts(c):
    """驗算規格 → 這一格問的事實。"""
    k = c['kind']
    if k in ('rel', 'cum', 'cumrel'):
        return {f"{c['key']}|{k}|{c['k']}"}
    if k == 'below':
        return {f"{c['key']}|cum|{c['k'] - 1}"}
    if k == 'above':
        return {f"{c['key']}|above|{c['k']}", f"{c['key']}|cum|{c['k'] - 1}"}
    if k in ('gread', 'gdiff', 'gabove'):
        return {f"{c['key']}|{k}|{c['i']}"}
    if k == 'grange':
        return {f"{c['key']}|gread|{c['j']}", f"{c['key']}|gread|{c['i']}"} - set()
    return set()


def asked_fraction(c):
    if c['kind'] == 'rel':
        a = D[c['key']]['counts']
        return (a[c['k']], sum(a))
    if c['kind'] == 'cumrel':
        a = D[c['key']]['counts']
        return (cum(a)[c['k']], sum(a))
    if c['kind'] == 'pct':
        return (c['c'], c['n'])
    return None


bad = 0
notes = []


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# ───────── 回歸案例：舊寫法要被抓到 ─────────
_old_faded = {'id': 'x', 'interactive': {'shapes': [{'type': 'text', 'text': '27＋3'}, {'type': 'text', 'text': '?'}]}}
assert Fraction(27) in numbers(visible(_old_faded)), '回歸：半完成範例下一列寫「27＋3」（等於寫出答案 27）沒有抓到'
assert (7, 25) in fractions_in(r'$\frac{7}{25}\times100\%$') and (3, 25) in fractions_in('3/25×100%'), '回歸：c/N 算式沒有抓到'
assert [w for w in ['不能', '可以', '不對', '是對的'] if w in '說出不能這樣做的原因'], '回歸：成功標準含判斷結論'

checks = {c['id']: c for c in SPEC['checks']}
ALL_ASKS = []
dump = []
used_figs = set()
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    meta = {'id': 'lesson-meta', 'title': lesson['title'], 'eyebrow': lesson['subject'], 'body': lesson['description'], 'bullets': lesson['objectives']}
    w = ROOT / 'content/warmups' / f'{l}.json'
    raw = [meta] + (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + lesson['slides']
    stu = [student_slide(s) for s in raw]
    vis = [visible(s) for s in stu]
    vis_nt = [visible(s, ticks=False) for s in stu]
    pub = [published(s) for s in raw]
    pre = [set(FACTS.get(s['id'], {}).get('pre', [])) for s in raw]
    post = [pre[i] | set(FACTS.get(s['id'], {}).get('post', [])) for i, s in enumerate(raw)]
    # facts 沒有說謊：每個事實的值要出現在那一頁（公布前／公布後）的文字裡
    for i, s in enumerate(raw):
        for when, fs, text in (('pre', FACTS.get(s['id'], {}).get('pre', []), vis[i]), ('post', FACTS.get(s['id'], {}).get('post', []), pub[i])):
            nums = numbers(text) | {Fraction(str(p_['y'])) for p_ in (s.get('interactive') or {}).get('points', [])}  # 拖曳點的初始位置也看得到
            for f in fs:
                v = fact_value(f)
                vals = v if isinstance(v, list) else [v]
                if f.split('|')[1] in ('freq', 'gread') and s.get('figures') and not any(x in nums for x in vals):
                    continue  # 課本截圖裡的表或圖（文字讀不到，FIGURES 人工確認過）
                if not any(x in nums for x in vals):
                    fail(f'{l}:{s["id"]} 的 facts（{when}）寫了 {f}＝{v}，但那一頁的文字裡沒有這個數')
    for s in stu:
        for f in s.get('figures', []):
            nm = f['src'].split('/')[-1].rsplit('.', 1)[0]
            used_figs.add(nm)
            if nm not in FIGURES:
                fail(f'{l}:{s["id"]} 的截圖 {nm} 還沒有人工檢查紀錄（FIGURES）')
        dump.append(f'═══ {l}:{s["id"]}（{s.get("phase", "")}）\n{visible(s)}\n')
    # 每一頁 IRS 問的：事實、答案數字（含資料 key）、c/N
    asks = []
    for i, s in enumerate(raw):
        a = s.get('activity') or {}
        if a.get('type') == 'numeric':
            ids = [f"{a['id']}#{k + 1}" for k in range(len(a['items']))] if a.get('items') else [a['id']]
        elif a.get('type') == 'single' and a.get('correct'):
            ids = [a['id']]
        else:
            continue
        for cid in ids:
            c = checks.get(cid)
            if not c:
                if s['id'] != 'warmup':
                    fail(f'{l}:{s["id"]} 的 {cid} 沒有驗算規格')
                continue
            ans = Fraction(c['answer']) if c['kind'] != 'single' else None
            asks.append((i, s['id'], cid, asked_facts(c), ans, c.get('key'), asked_fraction(c)))
    for i, sid, cid, fs, ans, key, frac in asks:
        for j, t in enumerate(raw):
            if j == i:
                continue
            tid = t['id']
            # L1
            hit = fs & pre[j]
            if hit and (l, sid, tid, 'L1') not in ALLOW:
                fail(f'L1 {l}:{cid} 問的 {sorted(hit)} 在 {tid} 公布前就看得到')
            if ans is not None and key and any(f.startswith(key + '|') for f in pre[j]) and ans in numbers(vis_nt[j]) and (l, sid, tid, 'TXT') not in ALLOW:
                fail(f'TXT {l}:{cid} 的答案 {ans} 出現在 {tid}（那一頁公布前也看得到同一組資料 {key}）')
            # L2
            if frac and frac in fractions_in(vis[j]) and (l, sid, tid, 'L2') not in ALLOW:
                fail(f'L2 {l}:{cid} 要算的 {frac[0]}/{frac[1]} 寫在 {tid}（公布前）')
            # L4：前面的頁公布後
            if j < i:
                hit = fs & post[j]
                if hit and (l, sid, tid, 'L4') not in ALLOW:
                    fail(f'L4 {l}:{tid} 公布後寫出 {sorted(hit)}，之後的 {cid} 要算這個')
                if ans is not None and key and any(f.startswith(key + '|') for f in post[j]) and ans in numbers(pub[j]) and (l, sid, tid, 'L4') not in ALLOW:
                    fail(f'L4 {l}:{tid} 公布後的文字有 {cid} 的答案 {ans}（同一組資料 {key}）')
                if frac and frac in fractions_in(pub[j]) and (l, sid, tid, 'L4') not in ALLOW:
                    fail(f'L4 {l}:{tid} 公布後寫出 {frac[0]}/{frac[1]}，之後的 {cid} 要算這個')
    # L3
    for i, s in enumerate(raw):
        a = s.get('activity') or {}
        if not (a.get('type') == 'single' and a.get('correct')):
            continue
        words = list(FORBID.get(a['id'], []))
        right = a['options'][a['correct'][0]]
        if len(right) >= 3 and '$' not in right and right not in GENERIC:
            words.append(right)
        for j, t in enumerate(stu):
            text = visible(t, include_options=(i != j))
            for wd in words:
                if wd in text and (l, a['id'], t['id'], 'L3') not in ALLOW:
                    fail(f'L3 {l}:{a["id"]} 的正解關鍵詞「{wd}」出現在 {t["id"]}')
    # L7：預測頁的結論不可以出現在課程層級欄位與任何一頁公布前的文字
    for s in raw:
        a = s.get('activity') or {}
        for wd in PREDICT_FORBID.get(a.get('id', ''), []):
            for j, t in enumerate(stu):
                if wd in (visible(t, include_options=False) if t['id'] == s['id'] else vis[j]):  # 預測頁自己的選項本來就列出各種猜測
                    fail(f'L7 {l}:{a["id"]} 的預測結論「{wd}」出現在 {t["id"]}')
    ALL_ASKS.extend((l, sid, cid, fs) for _, sid, cid, fs, *_ in asks)
    # L5
    VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '一定', '不可能']
    for s in raw:
        for c in ((s.get('activity') or {}).get('rubric') or {}).get('criteria', []):
            for text in [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]:
                hit = [w_ for w_ in VERDICT if w_ in text] + re.findall(r'\d', text)
                if hit:
                    fail(f'L5 {l}:{s["id"]} 的成功標準「{text}」含判斷結論或數字「{hit[0]}」')

# L8：截圖上的資料事實不可以是任何一堂 IRS 問的（截圖不依堂次鎖定）
for nm, fs in FIGFACTS.items():
    for l, sid, cid, asked in ALL_ASKS:
        hit = asked & set(fs)
        if hit and not any(nm in (json.dumps(s_, ensure_ascii=False)) for s_ in [next((x for x in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides'] if x['id'] == sid), {})]):
            fail(f'L8 截圖 {nm} 印了 {sorted(hit)}，是 {l}:{cid} 要算的')
for nm in FIGURES:
    if nm not in FIGFACTS:
        fail(f'L8 截圖 {nm} 沒有寫 FIGFACTS（圖上印了哪些資料）')

# L6
ASSET = ROOT / 'public/lesson-assets/g8-5'
refs = [p.read_text(encoding='utf8') for d in ('lessons', 'warmups', 'quizzes', 'raids', 'homework') for p in (ROOT / 'content' / d).glob('g8-5*.json')]
if ASSET.exists():
    for f in ASSET.iterdir():
        if f.is_file() and not any(f'g8-5/{f.name}' in t for t in refs):
            fail(f'L6 public/lesson-assets/g8-5/{f.name} 沒有任何頁引用（部署後學生仍能用網址取得）')
for nm in FIGURES:
    if not (ASSET / f'{nm}.png').exists():
        fail(f'L6 FIGURES 記錄的 {nm} 不在資料夾裡')
    if nm not in used_figs:
        fail(f'L6 FIGURES 記錄的 {nm} 沒有頁面使用')

# H1、H2：回家作業
sigs = json.loads((ROOT / 'scripts/homework-src/g8-5-hwsig.json').read_text(encoding='utf8'))
lesson_data = {repr(tuple(d['counts'])) for d in D.values() if 'counts' in d}
for d in D.values():
    if 'graph' in d:
        for ys in d['graph']['ys'].values():
            lesson_data.add(repr(tuple(ys[i] - ys[i - 1] for i in range(1, len(ys)))))
for k, v in sigs.items():
    # H3（第 1 次審核）：課堂上用過的課本題（含公布了整張答案的自評 3、4）不放進作業
    if v.startswith("('tb'") and v.split("'")[3] in D:
        fail(f'H3 回家作業 {k} 是課堂用過的課本題 {v}')
    if v in lesson_data:
        fail(f'H2 回家作業 {k} 的資料和課堂某一頁相同：{v}')
vals = list(sigs.values())
for v in {v for v in vals if vals.count(v) > 1}:
    fail(f'H1 回家作業有兩題用同一組資料：{v}')
with tempfile.TemporaryDirectory() as td:
    kp = Path(td) / 'hwkeys.json'
    kp.write_text(json.dumps(sigs, ensure_ascii=False), encoding='utf8')
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-5-hwsample.mjs'), '2000', str(kp)], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip())
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷同資料（見上）' + res.stderr.strip()[:300])

if '--dump' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--dump') + 1])
    out.write_text('\n'.join(dump), encoding='utf8')
    print(f'學生視角的每頁文字 → {out}')
print(f"{'✓' if not bad else '✗'} 第 5 章洩答檢查：{bad} 筆（課堂 L1～L6、TXT、作業 H1～H2、平台抽卷；例外 {len(ALLOW)} 筆有理由；截圖 {len(used_figs)} 張已人工檢查）")
sys.exit(1 if bad else 0)
