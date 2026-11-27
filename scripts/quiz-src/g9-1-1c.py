r"""1-1 連比例（3）連比例式的運算與應用：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-1c.py
範圍：1-1(1)、(2)（連比、由兩個比或兩數關係求連比、連比例式 x＝ar…）＋這一堂：
求 px:qy:rz 與 (x±y):(y±z):(z±x) 等連比（例 5，設 x＝ar 代入）、按比例分配總量（例 6 兩種解法）、
先求連比再分配、三角形內角和 180° 的比例分配、部分占全部的幾分之幾、重疊的兩段（例 7）、已知差求量、配方的倍數（隨堂）。
整個 1-1 的範圍到此為止；不用 1-2 的比例線段與 1-3 的相似形。
"""
import importlib.util
import sys
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, nsimplify, solve, sympify  # noqa: E402

from quizlib import export, slot, with_figure  # noqa: E402


def _load(name, file):
    s = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load('g911lib', 'g9-1-1lib.py')
A = _load('g911a', 'g9-1-1a.py')
R = Rational
rt, rtex, R_, simp, key, merge, ratio_choice, num_choice, proportional, param, cr = (
    L.rt, L.rtex, L.R_, L.simp, L.key, L.merge, L.ratio_choice, L.num_choice, L.proportional, L.param, L.cr)
done, rel_tex, rel_key = A.done, A.rel_tex, A.rel_key
x, y, z, r = L.x, L.y, L.z, L.r
SYM = {'x': x, 'y': y, 'z': z}


def base_of(src):
    """src 是三項的連比或兩個比；回傳 (x:y:z, 題幹的已知寫法, given 鍵, 前導詳解)。"""
    if isinstance(src, tuple) and len(src) == 3 and all(isinstance(v, int) for v in src):
        return list(src), rf'$x:y:z={rtex(src)}$', [f'T:{key(src)}'], ''
    val, expl, _, _ = merge(src)
    full = [val['x'], val['y'], val['z']]
    return full, '，'.join(rel_tex(*rl) for rl in src), [rel_key(*rl) for rl in src], expl


def ex(e):
    return sympify(e, locals=SYM)


def shown(e):
    return e.replace('*', '')


# ───────── 1. px:qy:rz ─────────
def coef_ratio(src, cf):
    base, given_tex, gk, pre = base_of(src)
    vals = [c * b for c, b in zip(cf, base)]
    want = simp(vals)
    terms = ':'.join(f'{"" if c == 1 else c}{v}' for c, v in zip(cf, 'xyz'))
    stem = rf'已知 {given_tex}，${terms}$ 化成最簡整數比是哪一個？'
    expl = (pre + ' ' if pre else '') + rf'設 $x={cr(base[0])}$、$y={cr(base[1])}$、$z={cr(base[2])}$（$r\neq0$），代入：${terms}=' + ':'.join(cr(v) for v in vals) + rf'={rtex(want)}$。'
    wrongs = [base, [c + b for c, b in zip(cf, base)], [c * b for c, b in zip(reversed(cf), base)], list(cf), list(reversed(want))]
    item = ratio_choice(stem, want, wrongs, expl)
    return done(item, rf'已知 {given_tex}，求 ${terms}$（最簡整數比）。', R_(want), given=gk, asks=[f'T:{key(want)}', f'T:{key(base)}'], space=2)


# ───────── 2. (x±y):(y±z):(z±x) ─────────
def combo_ratio(src, exprs):
    base, given_tex, gk, pre = base_of(src)
    P = param(base)
    vals = [ex(e).subs(P) / r for e in exprs]
    want = simp(vals)
    terms = ':'.join(f'({shown(e)})' for e in exprs)
    sub = ':'.join('(' + ''.join(f'{cr(base["xyz".index(ch)])}' if ch in 'xyz' else ch for ch in e) + ')' for e in exprs)
    stem = rf'已知 {given_tex}，${terms}$ 化成最簡整數比是哪一個？'
    expl = (pre + ' ' if pre else '') + rf'設 $x={cr(base[0])}$、$y={cr(base[1])}$、$z={cr(base[2])}$（$r\neq0$），代入：${terms}={sub}=' + ':'.join(f'({cr(v)})' if v < 0 else cr(v) for v in vals) + rf'={rtex(want)}$。'
    wrongs = [[abs(v) for v in want], [-v for v in want], base, list(reversed(want)), [want[0], -want[1], want[2]], [want[1], want[0], want[2]]]
    item = ratio_choice(stem, want, wrongs, expl)
    return done(item, rf'已知 {given_tex}，求 ${terms}$（最簡整數比）。', R_(want), given=gk, asks=[f'T:{key(want)}', f'T:{key(base)}'], space=2)


