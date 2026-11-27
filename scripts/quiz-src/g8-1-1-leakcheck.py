r"""1-1 學生視角的洩答檢查（只讀檔，不寫入課程）。

用法：python -X utf8 scripts/quiz-src/g8-1-1-leakcheck.py [--dump 輸出檔]

一、課堂（模擬未公布狀態送給學生的資料，照 worker/app.ts 的 sessionView、hideKeys、lockSteps；做法同 g8-4-1-leakcheck.py）：
   - 拿掉 notes；有 IRS 的頁拿掉 correct、explanation、answer、check、tolerance、practice，小題只留 prompt，規準拿掉 reference、graderNotes；
   - 有 steps 又有 IRS 的視覺化只留第 0 步的圖形（step 未設或為 0）與第 1 句說明；
   - 暖身頁（content/warmups）照建置順序排在最前面；課程層級欄位（title、subject、description、objectives）當成一頁。
   學生看得到的文字：eyebrow、title、body、bullets、source、截圖 alt＋截圖上印的字（CROP_TEXT，人工看圖登記）、IRS 題目／選項／小題、
   成功標準、視覺化的文字（含所有 show 條件的圖形）、步驟說明、圖說、讀數與滑桿標籤。
   規則：
   L1 每一個 IRS 的答案（數值題每一小題的值、單選／複選的正解選項、操作題 check 裡的值）不能出現在同一堂其他頁學生看得到的文字：
      有辨識度的答案（小數、分數、不是整百的 3 位數以上整數）只要出現就算；其他答案（小的整數、整百）要同時出現這一題的主算式才算。
   L3 有正解的選擇題：正解選項的文字與 FORBID 列的關鍵詞，不能出現在同一堂其他頁。
   L4 某一頁「公布結果」後學生看得到的內容（解析、答案、正解、全部步驟、規準參考解答與批改提醒），不能給出「之後各頁」IRS 的答案（判斷方式同 L1）。
   L5 成功標準（criteria 的 label 與等級描述）不能寫出判斷結論（能／不能、對／錯、會／不會、漏掉……）。
   L7（第 1 次審核新增）同一頁 IRS 題目以外看得到的文字不能給出這一頁的答案（含 SAME_PAGE 關鍵詞，例如 d-derive 的「抵消」）；
      求值的四選一，正解選項的值也一起比對。
   L6 錯誤分析頁：學生的每一行在公布前就看得到（視覺化沒有逐步揭示）；半完成範例：已完成的步驟在公布前就看得到，最後一行留「?」。
   L10（第 4 次複審新增）前一頁 IRS 公布的答案值不能就是後一頁 IRS 的答案（小整數也算；0、1 不算）：d-derive 的 9 曾可直接填進 d-ex4。
   L11（第 5 次複審新增）課堂 IRS 公布的值 b²，不能是後面魔王戰／作業「中點 m、兩邊 m±b」那一題的答案（d-derive 的 6²＝36 曾可直接答魔王戰 q4-4）。
   例外列在 ALLOW，每一筆寫理由。
二、回家作業（同一節四堂的題庫，平台可以整節派題）：
   H1 任兩題（不同題型，或同一題型的不同變式）：題目主算式的數字結構不可相同；一題的答案（有辨識度的）不可出現在另一題的題幹；
      兩題不可要算同一個平方（第 1 次審核：「計算 96²」與「判斷 96²＝100²−2×100×4＋4²」同卷互給）。
   H2（第 2 次複審新增）作業不可重出課堂已公布解法的題目（IRS、選項、視覺化、解析、截圖上的數字），比對主算式與要算的平方。
   H3 合成的底數：兩題不可合成同一個底數；也不可合成課堂某頁已寫出平方值的底數（第 4 次複審：c-error 把 40² 代成 1600）。
   H4（第 4 次複審新增）同一題型的兩個變式答案不可相同（C 作業 q10 的 (100,3)、(300,1) 都得 1200）。
   H5（第 5 次複審新增）同一堂作業不同題型的兩題：一題的答案（≥100）不能是另一題解法裡算出的值（B 作業 q5 中間項 560 與 q6 的 560）。
   另外用平台的抽題函式 pickItems 實際抽卷：scripts/lessons-src/g8-1-1-hwsample.mjs（這支腳本會呼叫它，每個範圍 2000 張）。
"""
import json
import re
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

from sympy import Rational

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LESSONS = ['g8-1-1a', 'g8-1-1b', 'g8-1-1c', 'g8-1-1d']


