r"""1-1 連比例（2）由兩數關係求連比、連比例式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-1b.py
範圍：1-1(1)（連比、運算性質、由兩個比求連比）＋這一堂：
由 ax＝by 寫出 x:y（外項乘積＝內項乘積）、由兩個等式求連比（例 3）、由 ax＝by＝cz 求連比（拆成兩個等式）、
連比例式的意義與運算性質（x/a＝y/b＝z/c，可設 x＝ar、y＝br、z＝cr，r≠0）、已知連比與一個量求另一個量（例 4 與隨堂）、
分數或小數的連比例式、已知兩個量的和或差求另一個量（設 r）。
不用 1-1(3) 的 px:qy:rz、(x±y):(y±z):(z±x)、按比例分配總量與應用問題。
"""
import importlib.util
import sys
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, nsimplify, solve, sympify, symbols  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402


def _load(name, file):
    s = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load('g911lib', 'g9-1-1lib.py')
A = _load('g911a', 'g9-1-1a.py')
R = Rational
rt, rtex, R_, simp, key, merge, merge_wrongs, ratio_choice, num_choice, proportional, ident, param = (
    L.rt, L.rtex, L.R_, L.simp, L.key, L.merge, L.merge_wrongs, L.ratio_choice, L.num_choice, L.proportional, L.ident, L.param)
done, rel_tex, rel_key = A.done, A.rel_tex, A.rel_key
x, y, z, r = L.x, L.y, L.z, L.r
cr = L.cr


def fr(v, a):
    return v if a == 1 else rf'\dfrac{{{v}}}{{{a}}}'


def co(p, u):
    return f'{"" if p == 1 else p}{u}'


def eq_rel(p, u, q, v):
    """p·u＝q·v → (u, v, q, p)：u:v＝q:p。"""
    return (u, v, q, p)


def ekey(p, u, q, v):
    return f'E{u}{v}:{key([p, q])}' if u < v else f'E{v}{u}:{key([q, p])}'


# ───────── 1. 由 px＝qy 寫出比 ─────────
def from_eq(p, u, q, v):
    want = simp([q, p])
    stem = rf'已知 ${co(p, u)}={co(q, v)}$（${u}$、${v}$ 都不為 $0$），${u}:{v}$ 是哪一個？'
    wrongs = [[p, q], [q + p, p], [1, 1], [q, p + q], [p, q + p]]
    expl = rf'把 ${u}:{v}=a:b$ 寫成比例式，外項乘積＝內項乘積：${co(p, u)}={co(q, v)}$ 對應 ${u}:{v}={q}:{p}$（驗算：${p}\times{q}={q}\times{p}$）' + (rf'$={rtex(want)}$' if [q, p] != want else '') + '。'
    item = ratio_choice(stem, want, wrongs, expl)
    return done(item, rf'已知 ${co(p, u)}={co(q, v)}$（${u}$、${v}$ 都不為 $0$），求 ${u}:{v}$（最簡整數比）。', R_(want),
                given=[ekey(p, u, q, v)], asks=[rel_key(u, v, *want)])


# ───────── 2. 由兩個等式求連比（例 3） ─────────
def two_eqs(e1, e2, cite=''):
    rels = [eq_rel(*e1), eq_rel(*e2)]
    val, expl, common, ms = merge(rels)
    full = [val['x'], val['y'], val['z']]
    flip = [(u, v, b, a) for u, v, a, b in rels]  # 常見錯誤：px＝qy 寫成 x:y＝p:q
    fv, _, _, _ = merge(flip)
    wrongs = [[fv['x'], fv['y'], fv['z']]] + merge_wrongs(rels)
    s1 = '，'.join(rf'${co(p, u)}={co(q, v)}$' for p, u, q, v in (e1, e2))
    pre = '，'.join(rf'由 ${co(p, u)}={co(q, v)}$ 得 ${u}:{v}={q}:{p}$' for p, u, q, v in (e1, e2))
    stem = rf'已知 $x$、$y$、$z$ 都不為 $0$，且 {s1}，$x:y:z$ 化成最簡整數比是哪一個？'
    item = ratio_choice(stem, full, wrongs, pre + '。' + expl)
    return done(item, rf'已知 $x$、$y$、$z$ 都不為 $0$，且 {s1}，求 $x:y:z$（最簡整數比）。{cite}', R_(full),
                given=[ekey(*e1), ekey(*e2)], asks=[f'T:{key(full)}'], space=2)


