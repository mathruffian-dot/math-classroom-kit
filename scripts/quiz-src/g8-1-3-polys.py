r"""1-3 自查共用：從題目文字（LaTeX $…$ 與全形 Unicode 寫法）抽出多項式、除法、求 A 的關係，正規化成可以比對的鍵。

- parse(s)：一段算式字串 → SymPy 式子（x 的多項式或數），不能解析回傳 None。
- frags(text)：文字裡的算式片段（$…$ 裡的 LaTeX、$ 外面的 Unicode 算式）。
- polys(text)：每個片段、以及「＝」兩邊、「÷」兩邊各自展開後的多項式（正規化字串）。
- divs(text)：除法 (被除式, 除式)：「(A)÷(B)」「A 除以 B」。
- rels(text)：「A 除以 B 得商式 Q，餘式 R」「N 除以 A 得商式 Q，餘式 R」「N＝B×A＋R」：算出 A，回傳 ('A', 多項式)。
- key(e)：多項式的正規化字串；nontrivial(e)：拿來比對互給答案的多項式（兩項以上，或單項式係數絕對值 ≥10、次數 ≥3）。
"""
import re

from sympy import Poly, Symbol, cancel, expand, nsimplify, sympify
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

x = Symbol('x')
A_ = Symbol('A')
TR = standard_transformations + (implicit_multiplication_application,)
BS = chr(92)


