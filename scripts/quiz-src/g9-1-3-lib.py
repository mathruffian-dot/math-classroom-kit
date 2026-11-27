r"""九上 1-3 縮放與相似：課後檢核、魔王戰、回家作業共用的出題函式與附圖。

每個出題函式用同一組數字：先建出座標（照題目的數字），再畫附圖、算答案、出四個選項（第 1 個正確）與解析，
以及回家作業的手寫版（item['hw']＝dict(stem, answer, solution, space)）。
每一題都把「附圖座標＋題目給的條件＋所求＋答案」記進 REC（item['geo']），由 g9-1-3-geomcheck.py 逐題用座標
驗證所有條件同時成立、再從座標重算答案。「哪一個正確」類的選項真假都由數值（SymPy）或座標判斷，不手填。
範圍：1-3 縮放、相似多邊形、AA／SAS／SSS 相似性質；先備是比例式、平行線截比例線段（1-2）、內角和、全等性質。
不用 1-4 的對應高、面積比、影子測量、三角比。
"""
import sys
from math import acos, atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, nsimplify, simplify  # noqa: E402

from geom import BLUE, INK, LILAC, PEACH, YELLOW, Fig  # noqa: E402
from quizlib import raw, statement, value, with_figure  # noqa: E402

R = Rational
GREEN = '#dcefd8'
RED = '#d2541b'


def OL(s):
    s = s.replace("'", r'^{\prime}')
    return rf'\overline{{{s}}}'


def T(s):
    return rf'\triangle {s}'


def AN(s):
    return rf'\angle {s}'


def SIMT(a, b):
    return rf'$\triangle {a}\sim\triangle {b}$'


# ───────── 數值與選項 ─────────
def tex(v):
    v = nsimplify(v)
    if v.is_rational:
        return str(v.p) if v.q == 1 else rf'\dfrac{{{v.p}}}{{{v.q}}}'
    raise ValueError(v)


def lab(v):
    v = nsimplify(v)
    if v.is_rational:
        if v.q == 1:
            return str(v.p)
        d = float(v)
        return f'{d:g}' if abs(d * 10 - round(d * 10)) < 1e-9 else f'{v.p}/{v.q}'
    raise ValueError(v)


def N(v, unit=''):
    return raw(f'${tex(v)}$' + (f' {unit}' if unit else ''), nsimplify(v))


def D(v):
    return raw(rf'${tex(v)}^\circ$', nsimplify(v))


def pick(correct, cands, mk=N, hi=None):
    """正確答案＋依序取 3 個不同、為正（且 < hi）的錯誤答案。"""
    correct = nsimplify(correct)
    out, seen = [mk(correct)], [correct]
    # 常見錯法用完還不夠時，補「差一點」的數（例如算錯一步）
    for c in list(cands) + [correct + 1, correct * 2, correct + 2, correct - 1, correct + 3]:
        c = nsimplify(c)
        if c > 0 and (hi is None or c < hi) and all(simplify(c - s) != 0 for s in seen):
            out.append(mk(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def dpick(correct, cands):
    return pick(correct, cands, D, 180)


def hw(item, stem, answer, solution, space=2):
    item['hw'] = dict(stem=stem, answer=answer, solution=solution, space=space)
    return item


def truth_first(stem, opts, exp):
    """opts＝[(文字, 真假)]，真假由程式算出；把唯一為真的移到第一個（check_item 再確認恰一個）。"""
    tr = [o for o in opts if o[1]]
    assert len(tr) == 1, f'{stem}：恰一個正確選項 {[o[1] for o in opts]}'
    return statement(stem, [tr[0]] + [o for o in opts if not o[1]], exp)


# ───────── 座標 ─────────
class P2:
    __slots__ = ('x', 'y')

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)


def pt(x, y):
    return P2(x, y)


def polar(a, r, deg):
    return pt(a.x + r * cos(radians(deg)), a.y + r * sin(radians(deg)))


def dist(p, q):
    return hypot(p.x - q.x, p.y - q.y)


def lerp(a, b, t):
    return pt(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t)


def scl(o, p, r):
    return pt(o.x + r * (p.x - o.x), o.y + r * (p.y - o.y))


def meet(a, b, c, d):
    x1, y1, x2, y2, x3, y3, x4, y4 = a.x, a.y, b.x, b.y, c.x, c.y, d.x, d.y
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return pt(x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def angle(v, a, b):
    t = abs(degrees(atan2(a.y - v.y, a.x - v.x) - atan2(b.y - v.y, b.x - v.x))) % 360
    return 360 - t if t > 180 else t


def tri_sides(a, b, c, rot=0.0):
    """BC＝a、CA＝b、AB＝c，B(0,0)、C(a,0)，A 在上方（rot：整個三角形繞 B 轉幾度）。"""
    assert a < b + c and b < a + c and c < a + b, f'構不成三角形 {a},{b},{c}'
    x = (c * c - b * b + a * a) / (2 * a)
    A, B, C = pt(x, (c * c - x * x) ** 0.5), pt(0, 0), pt(a, 0)
    return dict(A=polar(B, dist(B, A), degrees(atan2(A.y, A.x)) + rot), B=B, C=polar(B, a, rot))


def tri_angles(a, b, base=6.0):
    """∠A＝a、∠B＝b（度），B(0,0)、C(base,0)。"""
    c = 180 - a - b
    ab = base * sin(radians(c)) / sin(radians(a))
    return dict(A=polar(pt(0, 0), ab, b), B=pt(0, 0), C=pt(base, 0))


def poly_angles(angs, sides):
    """依內角（逆時針順序）與前 n−2 邊長建凸多邊形；最後兩邊由交點決定（要為正）。"""
    n = len(angs)
    assert abs(sum(angs) - (n - 2) * 180) < 1e-9 and all(0 < a < 180 for a in angs)
    V = [pt(0, 0)]
    th = 0.0
    for i in range(n - 2):
        V.append(polar(V[-1], sides[i], th))
        th += 180 - angs[i + 1]
    # 第 n−1 個頂點：從 V[n-2] 沿 th 走，和從 V[0] 沿（最後一邊的反方向）走的交點
    th_last = th + 180 - angs[n - 1]  # 最後一邊（V[n-1]→V[0]）的方向
    W = meet(V[-1], polar(V[-1], 1, th), V[0], polar(V[0], 1, th_last + 180))
    V.append(W)
    for i in range(n):
        assert abs(angle(V[i], V[i - 1], V[(i + 1) % n]) - angs[i]) < 1e-6, f'多邊形角度不符 {angs}'
    # 最後兩邊要為正（交點在正確的一側）
    assert (W.x - V[-2].x) * cos(radians(th)) + (W.y - V[-2].y) * sin(radians(th)) > 1e-6
    return V


def is_par(a, b, c, d):
    return abs((b.x - a.x) * (d.y - c.y) - (b.y - a.y) * (d.x - c.x)) < 1e-6


def is_col(a, b, c):
    return abs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) < 1e-6


def eq(x, y):
    return abs(float(x) - float(y)) < 1e-6


def tri_ang(P, a, b, c):
    return angle(P[a], P[b], P[c]), angle(P[b], P[a], P[c]), angle(P[c], P[a], P[b])


def place(ps, k, dx, dy):
    return [pt(p.x * k + dx, p.y * k + dy) for p in ps]


# ───────── 幾何紀錄（geomcheck 用）─────────
REC = []


def rec(item, P, given, ask=None, answer=None, tag=''):
    """P：{名字: P2}；given：條件清單；ask：所求（len/ang/ratio…）；answer：題目的答案（數值）。"""
    g = dict(tag=tag, P={k: (v.x, v.y) for k, v in P.items()}, given=given, ask=ask, answer=None if answer is None else str(nsimplify(answer)))
    REC.append(g)
    item['geo'] = g
    return item


def close(x, y, tol=1e-6):
    assert abs(float(x) - float(y)) < tol, f'附圖量回去 {x} ≠ {y}'


# ───────── 畫圖 ─────────
class W:
    """附圖：用名字管理點，座標就是題目的數字。"""

    def __init__(self, P, fills=(), W_=440, H=260, names=None):
        self.f = Fig(W_, H)
        self.P = dict(P)
        self.q = {}
        names = names if names is not None else list(P)
        for n, p in P.items():
            self.q[n] = self.f.pt(n if n in names and not n.startswith('_') else '', p.x, p.y, n in names and not n.startswith('_'))
        for ns, fill in fills:
            self.f.poly([self.q[n] for n in ns], fill=fill)

    def at(self, n, d):
        """改標籤方向（在 svg() 前呼叫）。"""
        for i, (z, kind, data) in enumerate(self.f.items):
            if kind == 'plabel' and data[0] is self.q[n]:
                self.f.items[i] = (z, kind, (data[0], d))

    def seg(self, a, b, dash=False, color=INK, width=1.6):
        self.f.seg(self.q[a], self.q[b], dash, width, color)

    def side(self, a, b, text, away=None, color=INK):
        self.f.side(self.q[a], self.q[b], text, away=self.q[away] if away else None, color=color)

    def arc(self, v, a, b, text=None, r=20, color=INK):
        self.f.arc(self.q[v], self.q[a], self.q[b], text, r=r, color=color)

    def right(self, v, a, b):
        self.f.right(self.q[v], self.q[a], self.q[b])

    def text(self, x, y, s, size=15):
        self.f.text(x, y, s, size=size)

    def svg(self):
        return self.f.svg()


def shift(T, dx, dy=0.0, k=1.0):
    return {n + '': pt(p.x * k + dx, p.y * k + dy) for n, p in T.items()}


# ═════════════════ 1-3(1) 縮放圖形 ═════════════════
def a_seg(ab, r):
    """以 O 為中心把 AB 縮放 r 倍，求 A′B′。"""
    r, ab = nsimplify(r), nsimplify(ab)
    O, A0, B0 = pt(0, 0), pt(1.2, 2.0), pt(3.0, 0.4)
    k = float(ab) / dist(A0, B0)
    A, B = scl(O, A0, k), scl(O, B0, k)
    A1, B1 = scl(O, A, float(r)), scl(O, B, float(r))
    P = {'O': O, 'A': A, 'B': B, 'A′': A1, 'B′': B1}
    w = W(P)
    for a in ('A′', 'B′') if r > 1 else ('A', 'B'):
        w.seg('O', a, dash=True, color='#c0392b')
    w.seg('A', 'B', width=2.2)
    w.seg('A′', 'B′', width=2.2, color=RED)
    w.side('A', 'B', lab(ab), away='O')
    w.side('A′', 'B′', '?', color=RED)
    ans = r * ab
    stem = rf'如圖，以 $O$ 為中心，把 ${OL("AB")}$ 縮放 ${tex(r)}$ 倍得到 ${OL("A'B'")}$。若 ${OL("AB")}={tex(ab)}$，則 ${OL("A'B'")}=$？'
    item = with_figure(value(stem, ans, pick(ans, [ab + r, ab / r, ab, r * r * ab, ab * (r + 1)]), rf'線段縮放 ${tex(r)}$ 倍，長度變成原來的 ${tex(r)}$ 倍：${tex(ab)}\times{tex(r)}={tex(ans)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('scale', 'O', r, [['A', 'A′'], ['B', 'B′']])], ('len', 'A′', 'B′'), ans, 'a_seg')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ans)}$', rf'線段縮放 ${tex(r)}$ 倍，長度變 ${tex(r)}$ 倍：${tex(ab)}\times{tex(r)}={tex(ans)}$。', 1)


def a_ratio(oa, aa1):
    """O、A、A′ 共線，A 在 OA′ 上，求縮放倍率。"""
    O, A = pt(0, 0), polar(pt(0, 0), oa, 28)
    A1 = polar(O, oa + aa1, 28)
    B = polar(O, oa * 0.8, -8)
    r = R(oa + aa1, oa)
    B1 = scl(O, B, float(r))
    P = {'O': O, 'A': A, 'A′': A1, 'B': B, 'B′': B1}
    w = W(P)
    w.seg('O', 'A′', dash=True, color='#c0392b')
    w.seg('O', 'B′', dash=True, color='#c0392b')
    w.seg('A', 'B', width=2.2)
    w.seg('A′', 'B′', width=2.2, color=RED)
    w.side('O', 'A', str(oa), away='B')
    w.side('A', 'A′', str(aa1), away='B')
    stem = rf'如圖，以 $O$ 為中心把 ${OL("AB")}$ 縮放後得到 ${OL("A'B'")}$，$A$ 在 ${OL("OA'")}$ 上，${OL("OA")}={oa}$、${OL("AA'")}={aa1}$。縮放倍率是多少？'
    item = with_figure(value(stem, r, pick(r, [R(aa1, oa), R(oa, oa + aa1), oa + aa1, R(oa + aa1, aa1)]), rf'${OL("OA'")}={oa}+{aa1}={oa + aa1}$，倍率＝${OL("OA'")}\div{OL("OA")}={oa + aa1}\div{oa}={tex(r)}$。'), w.svg())
    rec(item, P, [('len', 'O', 'A', oa), ('len', 'A', 'A′', aa1), ('on', 'A', 'O', 'A′'), ('scale', 'O', r, [['A', 'A′'], ['B', 'B′']])], ('ratio', 'O', 'A′', 'O', 'A'), r, 'a_ratio')
    return hw(item, stem.replace('如圖，', ''), f'${tex(r)}$', rf'$\overline{{OA^{{\prime}}}}={oa + aa1}$，倍率＝${oa + aa1}\div{oa}={tex(r)}$。', 1)


def a_angle(deg, r):
    """∠ACB 縮放 r 倍後的角度（中心在角的內部）。"""
    r = nsimplify(r)
    C = pt(2, 0)
    A, B = polar(C, 2.2, 180 - deg / 2 + 0), polar(C, 2.0, 180 + deg / 2)
    O = pt(-1.2, 0.25)
    A1, B1, C1 = (scl(O, p, float(r)) for p in (A, B, C))
    P = {'O': O, 'A': A, 'B': B, 'C': C, 'A′': A1, 'B′': B1, 'C′': C1}
    w = W(P)
    for a in ('A', 'B', 'C', 'A′', 'B′', 'C′'):
        if a in ('A′', 'B′', 'C′') and r > 1 or a in ('A', 'B', 'C') and r < 1:
            w.seg('O', a, dash=True, color='#c0392b')
    w.seg('C', 'A', width=2)
    w.seg('C', 'B', width=2)
    w.seg('C′', 'A′', width=2, color=RED)
    w.seg('C′', 'B′', width=2, color=RED)
    w.arc('C', 'A', 'B', f'{deg}°', r=16)
    w.arc('C′', 'A′', 'B′', '?', r=18, color=RED)
    stem = rf'如圖，$\angle ACB={deg}^\circ$。以 $O$ 為中心把 $A$、$B$、$C$ 縮放 ${tex(r)}$ 倍，得到 $\angle A^{{\prime}}C^{{\prime}}B^{{\prime}}$，它是幾度？'
    item = with_figure(value(stem, deg, dpick(deg, [deg * r, R(deg, 1) / r, 180 - deg, 2 * deg, deg - 20, 90]), r'角經過縮放後度數不變（射線縮放後平行，同位角相等），所以還是 $' + f'{deg}' + r'^\circ$。'), w.svg())
    rec(item, P, [('ang', 'A', 'C', 'B', deg), ('scale', 'O', r, [['A', 'A′'], ['B', 'B′'], ['C', 'C′']])], ('ang', 'A′', 'C′', 'B′'), deg, 'a_angle')
    return hw(item, rf'$\angle ACB={deg}^\circ$，以 $O$ 為中心把 $A$、$B$、$C$ 縮放 ${tex(r)}$ 倍得到 $\angle A^{{\prime}}C^{{\prime}}B^{{\prime}}$。求 $\angle A^{{\prime}}C^{{\prime}}B^{{\prime}}$ 並說明理由。', f'${deg}^\\circ$', '角縮放後度數不變：兩邊縮放後各自平行於原來的邊，同位角相等。', 1)


def a_perim(a, b, c, r):
    """△ABC 三邊 a、b、c，縮放 r 倍後的周長。"""
    r = nsimplify(r)
    T0 = tri_sides(a, b, c)
    O = pt(-0.6 * a, 0.3 * T0['A'].y)
    P = {'O': O, 'A': T0['A'], 'B': T0['B'], 'C': T0['C']}
    P.update({n + '′': scl(O, P[n], float(r)) for n in 'ABC'})
    w = W(P, fills=[('ABC', GREEN), (['A′', 'B′', 'C′'], PEACH)])
    for n in 'ABC':
        w.seg('O', n + '′' if r > 1 else n, dash=True, color='#c0392b')
    w.side('B', 'C', lab(a), away='A')
    w.side('C', 'A', lab(b), away='B')
    w.side('A', 'B', lab(c), away='C')
    ans = r * (a + b + c)
    stem = rf'如圖，$\triangle ABC$ 的三邊長是 ${lab(a)}$、${lab(b)}$、${lab(c)}$。以 $O$ 為中心把它縮放 ${tex(r)}$ 倍得到 $\triangle A^{{\prime}}B^{{\prime}}C^{{\prime}}$，$\triangle A^{{\prime}}B^{{\prime}}C^{{\prime}}$ 的周長是多少？'
    s0 = nsimplify(a + b + c)
    item = with_figure(value(stem, ans, pick(ans, [s0, s0 + r, s0 * r * r, s0 + 3 * r, s0 / r]), rf'三邊都變 ${tex(r)}$ 倍，周長也變 ${tex(r)}$ 倍：$({lab(a)}+{lab(b)}+{lab(c)})\times{tex(r)}={tex(ans)}$。'), w.svg())
    rec(item, P, [('len', 'B', 'C', a), ('len', 'C', 'A', b), ('len', 'A', 'B', c), ('scale', 'O', r, [[n, n + '′'] for n in 'ABC'])], ('perim', 'A′', 'B′', 'C′'), ans, 'a_perim')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ans)}$', rf'每一邊都變 ${tex(r)}$ 倍：${tex(s0)}\times{tex(r)}={tex(ans)}$。', 1)