# ───────── 3. 由 ax＝by＝cz 求連比 ─────────
def three_eq(a, b, c, cite=''):
    rels = [('x', 'y', *simp([b, a])), ('y', 'z', *simp([c, b]))]
    val, expl, common, ms = merge(rels)
    full = [val['x'], val['y'], val['z']]
    wrongs = [[a, b, c], [c, b, a], [b, a, c], [a, c, b], [a * b, b * c, c * a]]
    stem = rf'已知 $x$、$y$、$z$ 都不為 $0$，且 ${co(a, "x")}={co(b, "y")}={co(c, "z")}$，$x:y:z$ 化成最簡整數比是哪一個？'
    pre = rf'拆成兩個等式：由 ${co(a, "x")}={co(b, "y")}$ 得 $x:y={rtex(simp([b, a]))}$，由 ${co(b, "y")}={co(c, "z")}$ 得 $y:z={rtex(simp([c, b]))}$。'
    tail = rf'驗算：${a}\times{full[0]}={b}\times{full[1]}={c}\times{full[2]}={a * full[0]}$。'
    assert a * full[0] == b * full[1] == c * full[2]
    item = ratio_choice(stem, full, wrongs, pre + expl + tail)
    return done(item, stem.replace('化成最簡整數比是哪一個？', '求 $x:y:z$（最簡整數比）。') + cite, R_(full),
                given=[f'E3:{key([a, b, c])}'], asks=[f'T:{key(full)}'], space=2)


# ───────── 4. 連比例式的意義（哪一個正確） ─────────
def meaning(a, b, c):
    P = param((a, b, c))
    cands = [
        (rf'${fr("x", a)}={fr("y", b)}={fr("z", c)}$', [f'x/{a}-y/{b}', f'y/{b}-z/{c}']),
        (rf'${co(a, "x")}={co(b, "y")}={co(c, "z")}$', [f'{a}*x-{b}*y', f'{b}*y-{c}*z']),
        (rf'$x={a}$、$y={b}$、$z={c}$', [f'x-{a}', f'y-{b}', f'z-{c}']),
        (rf'$x:z={c}:{a}$', [f'{a}*x-{c}*z']),
    ]
    opts = [(t, ident(P, e)) for t, e in cands]
    expl = (rf'$x:y:z={a}:{b}:{c}$ 時可設 $x={cr(a)}$、$y={cr(b)}$、$z={cr(c)}$（$r\neq0$），所以 ${fr("x", a)}={fr("y", b)}={fr("z", c)}=r$。'
            rf'${co(a, "x")}={cr(a * a)}$、${co(b, "y")}={cr(b * b)}$ 不相等；$x$、$y$、$z$ 只知道比，不知道真正的值；$x:z={a}:{c}$。')
    item = statement(rf'已知 $x:y:z={a}:{b}:{c}$，下列哪一個一定正確？', opts, expl)
    return done(item, rf'已知 $x:y:z={a}:{b}:{c}$，判斷下列敘述是否正確，並說明理由：(1) ${co(a, "x")}={co(b, "y")}={co(c, "z")}$　(2) ${fr("x", a)}={fr("y", b)}={fr("z", c)}$',
                '(1) 錯誤　(2) 正確', given=[f'T:{key([a, b, c])}'], asks=[], space=2)


# ───────── 5、6、9. 由連比例式求未知數 ─────────
def solve_prop(left, right, ask, ltex=None, rtex_=None, cite=''):
    """left：right（連比例式，項可以是 'x'、'y' 或數）；求 ask。"""
    S = {'x': x, 'y': y, 'z': z}
    lv = [S[t] if isinstance(t, str) else nsimplify(t) for t in left]
    rv = [S[t] if isinstance(t, str) else nsimplify(t) for t in right]
    eqs = [lv[i] * rv[j] - lv[j] * rv[i] for i in range(3) for j in range(i + 1, 3)]
    unk = sorted({t for t in left + right if isinstance(t, str)})
    sol = solve(eqs, [S[u] for u in unk], dict=True)
    assert len(sol) == 1, (left, right, sol)
    want = sol[0][S[ask]]
    lt = ltex or ':'.join(t if isinstance(t, str) else rt(t) for t in left)
    rgt = rtex_ or ':'.join(t if isinstance(t, str) else rt(t) for t in right)
    # 找出含 ask 的那一項和一組都已知的對應項
    k = (left + right).index(ask) % 3 if ask in left + right else None
    side_has = 'L' if ask in left else 'R'
    j = next(j for j in range(3) if not isinstance(left[j], str) and not isinstance(right[j], str))
    i = (left if side_has == 'L' else right).index(ask)
    other_l, other_r = lv[j], rv[j]
    pair = rf'${lt.split(":")[i]}:{lt.split(":")[j]}={rgt.split(":")[i]}:{rgt.split(":")[j]}$'
    expl = rf'取對應的兩項列比例式：{pair}，外項乘積＝內項乘積，解得 ${ask}={rt(want)}$。'
    stem = rf'已知 ${lt}={rgt}$，${ask}$ 是多少？'
    a_ = lv[i] if side_has == 'R' else rv[i]
    wrongs = [nsimplify(want * other_r / other_l) if other_l else want + 1, nsimplify(1 / want) if want else 2, want + 1, want * 2, nsimplify(a_ * other_l / other_r) if not isinstance(a_, type(x)) and other_r else want + 3]
    item = num_choice(stem, want, [w for w in wrongs if w.is_number and w > 0], expl)
    return done(item, rf'已知 ${lt}={rgt}$，求 ${ask}$ 的值。{cite}', f'${ask}={rt(want)}$', given=[f'T:{key([v for v in lv if v.is_number] + [v for v in rv if v.is_number])}'], asks=[])


