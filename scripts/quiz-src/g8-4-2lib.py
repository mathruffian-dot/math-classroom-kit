r"""八上 4-2 配方法與公式解：題庫共用工具（課後檢核、魔王戰、回家作業共用）。

所有方程式由同一組係數產生；解、配方後的 (x＋h)²＝k、判別式都用 SymPy 算出（不手算），選項真假也由 SymPy 判斷。
    eq_tex(x**2 - 8*x + 13)     → 'x^2-8x+13=0'
    roots(x**2 - 8*x + 13)      → [4-√3, 4+√3]（實數解由小到大；重根只列一次；無解是 []）
    rt(-3 + sqrt(5))            → '-3+\sqrt{5}'
    rt((1 + 2*sqrt(3)) / 2)     → '\dfrac{1+2\sqrt{3}}{2}'
    plain((1 + 2*sqrt(3)) / 2)  → '(1+2√3)/2'（numeric 題的標準答案寫法）
    pm_tex(roots)               → 'x=\dfrac{1\pm\sqrt{13}}{3}'（課本的 ± 寫法）
載入方式（檔名有連字號）：L = load('g8-4-2lib')。
"""
import importlib.util
import sys
from math import gcd
from pathlib import Path

from sympy import Add, Poly, Rational, discriminant, expand, ilcm, nsimplify, simplify, solve, sqrt, symbols

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fac import pt as _pt  # noqa: E402
from quizlib import raw  # noqa: E402

x, m, n, k, p, q = symbols('x m n k p q')
R = Rational
S = sqrt


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def same(u, v):
    return simplify(nsimplify(u) - nsimplify(v)) == 0


# ───────── 數的拆解：v＝(P＋Q√r)／d ─────────
def parts(v):
    """把 v 拆成 (P, Q, r, d)：v＝(P＋Q√r)/d，P、Q、d 整數，d＞0，r 無平方因數（r＝1 表示有理數）。"""
    v = nsimplify(expand(v))
    A, coef, r = R(0), R(0), 1
    for t in Add.make_args(v):
        if t.is_Rational:
            A += t
        else:
            c, rad = t.as_coeff_Mul()
            rr = nsimplify(rad**2)
            assert rr.is_Integer and rad == sqrt(rr), f'{v} 不是 a＋b√r 的形式'
            assert r in (1, int(rr)), f'{v} 有兩種根號'
            r, coef = int(rr), coef + c
    d = ilcm(A.q, coef.q) if coef else A.q
    return int(A * d), int(coef * d), r, int(d)


def _rad(Q, r):
    """Q√r（Q≠0）的 LaTeX，不含正負號。"""
    a = abs(Q)
    return ('' if a == 1 else str(a)) + rf'\sqrt{{{r}}}'


def rt(v):
    r"""數的 LaTeX（課本寫法）：5、-\dfrac{2}{3}、-3+\sqrt{5}、\dfrac{1+2\sqrt{3}}{2}、\dfrac{\sqrt{5}}{2}。"""
    P, Q, r, d = parts(v)
    if Q == 0 or r == 1:
        w = R(P + Q, d)
        if w.q == 1:
            return str(w.p)
        return ('-' if w < 0 else '') + rf'\dfrac{{{abs(w.p)}}}{{{w.q}}}'
    if P == 0:
        body = _rad(Q, r)
        return ('-' if Q < 0 else '') + (body if d == 1 else rf'\dfrac{{{body}}}{{{d}}}')
    num_ = f'{P}' + ('+' if Q > 0 else '-') + _rad(Q, r)
    return num_ if d == 1 else rf'\dfrac{{{num_}}}{{{d}}}'


def plain(v):
    """numeric 題的標準答案字串：5、-2/3、-3+√5、(1+2√3)/2、√5/2。"""
    P, Q, r, d = parts(v)
    if Q == 0 or r == 1:
        w = R(P + Q, d)
        return str(w.p) if w.q == 1 else f'{w.p}/{w.q}'
    rad = ('' if abs(Q) == 1 else str(abs(Q))) + f'√{r}'
    if P == 0:
        return ('-' if Q < 0 else '') + (rad if d == 1 else f'{rad}/{d}')
    num_ = f'{P}' + ('+' if Q > 0 else '-') + rad
    return num_ if d == 1 else f'({num_})/{d}'


