r"""3-2 幾何一致性檢查：每一題都由座標驗證「給定條件同時成立、答案由座標重算、條件足以決定答案、每個選項逐一判斷真假」。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2-geomcheck.py
範圍：課後檢核（g9-3-2a～f.py）、魔王戰（g9-3-2-raid.py）、回家作業（homework-src/g9-3-2.py）、課堂 IRS（content/lessons/g9-3-2*.json）。

1. 題庫與作業：出題函式在畫附圖的同時呼叫 L.rec(附圖的點, 給定條件, 所求, 答案)，所以下面驗證的座標就是附圖的座標。
   (a) 每個給定條件（長度、角度、面積、外心／內心／重心、中點、點在線段上、射線、平行、銳角／鈍角……）在座標上都成立；
   (b) 由座標重算所求，等於題目的答案；
   (c) 條件足以決定答案：從擾動過的座標出發，用最小平方法重新解出「所有條件都成立」的其他圖形（12 次，擾動由小到大），
       每一個解算出來的所求都要和答案相同；不同就代表條件不足（例如少了「在內部」「是鈍角」「射線」）。
   (d) 四選一：數值選項逐一和重算的答案比較，恰有一個相等，而且就是標示的正解；
       文字選項（定義、位置、理由）用下面的判斷函式逐一在樣本三角形上計算真假，恰有一個為真。
2. 課堂 IRS：這裡依每一頁的題目數據自建座標（課本截圖不是從座標畫的），同樣做 (a)～(c)；
   單選／複選每個選項用判斷函式算真假，真的選項集合要等於 correct。
"""
import json
import math
import re
import sys
import types
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
problems = []
stats = dict(rec=0, rigid=0, opt_items=0, opts=0, lesson_items=0, lesson_single=0)


def bad(msg):
    problems.append(msg)