def known_one(vals, known, kval, ask):
    """x:y:z＝vals，已知 known＝kval，求 ask（例 4 隨堂型）。"""
    idx = 'xyz'
    want = nsimplify(R(kval) * vals[idx.index(ask)] / vals[idx.index(known)])
    a, b = vals[idx.index(ask)], vals[idx.index(known)]
    stem = rf'已知 $x:y:z={rtex(vals)}$，若 ${known}={kval}$，則 ${ask}$ 是多少？'
    expl = rf'由連比取出 ${ask}:{known}={a}:{b}$，所以 ${ask}:{kval}={a}:{b}$，${b}{ask}={a}\times{kval}$，${ask}={rt(want)}$。（也可以設 ${known}={cr(b)}={kval}$，$r={rt(R(kval, b))}$。）'
    wrongs = [nsimplify(R(kval) * b / a), R(kval) + a - b, nsimplify(R(kval) * a), want + 1, nsimplify(R(a * b, kval))]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl)
    return done(item, rf'已知 $x:y:z={rtex(vals)}$，若 ${known}={kval}$，求 ${ask}$。', f'${ask}={rt(want)}$', given=[f'T:{key(vals)}'], asks=[])


# ───────── 7. 判斷敘述：連比例式的設法 ─────────
def setting(a, b, c):
    P = param((a, b, c))
    cands = [
        (rf'可設 $x={cr(a)}$、$y={cr(b)}$、$z={cr(c)}$（$r\neq0$）', [f'x-{a}*r', f'y-{b}*r', f'z-{c}*r']),
        (rf'$x$ 一定是 ${a}$', [f'x-{a}']),
        (rf'$x+y+z$ 一定是 ${a + b + c}$', [f'x+y+z-{a + b + c}']),
        (rf'可設 $x=r$、$y=r$、$z=r$（$r\neq0$）', ['x-r', 'y-r', 'z-r']),
    ]
    opts = [(t, ident(P, e)) for t, e in cands]
    expl = rf'$x:y:z={a}:{b}:{c}$ 只告訴我們三個數的比，不是真正的值；例如 $x={2 * a}$、$y={2 * b}$、$z={2 * c}$ 也符合。所以只能設 $x={cr(a)}$、$y={cr(b)}$、$z={cr(c)}$（$r\neq0$）。'
    item = statement(rf'已知 $x:y:z={a}:{b}:{c}$，下列敘述哪一個正確？', opts, expl)
    return done(item, rf'小明說：「已知 $x:y:z={a}:{b}:{c}$，所以 $x={a}$、$y={b}$、$z={c}$。」這個說法正確嗎？說明理由並舉例。',
                f'不正確（例：$x={2 * a}$、$y={2 * b}$、$z={2 * c}$ 也符合；只能設 $x={cr(a)}$、$y={cr(b)}$、$z={cr(c)}$，$r\\neq0$）', given=[f'T:{key([a, b, c])}'], asks=[], space=2)


