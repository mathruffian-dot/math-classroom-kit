r"""九上 1-3 概念題逐條核對：每一個「一定／不一定」的判斷都附反例或證明，並用座標實際驗證。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3-conceptcheck.py
概念題的選項真假在產生器裡是依定義寫的（課後檢核 b_def、b_only、c_concept、d_which，課堂單選／複選，魔王戰判斷＋理由）。
這裡把每一條敘述寫成可檢驗的命題：
- 「一定相似」為真：隨機產生 300 組符合條件的圖形，全部相似（再寫出證明依據）；
- 「一定相似」為假：給一組符合條件、卻不相似的反例；
- 「不一定相似」為真：同時給一組相似的例子與一組不相似的反例；
- 「一定不相似」「一定全等」為假：給一組相似（或不全等）的例子。
最後核對產生器匯出的真假（content/quizzes、content/homework、content/raids、課堂 choices）和這裡算出的一致。
"""
import json
import re
import random
import sys
from math import acos, cos, degrees, hypot, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
random.seed(13)
TOL = 1e-6
ok, bad = 0, []


def expect(c, m):
    global ok
    if c:
        ok += 1
    else:
        bad.append(m)


# ───────── 多邊形相似判定（任意起點、正反兩個方向的對應都試） ─────────
def sides(V):
    return [hypot(V[(i + 1) % len(V)][0] - V[i][0], V[(i + 1) % len(V)][1] - V[i][1]) for i in range(len(V))]


def angles(V):
    n, out = len(V), []
    for i in range(n):
        a, v, b = V[i - 1], V[i], V[(i + 1) % n]
        u, w = (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1])
        out.append(degrees(acos(max(-1, min(1, (u[0] * w[0] + u[1] * w[1]) / (hypot(*u) * hypot(*w)))))))
    return out


def similar(V, W):
    if len(V) != len(W):
        return False
    n = len(V)
    sv, av = sides(V), angles(V)
    for Wd in (W, W[::-1]):
        sw, aw = sides(Wd), angles(Wd)
        for k in range(n):
            s2 = sw[k:] + sw[:k]
            a2 = aw[k:] + aw[:k]
            r = s2[0] / sv[0]
            if all(abs(s2[i] / sv[i] - r) < TOL for i in range(n)) and all(abs(a2[i] - av[i]) < 1e-4 for i in range(n)):
                return True
    return False


def congruent(V, W):
    return similar(V, W) and abs(sum(sides(V)) - sum(sides(W))) < TOL


def poly(n, R=1.0, rot=0.0):
    return [(R * cos(radians(rot + 360 * i / n)), R * sin(radians(rot + 360 * i / n))) for i in range(n)]


def rect(a, b):
    return [(0, 0), (a, 0), (a, b), (0, b)]


def rhombus(s, ang):
    return [(0, 0), (s, 0), (s + s * cos(radians(ang)), s * sin(radians(ang))), (s * cos(radians(ang)), s * sin(radians(ang)))]


def tri(A, B, base=1.0):
    C = 180 - A - B
    ab = base * sin(radians(C)) / sin(radians(A))
    return [(ab * cos(radians(B)), ab * sin(radians(B))), (0, 0), (base, 0)]


def tri_sss(a, b, c):
    x = (c * c - b * b + a * a) / (2 * a)
    return [(x, (c * c - x * x) ** 0.5), (0, 0), (a, 0)]


def para(a, b, ang):
    return [(0, 0), (a, 0), (a + b * cos(radians(ang)), b * sin(radians(ang))), (b * cos(radians(ang)), b * sin(radians(ang)))]


def iso_trap(top, bot, h):
    return [(0, 0), (bot, 0), ((bot + top) / 2, h), ((bot - top) / 2, h)]


def always(gen, why, name):
    """隨機 300 組都相似（證明依據寫在 why）。"""
    for _ in range(300):
        V, W = gen()
        if not similar(V, W):
            bad.append(f'{name}：隨機例子不相似 {V} {W}')
            return False
    expect(True, name)
    return True


