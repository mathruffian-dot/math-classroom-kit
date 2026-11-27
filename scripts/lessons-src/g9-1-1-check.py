r"""九上 1-1 連比例：用 SymPy 核算盤點清單的官方答案、課程裡每一格數值答案與單選／複選的正解。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g9-1-1.mjs          # 產生 scripts/lessons-src/g9-1-1-checks.json
  python -X utf8 scripts/lessons-src/g9-1-1-check.py

規格：
- ratio：eqs（都等於 0）解出 x、y、z（或 a、b、c）的比，target 各式化成最簡整數比；want／pos 比對。
- num：解 eqs（未知數 vars），expr 的值；沒有 eqs 時直接算 expr。
- truths：設 x＝a r、y＝b r、z＝c r，每個選項的式子都恆等於 0 才算「一定正確」；want 是正確選項的集合。
另外逐一核對課程裡的單選、複選題（預測頁、猜猜我是誰）：每個選項的真假由 SymPy 判斷，正解恰好是標的那幾個。
"""
import json
import sys
from math import gcd
from pathlib import Path

from sympy import Rational, lcm, nsimplify, simplify, solve, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x, y, z, a, b, c, r = symbols('x y z a b c r')
NAMES = {'x': x, 'y': y, 'z': z, 'a': a, 'b': b, 'c': c, 'r': r}
bad = 0


