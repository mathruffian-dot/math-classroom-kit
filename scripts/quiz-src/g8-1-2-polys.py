r"""1-2 檢查工具共用：從課程、題庫的文字裡抽出多項式（$…$ 的 LaTeX 與純文字的 2x²−3x＋1 寫法），展開後正規化，給洩答／近重複檢查比對。

polys(text)      → 文字裡出現的多項式（展開後至少兩項）的集合，每一個 ＝ 的兩邊、每一個括號運算式都算
polys(text, 1)   → 也包含單項式（例如 −4x）
polys(text, groups=False) → 只算整個運算式（不拆出括號內的各式），給「IRS 問的式子」用
規則：運算式 (A)+(B)−(C) 本身算一筆（展開後就是答案），每一個括號內的 A、B、C 也各算一筆。
"""
import re

from sympy import Poly, expand, symbols, sympify

x = symbols('x')
SUP = {'²': '^2', '³': '^3', '−': '-', '－': '-', '＋': '+', '＝': '=', '×': '*', '·': '*', '（': '(', '）': ')', '，': ',', '．': '.'}


def clean(t):
    t = t or ''
    for a, b in SUP.items():
        t = t.replace(a, b)
    return t


def _parse(s):
    s = s.strip().strip(',').strip()
    if not s or 'x' not in s:
        return None
    s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
    s = s.replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\left', '').replace(r'\right', '').replace(r'\,', '')
    s = re.sub(r'\\textcolor\{[^}]*\}\{([^{}]*)\}', r'\1', s)
    if '\\' in s or '|' in s or '?' in s:
        return None
    s = s.replace('{', '(').replace('}', ')').replace('^', '**').replace(' ', '')
    s = re.sub(r'(\d)(x|\()', r'\1*\2', s)
    s = re.sub(r'(x|\))(\(|x|\d)', r'\1*\2', s)
    if s.count('(') != s.count(')') or re.search(r'[^0-9x+\-*/().]', s) or re.search(r'[+\-*/]$', s) or re.match(r'^[*/]', s):
        return None
    try:
        e = expand(sympify(s, locals={'x': x}))
    except Exception:
        return None
    if not e.free_symbols <= {x} or not e.is_polynomial(x):
        return None
    return e


def _groups(s):
    """括號運算式裡的每一個括號內容。"""
    return re.findall(r'\(([^()]*)\)', s)


def chunks(text):
    t = clean(text)
    out = re.findall(r'\$([^$]+)\$', t)
    rest = re.sub(r'\$[^$]+\$', ' ', t)
    out += re.findall(r'[0-9x\^()+\-*/. ]*x[0-9x\^()+\-*/. ]*(?:=[0-9x\^()+\-*/. ]+)*', rest)
    return out


def polys(text, monomials=False, groups=True):
    found = set()
    for c in chunks(text):
        for piece in re.split(r'=|,|、|；|;|:|：|\\quad|\\text\{[^}]*\}', c):
            e = _parse(piece)
            if e is not None:
                cand = [e] + [g for g in (_parse(gg) for gg in _groups(piece.replace('{', '(').replace('}', ')')) if groups and '(' in piece) if g is not None]
                for ee in cand:
                    if ee == 0:
                        continue
                    n = len(Poly(ee, x).terms())
                    if n >= 2 or (monomials and n == 1):
                        found.add(str(ee))
    return found


if __name__ == '__main__':
    assert polys(r'$(x^2+6x+5)+(3x^2+2x+4)=4x^2+8x+9$') >= {'4*x**2 + 8*x + 9', 'x**2 + 6*x + 5', '3*x**2 + 2*x + 4'}
    assert 'x**2 + x - 5' in polys('小安算 (2x²−3x＋1)−(x²−4x＋6)：① ＝2x²−3x＋1−x²−4x＋6')
    assert polys(r'$-(4x^2-x+7)$') >= {'-4*x**2 + x - 7'}
    assert polys(r'$\dfrac{1}{2}x^2+3$') == {'x**2/2 + 3'}
    assert not polys(r'$\dfrac{2}{x}$、$|x-4|$')
    print('ok', polys('小安算 (2x²−3x＋1)−(x²−4x＋6)'))