def counter(V, W, name):
    expect(not similar(V, W), f'{name}：反例其實相似')
    return not similar(V, W)


def example(V, W, name):
    expect(similar(V, W), f'{name}：例子其實不相似')
    return similar(V, W)


u = random.uniform
EVID = {}
# b_def：「下列哪一組圖形『一定』相似」
EVID['兩個正方形'] = always(lambda: (poly(4, u(.5, 3)), poly(4, u(.5, 3), u(0, 90))), '四個角都是直角、四邊等長，邊的比都相同', '兩個正方形')
EVID['兩個正三角形'] = always(lambda: (poly(3, u(.5, 3)), poly(3, u(.5, 3), u(0, 90))), '三個角都是 60°', '兩個正三角形')
EVID['兩個正六邊形'] = always(lambda: (poly(6, u(.5, 3)), poly(6, u(.5, 3), u(0, 90))), '每個內角 120°、各邊的比相同', '兩個正六邊形')
EVID['兩個長方形'] = not counter(rect(3, 2), rect(2, 2), '長方形 3×2 與 2×2')
EVID['兩個菱形'] = not counter(rhombus(2, 60), rhombus(2, 90), '60° 菱形與正方形')
EVID['兩個等腰三角形'] = not counter(tri(40, 70), tri(100, 40), '頂角 40° 與 100°')
EVID['兩個直角三角形'] = not counter(tri(90, 30), tri(90, 45), '30°-60°-90° 與 45°-45°-90°')
EVID['兩個平行四邊形'] = not counter(rect(3, 2), para(3, 2, 60), '長方形與 60° 平行四邊形')
EVID['兩個等腰梯形'] = not counter(iso_trap(1, 3, 1), iso_trap(1, 3, 3), '高不同的等腰梯形')
EVID['兩個六邊形'] = not counter(poly(6), [(0, 0), (2, 0), (3, 1), (2, 2), (0, 2), (-1, 1)], '正六邊形與不規則六邊形')
EVID['兩個鈍角三角形'] = not counter(tri(100, 40), tri(120, 30), '100°-40°-40° 與 120°-30°-30°')

# b_only／例 3／自我檢核 2：只有角相等、只有邊成比例
counter(rect(3, 2), rect(2, 2), '四組對應角相等但不相似（長方形與正方形）')
example(rect(3, 2), rect(6, 4), '四組對應角相等而且相似（3×2 與 6×4）')
counter(rhombus(2, 60), rhombus(2, 90), '四組對應邊成比例但不相似（菱形與正方形）')
example(rhombus(2, 60), rhombus(3, 60), '四組對應邊成比例而且相似（同角度的菱形）')
counter(rhombus(3, 60), rect(2, 2), '邊長 3、60° 的菱形與邊長 2 的正方形（魔王戰判斷＋理由）')

# c_concept／課堂 c-aa：「目前只知道一組對應角相等」
counter(tri(60, 60), tri(60, 90), '只知道一組 60° 角：正三角形與 30°-60°-90°（「一定相似」為假）')
example(tri(60, 60, 1), tri(60, 60, 2), '只知道一組 60° 角也可能相似（「一定不相似」為假）')
expect(not congruent(tri(60, 60, 1), tri(60, 60, 2)), '「一定全等」為假：相似但大小不同')
always(lambda: (tri(40, 70, u(.5, 3)), tri(40, 70, u(.5, 3))), '頂角 40° 的等腰三角形底角都是 70°（AA）', '頂角 40° 的等腰三角形一定相似')
expect(not congruent(tri(40, 70, 1), tri(40, 70, 2)), '頂角 40° 的等腰三角形不一定全等')
always(lambda: (tri(90, 35, u(.5, 3)), tri(90, 35, u(.5, 3))), '直角＋35°（AA）', '各有 35° 銳角的直角三角形一定相似')
counter(tri_sss(5, 4, 3), tri_sss(34 ** .5, 5, 3), '各有一股長 3 但不相似（3-4-5 與 3-5-√34）')
counter(tri_sss(5, 4, 3), tri_sss(5, 4.8, 1.4), '斜邊都是 5 但不相似（3-4-5 與 1.4-4.8-5）')
counter(tri(90, 30), tri(90, 45), '都有一個直角但不相似')
always(lambda: (lambda A, B: (tri(A, B, u(.5, 3)), tri(A, B, u(.5, 3))))(u(20, 80), u(20, 80)), '三組角相等 ⇒ 相似（AAA，自我檢核 4）', '每組對應角都相等的兩三角形一定相似')


