r"""九上 1-2 比例線段：課程數值答案、單選／複選逐選項真假、盤點表官方答案與截圖的核算。

用法：python -B -X utf8 scripts/lessons-src/g9-1-2-check.py（先跑 node scripts/lessons-src/g9-1-2.mjs）
1. 課程 IRS 數值題（g9-1-2-checks.json 的 numeric）：驗算式用 SymPy 算出，和答案字串（可含分數）比較。
2. 課程單選／複選（choice）：每個選項的真假寫成條件，這裡逐一判斷（用該頁附圖的座標 G＝g9-1-2-figs.json，
   或 SymPy 數值），確認單選恰一個為真而且就是標的正解；複選的真選項集合等於標的正解。
3. 盤點表（content/sources/g9-1-2-inventory.json）可計算的官方答案。
4. 課程與盤點表用到的截圖都存在。
"""
import json
import math
import re
from pathlib import Path

from sympy import Eq, Rational, nsimplify, simplify, solve, sqrt, symbols

ROOT = Path(__file__).resolve().parents[2]
x = symbols('x')
NS = dict(sqrt=sqrt, Rational=Rational, solve=solve, Eq=Eq, x=x)
ok = 0


def expect(cond, msg):
    global ok
    assert cond, msg
    ok += 1


def val(ans):
    return nsimplify(eval(ans.replace('°', ''), dict(NS)))


def same(a, b):
    return simplify(nsimplify(a) - nsimplify(b)) == 0


data = json.loads((ROOT / 'scripts/lessons-src/g9-1-2-checks.json').read_text(encoding='utf8'))
FIGS = {f['id']: f['pts'] for f in json.loads((ROOT / 'scripts/lessons-src/g9-1-2-figs.json').read_text(encoding='utf8'))}

# 1. 數值題
for c in data['numeric']:
    got = eval(c['check'], dict(NS))
    expect(same(got, val(c['answer'])), f"{c['id']}：答案 {c['answer']} ≠ 驗算 {got}")


# 2. 選擇題：真假條件（附圖座標取到小數 2 位，容差 0.012；錯誤選項在附圖上都差很多）
TOL = 0.012
def P_(G, n):
    return G[n]


def dist(G, a, b):
    return math.dist(G[a], G[b])


def eqlen(G, a, b, c, d):
    return abs(dist(G, a, b) - dist(G, c, d)) < TOL


def area_of(G, tri):
    (x1, y1), (x2, y2), (x3, y3) = (G[c] for c in tri)
    return abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2


def eqarea(G, t1, t2):
    return abs(area_of(G, t1) - area_of(G, t2)) < 5 * TOL


def mid(G, m, a, b):
    return abs(G[m][0] - (G[a][0] + G[b][0]) / 2) < TOL and abs(G[m][1] - (G[a][1] + G[b][1]) / 2) < TOL


def par(G, a, b, c, d):
    u = (G[b][0] - G[a][0], G[b][1] - G[a][1])
    v = (G[d][0] - G[c][0], G[d][1] - G[c][1])
    return abs(u[0] * v[1] - u[1] * v[0]) < 2 * TOL * max(1, math.hypot(*u) * math.hypot(*v))


def lerp(p, q, t):
    return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]


def trap_ok(kind):
    """D 在 AB 上（AD：AB＝0.4），條件 kind 下 E 在 AC 上的所有可能位置是否都使 DE // BC。"""
    A, B, C = [6.0, 8.0], [0.0, 0.0], [9.0, 0.0]  # 這個三角形的弧會交 AC 於兩點（AE：AC＝0.104 與 0.4）
    t = 0.4
    D = lerp(A, B, t)
    AB, AC, BC = math.dist(A, B), math.dist(A, C), math.dist(B, C)
    if kind == 'len':  # DE＝BC×AD/AB：以 D 為圓心畫弧交 AC
        r = BC * t
        sols = []
        n = 200000
        prev = None
        for i in range(n + 1):
            s = i / n
            dd = math.dist(D, lerp(A, C, s)) - r
            if prev is not None and prev * dd <= 0:
                sols.append(s)
            prev = dd
    else:  # 三個比例式都是 AE 的一次方程式，解唯一
        sols = [t]
    assert kind != 'len' or len(sols) == 2, sols
    return all(par({'D': D, 'E': lerp(A, C, s), 'B': B, 'C': C}, 'D', 'E', 'B', 'C') for s in sols) and len(sols) >= 1


def selfcheck(k):
    if k == 1:  # AD // BC：△ABD：△ABC＝AD：BC
        G = {'A': [1.5, 4.0], 'D': [6.0, 4.0], 'B': [0.0, 0.0], 'C': [9.5, 0.0]}
        return abs(area_of(G, 'ABD') / area_of(G, 'ABC') - dist(G, 'A', 'D') / dist(G, 'B', 'C')) < 1e-9
    if k == 2:
        return trap_ok('len')
    if k == 3:  # 中點：BC＝½DE？
        A, B, C = [1.3, 7.2], [0.0, 0.0], [9.0, 0.0]
        G = {'B': B, 'C': C, 'D': lerp(A, B, 0.5), 'E': lerp(A, C, 0.5)}
        return abs(dist(G, 'B', 'C') - dist(G, 'D', 'E') / 2) < 1e-9
    if k == 4:  # AB：BC＝DE：EF，1：2＝2：EF
        ef = solve(Eq(1 * x, 2 * 2), x)[0]
        return ef == 3