def nums(text):
    t = text or ''
    t = re.sub(r'(\d+)\\d?frac\{(\d+)\}\{(\d+)\}', r'\1 \2/\3', t)
    t = re.sub(r'\\d?frac\{(\d+)\}\{(\d+)\}', r' \1/\2 ', t)
    t = re.sub(r'\^\{?2\}?|²|\*\*2', ' ', t)
    t = re.sub(r'\\times|\\left|\\right|\\square|\\text\{[^}]*\}|[①②③④]', ' ', t)
    return frozenset(re.findall(r'\d+/\d+|\d+(?:\.\d+)?', t))


def primary(text):
    for m in re.findall(r'\$([^$]+)\$', text or ''):
        s = nums(m)
        if len(s) >= 2:
            return s
        break
    return nums(text)


def as_rational(s):
    s = str(s).replace('−', '-').strip()
    if '/' in s:
        p, q = s.split('/')
        return Rational(int(p), int(q))
    return Rational(s)


def forms(v):
    """一個答案在文字裡可能的寫法（正規表示式）。"""
    out = []
    if v.q == 1:
        out.append(rf'(?<![\d.]){v.p}(?![\d]|\.\d)')
    else:
        q = v.q
        for p_ in (2, 5):
            while q % p_ == 0:
                q //= p_
        if q == 1:
            from decimal import Decimal
            d = format(Decimal(v.p) / Decimal(v.q), 'f')
            out.append(rf'(?<![\d.]){re.escape(d)}(?!\d)')
        w, r = divmod(abs(v.p), v.q)
        out.append(rf'(?<![\d.]){abs(v.p)}/{v.q}(?!\d)')
        if w:
            out.append(rf'(?<![\d.]){w}\s*\\d?frac\{{{r}\}}\{{{v.q}\}}')
            out.append(rf'(?<![\d.]){w} {r}/{v.q}(?!\d)')
    return out


def distinctive(v):
    return v.q != 1 or (abs(v) >= 100 and v % 100 != 0)


# 截圖人工檢查（2026-11-26 逐張開圖看過）：檔名 → 圖上印的數字與答案（只截題目框、重點框，沒有印出解答）
CROP_TEXT = {
    'dist-area': 'a(b＋c)＝ab＋ac a(b−c)＝ab−ac（公式，沒有數字）',
    'p9-practice': '199×250＝(200−1)×250＝____×250−1×250＝____−250＝____（空格，沒有答案）',
    'clothes': '2 件背心 3 件 T 恤 1 條長褲 2 條短褲 2×1 種 3×1 種 2×2 種 3×2 種（課本內文；沒有寫總數 15）',
    'explore-ac': '甲 乙 丙 丁 a b c d（沒有數字）',
    'ex1': '52×403 301×98（題目框）',
    'ex1-practice': '21×104 18×97（題目）',
    'explore-sq': '甲 乙 丙 丁 a b（沒有數字）',
    'ex2': '403² 196²＋2×196×4＋4²（題目框）',
    'ex2-practice': '205² 297²＋2×297×3＋3²（題目）',
    'diff-cut': 'a a−b b（剪色紙的四個步驟，沒有數字）',
    'ex3': '(49.9)² 203²−2×203×3＋3²（題目框）',
    'ex3-practice': '(9.8)² 404²−2×404×4＋4²（題目）',
    'diff-explore': '圖一 圖二 a a−b b（空格，沒有答案）',
    'ex4': '甲 90 乙 93 87（題目框，沒有解）',
    'ex4-practice': '204×196 100½×99½（題目）',
    'ex5': '13.5 3.5（題目框與附圖，沒有解）',
    'ex5-practice': '47 43（題目與附圖）',
    'self-1': '567×999 200½×100½（題目）',
    'self-2a': '(1000＋5)² (1000−5)² 1000²＋5² 1000²＋1000×5＋5² 1000²＋2×1000×5＋5² 1000²−5² 1000²−2×1000×5＋5² 1000²−2×1000×5−5²（選項，沒有連線）',
    'self-2b': '101×99 101²−99² (100＋1)(100−1) (101＋1)(101−1) (101＋99)(101−99) (100＋99)(100−99) (101−99)²（選項，沒有連線）',
    'self-3': '201² 92²＋2×92×8＋8² 99² 50.3²−2×50.3×0.3＋(0.3)² 51×49 109²−9²（題目）',
    'self-4': '10.5 4.5（題目與附圖）',
    'self-3ab': '201² 92²＋2×92×8＋8²（只截第 3 題 (1)(2)；第 1 次審核：原本整題截圖連 C、D 才教的 (3)～(6) 一起顯示）',
}
# 有正解的選擇題：正解關鍵詞（L3）
FORBID = {
    'b-derive': ['交換律'],
    'c-derive': [r'(-b)\times(-b)', '(−b)×(−b)', '負負得正'],
    'c-mix': [],
}
# L7：同一頁不能出現的答案關鍵詞（d-derive 問 −ab＋ba 合起來是多少，內文原本寫「中間兩項互相抵消」）
SAME_PAGE = {
    'd-derive': ['抵消'],
    'b-derive': ['交換律'],
    'c-derive': [r'(-b)\times(-b)', '(−b)×(−b)', '負負得正'],
}
VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '會漏', '不會', '漏掉', '一定', '不可能', '可能是']
# 例外：(堂, 問的頁, 出現的頁, 規則) → 理由
ALLOW = {
    ('g8-1-1d', 'd-mix', 'd-mix', 'L7'): '第 2 格答案是 1（51×49 和 50² 相差 1）；同頁的「1」是自評截圖的題號「(1)」與 51、49 這些題目數字，不是答案',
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


def visible(s, include_options=True):
    parts = [s.get('eyebrow', ''), s.get('title', ''), s.get('body', ''), *s.get('bullets', []), s.get('source', '')]
    for f in s.get('figures', []):
        parts += [f.get('alt', ''), CROP_TEXT[f['src'].split('/')[-1][:-4]]]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]
    if include_options:
        parts += a.get('options', [])
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    parts += [r.get('label', '') for r in it.get('readouts', [])] + [p.get('label', '') for p in it.get('params', [])]
    return '\n'.join(p for p in parts if p)


