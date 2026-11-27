r"""九上 1-3 縮放與相似：課程數值答案、盤點表官方答案、課堂幾何事實、單選真假與截圖的核算。

用法：python -B -X utf8 scripts/lessons-src/g9-1-3-check.py
1. 課程 IRS 數值題（g9-1-3-checks.json，由 g9-1-3.mjs 產生）：驗算式用 SymPy 算出，和答案字串比較。
2. 盤點表（content/sources/g9-1-3-inventory.json）可計算的官方答案。
3. 課堂幾何事實：用 SymPy 精確座標重建例題、隨堂、半完成、錯誤分析與示範的圖形，確認題目給的數據同時成立（三角形存在、
   平行、等角、相似），再由座標重算答案。
4. 單選／複選（g9-1-3-choices.json）：每題恰一個（單選）正確選項，而且和 correct 一致；每個選項都有理由。
5. 課程與盤點表用到的截圖都存在。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Point, Rational, Segment, Triangle, acos, nsimplify, pi, simplify, sqrt

ROOT = Path(__file__).resolve().parents[2]
R = Rational
NS = dict(sqrt=sqrt, Rational=Rational)
ok = 0


def val(ans):
    if '/' in ans:
        a, b = ans.split('/')
        return Rational(int(a), int(b))
    return nsimplify(ans)


def same(a, b):
    return simplify(nsimplify(a) - nsimplify(b)) == 0


def expect(cond, msg):
    global ok
    assert cond, msg
    ok += 1


# 1. 課程數值題
for c in json.loads((ROOT / 'scripts/lessons-src/g9-1-3-checks.json').read_text(encoding='utf8')):
    got = eval(c['check'], dict(NS))
    expect(same(got, val(c['answer'])), f"{c['id']}：答案 {c['answer']} ≠ 驗算 {got}")

# 2. 盤點表官方答案
inv = json.loads((ROOT / 'content/sources/g9-1-3-inventory.json').read_text(encoding='utf8'))
want = {'seg-p': [4, 1, 2], 'ex2': [R(5, 2), 108], 'ex2-p': [12, 12, 150], 'sim-p1': [2, 2, 2], 'ex3-p': [R(3, 5), R(3, 10)], 'ex4': [65, 155, R(20, 3)], 'ex4-p': [120, 17],
        'ex5': [9], 'ex5-p': [14, 12], 'ex6': [6], 'ex6-p': [14], 'ex7': [R(1, 2)] * 3, 'sa2': [1], 'sa4': [R(9, 2)], 'sa5': [6]}
for it in inv['items']:
    chk = it.get('check')
    if not chk:
        continue
    w = want[it['id']]
    expect(len(chk) == len(w), f"盤點 {it['id']} 驗算式數量")
    for k, (c, x) in enumerate(zip(chk, w)):
        expect(same(eval(c, dict(NS)), x), f"盤點 {it['id']}#{k + 1}")


# 3. 課堂幾何事實（精確座標）
def tri(a, b, c):
    """BC＝a、CA＝b、AB＝c 的三角形（三角不等式），B(0,0)、C(a,0)。"""
    a, b, c = map(nsimplify, (a, b, c))
    assert a < b + c and b < a + c and c < a + b, f'構不成三角形 {a},{b},{c}'
    x = (c ** 2 - b ** 2 + a ** 2) / (2 * a)
    return Point(x, sqrt(c ** 2 - x ** 2)), Point(0, 0), Point(a, 0)


def on_ray(P0, Q, t):
    return Point(P0.x + (Q.x - P0.x) * t, P0.y + (Q.y - P0.y) * t)


def angle(v, a, b):
    u, w = a - v, b - v
    return acos(simplify((u.x * w.x + u.y * w.y) / (sqrt(u.x ** 2 + u.y ** 2) * sqrt(w.x ** 2 + w.y ** 2))))


def eqang(x, y):
    return abs(float(x - y)) < 1e-9


# 例 5：AD＝DE＝6、AE＝4、EC＝2，DE // BC ⇒ BC＝9
A, D, E = tri(6, 4, 6)  # tri(a,b,c) 的 BC→DE＝6、CA→EA＝4、AB→AD＝6
B, C = on_ray(A, D, R(6, 4)), on_ray(A, E, R(6, 4))
expect(same(A.distance(E) + E.distance(C), A.distance(C)) and same(E.distance(C), 2) and Segment(D, E).is_parallel(Segment(B, C)), '例 5 條件')
expect(same(B.distance(C), 9), '例 5 BC＝9')
# 半完成 c：AD＝3、DB＝2、DE＝6 ⇒ BC＝10（任一三角形；縮放 5/3）
A, D, E = tri(6, 5, 3)
B, C = on_ray(A, D, R(5, 3)), on_ray(A, E, R(5, 3))
expect(same(D.distance(B), 2) and same(B.distance(C), 10), '半完成 c BC＝10')
# 例 5 隨堂：∠B＝∠AED，AD＝2、AE＝4、EC＝3 ⇒ AB＝14、BD＝12；示範 4、5、3 ⇒ 10、6；錯誤分析 4、6、4 ⇒ 15、11
for ad, ae, ec, ab, bd in [(2, 4, 3, 14, 12), (4, 5, 3, 10, 6), (4, 6, 4, 15, 11)]:
    ac = ae + ec
    A = Point(0, 0)
    Bp, Cp = Point(ab, 0), Point(R(ac) * R(3, 5), R(ac) * R(4, 5))  # ∠A 的 cos＝3/5
    Dp, Ep = on_ray(A, Bp, R(ad, ab)), on_ray(A, Cp, R(ae, ac))
    expect(eqang(angle(Bp, A, Cp), angle(Ep, A, Dp)), f'∠B＝∠AED（{ad},{ae},{ec}）')
    expect(same(Dp.distance(Bp), bd), f'BD＝{bd}')
# 交錯練習（自我評量 4）：長方形 AB＝6、AD＝8，AE ⊥ BD ⇒ BE＝9/2
Bq, Cq, Aq, Dq = Point(0, 0), Point(8, 0), Point(0, 6), Point(8, 6)
Eq = Point(R(9, 2), 0)
expect(same((Eq - Aq).dot(Dq - Bq), 0), '自我評量 4：AE ⊥ BD')
# 例 6 與 SAS 半完成、隨堂：三角形存在、相似比
D6, B6, C6 = tri(5, 3, 5)  # △DBC：BC＝5、CD＝3、DB＝5（例 6 的 CB＝BD＝5、CD＝3）
A6, E6 = on_ray(B6, C6, -2), on_ray(B6, D6, -2)  # 對頂方向延長 2 倍：AB＝BE＝10
expect(same(B6.distance(A6), 10) and same(B6.distance(E6), 10) and same(A6.distance(E6), 6), '例 6：AB＝BE＝10、CD＝3 ⇒ AE＝6')
for (ad, db, ae, ec, de, bc) in [(6, 4, 5, 7, 4, 8)]:  # d 半完成
    A, Dp, Ep = tri(de, ae, ad)
    Bp, Cp = on_ray(A, Dp, R(ad + db, ad)), on_ray(A, Ep, R(ae + ec, ae))
    expect(same(A.distance(Bp) / A.distance(Ep), A.distance(Cp) / A.distance(Dp)), 'd 半完成 SAS 比例')
    # △ABC∼△AED：BC＝2 ED
    Bm, Cm = on_ray(A, Ep, 2), on_ray(A, Dp, 2)
    expect(same(Bm.distance(Cm), bc), 'd 半完成 BC＝8')
for ab, bc, ac, cd, ce, de in [(7, 3, 5, 10, 6, 14), (6, 4, 5, 20, 16, 24)]:  # 例 6 隨堂與示範
    A, B, C = tri(bc, ac, ab)  # BC 在底
    D_, E_ = on_ray(C, A, -R(cd, ac)), on_ray(C, B, -R(ce, bc))
    expect(same(D_.distance(E_), de), f'例 6 隨堂型 DE＝{de}')
# 例 7：AB＝3、BC＝12、CD＝10、AD＝5、BD＝6，SSS 比 1:2，∠A＝∠BDC
D7, B7, C7 = tri(12, 10, 6)  # △DBC：BC＝12、CD＝10、DB＝6
expect(same(Triangle(D7, B7, C7).angles[D7] * 0, 0), '例 7 △DBC 存在')
Aa, Ba, Da = tri(6, 5, 3)  # △ABD：BD＝6 底、DA＝5、AB＝3 → 頂點 A
expect(eqang(angle(Aa, Ba, Da), angle(D7, B7, C7)), '例 7：∠A＝∠BDC')
# 挑錯題：∠A＝80°、∠B＝70° ⇒ ∠C＝30°；小翊 ∠D＝80°、∠F＝30° 為 AA
expect(180 - 80 - 70 == 30, '挑錯題 ∠C＝30°')
# 例 4 四邊形：∠A＝90、∠B＝65、∠C＝50 ⇒ ∠D＝155，AB＝6、BC＝10、相似比 2/3 ⇒ FG＝20/3
expect(360 - 90 - 65 - 50 == 155 and same(10 * R(4, 6), R(20, 3)), '例 4')
# a 堂：正多邊形內角
for n, a in [(5, 108), (8, 135), (12, 150), (6, 120)]:
    expect(same(R(180 * (n - 2), n), a), f'正 {n} 邊形內角 {a}')

# 4. 單選／複選的逐選項真假
for q in json.loads((ROOT / 'scripts/lessons-src/g9-1-3-choices.json').read_text(encoding='utf8')):
    truth = [o['v'] for o in q['options']]
    expect(all(o['why'] for o in q['options']), f"{q['id']} 每個選項都要有理由")
    if q['type'] == 'single':
        expect(truth.count(True) == 1, f"{q['id']} 單選恰一個正確")
lessons = {x: json.loads((ROOT / 'content/lessons' / f'g9-1-3{x}.json').read_text(encoding='utf8')) for x in 'abcd'}
for l in lessons.values():
    for s in l['slides']:
        a = s.get('activity') or {}
        if a.get('type') in ('single', 'multiple') and a.get('correct'):
            q = next(q for q in json.loads((ROOT / 'scripts/lessons-src/g9-1-3-choices.json').read_text(encoding='utf8')) if q['id'] == a['id'])
            expect([i for i, o in enumerate(q['options']) if o['v']] == a['correct'], f"{a['id']} correct 與真假表一致")

# 預測頁不設正解（只看分布）：不可有 correct
for l in lessons.values():
    for s in l['slides']:
        if s.get('phase') == '預測':
            expect(not (s.get('activity') or {}).get('correct'), f"{s['id']} 預測頁不設正解")


# 6. 文字標示（相似性質、角的理由）由數據自動判斷後比對：每頁逐行算式中寫的（AA）／（SAS）／（SSS）、同位角／對頂角
def prop(n_ang, ratios, included):
    """n_ang：已知相等的角數；ratios：已知的對應邊比（兩兩比較）；included：相等的角是否夾在兩組成比例的邊之間。"""
    eq = len(ratios) >= 2 and all(same(r, ratios[0]) for r in ratios)
    if n_ang >= 2:
        return 'AA'
    if len(ratios) == 3 and eq:
        return 'SSS'
    if n_ang == 1 and len(ratios) == 2 and eq and included:
        return 'SAS'
    return None


LABEL_DATA = {  # 頁面 → (相等角數, 對應邊比, 夾角?, 期望的角理由)
    'c-ex5': (2, [], False, '同位角'),          # DE // BC：兩組同位角
    'c-semi': (2, [], False, None),
    'c-ex5-practice': (2, [], False, None),      # 共用 ∠A＋∠B＝∠AED
    'c-mix': (2, [], False, None),               # 同角的餘角＋直角
    'd-ex6': (1, [R(10, 5), R(10, 5)], True, '對頂角'),
    'd-semi': (1, [R(10, 5), R(12, 6)], True, None),
    'd-ex6-practice': (1, [R(5, 20), R(4, 16)], True, '對頂角'),
    'd-ex7': (0, [R(3, 6), R(5, 10), R(6, 12)], False, None),
    'a-angle': (0, [], False, '同位角'),
}
for l in lessons.values():
    for s in l['slides']:
        if s['id'] not in LABEL_DATA:
            continue
        text = ' '.join(sh.get('text', '') for sh in (s.get('interactive') or {}).get('shapes', []) if sh.get('type') == 'text') + ' ' + ' '.join((s.get('interactive') or {}).get('steps', []))
        n_ang, ratios, inc, why = LABEL_DATA[s['id']]
        want = prop(n_ang, ratios, inc)
        got = set(re.findall(r'(?:（|：|，)(AA|SAS|SSS)(?![A-Z])', text))
        if want:
            expect(got == {want}, f"{s['id']}：寫的是 {got}，由數據判斷應為 {want}")
        else:
            expect(not got, f"{s['id']}：不該標相似性質 {got}")
        if why:
            expect(why in text, f"{s['id']}：理由應有「{why}」")

# 5. 截圖存在
crops = set()
for l in lessons.values():
    for s in l['slides']:
        for f in s.get('figures', []):
            crops.add(f['src'].split('/')[-1][:-4])
for it in inv['items']:
    for c in re.split('、', it.get('crop', '')):
        if c:
            crops.add(c)
for c in sorted(crops):
    expect((ROOT / 'public/lesson-assets/g9-1-3' / f'{c}.png').exists(), f'截圖 {c}.png 不存在')

print(f'✓ g9-1-3 核算 {ok} 項全部通過')
