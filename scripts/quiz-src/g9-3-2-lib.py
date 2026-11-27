r"""九上 3-2 三角形的外心、內心與重心：課後檢核、魔王戰、回家作業共用的出題函式與附圖。

每個出題函式用同一組數字產生：題目、附圖（照實際比例畫）、四個選項（第 1 個正確）、解析，
以及回家作業的手寫版（item['hw']＝dict(stem, answer, solution, space)）。
答案都用 SymPy 由題目的數字算出；附圖的座標也由同一組數字建出，再用座標量回去 assert（外心、內心、重心、面積）。
"""
import sys
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, nsimplify, simplify, sqrt  # noqa: E402

from circlefig import CFig, P, etex  # noqa: E402
from geom import BLUE, INK, LILAC, PEACH, YELLOW  # noqa: E402
from quizlib import raw, statement, txt, value, with_figure  # noqa: E402

R = Rational
GREEN = '#dcefd8'
RED = '#d2541b'
INKB = '#2f6fbf'


def OL(s):
    return rf'\overline{{{s}}}'


def T(s):
    return rf'\triangle {s}'


def A_(s):
    return rf'\angle {s}'


def ARC(s):
    return rf'\overset{{\frown}}{{{s}}}'


# ───────── 數值與選項 ─────────
def tex(v):
    v = nsimplify(v)
    if v.is_rational:
        return str(v.p) if v.q == 1 else rf'\dfrac{{{v.p}}}{{{v.q}}}'
    return etex(v)


def lab(v):
    """附圖標籤：整數、分數 a/b、根號 2√3。"""
    v = nsimplify(v)
    if v.is_rational:
        return str(v.p) if v.q == 1 else f'{v.p}/{v.q}'
    k, m = v.as_coeff_Mul()
    return f'{"" if k == 1 else k}√{simplify(m ** 2)}'


def N(v, unit=''):
    return raw(f'${tex(v)}$' + (f' {unit}' if unit else ''), nsimplify(v))


def D(v):
    return raw(rf'${tex(v)}^\circ$', nsimplify(v))


def pick(correct, cands, mk=N, lo=0, hi=None):
    """正確答案＋依序取 3 個不同、為正（且 < hi）的錯誤答案。"""
    correct = nsimplify(correct)
    out, seen = [mk(correct)], [correct]
    for c in cands:
        c = nsimplify(c)
        if c > lo and (hi is None or c < hi) and all(simplify(c - s) != 0 for s in seen):
            out.append(mk(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def dpick(correct, cands):
    return pick(correct, cands, D, 0, 360)


def hw(item, stem, answer, solution, space=2):
    item['hw'] = dict(stem=stem, answer=answer, solution=solution, space=space)
    return item


# ───────── 座標 ─────────
def pt(x, y, name=''):
    return P(name, x, y)


def tri_angles(a, b, base=6.0):
    """∠A＝a、∠B＝b（度），B(0,0)、C(base,0)，A 在上方。"""
    c = 180 - a - b
    A = pt(base * sin(radians(c)) / sin(radians(a)) * cos(radians(b)), base * sin(radians(c)) / sin(radians(a)) * sin(radians(b)))
    return dict(A=A, B=pt(0, 0), C=pt(base, 0))


def tri_sides(a, b, c):
    """BC＝a、CA＝b、AB＝c，B(0,0)、C(a,0)。"""
    x = (c * c - b * b + a * a) / (2 * a)
    return dict(A=pt(x, (c * c - x * x) ** 0.5), B=pt(0, 0), C=pt(a, 0))


def dist(p, q):
    return hypot(p.x - q.x, p.y - q.y)


def mid(p, q, name=''):
    return P(name, (p.x + q.x) / 2, (p.y + q.y) / 2)


def circumcenter(A, B, C):
    d = 2 * (A.x * (B.y - C.y) + B.x * (C.y - A.y) + C.x * (A.y - B.y))
    s = lambda p: p.x * p.x + p.y * p.y  # noqa: E731
    return pt((s(A) * (B.y - C.y) + s(B) * (C.y - A.y) + s(C) * (A.y - B.y)) / d, (s(A) * (C.x - B.x) + s(B) * (A.x - C.x) + s(C) * (B.x - A.x)) / d)


def incenter(A, B, C):
    a, b, c = dist(B, C), dist(C, A), dist(A, B)
    I = pt((a * A.x + b * B.x + c * C.x) / (a + b + c), (a * A.y + b * B.y + c * C.y) / (a + b + c))
    area = abs((B.x - A.x) * (C.y - A.y) - (C.x - A.x) * (B.y - A.y)) / 2
    return I, 2 * area / (a + b + c)


def centroid(A, B, C):
    return pt((A.x + B.x + C.x) / 3, (A.y + B.y + C.y) / 3)


def ang(v, a, b):
    t = abs(degrees(atan2(a.y - v.y, a.x - v.x) - atan2(b.y - v.y, b.x - v.x))) % 360
    return 360 - t if t > 180 else t


def area(*ps):
    s = 0
    for i in range(len(ps)):
        p, q = ps[i], ps[(i + 1) % len(ps)]
        s += p.x * q.y - q.x * p.y
    return abs(s) / 2


def foot(p, a, b):
    dx, dy = b.x - a.x, b.y - a.y
    t = ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy)
    return pt(a.x + dx * t, a.y + dy * t)


# 每一題的幾何紀錄：附圖用的座標（同一組點）、題目給的條件、所求與答案。g9-3-2-geomcheck.py 逐題由座標驗證條件、重算答案。
REC = []


def rec(pts, given, ask=None, answer=None, tag=''):
    REC.append(dict(tag=tag, P={k: (float(v.x), float(v.y)) for k, v in pts.items() if k}, given=given, ask=ask, answer=answer))


def scaled(T, k):
    return {n: pt(q.x * k, q.y * k) for n, q in T.items()}


def tri_medians(ma, mb, mc):
    """由三中線長建三角形（BC＝a 在 x 軸上）。"""
    a = 2 / 3 * (2 * mb * mb + 2 * mc * mc - ma * ma) ** 0.5
    b = 2 / 3 * (2 * ma * ma + 2 * mc * mc - mb * mb) ** 0.5
    c = 2 / 3 * (2 * ma * ma + 2 * mb * mb - mc * mc) ** 0.5
    assert a < b + c and b < a + c and c < a + b, '中線長構不成三角形'
    return tri_sides(a, b, c)


def close(x, y, tol=1e-6):
    assert abs(float(x) - float(y)) < tol, f'附圖量回去 {x} ≠ {y}'


# ───────── 畫圖 ─────────
class F:
    """三角形附圖：f = F(T)；T＝{'A': P, ...}（座標）。"""

    def __init__(self, T, fill=PEACH, names='ABC', W=440, H=260):
        self.f = CFig(W, H)
        self.T = T
        self.p = {}
        for n, q in T.items():
            self.p[n] = self.f.pt(n if n in names else '', q.x, q.y, n in names)
        if fill:
            self.f.poly([self.p[n] for n in names], fill=fill)

    def add(self, name, q, label=True, at=None):
        self.p[name] = self.f.pt(name if label else '', q.x, q.y, label, at)
        return self.p[name]

    def seg(self, a, b, dash=False, color=INK, width=1.6):
        self.f.seg(self.p[a], self.p[b], dash, width, color)

    def arc(self, v, a, b, text=None, r=22, color=INK):
        self.f.arc(self.p[v], self.p[a], self.p[b], text, r=r, color=color)

    def right(self, v, a, b):
        self.f.right(self.p[v], self.p[a], self.p[b])

    def side(self, a, b, text, color=INK, away=None, t=0.5):
        self.f.side(self.p[a], self.p[b], text, away=self.p[away] if isinstance(away, str) else away, color=color, t=t)

    def dim(self, a, b, text, away, off=30):
        pa, pb, pw = self.p[a], self.p[b], self.p[away]
        self.f.dim(pa, pb, text, away=pw, off=off)
        # 尺寸線在圖形外側：多登記兩個不標名的點，自動縮放時把尺寸線和標籤也放進畫面
        dx, dy = pb.x - pa.x, pb.y - pa.y
        L = hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        mx, my = (pa.x + pb.x) / 2, (pa.y + pb.y) / 2
        if (mx - pw.x) * nx + (my - pw.y) * ny < 0:
            nx, ny = -nx, -ny
        k = 0.16 * self._size() * 6 / 6 * 1.0
        ext = 0.22 * max(L, self._size() * 6)
        for q in (pa, pb):
            self.f.pt('', q.x + nx * ext, q.y + ny * ext, False)

    def ticks(self, a, b, n=1):
        self.f.ticks(self.p[a], self.p[b], n)

    def circle(self, c, r, fill=None):
        self.f.circle(self.p[c] if isinstance(c, str) else c, r, fill)

    def dot(self, n):
        self.f.dot(self.p[n], 0.06 * max(1.0, self._size()))

    def _size(self):
        xs = [q.x for q in self.p.values()]
        ys = [q.y for q in self.p.values()]
        return max(max(xs) - min(xs), max(ys) - min(ys)) / 6

    def shade(self, names, fill):
        self.f.poly([self.p[n] for n in names], fill=fill, stroke=False)

    def svg(self):
        return self.f.svg()


def with_o(T):
    O = circumcenter(T['A'], T['B'], T['C'])
    for k in 'ABC':
        close(dist(O, T[k]), dist(O, T['A']))
    return O


# ═════════════════ 3-2(1) 外心 ═════════════════
def a_def(kind):
    """外心的意義（概念）。"""
    T0 = tri_angles(70, 60)
    f = F(T0, PEACH)
    O = f.add('O', with_o(T0), at=(0.6, 0.8))
    for k in 'ABC':
        f.seg('O', k, dash=True)
    f.dot('O')
    if kind == 'lines':
        stem = r'如圖，$O$ 是 $\triangle ABC$ 的外心。$O$ 是哪三條線的交點？'
        opts = [('三邊的中垂線', True), ('三內角的角平分線', False), ('三邊上的高', False), ('三個頂點和對邊中點的連線', False)]
        exp = r'外心是三邊中垂線的交點（課本 p.149），到三頂點等距。'
        ans, sol = '三邊的中垂線', '外心是三邊中垂線的交點；到三頂點等距。'
    elif kind == 'equal':
        stem = r'如圖，$O$ 是 $\triangle ABC$ 的外心。下列哪一個一定成立？'
        opts = [(rf'${OL("OA")}={OL("OB")}={OL("OC")}$', True), (rf'${OL("AB")}={OL("BC")}={OL("CA")}$', False), (r'$O$ 到三邊的距離相等', False), (rf'${A_("OAB")}={A_("OBC")}$', False)]
        exp = r'外心在三邊的中垂線上，由中垂線性質到三頂點等距：$\overline{OA}=\overline{OB}=\overline{OC}$。'
        ans, sol = r'$\overline{OA}=\overline{OB}=\overline{OC}$', '外心在三邊的中垂線上（中垂線性質），到三頂點等距。'
    else:
        stem = r'在紙上找 $\triangle ABC$ 的外心，最少要作幾條線？'
        opts = [('兩邊的中垂線（2 條）', True), ('三邊的中垂線都要作（3 條）', False), ('一邊的中垂線（1 條）', False), ('兩個角的角平分線（2 條）', False)]
        exp = r'兩條中垂線的交點 $O$ 滿足 $\overline{OA}=\overline{OB}=\overline{OC}$，由中垂線判別性質一定在第三條上，所以作兩條就夠（課本 p.149）。'
        ans, sol = '作兩邊的中垂線，交點就是外心', '兩條中垂線的交點到三頂點等距，由判別性質也在第三條中垂線上。'
    item = with_figure(statement(stem, opts, exp), f.svg())
    rec(f.p, [('isO', 'O')], tag='a_def:' + kind)
    return hw(item, stem.replace('下列哪一個一定成立？', '寫出 $O$ 到哪三個點等距，並說明理由。').replace('？', '？說明理由。', 1) if kind != 'equal' else r'如圖，$O$ 是 $\triangle ABC$ 的外心。寫出 $\overline{OA}$、$\overline{OB}$、$\overline{OC}$ 的關係並說明理由。', ans, sol, 1)


def a_alg(p, q, r_, s):
    """O 是外心，OA＝px＋q、OB＝rx＋s，求 OC（自我評量 1 型）。"""
    x = R(s - q, p - r_)
    assert x.q == 1 and x > 0
    oc = p * x + q
    assert oc > 0 and r_ * x + s == oc
    T0 = tri_angles(64, 58)
    T0 = scaled(T0, float(oc) / dist(with_o(T0), T0['A']))
    f = F(T0, PEACH)
    f.add('O', with_o(T0), at=(0.7, 0.7))
    for k in 'ABC':
        f.seg('O', k, dash=True)
    f.dot('O')
    e1 = f'{p}x{q:+d}'.replace('+', '+')
    e2 = f'{r_}x{s:+d}'
    stem = rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\overline{{OA}}={e1}$、$\overline{{OB}}={e2}$，$\overline{{OC}}$ 的長是多少？'
    item = with_figure(value(stem, oc, pick(oc, [x, 2 * oc, oc + p, oc / 2, x + 1]),
                             rf'外心到三頂點等距：${e1}={e2}$，$x={x}$，$\overline{{OC}}=\overline{{OA}}={p}\times{x}{q:+d}={oc}$。'), f.svg())
    rec(f.p, [('isO', 'O'), ('len', 'O', 'A', oc), ('len', 'O', 'B', oc)], ('len', 'O', 'C'), oc)
    return hw(item, rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\overline{{OA}}={e1}$、$\overline{{OB}}={e2}$。求 $x$ 與 $\overline{{OC}}$ 的長。', rf'$x={x}$，$\overline{{OC}}={oc}$',
              rf'外心到三頂點等距，${e1}={e2}$，$x={x}$；$\overline{{OC}}=\overline{{OA}}={oc}$。', 2)


def a_pos(angles):
    """由三內角判斷外心的位置。"""
    a, b, c = angles
    assert a + b + c == 180
    T0 = tri_angles(a, b)
    f = F(T0, PEACH)
    if a == 90:
        f.right('A', 'B', 'C')
    else:
        f.arc('A', 'B', 'C', f'{a}°', r=20)
    f.arc('B', 'C', 'A', f'{b}°', r=20)
    mx = max(angles)
    truth = '外部' if mx > 90 else '斜邊的中點' if mx == 90 else '內部'
    texts = ['三角形的內部', '三角形的外部', '最長邊的中點', '其中一個頂點上']
    right_t = {'內部': texts[0], '外部': texts[1], '斜邊的中點': texts[2]}[truth]
    opts = [(right_t, True)] + [(t, False) for t in texts if t != right_t]
    O = with_o(T0)
    inside = area(T0['A'], T0['B'], O) + area(T0['B'], T0['C'], O) + area(T0['C'], T0['A'], O) - area(T0['A'], T0['B'], T0['C'])
    assert (abs(inside) < 1e-6) == (mx <= 90)
    stem = rf'如圖，$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$，它的外心在哪裡？'
    kind = {'內部': '銳角三角形', '外部': '鈍角三角形', '斜邊的中點': '直角三角形'}[truth]
    item = with_figure(statement(stem, opts, rf'$\angle C=180^\circ-{a}^\circ-{b}^\circ={c}^\circ$，最大角是 ${mx}^\circ$，是{kind}，外心在{truth}。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', a), ('ang', 'A', 'B', 'C', b)], ('opos',), truth, tag='a_pos')
    return hw(item, rf'$\triangle ABC$ 中 $\angle A={a}^\circ$、$\angle B={b}^\circ$。判斷它的外心在三角形的內部、外部，還是邊上，並說明理由。', truth,
              rf'$\angle C={c}^\circ$，最大角 ${mx}^\circ$，{kind}的外心在{truth}。', 1)


