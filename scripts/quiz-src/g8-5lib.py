r"""八上第 5 章 統計資料處理：題庫共用工具（課後檢核、魔王戰、回家作業共用）。

- 資料一律是「各組次數」（整數），相對次數、累積次數、累積相對次數都由 SymPy Rational 算出（不手算）。
- 百分比：整數就寫整數；不是整數時照課本「四捨五入到小數點後第二位」（題目會寫明取位）。
- 附圖（SVG 文字）：統計表與折線圖都用題目自己的數字畫，座標照實際比例，每個折點都標數值、落在格線上。
- 隨機資料用固定的種子產生（重跑結果相同），並排除課堂上用過的資料（LESSON_DATA），避免換皮重出。
載入方式（檔名有連字號）：L = load('g8-5lib')。
"""
import importlib.util
import random
import sys
from pathlib import Path

from sympy import Integer, Rational, floor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
R = Rational


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ───────── 課堂上用過的資料（課本例題、隨堂、自編示範）：題庫、作業的隨機資料不可和這些相同 ─────────
# 由 scripts/lessons-src/g8-5.mjs 產生的 g8-5-checks.json 也會再比對一次（g8-5-dupcheck.py）。
LESSON_DATA = {
    (3, 7, 8, 5, 2), (3, 4, 12, 6, 5), (1, 4, 7, 6, 2), (200, 800, 600, 400), (6, 12, 10, 8, 4),
    (3, 7, 10, 4, 1), (2, 3, 8, 5, 2), (2, 4, 6, 12, 30, 36, 86, 24), (1, 4, 6, 6, 4, 3, 1), (60, 40, 50, 20, 30),
    (300, 450, 200, 50), (100, 300, 400, 200), (10, 30, 30, 30, 50), (35, 25, 10, 20, 5, 5),
}


def _lesson_data():
    """課堂各頁的資料（產生器寫出的 g8-5-checks.json）：各組次數，與折線圖相鄰兩點的差（等於各組次數）。"""
    import json
    p = HERE.parent / 'lessons-src' / 'g8-5-checks.json'
    if not p.exists():
        return set()
    out = set()
    for d in json.loads(p.read_text(encoding='utf8'))['data'].values():
        if 'counts' in d:
            out.add(tuple(d['counts']))
        for ys in d.get('graph', {}).get('ys', {}).values():
            out.add(tuple(ys[i] - ys[i - 1] for i in range(1, len(ys))))
    return out


LESSON_DATA |= _lesson_data()


def _lesson_mids():
    import json
    p = HERE.parent / 'lessons-src' / 'g8-5-checks.json'
    if not p.exists():
        return set()
    spec = json.loads(p.read_text(encoding='utf8'))
    out = {(c['a'], c['b']) for c in spec['checks'] if c['kind'] == 'mid'}
    # 課堂公布了組中點或相對次數折點的資料（第 1 堂的甲班、乙班、妙麗、操作與錯誤分析），每一組都不再問（例如妙麗 55～60 → 57.5）
    for key in ('jia', 'yi', 'miaoli', 'aManip', 'aError'):
        d = spec['data'][key]
        if True:
            out |= {(d['lo'] + i * d['w'], d['lo'] + (i + 1) * d['w']) for i in range(len(d['counts']))}
    return out


LESSON_MIDS = _lesson_mids()  # 課堂問過或公布過的組（題庫、作業的組中點題不再問同一組）


def pct(c, n):
    """c 占 n 的百分比（Rational）。"""
    return R(c * 100, n)


def r2(v):
    """四捨五入到小數點後第二位（Rational → Rational）。"""
    v = R(v)
    return R(floor(v * 100 + R(1, 2)), 100)


def num(v):
    """數字字串：整數 '35'，其他照兩位小數 '13.33'（四捨五入）。numeric 題的標準答案也用這個。"""
    v = R(v)
    if v.q == 1:
        return str(v.p)
    w = r2(v)
    s = f'{float(w):.2f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s


def cum(counts):
    out, s = [], 0
    for c in counts:
        s += c
        out.append(s)
    return out


def rel(counts):
    n = sum(counts)
    return [pct(c, n) for c in counts]


def cumrel(counts):
    n = sum(counts)
    return [pct(c, n) for c in cum(counts)]


