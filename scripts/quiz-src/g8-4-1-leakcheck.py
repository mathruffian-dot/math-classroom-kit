"""4-1 學生視角的洩答檢查（只讀檔，不寫入課程；2026-11-26 Codex 複審後新增）。

用法：python -X utf8 scripts/quiz-src/g8-4-1-leakcheck.py [--dump 輸出檔]

一、課堂（模擬未公布狀態送給學生的資料，照 worker/app.ts 的 sessionView、hideKeys、lockSteps）：
   - 拿掉 notes；有 IRS 的頁拿掉 correct、explanation、answer、check、tolerance、practice，
     小題只留 prompt，規準拿掉 reference、graderNotes；
   - 有 steps 又有 IRS 的視覺化只留第 0 步的圖形（step 未設或為 0）與第 1 句說明；
   - 暖身頁（content/warmups）照建置順序排在最前面。
   學生看得到的文字：eyebrow、title、body、bullets、source、截圖 alt、IRS 題目／選項／小題、成功標準（criteria 的 label 與等級描述）、
   視覺化的文字（含所有 show 條件的圖形：學生可以拖滑桿）、步驟說明、圖說、讀數標籤。--dump 會把每一頁列出來供人工檢查。
   規則：
   L1 一頁 IRS 問的方程式（這一頁學生看得到的題目文字＋視覺化，不含「示範」行）不能出現在同一堂其他頁學生看得到的文字。
   L2 一頁 IRS 問的方程式的全部解，不能以「x＝r」的形式出現在同一堂其他頁（重根要同時出現「重根」）。
   L3 單選題（有正解的）的正解選項文字與 FORBID 列的關鍵詞，不能出現在同一堂任何一頁學生看得到的文字（該題自己的選項除外）。
   例外列在 ALLOW，每一筆寫理由。截圖的影像內容讀不到：每張截圖都人工看過，結果寫在 FIGURES。
二、回家作業（同一節四堂的題庫，平台可以整節派題）：
   H1 任兩題（不同題型，或同一題型的不同變式）的題幹，不能出現同一個一元二次方程式
      （含參數題代入題幹給的 x 值還原，例如「x＝5 與 x＝−1 是 x²＋mx＋n＝0 的兩解」＝x²−4x−5＝0）。
   另外用平台的抽題函式 pickItems 實際抽卷：scripts/lessons-src/g8-4-1-hwsample.mjs（這支腳本會呼叫它，2000 張）。
"""
import importlib.util
import json
import re
import re
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g841eqs', HERE / 'g8-4-1-eqs.py')
EQ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(EQ)
eqs, roots_of, x = EQ.eqs, EQ.roots_of, EQ.x
LESSONS = ['g8-4-1a', 'g8-4-1b', 'g8-4-1c', 'g8-4-1d']