def _acute_fig(A, b, show_angle_A=True, ask_o='?', o_label=None, extra=None):
    T0 = tri_angles(A, b)
    f = F(T0, PEACH)
    O = with_o(T0)
    f.add('O', O, at=(0, 1))
    f.seg('O', 'B')
    f.seg('O', 'C')
    f.dot('O')
    if show_angle_A:
        f.arc('A', 'B', 'C', show_angle_A if isinstance(show_angle_A, str) else f'{A}°', r=20)
    if ask_o:
        f.arc('O', 'B', 'C', ask_o, r=16)
    if extra:
        extra(f, T0, O)
    return f, T0, O


def a_boc(A, b):
    """銳角 △ABC，外心 O，由 ∠A 求 ∠BOC。"""
    f, T0, O = _acute_fig(A, b)
    close(ang(O, T0['B'], T0['C']), 2 * A)
    stem = rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle A={A}^\circ$，$\angle BOC$ 是幾度？'
    item = with_figure(value(stem, 2 * A, dpick(2 * A, [A, R(A, 2), 180 - A, 180 - 2 * A, 90 + R(A, 2)]),
                             rf'$\angle BOC$ 是圓心角、$\angle A$ 是圓周角，都對 ${ARC("BC")}$：$\angle BOC=2\angle A={2 * A}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isO', 'O'), ('kind', 'acute')], ('ang', 'B', 'O', 'C'), 2 * A)
    return hw(item, rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle A={A}^\circ$，求 $\angle BOC$。', rf'${2 * A}^\circ$',
              rf'以 $O$ 為圓心作外接圓，$\angle BOC={ARC("BC")}$，$\angle A=\frac{{1}}{{2}}{ARC("BC")}$，$\angle BOC=2\times{A}^\circ={2 * A}^\circ$。', 2)


def a_inv(A, b):
    """銳角 △ABC，外心 O，由 ∠BOC 求 ∠A。"""
    f, T0, O = _acute_fig(A, b, show_angle_A='?', ask_o=f'{2 * A}°')
    stem = rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle BOC={2 * A}^\circ$，$\angle A$ 是幾度？'
    item = with_figure(value(stem, A, dpick(A, [2 * A, 180 - 2 * A, 90 - A, 180 - A, 360 - 4 * A]),
                       rf'圓周角是同弧圓心角的一半：$\angle A=\frac{{1}}{{2}}\times{2 * A}^\circ={A}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'O', 'C', 2 * A), ('isO', 'O'), ('kind', 'acute')], ('ang', 'B', 'A', 'C'), A)
    return hw(item, rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle BOC={2 * A}^\circ$，求 $\angle A$。', rf'${A}^\circ$', rf'$\angle A=\frac{{1}}{{2}}\angle BOC={A}^\circ$。', 1)


def a_iso(k, A=None, b=None):
    """O 是外心，∠OAB＝k，求 ∠AOB（△OAB 等腰）。"""
    C = 90 - k  # ∠AOB＝2∠C＝180－2k
    a_ = A or 62
    b_ = 180 - a_ - C
    T0 = tri_angles(a_, b_)
    f = F(T0, PEACH)
    O = with_o(T0)
    f.add('O', O, at=(0.3, -1))
    for n in 'AB':
        f.seg('O', n)
    f.dot('O')
    f.arc('B', 'O', 'A', f'{k}°', r=22)
    f.arc('O', 'A', 'B', '?', r=16)
    close(ang(T0['B'], O, T0['A']), k)
    ans = 180 - 2 * k
    close(ang(O, T0['A'], T0['B']), ans)
    stem = rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle ABO={k}^\circ$，$\angle AOB$ 是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [180 - k, 2 * k, 90 - k, 90 + k, 180 - 3 * k]),
                       rf'$\overline{{OA}}=\overline{{OB}}$（外心到頂點等距），$\angle BAO=\angle ABO={k}^\circ$，$\angle AOB=180^\circ-2\times{k}^\circ={ans}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'A', 'B', 'O', k), ('isO', 'O'), ('kind', 'acute')], ('ang', 'A', 'O', 'B'), ans)
    return hw(item, rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle ABO={k}^\circ$，求 $\angle AOB$。', rf'${ans}^\circ$',
              rf'$\overline{{OA}}=\overline{{OB}}$，$\triangle OAB$ 是等腰三角形，$\angle BAO={k}^\circ$，$\angle AOB={ans}^\circ$。', 2)


def a_obc(A, b):
    """O 是銳角 △ABC 的外心，由 ∠A 求 ∠OBC。"""
    f, T0, O = _acute_fig(A, b, ask_o=None)
    f.arc('B', 'C', 'O', '?', r=24)
    ans = 90 - A
    close(ang(T0['B'], T0['C'], O), ans)
    stem = rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle A={A}^\circ$，$\angle OBC$ 是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [A, 2 * A, 180 - 2 * A, R(A, 2), 90 + A]),
                       rf'$\angle BOC=2\angle A={2 * A}^\circ$；$\overline{{OB}}=\overline{{OC}}$，$\angle OBC=(180^\circ-{2 * A}^\circ)\div2={ans}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isO', 'O'), ('kind', 'acute')], ('ang', 'O', 'B', 'C'), ans)
    return hw(item, rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle A={A}^\circ$，求 $\angle OBC$。', rf'${ans}^\circ$',
              rf'$\angle BOC={2 * A}^\circ$，$\triangle OBC$ 是等腰三角形，$\angle OBC=(180^\circ-{2 * A}^\circ)\div2={ans}^\circ$。', 2)