def published(s):
    """這一頁公布後，學生新看到的：解析、答案、正解選項、全部步驟、規準參考解答與批改提醒。"""
    a = s.get('activity') or {}
    parts = [a.get('explanation', ''), str(a.get('answer', ''))] + [str(it.get('answer', '')) for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', [])
    return '\n'.join(p for p in parts if p)


def asked(s):
    """這一頁 IRS 要學生答的：[(說明, 答案的值, 主算式數字)]。"""
    a = s.get('activity') or {}
    out = []
    if a.get('type') == 'numeric':
        for k, it in enumerate(a.get('items') or [{'prompt': a.get('prompt', ''), 'answer': a.get('answer')}]):
            out.append((f'第 {k + 1} 格', as_rational(it['answer']), primary(it['prompt']) | primary(a.get('prompt', ''))))
    if a.get('type') == 'manipulate':
        for v in re.findall(r'==\s*(\d+)', a.get('check', '')):
            out.append((f'操作值 {v}', Rational(int(v)), frozenset()))
    if a.get('type') == 'single' and a.get('correct'):  # 求值的四選一（第 1 次審核後改的工作範例）
        o = a['options'][a['correct'][0]].strip('$')
        if re.fullmatch(r'-?\d+(\.\d+)?', o):
            out.append(('正解選項', as_rational(o), primary(a.get('prompt', ''))))
    return out


def targets(text):
    """題目「要算的那個平方」的底數（同 g8-1-1-dupcheck.py）：$…$ 從單獨一個 n² 開始，後面是 $、＝ 或文字。"""
    t = re.sub(r'\\left|\\right', '', text or '').replace('**2', '^2').replace('²', '^2')
    out = set()
    for m in re.finditer(r'(?:^|\$|[^\d.)+\-\\^=])\(?(\d+(?:\.\d+)?)\)?\^\{?2\}?(?=\$|=|\s|，|。|和|比|的|\Z)', t):
        seg_start = t.rfind('$', 0, m.start(1))
        before = t[seg_start + 1:m.start(1)].replace('(', '').strip() if seg_start >= 0 else ''
        if before == '' and ('.' in m.group(1) or int(m.group(1)) % 10):
            out.add(m.group(1))
    return out


def leaks(text, v, sig):
    hit = any(re.search(f, text) for f in forms(v))
    if not hit:
        return False
    return distinctive(v) or (len(sig) >= 2 and sig <= nums(text))


bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# 回歸案例：檢查器本身要抓得到
assert leaks('先自己算 $52\\times403=20956$', Rational(20956), frozenset({'52', '403'})), '回歸：有辨識度的答案'
assert leaks('$100\\frac{1}{2}\\times99\\frac{1}{2}=9999\\frac{3}{4}$', Rational(39999, 4), frozenset()), '回歸：帶分數答案'
assert leaks('$(49.9)^2=2490.01$', Rational(249001, 100), frozenset()), '回歸：小數答案'
assert not leaks('第 9 頁', Rational(9), frozenset({'90', '3'})), '回歸：小整數不該被抓'
assert leaks('甲 90 乙 93 87：甲比乙大 9，因為 3 的平方', Rational(9), frozenset({'90', '3'})), '回歸：小整數＋主算式'
assert [w for w in VERDICT if w in '說出不能這樣做的原因'], '回歸：判斷結論'

# 回歸（第 4 次複審 L10）：舊 d-derive 第 2 格的 9 與 d-ex4 的 9
_old_derive = {'id': 'd-derive', 'activity': {'type': 'numeric', 'prompt': '用平方差公式填空', 'items': [{'prompt': '$(10+3)(10-3)=10^2-\\square$', 'answer': '9'}]}}
_ex4 = {'id': 'd-ex4', 'activity': {'type': 'numeric', 'prompt': '先自己想例 4：甲、乙的面積相差多少？', 'answer': '9'}}
assert {v for _, v, _ in asked(_old_derive)} & {v for _, v, _ in asked(_ex4)} == {Rational(9)}, '回歸：L10 舊 d-derive 與 d-ex4 同為 9'
assert not leaks(published(_old_derive), Rational(9), primary(_ex4['activity']['prompt'])), '回歸：L4 抓不到小整數（所以要 L10）'

dump = []
used_figs = set()
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    meta = {'id': 'lesson-meta', 'title': lesson.get('title', ''), 'eyebrow': lesson.get('subject', ''), 'body': lesson.get('description', ''), 'bullets': lesson.get('objectives', [])}
    w = ROOT / 'content/warmups' / f'{l}.json'
    raw = [meta] + json.loads(w.read_text(encoding='utf8'))['slides'] + lesson['slides']
    stu = [student_slide(s) for s in raw]
    for s in stu:
        for f in s.get('figures', []):
            used_figs.add(f['src'].split('/')[-1][:-4])
        dump.append(f'═══ {l}:{s["id"]}（{s.get("phase", "")}）\n{visible(s)}\n')
    # L1
    for i, s in enumerate(raw):
        for what, v, sig in asked(s):
            for j, t in enumerate(stu):
                if i != j and leaks(visible(t), v, sig) and (l, s['id'], t['id'], 'L1') not in ALLOW:
                    fail(f'L1 {l}:{s["id"]} {what}的答案 {v} 出現在 {t["id"]}')
    # L7（第 1 次審核新增）：同一頁、IRS 題目以外看得到的文字（標題、內文、條列、截圖、視覺化第 0 步）不能給出這一頁的答案
    for i, s in enumerate(raw):
        t = json.loads(json.dumps(stu[i]))
        if t.get('activity'):
            t['activity'] = {k: v for k, v in t['activity'].items() if k not in ('prompt', 'items', 'options')}
        text = visible(t)
        for what, v, sig in asked(s):
            if leaks(text, v, sig) and (l, s['id'], s['id'], 'L7') not in ALLOW:
                fail(f'L7 {l}:{s["id"]} {what}的答案 {v} 就寫在同一頁')
        for wd in SAME_PAGE.get(s['id'], []):
            if wd in text:
                fail(f'L7 {l}:{s["id"]} 同一頁寫出答案的關鍵詞「{wd}」')
    # L3
    for i, s in enumerate(raw):
        a = s.get('activity') or {}
        words = list(FORBID.get(s['id'], []))
        if a.get('type') in ('single', 'multiple') and a.get('correct'):
            words += [a['options'][k] for k in a['correct'] if len(a['options'][k]) >= 3]
        for j, t in enumerate(stu):
            text = visible(t, include_options=(i != j))
            for wd in words:
                if wd in text and (l, s['id'], t['id'], 'L3') not in ALLOW:
                    fail(f'L3 {l}:{s["id"]} 的正解關鍵詞「{wd}」出現在 {t["id"]}')
    # L4
    for i, s in enumerate(raw):
        if not s.get('activity'):
            continue
        pub = published(s)
        for j in range(i + 1, len(raw)):
            for what, v, sig in asked(raw[j]):
                if leaks(pub, v, sig) and (l, s['id'], raw[j]['id'], 'L4') not in ALLOW:
                    fail(f'L4 {l}:{s["id"]} 公布後寫出 {raw[j]["id"]} {what}的答案 {v}')
    # L10（第 4 次複審）：前一頁公布的答案值，不能就是後一頁 IRS 的答案（小整數也算）。
    # d-derive 公布 (10+3)(10−3)＝10²−3² 的缺項 9，下一頁 d-ex4 問甲、乙面積相差多少，答案也是 9：照填就拿分。
    # L4 只比對有辨識度的答案或主算式，抓不到小整數；這裡改比「答案的值相同」（0、1 這種太常見的值不算）。
    for i, s in enumerate(raw):
        got = {v: what for what, v, _ in asked(s)}
        for j in range(i + 1, len(raw)):
            for what, v, _ in asked(raw[j]):
                if v in got and abs(v) > 1 and (l, s['id'], raw[j]['id'], 'L10') not in ALLOW:
                    fail(f'L10 {l}:{s["id"]} {got[v]}公布的答案 {v} 就是 {raw[j]["id"]} {what}的答案')
    # L5
    for s in raw:
        for c in ((s.get('activity') or {}).get('rubric') or {}).get('criteria', []):
            for text in [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]:
                hit = [wd for wd in VERDICT if wd in text]
                if hit:
                    fail(f'L5 {l}:{s["id"]} 的成功標準「{text}」含判斷結論「{hit[0]}」')
    # L6
    for s in raw:
        it = s.get('interactive') or {}
        if s.get('phase') in ('錯誤分析', '半完成範例'):
            if it.get('steps'):
                fail(f'L6 {l}:{s["id"]} 是{s["phase"]}，視覺化不能逐步揭示（公布前學生只看得到第 0 步）')
            last = (it.get('shapes') or [{}])[-1].get('text', '')
            if s['phase'] == '半完成範例' and '?' not in last:
                fail(f'L6 {l}:{s["id"]} 半完成範例最後一行要留「?」')
for nm in CROP_TEXT:
    if nm not in used_figs:
        fail(f'L8 CROP_TEXT 登記了 {nm}，課程卻沒有引用（刪掉登記與截圖）')
# L8（第 1 次複審的共通規則）：public/lesson-assets/g8-1-1/ 的檔案部署時都會上傳，學生用網址就拿得到，
# 所以資料夾裡每個檔都必須被課程引用；截圖腳本的 boxes 也不可以有沒用到的項目（重跑會再產生出來）。
ASSET = ROOT / 'public/lesson-assets/g8-1-1'
on_disk = {p.stem for p in ASSET.iterdir() if p.is_file()} if ASSET.exists() else set()
for nm in sorted(on_disk - used_figs):
    fail(f'L8 public/lesson-assets/g8-1-1/{nm} 沒有被任何頁引用（部署後學生用網址拿得到），請刪掉')
boxes = json.loads((ROOT / 'scripts/textbook-crops/g8-1-1-boxes.json').read_text(encoding='utf8'))
for nm in sorted(set(boxes) - used_figs):
    fail(f'L8 g8-1-1-boxes.json 的 {nm} 沒有被任何頁引用，請刪掉這一項')
for nm in sorted(used_figs - on_disk):
    fail(f'L8 課程引用的截圖 {nm} 不在 public/lesson-assets/g8-1-1/')
def has_formula(text):
    """截圖文字裡有沒有本單元的平方公式（字母的平方＝…），例如 (a＋b)(a−b)＝a²−b²、(a＋b)²＝a²＋2ab＋b²。"""
    return bool(re.search(r'[ab]²\s*[＝=]|[＝=]\s*a²', text))


assert has_formula('103 97 (a＋b)(a−b)＝a²−b²'), '回歸：第 3 次複審 thinking.png 的平方差公式'
assert not has_formula('a(b＋c)＝ab＋ac a(b−c)＝ab−ac（公式，沒有數字）'), '分配律（七年級先備）不算'


# L9（第 1、2 次複審）：課本公式框（formula-*）就是本堂的結論。整份課程（含自評頁的圖）一開課就送到學生端，
# 放在任何一頁都會比預測頁早，所以課程不放公式框截圖（學生翻課本看）。
for l in LESSONS:
    for s in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
        for fg in s.get('figures', []):
            nm = fg['src'].split('/')[-1][:-4]
            if nm.startswith('formula-'):
                fail(f'L9 {l}:{s["id"]}（{s.get("phase")}）放了公式框截圖 {fg["src"]}：整份課程一開課就送到學生端，會早於預測頁')
            # 第 3 次複審：題目截圖裡也可能印了本單元的平方公式（p.17 Thinking 的題幹印了 (a＋b)(a−b)＝a²−b²）
            elif has_formula(CROP_TEXT.get(nm, '')):
                fail(f'L9 {l}:{s["id"]} 的截圖 {nm} 印了乘法公式（{CROP_TEXT[nm][:30]}…），整份課程一開課就送出')

# ───────── 回家作業 H1 ─────────
items = []
RAW_ANS = {}
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            ans = re.findall(r'-?\d+(?:\.\d+)?(?:\\dfrac\{\d+\}\{\d+\})?', v['answer'].split('=')[-1].split('，')[-1])
            av = None
            if ans:
                m = re.fullmatch(r'(-?\d+)\\dfrac\{(\d+)\}\{(\d+)\}', ans[-1])
                av = Rational(int(m.group(1))) + Rational(int(m.group(2)), int(m.group(3))) if m else Rational(ans[-1])
            items.append((f'{l}:{s["id"]}#{k}', v['stem'], primary(v['stem']), av))
            RAW_ANS[f'{l}:{s["id"]}#{k}'] = v['answer']
# H2（第 2 次複審新增）：作業不可重出課堂上已公布解法的題目（IRS 題目與小題、選項、視覺化每一行、解析每一句）。
# 比對主算式的數字結構與「要算的平方」。例：a-faded 公布 104×105 的完整計算，作業 a:q7 又出 104×105；
# c-mix 公布 105²＝100²＋100×5＋5² 不成立，作業 c:q9 又要判斷同一式。
def pub_pieces():
    out = []
    for l in LESSONS:
        for s in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
            a = s.get('activity') or {}
            texts = [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])], *a.get('options', [])]
            texts += [sh['text'] for sh in (s.get('interactive') or {}).get('shapes', []) if sh.get('type') == 'text']
            texts += re.split(r'[。；]', a.get('explanation', ''))
            # 題目的數字只印在課本截圖上（例：p.18 隨堂的藍色邊框 47、43）：用人工登記的截圖文字
            texts += [CROP_TEXT[f['src'].split('/')[-1][:-4]] for f in s.get('figures', [])]
            out += [(f'{l}:{s["id"]}', t) for t in texts if t]
    return out