# ───────── 3. 兩式的比 ─────────
def two_expr(src, e1, e2, cite=''):
    base, given_tex, gk, pre = base_of(src)
    P = param(base)
    v1, v2 = ex(e1).subs(P) / r, ex(e2).subs(P) / r
    want = simp([v1, v2])
    t1, t2 = shown(e1), shown(e2)
    stem = rf'已知 {given_tex}，$({t1}):({t2})$ 化成最簡整數比是哪一個？'
    expl = rf'設 $x={cr(base[0])}$、$y={cr(base[1])}$、$z={cr(base[2])}$（$r\neq0$），則 ${t1}={cr(v1)}$、${t2}={cr(v2)}$，所以 $({t1}):({t2})={cr(v1)}:{cr(v2)}={rtex(want)}$。'
    wrongs = [[want[1], want[0]], [v1 + 1, v2], [v1, v2 + 1], [abs(v1) + 2, abs(v2)], [1, 1], [2, 1], [1, 2]]
    item = ratio_choice(stem, want, wrongs, expl)
    return done(item, rf'已知 {given_tex}，求 $({t1}):({t2})$（最簡整數比）。{cite}', R_(want), given=gk, asks=[], space=2)


# ───────── 4、5. 按比例分配 ─────────
def share(text, names, ratio, total, ask, unit):
    """text：題幹（含 {total}）；ratio＝三項；ask＝第幾項（0 起）。"""
    s = sum(ratio)
    want = nsimplify(R(total * ratio[ask], s))
    stem = text + rf'{names[ask]}是多少{unit}？'
    expl = (rf'設{names[0]}、{names[1]}、{names[2]}分別是 ${cr(ratio[0])}$、${cr(ratio[1])}$、${cr(ratio[2])}$ {unit}（$r>0$），'
            rf'${cr(s)}={total}$，$r={rt(R(total, s))}$，{names[ask]}是 ${ratio[ask]}\times{rt(R(total, s))}={rt(want)}$ {unit}。'
            rf'也可以算 ${total}\times\dfrac{{{ratio[ask]}}}{{{s}}}={rt(want)}$。')
    wrongs = [R(total, s), R(total * ratio[ask], 10), R(total, 3), R(total * ratio[(ask + 1) % 3], s), total - want, R(total, ratio[ask])]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl, unit)
    return done(item, stem.replace('是多少', '各是多少' if False else '是多少'), f'${rt(want)}$ {unit}', given=[f'T:{key(ratio)}'], asks=[], space=2)


def merge_share(text, names, rels, total, ask, unit):
    val, expl0, _, _ = merge(rels)
    full = [val['x'], val['y'], val['z']]
    s = sum(full)
    want = nsimplify(R(total * full[ask], s))
    stem = text + rf'{names[ask]}是多少{unit}？'
    expl = (('' if names[0].startswith('$') else rf'設{names[0]}、{names[1]}、{names[2]}為 $x$、$y$、$z$。') + expl0 +
            rf' 所以{names[ask]}是 ${total}\times\dfrac{{{full[ask]}}}{{{s}}}={rt(want)}$ {unit}。')
    # 常見錯誤：沒有先對齊（直接把兩個比的數加起來）
    (p, q, a, b), (s2, t2, c, d) = rels
    naive = {p: a, q: b, s2: c, t2: d}
    nf = [naive['x'], naive['y'], naive['z']]
    wrongs = [R(total * nf[ask], sum(nf)), R(total * full[(ask + 1) % 3], s), R(total, s), R(total * full[ask], s + 1)]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl, unit)
    return done(item, stem, f'${rt(want)}$ {unit}', given=[rel_key(*rl) for rl in rels], asks=[f'T:{key(full)}'], space=2)