def pm_tex(rs, var='x'):
    r"""解的寫法：兩個無理數解寫成 x=\dfrac{1\pm\sqrt{13}}{3}；有理數解寫 x=a 或 x=b；重根、無解另寫。"""
    if not rs:
        return '無解'
    if len(rs) == 1:
        return rf'${var}={rt(rs[0])}$（重根）'
    P1, Q1, r1, d1 = parts(rs[-1])
    if Q1 and r1 != 1:
        P2, Q2, r2, d2 = parts(rs[0])
        assert (P1, abs(Q1), r1, d1) == (P2, abs(Q2), r2, d2), rs
        body = rf'\pm{_rad(Q1, r1)}'
        if P1 == 0:
            tex = (rf'\pm\dfrac{{{_rad(Q1, r1)}}}{{{d1}}}' if d1 != 1 else body)
        else:
            tex = f'{P1}{body}' if d1 == 1 else rf'\dfrac{{{P1}{body}}}{{{d1}}}'
        return f'${var}={tex}$'
    return ' 或 '.join(f'${var}={rt(r)}$' for r in sorted(rs, key=float, reverse=True))


# ───────── 多項式的 LaTeX ─────────
def pt(e, v='x'):
    r"""多項式（x）依降冪寫；有分數係數時逐項寫成 \dfrac。"""
    e = expand(e)
    P = Poly(e, x)
    if all(c.q == 1 for c in P.all_coeffs()):
        return _pt(e).replace('x', v)
    out = ''
    for (dg,), c in sorted(P.terms(), key=lambda t: -t[0][0]):
        mono = '' if dg == 0 else (v if dg == 1 else f'{v}^{dg}')
        a = abs(c)
        if mono and a == 1:
            body = mono
        elif a.q == 1:
            body = f'{a.p}{mono}'
        else:
            body = rf'\dfrac{{{a.p}}}{{{a.q}}}{mono}'
        out += ('-' if c < 0 else ('+' if out else '')) + body
    return out or '0'


def eq_tex(lhs, rhs=0):
    return f'{pt(lhs)}={pt(rhs)}'


def xh(h):
    r"""x＋h 的 LaTeX（h 可以是分數）：x+3、x-\dfrac{5}{4}。"""
    h = nsimplify(h)
    if h == 0:
        return 'x'
    return 'x' + ('+' if h > 0 else '-') + rt(abs(h))


def sq_tex(h, k_):
    """(x＋h)²＝k 的 LaTeX。"""
    return f'({xh(h)})^2={rt(k_)}'


def lin(a, b, v='x'):
    """一次式 ax＋b（a、b 整數）。"""
    if a == 0:
        return str(b)
    head = ('' if a == 1 else '-' if a == -1 else str(a)) + v
    return head if b == 0 else head + (f'+{b}' if b > 0 else f'-{-b}')


# ───────── 解、配方、判別式 ─────────
def roots(e):
    """e＝0 的實數解（由小到大，重根只列一次，無解是 []）。"""
    sol = [s for s in solve(expand(e), x) if s.is_real]
    out = []
    for s in sorted(sol, key=float):
        s = nsimplify(s)
        if not any(same(s, o) for o in out):
            out.append(s)
    return out


def abc(e):
    P = Poly(expand(e), x)
    assert P.degree() == 2, e
    return tuple(P.all_coeffs())


def disc(e):
    return discriminant(Poly(expand(e), x))


def completed(e):
    """e＝0 配方成 (x＋h)²＝k，回傳 (h, k)。"""
    a, b, c = abc(e)
    return nsimplify(b / (2 * a)), nsimplify((b**2 - 4 * a * c) / (4 * a**2))


def square_box(e_with_B, B):
    """□（符號 B）使式子成為完全平方式的所有值。"""
    return sorted({nsimplify(s) for s in solve(disc(e_with_B), B)}, key=float)


# ───────── 選項 ─────────
def nv(v):
    v = nsimplify(v)
    return raw(f'${rt(v)}$', v)


