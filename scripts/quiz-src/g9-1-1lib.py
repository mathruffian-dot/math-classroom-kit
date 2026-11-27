r"""九上 1-1 連比例：題庫共用工具（課後檢核、魔王戰、回家作業共用）。

每一題由同一組數字產生：題目文字、正確答案、誘答選項、詳解都從同一組數算出（SymPy 有理數運算），
並把「題幹明列的連比／比」與「所求的連比／數」登記在題目上（given、asks），給 dupcheck／leakcheck 比對互給答案。

    simp([R(1,2), R(1,3), R(1,4)])  → [6, 4, 3]（最簡整數比，保留正負號）
    rtex([3, -2, -1])               → '3:(-2):(-1)'
    merge([('x','y',4,5), ('x','z',6,7)]) → {'x':12,'y':15,'z':14} 與詳解
載入方式（檔名有連字號）：L = load('g9-1-1lib')。
"""
import importlib.util
import sys
from math import gcd, lcm
from pathlib import Path

from sympy import Rational, Symbol, nsimplify, simplify, symbols, sympify

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import statement, value  # noqa: E402

R = Rational
x, y, z, r = symbols('x y z r')
VARS = {'x': x, 'y': y, 'z': z}


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ───────── 數與比的寫法 ─────────
def rt(v):
    r"""有理數的 LaTeX：-\dfrac{1}{3}、5、1.5 不用（一律分數）。"""
    v = nsimplify(v)
    if v.q == 1:
        return str(v.p)
    return ('-' if v < 0 else '') + rf'\dfrac{{{abs(v.p)}}}{{{v.q}}}'


def plain(v):
    """numeric／作業答案的純文字：-1/3、5。"""
    v = nsimplify(v)
    return str(v.p) if v.q == 1 else f'{v.p}/{v.q}'