# ───────── 6. 三角形內角的比（附圖） ─────────
def svg_triangle(angles, ask):
    """△ABC，∠A、∠B、∠C 照真實角度畫；ask＝0/1/2 的角標「?」。"""
    A_, B_, C_ = angles
    c = 1.0  # AB
    b = c * sin(radians(B_)) / sin(radians(C_))
    P = {'A': (0.0, 0.0), 'B': (c, 0.0), 'C': (b * cos(radians(A_)), b * sin(radians(A_)))}
    xs = [p[0] for p in P.values()]
    ys = [p[1] for p in P.values()]
    sc = min(260 / (max(xs) - min(xs)), 150 / max(ys))
    ox = 50 - min(xs) * sc
    T = {k: (ox + v[0] * sc, 180 - v[1] * sc) for k, v in P.items()}
    W = max(t[0] for t in T.values()) + 50
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} 210" width="{W:.0f}" height="210" font-family="Times New Roman, serif" font-size="18">']
    pts = ' '.join(f'{T[k][0]:.1f},{T[k][1]:.1f}' for k in 'ABC')
    out.append(f'<polygon points="{pts}" fill="#eef3fb" stroke="#1f2a56" stroke-width="2"/>')
    off = {'A': (-16, 18), 'B': (12, 18), 'C': (0, -10)}
    for k in 'ABC':
        out.append(f'<text x="{T[k][0] + off[k][0]:.1f}" y="{T[k][1] + off[k][1]:.1f}" text-anchor="middle" font-style="italic">{k}</text>')
    k = 'ABC'[ask]
    cx = sum(t[0] for t in T.values()) / 3
    cy = sum(t[1] for t in T.values()) / 3
    qx, qy = T[k][0] + (cx - T[k][0]) * 0.35, T[k][1] + (cy - T[k][1]) * 0.35 + 6
    out.append(f'<text x="{qx:.1f}" y="{qy:.1f}" text-anchor="middle" fill="#e5484d" font-weight="bold">?</text>')
    out.append('</svg>')
    return ''.join(out)


def triangle(src, ask, cite='', stem_given=None):
    if isinstance(src, tuple):
        ratio, gt = list(src), rf'$\angle A:\angle B:\angle C={rtex(src)}$'
        pre = ''
        given = [f'T:{key(ratio)}']
    else:
        val, pre, _, _ = merge(src)
        ratio = [val['x'], val['y'], val['z']]
        nm = {'x': r'\angle A', 'y': r'\angle B', 'z': r'\angle C'}
        gt = '，'.join(rf'${nm[u]}:{nm[v]}={a}:{b}$' for u, v, a, b in src)
        pre = '設 $\\angle A$、$\\angle B$、$\\angle C$ 為 $x$、$y$、$z$。' + pre + ' '
        given = [rel_key(*rl) for rl in src]
    if stem_given:
        gt = stem_given
        pre = r'由 $2x:3y=4:9$：$9\times2x=4\times3y$，$18x=12y$，$x:y=2:3$；由 $5y:2z=15:8$：$8\times5y=15\times2z$，$40y=30z$，$y:z=3:4$。' + pre
    s = sum(ratio)
    want = nsimplify(R(180 * ratio[ask], s))
    k = 'ABC'[ask]
    stem = rf'$\triangle ABC$ 中，{gt}，$\angle {k}$ 是幾度？'
    expl = pre + rf'三角形內角和是 $180^\circ$，$\angle {k}=180^\circ\times\dfrac{{{ratio[ask]}}}{{{s}}}={rt(want)}^\circ$。'
    wrongs = [R(360 * ratio[ask], s), R(180, s), R(180 * ratio[(ask + 1) % 3], s), R(180 * ratio[ask], 10), 180 - want]
    item = num_choice(stem, want, [w for w in wrongs if w > 0 and w != want], expl, '度')
    angles = [float(R(180 * v, s)) for v in ratio]
    with_figure(item, svg_triangle(angles, ask))
    return done(item, stem.replace('是幾度？', '是幾度？') + cite, f'${rt(want)}^\\circ$', given=given, asks=[], space=2, figure=item['figure'])


