r"""1-3 洩答自查（只讀檔）：用「未公布」的學生視角模擬平台送給學生的資料，逐頁檢查有沒有給出任何 IRS 的答案。

用法：python -X utf8 scripts/quiz-src/g8-1-3-leakcheck.py [--dump]   （先跑 npm run lessons：H 規則讀 content/homework.generated.json）

學生視角（照 worker/app.ts 的 sessionView／hideKeys／lockSteps）：刪掉 notes；activity 的 answer、correct、explanation、check、tolerance、practice、
items 的答案、rubric.reference／graderNotes 都不送；有 steps 又有 IRS 的視覺化只留 step 0 的圖形與第一句說明。
看得到的內容：標題、內文、條列、來源、截圖 alt＋截圖裡印出的式子（CROP_TEXT，人工看圖登記）、題目、選項、小題題目、成功標準、
視覺化第 0 步的文字（含滑桿拖得到的 show 條件文字）、說明、圖說；課程層級欄位（title、subject、description、objectives）當作一開課就看得到的一頁。
每一格 IRS 的「題目鍵」由 scripts/lessons-src/g8-1-3-checks.json 的驗算規格算出：
- coef：整個式子展開後的多項式 F（例如 (2x−1)(3x＋5) → 6x²＋7x−5）；
- divq／divr：除法 (被除式, 除式)，以及商式（兩項以上時）。
規則：
L1 一格 IRS 的題目鍵（F 或除法）出現在同一堂其他頁學生看得到的內容 → 洩漏（同一題的展開式或原題出現在別頁）。
L2 單選題的正解、操作題的答案（ANSWER_TEXT）出現在同一堂其他頁或課程說明 → 洩漏。
L3 課程說明（title、description、objectives）不能出現任何一格的題目鍵。
L4 第 i 頁「公布結果」後學生收到的內容（解析、小題答案、全部步驟、正解、規準參考解答），不能出現第 j＞i 頁 IRS 的題目鍵。
L5 半完成範例、錯誤分析：公布前看得到全部步驟（所有圖形都在 step 0），而且有一行留「?」。
L6 成功標準（criteria.levels）不含數字、算式。
H  回家作業：用平台 pickItems 實際抽卷（scripts/lessons-src/g8-1-3-hwsample.mjs），同一張卷任兩題不能共用題目鍵，
   也不能一題的答案（二次以上的多項式、除法的商式與餘式）是另一題題目裡的式子。
例外寫在 ALLOW，附理由。
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from sympy import Poly, cancel, div, expand, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g813polys', HERE / 'g8-1-3-polys.py')
PL = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PL)
x = PL.x
LESSONS = [f'g8-1-3{c}' for c in 'abcdef']
# 課本截圖裡印出的式子（人工看圖登記；題目框截圖只有題目，算進 alt 的題目文字）
CROP_TEXT = {
    'mono-rules': '$3\\cdot7x^4=21x^4$ $6x\\cdot3x=18x^2$ $2x\\cdot(-5x^2)=-10x^3$',
    'ex1': '$(3x)^2$ $2x\\cdot(3x+2)$ $(x+8)\\cdot(-3x)$',
    'ex1-practice': '$(-x)^2$ $6x\\cdot(7x+1)$ $(-5x+1)\\cdot4x$',
    'ex2': '$(2x-3)(5x+4)$', 'ex2-practice': '$(2x-1)(3x+5)$ $(x+2)(4x-3)$',
    'vertical-rule': '', 'ex3': '$(2x^2-3x+1)(3x+5)$ $(2x^2-5)(3x-6)$', 'ex3-practice': '$(x+2)(3x^2-2x+6)$ $(3x-1)(2x^2-4)$',
    'ex4': '$(x+4)^2$ $(3x-1)^2$ $(5x-7)(5x+7)$', 'formulas': '', 'ex4-practice': '$(6x+1)^2$ $(1-3x)^2$ $(2x+3)(2x-3)$',
    'ex5': '', 'ex5-practice': '', 'ex6': '$5x\\times(\\quad)=35x^2$ $5x\\times(\\quad)=7x^2$', 'ex6-practice': '$5x^2\\times(\\quad)=-15x^3$ $5x\\times(\\quad)=\\dfrac{5}{2}x^2$',
    'div-steps': '$(6x^2+8x-3)\\div(2x)$',
    'ex7': '$(9x^2-6x+5)\\div(3x)$', 'ex7-practice': '$(5x^2-4x+7)\\div x$ $(4x^2-6x)\\div(-2x)$',
    'ex8': '$(4x^2-2x+5)\\div(2x+1)$', 'ex8-practice': '$(6x^2-17x-7)\\div(3x-1)$ $(-4x^2+12x+1)\\div(-2x+1)$',
    'ex9': '$(3x^2+6x+1)\\div(3x+5)$', 'ex9-practice': '$(2x^2+2x+1)\\div(2x+3)$ $(x^2-12x+5)\\div(3x+9)$',
    'ex10': '$(4x^2+1)\\div(4x+3)$', 'ex10-practice': '$(3x^2-5)\\div(x+1)$ $(2x^2-1)\\div(2x+1)$',
    'relation': '$37=7\\times5+2$ $(x^2+3x+5)\\div(x+1)$ $x^2+3x+5=(x+1)(x+2)+3$',
    'ex11': '已知多項式 $A$ 除以 $2x-5$ 得商式 $3x+6$，餘式 $3$', 'ex11-practice': '已知多項式 $A$ 除以 $-3x+1$ 得商式 $x+5$，餘式 $2$',
    'ex12': '已知 $2x^2-7x-8$ 除以多項式 $A$ 得商式 $x-5$，餘式 $7$', 'ex12-practice': '已知 $-3x^2-x+5$ 除以多項式 $A$ 得商式 $x+4$，餘式 $-39$',
}
# 單選題正解、操作題答案的文字（L2）
ANSWER_TEXT = {
    'a-predict-q': ['24x^2', '24x²'], 'b-predict-q': ['4 項'], 'c-predict-q': ['6x^2\\div(2x)', '6x²÷(2x)'], 'e-predict-q': ['餘式 8', '餘式是 8', '餘式為 8', 'x^2+4', 'x²＋4'],
    'f-predict-q': ['x^2+x+1', 'x²＋x＋1'], 'a-tiles-q': ['8x^2', '8x²', '4x\\cdot2x', '2x\\cdot4x'], 'b-align-q': ['往左移一格', '往左一格'],
    'c-area-q': ['12x^2\\div(3x)', '12x²÷(3x)', '3x\\times4x', '另一邊是 4x'], 'd-tiles-q': ['x^2+7x+10', 'x²＋7x＋10', '長是 x＋5', '長是 $x+5$'],
    'e-frac-q': ['\\times\\dfrac{2}{3}', '\\times\\frac{2}{3}', '2x\\div(3x)'], 'f-identity-q': ['r=6', 'r＝6', '(x+1)(x+3)+6', 'x^2+4x+9='],
}
# 刻意的配對：(課程, 有 IRS 的頁, 出現的頁, 理由)
ALLOW = {
    ('g8-1-3a', 'a-ex1-practice', 'a-ex1-practice'): '同一頁',
    ('g8-1-3b', 'b-ex4', 'b-ex4-practice'): 'b-ex4-practice 的內文與截圖只寫課本隨堂 (2) 的題目 (1−3x)²（不寫結果），是課本關鍵提問的比較；這一頁的 IRS 不問它（換成 (2−5x)²），例 4(2) 公布後才有 (3x−1)² 的答案。',
    ('g8-1-3e', 'e-ex10-practice', 'e-ex9-practice'): '兩題都是課本隨堂原題，商式剛好都是 x−1/2；e-ex10-practice 第 3 格問的是 (2x²−1)÷(2x＋1) 的餘式，知道商式仍要乘回、相減才得到餘式，而且 e-ex9-practice 要公布後才寫出商式。',
    ('g8-1-3b', 'b-align-q', 'b-ex3'): 'b-ex3 的說明「往左一格」在公布後才看得到（第 2 步），公布前只有第 0 步。',
}
HIDE = ('answer', 'correct', 'explanation', 'check', 'tolerance', 'practice')


def student_view(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity')
    if a:
        for k_ in HIDE:
            a.pop(k_, None)
        if a.get('items'):
            a['items'] = [{'prompt': it['prompt']} for it in a['items']]
        if a.get('rubric'):
            a['rubric'].pop('reference', None)
            a['rubric'].pop('graderNotes', None)
    it = s.get('interactive')
    if it and it.get('steps') and a:
        it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
        it['steps'] = it['steps'][:1]
    return s


def shape_texts(it):
    out = []
    for sh in (it or {}).get('shapes', []):
        if sh.get('text'):
            out.append(sh['text'])
    return out


def visible(s):
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), *[it['prompt'] for it in a.get('items', [])]]
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [lv['description'] for lv in c['levels']]
    it = s.get('interactive') or {}
    parts += shape_texts(it) + it.get('steps', []) + [it.get('caption', '')]
    for f in s.get('figures', []):
        parts += [f['alt'], CROP_TEXT.get(f['src'].split('/')[-1].removesuffix('.png'), '')]
    return '\n'.join(p for p in parts if p)


def revealed(s):
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), a.get('answer', ''), *[it.get('answer', '') for it in a.get('items', [])]]
    if a.get('correct'):
        parts += [a['options'][i] for i in a['correct']]
    parts.append((a.get('rubric') or {}).get('reference', ''))
    it = s.get('interactive') or {}
    parts += shape_texts(it) + it.get('steps', [])
    return '\n'.join(p for p in parts if p)


def E(s):
    return sympify(s, locals={'x': x, 'Rational': __import__('sympy').Rational}, rational=True)


def cell_keys(spec):
    """一格 IRS 的題目鍵：('poly', F)（任何含 x 的多項式，單項式、一次式也算）、('div', n, d)、('poly', 商式)。
    2026-11-26 Codex 首輪後：一次式、單項式也當題目鍵（例如 (4x)² 的 16x²、商式 x−2）。"""
    ks = set()
    if spec['kind'] == 'coef':
        F = expand(cancel(E(spec['expr'])))
        if F.has(x) and not (len(Poly(F, x).terms()) == 1 and abs(Poly(F, x).LC()) == 1):
            ks.add(('poly', PL.key(F)))
    elif spec['kind'] in ('divq', 'divr'):
        n, d_ = E(spec['num']), E(spec['den'])
        ks.add(('div', PL.key(n), PL.key(d_)))
        q, r = div(Poly(n, x), Poly(d_, x), domain='QQ')
        if q.as_expr().has(x):
            ks.add(('poly', PL.key(q.as_expr())))
    return ks


def cell_value(spec):
    """一格的數值答案（L7）。"""
    return E(spec['answer'].replace('−', '-'))


NUM_TOKEN = r'(?<![0-9.x/^+−\-()²³]){v}(?![0-9.x/^()\-−])'


def own_text(s):
    """這一頁公布前學生看得到、但不是 IRS 題目本身的文字：標題、內文、條列、來源、截圖 alt、視覺化第 0 步的說明。"""
    v = student_view(s)
    parts = [v.get('title', ''), v.get('body', ''), v.get('source', ''), *v.get('bullets', [])]
    it = v.get('interactive') or {}
    parts += it.get('steps', []) + [it.get('caption', '')]
    parts += [f['alt'] for f in v.get('figures', [])]
    return chr(10).join(p for p in parts if p)


def page_keys(text):
    ks = {('poly', p) for p in PL.polys(text)}
    ks |= {('div', a, b) for a, b in PL.divs(text)}
    ks |= {('poly', a) for _, a in PL.rels(text)}
    return ks


def load(lid):
    les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
    w = ROOT / f'content/warmups/{lid}.json'
    slides = (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']
    return les, slides


def selftest():
    """回歸案例（自查時抓到並修掉的寫法，用當時的文字重建）：偵測函式必須抓得到。"""
    # f-ex12-practice 舊的示範題幹寫出 2x²＋7x＋1，正是 f-ex11-faded 要填的 A
    old_demo = '示範：$2x^2+7x+1$ 除以 A 得商式 $2x+1$，餘式 $-2$'
    assert cell_keys({'kind': 'coef', 'expr': '(x+4)*(2*x-1)+5', 'deg': 0}) & page_keys(old_demo), 'SELFTEST 1'
    # 作業整節混抽：c q2 舊題的答案 6x²＋x 是 e q6 的被除式
    a_ = dict(q=[], s=sorted(f'P:{p}' for p in PL.polys('$6x^2+x$')))
    b_ = dict(q=sorted(f'div:{k[1:]}' if k[0] == 'div' else f'P:{k[1]}' for k in PL.problem_keys('用直式求 $(6x^2+x)\\div(3x+2)$ 的商式和餘式。')), s=[])
    assert clash(a_, b_), 'SELFTEST 2'
    # 作業：同一個除法出現在兩個題位（d q4 與 f q5 的舊題）
    p1 = PL.problem_keys('用直式求 $(2x^2+5x-4)\\div(x+3)$ 的餘式。')
    p2 = PL.problem_keys('小華算出 $(2x^2+5x-4)\\div(x+3)$ 的商式是 $2x-1$、餘式是 $-1$。')
    assert p1 & p2, 'SELFTEST 3'
    # 預測題答案字樣（邊界：18x² 不能算成 8x²）
    pat = re.compile(r'(?<![0-9.])' + re.escape('8x^2'))
    assert not pat.search('$6x\\cdot3x=18x^2$') and pat.search('面積是 $8x^2$'), 'SELFTEST 4'
    # ── Codex 首輪（2026-11-26）的阻擋，用當時的寫法重建 ──
    # 5. b-ex4-faded 第 0 步寫出 16x²，回答 b-formula 的 (4x)²（單項式也要當題目鍵）
    assert cell_keys({'kind': 'coef', 'expr': '(4*x)**2', 'deg': 2}) & page_keys('$=(4x)^2-2\\cdot4x\\cdot3+3^2$ $=16x^2-\\ ?\\ x+9$'), 'SELFTEST 5'
    # 6. d-ex7 內文「注意最後剩下 5 時為什麼停」寫出同頁第 3 格的餘式（L7）
    assert re.search(NUM_TOKEN.format(v='5'), '先自己算例 7，再按「下一步」對照直式。注意最後剩下 5 時為什麼停。'), 'SELFTEST 6'
    assert not re.search(NUM_TOKEN.format(v='3'), '自編提取練習（複習 1-3(3) 乘除互逆）'), 'SELFTEST 6b：頁碼、節次不算'
    # 7. f-relation 題目先寫被除式 x²＋6x＋11，再問 (x＋2)(x＋4)＋3＝x²＋6x＋□（L8）
    old = '$(x^2+6x+11)\\div(x+2)$ 的商式是 $x+4$，餘式是 $3$。用乘法驗算：$(x+2)(x+4)+3=x^2+6x+\\square$'
    F = PL.key(expand(E('(x+2)*(x+4)+3')))
    n_same = sum(1 for f_ in PL.frags(old) for pc in [PL.clean(f_)] + PL.pieces(f_) if (lambda e: e is not None and PL.key(e) == F)(PL.parse(pc)))
    whole = sum(1 for f_ in PL.frags(old) if (lambda e: e is not None and PL.key(e) == F)(PL.parse(PL.clean(f_))))
    assert n_same - whole >= 2, 'SELFTEST 7'
    # 8. 一次式也是題目鍵：舊 e-ex10-faded (x²−5)÷(x−2) 的商式 x＋2 出現在 e-predict 的除式
    assert cell_keys({'kind': 'divq', 'num': 'x**2-5', 'den': 'x-2', 'deg': 0}) & page_keys('$(x^2+4)\\div(x+2)$ 的餘式是多少？'), 'SELFTEST 8'
    # 9. 複審：截圖資料夾裡沒被引用的檔（例如舊的 summary.png）要抓到
    assert unused_assets(['ex1.png', 'summary.png'], '"src": "g8-1-3/ex1.png"') == ['summary.png'], 'SELFTEST 9'
    # 10. 複審：同一題位的兩個變式也會同卷（c 作業 q6：15x⁴÷(−5x²) 印出的 −5x² 是 45x³÷(−9x) 的答案）
    a_ = dict(q=[], t=sorted(f'P:{p}' for p in PL.polys(r'計算 $(15x^4)\div(-5x^2)$。', with_terms=False)), s=[], lin=[])
    b_ = dict(q=[], t=[], s=sorted(f'P:{p}' for p in PL.polys('$-5x^2$', with_terms=False)), lin=[])
    assert clash(a_, b_), 'SELFTEST 10'
    # 11、12. 第 2 次複審：乘法題印出的已知因式就是別題的答案（同堂、跨堂各一組，用當時的題目重建）
    def tkeys(stem):
        return sorted(f'P:{p}' for p in PL.polys(stem) if Poly(E(p), x).degree() >= 2)
    assert clash(dict(q=[], t=tkeys(r'在空格中填入適當的單項式：$-3x^2\times(\quad)=24x^3$。'), s=[], lin=[]), dict(q=[], t=[], s=['P:-3*x**2'], lin=[])), 'SELFTEST 11'
    assert clash(dict(q=[], t=tkeys(r'計算 $5x^2\cdot(-4x)$。'), s=[], lin=[]), dict(q=[], t=[], s=['P:5*x**2'], lin=[])), 'SELFTEST 12'
    # 13. 第 3 次複審：「3x²×(　)＝−21x⁴」和「(21x⁴)÷(−3x²)」只差同時換號，是同一題
    assert PL.problem_keys(r'在空格中填入適當的單項式：$3x^2\times(\quad)=-21x^4$。') & PL.problem_keys(r'計算 $(21x^4)\div(-3x^2)$。'), 'SELFTEST 13'
    # 14. 第 3 次複審：被除式裡的一項 9x² 是另一題 (−3x)² 的完整答案
    assert clash(dict(q=[], t=tkeys(r'用直式求 $(9x^2+3x-5)\div(3x+2)$ 的商式和餘式。'), s=[], lin=[]), dict(q=[], t=[], s=['P:9*x**2'], lin=[])), 'SELFTEST 14'
    print('✓ 回歸案例 14 個都抓得到')


def main():
    selftest()
    dump = '--dump' in sys.argv
    checks = json.loads((ROOT / 'scripts/lessons-src/g8-1-3-checks.json').read_text(encoding='utf8'))
    by_act = {}
    for c in checks:
        by_act.setdefault(c['id'].split('#')[0], []).append(c)
    hits, notes_ = [], []
    for lid in LESSONS:
        les, slides = load(lid)
        views = {s['id']: visible(student_view(s)) for s in slides}
        views['〔課程說明〕'] = '\n'.join([les.get('title', ''), les.get('subject', ''), les.get('description', ''), *les.get('objectives', [])])
        vkeys = {sid: page_keys(t) for sid, t in views.items()}
        if dump:
            for sid, t in views.items():
                print(f'──── {lid} {sid}\n{t}\n')
        order = [s['id'] for s in slides]
        rev = {s['id']: page_keys(revealed(s)) for s in slides}
        for s in slides:
            a = s.get('activity') or {}
            cells = by_act.get(a.get('id'), [])
            ks = set().union(*[cell_keys(c) for c in cells]) if cells else set()
            for k in ks:
                for sid, vk in vkeys.items():
                    if sid == s['id'] or (lid, s['id'], sid) in ALLOW:
                        continue
                    if k in vk:
                        (hits).append(f'L1 {lid}：{s["id"]} 的題目 {k} 出現在 {sid}' + ('（L3 課程說明）' if sid == '〔課程說明〕' else ''))
                # L4：前面各頁公布後的內容
                i = order.index(s['id'])
                for prev in order[:i]:
                    if (lid, s['id'], prev) in ALLOW:
                        continue
                    if k in rev[prev]:
                        hits.append(f'L4 {lid}：{prev} 公布後的內容寫出 {s["id"]} 的題目 {k}')
            for t in ANSWER_TEXT.get(a.get('id'), []):
                pat = re.compile(r'(?<![0-9.])' + re.escape(t))
                for sid, text in views.items():
                    if sid == s['id'] or (lid, a.get('id'), sid) in ALLOW:
                        continue
                    if pat.search(text):
                        hits.append(f'L2 {lid}：{a["id"]} 的答案「{t}」出現在 {sid}')
                i = order.index(s['id'])
                for prev in order[:i]:
                    if pat.search(revealed(slides[order.index(prev)])):
                        hits.append(f'L4 {lid}：{prev} 公布後的內容有「{t}」（{a["id"]} 的答案）')
            # L7：本頁的數值答案（|值|≥2 或分數）寫在本頁的標題、內文、來源、截圖說明（例：「注意最後剩下 5 時」）
            own = own_text(s)
            for c in cells:
                v = cell_value(c)
                if v.is_integer and abs(v) < 2:
                    continue
                tok = str(v).replace('-', '[-−]')
                if re.search(NUM_TOKEN.format(v=tok), own):
                    hits.append(f'L7 {lid}：{c["id"]} 的答案 {c["answer"]} 寫在本頁的文字裡')
            # L8：一格的題目式子 F 在本格題目裡出現兩次以上（例：先寫被除式 x²＋6x＋11，再問 (x＋2)(x＋4)＋3＝x²＋6x＋□）
            for c in cells:
                if c['kind'] != 'coef':
                    continue
                F = PL.key(expand(cancel(E(c['expr']))))
                n_same = sum(1 for f in PL.frags(c.get('prompt', '')) for pc in [PL.clean(f)] + PL.pieces(f) if (lambda e: e is not None and PL.key(e) == F)(PL.parse(pc)))
                whole = sum(1 for f in PL.frags(c.get('prompt', '')) if (lambda e: e is not None and PL.key(e) == F)(PL.parse(PL.clean(f))))
                if n_same - whole >= 2:
                    hits.append(f'L8 {lid}：{c["id"]} 的題目裡另外寫出了要求的式子 {F}')
            if a.get('type') in ('single', 'manipulate') and a.get('id') not in ANSWER_TEXT and a.get('correct'):
                hits.append(f'L2 {lid}：{a["id"]} 有正解但沒有登記答案文字')
            if s['id'].endswith(('-faded', '-error')):
                it = s.get('interactive') or {}
                st = [sh for sh in it.get('shapes', []) if (sh.get('step') or 0) != 0]
                texts = [sh.get('text', '') for sh in it.get('shapes', [])]
                if st or not any(re.search('[?？]', t) for t in texts):
                    hits.append(f'L5 {lid}：{s["id"]} 公布前看不到全部步驟，或沒有留「?」')
            for c in (a.get('rubric') or {}).get('criteria', []):
                for lv in c['levels']:
                    if re.search(r'[0-9x²√＝=±]', lv['description']):
                        hits.append(f'L6 {lid}：{s["id"]} 的成功標準含算式：{lv["description"]}')
    hits += asset_check()
    hits += homework_check(notes_)
    for n in notes_:
        print('△', n)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 洩答自查：{len(hits)} 筆確定洩漏、{len(notes_)} 筆待人工確認")
    return hits


# ───────── 截圖資料夾：每個檔都要被課程引用（沒引用的部署時仍會上傳，學生用網址拿得到） ─────────
def unused_assets(files, lessons_text):
    return sorted(f for f in files if f'g8-1-3/{f}' not in lessons_text)


def asset_check():
    folder = ROOT / 'public/lesson-assets/g8-1-3'
    files = [p.name for p in folder.iterdir() if p.is_file()] if folder.exists() else []
    text = ''.join((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8') for lid in LESSONS)
    boxes = json.loads((ROOT / 'scripts/textbook-crops/g8-1-3-boxes.json').read_text(encoding='utf8'))
    hits = [f'L9 截圖 {f} 沒有被任何一頁引用（請刪掉檔案，並從 crop 腳本與 boxes.json 移除）' for f in unused_assets(files, text)]
    hits += [f'L9 boxes.json 的 {k} 沒有被任何一頁引用' for k in boxes if f'g8-1-3/{k}.png' not in text]
    print(f'✓ 截圖資料夾 {len(files)} 個檔、boxes {len(boxes)} 項都被課程引用' if not hits else '✗ 截圖資料夾有沒被引用的檔')
    return hits


# ───────── 回家作業：實際抽卷 ─────────
def hw_keys():
    """每一題：q＝題目鍵（除法、求 A、二次以上的多項式），t＝題目裡出現的每一個多項式（一次式也算），
    s＝答案鍵（答案裡的多項式，一次式也算：求 A、商式）。2026-11-26 Codex 首輪後把一次式納入。"""
    out = {}
    for lid in LESSONS:
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for s in hw['slots']:
            for k, v in enumerate(s['variants']):
                q = set()
                for kk in PL.problem_keys(v['stem']):
                    if kk[0] == 'poly':
                        if Poly(E(kk[1]), x).degree() >= 2:
                            q.add(f'P:{kk[1]}')
                    else:
                        q.add(f'{kk[0]}:{kk[1:]}')
                # 題目裡的式子：各段、各項與已知因式（第 2 次複審：學生卷上印出的因式也會給出別題的答案）
                t = {f'P:{p}' for p in PL.polys(v['stem']) if len(Poly(E(p), x).terms()) >= 2 or Poly(E(p), x).degree() >= 2}
                # 答案的一次式只在「求 A」的題目算（A 本身就是答案）；除法的商式是一次式時，和別題的除式剛好相同不算互給
                lin_ok = v['answer'].startswith('$A=')
                ans = {f'P:{p}' for p in PL.polys(v['answer'], with_terms=False) if Poly(E(p), x).degree() >= 2}
                lin = {f'P:{p}' for p in PL.polys(v['answer'], with_terms=False) if lin_ok and Poly(E(p), x).degree() == 1 and len(Poly(E(p), x).terms()) >= 2}
                out[f'{lid}:{s["id"]}#{k}'] = dict(q=sorted(q), t=sorted(t | q), s=sorted(ans), lin=sorted(lin))
    return out


def clash(a, b):
    """兩題互給答案：題目鍵相同，或一題的答案（含一次式）出現在另一題的題目裡。"""
    return sorted((set(a['q']) & set(b['q'])) | (set(a['s']) & set(b.get('t', b['q']))) | (set(b['s']) & set(a.get('t', a['q']))))


def homework_check(notes_):
    hits = []
    keys = hw_keys()
    # H1：同一堂不同題位不共用鍵（比抽卷更嚴，涵蓋每一張可能的卷）
    for lid in LESSONS:
        mine = {k: v for k, v in keys.items() if k.startswith(lid + ':')}
        items = list(mine.items())
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (ka, va), (kb, vb) = items[i], items[j]
                # 2026-11-26 複審：同一題位也要比（有錯題紀錄時，同一題位一張卷最多抽 3 題）
                common = clash(va, vb)
                if common:
                    hits.append(f'H1 {ka} 和 {kb} 共用 {sorted(common)[0]}')
    # H3（人工確認）：「求 A」的答案是一次式，出現在整節另一題的題目裡（多半是別題的除式、商式或要判斷的候選餘式，角色不同）
    lin_pairs = [(ka, kb, c) for (ka, va), (kb, vb) in __import__('itertools').combinations(keys.items(), 2)
                 for c in [sorted((set(va['lin']) & set(vb['t'])) | (set(vb['lin']) & set(va['t'])))] if c]
    if lin_pairs:
        notes_.append(f'H3 作業「求 A」的一次式答案出現在整節另一題的題目裡：{len(lin_pairs)} 組（例：{lin_pairs[0][0]} 和 {lin_pairs[0][1]} 的 {lin_pairs[0][2][0]}）；'
                      '在另一題裡是除式、商式或候選餘式，不是那一題的答案，列給人工確認')
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as fh:
        json.dump(keys, fh)
        path = fh.name
    r = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-1-3-hwsample.mjs'), '2000', path], capture_output=True, text=True, encoding='utf8', cwd=ROOT)
    print(r.stdout.strip())
    if r.returncode != 0:
        hits.append('H2 平台實際抽卷有同卷互給答案（見上方）' + (r.stderr.strip()[:200] if r.stderr else ''))
    return hits


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