def a_back(img, r):
    """縮放 r 倍後 A′B′＝img，求 AB。"""
    r, img = nsimplify(r), nsimplify(img)
    ab = img / r
    T0 = tri_sides(float(ab) * 1.25, float(ab) * 1.1, float(ab))
    O = pt(-0.5 * float(ab), 0.2 * float(ab))
    P = {'O': O, 'A': T0['A'], 'B': T0['B'], 'C': T0['C']}
    P.update({n + '′': scl(O, P[n], float(r)) for n in 'ABC'})
    w = W(P, fills=[('ABC', GREEN), (['A′', 'B′', 'C′'], PEACH)])
    for n in 'ABC':
        w.seg('O', n + '′' if r > 1 else n, dash=True, color='#c0392b')
    w.side('A′', 'B′', lab(img), away='C′')
    w.side('A', 'B', '?', away='C', color=RED)
    stem = rf'如圖，以 $O$ 為中心把 $\triangle ABC$ 縮放 ${tex(r)}$ 倍得到 $\triangle A^{{\prime}}B^{{\prime}}C^{{\prime}}$。若 ${OL("A'B'")}={tex(img)}$，則 ${OL("AB")}=$？'
    item = with_figure(value(stem, ab, pick(ab, [img * r, img - r, img + r, img / (r + 1)]), rf'${OL("A'B'")}={tex(r)}{OL("AB")}$，所以 ${OL("AB")}={tex(img)}\div{tex(r)}={tex(ab)}$。'), w.svg())
    rec(item, P, [('len', 'A′', 'B′', img), ('scale', 'O', r, [[n, n + '′'] for n in 'ABC'])], ('len', 'A', 'B'), ab, 'a_back')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ab)}$', rf'${OL("A'B'")}={tex(r)}\times{OL("AB")}$，${OL("AB")}={tex(img)}\div{tex(r)}={tex(ab)}$。', 1)


def _regular(n, s, r):
    Rr = s / (2 * sin(radians(180 / n)))
    V1 = [polar(pt(0, 0), Rr, 90 + 360 * i / n) for i in range(n)]
    V2 = [polar(pt(Rr * 1.3 + Rr * r * 1.1, 0), Rr * r, 90 + 360 * i / n) for i in range(n)]
    return V1, V2


def a_reg_angle(n, s, r):
    r = nsimplify(r)
    V1, V2 = _regular(n, s, float(r))
    P = {f'_a{i}': p for i, p in enumerate(V1)}
    P.update({f'_b{i}': p for i, p in enumerate(V2)})
    w = W(P, fills=[([f'_a{i}' for i in range(n)], YELLOW), ([f'_b{i}' for i in range(n)], PEACH)])
    w.side('_a0', '_a1', lab(s))
    w.arc('_b1', '_b0', '_b2', '?', r=16, color=RED)
    ans = R(180 * (n - 2), n)
    stem = rf'如圖，邊長 ${lab(s)}$ 公分的正 ${n}$ 邊形縮放 ${tex(r)}$ 倍。縮放後的圖形，一個內角是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [ans * r, R(360, n), 180 - ans, ans - 15, ans + 10]), rf'縮放後對應角相等，仍是正 ${n}$ 邊形：一個內角＝$180^\circ\times({n}-2)\div{n}={tex(ans)}^\circ$。'), w.svg())
    rec(item, P, [('regular', [f'_a{i}' for i in range(n)], s), ('similar', [f'_a{i}' for i in range(n)], [f'_b{i}' for i in range(n)], r)], ('ang', '_b0', '_b1', '_b2'), ans, 'a_reg_angle')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ans)}^\\circ$', rf'內角不變：$180^\circ\times({n}-2)\div{n}={tex(ans)}^\circ$。', 1)


def a_reg_side(n, s, r):
    r, s = nsimplify(r), nsimplify(s)
    V1, V2 = _regular(n, float(s), float(r))
    P = {f'_a{i}': p for i, p in enumerate(V1)}
    P.update({f'_b{i}': p for i, p in enumerate(V2)})
    w = W(P, fills=[([f'_a{i}' for i in range(n)], YELLOW), ([f'_b{i}' for i in range(n)], PEACH)])
    w.side('_a0', '_a1', lab(s))
    ans = n * s * r
    stem = rf'如圖，邊長 ${lab(s)}$ 公分的正 ${n}$ 邊形縮放 ${tex(r)}$ 倍。縮放後的圖形周長是幾公分？'
    item = with_figure(value(stem, ans, pick(ans, [s * r, n * s, n * s * r * r, n * s + r, n + s * r]), rf'縮放後仍是正 ${n}$ 邊形，邊長 ${lab(s)}\times{tex(r)}={tex(s * r)}$，周長 ${n}\times{tex(s * r)}={tex(ans)}$ 公分。'), w.svg())
    rec(item, P, [('regular', [f'_a{i}' for i in range(n)], s), ('similar', [f'_a{i}' for i in range(n)], [f'_b{i}' for i in range(n)], r)], ('perim', *[f'_b{i}' for i in range(n)]), ans, 'a_reg_side')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ans)}$ 公分', rf'邊長 ${tex(s * r)}$，周長 ${n}\times{tex(s * r)}={tex(ans)}$。', 1)


def a_fact(kind):
    """縮放的性質（概念）；附圖是一個三角形以 O 縮放 2 倍。"""
    O = pt(0, 0)
    T0 = tri_sides(3, 2.6, 2.2)
    T0 = {n: pt(p.x + 2.5, p.y + 1.4) for n, p in T0.items()}
    P = {'O': O, **T0, **{n + '′': scl(O, T0[n], 2) for n in 'ABC'}}
    w = W(P, fills=[('ABC', GREEN), (['A′', 'B′', 'C′'], PEACH)])
    for n in 'ABC':
        w.seg('O', n + '′', dash=True, color='#c0392b')
    if kind == 'par':
        stem = r'如圖，以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。下列敘述何者正確？'
        opts = [(r'$\overline{A^{\prime}B^{\prime}}$ 和 $\overline{AB}$ 平行', is_par(P['A'], P['B'], P['A′'], P['B′'])), (r'$\angle A^{\prime}=2\angle A$', eq(angle(P['A′'], P['B′'], P['C′']), 2 * angle(P['A'], P['B'], P['C']))), (r'$\overline{OA^{\prime}}=\overline{OA}+2$', eq(dist(P['O'], P['A′']), dist(P['O'], P['A']) + 2)), (r'$\overline{A^{\prime}B^{\prime}}=\overline{AB}+2$', eq(dist(P['A′'], P['B′']), dist(P['A'], P['B']) + 2))]
        exp = r'縮放後的線段和原線段平行（或在同一直線上），長度變 2 倍；角度不變；$\overline{OA^{\prime}}=2\overline{OA}$。'
        ans, sol = r'$\overline{A^{\prime}B^{\prime}}$ // $\overline{AB}$，$\overline{A^{\prime}B^{\prime}}=2\overline{AB}$，$\angle A^{\prime}=\angle A$', '線段縮放後平行、長度 2 倍；角度不變。'
        hs = r'以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。寫出 $\overline{A^{\prime}B^{\prime}}$ 和 $\overline{AB}$ 的位置關係與長度關係，以及 $\angle A^{\prime}$ 和 $\angle A$ 的關係。'
    elif kind == 'line':
        stem = r'如圖，以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。下列敘述何者正確？'
        opts = [(r'$O$、$B$、$B^{\prime}$ 在同一直線上', is_col(P['O'], P['B'], P['B′'])), (r'$\overline{OB^{\prime}}=\overline{BB^{\prime}}+2$', eq(dist(P['O'], P['B′']), dist(P['B'], P['B′']) + 2)), (r'$\angle B^{\prime}$ 是 $\angle B$ 的 $2$ 倍', eq(angle(P['B′'], P['A′'], P['C′']), 2 * angle(P['B'], P['A'], P['C']))), (r'$\overline{B^{\prime}C^{\prime}}$ 和 $\overline{BC}$ 所在的直線會相交', not is_par(P['B'], P['C'], P['B′'], P['C′']))]
        exp = r'對應點在從中心出發的同一條射線上；$\overline{OB^{\prime}}=2\overline{OB}$，所以 $\overline{BB^{\prime}}=\overline{OB}$；角度不變；$\overline{B^{\prime}C^{\prime}}$ // $\overline{BC}$，不會相交。'
        ans, sol = r'$O$、$B$、$B^{\prime}$ 共線，$\overline{OB^{\prime}}=2\overline{OB}$', '對應點在由縮放中心出發的同一條射線上，距離變 2 倍。'
        hs = r'以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。$O$、$B$、$B^{\prime}$ 的位置有什麼關係？$\overline{OB^{\prime}}$ 和 $\overline{OB}$ 呢？'
    else:
        stem = r'如圖，以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。下列敘述何者正確？'
        a1, a0 = tri_ang(P, 'A′', 'B′', 'C′'), tri_ang(P, 'A', 'B', 'C')
        per = lambda ps: sum(dist(ps[i], ps[(i + 1) % 3]) for i in range(3))  # noqa: E731
        bigger = per([scl(pt(2.0, 1.5), P[n], 2) for n in 'ABC']) > per([P[n + '′'] for n in 'ABC']) + 1e-6
        opts = [(r'$\triangle A^{\prime}B^{\prime}C^{\prime}$ 仍是三角形，三個角和 $\triangle ABC$ 對應相等', all(eq(x, y) for x, y in zip(a1, a0))), (r'$\triangle A^{\prime}B^{\prime}C^{\prime}$ 的內角和是 $360^\circ$', eq(sum(a1), 360)), (r'$\triangle A^{\prime}B^{\prime}C^{\prime}$ 的三邊和 $\triangle ABC$ 對應相等', eq(dist(P['A'], P['B']), dist(P['A′'], P['B′']))), ('把 $O$ 換到別的位置，縮放 $2$ 倍後的三角形就變大', bigger)]
        exp = r'n 邊形縮放後仍是 n 邊形，對應角相等（內角和仍是 $180^\circ$），對應邊都是 2 倍；中心換位置，得到的縮放圖形全等。'
        ans, sol = '仍是三角形，對應角相等，對應邊是 2 倍', 'n 邊形縮放後仍是 n 邊形，對應邊成比例、對應角相等。'
        hs = r'以 $O$ 為中心把 $\triangle ABC$ 縮放 $2$ 倍得到 $\triangle A^{\prime}B^{\prime}C^{\prime}$。它的邊數、對應角、對應邊和 $\triangle ABC$ 比起來各怎麼樣？'
    item = with_figure(truth_first(stem, opts, exp), w.svg())
    rec(item, P, [('scale', 'O', 2, [[n, n + '′'] for n in 'ABC'])], tag='a_fact:' + kind)
    return hw(item, hs, ans, sol, 2)