# ───────── 7. 部分占全部的幾分之幾 ─────────
def part_of(text, ratio, idx, what):
    s = sum(ratio)
    part = sum(ratio[i] for i in idx)
    want = R(part, s)
    stem = text + rf'{what}占全部的幾分之幾？'
    expl = rf'把全部看成 ${"+".join(map(str, ratio))}={s}$ 份，{what}占 ${"+".join(str(ratio[i]) for i in idx) + (f"={part}" if len(idx) > 1 else "")}$ 份，所以是 $\dfrac{{{part}}}{{{s}}}' + (rf'={rt(want)}$。' if want.q != s else '$。')
    others = [i for i in range(3) if i not in idx]
    wrongs = [R(part, sum(ratio[i] for i in others)), R(part, s + part), R(ratio[idx[0]], s), R(s - part, s), R(1, len(idx) + 2)]
    item = num_choice(stem, want, [w for w in wrongs if 0 < w < 1], expl)
    return done(item, stem, f'${rt(want)}$', given=[f'T:{key(ratio)}'], asks=[])


# ───────── 8. 重疊的兩段（例 7 型，附圖） ─────────
def overlap(text, r1, r2, total, ask, names=('', ''), cite='', labels=('A', 'B', 'C', 'D'), ask_tex=None, mark=True):
    """r1＝AB:BC，r2＝BC:CD；全長 AD＝total；ask＝'AC'、'BD'、'AB'、'CD'。"""
    val, _, _, _ = merge([('x', 'y', *r1), ('y', 'z', *r2)])
    full = [val['x'], val['y'], val['z']]
    s = sum(full)
    seg = {'AB': [0], 'BC': [1], 'CD': [2], 'AC': [0, 1], 'BD': [1, 2]}[ask]
    part = sum(full[i] for i in seg)
    want = nsimplify(R(total * part, s))
    Lb = labels
    nm = lambda st: rf'\overline{{{Lb["ABCD".index(st[0])]}{Lb["ABCD".index(st[1])]}}}'  # noqa: E731
    stem = text
    asked = ask_tex or rf'${nm(ask)}$'
    expl = (rf'${nm("AB")}:{nm("BC")}={r1[0]}:{r1[1]}$，${nm("BC")}:{nm("CD")}={r2[0]}:{r2[1]}$，合併得 '
            rf'${nm("AB")}:{nm("BC")}:{nm("CD")}={rtex(full)}$（共 ${s}$ 份）。{asked}占 ${"+".join(str(full[i]) for i in seg)}={part}$ 份：'
            rf'${total}\times\dfrac{{{part}}}{{{s}}}={rt(want)}$（公分）。')
    naive = [r1[0], r1[1], r2[1]]
    wrongs = [R(total * sum(naive[i] for i in seg), sum(naive)), R(total * full[seg[0]], s), R(total * (s - part), s), R(total * part, s + full[1]), R(total, s)]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl, '公分')
    # 題幹沒有直接寫出所問的那一段（例：摺疊傘縮到最短）時，圖上不標「?」，免得提示要取哪一段
    with_figure(item, L.svg_overlap(full, labels=labels, total=f'{total} 公分', ask=ask if mark else None, names=names))
    return done(item, stem + cite, f'${rt(want)}$ 公分', given=[f'P:{key(list(r1))}|{key(list(r2))}'], asks=[f'T:{key(full)}'], space=2, figure=item['figure'])


# ───────── 9. 已知差求量 ─────────
def diff(text, ratio, i, j, d, ask, names, unit):
    k = d / (ratio[i] - ratio[j])
    want = nsimplify(R(ratio[ask]) * R(d, ratio[i] - ratio[j]))
    stem = text + rf'{names[ask]}是多少{unit}？'
    expl = (rf'設{names[0]}、{names[1]}、{names[2]}為 ${cr(ratio[0])}$、${cr(ratio[1])}$、${cr(ratio[2])}$，'
            rf'{names[i]}比{names[j]}多 ${cr(ratio[i] - ratio[j])}={d}$，$r={rt(R(d, ratio[i] - ratio[j]))}$，{names[ask]}是 ${ratio[ask]}\times{rt(R(d, ratio[i] - ratio[j]))}={rt(want)}$ {unit}。')
    wrongs = [R(d * ratio[ask], sum(ratio)), R(d, ratio[i] - ratio[j]), want + d, R(d * ratio[ask], ratio[i]), d]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl, unit)
    return done(item, stem, f'${rt(want)}$ {unit}', given=[f'T:{key(ratio)}'], asks=[], space=2)


