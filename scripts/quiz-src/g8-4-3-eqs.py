"""4-3 規準檢查共用：從文字抽出 x 的值與一元二次方程式（複製自 g8-4-1-eqs.py，4-3 自己維護，不改 4-1 的檔）。

抽取來源：
- $…$ 裡的每一個等號兩邊相減；
- 一般文字裡的算式（x²＋2x−3＝0、(x＋3)(x−2)＝6 這種全形或 Unicode 寫法）；
- 含參數的方程式（m、n、a、b）：同一段文字裡已知幾個「x＝v」，就能解幾個參數；
  參數個數 ≤ 已知的 x 值個數時代入解聯立，再還原成只含 x 的二次方程式
  （「若 x＝−2 為 x²＋5x＋m＝0 的一個解」→ x²＋5x＋6＝0；
   「若 x＝−3 與 x＝1/2 是 2x²＋mx＋n＝0 的兩個解」→ 2x²＋5x−3＝0）。
比對前清分母、提出公因數與負號（2x²−6x＝0 和 x²＝3x 算同一個）。
"""
import re

from sympy import Poly, expand, lcm, nsimplify, solve, symbols
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

x, m, n, a, b = symbols('x m n a b')
PARAMS = {m, n, a, b}
TR = standard_transformations + (implicit_multiplication_application,)
UNI = [('＝', '='), ('＋', '+'), ('−', '-'), ('－', '-'), ('²', '^2'), ('×', '*'), ('（', '('), ('）', ')'), ('·', '*')]


def clean(t):
    for _ in range(3):
        t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
    t = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', t)
    for u, v in [(r'\cdot', '*'), (r'\times', '*'), (r'\left', ''), (r'\right', ''), (r'\ ', ''), (r'\,', ''), ('[', '('), (']', ')'),
                 ('^', '**'), ('{', '('), ('}', ')')] + [(u, v.replace('^', '**')) for u, v in UNI]:
        t = t.replace(u, v)
    return t


def norm(e):
    p = Poly(expand(e), x)
    cs = p.all_coeffs()
    den = lcm([c.q for c in cs])
    p = Poly(expand(p.as_expr() * den), x)
    c = p.content() * (1 if p.LC() > 0 else -1)
    return expand(p.as_expr() / c)


def parse(s):
    s = s.strip()
    if not s or '\\' in s or re.search(r'[^-+*/()0-9xmnab. ]', s):
        return None
    try:
        e = parse_expr(s, transformations=TR, local_dict={'x': x, 'm': m, 'n': n, 'a': a, 'b': b})
    except Exception:
        return None
    if e.free_symbols - {x} - PARAMS:
        return None
    return nsimplify(e, rational=True)  # 小數（暖身的 5.8）轉成分數，才能清分母比較


def pieces(t):
    """文字裡的算式片段：$…$ 的內容，加上一般文字裡由數字、x、參數、運算符號組成的連續片段。"""
    out = [clean(s) for s in re.findall(r'\$([^$]+)\$', t or '')]
    plain = clean(re.sub(r'\$[^$]+\$', ' ', t or ''))
    out += re.findall(r'[0-9xmnab()+\-*/.= ]*=[0-9xmnab()+\-*/.= ]*', plain)
    return out


def xvalues(t):
    """文字裡寫出的「x＝v」（v 是數）。"""
    vs = []
    for piece in pieces(t):
        parts = piece.split('=')
        for l_, r_ in zip(parts, parts[1:]):
            L, R = parse(l_), parse(r_)
            if L == x and R is not None and R.is_number:
                vs.append(nsimplify(R))
    return vs


def eqs(t):
    """文字裡的一元二次方程式（含參數的題目代入已知的 x 值後還原）。"""
    out = set()
    params = []
    for piece in pieces(t):
        parts = piece.split('=')
        for l_, r_ in zip(parts, parts[1:]):
            L, R = parse(l_), parse(r_)
            if L is None or R is None:
                continue
            e = expand(L - R)
            if e == 0:
                continue
            fs = e.free_symbols
            if fs == {x} and Poly(e, x).degree() == 2:
                out.add(norm(e))
            elif x in fs and fs - {x}:
                params.append(e)
    xs = list(dict.fromkeys(xvalues(t)))
    for e in params:
        us = sorted(e.free_symbols - {x}, key=str)
        if len(us) > len(xs):
            continue
        sol = solve([e.subs(x, v) for v in xs[:len(us)]], us, dict=True)
        if len(sol) != 1 or len(sol[0]) != len(us):
            continue
        full = expand(e.subs(sol[0]))
        if full.free_symbols == {x} and Poly(full, x).degree() == 2:
            out.add(norm(full))
    out |= root_eqs(t)
    return out


def root_eqs(t):
    """一句話裡寫出兩個解（x＝r、x＝s，例如「兩個解是 x＝3 和 x＝−5」「x＝0 或 x＝5/2」），
    就等於給出方程式 (x−r)(x−s)＝0；「x＝r（重根）」等於 (x−r)²＝0（2026-11-26 第 2 次複審：題幹明列兩根會回答另一題）。"""
    out = set()
    for sent in re.split(r'[\n。；？?]', t or ''):
        vs = list(dict.fromkeys(xvalues(sent)))
        if len(vs) >= 2:
            for i in range(len(vs)):
                for j in range(i + 1, len(vs)):
                    out.add(norm((x - vs[i]) * (x - vs[j])))
        elif len(vs) == 1 and '重根' in sent:
            out.add(norm((x - vs[0])**2))
    return out


def roots_of(e):
    return sorted({nsimplify(r) for r in solve(e, x) if r.is_real})