# ───────── 載入出題程式（共用同一個 lib，每次出題後把題目接到最後一筆紀錄上） ─────────
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location('g932lib_geo', HERE / 'g9-3-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def _wrap(fn):
    def w(*a, **k):
        n = len(L.REC)
        out = fn(*a, **k)
        if len(L.REC) > n and isinstance(out, dict) and 'options' in out and 'item' not in L.REC[-1]:
            L.REC[-1]['item'] = out
        return out
    return w


for _n in dir(L):
    _f = getattr(L, _n)
    if isinstance(_f, types.FunctionType) and _f.__module__ == L.__name__ and _n not in ('rec', 'pt', 'hw', 'F'):
        setattr(L, _n, _wrap(_f))


def run(path, edits, extra=None):
    src = path.read_text(encoding='utf8')
    for a, b in edits:
        assert a in src, (path.name, a)
        src = src.replace(a, b)
    g = dict(__name__='geomcheck', __file__=str(path), __LIB__=L, **(extra or {}))
    exec(compile(src, str(path), 'exec'), g)
    return g


LIBLOAD = ('_spec.loader.exec_module(L)', 'L = __LIB__')
SRC = {}
MODS = {}
for x in 'abcdef':
    n0 = len(L.REC)
    g = run(HERE / f'g9-3-2{x}.py', [LIBLOAD])
    MODS[f'g9-3-2{x}'] = types.SimpleNamespace(**g)
    for r in L.REC[n0:]:
        r['src'] = f'課後檢核 {x}'
n0 = len(L.REC)
raid = run(HERE / 'g9-3-2-raid.py', [("MODS = {f'g9-3-2{x}': load(f'g9-3-2{x}') for x in 'abcdef'}", 'MODS = __MODS__')], dict(__MODS__=MODS))
raid['cards'] = _wrap(raid['cards'])
raid_items = [v for _, v in raid['new_attack']()] + [v for _, v in raid['new_shield']()] + [v for _, v in raid['new_ultimate']()]
for r in L.REC[n0:]:
    r['src'] = '魔王戰'
n0 = len(L.REC)
run(ROOT / 'scripts/homework-src/g9-3-2.py', [LIBLOAD])
for r in L.REC[n0:]:
    r['src'] = '作業'


# ───────── 幾何計算 ─────────
def V(p):
    return np.array(p, dtype=float)


def dist(p, q):
    return float(np.linalg.norm(V(p) - V(q)))


def angle(x, v, y):
    a, b = V(x) - V(v), V(y) - V(v)
    c = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def area(*ps):
    s = 0.0
    for i in range(len(ps)):
        p, q = V(ps[i]), V(ps[(i + 1) % len(ps)])
        s += p[0] * q[1] - q[0] * p[1]
    return abs(s) / 2


def cross(o, a, b):
    a, b = V(a) - V(o), V(b) - V(o)
    return float(a[0] * b[1] - a[1] * b[0])


def line_dist(p, a, b):
    return abs(cross(a, b, p)) / dist(a, b)


def meet(p1, d1, p2, d2):
    """兩直線 p1+t d1、p2+s d2 的交點。"""
    M = np.array([[d1[0], -d2[0]], [d1[1], -d2[1]]], dtype=float)
    t = np.linalg.solve(M, V(p2) - V(p1))[0]
    return V(p1) + t * V(d1)


def perp(d):
    return np.array([-d[1], d[0]])


def circ(A, B, C):
    """兩條中垂線的交點。"""
    A, B, C = V(A), V(B), V(C)
    return meet((A + B) / 2, perp(B - A), (B + C) / 2, perp(C - B))


def bis_dir(v, a, b):
    u = (V(a) - V(v)) / np.linalg.norm(V(a) - V(v))
    w = (V(b) - V(v)) / np.linalg.norm(V(b) - V(v))
    return u + w


def inc(A, B, C):
    """兩條內角平分線的交點。"""
    return meet(A, bis_dir(A, B, C), B, bis_dir(B, A, C))


def cen(A, B, C):
    """兩條中線的交點。"""
    A, B, C = V(A), V(B), V(C)
    return meet(A, (B + C) / 2 - A, B, (A + C) / 2 - B)


def ortho(A, B, C):
    A, B, C = V(A), V(B), V(C)
    return meet(A, perp(C - B), B, perp(C - A))


def inside(p, A, B, C, eps=1e-7):
    s = [cross(A, B, p), cross(B, C, p), cross(C, A, p)]
    return all(x > eps for x in s) or all(x < -eps for x in s)


def on_boundary(p, A, B, C, eps=1e-7):
    for a, b in ((A, B), (B, C), (C, A)):
        if abs(cross(a, b, p)) / dist(a, b) < eps and np.dot(V(p) - V(a), V(b) - V(a)) >= -eps and np.dot(V(p) - V(b), V(a) - V(b)) >= -eps:
            return True
    return False


def circumR(A, B, C):
    return dist(circ(A, B, C), A)


def inr(A, B, C):
    return line_dist(inc(A, B, C), A, B)


def num(x):
    if isinstance(x, (tuple, list)):
        return tuple(num(t) for t in x)
    if isinstance(x, str):
        return x
    return float(x)


def eq(a, b, tol=1e-6):
    if isinstance(a, tuple) or isinstance(b, tuple):
        return isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and all(eq(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ───────── 條件與所求 ─────────
def residuals(P, given):
    """每個條件的殘差（等式＝0；不等式用折線，滿足時為 0）。"""
    out = []
    for g in given:
        k = g[0]
        if k == 'len':
            out.append(dist(P[g[1]], P[g[2]]) - g[3])
        elif k == 'ang':
            out.append((angle(P[g[1]], P[g[2]], P[g[3]]) - float(g[4])) / 10)
        elif k == 'area':
            out.append(area(*[P[n] for n in g[1:-1]]) - float(g[-1]))
        elif k == 'perim':
            ps = [P[n] for n in g[1:-1]]
            out.append(sum(dist(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))) - float(g[-1]))
        elif k == 'R':
            out.append(circumR(P['A'], P['B'], P['C']) - float(g[1]))
        elif k == 'r':
            out.append(inr(P['A'], P['B'], P['C']) - float(g[1]))
        elif k in ('isO', 'isI', 'isG'):
            f = dict(isO=circ, isI=inc, isG=cen)[k]
            out += list(V(P[g[1]]) - f(P['A'], P['B'], P['C']))
        elif k == 'mid':
            out += list(V(P[g[1]]) - (V(P[g[2]]) + V(P[g[3]])) / 2)
        elif k == 'on':  # 點在線段上
            p, a, b = P[g[1]], P[g[2]], P[g[3]]
            out.append(cross(a, b, p) / dist(a, b))
            t = np.dot(V(p) - V(a), V(b) - V(a)) / dist(a, b) ** 2
            out.append(min(0.0, t) + max(0.0, t - 1))
        elif k == 'col':
            ps = [P[n] for n in g[1:]]
            for i in range(len(ps) - 2):
                out.append(cross(ps[i], ps[i + 1], ps[i + 2]) / max(dist(ps[i], ps[i + 2]), 1e-9))
        elif k == 'ray':  # 由 g1 經 g2 延長到 g3：g3＝g1＋t(g2－g1)，t＞1
            b, gq, e = P[g[1]], P[g[2]], P[g[3]]
            out.append(cross(b, gq, e) / dist(b, gq))
            t = np.dot(V(e) - V(b), V(gq) - V(b)) / dist(b, gq) ** 2
            out.append(min(0.0, t - 1 - 1e-3))
        elif k == 'par':
            d1, d2 = V(P[g[2]]) - V(P[g[1]]), V(P[g[4]]) - V(P[g[3]])
            out.append(float(d1[0] * d2[1] - d1[1] * d2[0]) / (np.linalg.norm(d1) * np.linalg.norm(d2)))
        elif k == 'ratio':  # |g1g2|＝k|g3g4|
            out.append(dist(P[g[1]], P[g[2]]) - g[5] * dist(P[g[3]], P[g[4]]))
        elif k == 'sim':  # △g1g2g3 ∼ △g4g5g6（依順序對應），相似比 g7
            a, b = g[1:4], g[4:7]
            for i in range(3):
                out.append(dist(P[a[i]], P[a[(i + 1) % 3]]) - g[7] * dist(P[b[i]], P[b[(i + 1) % 3]]))
        elif k == 'pg':
            out += list(V(P[g[1]]) + V(P[g[3]]) - V(P[g[2]]) - V(P[g[4]]))
        elif k == 'kind':  # acute
            mx = max(angle(P['B'], P['A'], P['C']), angle(P['A'], P['B'], P['C']), angle(P['A'], P['C'], P['B']))
            out.append(max(0.0, mx - 89.9) / 10)
        elif k == 'obtuse':
            n = g[1]
            o = [m for m in 'ABC' if m != n]
            out.append(min(0.0, angle(P[o[0]], P[n], P[o[1]]) - 90.1) / 10)
        elif k == 'acuteA':
            n = g[1]
            o = [m for m in 'ABC' if m != n]
            out.append(max(0.0, angle(P[o[0]], P[n], P[o[1]]) - 89.9) / 10)
        elif k == 'dist':
            out.append(line_dist(P[g[1]], P[g[2]], P[g[3]]) - g[4] if g[2] != g[3] else dist(P[g[1]], P[g[2]]) - g[4])
        elif k == 'concyc':  # g1 是圓心，其餘點在圓上
            out += [dist(P[g[1]], P[n]) - dist(P[g[1]], P[g[2]]) for n in g[3:]]
        elif k == 'onbis':  # P 在 AB 的中垂線上
            p, a, b = V(P[g[1]]), V(P[g[2]]), V(P[g[3]])
            out.append(float(np.dot(p - (a + b) / 2, b - a)) / np.linalg.norm(b - a))
        elif k == 'onangbis':  # P 在 ∠(g2 g3 g4)（頂點 g3）的平分線上、角的內部
            p, a, v, c = P[g[1]], P[g[2]], P[g[3]], P[g[4]]
            out.append((angle(a, v, p) - angle(p, v, c)) / 10)
            out.append(max(0.0, angle(a, v, p) + angle(p, v, c) - angle(a, v, c) - 1e-6))
        else:
            raise KeyError(k)
    return out


def ask_value(P, ask):
    k = ask[0]
    if k == 'len':
        return dist(P[ask[1]], P[ask[2]])
    if k == 'ang':
        return angle(P[ask[1]], P[ask[2]], P[ask[3]])
    if k == 'area':
        return area(*[P[n] for n in ask[1:]])
    if k == 'perim':
        ps = [P[n] for n in ask[1:]]
        return sum(dist(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps)))
    if k == 'dist':
        return line_dist(P[ask[1]], P[ask[2]], P[ask[3]])
    if k == 'R':
        return circumR(P['A'], P['B'], P['C'])
    if k == 'r':
        return inr(P['A'], P['B'], P['C'])
    if k == 'R+r':
        return circumR(P['A'], P['B'], P['C']) + inr(P['A'], P['B'], P['C'])
    if k == '2R':
        return 2 * dist(P['O'], P['A'])
    if k == 'opos':
        A, B, C = P['A'], P['B'], P['C']
        O = circ(A, B, C)
        if on_boundary(O, A, B, C, 1e-6):
            return '斜邊的中點'
        return '內部' if inside(O, A, B, C) else '外部'
    if k == 'twoA':  # 圓心 O、弦 BC：A 在兩段弧上的圓周角
        O, B, C = V(P['O']), V(P['B']), V(P['C'])
        rr = dist(O, B)
        u = (B + C) / 2 - O
        u = u / np.linalg.norm(u)
        return tuple(sorted((angle(B, O - rr * u, C), angle(B, O + rr * u, C))))
    if k == 'angdiff':
        return abs(angle(P[ask[1]], P[ask[2]], P[ask[3]]) - angle(P[ask[4]], P[ask[5]], P[ask[6]]))
    if k == 'ratio3':
        a = [area(*[P[c] for c in t]) for t in ask[1:]]
        return tuple(x / a[0] for x in a)
    if k == 'aratio':
        return area(*[P[c] for c in ask[1]]) / area(*[P[c] for c in ask[2]])
    if k == 'sumlen':
        return sum(dist(P[t[0]], P[t[1]]) for t in ask[1:])
    if k == 'arcnotA':  # 外接圓上不含 A 的弧 BC 的度數（由圓心 O 和三點位置算）
        O, A, B, C = (V(P[n]) for n in 'OABC')
        central = angle(B, O, C)
        same_side = np.sign(cross(B, C, A)) == np.sign(cross(B, C, O))
        with_A = 360 - central if same_side else central
        return 360 - with_A
    if k == 'angsum':
        return ask[1] * sum(angle(P[t[0]], P[t[1]], P[t[2]]) for t in ask[2:])
    raise KeyError(k)


def norm_answer(ask, ans):
    if ask[0] == 'ratio3':
        a = num(ans)
        return tuple(x / a[0] for x in a)
    if ask[0] == 'twoA':
        return tuple(sorted(num(ans)))
    if ask[0] == 'opos':
        return ans
    return num(ans)


def names_in(given, ask):
    ns = set()
    for g in list(given) + ([ask] if ask else []):
        for t in g[1:]:
            if isinstance(t, str) and re.fullmatch(r'[A-Z]+', t):
                ns |= set(t)
    if any(g[0] in ('isO', 'isI', 'isG', 'kind', 'R', 'r') for g in given) or (ask and ask[0] in ('R', 'r', 'R+r', 'opos')):
        ns |= set('ABC')
    if ask and ask[0] == 'arcnotA':
        ns |= set('OABC')
    return ns


def features(Q, names):
    """圖形上所有具名的量（d:兩點距離、a:角（頂點在中間）、S:三點圍成的面積、R、r、S、P），用來找「條件決定了哪些量」。"""
    import itertools
    out = {}
    for a, b in itertools.combinations(sorted(names), 2):
        out['d:' + a + b] = dist(Q[a], Q[b])
    for a, v, b in itertools.permutations(sorted(names), 3):
        if a < b and dist(Q[a], Q[v]) > 1e-9 and dist(Q[b], Q[v]) > 1e-9:
            out['a:' + a + v + b] = angle(Q[a], Q[v], Q[b])
    for t in itertools.combinations(sorted(names), 3):
        out['S:' + ''.join(t)] = area(*[Q[n] for n in t])
    if all(n in names for n in 'ABC'):
        out.update(R=circumR(Q['A'], Q['B'], Q['C']), r=inr(Q['A'], Q['B'], Q['C']), P=dist(Q['A'], Q['B']) + dist(Q['B'], Q['C']) + dist(Q['C'], Q['A']))
        # 不分標籤的三邊（由小到大）：兩股誰叫 AC、誰叫 BC 由解決定，重解時可能互換
        for i, v in enumerate(sorted([dist(Q['A'], Q['B']), dist(Q['B'], Q['C']), dist(Q['C'], Q['A'])])):
            out[f'd:#{i + 1}'] = v
    return out


def qname(g):
    """條件或所求的具名量（和 features 的名稱一致）；沒有對應的回傳 None。"""
    k = g[0]
    if k == 'len':
        return 'd:' + ''.join(sorted(g[1] + g[2]))
    if k == 'ang':
        a, v, b = g[1], g[2], g[3]
        return 'a:' + min(a, b) + v + max(a, b)
    if k == 'area':
        pts = [x for x in g[1:] if isinstance(x, str)]
        return 'S:' + ''.join(sorted(pts)) if len(pts) == 3 else 'S4:' + ''.join(sorted(pts))
    if k in ('R', 'r'):
        return k
    if k == 'perim':
        return 'P' if [x for x in g[1:] if isinstance(x, str)] == ['A', 'B', 'C'] else None
    return None


def check_record(r, where):
    P = {k: V(v) for k, v in r['P'].items()}
    given, ask = r['given'], r['ask']
    need = names_in(given, ask)
    miss = need - set(P)
    if miss:
        bad(f'{where}：條件用到的點 {sorted(miss)} 不在附圖的座標裡')
        return
    res = residuals(P, given)
    if res and max(abs(x) for x in res) > 1e-6:
        bad(f'{where}：給定條件在附圖座標上不成立（最大誤差 {max(abs(x) for x in res):.3g}）：{given}')
        return
    if not ask:
        return
    got, want = ask_value(P, ask), norm_answer(ask, r['answer'])
    if not eq(num(got), want, 1e-5):
        bad(f'{where}：由座標重算 {ask} ＝ {got}，題目答案 {want}')
        return
    # (c) 條件是否決定答案
    names = sorted(need)
    x0 = np.concatenate([P[n] for n in names])
    scale = max(1.0, float(np.ptp(x0)))
    rng = np.random.default_rng(abs(hash(where)) % (2 ** 32))

    def f(x):
        Q = dict(P)
        for i, n in enumerate(names):
            Q[n] = x[2 * i:2 * i + 2]
        try:
            return np.array(residuals(Q, given), dtype=float)
        except (np.linalg.LinAlgError, ZeroDivisionError, ValueError):
            return np.full(len(res), 1e3)

    base_f = features(P, names)
    fkeys = sorted(base_f)
    base_v = np.array([base_f[k] for k in fkeys])
    sols = []
    for trial in range(12):  # 擾動由小到大（大擾動可以把頂點推到另一側，找出另一種位置的圖形）
        x = x0 + rng.normal(0, (0.15, 0.5, 1.0, 1.5)[trial % 4] * scale, size=x0.shape)
        try:
            sol = least_squares(f, x, xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=4000)
        except (np.linalg.LinAlgError, ValueError):
            continue
        if np.max(np.abs(f(sol.x))) > 1e-8:
            continue
        Q = dict(P)
        for i, n in enumerate(names):
            Q[n] = sol.x[2 * i:2 * i + 2]
        A_, B_, C_ = (Q.get(n) for n in 'ABC')
        if A_ is not None and B_ is not None and C_ is not None and area(A_, B_, C_) < 1e-6 * scale ** 2:
            continue
        try:
            g2 = num(ask_value(Q, ask))
        except (np.linalg.LinAlgError, ZeroDivisionError, ValueError, KeyError):
            continue
        stats['rigid'] += 1
        fq = features(Q, names)
        sols.append(np.array([fq.get(k, np.nan) for k in fkeys]))
        if not eq(g2, want, 1e-4):
            bad(f'{where}：條件不足以決定答案：另一個符合全部條件的圖形算出 {ask} ＝ {g2}（題目答案 {want}）；條件 {given}')
            return
    # 條件決定的量：每一個重解的圖形都相同（至少 3 個解）。同卷互給答案的檢查用它判斷「A 題的條件是否已經決定了 B 題的量」
    if len(sols) >= 3:
        M = np.array(sols)
        same_all = np.all(np.abs(M - base_v) <= 1e-4 * np.maximum(1, np.abs(base_v)), axis=0)
        r['det'] = {k: round(float(v), 4) for k, v, ok in zip(fkeys, base_v, same_all) if ok and v > 1e-6}
        r['gq'] = {qname(g): round(float(g[-1]), 4) for g in given if qname(g) and not isinstance(g[-1], str)}
        an = qname(ask) if ask else None
        r['aq'] = [an, round(float(num(r['answer'])), 4)] if an and not isinstance(num(r['answer']), (tuple, str)) else None


# ───────── 文字選項的判斷 ─────────
def T_ang(a, b, base=6.0):
    c = 180 - a - b
    s = base / math.sin(math.radians(a))
    AB = s * math.sin(math.radians(c))
    return dict(A=V((AB * math.cos(math.radians(b)), AB * math.sin(math.radians(b)))), B=V((0, 0)), C=V((base, 0)))


def T_sides(a, b, c):
    """BC＝a、CA＝b、AB＝c。"""
    x = (c * c - b * b + a * a) / (2 * a)
    return dict(A=V((x, math.sqrt(c * c - x * x))), B=V((0, 0)), C=V((a, 0)))


SAMPLES = dict(acute=T_sides(7, 8, 6), right=T_ang(90, 35), obtuse=T_ang(118, 30), equi=T_sides(5, 5, 5), iso=T_sides(6, 5, 5), obt2=T_ang(100, 50))
SCALENE = ('acute', 'right', 'obtuse', 'obt2')


def W(T):
    A, B, C = T['A'], T['B'], T['C']
    w = dict(A=A, B=B, C=C, O=circ(A, B, C), I=inc(A, B, C), G=cen(A, B, C), H=ortho(A, B, C))
    w['sides'] = [(A, B), (B, C), (C, A)]
    return w


def eqd_vertices(p, w):
    d = [dist(p, w[n]) for n in 'ABC']
    return max(d) - min(d) < 1e-7


def eqd_sides(p, w):
    d = [line_dist(p, a, b) for a, b in w['sides']]
    return max(d) - min(d) < 1e-7 and inside(p, w['A'], w['B'], w['C'])


def same(p, q):
    return p is not None and q is not None and dist(p, q) < 1e-7


def longest_mid(w):
    a, b = max(w['sides'], key=lambda s: dist(*s))
    return (a + b) / 2


def max_angle_vertex(w):
    A, B, C = w['A'], w['B'], w['C']
    return max(((A, angle(B, A, C)), (B, angle(A, B, C)), (C, angle(A, C, B))), key=lambda t: t[1])[0]


def centroid_mass(w, n=240):
    """均勻三角板的質心（數值積分，和「三中線交點」的作圖分開算）。"""
    A, B, C = w['A'], w['B'], w['C']
    s, m = np.zeros(2), 0
    for i in range(n):
        for j in range(n - i):
            u, v = (i + 1 / 3) / n, (j + 1 / 3) / n
            s += A + u * (B - A) + v * (C - A)
            m += 1
            if i + j < n - 1:
                u2, v2 = (i + 2 / 3) / n, (j + 2 / 3) / n
                s += A + u2 * (B - A) + v2 * (C - A)
                m += 1
    return s / m


def foot_line(p, a, b):
    d = V(b) - V(a)
    return V(a) + np.dot(V(p) - V(a), d) / np.dot(d, d) * d


def where_pt(p, w):
    if on_boundary(p, w['A'], w['B'], w['C'], 1e-6):
        return '邊上'
    return '內部' if inside(p, w['A'], w['B'], w['C']) else '外部'


def allS(pred, keys=tuple(SAMPLES)):
    return all(pred(W(SAMPLES[k])) for k in keys)


def anyS(pred, keys=tuple(SAMPLES)):
    return any(pred(W(SAMPLES[k])) for k in keys)


# 作圖方法 → 交點（用兩條線實際求交點）
CONSTRUCT = {
    'perpbis': lambda w: circ(w['A'], w['B'], w['C']),
    'bis': lambda w: inc(w['A'], w['B'], w['C']),
    'med': lambda w: cen(w['A'], w['B'], w['C']),
    'alt': lambda w: ortho(w['A'], w['B'], w['C']),
    'longmid': longest_mid,
    'maxvertex': max_angle_vertex,
    'ACmid': lambda w: (w['A'] + w['C']) / 2,
    'anyinside': lambda w: 0.6 * w['A'] + 0.3 * w['B'] + 0.1 * w['C'],
    'medial': lambda w: 0.5 * w['A'] + 0.3 * w['B'] + 0.2 * w['C'],  # 中點三角形裡的一點（不是單一確定點）
}
TASK = {'vert': eqd_vertices, 'side': eqd_sides, 'mass': lambda p, w: same(p, centroid_mass(w))}


def task_opt(task, method, keys=tuple(SAMPLES)):
    return allS(lambda w: TASK[task](CONSTRUCT[method](w), w), keys)


def chord_world():
    """圓心 (0,0)、半徑 5，三條不等長的弦；三弦所在直線圍成三角形。"""
    pts = lambda deg: V((5 * math.cos(math.radians(deg)), 5 * math.sin(math.radians(deg))))  # noqa: E731
    ch = [(pts(100), pts(200)), (pts(225), pts(315)), (pts(-10), pts(60))]
    lens = [dist(*c) for c in ch]
    assert len({round(x, 6) for x in lens}) == 3
    T = [meet(ch[i][0], ch[i][1] - ch[i][0], ch[(i + 1) % 3][0], ch[(i + 1) % 3][1] - ch[(i + 1) % 3][0]) for i in range(3)]
    return dict(ch=ch, T=T, O=V((0, 0)))


def chord_ok(p):
    cw = chord_world()
    d = [line_dist(p, a, b) for a, b in cw['ch']]
    return max(d) - min(d) < 1e-7 and inside(p, *cw['T'])


def chord_opt(kind):
    cw = chord_world()
    A, B, C = cw['T']
    if kind == 'incenter':
        return chord_ok(inc(A, B, C))
    if kind == 'center':
        return chord_ok(cw['O'])
    if kind == 'midcirc':
        m = [(a + b) / 2 for a, b in cw['ch']]
        return chord_ok(circ(*m))
    if kind == 'longmid':
        a, b = max(cw['ch'], key=lambda c: dist(*c))
        return chord_ok((a + b) / 2)


def right_T():
    return W(T_ang(90, 35))  # ∠A＝90°（判斷函式只看「直角頂點對的斜邊」）


def tangent_points(w):
    I = w['I']
    return {k: foot_line(I, a, b) for k, (a, b) in zip(('AB', 'BC', 'CA'), w['sides'])}


def J_aconcur(opt):
    """已知 OA＝OB、OB＝OC，為什麼 O 在 AC 的中垂線上（理由要對所有三角形都成立）。"""
    if opt.startswith('因為 OA＋OC＝AC'):
        return allS(lambda w: abs(dist(w['O'], w['A']) + dist(w['O'], w['C']) - dist(w['A'], w['C'])) < 1e-7)
    if opt.startswith('因為 OA＝OC'):
        return allS(lambda w: abs(dist(w['O'], w['A']) - dist(w['O'], w['C'])) < 1e-7 and abs(np.dot(w['O'] - (w['A'] + w['C']) / 2, w['C'] - w['A'])) < 1e-7)
    if opt.startswith('因為 O 在三角形的裡面'):
        return allS(lambda w: inside(w['O'], w['A'], w['B'], w['C']))
    if opt.startswith('因為 ∠AOB＝∠BOC'):
        return allS(lambda w: abs(angle(w['A'], w['O'], w['B']) - angle(w['B'], w['O'], w['C'])) < 1e-6)


def J_dex8(opt):
    """例 8：∠B＝90° 的內切圓，切點 P 在 AB、R 在 AC。問「AP＝AR」的理由（理由的結論必須正好是 AP＝AR）。"""
    w = W(T_ang(50, 90))
    tp = tangent_points(w)
    P_, R_ = tp['AB'], tp['CA']
    AP_eq_AR = abs(dist(w['A'], P_) - dist(w['A'], R_)) < 1e-7
    if opt.startswith('圓外一點到圓的兩條切線段等長'):
        # A 在圓外、AP、AR 都是切線段（半徑垂直邊）→ 結論就是 AP＝AR
        return AP_eq_AR and dist(w['A'], w['I']) > inr(w['A'], w['B'], w['C']) and abs(np.dot(P_ - w['I'], w['B'] - w['A'])) < 1e-7
    if opt.startswith('角平分線上的點到兩邊等距'):
        return False  # 這句的結論是 IP＝IR（點到兩邊的距離），不是 AP＝AR
    if opt.startswith('外心到三頂點等距'):
        return False  # I 是內心，不是外心
    if opt.startswith('正方形的四邊等長'):
        return abs(angle(w['B'], w['A'], w['C']) - 90) < 1e-6  # 只有 A 是直角時 APIR 才是正方形


def judge_text(stem, opt, rec=None):
    """回傳 True／False；無法判斷回傳 None。"""
    o = re.sub(r'\s+', ' ', opt.replace('$', '').replace('\\overline', '').replace('\\angle ', '∠').replace('\\triangle ', '△')).strip()
    o = re.sub(r'\{([A-Z]+)\}', r'\1', o).replace('=', '＝')
    st = stem.replace('$', '')
    # —— 外心的位置（題目給兩個角）——
    if rec is not None and rec['ask'] and rec['ask'][0] == 'opos':
        P = {k: V(v) for k, v in rec['P'].items()}
        pos = ask_value(P, ('opos',))
        return {'三角形的內部': pos == '內部', '三角形的外部': pos == '外部', '最長邊的中點': pos == '斜邊的中點' and same(circ(P['A'], P['B'], P['C']), longest_mid(W(P))),
                '其中一個頂點上': any(same(circ(P['A'], P['B'], P['C']), P[n]) for n in 'ABC')}.get(o)
    if '外心的位置' in stem or re.search(r'∠A＝\d+.*∠B＝\d+', st.replace('\\angle ', '∠').replace('=', '＝').replace('^\\circ', '')) and o in ('三角形的內部', '三角形的外部', '最長邊的中點', '其中一個頂點上'):
        m = re.findall(r'angle ([AB])=(\d+)', stem)
        d = {k: int(v) for k, v in m}
        P = T_ang(d['A'], d['B'])
        rr = dict(P={k: tuple(v) for k, v in P.items()}, ask=('opos',))
        return judge_text(stem, opt, rr)
    # —— 只知道 ∠BOC：∠BAC 的可能值 ——
    m = re.search(r'angle BOC=(\d+)\^\\circ', stem)
    if m and ('或' in o or o.startswith('只有')):
        mm = int(m.group(1))
        O_, B_, C_ = V((0, 0)), V((math.cos(math.radians(270 - mm / 2)), math.sin(math.radians(270 - mm / 2)))), V((math.cos(math.radians(270 + mm / 2)), math.sin(math.radians(270 + mm / 2))))
        truth = ask_value(dict(O=O_, B=B_, C=C_), ('twoA',))
        vals = tuple(sorted(float(x) for x in re.findall(r'(\d+)\^\\circ', o)))
        return eq(vals, truth) if '或' in o else (len(vals) == 1 and len(truth) == 1 and eq(vals[0], truth[0]))
    # —— 「O／I 是哪三條線的交點」——
    fam = {'三邊的中垂線': 'perpbis', '三內角的角平分線': 'bis', '三邊上的高': 'alt', '三個頂點和對邊中點的連線': 'med', '三條中線': 'med'}
    if '是哪三條線的交點' in stem and o in fam:
        tgt = 'O' if '外心' in stem else 'I'
        return allS(lambda w: same(CONSTRUCT[fam[o]](w), w[tgt]))
    if 'G$ 是什麼點' in stem or 'G 是什麼點' in st:
        return {'重心（三中線的交點）': True, '外心（三中垂線的交點）': allS(lambda w: same(w['O'], w['G']), SCALENE),
                '內心（三角平分線的交點）': allS(lambda w: same(w['I'], w['G']), SCALENE), 'AB 的中點': allS(lambda w: same((w['A'] + w['B']) / 2, w['G']))}.get(o)
    # —— 一定成立 ——
    if '這個圓和三角形的三邊有什麼關係' in stem:
        def rel(w, kind):
            I, r = w['I'], inr(w['A'], w['B'], w['C'])
            return {'和三邊都相切': all(abs(line_dist(I, a, b) - r) < 1e-7 and on_boundary(foot_line(I, a, b), w['A'], w['B'], w['C']) for a, b in w['sides']),
                    '通過三個頂點': all(abs(dist(I, w[n]) - r) < 1e-7 for n in 'ABC'),
                    '和每一邊都交於兩點': all(line_dist(I, a, b) < r - 1e-7 for a, b in w['sides']),
                    '通過三邊的中點': all(abs(dist(I, (a + b) / 2) - r) < 1e-7 for a, b in w['sides'])}[kind]
        return allS(lambda w: rel(w, o)) if o in ('和三邊都相切', '通過三個頂點', '和每一邊都交於兩點', '通過三邊的中點') else None
    if '重心' in stem and '一定成立' in stem:
        GD = lambda w: dist(w['G'], (w['B'] + w['C']) / 2)  # noqa: E731
        return {'AG＝2GD': allS(lambda w: abs(dist(w['A'], w['G']) - 2 * GD(w)) < 1e-7), 'AG＝GD': allS(lambda w: abs(dist(w['A'], w['G']) - GD(w)) < 1e-7),
                'GD＝2AG': allS(lambda w: abs(GD(w) - 2 * dist(w['A'], w['G'])) < 1e-7), 'AG＝BG＝CG': allS(lambda w: eqd_vertices(w['G'], w))}.get(o)
    if '外心' in stem and '一定成立' in stem:
        return {'OA＝OB＝OC': allS(lambda w: eqd_vertices(w['O'], w)), 'AB＝BC＝CA': allS(lambda w: abs(dist(w['A'], w['B']) - dist(w['B'], w['C'])) < 1e-7),
                'O 到三邊的距離相等': allS(lambda w: max(line_dist(w['O'], a, b) for a, b in w['sides']) - min(line_dist(w['O'], a, b) for a, b in w['sides']) < 1e-7),
                '∠OAB＝∠OBC': allS(lambda w: abs(angle(w['O'], w['A'], w['B']) - angle(w['O'], w['B'], w['C'])) < 1e-6)}.get(o)
    if '內心' in stem and '一定成立' in stem:
        return {'I 到三邊的距離相等': allS(lambda w: eqd_sides(w['I'], w)), 'IA＝IB＝IC': allS(lambda w: eqd_vertices(w['I'], w)),
                'I 是 BC 上的高的中點': allS(lambda w: same(w['I'], (w['A'] + foot_line(w['A'], w['B'], w['C'])) / 2)),
                'AI 垂直 BC': allS(lambda w: abs(np.dot(w['I'] - w['A'], w['C'] - w['B'])) < 1e-7)}.get(o)
    if '最少要作幾條線' in stem:
        two_perp = allS(lambda w: eqd_vertices(circ(w['A'], w['B'], w['C']), w))  # 兩條中垂線的交點已經到三頂點等距
        return {'兩邊的中垂線（2 條）': two_perp, '三邊的中垂線都要作（3 條）': not two_perp, '一邊的中垂線（1 條）': False,  # 一條線上的點不唯一
                '兩個角的角平分線（2 條）': task_opt('vert', 'bis')}.get(o)
    # —— 找位置（到三頂點等距／到三邊等距／平衡點）——
    if '弦' in stem and '圍成' in stem:
        return {'延長三弦圍成三角形，取這個三角形的內心': chord_opt('incenter'), '取圓心，因為圓心到圓上每一點等距': chord_opt('center'),
                '取三條弦中點連成的三角形的外心': chord_opt('midcirc'), '取最長弦的中點': chord_opt('longmid')}.get(o)
    vert_opts = {'三角形裡面任何一點都可以': 'anyinside', '作三邊的中垂線，找它們的交點': 'perpbis', '作三個內角的角平分線，找交點': 'bis', '連三邊的中點，取中間的三角形': 'medial',
                 '作 AB、BC 的中垂線，取交點': 'perpbis', '作 ∠A、∠B 的角平分線，取交點': 'bis', '取三角形的重心': 'med', '取 AC 的中點': 'ACmid'}
    side_opts = {'內心（角平分線的交點）': 'bis', '外心（中垂線的交點）': 'perpbis', '最長邊的中點': 'longmid', '最大角的頂點': 'maxvertex',
                 '作兩個內角的角平分線，取交點': 'bis', '作兩邊的中垂線，取交點': 'perpbis', '連兩個頂點到對邊中點，取交點': 'med', '取最長邊的中點': 'longmid',
                 '作三邊的中垂線，找交點（外心）': 'perpbis', '連三個頂點和對邊中點，找交點': 'med', '找最長邊的中點': 'longmid', '作三個內角的角平分線，找交點': 'bis'}
    mass_opts = {'三個頂點和對邊中點連線的交點': 'med', '三邊中垂線的交點（外心）': 'perpbis', '三內角平分線的交點（內心）': 'bis', '最長邊的中點': 'longmid'}
    if '筆尖' in stem and o in mass_opts:
        return task_opt('mass', mass_opts[o], ('acute', 'obtuse'))
    if any(k in stem for k in ('帳篷', '營火', '共用一口井', '到三人', '到三戶')) and o in vert_opts:
        return task_opt('vert', vert_opts[o], SCALENE)
    if any(k in stem for k in ('遊戲場', '噴水池', '路燈', '三條邊界', '三條路', '三條直線')) and o in side_opts:
        return task_opt('side', side_opts[o], SCALENE)
    # —— 位置：特定三角形 ——
    if '118' in stem and '外心' in stem and '內心' in stem:
        w = W(T_ang(118, 30))
        po, pi = where_pt(w['O'], w), where_pt(w['I'], w)
        return {'O 在外部，I 在內部': (po, pi) == ('外部', '內部'), 'O、I 都在外部': (po, pi) == ('外部', '外部'),
                'O 在內部，I 在外部': (po, pi) == ('內部', '外部'), 'O、I 都在內部': (po, pi) == ('內部', '內部')}.get(o)
    if '直角' in stem and 'angle C=90' in stem and '外心' in stem and '內心' in stem:
        w = W(T_ang(35, 55))  # ∠C＝90°
        ABm = (w['A'] + w['B']) / 2
        return {'O 是斜邊 AB 的中點，I 在三角形內部': same(w['O'], ABm) and where_pt(w['I'], w) == '內部', 'O、I 都是 AB 的中點': same(w['O'], ABm) and same(w['I'], ABm),
                'O 在三角形外部，I 在內部': where_pt(w['O'], w) == '外部' and where_pt(w['I'], w) == '內部', 'I 是斜邊的中點，O 在內部': same(w['I'], ABm) and where_pt(w['O'], w) == '內部'}.get(o)
    if '外心與內心的敘述' in stem:
        return {'內心一定在三角形內部': allS(lambda w: where_pt(w['I'], w) == '內部'), '外心一定在三角形內部': allS(lambda w: where_pt(w['O'], w) == '內部'),
                '內心到三頂點等距離': allS(lambda w: eqd_vertices(w['I'], w)), '外心到三邊等距離': allS(lambda w: max(line_dist(w['O'], a, b) for a, b in w['sides']) - min(line_dist(w['O'], a, b) for a, b in w['sides']) < 1e-7)}.get(o)
    if '一定在三角形的內部' in stem:
        grp = {'內心和重心': 'IG', '外心和內心': 'OI', '外心和重心': 'OG', '外心、內心、重心都是': 'OIG'}.get(o)
        return grp and allS(lambda w: all(where_pt(w[c], w) == '內部' for c in grp))
    # —— 三個「心」的性質（魔王戰）——
    if stem.startswith('下列哪一個敘述正確'):
        def ratio_bis(w):
            A, I = w['A'], w['I']
            F = meet(A, I - A, w['B'], w['C'] - w['B'])
            return abs(dist(A, I) / dist(I, F) - 2) < 1e-6
        return {'重心把每一條中線分成 2：1': allS(lambda w: abs(dist(w['A'], w['G']) / dist(w['G'], (w['B'] + w['C']) / 2) - 2) < 1e-7),
                '內心把每一條角平分線分成 2：1': allS(ratio_bis), '外心到三邊等距離': allS(lambda w: max(line_dist(w['O'], a, b) for a, b in w['sides']) - min(line_dist(w['O'], a, b) for a, b in w['sides']) < 1e-7),
                '重心到三頂點等距離': allS(lambda w: eqd_vertices(w['G'], w))}.get(o)
    if '可能落在三角形的一邊上' in stem:
        on = {c: anyS(lambda w: where_pt(w[c], w) == '邊上') for c in 'OIG'}
        return {'外心': on['O'], '內心': on['I'], '重心': on['G'], '三個都不可能': not any(on.values())}.get(o)
    if stem.startswith('正三角形的外心、內心、重心'):
        w = W(SAMPLES['equi'])
        oi, ig, og = same(w['O'], w['I']), same(w['I'], w['G']), same(w['O'], w['G'])
        return {'三個是同一點': oi and ig, '三個都不同': not (oi or ig or og), '只有外心和內心重合': oi and not ig, '只有內心和重心重合': ig and not oi}.get(o)
    if 'AG＝BG＝CG」' in stem:
        eqv = {k: eqd_vertices(W(SAMPLES[k])['G'], W(SAMPLES[k])) for k in SAMPLES}
        return {'不一定，正三角形時才相等': eqv['equi'] and not all(eqv[k] for k in SCALENE), '對，重心到三頂點等距': all(eqv.values()),
                '對，因為 AG：GD＝2：1': all(eqv.values()), '一定不相等': not any(eqv.values())}.get(o)
    if '內心到其三頂點等距離」' in stem:
        claim = allS(lambda w: eqd_vertices(w['I'], w))
        return {'錯，內心到三邊等距離': (not claim) and allS(lambda w: eqd_sides(w['I'], w)), '對，內心是內切圓的圓心': claim,
                '對，只有直角三角形例外': claim is False and allS(lambda w: eqd_vertices(w['I'], w), ('acute', 'obtuse')),
                '錯，內心到三邊中點等距離': (not claim) and allS(lambda w: eqd_vertices(w['I'], dict(A=(w['A'] + w['B']) / 2, B=(w['B'] + w['C']) / 2, C=(w['C'] + w['A']) / 2)))}.get(o)
    # —— 判斷＋理由（分析題）——
    if '120' in stem and '內心在三角形的哪裡' in stem:
        w = W(T_ang(120, 30))
        pos = where_pt(w['I'], w)
        return {'內部': pos == '內部', '外部': pos == '外部', '邊上': pos == '邊上',
                '角平分線都在三角形裡面，交點也在裡面': allS(lambda w: inside(w['I'], w['A'], w['B'], w['C'])),
                '鈍角三角形的「心」都在外部': all(where_pt(W(SAMPLES[k])[c], W(SAMPLES[k])) == '外部' for k in ('obtuse', 'obt2') for c in 'OIG'),
                '內心到三頂點等距，所以在最長邊上': allS(lambda w: eqd_vertices(w['I'], w)), '內心是中垂線的交點': allS(lambda w: same(w['I'], w['O']), SCALENE)}.get(o)
    if 'angle C=90' in stem and '外心在哪裡' in stem:
        w = W(T_ang(35, 55))
        pos = '斜邊的中點' if same(w['O'], (w['A'] + w['B']) / 2) else where_pt(w['O'], w)
        return {'斜邊的中點': pos == '斜邊的中點', '三角形內部': pos == '內部', '三角形外部': pos == '外部',
                '斜邊所對的圓周角是直角，斜邊是外接圓的直徑': abs(dist(w['A'], w['B']) - 2 * dist(w['O'], w['A'])) < 1e-7,
                '直角三角形的斜邊最長，外心要離它最遠': line_dist(w['O'], w['A'], w['B']) >= max(line_dist(w['O'], a, b) for a, b in w['sides']) - 1e-9 and line_dist(w['O'], w['A'], w['B']) > 1e-7,
                '外心到三邊等距，所以一定落在斜邊上': max(line_dist(w['O'], a, b) for a, b in w['sides']) - min(line_dist(w['O'], a, b) for a, b in w['sides']) < 1e-7,
                '外心一定在三角形內部，只是靠近斜邊': where_pt(w['O'], w) == '內部'}.get(o)
    if '△GBC 的面積一定是' in st.replace('\\triangle ', '△'):
        third = allS(lambda w: abs(area(w['G'], w['B'], w['C']) / area(w['A'], w['B'], w['C']) - 1 / 3) < 1e-7)
        never = not anyS(lambda w: abs(area(w['G'], w['B'], w['C']) / area(w['A'], w['B'], w['C']) - 1 / 3) < 1e-7)
        return {'一定是': third, '不一定': not third and not never, '一定不是': never,
                'G 到底邊的距離是 A 到底邊的 \\frac{1}{3}': allS(lambda w: abs(line_dist(w['G'], w['B'], w['C']) / line_dist(w['A'], w['B'], w['C']) - 1 / 3) < 1e-7),
                '是 △IBC 才一定占 \\frac{1}{3}': allS(lambda w: abs(area(w['I'], w['B'], w['C']) / area(w['A'], w['B'], w['C']) - 1 / 3) < 1e-7),
                '要看 BC 是不是三角形的最長邊': len({round(area(W(SAMPLES[k])['G'], W(SAMPLES[k])['B'], W(SAMPLES[k])['C']) / area(SAMPLES[k]['A'], SAMPLES[k]['B'], SAMPLES[k]['C']), 9) for k in SAMPLES}) > 1,
                '重心到三邊等距，三塊的高都一樣': allS(lambda w: max(line_dist(w['G'], a, b) for a, b in w['sides']) - min(line_dist(w['G'], a, b) for a, b in w['sides']) < 1e-7)}.get(o)
    return None


# ───────── 數值選項 ─────────
def parse_val(t):
    s = t.replace('$', '').replace('公分', '').replace('^\\circ', '').replace('°', '').replace(' ', '').replace('\\text{平方公分}', '')
    s = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'(\1)/(\2)', s)
    s = re.sub(r'(\d+)\\sqrt\{(\d+)\}', r'\1*math.sqrt(\2)', s)
    s = re.sub(r'\\sqrt\{(\d+)\}', r'math.sqrt(\1)', s)
    s = s.replace('√', '*math.sqrt').replace('：', ':')
    if re.fullmatch(r'[\d.]+(:[\d.]+)+', s):
        return tuple(float(x) for x in s.split(':'))
    if not re.fullmatch(r'[\d.+\-*/()a-z]*', s) or not s:
        return None
    try:
        return float(eval(s, {'math': math}))
    except Exception:  # noqa: BLE001
        return None


