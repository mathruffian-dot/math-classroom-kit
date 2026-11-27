"""九上 3-1 證明與推理：核算盤點表的官方答案、課程的數值題與選擇題答案、截圖檔，並重跑題庫產生器的核算。
在工作樹（math-classroom-kit）根目錄執行：python -B -X utf8 scripts/lessons-src/g9-3-1-check.py
1. 盤點表（content/sources/g9-3-1-inventory.json）：check（自己列的算式）和抄自教用版的 answer 比對；lhs／rhs 恆等式用 SymPy 展開；parity 用整數窮舉。
2. 課程數值題（scripts/lessons-src/g9-3-1-checks.json，由 g9-3-1.mjs 產生）：驗算式和填進去的答案比對。
3. 課程選擇題中可以計算的答案（奇偶、自我檢核、鬼腳圖第 ② 格的全等性質）另外核算。
4. 每一頁的課本截圖檔都要存在。
5. 課後檢核 a～e、魔王戰、回家作業的產生器各自帶核算，這裡重跑一次（失敗就丟出例外）。
"""
import importlib.util
import json
import re
import runpy
import sys
from pathlib import Path

from sympy import Rational, expand, nsimplify, simplify, sqrt, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
a, b, c, k, m, n, p = symbols('a b c k m n p', integer=True)
LOC = dict(a=a, b=b, c=c, k=k, m=m, n=n, p=p, sqrt=sqrt)
checked = bad = 0


def num(s):
    """答案字串 → 數：60°、−7、√3、2√3、16/3。"""
    t = str(s).replace('°', '').replace('−', '-').replace('－', '-').strip()
    mm = re.fullmatch(r'(-?\d*)√(\d+)', t)
    if mm:
        co = mm.group(1)
        return (Rational(int(co)) if co not in ('', '-') else (Rational(-1) if co == '-' else Rational(1))) * sqrt(int(mm.group(2)))
    return nsimplify(sympify(t, rational=True))


def ok(cond, msg):
    global checked, bad
    checked += 1
    if not cond:
        bad += 1
        print('✗', msg)


def parity(expr):
    e = sympify(expr, locals=LOC)
    vals = {int(e.subs(a, v)) % 2 for v in range(-20, 21)}
    return 'odd' if vals == {1} else 'even' if vals == {0} else 'both'


# 1. 盤點表
inv = json.loads((ROOT / 'content/sources/g9-3-1-inventory.json').read_text(encoding='utf8'))
for it in inv['items']:
    for pr in it['problems']:
        if 'check' in pr:
            want = sympify(pr['check'], rational=True)
            if pr.get('checkPositive'):
                ok(want > 0, f"{it['label']} {pr['expr']}：{pr['check']} 應為正")
            else:
                last = re.findall(r'-?\d+(?:/\d+)?|−\d+', pr['answer'].replace('−', '-'))
                got = num(pr['answer']) if not last else nsimplify(sympify(last[-1].replace('−', '-'), rational=True))
                ok(simplify(want - got) == 0, f"{it['label']} {pr['expr']}：{pr['check']}＝{want}，答案 {pr['answer']}")
        if 'lhs' in pr:
            ok(simplify(expand(sympify(pr['lhs'], locals=LOC) - sympify(pr['rhs'], locals=LOC))) == 0, f"{it['label']} {pr['expr']}：{pr['lhs']} ≠ {pr['rhs']}")
        if 'parity' in pr:
            ok(parity(pr['parity'][0]) == pr['parity'][1], f"{it['label']} {pr['expr']}：奇偶不是 {pr['parity'][1]}")

part = {'盤點表': checked}