def a_acb(aoc, k):
    """隨堂 (2)(3) 型：∠AOC、∠ABO 已知，求 ∠ACB＝½∠AOB。"""
    B_ = R(aoc, 2)
    C_ = 90 - k
    A_d = 180 - B_ - C_
    assert 0 < A_d < 90 and B_ < 90 and C_ < 90
    T0 = tri_angles(float(A_d), float(B_))
    f = F(T0, BLUE)
    O = with_o(T0)
    f.add('O', O, at=(0, -1))
    for n in 'ABC':
        f.seg('O', n, dash=(n == 'B'))
    f.dot('O')
    f.arc('O', 'A', 'C', f'{aoc}°', r=16)
    f.arc('B', 'O', 'A', f'{k}°', r=24)
    f.arc('C', 'A', 'B', '?', r=22)
    close(ang(T0['C'], T0['A'], T0['B']), C_)
    stem = rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle AOC={aoc}^\circ$、$\angle ABO={k}^\circ$，$\angle ACB$ 是幾度？'
    item = with_figure(value(stem, C_, dpick(C_, [180 - 2 * k, k, B_, 2 * k, 180 - aoc]),
                       rf'$\overline{{OA}}=\overline{{OB}}$，$\angle AOB=180^\circ-2\times{k}^\circ={180 - 2 * k}^\circ$；$\angle ACB=\frac{{1}}{{2}}\angle AOB={C_}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'A', 'O', 'C', aoc), ('ang', 'A', 'B', 'O', k), ('isO', 'O'), ('kind', 'acute')], ('ang', 'A', 'C', 'B'), C_)
    return hw(item, rf'如圖，$O$ 是銳角 $\triangle ABC$ 的外心，$\angle AOC={aoc}^\circ$、$\angle ABO={k}^\circ$。求 $\angle ABC$、$\angle AOB$、$\angle ACB$。',
              rf'$\angle ABC={B_}^\circ$、$\angle AOB={180 - 2 * k}^\circ$、$\angle ACB={C_}^\circ$',
              rf'$\angle ABC=\frac{{1}}{{2}}\angle AOC={B_}^\circ$；$\overline{{OA}}=\overline{{OB}}$，$\angle AOB={180 - 2 * k}^\circ$；$\angle ACB=\frac{{1}}{{2}}\angle AOB={C_}^\circ$。', 3)


def a_aob(A, B):
    """由 ∠A、∠B 求 ∠AOB（＝2∠C）。"""
    C_ = 180 - A - B
    assert max(A, B, C_) < 90
    T0 = tri_angles(A, B)
    f = F(T0, PEACH)
    O = with_o(T0)
    f.add('O', O, at=(0.2, -1))
    f.seg('O', 'A')
    f.seg('O', 'B')
    f.dot('O')
    f.arc('A', 'B', 'C', f'{A}°', r=20)
    f.arc('B', 'C', 'A', f'{B}°', r=20)
    f.arc('O', 'A', 'B', '?', r=16)
    close(ang(O, T0['A'], T0['B']), 2 * C_)
    stem = rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\angle A={A}^\circ$、$\angle B={B}^\circ$，$\angle AOB$ 是幾度？'
    item = with_figure(value(stem, 2 * C_, dpick(2 * C_, [C_, 2 * A, 2 * B, 180 - C_, A + B]),
                       rf'$\angle C=180^\circ-{A}^\circ-{B}^\circ={C_}^\circ$；$\angle AOB$ 和 $\angle C$ 對同一段 ${ARC("AB")}$，$\angle AOB=2\angle C={2 * C_}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('ang', 'A', 'B', 'C', B), ('isO', 'O')], ('ang', 'A', 'O', 'B'), 2 * C_)
    return hw(item, rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\angle A={A}^\circ$、$\angle B={B}^\circ$，求 $\angle AOB$。', rf'${2 * C_}^\circ$',
              rf'$\angle C={C_}^\circ$，$\angle AOB=2\angle C={2 * C_}^\circ$。', 2)


def a_diam(r_):
    """外心到頂點的距離與外接圓直徑。"""
    T0 = tri_angles(66, 52)
    f = F(T0, PEACH)
    O = with_o(T0)
    k = r_ / dist(O, T0['A'])
    T1 = {n: pt(q.x * k, q.y * k) for n, q in T0.items()}
    f = F(T1, PEACH)
    O1 = with_o(T1)
    f.add('O', O1, at=(0.5, -1))
    f.circle('O', dist(O1, T1['A']))
    f.seg('O', 'A')
    f.f.side(f.p['O'], f.p['A'], str(r_))
    f.dot('O')
    stem = rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\overline{{OA}}={r_}$。$\triangle ABC$ 外接圓的直徑是多少？'
    item = with_figure(value(stem, 2 * r_, pick(2 * r_, [r_, R(r_, 2), 3 * r_, r_ + 2]), rf'外接圓以 $O$ 為圓心、$\overline{{OA}}$ 為半徑，直徑＝$2\times{r_}={2 * r_}$。'), f.svg())
    rec(f.p, [('isO', 'O'), ('len', 'O', 'A', r_)], ('2R',), 2 * r_)
    return hw(item, rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\overline{{OA}}={r_}$。求 $\overline{{OC}}$ 與外接圓的直徑。', rf'$\overline{{OC}}={r_}$，直徑 ${2 * r_}$',
              rf'外心到三頂點等距，$\overline{{OC}}={r_}$；直徑＝$2\times{r_}={2 * r_}$。', 1)


# ═════════════════ 3-2(2) 鈍角、直角、等腰 ═════════════════
def _obtuse_fig(A, b, ask='?', a_lab=None, o_lab=None):
    T0 = tri_angles(A, b)
    f = F(T0, PEACH)
    O = with_o(T0)
    f.add('O', O, at=(0, -1))
    f.seg('O', 'B', dash=True)
    f.seg('O', 'C', dash=True)
    f.dot('O')
    f.arc('A', 'B', 'C', a_lab or f'{A}°', r=18)
    f.arc('O', 'B', 'C', o_lab or ask, r=16)
    return f, T0, O


def b_obtuse(A, b):
    f, T0, O = _obtuse_fig(A, b)
    ans = 360 - 2 * A
    close(ang(O, T0['B'], T0['C']), ans)
    stem = rf'如圖，$O$ 是鈍角 $\triangle ABC$ 的外心，$\angle BAC={A}^\circ$，$\angle BOC$ 是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [2 * A, 180 - A, A, 2 * (180 - A) + 20, 180 - R(A, 2)]),
                       rf'$\angle BAC$ 對不含 $A$ 的優弧：優弧＝$2\times{A}^\circ={2 * A}^\circ$；$\angle BOC$ 對劣弧＝$360^\circ-{2 * A}^\circ={ans}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isO', 'O')], ('ang', 'B', 'O', 'C'), ans)
    return hw(item, rf'如圖，$O$ 是鈍角 $\triangle ABC$ 的外心，$\angle BAC={A}^\circ$，求 $\angle BOC$。', rf'${ans}^\circ$',
              rf'作外接圓，$\angle BAC=\frac{{1}}{{2}}$（優弧 $BC$），優弧＝${2 * A}^\circ$；$\angle BOC=360^\circ-{2 * A}^\circ={ans}^\circ$。', 2)


def b_obt_inv(A, b):
    m = 360 - 2 * A
    f, T0, O = _obtuse_fig(A, b, a_lab='?', o_lab=f'{m}°')
    stem = rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\angle BAC$ 是鈍角，$\angle BOC={m}^\circ$，$\angle BAC$ 是幾度？'
    item = with_figure(value(stem, A, dpick(A, [R(m, 2), 180 - R(m, 2) + 10, 360 - m, 180 - m]),
                       rf'$\angle BAC$ 是鈍角，對的是優弧：$\angle BAC=\frac{{1}}{{2}}(360^\circ-{m}^\circ)={A}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'O', 'C', m), ('isO', 'O'), ('obtuse', 'A')], ('ang', 'B', 'A', 'C'), A)
    return hw(item, rf'如圖，$O$ 是 $\triangle ABC$ 的外心，$\angle BAC$ 是鈍角，$\angle BOC={m}^\circ$，求 $\angle BAC$。', rf'${A}^\circ$', rf'$\angle BAC=\frac{{1}}{{2}}(360^\circ-{m}^\circ)={A}^\circ$。', 2)


def b_two(m):
    """∠BOC＝m，∠BAC 的所有可能。"""
    a1, a2 = R(m, 2), 180 - R(m, 2)
    from circlefig import CFig as _C  # noqa: F401
    f = CFig()
    Oc = pt(0, 0)
    rr = 5
    Bp = P('B', rr * cos(radians(270 - m / 2)), rr * sin(radians(270 - m / 2)))
    Cp = P('C', rr * cos(radians(270 + m / 2)), rr * sin(radians(270 + m / 2)))
    f.circle(Oc, rr)
    f.pt('O', 0, 0, True, (0, 1))
    pB = f.pt('B', Bp.x, Bp.y)
    pC = f.pt('C', Cp.x, Cp.y)
    O = f.points[-3] if False else P('', 0, 0)
    f.seg(O, pB)
    f.seg(O, pC)
    f.seg(pB, pC)
    f.arc(O, pB, pC, f'{m}°', r=18)
    f.dot(O, 0.12)
    close(ang(O, Bp, Cp), m)
    stem = rf'$O$ 是 $\triangle ABC$ 的外心，$\angle BOC={m}^\circ$（圖中沒有畫出 $A$）。$\angle BAC$ 可能是幾度？'
    o = [(rf'${a1}^\circ$ 或 ${a2}^\circ$', True), (rf'只有 ${a1}^\circ$', False), (rf'只有 ${a2}^\circ$', False), (rf'${m}^\circ$ 或 ${360 - m}^\circ$', False)]
    item = with_figure(statement(stem, o, rf'$A$ 在優弧上時 $\angle BAC=\frac{{1}}{{2}}\times{m}^\circ={a1}^\circ$；$A$ 在劣弧上時 $\angle BAC=\frac{{1}}{{2}}(360^\circ-{m}^\circ)={a2}^\circ$。'), f.svg())
    rec({'O': P('', 0, 0), 'B': Bp, 'C': Cp}, [('ang', 'B', 'O', 'C', m), ('concyc', 'O', 'B', 'C')], ('twoA',), (a1, a2))
    return hw(item, rf'$O$ 是 $\triangle ABC$ 的外心，$\angle BOC={m}^\circ$。求 $\angle BAC$ 的度數（考慮 $\angle BAC$ 是銳角或鈍角）。', rf'${a1}^\circ$ 或 ${a2}^\circ$',
              rf'銳角：$\frac{{1}}{{2}}\times{m}^\circ={a1}^\circ$；鈍角：$\frac{{1}}{{2}}(360^\circ-{m}^\circ)={a2}^\circ$。', 2)


def _right(a, b, Cname='C'):
    """直角在 C（右下），A 左、B 上；CA＝b（水平）、CB＝a（鉛直）。"""
    return {'A': pt(0, 0), 'C': pt(b, 0), 'B': pt(b, a)}


def b_right(a, b):
    c = sqrt(a * a + b * b)
    assert c.is_integer
    Rr = c / 2
    T0 = _right(a, b)
    f = F(T0, PEACH)
    f.right('C', 'A', 'B')
    f.side('C', 'A', str(b))
    f.side('B', 'C', str(a))
    f.circle(mid(T0['A'], T0['B']), float(Rr))
    close(dist(with_o(T0), T0['A']), Rr)
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$\overline{{AC}}={b}$、$\overline{{BC}}={a}$，外接圓的半徑是多少？'
    item = with_figure(value(stem, Rr, pick(Rr, [c, R(a + b, 2), R(a * b, 2) / c, a, b, c + 1]),
                       rf'$\overline{{AB}}=\sqrt{{{a}^2+{b}^2}}={c}$；直角三角形的外心是斜邊中點，半徑＝$\frac{{1}}{{2}}\times{c}={tex(Rr)}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'C', b), ('len', 'B', 'C', a)], ('R',), Rr)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$\overline{{AC}}={b}$、$\overline{{BC}}={a}$，求外接圓半徑。', f'${tex(Rr)}$',
              rf'$\overline{{AB}}={c}$，外心是斜邊中點，半徑＝${tex(Rr)}$。', 1)


def b_leg(Rr, a):
    """直角三角形外接圓半徑 Rr、一股 a，求另一股。"""
    c = 2 * Rr
    b = sqrt(c * c - a * a)
    assert b.is_integer
    T0 = _right(a, int(b))
    f = F(T0, PEACH)
    f.right('C', 'A', 'B')
    f.side('B', 'C', str(a))
    f.side('C', 'A', '?')
    M = f.add('O', mid(T0['A'], T0['B']), at=(-0.5, 1))
    f.circle('O', float(Rr))
    f.dot('O')
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，外接圓半徑是 ${Rr}$，$\overline{{BC}}={a}$，$\overline{{AC}}$ 是多少？'
    item = with_figure(value(stem, b, pick(b, [sqrt(Rr * Rr - a * a) if Rr > a else Rr + a, c - a, Rr, 2 * Rr + a]),
                       rf'斜邊是外接圓的直徑：$\overline{{AB}}=2\times{Rr}={c}$，$\overline{{AC}}=\sqrt{{{c}^2-{a}^2}}={b}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('R', Rr), ('len', 'B', 'C', a), ('isO', 'O')], ('len', 'A', 'C'), b)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，外接圓半徑 ${Rr}$，$\overline{{BC}}={a}$。求 $\overline{{AC}}$ 與 $\triangle ABC$ 的面積。',
              rf'$\overline{{AC}}={b}$，面積 ${a * b / 2}$', rf'$\overline{{AB}}={c}$，$\overline{{AC}}=\sqrt{{{c}^2-{a}^2}}={b}$，面積＝$\frac{{1}}{{2}}\times{a}\times{b}={a * b / 2}$。', 2)


def b_ocbc(k):
    """隨堂型：∠C＝90°，O 是外心，OC＝BC＝k，求面積。"""
    ac = k * sqrt(3)
    ar = k * ac / 2
    T0 = {'B': pt(0, 0), 'C': pt(k, 0), 'A': pt(k, float(ac))}
    f = F(T0, BLUE)
    f.right('C', 'B', 'A')
    O = f.add('O', mid(T0['A'], T0['B']), at=(-1, 0.3))
    f.seg('O', 'C')
    f.dot('O')
    f.side('B', 'C', str(k))
    f.f.side(f.p['O'], f.p['C'], str(k))
    close(dist(with_o(T0), T0['C']), k)
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\overline{{OC}}=\overline{{BC}}={k}$，$\triangle ABC$ 的面積是多少？'
    item = with_figure(value(stem, ar, pick(ar, [k * k * sqrt(3), k * k, k * k * sqrt(5) / 2, k * k * sqrt(3) / 4]),
                       rf'$\overline{{AB}}=2\overline{{OC}}={2 * k}$，$\overline{{AC}}=\sqrt{{{2 * k}^2-{k}^2}}={tex(ac)}$，面積＝$\frac{{1}}{{2}}\times{k}\times{tex(ac)}={tex(ar)}$。'), f.svg())
    item['options'] = [(o[0], o[1], True) for o in item['options']]
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('isO', 'O'), ('len', 'O', 'C', k), ('len', 'B', 'C', k)], ('area', 'A', 'B', 'C'), ar)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\overline{{OC}}=\overline{{BC}}={k}$，求 $\triangle ABC$ 的面積。', f'${tex(ar)}$',
              rf'$\overline{{OA}}=\overline{{OB}}=\overline{{OC}}={k}$，$\overline{{AB}}={2 * k}$，$\overline{{AC}}={tex(ac)}$，面積＝${tex(ar)}$。', 2)


def _iso(leg, base, k=1.0):
    h = (leg * leg - base * base / 4) ** 0.5
    return {'A': pt(0, h * k), 'B': pt(-base / 2 * k, 0), 'C': pt(base / 2 * k, 0), 'D': pt(0, 0)}


def iso_R(leg, base):
    h = sqrt(leg * leg - R(base, 2) ** 2)
    return simplify(R(leg * leg) / (2 * h)), h


def b_isoR(leg, base):
    Rr, h = iso_R(leg, base)
    assert h.is_integer
    T0 = _iso(leg, base)
    f = F(T0, BLUE, names='ABC')
    O = with_o({k: T0[k] for k in 'ABC'})
    close(dist(O, T0['A']), Rr)
    f.add('O', O, at=(0.8, 0) if O.y > 0 else (0, -1))
    f.add('D', T0['D'], at=(0.6, -1))
    f.seg('A', 'D', dash=True)
    f.seg('O', 'B', dash=True)
    f.seg('O', 'C', dash=True)
    f.right('D', 'C', 'A')
    f.dot('O')
    f.side('A', 'B', str(leg))
    if O.y > 0:
        f.dim('B', 'C', str(base), 'A')
    else:
        f.side('B', 'C', str(base), away='A', t=0.25)
    acute = O.y > 0
    stem = rf'如圖，$O$ 是等腰 $\triangle ABC$ 的外心，$\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，外接圓的半徑是多少？'
    eq = rf'r^2=({h}-r)^2+{R(base, 2)}^2' if acute else rf'r^2=(r-{h})^2+{R(base, 2)}^2'
    item = with_figure(value(stem, Rr, pick(Rr, [h, R(leg, 2), R(base, 2), Rr + 1, h / 2 + 1, sqrt(h * h + R(base, 2) ** 2) / 2]),
                       rf'$\overline{{BD}}={R(base, 2)}$，$\overline{{AD}}=\sqrt{{{leg}^2-{R(base, 2)}^2}}={h}$。設半徑 $r$，在直角 $\triangle OBD$ 中 ${eq}$，$r={tex(Rr)}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', leg), ('len', 'A', 'C', leg), ('len', 'B', 'C', base), ('isO', 'O'), ('mid', 'D', 'B', 'C')], ('R',), Rr)
    return hw(item, rf'如圖，$O$ 是等腰 $\triangle ABC$ 的外心，$\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，求外接圓半徑。', f'${tex(Rr)}$',
              rf'$\overline{{AD}}={h}$，設 $\overline{{OB}}=r$，${eq}$，$r={tex(Rr)}$。', 3)


def b_median_right(c):
    """∠C＝90°，斜邊 AB＝c，O 是外心，OC＝？"""
    a, b = {10: (6, 8), 26: (10, 24), 20: (12, 16), 34: (16, 30), 30: (18, 24), 50: (14, 48), 13: (5, 12), 25: (7, 24), 40: (24, 32), 58: (40, 42), 74: (24, 70), 82: (18, 80), 39: (15, 36), 68: (32, 60)}[c]
    T0 = _right(a, b)
    f = F(T0, PEACH)
    f.right('C', 'A', 'B')
    f.add('O', mid(T0['A'], T0['B']), at=(-0.3, 1))
    f.seg('O', 'C')
    f.dot('O')
    f.dim('A', 'B', str(c), 'C')
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\overline{{AB}}={c}$，$\overline{{OC}}$ 是多少？'
    item = with_figure(value(stem, R(c, 2), pick(R(c, 2), [c, R(c, 3), R(c, 4), a, b]), rf'直角三角形的外心是斜邊中點，$\overline{{OC}}=\overline{{OA}}=\frac{{1}}{{2}}\times{c}={tex(R(c, 2))}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('isO', 'O'), ('len', 'A', 'B', c)], ('len', 'O', 'C'), R(c, 2))
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\overline{{AB}}={c}$，求 $\overline{{OC}}$。', f'${tex(R(c, 2))}$', rf'外心是斜邊中點，到三頂點等距，$\overline{{OC}}=\frac{{1}}{{2}}\overline{{AB}}$。', 1)


def b_right_angle(A, kind='BOC'):
    """直角 △ABC（∠C＝90°），O 是外心，∠A 已知，求 ∠BOC（＝2∠A）。"""
    b = 6
    a = b * __import__('math').tan(radians(A))
    T0 = _right(a, b)
    f = F(T0, PEACH)
    f.right('C', 'A', 'B')
    O = f.add('O', mid(T0['A'], T0['B']), at=(-0.6, 1))
    f.seg('O', 'C')
    f.dot('O')
    f.arc('A', 'C', 'B', f'{A}°', r=24)
    f.arc('O', 'B', 'C', '?', r=16)
    close(ang(O, T0['B'], T0['C']), 2 * A)
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\angle A={A}^\circ$，$\angle BOC$ 是幾度？'
    item = with_figure(value(stem, 2 * A, dpick(2 * A, [A, 90 - A, 180 - 2 * A, 180 - A]),
                       rf'$O$ 是斜邊中點，$\overline{{OA}}=\overline{{OC}}$，$\angle OCA=\angle A={A}^\circ$；$\angle BOC$ 是 $\triangle AOC$ 的外角＝${A}^\circ+{A}^\circ={2 * A}^\circ$（也可以用圓心角＝2 倍圓周角）。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('isO', 'O'), ('ang', 'B', 'A', 'C', A)], ('ang', 'B', 'O', 'C'), 2 * A)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心，$\angle A={A}^\circ$，求 $\angle BOC$。', rf'${2 * A}^\circ$',
              rf'$\overline{{OA}}=\overline{{OC}}$，$\angle OCA={A}^\circ$，$\angle BOC=2\times{A}^\circ={2 * A}^\circ$。', 2)


# ═════════════════ 3-2(3) 內心 ═════════════════
def _in_fig(A, b, show='?', fill=YELLOW):
    T0 = tri_angles(A, b)
    f = F(T0, fill)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    f.add('I', I, at=(0, 1))
    f.seg('I', 'B')
    f.seg('I', 'C')
    f.dot('I')
    return f, T0, I


def c_def(kind):
    T0 = tri_angles(62, 70)
    f = F(T0, YELLOW)
    if kind != 'park':
        I, rr = incenter(T0['A'], T0['B'], T0['C'])
        f.add('I', I, at=(0.3, 1))
        if kind != 'circle':  # 問圓和三邊關係的題目不畫圓（圖會直接給出答案）
            f.circle(I, rr)
        f.dot('I')
    if kind == 'lines':
        stem = r'如圖，$I$ 是 $\triangle ABC$ 的內心。$I$ 是哪三條線的交點？'
        o = [('三內角的角平分線', True), ('三邊的中垂線', False), ('三條中線', False), ('三邊上的高', False)]
        exp, ans = '內心是三內角平分線的交點（課本 p.155）；中垂線的交點是外心。', '三內角的角平分線'
    elif kind == 'dist':
        stem = r'如圖，$I$ 是 $\triangle ABC$ 的內心。下列哪一個一定成立？'
        o = [(r'$I$ 到三邊的距離相等', True), (r'$\overline{IA}=\overline{IB}=\overline{IC}$', False), (r'$I$ 是 $\overline{BC}$ 上的高的中點', False), (r'$\overline{AI}$ 垂直 $\overline{BC}$', False)]
        exp, ans = '內心在角平分線上，到角的兩邊等距，所以到三邊等距（內切圓的半徑）。到三頂點等距的是外心。', '$I$ 到三邊的距離相等'
    elif kind == 'circle':
        stem = r'如圖，$I$ 是 $\triangle ABC$ 的內心。以 $I$ 為圓心、$I$ 到 $\overline{BC}$ 的距離為半徑畫圓，這個圓和三角形的三邊有什麼關係？'
        o = [('和三邊都相切', True), ('通過三個頂點', False), ('和每一邊都交於兩點', False), ('通過三邊的中點', False)]
        exp, ans = '內心到三邊等距，這個距離就是半徑，所以圓和三邊各只碰一點（相切），叫內切圓。通過三頂點的是外接圓。', '和三邊都相切（內切圓）'
    else:
        stem = r'一座三角形公園要蓋一個噴水池，和三條邊界道路的距離都相等。噴水池應該蓋在三角形的哪一點？'
        o = [('內心（角平分線的交點）', True), ('外心（中垂線的交點）', False), ('最長邊的中點', False), ('最大角的頂點', False)]
        exp, ans = '到三邊等距的點在三條角平分線上，是內心（課本 p.154 引例）。外心是到三個頂點等距。', '內心'
    item = with_figure(statement(stem, o, exp), f.svg())
    rec(f.p, [('isI', 'I')] if 'I' in f.p else [], tag='c_def:' + kind)
    return hw(item, stem.replace('下列哪一個一定成立？', '寫出內心到什麼等距，並說明理由。'), ans, exp, 1)


def c_dist(d):
    T0 = tri_angles(58, 64)
    T0 = scaled(T0, d / incenter(T0['A'], T0['B'], T0['C'])[1])
    f = F(T0, YELLOW)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    f.add('I', I, at=(-0.6, 1))
    Pp = f.add('P', foot(I, T0['A'], T0['B']), label=False)
    Qp = f.add('Q', foot(I, T0['B'], T0['C']), label=False)
    f.seg('I', 'P')
    f.seg('I', 'Q', dash=True)
    f.right('P', 'A', 'I')
    f.right('Q', 'C', 'I')
    f.f.side(f.p['I'], f.p['P'], str(d))
    f.f.side(f.p['I'], f.p['Q'], '?')
    f.dot('I')
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$I$ 到 $\overline{{AB}}$ 的距離是 ${d}$，$I$ 到 $\overline{{BC}}$ 的距離是多少？'
    item = with_figure(value(stem, d, pick(d, [2 * d, R(d, 2), d + 1, d + 2]), rf'內心到三邊等距（都是內切圓半徑），所以是 ${d}$。'), f.svg())
    rec(f.p, [('isI', 'I'), ('dist', 'I', 'A', 'B', d)], ('dist', 'I', 'B', 'C'), d)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$I$ 到 $\overline{{AB}}$ 的距離是 ${d}$。求 $I$ 到 $\overline{{BC}}$、$\overline{{AC}}$ 的距離，並說明理由。', f'都是 ${d}$',
              '內心在角平分線上，角平分線上的點到角的兩邊等距，所以到三邊都等距。', 1)


def c_cmp(kind):
    T0 = tri_angles(118, 34)
    f = F(T0, YELLOW)
    if kind == 'obt':
        stem = r'鈍角 $\triangle ABC$ 中 $\angle A=118^\circ$。它的外心 $O$、內心 $I$ 在哪裡？'
        o = [(r'$O$ 在外部，$I$ 在內部', True), (r'$O$、$I$ 都在外部', False), (r'$O$ 在內部，$I$ 在外部', False), (r'$O$、$I$ 都在內部', False)]
        exp = '鈍角三角形的外心在外部；內心一定在內部。'
        f.arc('A', 'B', 'C', '118°', r=18)
    else:
        stem = '下列關於三角形外心與內心的敘述，哪一個正確？'
        o = [('內心一定在三角形內部', True), ('外心一定在三角形內部', False), ('內心到三頂點等距離', False), ('外心到三邊等距離', False)]
        exp = '內心到三邊等距、一定在內部；外心到三頂點等距，鈍角三角形的外心在外部。'
    item = statement(stem, o, exp)
    if kind == 'obt':
        item = with_figure(item, f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', 118)] if kind == 'obt' else [], tag='c_cmp:' + kind)
    return hw(item, stem.replace('它的外心 $O$、內心 $I$ 在哪裡？', '判斷它的外心、內心各在三角形的內部或外部，並說明理由。').replace('下列關於三角形外心與內心的敘述，哪一個正確？', '比較三角形的外心與內心：各到什麼等距？各可能在三角形的哪裡？'),
              '外心在外部、內心在內部' if kind == 'obt' else '外心到三頂點等距，可能在內部、外部或斜邊中點；內心到三邊等距，一定在內部', exp, 1)


def c_bic(A, b):
    f, T0, I = _in_fig(A, b)
    f.arc('A', 'B', 'C', f'{A}°', r=20)
    f.arc('I', 'B', 'C', '?', r=16)
    ans = 180 - R(180 - A, 2)
    close(ang(I, T0['B'], T0['C']), ans)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle A={A}^\circ$，$\angle BIC$ 是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [2 * A, 180 - A, R(180 - A, 2), 180 - 2 * A + 40, 90 - R(A, 2)]),
                       rf'$\angle IBC+\angle ICB=\frac{{1}}{{2}}(180^\circ-{A}^\circ)={R(180 - A, 2)}^\circ$，$\angle BIC=180^\circ-{R(180 - A, 2)}^\circ={ans}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isI', 'I')], ('ang', 'B', 'I', 'C'), ans)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle A={A}^\circ$，求 $\angle BIC$。', rf'${ans}^\circ$',
              rf'$BI$、$CI$ 平分 $\angle ABC$、$\angle ACB$，$\angle IBC+\angle ICB=\frac{{1}}{{2}}(180^\circ-{A}^\circ)$，$\angle BIC={ans}^\circ$。', 2)