def check_options(item, where, rec=None, want=None):
    stats['opt_items'] += 1
    opts = item['options']
    texts = [o[0] for o in opts]
    truth = []
    for i, o in enumerate(opts):
        t = texts[i]
        if item['kind'] in ('value', 'form') and want is not None and not isinstance(want, (str, tuple)):
            v = float(o[1])
            pv = parse_val(t)
            if pv is not None and not isinstance(pv, tuple) and not eq(pv, v, 1e-6):
                bad(f'{where}：選項文字 {t} 的值 {pv} 和選項的值 {v} 不同')
            truth.append(eq(v, want, 1e-6) and (item['kind'] != 'form' or o[2]))
        elif rec is not None and rec['ask'] and rec['ask'][0] == 'ratio3':
            pv = parse_val(t)
            truth.append(isinstance(pv, tuple) and eq(tuple(x / pv[0] for x in pv), want))
        else:
            j = judge_text(item['stem'], t, rec)
            if j is None:
                bad(f'{where}：選項「{t}」沒有判斷函式')
                return
            truth.append(bool(j))
        stats['opts'] += 1
    if sum(truth) != 1 or not truth[0]:
        bad(f'{where}：選項判斷結果 {truth}（應恰有第 1 個為真）：{texts}')


def check_analysis(v, where):
    """分析題：『第 k 步錯＋改正值』的選項，改正值由座標重算；理由題用判斷函式。"""
    stats['opt_items'] += 1
    st = v['stem']
    m = re.search(r'angle A=(\d+)\^\\circ\$。小明', st)
    if m:  # 銳角外心 ∠BOC＝2∠A
        A = int(m.group(1))
        w = W(T_ang(A, 64))
        want = angle(w['B'], w['O'], w['C'])
    elif re.search(r'angle BAC=(\d+)\^\\circ\$。小華', st):
        A = int(re.search(r'angle BAC=(\d+)', st).group(1))
        w = W(T_ang(A, 30 if A >= 120 else 34))
        want = angle(w['B'], w['O'], w['C'])
    elif '小安' in st:
        A = int(re.search(r'angle A=(\d+)', st).group(1))
        w = W(T_ang(A, 58))
        want = angle(w['B'], w['I'], w['C'])
    elif '小傑' in st:
        a, b = (int(x) for x in re.search(r'兩股 \$(\d+)\$、\$(\d+)\$', st).groups())
        want = inr(V((0, a)), V((0, 0)), V((b, 0)))
    elif '小晴' in st:
        S = int(re.search(r'面積 \$(\d+)\$', st).group(1))
        T = T_sides(7, 8, 6)
        k = math.sqrt(S / area(*T.values()))
        A, B, C = (T[n] * k for n in 'ABC')
        G = cen(A, B, C)
        want = area(A, G, (A + C) / 2)
    else:
        for i, o in enumerate(v['options']):
            j = judge_text(st, o[0])
            if j is None:
                bad(f'{where}：選項「{o[0]}」沒有判斷函式')
                return
            if bool(j) != (i == 0):
                bad(f'{where}：選項「{o[0]}」判斷為 {j}')
            stats['opts'] += 1
        for i, o in enumerate(v['reason'] or []):
            j = judge_text(st, o[0])
            if j is None:
                bad(f'{where}：理由「{o[0]}」沒有判斷函式')
                return
            if bool(j) != (i == 0):
                bad(f'{where}：理由「{o[0]}」判斷為 {j}')
            stats['opts'] += 1
        return
    steps = [ln for ln in st.split('\n') if ln[:1] in '①②③④']
    marks = [re.match(r'第(.)步錯', o[0]).group(1) for o in v['options']]
    if len(set(marks)) != 4:
        bad(f'{where}：四個選項指的步驟有重複 {marks}')
    # 選項的改正值：取選項最後一個數
    truth = []
    for o in v['options']:
        nums_ = re.findall(r'(?<![\\\w])(\d+(?:/\d+)?)(?:\^\\circ)?\$?$', o[0].strip())
        val = eval(nums_[-1]) if nums_ else None
        truth.append(val is not None and eq(float(val), want, 1e-6))
        stats['opts'] += 1
    if truth != [True, False, False, False]:
        bad(f'{where}：改正值判斷 {truth}（座標重算 {want}）')
    if len(steps) != 4 or not marks[0] in '②③④':
        bad(f'{where}：步驟數或正解所指的步驟不對')