PUB = [(w, primary(t), targets(t)) for w, t in pub_pieces()]
assert any(p == frozenset({'104', '105'}) for _, p, _ in PUB), '回歸：a-faded 的 104×105 要登記'
assert any(p == frozenset({'105', '100', '5'}) for _, p, _ in PUB), '回歸：c-mix 的 105²＝100²＋100×5＋5² 要登記'
def specific(sig):
    """數字結構要有辨識度：至少一個不是整十的兩位數以上、或小數、分數（{3, 5, 2}、{50, 2} 這種小數字組合太常見，不算重出）。"""
    return any('.' in n or '/' in n or (int(n) >= 10 and int(n) % 10) for n in sig)


def expansion(text):
    """題目裡 (A±B)² 的 A、B 與正負號：「(1000+5)^2」→ ('1000', '+', '5')（第 3 次複審：課堂公布了它的完整展開式）。"""
    t = re.sub(r'\\left|\\right', '', text or '')
    return set(re.findall(r'\((\d+(?:\.\d+)?)([+-])(\d+(?:\.\d+)?)\)\^\{?2\}?', t))


def combined(text):
    """a²±2ab＋b² 合成後的底數（第 3 次複審：194²＋2×194×6＋6² 合成 200²，和課堂公布的 196²＋2×196×4＋4²＝200² 是同一個結果）。"""
    t = re.sub(r'\\left|\\right|\(|\)', '', text or '')
    out = set()
    for a, sg, a2, b, b2 in re.findall(r'(\d+(?:\.\d+)?)\^2([+-])2\\times(\d+(?:\.\d+)?)\\times(\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)\^2', t):
        if a == a2 and b == b2:
            v = Rational(a) + Rational(b) if sg == '+' else Rational(a) - Rational(b)
            out.add(str(v))
    return out