def c_inv(A, b):
    m = 180 - R(180 - A, 2)
    f, T0, I = _in_fig(A, b)
    f.arc('A', 'B', 'C', '?', r=20)
    f.arc('I', 'B', 'C', f'{m}°', r=16)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle BIC={m}^\circ$，$\angle BAC$ 是幾度？'
    item = with_figure(value(stem, A, dpick(A, [R(m, 2), 180 - m, 2 * (180 - m) + 10, m - 90, 360 - 2 * m + 30]),
                       rf'$\angle IBC+\angle ICB=180^\circ-{m}^\circ={180 - m}^\circ$，$\angle ABC+\angle ACB={2 * (180 - m)}^\circ$，$\angle BAC=180^\circ-{2 * (180 - m)}^\circ={A}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'I', 'C', m), ('isI', 'I')], ('ang', 'B', 'A', 'C'), A)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle BIC={m}^\circ$，求 $\angle BAC$。', rf'${A}^\circ$',
              rf'$\angle IBC+\angle ICB={180 - m}^\circ$，兩倍是 $\angle ABC+\angle ACB={2 * (180 - m)}^\circ$，$\angle BAC={A}^\circ$。', 2)


def c_half(B, C):
    """∠IBC＝x、∠ICB＝y，求 ∠A。"""
    x, y = R(B, 2), R(C, 2)
    A = 180 - B - C
    f, T0, I = _in_fig(A, B)
    f.arc('B', 'C', 'I', f'{lab(x)}°', r=28)
    f.arc('C', 'I', 'B', f'{lab(y)}°', r=28)
    f.arc('A', 'B', 'C', '?', r=20)
    close(ang(T0['B'], T0['C'], I), x)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle IBC={tex(x)}^\circ$、$\angle ICB={tex(y)}^\circ$，$\angle A$ 是幾度？'
    item = with_figure(value(stem, A, dpick(A, [180 - x - y, 90 - x - y + 90 - 20, x + y, 2 * (x + y), 180 - 2 * x]),
                       rf'角平分線：$\angle ABC=2\times{tex(x)}^\circ={B}^\circ$、$\angle ACB={C}^\circ$，$\angle A=180^\circ-{B}^\circ-{C}^\circ={A}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'I', 'B', 'C', x), ('ang', 'I', 'C', 'B', y), ('isI', 'I')], ('ang', 'B', 'A', 'C'), A)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle IBC={tex(x)}^\circ$、$\angle ICB={tex(y)}^\circ$，求 $\angle A$。', rf'${A}^\circ$',
              rf'$\angle ABC={B}^\circ$、$\angle ACB={C}^\circ$，$\angle A={A}^\circ$。', 2)


def c_par(a, b, c):
    """自我評量 3 型：I 在 DE 上、DE // BC，△ADE 周長＝AB＋AC。"""
    T0 = tri_sides(a, b, c)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    t = (T0['A'].y - I.y) / T0['A'].y
    Dp = pt(T0['A'].x + (T0['B'].x - T0['A'].x) * t, I.y)
    Ep = pt(T0['A'].x + (T0['C'].x - T0['A'].x) * t, I.y)
    f = F(T0, BLUE)
    f.add('D', Dp, at=(-1, 0))
    f.add('E', Ep, at=(1, 0))
    f.add('I', I, at=(0, -1))
    f.seg('D', 'E')
    f.dot('I')
    f.side('A', 'B', str(c))
    f.side('A', 'C', str(b))
    f.side('B', 'C', str(a))
    per = area and (dist(T0['A'], Dp) + dist(Dp, Ep) + dist(Ep, T0['A']))
    close(per, b + c, 1e-6)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$I$ 在 $\overline{{DE}}$ 上且 $\overline{{DE}}\,//\,\overline{{BC}}$。$\overline{{AB}}={c}$、$\overline{{AC}}={b}$、$\overline{{BC}}={a}$，$\triangle ADE$ 的周長是多少？'
    item = with_figure(value(stem, b + c, pick(b + c, [a + b + c, a + b, a + c, R(a + b + c, 2), b + c - a]),
                       rf'$\angle DBI=\angle IBC=\angle DIB$（平行線內錯角），$\overline{{DI}}=\overline{{DB}}$；同理 $\overline{{EI}}=\overline{{EC}}$。周長＝$\overline{{AB}}+\overline{{AC}}={c}+{b}={b + c}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', c), ('len', 'A', 'C', b), ('len', 'B', 'C', a), ('isI', 'I'), ('on', 'D', 'A', 'B'), ('on', 'E', 'A', 'C'), ('col', 'D', 'I', 'E'), ('par', 'D', 'E', 'B', 'C')], ('perim', 'A', 'D', 'E'), b + c)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$I$ 在 $\overline{{DE}}$ 上且 $\overline{{DE}}\,//\,\overline{{BC}}$。$\overline{{AB}}={c}$、$\overline{{AC}}={b}$、$\overline{{BC}}={a}$，求 $\triangle ADE$ 的周長。', f'${b + c}$',
              rf'$BI$ 平分 $\angle B$，又 $DE // BC$，$\angle DIB=\angle IBC=\angle DBI$，$\overline{{DI}}=\overline{{DB}}$；同理 $\overline{{EI}}=\overline{{EC}}$。周長＝$\overline{{AB}}+\overline{{AC}}={b + c}$。', 3)


def c_diff(A, b):
    """∠BOC－∠BIC（銳角三角形）。"""
    T0 = tri_angles(A, b)
    f = F(T0, YELLOW)
    O = with_o(T0)
    I, _ = incenter(T0['A'], T0['B'], T0['C'])
    f.add('O', O, at=(1, -0.3))
    f.add('I', I, at=(-1, 0.3))
    for n in 'BC':
        f.f.seg(f.p['O'], f.p[n], True, 1.4)
        f.seg('I', n)
    f.dot('O')
    f.dot('I')
    f.arc('A', 'B', 'C', f'{A}°', r=20)
    boc, bic = 2 * A, 180 - R(180 - A, 2)
    close(ang(O, T0['B'], T0['C']) - ang(I, T0['B'], T0['C']), boc - bic)
    ans = boc - bic
    stem = rf'如圖，銳角 $\triangle ABC$ 中 $\angle A={A}^\circ$，$O$ 是外心、$I$ 是內心。$\angle BOC-\angle BIC$ 是幾度？'
    item = with_figure(value(stem, ans, pick(ans, [abs(boc - (180 - A)), bic - A, boc - 90, abs(2 * A - (180 - 2 * A))], D, -360, 360),
                       rf'$\angle BOC=2\times{A}^\circ={boc}^\circ$；$\angle BIC=180^\circ-\frac{{1}}{{2}}(180^\circ-{A}^\circ)={bic}^\circ$。相差 ${tex(ans)}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isO', 'O'), ('isI', 'I'), ('kind', 'acute')], ('angdiff', 'B', 'O', 'C', 'B', 'I', 'C'), ans)
    return hw(item, rf'如圖，銳角 $\triangle ABC$ 中 $\angle A={A}^\circ$，$O$ 是外心、$I$ 是內心。求 $\angle BOC$ 與 $\angle BIC$。', rf'$\angle BOC={boc}^\circ$、$\angle BIC={bic}^\circ$',
              rf'外心：圓心角＝2 倍圓周角；內心：$\angle BIC=180^\circ-\frac{{1}}{{2}}(\angle ABC+\angle ACB)$。', 2)