# ───────── 1. 題庫、魔王戰、作業 ─────────
seen = set()
for i, r in enumerate(L.REC):
    key = json.dumps([r['P'], r['given'], r['ask'], str(r['answer']), r['tag'], (r.get('item') or {}).get('stem')], default=str, ensure_ascii=False)
    if key in seen:
        continue
    seen.add(key)
    stats['rec'] += 1
    stem = (r.get('item') or {}).get('stem', '')
    where = f'{r["src"]}#{i}「{re.sub(r"[$]", "", stem)[:36]}」{r["tag"]}'
    check_record(r, where)
    it = r.get('item')
    if it and r['src'] != '作業':
        want = norm_answer(r['ask'], r['answer']) if r['ask'] else None
        check_options(it, where, r, want)

# 每一題「條件決定的量」輸出給 dupcheck／hwsample 判斷同卷互給答案（題目 id＝堂:題位#變式，課後檢核以 q: 開頭、作業以 hw: 開頭）
_det = {}
for x in 'abcdef':
    lid = f'g9-3-2{x}'
    q = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
    hwj = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    for r in L.REC:
        it = r.get('item')
        if not it or 'det' not in r:
            continue
        if r['src'] == f'課後檢核 {x}':
            for sl in q['slots']:
                for vi, v in enumerate(sl['variants']):
                    if v['stem'] == it['stem']:
                        _det[f'q:{lid}:{sl["id"]}#{vi}'] = dict(det=r['det'], gq=r['gq'], aq=r['aq'])
        elif r['src'] == '作業' and it.get('hw'):
            for sl in hwj['slots']:
                for vi, v in enumerate(sl['variants']):
                    if v['stem'].startswith(it['hw']['stem']):
                        _det[f'hw:{lid}:{sl["id"]}#{vi}'] = dict(det=r['det'], gq=r['gq'], aq=r['aq'])
