r"""八上第 5 章：課堂每一格數值答案、每一題單選的 SymPy 核算。

用法：node scripts/lessons-src/g8-5.mjs && python -X utf8 scripts/lessons-src/g8-5-check.py
讀 scripts/lessons-src/g8-5-checks.json（產生器寫出的驗算規格），逐格用 Rational 重算，和課程 JSON 的答案比對：
- rel／cum／cumrel：資料的第 k 組（相對次數＝次數÷全體×100，四捨五入到小數點後第二位）
- below／above：未達第 k 個組界、第 k 個組界以上（含）的次數
- mid：組中點；pct：c 占 n 的百分比；expr：直接算式
- gread／gdiff／gabove／grange：折線圖讀數（第 i 點、第 i 點減前一點、最後一點減第 i 點、第 j 點減第 i 點）
- single：每個選項的真假運算式恰好一個為真，而且就是 correct
另外核對：課程 JSON 裡的答案、items 與 checks 一一對應（沒有漏驗的格子）；課本的官方答案（inventory 的 answer）也重算一次。
"""
import json
import sys
from pathlib import Path

from sympy import Rational, floor, nsimplify, sympify

ROOT = Path(__file__).resolve().parents[2]
spec = json.loads((ROOT / 'scripts/lessons-src/g8-5-checks.json').read_text(encoding='utf8'))
D = spec['data']
C = {k: v['counts'] for k, v in D.items() if 'counts' in v}
G = {k: v['graph']['ys'] for k, v in D.items() if 'graph' in v}
R = Rational


def r2(v):
    return R(floor(R(v) * 100 + R(1, 2)), 100)


def cum(a):
    out, s = [], 0
    for v in a:
        s += v
        out.append(s)
    return out


def argmaxdiff(ys):
    d = [ys[i] - ys[i - 1] for i in range(1, len(ys))]
    m = max(d)
    assert d.count(m) == 1, f'最大的組不唯一：{d}'
    return d.index(m) + 1


def best(graph, i, above):
    """多條累積相對折線：第 i 點（未達）最高的那一條；above＝True 時比 100 減第 i 點（以上（含））最高的那一條。"""
    vals = {name: (100 - ys[i] if above else ys[i]) for name, ys in graph.items()}
    top = max(vals.values())
    names = [n for n, v in vals.items() if v == top]
    assert len(names) == 1, f'並列最高：{vals}'
    second = sorted(vals.values())[-2]
    assert top - second >= 5, f'讀圖近似值的差距不到 5%，課本圖上看不出高低：{vals}'
    return names[0]


def value(c):
    k = c['kind']
    if k in ('rel', 'cum', 'cumrel', 'below', 'above'):
        a = C[c['key']]
        n = sum(a)
        i = c['k']
        return {'rel': lambda: r2(R(a[i] * 100, n)), 'cum': lambda: R(cum(a)[i]), 'cumrel': lambda: r2(R(cum(a)[i] * 100, n)),
                'below': lambda: R(sum(a[:i])), 'above': lambda: R(n - sum(a[:i]))}[k]()
    if k == 'mid':
        return R(c['a'] + c['b'], 2)
    if k == 'pct':
        return r2(R(c['c'] * 100, c['n']))
    if k == 'expr':
        return nsimplify(sympify(c['expr']))
    ys = G[c['key']][c['s']]
    i = c.get('i')
    if k == 'gread':
        return R(ys[i])
    if k == 'gdiff':
        return R(ys[i] - ys[i - 1])
    if k == 'gabove':
        return R(ys[-1] - ys[i])
    if k == 'grange':
        return R(ys[c['j']] - ys[i])
    raise ValueError(k)


bad = 0
n_num = n_single = 0
answers = {}
for lid in ['g8-5a', 'g8-5b', 'g8-5c', 'g8-5d']:
    les = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
    for s in les['slides']:
        a = s.get('activity') or {}
        if a.get('type') == 'numeric':
            if a.get('items'):
                for i, it in enumerate(a['items']):
                    answers[f"{a['id']}#{i + 1}"] = it['answer']
            else:
                answers[a['id']] = a['answer']
        elif a.get('type') == 'single' and a.get('correct'):
            answers[a['id']] = a['correct'][0]