def simp(vals):
    """有理數串 → 最簡整數比（保留正負號；第一個非 0 項為負時整串變號）。"""
    vs = [R(nsimplify(v)) for v in vals]
    den = lcm(*[int(v.q) for v in vs])
    ints = [int(v * den) for v in vs]
    g = 0
    for i in ints:
        g = gcd(g, abs(i))
    out = [i // g for i in ints]
    if next(i for i in out if i != 0) < 0:
        out = [-i for i in out]
    return out


def rtex(vals):
    """比的 LaTeX（不含 $）：負數加括號。"""
    return ':'.join(f'({rt(v)})' if nsimplify(v) < 0 else rt(v) for v in vals)


def R_(vals):
    """比的 LaTeX（含 $）。"""
    return f'${rtex(vals)}$'


def proportional(a, b):
    if len(a) != len(b):
        return False
    a, b = [nsimplify(v) for v in a], [nsimplify(v) for v in b]
    k = None
    for p, q in zip(a, b):
        if (p == 0) != (q == 0):
            return False
        if p != 0:
            kk = q / p
            if k is None:
                k = kk
            elif kk != k:
                return False
    return k is not None and k > 0


def key(vals):
    """比的正規化字串（比對互給答案用）：最簡整數比。"""
    return ':'.join(map(str, simp(vals)))


# ───────── 合併兩個比 ─────────
def merge(rels, names='xyz'):
    """rels＝[(u, v, a, b)…]：u:v＝a:b（兩個比，共同一個字母）。回傳 (值 dict, 詳解 LaTeX 文字, 共同字母, 倍數)。"""
    (p, q, a, b), (s, t, c, d) = rels
    common = ({p, q} & {s, t}).pop()
    n1 = a if p == common else b
    n2 = c if s == common else d
    L = lcm(n1, n2)
    m1, m2 = L // n1, L // n2
    val = {p: a * m1, q: b * m1, s: c * m2, t: d * m2}
    out = [val[k] for k in names]
    assert proportional(out, simp(out))
    g = 0
    for i in out:
        g = gcd(g, abs(i))
    if m1 == 1 and m2 == 1:
        expl = rf'兩個比的 ${common}$ 都對應 ${n1}$，直接併成 ${"".join(":".join(names))}={rtex(out)}$'
    else:
        parts = []
        if m1 != 1:
            parts.append(rf'${p}:{q}=({a}\times{m1}):({b}\times{m1})={a * m1}:{b * m1}$')
        else:
            parts.append(rf'${p}:{q}={a}:{b}$')
        if m2 != 1:
            parts.append(rf'${s}:{t}=({c}\times{m2}):({d}\times{m2})={c * m2}:{d * m2}$')
        else:
            parts.append(rf'${s}:{t}={c}:{d}$')
        expl = rf'${common}$ 對應 ${n1}$ 和 ${n2}$，化成公倍數 ${L}$：' + '，'.join(parts) + rf'，所以 ${":".join(names)}={rtex(out)}' + (rf'={rtex(simp(out))}$' if g != 1 else '$')
    return dict(zip(names, simp(out))), expl + '。', common, (m1, m2)


def merge_wrongs(rels, names='xyz'):
    """合併兩個比的常見錯誤：照抄不對齊、只把共同項化成公倍數、倍數乘反、只乘共同項那一邊。"""
    (p, q, a, b), (s, t, c, d) = rels
    common = ({p, q} & {s, t}).pop()
    n1 = a if p == common else b
    n2 = c if s == common else d
    L = lcm(n1, n2)
    m1, m2 = L // n1, L // n2
    W = []
    W.append({p: a, q: b, s: c, t: d} | {common: n1})                        # 照抄（共同項用第一個比的數）
    W.append({p: a, q: b, s: c, t: d} | {common: L})                         # 只把共同項化成 L
    W.append({p: a * m2, q: b * m2, s: c * m1, t: d * m1} | {common: n1 * m2})  # 倍數乘反
    W.append({p: a, q: b, s: c, t: d} | {common: n2})                        # 照抄（共同項用第二個比的數）
    W.append({p: a * m1, q: b * m1, s: c, t: d} | {common: L})               # 第二個比忘了乘
    out = [[w[k] for k in names] for w in W]
    if m1 == 1 and m2 == 1:  # 共同項的數相同：常見錯誤是四個數照抄、共同項相加
        out.append([a, b, c, d])
        out.append([(n1 + n2) if k == common else {p: a, q: b, s: c, t: d}[k] for k in names])
        out.append([n1 * n2 if k == common else {p: a, q: b, s: c, t: d}[k] for k in names])
    return out


def ratio_choice(stem, correct, wrongs, explanation, extra=()):
    """答案是比的四選一：正確選項＝correct；誘答依序從 wrongs、extra 取，和正解成比例或彼此成比例的跳過。"""
    opts = [correct]
    for w in list(wrongs) + list(extra):
        if len(opts) == 4:
            break
        if any(proportional(w, o) for o in opts) or any(v == 0 for v in w) and 0 not in correct or any(nsimplify(v) <= 0 for v in w) and all(nsimplify(v) > 0 for v in correct):
            continue
        opts.append(simp(w) if len(w) == len(correct) and all(nsimplify(v).q == 1 for v in w) else w)
        # 化簡後和已有選項相同就退回
        if any(proportional(opts[-1], o) for o in opts[:-1]):
            opts.pop()
    assert len(opts) == 4, f'誘答不足：{stem} {opts}'
    item = statement(stem, [(R_(o), proportional(o, correct)) for o in opts], explanation)
    item['ratio'] = correct
    return item


def num_choice(stem, want, wrongs, explanation, unit=''):
    """答案是數的四選一（quizlib.value）。"""
    opts, seen = [], {nsimplify(want)}
    for w in wrongs:
        w = nsimplify(w)
        if w in seen:
            continue
        seen.add(w)
        opts.append(w)
        if len(opts) == 3:
            break
    assert len(opts) == 3, f'誘答不足：{stem}'
    fmt = (lambda v: f'${rt(v)}$ {unit}'.rstrip()) if unit else (lambda v: f'${rt(v)}$')
    return value(stem, nsimplify(want), [(fmt(want), nsimplify(want), True)] + [(fmt(w), w, True) for w in opts], explanation)


def ident(subs, exprs):
    """在 x、y、z 依 subs 代入（含 r）後，exprs 是否都恆等於 0（對所有 r）。"""
    return all(simplify(sympify(e, locals={'x': x, 'y': y, 'z': z, 'r': r}).subs(subs)) == 0 for e in exprs)


def cr(a, v='r'):
    """係數乘字母：1 → r、2 → 2r。"""
    return v if a == 1 else f'-{v}' if a == -1 else f'{a}{v}'


def param(vals):
    """x:y:z＝a:b:c → 代換 {x: a r, …}。"""
    return {x: vals[0] * r, y: vals[1] * r, z: vals[2] * r}


# ───────── 附圖：重疊的兩段（例 7 型） ─────────
def svg_overlap(parts, labels=('A', 'B', 'C', 'D'), total='', ask=None, names=('', '')):
    """parts＝[AB, BC, CD]（照比例畫）；上面一條是 AC、下面一條是 BD，重疊 BC。ask＝'AC'／'BD'／'AB'… 標「?」。"""
    W, x0 = 340, 30
    s = W / sum(parts)
    X = [x0, x0 + parts[0] * s, x0 + (parts[0] + parts[1]) * s, x0 + sum(parts) * s]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W + 60} 170" width="{W + 60}" height="170" font-family="Times New Roman, serif" font-size="17">']
    out.append(f'<rect x="{X[0]:.1f}" y="30" width="{X[2] - X[0]:.1f}" height="14" fill="#cfe8d4" stroke="#2f7d4a" stroke-width="1.5"/>')
    out.append(f'<rect x="{X[1]:.1f}" y="54" width="{X[3] - X[1]:.1f}" height="14" fill="#f3dcc2" stroke="#a0612b" stroke-width="1.5"/>')
    if names[0]:
        out.append(f'<text x="{(X[0] + X[2]) / 2:.1f}" y="24" text-anchor="middle" font-family="sans-serif" font-size="14">{names[0]}</text>')
    if names[1]:
        out.append(f'<text x="{(X[1] + X[3]) / 2:.1f}" y="86" text-anchor="middle" font-family="sans-serif" font-size="14">{names[1]}</text>')
    for xx, lab in zip(X, labels):
        out.append(f'<line x1="{xx:.1f}" y1="26" x2="{xx:.1f}" y2="100" stroke="#8a90a8" stroke-dasharray="3 3"/>')
        out.append(f'<text x="{xx:.1f}" y="116" text-anchor="middle" font-style="italic">{lab}</text>')
    out.append(f'<line x1="{X[0]:.1f}" y1="132" x2="{X[3]:.1f}" y2="132" stroke="#1f2a56" stroke-width="1.3"/>')
    out.append(f'<line x1="{X[0]:.1f}" y1="126" x2="{X[0]:.1f}" y2="138" stroke="#1f2a56"/><line x1="{X[3]:.1f}" y1="126" x2="{X[3]:.1f}" y2="138" stroke="#1f2a56"/>')
    out.append(f'<text x="{(X[0] + X[3]) / 2:.1f}" y="156" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#1f2a56">{total}</text>')
    if ask:
        i, j = labels.index(ask[0]), labels.index(ask[1])
        out.append(f'<text x="{(X[i] + X[j]) / 2:.1f}" y="{43 if (i, j) == (0, 2) else 67 if (i, j) == (1, 3) else 100}" text-anchor="middle" font-size="18" fill="#e5484d" font-weight="bold">?</text>')
    out.append('</svg>')
    return ''.join(out)