# ───────── 8. 由連比判斷等式 ─────────
def which_equal(a, b, c):
    P = param((a, b, c))
    Lc = lcm(a, b, c)
    good = (Lc // a, Lc // b, Lc // c)
    from math import gcd
    g = gcd(gcd(good[0], good[1]), good[2])
    good = tuple(v // g for v in good)
    cands = [good, (a, b, c), (c, b, a), (b, a, c), (b, c, a), (c, a, b), (a, c, b)]
    opts = []
    for t in cands:
        tex = rf'${co(t[0], "x")}={co(t[1], "y")}={co(t[2], "z")}$'
        truth = ident(P, [f'{t[0]}*x-{t[1]}*y', f'{t[1]}*y-{t[2]}*z'])
        if (truth and not opts) or (not truth and opts and len(opts) < 4 and tex not in [o[0] for o in opts]):
            opts.append((tex, truth))
    assert len(opts) == 4
    v = [a * good[0], b * good[1], c * good[2]]
    expl = (rf'設 $x={cr(a)}$、$y={cr(b)}$、$z={cr(c)}$，代入 ${co(good[0], "x")}={co(good[1], "y")}={co(good[2], "z")}$：'
            rf'${cr(v[0])}={cr(v[1])}={cr(v[2])}$，成立。係數不能照抄連比的數，例如 ${co(a, "x")}={cr(a * a)}$、${co(b, "y")}={cr(b * b)}$。')
    item = statement(rf'已知 $x:y:z={a}:{b}:{c}$（$x$、$y$、$z$ 都不為 $0$），下列哪一個等式一定成立？', opts, expl)
    return done(item, rf'已知 $x:y:z={a}:{b}:{c}$（$x$、$y$、$z$ 都不為 $0$），找出最大公因數為 $1$ 的三個正整數 $p$、$q$、$s$，使 $px=qy=sz$。',
                rf'${co(good[0], "x")}={co(good[1], "y")}={co(good[2], "z")}$', given=[f'T:{key([a, b, c])}'], asks=[f'E3:{key(good)}'], space=2)


# ───────── 10. 已知兩量的和或差 ─────────
def sum_diff(vals, expr, total, ask):
    P = param(vals)
    e = sympify(expr, locals={'x': x, 'y': y, 'z': z}).subs(P)
    rr = solve(e - total, r)[0]
    want = nsimplify({'x': vals[0], 'y': vals[1], 'z': vals[2]}[ask] * rr)
    nice = expr.replace('+', '＋').replace('-', '－')
    coef = e.coeff(r)
    stem = rf'已知 $x:y:z={rtex(vals)}$，且 ${expr}={total}$，${ask}$ 是多少？'
    expl = rf'設 $x={cr(vals[0])}$、$y={cr(vals[1])}$、$z={cr(vals[2])}$（$r\neq0$），代入 ${expr}={total}$：${cr(coef)}={total}$，$r={rt(rr)}$，所以 ${ask}={vals["xyz".index(ask)]}\times{rt(rr)}={rt(want)}$。'
    wrongs = [nsimplify(total * vals['xyz'.index(ask)] / sum(vals)), rr, want + rr, total, nsimplify(total / coef * sum(vals))]
    item = num_choice(stem, want, [w for w in wrongs if w > 0], expl)
    return done(item, rf'已知 $x:y:z={rtex(vals)}$，且 ${expr}={total}$，求 ${ask}$。', f'${ask}={rt(want)}$', given=[f'T:{key(vals)}'], asks=[], space=2)


MAKERS = {
    'q1': ('由等式寫出兩數的比', from_eq,
           [(4, 'x', 9, 'y'), (6, 'x', 7, 'y'), (2, 'x', 9, 'y')],
           [(8, 'y', 7, 'z'), (5, 'x', 12, 'z')],
           [(7, 'x', 2, 'y'), (9, 'y', 4, 'z'), (3, 'x', 10, 'z')]),
    'q2': ('由兩個等式求連比', two_eqs,
           [((3, 'x', 4, 'y'), (2, 'y', 5, 'z')), ((2, 'x', 5, 'y'), (3, 'y', 4, 'z')), ((4, 'x', 3, 'z'), (5, 'y', 2, 'z'))],
           [((3, 'x', 4, 'y'), (5, 'y', 2, 'z'), '（課本 p.18 自我評量第 2 題）'), ((5, 'x', 6, 'y'), (4, 'y', 3, 'z'))],
           [((2, 'x', 7, 'y'), (3, 'y', 2, 'z')), ((6, 'x', 5, 'z'), (4, 'y', 3, 'z')), ((3, 'x', 8, 'y'), (6, 'x', 5, 'z'))]),
    'q3': ('由 ax＝by＝cz 求連比', three_eq,
           [(3, 5, 15), (4, 6, 3), (5, 2, 10)],
           [(2, 5, 6), (10, 15, 12)],
           [(2, 5, 4), (12, 4, 3), (6, 9, 2)]),
    'q4': ('連比例式的意義', meaning,
           [(5, 7, 2), (4, 1, 3), (2, 7, 5)],
           [(6, 1, 4), (5, 3, 8)],
           [(7, 2, 6), (1, 5, 4), (8, 3, 2)]),
    'q5': ('已知連比與一個量，求另一個量', known_one,
           [((3, 5, 8), 'z', 12, 'x'), ((2, 7, 4), 'y', 21, 'z'), ((5, 2, 6), 'x', 4, 'y')],
           [((4, 3, 6), 'y', 9, 'x'), ((1, 5, 3), 'z', 7, 'y')],
           [((6, 1, 4), 'z', 10, 'x'), ((3, 8, 2), 'x', 9, 'y'), ((7, 4, 5), 'y', 6, 'z')]),
    'q6': ('連比例式中求未知數', solve_prop,
           [([4, 'x', 'y'], [6, 9, 5], 'x'), ([2, 'x', 'y'], [5, 3, 4], 'y'), ([6, 'x', 'y'], [4, 5, 7], 'x')],
           [([4, 5, 7], [18, 'x', 'y'], 'x', None, None, '（課本 p.18 自我評量第 3(1) 題）'), ([5, 'x', 'y'], [3, 2, 7], 'y')],
           [(['x', 4, 'y'], [3, 8, 7], 'x'), (['x', 'y', 9], [2, 5, 6], 'y'), ([7, 'x', 'y'], [2, 3, 4], 'y')]),
    'q7': ('判斷敘述：連比例式的設法', setting,
           [(4, 1, 7), (3, 2, 7), (5, 3, 2)],
           [(2, 9, 4), (8, 3, 5)],
           [(6, 5, 2), (1, 7, 3), (9, 2, 4)]),
    'q8': ('由連比判斷哪一個等式成立', which_equal,
           [(3, 4, 6), (2, 5, 4), (1, 2, 4)],
           [(4, 6, 3), (5, 2, 10)],
           [(2, 3, 6), (6, 3, 4), (5, 10, 2)]),
    'q9': ('分數、小數的連比例式', solve_prop,
           [([R(1, 2), R(1, 3), R(1, 6)], ['x', 4, 'y'], 'x', r'\dfrac{1}{2}:\dfrac{1}{3}:\dfrac{1}{6}'),
            ([R(1, 3), R(1, 4), R(1, 2)], ['x', 6, 'y'], 'y', r'\dfrac{1}{3}:\dfrac{1}{4}:\dfrac{1}{2}'),
            ([R(1, 2), R(3, 2), 2], [2, 'x', 'y'], 'y', '0.5:1.5:2')],
           [([R(1, 2), R(1, 3), R(1, 4)], ['x', 2, 'y'], 'x', r'\dfrac{1}{2}:\dfrac{1}{3}:\dfrac{1}{4}', None, '（課本 p.18 自我評量第 3(2) 題）'),
            ([R(1, 4), R(1, 5), R(1, 2)], ['x', 'y', 8], 'x', r'\dfrac{1}{4}:\dfrac{1}{5}:\dfrac{1}{2}')],
           [([R(2, 3), R(1, 2), R(1, 6)], ['x', 3, 'y'], 'x', r'\dfrac{2}{3}:\dfrac{1}{2}:\dfrac{1}{6}'),
            ([R(6, 5), R(4, 5), 2], ['x', 4, 'y'], 'y', '1.2:0.8:2'),
            ([R(1, 5), R(1, 2), R(1, 10)], [4, 'x', 'y'], 'x', r'\dfrac{1}{5}:\dfrac{1}{2}:\dfrac{1}{10}')]),
    'q10': ('連比例式：已知兩量的和或差', sum_diff,
            [((2, 3, 5), 'x+y', 20, 'z'), ((4, 1, 5), 'y+z', 12, 'x'), ((3, 7, 5), 'y-x', 8, 'z')],
            [((5, 2, 4), 'x-z', 6, 'y'), ((1, 4, 6), 'x+z', 21, 'y')],
            [((6, 5, 3), 'y+z', 24, 'x'), ((2, 9, 7), 'y-z', 10, 'x'), ((8, 3, 4), 'x-y', 15, 'z')]),
}


def build(which):
    return {sid: [fn(*p) for p in params[which]] for sid, (topic, fn, *params) in MAKERS.items()}


QUIZ = build(0)
SLOTS = [slot(i, MAKERS[f'q{i}'][0], QUIZ[f'q{i}']) for i in range(1, 11)]

if __name__ == '__main__':
    export('g9-1-1b', '1-1 連比例（2）由兩數關係求連比、連比例式 課後檢核',
           '依九上課本 1-1 p.11–13（例 3、連比例式的意義與運算性質、猜猜我是誰、例 4、動動腦與隨堂）自編換數字題', SLOTS)