assert expansion(r'把 $(1000+5)^2$ 寫成 $a^2+2ab+b^2$') == {('1000', '+', '5')}, '回歸：第 3 次複審 b:q3 的 (1000+5)²'
assert combined(r'$194^2+2\times194\times6+6^2$') == {'200'} and combined(r'$(9.7)^2+2\times9.7\times0.3+(0.3)^2$') == {'10'}, '回歸：合成底數'
PUB_EXP = {}
PUB_COMB = {}
for w, t in pub_pieces():
    for e in expansion(t):
        PUB_EXP.setdefault(e, w)
    for c in combined(t):
        PUB_COMB.setdefault(c, w)
assert ('1000', '+', '5') in PUB_EXP, '回歸：c-mix 公布的 (1000+5)² 展開式要登記'
assert '200' in PUB_COMB, '回歸：b-ex2b 公布的 196²＋2×196×4＋4²＝200² 要登記'
for k, stem, sig, v in items:
    for w, p, tg in PUB:
        if (len(sig) >= 2 and sig == p and specific(sig)) or (targets(stem) & tg):
            fail(f'H2 回家作業 {k}「{stem[:40]}」重出課堂已公布的 {w}')
            break
    for e in expansion(stem):
        if e in PUB_EXP:
            fail(f'H2 回家作業 {k} 要展開的 ({e[0]}{e[1]}{e[2]})² 在 {PUB_EXP[e]} 已公布展開式')
    for c in combined(stem):
        if c in PUB_COMB:
            fail(f'H3 回家作業 {k} 合成 {c}² 和課堂已公布的 {PUB_COMB[c]} 相同')