seen = set()
for c in spec['checks']:
    cid = c['id']
    seen.add(cid)
    if cid not in answers:
        print('✗ 課程裡找不到', cid)
        bad += 1
        continue
    if c['kind'] == 'single':
        n_single += 1
        env = dict(C=C, G=G, sum=sum, argmaxdiff=argmaxdiff, best=best, True_=True)
        truths = [bool(eval(t, {'__builtins__': {}}, env)) for t in c['truths']]  # noqa: S307（自己寫的核算運算式）
        if truths.count(True) != 1 or truths.index(True) != c['correct'] or answers[cid] != c['correct']:
            print(f'✗ {cid} 單選真假 {truths}，標的正解 {c["correct"]}')
            bad += 1
        continue
    n_num += 1
    want = value(c)
    got = nsimplify(answers[cid])
    if want != got:
        print(f'✗ {cid}：答案 {answers[cid]}，重算 {want}（{c["kind"]}）')
        bad += 1
missing = set(answers) - seen
for m in sorted(missing):
    print('✗ 沒有驗算規格：', m)
    bad += 1

# 課本官方答案（inventory）重算
inv = json.loads((ROOT / 'content/sources/g8-5-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for it in inv['items']:
    for p in it['problems']:
        t = p['type']
        if t in ('relTable', 'cumTable', 'cumrelTable'):
            a = p['data']
            n = sum(a)
            vals = {'relTable': [r2(R(v * 100, n)) for v in a], 'cumTable': cum(a), 'cumrelTable': [r2(R(v * 100, n)) for v in cum(a)]}[t]
            txt = '、'.join(f'{float(v):g}' if R(v).q != 1 else str(v) for v in vals)
            n_inv += 1
            if txt not in p['answer']:
                print(f'✗ inventory {it["label"]}：重算 {txt}，紀錄 {p["answer"]}')
                bad += 1
        elif t == 'rel':
            n_inv += 1
            if str(r2(R(p['data'][p['group']] * 100, sum(p['data'])))) != p['answer']:
                print(f'✗ inventory {it["label"]}')
                bad += 1
        elif t == 'allTables':
            a = p['data']
            n = sum(a)
            n_inv += 1
            ok = ('累積 ' + '、'.join(map(str, cum(a))) in p['answer'] and '相對 ' + '、'.join(str(R(v * 100, n)) for v in a) in p['answer']
                  and '累積相對 ' + '、'.join(str(R(v * 100, n)) for v in cum(a)) in p['answer'])
            if not ok:
                print(f'✗ inventory {it["label"]}')
                bad += 1
        elif t == 'fromCum':
            ys = p['graph']['cum']
            d = [ys[i] - ys[i - 1] for i in range(1, len(ys))]
            n_inv += 1
            if '、'.join(map(str, d)) not in p['answer']:
                print(f'✗ inventory {it["label"]}：{d}')
                bad += 1
        elif t == 'missing':
            a = p['data']
            known = sum(v for v in a if v is not None)
            n_inv += 1
            if R((200 - known) * 100, 200) != 51:
                print(f'✗ inventory {it["label"]}')
                bad += 1
# 例 2、隨堂（安文、BMI）、自評 2、4 的讀圖答案
g = {k: v['graph']['ys'] for k, v in D.items() if 'graph' in v}
assert g['ex2']['A 款'][2] == 750 and g['ex2']['B 款'][2] == 400 and (750 - 300) - (400 - 100) == 150 and argmaxdiff(g['ex2']['B 款']) == 3
assert g['anwen']['累積'][1] == 10 and 150 - 70 == 80
assert (g['bmi']['男'][2], g['bmi']['女'][2], 100 - g['bmi']['男'][5], 100 - g['bmi']['女'][5]) == (18, 28, 24, 12)
mrt = g['mrt']
assert 100 - mrt['1 月'][2] == 64 and 100 - mrt['2 月'][1] == 90
dd = [abs((mrt['1 月'][i] - mrt['1 月'][i - 1]) - (mrt['2 月'][i] - mrt['2 月'][i - 1])) for i in range(1, 5)]
assert dd.index(max(dd)) == 1 and dd.count(max(dd)) == 1, dd  # 自評 4(3)：10～20 次差距最大（選項只有 0～40 次的四組）
assert R(35 + 25) == 60 and R(1000 * 5, 100) == 50  # 自評 2
assert best(G['yicheng'], 2, False) == '八年級' and best(G['yicheng'], 3, True) == '七年級'  # 例 3
n_inv += 6
print(f"{'✓' if not bad else '✗'} 第 5 章課堂核算：數值 {n_num} 格、單選 {n_single} 題、課本官方答案 {n_inv} 項；{bad} 筆不一致")
sys.exit(1 if bad else 0)