def c_stage(kind):
    """挑錯題型：到三條直線等距的點。"""
    if kind == 'chord':
        stem = '圓形廣場上有三條長度不同的弦 $AB$、$CD$、$EF$，三弦所在的直線兩兩相交、圍成一個三角形。要在這個三角形內部找一點，到三條弦所在直線的距離都相等，下列哪一個做法正確？'
        o = [('延長三弦圍成三角形，取這個三角形的內心', True), ('取圓心，因為圓心到圓上每一點等距', False), ('取三條弦中點連成的三角形的外心', False), ('取最長弦的中點', False)]
        exp = '弦不等長，弦心距也不相等，圓心不行（課本 p.171 挑錯題）。三弦所在的直線圍成三角形，內心到三邊等距。'
        ans = '延長三弦圍成三角形，取內心'
    elif kind == 'lines':
        stem = r'三條直線兩兩相交，圍成 $\triangle MNP$。要在 $\triangle MNP$ 內部找一點，到三條直線的距離都相等，要怎麼找位置？'
        o = [('作兩個內角的角平分線，取交點', True), ('作兩邊的中垂線，取交點', False), ('連兩個頂點到對邊中點，取交點', False), ('取最長邊的中點', False)]
        exp = '到兩條直線等距（又在三角形內部）的點在它們夾角的角平分線上；兩個內角平分線的交點就是內心，到三邊等距。'
        ans = '作兩個內角的角平分線，交點（內心）'
    elif kind == 'road':
        stem = '三條直路圍成一個三角形區域。路燈要裝在區域內，到三條路的距離都相等，要怎麼找位置？'
        o = [('作兩個內角的角平分線，取交點', True), ('作兩邊的中垂線，取交點', False), ('連兩個頂點到對邊中點，取交點', False), ('取最長邊的中點', False)]
        exp = '到兩條路等距的點在它們夾角的角平分線上；作兩個角的角平分線，交點就是內心（課本 p.155）。'
        ans = '作兩個內角的角平分線，交點（內心）'
    else:
        stem = '三戶人家 $A$、$B$、$C$ 不在同一條直線上，要共用一口井，井到三戶的距離都相等，要怎麼找位置？'
        o = [('作 $\\overline{AB}$、$\\overline{BC}$ 的中垂線，取交點', True), ('作 $\\angle A$、$\\angle B$ 的角平分線，取交點', False), ('取三角形的重心', False), ('取 $\\overline{AC}$ 的中點', False)]
        exp = '到兩點等距的點在中垂線上；兩條中垂線的交點是外心，到三頂點等距。'
        ans = '作兩邊的中垂線，交點（外心）'
    rec({}, [], tag='c_stage:' + kind)
    return hw(statement(stem, o, exp), stem.replace('下列哪一個做法正確？', '應該怎麼找？說明理由。').replace('要怎麼找位置？', '要怎麼找位置？說明理由。'), ans, exp, 2)


# ═════════════════ 3-2(4) 內心與面積 ═════════════════
def _in_tri(a, b, c, fill=YELLOW, radii=False, circle=True):
    T0 = tri_sides(a, b, c)
    f = F(T0, fill)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    f.add('I', I, at=(0.3, 1))
    if circle:
        f.circle(I, rr)
    for n in 'ABC':
        f.seg('I', n)
    f.dot('I')
    return f, T0, I, rr


def d_ratio(a, b, c):
    f, T0, I, rr = _in_tri(a, b, c, circle=False)
    f.side('A', 'B', str(c))
    f.side('B', 'C', str(a))
    f.side('C', 'A', str(b))
    close(area(T0['A'], I, T0['B']) / area(T0['B'], I, T0['C']), c / a)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$、$\overline{{CA}}={b}$。$\triangle AIB$ 面積：$\triangle BIC$ 面積：$\triangle CIA$ 面積＝？'
    g = lambda *v: __import__('math').gcd(*v)  # noqa: E731
    k = g(g(a, b), c)
    right_ = f'${c // k}:{a // k}:{b // k}$'
    wrong = [f'${a // k}:{b // k}:{c // k}$', '$1:1:1$', f'${b // k}:{c // k}:{a // k}$']
    o = [(right_, True)] + [(w, False) for w in wrong if w != right_][:3]
    assert len(o) == 4
    item = with_figure(statement(stem, o, rf'三塊的高都是內切圓半徑 $r$，面積比＝底的比＝$\overline{{AB}}:\overline{{BC}}:\overline{{CA}}={c}:{a}:{b}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', c), ('len', 'B', 'C', a), ('len', 'C', 'A', b), ('isI', 'I')], ('ratio3', 'AIB', 'BIC', 'CIA'), (c, a, b), tag='d_ratio')
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$、$\overline{{CA}}={b}$。求 $\triangle AIB$、$\triangle BIC$、$\triangle CIA$ 的面積比，並說明理由。', right_,
              '三塊三角形的高都是內切圓半徑，面積比等於底的比。', 2)


def d_part(a, b, c, S):
    """面積 S，求 △AIB。"""
    f, T0, I, rr = _in_tri(a, b, c, circle=False)
    f.shade(['A', 'I', 'B'], LILAC)
    f.side('A', 'B', str(c))
    f.side('B', 'C', str(a))
    f.side('C', 'A', str(b))
    ans = R(c, a + b + c) * S
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$、$\overline{{CA}}={b}$，$\triangle ABC$ 的面積是 ${S}$。$\triangle AIB$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, 3), R(c, a + b) * S, R(a, a + b + c) * S, R(c, a + b + c) * S * 2]),
                       rf'三塊的面積比＝三邊的比，$\triangle AIB=\frac{{{c}}}{{{c}+{a}+{b}}}\times{S}={tex(ans)}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', c), ('len', 'B', 'C', a), ('len', 'C', 'A', b), ('area', 'A', 'B', 'C', S), ('isI', 'I')], ('area', 'A', 'I', 'B'), ans)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$、$\overline{{CA}}={b}$，$\triangle ABC$ 的面積 ${S}$。求 $\triangle AIB$ 的面積。', f'${tex(ans)}$',
              rf'$\triangle AIB:\triangle ABC=\overline{{AB}}:(\overline{{AB}}+\overline{{BC}}+\overline{{CA}})$，$\triangle AIB=\frac{{{c}}}{{{a + b + c}}}\times{S}={tex(ans)}$。', 2)


def d_right_part(c, a):
    """例 6 隨堂型：∠C＝90°，AB＝c、BC＝a，求 △ABI。"""
    b = int(sqrt(c * c - a * a))
    S = R(a * b, 2)
    ans = R(c, a + b + c) * S
    T0 = {'B': pt(0, 0), 'C': pt(a, 0), 'A': pt(a, b)}
    f = F(T0, BLUE)
    f.right('C', 'B', 'A')
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    f.add('I', I, at=(-1, 0.4))
    for n in 'ABC':
        f.seg('I', n)
    f.dot('I')
    f.shade(['A', 'B', 'I'], LILAC)
    f.side('A', 'B', str(c))
    f.side('B', 'C', str(a))
    close(area(T0['A'], T0['B'], I), ans)
    stem = rf'如圖，$I$ 是直角 $\triangle ABC$ 的內心，$\angle C=90^\circ$，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$，$\triangle ABI$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, 3), S, R(a, a + b + c) * S, R(c, 2)]),
                       rf'$\overline{{AC}}=\sqrt{{{c}^2-{a}^2}}={b}$，$\triangle ABC={tex(S)}$，$\triangle ABI=\frac{{{c}}}{{{c}+{a}+{b}}}\times{tex(S)}={tex(ans)}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'B', c), ('len', 'B', 'C', a), ('isI', 'I')], ('area', 'A', 'B', 'I'), ans)
    return hw(item, rf'如圖，$I$ 是直角 $\triangle ABC$ 的內心，$\angle C=90^\circ$，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$，求 $\triangle ABI$ 的面積。', f'${tex(ans)}$',
              rf'$\overline{{AC}}={b}$，面積 ${tex(S)}$，$\triangle ABI$ 占 $\frac{{{c}}}{{{a + b + c}}}$，是 ${tex(ans)}$。', 2)


def heron(a, b, c):
    s = R(a + b + c, 2)
    return simplify(sqrt(s * (s - a) * (s - b) * (s - c)))


def _r_fig(a, b, c, rlab):
    T0 = tri_sides(a, b, c)
    f = F(T0, YELLOW)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    f.add('I', I, at=(0.3, 1))
    f.circle(I, rr)
    f.add('Q', foot(I, T0['B'], T0['C']), label=False)
    f.seg('I', 'Q')
    f.right('Q', 'C', 'I')
    f.f.side(f.p['I'], f.p['Q'], rlab)
    f.dot('I')
    return f, rr


def d_area(a, b, c):
    """三邊 a、b、c（只給周長與 r），求面積＝½rs。"""
    S = heron(a, b, c)
    s = a + b + c
    r_ = simplify(2 * S / s)
    assert r_.is_rational
    f, rr = _r_fig(a, b, c, f'r={lab(r_)}')
    close(rr, r_)
    ans = S
    stem = rf'如圖，$\triangle ABC$ 的周長是 ${s}$，內切圓半徑是 ${tex(r_)}$，$\triangle ABC$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [r_ * s, R(s, 2), r_ * s / 3, r_ * r_ * s, r_ * s / 4]),
                             rf'面積＝$\frac{{1}}{{2}}rs=\frac{{1}}{{2}}\times{tex(r_)}\times{s}={tex(ans)}$。'), f.svg())
    rec(f.p, [('perim', 'A', 'B', 'C', s), ('r', r_)], ('area', 'A', 'B', 'C'), ans)
    return hw(item, rf'$\triangle ABC$ 的周長是 ${s}$，內切圓半徑是 ${tex(r_)}$，求 $\triangle ABC$ 的面積，並說明公式的由來。', f'${tex(ans)}$',
              rf'連接內心與三頂點分成三塊，高都是 $r$：面積＝$\frac{{1}}{{2}}r(\overline{{AB}}+\overline{{BC}}+\overline{{CA}})=\frac{{1}}{{2}}\times{tex(r_)}\times{s}={tex(ans)}$。', 2)


def d_r(a, b, c):
    """三邊 a、b、c（只給面積與周長），求內切圓半徑。"""
    S = heron(a, b, c)
    assert S.is_integer
    s = a + b + c
    ans = simplify(2 * S / s)
    f, rr = _r_fig(a, b, c, '?')
    close(rr, ans)
    stem = rf'如圖，$\triangle ABC$ 的面積是 ${S}$、周長是 ${s}$，內切圓半徑是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, s), 4 * S / s, R(s, 2 * S), R(S, 3) / s * 2 + 1]),
                             rf'${S}=\frac{{1}}{{2}}\times r\times{s}$，$r=\frac{{2\times{S}}}{{{s}}}={tex(ans)}$。'), f.svg())
    rec(f.p, [('perim', 'A', 'B', 'C', s), ('area', 'A', 'B', 'C', S)], ('r',), ans)
    return hw(item, rf'$\triangle ABC$ 的面積是 ${S}$、周長是 ${s}$，求內切圓半徑。', f'${tex(ans)}$', rf'面積＝$\frac{{1}}{{2}}rs$，${S}=\frac{{1}}{{2}}r\times{s}$，$r={tex(ans)}$。', 2)


def d_iso(leg, base):
    h = sqrt(leg * leg - R(base, 2) ** 2)
    assert h.is_integer
    S = R(base, 2) * h
    s = 2 * leg + base
    ans = 2 * S / s
    T0 = _iso(leg, base)
    T0 = {k: T0[k] for k in 'ABC'}
    f = F(T0, BLUE)
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    close(rr, ans)
    f.circle(I, rr)
    f.side('A', 'B', str(leg))
    f.side('A', 'C', str(leg))
    f.side('B', 'C', str(base))
    stem = rf'如圖，$\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，內切圓半徑是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, s), h / 2, R(h, 3), R(base, 4), 2 * S / (leg + base)]),
                       rf'底邊上的高 $=\sqrt{{{leg}^2-{R(base, 2)}^2}}={h}$，面積 ${S}$，周長 ${s}$；${S}=\frac{{1}}{{2}}\times r\times{s}$，$r={tex(ans)}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', leg), ('len', 'A', 'C', leg), ('len', 'B', 'C', base)], ('r',), ans)
    return hw(item, rf'如圖，$\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，求內切圓半徑。', f'${tex(ans)}$',
              rf'高 ${h}$，面積 ${S}$，周長 ${s}$，$r=\frac{{2\times{S}}}{{{s}}}={tex(ans)}$。', 3)