(HERE / 'g9-3-2-determined.json').write_text(json.dumps(_det, ensure_ascii=False, indent=0) + chr(10), encoding='utf8')

for v in raid_items:
    if v.get('kind') == 'statement' and not any(r.get('item') is v for r in L.REC):
        check_options(v, f'魔王戰「{v["stem"][:30]}」')
for topic, vs, _ in raid['ANALYSIS']:
    for v in vs:
        check_analysis(v, f'魔王戰分析題「{topic}」')

# 題庫裡沒有幾何紀錄的題目（每一題都要有）
for lid, mod in MODS.items():
    for s in mod.SLOTS:
        for v in s['variants']:
            if not any(r.get('item') is v for r in L.REC):
                bad(f'{lid} {s["id"]}「{v["stem"][:30]}」沒有幾何紀錄（L.rec）')
for v in raid_items:  # 概念題（敘述選項、沒有圖形數據）已在上面逐一判斷選項
    if v.get('kind') != 'statement' and not any(r.get('item') is v for r in L.REC):
        bad(f'魔王戰「{v["stem"][:30]}」沒有幾何紀錄（L.rec）')


# ───────── 2. 課堂 IRS ─────────
def P_(**k):
    return {n: V(p) for n, p in k.items()}


def with_centers(T, *cs):
    T = dict(T)
    for c in cs:
        T[c] = dict(O=circ, I=inc, G=cen)[c](T['A'], T['B'], T['C'])
    return T