# d_which：給條件判斷依據
def sas_pair():
    A, b, c, k = u(30, 120), u(1, 3), u(1, 3), u(.5, 2)
    P = lambda bb, cc: [(0, 0), (cc, 0), (bb * cos(radians(A)), bb * sin(radians(A)))]  # noqa: E731
    return P(b, c), P(b * k, c * k)


always(sas_pair, '夾角相等、夾邊成比例 ⇒ 相似（SAS，課本 p.54）', 'SAS 條件一定相似')
always(lambda: (lambda a, b, k: (tri_sss(a, b, 2.5), tri_sss(a * k, b * k, 2.5 * k)))(u(1.6, 3), u(1.6, 3), u(.5, 2)), '三組邊成比例 ⇒ 相似（SSS）', 'SSS 條件一定相似')
# SSA：∠B＝∠E、AB:DE＝AC:DF（∠B 不是 AB、AC 的夾角）。同一個 ∠B＝40°、AB＝5、AC＝4 有兩個三角形（AC 繞 A 擺到 BC 上兩個位置）
B0, AB, AC = 40, 5.0, 4.0
A0 = (AB * cos(radians(B0)), AB * sin(radians(B0)))
xs = [A0[0] + s * (AC ** 2 - A0[1] ** 2) ** .5 for s in (1, -1)]
T1, T2 = [A0, (0, 0), (xs[0], 0)], [A0, (0, 0), (xs[1], 0)]
counter(T1, T2, 'SSA：∠B＝40°、AB＝5、AC＝4 的兩個三角形（兩組邊相等、一組非夾角相等，卻不相似）')
example(T1, [(p[0] * 2, p[1] * 2) for p in T1], 'SSA 條件也可能相似（同一個三角形放大）')
# 動動腦 p.55：∠A＝∠D、AB:DE＝BC:EF（∠A 不是 AB、BC 的夾角）——同上，以 A 為角頂
counter(tri_sss(3, 3, 3), [(0, 0), (1, 0), (0, 1)], '只有兩組邊成比例：正三角形與等腰直角三角形（p.56 動動腦）')

# a_fact、a_center、b_prop、c_ratio、c_find、c_corr、d_nest、d_sss_pick、d_sss_angle、b_rects：真假在產生器裡就由座標或數值算出（見 lib）。

# ───────── 匯出檔的真假和這裡的命題一致 ─────────
B = json.loads((ROOT / 'content/quizzes/g9-1-3b.json').read_text(encoding='utf8'))
for s in B['slots']:
    if s['id'] == 'q1':
        for v in s['variants']:
            right = v['options'][v['answer']]
            expect(EVID.get(right) is True, f'b q1：正確選項「{right}」沒有證明')
            for o in v['options']:
                if o != right:
                    expect(EVID.get(o) is False, f'b q1：錯誤選項「{o}」沒有反例')
    if s['id'] == 'q8':
        for v in s['variants']:
            expect('不一定' in v['options'][v['answer']], f"b q8：正解應為「不一定」，現在是「{v['options'][v['answer']]}」")
