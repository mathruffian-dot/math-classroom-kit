r"""八上 4-1：用 SymPy 核算盤點清單的官方答案、課程裡每一格數值答案與每個「解」的選項。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g8-4-1.mjs          # 產生 scripts/lessons-src/g8-4-1-checks.json
  python -X utf8 scripts/lessons-src/g8-4-1-check.py

inventory：
- eq：lhs＝rhs 的全部解（solve）要等於教用版的 roots。
- same：lhs 與 rhs 展開後相等（整理後的方程式）。
- value：代入值等於 want。isroot：x＝v 是不是解要等於 want。
- param：x＝v 代入 poly＝0 求未知數 unk，要等於 want；有 other 時再求方程式的另一解。
- classify：哪些是一元二次方程式（移項後只含 x、最高次數 2；rhs 為 null＝不是方程式）。
checks（課程）：eq（pick＝min／max／only／nonzero／pos）、param、other、value、fill（□＝B 的唯一解）、degree、classify、pickroots。
"""
import json
import sys
from pathlib import Path

from sympy import Poly, Rational, expand, nsimplify, solve, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x, m, n, B = symbols('x m n B')
NAMES = {'x': x, 'm': m, 'n': n, 'B': B}
bad = 0


def expr(s):
    return sympify(s, locals=NAMES, rational=True)


def num(s):
    return nsimplify(Rational(str(s).replace('−', '-')))


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def roots(lhs, rhs):
    e = expand(expr(lhs) - expr(rhs))
    sol = solve(e, x)
    assert all(s.is_rational for s in sol), f'{lhs}={rhs} 有非有理數解 {sol}'
    return sorted(set(nsimplify(s) for s in sol))


def is_quadratic(lhs, rhs):
    if rhs is None:
        return False
    e = expand(expr(lhs) - expr(rhs))
    return not (e.free_symbols - {x}) and e != 0 and not e.is_number and Poly(e, x).degree() == 2


def param(poly, v, unk):
    u = NAMES[unk]
    sol = solve(expr(poly).subs(x, num(v)), u)
    assert len(sol) == 1, f'{poly} 在 x={v} 時 {unk} 的解 {sol}'
    full = expand(expr(poly).subs(u, sol[0]))
    assert Poly(full, x).degree() == 2, f'{poly}：代入後不是二次方程式'
    return sol[0], full


inventory = json.loads((ROOT / 'content/sources/g8-4-1-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for item in inventory['items']:
    for pr in item.get('problems', []):
        t = pr['type']
        if t == 'text':
            continue
        n_inv += 1
        where = f"{item['label']} {pr['expr']}"
        if t == 'eq':
            got = roots(pr['lhs'], pr['rhs'])
            if got != sorted(num(r) for r in set(pr['roots'])):
                fail(f'{where}：解是 {got}，教用版 {pr["roots"]}')
        elif t == 'same':
            if expand(expr(pr['lhs']) - expr(pr['rhs'])) != 0:
                fail(f'{where}：{pr["lhs"]} ≠ {pr["rhs"]}')
        elif t == 'value':
            if expr(pr['value']) != num(pr['want']):
                fail(f'{where}：值是 {expr(pr["value"])}')
        elif t == 'isroot':
            ok = expand(expr(pr['lhs']) - expr(pr['rhs'])).subs(x, num(pr['x'])) == 0
            if ok != pr['want']:
                fail(f'{where}：代入結果 {ok}')
        elif t == 'param':
            mv, full = param(pr['poly'], pr['x'], pr['unk'])
            if mv != num(pr['want']):
                fail(f'{where}：{pr["unk"]}＝{mv}')
            if 'other' in pr:
                rs = [r for r in roots(str(full), '0') if r != num(pr['x'])]
                if rs != [num(pr['other'])]:
                    fail(f'{where}：另一解 {rs}')
        elif t == 'classify':
            got = [i for i, (l, r) in enumerate(pr['eqs']) if is_quadratic(l, r)]
            if got != pr['correct']:
                fail(f'{where}：一元二次方程式是 {got}')
        else:
            fail(f'{where}：不認得的型別 {t}')

rows = json.loads((ROOT / 'scripts/lessons-src/g8-4-1-checks.json').read_text(encoding='utf8'))
n_rows = 0
for r in rows:
    n_rows += 1
    k = r['kind']
    want = num(r['answer']) if 'answer' in r else None
    if k == 'eq':
        rs = roots(r['lhs'], r['rhs'])
        pick = r['pick']
        if pick == 'min':
            got = rs[0] if len(rs) == 2 else None
        elif pick == 'max':
            got = rs[-1] if len(rs) == 2 else None
        elif pick == 'only':
            got = rs[0] if len(rs) == 1 else None
        elif pick == 'nonzero':
            nz = [v for v in rs if v != 0]
            got = nz[0] if len(nz) == 1 and 0 in rs else None
        elif pick == 'pos':
            ps = [v for v in rs if v > 0]
            got = ps[0] if len(ps) == 1 else None
        if got != want:
            fail(f"{r['id']}：{r['lhs']}={r['rhs']} 的解 {rs}，{pick} 不是 {r['answer']}")
    elif k in ('param', 'other'):
        mv, full = param(r['expr'], r['x'], r['unk'])
        got = mv if k == 'param' else [v for v in roots(str(full), '0') if v != num(r['x'])]
        if (k == 'param' and got != want) or (k == 'other' and got != [want]):
            fail(f"{r['id']}：{k} 算出 {got}，填的是 {r['answer']}")
    elif k == 'value':
        if expr(r['expr']) != want:
            fail(f"{r['id']}：值是 {expr(r['expr'])}")
    elif k == 'fill':
        diff = expand(expr(r['lhs']) - expr(r['rhs']))
        coeffs = Poly(diff, x).all_coeffs()
        sols = {s for c in coeffs if c.has(B) for s in solve(c, B)}
        valid = [s for s in sols if all(expand(c.subs(B, s)) == 0 for c in coeffs)]
        if valid != [want]:
            fail(f"{r['id']}：□ 的解是 {valid}")
    elif k == 'degree':
        e = expand(expr(r['lhs']) - expr(r['rhs']))
        if Poly(e, x).degree() != want:
            fail(f"{r['id']}：次數是 {Poly(e, x).degree()}")
    elif k == 'classify':
        got = [i for i, (l, rr) in enumerate(r['eqs']) if is_quadratic(l, rr)]
        if got != r['correct']:
            fail(f"{r['id']}：一元二次方程式是 {got}")
    elif k == 'classcount':
        got = sum(1 for l, rr in r['eqs'] if is_quadratic(l, rr))
        if got != want:
            fail(f"{r['id']}：一元二次方程式有 {got} 個")
    elif k == 'pickroots':
        rs = roots(r['lhs'], r['rhs'])
        truth = [i for i, o in enumerate(r['options']) if sorted(num(v) for v in set(o)) == rs]
        if truth != r['correct']:
            fail(f"{r['id']}：正確選項是 {truth}")
    else:
        fail(f"{r['id']}：不認得的 kind {k}")

print(f"{'✓' if not bad else '✗'} 官方答案 {n_inv} 題、課程數值格與選項 {n_rows} 筆，{bad} 筆不一致")
sys.exit(1 if bad else 0)