# H3（第 4 次複審）：課堂某一頁同時寫出 n² 與它的值（例：c-error 把 40² 代成 1600），作業合成或要算的平方是同一個 n 也算沿用。
def sq_values(text):
    t = re.sub(r'\\left|\\right|\(|\)', '', text or '').replace('²', '^2')
    out = set()
    for n in set(re.findall(r'(?<![\d.])(\d+(?:\.\d+)?)\^\{?2\}?', t)):
        v = Rational(n) ** 2
        if v > 1 and any(re.search(f, t) for f in forms(v)):  # 第 5 次複審：小的平方值（36＝6²）也算
            out.add(str(Rational(n)))
    return out


assert '40' in sq_values('② $=40^2-2\\times40\\times1-1^2$\n③ $=1600-80-1$'), '回歸：第 4 次複審 c-error 公布 40²＝1600'
PUB_SQ = {}
for l in LESSONS:
    for s in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
        a = s.get('activity') or {}
        whole = '\n'.join([a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])], *a.get('options', []), a.get('explanation', ''),
                           *[sh['text'] for sh in (s.get('interactive') or {}).get('shapes', []) if sh.get('type') == 'text']])
        for n in sq_values(whole):
            PUB_SQ.setdefault(n, f'{l}:{s["id"]}')
