"""1-2 學生視角的洩答檢查與近重複檢查（只讀檔，不寫入課程）。

用法：python -X utf8 scripts/quiz-src/g8-1-2-leakcheck.py [--dump 輸出檔]
比對單位：多項式（展開後至少兩項；scripts/quiz-src/g8-1-2-polys.py 從 $…$ 與純文字的 2x²−3x＋1 寫法抽出）。
「IRS 問的式子」只取整個運算式（展開後＝要算的答案），「看得到的式子」另外包含每一個括號內的式子。

一、課堂（模擬未公布狀態送給學生的資料，照 worker/app.ts 的 sessionView、hideKeys、lockSteps）：
   - 拿掉 notes；有 IRS 的頁拿掉 correct、explanation、answer、check、tolerance、practice，小題只留 prompt，規準拿掉 reference、graderNotes；
   - 有 steps 又有 IRS 的視覺化只留第 0 步的圖形（step 未設或為 0）與第 1 句說明；沒有 steps 的視覺化（半完成範例）全部看得到；
   - 課程層級欄位（title、subject、description、objectives）當成一頁；暖身頁（content/warmups）排在最前面。
   L0 預測頁一律不設正解（只看分布）；暖身「哪一個不一樣」也不設正解。
   L1 一頁 IRS 問的式子（題目與小題寫出的運算式；沒寫的話，就是這一頁看得到的原題，不含「示範」行）不能出現在同一堂其他頁學生看得到的文字。
   L4 某一頁「公布結果」後學生看得到的內容（解析、小題答案、全部步驟、規準參考解答）不能給出「之後各頁」IRS 要算的式子。
   L5 成功標準（criteria 的 label 與等級描述）在作答前就送給學生，不能寫出判斷結論（能／不能、對／錯、會／不會、漏掉……）與算式。
   截圖的影像內容讀不到：每張截圖都人工看過，結果寫在 FIGURES。
   F0 public/lesson-assets/g8-1-2/ 的每一個檔、boxes.json 的每一項都必須被課程引用（沒被引用的截圖部署時也會上傳）。
二、課後檢核與魔王戰（Q）：
   Q1 每一題的題幹（整個運算式）與正確選項，不能是課堂頁面（含暖身、課程說明）公布後看得到的運算式或答案（同一節各堂都算：單元總測驗、魔王戰混抽）。
   Q2 同一堂課後檢核不同題位、以及四堂之間（單元總測驗混抽），題幹的運算式不能相同，一題的答案也不能出現在另一題的題幹。
   Q3 魔王戰新增的題目（不是課後檢核原題的），題幹的運算式不能和課後檢核任何一題相同。
三、回家作業（同一節四堂的題庫，平台可以整節派題）：
   H1 任兩題：一題題幹的多項式，不能出現在另一題的題幹或答案。
   H2 作業題幹的運算式不能是課堂頁面公布過的運算式或答案（例如自評 4 已在 d-inverse 公布完整解，就不放進作業）。
   另外用平台的抽題函式 pickItems 實際抽卷：scripts/lessons-src/g8-1-2-hwsample.mjs（這支腳本會呼叫它，每個範圍 2000 張）。
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g812polys', HERE / 'g8-1-2-polys.py')
PP = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PP)
polys = PP.polys
LESSONS = ['g8-1-2a', 'g8-1-2b', 'g8-1-2c', 'g8-1-2d']

# 截圖人工檢查（2026-11-26 逐張開圖看過，學用版課本，沒有紅字答案）：檔名 → 圖上印了什麼
FIGURES = {
    'tiles': 'x²、x、1 三種圖形與邊長，沒有題目',
    'tile-figs': '課本圖一、圖二的拼圖（只截圖形，不含面積算式）',
    'poly-def': '多項式的定義與例子（x−5＝x＋(−5)、1/(x＋2)、|3x＋1| 不是），a-define 的 IRS 用別的式子',
    'terms': '項與係數的說明，例子 6x²＋4x＋7、5x²−2x−4（課本內文），本單元沒有 IRS 問這兩式',
    'omit': '係數 0 與係數 1 省略的例子 2x²＋0x−3、4x²＋1x＋1（課本內文）',
    'terms-practice': '隨堂表格題目（空白）',
    'degree': '次數的說明，例子 4x³＋5x²＋2x＋1（課本內文）',
    'degree-practice': '隨堂 (A)～(F) 題目（空白）',
    'order': '降冪升冪的說明，例子 x³−5＋3x−4x² 與兩種排列（課本內文），本單元沒有 IRS 問這一式',
    'order-practice': '隨堂題目',
    'like-def': '同類項的說明與例子 3x²−2x＋5＋x²＋4x−6（課本內文）',
    'like-practice': '隨堂題目（空白方格）',
    'tiles-wall': '甲區、乙區的瓷磚與各區面積 2x²＋3x＋1、x²＋2x＋1；兩區合計的表格沒有截（b-tiles 問的是合計）',
    'add-rule': '加法的橫式、直式規則', 'missing-rule': '缺項補 0 的說明', 'sub-rule': '減法的橫式、直式規則',
    'ex1': '例 1 題目框', 'ex1-practice': '隨堂題目', 'ex2': '例 2 題目框', 'ex2-practice': '隨堂題目 (1)(2)',
    'ex3': '例 3 題目框', 'ex3-practice': '隨堂題目', 'ex4': '例 4 題目框', 'ex4-practice': '隨堂題目 (1)(2)',
    'ex5': '例 5 題目框 (1)(2)', 'ex5-practice1': '隨堂題目 (1)', 'ex5-practice2': '隨堂題目 (2)',
    'self3-1': '自我評量第 3 題 (1)（直式題目，空白；只截 (1)）', 'self4': '自我評量第 4 題題目', 'self5-1': '自我評量第 5 題 (1) 題目（只截 (1)）',
}
# 例外：(堂, 問的頁, 出現的頁, 規則) → 理由
ALLOW = {}
VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '會漏', '不會', '漏掉', '一定', '不可能', '可能是', '不是', '是解']


def figure_name(src):
    return src.split('/')[-1].rsplit('.', 1)[0]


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


def visible(s, include_options=True, skip_demo=False):
    parts = [s.get('eyebrow', ''), s.get('title', ''), s.get('body', ''), *s.get('bullets', []), s.get('source', '')]
    parts += [f.get('alt', '') for f in s.get('figures', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]
    if include_options:
        parts += a.get('options', [])
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]
    it = s.get('interactive') or {}
    texts = [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    texts += [r.get('label', '') for r in it.get('readouts', [])] + [p.get('label', '') for p in it.get('params', [])]
    if skip_demo:
        texts = [t for t in texts if '示範' not in t]
    parts += texts
    return '\n'.join(p for p in parts if p)


def published(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), str(a.get('answer', ''))]
    parts += [f"{it.get('prompt', '')} 答案 {it.get('answer', '')}" for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    return '\n'.join(str(p) for p in parts if p)


def has_irs(s):
    return (s.get('activity') or {}).get('type') in ('numeric', 'single', 'multiple', 'manipulate', 'canvas', 'short')


def asked_of(s_student):
    """這一頁 IRS 要學生算的式子：題目與小題寫出的整個運算式；沒寫的話，用這一頁看得到的原題（不含示範行）。"""
    a = s_student.get('activity') or {}
    q = polys('\n'.join([a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]), groups=False)
    if not q:
        q = polys(visible(s_student, include_options=False, skip_demo=True), groups=False)
    return q


# 課程產生器登記的「每一頁 IRS 問的運算式」（題目寫在截圖裡的頁，例如自我評量）：一併當成這一頁問的式子
_reg = json.loads((ROOT / 'scripts/lessons-src/g8-1-2-checks.json').read_text(encoding='utf8'))['asked']
REG = {(l, sid): {str(PP.expand(PP.sympify(e, locals={'x': PP.x}))) for e in lst} for l, m in _reg.items() for sid, lst in m.items()}


# ───────── 回歸案例：抓得到才算數 ─────────
_ex = {'id': 'c-ex1', 'activity': {'type': 'numeric', 'prompt': '先自己算例 1：$(x^2+6x+5)+(3x^2+2x+4)$', 'items': [{'prompt': '二次項係數'}]}}
_leak = {'id': 'c-x', 'body': '例 1 的答案是 4x²＋8x＋9。'}
assert asked_of(student_slide(_ex)) & polys(visible(_leak)), '回歸：例 1 的答案寫在別頁沒有抓到'
_leak2 = {'id': 'c-y', 'interactive': {'shapes': [{'type': 'text', 'text': '$=(x^2+3x^2)+(6x+2x)+(5+4)$'}]}}
assert asked_of(student_slide(_ex)) & polys(visible(_leak2)), '回歸：例 1 的中間步驟寫在別頁沒有抓到'
_locked = {'id': 'c-ex1', 'activity': {'type': 'numeric', 'prompt': 'x'}, 'interactive': {'steps': ['a', 'b'], 'shapes': [{'type': 'text', 'text': '$=4x^2+8x+9$', 'step': 1}]}}
assert not polys(visible(student_slide(_locked))), '回歸：公布前應只留第 0 步'
assert [w for w in VERDICT if w in '說出不能這樣做的原因'], '回歸：成功標準含判斷結論要抓到'

bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


dump = []
used_figs = set()
lesson_published_keys = {}  # 每堂公布後看得到的全部多項式（Q1 用）
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    raw = lesson['slides']
    w = ROOT / 'content/warmups' / f'{l}.json'
    meta = {'id': 'lesson-meta', 'title': lesson.get('title', ''), 'eyebrow': lesson.get('subject', ''), 'body': lesson.get('description', ''), 'bullets': lesson.get('objectives', [])}
    raw = [meta] + (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + raw
    stu = [student_slide(s) for s in raw]
    keys = set()
    for s in raw:
        keys |= polys(published(s), groups=False)  # 整個運算式與單獨寫出的多項式（不拆括號：只共用一個括號內的式子不算重出）
    lesson_published_keys[l] = keys
    for s, s0 in zip(stu, raw):
        for f in s.get('figures', []):
            nm = figure_name(f['src'])
            used_figs.add(nm)
            if nm not in FIGURES:
                fail(f'{l}:{s["id"]} 的截圖 {nm} 還沒有人工檢查紀錄（FIGURES）')
        dump.append(f'═══ {l}:{s["id"]}（{s.get("phase", "")}）\n{visible(s)}\n')
        a = s0.get('activity') or {}
        if ('預測' in (s0.get('phase') or '') or s0.get('id') == 'warmup') and a.get('type') == 'single' and a.get('correct'):
            fail(f'L0 {l}:{s0["id"]} 是預測／暖身頁，不能設正解')
    # L1
    for i, s in enumerate(stu):
        if not has_irs(s):
            continue
        asked = asked_of(s) | REG.get((l, s['id']), set())
        for j, t in enumerate(stu):
            if i == j:
                continue
            common = asked & polys(visible(t))
            if common and (l, s['id'], t['id'], 'L1') not in ALLOW:
                fail(f'L1 {l}:{s["id"]} 問的 {next(iter(common))} 出現在 {t["id"]}')
    # L4
    for i, s in enumerate(raw):
        if not s.get('activity'):
            continue
        pub = polys(published(s))
        for j in range(i + 1, len(raw)):
            if not has_irs(raw[j]):
                continue
            common = pub & (asked_of(stu[j]) | REG.get((l, raw[j]['id']), set()))
            if common and (l, s['id'], raw[j]['id'], 'L4') not in ALLOW:
                fail(f'L4 {l}:{s["id"]} 公布後寫出 {next(iter(common))}，之後的 {raw[j]["id"]} 要算這一式')
    # L5
    for s in raw:
        for c in ((s.get('activity') or {}).get('rubric') or {}).get('criteria', []):
            for text in [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]:
                hit = [wd for wd in VERDICT if wd in text]
                if hit:
                    fail(f'L5 {l}:{s["id"]} 的成功標準「{text}」含判斷結論「{hit[0]}」')
                if polys(text, monomials=True):
                    fail(f'L5 {l}:{s["id"]} 的成功標準「{text}」含算式')
# F0：public/lesson-assets/g8-1-2/ 裡每一個檔都必須被課程引用（沒被引用的截圖部署時一樣會上傳，學生用網址就拿得到），引用的檔也都要存在
ASSET_DIR = ROOT / 'public/lesson-assets/g8-1-2'


def asset_check(files, used):
    out = []
    for f in sorted(files):
        if f.rsplit('.', 1)[0] not in used:
            out.append(f'F0 public/lesson-assets/g8-1-2/{f} 沒有被任何頁引用（部署後學生用網址拿得到），請刪掉並移除 crop 設定')
    for u in sorted(used):
        if not any(f.rsplit('.', 1)[0] == u for f in files):
            out.append(f'F0 課程引用的截圖 {u} 不在 public/lesson-assets/g8-1-2/')
    return out


assert asset_check({'self1.png', 'ex1.png'}, {'ex1'}) and not asset_check({'ex1.png'}, {'ex1'}), '回歸：沒被引用的截圖要抓到'
for msg in asset_check({p_.name for p_ in ASSET_DIR.iterdir() if p_.is_file()}, used_figs):
    fail(msg)
boxes = json.loads((ROOT / 'scripts/textbook-crops/g8-1-2-boxes.json').read_text(encoding='utf8'))
for k in boxes:
    if k not in used_figs:
        fail(f'F0 scripts/textbook-crops/g8-1-2-boxes.json 的 {k} 沒有被課程引用，請移除')
unused = set(FIGURES) - used_figs
if unused:
    print(f'（FIGURES 裡沒有用到的截圖：{sorted(unused)}）')

# ───────── 二、課後檢核、魔王戰 ─────────
all_lesson_keys = set().union(*lesson_published_keys.values())
quiz_items = []
for l in LESSONS:
    q = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            quiz_items.append((f'{l}-{s["id"]}-{k}', l, s['id'], v))
raid = json.loads((ROOT / 'content/raids/g8-1-2d.json').read_text(encoding='utf8'))
raid_items = [(it['id'], kind, it) for kind, lst in raid['pools'].items() for it in lst]
quiz_ids = {qid for qid, *_ in quiz_items}


def stem_keys(v):
    return polys(v['stem'], groups=False)


def right_keys(v):
    return polys(v['options'][v.get('answer', 0)], groups=False)


for qid, l, sid, v in quiz_items:
    common = (stem_keys(v) | right_keys(v)) & all_lesson_keys
    if common:
        fail(f'Q1 課後檢核 {qid} 的題幹或正解 {next(iter(common))} 在課堂頁面出現過')
new_raid = [(rid, kind, it) for rid, kind, it in raid_items if rid not in quiz_ids]
for rid, kind, it in new_raid:
    common = (stem_keys(it) | right_keys(it)) & all_lesson_keys
    if common:
        fail(f'Q1 魔王戰 {rid} 的題幹或正解 {next(iter(common))} 在課堂頁面出現過')
# Q2：課後檢核（同堂不同題位、跨堂）
for (qa, la, sa, va), (qb, lb, sb, vb) in combinations(quiz_items, 2):
    if la == lb and sa == sb:
        continue
    sa_k, sb_k = polys(va['stem'], groups=False), polys(vb['stem'], groups=False)
    common = (sa_k & sb_k) | (sa_k & right_keys(vb)) | (sb_k & right_keys(va))
    if common:
        fail(f'Q2 課後檢核 {qa} 和 {qb} 共用 {next(iter(common))}')
# Q3：魔王戰新增題 vs 課後檢核
quiz_stem_keys = {qid: polys(v['stem'], groups=False) | right_keys(v) for qid, _, _, v in quiz_items}
for rid, kind, it in new_raid:
    mine = polys(it['stem'], groups=False)
    for qid, ks in quiz_stem_keys.items():
        if mine & ks:
            fail(f'Q3 魔王戰 {rid} 和課後檢核 {qid} 共用 {next(iter(mine & ks))}')

# ───────── 三、回家作業 ─────────
items = []
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            items.append((f'{l}:{s["id"]}#{k}', polys(v['stem']), polys(v['answer'])))
# H2：作業題幹的運算式（整個運算式）不能是課堂頁面公布過的運算式或答案（照抄已公布的解析就能交差）
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            common = polys(v['stem'], groups=False) & all_lesson_keys
            if common:
                fail(f'H2 回家作業 {l}:{s["id"]}#{k} 的題目 {next(iter(common))} 在課堂頁面公布過')
for (ka, sa, aa), (kb, sb, ab) in combinations(items, 2):
    common = (sa & (sb | ab)) | (sb & aa)
    if common:
        fail(f'H1 回家作業 {ka} 和 {kb} 共用 {next(iter(common))}')
keymap = {k: sorted(s | a) for k, s, a in items}
with tempfile.TemporaryDirectory() as td:
    kp = Path(td) / 'hwkeys.json'
    kp.write_text(json.dumps(keymap, ensure_ascii=False), encoding='utf8')
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-1-2-hwsample.mjs'), '2000', str(kp)], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip())
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷互給答案（見上）' + res.stderr.strip()[:300])

if '--dump' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--dump') + 1])
    out.write_text('\n'.join(dump), encoding='utf8')
    print(f'學生視角的每頁文字 → {out}')
print(f'比對資料：課堂公布後的多項式 {len(all_lesson_keys)} 個；課後檢核 {len(quiz_items)} 題、魔王戰新增 {len(new_raid)} 題、回家作業 {len(items)} 題')
print(f"{'✓' if not bad else '✗'} 1-2 洩答與近重複檢查：{bad} 筆（截圖 F0、課堂 L0／L1／L4／L5、課後檢核與魔王戰 Q1～Q3、作業 H1／H2、平台抽卷；例外 {len(ALLOW)} 筆；截圖 {len(used_figs)} 張已人工檢查）")
sys.exit(1 if bad else 0)