def diffs(cums):
    """累積值 → 各組值（第一個減 0）。"""
    return [b - a for a, b in zip([0] + list(cums[:-1]), cums)]


def ranges(lo, w, n):
    return [(lo + i * w, lo + (i + 1) * w) for i in range(n)]


def g(a, b):
    """組距的寫法：50～60。"""
    return f'{fmtn(a)}～{fmtn(b)}'


def fmtn(v):
    v = R(v)
    return str(v.p) if v.q == 1 else f'{float(v):g}'


def mid(a, b):
    return R(a + b, 2)


# ───────── 情境（名稱、單位、起點、組距）─────────
CONTEXTS = [
    ('數學成績', '分', 50, 10, '人'),
    ('英文成績', '分', 40, 10, '人'),
    ('體重', '公斤', 40, 5, '人'),
    ('身高', '公分', 140, 10, '人'),
    ('每週運動時間', '小時', 0, 2, '人'),
    ('上學通勤時間', '分鐘', 0, 10, '人'),
    ('一分鐘跳繩次數', '下', 60, 20, '人'),
    ('每天睡眠時間', '小時', 4, 1, '人'),
    ('每月閱讀本數', '本', 0, 2, '人'),
    ('仰臥起坐次數', '下', 10, 10, '人'),
    ('手機每天使用時間', '小時', 0, 1, '人'),
    ('數學競賽成績', '分', 0, 20, '人'),
    ('立定跳遠成績', '公分', 120, 20, '人'),
    ('坐姿體前彎', '公分', 15, 5, '人'),
    ('身高', '公分', 145, 5, '人'),
]
GROUPS = ['甲班', '乙班', '丙班', '丁班', '戊班', '己班']


def ok_pct(c, n):
    return (c * 100) % n == 0


def rand_counts(rng, k, n, lo=1, hi=None, integer_pct=True, distinct_from=None, tries=4000):
    """k 組、總數 n 的各組次數（每組 lo～hi），相對次數都是整數百分比（integer_pct）。
    分布像真的資料：中間某一組附近最多、往兩邊遞減（高峰位置、寬度、雜訊隨機），不會忽高忽低。"""
    import math
    distinct_from = LESSON_DATA if distinct_from is None else distinct_from
    hi = hi or n
    for _ in range(tries):
        peak = rng.uniform(0.6, k - 1.6)
        spread = rng.uniform(1.1, 2.4)
        ws = [math.exp(-((i - peak) / spread) ** 2) * rng.uniform(0.8, 1.2) for i in range(k)]
        cs = [max(lo, int(round(w / sum(ws) * n))) for w in ws]
        cs[max(range(k), key=lambda i: cs[i])] += n - sum(cs)
        if sum(cs) != n or min(cs) < lo or max(cs) > hi:
            continue
        if integer_pct and not all(ok_pct(c, n) for c in cs):
            # 調整成整數百分比：每組改成最接近的合格值，再把差額補給最大的一組
            step = n // math.gcd(100, n)
            cs = [max(step, int(round(c / step)) * step) for c in cs]
            cs[max(range(k), key=lambda i: cs[i])] += n - sum(cs)
            if min(cs) < max(lo, 1) or not all(ok_pct(c, n) for c in cs):
                continue
        if tuple(cs) in distinct_from:
            continue
        return cs
    raise RuntimeError(f'找不到 {k} 組、總數 {n} 的資料')


