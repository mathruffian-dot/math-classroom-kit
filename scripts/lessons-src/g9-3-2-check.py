r"""九上 3-2 三角形的外心、內心與重心：課程數值答案、盤點表官方答案、幾何事實與截圖的核算。

用法：python -B -X utf8 scripts/lessons-src/g9-3-2-check.py
1. 課程 IRS 數值題（g9-3-2-checks.json，由 g9-3-2.mjs 產生）：驗算式用 SymPy 算出，和答案字串（可含 √、分數）比較。
2. 盤點表（content/sources/g9-3-2-inventory.json）可計算的官方答案。
3. 幾何事實：用座標（SymPy 精確值）重算外接圓半徑、內切圓半徑、重心分割的面積，和課本／示範的數字比對。
4. 課程與盤點表用到的截圖都存在。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Eq, Point, Polygon, Rational, Triangle, nsimplify, simplify, solve, sqrt, symbols

ROOT = Path(__file__).resolve().parents[2]
x, r = symbols('x r')
def incircle_r(a, b, c):
    """三邊 a、b、c 的內切圓半徑（海龍公式求面積，r＝2面積÷周長），精確值。"""
    a, b, c = (nsimplify(t) for t in (a, b, c))
    s = (a + b + c) / 2
    return simplify(sqrt(s * (s - a) * (s - b) * (s - c)) / s)


def circum_R(a, b, c):
    """三邊 a、b、c 的外接圓半徑（R＝abc÷4面積），精確值。"""
    a, b, c = (nsimplify(t) for t in (a, b, c))
    s = (a + b + c) / 2
    return simplify(a * b * c / (4 * sqrt(s * (s - a) * (s - b) * (s - c))))


NS = dict(sqrt=sqrt, Rational=Rational, solve=solve, Eq=Eq, x=x, r=r, incircle_r=incircle_r, circum_R=circum_R)
ok = 0


def val(ans):
    s = ans.replace('√', '*sqrt(').replace('°', '')
    s = re.sub(r'sqrt\((\d+)', r'sqrt(\1)', s)
    s = s.lstrip('*')
    return nsimplify(eval(s, dict(NS)))


def same(a, b):
    return simplify(nsimplify(a) - nsimplify(b)) == 0


def expect(cond, msg):
    global ok
    assert cond, msg
    ok += 1


# 1. 課程數值題
for c in json.loads((ROOT / 'scripts/lessons-src/g9-3-2-checks.json').read_text(encoding='utf8')):
    got = eval(c['check'], dict(NS))
    expect(same(got, val(c['answer'])), f"{c['id']}：答案 {c['answer']} ≠ 驗算 {got}")

# 2. 盤點表官方答案
inv = json.loads((ROOT / 'content/sources/g9-3-2-inventory.json').read_text(encoding='utf8'))
nums = {
    'ex1': [130], 'ex1-p1': [50], 'ex1-p2': [120], 'ex1-p3': [60], 'ex2': [140], 'ex2-p': [70, 110], 'ex3': [5], 'ex3-p': [18 * sqrt(3)],
    'ex4': [Rational(169, 10)], 'ex4-p': [Rational(25, 8)], 'ex5': [130], 'ex5-p1': [140], 'ex5-p2': [120], 'ex6-p': [10], 'ex7-p': [3], 'ex8-p': [4],
    'centroid-p': [30], 'ex9-p': [Rational(1, 6)], 'ex10': [8], 'ex10-p': [2], 'ex11-1': [30], 'ex11-2': [Rational(1, 12)], 'ex11-p': [36], 'ex12': [4], 'ex12-p': [30],
    'sa1': [8, 32], 'sa2': [5, 2], 'sa3': [15], 'sa4': [48, 16], 'sa5': [18, Rational(4, 5)], 'sa6': [2 * sqrt(3) / 3], 'literacy': [25, 10 * sqrt(3)],
}
for it in inv['items']:
    chk = it.get('check')
    if not chk:
        continue
    chks = chk if isinstance(chk, list) else [chk]
    want = nums[it['id']]
    for k, (c, w) in enumerate(zip(chks, want)):
        if ':' in c and c.split(':')[0].strip() in ('x', 'r'):
            v, eq = c.split(':', 1)
            lhs, rhs = eq.split('==')
            sols = [s for s in solve(Eq(eval(lhs, dict(NS)), eval(rhs, dict(NS))), symbols(v.strip())) if s.is_real]
            got = sols[0]
        else:
            got = eval(c, dict(NS))
        expect(same(got, w), f"盤點 {it['id']}#{k + 1}：{got} ≠ {w}")
    expect(len(chks) == len(want), f"盤點 {it['id']} 驗算式數量")


# 3. 幾何事實（座標）
def P(a, b):
    return Point(nsimplify(a), nsimplify(b))


def R_circ(A, B, C):
    return simplify(Triangle(A, B, C).circumradius)


def r_in(A, B, C):
    return simplify(Triangle(A, B, C).inradius)


def iso(leg, base):
    h = sqrt(leg ** 2 - Rational(base, 2) ** 2)
    return P(0, h), P(-Rational(base, 2), 0), P(Rational(base, 2), 0)


expect(same(R_circ(*iso(13, 24)), Rational(169, 10)), '例 4 半徑')
expect(same(R_circ(*iso(5, 6)), Rational(25, 8)), '例 4 隨堂半徑')
expect(same(R_circ(*iso(13, 10)), Rational(169, 24)), '半完成（13、13、10）')
expect(same(R_circ(*iso(10, 16)), Rational(25, 3)), '例 4 隨堂示範（10、10、16）')
expect(same(r_in(*iso(10, 12)), 3), '例 7 隨堂內切圓半徑')
expect(same(r_in(*iso(13, 10)), Rational(10, 3)), '例 7 隨堂示範')
expect(same(r_in(P(0, 0), P(14, 0), P(5, 12)), 4), '13、14、15 的內切圓半徑')
expect(same(Triangle(P(0, 0), P(14, 0), P(5, 12)).area, 84), '13、14、15 的面積')
for a, b in [(6, 8), (8, 15), (10, 24), (5, 12)]:
    c = sqrt(a * a + b * b)
    expect(same(r_in(P(0, 0), P(a, 0), P(0, b)), (a + b - c) / 2), f'直角三角形 {a}、{b} 的 r＝(a＋b－c)/2')
# 例 3 隨堂：OC＝BC＝6 → ∠B＝60°，面積 18√3；示範 4 → 8√3
for k, area in [(6, 18 * sqrt(3)), (4, 8 * sqrt(3))]:
    A, B, C = P(0, k * sqrt(3)), P(-k, 0), P(0, 0)
    O = Triangle(A, B, C).circumcenter
    expect(same(O.distance(C), k) and same(abs(Triangle(A, B, C).area), area), f'例 3 隨堂（{k}）')
# 內心面積比（例 6 隨堂：∠C＝90°、AB＝10、BC＝8）
A, B, C = P(0, 6), P(-8, 0), P(0, 0)
I = Triangle(A, B, C).incenter
expect(same(abs(Polygon(A, B, I).area), 10), '例 6 隨堂 △ABI＝10')
A, B, C = P(0, 5), P(-12, 0), P(0, 0)
I = Triangle(A, B, C).incenter
expect(same(abs(Polygon(A, B, I).area), 13), '例 6 隨堂示範 △ABI＝13')
# 重心分割的面積（例 10 與隨堂）
A, B, C = P(-8, 0), P(0, 0), P(0, 6)
G = Triangle(A, B, C).centroid
expect(same(abs(Polygon(A, C, G).area), 8), '例 10 △ACG＝8')
for leg, base, want in [(5, 6, 2), (13, 10, 10)]:
    A, B, C = iso(leg, base)
    G = Triangle(A, B, C).centroid
    E = Point((A.x + C.x) / 2, (A.y + C.y) / 2)
    expect(same(abs(Polygon(A, G, E).area), want), f'例 10 隨堂 △AGE（{leg}、{base}）')
# 例 11：平行四邊形 A(0,6) B(-3,0) C(9,0) D(12,6)：△AGO／平行四邊形＝1/12，BG＝2OG
A, B, C, D = P(0, 6), P(-3, 0), P(9, 0), P(12, 6)
O = Point((A.x + C.x) / 2, (A.y + C.y) / 2)
E = Point((B.x + C.x) / 2, (B.y + C.y) / 2)
from sympy import Line  # noqa: E402

G = Line(A, E).intersection(Line(B, D))[0]
pg = abs(Polygon(A, B, C, D).area)
expect(same(abs(Polygon(A, G, O).area) / pg, Rational(1, 12)), '例 11 △AGO 占 1/12')
expect(same(B.distance(G), 2 * G.distance(O)), '例 11 BG＝2OG')
E2 = Point((C.x + D.x) / 2, (C.y + D.y) / 2)
G2 = Line(A, E2).intersection(Line(B, D))[0]
expect(same(abs(Polygon(G2, D, E2).area) / pg, Rational(1, 12)), '例 11 隨堂 △GDE 占 1/12（面積 3 → 36）')
# 例 12：直角三角形斜邊中點是外心，EG＝⅓EB
A, B, C = P(0, 12), P(0, 0), P(-sqrt(24 ** 2 - 144), 0)
G = Triangle(A, B, C).centroid
E = Point((A.x + C.x) / 2, (A.y + C.y) / 2)
expect(same(E.distance(G), 4) and same(E.distance(B), 12), '例 12 EG＝4')
# 角度（浮點數值）：外心 ∠BOC＝2∠A（銳角）、360°－2∠A（鈍角）；內心 ∠BIC＝90°＋½∠A
import math  # noqa: E402


def fang(v, a, b):
    u, w = (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1])
    return math.degrees(math.acos((u[0] * w[0] + u[1] * w[1]) / (math.hypot(*u) * math.hypot(*w))))


for a_deg, b_deg in [(65, 55), (110, 40), (70, 60), (52, 70), (80, 60), (100, 30), (50, 70)]:
    c_deg = 180 - a_deg - b_deg
    s = lambda d: math.sin(math.radians(d))
    A_, B_ = (0.0, 0.0), (s(c_deg), 0.0)
    C_ = (s(b_deg) * math.cos(math.radians(a_deg)), s(b_deg) * s(a_deg))
    T = Triangle(Point(*A_), Point(*B_), Point(*C_))
    O, I = T.circumcenter.evalf(), T.incenter.evalf()
    boc = fang((float(O.x), float(O.y)), B_, C_)
    expect(abs(boc - (2 * a_deg if a_deg < 90 else 360 - 2 * a_deg)) < 1e-6, f'∠A＝{a_deg}° 的 ∠BOC')
    expect(abs(fang((float(I.x), float(I.y)), B_, C_) - (90 + a_deg / 2)) < 1e-6, f'∠A＝{a_deg}° 的 ∠BIC')

# 4. 截圖
figs = set()
for f in (ROOT / 'content/lessons').glob('g9-3-2*.json'):
    for s in json.loads(f.read_text(encoding='utf8'))['slides']:
        for g in s.get('figures', []):
            figs.add(g['src'])
for it in inv['items']:
    for c in ([it['crop']] if isinstance(it.get('crop'), str) else it.get('crop', [])):
        figs.add(f'g9-3-2/{c}.png')
for src in sorted(figs):
    expect((ROOT / 'public/lesson-assets' / src).exists(), f'截圖不存在：{src}')

print(f'✓ g9-3-2 核算 {ok} 項全部通過')
