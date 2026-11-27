r"""九上 3-1 證明與推理：課後檢核、魔王戰、回家作業共用的小工具（附圖、全等判定、數值核對、奇偶核對）。

用法（檔名有連字號，用 importlib 載入）：
    L = load_lib()   # 見各題庫檔開頭
附圖都用題目自己的那一組數字，依實際比例畫（geom.Fig，課本樣式：斜體點名、淡色填色、直角記號、等長記號）。
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin, sqrt, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Integer, Rational, expand, simplify, symbols, sympify  # noqa: E402

from geom import BLUE, LILAC, PEACH, YELLOW, Fig  # noqa: E402

PINK = '#f8d7da'
TEAL = '#cdebe7'
k, m, n, a, b, p = symbols('k m n a b p', integer=True)


# ───────── 平面幾何（數值） ─────────
def P(x, y):
    return (float(x), float(y))


def polar(o, r, deg):
    return (o[0] + r * cos(radians(deg)), o[1] + r * sin(radians(deg)))


def dist(u, v):
    return hypot(v[0] - u[0], v[1] - u[1])


def lerp(u, v, t):
    return (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)


def foot(q, u, v):
    dx, dy = v[0] - u[0], v[1] - u[1]
    t = ((q[0] - u[0]) * dx + (q[1] - u[1]) * dy) / (dx * dx + dy * dy)
    return (u[0] + dx * t, u[1] + dy * t)


def meet(a1, a2, b1, b2):
    x1, y1, x2, y2, x3, y3, x4, y4 = *a1, *a2, *b1, *b2
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def ang(u, v, w):
    """∠uvw（度，0–180）。"""
    t1 = atan2(u[1] - v[1], u[0] - v[0])
    t2 = atan2(w[1] - v[1], w[0] - v[0])
    d = abs(degrees(t1 - t2)) % 360
    return 360 - d if d > 180 else d


def close(x, y, eps=1e-6):
    return abs(float(x) - float(y)) < eps


def tri_sides(pts, t):
    """三角形 t（三個字母）的三邊長，依「對 t[0]、t[1]、t[2] 的邊」排。"""
    A, B, C = (pts[c] for c in t)
    return (dist(B, C), dist(A, C), dist(A, B))


def congruent(pts, t1, t2):
    """依寫的順序對應（t1[i]↔t2[i]），三組對應邊都相等。"""
    return all(close(x, y, 1e-6) for x, y in zip(tri_sides(pts, t1), tri_sides(pts, t2)))


def similar(pts, t1, t2):
    s1, s2 = tri_sides(pts, t1), tri_sides(pts, t2)
    r = s1[0] / s2[0]
    return all(close(x / y, r, 1e-6) for x, y in zip(s1, s2))


def has_side(t, seg):
    return set(seg) <= set(t)


def corresponding(t1, t2, s1, s2):
    """在 t1↔t2 的對應下，邊 s1（t1 的邊）的對應邊是不是 s2。"""
    if not (has_side(t1, s1) and has_side(t2, s2)):
        return False
    img = {t1[i]: t2[i] for i in range(3)}
    return {img[c] for c in s1} == set(s2)


# ───────── 全等性質的判定（由條件的位置決定） ─────────
def criterion(tri, sides=(), angles=(), right=None):
    """tri＝三個頂點字母；sides＝已知對應相等的邊（兩個字母）；angles＝已知對應相等的角（頂點字母）；
    right＝直角的頂點（兩個直角三角形）。回傳 SSS／SAS／ASA／AAS／RHS，不能判定時回傳 None。"""
    S = [frozenset(s) for s in sides]
    A = list(angles)
    if right and right in A and len(S) >= 2:
        hyp = frozenset(set(tri) - {right})
        if hyp in S:
            return 'RHS'
    if len(S) >= 3:
        return 'SSS'
    if len(S) == 2 and len(A) >= 1:
        common = S[0] & S[1]
        if any(common == {v} for v in A):
            return 'SAS'
        return None
    if len(A) >= 2 and len(S) >= 1:
        v1, v2 = A[0], A[1]
        if S[0] == frozenset({v1, v2}):
            return 'ASA'
        return 'AAS'
    return None


# ───────── 附圖 ─────────
def draw(pts, polys=(), segs=(), dashed=(), ticks=(), rights=(), arcs=(), sides=(), at=None, hide=(), W=420, H=250, thick=()):
    """pts＝{名稱: (x, y)}；polys＝[(名稱字串, 填色)]；segs＝['AB', …]；ticks＝[('AB', n)]；rights＝['ADB'（中間的字母是直角頂點）]；
    arcs＝[('BAC', 文字或 None)]（中間字母是頂點）；sides＝[('AB', 文字)]；at＝{名稱: (dx, dy)} 標籤方向；hide＝不標名字的點。"""
    f = Fig(W, H)
    at = at or {}
    P_ = {nm: f.pt(nm, x, y, nm not in hide, at.get(nm)) for nm, (x, y) in pts.items()}
    for names, fill in polys:
        f.poly([P_[c] for c in names], fill=fill)
    for s in segs:
        f.seg(P_[s[0]], P_[s[1]])
    for s in thick:
        f.seg(P_[s[0]], P_[s[1]], width=3, color='#d2541b')
    for s in dashed:
        f.seg(P_[s[0]], P_[s[1]], dash=True, width=1.3)
    for s, cnt in ticks:
        f.ticks(P_[s[0]], P_[s[1]], cnt)
    for r in rights:
        f.right(P_[r[1]], P_[r[0]], P_[r[2]])
    for item in arcs:
        s, text = item[0], item[1]
        r = item[2] if len(item) > 2 else 22
        f.arc(P_[s[1]], P_[s[0]], P_[s[2]], text, r=r)
    for item in sides:
        s, text = item[0], item[1]
        f.side(P_[s[0]], P_[s[1]], text, t=item[2] if len(item) > 2 else 0.5)
    return f.svg()


def deg(x):
    return f'{x}°'


# ───────── 常用的圖形組態（座標） ─────────
def iso_pts(leg=10.0, base=12.0):
    """等腰 △ABC（AB＝AC＝leg、BC＝base），A 在上。"""
    h = sqrt(leg * leg - (base / 2) ** 2)
    return {'A': (0, h), 'B': (-base / 2, 0), 'C': (base / 2, 0)}


def alt_iso(leg, base):
    """例 1：等腰 △ABC，BD⊥AC、CE⊥AB。頂角要是銳角，高的垂足才會落在腰上。"""
    assert 2 * leg * leg > base * base, f'頂角不是銳角：腰 {leg}、底 {base}'
    q = iso_pts(leg, base)
    q['D'] = foot(q['B'], q['A'], q['C'])
    q['E'] = foot(q['C'], q['A'], q['B'])
    return q


def frac_iso(t, leg=10.0, base=9.0):
    """隨堂：D、E 在 AB、AC 上，AD＝t·AB、AE＝t·AC。"""
    q = iso_pts(leg, base)
    q['D'] = lerp(q['A'], q['B'], t)
    q['E'] = lerp(q['A'], q['C'], t)
    return q


def squares(ad, ae):
    """例 2：正方形 ABCD（邊 ad）、AEFG（邊 ae），E 在 AB 上。A 在左上。"""
    A = (0.0, 0.0)
    return {'A': A, 'B': (0, -ad), 'C': (ad, -ad), 'D': (ad, 0), 'E': (0, -ae), 'F': (-ae, -ae), 'G': (-ae, 0)}


def rect_ex3(ab, be, ec):
    """例 3：長方形 ABCD（AB＝ab，BC＝be＋ec），E 在 BC 上，∠AEF＝90°，F 在 CD 上。"""
    A, B = (0.0, float(ab)), (0.0, 0.0)
    E, C = (float(be), 0.0), (float(be + ec), 0.0)
    D = (C[0], A[1])
    cf = be * ec / ab
    return {'A': A, 'B': B, 'C': C, 'D': D, 'E': E, 'F': (C[0], float(cf))}


def eq_apq(s, bp):
    """例 3 隨堂：正 △ABC（邊 s），P 在 BC 上（BP＝bp），∠APQ＝60°，Q 在 AC 上。"""
    B, C = (0.0, 0.0), (float(s), 0.0)
    A = (s / 2, s * sqrt(3) / 2)
    Pp = (float(bp), 0.0)
    cq = bp * (s - bp) / s
    Q = lerp(C, A, cq / s)
    return {'A': A, 'B': B, 'C': C, 'P': Pp, 'Q': Q}


def fold_pts(s):
    """例 5：正方形 ABCD 摺紙（邊 s），P、Q 為 AD、BC 中點，E 在 PQ 上（BE＝BC），R 在 CD 上（BR 為摺痕）。"""
    B, C, D, A = (0.0, 0.0), (float(s), 0.0), (float(s), float(s)), (0.0, float(s))
    return {'A': A, 'B': B, 'C': C, 'D': D, 'P': (s / 2, s), 'Q': (s / 2, 0.0), 'E': (s / 2, s * sqrt(3) / 2), 'R': (float(s), s * tan(radians(30)))}


# ───────── 奇偶、倍數（SymPy＋窮舉核對） ─────────
RANGE = range(-30, 31)


def parity_of(expr, var=None):
    """整數 var 代入 −30～30：回傳 'odd'／'even'／'both'。"""
    e = sympify(expr)
    var = var or sorted(e.free_symbols, key=str)[0]
    vals = {int(e.subs(var, v)) % 2 for v in RANGE}
    return 'odd' if vals == {1} else 'even' if vals == {0} else 'both'


def parity_of2(expr, v1, v2):
    e = sympify(expr)
    vals = {int(e.subs({v1: x, v2: y})) % 2 for x in range(-12, 13) for y in range(-12, 13)}
    return 'odd' if vals == {1} else 'even' if vals == {0} else 'both'


def always_multiple(expr, d, var=k, lo=1, hi=60):
    e = sympify(expr)
    return all(int(e.subs(var, v)) % d == 0 for v in range(lo, hi))


def same(e1, e2):
    return simplify(expand(sympify(e1) - sympify(e2))) == 0


def covers(expr, target, var=k):
    """expr（var 是整數）恰好表示 −20～20 內所有 target 類的數（target：'odd'／'even'）。"""
    e = sympify(expr)
    got = {int(e.subs(var, v)) for v in range(-60, 61)}
    want = {x for x in range(-20, 21) if (x % 2 == 1) == (target == 'odd')}
    inside = {x for x in got if -20 <= x <= 20}
    return inside == want


PAR = {'odd': '奇數', 'even': '偶數', 'both': '都有可能'}
