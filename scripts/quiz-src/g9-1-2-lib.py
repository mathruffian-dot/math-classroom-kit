r"""九上 1-2 比例線段：課後檢核、魔王戰、回家作業共用的出題函式與附圖。

每個出題函式用同一組數字產生：題目、附圖（照實際比例畫）、四個選項（第 1 個正確）、解析，
以及回家作業的手寫版（item['hw']＝dict(stem, answer, solution, space)）。
- 數值答案都由題目的數字用 SymPy 算出；附圖由同一組數字建出座標，再量回去 assert（比例、平行、面積）。
- 「哪一個正確」的單選題（statement）：每個選項的真假都由腳本判斷——在一般位置（不等腰、不取中點）的座標實例上
  算出長度、面積再比較（或解出所有可能位置），不用手寫的真假旗標；quizlib.check_item 再確認恰一個為真。
"""
import re
import sys
from math import atan2, cos, hypot, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, gcd, nsimplify, simplify, solve, sqrt, symbols  # noqa: E402

from circlefig import CFig, P  # noqa: E402
from geom import BLUE, INK, LILAC, PEACH, YELLOW  # noqa: E402
from quizlib import raw, statement, value, with_figure  # noqa: E402

R = Rational
GREEN = '#dcefd8'
PINK = '#f6d5dc'
x = symbols('x')


def OL(s):
    return rf'\overline{{{s}}}'


def T(s):
    return rf'\triangle {s}'


def tex(v):
    v = nsimplify(v)
    return str(v.p) if v.q == 1 else rf'\dfrac{{{v.p}}}{{{v.q}}}'


def lab(v):
    v = nsimplify(v)
    if v.q == 1:
        return str(v.p)
    f = float(v)
    if abs(f * 10 - round(f * 10)) < 1e-9:
        return f'{f:.1f}'
    return f'{v.p}/{v.q}'


def N(v, unit=''):
    return raw(f'${tex(v)}$' + (f' {unit}' if unit else ''), nsimplify(v))


def D(v):
    return raw(rf'${tex(v)}^\circ$', nsimplify(v))