def d_right_r(a, b, given='legs'):
    c = sqrt(a * a + b * b)
    assert c.is_integer
    r_ = R(a + b - c, 2)
    T0 = {'A': pt(0, 0), 'C': pt(b, 0), 'B': pt(b, a)}
    f = F(T0, YELLOW)
    f.right('C', 'A', 'B')
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    close(rr, r_)
    f.circle(I, rr)
    f.add('I', I, at=(-1, 0.3))
    f.dot('I')
    if given == 'legs':
        f.side('C', 'A', str(b))
        f.side('B', 'C', str(a))
        stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$\overline{{AC}}={b}$、$\overline{{BC}}={a}$，內切圓半徑是多少？'
        hstem = stem.replace('內切圓半徑是多少？', '求內切圓半徑。')
    else:
        f.side('A', 'B', str(c))
        f.side('B', 'C', str(a))
        stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$\overline{{AB}}={c}$、$\overline{{BC}}={a}$，內切圓半徑是多少？'
        hstem = stem.replace('內切圓半徑是多少？', '求內切圓半徑。')
    item = with_figure(value(stem, r_, pick(r_, [a + b - c, R(a * b, a + b + c) * 2, R(c, 2), R(a + b + c, 2), r_ + 1]),
                       rf'{"" if given == "legs" else rf"$\overline{{AC}}=\sqrt{{{c}^2-{a}^2}}={b}$；"}兩股和＝斜邊＋$2r$：$r=\frac{{{a}+{b}-{c}}}{{2}}={tex(r_)}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90)] + ([('len', 'A', 'C', b), ('len', 'B', 'C', a)] if given == 'legs' else [('len', 'A', 'B', c), ('len', 'B', 'C', a)]), ('r',), r_)
    return hw(item, hstem, f'${tex(r_)}$', rf'斜邊 ${c}$（兩股 ${a}$、${b}$），$r=\frac{{{a}+{b}-{c}}}{{2}}={tex(r_)}$；也可以用面積＝$\frac{{1}}{{2}}rs$ 驗算。', 2)


def d_Rr(a, b):
    """自我評量 2 型：直角三角形外接圓半徑與內切圓半徑的和。"""
    c = sqrt(a * a + b * b)
    assert c.is_integer
    Rr, r_ = c / 2, R(a + b - c, 2)
    T0 = {'A': pt(0, a), 'B': pt(0, 0), 'C': pt(b, 0)}
    f = F(T0, BLUE)
    f.right('B', 'A', 'C')
    f.side('A', 'B', str(a))
    f.side('B', 'C', str(b))
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle B=90^\circ$，$\overline{{AB}}={a}$、$\overline{{BC}}={b}$。外接圓半徑與內切圓半徑的和是多少？'
    ans = Rr + r_
    item = with_figure(value(stem, ans, pick(ans, [c + r_, Rr + a + b - c, c, Rr * r_, R(a + b, 2)]),
                       rf'斜邊 $\overline{{AC}}={c}$。外接圓半徑＝斜邊的一半＝${tex(Rr)}$；內切圓半徑＝$\frac{{{a}+{b}-{c}}}{{2}}={tex(r_)}$。和是 ${tex(ans)}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'B', 'C', 90), ('len', 'A', 'B', a), ('len', 'B', 'C', b)], ('R+r',), ans)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle B=90^\circ$，$\overline{{AB}}={a}$、$\overline{{BC}}={b}$。求外接圓半徑與內切圓半徑。',
              rf'外接圓半徑 ${tex(Rr)}$，內切圓半徑 ${tex(r_)}$', rf'$\overline{{AC}}={c}$，外接圓半徑 ${tex(Rr)}$；$r=\frac{{{a}+{b}-{c}}}{{2}}={tex(r_)}$。', 2)


def d_per(c, r_):
    """直角三角形斜邊 c、內切圓半徑 r，求周長（兩股和＝c＋2r）。"""
    legs = {(10, 2): (6, 8), (13, 2): (5, 12), (17, 3): (8, 15), (25, 3): (7, 24), (25, 5): (15, 20), (29, 6): (20, 21), (26, 4): (10, 24), (52, 8): (20, 48), (39, 6): (15, 36), (75, 9): (21, 72), (58, 12): (40, 42), (53, 10): (28, 45), (85, 14): (36, 77), (65, 7): (16, 63)}[(c, r_)]
    a, b = legs
    assert a + b - c == 2 * r_
    T0 = {'A': pt(0, 0), 'C': pt(b, 0), 'B': pt(b, a)}
    f = F(T0, YELLOW)
    f.right('C', 'A', 'B')
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    close(rr, r_)
    f.circle(I, rr)
    f.side('A', 'B', str(c))
    ans = 2 * c + 2 * r_
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，斜邊 $\overline{{AB}}={c}$，內切圓半徑是 ${r_}$，$\triangle ABC$ 的周長是多少？'
    item = with_figure(value(stem, ans, pick(ans, [c + 2 * r_, 2 * c + r_, c + r_, 3 * c]), rf'兩股和＝斜邊＋$2r={c}+{2 * r_}={c + 2 * r_}$，周長＝${c + 2 * r_}+{c}={ans}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'B', c), ('r', r_)], ('perim', 'A', 'B', 'C'), ans)
    return hw(item, rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，斜邊 $\overline{{AB}}={c}$，內切圓半徑 ${r_}$，求 $\triangle ABC$ 的周長。', f'${ans}$',
              rf'由切線段等長，兩股和＝斜邊＋$2r={c + 2 * r_}$，周長＝${ans}$。', 2)


def d_bis(AB, AC):
    """自我評量 5(2) 型：∠A＝90°，P 是內心，BE 平分 ∠B，△BEA：△BEC＝AB：BC。"""
    BC = sqrt(AB * AB + AC * AC)
    assert BC.is_integer
    T0 = {'A': pt(0, 0), 'B': pt(0, AB), 'C': pt(AC, 0)}
    I, rr = incenter(T0['A'], T0['B'], T0['C'])
    # BE 交 AC 於 E（角平分線分對邊成鄰邊比）
    E = pt(AC * AB / (AB + float(BC)), 0)
    f = F(T0, YELLOW)
    f.right('A', 'B', 'C')
    f.add('E', E, at=(0, -1))
    f.add('P', I, at=(1, 0.3))
    f.seg('B', 'E')
    f.dot('P')
    f.side('A', 'B', str(AB))
    f.side('A', 'C', str(AC))
    ans = R(AB, int(BC))
    close(area(T0['B'], E, T0['A']) / area(T0['B'], E, T0['C']), ans)
    stem = rf'如圖，$\triangle ABC$ 中 $\angle A=90^\circ$，$\overline{{AB}}={AB}$、$\overline{{AC}}={AC}$，$P$ 是內心，由 $B$ 經 $P$ 延長，交 $\overline{{AC}}$ 於 $E$。$\dfrac{{\triangle BEA\text{{ 面積}}}}{{\triangle BEC\text{{ 面積}}}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(AB, AC), R(AC, int(BC)), R(AC, AB), 1]),
                       rf'$\overline{{BC}}={BC}$。$\overline{{BE}}$ 平分 $\angle B$，$E$ 到 $\overline{{BA}}$、$\overline{{BC}}$ 等距（高相同），面積比＝$\overline{{AB}}:\overline{{BC}}={AB}:{BC}$，比值 ${tex(ans)}$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', 90), ('len', 'A', 'B', AB), ('len', 'A', 'C', AC), ('isI', 'P'), ('ray', 'B', 'P', 'E'), ('on', 'E', 'A', 'C')], ('aratio', 'BEA', 'BEC'), ans)
    return hw(item, rf'如圖，$\triangle ABC$ 中 $\angle A=90^\circ$，$\overline{{AB}}={AB}$、$\overline{{AC}}={AC}$，$P$ 是內心，由 $B$ 經 $P$ 延長，交 $\overline{{AC}}$ 於 $E$。求 $\triangle BEA$ 面積：$\triangle BEC$ 面積的比值。', f'${tex(ans)}$',
              rf'$E$ 在 $\angle B$ 的平分線上，到 $\overline{{BA}}$、$\overline{{BC}}$ 等距，面積比＝$\overline{{AB}}:\overline{{BC}}={AB}:{BC}$。', 3)


# ═════════════════ 3-2(5) 重心 ═════════════════
def _cen(T0, fill=GREEN, meds='ADBECF', names=True):
    T0 = dict(T0)
    T0['D'] = mid(T0['B'], T0['C'])
    T0['E'] = mid(T0['C'], T0['A'])
    T0['F'] = mid(T0['A'], T0['B'])
    G = centroid(T0['A'], T0['B'], T0['C'])
    f = F({k: T0[k] for k in 'ABC'}, fill)
    for k in 'DEF':
        if k in meds:
            f.add(k, T0[k], label=names)
    f.add('G', G, at=(0.8, 0.5))
    for i in range(0, len(meds), 2):
        f.seg(meds[i], meds[i + 1])
    f.dot('G')
    return f, T0, G


BASE_T = dict(A=pt(1.4, 5.6), B=pt(0, 0), C=pt(7, 0))


def _base_len(target, what):
    T = dict(BASE_T)
    D_, G_ = mid(T['B'], T['C']), centroid(T['A'], T['B'], T['C'])
    m = {'AD': dist(T['A'], D_), 'AG': dist(T['A'], G_), 'GD': dist(G_, D_), 'AB': dist(T['A'], T['B'])}[what]
    return scaled(T, float(target) / m)


def _base_area(target):
    T = dict(BASE_T)
    return scaled(T, (float(target) / area(T['A'], T['B'], T['C'])) ** 0.5)


def e_ag(kind, n):
    f, T0, G = _cen(_base_len(n, {'ag': 'AD', 'gd': 'AG', 'ad': 'GD'}[kind]), meds='AD')
    if kind == 'ag':
        v, q, ans, wr = n, 'AG', R(2 * n, 3), [R(n, 2), R(n, 3), R(n, 3) * 2 + 1, n - 2]
        stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，中線 $\overline{{AD}}={n}$，$\overline{{AG}}$ 是多少？'
        exp = rf'$\overline{{AG}}:\overline{{GD}}=2:1$，$\overline{{AG}}=\frac{{2}}{{3}}\times{n}={tex(ans)}$。'
        f.side('A', 'D', str(n))
    elif kind == 'gd':
        ans, wr = R(n, 2), [2 * n, R(n, 3), R(3 * n, 2), n + 1]
        stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{AG}}={n}$，$\overline{{GD}}$ 是多少？'
        exp = rf'$\overline{{AG}}=2\overline{{GD}}$，$\overline{{GD}}=\frac{{1}}{{2}}\times{n}={tex(ans)}$。'
        f.f.side(f.p['A'], f.p['G'], str(n))
    else:
        ans, wr = 3 * n, [2 * n, R(3 * n, 2), n + 2 * n + n, 4 * n]
        stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{GD}}={n}$，中線 $\overline{{AD}}$ 是多少？'
        exp = rf'$\overline{{AG}}=2\overline{{GD}}={2 * n}$，$\overline{{AD}}={2 * n}+{n}={3 * n}$。'
        f.f.side(f.p['G'], f.p['D'], str(n))
    close(dist(T0['A'], G) / dist(G, T0['D']), 2)
    item = with_figure(value(stem, ans, pick(ans, wr), exp), f.svg())
    ask = {'ag': r'$\overline{AG}$', 'gd': r'$\overline{GD}$', 'ad': r'中線 $\overline{AD}$'}[kind]
    hstem = stem.rsplit('，', 1)[0] + f'。求{ask}的長。'
    rec(f.p, [('isG', 'G'), ('mid', 'D', 'B', 'C')] + {'ag': [('len', 'A', 'D', n)], 'gd': [('len', 'A', 'G', n)], 'ad': [('len', 'G', 'D', n)]}[kind], {'ag': ('len', 'A', 'G'), 'gd': ('len', 'G', 'D'), 'ad': ('len', 'A', 'D')}[kind], ans)
    return hw(item, hstem, f'${tex(ans)}$', exp, 1)


def e_sum(a, b, c):
    f, T0, G = _cen(tri_medians(a, b, c))
    ans = R(2 * (a + b + c), 3)
    stem = rf'如圖，$\triangle ABC$ 的三中線 $\overline{{AD}}={a}$、$\overline{{BE}}={b}$、$\overline{{CF}}={c}$ 交於 $G$，$\overline{{AG}}+\overline{{BG}}+\overline{{CG}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(a + b + c, 3), R(a + b + c, 2), a + b + c, R(a + b + c, 3) * 2 + 3]),
                       rf'每一段都是所在中線的 $\frac{{2}}{{3}}$：$\frac{{2}}{{3}}({a}+{b}+{c})={tex(ans)}$。'), f.svg())
    rec(f.p, [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('mid', 'E', 'C', 'A'), ('mid', 'F', 'A', 'B'), ('len', 'A', 'D', a), ('len', 'B', 'E', b), ('len', 'C', 'F', c)], ('sumlen', 'AG', 'BG', 'CG'), ans)
    return hw(item, rf'如圖，$\triangle ABC$ 的三中線 $\overline{{AD}}={a}$、$\overline{{BE}}={b}$、$\overline{{CF}}={c}$ 交於 $G$，求 $\overline{{AG}}+\overline{{BG}}+\overline{{CG}}$。', f'${tex(ans)}$',
              rf'$G$ 是重心，$\overline{{AG}}+\overline{{BG}}+\overline{{CG}}=\frac{{2}}{{3}}(\overline{{AD}}+\overline{{BE}}+\overline{{CF}})={tex(ans)}$。', 2)


def e_fact(kind):
    f, T0, G = _cen(BASE_T)
    if kind == 'ratio':
        stem = r'如圖，$G$ 是 $\triangle ABC$ 的重心。下列哪一個一定成立？'
        o = [(r'$\overline{AG}=2\overline{GD}$', True), (r'$\overline{AG}=\overline{GD}$', False), (r'$\overline{GD}=2\overline{AG}$', False), (r'$\overline{AG}=\overline{BG}=\overline{CG}$', False)]
        exp = '重心把每條中線分成 2：1，頂點那一段是 2。AG＝BG＝CG 只有正三角形才成立（自我檢核 5）。'
        ans = r'$\overline{AG}=2\overline{GD}$'
    elif kind == 'inside':
        stem = '下列哪一組「心」一定在三角形的內部？'
        o = [('內心和重心', True), ('外心和內心', False), ('外心和重心', False), ('外心、內心、重心都是', False)]
        exp = '內心、重心一定在內部；鈍角三角形的外心在外部（自我檢核 4）。'
        ans = '內心和重心'
    else:
        stem = r'如圖，$\overline{AD}$、$\overline{BE}$ 是 $\triangle ABC$ 的中線，交於 $G$。$G$ 是什麼點？'
        o = [('重心（三中線的交點）', True), ('外心（三中垂線的交點）', False), ('內心（三角平分線的交點）', False), (r'$\overline{AB}$ 的中點', False)]
        exp = '兩條中線的交點就是重心（第三條中線也會通過它，課本 p.163）。'
        ans = '重心'
    item = statement(stem, o, exp)
    if kind != 'inside':
        item = with_figure(item, f.svg())
    rec(f.p if kind != 'inside' else {}, [('isG', 'G')] if kind != 'inside' else [], tag='e_fact:' + kind)
    return hw(item, stem.replace('下列哪一個一定成立？', r'寫出 $\overline{AG}$ 和 $\overline{GD}$ 的關係並說明理由。').replace('下列哪一組「心」一定在三角形的內部？', '外心、內心、重心中，哪些一定在三角形內部？各舉例或說明理由。').replace('$G$ 是什麼點？', '$G$ 是什麼點？說明理由。'), ans, exp, 1)


