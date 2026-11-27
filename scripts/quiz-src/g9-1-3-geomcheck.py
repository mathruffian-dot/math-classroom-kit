r"""九上 1-3 幾何數據可實現性檢查：課後檢核、魔王戰、回家作業的每一題都由附圖座標驗證。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3-geomcheck.py
每一題的出題函式（g9-1-3-lib.py）用題目的數字建座標、畫附圖，並把「座標＋題目給的條件＋所求＋答案」記進 REC。
這支程式重新讀所有產生器（課後檢核 a～d、魔王戰、回家作業），對每一筆紀錄：
1. 題目給的每一個條件（長度、角度、縮放、點在線段上、平行、垂直、相似、等角…）用座標檢查同時成立；
2. 所求（長度、角度、比值、周長…）由座標重算，必須等於題目的答案；
3. 有附圖的題目一定要有紀錄；同一張底圖（座標完全相同）不可用在不同數據的題目。
課堂 IRS 的幾何事實另在 scripts/lessons-src/g9-1-3-check.py 核算（例題、隨堂、半完成、錯誤分析的數字與附圖）。
"""
import importlib.util
import json
import sys
from math import atan2, degrees, hypot
from pathlib import Path

from sympy import nsimplify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


raid = load(HERE / 'g9-1-3-raid.py', 'g913raid')
hwm = load(ROOT / 'scripts/homework-src/g9-1-3.py', 'g913hw')
RECS = []
for m in raid.MODS.values():
    RECS += m.L.REC
RECS += hwm.L.REC
TOL = 1e-6


def P(rec, n):
    x, y = rec['P'][n]
    return x, y


def d(rec, a, b):
    (x1, y1), (x2, y2) = P(rec, a), P(rec, b)
    return hypot(x1 - x2, y1 - y2)


def ang(rec, a, v, b):
    (ax, ay), (vx, vy), (bx, by) = P(rec, a), P(rec, v), P(rec, b)
    t = abs(degrees(atan2(ay - vy, ax - vx) - atan2(by - vy, bx - vx))) % 360
    return 360 - t if t > 180 else t


def cross(rec, a, b, c, e):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(rec, a), P(rec, b), P(rec, c), P(rec, e)
    return (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)


def num(v):
    return float(nsimplify(v))


def check_given(rec, g):
    k = g[0]
    if k == 'len':
        return abs(d(rec, g[1], g[2]) - num(g[3])) < TOL
    if k == 'ang':
        return abs(ang(rec, g[1], g[2], g[3]) - num(g[4])) < TOL
    if k == 'scale':
        (ox, oy), r = P(rec, g[1]), num(g[2])
        return all(abs(P(rec, q)[0] - (ox + r * (P(rec, p)[0] - ox))) < TOL and abs(P(rec, q)[1] - (oy + r * (P(rec, p)[1] - oy))) < TOL for p, q in g[3])
    if k == 'on':  # g[1] 在線段 g[2]g[3] 上（端點之間）
        return abs(d(rec, g[2], g[1]) + d(rec, g[1], g[3]) - d(rec, g[2], g[3])) < TOL
    if k == 'par':
        return abs(cross(rec, g[1], g[2], g[3], g[4])) < TOL
    if k == 'perp':
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = (P(rec, n) for n in g[1:5])
        return abs((x2 - x1) * (x4 - x3) + (y2 - y1) * (y4 - y3)) < TOL
    if k == 'similar':  # 多邊形 g[1]∼g[2]（依對應順序），g[2] 的邊是 g[1] 的 g[3] 倍
        A, B, r = g[1], g[2], num(g[3])
        n = len(A)
        ok = all(abs(d(rec, B[i], B[(i + 1) % n]) - r * d(rec, A[i], A[(i + 1) % n])) < TOL for i in range(n))
        return ok and all(abs(ang(rec, A[i - 1], A[i], A[(i + 1) % n]) - ang(rec, B[i - 1], B[i], B[(i + 1) % n])) < TOL for i in range(n))
    if k == 'regular':
        A, s = g[1], num(g[2])
        n = len(A)
        return all(abs(d(rec, A[i], A[(i + 1) % n]) - s) < TOL for i in range(n)) and all(abs(ang(rec, A[i - 1], A[i], A[(i + 1) % n]) - 180 * (n - 2) / n) < TOL for i in range(n))
    if k == 'simtri':  # △g[1]∼△g[2]（依對應順序）：三組角相等
        a, b = g[1], g[2]
        return all(abs(ang(rec, a[i - 1], a[i], a[(i + 1) % 3]) - ang(rec, b[i - 1], b[i], b[(i + 1) % 3])) < TOL for i in range(3))
    if k == 'eqang':
        a, b = g[1], g[2]
        return abs(ang(rec, *a) - ang(rec, *b)) < TOL
    if k == 'diff':  # len(g1g2) − len(g3g4) ＝ g5
        return abs(d(rec, g[1], g[2]) - d(rec, g[3], g[4]) - num(g[5])) < TOL
    raise ValueError(f'不認得的條件 {g}')