def mids(T, **m):
    T = dict(T)
    for n, (a, b) in m.items():
        T[n] = (T[a] + T[b]) / 2
    return T


def scaleT(T, k):
    return {n: p * k for n, p in T.items()}


def T_right_C(ac, bc):
    return dict(C=V((0, 0)), A=V((0, ac)), B=V((bc, 0)))


def T_med(ma, mb, mc):
    a = 2 / 3 * math.sqrt(2 * mb * mb + 2 * mc * mc - ma * ma)
    b = 2 / 3 * math.sqrt(2 * ma * ma + 2 * mc * mc - mb * mb)
    c = 2 / 3 * math.sqrt(2 * ma * ma + 2 * mb * mb - mc * mc)
    return T_sides(a, b, c)


def iso(leg, base):
    return T_sides(base, leg, leg)


S3 = math.sqrt(3)
_e1 = with_centers(T_ang(65, 60), 'O')
_ap2 = with_centers(T_ang(70, 50), 'O')
_ap1 = with_centers(T_ang(60, 50), 'O')
_b3p = with_centers(T_right_C(6 * S3, 6), 'O')
_cmp = with_centers(iso(30, 48), 'O', 'I')
_d6p = with_centers(T_right_C(6, 8), 'I')
_t13 = T_sides(14, 15, 13)


def _gmed(T):
    return with_centers(mids(T, D=('B', 'C'), E=('C', 'A'), F=('A', 'B')), 'G')


def _len_scale(T, a, b, target):
    return scaleT(T, target / dist(T[a], T[b]))


def _area_scale(T, target):
    return scaleT(T, math.sqrt(target / area(T['A'], T['B'], T['C'])))


_base = T_sides(7, 8, 6)
_pg = dict(A=V((0, 0)), B=V((9, 0)), C=V((12, 5)), D=V((3, 5)))
_pg['O'] = (_pg['A'] + _pg['C']) / 2
_pg['E'] = (_pg['B'] + _pg['C']) / 2
_pg['G'] = meet(_pg['A'], _pg['E'] - _pg['A'], _pg['B'], _pg['D'] - _pg['B'])
_pg = scaleT(_pg, 5 / dist(_pg['O'], _pg['G']))
_pg2 = dict(A=V((0, 0)), B=V((9, 0)), C=V((12, 5)), D=V((3, 5)))
_pg2['E'] = (_pg2['C'] + _pg2['D']) / 2
_pg2['G'] = meet(_pg2['A'], _pg2['E'] - _pg2['A'], _pg2['B'], _pg2['D'] - _pg2['B'])
_pg2 = scaleT(_pg2, math.sqrt(3 / area(_pg2['G'], _pg2['D'], _pg2['E'])))
_r10 = _gmed(dict(B=V((0, 0)), A=V((0, 8)), C=V((6, 0))))
_r12 = lambda ac: _gmed(dict(B=V((0, 0)), A=V((0, ac * 0.6)), C=V((ac * 0.8, 0))))  # noqa: E731
_ret_e2 = mids(_base, D=('B', 'C'), E=('C', 'A'))
_ret_e2['G'] = meet(_ret_e2['A'], _ret_e2['D'] - _ret_e2['A'], _ret_e2['B'], _ret_e2['E'] - _ret_e2['B'])
_ret_e2 = scaleT(_ret_e2, 11 / dist(_ret_e2['D'], _ret_e2['G']))
_cret = dict(A=V((0, 0)), B=V((10, 0)), C=V((10 * math.cos(math.radians(70)), 10 * math.sin(math.radians(70)))))
_cret['P'] = V((4 / math.sin(math.radians(35)) * math.cos(math.radians(35)), 4))