def npick(correct, cands):
    """正確的數＋依序取 3 個不同的錯誤數（常見錯法排前面）。"""
    out, seen = [nv(correct)], [nsimplify(correct)]
    for c in cands:
        c = nsimplify(c)
        if not any(same(c, s) for s in seen):
            out.append(nv(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def reduce_frac(P, Q, d):
    """(P±Q√r)/d 約分。"""
    g = gcd(gcd(abs(P), abs(Q)), d)
    return P // g, Q // g, d // g


def formula_steps(e):
    r"""公式解的過程（LaTeX 片段串）：a、b、c、判別式、代入、化簡。e 的係數要是整數。"""
    a, b, c = abc(e)
    D = disc(e)
    P_ = lambda v: f'({v})' if v < 0 else f'{v}'
    s = [rf'$a={a}$，$b={b}$，$c={c}$', rf'$b^2-4ac={P_(b)}^2-4\times{P_(a)}\times{P_(c)}={D}$']
    rs = roots(e)
    if D < 0:
        s.append(r'判別式小於 $0$，方程式無解')
    elif D == 0:
        s.append(rf'$x=-\dfrac{{b}}{{2a}}={rt(rs[0])}$（重根）')
    else:
        mb = f'-({b})' if b < 0 else f'-{b}'
        s.append(rf'$x=\dfrac{{{mb}\pm\sqrt{{{D}}}}}{{2\times{P_(a)}}}$，{pm_tex(rs)}')
    return s


# ───────── 題目產生器（課後檢核、魔王戰、回家作業共用） ─────────
def sqrt_tex(v):
    r"""√v 化成最簡根式的 LaTeX。"""
    return rt(sqrt(nsimplify(v)))


def explain(e, method, show=None):
    r"""解 e＝0 的過程（LaTeX）。method：'sqrt'（show＝(A, B, C) 表示 (Ax＋B)²＝C）、'cs'（配方法）、'formula'（公式解）。"""
    rs = roots(e)
    if method == 'sqrt':
        A, Bc, C = show
        inner = lin(A, Bc)
        out = rf'${inner}=\pm{sqrt_tex(C)}$' if C > 0 else rf'${inner}=0$'
        return out + '，' + pm_tex(rs)
    if method == 'cs':
        a, b, c = abc(e)
        h, kk = completed(e)
        out = ''
        if a != 1:
            out += rf'同除以 ${rt(a)}$：${eq_tex(expand(e / a))}$；'
        out += rf'移項、兩邊同加 $\left({rt(abs(h))}\right)^2$：${sq_tex(h, kk)}$，'
        if kk > 0:
            out += rf'${xh(h)}=\pm{sqrt_tex(kk)}$，' + pm_tex(rs)
        elif kk == 0:
            out += pm_tex(rs)
        else:
            out += '右邊是負數，任何數的平方都不是負數，所以無解'
        return out
    return '，'.join(formula_steps(e))


def auto_wrongs(rs, want):
    """解的常見錯誤：另一個解、正負號、漏除分母、忘了開根號。"""
    out = [r for r in rs if not same(r, want)]
    P, Q, r, d = parts(want)
    if Q and r != 1:
        out += [R(-P, d) + R(Q, d) * sqrt(r), R(P, 1) + Q * sqrt(r), R(P + Q * r, d), R(P, d) + Q * sqrt(r), -want]
    else:
        out += [-want] + [-o for o in out] + [want + 1, want - 1, 2 * want]
    return out


def solve_item(e, which, method, show=None, stem=None, wrongs=(), rhs_tex=None):
    """解方程式，問較大／較小的解或重根（which＝'大'／'小'／'重'）。"""
    from quizlib import value
    rs = roots(e)
    if which == '重':
        assert len(rs) == 1, e
        want = rs[0]
    else:
        assert len(rs) == 2, e
        want = rs[-1] if which == '大' else rs[0]
    tex = stem or f'${eq_tex(e)}$'
    how = {'sqrt': '', 'cs': '用配方法', 'formula': '用公式解'}[method]
    ask = '重根是多少？' if which == '重' else f'較{which}的解是多少？'
    return value(f'{how}解方程式 {tex}，{ask}', want, npick(want, list(wrongs) + auto_wrongs(rs, want)), explain(e, method, show))


def k_item(e, wrongs=(), stem=None):
    """配方成 (x＋h)²＝k，問 k。"""
    from quizlib import value
    h, kk = completed(e)
    tex = stem or f'${eq_tex(e)}$'
    return value(rf'用配方法把 {tex} 化成 $({xh(h)})^2=k$ 的形式，$k$ 是多少？', kk,
                 npick(kk, list(wrongs) + [-kk, kk + 2 * h**2, h**2, kk - 2 * h**2]), explain(e, 'cs').split('，')[0] + '。')


def disc_item(e, wrongs=(), stem=None):
    from quizlib import value
    D = disc(e)
    a, b, c = abc(e)
    tex = stem or f'${eq_tex(e)}$'
    expl = formula_steps(e)
    return value(rf'方程式 {tex} 的判別式 $b^2-4ac$ 是多少？', D, npick(D, list(wrongs) + [b**2 + 4 * a * c, -D, b**2 - 2 * a * c, b - 4 * a * c]), '，'.join(expl[:2]) + '。')


KINDS = ['有兩個不同的解', '有重根（只有一個解）', '無解', '有無限多個解']


def kind_item(e, stem=None):
    """解的情形（依判別式）。"""
    from quizlib import statement
    D = disc(e)
    t = 0 if D > 0 else 1 if D == 0 else 2
    opts = [(KINDS[t], True)] + [(KINDS[i], False) for i in range(4) if i != t]
    tex = stem or f'${eq_tex(e)}$'
    word = '大於' if D > 0 else '等於' if D == 0 else '小於'
    return statement(rf'方程式 {tex} 的解是什麼情形？', opts, '，'.join(formula_steps(e)[:2]) + rf'，判別式{word} $0$，所以{KINDS[t].split("（")[0]}。')


def box_item(poly_B, Bsym, stem_tex, wrongs, explanation):
    """□（Bsym）使 poly 成為完全平方式（只有一個值）。"""
    from quizlib import value
    vals = square_box(poly_B, Bsym)
    assert len(vals) == 1, vals
    return value(rf'${stem_tex}$ 是一個完全平方式，□ 是多少？', vals[0], npick(vals[0], list(wrongs)), explanation)


def svg_tiles(kk):
    """1 個 x²、kk 個 x 長條的示意圖（課本 p.178 自我評量第 2 題的畫法）。"""
    X, W = 52, 14
    parts_ = [f'<rect x="20" y="20" width="{X}" height="{X}" fill="#ecdff3" stroke="#1f2a56" stroke-width="1.5"/>',
              f'<text x="{20 + X / 2}" y="{20 + X / 2 + 5}" text-anchor="middle" font-style="italic">x²</text>',
              f'<text x="{20 + X / 2}" y="14" text-anchor="middle" font-style="italic" font-size="13">x</text>',
              f'<text x="{20 + X + 14}" y="{20 + X / 2 + 6}" text-anchor="middle" font-size="20">+</text>']
    x0 = 20 + X + 28
    for i in range(kk):
        xx = x0 + i * (W + 6)
        parts_.append(f'<rect x="{xx}" y="20" width="{W}" height="{X}" fill="#dbeafb" stroke="#1f2a56" stroke-width="1.2"/>')
        parts_.append(f'<text x="{xx + W / 2}" y="{20 + X / 2 + 5}" text-anchor="middle" font-style="italic" font-size="12">x</text>')
    xe = x0 + kk * (W + 6)
    parts_.append(f'<text x="{x0 + W / 2}" y="14" text-anchor="middle" font-size="12">1</text>')
    parts_.append(f'<text x="{xe + 8}" y="{20 + X / 2 + 6}" text-anchor="middle" font-size="20">+</text>')
    parts_.append(f'<rect x="{xe + 22}" y="{20 + X / 2 - 8}" width="16" height="16" fill="#d6f0ec" stroke="#1f2a56" stroke-width="1.2"/>')
    parts_.append(f'<text x="{xe + 30}" y="{20 + X / 2 + 5}" text-anchor="middle" font-size="12">1</text>')
    parts_.append(f'<text x="{xe + 46}" y="{20 + X / 2 + 6}" font-size="15">幾個？</text>')
    width = xe + 100
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 90" width="{width}" height="90" '
            f'font-family="Times New Roman, serif" font-size="16">' + ''.join(parts_) + '</svg>')