C = json.loads((ROOT / 'content/quizzes/g9-1-3c.json').read_text(encoding='utf8'))
want_c10 = ['不一定相似', '一定相似，底角都是 70°', '各有一個銳角是 35°']
for s in C['slots']:
    if s['id'] == 'q10':
        for v, w in zip(s['variants'], want_c10):
            expect(v['options'][v['answer']] == w, f"c q10：正解「{v['options'][v['answer']]}」≠「{w}」")
        expect('目前只知道' in s['variants'][0]['stem'], 'c q10-1：題幹要寫「目前只知道一組角相等」')
D = json.loads((ROOT / 'content/quizzes/g9-1-3d.json').read_text(encoding='utf8'))
for s in D['slots']:
    if s['id'] == 'q7':
        for v, w in zip(s['variants'], ['SAS 相似性質', 'SSS 相似性質', '不一定相似']):
            expect(v['options'][v['answer']] == w, f"d q7：正解「{v['options'][v['answer']]}」≠「{w}」")
raid = json.loads((ROOT / 'content/raids/g9-1-3d.json').read_text(encoding='utf8'))
for pool in raid['pools'].values():
    for v in pool:
        if v['id'].startswith('g9-1-3b-q8'):
            expect('不一定' in v['options'][v['answer']], f"魔王戰 {v['id']}：正解應為「不一定」")
# 課堂單選／複選（choices.json 的真假）
for q in json.loads((ROOT / 'scripts/lessons-src/g9-1-3-choices.json').read_text(encoding='utf8')):
    tv = {o['t']: o['v'] for o in q['options']}
    if q['id'] == 'c-aa-q':
        expect(tv['不一定相似'] and not tv['一定相似'] and not tv['一定不相似'], 'c-aa：只知道一組角 ⇒ 不一定相似')
    if q['id'] == 'b-regular-q':
        expect([o['v'] for o in q['options']].count(True) == 1 and EVID['兩個正六邊形'], 'b-regular：正 n 邊形一定相似')
    if q['id'] == 'd-check-q':
        # 第 3 次複審：改成具體數據（規則句與截圖在作答前就拿得到）。真假逐項重算
        truth = [180 - 45 - 75 == 60, 4 * 9 == 6 * 5, 6 * 4 == 8 * 3, similar(tri(50, 60), tri(60, 80))]
        expect(truth == [True, False, True, False] and not similar(tri(50, 60), tri(60, 80)) and similar(tri(50, 60), tri(60, 70)), 'd-check：重算真假應為 是 否 是 否')
        expect([o['v'] for o in q['options']] == truth, f"d-check：選項真假 {[o['v'] for o in q['options']]} 和重算 {truth} 不一致")
    if q['id'] == 'd-mix-q':
        expect(similar(tri(40, 55), tri(40, 85)) and similar(tri(70, 55), tri(70, 55, 5 / 6)) and similar(tri_sss(6, 10, 12), tri_sss(3, 5, 6)), 'd-mix：甲戊、乙丁、丙己相似')
        expect(not similar(tri(40, 55), tri(70, 55)), 'd-mix：甲與丁不相似')
    if q['id'] == 'd-ex7-practice-q':
        base = tri_sss(2, 3, 4)
        expect([similar(base, tri_sss(*x)) for x in ((4, 5, 6), (4, 6, 8), (6, 9, 12))] == [o['v'] for o in q['options']], 'd-ex7 隨堂：(B)(C)')