LESSON = {
    # id#小題: (點, 條件, 所求, 答案)
    'a-retrieve#1': (P_(A=(-3, 0), B=(3, 0), P=(0, math.sqrt(40))), [('onbis', 'P', 'A', 'B'), ('len', 'P', 'A', 7)], ('len', 'P', 'B'), 7),
    'a-retrieve#2': (with_centers(T_ang(35, 80), 'O'), [('isO', 'O'), ('ang', 'B', 'A', 'C', 35)], ('ang', 'B', 'O', 'C'), 70),
    'a-ex1#1': (_e1, [('ang', 'B', 'A', 'C', 65), ('isO', 'O'), ('kind', 'acute')], ('ang', 'B', 'O', 'C'), 130),
    'a-semi#1': (with_centers(T_ang(70, 55), 'O'), [('ang', 'B', 'A', 'C', 70), ('isO', 'O'), ('kind', 'acute')], ('ang', 'O', 'B', 'C'), 20),
    'a-ex1-practice#1': (_ap1, [('ang', 'A', 'O', 'C', 100), ('isO', 'O'), ('kind', 'acute')], ('ang', 'A', 'B', 'C'), 50),
    'a-ex1-practice#2': (_ap2, [('ang', 'A', 'O', 'C', 100), ('ang', 'A', 'B', 'O', 30), ('isO', 'O'), ('kind', 'acute')], ('ang', 'A', 'O', 'B'), 120),
    'a-ex1-practice#3': (_ap2, [('ang', 'A', 'O', 'C', 100), ('ang', 'A', 'B', 'O', 30), ('isO', 'O'), ('kind', 'acute')], ('ang', 'A', 'C', 'B'), 60),
    'b-retrieve#1': (with_centers(T_ang(48, 70), 'O'), [('ang', 'B', 'A', 'C', 48), ('isO', 'O'), ('kind', 'acute')], ('ang', 'B', 'O', 'C'), 96),
    'b-retrieve#2': (T_right_C(8, 15), [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'C', 8), ('len', 'B', 'C', 15)], ('len', 'A', 'B'), 17),
    'b-ex2#1': (with_centers(T_ang(110, 35), 'O'), [('ang', 'B', 'A', 'C', 110), ('isO', 'O')], ('arcnotA',), 220),
    'b-ex2-practice#1': (with_centers(T_ang(64, 50), 'O'), [('ang', 'B', 'O', 'C', 128), ('isO', 'O'), ('acuteA', 'A')], ('ang', 'B', 'A', 'C'), 64),
    'b-ex2-practice#2': (with_centers(T_ang(116, 30), 'O'), [('ang', 'B', 'O', 'C', 128), ('isO', 'O'), ('obtuse', 'A')], ('ang', 'B', 'A', 'C'), 116),
    'b-ex3#1': (T_right_C(8, 6), [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'C', 8), ('len', 'B', 'C', 6)], ('R',), 5),
    'b-ex3-practice#1': (_b3p, [('ang', 'A', 'C', 'B', 90), ('isO', 'O'), ('len', 'O', 'C', 6), ('len', 'B', 'C', 6)], ('area', 'A', 'B', 'C'), 18 * S3),
    'b-ex4#1': (iso(13, 24), [('len', 'A', 'B', 13), ('len', 'A', 'C', 13), ('len', 'B', 'C', 24)], ('R',), 16.9),
    'b-semi#1': (iso(13, 10), [('len', 'A', 'B', 13), ('len', 'A', 'C', 13), ('len', 'B', 'C', 10)], ('R',), 169 / 24),
    'b-ex4-practice#1': (iso(5, 6), [('len', 'A', 'B', 5), ('len', 'A', 'C', 5), ('len', 'B', 'C', 6)], ('R',), 25 / 8),
    'c-retrieve#1': (_cret, [('onangbis', 'P', 'B', 'A', 'C'), ('dist', 'P', 'A', 'B', 4)], ('dist', 'P', 'A', 'C'), 4),
    'c-retrieve#2': (T_ang(64, 50), [('ang', 'B', 'A', 'C', 64)], ('angsum', 1, ('A', 'B', 'C'), ('A', 'C', 'B')), 116),
    'c-retrieve#3': (T_ang(64, 50), [('ang', 'B', 'A', 'C', 64)], ('angsum', 0.5, ('A', 'B', 'C'), ('A', 'C', 'B')), 58),
    'c-compare#1': (_cmp, [('len', 'A', 'B', 30), ('len', 'A', 'C', 30), ('len', 'B', 'C', 48), ('isO', 'O'), ('isI', 'I'), ('dist', 'I', 'A', 'B', 8), ('len', 'O', 'A', 25)], ('dist', 'I', 'B', 'C'), 8),
    'c-compare#2': (_cmp, [('len', 'A', 'B', 30), ('len', 'A', 'C', 30), ('len', 'B', 'C', 48), ('isO', 'O'), ('isI', 'I'), ('dist', 'I', 'A', 'B', 8), ('len', 'O', 'A', 25)], ('len', 'O', 'C'), 25),
    'c-ex5#1': (with_centers(T_ang(80, 50), 'I'), [('ang', 'B', 'A', 'C', 80), ('isI', 'I')], ('ang', 'B', 'I', 'C'), 130),
    'c-semi#1': (with_centers(T_ang(50, 60), 'I'), [('ang', 'B', 'A', 'C', 50), ('isI', 'I')], ('ang', 'B', 'I', 'C'), 115),
    'c-ex5-practice#1': (with_centers(T_ang(100, 40), 'I'), [('ang', 'B', 'A', 'C', 100), ('isI', 'I')], ('ang', 'B', 'I', 'C'), 140),
    'c-ex5-practice#2': (with_centers(T_ang(120, 30), 'I'), [('ang', 'B', 'I', 'C', 150), ('isI', 'I')], ('ang', 'B', 'A', 'C'), 120),
    'd-retrieve#1': (with_centers(T_ang(64, 60), 'I'), [('ang', 'B', 'A', 'C', 64), ('isI', 'I')], ('ang', 'B', 'I', 'C'), 122),
    'd-retrieve#2': (P_(B=(0, 0), C=(14, 0), A=(2, 3)), [('len', 'B', 'C', 14), ('dist', 'A', 'B', 'C', 3)], ('area', 'A', 'B', 'C'), 21),
    'd-retrieve#3': (T_right_C(7, 24), [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'B', 25), ('len', 'A', 'C', 7)], ('len', 'B', 'C'), 24),
    'd-ex6-practice#1': (_d6p, [('ang', 'A', 'C', 'B', 90), ('len', 'A', 'B', 10), ('len', 'B', 'C', 8), ('isI', 'I')], ('area', 'A', 'B', 'I'), 10),
    'd-ex7#1': (T_sides(17, 15, 8), [('len', 'B', 'C', 17), ('len', 'C', 'A', 15), ('len', 'A', 'B', 8), ('perim', 'A', 'B', 'C', 40), ('r', 3)], ('area', 'A', 'B', 'C'), 60),
    'd-semi#1': (_t13, [('len', 'A', 'B', 13), ('len', 'B', 'C', 14), ('len', 'C', 'A', 15), ('area', 'A', 'B', 'C', 84)], ('r',), 4),
    'd-ex7-practice#1': (iso(10, 12), [('len', 'A', 'B', 10), ('len', 'A', 'C', 10), ('len', 'B', 'C', 12)], ('r',), 3),
    'd-ex8-practice#1': (dict(B=V((0, 0)), A=V((0, 10)), C=V((24, 0))), [('ang', 'A', 'B', 'C', 90), ('len', 'A', 'B', 10), ('len', 'A', 'C', 26)], ('r',), 4),
    'e-retrieve#1': (mids(_len_scale(_base, 'B', 'C', 26), M=('A', 'B'), N=('A', 'C')), [('mid', 'M', 'A', 'B'), ('mid', 'N', 'A', 'C'), ('len', 'B', 'C', 26)], ('len', 'M', 'N'), 13),
    'e-retrieve#2': (_ret_e2, [('sim', 'D', 'E', 'G', 'A', 'B', 'G', 0.5), ('len', 'D', 'G', 11)], ('len', 'A', 'G'), 22),
    'e-median#1': (_gmed(_len_scale(_gmed(_base), 'A', 'D', 15)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'D', 15)], ('len', 'A', 'G'), 10),
    'e-median#2': (_gmed(_len_scale(_gmed(_base), 'A', 'D', 15)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'D', 15)], ('len', 'G', 'D'), 5),
    'e-proof#1': (_gmed(_len_scale(_gmed(_base), 'A', 'D', 21)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'D', 21)], ('len', 'D', 'G'), 7),
    'e-ex#1': (_gmed(_len_scale(_gmed(_base), 'A', 'G', 56)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'G', 56)], ('len', 'G', 'D'), 28),
    'e-ex#2': (_gmed(_len_scale(_gmed(_base), 'A', 'G', 56)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('len', 'A', 'G', 56)], ('len', 'A', 'D'), 84),
    'e-semi#1': (_gmed(_len_scale(_gmed(_base), 'C', 'G', 34)), [('isG', 'G'), ('mid', 'F', 'A', 'B'), ('len', 'C', 'G', 34)], ('len', 'G', 'F'), 17),
    'e-semi#2': (_gmed(_len_scale(_gmed(_base), 'C', 'G', 34)), [('isG', 'G'), ('mid', 'F', 'A', 'B'), ('len', 'C', 'G', 34)], ('len', 'C', 'F'), 51),
    'e-practice#1': (_gmed(T_med(18, 12, 15)), [('isG', 'G'), ('mid', 'D', 'B', 'C'), ('mid', 'E', 'C', 'A'), ('mid', 'F', 'A', 'B'), ('len', 'A', 'D', 18), ('len', 'B', 'E', 12), ('len', 'C', 'F', 15)],
                     ('sumlen', 'AG', 'BG', 'CG'), 30),
    'f-retrieve#1': (_gmed(_len_scale(_gmed(_base), 'B', 'E', 27)), [('isG', 'G'), ('mid', 'E', 'C', 'A'), ('len', 'B', 'E', 27)], ('len', 'B', 'G'), 18),
    'f-retrieve#2': (mids(_area_scale(_base, 30), D=('B', 'C')), [('mid', 'D', 'B', 'C'), ('area', 'A', 'B', 'D', 15)], ('area', 'A', 'C', 'D'), 15),
    'f-ex9#1': (_gmed(_area_scale(_base, 36)), [('isG', 'G'), ('area', 'A', 'B', 'C', 36)], ('area', 'A', 'B', 'G'), 12),
    'f-ex9-practice#1': (_gmed(_base), [('isG', 'G'), ('mid', 'D', 'B', 'C')], ('aratio', 'GBD', 'ABC'), 1 / 6),
    'f-ex10#1': (_r10, [('ang', 'A', 'B', 'C', 90), ('len', 'A', 'B', 8), ('len', 'A', 'C', 10), ('mid', 'D', 'B', 'C'), ('mid', 'F', 'A', 'B'), ('col', 'A', 'G', 'D'), ('col', 'C', 'G', 'F')], ('area', 'A', 'C', 'G'), 8),
    'f-ex10-practice#1': (_gmed(iso(5, 6)), [('len', 'A', 'B', 5), ('len', 'A', 'C', 5), ('len', 'B', 'C', 6), ('isG', 'G'), ('mid', 'E', 'C', 'A')], ('area', 'A', 'G', 'E'), 2),
    'f-ex11#1': (_pg, [('pg', 'A', 'B', 'C', 'D'), ('mid', 'O', 'A', 'C'), ('mid', 'E', 'B', 'C'), ('col', 'A', 'G', 'E'), ('col', 'B', 'G', 'D'), ('len', 'O', 'G', 5)], ('len', 'B', 'D'), 30),
    'f-ex11#2': (_pg, [('pg', 'A', 'B', 'C', 'D'), ('mid', 'O', 'A', 'C'), ('mid', 'E', 'B', 'C'), ('col', 'A', 'G', 'E'), ('col', 'B', 'G', 'D')], ('aratio', 'AGO', 'ABCD'), 1 / 12),
    'f-ex11-practice#1': (_pg2, [('pg', 'A', 'B', 'C', 'D'), ('mid', 'E', 'C', 'D'), ('col', 'A', 'G', 'E'), ('col', 'B', 'G', 'D'), ('area', 'G', 'D', 'E', 3)], ('area', 'A', 'B', 'C', 'D'), 36),
    'f-ex12#1': (_r12(24), [('ang', 'A', 'B', 'C', 90), ('isG', 'G'), ('ray', 'B', 'G', 'E'), ('on', 'E', 'A', 'C'), ('len', 'A', 'C', 24)], ('len', 'E', 'G'), 4),
    'f-ex12-practice#1': (_r12(96), [('ang', 'A', 'B', 'C', 90), ('isG', 'G'), ('ray', 'B', 'G', 'E'), ('on', 'E', 'A', 'C'), ('len', 'E', 'G', 16)], ('len', 'A', 'C'), 96),
}
NONGEO = {'b-retrieve#3': '解一元二次方程式（代數，g9-3-2-check.py 核算）', 'd-ex7#1x': ''}


def lesson_answer(s):
    s = s.replace('√', '*math.sqrt(').strip()
    if 'math.sqrt(' in s:
        s += ')'
    return float(eval(s, {'math': math}))