def ratio_txt(*ns):
    ns = [nsimplify(n) for n in ns]
    # 化成最簡整數比
    den = 1
    for n in ns:
        den = den * n.q // gcd(den, n.q)
    ints = [int(n * den) for n in ns]
    g = 0
    for n in ints:
        g = gcd(g, n)
    ints = [n // g for n in ints]
    return '：'.join(str(n) for n in ints)


def Q(p, q):
    """比 p：q 的選項（值＝p/q）。"""
    return raw(ratio_txt(p, q), R(nsimplify(p)) / nsimplify(q))


def pick(correct, cands, mk=N, lo=0, hi=None):
    correct = nsimplify(correct)
    out, seen = [mk(correct)], [correct]
    # 常見錯誤不夠 3 個時，補上倍數、加減 1 的干擾值（回家作業不用選項，只有課後檢核會用到）
    for c in list(cands) + [2 * correct, correct + 1, correct + 2, 3 * correct, correct - 1]:
        c = nsimplify(c)
        if c > lo and (hi is None or c < hi) and all(simplify(c - s) != 0 for s in seen):
            out.append(mk(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def qpick(correct, cands):
    """比的選項：correct、cands 都是 (p, q)。"""
    cv = R(*correct)
    out, seen = [Q(*correct)], [cv]
    for p, q in cands:
        v = R(nsimplify(p)) / nsimplify(q)
        if p > 0 and q > 0 and v not in seen:
            out.append(Q(p, q))
            seen.append(v)
        if len(out) == 4:
            return out
    raise AssertionError(f'比的錯誤選項不夠：{correct} {cands}')


def ask(stem, tail=''):
    """手寫版題幹：「…，X 是多少？」「…，X＝？」改成「…。求 X。」（tail 接在 X 後面，例如「，寫成最簡整數比」）。"""
    m = re.match(r'^(.*)[，。]([^，。]*?)(?:是多少？|＝？)$', stem, re.S)
    if not m:
        return stem
    pre = m.group(1)
    join = '，求' if re.search(r'若[^。]*$', pre) else '。求'
    return f'{pre}{join} {m.group(2).strip()}{tail}。'


def hw(item, stem, answer, solution, space=2):
    stem = ask(stem)
    item['hw'] = dict(stem=stem, answer=answer, solution=solution, space=space)
    return item


def judged(stem, opts, exp):
    """opts＝[(文字, 真假)]，真假由呼叫端用座標／SymPy 算出；正確的移到第一個，再交給 statement（check_item 確認恰一個為真）。"""
    truth = [bool(t) for _, t in opts]
    assert truth.count(True) == 1, f'{stem}：腳本判斷有 {truth.count(True)} 個正確選項 {opts}'
    k = truth.index(True)
    opts = [opts[k]] + [o for i, o in enumerate(opts) if i != k]
    return statement(stem, [(t, b) for t, b in opts], exp)


# ───────── 座標 ─────────
def pt(x_, y_, name=''):
    return P(name, x_, y_)


def lerp(a, b, t):
    return pt(a.x + (b.x - a.x) * float(t), a.y + (b.y - a.y) * float(t))


def dist(p, q):
    return hypot(p.x - q.x, p.y - q.y)


def area(*ps):
    s = 0
    for i in range(len(ps)):
        p, q = ps[i], ps[(i + 1) % len(ps)]
        s += p.x * q.y - q.x * p.y
    return abs(s) / 2


GEO = []  # 每次 close() 量測一次記一筆；g9-1-2-geomcheck.py 用來確認每一題都由座標核對過


def close(a, b, tol=1e-6):
    GEO.append((float(a), float(b)))
    assert abs(float(a) - float(b)) < tol * max(1, abs(float(b))), f'附圖量回去 {a} ≠ {b}'


def par(a, b, c, d):
    """ab // cd（外積為 0）。"""
    return abs((b.x - a.x) * (d.y - c.y) - (b.y - a.y) * (d.x - c.x)) < 1e-6 * max(1, dist(a, b) * dist(c, d))


def tri(AB, AC, angA=58):
    """AB、AC 的長與夾角 ∠A（度）→ A、B、C 座標：BC 水平、B 在左、A 在上方。"""
    A0, B0 = (0.0, 0.0), (float(AB), 0.0)
    C0 = (float(AC) * cos(radians(angA)), float(AC) * sin(radians(angA)))
    ph = atan2(C0[1] - B0[1], C0[0] - B0[0])
    rot = lambda p: (p[0] * cos(-ph) - p[1] * sin(-ph), p[0] * sin(-ph) + p[1] * cos(-ph))  # noqa: E731
    A1, B1, C1 = rot(A0), rot(B0), rot(C0)
    s = 1 if A1[1] > B1[1] else -1
    return dict(A=pt(A1[0] - B1[0], s * (A1[1] - B1[1])), B=pt(0, 0), C=pt(C1[0] - B1[0], s * (C1[1] - B1[1])))


def tri_sides(a, b, c):
    """BC＝a、CA＝b、AB＝c。"""
    a, b, c = float(a), float(b), float(c)
    assert a + b > c and b + c > a and c + a > b, f'三邊 {a}、{b}、{c} 不能成三角形'
    x_ = (c * c - b * b + a * a) / (2 * a)
    return dict(A=pt(x_, (c * c - x_ * x_) ** 0.5), B=pt(0, 0), C=pt(a, 0))


class F:
    """附圖：f = F(T)；T＝{'A': P, ...}。names：要標名字的點。"""

    def __init__(self, T_, fill=PEACH, poly='ABC', W=440, H=260, ats=None):
        self.f = CFig(W, H)
        self.p = {}
        for n, q in T_.items():
            self.p[n] = self.f.pt(n, q.x, q.y, True, (ats or {}).get(n))
        if fill and poly:
            self.f.poly([self.p[n] for n in poly], fill=fill)

    def add(self, name, q, label=True, at=None):
        self.p[name] = self.f.pt(name if label else '', q.x, q.y, label, at)
        return self.p[name]

    def seg(self, a, b, dash=False, color=INK, width=1.6):
        self.f.seg(self.p[a], self.p[b], dash, width, color)

    def side(self, a, b, text, away=None, t=0.5, color=INK):
        self.f.side(self.p[a], self.p[b], text, away=self.p[away] if isinstance(away, str) else away, color=color, t=t)

    def dim(self, a, b, text, away, off=26):
        """尺寸線（全長）：和 ab 平行、往遠離 away 的一側，兩端有短線；多登記兩個不標名的點讓自動縮放把它放進畫面。"""
        pa, pb = self.p[a], self.p[b]
        pw = self.p[away] if isinstance(away, str) else away
        self.f.dim(pa, pb, text, away=pw, off=off)
        dx, dy = pb.x - pa.x, pb.y - pa.y
        L = hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if ((pa.x + pb.x) / 2 - pw.x) * nx + ((pa.y + pb.y) / 2 - pw.y) * ny < 0:
            nx, ny = -nx, -ny
        ext = 0.16 * L
        for q in (pa, pb):
            self.f.pt('', q.x + nx * ext, q.y + ny * ext, False)

    def arc(self, v, a, b, text=None, r=22):
        self.f.arc(self.p[v], self.p[a], self.p[b], text, r=r)

    def right(self, v, a, b):
        self.f.right(self.p[v], self.p[a], self.p[b])

    def ticks(self, a, b, n=1):
        self.f.ticks(self.p[a], self.p[b], n)

    def shade(self, names, fill):
        self.f.poly([self.p[n] for n in names], fill=fill, stroke=False)

    def text(self, q, s, size=15):
        self.f.text(q.x, q.y, s, size=size)

    def svg(self):
        return self.f.svg()


def de_fig(AB, AC, t, labels, angA=58, fill=PEACH, extra=None, BC=None, ats=None):
    """△ABC 中 DE // BC，AD：AB＝t。labels：{('A','D'): '6', ...}。回傳 (F, 座標)。
    BC 有給定值時改用三邊建圖（AC 由 AB、BC 選一個可成三角形的長），使附圖的 AB、BC（與 AC）都等於題目的數。"""
    if BC is not None:
        T0 = tri_sides(BC, AC, AB)
    else:
        T0 = tri(AB, AC, angA)
    Dp, Ep = lerp(T0['A'], T0['B'], t), lerp(T0['A'], T0['C'], t)
    f = F(T0, fill, ats={'A': (0, 1)})
    f.add('D', Dp, at=(ats or {}).get('D', (0.25, -1)))  # 點名放在 DE 下方內側，不和兩側邊長、DE 的長度標籤重疊
    f.add('E', Ep, at=(ats or {}).get('E', (-0.25, -1)))
    f.seg('D', 'E')
    assert par(Dp, Ep, T0['B'], T0['C'])
    for (a, b), s in labels.items():
        f.side(a, b, s, t=0.4 if (a, b) == ('D', 'E') else 0.5)
    if extra:
        extra(f)
    return f, dict(T0, D=Dp, E=Ep)


def ok_len(*vs):
    for v in vs:
        assert nsimplify(v) > 0, f'長度要為正：{vs}'


# ═════════════════ 1-2(1) 三角形面積與底邊、平行線截比例線段性質① ═════════════════
def a_area_ratio(bd, dc, ask='ABD:ADC'):
    """D 在 BC 上，同高 → △ABD：△ADC＝BD：DC。"""
    T0 = tri_sides(bd + dc, 0.82 * (bd + dc), 0.68 * (bd + dc))
    Dp = lerp(T0['B'], T0['C'], R(bd, bd + dc))
    H = pt(T0['A'].x, 0)
    f = F(T0, PEACH)
    f.add('D', Dp, at=(0.25, 1))
    f.seg('A', 'D')
    f.add('H', H, label=False)
    f.seg('A', 'H', dash=True)
    f.right('H', 'C', 'A')
    f.side('B', 'D', str(bd))
    f.side('D', 'C', str(dc))
    close(dist(T0['B'], Dp), bd)
    close(dist(Dp, T0['C']), dc)
    close(area(T0['A'], T0['B'], Dp) / area(T0['A'], Dp, T0['C']), R(bd, dc))
    s = bd + dc
    if ask == 'ABD:ADC':
        ans, cands = (bd, dc), [(bd, s), (dc, bd), (dc, s), (bd * bd, dc * dc)]
        q = rf'${T("ABD")}$ 面積：${T("ADC")}$ 面積'
        why = rf'兩個三角形的高都是 $\overline{{AH}}$，面積比＝底的比＝${OL("BD")}：{OL("DC")}＝{bd}：{dc}$。'
    else:
        ans, cands = (dc, s), [(dc, bd), (bd, s), (s, dc), (dc, s + bd)]
        q = rf'${T("ADC")}$ 面積：${T("ABC")}$ 面積'
        why = rf'兩個三角形的高都是 $\overline{{AH}}$，面積比＝底的比＝${OL("DC")}：{OL("BC")}＝{dc}：{s}$。'
    stem = rf'如圖，$D$ 在 ${OL("BC")}$ 上，${OL("BD")}={bd}$、${OL("DC")}={dc}$，{q}＝？'
    item = with_figure(value(stem, R(*ans), qpick(ans, cands), why), f.svg())
    return hw(item, rf'如圖，$D$ 在 ${OL("BC")}$ 上，${OL("BD")}={bd}$、${OL("DC")}={dc}$。求 {q}，寫成最簡整數比。', ratio_txt(*ans), why, 1)


def a_area_part(S, ad, db, ask='ADC'):
    """D 在 AB 上，△ABC 面積 S → △ADC 或 △DBC 的面積（同高 CE）。"""
    s = ad + db
    T0 = tri(s, 2 * S / (s * sin(radians(62))), 62)
    close(area(T0['A'], T0['B'], T0['C']), S)
    close(dist(T0['A'], T0['B']), s)
    Dp = lerp(T0['A'], T0['B'], R(ad, s))
    f = F(T0, YELLOW)
    f.add('D', Dp)
    f.seg('D', 'C')
    f.side('A', 'D', str(ad))
    f.side('D', 'B', str(db))
    part = ad if ask == 'ADC' else db
    ans = R(S * part, s)
    close(area(T0['A'], Dp, T0['C']) if ask == 'ADC' else area(Dp, T0['B'], T0['C']), ans)
    other = db if ask == 'ADC' else ad
    stem = rf'如圖，$D$ 在 ${OL("AB")}$ 上，${OL("AD")}={ad}$、${OL("DB")}={db}$，${T("ABC")}$ 面積是 ${S}$，${T(ask)}$ 面積是多少？'
    seg = 'AD' if ask == 'ADC' else 'DB'
    why = rf'${T(ask)}$ 和 ${T("ABC")}$ 同高（$C$ 到 ${OL("AB")}$ 的距離），面積比＝${OL(seg)}：{OL("AB")}＝{part}：{s}$，面積＝${S}\times\frac{{{part}}}{{{s}}}={tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [R(S * part, other), R(S * other, s), R(S, 2), R(S * part, s + part), S - R(S * part, other)]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def a_same_base(S, ad, bc):
    """AD // BC：△ABC 與 △DBC 同底等高，面積相等。"""
    h = 2 * S / bc
    Bp, Cp = pt(0, 0), pt(bc, 0)
    Ap = pt(0.22 * bc, h)
    Dp = pt(Ap.x + ad, h)
    f = F(dict(A=Ap, B=Bp, C=Cp, D=Dp), None)
    f.f.poly([f.p[n] for n in 'ABCD'], fill=None)
    f.shade('ABC', PEACH)
    f.shade('DBC', '#cfd8ee88')
    f.seg('A', 'C')
    f.seg('D', 'B')
    f.side('A', 'D', str(ad))
    f.side('B', 'C', str(bc))
    close(area(Ap, Bp, Cp), S)
    close(dist(Ap, Dp), ad)
    close(area(Dp, Bp, Cp), S)
    stem = rf'如圖，${OL("AD")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("BC")}={bc}$。若 ${T("ABC")}$ 面積是 ${S}$，${T("DBC")}$ 面積是多少？'
    why = rf'${T("ABC")}$、${T("DBC")}$ 同底 ${OL("BC")}$，${OL("AD")}\,/\!/\,{OL("BC")}$ 使兩個高相等，面積相等＝${S}$。'
    item = with_figure(value(stem, S, pick(S, [R(S * ad, bc), R(S * bc, ad), R(S, 2), 2 * S]), why), f.svg())
    return hw(item, stem, f'${S}$', why, 2)


def trap(ad, bc, h=None, lean=0.25):
    """梯形 ABCD：AD // BC（上底 AD、下底 BC），B(0,0)、C(bc,0)。"""
    h = h or 0.5 * bc
    Ax = lean * (bc - ad) + 0.0
    return dict(A=pt(Ax, h), B=pt(0, 0), C=pt(bc, 0), D=pt(Ax + ad, h))


def a_trap_mid(ad, bc):
    """梯形 AD // BC，M 是 BC 中點：△ABM：△AMD：△DMC（課本 p.21 隨堂型）。真假由座標面積判斷。"""
    T0 = trap(ad, bc, lean=0.5)
    M = lerp(T0['B'], T0['C'], R(1, 2))
    f = F(T0, None, poly='')
    f.f.poly([f.p[n] for n in 'ABCD'], fill=PINK)
    f.add('M', M)
    f.seg('A', 'M')
    f.seg('D', 'M')
    f.ticks('B', 'M')
    f.ticks('M', 'C')
    f.side('A', 'D', str(ad))
    f.dim('B', 'C', str(bc), away='A', off=30)
    close(dist(T0['A'], T0['D']), ad)
    close(dist(T0['B'], T0['C']), bc)
    areas = [area(T0['A'], T0['B'], M), area(T0['A'], M, T0['D']), area(T0['D'], M, T0['C'])]
    m = R(bc, 2)

    def is_ratio(a, b, c):
        return all(abs(areas[i] / areas[0] - float(R(v) / R(a))) < 1e-9 for i, v in enumerate((a, b, c)))
    cands = [(m, ad, m), (ad, bc, ad), (m, ad, bc), (1, 1, 1), (ad, m, ad), (bc, ad, bc)]
    opts = []
    for c in cands:
        t = ratio_txt(*c)
        if t not in [o[0] for o in opts]:
            opts.append((t, is_ratio(*c)))
        if len(opts) == 4:
            break
    stem = rf'如圖，梯形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("BC")}={bc}$，$M$ 是 ${OL("BC")}$ 的中點。${T("ABM")}$ 面積：${T("AMD")}$ 面積：${T("DMC")}$ 面積＝？'
    why = rf'三個三角形的高都等於梯形的高，面積比＝底的比＝${OL("BM")}：{OL("AD")}：{OL("MC")}={tex(m)}：{ad}：{tex(m)}$，即 ${ratio_txt(m, ad, m)}$。'
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, ask(stem, '，寫成最簡整數比'), ratio_txt(m, ad, m), why, 2)


def a_split3(S, p, q, r):
    """D、E 在 BC 上，BD：DE：EC＝p：q：r，△ABC 面積 S → △ADE。"""
    s = p + q + r
    h = 2 * S / s
    T0 = dict(A=pt(0.38 * s, h), B=pt(0, 0), C=pt(s, 0))
    close(area(T0['A'], T0['B'], T0['C']), S)
    Dp, Ep = lerp(T0['B'], T0['C'], R(p, s)), lerp(T0['B'], T0['C'], R(p + q, s))
    f = F(T0, YELLOW)
    f.add('D', Dp, at=(-0.8, -1))
    f.add('E', Ep, at=(0.8, -1))
    f.seg('A', 'D')
    f.seg('A', 'E')
    f.shade('ADE', '#f8c9a8')
    ans = R(S * q, s)
    close(area(T0['A'], Dp, Ep), ans)
    stem = rf'如圖，$D$、$E$ 在 ${OL("BC")}$ 上，${OL("BD")}：{OL("DE")}：{OL("EC")}={p}：{q}：{r}$。若 ${T("ABC")}$ 面積是 ${S}$，${T("ADE")}$ 面積是多少？'
    why = rf'三個三角形同高（$A$ 到 ${OL("BC")}$ 的距離），${T("ADE")}$ 占 $\frac{{{q}}}{{{s}}}$：${S}\times\frac{{{q}}}{{{s}}}={tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [R(S * q, p + r), R(S, 3), R(S * q, p + q), R(S * p, s), R(S * r, s)]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def a_ec(ad, db, ae):
    """性質①：AD：DB＝AE：EC，求 EC。"""
    ec = R(ae * db, ad)
    ac = ae + ec
    f, P0 = de_fig(ad + db, ac, R(ad, ad + db), {('A', 'D'): str(ad), ('D', 'B'): str(db), ('A', 'E'): lab(ae), ('E', 'C'): '?'})
    close(dist(P0['A'], P0['D']), ad)
    close(dist(P0['D'], P0['B']), db)
    close(dist(P0['A'], P0['E']), ae)
    close(dist(P0['E'], P0['C']), ec)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("AE")}={tex(ae)}$，${OL("EC")}$ 的長是多少？'
    why = rf'${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}$，${ad}：{db}={tex(ae)}：{OL("EC")}$，${OL("EC")}={tex(ec)}$。'
    item = with_figure(value(stem, ec, pick(ec, [ac, R(ae * ad, db), R(ad * db, ae), ae + db - ad, R(ae * (ad + db), db)]), why), f.svg())
    return hw(item, stem, f'${tex(ec)}$', why, 2)


def a_ae(ab, ac, ad, ask='AE'):
    """性質①：AD：AB＝AE：AC（課本 p.24 隨堂型），求 AE 或 EC。"""
    ae = R(ac * ad, ab)
    ec = ac - ae
    ans = ae if ask == 'AE' else ec
    f, P0 = de_fig(ab, ac, R(ad, ab), {('A', 'D'): str(ad)}, angA=48)
    f.dim('A', 'B', f'{ab}', away='C', off=34)
    f.dim('A', 'C', f'{ac}', away='B', off=30)
    close(dist(P0['A'], P0['D']), ad)
    close(dist(P0['A'], P0['C']), ac)
    close(dist(P0['A'], P0['E']) if ask == 'AE' else dist(P0['E'], P0['C']), ans)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AB")}={ab}$、${OL("AC")}={ac}$、${OL("AD")}={ad}$，${OL(ask)}$ 的長是多少？'
    why = rf'${OL("AD")}：{OL("AB")}={OL("AE")}：{OL("AC")}$，${ad}：{ab}={OL("AE")}：{ac}$，${OL("AE")}={tex(ae)}$' + (rf'；${OL("EC")}={ac}-{tex(ae)}={tex(ec)}$。' if ask == 'EC' else '。')
    wrong = [R(ac * ad, ab - ad), R(ab * ad, ac), ec if ask == 'AE' else ae, R(ac * (ab - ad), ad), ac - ad]
    item = with_figure(value(stem, ans, pick(ans, wrong), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def _prop_instance():
    """一般位置的實例：AB＝10、AC＝7、∠A＝63°、AD：AB＝0.37（不等腰、不是中點）。"""
    T0 = tri(10, 7, 63)
    t = 0.37
    return dict(T0, D=lerp(T0['A'], T0['B'], t), E=lerp(T0['A'], T0['C'], t))


def _seglen(P0, s):
    return dist(P0[s[0]], P0[s[1]])


def prop_true(l1, l2, r1, r2):
    """l1：l2＝r1：r2 在 DE // BC 的一般實例上是否成立（兩個不同實例都要成立才算一定成立）。"""
    oks = []
    for AB, AC, ang, t in [(10, 7, 63, 0.37), (9, 13, 41, 0.62)]:
        T0 = tri(AB, AC, ang)
        P0 = dict(T0, D=lerp(T0['A'], T0['B'], t), E=lerp(T0['A'], T0['C'], t))
        oks.append(abs(_seglen(P0, l1) / _seglen(P0, l2) - _seglen(P0, r1) / _seglen(P0, r2)) < 1e-9)
    return all(oks)


def a_which(kind):
    """DE // BC 時哪一個比例式正確（三種寫法輪流當正解，錯誤選項是常見的混搭）。真假由座標判斷。"""
    sets = {
        1: [('AD', 'DB', 'AE', 'EC'), ('AD', 'DB', 'AE', 'AC'), ('AD', 'AB', 'EC', 'AC'), ('DB', 'AB', 'AE', 'AC')],
        2: [('AD', 'AB', 'AE', 'AC'), ('AD', 'DB', 'EC', 'AE'), ('AD', 'AB', 'AE', 'EC'), ('DB', 'AD', 'AE', 'AC')],
        3: [('DB', 'AB', 'EC', 'AC'), ('DB', 'AB', 'AE', 'AC'), ('DB', 'AD', 'AE', 'EC'), ('AD', 'DB', 'EC', 'AC')],
    }[kind]
    opts = [(rf'${OL(a)}：{OL(b)}={OL(c)}：{OL(d)}$', prop_true(a, b, c, d)) for a, b, c, d in sets]
    P0 = _prop_instance()
    f = F({k: P0[k] for k in 'ABC'}, BLUE)
    f.add('D', P0['D'])
    f.add('E', P0['E'])
    f.seg('D', 'E')
    ask_ = {1: '下列哪一個比例式一定正確？', 2: '下列哪一個比例式一定成立？', 3: '下列哪一個關係式一定成立？'}[kind]
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("DE")}\,/\!/\,{OL("BC")}$。' + ask_
    why = r'平行線截比例線段性質：$\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}$、$\overline{AD}：\overline{AB}=\overline{AE}：\overline{AC}$、$\overline{DB}：\overline{AB}=\overline{EC}：\overline{AC}$；同一邊的線段要對應同一邊的線段。'
    item = with_figure(judged(stem, opts, why), f.svg())
    a, b, c, d = sets[0]
    return hw(item, rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$。寫出和 ${OL(a)}：{OL(b)}$ 相等的比（用 ${OL("AE")}$、${OL("EC")}$、${OL("AC")}$ 表示），並說明理由。',
              rf'${OL(c)}：{OL(d)}$',
              rf'因為 ${OL("DE")}\,/\!/\,{OL("BC")}$，由平行線截比例線段性質 ${OL(a)}：{OL(b)}={OL(c)}：{OL(d)}$（AB 上的線段對應 AC 上同一位置的線段）。', 1)


def a_alg(ae, ec, k):
    """AD＝x、DB＝x＋k，AE、EC 已知 → x（性質① 列方程式）。"""
    xv = R(ae * k, ec - ae)
    assert xv > 0 and xv.q == 1
    ad, db = xv, xv + k
    f, P0 = de_fig(ad + db, ae + ec, R(ad, ad + db), {('A', 'D'): '$x$'.replace('$', ''), ('D', 'B'): f'x+{k}', ('A', 'E'): str(ae), ('E', 'C'): str(ec)}, ats={'E': (-1, 0.3)})
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}=x$、${OL("DB")}=x+{k}$、${OL("AE")}={ae}$、${OL("EC")}={ec}$，$x$ 是多少？'
    sol = solve(ae * (x + k) - ec * x, x)
    assert sol == [xv]
    close(dist(P0['A'], P0['E']), ae)
    close(dist(P0['E'], P0['C']), ec)
    close(dist(P0['A'], P0['D']), xv)
    why = rf'$x：(x+{k})={ae}：{ec}$，${ec}x={ae}x+{ae * k}$，$x={tex(xv)}$。'
    item = with_figure(value(stem, xv, pick(xv, [R(ae * k, ec), R(ec * k, ec - ae), xv + k, R(ae * k, ae + ec), k]), why), f.svg())
    return hw(item, stem, f'$x={tex(xv)}$', why, 2)


def a_equal(kind):
    """DE // BC：哪兩個三角形面積一定相等（座標面積判斷真假）。"""
    pairs = {
        1: [('BDE', 'CDE'), ('ADE', 'BDE'), ('ADE', 'CDE'), ('ABE', 'ABC')],
        2: [('DBC', 'EBC'), ('ADE', 'DBC'), ('BDE', 'ADE'), ('ABE', 'EBC')],
        3: [('ABE', 'ACD'), ('ABE', 'ADE'), ('ACD', 'DBC'), ('BDE', 'EBC')],
    }[kind]
    insts = []
    for AB, AC, ang, t in [(10, 7, 63, 0.37), (9, 13, 41, 0.62)]:
        T0 = tri(AB, AC, ang)
        insts.append(dict(T0, D=lerp(T0['A'], T0['B'], t), E=lerp(T0['A'], T0['C'], t)))

    def eq(u, v):
        return all(abs(area(*[P0[c] for c in u]) - area(*[P0[c] for c in v])) < 1e-9 for P0 in insts)
    opts = [(rf'${T(u)}$ 和 ${T(v)}$', eq(u, v)) for u, v in pairs]
    P0 = insts[0]
    f = F({k: P0[k] for k in 'ABC'}, YELLOW)
    f.add('D', P0['D'])
    f.add('E', P0['E'])
    f.seg('D', 'E')
    f.seg('B', 'E')
    f.seg('C', 'D')
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("DE")}\,/\!/\,{OL("BC")}$，連接 ${OL("BE")}$、${OL("CD")}$。' + {1: '下列哪兩個三角形的面積一定相等？', 2: '下列哪兩個三角形的面積一定一樣大？', 3: '下列哪一組三角形的面積一定相等？'}[kind]
    u, v = pairs[0]
    reason = {1: rf'同底 ${OL("DE")}$，${OL("DE")}\,/\!/\,{OL("BC")}$ 使 $B$、$C$ 到 ${OL("DE")}$ 的距離相等',
              2: rf'同底 ${OL("BC")}$，${OL("DE")}\,/\!/\,{OL("BC")}$ 使 $D$、$E$ 到 ${OL("BC")}$ 的距離相等',
              3: rf'${T("ABE")}={T("ADE")}+{T("BDE")}$、${T("ACD")}={T("ADE")}+{T("CDE")}$，而 ${T("BDE")}={T("CDE")}$（同底等高）'}[kind]
    why = rf'${T(u)}$ 和 ${T(v)}$：{reason}。'
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，連接 ${OL("BE")}$、${OL("CD")}$。說明為什麼 ${T(u)}$ 和 ${T(v)}$ 的面積相等。', {1: rf'同底 ${OL("DE")}$、高相等', 2: rf'同底 ${OL("BC")}$、高相等', 3: rf'各等於 ${T("ADE")}$ 加上面積相等的 ${T("BDE")}$、${T("CDE")}$'}[kind], why, 2)