# ───────── 複審新增 ─────────
# 1. 「只有一組／僅有兩組」會被讀成「已知恰好只有」（那樣答案就是「不相似」）。題目、選項、題幹一律寫「目前只知道…，其餘未知」。
ONLY = re.compile(r'(?<!恰好)(只有一組|僅有兩組|只有兩組|僅有一組)')
texts = []
for x in 'abcd':
    l = json.loads((ROOT / f'content/lessons/g9-1-3{x}.json').read_text(encoding='utf8'))
    for sl in l['slides']:
        a = sl.get('activity') or {}
        texts.append((f'{x} {sl["id"]}', ' '.join([sl.get('title', ''), sl.get('body', ''), a.get('prompt', ''), a.get('explanation', ''), (a.get('rubric') or {}).get('reference', '')] + list(a.get('options') or []))))  # 第 2 次複審：公布後的解析也要掃
        texts += [(f'{x} {sl["id"]} 截圖', f['alt']) for f in sl.get('figures', [])]
    for s2 in json.loads((ROOT / f'content/quizzes/g9-1-3{x}.json').read_text(encoding='utf8'))['slots']:
        texts += [(f'{x} 課後 {s2["id"]}', v['stem'] + ' '.join(v['options']) + v['explanation']) for v in s2['variants']]
    for s2 in json.loads((ROOT / f'content/homework/g9-1-3{x}.json').read_text(encoding='utf8'))['slots']:
        texts += [(f'{x} 作業 {s2["id"]}', v['stem'] + v['answer'] + v['solution']) for v in s2['variants']]
for pool in raid['pools'].values():
    texts += [(f'魔王戰 {v["id"]}', v['stem'] + ' '.join(v['options']) + v['explanation']) for v in pool]
for w, t in texts:
    expect(not ONLY.search(t), f'{w}：「只有／僅有」措辭有兩種讀法，改成「目前只知道…，其餘未知」')
expect(ONLY.search('若兩個三角形中，只有一組對應角相等時') is not None, '回歸案例：課本動動腦的舊措辭要被抓到')
expect(ONLY.search('只有一組角相等，另外兩組角可以不同') is not None, '回歸案例：第 2 次複審 c-aa 公布後解析')
expect(ONLY.search('如果已知恰好只有一組角相等') is None, '「恰好只有」是明確敘述，不算')


# 2. 共用 ∠A 的巢狀圖：兩種配法（順向、交叉）的夾邊都不成比例 ⇒ 確定不相似（若相似，∠A 一定可以對 ∠A）。
#    隨機取 ∠A 驗證：兩個三角形都不相似；並核對課後檢核、作業、魔王戰的答案是「不相似」。
def nest(ad, db, ae, ec, A):
    P0 = (0, 0)
    ab, ac = ad + db, ae + ec
    T1 = [P0, (ab, 0), (ac * cos(radians(A)), ac * sin(radians(A)))]
    T2 = [P0, (ad, 0), (ae * cos(radians(A)), ae * sin(radians(A)))]
    return T1, T2


for data in [(3, 2, 4, 4), (3, 3, 4, 5), (3, 5, 4, 2)]:
    ad, db, ae, ec = data
    ab, ac = ad + db, ae + ec
    none = (ab * ad != ac * ae) and (ab * ae != ac * ad)
    for _ in range(300):
        T1, T2 = nest(*data, u(20, 150))
        if none and similar(T1, T2):
            bad.append(f'巢狀 {data}：兩種配法都不成比例卻相似')
            break
    expect(True, f'巢狀 {data} 隨機角驗證')
for pool in raid['pools'].values():
    for v in pool:
        if v['id'].startswith('g9-1-3d-q1-'):
            ok_ans = v['options'][v['answer']]
            expect(ok_ans != '不一定相似', f'魔王戰 {v["id"]}：巢狀否定變式應為「不相似」')
for s2 in json.loads((ROOT / 'content/homework/g9-1-3d.json').read_text(encoding='utf8'))['slots']:
    if s2['id'] == 'q1':
        for v in s2['variants']:
            expect('不一定' not in v['answer'], f'作業 d q1：答案不可是「不一定」：{v["answer"]}')

print(f'概念題命題 {ok} 項：每條都有反例或證明（隨機 300 組驗證），匯出檔的真假一致')
if bad:
    print('\n'.join(bad))
    print(f'✗ {len(bad)} 項')
    sys.exit(1)
print('✓ 全部通過')
