r"""八上 2-1 平方根的意義：課後檢核題庫、魔王戰、回家作業共用的小工具（只給 g8-2-1*.py 用）。

數的寫法：用「顯示字串」同時決定 LaTeX 和 SymPy 值，避免題目、選項和答案對不起來。
  整數 7、負數 -7、小數 0.4、分數 4/7、-4/7、帶分數 1+7/9（顯示成 1\dfrac{7}{9}）、
  根號 √17、-√17、√(3/7)、√1.3、±√17、±4/7（± 只用在文字敘述，值取正的那一個）。
"""
import re

from sympy import Rational, floor, nsimplify, simplify, sqrt, sympify

R = Rational


def val(s):
    """顯示字串 → SymPy 值（± 取正的）。"""
    t = str(s).replace('−', '-').replace('±', '').replace(' ', '')
    m = re.fullmatch(r'(-?)(\d+)\+(\d+)/(\d+)', t)
    if m:  # 帶分數
        v = int(m.group(2)) + R(int(m.group(3)), int(m.group(4)))
        return -v if m.group(1) else v
    t = re.sub(r'√\((\d+)/(\d+)\)', r'sqrt(Rational(\1,\2))', t)
    t = re.sub(r'√([\d.]+)', r'sqrt(\1)', t)
    t = re.sub(r'(\d+)/(\d+)', r'Rational(\1,\2)', t)
    return nsimplify(sympify(t, locals={'sqrt': sqrt, 'Rational': R}, rational=True))


def tex(s):
    """顯示字串 → LaTeX（不含 $）。"""
    t = str(s).replace('−', '-').replace(' ', '')
    pm = t.startswith('±')
    t = t.lstrip('±')
    neg = t.startswith('-')
    t = t.lstrip('-')
    m = re.fullmatch(r'(\d+)\+(\d+)/(\d+)', t)
    if m:
        body = rf'{m.group(1)}\dfrac{{{m.group(2)}}}{{{m.group(3)}}}'
    elif re.fullmatch(r'√\((\d+)/(\d+)\)', t):
        a, b = re.fullmatch(r'√\((\d+)/(\d+)\)', t).groups()
        body = rf'\sqrt{{\dfrac{{{a}}}{{{b}}}}}'
    elif re.fullmatch(r'√([\d.]+)', t):
        body = rf'\sqrt{{{t[1:]}}}'
    elif re.fullmatch(r'(\d+)/(\d+)', t):
        a, b = t.split('/')
        body = rf'\dfrac{{{a}}}{{{b}}}'
    elif re.fullmatch(r'[\d.]+', t):
        body = t
    else:
        raise ValueError(f'看不懂的數：{s}')
    return ('\\pm' if pm else '') + ('-' if neg else '') + body


def T(s):
    return f'${tex(s)}$'


def o(x):
    """選項：顯示字串，或 (LaTeX, 值) 自訂。回傳 quizlib 的 (文字, 值, 最簡)。"""
    if isinstance(x, tuple):
        t, v = x
        try:  # 顯示字串（441/2、-0.81）也轉成 LaTeX
            return (f'${tex(t)}$', nsimplify(v), True)
        except ValueError:
            pass
        return (t if t.startswith('$') or re.search(r'[一-鿿]', t) else f'${t}$', nsimplify(v), True)
    return (T(x), val(x), True)


def same(u, v):
    return simplify(nsimplify(u) - nsimplify(v)) == 0


def show(v):
    """SymPy 值 → 顯示字串（整數、分數；√n、−√n；小數請自己寫）。"""
    v = nsimplify(v)
    if v.is_Integer:
        return str(v)
    if v.is_Rational:
        return f'{v.p}/{v.q}'
    sq = simplify(v * v)
    if sq.is_Integer:
        return ('-' if v < 0 else '') + f'√{sq}'
    raise ValueError(v)


def dec(v, d=1):
    """有限小數的顯示字串（例如 Rational(9,10) → 0.9）。"""
    v = nsimplify(v)
    s = f'{float(v):.{d}f}'
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    assert same(val(s), v), (v, s)
    return s


def floor1(v):
    return R(int(floor(v * 10)), 10)


def round1(v):
    q = floor(v * 10)
    return R(int(q) + (1 if v * 10 - q >= R(1, 2) else 0), 10)


def lohi(v):
    lo = int(floor(v))
    assert lo != v
    return lo, lo + 1