def a_center(r, where):
    """同一個四邊形、兩個不同的縮放中心，縮放 r 倍後的兩個圖形的關係。"""
    r = nsimplify(r)
    Q0 = [pt(3.3, 4.4), pt(1.2, 3.5), pt(0.2, 0.8), pt(3.1, 0.8)]
    cs = {'外部': pt(4.4, 3.0), '內部': pt(1.9, 2.2), '頂點': Q0[3], '邊上': lerp(Q0[0], Q0[3], 0.5)}
    w1, w2 = where
    P = {}
    for j, (wh, dx) in enumerate(((w1, 0), (w2, 2.0 + 4.4 * max(1.0, float(r))))):
        Q = [pt(p.x + dx, p.y) for p in Q0]
        O = pt(cs[wh].x + dx, cs[wh].y)
        for i, nm in enumerate('ABCD'):
            P[f'{nm}{j + 1}'] = Q[i]
            P[f'_{nm}{j + 1}'] = scl(O, Q[i], float(r))
        P['O₁' if j == 0 else 'O₂'] = O
    w = W(P, fills=[([f'{n}1' for n in 'ABCD'], PEACH), ([f'_{n}1' for n in 'ABCD'], GREEN), ([f'{n}2' for n in 'ABCD'], PEACH), ([f'_{n}2' for n in 'ABCD'], GREEN)], names=['O₁', 'O₂'])
    stem = rf'如圖，把同一個四邊形縮放 ${tex(r)}$ 倍：左圖中心 $O_1$ 在{w1}、右圖中心 $O_2$ 在{w2}。兩個綠色的縮放圖形有什麼關係？'
    per = lambda j: sum(dist(P[f'_{a}{j}'], P[f'_{b}{j}']) for a, b in ('AB', 'BC', 'CD', 'DA'))  # noqa: E731
    cong = all(eq(dist(P[f'_{a}1'], P[f'_{b}1']), dist(P[f'_{a}2'], P[f'_{b}2'])) for a, b in ('AB', 'BC', 'CD', 'DA', 'AC', 'BD'))
    inner = 1 if w1 == '內部' else 2 if w2 == '內部' else 0
    opts = [('全等（形狀、大小都相同）', cong), ('形狀一樣，但大小不同', not cong), ('中心在內部的比較小', bool(inner) and per(inner) < per(3 - inner) - 1e-6), ('形狀不一定一樣', False)]
    item = with_figure(truth_first(stem, opts, rf'不論中心在哪裡，縮放 ${tex(r)}$ 倍後對應邊都是原來的 ${tex(r)}$ 倍、對應角相等，所以兩個縮放圖形全等，只是位置不同（課本 p.45）。'), w.svg())
    rec(item, P, [('similar', [f'_{n}1' for n in 'ABCD'], [f'_{n}2' for n in 'ABCD'], 1), ('similar', [f'{n}1' for n in 'ABCD'], [f'_{n}1' for n in 'ABCD'], r)], tag='a_center')
    return hw(item, rf'把同一個四邊形縮放 ${tex(r)}$ 倍，一次以{w1}的一點為中心、一次以{w2}的一點為中心。兩個縮放圖形有什麼關係？說明理由。', '全等', rf'兩個縮放圖形的對應邊都是原四邊形的 ${tex(r)}$ 倍、對應角都和原圖相等，所以彼此全等。', 1)


def a_grid(ax, ay, r, ask='x'):
    """方格上以 O 為中心縮放 A；A′ 在 O 的右（左）方或上（下）方幾格。"""
    r = nsimplify(r)
    O, A = pt(0, 0), pt(ax, ay)
    A1 = scl(O, A, float(r))
    P = {'O': O, 'A': A, 'A′': A1}
    xs = [0, ax, float(A1.x)]
    ys = [0, ay, float(A1.y)]
    x0, x1, y0, y1 = int(min(xs)) - 1, int(max(xs)) + 1, int(min(ys)) - 1, int(max(ys)) + 1
    for i in range(x0, x1 + 1):
        P[f'_g{i}a'], P[f'_g{i}b'] = pt(i, y0), pt(i, y1)
    for j in range(y0, y1 + 1):
        P[f'_h{j}a'], P[f'_h{j}b'] = pt(x0, j), pt(x1, j)
    w = W(P, names=['O', 'A'])
    for i in range(x0, x1 + 1):
        w.seg(f'_g{i}a', f'_g{i}b', color='#d5dbea', width=1)
    for j in range(y0, y1 + 1):
        w.seg(f'_h{j}a', f'_h{j}b', color='#d5dbea', width=1)
    w.seg('O', 'A', dash=True, color='#c0392b')
    v = A1.x if ask == 'x' else A1.y
    word = ('右' if v > 0 else '左') if ask == 'x' else ('上' if v > 0 else '下')
    ans = abs(nsimplify(r * (ax if ask == 'x' else ay)))
    other = abs(nsimplify(r * (ay if ask == 'x' else ax)))
    stem = rf'如圖（每格邊長 1），以 $O$ 為中心把點 $A$ 縮放 ${tex(r)}$ 倍得到 $A^{{\prime}}$。$A^{{\prime}}$ 在 $O$ 的{word}方幾格？'
    base = abs(ax if ask == 'x' else ay)
    item = with_figure(value(stem, ans, pick(ans, [base, other, base + r, base * r * r, base - r]), rf'$A$ 在 $O$ 的{"右" if ax > 0 else "左"}方 ${abs(ax)}$ 格、{"上" if ay > 0 else "下"}方 ${abs(ay)}$ 格；縮放 ${tex(r)}$ 倍，到 $O$ 的格數都乘 ${tex(r)}$：{word}方 ${tex(ans)}$ 格。'), w.svg())
    rec(item, {'O': O, 'A': A, 'A′': A1}, [('scale', 'O', r, [['A', 'A′']])], ('coord', 'A′', ask), ans, 'a_grid')
    return hw(item, rf'方格每格邊長 1，點 $A$ 在 $O$ 的{"右" if ax > 0 else "左"}方 ${abs(ax)}$ 格、{"上" if ay > 0 else "下"}方 ${abs(ay)}$ 格。以 $O$ 為中心把 $A$ 縮放 ${tex(r)}$ 倍得到 $A^{{\prime}}$，$A^{{\prime}}$ 在 $O$ 的{word}方幾格？', f'${tex(ans)}$ 格', rf'格數都乘 ${tex(r)}$：${base}\times{tex(r)}={tex(ans)}$。', 1)


# ═════════════════ 1-3(2) 相似多邊形 ═════════════════
def quad_from(angs, ab, bc):
    """建凸四邊形 ABCD：內角 angs＝(∠A,∠B,∠C,∠D)，AB＝ab、BC＝bc。B(0,0)、C(bc,0)，A 在上方；D＝A、C 兩條射線的交點。"""
    a, b, c, d = angs
    assert a + b + c + d == 360 and all(0 < v < 180 for v in angs)
    B, C = pt(0, 0), pt(bc, 0)
    A = polar(B, ab, b)
    D_ = meet(A, polar(A, 1, b + 180 + a), C, polar(C, 1, 180 - c))
    Q = dict(A=A, B=B, C=C, D=D_)
    for v, (p_, q_), want in (('A', 'DB', a), ('B', 'AC', b), ('C', 'BD', c), ('D', 'CA', d)):
        close(angle(Q[v], Q[p_], Q[q_]), want)
    # D 要在兩條射線的正方向上（凸四邊形）
    assert (D_.x - A.x) * cos(radians(b + 180 + a)) + (D_.y - A.y) * sin(radians(b + 180 + a)) > 1e-6
    assert (D_.x - C.x) * cos(radians(180 - c)) + (D_.y - C.y) * sin(radians(180 - c)) > 1e-6
    close(dist(A, B), ab)
    return Q


def sim_copy(Q, names, k, dx, dy=0.0):
    return {nn: pt(Q[n].x * k + dx, Q[n].y * k + dy) for n, nn in zip(Q, names)}


def b_def(kind):
    """哪一組圖形一定相似（概念，附兩個例子）。"""
    if kind == 'sq':
        stem, good = '下列哪一組圖形「一定」相似？', '兩個正方形'
        bad = ['兩個菱形', '兩個長方形', '兩個等腰三角形']  # 第 3 輪：作業 q7 的長方形會給「兩個長方形一定相似？」反例，作業改問菱形
    elif kind == 'tri':
        stem, good = '下列哪一組圖形「一定」相似？', '兩個正三角形'
        bad = ['兩個直角三角形', '兩個平行四邊形', '兩個等腰梯形']
    else:
        stem, good = '下列哪一組圖形「一定」相似？', '兩個正六邊形'
        bad = ['兩個六邊形', '兩個長方形', '兩個鈍角三角形']
    # 真假：正多邊形（邊數相同）恆相似；其餘各有反例（長寬比、角度、頂角不同）
    fact = {'兩個正方形': True, '兩個正三角形': True, '兩個正六邊形': True, '兩個長方形': False, '兩個菱形': False, '兩個等腰三角形': False, '兩個直角三角形': False,
            '兩個平行四邊形': False, '兩個等腰梯形': False, '兩個六邊形': False, '兩個鈍角三角形': False}
    opts = [(good, fact[good])] + [(b, fact[b]) for b in bad]
    why = {'兩個菱形': '菱形四邊都相等，但角可以不同', '兩個長方形': '長方形的內角都是 90°，但長寬比可以不同', '兩個直角三角形': '直角三角形只確定一個 90° 角，另外兩個角可以不同', '兩個六邊形': '一般六邊形的角和邊都可以不同'}[bad[0]]
    item = truth_first(stem, opts, rf'邊數相同的正多邊形，對應邊成比例、對應角相等，一定相似；{why}，不一定相似。')
    rec(item, {}, [], tag='b_def:' + kind)
    return hw(item, f'「{good}一定相似」「{bad[0]}一定相似」這兩句話各對不對？說明理由。', f'第一句對；第二句不對', rf'{good}對應邊成比例、對應角相等，一定相似；{bad[0]}可以畫出形狀不同的兩個（舉反例）。', 2)