# 截圖人工檢查（2026-11-26 逐張開圖看過）：檔名 → 圖上印了什麼答案或解法
FIGURES = {
    'garden': '列式 x(x＋5)＝84 與整理成 x²＋5x−84＝0（課本內文）；沒有寫寬是 7',
    'def': '定義框，沒有題目答案',
    'def-practice': '隨堂 1、2 題目，沒有答案',
    'sub-table': 'x²−3x＋2＝0 的代入表（課本內文），本單元沒有 IRS 問這一式',
    'sol-practice': '隨堂題目，沒有答案',
    'ex1': '例 1 題目框，不含解',
    'ex1-practice': '隨堂題目',
    'zero-product': 'A×B＝0 的性質與 (x−1)(x−2)＝0 的解（課本內文）；b-predict 問的就是這個性質，見 ALLOW',
    'zero-general': '(ax＋b)(cx＋d)＝0 的一般解（課本內文）',
    'zp-practice': '隨堂題目',
    'ex2': '例 2 題目框', 'ex2-practice': '隨堂題目', 'no-const': '「缺常數項必有一解為 0」的結論（課本內文）',
    'ex3': '例 3 題目框', 'thinking': 'Thinking 題目，寫出 x＝2/5（例 3 的 IRS 已改問同型換數字題）', 'ex3-practice': '隨堂題目',
    'ex4': '例 4 題目框', 'ex4-practice': '隨堂題目', 'ex5': '例 5 題目框', 'ex5-practice': '隨堂題目',
    'ex6': '例 6 前的說明句與題目框', 'ex6-practice': '隨堂題目', 'ex7': '例 7 題目框', 'ex7-practice': '隨堂題目',
    'sub-intro': '補給站的引言與題目，沒有解',
    'self1': '自我評量第 1 題題目（不含 ○╳）', 'self2-34': '題目', 'self2-56': '題目', 'self2-78': '題目', 'self3': '題目',
    # 已撤下並移出 public/（第 10 次複審：部署時整個資料夾都會上傳，學生用網址就拿得到）：summary-12（a-table 的兩根、a-define 的係數）、
    # double-root（例 4(2) 的重根）、sub-board（補給站的完整解）、summary-3（零乘積的理由，c-exit zero 的答案）、self2-12（沒有頁使用）。L6 確保資料夾裡不再有沒被引用的檔。
}
# 單選題的正解關鍵詞（L3）：頁 id → 不能在同一堂其他頁出現的詞
FORBID = {
    'a-predict': ['寬是 7', '寬 7'],
    'c-predict': ['重根', '1 個', '一個不同的解'],
    'd-predict': ['不變', '不會改變'],
    'b-think': ['不能同除', '可能是 0'],
}
# 例外：(堂, 問的頁, 出現的頁, 規則) → 理由
ALLOW = {
    ('g8-4-1a', 'a-rect', 'a-predict', 'L1'): '預測頁與操作頁是同一個情境，都沒有寫出寬',
    ('g8-4-1a', 'a-rect', 'a-define', 'L1'): '操作頁之後才把 x(x＋5)＝84 整理成標準式，沒有寫出寬',
    ('g8-4-1a', 'a-predict', 'a-rect', 'L1'): '同上',
    ('g8-4-1d', 'd-predict', 'd-ex6', 'L4'): '預測頁的題目就是例 6(1)，公布後的解析只說解不變、不寫出同乘後的式子與解；備註要求口頭報票',
    ('g8-4-1c', 'c-predict', 'c-ex4', 'L4'): '預測頁公布後只有題目與「只有 1 個不同的解」，解析不寫出根；備註要求口頭報票、不按公布',
    ('g8-4-1a', 'a-rect', 'lesson-meta', 'L1'): '課程說明寫「從長方形菜園列出 x(x＋5)＝84」，沒有寫出寬',
    ('g8-4-1a', 'a-predict', 'a-define', 'L1'): '同上',
    ('g8-4-1a', 'a-define', 'a-predict', 'L1'): '同上（a-define 的 IRS 問的是另外兩式，x(x＋5)＝84 只是講解）',
    ('g8-4-1a', 'a-define', 'a-rect', 'L1'): '同上',
    ('g8-4-1c', 'c-predict', 'c-ex4', 'L1'): '預測頁先猜 x²−6x＋9＝0 有幾個解，下一頁就是例 4(2)；例 4 頁公布前只看得到題目',
    ('g8-4-1c', 'c-ex4', 'c-predict', 'L1'): '同上（預測頁沒有寫出解：公布前沒有解析；公布後的解析也不寫出根或同乘後的式子，見 L4）',
    ('g8-4-1c', 'c-ex5', 'c-ex5b', 'L1'): '同一個例 5 的兩小題，兩頁公布前都只看得到題目',
    ('g8-4-1c', 'c-ex5b', 'c-ex5', 'L1'): '同上',
    ('g8-4-1d', 'd-predict', 'd-ex6', 'L1'): '預測頁先猜例 6(1) 同乘以 4 後解會不會變，下一頁就是例 6；例 6 頁公布前只看得到題目',
    ('g8-4-1d', 'd-ex6', 'd-predict', 'L1'): '同上（預測頁沒有寫出解：公布前沒有解析；公布後的解析也不寫出根或同乘後的式子，見 L4）',
    ('g8-4-1b', 'b-think', 'b-ex3', 'L1'): 'Thinking 討論的是例 3 本身；例 3 頁的 IRS 已改問同型換數字題，例 3 頁只顯示題目',
    ('g8-4-1c', 'c-predict', 'c-double', 'L3'): 'c-double 是教「重根」這個名詞的頁面（用另一式 (x＋2)²），預測→講解的設計本身',
    ('g8-4-1c', 'c-predict', 'c-exit', 'L3'): '出場券問「什麼情況會出現重根」，是講完之後的回顧',
    ('g8-4-1c', 'c-predict', 'c-reflect', 'L3'): '自評頁的描述，講完之後',
    ('g8-4-1d', 'd-predict', 'd-ex6', 'L3'): '',
}
ALLOW = {k: v for k, v in ALLOW.items() if v}


def figure_name(src):
    return src.split('/')[-1].rsplit('.', 1)[0]


def student_slide(s):
    """模擬未公布狀態（resultsVisible 為假或不在這一頁）送給學生的頁面。"""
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
    """老師在這一頁按「公布結果」後，學生收到的這一頁（sessionView 不再遮蔽：解析、答案、正解、check、全部步驟、規準參考解答）。"""
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), a.get('answer', '')]
    parts += [f"{it.get('prompt', '')} 答案 {it.get('answer', '')}" for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    return '\n'.join(str(p) for p in parts if p)


def asked_full(t):
    """這一頁 IRS 要學生算的內容：題目、小題，加上解析（說明這一題算的是什麼式子）；沒有寫出式子時用這一頁的原題。"""
    a = t.get('activity') or {}
    text = '\n'.join([a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])], a.get('explanation', '')])
    if not exprs(text):
        text += '\n' + visible(student_slide(t), include_options=False, skip_demo=True)
    return text


def exprs(t):
    """文字裡的方程式與二次式（等號任一邊是 x 的二次式就算），正規化後比對。"""
    out = set(eqs(t))
    for piece in EQ.pieces(t):
        for side in piece.split('='):
            e = EQ.parse(side)
            if e is not None and e.free_symbols == {x} and EQ.Poly(e, x).degree() == 2 and len(EQ.Poly(e, x).terms()) >= 2:  # 單項式（x²）不算
                out.add(EQ.norm(e))
    return out


VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '會漏', '不會', '漏掉', '一定', '不可能', '可能是']  # 「出錯的步驟」「是不是解」這類中性描述不算


def newly_published(s):
    """公布後才新增的文字：解析、答案、正解選項、規準參考解答（不含公布前就看得到的題目）。"""
    a = s.get('activity') or {}
    parts = [a.get('explanation', ''), a.get('answer', '')] + [str(it.get('answer', '')) for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    return '\n'.join(p for p in parts if p)


def roots_told(text, polys):
    """text 裡以數字寫出的、polys 的根（$3$、x＝3、−1/3 這類寫法）。"""
    t = EQ.clean(text).replace('$', ' ')
    nums = set()
    for m in re.findall(r'(?<![0-9a-z/.])-?\(?\(?-?\d+\)?(?:/\(?\d+\)?)?\)?(?![0-9/.])', t):
        try:
            nums.add(EQ.nsimplify(m.replace('(', '').replace(')', '')))
        except Exception:
            pass
    out = []
    for e in polys:
        for r in roots_of(e):
            if r in nums:
                out.append(r)
    return out


def xvals(t):
    return set(EQ.xvalues(t))


def has_irs(s):
    a = s.get('activity') or {}
    return a.get('type') in ('numeric', 'single', 'multiple', 'manipulate')


# ───────── 回歸案例（Codex 複審 2026-11-26 的課堂洩答，用當時的寫法重建）─────────
_old_c_predict = {'id': 'c-predict', 'source': '自編提問，預告課本 4-1 p.153 例 4(2) 與重根', 'body': 'x²−6x＋9＝0：一元二次方程式一定有兩個不同的解嗎？',
                  'activity': {'type': 'single', 'prompt': 'x²−6x＋9＝0 有幾個不同的解？', 'options': ['1 個', '2 個'], 'correct': [0]}}
assert any(w in visible(student_slide(_old_c_predict), include_options=False) for w in FORBID['c-predict']), '回歸：c-predict 來源欄寫「重根」沒有抓到'
_old_d_scale = {'id': 'd-scale', 'activity': {'type': 'manipulate', 'prompt': '拖拉 k'},
                'interactive': {'shapes': [{'type': 'text', 'text': '右邊：$0\\times{k}=0$，解不會改變'}]}}
assert any(w in visible(student_slide(_old_d_scale)) for w in FORBID['d-predict']), '回歸：d-scale 寫「解不會改變」沒有抓到'
_old_b_think = {'id': 'b-think', 'body': '小敏解 5x(3x＋1)＝2(3x＋1)，兩邊同除以 3x＋1，得 5x＝2，只解出 x＝2/5。', 'activity': {'type': 'single', 'prompt': '對嗎？', 'options': ['不對：會漏掉 x＝−1/3']}}
_old_b_ex3 = {'id': 'b-ex3', 'activity': {'type': 'numeric', 'prompt': '先自己算例 3', 'items': [{'prompt': '較小的解'}, {'prompt': '較大的解'}]},
              'interactive': {'steps': ['題目', '移項'], 'shapes': [{'type': 'text', 'text': '$5x(3x+1)=2(3x+1)$', 'step': 0}, {'type': 'text', 'text': '$(3x+1)(5x-2)=0$', 'step': 1}]}}
_asked = eqs(visible(student_slide(_old_b_ex3), include_options=False, skip_demo=True))
assert _asked & eqs(visible(_old_b_think)), '回歸：b 例 3 的原式出現在 Thinking 頁沒有抓到'
assert len(student_slide(_old_b_ex3)['interactive']['shapes']) == 1, '回歸：未公布時應該只留第 0 步'

_b9 = r'解一元二次方程式 $(x-6)(x+5)=-3(x+5)$。'
_c9 = r'寫出一個兩個解是 $x=3$ 和 $x=-5$ 的一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式（係數是整數）。'
assert eqs(_b9) & eqs(_c9), '回歸：c q9（給兩根）vs b q9-5 沒有抓到'
_d4 = r'若 $x=-3$ 為一元二次方程式 $2x^2+(2m-1)x-m=0$ 的一個解，求 $m$ 的值及此方程式的另外一個解。'
_c9b = r'寫出一個兩個解是 $x=\dfrac{1}{2}$ 和 $x=-3$ 的一元二次方程式，並整理成 $ax^2+bx+c=0$ 的形式（係數是整數）。'
assert eqs(_d4) & eqs(_c9b), '回歸：c q9（給兩根）vs d q4-2 沒有抓到'
_old_b_meta = {'id': 'lesson-meta', 'body': '用「如果 A×B＝0，則 A＝0 或 B＝0」的性質……', 'bullets': ['能說明「如果 A×B＝0，則 A＝0 或 B＝0」']}
assert any(w in visible(_old_b_meta) for w in ['至少', '或 B＝0']), '回歸：b 堂課程說明寫出零乘積性質沒有抓到'

_old_a_recall = {'id': 'a-recall', 'activity': {'type': 'numeric', 'prompt': '暖身', 'items': [{'prompt': r'$(x+2)(x-1)=x^2+\square x-2$，□ 是多少？', 'answer': '1'}],
                                            'explanation': r'(3) 一次項 $-x+2x=x$，□ 是 $1$。'}}
_a_model = {'id': 'a-model', 'activity': {'type': 'numeric', 'prompt': '列出方程式並整理成 $x^2+bx+c=0$', 'items': [{'prompt': '$b$'}],
                                          'explanation': r'$(x+2)(x-1)=18$，展開 $x^2+x-2=18$，移項 $x^2+x-20=0$'}}
assert exprs(published(_old_a_recall)) & exprs(asked_full(_a_model)), '回歸：a-recall 公布後給出 a-model 的 b 沒有抓到'
_old_c_predict2 = {'id': 'c-predict', 'activity': {'type': 'single', 'prompt': 'x²−6x＋9＝0 有幾個不同的解？', 'options': ['1 個'], 'correct': [0],
                                                   'explanation': r'$x^2-6x+9=(x-3)^2=0$，$x-3=0$ 或 $x-3=0$，兩個解都是 $3$'}}
_c_ex4 = {'id': 'c-ex4', 'activity': {'type': 'numeric', 'prompt': '先自己算例 4', 'items': [{'prompt': r'(2) $x^2-6x+9=0$ 的解'}]}}
assert exprs(published(_old_c_predict2)) & exprs(asked_full(_c_ex4)), '回歸：c-predict 公布後給出 c-ex4 的解沒有抓到'
_poly = exprs(published(_old_c_predict2)) & exprs(asked_full(_c_ex4))
assert roots_told(newly_published(_old_c_predict2), _poly), '回歸：c-predict 舊解析「兩個解都是 3」在例外下也要抓到'
_new_c = {'activity': {'explanation': '左邊可以寫成兩個相同的一次式相乘，所以兩個解相同，只有 $1$ 個不同的解，叫做重根。', 'correct': [0], 'options': ['1 個']}}
assert not roots_told(newly_published(_new_c), _poly), '回歸：c-predict 新解析不該被抓'
assert [w for w in VERDICT if w in '說出不能這樣做的原因，並用題目的例子說明'], '回歸：b-exit 舊成功標準要被抓到'

bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


dump = []
used_figs = set()
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    raw = lesson['slides']
    w = ROOT / 'content/warmups' / f'{l}.json'
    # 課程層級欄位（title、subject、description、objectives）一開課就隨課程送給學生：當成一頁一起檢查（第 2 次複審）
    meta = {'id': 'lesson-meta', 'title': lesson.get('title', ''), 'eyebrow': lesson.get('subject', ''),
            'body': lesson.get('description', ''), 'bullets': lesson.get('objectives', [])}
    raw = [meta] + (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + raw
    stu = [student_slide(s) for s in raw]
    for s in stu:
        for f in s.get('figures', []):
            nm = figure_name(f['src'])
            used_figs.add(nm)
            if nm not in FIGURES:
                fail(f'{l}:{s["id"]} 的截圖 {nm} 還沒有人工檢查紀錄（FIGURES）')
        dump.append(f'═══ {l}:{s["id"]}（{s.get("phase", "")}）\n{visible(s)}\n')
    # L1、L2
    for i, s in enumerate(stu):
        if not has_irs(s):
            continue
        # 問的方程式：IRS 題目與小題寫出的方程式；沒寫的話，就是這一頁看得到的原題（視覺化、內文，不含示範行）
        a_ = s.get('activity') or {}
        asked = eqs(' \n '.join([a_.get('prompt', ''), *[it['prompt'] for it in a_.get('items', [])]]))
        if not asked:  # 題目文字沒有寫方程式（例如「較小的解」）：問的是這一頁看得到的原題
            asked = eqs(visible(s, include_options=False, skip_demo=True))
        for j, t in enumerate(stu):
            if i == j:
                continue
            tv = visible(t)
            common = asked & eqs(tv)
            if common and (l, s['id'], t['id'], 'L1') not in ALLOW:
                fail(f'L1 {l}:{s["id"]} 問的 ${next(iter(common))}=0$ 出現在 {t["id"]}')
            xs = xvals(tv)
            for e in asked:
                rs = roots_of(e)
                if not rs or not set(rs) <= xs:
                    continue
                if len(rs) == 1 and '重根' not in tv:
                    continue
                if (l, s['id'], t['id'], 'L2') not in ALLOW:
                    fail(f'L2 {l}:{s["id"]} 問的 ${e}=0$ 的解 {rs} 寫在 {t["id"]}')
    # L3
    for i, s in enumerate(stu):
        a = raw[i].get('activity') or {}
        if not (a.get('correct') or a.get('items') or a.get('rubric') or a.get('answer')):
            continue  # 不計分的預測投票（第 10 次複審起 b-predict 不設正解）：沒有答案可洩
        words = list(FORBID.get(s['id'], []))
        if a.get('type') == 'single' and a.get('correct'):
            right = a['options'][a['correct'][0]]
            if len(right) >= 3 and '$' not in right:
                words.append(right)
        for j, t in enumerate(stu):
            text = visible(t, include_options=(i != j))
            for wd in words:
                if wd in text and (l, s['id'], t['id'], 'L3') not in ALLOW:
                    fail(f'L3 {l}:{s["id"]} 的正解關鍵詞「{wd}」出現在 {t["id"]}')

    # L4：某一頁「公布結果」後學生看得到的內容（解析、小題答案、正解、全部步驟、規準參考解答），
    # 不能給出「之後各頁」IRS 要算的式子（第 3 次複審）。比對單位是方程式與二次式（例如 (x＋2)(x−1) 展開的 x²＋x−2）。
    for i, s in enumerate(raw):
        if not (s.get('activity') or {}):
            continue
        pub = exprs(published(s))
        for j in range(i + 1, len(raw)):
            t = raw[j]
            if not has_irs(t):
                continue
            common = pub & exprs(asked_full(t))
            if common and (l, s['id'], t['id'], 'L4') not in ALLOW:
                fail(f'L4 {l}:{s["id"]} 公布後寫出 ${next(iter(common))}$，之後的 {t["id"]} 要算這一式')
            elif common:
                told = roots_told(newly_published(s), common)
                if told:
                    fail(f'L4 {l}:{s["id"]} 公布後新增的文字寫出 {t["id"]} 要算的根 {told}（例外只放行重述原式）')

    # L5：成功標準（criteria 的 label 與等級描述）在作答前就送給學生，不能寫出判斷結論（能／不能、對／錯、會／不會、漏掉……）
    for s in raw:
        for c in ((s.get('activity') or {}).get('rubric') or {}).get('criteria', []):
            for text in [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]:
                hit = [w for w in VERDICT if w in text]
                if hit:
                    fail(f'L5 {l}:{s["id"]} 的成功標準「{text}」含判斷結論「{hit[0]}」')

# L7（第 12 次複審）：前面各堂公布過的內容（解析、全部步驟、正解、參考解答）與截圖，不能先給出後面各堂 IRS 要算的式子的根。
# 同式比對用正規化（展開、移項、去掉非零倍數），所以 8x²−24x＋16＝0 和 x²−3x＋2＝0 算同一式。截圖讀不到，FIGURES 記錄裡寫到的式子一律當成已給出根。
def earlier_known(slide):
    text = published(slide)
    told_all = set()
    for f in slide.get('figures', []):
        told_all |= exprs(FIGURES.get(figure_name(f['src']), ''))
    return text, told_all


def l7(lessons_slides):
    out = []
    for k in range(1, len(lessons_slides)):
        lk, slides_k = lessons_slides[k]
        for t in slides_k:
            if not has_irs(t):
                continue
            ask = exprs(asked_full(t))
            if not ask:
                continue
            for j in range(k):
                lj, slides_j = lessons_slides[j]
                for s_ in slides_j:
                    text, fig_eqs = earlier_known(s_)
                    common = ask & exprs(text)
                    xs = xvals(text)
                    told = [e for e in common if roots_of(e) and set(roots_of(e)) <= xs]  # 這一式的根全部以 x＝r 寫在那一頁
                    if told or (ask & fig_eqs):
                        out.append((f'{lk}:{t["id"]}', f'{lj}:{s_["id"]}', sorted(map(str, common | (ask & fig_eqs)))))
    return out


_l7_b = ('g8-4-1b', [{'id': 'b-sol', 'activity': {'type': 'numeric', 'prompt': '解 $x^2=-2x$', 'explanation': '$x(x+2)=0$，$x=0$ 或 $x=-2$'}}])
_l7_d = ('g8-4-1d', [{'id': 'd-recall', 'activity': {'type': 'numeric', 'prompt': '暖身', 'items': [{'prompt': '$3x^2+6x=0$ 不為 0 的解'}]}}])
assert l7([_l7_b, _l7_d]), '回歸：d-recall 的 3x²＋6x＝0 在 b 堂已公布 −2 沒有抓到'

# L6：public/lesson-assets/g8-4-1/ 部署時整個上傳，學生用網址就拿得到（第 10 次複審）：資料夾裡每個檔都必須被課程引用
ASSET_DIR = ROOT / 'public/lesson-assets/g8-4-1'


def unreferenced_assets(files, texts):
    return sorted(f for f in files if not any(f'g8-4-1/{f}' in t for t in texts))


_ref_texts = [p.read_text(encoding='utf8') for d in ('lessons', 'warmups', 'quizzes', 'raids', 'homework') for p in (ROOT / 'content' / d).glob('g8-4-1*.json')]
assert unreferenced_assets(['ex1.png', 'summary-12.png'], ['"src": "g8-4-1/ex1.png"']) == ['summary-12.png'], '回歸：已撤下的 summary-12 截圖沒有抓到'
if ASSET_DIR.exists():
    for f in unreferenced_assets([p.name for p in ASSET_DIR.iterdir() if p.is_file()], _ref_texts):
        fail(f'L6 public/lesson-assets/g8-4-1/{f} 沒有任何頁引用，部署後學生仍能用網址取得：移出資料夾，並從 crop 腳本的 boxes 移除')
    for nm in FIGURES:
        if not (ASSET_DIR / f'{nm}.png').exists():
            fail(f'L6 FIGURES 記錄的 {nm} 不在資料夾裡（撤下後請一併刪除紀錄）')

_all_lessons = []
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    w = ROOT / 'content/warmups' / f'{l}.json'
    _all_lessons.append((l, (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + lesson['slides']))
for later, earlier, common in l7(_all_lessons):
    fail(f'L7 {later} 要算的 {common} 在前面的 {earlier} 已公布了根（或截圖印了這一式）')

# L8／H4（第 13 次複審）：學生先看到的東西 → 之後要計分的題目
#   來源：各堂課堂公布內容與截圖（L7 已處理課堂→後堂 IRS）、各堂課後檢核鎖定後回傳的正解與解析。
#   對象：後堂 IRS（L8：前堂課後檢核 → 後堂 IRS）、作業（H4：同堂與前堂的課堂公布內容／截圖、前堂課後檢核 → 作業）。
#   同式（正規化後）且來源已寫出全部根（x＝r），或對象要的就是整理後的方程式、而來源已印出這一式，就算洩答。
def quiz_sources(l):
    q = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    out = []
    for sl in q['slots']:
        for k, v in enumerate(sl['variants']):
            opts = v.get('options') or []
            right = opts[v['answer']] if isinstance(v.get('answer'), int) and opts else str(v.get('answer', ''))
            out.append((f'{l}:quiz-{sl["id"]}#{k}', '\n'.join([v.get('stem', ''), right, v.get('explanation', '')])))
    return out


def lesson_sources(l, slides):
    out = []
    for s_ in slides:
        text, fig = earlier_known(s_)
        out.append((f'{l}:{s_["id"]}', text, fig))
    return out


_EX_CACHE = {}


def _ex(text, full):
    k = (text, full)
    if k not in _EX_CACHE:
        _EX_CACHE[k] = ((set(eqs(text)) if full else exprs(text)), xvals(text))
    return _EX_CACHE[k]


def leak_from(ask, text, fig_eqs=frozenset(), wants_equation=False, full=False):
    """full＝True：只比完整的方程式（作業用；x(x＋5) 這類單邊的式子不算）。"""
    if not ask:
        return []
    src_eqs, xs = _ex(text, full)
    common = ask & src_eqs
    if common & set(fig_eqs) or ask & set(fig_eqs):
        return sorted(map(str, ask & (set(fig_eqs) | common)))
    if wants_equation and common:
        return sorted(map(str, common))
    return sorted(str(e) for e in common if roots_of(e) and set(roots_of(e)) <= xs)


# 回歸：b 課後檢核 q1 解出 (x＋3)(x−5)＝0 → c-ex5b；a 菜園截圖印出 x²＋5x−84＝0 → 作業 q2 整理式
assert leak_from(exprs(r'$(x+2)(x-4)=7$'), quiz_sources_reg := r'方程式 $(x+3)(x-5)=0$ 的解是？ $x=-3$ 或 $x=5$'), '回歸：前堂課後檢核給出後堂 IRS 的根沒有抓到'
assert leak_from(exprs(r'把 $x(x+5)=84$ 整理成 $x^2+5x-84=0$'), '', exprs('x²＋5x−84＝0'), True), '回歸：菜園截圖印出作業要的整理式沒有抓到'

_qsrc = {l: quiz_sources(l) for l in LESSONS}
_lsrc = {l: lesson_sources(l, sl) for l, sl in _all_lessons}
for k, (lk, slides_k) in enumerate(_all_lessons):
    for t in slides_k:
        if not has_irs(t):
            continue
        ask = exprs(asked_full(t))
        for lj in LESSONS[:k]:
            for sid, text in _qsrc[lj]:
                hit = leak_from(ask, text)
                if hit:
                    fail(f'L8 {lk}:{t["id"]} 要算的 {hit}，前堂課後檢核 {sid} 鎖定後已給出根')
for li, l in enumerate(LESSONS):
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for sl in hw['slots']:
        for k, v in enumerate(sl['variants']):
            ask = set(eqs(v['stem']))
            ans_eqs = set(eqs(v['answer']))
            wants_eq = bool(ans_eqs) and not xvals(v['answer'])  # 要學生列出或整理出方程式
            if wants_eq:
                ask = ans_eqs
            if not ask:
                continue
            key = f'{l}:{sl["id"]}#{k}'
            for lj in LESSONS[:li + 1]:
                for sid, text, fig in _lsrc[lj]:
                    hit = leak_from(ask, text, {e for e in fig if e in ask} if wants_eq else set(), wants_eq, True)
                    if hit:
                        fail(f'H4 回家作業 {key} 的 {hit}，課堂 {sid} 已公布（或截圖已印出）')
            for lj in LESSONS[:li + 1]:  # 第 14 次複審：同堂課後檢核也可能先鎖定公布，再派作業
                for sid, text in _qsrc[lj]:
                    hit = leak_from(ask, text, (), wants_eq, True)
                    if hit:
                        fail(f'H4 回家作業 {key} 的 {hit}，課後檢核 {sid} 已給出')

# L9（第 14 次複審建議）：同堂前頁公布過「某個一次因式＝0 的根」，後頁計分格又在題目印出同一因式、所求正是那個根
def linear_roots(text):
    out = set()
    for f in re.findall(r'\(([^()]*x[^()]*)\)', EQ.clean(text).replace('$', ' ')):
        e = EQ.parse(f)
        if e is not None and e.free_symbols == {x} and EQ.Poly(e, x).degree() == 1:
            out.add(EQ.solve(e, x)[0])
    return out


def l9(slides):
    out = []
    told = set()
    for s_ in slides:
        a = s_.get('activity') or {}
        if a.get('type') == 'numeric' and a.get('items'):
            facs = linear_roots(a.get('prompt', '') + '\n' + '\n'.join(it['prompt'] for it in a['items']))
            for it in a['items']:
                try:
                    v = EQ.nsimplify(str(it.get('answer', '')).replace('−', '-'))
                except Exception:
                    continue
                if v in facs and v in told:
                    out.append((s_['id'], v))
        told |= xvals(newly_published(s_))
    return out


assert l9([{'id': 'b-zp-practice', 'activity': {'type': 'numeric', 'items': [], 'explanation': r'$2x+5=0$，$x=-\dfrac{5}{2}$'}},
           {'id': 'b-ex3', 'activity': {'type': 'numeric', 'prompt': r'同型題：$3x(2x+5)=4(2x+5)$', 'items': [{'prompt': '較小的解', 'answer': '-5/2'}]}}]), '回歸：b-ex3 沿用前頁公布的 2x＋5 的根沒有抓到'
for l, sl in _all_lessons:
    for sid, v in l9(sl):
        fail(f'L9 {l}:{sid} 所求的 {v} 是題目印出的一次因式的根，同堂前頁已公布')

# H5（第 14 次複審建議）：作業詳解裡的每一個二次方程式，都要和題目的方程式同解（末答對、過程錯也要抓）
def h5(stem, solution):
    es = set(eqs(stem))
    if len(es) != 1:
        return []
    e0 = next(iter(es))
    return [str(e) for e in eqs(solution) if e != e0]


assert h5(r'解一元二次方程式 $(x+8)^2-3^2=0$。', r'平方差公式 $[(x+2)+1][(x+2)-1]=0$：'), '回歸：c q1 詳解沿用舊數字沒有抓到'
for l in LESSONS:
    for sl in json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))['slots']:
        for k, v in enumerate(sl['variants']):
            if not xvals(v['answer']):
                continue
            for e in h5(v['stem'], v['solution']):
                fail(f'H5 回家作業 {l}:{sl["id"]}#{k} 的詳解出現 ${e}=0$，和題目不同解')

# H1：回家作業（整節）
items = []
situational, no_eq = [], []
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            es = eqs(v['stem'])
            if not es and ('列出' in v['stem'] or '寫出一個' in v['stem']):
                es = eqs(v['answer'])  # 情境列式：題幹沒有方程式，學生要列出的方程式寫在答案
                situational.append(f'{l}:{s["id"]}#{k}')
            elif not es:
                no_eq.append(f'{l}:{s["id"]}#{k}')
            # 題幹寫了兩個以上的 x 值（例如給兩根要學生寫方程式），卻抽不出方程式：比對資料是空的，檢查器會漏抓（第 2 次複審）
            if len(set(EQ.xvalues(v['stem']))) >= 2 and not es:
                fail(f'H0 回家作業 {l}:{s["id"]}#{k} 題幹有兩個 x 值，卻抽不出方程式，無法比對')
            items.append((f'{l}:{s["id"]}#{k}', es))
print(f'回家作業比對資料：情境列式題 {len(situational)} 題（用答案的方程式比對）；題目本身沒有二次方程式 {len(no_eq)} 題（判斷敘述、求值、組合係數等，不需比對）')
# H2：題幹明給的根（兩個以上的 x 值，例如「兩個解是…」「若 x＝… 與 x＝… 是…的兩個解」「得 x＝… 或 x＝…」）
# 不能包含整節另一題的全部答案（例如重根、另一解）；同卷抽到就能從題幹挑出答案（第 10 次複審）
def given_roots(stem):
    vs = set(EQ.xvalues(stem))
    return vs if len(vs) >= 2 else set()


hw_items = []
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for sl in hw['slots']:
        for k, v in enumerate(sl['variants']):
            hw_items.append((f'{l}:{sl["id"]}#{k}', given_roots(v['stem']), set(EQ.xvalues(v['answer']))))
_old_q9 = ('c:q9#0', given_roots(r'寫出一個兩個解是 $x=3$ 和 $x=-8$ 的一元二次方程式'), set())
_q3 = ('c:q3#0', set(), set(EQ.xvalues(r'$x=3$（重根）')))
assert _q3[2] and _q3[2] <= _old_q9[1], '回歸：c q9 題幹給的根含 c q3 的重根沒有抓到'
for ka, ga, _ in hw_items:
    for kb, _, ab in hw_items:
        if ka != kb and ga and ab and ab <= ga:
            fail(f'H2 回家作業 {ka} 題幹給的根 {sorted(ga)} 含 {kb} 的全部答案 {sorted(ab)}')

# H2b（第 11 次複審應修，第 12 次擴大到整節）：作業題幹明給的根，不能和整節任一題求根題的任一個根重合（同卷先給出一個根）
def h2b(hw):
    out = []
    for ka, ga, _ in hw:
        for kb, _, ab in hw:
            if ka != kb and ga and len(ab) >= 2 and ga & ab:  # 第 12 次複審起擴大到整節（整節混抽也會同卷）
                out.append((ka, kb, sorted(ga & ab)))
    return out


assert h2b([('c:q9#0', {2, -8}, set()), ('c:q5#0', set(), {2, -3})]), '回歸：c q9 題幹給的根 2 是 c q5 的一根沒有抓到'
for ka, kb, common in h2b(hw_items):
    fail(f'H2b 回家作業 {ka} 題幹給的根含 {kb} 的根 {common}')

# H2c（第 13 次複審應修）：題幹只給一個根（例如「同除後只得到 x＝r」的錯誤作法），也不能是整節另一題求根題的根
def h2c(hw_stems):
    out = []
    for ka, st, _ in hw_stems:
        g = set(EQ.xvalues(st))
        if len(g) != 1 or not re.search(r'只得|得到', st):
            continue
        for kb, _, ab in hw_stems:
            if kb != ka and len(ab) >= 2 and g & ab:
                out.append((ka, kb, sorted(g & ab)))
    return out


assert h2c([('b:q7#2', r'小明解 $2x(x-3)=7(x-3)$ 時，等號兩邊同除以 $x-3$，只得到 $x=\dfrac{7}{2}$。', set()), ('b:q2#4', '', set(EQ.xvalues(r'$x=6$ 或 $x=\dfrac{7}{2}$')))]), '回歸：b q7 題幹只給的根 7/2 是 b q2 的一根沒有抓到'
_stems = []
for l in LESSONS:
    for sl in json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))['slots']:
        for k, v in enumerate(sl['variants']):
            _stems.append((f'{l}:{sl["id"]}#{k}', v['stem'], set(EQ.xvalues(v['answer']))))