# ═════════════════ 1-2(2) 性質②、利用截比例線段判斷平行 ═════════════════
def b_de(ad, db, bc):
    """性質②：DE：BC＝AD：AB，求 DE。"""
    ab = ad + db
    de = R(bc * ad, ab)
    f, P0 = de_fig(ab, (0.55 * (ab + bc) + 0.25 * abs(ab - bc)), R(ad, ab), {('A', 'D'): str(ad), ('D', 'B'): str(db), ('D', 'E'): '?'}, BC=bc)
    f.side('B', 'C', str(bc))
    close(dist(P0['B'], P0['C']), bc)
    close(dist(P0['A'], P0['D']), ad)
    close(dist(P0['D'], P0['E']), de)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("BC")}={bc}$，${OL("DE")}$ 的長是多少？'
    why = rf'${OL("DE")}：{OL("BC")}={OL("AD")}：{OL("AB")}={ad}：{ab}$，${OL("DE")}={bc}\times\frac{{{ad}}}{{{ab}}}={tex(de)}$。'
    item = with_figure(value(stem, de, pick(de, [R(bc * ad, db), R(bc * db, ab), R(bc * db, ad), bc - ad, R(bc, 2)]), why), f.svg())
    return hw(item, stem, f'${tex(de)}$', why, 2)


def b_bc(de, ad, db):
    """性質②：由 DE、AD、DB 求 BC。"""
    ab = ad + db
    bc = R(de * ab, ad)
    f, P0 = de_fig(ab, (0.55 * (ab + bc) + 0.25 * abs(ab - bc)), R(ad, ab), {('A', 'D'): str(ad), ('D', 'B'): str(db), ('D', 'E'): lab(de)}, BC=bc)
    f.side('B', 'C', '?')
    close(dist(P0['D'], P0['E']), de)
    close(dist(P0['B'], P0['C']), bc)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("DE")}={tex(de)}$，${OL("BC")}$ 的長是多少？'
    why = rf'${OL("DE")}：{OL("BC")}={OL("AD")}：{OL("AB")}$，${tex(de)}：{OL("BC")}={ad}：{ab}$，${OL("BC")}={tex(bc)}$。'
    item = with_figure(value(stem, bc, pick(bc, [R(de * db, ad), R(de * ad, ab), R(de * ab, db), de + db, de * 2]), why), f.svg())
    return hw(item, stem, f'${tex(bc)}$', why, 2)


def b_ad(de, db, bc):
    """例 3 型：設 AD＝x，x：(x＋DB)＝DE：BC。"""
    xv = R(de * db, bc - de)
    ab = xv + db
    f, P0 = de_fig(ab, (0.55 * (ab + bc) + 0.25 * abs(ab - bc)), R(xv, ab), {('A', 'D'): '?', ('D', 'B'): str(db), ('D', 'E'): str(de)}, fill=LILAC, BC=bc)
    f.side('B', 'C', str(bc))
    close(dist(P0['D'], P0['E']), de)
    close(dist(P0['D'], P0['B']), db)
    close(dist(P0['A'], P0['D']), xv)
    assert solve(bc * x - de * (x + db), x) == [xv]
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("DE")}={de}$、${OL("DB")}={db}$、${OL("BC")}={bc}$，${OL("AD")}$ 的長是多少？'
    why = rf'設 ${OL("AD")}=x$，${OL("AD")}：{OL("AB")}={OL("DE")}：{OL("BC")}$，$x：(x+{db})={de}：{bc}$，${bc}x={de}x+{de * db}$，$x={tex(xv)}$。'
    item = with_figure(value(stem, xv, pick(xv, [R(de * db, bc), R(bc * db, de), R(db * (bc - de), de), xv + db, R(de * db, bc + de)]), why), f.svg())
    return hw(item, stem, f'${tex(xv)}$', why, 3)