for k, stem, sig, v in items:
    for n in sorted(combined(stem) & set(PUB_SQ)):
        fail(f'H3 回家作業 {k} 合成 {n}²，它的值在 {PUB_SQ[n]} 已公布')
# H3：同一份作業的兩題不能合成同一個底數（第 3 次複審：98²＋…、48.7²＋… 都合成 100²，作答後可沿用）
for (ka, sa, _, _), (kb, sb, _, _) in combinations(items, 2):
    cm = combined(sa) & combined(sb)
    if cm:
        fail(f'H3 回家作業 {ka} 和 {kb} 合成同一個底數 {sorted(cm)}')
pairs = 0
for (ka, sa, pa, va), (kb, sb, pb, vb) in combinations(items, 2):
    if len(pa) >= 2 and pa == pb:
        pairs += 1
        fail(f'H1 回家作業 {ka} 和 {kb} 的主算式數字結構相同 {sorted(pa)}')
    for (k1, v1), (k2, s2) in (((ka, va), (kb, sb)), ((kb, vb), (ka, sa))):
        if v1 is not None and distinctive(v1) and leaks(s2, v1, frozenset()):
            pairs += 1
            fail(f'H1 回家作業 {k1} 的答案 {v1} 出現在 {k2} 的題幹')
    # 第 1 次審核：「計算 96²」和「判斷 96²＝100²−2×100×4＋4²」互給展開式（數字集合不同，要另外比要算的平方）
    common = targets(sa) & targets(sb)
    if common:
        pairs += 1
        fail(f'H1 回家作業 {ka} 和 {kb} 要算同一個平方 {sorted(common)}')
# H4（第 4 次複審）：同一題型的兩個變式，答案的值不能相同（C 作業 q10 的 (100,3) 與 (300,1) 都是 4ab＝1200；
# 平台會把錯題紀錄的變式和新抽的變式排進同一張卷，答案相同就等於互給）。不同題型的答案相同不算（各自要算的式子不同）。
for (ka, sa, pa, va), (kb, sb, pb, vb) in combinations(items, 2):
    numeric = all(re.fullmatch(r'\$?-?[\d.]+\$?。?', RAW_ANS[k].split('=')[-1].strip()) for k in (ka, kb))
    if numeric and ka.split('#')[0] == kb.split('#')[0] and va is not None and va == vb and abs(va) > 1:
        fail(f'H4 回家作業 {ka} 和 {kb} 是同一題型，答案都是 {va}')
assert targets(r'利用差的平方公式計算 $96^2$，寫出過程。') & targets(r'判斷 $96^2=100^2-2\times100\times4+4^2$ 是否成立？'), '回歸：96² 的配對（第 1 次審核實抽到）'
# L11（第 5 次複審）：課堂 IRS 公布的半差平方 b²（例：d-derive 的 6²＝36），後面的魔王戰與作業若用同一個半差，
# 答案就是同一個 b²：照填就拿分。比對方式：題目裡有兩個數 m＋b、m−b（相差 2b），答案正好是 b²，而 b² 是課堂公布過的 IRS 答案。
def half_diff_sq(stem):
    ns = sorted({Rational(n) for n in re.findall(r'(?<![\d.])\d+(?:\.\d+)?', re.sub(r'\^\{?2\}?', ' ', stem or ''))})
    # 只算中點 m 也寫在題目裡的一對（正方形邊長 m，長方形 m＋b、m−b）
    return {((x - y) / 2) ** 2 for i, x in enumerate(ns) for y in ns[:i] if (x - y) > 0 and (x + y) / 2 in ns}