def E(s):
    return sympify(str(s), locals=NAMES, rational=True)


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def simp(vals):
    vs = [nsimplify(v) for v in vals]
    den = lcm([v.q for v in vs])
    ints = [int(v * den) for v in vs]
    g = 0
    for i in ints:
        g = gcd(g, abs(i))
    out = [i // g for i in ints]
    if next(i for i in out if i != 0) < 0:
        out = [-i for i in out]
    return out


def ratio(eqs, target):
    syms = sorted({s for e in eqs for s in E(e).free_symbols} | {s for t in target for s in E(t).free_symbols}, key=str)
    free = syms[-1]
    sol = solve([E(e) for e in eqs], syms[:-1], dict=True)
    assert len(sol) == 1, f'{eqs} 解不唯一：{sol}'
    vals = [E(t).subs(sol[0]).subs(free, 1) for t in target]
    assert all(v.is_number for v in vals), f'{eqs} {target} 代入後不是數 {vals}'
    return simp(vals)


def numval(expr, eqs=(), vars_=()):
    if eqs:
        sol = solve([E(e) for e in eqs], [NAMES[v] for v in vars_], dict=True)
        assert len(sol) == 1, f'{eqs} 解不唯一：{sol}'
        v = simplify(E(expr).subs(sol[0]))
    else:
        v = simplify(E(expr))
    assert v.is_number, f'{expr} 算出來不是數：{v}'
    return nsimplify(v)


def truths(subs, options):
    P = {x: subs[0] * r, y: subs[1] * r, z: subs[2] * r}
    return sorted(k for k, es in options.items() if all(simplify(E(e).subs(P)) == 0 for e in es))


def ans(s):
    return nsimplify(Rational(str(s).replace('−', '-')))


# ───────── 1. 盤點清單（教用版答案） ─────────
inv = json.loads((ROOT / 'content/sources/g9-1-1-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for item in inv['items']:
    for pr in item.get('problems', []):
        k = pr['kind']
        if k == 'text':
            continue
        n_inv += 1
        where = item['label']
        try:
            if k == 'ratio':
                got = ratio(pr['eqs'], pr['target'])
                if got != list(pr['want']):
                    fail(f'{where}：算出 {got}，教用版 {pr["want"]}')
            elif k == 'num':
                got = numval(pr['expr'], pr.get('eqs', []), pr.get('vars', []))
                if got != ans(pr['want']):
                    fail(f'{where}：算出 {got}，教用版 {pr["want"]}')
            elif k == 'truths':
                got = truths(pr['subs'], pr['options'])
                if got != sorted(pr['want']):
                    fail(f'{where}：正確的是 {got}，教用版 {pr["want"]}')
        except AssertionError as e:
            fail(f'{where}：{e}')

# ───────── 2. 課程裡每一格數值答案 ─────────
cks = json.loads((ROOT / 'scripts/lessons-src/g9-1-1-checks.json').read_text(encoding='utf8'))
for ck in cks:
    try:
        if ck['kind'] == 'ratio':
            got = ratio(ck['eqs'], ck['target'])[ck['pos']]
        else:
            got = numval(ck['expr'], ck.get('eqs', []), ck.get('vars', []))
        if nsimplify(got) != ans(ck['answer']):
            fail(f"{ck['id']}：算出 {got}，課程寫 {ck['answer']}")
    except AssertionError as e:
        fail(f"{ck['id']}：{e}")

# ───────── 3. 課程裡的單選、複選題：逐選項判斷真假 ─────────
L = {lid: json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8')) for lid in ('g9-1-1a', 'g9-1-1b', 'g9-1-1c')}
act = {s['id']: s['activity'] for les in L.values() for s in les['slides'] if s.get('activity')}
CHOICE = {
    # a-predict：200 毫升含 6、8、10 公克，和 3:4:5 是否同一個比；「各多 100」「比變大」「看口味」都不成立
    # a-predict：1:2:4 三項都加 1 變成 2:3:5，兩個連比是否相等（成比例）；選項 2「一樣：每一種都加一樣多」、3「一樣：杯數變多」都說相等
    'a-predict': [simp([1, 2, 4]) != simp([2, 3, 5]), simp([1, 2, 4]) == simp([2, 3, 5]), simp([1, 2, 4]) == simp([2, 3, 5]), False],
    # b-predict：3x＝5y 時 x:y 的四個選項
    'b-predict': [all(simplify(3 * xx - 5 * yy) == 0 for xx, yy in [(5, 3)]), simplify(3 * 3 - 5 * 5) == 0, simplify(3 * 1 - 5 * 1) == 0, False],
    # c-predict：x＝5r、y＝4r、z＝6r 時 (x−y):(y−z):(z−x) 是否等於 (5−4):(4−6):(6−5)
    'c-predict': [ratio(['4*x-5*y', '6*y-4*z'], ['x-y', 'y-z', 'z-x']) == simp([5 - 4, 4 - 6, 6 - 5]), False, False, False],
}
n_choice = 0
for sid, truth in CHOICE.items():
    a_ = act[sid]
    n_choice += 1
    if [i for i, t in enumerate(truth) if t] != a_['correct']:
        fail(f'{sid}：逐選項判斷 {truth}，課程的正解 {a_["correct"]}')
# 猜猜我是誰：六個選項逐一代入 x＝2r、y＝3r、z＝4r
game = act['b-game']
opts = {'A': ['3*x-2*y'], 'B': ['x/2-y/3', 'y/3-z/4'], 'C': ['2*z-3*y'], 'E': ['x-2*r', 'y-3*r', 'z-4*r'], 'R': ['2*x-z'], 'T': ['2*x-3*y', '3*y-4*z']}
good = truths([2, 3, 4], opts)
labels = [o.split('：')[0].split()[-1] for o in game['options']]
n_choice += 1
if sorted(labels[i] for i in game['correct']) != good:
    fail(f'b-game：正確的是 {good}，課程標 {[labels[i] for i in game["correct"]]}')

# ───────── 4. 重做卡：每一小題單獨派發時，條件要齊全 ─────────
# 平台「原題再做一次」只給「activity.prompt＋該小題 prompt」（學生還看得到同一頁的內文與課本截圖），
# 所以驗算規格裡用到的每一個已知數（0、1 以外）都要出現在這些文字裡；小題也不能寫「同上」。
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location('g911leak', ROOT / 'scripts/quiz-src/g9-1-1-leakcheck.py')
LK = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LK)


def consts(exprs):
    """規格字串裡寫出的已知數（照原樣取數字，不先計算：3*28 是 3 和 28）。"""
    out = set()
    for e in exprs:
        for t in re.findall(r'\d+(?:/\d+)?', e):
            v = nsimplify(Rational(t))
            if v not in (0, 1):
                out.add(v)
    return out


def card_has(card, v):
    c = LK.clean(card)
    tok = str(v.p) if v.q == 1 else f'({v.p}/{v.q})'
    return re.search(r'(?<![\d.])' + re.escape(tok) + r'(?![\d])', c) is not None


def retry_problems(slide, a_, i, spec):
    it = a_['items'][i] if i is not None else {'prompt': ''}
    # 第 2 次複審：重做卡要能單獨作答，條件一律寫在共用題幹或小題（不靠同頁內文、截圖）
    card = '\n'.join([a_['prompt'], it['prompt']])
    probs = []
    if '同上' in it['prompt']:
        probs.append('小題寫「同上」，單獨重做時看不到條件')
    # 第 3 次複審：課本題目的「皆不為 0」這類非數字條件也要帶到重做卡
    figs = ' '.join(LK.CROP_TEXT.get(f['src'].split('/')[-1].removesuffix('.png'), '') for f in slide.get('figures', []))
    if '不為 0' in figs + slide.get('body', '') and '不為' not in LK.clean(card):
        probs.append('課本條件「皆不為 0」沒有寫在重做卡上')
    src = list(spec.get('eqs', []))
    if not src and len(re.findall(r'\d+', spec.get('expr', ''))) > 2:  # 直接算式（例 7）：算式裡的已知數也要在卡上
        src = [spec['expr']]
    for v in consts(src):
        if not card_has(card, v):
            probs.append(f'已知數 {v} 不在重做卡（共用題幹、小題）上')
    return probs


import re  # noqa: E402

n_retry = 0
for les in L.values():
    for s_ in les['slides']:
        a_ = s_.get('activity') or {}
        if a_.get('type') != 'numeric' or not a_.get('items'):
            continue
        for i in range(len(a_['items'])):
            spec = next(c for c in cks if c['id'] == f"{a_['id']}#{i + 1}")
            n_retry += 1
            for pr in retry_problems(s_, a_, i, spec):
                fail(f"{s_['id']} 第 {i + 1} 小題重做卡：{pr}")
for les in L.values():  # 單一答案的頁（半完成範例等）：重做卡只有題幹
    for s_ in les['slides']:
        a_ = s_.get('activity') or {}
        if a_.get('type') == 'numeric' and not a_.get('items'):
            spec = next((c for c in cks if c['id'] == a_['id']), None)
            if spec:
                n_retry += 1
                for pr in retry_problems(s_, a_, None, spec):
                    fail(f"{s_['id']} 重做卡：{pr}")
# 回歸案例：複審抓到的 b-def 第 2 格（「同上，z＝？」，x＝12 只在第 1 格）
_old = {'prompt': S_ if (S_ := r'$x:y:z=3:4:5$，設 $x=3r$、$y=4r$、$z=5r$') else '', 'items': [{'prompt': r'若 $x=12$，$r=$？'}, {'prompt': r'同上，$z=$？'}]}
assert retry_problems({'body': ''}, _old, 1, {'eqs': ['3*r-12']}), '重做卡檢查沒抓到 b-def 舊寫法'
# 回歸案例（第 3 次複審）：半完成範例只寫「x:y:z＝6:9:□」，原來的兩個比不在卡上；例 3 漏了「皆不為 0」
assert retry_problems({'body': ''}, {'prompt': r'$x:y:z=6:9:\square$，□＝？'}, None, {'eqs': ['(3)*x-(2)*y', '(5)*x-(3)*z']})
assert retry_problems({'body': '', 'figures': [{'src': 'g9-1-1/ex3.png'}]}, {'prompt': r'$2x=3y$、$4y=5z$', 'items': [{'prompt': 'x'}]}, 0, {'eqs': ['(2)*x-(3)*y']})

print(f"{'✓' if not bad else '✗'} 1-1 核算：官方答案 {n_inv} 題、課程數值格 {len(cks)} 筆、單選／複選 {n_choice} 題、重做卡 {n_retry} 張，{bad} 筆不一致")
sys.exit(1 if bad else 0)