# 2. 課程數值題：驗算式（g9-3-1.mjs 寫的）和「待上線的課程 JSON」裡的答案比對（不是和 checks 檔同一列的答案比）
lessons = {lid: json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8')) for lid in ('g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e')}
act = {s['activity']['id']: s['activity'] for l in lessons.values() for s in l['slides'] if s.get('activity')}
rows = json.loads((ROOT / 'scripts/lessons-src/g9-3-1-checks.json').read_text(encoding='utf8'))
for row in rows:
    aid, k_ = row['id'].split('#')
    live = act.get(aid, {}).get('items', [])
    ok(len(live) >= int(k_), f"{row['id']}：課程 JSON 找不到這一小題")
    if len(live) < int(k_):
        continue
    want = sympify(row['check'], rational=True, locals=LOC)
    ok(simplify(want - num(live[int(k_) - 1]['answer'])) == 0, f"{row['id']} {row['prompt']}：{row['check']}＝{want}，課程答案 {live[int(k_) - 1]['answer']}")
# 每一個數值題的小題都要有驗算式
for aid, act_ in act.items():
    for i, _ in enumerate(act_.get('items', []) if act_.get('type') == 'numeric' else [], 1):
        ok(any(r['id'] == f'{aid}#{i}' for r in rows), f'{aid}#{i} 沒有驗算式')

part['課程數值小題（對到課程 JSON＋答案＋有驗算式，每小題 3 項）'] = checked - sum(part.values())

# 3. 課程選擇題（可計算的）
# 隨堂：一定是偶數的式子
exprs = ['a+1', 'a+2', '2*a+2', '2*a+1', '2*(2*a-1)']
ok(sorted(act['d-parity-q']['correct']) == [i for i, e in enumerate(exprs) if parity(e) == 'even'], 'd-parity-q 的正解')
# 奇偶運算：一定是奇數
ops = [(2 * m + 1) * (2 * n + 1), 2 * m * (2 * n + 1), 4 * m + 2 * n + 3, 4 * m * n + 2, 6 * m + 3]
odd = [i for i, e in enumerate(ops) if {int(e.subs({m: x, n: y})) % 2 for x in range(-6, 7) for y in range(-6, 7)} == {1}]
ok(sorted(act['d-mix-q']['correct']) == odd, 'd-mix-q 的正解')
# 自我檢核：第 1 題是、第 2 題否（4(k−1) 為偶數）、第 3 題是
# 第 3 題（換成 a＜b＜0 ⇒ a²＞b²）：在負數對上窮舉
third = all(x * x > y * y for x in range(-30, 0) for y in range(x + 1, 0))
ok(act['e-check-q']['correct'] == [0, 2] and all(4 * (x - 1) % 2 == 0 for x in range(1, 30)) and third, 'e-check-q 的正解')
# 鬼腳圖 ②、例 1、例 2：全等性質由條件的位置判定
spec = importlib.util.spec_from_file_location('g931lib', ROOT / 'scripts/quiz-src/g9-3-1-lib.py')
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
ok(act['a-game-q']['options'][act['a-game-q']['correct'][0]] == L.criterion('ABE', sides=['AB'], angles=['B', 'E']), 'a-game-q：AAS')
ok(act['a-ex1-q']['options'][act['a-ex1-q']['correct'][0]] == L.criterion('ABD', sides=['AB'], angles=['A', 'D']), 'a-ex1-q：AAS')
ok(act['b-ex2-q']['options'][act['b-ex2-q']['correct'][0]] == L.criterion('ADE', sides=['AE', 'AD'], angles=['A']), 'b-ex2-q：SAS')
# 例 2 隨堂示範（∠BAC＝50°、往外作正方形）、例 5 隨堂示範（邊長 6）的數字
ok(90 + 50 == 140, '示範：90°＋50°')
ok(simplify(6 / sqrt(3) - 2 * sqrt(3)) == 0 and simplify(2 * 6 / sqrt(3) - 4 * sqrt(3)) == 0, '示範：ER＝2√3、BR＝4√3')
ok(Rational(1, 2) * 4 * 3 == 6, '示範：½×4×3＝6')

part['選擇題與示範數字'] = checked - sum(part.values())

# 4. 截圖檔
assets = ROOT / 'public/lesson-assets'
for l in lessons.values():
    for s in l['slides']:
        for f in s.get('figures', []):
            ok((assets / f['src']).exists(), f"{l['id']} {s['id']} 缺截圖 {f['src']}")

part['截圖檔存在（每一個引用一項）'] = checked - sum(part.values())
print('、'.join(f'{k_} {v}' for k_, v in part.items()))
print(f'盤點表、課程題目與截圖：{checked} 項核算，{"全部通過" if not bad else f"{bad} 項不一致"}')

# 5. 重跑題庫產生器（各自帶核算，失敗會丟出例外）
for script in ['scripts/quiz-src/g9-3-1a.py', 'scripts/quiz-src/g9-3-1b.py', 'scripts/quiz-src/g9-3-1c.py', 'scripts/quiz-src/g9-3-1d.py', 'scripts/quiz-src/g9-3-1e.py',
               'scripts/quiz-src/g9-3-1-raid.py', 'scripts/homework-src/g9-3-1.py']:
    sys.argv = [script]
    runpy.run_path(str(ROOT / script), run_name='__main__')
sys.exit(1 if bad else 0)