assert Rational(36) in half_diff_sq('如圖，甲是邊長 $50$ 的正方形，乙是長 $56$、寬 $44$ 的長方形。甲的面積比乙大多少？'), '回歸：第 5 次複審魔王戰 q4-4 的 6²'
assert Rational(4) not in half_diff_sq(r'若 $296^2=300^2-2\times300\times x+4^2$，則 $x$ 是多少？'), '回歸：沒有中點的數對不算'
PUB_IRS = {}
for l in LESSONS:
    for s in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
        for what, v, _ in asked(s):
            if abs(v) > 1:
                PUB_IRS.setdefault(v, f'{l}:{s["id"]} {what}')
later = []
raid = json.loads((ROOT / 'content/raids/g8-1-1d.json').read_text(encoding='utf8'))
for pool, its in raid['pools'].items():
    for it in its:
        o = str((it.get('options') or [''])[it['answer']] if isinstance(it.get('answer'), int) and it.get('options') else '').strip('$')
        if re.fullmatch(r'-?\d+(\.\d+)?', o):
            later.append((f'魔王戰 {it["id"]}', it['stem'], Rational(o)))
later += [(f'回家作業 {k}', stem, v) for k, stem, _, v in items if v is not None]
for k, stem, v in later:
    if v in PUB_IRS and v in half_diff_sq(stem):
        fail(f'L11 {k} 的答案 {v} 是同一個半差的平方，課堂 {PUB_IRS[v]} 已公布')


# H5（第 5 次複審）：同一堂作業不同題型的兩題，一題的計分答案不能是另一題解法裡的子答案或最後答案
# （B 作業 q5 中間項 2×40×7＝560 與 q6 的答案 560；q6、q9 都得 3600）。平台同卷會抽到，做完一題就能填另一題。
def sub_values(ans, stem=''):
    """解法裡算出來的值：答案裡出現、但題目沒有給的數（題目給的底數不算）。"""
    nums_ = lambda t: {Rational(n) for n in re.findall(r'(?<![\d.])\d+(?:\.\d+)?', re.sub(r'\^\{?2\}?', ' ', t or ''))}
    return nums_(ans) - nums_(stem)


for (ka, sa, pa, va), (kb, sb, pb, vb) in combinations(items, 2):
    if ka.split(':')[0] != kb.split(':')[0] or ka.split('#')[0] == kb.split('#')[0]:
        continue
    for (k1, v1), (k2, a2, s2) in (((ka, va), (kb, RAW_ANS[kb], sb)), ((kb, vb), (ka, RAW_ANS[ka], sa))):
        if v1 is not None and abs(v1) >= 100 and v1 in sub_values(a2, s2):
            fail(f'H5 回家作業 {k1} 的答案 {v1} 也是 {k2} 解法裡算出的值')
assert Rational(560) in sub_values('中間項 $560$，$47^2=2209$', '把 $47^2$ 寫成 $(40+7)^2$'), '回歸：第 5 次複審 B 作業 q5 的中間項 560'
assert Rational(300) not in sub_values(r'$300^2+2\times300\times4+4^2=92416$', '把 $(300+4)^2$ 寫成'), '回歸：題目給的底數不算算出的值'


keymap = {}
for k, stem, sig, v in items:
    keys = [f'sig:{",".join(sorted(sig))}'] if len(sig) >= 2 else []
    keys += [f'sig:sq{b}' for b in targets(stem)] + [f'sig:comb{c}' for c in combined(stem)]
    keys += [f'num:{n}' for n in nums(stem)]
    if v is not None and distinctive(v):
        keys.append(f'ans:{v}')
    keymap[k] = keys
with tempfile.TemporaryDirectory() as td:
    kp = Path(td) / 'hwkeys.json'
    kp.write_text(json.dumps(keymap, ensure_ascii=False), encoding='utf8')
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-1-1-hwsample.mjs'), '2000', str(kp)], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip())
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷互給答案（見上）' + res.stderr.strip()[:300])

if '--dump' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--dump') + 1])
    out.write_text('\n'.join(dump), encoding='utf8')
    print(f'學生視角的每頁文字 → {out}')
print(f"{'✓' if not bad else '✗'} 1-1 洩答檢查：{bad} 筆（課堂 L1、L3～L11、作業 H1（含同一個平方）、H2（課堂已公布，含展開式）、H3（合成底數、已公布的平方值）、H4（同題型同答案）、H5（跨題型子答案）、平台抽卷；例外 {len(ALLOW)} 筆有理由；截圖 {len(used_figs)} 張已人工檢查）")
sys.exit(1 if bad else 0)