for ka, kb, common in h2c(_stems):
    fail(f'H2c 回家作業 {ka} 題幹只給的根 {common} 是 {kb} 的根')

# H3（第 11 次複審）：前一堂的作業可能在下一堂上課前批回（含詳解），所以作業題幹的方程式不能是之後各堂 IRS 要算的方程式
irs_asked = {}
for li, l in enumerate(LESSONS):
    for s_ in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
        if not has_irs(s_):
            continue
        a_ = s_.get('activity') or {}
        ask = eqs(' \n '.join([a_.get('prompt', ''), *[it['prompt'] for it in a_.get('items', [])]])) or eqs(visible(student_slide(s_), include_options=False, skip_demo=True))
        irs_asked[(li, f'{l}:{s_["id"]}')] = ask


def h3(hw_eqs, asked):
    out = []
    for key, es in hw_eqs:
        li = LESSONS.index(key.split(':')[0])
        for (lj, sid), ask in asked.items():
            if lj > li and es & ask:
                out.append((key, sid, next(iter(es & ask))))
    return out


_c_q6 = ('g8-4-1c:q6#2', eqs(r'解一元二次方程式 $2x^2-x-6=0$。'))
assert h3([_c_q6], {(3, 'g8-4-1d:d-mix'): eqs(r'(1) $2x^2-x-6=0$ 的較小解')}), '回歸：c 作業 q6 第 3 題和 d-mix 第 1 格同式沒有抓到'
for key, sid, e in h3(items, irs_asked):
    fail(f'H3 回家作業 {key} 的 ${e}=0$ 是之後 {sid} 的 IRS 要算的式子（前一堂作業批回後就有詳解）')

hw_pairs = 0
for (ka, ea), (kb, eb) in combinations(items, 2):
    common = ea & eb
    if common:
        hw_pairs += 1
        fail(f'H1 回家作業 {ka} 和 {kb} 的題幹共用 ${next(iter(common))}=0$')
keymap = {k: [str(e) for e in es] for k, es in items}
with tempfile.TemporaryDirectory() as td:
    kp = Path(td) / 'hwkeys.json'
    kp.write_text(json.dumps(keymap, ensure_ascii=False), encoding='utf8')
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-4-1-hwsample.mjs'), '2000', str(kp)], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip())
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷互給答案（見上）' + res.stderr.strip()[:300])

if '--dump' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--dump') + 1])
    out.write_text('\n'.join(dump), encoding='utf8')
    print(f'學生視角的每頁文字 → {out}')
print(f"{'✓' if not bad else '✗'} 4-1 洩答檢查：{bad} 筆（課堂 L1～L9、作業 H0～H5、平台抽卷；例外 {len(ALLOW)} 筆有理由；截圖 {len(used_figs)} 張已人工檢查）")
sys.exit(1 if bad else 0)