def b_angle(a, b, c, k=R(2, 3)):
    """四邊形 ABCD∼四邊形 EFGH，給 ∠A、∠B、∠C，求 ∠H。"""
    d = 360 - a - b - c
    Q = quad_from((a, b, c, d), 4.0, 5.0)
    Q2 = sim_copy(Q, 'EFGH', float(k), max(p.x for p in Q.values()) + 1.4 - min(p.x for p in Q.values()) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCD', YELLOW), ('EFGH', PEACH)])
    w.arc('A', 'D', 'B', f'{a}°', r=16)
    w.arc('B', 'A', 'C', f'{b}°', r=16)
    w.arc('C', 'B', 'D', f'{c}°', r=16)
    w.arc('H', 'G', 'E', '?', r=16, color=RED)
    stem = rf'如圖，四邊形 $ABCD\sim$ 四邊形 $EFGH$（$A$、$B$、$C$、$D$ 的對應點依序是 $E$、$F$、$G$、$H$）。若 $\angle A={a}^\circ$、$\angle B={b}^\circ$、$\angle C={c}^\circ$，則 $\angle H=$？'
    item = with_figure(value(stem, d, dpick(d, [a, b, c, 180 - d, 360 - a - b, d * k]), rf'$\angle H$ 是 $\angle D$ 的對應角：$\angle H=\angle D=360^\circ-{a}^\circ-{b}^\circ-{c}^\circ={d}^\circ$。'), w.svg())
    rec(item, P, [('ang', 'D', 'A', 'B', a), ('ang', 'A', 'B', 'C', b), ('ang', 'B', 'C', 'D', c), ('similar', list('ABCD'), list('EFGH'), k)], ('ang', 'G', 'H', 'E'), d, 'b_angle')
    return hw(item, stem.replace('如圖，', ''), f'${d}^\\circ$', rf'$\angle H=\angle D=360^\circ-{a}^\circ-{b}^\circ-{c}^\circ={d}^\circ$。', 1)


def b_side(ab, ef, bc, angs=(95, 75, 80, 110)):
    """四邊形 ABCD∼四邊形 EFGH，AB、EF、BC，求 FG。"""
    k = R(ef, ab)
    fg = bc * k
    Q = quad_from(angs, ab, bc)
    Q2 = sim_copy(Q, 'EFGH', float(k), max(p.x for p in Q.values()) + 0.25 * bc - min(p.x for p in Q.values()) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCD', YELLOW), ('EFGH', PEACH)])
    w.side('A', 'B', lab(ab))
    w.side('B', 'C', lab(bc))
    w.side('E', 'F', lab(ef))
    w.side('F', 'G', '?', color=RED)
    stem = rf'如圖，四邊形 $ABCD\sim$ 四邊形 $EFGH$（依對應順序）。若 ${OL("AB")}={lab(ab)}$、${OL("EF")}={lab(ef)}$、${OL("BC")}={lab(bc)}$，則 ${OL("FG")}=$？'
    item = with_figure(value(stem, fg, pick(fg, [R(bc * ab, ef), bc - (ab - ef), bc + ef - ab + 2, R(ab * ef, bc), bc * ef]), rf'對應邊成比例：${OL("AB")}:{OL("EF")}={OL("BC")}:{OL("FG")}$，${lab(ab)}:{lab(ef)}={lab(bc)}:{OL("FG")}$，${OL("FG")}={tex(fg)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('len', 'E', 'F', ef), ('len', 'B', 'C', bc), ('similar', list('ABCD'), list('EFGH'), k)], ('len', 'F', 'G'), fg, 'b_side')
    return hw(item, stem.replace('如圖，', ''), f'${tex(fg)}$', rf'${lab(ab)}:{lab(ef)}={lab(bc)}:{OL("FG")}$，${lab(ab)}{OL("FG")}={tex(ef * bc)}$，${OL("FG")}={tex(fg)}$。', 2)


def b_pent(ab, k, angs=(100, 110, 120, 95, 115)):
    """五邊形 ABCDE∼五邊形 PQRST，ST÷DE＝k，求 PQ。"""
    k = nsimplify(k)
    V = poly_angles([angs[1], angs[2], angs[3], angs[4], angs[0]], [ab, ab * 0.9, ab * 0.7])
    # 順序 B、C、D、E、A（第 0 點 B）；AB 是最後一邊，量出來後整體縮放成 ab
    s = ab / dist(V[4], V[0])
    V = [pt(p.x * s, p.y * s) for p in V]
    Q = dict(zip('BCDEA', V))
    Q = {n: Q[n] for n in 'ABCDE'}
    xmax = max(p.x for p in Q.values())
    Q2 = sim_copy(Q, 'PQRST', float(k), xmax + 0.3 * ab - min(p.x for p in Q.values()) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCDE', YELLOW), ('PQRST', PEACH)])
    w.side('A', 'B', lab(ab))
    w.side('P', 'Q', '?', color=RED)
    pq = k * ab
    stem = rf'如圖，五邊形 $ABCDE\sim$ 五邊形 $PQRST$（依對應順序）。若 $\dfrac{{{OL("ST")}}}{{{OL("DE")}}}={tex(k)}$、${OL("AB")}={lab(ab)}$，則 ${OL("PQ")}=$？'
    item = with_figure(value(stem, pq, pick(pq, [ab / k, ab + k, ab * k * k, ab, ab * (k + 1)]), rf'對應邊的比都相同：$\dfrac{{{OL("PQ")}}}{{{OL("AB")}}}=\dfrac{{{OL("ST")}}}{{{OL("DE")}}}={tex(k)}$，${OL("PQ")}={tex(k)}\times{lab(ab)}={tex(pq)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('similar', list('ABCDE'), list('PQRST'), k)], ('len', 'P', 'Q'), pq, 'b_pent')
    return hw(item, stem.replace('如圖，', ''), f'${tex(pq)}$', rf'$\overline{{PQ}}={tex(k)}\times{lab(ab)}={tex(pq)}$。', 1)


def b_rect(ef, eh, more):
    """長方形 ABCD∼長方形 EFGH，AD 比 EH 多 more，AB 比 EF 多幾？（自我評量 2 型）"""
    ad = eh + more
    ab = R(ef * ad, eh)
    ans = ab - ef
    E0 = {'E': pt(0, ef), 'F': pt(0, 0), 'G': pt(eh, 0), 'H': pt(eh, ef)}
    k = float(ab) / ef
    A0 = {'A': pt(0, float(ab)), 'B': pt(0, 0), 'C': pt(ad, 0), 'D': pt(ad, float(ab))}
    A0 = {n: pt(p.x + eh + 1.5, p.y) for n, p in A0.items()}
    P = {**E0, **A0}
    w = W(P, fills=[('EFGH', PEACH), ('ABCD', YELLOW)])
    w.side('E', 'F', lab(ef))
    w.side('E', 'H', lab(eh))
    stem = rf'如圖，長方形 $ABCD\sim$ 長方形 $EFGH$（依對應順序），${OL("EF")}={lab(ef)}$ 公分、${OL("EH")}={lab(eh)}$ 公分。若 ${OL("AD")}$ 比 ${OL("EH")}$ 多 ${lab(more)}$ 公分，則 ${OL("AB")}$ 比 ${OL("EF")}$ 多幾公分？'
    item = with_figure(value(stem, ans, pick(ans, [more, ab, R(more * eh, ef), ans + ef, ef + more]), rf'${OL("AD")}:{OL("EH")}={OL("AB")}:{OL("EF")}$，${lab(ad)}:{lab(eh)}={OL("AB")}:{lab(ef)}$，${OL("AB")}={tex(ab)}$，多 ${tex(ab)}-{lab(ef)}={tex(ans)}$ 公分。'), w.svg())
    rec(item, P, [('len', 'E', 'F', ef), ('len', 'E', 'H', eh), ('len', 'A', 'D', ad), ('similar', list('ABCD'), list('EFGH'), R(eh, ad))], ('diff', 'A', 'B', 'E', 'F'), ans, 'b_rect')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ans)}$ 公分', rf'${lab(ad)}:{lab(eh)}={OL("AB")}:{lab(ef)}$，${OL("AB")}={tex(ab)}$，${tex(ab)}-{lab(ef)}={tex(ans)}$。', 2)


def b_alg(e, f, d):
    """四邊形 ABCD∼四邊形 EFGH，AB＝x、BC＝x＋d、EF＝e、FG＝f，求 x。"""
    x = R(e * d, f - e)
    assert x > 0
    for angs in ((80, 75, 100, 105), (100, 70, 95, 95), (110, 65, 85, 100)):
        try:
            Q = quad_from(angs, float(x), float(x + d))
            break
        except AssertionError:
            continue
    k = R(e, 1) / x
    Q2 = sim_copy(Q, 'EFGH', float(k), max(p.x for p in Q.values()) + 1.0 - min(p.x for p in Q.values()) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCD', YELLOW), ('EFGH', PEACH)])
    w.side('A', 'B', 'x')
    w.side('B', 'C', f'x+{d}')
    w.side('E', 'F', str(e))
    w.side('F', 'G', str(f))
    stem = rf'如圖，四邊形 $ABCD\sim$ 四邊形 $EFGH$（依對應順序），${OL("AB")}=x$、${OL("BC")}=x+{d}$、${OL("EF")}={e}$、${OL("FG")}={f}$。求 $x$。'
    item = with_figure(value(stem, x, pick(x, [R(f * d, f - e), x + d, R(e * f, d), f - e, d]), rf'${OL("AB")}:{OL("EF")}={OL("BC")}:{OL("FG")}$，$x:{e}=(x+{d}):{f}$，${f}x={e}x+{e * d}$，$x={tex(x)}$。'), w.svg())
    rec(item, P, [('len', 'E', 'F', e), ('len', 'F', 'G', f), ('diff', 'B', 'C', 'A', 'B', d), ('similar', list('ABCD'), list('EFGH'), k)], ('len', 'A', 'B'), x, 'b_alg')
    return hw(item, stem.replace('如圖，', ''), f'$x={tex(x)}$', rf'$x:{e}=(x+{d}):{f}$，${f}x={e}x+{e * d}$，$x={tex(x)}$。', 2)


def b_rects(a, b, c, d):
    """長方形 a×b 與 c×d 是否相似（真假由比值算）。"""
    sim = R(min(a, b), max(a, b)) == R(min(c, d), max(c, d))
    P = {'A': pt(0, b), 'B': pt(0, 0), 'C': pt(a, 0), 'D': pt(a, b), 'E': pt(a + 1.5, d), 'F': pt(a + 1.5, 0), 'G': pt(a + 1.5 + c, 0), 'H': pt(a + 1.5 + c, d)}
    w = W(P, fills=[('ABCD', YELLOW), ('EFGH', PEACH)])
    for x_, y_, t in (('B', 'C', a), ('A', 'B', b), ('F', 'G', c), ('E', 'F', d)):
        w.side(x_, y_, lab(t))
    stem = rf'如圖，長方形 $ABCD$ 的長、寬是 ${lab(a)}$、${lab(b)}$，長方形 $EFGH$ 的長、寬是 ${lab(c)}$、${lab(d)}$。下列敘述何者正確？'
    opts = [('相似，因為長和寬的比相同', sim), ('不相似，因為長和寬的比不同', not sim), ('相似，因為四個角都是直角', False), ('不相似，因為兩個長方形大小不同', False)]
    item = with_figure(truth_first(stem, opts, rf'寬÷長：${lab(b)}\div{lab(a)}={tex(R(b, a))}$、${lab(d)}\div{lab(c)}={tex(R(d, c))}$，{"相同，對應邊成比例，又四個角都是直角，所以相似" if sim else "不同，對應邊不成比例，所以不相似"}。角相等不夠，大小不同也可能相似。'), w.svg())
    rec(item, P, [('len', 'B', 'C', a), ('len', 'A', 'B', b), ('len', 'F', 'G', c), ('len', 'E', 'F', d)], ('rectsim',), int(sim), 'b_rects')
    return hw(item, rf'長方形 $ABCD$ 的長、寬是 ${lab(a)}$、${lab(b)}$，長方形 $EFGH$ 的長、寬是 ${lab(c)}$、${lab(d)}$。判斷兩個長方形是否相似，並說明理由。', '相似' if sim else '不相似',
              rf'寬÷長分別是 ${tex(R(b, a))}$、${tex(R(d, c))}$，{"相同，對應邊成比例、對應角相等" if sim else "不同，對應邊不成比例"}。', 2)


def b_only(kind):
    """只知道對應角相等／只知道對應邊成比例（概念，附反例圖）。"""
    if kind == 'angle':
        P = {'A': pt(0, 2), 'B': pt(0, 0), 'C': pt(3, 0), 'D': pt(3, 2), 'E': pt(4.2, 2), 'F': pt(4.2, 0), 'G': pt(6.2, 0), 'H': pt(6.2, 2)}
        stem = '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應角都相等，下列敘述何者正確？'
        opts = [('兩個四邊形不一定相似', 'CE'), ('兩個四邊形一定相似', 'NOT_CE'), ('兩個四邊形的對應邊一定成比例', 'SIDE'), ('兩個四邊形一定全等', 'CONG')]
        exp = '例如長方形 3×2 和正方形 2×2：角都是直角，但邊不成比例（課本 p.49 例 3）。'
        ans, sol = '不一定相似', '例如長方形 3×2 和正方形 2×2，角都相等但邊不成比例。'
        hs = '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應角都相等，它們一定相似嗎？舉例說明。'
    elif kind == 'side':
        P = {'A': polar(pt(0, 0), 2, 60), 'B': pt(0, 0), 'C': pt(2, 0), 'D': polar(pt(2, 0), 2, 60), 'E': pt(4.2, 2), 'F': pt(4.2, 0), 'G': pt(6.2, 0), 'H': pt(6.2, 2)}
        stem = '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應邊都成比例，下列敘述何者正確？'
        opts = [('兩個四邊形不一定相似', 'CE'), ('兩個四邊形一定相似', 'NOT_CE'), ('兩個四邊形的對應角一定相等', 'ANG'), ('兩個四邊形一定全等', 'CONG')]
        exp = '例如有 60° 角的菱形和正方形：四邊都成比例，但角不相等（課本 p.49 例 3）。'
        ans, sol = '不一定相似', '例如有 60° 角的菱形和正方形，邊成比例但角不相等。'
        hs = '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應邊都成比例，它們一定相似嗎？舉例說明。'
    else:
        P = {'A': polar(pt(0, 0), 2.6, 70), 'B': pt(0, 0), 'C': pt(2.6, 0), 'D': polar(pt(2.6, 0), 2.6, 70), 'E': pt(4.8, 2), 'F': pt(4.8, 0), 'G': pt(6.8, 0), 'H': pt(6.8, 2)}
        stem = '菱形 $ABCD$ 和正方形 $EFGH$，下列敘述何者正確？'
        opts = [('對應邊成比例，但不一定相似', 'SIDE&CE'), ('對應角相等，所以一定相似', 'ANG'), ('對應邊不成比例，所以一定不相似', 'NOT_SIDE'), ('兩個都是四邊等長，所以一定相似', 'NOT_CE')]
        exp = '菱形和正方形四邊都等長，對應邊成比例；但菱形的角可以不是直角，所以不一定相似。'
        ans, sol = '不一定相似', '邊成比例，但菱形的角可以不是 90°。'
        hs = '菱形 $ABCD$ 和正方形 $EFGH$ 一定相似嗎？說明理由。'
    w = W(P, fills=[('ABCD', YELLOW), ('EFGH', PEACH)])
    # 附圖的兩個四邊形就是反例：量對應角與對應邊（A↔E…），條件成立但不相似 ⇒「不一定相似」為真、「一定…」為假
    ang_eq = all(eq(angle(P[b], P[a], P[c]), angle(P[f], P[e], P[g])) for (a, b, c), (e, f, g) in zip(('DAB', 'ABC', 'BCD', 'CDA'), ('HEF', 'EFG', 'FGH', 'GHE')))
    rs = [dist(P[a], P[b]) / dist(P[e], P[f]) for (a, b), (e, f) in zip(('AB', 'BC', 'CD', 'DA'), ('EF', 'FG', 'GH', 'HE'))]
    side_p = all(eq(x, rs[0]) for x in rs)
    cond = ang_eq if kind == 'angle' else side_p
    ce = cond and not (ang_eq and side_p)  # 附圖滿足題目條件、卻不相似
    val = {'CE': ce, 'NOT_CE': not ce, 'SIDE': side_p if kind != 'angle' else False, 'ANG': ang_eq if kind == 'angle' else (ang_eq and False),
           'SIDE&CE': side_p and ce, 'NOT_SIDE': not side_p, 'CONG': ang_eq and side_p and eq(rs[0], 1)}
    if kind == 'angle':
        val['SIDE'] = side_p  # 反例中邊不成比例 ⇒ 「一定成比例」為假
    if kind == 'side':
        val['ANG'] = ang_eq
    opts = [(t, bool(val[v])) for t, v in opts]
    item = with_figure(truth_first(stem, opts, exp), w.svg())
    rec(item, P, [], tag='b_only:' + kind)
    return hw(item, hs, ans, sol, 2)


def b_pang(angs, ask='E'):
    """五邊形 ABCDE∼五邊形 PQRST，給 ABCDE 四個角，求 ∠T（＝∠E）。"""
    a, b, c, d, e = angs
    assert a + b + c + d + e == 540
    V = poly_angles([a, b, c, d, e], [3.0, 2.6, 2.4])
    Q = dict(zip('ABCDE', V))
    k = R(3, 4)
    Q2 = sim_copy(Q, 'PQRST', float(k), max(p.x for p in V) + 1.2 - min(p.x for p in V) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCDE', YELLOW), ('PQRST', PEACH)])
    w.arc('A', 'E', 'B', f'{a}°', r=15)
    w.arc('B', 'A', 'C', f'{b}°', r=15)
    w.arc('C', 'B', 'D', f'{c}°', r=15)
    w.arc('D', 'C', 'E', f'{d}°', r=15)
    w.arc('T', 'S', 'P', '?', r=15, color=RED)
    stem = rf'如圖，五邊形 $ABCDE\sim$ 五邊形 $PQRST$（依對應順序）。若 $\angle A={a}^\circ$、$\angle B={b}^\circ$、$\angle C={c}^\circ$、$\angle D={d}^\circ$，則 $\angle T=$？'
    item = with_figure(value(stem, e, dpick(e, [180 - e, 360 - a - b - c, R(540, 5), R(a + b + c + d, 4), e - 10]), rf'五邊形內角和 $540^\circ$：$\angle E=540^\circ-{a}^\circ-{b}^\circ-{c}^\circ-{d}^\circ={e}^\circ$，$\angle T=\angle E={e}^\circ$。'), w.svg())
    rec(item, P, [('ang', 'E', 'A', 'B', a), ('ang', 'A', 'B', 'C', b), ('ang', 'B', 'C', 'D', c), ('ang', 'C', 'D', 'E', d), ('similar', list('ABCDE'), list('PQRST'), k)], ('ang', 'S', 'T', 'P'), e, 'b_pang')
    return hw(item, stem.replace('如圖，', ''), f'${e}^\\circ$', rf'$\angle T=\angle E=540^\circ-{a + b + c + d}^\circ={e}^\circ$。', 1)


def b_prop(kind):
    """依對應順序寫比例式（概念）；真假由附圖座標量出的長度判斷。"""
    Q = quad_from((95, 75, 80, 110), 3.0, 4.5)
    k = R(3, 2)
    names = {'a': 'PQRS', 'b': 'KLMN', 'c': 'WXYZ'}[kind]
    Q2 = sim_copy(Q, names, float(k), max(p.x for p in Q.values()) + 1.0 - min(p.x for p in Q.values()) * float(k))
    P = {**Q, **Q2}
    w = W(P, fills=[('ABCD', YELLOW), (names, PEACH)])
    p, q, r_, s = names
    L = lambda u, v: dist(P[u], P[v])  # noqa: E731
    cands = [
        (rf'${OL("AB")}:{OL(p + q)}={OL("CD")}:{OL(r_ + s)}$', L('A', 'B') * L(r_, s), L(p, q) * L('C', 'D')),
        (rf'${OL("AB")}:{OL(p + q)}={OL(r_ + s)}:{OL("CD")}$', L('A', 'B') * L('C', 'D'), L(p, q) * L(r_, s)),
        (rf'${OL("AB")}:{OL(q + r_)}={OL("BC")}:{OL(p + q)}$', L('A', 'B') * L(p, q), L(q, r_) * L('B', 'C')),
        (rf'${OL("AD")}:{OL(p + q)}={OL("AB")}:{OL(p + s)}$', L('A', 'D') * L(p, s), L(p, q) * L('A', 'B')),
    ]
    opts = [(t, abs(x - y) < 1e-6) for t, x, y in cands]
    stem = rf'如圖，四邊形 $ABCD\sim$ 四邊形 ${names}$（依對應順序）。下列比例式何者正確？'
    item = with_figure(truth_first(stem, opts, rf'依對應順序 $A\leftrightarrow {p}$、$B\leftrightarrow {q}$、$C\leftrightarrow {r_}$、$D\leftrightarrow {s}$，對應邊的比要同一個方向：${OL("AB")}:{OL(p + q)}={OL("CD")}:{OL(r_ + s)}$。'), w.svg())
    rec(item, P, [('similar', list('ABCD'), list(names), k)], tag='b_prop:' + kind)
    return hw(item, rf'四邊形 $ABCD\sim$ 四邊形 ${names}$（依對應順序）。寫出和 ${OL("AB")}:{OL(p + q)}$ 相等的兩個比。', rf'${OL("BC")}:{OL(q + r_)}$、${OL("CD")}:{OL(r_ + s)}$（或 ${OL("DA")}:{OL(s + p)}$）', '依對應順序，對應邊的比都相等。', 1)


# ═════════════════ 1-3(3) AA 相似性質 ═════════════════
def _tri_fig(T0, fill=PEACH):
    return W(T0, fills=[('ABC', fill)])


def c_find(a, b):
    """△ABC 中 ∠A＝a、∠B＝b，哪一個三角形和它相似（AA）；真假由三角比較。"""
    c = 180 - a - b
    cands = [((a, c), None), ((a, b + 5), None), ((b, c + 10), None), ((c, 90 if a + c != 90 else 80), None)]  # 真假在下面由三個角比對算出
    opts = []
    for (x, y), _ in cands:
        z = 180 - x - y
        opts.append((rf'兩個內角是 ${x}^\circ$、${y}^\circ$ 的三角形', sorted([x, y, z]) == sorted([a, b, c])))
    T0 = tri_angles(a, b)
    w = _tri_fig(T0)
    w.arc('A', 'B', 'C', f'{a}°')
    w.arc('B', 'C', 'A', f'{b}°')
    stem = rf'如圖，$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$。下列哪一個三角形一定和 $\triangle ABC$ 相似？'
    item = with_figure(truth_first(stem, opts, rf'$\angle C=180^\circ-{a}^\circ-{b}^\circ={c}^\circ$。有兩個角是 ${a}^\circ$、${c}^\circ$ 的三角形，第三個角是 ${b}^\circ$，三組角都相等（AA 相似性質）。'), w.svg())
    rec(item, T0, [('ang', 'B', 'A', 'C', a), ('ang', 'A', 'B', 'C', b)], tag='c_find')
    return hw(item, rf'$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$；$\triangle PQR$ 中 $\angle P={a}^\circ$、$\angle Q={c}^\circ$。兩個三角形相似嗎？寫出依據與對應的相似式。', rf'相似（AA），$\triangle ABC\sim\triangle PRQ$',
              rf'$\angle C={c}^\circ=\angle Q$、$\angle A=\angle P$，AA 相似，對應頂點 $A\leftrightarrow P$、$B\leftrightarrow R$、$C\leftrightarrow Q$。', 2)


def c_corr(a, b):
    """△ABC（∠A＝a、∠B＝b）與 △DEF（∠D＝a、∠F＝b）：依對應順序的相似式；真假由三角比對。"""
    c = 180 - a - b
    assert len({a, b, c}) == 3, f"三個角要互不相等，對應才唯一：{a},{b},{c}"
    TA = tri_angles(a, b, 5.0)
    TD0 = tri_angles(a, c, 3.5)  # ∠D＝a、∠E＝c、∠F＝b
    TD = {'D': pt(TD0['A'].x + 7, TD0['A'].y), 'E': pt(TD0['B'].x + 7, 0), 'F': pt(TD0['C'].x + 7, 0)}
    P = {**TA, **TD}
    w = W(P, fills=[('ABC', YELLOW), ('DEF', PEACH)])
    w.arc('A', 'B', 'C', f'{a}°')
    w.arc('B', 'C', 'A', f'{b}°')
    w.arc('D', 'E', 'F', f'{a}°')
    w.arc('F', 'D', 'E', f'{b}°')
    ang = {'A': a, 'B': b, 'C': c, 'D': a, 'E': c, 'F': b}
    cands = ['DFE', 'DEF', 'EDF', 'FED']
    opts = [(SIMT('ABC', t), all(ang[x] == ang[y] for x, y in zip('ABC', t))) for t in cands]
    stem = rf'如圖，$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$；$\triangle DEF$ 中 $\angle D={a}^\circ$、$\angle F={b}^\circ$。下列哪一個寫法正確（依對應順序）？'
    item = with_figure(truth_first(stem, opts, rf'$\angle A=\angle D$、$\angle B=\angle F$，對應頂點 $A\leftrightarrow D$、$B\leftrightarrow F$、$C\leftrightarrow E$，寫成 $\triangle ABC\sim\triangle DFE$（AA）。'), w.svg())
    rec(item, P, [('ang', 'B', 'A', 'C', a), ('ang', 'A', 'B', 'C', b), ('ang', 'E', 'D', 'F', a), ('ang', 'D', 'F', 'E', b), ('simtri', 'ABC', 'DFE')], tag='c_corr')
    return hw(item, rf'$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$；$\triangle DEF$ 中 $\angle D={a}^\circ$、$\angle F={b}^\circ$。依對應順序寫出兩個三角形的相似式，並寫出依據。', r'$\triangle ABC\sim\triangle DFE$（AA）',
              rf'$\angle A=\angle D$、$\angle B=\angle F$（AA），$C\leftrightarrow E$。', 2)


def c_par(ad, de, ae, ec, rot=0):
    """DE // BC，給 AD、DE、AE、EC 求 BC（例 5 型）。"""
    k = R(ae + ec, ae)
    bc = de * k
    t0 = tri_sides(de, ae, ad)  # △ADE：DE 在底、A 在上
    Dp, Ep, A = t0['B'], t0['C'], t0['A']
    B, C = scl(A, Dp, float(k)), scl(A, Ep, float(k))
    P = {'A': A, 'B': B, 'C': C, 'D': Dp, 'E': Ep}
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.side('A', 'D', lab(ad), away='C')
    w.side('D', 'E', lab(de), away='A')
    w.side('A', 'E', lab(ae), away='B')
    w.side('E', 'C', lab(ec), away='B')
    w.side('B', 'C', '?', away='A', color=RED)
    stem = rf'如圖，$\triangle ABC$ 中 $D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("DE")}$ // ${OL("BC")}$。若 ${OL("AD")}={lab(ad)}$、${OL("DE")}={lab(de)}$、${OL("AE")}={lab(ae)}$、${OL("EC")}={lab(ec)}$，則 ${OL("BC")}=$？'
    item = with_figure(value(stem, bc, pick(bc, [R(de * ec, ae), de + ec, R(de * ae, ae + ec), R(de * (ae + ec), ad), de * 2, bc + 2, bc - 1]), rf'${OL("DE")}$ // ${OL("BC")}$，同位角相等，$\triangle ADE\sim\triangle ABC$（AA）。${OL("DE")}:{OL("BC")}={OL("AE")}:{OL("AC")}$，${lab(de)}:{OL("BC")}={lab(ae)}:{lab(ae + ec)}$，${OL("BC")}={tex(bc)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'D', 'E', de), ('len', 'A', 'E', ae), ('len', 'E', 'C', ec), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C'), ('par', 'D', 'E', 'B', 'C')], ('len', 'B', 'C'), bc, 'c_par')
    return hw(item, stem.replace('如圖，', ''), f'${tex(bc)}$', rf'$\triangle ADE\sim\triangle ABC$（AA），${lab(de)}:{OL("BC")}={lab(ae)}:{lab(ae + ec)}$，${OL("BC")}={tex(bc)}$。', 2)


def c_par2(ad, db, de, angA=62):
    """DE // BC，AD、DB、DE 求 BC。"""
    k = R(ad + db, ad)
    bc = de * k
    A = pt(0, 0)
    # AD＝ad 固定，二分 AE 的長度讓 DE＝de（∠A 固定）
    assert dist(polar(A, ad, 240), polar(A, 0.0, 240 + angA)) < de
    lo, hi_ = 0.0, 50.0
    for _i in range(200):
        m = (lo + hi_) / 2
        if dist(polar(A, ad, 240), polar(A, m, 240 + angA)) < de:
            lo = m
        else:
            hi_ = m
    ae_len = (lo + hi_) / 2
    Dp, Ep = polar(A, ad, 240), polar(A, ae_len, 240 + angA)
    B, C = scl(A, Dp, float(k)), scl(A, Ep, float(k))
    P = {'A': A, 'B': B, 'C': C, 'D': Dp, 'E': Ep}
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.side('A', 'D', lab(ad), away='C')
    w.side('D', 'B', lab(db), away='C')
    w.side('D', 'E', lab(de), away='A')
    w.side('B', 'C', '?', away='A', color=RED)
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("DE")}$ // ${OL("BC")}$。若 ${OL("AD")}={lab(ad)}$、${OL("DB")}={lab(db)}$、${OL("DE")}={lab(de)}$，則 ${OL("BC")}=$？'
    item = with_figure(value(stem, bc, pick(bc, [R(de * db, ad), de + db, R(de * ad, ad + db), R(de * (ad + db), db), de * 2]), rf'$\triangle ADE\sim\triangle ABC$（AA），${OL("AD")}:{OL("AB")}={OL("DE")}:{OL("BC")}$，${lab(ad)}:{lab(ad + db)}={lab(de)}:{OL("BC")}$，${OL("BC")}={tex(bc)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'D', 'B', db), ('len', 'D', 'E', de), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C'), ('par', 'D', 'E', 'B', 'C')], ('len', 'B', 'C'), bc, 'c_par2')
    return hw(item, stem.replace('如圖，', ''), f'${tex(bc)}$', rf'${lab(ad)}:{lab(ad + db)}={lab(de)}:{OL("BC")}$，${OL("BC")}={tex(bc)}$。', 2)


def _cross(ad, ae, ec, angA=50):
    """∠B＝∠AED 的圖：AB＝AE·AC/AD；D 在 AB 上、E 在 AC 上。回傳點與 AB。"""
    ac = ae + ec
    ab = R(ae * ac, ad)
    assert ab > ad, '要有 D 在 AB 上（BD > 0）'
    A = pt(0, 0)
    B, C = polar(A, float(ab), 205), polar(A, ac, 205 + angA)
    Dp, Ep = polar(A, ad, 205), polar(A, ae, 205 + angA)
    close(angle(B, A, C), angle(Ep, A, Dp))
    close(angle(B, A, C) - angle(B, A, C), 0)
    return dict(A=A, B=B, C=C, D=Dp, E=Ep), ab


def c_cross(ad, ae, ec):
    """∠B＝∠AED，求 BD（例 5 隨堂型）。"""
    P, ab = _cross(ad, ae, ec)
    bd = ab - ad
    close(angle(P['B'], P['A'], P['C']), angle(P['E'], P['A'], P['D']))  # ∠ABC＝∠AED
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.arc('B', 'A', 'C', '', r=18, color=RED)
    w.arc('E', 'A', 'D', '', r=14, color=RED)
    w.side('A', 'D', lab(ad), away='C')
    w.side('A', 'E', lab(ae), away='B')
    w.side('E', 'C', lab(ec), away='B')
    w.side('D', 'B', '?', away='C', color=RED)
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，$\angle B=\angle AED$。若 ${OL("AD")}={lab(ad)}$、${OL("AE")}={lab(ae)}$、${OL("EC")}={lab(ec)}$，則 ${OL("BD")}=$？'
    wrong_ab = R(ad * (ae + ec), ae)
    item = with_figure(value(stem, bd, pick(bd, [ab, wrong_ab - ad, R(ad * ec, ae), wrong_ab, bd + 2 * ad]), rf'$\angle A=\angle A$、$\angle B=\angle AED$，$\triangle ABC\sim\triangle AED$（AA）。${OL("AB")}:{OL("AE")}={OL("AC")}:{OL("AD")}$，${OL("AB")}:{lab(ae)}={lab(ae + ec)}:{lab(ad)}$，${OL("AB")}={tex(ab)}$，${OL("BD")}={tex(ab)}-{lab(ad)}={tex(bd)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'A', 'E', ae), ('len', 'E', 'C', ec), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C'), ('eqang', ['A', 'B', 'C'], ['A', 'E', 'D'])], ('len', 'B', 'D'), bd, 'c_cross')
    return hw(item, stem.replace('如圖，', ''), f'${tex(bd)}$', rf'$\triangle ABC\sim\triangle AED$（AA），${OL("AB")}:{lab(ae)}={lab(ae + ec)}:{lab(ad)}$，${OL("AB")}={tex(ab)}$，${OL("BD")}={tex(bd)}$。', 2)


def c_cross2(ad, ab, ac):
    """∠ADE＝∠C，求 EC。"""
    ae = R(ad * ab, ac)
    ec = ac - ae
    assert 0 < ae < ac and ad < ab
    A = pt(0, 0)
    B, C = polar(A, ab, 210), polar(A, ac, 262)
    Ep, Dp = polar(A, float(ae), 262), polar(A, ad, 210)
    P = {'A': A, 'B': B, 'C': C, 'D': Dp, 'E': Ep}
    close(angle(Dp, A, Ep), angle(C, A, B))  # ∠ADE＝∠ACB
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.arc('C', 'A', 'B', '', r=18, color=RED)
    w.arc('D', 'A', 'E', '', r=14, color=RED)
    w.side('A', 'D', lab(ad), away='C')
    w.side('D', 'B', lab(ab - ad), away='C')
    w.side('E', 'C', '?', away='B', color=RED)
    w.side('A', 'C', '', away='B')
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，$\angle ADE=\angle C$。若 ${OL("AD")}={lab(ad)}$、${OL("DB")}={lab(ab - ad)}$、${OL("AC")}={lab(ac)}$，則 ${OL("EC")}=$？'
    item = with_figure(value(stem, ec, pick(ec, [ae, R(ad * ac, ab), ac - R(ad * ac, ab), ec + ad, ac - ad]), rf'$\angle A=\angle A$、$\angle ADE=\angle C$，$\triangle ADE\sim\triangle ACB$（AA）。${OL("AD")}:{OL("AC")}={OL("AE")}:{OL("AB")}$，${lab(ad)}:{lab(ac)}={OL("AE")}:{lab(ab)}$，${OL("AE")}={tex(ae)}$，${OL("EC")}={tex(ec)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'A', 'B', ab), ('len', 'A', 'C', ac), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C'), ('eqang', ['A', 'D', 'E'], ['A', 'C', 'B'])], ('len', 'E', 'C'), ec, 'c_cross2')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ec)}$', rf'$\triangle ADE\sim\triangle ACB$（AA），${OL("AE")}={tex(ae)}$，${OL("EC")}={lab(ac)}-{tex(ae)}={tex(ec)}$。', 2)