def compute(rec, a):
    k = a[0]
    if k == 'len':
        return d(rec, a[1], a[2])
    if k == 'ang':
        return ang(rec, a[1], a[2], a[3])
    if k == 'ratio':
        return d(rec, a[1], a[2]) / d(rec, a[3], a[4])
    if k == 'perim':
        ns = a[1:]
        return sum(d(rec, ns[i], ns[(i + 1) % len(ns)]) for i in range(len(ns)))
    if k == 'diff':
        return d(rec, a[1], a[2]) - d(rec, a[3], a[4])
    if k == 'coord':
        return abs(P(rec, a[1])[0 if a[2] == 'x' else 1] - P(rec, 'O')[0 if a[2] == 'x' else 1])
    if k == 'rectsim':
        s = sorted([d(rec, 'B', 'C'), d(rec, 'A', 'B')])
        t = sorted([d(rec, 'F', 'G'), d(rec, 'E', 'F')])
        return 1 if abs(s[0] / s[1] - t[0] / t[1]) < TOL else 0
    raise ValueError(f'不認得的所求 {a}')


bad, nconds, nasks = [], 0, 0
for rec in RECS:
    for g in rec['given']:
        nconds += 1
        if not check_given(rec, g):
            bad.append(f"{rec['tag']}：條件不成立 {g}")
    if rec['ask']:
        nasks += 1
        got = compute(rec, rec['ask'])
        if abs(got - num(rec['answer'])) > 1e-6:
            bad.append(f"{rec['tag']}：座標重算 {got} ≠ 答案 {rec['answer']}")

# 有附圖的題目一定要有紀錄；不同數據的題目不可共用同一張底圖
items = []
for m in raid.MODS.values():
    for s in m.SLOTS:
        items += [(f"{m.__name__}:{s['id']}", v) for v in s['variants']]
for kind, its in (('attack', raid.new_attack()), ('shield', raid.new_shield()), ('ultimate', raid.new_ultimate())):
    items += [(f'raid-{kind}:{t}', v) for t, v in its]
for t, its, _ in raid.ANALYSIS:
    items += [(f'raid-analysis:{t}', v) for v in its]
nofig_rec = [w for w, v in items if v.get('figure') and not v.get('geo')]
bad += [f'{w}：有附圖但沒有幾何紀錄' for w in nofig_rec]
seen = {}
for w, v in items:
    if not v.get('figure') or not v.get('geo') or not v['geo']['P']:
        continue
    key = json.dumps(v['geo']['P'], sort_keys=True)
    data = (v['stem'] if 'stem' in v else '')
    if key in seen and seen[key][1] != data and seen[key][2] != v['geo']['tag']:
        bad.append(f'{w}：和 {seen[key][0]} 共用同一張底圖')
    seen.setdefault(key, (w, data, v['geo']['tag']))
# 同一張底圖給不同數據：座標相同但題幹數字不同（同一個出題函式、同一組座標）
from collections import defaultdict  # noqa: E402
group = defaultdict(set)
for w, v in items:
    if v.get('figure') and v.get('geo') and v['geo']['P']:
        group[(json.dumps(v['geo']['P'], sort_keys=True), v['geo']['tag'])].add(v['stem'])
shared = [k for k, stems in group.items() if len(stems) > 1 and not k[1].startswith(('a_fact', 'c_ratio', 'b_only', 'c_concept', 'b_prop'))]
bad += [f'{k[1]}：同一組座標畫給 {len(group[k])} 個不同題幹' for k in shared]

print(f'幾何紀錄 {len(RECS)} 筆（課後檢核、魔王戰、回家作業），條件 {nconds} 項、座標重算答案 {nasks} 題')
if bad:
    print('\n'.join(bad[:40]))
    print(f'✗ {len(bad)} 項不成立')
    sys.exit(1)
print('✓ 全部條件同時成立、座標重算的答案都和題目一致；有附圖的題目都有紀錄，沒有不同數據共用底圖')