def judge_lesson(sid, opt, a):
    if sid == 'a-predict':
        return judge_text('營火要和三個帳篷等距', opt)
    if sid == 'c-predict':
        return judge_text('遊戲場和三條邊界等距', opt)
    if sid == 'e-predict':
        return judge_text('筆尖', opt)
    if sid == 'a-concur':
        return J_aconcur(opt)
    if sid == 'd-ex8':
        return J_dex8(opt)
    if sid == 'a-circum':
        w = W(T_ang(100, 40))
        pos = where_pt(w['O'], w)
        return {'三角形的外部': pos == '外部', '三角形的內部': pos == '內部', '邊 BC 的中點': same(w['O'], (w['B'] + w['C']) / 2), '頂點 A 上': same(w['O'], w['A'])}.get(opt)
    if sid == 'b-predict':  # ∠BAC＝110° 的圓周角對哪一段弧（弧的度數＝2∠BAC）
        w = W(T_ang(110, 35))
        O, A, B, C = w['O'], w['A'], w['B'], w['C']
        central = angle(B, O, C)
        a_side = np.sign(cross(B, C, A)) == np.sign(cross(B, C, O))  # A 和 O 在 BC 同側？
        arc_with_A = central if not a_side else 360 - central  # O 在 BC 另一側（鈍角）時，含 A 的是劣弧
        arc_without_A = 360 - arc_with_A
        two = 2 * angle(B, A, C)
        return {'整個圓': eq(two, 360), '不含 A 的弧 BC': eq(two, arc_without_A), '含 A 的弧 BC': eq(two, arc_with_A), '半圓': eq(two, 180)}.get(opt)
    if sid == 'c-concur':
        w = W(T_sides(7, 8, 6))
        I, r = w['I'], inr(w['A'], w['B'], w['C'])
        return {'通過三邊的中點': all(abs(dist(I, (a + b) / 2) - r) < 1e-7 for a, b in w['sides']),
                '和每一邊都交於兩點': all(line_dist(I, a, b) < r - 1e-7 for a, b in w['sides']),
                '和三邊都相切': all(abs(line_dist(I, a, b) - r) < 1e-7 and on_boundary(foot_line(I, a, b), w['A'], w['B'], w['C']) for a, b in w['sides']),
                '通過三個頂點': all(abs(dist(I, w[n]) - r) < 1e-7 for n in 'ABC')}.get(opt)
    if sid in ('d-predict', 'd-ex6'):
        w = W(_t13)
        A, B, C, I = w['A'], w['B'], w['C'], w['I']
        ar = dict(AIB=area(A, I, B), BIC=area(B, I, C), CIA=area(C, I, A))
        if sid == 'd-predict':
            mx = max(ar.values())
            return {'△BIC': eq(ar['BIC'], mx) and sum(eq(v, mx) for v in ar.values()) == 1, '△CIA': eq(ar['CIA'], mx) and sum(eq(v, mx) for v in ar.values()) == 1,
                    '△AIB': eq(ar['AIB'], mx) and sum(eq(v, mx) for v in ar.values()) == 1, '三塊一樣大': eq(ar['AIB'], ar['BIC']) and eq(ar['BIC'], ar['CIA'])}.get(opt)
        pv = parse_val(opt)
        got = (ar['BIC'], ar['CIA'], ar['AIB'])  # 題目問 △BIC：△CIA：△AIB
        return isinstance(pv, tuple) and eq(tuple(x / pv[0] for x in pv), tuple(x / got[0] for x in got))
    if sid == 'e-compare':
        w = W(T_ang(35, 25))  # ∠C＝120°
        out = {c for c in 'OIG' if where_pt(w[c], w) == '外部'}
        return {'外心和重心': out == {'O', 'G'}, '只有內心': out == {'I'}, '三個都在內部': out == set(), '只有外心': out == {'O'}}.get(opt)
    if sid == 'f-check':
        return {'不論是何種三角形，內心、重心一定在三角形內部': allS(lambda w: where_pt(w['I'], w) == '內部' and where_pt(w['G'], w) == '內部'),
                'G 是 △ABC 的重心，則 AG＝BG＝CG': allS(lambda w: eqd_vertices(w['G'], w)),
                '△ABC 中 ∠A＝100°，則外心在 △ABC 內部': where_pt(W(T_ang(100, 40))['O'], W(T_ang(100, 40))) == '內部',
                'AB＝9、BC＝12、AC＝15，則 △ABC 的外接圓半徑為 7.5': eq(circumR(*T_sides(12, 15, 9).values()), 7.5),
                '三角形的內心到三頂點等距離': allS(lambda w: eqd_vertices(w['I'], w))}.get(opt)
    return None


for x in 'abcdef':
    lesson = json.loads((ROOT / 'content/lessons' / f'g9-3-2{x}.json').read_text(encoding='utf8'))
    for sl in lesson['slides']:
        a = sl.get('activity') or {}
        if a.get('type') == 'numeric':
            for k, it in enumerate(a.get('items') or [a]):
                key = f'{sl["id"]}#{k + 1}'
                if key in NONGEO:
                    continue
                if key not in LESSON:
                    bad(f'課堂 {key}「{it.get("prompt")}」沒有座標建構')
                    continue
                Pd, given, ask, ans = LESSON[key]
                stats['lesson_items'] += 1
                if not eq(lesson_answer(it['answer'].split('，')[0].replace('°', '')), float(ans), 1e-6):
                    bad(f'課堂 {key}：JSON 答案 {it["answer"]} 和座標建構的答案 {ans} 不同')
                check_record(dict(P={n: tuple(p) for n, p in Pd.items()}, given=given, ask=ask, answer=ans), f'課堂 {key}')
        elif a.get('type') in ('single', 'multiple') and a.get('correct') is not None:
            stats['lesson_single'] += 1
            truth = []
            for o in a['options']:
                j = judge_lesson(sl['id'], o, a)
                if j is None:
                    bad(f'課堂 {sl["id"]} 選項「{o}」沒有判斷函式')
                    j = False
                truth.append(bool(j))
                stats['opts'] += 1
            got = [i for i, t in enumerate(truth) if t]
            if got != sorted(a['correct']) or (a['type'] == 'single' and len(got) != 1):
                bad(f'課堂 {sl["id"]}：選項判斷為真的是 {got}，correct 是 {a["correct"]}（{a["options"]}）')

# ───────── 3. 課堂視覺化的圖：從匯出的課程 JSON 取三角形頂點（第一個三點多邊形，順序 A、B、C），和該頁標的數據比對 ─────────
# 邊長比（BC：CA：AB）容許 1.5%、角度容許 1°（課程座標取到小數第二位）。示範圖比對的是示範數據。
LESSON_FIGS = {
    'a-ex1': dict(ang={'A': 65}, acute=True), 'a-semi': dict(ang={'A': 70}, acute=True), 'a-error': dict(ang={'A': 36}, acute=True),
    'a-ex1-practice': dict(ang={'A': 60, 'B': 55, 'C': 65}),  # 示範 ∠AOC＝110°（∠B＝55°）、∠ABO＝25°（∠C＝65°）
    'b-ex2': dict(ang={'A': 110}), 'b-ex3': dict(ang={'C': 90}, sides=(6, 8, 10)), 'b-ex3-practice': dict(ang={'C': 90}, sides=(4, 4 * 3 ** 0.5, 8)),
    'b-ex4': dict(sides=(24, 13, 13)), 'b-semi': dict(sides=(10, 13, 13)), 'b-ex4-practice': dict(sides=(16, 10, 10)),
    'c-compare': dict(sides=(48, 30, 30), circles=(('O', 25), ('I', 8))), 'c-ex5': dict(ang={'A': 80}), 'c-semi': dict(ang={'A': 50}), 'c-ex5-practice': dict(ang={'A': 70}),
    'd-predict': dict(sides=(14, 15, 13)), 'd-ex6': dict(sides=(14, 15, 13)), 'd-semi': dict(sides=(14, 15, 13)), 'd-ex6-practice': dict(ang={'C': 90}, sides=(12, 5, 13)),
    'd-ex7-practice': dict(sides=(10, 13, 13)), 'd-ex8-practice': dict(ang={'B': 90}, sides=(15, 17, 8)), 'd-error': dict(sides=(9, 12, 15)),
    'e-compare': dict(ang={'C': 120}), 'e-practice': dict(medians=(24, 15, 21)),
    'f-ex10': dict(ang={'B': 90}, sides=(6, 10, 8)), 'f-ex10-practice': dict(sides=(10, 13, 13)), 'f-ex12': dict(ang={'B': 90}), 'f-ex12-practice': dict(ang={'B': 90}),
}
_found = set()
for x in 'abcdef':
    for sl in json.loads((ROOT / 'content/lessons' / f'g9-3-2{x}.json').read_text(encoding='utf8'))['slides']:
        exp = LESSON_FIGS.get(sl['id'])
        if not exp:
            continue
        _found.add(sl['id'])
        shapes = (sl.get('interactive') or {}).get('shapes', [])
        poly = next((h for h in shapes if h['type'] == 'polygon' and len(h['points']) == 3 and all(isinstance(v, (int, float)) for p in h['points'] for v in p)), None)
        if not poly:
            bad(f'課堂圖 {sl["id"]}：找不到三角形')
            continue
        A, B, C = (V(p) for p in poly['points'])
        T = dict(A=A, B=B, C=C)
        got = (dist(B, C), dist(C, A), dist(A, B))
        if 'sides' in exp:
            k = got[0] / exp['sides'][0]
            if any(abs(g / k - e) > 0.015 * e for g, e in zip(got, exp['sides'])):
                bad(f'課堂圖 {sl["id"]}：邊長比 {[round(g / k, 2) for g in got]}，標的是 {exp["sides"]}')
        for n, deg in exp.get('ang', {}).items():
            o = [m for m in 'ABC' if m != n]
            a_ = angle(T[o[0]], T[n], T[o[1]])
            if abs(a_ - deg) > 1:
                bad(f'課堂圖 {sl["id"]}：∠{n}＝{a_:.1f}°，標的是 {deg}°')
        if exp.get('acute') and max(angle(B, A, C), angle(A, B, C), angle(A, C, B)) >= 90:
            bad(f'課堂圖 {sl["id"]}：題目說銳角三角形，圖不是')
        if 'medians' in exp:
            md = (dist(A, (B + C) / 2), dist(B, (C + A) / 2), dist(C, (A + B) / 2))
            k = md[0] / exp['medians'][0]
            if any(abs(g / k - e) > 0.015 * e for g, e in zip(md, exp['medians'])):
                bad(f'課堂圖 {sl["id"]}：三中線比 {[round(g / k, 2) for g in md]}，標的是 {exp["medians"]}')
        if 'circles' in exp:
            k = got[0] / exp['sides'][0]
            cs = [h for h in shapes if h['type'] == 'circle']
            for (cn, rr) in exp['circles']:
                ctr = dict(O=circ(A, B, C), I=inc(A, B, C))[cn]
                if not any(dist(ctr, (h['x'], h['y'])) < 0.05 and abs(h['r'] / k - rr) < 0.015 * rr for h in cs):
                    bad(f'課堂圖 {sl["id"]}：沒有圓心在 {cn}、半徑 {rr}（依比例）的圓')
        stats['lesson_figs'] = stats.get('lesson_figs', 0) + 1
for sid in set(LESSON_FIGS) - _found:
    bad(f'課堂圖 {sid}：課程裡找不到這一頁')

# 回歸案例：檢查本身要抓得到「條件不足」與「條件矛盾」
_n = len(problems)
_T = with_centers(T_ang(70, 50), 'O')
check_record(dict(P={k: tuple(v) for k, v in _T.items()}, given=[('ang', 'B', 'O', 'C', 140), ('isO', 'O')], ask=('ang', 'B', 'A', 'C'), answer=70), '回歸：沒說銳角')
assert len(problems) == _n + 1 and '條件不足' in problems[-1], problems[_n:]
check_record(dict(P={k: tuple(v) for k, v in T_sides(5, 12, 13).items()}, given=[('perim', 'A', 'B', 'C', 30), ('r', 4)], ask=('area', 'A', 'B', 'C'), answer=60), '回歸：周長 30、r＝4')
assert len(problems) == _n + 2 and '不成立' in problems[-1], problems[_n:]
del problems[_n:]

print('\n'.join(problems) if problems else '✓ 沒有發現問題')
print(f'題庫／魔王戰／作業幾何紀錄 {stats["rec"]} 筆、條件足夠性重解 {stats["rigid"]} 次；四選一 {stats["opt_items"]} 題；'
      f'課堂數值 IRS {stats["lesson_items"]} 小題、單選／複選 {stats["lesson_single"]} 題；逐一判斷選項 {stats["opts"]} 個；問題 {len(problems)} 筆')
sys.exit(1 if problems else 0)