def b_parts(n, bc, k):
    """課本 p.26 隨堂型：AB 分成 n 等分，過第 k 個分點作 BC 的平行線，求這條線段長。"""
    names = ['D', 'E', 'H'][: n - 1]
    gn = ['F', 'G', 'I'][: n - 1]
    AB, AC = 1.25 * bc, 0.62 * bc
    T0 = tri_sides(bc, AC, AB)
    f = F(T0, PEACH)
    for i in range(1, n):
        dp = lerp(T0['A'], T0['B'], R(i, n))
        ep = lerp(T0['A'], T0['C'], R(i, n))
        f.add(names[i - 1], dp)
        f.add(gn[i - 1], ep)
        f.seg(names[i - 1], gn[i - 1])
        assert par(dp, ep, T0['B'], T0['C'])
    pts = ['A'] + names + ['B']
    for a, b in zip(pts, pts[1:]):
        f.ticks(a, b)
    f.side('B', 'C', str(bc))
    seg = names[k - 1] + gn[k - 1]
    ans = R(bc * k, n)
    close(dist(T0['B'], T0['C']), bc)
    close(dist(f.p[names[k - 1]], f.p[gn[k - 1]]), ans)
    pl = r'\,/\!/\,'.join(OL(names[i] + gn[i]) for i in range(n - 1))
    word = {3: '三', 4: '四'}[n]
    stem = rf'如圖，${"、".join(names)}$ 把 ${OL("AB")}$ 分成{word}等分，${pl}\,/\!/\,{OL("BC")}$，${OL("BC")}={bc}$，${OL(seg)}$ 的長是多少？'
    why = rf'${OL(seg)}：{OL("BC")}=A{names[k - 1]}：{OL("AB")}$ 的比＝${k}：{n}$，${OL(seg)}={bc}\times\frac{{{k}}}{{{n}}}={tex(ans)}$。'.replace(f'=A{names[k - 1]}：', f'={OL("A" + names[k - 1])}：')
    item = with_figure(value(stem, ans, pick(ans, [R(bc, n), R(bc * k, n - k) if n != k else bc, R(bc * (n - k), n), R(bc * k, n + 1), R(bc * (k + 1), n)]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def b_test(ad, db, ae, ec):
    """判斷 DE 是否平行 BC：真假由比的值判斷。"""
    eq = R(ad, db) == R(ae, ec)
    AB = ad + db
    AC = ae + ec
    T0 = tri(AB, AC, 55)
    Dp, Ep = lerp(T0['A'], T0['B'], R(ad, AB)), lerp(T0['A'], T0['C'], R(ae, AC))
    assert par(Dp, Ep, T0['B'], T0['C']) == eq
    close(dist(T0['A'], Dp), ad)
    close(dist(Dp, T0['B']), db)
    close(dist(T0['A'], Ep), ae)
    close(dist(Ep, T0['C']), ec)
    f = F(T0, GREEN)
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.side('A', 'D', str(ad))
    f.side('D', 'B', str(db))
    f.side('A', 'E', str(ae))
    f.side('E', 'C', str(ec))
    opts = [(rf'平行，因為 ${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}$', eq),
            (rf'不平行，因為 ${OL("AD")}：{OL("DB")}\ne{OL("AE")}：{OL("EC")}$', not eq),
            (r'無法判斷，還要知道 $\overline{BC}$ 的長', False),
            (rf'平行，因為 ${OL("AD")}+{OL("DB")}$ 和 ${OL("AE")}+{OL("EC")}$ 都比 $\overline{{DE}}$ 長', False)]
    stem = rf'如圖，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("AE")}={ae}$、${OL("EC")}={ec}$。${OL("DE")}$ 和 ${OL("BC")}$ 平行嗎？'
    why = rf'${OL("AD")}：{OL("DB")}={ratio_txt(ad, db)}$，${OL("AE")}：{OL("EC")}={ratio_txt(ae, ec)}$，' + ('兩比相等，由截比例線段判斷平行，$\\overline{DE}\\,/\\!/\\,\\overline{BC}$。' if eq else '兩比不相等，$\\overline{DE}$ 不平行 $\\overline{BC}$。')
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, stem.replace('平行嗎？', '平行嗎？寫出判斷的理由。'), ('平行：' if eq else '不平行：') + why, why, 1)


def b_angle(ae, ec, ad, db, angB, ask='ADE'):
    """課本 p.27 隨堂型：由截比例線段判斷 DE // BC，同位角 ∠ADE＝∠B（或 ∠AED＝∠C）。"""
    assert R(ad, db) == R(ae, ec)
    AB, AC = ad + db, ae + ec
    # 用 ∠B 決定三角形：BC 由正弦定律無關，直接以 AB、∠B 與 AC 求 BC
    import math
    Bp = pt(0, 0)
    Ap = pt(AB * math.cos(math.radians(angB)), AB * math.sin(math.radians(angB)))
    h = Ap.y
    assert AC > h, f'AC＝{AC} 比 A 到 BC 的距離短，三角形不存在'
    dx = (AC * AC - h * h) ** 0.5
    Cp = pt(Ap.x + dx, 0)
    T0 = dict(A=Ap, B=Bp, C=Cp)
    Dp, Ep = lerp(Ap, Bp, R(ad, AB)), lerp(Ap, Cp, R(ae, AC))
    assert par(Dp, Ep, Bp, Cp)
    close(dist(Ap, Cp), AC)
    close(dist(Ap, Bp), AB)
    import math as _m
    u, w = (Ep.x - Dp.x, Ep.y - Dp.y), (Ap.x - Dp.x, Ap.y - Dp.y)
    close(_m.degrees(_m.acos((u[0] * w[0] + u[1] * w[1]) / (hypot(*u) * hypot(*w)))), angB)
    f = F(T0, GREEN)
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.side('A', 'D', str(ad))
    f.side('D', 'B', str(db))
    f.side('A', 'E', str(ae))
    f.side('E', 'C', str(ec))
    f.arc('B', 'C', 'A', f'{angB}°', r=24)
    f.arc('D', 'E', 'A', '?', r=18)
    stem = rf'如圖，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("AE")}={ae}$、${OL("EC")}={ec}$，$\angle B={angB}^\circ$，$\angle ADE$ 是幾度？'
    why = rf'${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}={ratio_txt(ad, db)}$，所以 ${OL("DE")}\,/\!/\,{OL("BC")}$，$\angle ADE=\angle B={angB}^\circ$（同位角）。'
    item = with_figure(value(stem, angB, pick(angB, [180 - angB, 90 - angB, 2 * angB, R(angB, 2)], D, 0, 180), why), f.svg())
    return hw(item, stem.replace('，$' + chr(92) + 'angle ADE$ 是幾度？', '。求 $' + chr(92) + 'angle ADE$ 的度數，並說明理由。'), rf'${angB}^\circ$：' + why, why, 2)


def b_trap(kind):
    """哪一個條件「不能」保證 DE // BC：對每個條件解出 E 在 AC 上的所有可能位置，看是否都平行。"""
    T0 = tri(10, 8, 57)
    A_, B_, C_ = T0['A'], T0['B'], T0['C']
    t = 0.4
    Dp = lerp(A_, B_, t)
    AB, AC, BC = dist(A_, B_), dist(A_, C_), dist(B_, C_)
    AD, DB = AB * t, AB * (1 - t)
    e = symbols('e', positive=True)  # AE 的長

    def E_of(ev):
        return lerp(A_, C_, float(ev) / AC)

    def de_len2(ev):
        Ep = E_of(ev)
        return (Ep.x - Dp.x) ** 2 + (Ep.y - Dp.y) ** 2
    conds = {
        'ratio1': (rf'${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}$', [AC * AD / AB]),
        'ratio2': (rf'${OL("AD")}：{OL("AB")}={OL("AE")}：{OL("AC")}$', [AC * AD / AB]),
        'ratio3': (rf'${OL("DB")}：{OL("AB")}={OL("EC")}：{OL("AC")}$', [AC * AD / AB]),
    }
    # DE：BC＝AD：AB：DE 長固定 → 以 D 為圓心畫弧，交 AC 可能兩點
    target = BC * AD / AB
    import numpy as np
    ts = np.linspace(0.001, AC - 0.001, 200001)
    vals = [de_len2(v) - target ** 2 for v in (ts[0], ts[-1])]
    roots = []
    prev = de_len2(ts[0]) - target ** 2
    for v in ts[1:]:
        cur = de_len2(v) - target ** 2
        if prev == 0 or prev * cur < 0:
            roots.append(v)
        prev = cur
    del vals
    conds['len'] = (rf'${OL("DE")}：{OL("BC")}={OL("AD")}：{OL("AB")}$', roots)
    # ratio1～3 的解：用方程式確認唯一
    for key, eqn in [('ratio1', AD * (AC - e) - DB * e), ('ratio2', AD * AC - AB * e), ('ratio3', DB * AC - AB * (AC - e))]:
        sols = [float(s_) for s_ in solve(eqn, e)]
        assert len(sols) == 1
        conds[key] = (conds[key][0], sols)
    guarantee = {k: all(par(Dp, E_of(s_), B_, C_) for s_ in v) for k, (_, v) in conds.items()}
    assert len(conds['len'][1]) == 2 and not guarantee['len']
    order = {1: ['len', 'ratio1', 'ratio2', 'ratio3'], 2: ['len', 'ratio2', 'ratio3', 'ratio1'], 3: ['len', 'ratio3', 'ratio1', 'ratio2']}[kind]
    opts = [(conds[k][0], not guarantee[k]) for k in order]
    f = F(T0, YELLOW)
    f.add('D', Dp)
    stem = rf'如圖，$D$ 在 ${OL("AB")}$ 上，$E$ 要取在 ${OL("AC")}$ 上。' + {1: rf'下列哪一個條件「不能」保證 ${OL("DE")}\,/\!/\,{OL("BC")}$？', 2: rf'下列哪一個條件成立時，${OL("DE")}$ 不一定平行 ${OL("BC")}$？', 3: rf'下列哪一個比例式「不能」用來判斷 ${OL("DE")}\,/\!/\,{OL("BC")}$？'}[kind]
    why = rf'以 $D$ 為圓心、所求長為半徑畫弧，可能交 ${OL("AC")}$ 於兩點 $E$、$E^{{\prime}}$，其中一點的連線不平行 ${OL("BC")}$；其他三個比例式都能判斷平行（課本 p.28）。'
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, rf'$D$、$E$ 分別在 $\triangle ABC$ 的 ${OL("AB")}$、${OL("AC")}$ 上，已知 ${OL("DE")}：{OL("BC")}={OL("AD")}：{OL("AB")}$。能不能確定 ${OL("DE")}\,/\!/\,{OL("BC")}$？畫圖說明。',
              '不能確定：' + why, why, 2)


def b_ratio_db(p, q):
    """DE：BC＝p：q → AD：DB＝p：(q－p)。"""
    assert q > p
    AB = 10
    f, P0 = de_fig(AB, 8, R(p, q), {}, angA=55)
    close(dist(P0['D'], P0['E']) / dist(P0['B'], P0['C']), R(p, q))
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("DE")}：{OL("BC")}={p}：{q}$，${OL("AD")}：{OL("DB")}$＝？'
    why = rf'${OL("AD")}：{OL("AB")}={OL("DE")}：{OL("BC")}={p}：{q}$，所以 ${OL("AD")}：{OL("DB")}={p}：({q}-{p})={ratio_txt(p, q - p)}$。'
    item = with_figure(value(stem, R(p, q - p), qpick((p, q - p), [(p, q), (q - p, p), (q, q - p), (p, q + p)]), why), f.svg())
    return hw(item, ask(stem, '，寫成最簡整數比'), ratio_txt(p, q - p), why, 2)


def b_mix(ad, db, de, ac):
    """性質①②混合：由 AD、DB、DE、AC 求 BC 與 AE 的和。"""
    ab = ad + db
    bc = R(de * ab, ad)
    ae = R(ac * ad, ab)
    ans = bc + ae
    f, P0 = de_fig(ab, ac, R(ad, ab), {('A', 'D'): str(ad), ('D', 'B'): str(db), ('D', 'E'): lab(de)}, BC=bc, ats={'D': (1, 0.4)})
    f.side('C', 'A', str(ac), away='B')
    close(dist(P0['D'], P0['E']), de)
    close(dist(P0['A'], P0['C']), ac)
    close(dist(P0['A'], P0['E']) + dist(P0['B'], P0['C']), ans)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("DE")}={tex(de)}$、${OL("AC")}={ac}$，${OL("BC")}+{OL("AE")}$ 是多少？'
    why = rf'${OL("BC")}={tex(de)}\times\frac{{{ab}}}{{{ad}}}={tex(bc)}$；${OL("AE")}={ac}\times\frac{{{ad}}}{{{ab}}}={tex(ae)}$；和＝${tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [R(de * db, ad) + ae, bc + R(ac * ad, db), bc + ac - ae, R(de * ab, db) + ae]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 3)


# ═════════════════ 1-2(3) 三角形兩邊中點連線段性質 ═════════════════
def mid_fig(AB, AC, angA=60, fill=PEACH, ticks=True, BC=None):
    f, P0 = de_fig(AB, AC, R(1, 2), {}, angA=angA, fill=fill, BC=BC)
    if ticks:
        f.ticks('A', 'D')
        f.ticks('D', 'B')
        f.ticks('A', 'E', 2)
        f.ticks('E', 'C', 2)
    return f, P0