def figure_for(qid):
    sid = qid.removesuffix('-q')
    G = dict(FIGS.get(sid, {}))
    if sid == 'c-mid-converse':  # E 由「過 D 作 BC 的平行線」交 AC 求出，不用中點座標
        A, B, C, D = G['A'], G['B'], G['C'], G['D']
        s = (D[1] - A[1]) / (C[1] - A[1])
        G['E'] = lerp(A, C, s)
    if sid == 'd-transversal':
        A, D, E, F = G['A'], G['D'], G['E'], G['F']
        G['G'] = [A[0] + E[0] - D[0], E[1]]
        G['H'] = [A[0] + F[0] - D[0], F[1]]
    return G


for c in data['choice']:
    G = figure_for(c['id'])
    env = dict(NS, G=G, area_of=area_of, eqarea=eqarea, eqlen=eqlen, mid=mid, par=par, dist=dist, trap_ok=trap_ok, selfcheck=selfcheck, abs=abs)
    truth = [bool(eval(t, env)) for t in c['truth']]
    want = [i in c['correct'] for i in range(len(c['options']))]
    expect(truth == want, f"{c['id']}：腳本判斷的真假 {truth} ≠ 標的正解 {want}")
    if not c.get('multi'):
        expect(truth.count(True) == 1, f"{c['id']}：單選要恰一個正解")

# 2b. 課堂 IRS 依教材順序顯示（不洗牌）：計分單選的正解位置要分散，複選不可只選第一個
from collections import Counter  # noqa: E402

pos = Counter()
for f in sorted((ROOT / 'content/lessons').glob('g9-1-2*.json')):
    for s in json.loads(f.read_text(encoding='utf8'))['slides']:
        a = s.get('activity') or {}
        if a.get('type') == 'single' and a.get('correct'):
            pos[a['correct'][0]] += 1
        if a.get('type') == 'multiple' and a.get('correct'):
            expect(a['correct'] != [0], f'{a["id"]}：複選的正解只有第一個')
n_single = sum(pos.values())
expect(len(pos) >= 3 and max(pos.values()) <= (n_single + 1) // 2, f'課堂計分單選的正解位置太集中：{dict(pos)}')

# 3. 盤點表
inv = json.loads((ROOT / 'content/sources/g9-1-2-inventory.json').read_text(encoding='utf8'))
nums = {
    'ex1': [R := Rational(3, 5), Rational(5, 8)], 'ex1-p': [Rational(6, 7), Rational(7, 6)], 'ex2': [6], 'ex2-p': [9, 9], 'ex3': [6], 'ex3-p': [4, 8],
    'converse-p': [30], 'ex4': [16], 'ex4-p': [1], 'mid-p': [Rational(17, 2), Rational(15, 2)], 'transversal-p': [3], 'ex5': [8], 'ex5-p': [Rational(15, 2)],
    'sa1': [Rational(4, 3)], 'sa2': [5, Rational(5, 3), 5], 'sa3': [15], 'sa4': [1], 'sa5': [10, 12], 'find-error': [Rational(11, 2)],
}
for it in inv['items']:
    chk = it.get('check')
    if not chk:
        continue
    chks = chk if isinstance(chk, list) else [chk]
    want = nums[it['id']]
    expect(len(chks) == len(want), f"盤點 {it['id']} 驗算式數量")
    for k, (c, w) in enumerate(zip(chks, want)):
        if c.startswith('x:'):
            lhs, rhs = c[2:].split('==')
            sols = [s for s in solve(Eq(eval(lhs, dict(NS)), eval(rhs, dict(NS))), x) if s.is_real and s > 0]
            got = sols[0]
        else:
            got = eval(c, dict(NS))
        expect(same(got, w), f"盤點 {it['id']}#{k + 1}：{got} ≠ {w}")
# 課程 IRS 的課本原題答案要和盤點表一致
book = {'a-ex1-q#1': Rational(3, 5), 'a-ex1-q#2': Rational(5, 8), 'a-ex1-practice-q#1': Rational(6, 7), 'a-ex1-practice-q#2': Rational(7, 6), 'a-ex2-q#1': 6,
        'a-ex2-practice-q#1': 9, 'a-ex2-practice-q#2': 9, 'b-ex3-q#1': 6, 'b-ex3-practice-q#1': 4, 'b-ex3-practice-q#2': 8, 'b-converse-practice-q#1': 30,
        'c-ex4-q#1': 16, 'c-ex4-practice-q#1': 1, 'c-mid-practice-q#1': Rational(17, 2), 'c-mid-practice-q#2': Rational(15, 2), 'd-transversal-practice-q#1': 3,
        'd-ex5-q#1': 8, 'd-ex5-practice-q#1': Rational(15, 2)}
got = {c['id']: val(c['answer']) for c in data['numeric']}
for k, v in book.items():
    expect(k in got and same(got[k], v), f'課本原題 {k} 的答案和教用版不同')

# 4. 截圖
figs = set()
for f in (ROOT / 'content/lessons').glob('g9-1-2*.json'):
    for s in json.loads(f.read_text(encoding='utf8'))['slides']:
        for g in s.get('figures', []):
            figs.add(g['src'])
for it in inv['items']:
    for c in ([it['crop']] if isinstance(it.get('crop'), str) else it.get('crop', [])):
        figs.add(f'g9-1-2/{c}.png')
for src in sorted(figs):
    expect((ROOT / 'public/lesson-assets' / src).exists(), f'截圖不存在：{src}')

print(f'✓ g9-1-2 核算 {ok} 項全部通過')