def clean(s):
    """LaTeX／Unicode → SymPy 可以讀的字串（不含 = 與 ÷ 的切分）。"""
    t = s
    for a, b in [('－', '-'), ('−', '-'), ('＋', '+'), ('＝', '='), ('×', '*'), ('‧', '*'), ('·', '*'), ('（', '('), ('）', ')'), ('²', '^2'), ('³', '^3'), ('⁴', '^4'),
                 ('÷', '÷'), ('　', ' ')]:
        t = t.replace(a, b)
    t = t.replace(BS + 'left', '').replace(BS + 'right', '').replace(BS + 'Big', '').replace(BS + 'big', '')
    for _ in range(3):
        t = re.sub(BS * 2 + r'd?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
    t = t.replace(BS + 'cdot', '*').replace(BS + 'times', '*').replace(BS + 'div', '÷').replace(BS + 'quad', '□').replace(BS + 'square', '□').replace(BS + ',', '')
    t = re.sub(BS * 2 + r'textcolor\{[^{}]*\}\{([^{}]*)\}', r'(\1)', t)
    t = t.replace('{', '(').replace('}', ')').replace('$', ' ')
    t = re.sub(r'\^\s*\((\d+)\)', r'**\1', t)  # x^{2}（大括號已換成小括號）
    t = re.sub(r'\^\s*(\d)', r'**\1', t)
    return t


def parse(s):
    s = s.strip().strip('，。、；：:,.').strip()
    if not s or '□' in s or '?' in s or '？' in s:
        return None
    if not re.fullmatch(r'[0-9x+\-*/(). A]+', s):
        return None
    if re.search(r'[+\-*/]\s*$', s) or re.match(r'^\s*[*/]', s):
        return None
    try:
        e = parse_expr(s, transformations=TR, local_dict={'x': x, 'A': A_})
    except Exception:  # noqa: BLE001
        return None
    try:
        e = cancel(e)
        if e.has(A_):
            return None
        num, den = e.as_numer_denom()
        if den.has(x):
            return None
        return expand(e)
    except Exception:  # noqa: BLE001
        return None


MATHRUN = re.compile(r'[0-9x+\-−－＋＝=×÷‧·()（）²³/ ]{3,}')


def frags(text):
    text = text or ''
    out = [m for m in re.findall(r'\$([^$]+)\$', text)]
    rest = re.sub(r'\$[^$]+\$', ' ', text)
    out += [m for m in MATHRUN.findall(rest) if 'x' in m]
    return out


def key(e):
    return str(expand(e))


def is_poly(e):
    return e is not None and (e.is_number or e.is_polynomial(x))


def nontrivial(e):
    e = expand(e)
    if e.is_number:
        return False
    p = Poly(e, x)
    if len(p.terms()) >= 2:
        return True
    c = p.LC()
    return abs(c) >= 10 or p.degree() >= 3


def pieces(f):
    """一個片段依 ＝、÷、逗號切開。"""
    c = clean(f)
    return [p for p in re.split(r'[=÷,，、；;：:]', c)]


def terms(p):
    """一段算式最外層的各項（依最外層的＋、−切開），例如 (4x)²−2·4x·3＋3² → (4x)²、2·4x·3、3²。"""
    out, depth, cur = [], 0, ''
    for ch in p:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch in '+-' and depth == 0 and cur.strip() and not cur.rstrip().endswith(('*', '/')):
            out.append(cur)
            cur = ''
            continue
        cur += ch
    out.append(cur)
    return out


def factors(t):
    """一項裡最外層相乘的各個因式（依最外層的 * 切開，** 是次方不切），例如 -3x**2*(□) → -3x**2、(□)。"""
    t = t.replace('**', '^')
    out, depth, cur = [], 0, ''
    for ch in t:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == '*' and depth == 0:
            out.append(cur)
            cur = ''
            continue
        cur += ch
    out.append(cur)
    return [f.strip().replace('^', '**') for f in out if f.strip()]


def polys(text, with_terms=True):
    """片段、＝與÷兩邊、以及每一邊最外層的各項（2026-11-26 Codex 首輪：(4x)² 和下一行的 16x² 上下並列也算寫出答案）。"""
    out = set()
    for f in frags(text):
        whole = clean(f)
        for p in [whole] + pieces(f):
            e = parse(p)
            if is_poly(e) and e.has(x):
                out.add(key(e))
            if with_terms:
                for g in re.findall(r'\(([^()]+)\)', p):  # 括號裡的式子（例如 2(3x＋1) 的 3x＋1）與它的各項（第 3 次複審：被除式裡的 9x²）
                    for gg in [g] + terms(g):
                        e = parse(gg)
                        if is_poly(e) and e.has(x):
                            out.add(key(e))
                for t in terms(p):
                    e = parse(t)
                    if is_poly(e) and e.has(x):
                        out.add(key(e))
                    for fct in factors(t):  # 乘法題的已知因式（第 2 次複審：−3x²×□＝24x³ 的 −3x²）
                        e = parse(fct)
                        if is_poly(e) and e.has(x):
                            out.add(key(e))
    return out


def _dkey(a, b):
    """除法鍵：除式的首項係數取正（被除式、除式同時換號是同一題，第 3 次複審）。"""
    from sympy import Poly as _P
    if _P(b, x).LC() < 0 if b.has(x) else b < 0:
        a, b = -a, -b
    return (key(a), key(b))


def divs(text):
    """除法：(A)÷(B)、A÷B、A 除以 B；乘除互逆「K×(　)＝P」也算 P÷K。"""
    out = set()
    t = text or ''
    for f in frags(t):
        c = clean(f)
        m = re.match(r'\s*(.+?)\*\(\s*□\s*\)\s*=\s*(.+)$', c)
        if m:
            k_, p_ = parse(m.group(1)), parse(m.group(2))
            if is_poly(k_) and is_poly(p_) and k_ != 0:
                out.add(_dkey(p_, k_))
    for f in frags(t):
        c = clean(f)
        if '÷' in c:
            parts = c.split('÷')
            for i in range(len(parts) - 1):
                left = re.split(r'[=,，]', parts[i])[-1]
                right = re.split(r'[=,，]', parts[i + 1])[0]
                a, b = parse(left), parse(right)
                if is_poly(a) and is_poly(b) and b != 0:
                    out.add(_dkey(a, b))
    for m in re.finditer(r'\$([^$]+)\$\s*除以\s*(?:多項式\s*)?\$([^$]+)\$', t):
        a, b = parse(clean(m.group(1))), parse(clean(m.group(2)))
        if is_poly(a) and is_poly(b) and b != 0:
            out.add(_dkey(a, b))
    return out


def _num(s):
    e = parse(clean(s))
    return e


def rels(text):
    """求 A 的題目：算出 A（多項式）。"""
    t = text or ''
    out = set()
    m = re.search(r'\$?A\$?\s*除以\s*\$([^$]+)\$\s*得商式(?:為)?\s*\$([^$]+)\$[，,]\s*餘式(?:為)?\s*\$([^$]+)\$', t)
    if m:
        dv, q, r = (_num(g) for g in m.groups())
        if None not in (dv, q, r):
            out.add(('A', key(expand(dv * q + r))))
    m = re.search(r'\$([^$]+)\$\s*除以(?:多項式)?\s*\$?A\$?\s*得商式(?:為)?\s*\$([^$]+)\$[，,]\s*餘式(?:為)?\s*\$([^$]+)\$', t)
    if m:
        n, q, r = (_num(g) for g in m.groups())
        if None not in (n, q, r):
            a = cancel((n - r) / q)
            if not a.as_numer_denom()[1].has(x):
                out.add(('A', key(expand(a))))
    for f in frags(t):
        c = clean(f)
        if 'A' in c and '=' in c:
            lhs, rhs = c.split('=', 1)
            try:
                L_ = parse_expr(lhs, transformations=TR, local_dict={'x': x, 'A': A_})
                R_ = parse_expr(rhs, transformations=TR, local_dict={'x': x, 'A': A_})
                from sympy import solve
                sol = solve(L_ - R_, A_)
                for s in sol:
                    s = cancel(s)
                    if not s.as_numer_denom()[1].has(x):
                        out.add(('A', key(expand(s))))
            except Exception:  # noqa: BLE001
                pass
    return out


def rel_divs(text):
    """求除式的題目移項後的除法（第 4 次複審：「3x²＋5x＋10＝(x＋2)×A＋12」移項後就是 (3x²＋5x−2)÷(x＋2)）。"""
    t = text or ''
    out = set()
    m = re.search(r'\$([^$]+)\$\s*除以(?:多項式)?\s*\$?A\$?\s*得商式(?:為)?\s*\$([^$]+)\$[，,]\s*餘式(?:為)?\s*\$([^$]+)\$', t)
    if m:
        n, q, r = (_num(g) for g in m.groups())
        if None not in (n, q, r) and q != 0:
            out.add(_dkey(expand(n - r), q))
    from sympy import Poly as _P
    for f in frags(t):
        c = clean(f)
        if 'A' in c and '=' in c and '÷' not in c:
            lhs, rhs = c.split('=', 1)
            try:
                L_ = parse_expr(lhs, transformations=TR, local_dict={'x': x, 'A': A_})
                R_ = expand(parse_expr(rhs, transformations=TR, local_dict={'x': x, 'A': A_}))
                if L_.has(A_) or not R_.has(A_):
                    continue
                B_ = R_.coeff(A_, 1)
                C_ = R_.coeff(A_, 0)
                if B_.has(x):
                    out.add(_dkey(expand(L_ - C_), B_))
            except Exception:  # noqa: BLE001
                pass
    return out


def problem_keys(text):
    """題目本身的鍵：除法 (n, d)、求 A 的結果、以及每個非顯然的多項式。"""
    ks = set()
    for a, b in divs(text):
        ks.add(('div', a, b))
    for r in rels(text):
        ks.add(r)
    for a, b in rel_divs(text):
        ks.add(('div', a, b))
    for p in polys(text, with_terms=False):
        e = sympify(p, locals={'x': x})
        if nontrivial(e):
            ks.add(('poly', p))
    # 第 3 次複審：單項式的次方 (ax)ⁿ 也算題目鍵（(−3x)² 和例 1 的 (3x)² 都是 9x²，只差平方後消去的符號）
    for f in frags(text):
        for pc in pieces(f):
            m = re.fullmatch(r'\s*\((-?\d*x)\)\*\*(\d)\s*', pc)  # 整段就是一個單項式的次方（不含算式中間的一項）
            if m:
                e = parse(m.group(0))
                if e is not None and abs(Poly(e, x).LC()) != 1:
                    ks.add(('poly', key(e)))
    return ks