def c_de(bc, ask='DE'):
    """D、E 是中點：DE＝½BC（ask='BC' 反過來求）。"""
    BC = bc if ask == 'DE' else 2 * bc
    f, P0 = mid_fig(0.95 * float(BC), 0.8 * float(BC), 62, BC=BC)
    close(dist(P0['B'], P0['C']), BC)
    close(dist(P0['D'], P0['E']) * 2, BC)
    if ask == 'DE':
        f.side('B', 'C', lab(bc))
        f.side('D', 'E', '?')
        ans = R(bc, 2)
        stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("BC")}={tex(bc)}$，${OL("DE")}$ 的長是多少？'
        why = rf'兩邊中點的連線段長是第三邊的一半：${OL("DE")}=\frac{{1}}{{2}}\times{tex(bc)}={tex(ans)}$。'
        cands = [2 * bc, R(bc, 3), R(bc, 4), bc]
    else:
        de = bc
        f.side('D', 'E', lab(de))
        f.side('B', 'C', '?')
        ans = 2 * de
        stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("DE")}={tex(de)}$，${OL("BC")}$ 的長是多少？'
        why = rf'${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}$，所以 ${OL("BC")}=2\times{tex(de)}={tex(ans)}$。'
        cands = [R(de, 2), 3 * de, 4 * de, de]
    item = with_figure(value(stem, ans, pick(ans, cands), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 1)


def c_perim(ab, bc, ac):
    """課本自我評量 3 型：△ADE 的周長＝△ABC 周長的一半。"""
    T0 = tri_sides(bc, ac, ab)
    f = F(T0, PEACH)
    Dp, Ep = lerp(T0['A'], T0['B'], R(1, 2)), lerp(T0['A'], T0['C'], R(1, 2))
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.ticks('A', 'D')
    f.ticks('D', 'B')
    f.ticks('A', 'E', 2)
    f.ticks('E', 'C', 2)
    f.side('B', 'C', str(bc))
    f.dim('A', 'B', str(ab), away='C')
    f.dim('A', 'C', str(ac), away='B')
    ans = R(ab + bc + ac, 2)
    close(dist(T0['A'], T0['B']), ab)
    close(dist(T0['A'], T0['C']), ac)
    close(dist(Dp, Ep) + dist(T0['A'], Dp) + dist(T0['A'], Ep), ans)
    stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("AB")}={ab}$、${OL("BC")}={bc}$、${OL("AC")}={ac}$，${T("ADE")}$ 的周長是多少？'
    why = rf'${OL("AD")}={tex(R(ab, 2))}$、${OL("AE")}={tex(R(ac, 2))}$、${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}={tex(R(bc, 2))}$，周長＝${tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [R(ab + ac, 2) + bc, R(ab + ac, 2), ab + bc + ac, R(ab + ac, 2) + 2 * bc]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def c_sum(ad, de):
    """例 4 型：AD、DE 已知 → AB＋BC。"""
    ab, bc = 2 * ad, 2 * de
    f, P0 = mid_fig(ab, 0.55 * (ab + bc) + 0.25 * abs(ab - bc), 60, BC=bc)
    f.side('A', 'D', str(ad))
    f.side('D', 'E', str(de))
    close(dist(P0['A'], P0['D']), ad)
    close(dist(P0['D'], P0['E']), de)
    ans = ab + bc
    stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("AD")}={ad}$、${OL("DE")}={de}$，${OL("AB")}+{OL("BC")}$ 是多少？'
    why = rf'${OL("AB")}=2{OL("AD")}={ab}$，${OL("BC")}=2{OL("DE")}={bc}$，${OL("AB")}+{OL("BC")}={ans}$。'
    item = with_figure(value(stem, ans, pick(ans, [ad + de, ab + de, ad + bc, 3 * (ad + de)]), why), f.svg())
    return hw(item, stem, f'${ans}$', why, 1)


def c_diff(ab, bc):
    """課本 p.29 隨堂型：AB、BC 已知 → AD－DE。"""
    assert ab > bc
    T0 = tri_sides(bc, 0.95 * ab, ab)
    f = F(T0, LILAC)
    Dp, Ep = lerp(T0['A'], T0['B'], R(1, 2)), lerp(T0['A'], T0['C'], R(1, 2))
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.ticks('A', 'D')
    f.ticks('D', 'B')
    f.ticks('A', 'E', 2)
    f.ticks('E', 'C', 2)
    f.dim('A', 'B', str(ab), away='C')
    f.side('B', 'C', str(bc))
    ans = R(ab - bc, 2)
    close(dist(T0['A'], Dp) - dist(Dp, Ep), ans)
    stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("AB")}={ab}$、${OL("BC")}={bc}$，${OL("AD")}-{OL("DE")}$ 是多少？'
    why = rf'${OL("AD")}=\frac{{1}}{{2}}\times{ab}={tex(R(ab, 2))}$，${OL("DE")}=\frac{{1}}{{2}}\times{bc}={tex(R(bc, 2))}$，相減得 ${tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [ab - bc, R(ab, 2) - bc, 2 * (ab - bc), R(ab + bc, 2)]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 1)


def c_through(ac, bc, ad, ask='AE'):
    """過中點平行（課本 p.30 隨堂型）：AD＝DB、DE // BC → E 是中點。直角三角形（∠B＝90°）也可。"""
    ab = 2 * ad
    T0 = tri_sides(bc, ac, ab)
    f = F(T0, GREEN)
    Dp, Ep = lerp(T0['A'], T0['B'], R(1, 2)), lerp(T0['A'], T0['C'], R(1, 2))
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.side('A', 'D', str(ad))
    f.side('D', 'B', str(ad))
    f.dim('A', 'C', str(ac), away='B')
    f.side('B', 'C', str(bc))
    if abs(ab * ab + bc * bc - ac * ac) < 1e-9:
        f.right('B', 'A', 'C')
    ans = R(ac, 2) if ask == 'AE' else R(bc, 2)
    close(dist(T0['A'], T0['B']), ab)
    close(dist(T0['A'], Ep) if ask == 'AE' else dist(Dp, Ep), ans)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={OL("DB")}={ad}$、${OL("AC")}={ac}$、${OL("BC")}={bc}$，${OL(ask)}$ 的長是多少？'
    why = rf'$D$ 是 ${OL("AB")}$ 的中點、${OL("DE")}\,/\!/\,{OL("BC")}$，所以 $E$ 是 ${OL("AC")}$ 的中點：' + (rf'${OL("AE")}=\frac{{1}}{{2}}\times{ac}={tex(ans)}$。' if ask == 'AE' else rf'${OL("DE")}=\frac{{1}}{{2}}\times{bc}={tex(ans)}$。')
    other = R(bc, 2) if ask == 'AE' else R(ac, 2)
    item = with_figure(value(stem, ans, pick(ans, [other, 2 * ad, ac - ad if ask == 'AE' else bc - ad, R(ac, 3), R(bc, 3)]), why), f.svg())
    return hw(item, rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={OL("DB")}={ad}$、${OL("AC")}={ac}$、${OL("BC")}={bc}$。求 ${OL("AE")}$ 與 ${OL("DE")}$ 的長。',
              rf'${OL("AE")}={tex(R(ac, 2))}$、${OL("DE")}={tex(R(bc, 2))}$',
              rf'$D$ 是 ${OL("AB")}$ 的中點、${OL("DE")}\,/\!/\,{OL("BC")}$，所以 $E$ 是 ${OL("AC")}$ 的中點：${OL("AE")}=\frac{{1}}{{2}}\times{ac}={tex(R(ac, 2))}$；$D$、$E$ 都是中點，${OL("DE")}=\frac{{1}}{{2}}\times{bc}={tex(R(bc, 2))}$。', 2)


def c_fact(kind):
    """中點連線性質的敘述（座標實例判斷真假）。"""
    insts = []
    for AB, AC, ang in [(10, 7, 63), (9, 13, 41)]:
        T0 = tri(AB, AC, ang)
        insts.append(dict(T0, D=lerp(T0['A'], T0['B'], 0.5), E=lerp(T0['A'], T0['C'], 0.5)))

    def all_(fn):
        return all(fn(P0) for P0 in insts)
    L = lambda P0, s: dist(P0[s[0]], P0[s[1]])  # noqa: E731
    facts = {
        'half': (rf'${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}$', all_(lambda P0: abs(L(P0, 'DE') * 2 - L(P0, 'BC')) < 1e-9)),
        'dbl': (rf'${OL("BC")}=\frac{{1}}{{2}}{OL("DE")}$', all_(lambda P0: abs(L(P0, 'BC') * 2 - L(P0, 'DE')) < 1e-9)),
        'par': (rf'${OL("DE")}\,/\!/\,{OL("BC")}$', all_(lambda P0: par(P0['D'], P0['E'], P0['B'], P0['C']))),
        'ab': (rf'${OL("DE")}=\frac{{1}}{{2}}{OL("AB")}$', all_(lambda P0: abs(L(P0, 'DE') * 2 - L(P0, 'AB')) < 1e-9)),
        'perp': (rf'${OL("DE")}\perp{OL("AC")}$', all_(lambda P0: abs((P0['E'].x - P0['D'].x) * (P0['C'].x - P0['A'].x) + (P0['E'].y - P0['D'].y) * (P0['C'].y - P0['A'].y)) < 1e-9)),
        'de_ad': (rf'${OL("DE")}={OL("AD")}$', all_(lambda P0: abs(L(P0, 'DE') - L(P0, 'AD')) < 1e-9)),
        'area': (rf'${T("ADE")}$ 面積＝$\frac{{1}}{{2}}{T("ABC")}$ 面積', all_(lambda P0: abs(area(P0['A'], P0['D'], P0['E']) * 2 - area(P0['A'], P0['B'], P0['C'])) < 1e-9)),
    }
    keys = {1: ['half', 'dbl', 'ab', 'perp'], 2: ['par', 'perp', 'de_ad', 'dbl'], 3: ['half', 'area', 'de_ad', 'ab']}[kind]
    opts = [facts[k] for k in keys]
    P0 = insts[0]
    f = F({k: P0[k] for k in 'ABC'}, PEACH)
    f.add('D', P0['D'])
    f.add('E', P0['E'])
    f.seg('D', 'E')
    f.ticks('A', 'D')
    f.ticks('D', 'B')
    f.ticks('A', 'E', 2)
    f.ticks('E', 'C', 2)
    stem = rf'如圖，$D$、$E$ 分別是 ${T("ABC")}$ 的 ${OL("AB")}$、${OL("AC")}$ 的中點。' + {1: '下列哪一個一定成立？', 2: '下列哪一個敘述一定正確？', 3: '下列哪一個關係一定成立？'}[kind]
    why = rf'三角形兩邊中點的連線段平行第三邊，長度是第三邊的一半：${OL("DE")}\,/\!/\,{OL("BC")}$、${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}$（${T("ADE")}$ 面積是 ${T("ABC")}$ 的 $\frac{{1}}{{4}}$，不是一半）。'
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, rf'$D$、$E$ 分別是 ${T("ABC")}$ 的 ${OL("AB")}$、${OL("AC")}$ 的中點。寫出 ${OL("DE")}$ 和 ${OL("BC")}$ 的位置與長度關係，並說明理由。',
              rf'${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}$', why, 2)


