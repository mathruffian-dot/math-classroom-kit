"""4-1 的「互給答案」檢查（只讀檔，不寫入）。仿 g8-3-2-dupcheck.py，比對單位改成「一元二次方程式」。

用法：python -X utf8 scripts/quiz-src/g8-4-1-dupcheck.py（需要 sympy）

把每一題（或每一頁）學生看得到、或正解裡出現的一元二次方程式抽出來，清分母、提出公因數與負號後比對
（2x²−6x＝0 和 x²＝3x 算同一個）。抽取來源（2026-11-26 Codex 審核後擴充）：
- $…$ 裡的每一個等號兩邊相減；
- 一般文字裡的算式（x²＋2x−3＝0、(x＋3)(x−2)＝6 這種全形或 Unicode 寫法）；
- 含參數的題目：同一段文字裡有「x＝v」和含 m（或 n）的方程式時，代入解出參數，再把方程式還原成只含 x 的二次方程式
  （「若 x＝−2 為 x²＋5x＋m＝0 的一個解」→ x²＋5x＋6＝0）。
規則：
1. 同一份課後檢核，不同題位不能共用同一個方程式（同卷互給答案）。
2. 課堂頁面學生看得到的內容（標題、內文、條列、題目、小題、選項、解析、視覺化的每一行文字與步驟說明）
   不能出現同一堂課後檢核題目的方程式。前幾堂教過的方程式出現在後面的題庫，算正常的複習。
3. 單元總測驗會從四堂的題庫混著抽：不同堂的課後檢核也不能共用同一個方程式。
4. 魔王戰的一般題（attack／shield／ultimate）：任兩題都不能共用同一個方程式（含收進來的課後檢核 120 題）。
5. 課堂頁面學生看得到的內容不能出現魔王戰新增題（題號第 4 題以後）的方程式。
6. 分析題的題幹與詳解裡寫到的方程式，不能是任何一般題要問的方程式。
7. 同一堂的兩個頁面：一頁 IRS 問的方程式，不能出現在另一頁學生看得到的內容（學生端一開課就收到整堂的頁面）。
   刻意的配對（預測頁 → 例題頁）列在 ALLOW，並寫明理由。
8. 分析題的原題（題幹第一行的方程式）不能是任何課堂頁面出現過的方程式（避免把已訂正過的錯解原樣再考一次）。
題目只算題幹、正確選項與解析（錯誤選項的方程式不會洩漏它自己的解）；頁面算學生看得到的全部文字。
截圖（課本 PNG）讀不到，c-double 拿掉 double-root.png 是人工處理（見 docs/REVIEW-2026-11-26-g8-4-1.md）。
執行時先跑 SELFTEST：Codex 首輪審核列出的三組互給答案，偵測函式必須全部抓到（回歸案例）。
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('g841eqs', HERE / 'g8-4-1-eqs.py')
EQ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(EQ)
eqs, norm, x = EQ.eqs, EQ.norm, EQ.x
ROOT = HERE.parents[1]
LESSONS = ['g8-4-1a', 'g8-4-1b', 'g8-4-1c', 'g8-4-1d']


def quiz_text(v):
    # 只算題幹、正確選項與解析：錯誤選項裡的方程式不會洩漏它自己的解
    return '\n'.join([v['stem'], v['options'][v.get('answer', 0)], v.get('explanation', '')])


def slide_text(s):
    parts = [s.get('title', ''), s.get('body', ''), *s.get('bullets', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), a.get('explanation', ''), *[it['prompt'] for it in a.get('items', [])]]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    return '\n'.join(p for p in parts if p)


def asked_text(s):
    """這一頁 IRS 問的內容（題目、小題）。"""
    a = s.get('activity') or {}
    if a.get('type') not in ('numeric', 'single', 'multiple', 'manipulate'):
        return ''
    return '\n'.join([a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]])


# 刻意共用方程式的頁面（問的頁 → 出現的頁）：理由
ALLOW = {
    ('g8-4-1a', 'a-rect', 'a-define'): '先操作 x(x＋5)＝84，下一頁才整理成標準式；a-define 沒有寫出寬',
    ('g8-4-1a', 'a-rect', 'a-predict'): '預測頁只有情境文字',
    ('g8-4-1c', 'c-predict', 'c-ex4'): '預測頁先猜 x²−6x＋9＝0 有幾個解，下一頁就是例 4(2) 的講解',
    ('g8-4-1c', 'c-ex4', 'c-predict'): '同上（例題頁問的方程式就是預測頁那一式；預測頁沒有寫出解）',
    ('g8-4-1c', 'c-ex5b', 'c-ex5'): '同一個例 5 的兩小題，c-ex5 頁沒有寫出 (2) 的解',
    ('g8-4-1c', 'c-predict', 'c-exit'): '出場券提到例 4(2) 當例子，不寫出解',
    ('g8-4-1c', 'c-ex4', 'c-exit'): '同上',
    ('g8-4-1c', 'c-ex5b', 'c-exit'): '出場券提到例 5(2) 當例子，不寫出解',
    ('g8-4-1d', 'd-ex6', 'd-predict'): '預測頁先猜例 6(1) 同乘以 4 後解會不會變，下一頁就是例 6',
}

# ───────── 回歸案例（Codex 2026-11-26 首輪審核的三組互給答案）─────────
SELFTEST = [
    ('a 堂：錯誤分析頁的訂正 vs 課後檢核 q9-2',
     '小明判別 x＝−3 是不是 x²＋2x−3＝0 的解，算出 −18。', r'$x=-3$ 是 $x^2+2x-3=0$ 的一個解'),
    ('a 堂：課後檢核 q6-1 的選項 vs q7-2 的含參數題',
     r'$x=-2$ 是下列哪一個方程式的解？ $x^2+5x+6=0$', r'若 $x=-2$ 為 $x^2+5x+m=0$ 的一個解，求 $m$ 的值。'),
    ('c 堂：半完成範例 vs 下一頁隨堂第 2 題',
     r'$(x+3)(x-2)=6$ $x^2+x-6=6$ $x^2+x-12=0$', r'(2) $(x+2)(x-1)=10$ 較小的解'),
    ('d 堂：錯誤分析頁 vs 魔王分析題',
     '小安：x＝1 為 x²＋mx−6＝0 的解，求得 m＝−5，另一解 x＝6。', '已知 $x=1$ 為 $x^2+mx-6=0$ 的一個解，小安求 $m$ 與另一解：'),
    # Codex 複審（2026-11-26）：兩個參數＋兩個已知根的題目、例題原式只在圖上而 Thinking 頁寫出原式
    ('d 作業 q4-2 vs q6-3（兩個參數）',
     r'若 $x=-3$ 為一元二次方程式 $2x^2+(2m-1)x-m=0$ 的一個解，求 $m$ 的值及此方程式的另外一個解。',
     r'若 $x=-3$ 與 $x=\dfrac{1}{2}$ 是一元二次方程式 $2x^2+mx+n=0$ 的兩個解，求 $m$、$n$ 的值。'),
    ('d 作業 q2-4 vs q6-4（兩個參數）',
     r'解一元二次方程式 $6x^2-24x-30=0$。', r'若 $x=5$ 與 $x=-1$ 是一元二次方程式 $x^2+mx+n=0$ 的兩個解，求 $m$、$n$ 的值。'),
    ('b 堂例 3（原式在視覺化第一行）vs Thinking 頁內文',
     r'$5x(3x+1)=2(3x+1)$', '小敏解 5x(3x＋1)＝2(3x＋1)，兩邊同除以 3x＋1，得 5x＝2，只解出 x＝2/5。'),
]
for name, t1, t2 in SELFTEST:
    assert eqs(t1) & eqs(t2), f'回歸案例沒有抓到：{name}（{eqs(t1)} / {eqs(t2)}）'

bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


quizzes = {l: json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8')) for l in LESSONS}
lessons = {l: json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8')) for l in LESSONS}
warm = {}
for l in LESSONS:
    w = ROOT / 'content/warmups' / f'{l}.json'
    if w.exists():
        warm[l] = json.loads(w.read_text(encoding='utf8'))['slides']
raid = json.loads((ROOT / 'content/raids/g8-4-1d.json').read_text(encoding='utf8'))


def slides_of(l):
    return warm.get(l, []) + lessons[l]['slides']


# 1、3：題庫內、跨堂
owner = {}
for l in LESSONS:
    for s in quizzes[l]['slots']:
        for k, v in enumerate(s['variants'], 1):
            for e in eqs(quiz_text(v)):
                tag = (l, s['id'])
                prev = owner.get(e)
                if prev and prev[:2] != tag:
                    fail(f'{l}-{s["id"]}-{k} 和 {prev[0]}-{prev[1]}-{prev[2]} 共用 ${e}=0$')
                owner.setdefault(e, (l, s['id'], k))

# 2：頁面 vs 同一堂題庫
for l in LESSONS:
    qe = {}
    for s in quizzes[l]['slots']:
        for k, v in enumerate(s['variants'], 1):
            for e in eqs(quiz_text(v)):
                qe.setdefault(e, f'{l}-{s["id"]}-{k}')
    for sl in slides_of(l):
        for e in eqs(slide_text(sl)) & set(qe):
            fail(f'{l}:{sl["id"]} 出現同一堂題庫 {qe[e]} 的 ${e}=0$')

# 7：同一堂兩頁互給答案
n7 = 0
for l in LESSONS:
    sl = slides_of(l)
    for a in sl:
        asked = eqs(asked_text(a))
        for b in sl:
            if a is b or not asked:
                continue
            common = asked & eqs(slide_text(b))
            if common and (l, a['id'], b['id']) not in ALLOW:
                fail(f'{l}:{a["id"]} 問的 ${next(iter(common))}=0$ 出現在 {b["id"]}')
            n7 += bool(common)

# 4、5、6、8：魔王戰
general = [it for k in ('attack', 'shield', 'ultimate') for it in raid['pools'][k]]
seen = {}
for it in general:
    for e in eqs(quiz_text(it)):
        if e in seen and seen[e] != it['id']:
            fail(f'魔王戰 {it["id"]} 和 {seen[e]} 共用 ${e}=0$')
        seen.setdefault(e, it['id'])
new_ids = {it['id'] for it in general if int(it['id'].rsplit('-', 1)[1]) >= 4}
new_eq = {e: i for e, i in seen.items() if i in new_ids}
page_eq = {}
for l in LESSONS:
    for sl in slides_of(l):
        for e in eqs(slide_text(sl)):
            page_eq.setdefault(e, f'{l}:{sl["id"]}')
            if e in new_eq:
                fail(f'{l}:{sl["id"]} 出現魔王戰新增題 {new_eq[e]} 的 ${e}=0$')
for it in raid['pools']['analysis']:
    for e in eqs(it['stem'] + '\n' + it['explanation']) & set(seen):
        fail(f'分析題 {it["id"]} 寫到一般題 {seen[e]} 的 ${e}=0$')
    first = it['stem'].split('\n')[0]
    for e in eqs(first) & set(page_eq):
        fail(f'分析題 {it["id"]} 的原題 ${e}=0$ 已經出現在課堂頁面 {page_eq[e]}')

# 9：同一份回家作業（同一堂）不同題型不能共用同一個方程式（一張作業卷會從各題型各抽題，可能同卷互給答案）
for l in LESSONS:
    hw = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    hown = {}
    for s in hw['slots']:
        for k, v in enumerate(s['variants'], 1):
            for e in eqs(v['stem'] + '\n' + v['answer']):
                prev = hown.get(e)
                if prev and prev[0] != s['id']:
                    fail(f'回家作業 {l} {s["id"]}#{k} 和 {prev[0]}#{prev[1]} 共用 ${e}=0$')
                hown.setdefault(e, (s['id'], k))

print(f"{'✓' if not bad else '✗'} 4-1 互給答案檢查：{bad} 筆（回歸案例 {len(SELFTEST)} 組全部抓到；同堂跨頁的刻意配對 {len(ALLOW)} 組）")
sys.exit(1 if bad else 0)