# ───────── 10. 配方的倍數 ─────────
def recipe(text, per, n, ratio, ask, names, unit):
    s = sum(ratio)
    want = nsimplify(R(per * n * ratio[ask], s))
    stem = text + rf'{names[ask]}需要多少{unit}？'
    expl = rf'${n}$ 份共 ${per}\times{n}={per * n}$ {unit}。{names[ask]}占 $\dfrac{{{ratio[ask]}}}{{{s}}}$：${per * n}\times\dfrac{{{ratio[ask]}}}{{{s}}}={rt(want)}$ {unit}。'
    wrongs = [R(per * ratio[ask], s), R(per * n * ratio[ask], s + 1), R(per * n, s), R(per * n * ratio[(ask + 1) % 3], s), want * n]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl, unit)
    return done(item, stem, f'${rt(want)}$ {unit}', given=[f'T:{key(ratio)}'], asks=[], space=2)


MAKERS = {
    'q1': ('求 px:qy:rz', coef_ratio,
           [([('x', 'y', 3, 2), ('y', 'z', 4, 5)], (2, 3, 1)), ([('x', 'y', 2, 7), ('y', 'z', 7, 3)], (3, 1, 2)), ([('x', 'z', 4, 3), ('y', 'z', 5, 6)], (1, 2, 3))],
           [([('x', 'y', 4, 3), ('y', 'z', 2, 1)], (1, 3, 2)), ([('x', 'z', 2, 3), ('y', 'z', 5, 4)], (3, 2, 1))],
           [([('x', 'y', 5, 3), ('y', 'z', 2, 1)], (1, 3, 5)), ([('x', 'y', 3, 4), ('x', 'z', 2, 9)], (4, 3, 2)), ([('x', 'z', 1, 2), ('y', 'z', 3, 4)], (6, 2, 3))]),
    'q2': ('求兩兩相加減的連比', combo_ratio,
           [((2, 5, 6), ('x+y', 'y+z', 'z+x')), ((7, 3, 4), ('x-y', 'y-z', 'z-x')), ([('x', 'y', 4, 5), ('y', 'z', 2, 7)], ('y-x', 'z-y', 'z-x'))],
           [((3, 1, 6), ('x+y', 'y+z', 'z+x')), ((6, 2, 5), ('x-y', 'y-z', 'z-x'))],
           [((1, 4, 2), ('x+y', 'y+z', 'z+x')), ((5, 8, 6), ('y-x', 'y-z', 'z-x')), ([('x', 'y', 3, 1), ('y', 'z', 2, 5)], ('x+y', 'y+z', 'x+z'))]),
    'q3': ('求兩個式子的比', two_expr,
           [((1, 2, 3), 'x+y+z', '2*x-y+z'), ((2, 3, 4), 'x+2*y', '3*z-y'), ((3, 1, 2), 'x-y+z', 'x+y')],
           [((3, 4, 5), 'x+2*y-z', '2*x-y+z', '（課本 p.18 自我評量第 4 題）'), ((2, 5, 3), '3*x-y', 'y+z')],
           [((4, 3, 2), 'x+y-z', 'x-y+z'), ((1, 3, 5), '2*x+y', 'z-x'), ((5, 2, 1), 'x-2*y', 'y+3*z')]),
    'q4': ('按比例分配總量', share,
           [('甲、乙、丙三人合買一份禮物共 $840$ 元，甲、乙、丙出錢的比是 $5:2:7$。', ('甲', '乙', '丙'), (5, 2, 7), 840, 1, '元'),
            ('$1200$ 毫升的果汁倒進大、中、小三個瓶子，三瓶恰好都裝滿，大瓶、中瓶、小瓶的容量比是 $7:3:2$。', ('大瓶', '中瓶', '小瓶'), (7, 3, 2), 1200, 0, '毫升'),
            ('$540$ 本新書分給忠班、孝班、仁班，三班所得本數的比依序是 $4:5:6$。', ('忠班', '孝班', '仁班'), (4, 5, 6), 540, 2, '本')],
           [('三兄妹把 $960$ 元的紅包分給老大、老二、老三，所得的比依序是 $5:4:3$。', ('老大', '老二', '老三'), (5, 4, 3), 960, 2, '元'),
            ('一條 $280$ 公分的緞帶剪成第一段、第二段、第三段，長度比依序是 $3:5:6$。', ('第一段', '第二段', '第三段'), (3, 5, 6), 280, 1, '公分')],
           [('甲、乙、丙三人合租場地共 $1500$ 元，按甲、乙、丙的使用時間比 $2:5:8$ 分攤。', ('甲', '乙', '丙'), (2, 5, 8), 1500, 0, '元'),
            ('$360$ 顆彈珠分給小安、小平、小樂，三人所得彈珠數的比依序是 $1:3:5$。', ('小安', '小平', '小樂'), (1, 3, 5), 360, 2, '顆'),
            ('$630$ 公克的麵團分成第一塊、第二塊、第三塊，重量比依序是 $4:2:3$。', ('第一塊', '第二塊', '第三塊'), (4, 2, 3), 630, 1, '公克')]),
    'q5': ('先求連比再分配', merge_share,
           [('甲:乙＝$3:4$，乙:丙＝$2:3$，三人共有 $780$ 元。', ('甲', '乙', '丙'), [('x', 'y', 3, 4), ('y', 'z', 2, 3)], 780, 2, '元'),
            ('$x:y=5:2$，$x:z=5:3$，且 $x+y+z=200$。', ('$x$', '$y$', '$z$'), [('x', 'y', 5, 2), ('x', 'z', 5, 3)], 200, 1, ''),
            ('A 桶、B 桶的水量比是 $2:3$，B 桶、C 桶的水量比是 $4:5$，三桶共 $350$ 公升。', ('A 桶', 'B 桶', 'C 桶'), [('x', 'y', 2, 3), ('y', 'z', 4, 5)], 350, 0, '公升')],
           [('紅珠、黃珠的個數比是 $3:2$，黃珠、藍珠的個數比是 $3:4$，三色共 $230$ 顆。', ('紅珠', '黃珠', '藍珠'), [('x', 'y', 3, 2), ('y', 'z', 3, 4)], 230, 1, '顆'),
            ('甲:丙＝$2:5$，乙:丙＝$3:4$，三數的和是 $86$。', ('甲', '乙', '丙'), [('x', 'z', 2, 5), ('y', 'z', 3, 4)], 86, 0, '')],
           [('甲:乙＝$5:6$，乙:丙＝$4:3$，三人共有 $620$ 元。', ('甲', '乙', '丙'), [('x', 'y', 5, 6), ('y', 'z', 4, 3)], 620, 1, '元'),
            ('A 地、B 地的雨量比是 $4:3$，A 地、C 地的雨量比是 $2:5$，三地共 $340$ 毫米。', ('A 地', 'B 地', 'C 地'), [('x', 'y', 4, 3), ('x', 'z', 2, 5)], 340, 2, '毫米'),
            ('$x:z=3:2$，$y:z=7:4$，且 $x+y+z=85$。', ('$x$', '$y$', '$z$'), [('x', 'z', 3, 2), ('y', 'z', 7, 4)], 85, 0, '')]),
    'q6': ('三角形內角的比', triangle,
           [((1, 2, 3), 2), ((3, 4, 8), 2), ([('x', 'y', 1, 3), ('y', 'z', 3, 5)], 2)],
           [([('x', 'y', 2, 3), ('y', 'z', 3, 4)], 0, '（課本 p.19 自我評量第 5 題，這裡只求 $\\angle A$）',
             r'$\angle A=x^\circ$、$\angle B=y^\circ$、$\angle C=z^\circ$，且 $2x:3y=4:9$，$5y:2z=15:8$'),
            ((2, 3, 10), 1)],
           [((4, 5, 9), 0), ([('x', 'y', 2, 1), ('y', 'z', 2, 3)], 1), ((1, 1, 4), 2)]),
    'q7': ('部分占全部的幾分之幾', part_of,
           [('已知 $x:y:z=4:5:7$。', (4, 5, 7), (0,), '$x$'), ('甲、乙、丙三人出資的比是 $2:3:5$。', (2, 3, 5), (0, 1), '甲、乙兩人合起來'),
            ('一杯飲料由糖漿、茶、冰塊按 $1:12:3$ 調成。', (1, 12, 3), (0,), '糖漿')],
           [('已知 $x:y:z=3:5:9$。', (3, 5, 9), (1, 2), '$y+z$'), ('一塊土地種菜、種花、步道的面積比是 $6:5:1$。', (6, 5, 1), (1,), '種花的面積')],
           [('三種顏料按 $2:7:3$ 混合。', (2, 7, 3), (1,), '第二種顏料'), ('已知 $x:y:z=1:4:5$。', (1, 4, 5), (0, 2), '$x+z$'),
            ('一盒點心有餅乾、蛋糕、糖果，個數比是 $9:2:4$。', (9, 2, 4), (2,), '糖果')]),
    'q8': ('重疊的兩段', overlap,
           [(r'如圖，竹竿 $\overline{AC}$ 和掃把 $\overline{BD}$ 綁在一起，重疊的部分是 $\overline{BC}$，全長 $\overline{AD}=120$ 公分。若 $\overline{AB}:\overline{BC}=3:1$，$\overline{BC}:\overline{CD}=1:2$，竹竿 $\overline{AC}$ 長多少公分？',
             (3, 1), (1, 2), 120, 'AC', ('竹竿', '掃把')),
            (r'如圖，兩條木條 $\overline{AC}$、$\overline{BD}$ 重疊 $\overline{BC}$ 釘成全長 $\overline{AD}=150$ 公分。若 $\overline{AB}:\overline{BC}=4:1$，$\overline{BC}:\overline{CD}=2:5$，$\overline{BD}$ 長多少公分？',
             (4, 1), (2, 5), 150, 'BD'),
            (r'如圖，兩根水管 $\overline{AC}$、$\overline{BD}$ 接在一起，重疊 $\overline{BC}$，全長 $\overline{AD}=200$ 公分。若 $\overline{AB}:\overline{BC}=5:2$，$\overline{BC}:\overline{CD}=2:3$，$\overline{AC}$ 長多少公分？',
             (5, 2), (2, 3), 200, 'AC')],
           [(r'如圖，某摺疊傘傘柄伸長（$\overline{AD}$）可達 $50$ 公分，此時重疊的長度為 $\overline{BC}$，且 $\overline{AB}:\overline{BC}=9:2$，$\overline{BC}:\overline{CD}=1:7$。若把傘柄縮到最短，使 $B$ 點落在 $A$ 點上，傘柄的長度是多少公分？',
             (9, 2), (1, 7), 50, 'BD', ('', ''), '（課本 p.19 自我評量第 6 題）', ('A', 'B', 'C', 'D'), '縮到最短時 $B$ 落在 $A$ 上，傘柄長等於 $\\overline{BD}$，', False),
            (r'如圖，兩把尺 $\overline{AC}$、$\overline{BD}$ 部分重疊，全長 $\overline{AD}=130$ 公分。若 $\overline{AB}:\overline{BC}=2:1$，$\overline{BC}:\overline{CD}=3:4$，$\overline{AC}$ 長多少公分？',
             (2, 1), (3, 4), 130, 'AC')],
           [(r'如圖，兩條繩子 $\overline{AC}$、$\overline{BD}$ 重疊 $\overline{BC}$ 綁成全長 $\overline{AD}=180$ 公分。若 $\overline{AB}:\overline{BC}=7:2$，$\overline{BC}:\overline{CD}=1:3$，$\overline{BD}$ 長多少公分？',
             (7, 2), (1, 3), 180, 'BD'),
            (r'如圖，兩根竹竿 $\overline{AC}$、$\overline{BD}$ 綁在一起，全長 $\overline{AD}=270$ 公分。若 $\overline{AB}:\overline{BC}=3:2$，$\overline{BC}:\overline{CD}=1:2$，$\overline{AC}$ 長多少公分？',
             (3, 2), (1, 2), 270, 'AC'),
            (r'如圖，兩片木板 $\overline{AC}$、$\overline{BD}$ 重疊 $\overline{BC}$ 接成全長 $\overline{AD}=190$ 公分。若 $\overline{AB}:\overline{BC}=6:1$，$\overline{BC}:\overline{CD}=2:5$，$\overline{BD}$ 長多少公分？',
             (6, 1), (2, 5), 190, 'BD')]),
    'q9': ('已知兩量的差求另一量', diff,
           [('已知 $x:y:z=3:5:7$，且 $z$ 比 $x$ 多 $12$。', (3, 5, 7), 2, 0, 12, 1, ('$x$', '$y$', '$z$'), ''),
            ('甲、乙、丙三人的存款比是 $2:5:6$，丙比甲多 $20$ 元。', (2, 5, 6), 2, 0, 20, 1, ('甲', '乙', '丙'), '元'),
            ('已知 $x:y:z=4:9:6$，且 $y$ 比 $z$ 多 $15$。', (4, 9, 6), 1, 2, 15, 0, ('$x$', '$y$', '$z$'), '')],
           [('第一種、第二種、第三種果汁的容量比依序是 $5:8:3$，第二種比第三種多 $250$ 毫升。', (5, 8, 3), 1, 2, 250, 0, ('第一種', '第二種', '第三種'), '毫升'),
            ('已知 $x:y:z=7:2:5$，且 $x$ 比 $y$ 多 $10$。', (7, 2, 5), 0, 1, 10, 2, ('$x$', '$y$', '$z$'), '')],
           [('甲、乙、丙的身高比是 $8:9:7$，乙比丙高 $30$ 公分。', (8, 9, 7), 1, 2, 30, 0, ('甲', '乙', '丙'), '公分'),
            ('已知 $x:y:z=2:3:8$，且 $z$ 比 $y$ 多 $25$。', (2, 3, 8), 2, 1, 25, 0, ('$x$', '$y$', '$z$'), ''),
            ('第一班、第二班、第三班的人數比依序是 $6:5:4$，第一班比第三班多 $6$ 人。', (6, 5, 4), 0, 2, 6, 1, ('第一班', '第二班', '第三班'), '人')]),
    'q10': ('配方情境：做好幾份', recipe,
           [('一杯 $300$ 毫升的奶茶由紅茶、牛奶、糖漿按 $6:3:1$ 調成。做 $4$ 杯，', 300, 4, (6, 3, 1), 1, ('紅茶', '牛奶', '糖漿'), '毫升'),
            ('一包 $500$ 公克的綜合堅果，杏仁、腰果、核桃的重量比是 $5:3:2$。$3$ 包裡，', 500, 3, (5, 3, 2), 2, ('杏仁', '腰果', '核桃'), '公克'),
            ('一瓶 $250$ 毫升的飲料由果汁、氣泡水、糖漿按 $3:6:1$ 調成。做 $6$ 瓶，', 250, 6, (3, 6, 1), 0, ('果汁', '氣泡水', '糖漿'), '毫升')],
           [('一杯 $400$ 毫升的水果茶由綠茶、果汁、冰塊按 $5:2:1$ 調成。做 $3$ 杯，', 400, 3, (5, 2, 1), 1, ('綠茶', '果汁', '冰塊'), '毫升'),
            ('一份 $600$ 公克的沙拉由生菜、番茄、玉米按 $3:2:1$ 組成。做 $5$ 份，', 600, 5, (3, 2, 1), 2, ('生菜', '番茄', '玉米'), '公克')],
           [('一杯 $350$ 毫升的豆漿紅茶由豆漿、紅茶、糖水按 $4:2:1$ 調成。做 $6$ 杯，', 350, 6, (4, 2, 1), 0, ('豆漿', '紅茶', '糖水'), '毫升'),
            ('一盒 $480$ 公克的什錦餅乾，巧克力、奶油、蔓越莓口味的重量比是 $3:4:8$。$5$ 盒裡，', 480, 5, (3, 4, 8), 1, ('巧克力', '奶油', '蔓越莓'), '公克'),
            ('一杯 $450$ 毫升的拿鐵由濃縮咖啡、鮮奶、奶泡按 $1:6:2$ 調成。做 $4$ 杯，', 450, 4, (1, 6, 2), 2, ('濃縮咖啡', '鮮奶', '奶泡'), '毫升')]),
}


def build(which):
    return {sid: [fn(*p) for p in params[which]] for sid, (topic, fn, *params) in MAKERS.items()}


QUIZ = build(0)
SLOTS = [slot(i, MAKERS[f'q{i}'][0], QUIZ[f'q{i}']) for i in range(1, 11)]

if __name__ == '__main__':
    export('g9-1-1c', '1-1 連比例（3）連比例式的運算與應用 課後檢核',
           '依九上課本 1-1 p.14–19（例 5、例 6、例 7、隨堂與自我評量）自編換數字題', SLOTS)