def c_medial(a, b, c):
    """D、E、F 是三邊中點，△DEF 周長＝△ABC 周長的一半。"""
    T0 = tri_sides(a, b, c)
    f = F(T0, YELLOW)
    Dp, Ep, Fp = lerp(T0['A'], T0['B'], R(1, 2)), lerp(T0['A'], T0['C'], R(1, 2)), lerp(T0['B'], T0['C'], R(1, 2))
    f.add('D', Dp)
    f.add('E', Ep)
    f.add('F', Fp)
    f.f.poly([f.p['D'], f.p['E'], f.p['F']], fill='#f8c9a8')
    f.ticks('A', 'D')
    f.ticks('D', 'B')
    f.ticks('A', 'E', 2)
    f.ticks('E', 'C', 2)
    f.ticks('B', 'F', 3)
    f.ticks('F', 'C', 3)
    f.dim('B', 'C', str(a), away='A')
    f.dim('C', 'A', str(b), away='B')
    f.dim('A', 'B', str(c), away='C')
    ans = R(a + b + c, 2)
    close(dist(Dp, Ep) + dist(Ep, Fp) + dist(Fp, Dp), ans)
    stem = rf'如圖，$D$、$E$、$F$ 分別是 ${OL("AB")}$、${OL("AC")}$、${OL("BC")}$ 的中點，${OL("BC")}={a}$、${OL("AC")}={b}$、${OL("AB")}={c}$，${T("DEF")}$ 的周長是多少？'
    why = rf'${OL("DE")}=\frac{{1}}{{2}}{OL("BC")}$、${OL("EF")}=\frac{{1}}{{2}}{OL("AB")}$、${OL("DF")}=\frac{{1}}{{2}}{OL("AC")}$，周長＝$\frac{{1}}{{2}}({a}+{b}+{c})={tex(ans)}$。'
    item = with_figure(value(stem, ans, pick(ans, [a + b + c, R(a + b + c, 4), R(a + b + c, 3), 2 * (a + b + c)]), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 2)


def c_alg(p, q, r, s, mode='mid'):
    """mode='mid'：D、E 是中點，DE＝px＋q、BC＝rx＋s → x；mode='par'：AD＝DB、DE // BC，AE＝px＋q、EC＝rx＋s。"""
    if mode == 'mid':
        sol = solve(2 * (p * x + q) - (r * x + s), x)
    else:
        sol = solve((p * x + q) - (r * x + s), x)
    assert len(sol) == 1
    xv = sol[0]
    assert xv.q == 1 and xv > 0
    v1, v2 = p * xv + q, r * xv + s
    ok_len(v1, v2)
    def e(a, b):
        return (f'{a}x' if a != 1 else 'x') + (f'+{b}' if b > 0 else (f'-{-b}' if b < 0 else ''))
    if mode == 'mid':
        f, P0 = mid_fig(1.0 * float(v2), 0.85 * float(v2), 58, BC=v2)
        close(dist(P0['D'], P0['E']), v1)
        f.side('D', 'E', e(p, q))
        f.side('B', 'C', e(r, s))
        close(2 * dist(P0['D'], P0['E']), dist(P0['B'], P0['C']))
        stem = rf'如圖，$D$、$E$ 分別是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("DE")}={e(p, q)}$、${OL("BC")}={e(r, s)}$，$x$ 是多少？'
        why = rf'${OL("BC")}=2{OL("DE")}$：${e(r, s)}=2({e(p, q)})$，$x={xv}$。'
        cands = [R(s - q, p - r) if p != r else xv + 1, R(s - 2 * q, r) if r else xv + 2, xv + 1, 2 * xv, R(s + 2 * q, r) if r else xv + 3]
    else:
        f, P0 = mid_fig(1.1 * float(2 * v1), 2 * float(v1), 52, fill=GREEN, ticks=False)
        close(dist(P0['A'], P0['E']), v1)
        close(dist(P0['E'], P0['C']), v2)
        f.ticks('A', 'D')
        f.ticks('D', 'B')
        f.side('A', 'E', e(p, q))
        f.side('E', 'C', e(r, s))
        stem = rf'如圖，${OL("AD")}={OL("DB")}$、${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AE")}={e(p, q)}$、${OL("EC")}={e(r, s)}$，$x$ 是多少？'
        why = rf'過一邊中點且平行另一邊的直線通過第三邊的中點，${OL("AE")}={OL("EC")}$：${e(p, q)}={e(r, s)}$，$x={xv}$。'
        c2 = solve(2 * (p * x + q) - (r * x + s), x)
        cands = [c2[0] if c2 else xv + 1, xv + 1, 2 * xv, xv + 2, R(xv, 2)]
    item = with_figure(value(stem, xv, pick(xv, cands), why), f.svg())
    return hw(item, stem, f'$x={xv}$', why, 2)


# ═════════════════ 1-2(4) 平行線截比例線段的應用 ═════════════════
def trans_fig(ab, bc, de, ef, labels, names='ABCDEF'):
    """L1 // L2 // L3（水平），M1 交於 A、B、C，M2 交於 D、E、F。長度照實際比例：兩條截線的斜度由 AB、DE 決定。"""
    ab, bc, de, ef = (float(v) for v in (ab, bc, de, ef))
    assert abs(ab / bc - de / ef) < 1e-9
    g1 = 0.8 * min(ab, de)
    g2 = g1 * bc / ab
    y1, y2, y3 = g1 + g2, g2, 0.0
    s1 = (ab * ab - g1 * g1) ** 0.5 / g1  # M1 每下降 1 往左（或右）移 s1
    s2 = (de * de - g1 * g1) ** 0.5 / g1
    span = (ab + bc + de + ef) * 0.35
    # M1 往左下、M2 往右下，兩條截線在三條平行線之間不相交
    a0 = pt(0.0, y1)
    d0 = pt(max(0.45 * span, 0.6 * (y1 - y3)), y1)
    A_ = a0
    B_ = pt(a0.x - s1 * (y1 - y2), y2)
    C_ = pt(a0.x - s1 * (y1 - y3), y3)
    D_ = d0
    E_ = pt(d0.x + s2 * (y1 - y2), y2)
    F_ = pt(d0.x + s2 * (y1 - y3), y3)
    close(dist(A_, B_), ab)
    close(dist(D_, E_), de)
    close(dist(E_, F_), ef)
    close(dist(B_, C_), bc)
    pts = dict(zip(names, [A_, B_, C_, D_, E_, F_]))
    inner = {names[0]: (1, 0.7), names[1]: (1, 0.7), names[2]: (1, -0.7), names[3]: (-1, 0.7), names[4]: (-1, 0.7), names[5]: (-1, -0.7)}
    f = F(pts, None, poly='', ats=inner)
    xs = [p.x for p in pts.values()]
    x0, x1 = min(xs) - 0.25 * span, max(xs) + 0.35 * span
    for i, y in enumerate((y1, y2, y3), 1):
        l, r = f.add(f'_l{i}', pt(x0, y), label=False), f.add(f'L{i}', pt(x1, y), label=False)
        f.f.seg(l, r)
        f.text(pt(x1 + 0.09 * span, y), f'L{i}', size=14)
    ext = 0.18 * span
    for a, c_, name in ((names[0], names[2], 'M1'), (names[3], names[5], 'M2')):
        pa, pc = f.p[a], f.p[c_]
        L = dist(pa, pc)
        ux, uy = (pc.x - pa.x) / L, (pc.y - pa.y) / L
        top = f.add(f'_{name}t', pt(pa.x - ux * ext, pa.y - uy * ext), label=False)
        bot = f.add(f'_{name}b', pt(pc.x + ux * ext, pc.y + uy * ext), label=False)
        f.f.seg(top, bot)
        f.text(pt(bot.x, bot.y - 0.1 * span), name, size=14)
    for (a, b), s in labels.items():
        f.side(a, b, s, away=pt((B_.x + E_.x) / 2, y2))
    return f, pts


def d_ef(ab, bc, de, ask='EF'):
    """L1 // L2 // L3：AB：BC＝DE：EF。"""
    ef = R(de * bc, ab)
    f, P0 = trans_fig(ab, bc, de, ef, {('A', 'B'): str(ab), ('B', 'C'): str(bc), ('D', 'E'): lab(de), ('E', 'F'): '?'})
    stem = rf'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$M_1$、$M_2$ 為截線，${OL("AB")}={ab}$、${OL("BC")}={bc}$、${OL("DE")}={tex(de)}$，${OL("EF")}$ 的長是多少？'
    why = rf'${OL("AB")}：{OL("BC")}={OL("DE")}：{OL("EF")}$，${ab}：{bc}={tex(de)}：{OL("EF")}$，${OL("EF")}={tex(ef)}$。'
    item = with_figure(value(stem, ef, pick(ef, [R(de * ab, bc), de + bc - ab, R(de * bc, ab + bc), bc, R(ab * bc, de)]), why), f.svg())
    return hw(item, stem, f'${tex(ef)}$', why, 2)


def d_alg(a1, b1, a2, b2, de, ef):
    """課本 p.31 隨堂型：AB＝a1x＋b1、BC＝a2x＋b2，DE、EF 已知 → x。"""
    sol = solve((a1 * x + b1) * ef - de * (a2 * x + b2), x)
    assert len(sol) == 1
    xv = sol[0]
    ab, bc = a1 * xv + b1, a2 * xv + b2
    assert xv > 0 and xv.q == 1
    ok_len(ab, bc)
    def e(a, b):
        return (f'{a}x' if a != 1 else 'x') + (f'+{b}' if b > 0 else (f'-{-b}' if b < 0 else ''))
    f, P0 = trans_fig(ab, bc, de, ef, {('A', 'B'): e(a1, b1), ('B', 'C'): e(a2, b2), ('D', 'E'): str(de), ('E', 'F'): str(ef)})
    stem = rf'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$M_1$、$M_2$ 為截線，${OL("AB")}={e(a1, b1)}$、${OL("BC")}={e(a2, b2)}$、${OL("DE")}={de}$、${OL("EF")}={ef}$，$x$ 是多少？'
    why = rf'${OL("AB")}：{OL("BC")}={OL("DE")}：{OL("EF")}$，$({e(a1, b1)})：({e(a2, b2)})={de}：{ef}$，${ef}({e(a1, b1)})={de}({e(a2, b2)})$，$x={xv}$。'
    wrong = solve((a1 * x + b1) * de - ef * (a2 * x + b2), x)
    cands = [w for w in wrong if w > 0] + [xv + 1, 2 * xv, xv + 2, R(xv, 2)]
    item = with_figure(value(stem, xv, pick(xv, cands), why), f.svg())
    return hw(item, stem, f'$x={xv}$', why, 2)


def d_total(ab, ac, df, ask='DE'):
    """AB：AC＝DE：DF（用全長），求 DE。"""
    bc = ac - ab
    de = R(df * ab, ac)
    ef = df - de
    f, P0 = trans_fig(ab, bc, de, ef, {('A', 'B'): str(ab), ('D', 'E'): '?'})
    f.dim('A', 'C', str(ac), away=P0['D'], off=30)
    f.dim('D', 'F', lab(df), away=P0['A'], off=30)
    stem = rf'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$M_1$、$M_2$ 為截線，${OL("AB")}={ab}$、${OL("AC")}={ac}$、${OL("DF")}={tex(df)}$，${OL("DE")}$ 的長是多少？'
    why = rf'${OL("AB")}：{OL("AC")}={OL("DE")}：{OL("DF")}$，${ab}：{ac}={OL("DE")}：{tex(df)}$，${OL("DE")}={tex(de)}$。'
    item = with_figure(value(stem, de, pick(de, [R(df * ab, bc), ef, R(df * ac, ab), R(df, 2), df - ab]), why), f.svg())
    return hw(item, stem, f'${tex(de)}$', why, 2)


def trap_ef(ad, bc, m, n):
    """AD // EF // BC，AE：EB＝m：n → EF（連 AC 交 EF 於 G）。回傳 (EF, EG, GF)。"""
    eg = R(bc * m, m + n)
    gf = R(ad * n, m + n)
    return eg + gf, eg, gf


def d_trap(ad, bc, m, n, ask='EF'):
    """例 5 型：梯形 AD // EF // BC，AE：EB＝m：n。"""
    ef, eg, gf = trap_ef(ad, bc, m, n)
    T0 = trap(ad, bc, h=0.55 * bc, lean=0.45)
    t = R(m, m + n)
    Ep, Fp = lerp(T0['A'], T0['B'], t), lerp(T0['D'], T0['C'], t)
    close(dist(Ep, Fp), ef)
    close(dist(T0['A'], T0['D']), ad)
    close(dist(Ep, T0['A']) / dist(Ep, T0['B']), R(m, n))
    f = F(T0, None, poly='')
    f.f.poly([f.p[k] for k in 'ABCD'], fill=PEACH)
    f.add('E', Ep)
    f.add('F', Fp)
    f.seg('E', 'F')
    f.side('A', 'D', str(ad))
    f.side('B', 'C', str(bc))
    stem = rf'如圖，四邊形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("EF")}\,/\!/\,{OL("BC")}$，${OL("AE")}：{OL("EB")}={m}：{n}$，${OL("AD")}={ad}$、${OL("BC")}={bc}$，${OL("EF")}$ 的長是多少？'
    why = rf'連 ${OL("AC")}$ 交 ${OL("EF")}$ 於 $G$。${T("ABC")}$ 中 ${OL("EG")}={bc}\times\frac{{{m}}}{{{m + n}}}={tex(eg)}$；${T("CAD")}$ 中 ${OL("GF")}={ad}\times\frac{{{n}}}{{{m + n}}}={tex(gf)}$；${OL("EF")}={tex(ef)}$。'
    wrong = [R(ad + bc, 2), R(bc * m, m + n) + R(ad * m, m + n), R(ad * m + bc * n, m + n), R(bc * m, m + n), bc - ad]
    item = with_figure(value(stem, ef, pick(ef, wrong), why), f.svg())
    return hw(item, stem, f'${tex(ef)}$', why, 3)


def d_trap_dn(ad, bc, m, n):
    """課本 p.32 隨堂型：AB // DN，DN 交 EF 於 M：EF＝EM＋MF。"""
    ef = ad + R((bc - ad) * m, m + n)
    T0 = trap(ad, bc, h=0.6 * bc, lean=0.35)
    t = R(m, m + n)
    Ep, Fp = lerp(T0['A'], T0['B'], t), lerp(T0['D'], T0['C'], t)
    Np = pt(T0['D'].x - T0['A'].x + T0['B'].x, 0)
    Mp = lerp(T0['D'], Np, t)
    close(dist(Ep, Fp), ef)
    close(dist(Np, T0['C']), bc - ad)
    f = F(T0, None, poly='')
    f.f.poly([f.p[k] for k in 'ABCD'], fill=GREEN)
    for k_, p_ in (('E', Ep), ('F', Fp), ('N', Np), ('M', Mp)):
        f.add(k_, p_)
    f.seg('E', 'F')
    f.seg('D', 'N')
    f.side('A', 'D', str(ad))
    f.side('B', 'C', str(bc))
    stem = rf'如圖，四邊形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("EF")}\,/\!/\,{OL("BC")}$，${OL("AB")}\,/\!/\,{OL("DN")}$，${OL("AE")}：{OL("EB")}={m}：{n}$，${OL("AD")}={ad}$、${OL("BC")}={bc}$，${OL("EF")}$ 的長是多少？'
    mf = R((bc - ad) * m, m + n)
    why = rf'$AEMD$、$EBNM$ 是平行四邊形，${OL("EM")}={OL("BN")}={ad}$，${OL("NC")}={bc - ad}$；${T("DNC")}$ 中 ${OL("MF")}={bc - ad}\times\frac{{{m}}}{{{m + n}}}={tex(mf)}$，${OL("EF")}={tex(ef)}$。'
    wrong = [ad + R((bc - ad) * n, m + n), R(ad + bc, 2), R(bc * m, m + n), mf, bc - mf]
    item = with_figure(value(stem, ef, pick(ef, wrong), why), f.svg())
    return hw(item, stem, f'${tex(ef)}$', why, 3)


def d_diag(bc, m, n, ask='AD'):
    """課本自我評量 5 型：AD // BC，對角線交於 G，過 G 作 EF // BC；AE：EB＝m：n。"""
    ad = R(bc * m, n)
    eg = R(bc * m, m + n)
    ef = 2 * eg
    T0 = trap(ad, bc, h=0.55 * bc, lean=0.5)
    t = R(m, m + n)
    Ep, Fp = lerp(T0['A'], T0['B'], t), lerp(T0['D'], T0['C'], t)
    # G：AC、BD 的交點，要在 EF 上
    A_, B_, C_, D_ = T0['A'], T0['B'], T0['C'], T0['D']
    den = (A_.x - C_.x) * (B_.y - D_.y) - (A_.y - C_.y) * (B_.x - D_.x)
    tt = ((A_.x - B_.x) * (B_.y - D_.y) - (A_.y - B_.y) * (B_.x - D_.x)) / den
    G_ = lerp(A_, C_, tt)
    close(G_.y, Ep.y)
    close(dist(Ep, Fp), ef)
    close(dist(A_, D_), ad)
    close(dist(Ep, A_) / dist(Ep, B_), R(m, n))
    f = F(T0, None, poly='')
    f.f.poly([f.p[k] for k in 'ABCD'], fill='#cdebe6')
    f.seg('A', 'C')
    f.seg('B', 'D')
    f.add('E', Ep)
    f.add('F', Fp)
    f.add('G', G_, at=(0, -1))
    f.seg('E', 'F')
    f.side('B', 'C', str(bc))
    pre = rf'如圖，四邊形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("BC")}$，${OL("AC")}$、${OL("BD")}$ 交於 $G$，過 $G$ 作 ${OL("EF")}\,/\!/\,{OL("BC")}$ 交 ${OL("AB")}$、${OL("CD")}$ 於 $E$、$F$。${OL("AE")}：{OL("EB")}={m}：{n}$，${OL("BC")}={bc}$，'
    if ask == 'AD':
        stem = pre + rf'${OL("AD")}$ 的長是多少？'
        why = rf'${T("ABC")}$ 中 ${OL("EG")}={bc}\times\frac{{{m}}}{{{m + n}}}={tex(eg)}$；${T("BAD")}$ 中 ${OL("EG")}：{OL("AD")}={OL("EB")}：{OL("AB")}={n}：{m + n}$，${OL("AD")}={tex(ad)}$。'
        ans, wrong = ad, [R(bc * n, m), R(bc * m, m + n), R(bc * n, m + n), bc - R(bc * m, n)]
    else:
        stem = pre + rf'${OL("EF")}$ 的長是多少？'
        why = rf'${T("ABC")}$ 中 ${OL("EG")}={tex(eg)}$；${T("DBC")}$ 中 ${OL("GF")}：{OL("BC")}={OL("DF")}：{OL("DC")}={m}：{m + n}$，${OL("GF")}={tex(eg)}$；${OL("EF")}={tex(ef)}$。'
        ans, wrong = ef, [eg, R(ad + bc, 2), bc, R(bc * n, m + n) * 2]
    item = with_figure(value(stem, ans, pick(ans, wrong), why), f.svg())
    return hw(item, stem, f'${tex(ans)}$', why, 3)


def construct_fig(p, q, kind='AC:CB'):
    """課本例 6 作圖：L 上取 AD：DE＝p：q（kind='AC:CB'）或 AD：AE＝p：q（kind='AC:AB'），連 BE，過 D 作 BE 的平行線交 AB 於 C。"""
    A_, B_ = pt(0, 0), pt(10, 0)
    import math
    tot = p + q if kind == 'AC:CB' else q
    unit = 7.5 / tot
    ang = math.radians(33)
    def onL(k):
        return pt(unit * k * math.cos(ang), unit * k * math.sin(ang))
    Dp, Ep = onL(p), onL(tot)
    t = R(p, tot)
    Cp = lerp(A_, B_, t)
    assert par(Dp, Cp, Ep, B_)
    close(dist(A_, Dp) / dist(A_, Ep), t)
    close(dist(A_, Cp) / dist(A_, B_), t)
    f = F(dict(A=A_, B=B_), None, poly='')
    f.seg('A', 'B')
    f.add('D', Dp, at=(-0.4, 1))
    f.add('E', Ep, at=(-0.4, 1))
    f.add('L', onL(tot + 1.3))
    f.add('C', Cp, at=(0, -1))
    f.seg('A', 'L')
    f.seg('B', 'E')
    f.seg('D', 'C', dash=True)
    for k in range(1, tot + 1):
        a_, b_ = onL(k - 1), onL(k)
        pa, pb = f.add(f'_u{k}a', a_, label=False), f.add(f'_u{k}b', b_, label=False)
        f.f.ticks(pa, pb, 1)
    return f


def d_construct(p, q):
    """作圖概念：L 上 AD：DE＝p：q → AC：CB。"""
    f = construct_fig(p, q)
    stem = rf'如圖，在 $L$ 上依序取 $D$、$E$ 使 ${OL("AD")}：{OL("DE")}={p}：{q}$（每一小段等長），連 ${OL("BE")}$，過 $D$ 作 ${OL("BE")}$ 的平行線交 ${OL("AB")}$ 於 $C$。${OL("AC")}：{OL("CB")}$＝？'
    why = rf'${T("ABE")}$ 中 ${OL("CD")}\,/\!/\,{OL("BE")}$，${OL("AC")}：{OL("CB")}={OL("AD")}：{OL("DE")}={p}：{q}$。'
    item = with_figure(value(stem, R(p, q), qpick((p, q), [(p, p + q), (q, p), (q, p + q), (p + q, q)]), why), f.svg())
    return hw(item, ask(stem, '，並說明理由'), ratio_txt(p, q), why, 1)


def d_how(p, q):
    """要找 C 使 AC：AB＝p：q：哪一種取法正確（依每種取法實際作出的 C 判斷真假）。"""
    target = R(p, q)
    # 每個選項：(文字, 作出的 AC：AB)
    cands = [
        (rf'在 $L$ 上取 ${OL("AD")}：{OL("AE")}={p}：{q}$，連 ${OL("BE")}$，過 $D$ 作 ${OL("BE")}$ 的平行線', R(p, q)),
        (rf'在 $L$ 上取 ${OL("AD")}：{OL("DE")}={p}：{q}$，連 ${OL("BE")}$，過 $D$ 作 ${OL("BE")}$ 的平行線', R(p, p + q)),
        (rf'在 $L$ 上取 ${OL("AD")}：{OL("DE")}={q}：{p}$，連 ${OL("BE")}$，過 $D$ 作 ${OL("BE")}$ 的平行線', R(q, p + q)),
        (rf'在 $L$ 上取 ${OL("AD")}：{OL("AE")}={q - p}：{q}$，連 ${OL("BE")}$，過 $D$ 作 ${OL("BE")}$ 的平行線', R(q - p, q)),
    ]
    opts = [(t, v == target) for t, v in cands]
    # 附圖只畫已知條件：AB、直線 L、要找的 C（AC：AB＝p：q 的位置，刻度把 AB 分成 q 等分）；不畫作法，避免直接看出正解
    A_, B_ = pt(0, 0), pt(10, 0)
    Cp = lerp(A_, B_, R(p, q))
    close(dist(A_, Cp) / dist(A_, B_), R(p, q))
    import math
    f = F(dict(A=A_, B=B_), None, poly='')
    f.seg('A', 'B')
    f.add('L', pt(8 * math.cos(math.radians(33)), 8 * math.sin(math.radians(33))))
    f.seg('A', 'L')
    f.add('C', Cp, at=(0, -1))
    for k in range(1, q + 1):
        pa, pb = f.add(f'_v{k}a', lerp(A_, B_, R(k - 1, q)), label=False), f.add(f'_v{k}b', lerp(A_, B_, R(k, q)), label=False)
        f.f.ticks(pa, pb, 1)
    stem = rf'已知 ${OL("AB")}$，要用尺規在 ${OL("AB")}$ 上找一點 $C$，使 ${OL("AC")}：{OL("AB")}={p}：{q}$。通過 $A$ 另作直線 $L$ 後，下列哪一種作法正確？'
    why = rf'${OL("CD")}\,/\!/\,{OL("BE")}$ 時 ${OL("AC")}：{OL("AB")}={OL("AD")}：{OL("AE")}$，所以取 ${OL("AD")}：{OL("AE")}={p}：{q}$（也就是 ${OL("AD")}：{OL("DE")}={p}：{q - p}$）。'
    item = with_figure(judged(stem, opts, why), f.svg())
    return hw(item, rf'要用尺規在 ${OL("AB")}$ 上找一點 $C$，使 ${OL("AC")}：{OL("AB")}={p}：{q}$。通過 $A$ 另作直線 $L$，在 $L$ 上依序取 $D$、$E$ 後連 ${OL("BE")}$、過 $D$ 作 ${OL("BE")}$ 的平行線。${OL("AD")}：{OL("AE")}$ 要取多少？說明理由。',
              rf'${OL("AD")}：{OL("AE")}={p}：{q}$', why, 2)


def d_fix(ab, bc, ad, be):
    """課本挑錯題型：L1 // L2 // L3，AB、BC、AD、BE 已知 → CF（過 A 作 M3 // M2）。"""
    cf = ad + R((be - ad) * (ab + bc), ab)
    assert cf > 0
    # 圖：L1、L2、L3 水平；AD、BE、CF 是三條平行線上的線段（M1、M2 兩條截線之間）
    g1 = 0.75 * ab
    g2 = g1 * bc / ab
    s1 = (ab * ab - g1 * g1) ** 0.5 / g1
    y1, y2, y3 = g1 + g2, g2, 0.0
    A_ = pt(0, y1)
    B_ = pt(s1 * (y1 - y2), y2)
    C_ = pt(s1 * (y1 - y3), y3)
    D_ = pt(A_.x + float(ad), y1)
    E_ = pt(B_.x + float(be), y2)
    F_ = pt(C_.x + float(cf), y3)
    assert abs((E_.x - D_.x) * (F_.y - D_.y) - (E_.y - D_.y) * (F_.x - D_.x)) < 1e-9  # D、E、F 共線
    close(dist(A_, B_), ab)
    close(dist(B_, C_), bc)
    f = F(dict(A=A_, B=B_, C=C_, D=D_, E=E_, F=F_), None, poly='', ats={'A': (-1, 0.4), 'B': (-1, -0.7), 'C': (-1, -0.4), 'D': (1, -0.4), 'E': (1, -0.4), 'F': (1, -0.4)})
    span = float(cf) + 2
    x0, x1 = min(A_.x, C_.x) - 0.15 * span, max(D_.x, F_.x) + 0.25 * span
    for i, y in enumerate((y1, y2, y3), 1):
        l, r = f.add(f'_l{i}', pt(x0, y), label=False), f.add(f'_r{i}', pt(x1, y), label=False)
        f.f.seg(l, r)
        f.text(pt(x1 + 0.08 * span, y), f'L{i}', size=14)
    f.seg('A', 'C')
    f.seg('D', 'F')
    f.side('A', 'B', str(ab), away=E_)
    f.side('B', 'C', str(bc), away=E_)
    f.side('A', 'D', str(ad))
    f.side('B', 'E', str(be), away=pt(B_.x, y2 + 1))
    f.side('C', 'F', '?')
    stem = rf'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$M_1$、$M_2$ 為截線，${OL("AB")}={ab}$、${OL("BC")}={bc}$、${OL("AD")}={ad}$、${OL("BE")}={be}$，${OL("CF")}$ 的長是多少？'
    bg = be - ad
    ch = R(bg * (ab + bc), ab)
    why = rf'過 $A$ 作 $M_3\,/\!/\,M_2$ 交 $L_2$、$L_3$ 於 $G$、$H$：${OL("BG")}={be}-{ad}={bg}$；${T("ACH")}$ 中 ${OL("AB")}：{OL("AC")}={OL("BG")}：{OL("CH")}$，${OL("CH")}={tex(ch)}$；${OL("CF")}={tex(ch)}+{ad}={tex(cf)}$。'
    wrong = [R(be * (ab + bc), ab), R(be * bc, ab), be + (be - ad), ch, R(be * (ab + bc), ab) + ad]
    item = with_figure(value(stem, cf, pick(cf, wrong), why), f.svg())
    return hw(item, stem, f'${tex(cf)}$', why, 3)


def d_trap_inv(ad, ef, m, n):
    """反求：AD // EF // BC，AE：EB＝m：n，AD、EF 已知 → BC。"""
    bc = R((m + n) * ef - n * ad, m)
    assert bc > ef > ad
    got, _, _ = trap_ef(ad, bc, m, n)
    assert got == ef
    T0 = trap(ad, bc, h=0.55 * float(bc), lean=0.45)
    t = R(m, m + n)
    Ep, Fp = lerp(T0['A'], T0['B'], t), lerp(T0['D'], T0['C'], t)
    close(dist(Ep, Fp), ef)
    f = F(T0, None, poly='')
    f.f.poly([f.p[k] for k in 'ABCD'], fill=YELLOW)
    f.add('E', Ep)
    f.add('F', Fp)
    f.seg('E', 'F')
    f.side('A', 'D', str(ad))
    f.side('E', 'F', lab(ef), away=pt(Ep.x, Ep.y + 1))
    f.side('B', 'C', '?')
    stem = rf'如圖，四邊形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("EF")}\,/\!/\,{OL("BC")}$，${OL("AE")}：{OL("EB")}={m}：{n}$，${OL("AD")}={ad}$、${OL("EF")}={tex(ef)}$，${OL("BC")}$ 的長是多少？'
    eg = ef - R(ad * n, m + n)
    why = rf'連 ${OL("AC")}$ 交 ${OL("EF")}$ 於 $G$：${OL("GF")}={ad}\times\frac{{{n}}}{{{m + n}}}={tex(R(ad * n, m + n))}$，${OL("EG")}={tex(eg)}$；${OL("EG")}：{OL("BC")}={m}：{m + n}$，${OL("BC")}={tex(bc)}$。'
    wrong = [2 * ef - ad, R(ef * (m + n), m), R((m + n) * ef - m * ad, n), ef + ad, 2 * ef, bc + ad, R(ad + ef, 2), ef + R(ad, 2)]
    item = with_figure(value(stem, bc, pick(bc, wrong), why), f.svg())
    return hw(item, stem, f'${tex(bc)}$', why, 3)


def b_de_ratio(p, q, bc):
    """性質②：AD：DB＝p：q，BC 已知 → DE（AB 沒有給，附圖取和 BC 相近的長）。"""
    ab = p + q
    de = R(bc * p, ab)
    AB = 1.1 * bc
    f, P0 = de_fig(AB, 0.9 * bc, R(p, ab), {('D', 'E'): '?'}, BC=bc)
    f.side('B', 'C', str(bc))
    close(dist(P0['B'], P0['C']), bc)
    close(dist(P0['A'], P0['D']) / dist(P0['D'], P0['B']), R(p, q))
    close(dist(P0['D'], P0['E']), de)
    stem = rf'如圖，${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}：{OL("DB")}={p}：{q}$，${OL("BC")}={bc}$，${OL("DE")}$ 的長是多少？'
    why = rf'${OL("AD")}：{OL("AB")}={p}：{ab}$，${OL("DE")}：{OL("BC")}={p}：{ab}$，${OL("DE")}={bc}\times\frac{{{p}}}{{{ab}}}={tex(de)}$。'
    item = with_figure(value(stem, de, pick(de, [R(bc * p, q), R(bc * q, ab), R(bc * q, p), R(bc, 2)]), why), f.svg())
    return hw(item, stem, f'${tex(de)}$', why, 2)



# ═════════════════ 作業說明題的附圖（只畫題目給的條件）與由面積求比 ═════════════════
CONCEPT_SHAPES = {1: (10, 7.5, 60, 0.4), 2: (9, 11, 48, 0.55), 3: (11, 8, 66, 0.35), 4: (8, 10, 55, 0.62), 5: (12, 9, 52, 0.45)}


CONCEPT_LOG = []  # 'pts' 圖實際畫出的 (AD/AB, AE/AC)，geomcheck 用來對照題設


def concept_fig(kind, shape=1, ad=None, ae=None):
    """kind：'de'（DE // BC）、'debc'（再連 BE、CD）、'pts'（只有 D、E 兩點與 DE；ad＝AD/AB、ae＝AE/AC 由題設算出，必填）、'mid'（兩邊中點）、
    'midpar'（D 是中點、過 D 作平行線）、'medial'（三邊中點）、'trap'（梯形 AD // BC）。shape：不同題用不同的三角形。"""
    AB, AC, ang, t = CONCEPT_SHAPES[shape]
    if kind == 'trap':
        T0 = trap(4 + shape * 0.5, 9 + shape, lean=0.3 + 0.05 * shape)
        f = F(T0, None, poly='')
        f.f.poly([f.p[k] for k in 'ABCD'], fill=YELLOW)
        assert par(T0['A'], T0['D'], T0['B'], T0['C'])
        return f.svg()
    T0 = tri(AB, AC, ang)
    f = F(T0, PEACH)
    if kind in ('de', 'debc', 'pts'):
        if kind == 'pts':
            assert ad is not None and ae is not None, 'pts 圖要給題設算出的 ad＝AD/AB、ae＝AE/AC'
            td, te = ad, ae
        else:
            td = te = t
        Dp, Ep = lerp(T0['A'], T0['B'], td), lerp(T0['A'], T0['C'], te)
        f.add('D', Dp)
        f.add('E', Ep)
        f.seg('D', 'E')
        # 量回去：畫出來的比就是題設的比；平行與否和 AD/AB 是否等於 AE/AC 一致
        close(dist(T0['A'], Dp) / dist(T0['A'], T0['B']), td)
        close(dist(T0['A'], Ep) / dist(T0['A'], T0['C']), te)
        assert par(Dp, Ep, T0['B'], T0['C']) == (td == te)
        if kind == 'pts':
            CONCEPT_LOG.append((shape, td, te))
        if kind == 'debc':
            f.seg('B', 'E')
            f.seg('C', 'D')
    elif kind in ('mid', 'midpar', 'medial', 'midx'):
        Dp, Ep = lerp(T0['A'], T0['B'], R(1, 2)), lerp(T0['A'], T0['C'], R(1, 2))
        f.add('D', Dp)
        f.add('E', Ep)
        f.ticks('A', 'D')
        f.ticks('D', 'B')
        if kind == 'midpar':
            f.seg('D', 'E', dash=True)
        else:
            f.seg('D', 'E')
            f.ticks('A', 'E', 2)
            f.ticks('E', 'C', 2)
        if kind == 'midx':
            f.seg('B', 'E')
            f.seg('C', 'D')
        if kind == 'medial':
            Fp = lerp(T0['B'], T0['C'], R(1, 2))
            f.add('F', Fp)
            f.seg('E', 'F')
            f.ticks('B', 'F', 3)
            f.ticks('F', 'C', 3)
    return f.svg()


def a_area_to_ratio(s1, s2, shape=1):
    """DE // BC，△ADE、△BDE 的面積已知 → AE：EC（課本 p.22 問題探索的數值版）。附圖的面積就是題目的數。"""
    AB, AC, ang, _ = CONCEPT_SHAPES[shape]
    t = R(s1, s1 + s2)
    T0 = tri(AB, AC, ang)
    Dp, Ep = lerp(T0['A'], T0['B'], t), lerp(T0['A'], T0['C'], t)
    k = (s1 / area(T0['A'], Dp, Ep)) ** 0.5
    T1 = {n: pt(q.x * k, q.y * k) for n, q in T0.items()}
    Dp, Ep = lerp(T1['A'], T1['B'], t), lerp(T1['A'], T1['C'], t)
    close(area(T1['A'], Dp, Ep), s1)
    close(area(Dp, T1['B'], Ep), s2)
    close(dist(T1['A'], Ep) / dist(Ep, T1['C']), R(s1, s2))
    f = F(T1, YELLOW)
    f.add('D', Dp)
    f.add('E', Ep)
    f.seg('D', 'E')
    f.seg('B', 'E')
    f.text(pt((T1['A'].x + Dp.x + Ep.x) / 3, (T1['A'].y + Dp.y + Ep.y) / 3), str(s1), size=14)
    f.text(pt((Dp.x + T1['B'].x + Ep.x) / 3, (Dp.y + T1['B'].y + Ep.y) / 3), str(s2), size=14)
    stem = rf'如圖，$D$、$E$ 分別在 ${OL("AB")}$、${OL("AC")}$ 上，${OL("DE")}\,/\!/\,{OL("BC")}$，${T("ADE")}$ 面積是 ${s1}$、${T("BDE")}$ 面積是 ${s2}$。求 ${OL("AE")}：{OL("EC")}$，並說明理由。'
    ans = ratio_txt(s1, s2)
    why = rf'${T("ADE")}$、${T("BDE")}$ 同高，${OL("AD")}：{OL("DB")}={s1}：{s2}$；${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AE")}：{OL("EC")}={OL("AD")}：{OL("DB")}={ans}$。'
    return dict(figure=f.svg(), hw=dict(stem=stem, answer=ans, solution=why, space=2))