def e_alg(p, q):
    """AG＝x＋p、GD＝x－q，求 x（AG＝2GD）。"""
    x = p + 2 * q
    ag, gd = x + p, x - q
    assert ag == 2 * gd and gd > 0
    f, T0, G = _cen(_base_len(ag + gd, 'AD'), meds='AD')
    f.f.side(f.p['A'], f.p['G'], f'x+{p}')
    f.f.side(f.p['G'], f.p['D'], f'x−{q}')
    stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{AG}}=x+{p}$、$\overline{{GD}}=x-{q}$，中線 $\overline{{AD}}$ 是多少？'
    ans = ag + gd
    item = with_figure(value(stem, ans, pick(ans, [x, ag, 2 * x + p - q + 1, 3 * x]), rf'$x+{p}=2(x-{q})$，$x={x}$；$\overline{{AD}}=({x}+{p})+({x}-{q})={ans}$。'), f.svg())
    rec(f.p, [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'G', ag), ('len', 'G', 'D', gd)], ('len', 'A', 'D'), ans)
    return hw(item, rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{AG}}=x+{p}$、$\overline{{GD}}=x-{q}$。求 $x$ 與中線 $\overline{{AD}}$ 的長。', rf'$x={x}$，$\overline{{AD}}={ans}$',
              rf'重心：$\overline{{AG}}=2\overline{{GD}}$，$x+{p}=2x-{2 * q}$，$x={x}$，$\overline{{AD}}={ans}$。', 2)


def e_iso(leg, base):
    h = sqrt(leg * leg - R(base, 2) ** 2)
    assert h.is_integer
    ans = R(2, 3) * h
    T0 = _iso(leg, base)
    f, TT, G = _cen({k: T0[k] for k in 'ABC'}, meds='AD')
    f.right('D', 'C', 'A')
    f.side('A', 'B', str(leg))
    f.dim('B', 'C', str(base), 'A')
    stem = rf'如圖，$\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，$G$ 是重心，$\overline{{AG}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [h, R(h, 2), R(h, 3), R(2 * leg, 3), R(base, 3)]),
                       rf'等腰三角形底邊上的中線也是高：$\overline{{AD}}=\sqrt{{{leg}^2-{R(base, 2)}^2}}={h}$，$\overline{{AG}}=\frac{{2}}{{3}}\times{h}={tex(ans)}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', leg), ('len', 'A', 'C', leg), ('len', 'B', 'C', base), ('isG', 'G'), ('mid', 'D', 'B', 'C')], ('len', 'A', 'G'), ans)
    return hw(item, rf'如圖，$\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，$G$ 是重心，求 $\overline{{AG}}$ 與 $\overline{{GD}}$。', rf'$\overline{{AG}}={tex(ans)}$、$\overline{{GD}}={tex(h / 3)}$',
              rf'$\overline{{AD}}\perp\overline{{BC}}$，$\overline{{AD}}={h}$，$\overline{{AG}}=\frac{{2}}{{3}}\overline{{AD}}$、$\overline{{GD}}=\frac{{1}}{{3}}\overline{{AD}}$。', 2)


def e_eq(s):
    """正三角形邊長 s，重心到頂點的距離（素養題 Q2 型）。"""
    h = s * sqrt(3) / 2
    ans = simplify(R(2, 3) * h)
    T0 = dict(A=pt(s / 2, float(h)), B=pt(0, 0), C=pt(s, 0))
    f, TT, G = _cen(T0, meds='AD')
    f.right('D', 'C', 'A')
    f.dim('B', 'C', str(s), 'A')
    close(dist(G, T0['A']), ans)
    stem = rf'如圖，正三角形 $ABC$ 的邊長是 ${s}$，$G$ 是重心，$\overline{{AG}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [h, simplify(h / 3), R(s, 2), simplify(s * sqrt(3) / 3 * 2)]),
                       rf'高 $\overline{{AD}}=\frac{{\sqrt{{3}}}}{{2}}\times{s}={tex(h)}$，$\overline{{AG}}=\frac{{2}}{{3}}\overline{{AD}}={tex(ans)}$。正三角形的重心也是外心，$\overline{{AG}}$ 就是外接圓半徑。'), f.svg())
    item['options'] = [(o[0], o[1], True) for o in item['options']]
    rec(f.p, [('len', 'A', 'B', s), ('len', 'B', 'C', s), ('len', 'C', 'A', s), ('isG', 'G')], ('len', 'A', 'G'), ans)
    return hw(item, rf'正三角形 $ABC$ 的邊長是 ${s}$，$G$ 是重心。求 $\overline{{AG}}$（化成最簡根式）。', f'${tex(ans)}$', rf'高＝$\frac{{\sqrt{{3}}}}{{2}}\times{s}={tex(h)}$，$\overline{{AG}}=\frac{{2}}{{3}}\times{tex(h)}={tex(ans)}$。', 2)


def e_two(gd, ge):
    """GD、GE 已知，AD＋BE。"""
    f, T0, G = _cen(tri_medians(3 * gd, 3 * ge, 3 * max(gd, ge)), meds='ADBE')
    f.f.side(f.p['G'], f.p['D'], str(gd))
    f.f.side(f.p['G'], f.p['E'], str(ge))
    ans = 3 * gd + 3 * ge
    stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{GD}}={gd}$、$\overline{{GE}}={ge}$，$\overline{{AD}}+\overline{{BE}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [2 * gd + 2 * ge, gd + ge, R(3, 2) * (gd + ge), 4 * (gd + ge)]), rf'中線是 $\overline{{GD}}$ 的 3 倍：$\overline{{AD}}={3 * gd}$、$\overline{{BE}}={3 * ge}$，和是 ${ans}$。'), f.svg())
    rec(f.p, [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('mid', 'E', 'C', 'A'), ('len', 'G', 'D', gd), ('len', 'G', 'E', ge)], ('sumlen', 'AD', 'BE'), ans)
    return hw(item, rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\overline{{GD}}={gd}$、$\overline{{GE}}={ge}$，求 $\overline{{AD}}$、$\overline{{BE}}$。', rf'$\overline{{AD}}={3 * gd}$、$\overline{{BE}}={3 * ge}$',
              rf'$\overline{{AG}}=2\overline{{GD}}$，$\overline{{AD}}=3\overline{{GD}}={3 * gd}$；同理 $\overline{{BE}}={3 * ge}$。', 1)