def c_rect(ab, ad):
    """長方形 ABCD，E 在 BC 上，AE ⊥ BD，求 BE（自我評量 4 型）。"""
    be = R(ab * ab, ad)
    assert be < ad
    B, C, A, Dd = pt(0, 0), pt(ad, 0), pt(0, ab), pt(ad, ab)
    E = pt(float(be), 0)
    F = meet(A, E, B, Dd)
    P = {'A': A, 'B': B, 'C': C, 'D': Dd, 'E': E, 'F': F}
    w = W(P, fills=[('ABCD', YELLOW)])
    w.seg('B', 'D')
    w.seg('A', 'E')
    w.right('F', 'A', 'D')
    w.side('A', 'B', lab(ab), away='C')
    w.side('A', 'D', lab(ad), away='B')
    w.side('B', 'E', '?', away='A', color=RED)
    w.at('F', (0.6, -1))
    stem = rf'如圖，長方形 $ABCD$ 中，$E$ 在 ${OL("BC")}$ 上，${OL("AE")}\perp{OL("BD")}$。若 ${OL("AB")}={lab(ab)}$、${OL("AD")}={lab(ad)}$，則 ${OL("BE")}=$？'
    item = with_figure(value(stem, be, pick(be, [R(ad * ad, ab), R(ab * ad, ab + ad), ad - ab, R(ad, 2), R(ab, 2)]), rf'$\angle BAE$ 和 $\angle ADB$ 都是 $\angle DAE$ 的餘角，所以相等；又 $\angle ABE=\angle DAB=90^\circ$，$\triangle ABE\sim\triangle DAB$（AA）。${OL("AB")}:{OL("DA")}={OL("BE")}:{OL("AB")}$，${lab(ab)}:{lab(ad)}={OL("BE")}:{lab(ab)}$，${OL("BE")}={tex(be)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('len', 'A', 'D', ad), ('perp', 'A', 'E', 'B', 'D'), ('ang', 'A', 'B', 'C', 90), ('ang', 'B', 'A', 'D', 90), ('on', 'E', 'B', 'C')], ('len', 'B', 'E'), be, 'c_rect')
    return hw(item, stem.replace('如圖，', ''), f'${tex(be)}$', rf'$\triangle ABE\sim\triangle DAB$（AA），${lab(ab)}:{lab(ad)}={OL("BE")}:{lab(ab)}$，${OL("BE")}={tex(be)}$。', 2)


def c_ratio(kind, letters='ABCDE'):
    """依相似三角形寫比例式；選項真假用附圖座標量長度判斷。letters：把 A～E 換成別的字母（作業同卷不互給）。"""
    item = _c_ratio(kind)
    if letters == 'ABCDE':
        return item
    tr = str.maketrans('ABCDE', letters)
    fix = lambda t: t.translate(tr) if isinstance(t, str) else t  # noqa: E731
    h = item['hw']
    h.update(stem=fix(h['stem']), answer=fix(h['answer']), solution=fix(h['solution']))
    # 附圖用同一組座標、換上新字母
    P = {fix(k): pt(*v) for k, v in item['geo']['P'].items()}
    w = W(P, fills=[(fix('ABC'), YELLOW)])
    w.seg(fix('D'), fix('E'))
    item['figure'] = w.svg()
    return item


def _c_ratio(kind):
    if kind == 'aed':
        P, _ = _cross(4, 6, 4)
        cond, given = r'$\angle B=\angle AED$', ('eqang', ['A', 'B', 'C'], ['A', 'E', 'D'])
    elif kind == 'par':
        A = pt(0, 0)
        P = {'A': A, 'B': polar(A, 9, 240), 'C': polar(A, 7.5, 300), 'D': polar(A, 6, 240), 'E': polar(A, 5, 300)}
        cond, given = rf'${OL("DE")}$ // ${OL("BC")}$', ('par', 'D', 'E', 'B', 'C')
    else:
        A = pt(0, 0)
        ab, ac, ad = 10, 7, 4
        ae = ad * ab / ac
        P = {'A': A, 'B': polar(A, ab, 210), 'C': polar(A, ac, 262), 'D': polar(A, ad, 210), 'E': polar(A, ae, 262)}
        cond, given = r'$\angle ADE=\angle C$', ('eqang', ['A', 'D', 'E'], ['A', 'C', 'B'])
    L = lambda u, v: dist(P[u], P[v])  # noqa: E731
    cands = [
        (rf'${OL("AD")}:{OL("AB")}={OL("AE")}:{OL("AC")}$', L('A', 'D') * L('A', 'C'), L('A', 'B') * L('A', 'E')),
        (rf'${OL("AB")}:{OL("AE")}={OL("AC")}:{OL("AD")}$', L('A', 'B') * L('A', 'D'), L('A', 'E') * L('A', 'C')),
        (rf'${OL("AD")}:{OL("DB")}={OL("DE")}:{OL("BC")}$', L('A', 'D') * L('B', 'C'), L('D', 'B') * L('D', 'E')),
        (rf'${OL("AE")}:{OL("AB")}={OL("BC")}:{OL("DE")}$', L('A', 'E') * L('D', 'E'), L('A', 'B') * L('B', 'C')),
    ]
    opts = [(t, abs(x - y) < 1e-6) for t, x, y in cands]
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，{cond}。下列比例式何者正確？'
    right_t = [t for t, v in opts if v][0]
    pair = r'$\triangle ADE\sim\triangle ABC$' if kind == 'par' else (r'$\triangle AED\sim\triangle ABC$' if kind == 'aed' else r'$\triangle ADE\sim\triangle ACB$')
    item = with_figure(truth_first(stem, opts, rf'共用 $\angle A$，加上{cond}，{pair}（AA）。依對應頂點寫對應邊：{right_t}。'), w.svg())
    rec(item, P, [given, ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C')], tag='c_ratio:' + kind)
    return hw(item, rf'$D$、$E$ 分別在 $\overline{{AB}}$、$\overline{{AC}}$ 上，{cond}。寫出相似的兩個三角形（依對應順序），並寫出一個正確的比例式。', f'{pair}，{right_t}', f'共用 $\\angle A$ 與{cond}，AA 相似。', 2)


def c_bow(ae, ec, ab):
    """AB // CD，AC、BD 交於 E，求 CD。"""
    k = R(ec, ae)
    cd = ab * k
    E = pt(0, 0)
    A = polar(E, ae, 150)
    B = pt(A.x + ab, A.y)
    C = scl(E, A, -float(k))
    Dd = scl(E, B, -float(k))
    P = {'A': A, 'B': B, 'C': C, 'D': Dd, 'E': E}
    w = W(P, fills=[('ABE', YELLOW), ('CDE', PEACH)])
    w.side('A', 'B', lab(ab), away='E')
    w.side('A', 'E', lab(ae), away='B')
    w.side('E', 'C', lab(ec), away='D')
    w.side('C', 'D', '?', away='E', color=RED)
    stem = rf'如圖，${OL("AB")}$ // ${OL("CD")}$，${OL("AC")}$ 與 ${OL("BD")}$ 交於 $E$。若 ${OL("AE")}={lab(ae)}$、${OL("EC")}={lab(ec)}$、${OL("AB")}={lab(ab)}$，則 ${OL("CD")}=$？'
    item = with_figure(value(stem, cd, pick(cd, [R(ab * ae, ec), ab + ec - ae, R(ab * ec, ae + ec), ab, ab * (k + 1)]), rf'${OL("AB")}$ // ${OL("CD")}$，內錯角相等（$\angle A=\angle C$、$\angle B=\angle D$），$\triangle ABE\sim\triangle CDE$（AA）。${OL("AB")}:{OL("CD")}={OL("AE")}:{OL("CE")}$，${OL("CD")}={tex(cd)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'E', ae), ('len', 'E', 'C', ec), ('len', 'A', 'B', ab), ('par', 'A', 'B', 'C', 'D'), ('on', 'E', 'A', 'C'), ('on', 'E', 'B', 'D')], ('len', 'C', 'D'), cd, 'c_bow')
    return hw(item, stem.replace('如圖，', ''), f'${tex(cd)}$', rf'$\triangle ABE\sim\triangle CDE$（AA），${lab(ab)}:{OL("CD")}={lab(ae)}:{lab(ec)}$，${OL("CD")}={tex(cd)}$。', 2)


def c_concept(kind):
    """AA 相似的概念：選項真假依三角形的角判斷（附反例或例子的圖）。"""
    if kind == 'one':
        stem = '$\\triangle ABC$ 和 $\\triangle DEF$ 中，目前只知道 $\\angle A=\\angle D$，其餘角度未知。下列敘述何者正確？'
        opts = [('不一定相似', True), ('一定相似', False), ('一定不相似', False), ('一定全等', False)]
        exp = '例如正三角形和 30°-60°-90° 三角形都有 60° 的角，但不相似；而兩個正三角形也有一組 60° 的角相等，卻相似。所以只知道一組角相等，不一定相似。'
        T1, T2 = tri_angles(60, 60, 3), tri_angles(60, 90, 3)
        hs, ans, sol = '$\\triangle ABC$ 和 $\\triangle DEF$ 中，目前只知道 $\\angle A=\\angle D$，其餘角度未知。它們一定相似嗎？舉例說明。', '不一定相似（反例：正三角形和 30°-60°-90° 三角形）', '正三角形和 30°-60°-90° 三角形都有 60° 的角，但不相似。'
    elif kind == 'iso':
        stem = '兩個等腰三角形的頂角都是 $40^\\circ$，下列敘述何者正確？'
        opts = [('一定相似，底角都是 70°', True), ('不一定相似，還要知道腰長', False), ('一定全等', False), ('一定不相似', False)]
        exp = '底角都是 (180°－40°)÷2＝70°，三組角都相等，AA 相似；腰長不同時不全等。'
        T1, T2 = tri_angles(40, 70, 2.2), tri_angles(40, 70, 3.4)
        hs, ans, sol = '兩個等腰三角形的頂角都是 $40^\\circ$，它們一定相似嗎？說明理由。', '一定相似，底角都是 70°（AA）', '底角都是 70°，AA 相似。'
    else:
        stem = '兩個直角三角形，下列哪一個條件可以確定它們相似？'
        opts = [('各有一個銳角是 35°', True), ('各有一股長 3', False), ('斜邊都是 5', False), ('都有一個直角', False)]
        exp = '直角三角形已有一組直角相等，再一組銳角相等就是 AA；一股或斜邊相等、只有直角相等，都不能確定。'
        T1, T2 = tri_angles(90, 35, 2.2), tri_angles(90, 35, 3.4)
        hs, ans, sol = '兩個直角三角形各有一個 $35^\\circ$ 的銳角，它們一定相似嗎？說明理由。', '一定相似（直角與 35° 兩組角相等，AA）', '直角相等、35° 相等，AA 相似。'
    P = {**{n + '1': p for n, p in T1.items()}, **{n + '2': pt(p.x + 5, p.y) for n, p in T2.items()}}
    w = W(P, fills=[(['A1', 'B1', 'C1'], YELLOW), (['A2', 'B2', 'C2'], PEACH)], names=[])
    item = with_figure(statement(stem, opts, exp), w.svg())
    rec(item, P, [], tag='c_concept:' + kind)
    return hw(item, hs, ans, sol, 2)


# ═════════════════ 1-3(4) SAS、SSS 相似性質 ═════════════════
def d_nest(ad, db, ae, ec, ask=False):
    """∠A 共用，判斷 SAS（巢狀）；真假由比值計算。"""
    ab, ac = ad + db, ae + ec
    c1 = R(ab, ae) == R(ac, ad)  # △ABC∼△AED
    c2 = R(ab, ad) == R(ac, ae)  # △ABC∼△ADE（DE // BC）
    A = pt(0, 0)
    B, C = polar(A, ab, 200), polar(A, ac, 250)
    Dp, Ep = polar(A, ad, 200), polar(A, ae, 250)
    P = {'A': A, 'B': B, 'C': C, 'D': Dp, 'E': Ep}
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.side('A', 'D', lab(ad), away='C')
    w.side('D', 'B', lab(db), away='C')
    w.side('A', 'E', lab(ae), away='B')
    w.side('E', 'C', lab(ec), away='B')
    opts = [(SIMT('ABC', 'AED') + '（SAS）', c1), (SIMT('ABC', 'ADE') + '（SAS）', c2), (SIMT('ABC', 'AED') + '（SSS）', False), ('不相似', not (c1 or c2))]
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("AD")}={lab(ad)}$、${OL("DB")}={lab(db)}$、${OL("AE")}={lab(ae)}$、${OL("EC")}={lab(ec)}$。下列敘述何者正確？'
    r1 = rf'${OL("AB")}:{OL("AE")}={lab(ab)}:{lab(ae)}$、${OL("AC")}:{OL("AD")}={lab(ac)}:{lab(ad)}$'
    r2 = rf'${OL("AB")}:{OL("AD")}={lab(ab)}:{lab(ad)}$、${OL("AC")}:{OL("AE")}={lab(ac)}:{lab(ae)}$'
    if c1:
        exp = rf'{r1}，比值都是 ${tex(R(ab, ae))}$，又 $\angle A$ 共用（夾角），所以 $\triangle ABC\sim\triangle AED$（SAS）。只知道兩組邊，不能用 SSS。'
        ans = r'$\triangle ABC\sim\triangle AED$（SAS）'
    elif c2:
        exp = rf'{r2}，比值都是 ${tex(R(ab, ad))}$，又 $\angle A$ 共用，所以 $\triangle ABC\sim\triangle ADE$（SAS）。'
        ans = r'$\triangle ABC\sim\triangle ADE$（SAS）'
    else:
        exp = rf'兩種對應都試：{r1}，比值 ${tex(R(ab, ae))}$ 和 ${tex(R(ac, ad))}$ 不同；{r2}，比值 ${tex(R(ab, ad))}$ 和 ${tex(R(ac, ae))}$ 也不同。若兩個三角形相似，共用的 $\angle A$ 一定可以互相對應（另一個角也等於 $\angle A$ 時，交換這兩個等角頂點仍是相似的對應），只有這兩種配法；兩種都不成比例，所以 $\triangle ABC$ 和 $\triangle ADE$ 不相似。'
        ans = '不相似（共用 ∠A 的兩種配法，夾邊都不成比例）'
    assert [c1, c2].count(True) <= 1
    item = with_figure(truth_first(stem, opts, exp), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'D', 'B', db), ('len', 'A', 'E', ae), ('len', 'E', 'C', ec), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C')], tag='d_nest')
    return hw(item, stem.replace('如圖，', '').replace('下列敘述何者正確？', '判斷 $\\triangle ABC$ 是否和 $\\triangle AED$ 或 $\\triangle ADE$ 相似（兩種對應都要檢查），寫出結論與理由。'), ans, exp, 2)


def d_scissors(ab, cb, cd, k=None):
    """AC、ED 交於 B，AB＝BE、CB＝BD（對頂角），已知 CD 求 AE（例 6 型，可不等長：AB:CB＝BE:BD）。"""
    be, bd = ab, cb
    kk = R(ab, cb)
    ae = cd * kk
    # △CBD：CB＝cb、BD＝cb、CD＝cd ⇒ 夾角
    half = degrees(2 * __import__('math').asin(cd / (2 * cb))) / 2
    B = pt(0, 0)
    A, E = polar(B, ab, 180 - half), polar(B, be, 180 + half)
    C, Dd = polar(B, cb, -half), polar(B, bd, half)
    P = {'A': A, 'B': B, 'C': C, 'D': Dd, 'E': E}
    w = W(P, fills=[('ABE', YELLOW), ('CBD', PEACH)])
    w.seg('A', 'C')
    w.seg('E', 'D')
    w.side('A', 'B', lab(ab), away='E')
    w.side('B', 'E', lab(be), away='A')
    w.side('B', 'C', lab(cb), away='D')
    w.side('B', 'D', lab(bd), away='C')
    w.side('C', 'D', lab(cd), away='B')
    w.side('A', 'E', '?', away='B', color=RED)
    stem = rf'如圖，${OL("AC")}$ 與 ${OL("ED")}$ 交於 $B$，${OL("AB")}={OL("BE")}={lab(ab)}$、${OL("CB")}={OL("BD")}={lab(cb)}$。若 ${OL("CD")}={lab(cd)}$，則 ${OL("AE")}=$？'
    item = with_figure(value(stem, ae, pick(ae, [cd + ab - cb, R(cd, kk), cd * kk * kk, ab, cd + kk]), rf'${OL("AB")}:{OL("CB")}={OL("BE")}:{OL("BD")}={tex(kk)}$，$\angle ABE=\angle CBD$（對頂角），$\triangle ABE\sim\triangle CBD$（SAS）。${OL("AE")}={tex(kk)}\times{lab(cd)}={tex(ae)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('len', 'B', 'E', be), ('len', 'C', 'B', cb), ('len', 'B', 'D', bd), ('len', 'C', 'D', cd), ('on', 'B', 'A', 'C'), ('on', 'B', 'E', 'D')], ('len', 'A', 'E'), ae, 'd_scissors')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ae)}$', rf'$\triangle ABE\sim\triangle CBD$（SAS），${OL("AE")}:{lab(cd)}={lab(ab)}:{lab(cb)}$，${OL("AE")}={tex(ae)}$。', 2)


def d_nest_bc(ad, db, ae, ec, de):
    """巢狀 SAS（自我評量 5 型）：求 BC。"""
    ab, ac = ad + db, ae + ec
    assert R(ab, ae) == R(ac, ad)
    kk = R(ab, ae)
    bc = de * kk
    cosA = (ad * ad + ae * ae - de * de) / (2 * ad * ae)
    assert -1 < cosA < 1, '△ADE 不存在'
    angA = degrees(acos(cosA))
    A = pt(0, 0)
    B, C = polar(A, ab, 200), polar(A, ac, 200 + angA)
    Dp, Ep = polar(A, ad, 200), polar(A, ae, 200 + angA)
    P = {'A': A, 'B': B, 'C': C, 'D': Dp, 'E': Ep}
    w = W(P, fills=[('ABC', YELLOW)])
    w.seg('D', 'E')
    w.side('A', 'D', lab(ad), away='C')
    w.side('D', 'B', lab(db), away='C')
    w.side('A', 'E', lab(ae), away='B')
    w.side('E', 'C', lab(ec), away='B')
    w.side('D', 'E', lab(de), away='A')
    w.side('B', 'C', '?', away='A', color=RED)
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("AD")}={lab(ad)}$、${OL("DB")}={lab(db)}$、${OL("AE")}={lab(ae)}$、${OL("EC")}={lab(ec)}$、${OL("DE")}={lab(de)}$，則 ${OL("BC")}=$？'
    item = with_figure(value(stem, bc, pick(bc, [de * R(ab, ad), de * R(ac, ae), de + db, de + ec, R(de * ad, ae)]), rf'${OL("AB")}:{OL("AE")}={lab(ab)}:{lab(ae)}$、${OL("AC")}:{OL("AD")}={lab(ac)}:{lab(ad)}$，比值都是 ${tex(kk)}$，又共用 $\angle A$，$\triangle ABC\sim\triangle AED$（SAS）。${OL("BC")}:{OL("ED")}={tex(kk)}$，${OL("BC")}={tex(bc)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'D', ad), ('len', 'D', 'B', db), ('len', 'A', 'E', ae), ('len', 'E', 'C', ec), ('len', 'D', 'E', de), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C')], ('len', 'B', 'C'), bc, 'd_nest_bc')
    return hw(item, stem.replace('如圖，', ''), f'${tex(bc)}$', rf'$\triangle ABC\sim\triangle AED$（SAS），${OL("BC")}={tex(kk)}\times{lab(de)}={tex(bc)}$。', 2)


def _ssim(x, y):
    a, b = sorted(x), sorted(y)
    return R(a[0], b[0]) == R(a[1], b[1]) == R(a[2], b[2])


def d_sss_pick(base, cands):
    """三邊 base 的三角形，哪一個和它相似（SSS）；真假由排序後的比值算。"""
    opts = [(f'三邊 {"、".join(lab(v) for v in c)}', _ssim(base, c)) for c in cands]
    T0 = tri_sides(*sorted(base, reverse=True))
    w = _tri_fig(T0)
    a, b, c = sorted(base, reverse=True)
    w.side('B', 'C', lab(a))
    w.side('C', 'A', lab(b))
    w.side('A', 'B', lab(c))
    stem = rf'如圖，$\triangle ABC$ 的三邊長是 ${lab(a)}$、${lab(b)}$、${lab(c)}$。下列哪一個三角形和 $\triangle ABC$ 相似？'
    good = [c_ for c_, v in zip(cands, [o[1] for o in opts]) if v][0]
    item = with_figure(truth_first(stem, opts, rf'三邊由小到大排，比值要都相同：${":".join(lab(v) for v in sorted(base))}={":".join(lab(v) for v in sorted(good))}$（SSS）。'), w.svg())
    rec(item, T0, [('len', 'B', 'C', a), ('len', 'C', 'A', b), ('len', 'A', 'B', c)], tag='d_sss_pick')
    return hw(item, rf'$\triangle ABC$ 的三邊長是 ${lab(a)}$、${lab(b)}$、${lab(c)}$；$\triangle DEF$ 的三邊長是 {"、".join("$" + lab(v) + "$" for v in good)}。兩個三角形相似嗎？說明理由。', '相似（SSS）',
              rf'由小到大 ${":".join(lab(v) for v in sorted(base))}={":".join(lab(v) for v in sorted(good))}$，三組對應邊成比例（SSS）。', 2)


def d_sss_angle(ab, bc, ca, k, perm):
    """△ABC（AB、BC、CA）與 △DEF（三邊是 k 倍、名字依 perm 打亂），∠A 和哪一個角相等；真假由座標量角。"""
    TA = tri_sides(bc, ca, ab)
    # △DEF：DE、EF、FD 依 perm 對應到 AB、BC、CA 的 k 倍
    sides = {'AB': ab, 'BC': bc, 'CA': ca}
    de, ef, fd = (sides[p] * k for p in perm)
    TD0 = tri_sides(float(ef), float(fd), float(de))  # B→E、C→F、A→D
    TD = {'D': pt(TD0['A'].x + bc * 1.4, TD0['A'].y), 'E': pt(TD0['B'].x + bc * 1.4, 0), 'F': pt(TD0['C'].x + bc * 1.4, 0)}
    P = {**TA, **TD}
    w = W(P, fills=[('ABC', YELLOW), ('DEF', PEACH)])
    for x_, y_, v in (('A', 'B', ab), ('B', 'C', bc), ('C', 'A', ca), ('D', 'E', de), ('E', 'F', ef), ('F', 'D', fd)):
        w.side(x_, y_, lab(v))
    aA = angle(P['A'], P['B'], P['C'])
    cands = [('D', 'E', 'F'), ('E', 'F', 'D'), ('F', 'D', 'E')]
    opts = [(rf'$\angle {v}$', abs(angle(P[v], P[u], P[x]) - aA) < 1e-6) for v, u, x in cands] + [('三個角都和 $\\angle A$ 不相等', False)]
    stem = rf'如圖，$\triangle ABC$ 與 $\triangle DEF$ 的邊長如圖。$\angle A$ 和 $\triangle DEF$ 的哪一個角相等？'
    good = [o[0] for o in opts if o[1]][0]
    item = with_figure(truth_first(stem, opts, rf'三組邊由小到大排，比值都是 ${tex(k)}$，兩個三角形相似（SSS）。$\angle A$ 對邊是 ${OL("BC")}$（長 ${lab(bc)}$），對應到長 ${lab(bc * k)}$ 的邊，它的對角是 {good}。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('len', 'B', 'C', bc), ('len', 'C', 'A', ca), ('len', 'D', 'E', de), ('len', 'E', 'F', ef), ('len', 'F', 'D', fd)], tag='d_sss_angle')
    return hw(item, rf'$\triangle ABC$ 中 ${OL("AB")}={lab(ab)}$、${OL("BC")}={lab(bc)}$、${OL("CA")}={lab(ca)}$；$\triangle DEF$ 中 ${OL("DE")}={lab(de)}$、${OL("EF")}={lab(ef)}$、${OL("FD")}={lab(fd)}$。兩個三角形相似嗎？寫出 $\triangle DEF$ 中和 $\angle A$ 相等的角。', f'相似（SSS），$\\angle A=${good}', '依對應邊找對應頂點：對應角在對應邊的對面。', 2)


def d_sss_side(a, b, c, small, known=False):
    """△ABC 三邊 a、b、c，相似的 △DEF 最短邊 small，求最長邊。"""
    a, b, c = sorted((a, b, c))
    k = R(small, a)
    big = c * k
    T1 = tri_sides(c, b, a)
    T2 = tri_sides(float(c * k), float(b * k), float(small))
    P = {**T1, 'D': pt(T2['A'].x + c * 1.3, T2['A'].y), 'E': pt(c * 1.3, 0), 'F': pt(T2['C'].x + c * 1.3, 0)}
    w = W(P, fills=[('ABC', YELLOW), ('DEF', PEACH)])
    w.side('B', 'C', lab(c))
    w.side('C', 'A', lab(b))
    w.side('A', 'B', lab(a))
    w.side('D', 'E', lab(small))
    w.side('E', 'F', lab(big) if known else '?', color=INK if known else RED)
    stem = rf'如圖，$\triangle ABC$ 的三邊長是 ${lab(a)}$、${lab(b)}$、${lab(c)}$，$\triangle DEF\sim\triangle ABC$，$\triangle DEF$ 的最短邊是 ${lab(small)}$。$\triangle DEF$ 的最長邊是多少？'
    item = with_figure(value(stem, big, pick(big, [c + small - a, R(c * a, small), b * k, c * k * k, c * 2]), rf'相似比＝${lab(small)}\div{lab(a)}={tex(k)}$，最長邊＝${lab(c)}\times{tex(k)}={tex(big)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', a), ('len', 'C', 'A', b), ('len', 'B', 'C', c), ('len', 'D', 'E', small), ('simtri', 'ABC', 'DEF')], ('len', 'E', 'F'), big, 'd_sss_side')
    return hw(item, stem.replace('如圖，', ''), f'${tex(big)}$', rf'相似比 ${tex(k)}$，${lab(c)}\times{tex(k)}={tex(big)}$。', 1)


PROP = {'AA': 'AA 相似性質', 'SAS': 'SAS 相似性質', 'SSS': 'SSS 相似性質', 'none': '不一定相似'}


def d_which(kind):
    """給條件，判斷依據的相似性質（真假依條件類型由程式判定：角兩組→AA；夾角＋夾邊→SAS；三邊→SSS；其餘不一定）。"""
    data = {
        'sas': (r'$\angle A=\angle D$，$\overline{AB}:\overline{DE}=\overline{AC}:\overline{DF}$', [('ang', 'A'), ('side', 'AB'), ('side', 'AC')]),
        'sss': (r'$\overline{AB}:\overline{DE}=\overline{BC}:\overline{EF}=\overline{CA}:\overline{FD}$', [('side', 'AB'), ('side', 'BC'), ('side', 'CA')]),
        'aa': (r'$\angle B=\angle E$，$\angle C=\angle F$', [('ang', 'B'), ('ang', 'C')]),
        'aa2': (r'$\angle A=\angle D$，$\angle C=\angle F$', [('ang', 'A'), ('ang', 'C')]),  # 魔王戰新題（作業 q7-4 用 ∠B、∠C）
        'ssa': (r'$\angle B=\angle E$，$\overline{AB}:\overline{DE}=\overline{AC}:\overline{DF}$', [('ang', 'B'), ('side', 'AB'), ('side', 'AC')]),
    }
    cond, facts = data[kind]
    angs = [f[1] for f in facts if f[0] == 'ang']
    sides = [f[1] for f in facts if f[0] == 'side']
    if len(angs) >= 2:
        truth = 'AA'
    elif len(sides) == 3:
        truth = 'SSS'
    elif len(angs) == 1 and len(sides) == 2 and all(angs[0] in s_ for s_ in sides):
        truth = 'SAS'
    else:
        truth = 'none'
    opts = [(PROP[k], k == truth) for k in ('AA', 'SAS', 'SSS', 'none')]
    stem = rf'$\triangle ABC$ 和 $\triangle DEF$ 中，{cond}。根據這些條件，下列何者正確？'
    exp = {'AA': '兩組對應角相等，AA 相似。', 'SAS': '一組角相等，而且夾這個角的兩組邊成比例，SAS 相似。', 'SSS': '三組對應邊成比例，SSS 相似。',
           'none': '相等的角 ∠B 不是 AB、AC 的夾角（夾角是 ∠A），不能用 SAS，不一定相似（課本 p.55 動動腦）。'}[truth]
    item = truth_first(stem, opts, exp)
    rec(item, {}, [], tag='d_which:' + kind)
    return hw(item, rf'$\triangle ABC$ 和 $\triangle DEF$ 中，{cond}。兩個三角形一定相似嗎？如果相似，寫出依據的相似性質。', PROP[truth] if truth != 'none' else '不一定相似', exp, 2)


def d_sas_side(ab, ac, de, angA=55, known=False):
    """∠A＝∠D，AB、AC、DE 已知，DF＝？ 時 △ABC∼△DEF（SAS）。"""
    k = R(de, ab)
    df = ac * k
    TA = {'A': pt(0, 0), 'B': polar(pt(0, 0), ab, 0), 'C': polar(pt(0, 0), ac, angA)}
    ox = ab + 0.4 * max(ab, float(de)) + 1.0
    TD = {'D': pt(ox, 0), 'E': pt(ox + float(de), 0), 'F': polar(pt(ox, 0), float(df), angA)}
    P = {**TA, **TD}
    w = W(P, fills=[('ABC', YELLOW), ('DEF', PEACH)])
    w.arc('A', 'B', 'C', f'{angA}°', r=16)
    w.arc('D', 'E', 'F', f'{angA}°', r=16)
    w.side('A', 'B', lab(ab))
    w.side('A', 'C', lab(ac))
    w.side('D', 'E', lab(de))
    w.side('D', 'F', lab(df) if known else '?', color=INK if known else RED)
    stem = rf'如圖，$\angle A=\angle D={angA}^\circ$，${OL("AB")}={lab(ab)}$、${OL("AC")}={lab(ac)}$、${OL("DE")}={lab(de)}$。${OL("DF")}$ 是多少時，$\triangle ABC\sim\triangle DEF$？'
    item = with_figure(value(stem, df, pick(df, [R(ac * ab, de), ac + de - ab, R(ab * de, ac), ac, de]), rf'夾 $\angle A$、$\angle D$ 的邊要成比例：${OL("AB")}:{OL("DE")}={OL("AC")}:{OL("DF")}$，${lab(ab)}:{lab(de)}={lab(ac)}:{OL("DF")}$，${OL("DF")}={tex(df)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'B', ab), ('len', 'A', 'C', ac), ('len', 'D', 'E', de), ('ang', 'B', 'A', 'C', angA), ('ang', 'E', 'D', 'F', angA), ('simtri', 'ABC', 'DEF')], ('len', 'D', 'F'), df, 'd_sas_side')
    return hw(item, stem.replace('如圖，', ''), f'${tex(df)}$', rf'${lab(ab)}:{lab(de)}={lab(ac)}:{OL("DF")}$，${OL("DF")}={tex(df)}$。', 1)


def d_angle_keep(a, b, k=R(1, 2)):
    """挑錯題型：△DEF∼△ABC（相似比 k），∠A、∠B 已知，求 ∠F（＝∠C）。"""
    c = 180 - a - b
    TA = tri_angles(a, b, 6.0)
    TD0 = tri_angles(a, b, 6.0 * float(k))
    TD = {'D': pt(TD0['A'].x + 8, TD0['A'].y), 'E': pt(8, 0), 'F': pt(TD0['C'].x + 8, 0)}
    P = {**TA, **TD}
    w = W(P, fills=[('ABC', YELLOW), ('DEF', PEACH)])
    w.arc('A', 'B', 'C', f'{a}°', r=16)
    w.arc('B', 'C', 'A', f'{b}°', r=16)
    w.arc('F', 'D', 'E', '?', r=14, color=RED)
    stem = rf'如圖，$\triangle DEF\sim\triangle ABC$（依對應順序），$\triangle DEF$ 的邊長都是 $\triangle ABC$ 的 ${tex(k)}$ 倍。若 $\angle A={a}^\circ$、$\angle B={b}^\circ$，則 $\angle F=$？'
    item = with_figure(value(stem, c, dpick(c, [c * k, R(a, 1) * k, 180 - a, b, a]), rf'相似三角形的對應角相等，度數不會變成 ${tex(k)}$ 倍：$\angle F=\angle C=180^\circ-{a}^\circ-{b}^\circ={c}^\circ$。'), w.svg())
    rec(item, P, [('ang', 'B', 'A', 'C', a), ('ang', 'A', 'B', 'C', b), ('simtri', 'DEF', 'ABC')], ('ang', 'D', 'F', 'E'), c, 'd_angle_keep')
    return hw(item, stem.replace('如圖，', ''), f'${c}^\\circ$', rf'對應角相等：$\angle F=\angle C={c}^\circ$。', 1)


def d_need(ac, bc, cd, angC=70):
    """AE、BD 交於 C，AC、BC、CD 已知，CE＝？ 時 △ABC∼△DEC（SAS）。"""
    k = R(cd, ac)
    ce = bc * k
    C = pt(0, 0)
    A, B = polar(C, ac, 150), polar(C, bc, 150 - angC)
    E, Dd = polar(C, float(ce), 330), polar(C, cd, 330 - angC)
    P = {'A': A, 'B': B, 'C': C, 'D': Dd, 'E': E}
    w = W(P, fills=[('ABC', YELLOW), ('DEC', PEACH)])
    w.side('A', 'C', lab(ac), away='B')
    w.side('B', 'C', lab(bc), away='A')
    w.side('C', 'D', lab(cd), away='E')
    w.side('C', 'E', '?', away='D', color=RED)
    stem = rf'如圖，${OL("AE")}$ 與 ${OL("BD")}$ 交於 $C$，${OL("AC")}={lab(ac)}$、${OL("BC")}={lab(bc)}$、${OL("CD")}={lab(cd)}$。${OL("CE")}$ 是多少時，$\triangle ABC\sim\triangle DEC$？'
    item = with_figure(value(stem, ce, pick(ce, [R(ac * bc, cd), R(cd * ac, bc), bc + cd - ac, cd, bc]), rf'$\angle ACB=\angle DCE$（對頂角），夾邊要成比例：${OL("AC")}:{OL("DC")}={OL("BC")}:{OL("EC")}$，${lab(ac)}:{lab(cd)}={lab(bc)}:{OL("CE")}$，${OL("CE")}={tex(ce)}$。'), w.svg())
    rec(item, P, [('len', 'A', 'C', ac), ('len', 'B', 'C', bc), ('len', 'C', 'D', cd), ('on', 'C', 'A', 'E'), ('on', 'C', 'B', 'D'), ('simtri', 'ABC', 'DEC')], ('len', 'C', 'E'), ce, 'd_need')
    return hw(item, stem.replace('如圖，', ''), f'${tex(ce)}$', rf'對頂角相等，${lab(ac)}:{lab(cd)}={lab(bc)}:{OL("CE")}$，${OL("CE")}={tex(ce)}$。', 1)