def rand_scaled(rng, k, n, unit, lo=1):
    """總數 n、每組是 unit 的倍數（例如 n＝200、unit＝10）。"""
    cs = rand_counts(rng, k, n // unit, lo=lo, integer_pct=False)
    return [c * unit for c in cs]


# ───────── SVG ─────────
FONT = "Noto Sans TC, Microsoft JhengHei, PingFang TC, sans-serif"
INK = '#1f2a56'
GRID = '#d5d9e6'
COLORS = ['#c2187a', '#12a39a', '#2f80ed', '#ff8a3d']


def _w(text, size):
    """文字寬度估計（中文字 1 個字寬、英數 0.56 個字寬）。"""
    w = 0
    for ch in str(text):
        w += size if ord(ch) > 0x2E7F else size * 0.56
    return w


def _esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def svg_table(cols, title=None, hl=None, size=15):
    """統計表：cols＝[[欄名, 格, 格, …], …]（直的一欄一欄）；最後一列若是「合計」畫粗線。hl：要塗色的 (欄, 列) 集合。"""
    nrow = len(cols[0])
    widths = [max(_w(t, size) for t in c) + 22 for c in cols]
    rh = size + 13
    top = 30 if title else 6
    W = sum(widths) + 12
    H = top + nrow * rh + 8
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="{FONT}" font-size="{size}">']
    out.append(f'<rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="#fff"/>')
    if title:
        out.append(f'<text x="{W / 2:.0f}" y="20" text-anchor="middle" font-size="{size - 1}" fill="{INK}">{_esc(title)}</text>')
    x0 = 6
    out.append(f'<rect x="{x0}" y="{top}" width="{sum(widths):.0f}" height="{rh}" fill="#eef1fb"/>')
    xs = [x0]
    for w_ in widths:
        xs.append(xs[-1] + w_)
    for (ci, r) in (hl or set()):
        out.append(f'<rect x="{xs[ci]:.0f}" y="{top + r * rh}" width="{widths[ci]:.0f}" height="{rh}" fill="#fde8ef"/>')
    for ci, c in enumerate(cols):
        for r, t in enumerate(c):
            out.append(f'<text x="{xs[ci] + widths[ci] / 2:.0f}" y="{top + r * rh + rh / 2 + size * 0.36:.1f}" text-anchor="middle" fill="{INK}">{_esc(t)}</text>')
    for r in range(nrow + 1):
        sw = 1.6 if r in (0, 1, nrow) or (r == nrow - 1 and cols[0][-1] == '合計') else 0.8
        out.append(f'<line x1="{x0}" y1="{top + r * rh}" x2="{xs[-1]:.0f}" y2="{top + r * rh}" stroke="{INK}" stroke-width="{sw}"/>')
    for x in xs:
        out.append(f'<line x1="{x:.0f}" y1="{top}" x2="{x:.0f}" y2="{top + nrow * rh}" stroke="{INK}" stroke-width="0.8"/>')
    out.append('</svg>')
    return ''.join(out)


def nice_step(ymax, target=8):
    for s in [1, 2, 4, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000]:
        if ymax / s <= target:
            return s
    return 1000


SHOWN = set()


def take_shown():
    out = set(SHOWN)
    SHOWN.clear()
    return out


def svg_chart(xticks, series, ylabel, xlabel, ymax=None, ystep=None, title=None, xbreak=None, labels=True, legend=True, size=13, W=420, H=270, hide=None):
    """折線圖：xticks＝橫軸刻度（數值）；series＝[dict(pts=[(x, y)…], name=, color=)]。
    每個折點畫點並標數值（labels）；ystep 省略時自動取；所有折點的縱坐標必須落在格線上，否則標數值（一律標）。
    xbreak：橫軸從非 0 開始時，在原點旁畫「≈」斷線記號（課本畫法）。hide：不標數值的點 {(序列, 第幾點)}。"""
    allx = [x for s in series for x, _ in s['pts']] + list(xticks)
    x_lo, x_hi = min(xticks), max(xticks)
    assert min(allx) >= x_lo and max(allx) <= x_hi
    top_y = max(y for s in series for _, y in s['pts'])
    ystep = ystep or nice_step(top_y)
    ymax = ymax or (int(top_y // ystep) + (0 if top_y % ystep == 0 else 1)) * ystep
    L, T, PW, PH = 58, 26 if not title else 44, W - 58 - 74, H - 26 - 54 - (18 if title else 0)
    pad = 0.06 * PW if xbreak else 0

    def X(v):
        return L + pad + (float(v) - float(x_lo)) / (float(x_hi) - float(x_lo)) * (PW - pad)

    def Y(v):
        return T + PH - float(v) / float(ymax) * PH

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" font-size="{size}">',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>']
    if title:
        out.append(f'<text x="{L + PW / 2:.0f}" y="18" text-anchor="middle" font-size="{size}" fill="{INK}">{_esc(title)}</text>')
    yv = 0
    while yv <= ymax + 1e-9:
        y = Y(yv)
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L + PW}" y2="{y:.1f}" stroke="{GRID if yv else INK}" stroke-width="{1 if yv else 1.4}"/>')
        out.append(f'<text x="{L - 6}" y="{y + 4:.1f}" text-anchor="end" fill="{INK}">{fmtn(yv)}</text>')
        yv += ystep
    for xv in xticks:
        x = X(xv)
        out.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T + PH}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{x:.1f}" y="{T + PH + 17}" text-anchor="middle" fill="{INK}">{fmtn(xv)}</text>')
    out.append(f'<line x1="{L}" y1="{T - 6}" x2="{L}" y2="{T + PH}" stroke="{INK}" stroke-width="1.4"/>')
    if xbreak:
        bx = L + pad * 0.45
        out.append(f'<path d="M{bx - 5:.1f} {T + PH + 5} l4 -10 M{bx + 1:.1f} {T + PH + 5} l4 -10" stroke="{INK}" fill="none" stroke-width="1.2"/>')
    # 軸名：縱軸直排在左上，橫軸在右下
    for i, ch in enumerate(ylabel):
        out.append(f'<text x="14" y="{T + 4 + i * (size + 2):.0f}" text-anchor="middle" fill="{INK}">{_esc(ch)}</text>')
    out.append(f'<text x="{L + PW}" y="{T + PH + 36}" text-anchor="end" fill="{INK}">{_esc(xlabel)}</text>')
    for s in series:  # 圖上看得到的折點（帶軸名），同卷互給答案的檢查用（g8-5qb.py 取走）
        SHOWN.update((xlabel, ylabel, R(x), R(y)) for x, y in s['pts'])
    for si, s in enumerate(series):
        col = s.get('color', COLORS[si % len(COLORS)])
        pts = [(X(x), Y(y)) for x, y in s['pts']]
        out.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{col}" stroke-width="2"/>')
        for k, ((x, y), (a, b)) in enumerate(zip(s['pts'], pts)):
            out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3.2" fill="{col}"/>')
            if labels and not (hide and (si, k) in hide) and not (si > 0 and k == 0 and y == series[0]['pts'][0][1] and x == series[0]['pts'][0][0]):
                dy = -7 if si == 0 else 15
                dx = -4 if si == 0 else 5
                out.append(f'<text x="{a + dx:.1f}" y="{b + dy:.1f}" text-anchor="{"end" if si == 0 else "start"}" font-size="{size - 1}" fill="{col}">{fmtn(y)}</text>')
        if legend and len(series) > 1:
            ly = T + 12 + si * 18
            out.append(f'<rect x="{L + 6}" y="{ly - 9}" width="{30 + _w(s["name"], size) + 6:.0f}" height="18" fill="#fff"/>'
                       f'<line x1="{L + 10}" y1="{ly}" x2="{L + 28}" y2="{ly}" stroke="{col}" stroke-width="2"/>'
                       f'<text x="{L + 32}" y="{ly + 4}" fill="{col}">{_esc(s["name"])}</text>')
    out.append('</svg>')
    return ''.join(out)


def chart_rel(ctx_unit_label, rngs, counts, title=None, **kw):
    """相對次數分配折線圖：折點（組中點, 相對次數）。"""
    pts = [(mid(a, b), pct(c, sum(counts))) for (a, b), c in zip(rngs, counts)]
    ticks = [a for a, _ in rngs] + [rngs[-1][1]]
    return svg_chart(ticks, [dict(pts=pts, name='')], '相對次數（%）', ctx_unit_label, title=title, xbreak=ticks[0] != 0, **kw)


def chart_cum(ctx_unit_label, rngs, cums, ylabel='累積次數（人）', title=None, series_names=None, **kw):
    """累積（相對）次數分配折線圖：起點（第一組左端點, 0），折點（右端點, 累積值）。cums 可以是多條。"""
    if cums and not isinstance(cums[0], (list, tuple)):
        cums = [cums]
    ticks = [a for a, _ in rngs] + [rngs[-1][1]]
    series = [dict(pts=[(ticks[0], 0)] + [(b, v) for (_, b), v in zip(rngs, cs)], name=(series_names or [''] * len(cums))[i]) for i, cs in enumerate(cums)]
    return svg_chart(ticks, series, ylabel, ctx_unit_label, title=title, xbreak=ticks[0] != 0, **kw)


def rng_for(seed):
    return random.Random(seed)