# ═════════════════ 3-2(6) 重心與面積 ═════════════════
def f_third(S, which='ABG'):
    f, T0, G = _cen(_base_area(S), meds='')
    for k in 'ABC':
        f.seg('G', k)
    f.shade(list(which), LILAC)
    ans = R(S, 3)
    stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\triangle ABC$ 的面積是 ${S}$，$\triangle {which}$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, 6), R(S, 2), R(2 * S, 3), R(S, 4)]), rf'重心和三頂點的連線把面積三等分，$\triangle {which}=\frac{{1}}{{3}}\times{S}={tex(ans)}$。'), f.svg())
    close(area(*[T0[c] if c != 'G' else G for c in which]) * 3, area(T0['A'], T0['B'], T0['C']))
    rec(f.p, [('isG', 'G'), ('area', 'A', 'B', 'C', S)], ('area',) + tuple(which), ans)
    return hw(item, rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\triangle ABC$ 的面積是 ${S}$，求 $\triangle {which}$ 的面積，並說明理由。', f'${tex(ans)}$', '重心與三頂點的連線段把面積三等分（例 9：等底同高相減）。', 2)


def f_six(small, piece='GBD', ask='ABC'):
    f, T0, G = _cen(_base_area(6 * small if ask == 'ABC' else small))
    pts = {**T0, 'G': G}
    f.shade(list(piece), LILAC)
    close(area(*[pts[c] for c in piece]) * 6, area(T0['A'], T0['B'], T0['C']))
    if ask == 'ABC':
        ans = 6 * small
        stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\triangle {piece}$ 的面積是 ${small}$，$\triangle ABC$ 的面積是多少？'
        exp = rf'三中線把面積六等分，$\triangle ABC=6\times{small}={ans}$。'
        wr = [3 * small, 2 * small, 4 * small, 12 * small]
    else:
        ans = R(small, 6)
        stem = rf'如圖，$G$ 是 $\triangle ABC$ 的重心，$\triangle ABC$ 的面積是 ${small}$，$\triangle {piece}$ 的面積是多少？'
        exp = rf'三中線把面積六等分，$\triangle {piece}=\frac{{1}}{{6}}\times{small}={tex(ans)}$。'
        wr = [R(small, 3), R(small, 2), R(small, 4), R(small, 12)]
    item = with_figure(value(stem, ans, pick(ans, wr), exp), f.svg())
    rec(f.p, [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('mid', 'E', 'C', 'A'), ('mid', 'F', 'A', 'B')] + ([('area',) + tuple(piece) + (small,)] if ask == 'ABC' else [('area', 'A', 'B', 'C', small)]), ('area', 'A', 'B', 'C') if ask == 'ABC' else ('area',) + tuple(piece), ans)
    return hw(item, stem.rsplit('，', 1)[0] + ('。求 $\\triangle ABC$ 的面積。' if ask == 'ABC' else rf'。求 $\triangle {piece}$ 的面積。'), f'${tex(ans)}$', exp, 2)


def f_right(AB, AC):
    """例 10 型：∠B＝90°，G 是中線交點，求 △ACG。"""
    BC = sqrt(AC * AC - AB * AB)
    assert BC.is_integer
    S = AB * BC / 2
    ans = R(S, 3)
    T0 = dict(A=pt(0, 0), B=pt(AB, 0), C=pt(AB, float(BC)))
    f, TT, G = _cen(T0, meds='ADCF', names=False)
    f.add('D', TT['D'], at=(1, 0))
    f.add('E', TT['F'], at=(0, -1))
    f.right('B', 'A', 'C')
    f.side('A', 'B', str(AB))
    f.side('A', 'C', str(AC))
    f.shade(['A', 'C', 'G'], LILAC)
    close(area(T0['A'], T0['C'], G), ans)
    stem = rf'如圖，直角 $\triangle ABC$ 中 $\angle B=90^\circ$，$G$ 是中線 $\overline{{AD}}$、$\overline{{CE}}$ 的交點，$\overline{{AB}}={AB}$、$\overline{{AC}}={AC}$，$\triangle ACG$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [R(S, 6), R(S, 2), S, R(AB * AC, 6)]), rf'$\overline{{BC}}=\sqrt{{{AC}^2-{AB}^2}}={BC}$，$\triangle ABC={tex(S)}$，$G$ 是重心，$\triangle ACG=\frac{{1}}{{3}}\times{tex(S)}={tex(ans)}$。'), f.svg())
    rec(f.p, [('ang', 'A', 'B', 'C', 90), ('len', 'A', 'B', AB), ('len', 'A', 'C', AC), ('mid', 'D', 'B', 'C'), ('mid', 'E', 'A', 'B'), ('isG', 'G')], ('area', 'A', 'C', 'G'), ans)
    return hw(item, stem.replace(' 的面積是多少？', ' 的面積。').replace('，$\\triangle ACG', '。求 $\\triangle ACG'), f'${tex(ans)}$', rf'$\overline{{BC}}={BC}$，面積 ${tex(S)}$，$\triangle ACG={tex(ans)}$。', 2)


def f_iso(leg, base):
    """例 10 隨堂型：AB＝AC，G 是中線 AD、BE 的交點，求 △AGE。"""
    h = sqrt(leg * leg - R(base, 2) ** 2)
    assert h.is_integer
    S = R(base, 2) * h
    ans = S / 6
    T0 = _iso(leg, base)
    f, TT, G = _cen({k: T0[k] for k in 'ABC'}, meds='ADBE')
    f.shade(['A', 'G', 'E'], LILAC)
    f.side('A', 'B', str(leg))
    f.dim('B', 'C', str(base), 'A')
    close(area(TT['A'], G, TT['E']), ans)
    stem = rf'如圖，$\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$、$\overline{{BC}}={base}$，$G$ 是中線 $\overline{{AD}}$、$\overline{{BE}}$ 的交點，$\triangle AGE$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [S / 3, S / 2, S / 4, S / 12]), rf'$\overline{{AD}}\perp\overline{{BC}}$，$\overline{{AD}}={h}$，$\triangle ABC={tex(S)}$；三中線把面積六等分，$\triangle AGE=\frac{{1}}{{6}}\times{tex(S)}={tex(ans)}$。'), f.svg())
    rec(f.p, [('len', 'A', 'B', leg), ('len', 'A', 'C', leg), ('len', 'B', 'C', base), ('isG', 'G'), ('mid', 'E', 'C', 'A')], ('area', 'A', 'G', 'E'), ans)
    return hw(item, stem.replace(' 的面積是多少？', ' 的面積。').replace('，$\\triangle AGE', '。求 $\\triangle AGE'), f'${tex(ans)}$', rf'高 ${h}$，面積 ${tex(S)}$，$\triangle AGE=\frac{{1}}{{6}}\times{tex(S)}={tex(ans)}$。', 2)


def _pg(Emid='BC', k=1.0):
    A, B, C, D = pt(1.8 * k, 4.2 * k), pt(0, 0), pt(6 * k, 0), pt(7.8 * k, 4.2 * k)
    O = mid(A, C)
    E = mid(B, C) if Emid == 'BC' else mid(C, D)
    # AE 與 BD 的交點
    def meet(p1, p2, p3, p4):
        x1, y1, x2, y2, x3, y3, x4, y4 = p1.x, p1.y, p2.x, p2.y, p3.x, p3.y, p4.x, p4.y
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return pt(x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    G = meet(A, E, B, D)
    f = CFig()
    p = {n: f.pt(n, q.x, q.y) for n, q in dict(A=A, B=B, C=C, D=D).items()}
    f.poly([p['A'], p['B'], p['C'], p['D']], fill=GREEN)
    p['O'] = f.pt('O', O.x, O.y, True, (0, -1) if Emid == 'CD' else (0.4, 1))
    p['E'] = f.pt('E', E.x, E.y, True, (0, -1) if Emid == 'BC' else (1, 0))
    p['G'] = f.pt('G', G.x, G.y, True, (-0.3, 1) if Emid == 'BC' else (0, 1))
    f.seg(p['A'], p['C'])
    f.seg(p['B'], p['D'])
    f.seg(p['A'], p['E'])
    return f, p, dict(A=A, B=B, C=C, D=D, O=O, E=E, G=G)


def f_pg_len(og):
    q0 = _pg('BC')[2]
    f, p, q = _pg('BC', og / dist(q0['O'], q0['G']))
    close(dist(q['B'], q['G']), 2 * dist(q['G'], q['O']))
    f.side(p['G'], p['O'], str(og))
    ans = 6 * og
    stem = rf'如圖，平行四邊形 $ABCD$ 的對角線交於 $O$，$E$ 是 $\overline{{BC}}$ 的中點，$\overline{{AE}}$ 交 $\overline{{BD}}$ 於 $G$，$\overline{{OG}}={og}$，$\overline{{BD}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [3 * og, 4 * og, 2 * og, 9 * og]), rf'$O$ 是 $\overline{{AC}}$ 中點，$G$ 是 $\triangle ABC$ 的重心：$\overline{{BG}}=2\times{og}={2 * og}$，$\overline{{BO}}={3 * og}$，$\overline{{BD}}=2\overline{{BO}}={ans}$。'), f.svg())
    rec(p, [('pg', 'A', 'B', 'C', 'D'), ('mid', 'O', 'A', 'C'), ('mid', 'E', 'B', 'C'), ('col', 'A', 'G', 'E'), ('col', 'B', 'G', 'D'), ('len', 'O', 'G', og)], ('len', 'B', 'D'), ans)
    return hw(item, rf'如圖，平行四邊形 $ABCD$ 的對角線交於 $O$，$E$ 是 $\overline{{BC}}$ 的中點，$\overline{{AE}}$ 交 $\overline{{BD}}$ 於 $G$，$\overline{{OG}}={og}$，求 $\overline{{BD}}$。', f'${ans}$',
              rf'對角線互相平分，$O$ 是 $\overline{{AC}}$ 中點，$G$ 是 $\triangle ABC$ 的重心，$\overline{{BG}}={2 * og}$，$\overline{{BD}}=2({2 * og}+{og})={ans}$。', 2)


def f_pg_area(small):
    q0 = _pg('CD')[2]
    f, p, q = _pg('CD', (small / area(q0['G'], q0['D'], q0['E'])) ** 0.5)
    pg = area(q['A'], q['B'], q['C'], q['D'])
    close(area(q['G'], q['D'], q['E']) * 12, pg)
    f.poly([p['G'], p['D'], p['E']], fill=LILAC, stroke=False)
    ans = 12 * small
    stem = rf'如圖，平行四邊形 $ABCD$ 的對角線交於 $O$，$E$ 是 $\overline{{CD}}$ 的中點，$\overline{{AE}}$ 交 $\overline{{BD}}$ 於 $G$。$\triangle GDE$ 的面積是 ${small}$，平行四邊形 $ABCD$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [6 * small, 3 * small, 24 * small, 8 * small]), rf'$G$ 是 $\triangle ACD$ 的重心，$\triangle ACD=6\times{small}={6 * small}$，平行四邊形＝$2\times{6 * small}={ans}$。'), f.svg())
    rec(p, [('pg', 'A', 'B', 'C', 'D'), ('mid', 'O', 'A', 'C'), ('mid', 'E', 'C', 'D'), ('col', 'A', 'G', 'E'), ('col', 'B', 'G', 'D'), ('area', 'G', 'D', 'E', small)], ('area', 'A', 'B', 'C', 'D'), ans)
    return hw(item, stem.replace(' 的面積是多少？', ' 的面積。').replace('，平行四邊形 $ABCD$ 的面積。', '。求平行四邊形 $ABCD$ 的面積。'), f'${ans}$',
              rf'$O$ 是 $\overline{{AC}}$ 中點、$E$ 是 $\overline{{CD}}$ 中點，$G$ 是 $\triangle ACD$ 的重心；$\triangle ACD={6 * small}$，平行四邊形＝${ans}$。', 2)


def _right12(ac, ab):
    bc = (ac * ac - ab * ab) ** 0.5
    T0 = dict(A=pt(bc, ab), B=pt(bc, 0), C=pt(0, 0))
    return T0


def f_eg(ac, inv=False):
    ab = ac * 0.42
    T0 = _right12(ac, ab)
    f, TT, G = _cen(T0, meds='ADBE')
    f.right('B', 'C', 'A')
    close(dist(TT['E'], G) * 3, dist(TT['E'], T0['B']))
    close(dist(TT['E'], T0['B']), ac / 2)
    if not inv:
        ans = R(ac, 6)
        f.dim('A', 'C', str(ac), 'B')
        stem = rf'如圖，$G$ 是直角 $\triangle ABC$（$\angle B=90^\circ$）的重心，由 $B$ 經 $G$ 延長，交 $\overline{{AC}}$ 於 $E$，$\overline{{AC}}={ac}$，$\overline{{EG}}$ 是多少？'
        exp = rf'$E$ 是斜邊中點（外心），$\overline{{EB}}=\frac{{1}}{{2}}\times{ac}={tex(R(ac, 2))}$，$\overline{{EG}}=\frac{{1}}{{3}}\overline{{EB}}={tex(ans)}$。'
        wr = [R(ac, 3), R(ac, 2), R(ac, 4), R(ac, 9)]
    else:
        eg = R(ac, 6)
        ans = ac
        f.f.side(f.p['E'], f.p['G'], lab(eg))
        stem = rf'如圖，$G$ 是直角 $\triangle ABC$（$\angle B=90^\circ$）的重心，由 $B$ 經 $G$ 延長，交 $\overline{{AC}}$ 於 $E$，$\overline{{EG}}={tex(eg)}$，$\overline{{AC}}$ 是多少？'
        exp = rf'$\overline{{EB}}=3\overline{{EG}}={tex(3 * eg)}$；斜邊中點 $E$ 是外心，$\overline{{AC}}=2\overline{{EB}}={ac}$。'
        wr = [3 * eg, 2 * eg, 4 * eg, 9 * eg]
    item = with_figure(value(stem, ans, pick(ans, wr), exp), f.svg())
    rec(f.p, [('ang', 'A', 'B', 'C', 90), ('isG', 'G'), ('ray', 'B', 'G', 'E'), ('on', 'E', 'A', 'C'), ('len', 'A', 'C', ac) if not inv else ('len', 'E', 'G', R(ac, 6))], ('len', 'E', 'G') if not inv else ('len', 'A', 'C'), ans)
    return hw(item, stem.rsplit('，', 1)[0] + ('。求 $\\overline{EG}$。' if not inv else '。求 $\\overline{AC}$。'), f'${tex(ans)}$', exp, 2)


def f_quad(AB, AC):
    """自我評量 5(1) 型：∠A＝90°，P 是重心（中線 CD、BE），四邊形 AEPD 面積＝⅓△ABC。"""
    T0 = dict(A=pt(0, 0), B=pt(0, AB), C=pt(AC, 0))
    S = R(AB * AC, 2)
    ans = S / 3
    f = F(T0, YELLOW)
    f.right('A', 'B', 'C')
    Dp, Ep = mid(T0['A'], T0['B']), mid(T0['A'], T0['C'])
    G = centroid(T0['A'], T0['B'], T0['C'])
    f.add('D', Dp, at=(-1, 0))
    f.add('E', Ep, at=(0, -1))
    f.add('P', G, at=(1, 0.5))
    f.seg('C', 'D')
    f.seg('B', 'E')
    f.f.poly([f.p['A'], f.p['E'], f.p['P'], f.p['D']], fill=LILAC, stroke=False)
    f.dim('A', 'B', str(AB), 'C')
    f.dim('A', 'C', str(AC), 'B')
    close(area(T0['A'], Ep, G, Dp), ans)
    stem = rf'如圖，$\triangle ABC$ 中 $\angle A=90^\circ$，$\overline{{AB}}={AB}$、$\overline{{AC}}={AC}$，$D$、$E$ 是 $\overline{{AB}}$、$\overline{{AC}}$ 的中點，$\overline{{CD}}$、$\overline{{BE}}$ 交於 $P$。四邊形 $AEPD$ 的面積是多少？'
    item = with_figure(value(stem, ans, pick(ans, [S / 6, S / 2, S / 4, 2 * S / 3]), rf'$P$ 是重心；四邊形 $AEPD$ 是六等分中的兩塊（連 $\overline{{AP}}$），面積＝$\frac{{2}}{{6}}\times{tex(S)}={tex(ans)}$。'), f.svg())
    rec(f.p, [('ang', 'B', 'A', 'C', 90), ('len', 'A', 'B', AB), ('len', 'A', 'C', AC), ('mid', 'D', 'A', 'B'), ('mid', 'E', 'A', 'C'), ('col', 'C', 'P', 'D'), ('col', 'B', 'P', 'E')], ('area', 'A', 'E', 'P', 'D'), ans)
    return hw(item, stem.replace('四邊形 $AEPD$ 的面積是多少？', '求四邊形 $AEPD$ 的面積。'), f'${tex(ans)}$', rf'$P$ 是重心，連 $\overline{{AP}}$，$\triangle APD$、$\triangle APE$ 各是 $\frac{{1}}{{6}}$，合起來 $\frac{{1}}{{3}}\times{tex(S)}={tex(ans)}$。', 3)


# ───────── 補充的題型 ─────────
def c_right_centers():
    """直角三角形的外心、內心位置。"""
    T0 = _right(6, 8)
    f = F(T0, YELLOW)
    f.right('C', 'A', 'B')
    stem = r'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$，$O$ 是外心、$I$ 是內心。下列哪一個正確？'
    o = [(r'$O$ 是斜邊 $\overline{AB}$ 的中點，$I$ 在三角形內部', True), (r'$O$、$I$ 都是 $\overline{AB}$ 的中點', False), (r'$O$ 在三角形外部，$I$ 在內部', False), (r'$I$ 是斜邊的中點，$O$ 在內部', False)]
    exp = '直角三角形的外心是斜邊中點；內心一定在三角形內部。'
    item = with_figure(statement(stem, o, exp), f.svg())
    rec(f.p, [('ang', 'A', 'C', 'B', 90)], tag='c_right_centers')
    return hw(item, r'直角 $\triangle ABC$ 中 $\angle C=90^\circ$。它的外心、內心各在哪裡？說明理由。', '外心在斜邊中點、內心在內部', exp, 1)


def c_bc(B, C):
    """由 ∠ABC、∠ACB 求 ∠BIC。"""
    A = 180 - B - C
    f, T0, I = _in_fig(A, B)
    f.arc('B', 'C', 'A', f'{B}°', r=26)
    f.arc('C', 'A', 'B', f'{C}°', r=26)
    f.arc('I', 'B', 'C', '?', r=16)
    ans = 180 - R(B + C, 2)
    close(ang(I, T0['B'], T0['C']), ans)
    stem = rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle ABC={B}^\circ$、$\angle ACB={C}^\circ$，$\angle BIC$ 是幾度？'
    item = with_figure(value(stem, ans, dpick(ans, [A, R(B + C, 2), 180 - R(A, 2), 180 - B, 180 - C, 2 * A]),
                             rf'$\angle IBC=\frac{{1}}{{2}}\times{B}^\circ$、$\angle ICB=\frac{{1}}{{2}}\times{C}^\circ$，和是 ${tex(R(B + C, 2))}^\circ$，$\angle BIC=180^\circ-{tex(R(B + C, 2))}^\circ={tex(ans)}^\circ$。'), f.svg())
    rec(f.p, [('ang', 'A', 'B', 'C', B), ('ang', 'A', 'C', 'B', C), ('isI', 'I')], ('ang', 'B', 'I', 'C'), ans)
    return hw(item, rf'如圖，$I$ 是 $\triangle ABC$ 的內心，$\angle ABC={B}^\circ$、$\angle ACB={C}^\circ$，求 $\angle BIC$。', rf'${tex(ans)}^\circ$',
              rf'角平分線各取一半，$\angle IBC+\angle ICB={tex(R(B + C, 2))}^\circ$，$\angle BIC={tex(ans)}^\circ$。', 2)


def e_de(ab):
    """中線 AD、BE 交於 G，連 DE：DE＝½AB，GE：GB＝1：2。問 DE。"""
    f, T0, G = _cen(_base_len(ab, 'AB'), meds='ADBE')
    f.seg('D', 'E', dash=True)
    f.side('A', 'B', str(ab))
    close(dist(T0['D'], T0['E']) * 2, dist(T0['A'], T0['B']))
    ans = R(ab, 2)
    stem = rf'如圖，$\overline{{AD}}$、$\overline{{BE}}$ 是 $\triangle ABC$ 的中線，交於 $G$，$\overline{{AB}}={ab}$。連接 $\overline{{DE}}$，$\overline{{DE}}$ 是多少？'
    item = with_figure(value(stem, ans, pick(ans, [ab, R(ab, 3), R(2 * ab, 3), R(ab, 4)]), rf'$D$、$E$ 是兩邊的中點，$\overline{{DE}}\,//\,\overline{{AB}}$ 且 $\overline{{DE}}=\frac{{1}}{{2}}\overline{{AB}}={tex(ans)}$（課本 p.162 說明的第一步）。'), f.svg())
    rec(f.p, [('mid', 'D', 'B', 'C'), ('mid', 'E', 'C', 'A'), ('len', 'A', 'B', ab)], ('len', 'D', 'E'), ans)
    return hw(item, rf'如圖，$\overline{{AD}}$、$\overline{{BE}}$ 是 $\triangle ABC$ 的中線，交於 $G$，$\overline{{AB}}={ab}$。連接 $\overline{{DE}}$，求 $\overline{{DE}}$，並說明 $\triangle DEG\sim\triangle ABG$ 的理由。',
              rf'$\overline{{DE}}={tex(ans)}$；AA 相似', r'$\overline{DE}//\overline{AB}$，內錯角相等（兩組），AA 相似；$\overline{DE}=\frac{1}{2}\overline{AB}$。', 2)


def obtuse_arc_fig(A, b):
    """魔王戰找錯題用：鈍角三角形＋外接圓，標出優弧上的 D（題幹提到弧 BDC）。"""
    f, T0, O = _obtuse_fig(A, b)
    Rr = dist(O, T0['A'])
    f.circle(O, Rr)
    # D：優弧 BC（不含 A）的中點，在 O 遠離 A 的那一側
    ux, uy = O.x - T0['A'].x, O.y - T0['A'].y
    L = hypot(ux, uy)
    Dp = pt(O.x + ux / L * Rr, O.y + uy / L * Rr)
    f.add('D', Dp, at=(0, -1))
    rec(f.p, [('ang', 'B', 'A', 'C', A), ('isO', 'O'), ('dist', 'O', 'D', 'D', 0) if False else ('len', 'O', 'D', Rr)], ('ang', 'B', 'O', 'C'), 360 - 2 * A, tag='obtuse_arc')
    return f.svg()
