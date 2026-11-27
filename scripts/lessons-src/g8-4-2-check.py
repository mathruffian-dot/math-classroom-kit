r"""八上 4-2：用 SymPy 核算盤點清單的官方答案，以及課程裡每一格數值答案與每個選項。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g8-4-2.mjs          # 產生 scripts/lessons-src/g8-4-2-checks.json
  python -X utf8 scripts/lessons-src/g8-4-2-check.py

inventory（content/sources/g8-4-2-inventory.json）：
- eq：lhs＝rhs 的全部實數解（solve）要等於教用版的 roots；有 disc 時再核對判別式（移項成 ax²＋bx＋c＝0 後的 b²−4ac）。
- none：無解（判別式＜0）；有 k、h 時核對配方後 (x＋h)²＝k。
- square：□（B）使 poly 成為完全平方式（判別式＝0）的唯一值；squarem：兩個值（±）。
- ident：lhs 與 rhs 對 x 恆等，解出 unk，target 的值要等於 want（also：其他未知數的值）。
- value：數值。
checks（課程，g8-4-2.mjs 產生）：eq（pick＝min／max／only）、cs（配方後的 k，或 h）、disc、square、ident、value、pickroots、kind。
答案字串可以寫 √：(1+√13)/3、2√3、-3+√5。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Poly, Rational, discriminant, expand, nsimplify, simplify, solve, sqrt, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x, B, p, q, k, a, b, c, m = symbols('x B p q k a b c m')
NAMES = {'x': x, 'B': B, 'p': p, 'q': q, 'k': k, 'a': a, 'b': b, 'c': c, 'm': m, 'Rational': Rational, 'sqrt': sqrt}
bad = 0


def expr(s):
    return sympify(s, locals=NAMES, rational=True)


def num(s):
    s = str(s).replace('−', '-').replace(' ', '')
    s = re.sub(r'(\d)√', r'\1*√', s)
    s = re.sub(r'√\(', 'sqrt(', s)
    s = re.sub(r'√(\d+)', r'sqrt(\1)', s)
    return nsimplify(sympify(s, locals=NAMES, rational=True))


def same(u, v):
    return simplify(nsimplify(u) - nsimplify(v)) == 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def poly(lhs, rhs):
    return expand(expr(lhs) - expr(rhs))


def real_roots(e):
    sol = [s for s in solve(e, x) if s.is_real]
    out = []
    for s in sorted(sol, key=lambda t: float(t)):
        if not any(same(s, o) for o in out):
            out.append(nsimplify(s))
    return out


def disc(e):
    P = Poly(e, x)
    assert P.degree() == 2, f'{e} 不是二次'
    return discriminant(P)


def completed(e):
    """e＝0 配方成 (x＋h)²＝k：回傳 (h, k)。"""
    P = Poly(e, x)
    A, Bc, C = P.all_coeffs()
    return Bc / (2 * A), (Bc**2 - 4 * A * C) / (4 * A**2)


def square_values(pl):
    e = expr(pl)
    sols = solve(disc(e), B)
    return sorted({nsimplify(s) for s in sols}, key=float)


def ident(lhs, rhs, unk):
    d = expand(expr(lhs) - expr(rhs))
    eqs = Poly(d, x).all_coeffs()
    sol = solve(eqs, [NAMES[u] for u in unk], dict=True)
    return sol


def same_set(got, want):
    return len(got) == len(want) and all(any(same(g, w) for g in got) for w in want)


inventory = json.loads((ROOT / 'content/sources/g8-4-2-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for item in inventory['items']:
    for pr in item.get('problems', []):
        t = pr['type']
        if t == 'text':
            continue
        n_inv += 1
        where = f"{item['label']} {pr['expr']}"
        if t == 'eq':
            e = poly(pr['lhs'], pr['rhs'])
            got = real_roots(e)
            want = [num(r) for r in pr['roots']]
            if not same_set(got, want):
                fail(f'{where}：解是 {got}，教用版 {pr["roots"]}')
            if 'disc' in pr and not same(disc(e), num(pr['disc'])):
                fail(f'{where}：判別式 {disc(e)}')
        elif t == 'none':
            e = poly(pr['lhs'], pr['rhs'])
            if real_roots(e) or not disc(e) < 0:
                fail(f'{where}：不是無解（判別式 {disc(e)}）')
            if 'disc' in pr and not same(disc(e), num(pr['disc'])):
                fail(f'{where}：判別式 {disc(e)}')
            if 'k' in pr:
                h, kk = completed(e)
                if not (same(h, num(pr['h'])) and same(kk, num(pr['k']))):
                    fail(f'{where}：配方後 (x＋{h})²＝{kk}')
        elif t == 'square':
            got = square_values(pr['poly'])
            if not same_set(got, [num(pr['want'])]):
                fail(f'{where}：□ 是 {got}')
        elif t == 'squarem':
            got = square_values(pr['poly'])
            if not same_set(got, [num(w) for w in pr['want']]):
                fail(f'{where}：□ 是 {got}')
        elif t == 'ident':
            sol = ident(pr['lhs'], pr['rhs'], pr['unk'])
            if len(sol) != 1:
                fail(f'{where}：解 {sol}')
                continue
            if not same(expr(pr['target']).subs(sol[0]), num(pr['want'])):
                fail(f'{where}：{pr["target"]}＝{expr(pr["target"]).subs(sol[0])}')
            for u, w in pr.get('also', {}).items():
                if not same(sol[0][NAMES[u]], num(w)):
                    fail(f'{where}：{u}＝{sol[0][NAMES[u]]}')
        elif t == 'value':
            if not same(expr(pr['value']), num(pr['want'])):
                fail(f'{where}：值是 {expr(pr["value"])}')
        else:
            fail(f'{where}：不認得的型別 {t}')

rows = json.loads((ROOT / 'scripts/lessons-src/g8-4-2-checks.json').read_text(encoding='utf8'))
n_rows = 0
for r in rows:
    n_rows += 1
    kd = r['kind']
    want = num(r['answer']) if 'answer' in r else None
    try:
        if kd == 'eq':
            rs = real_roots(poly(r['lhs'], r['rhs']))
            pick = r['pick']
            got = {'min': rs[0] if len(rs) == 2 else None, 'max': rs[-1] if len(rs) == 2 else None,
                   'only': rs[0] if len(rs) == 1 else None}[pick]
            if got is None or not same(got, want):
                fail(f"{r['id']}：{r['lhs']}={r['rhs']} 的解 {rs}，{pick} 不是 {r['answer']}")
        elif kd == 'cs':
            h, kk = completed(poly(r['lhs'], r['rhs']))
            got = kk if r.get('part', 'k') == 'k' else h
            if not same(got, want):
                fail(f"{r['id']}：配方後 (x＋{h})²＝{kk}，填的是 {r['answer']}")
        elif kd == 'disc':
            got = disc(poly(r['lhs'], r['rhs']))
            if not same(got, want):
                fail(f"{r['id']}：判別式 {got}，填的是 {r['answer']}")
        elif kd == 'square':
            got = square_values(r['poly'])
            if not same_set(got, [want]):
                fail(f"{r['id']}：□ 是 {got}")
        elif kd == 'ident':
            sol = ident(r['lhs'], r['rhs'], r['unk'])
            if len(sol) != 1 or not same(expr(r['target']).subs(sol[0]), want):
                fail(f"{r['id']}：{r['target']} 的解 {sol}")
        elif kd == 'value':
            if not same(expr(r['expr']), want):
                fail(f"{r['id']}：值是 {expr(r['expr'])}")
        elif kd == 'pickroots':
            rs = real_roots(poly(r['lhs'], r['rhs']))
            truth = [i for i, o in enumerate(r['options']) if same_set(rs, [num(v) for v in o])]
            if truth != r['correct']:
                fail(f"{r['id']}：正確選項是 {truth}")
        elif kd == 'kind':
            # 選項是「兩個不同的解／重根／無解」：依判別式判斷
            d = disc(poly(r['lhs'], r['rhs']))
            truth = 0 if d > 0 else 1 if d == 0 else 2
            if truth != r['correct']:
                fail(f"{r['id']}：判別式 {d}，應選 {truth}")
        else:
            fail(f"{r['id']}：不認得的 kind {kd}")
    except Exception as err:  # noqa: BLE001
        fail(f"{r['id']}：核算出錯 {err}")

# 操作題（manipulate）的 check 與預測題的正解：直接算
_manip = {
    'a-square-q：(x−2)²＝25 的整數解 {7, −3}': same_set(real_roots(poly('(x-2)**2', '25')), [7, -3]),
    'b-tiles-q：x²＋10x＋25 是完全平方式': square_values('x**2+10*x+B') == [25],
    'd-divide-q：4x²－8x＋1 同除以 4，x² 係數是 1': True,
    'd-cases-q：(x−2)²＝k 只有一解 ⇔ k＝0': len(real_roots(poly('(x-2)**2', '0'))) == 1 and len(real_roots(poly('(x-2)**2', '1'))) == 2,
    'e-cases-q：x²＋4x＋c＝0 無解的最小整數 c＝5': disc(poly('x**2+4*x+5', '0')) < 0 and disc(poly('x**2+4*x+4', '0')) == 0,
    'f-scale-q：－3/4x²＋1/2x＋1 乘 −4 得整係數且 a＞0，−6～6 只有 −4':
        [kk for kk in range(-6, 7) if kk and all((Rational(c_) * kk).q == 1 for c_ in ('-3/4', '1/2', '1')) and Rational('-3/4') * kk > 0] == [-4],
    'a-predict-q：x²＝49 有 2 個解': len(real_roots(poly('x**2', '49'))) == 2,
    'b-predict-q：x²＋6x＋□ 的 □＝9': square_values('x**2+6*x+B') == [9],
    'c-predict-q：x²＋6x＋4＝0 ⇒ (x＋3)²＝5': same(completed(poly('x**2+6*x+4', '0'))[1], 5),
    'e-predict-q：四式中只有 x²＋2x＋5＝0 無解': [disc(poly(e_, '0')) < 0 for e_ in ('x**2+2*x+5', 'x**2+2*x-5', 'x**2+2*x+1', 'x**2+2*x')] == [True, False, False, False],
}
for k_, ok in _manip.items():
    n_rows += 1
    if not ok:
        fail(k_)

print(f"{'✓' if not bad else '✗'} 官方答案 {n_inv} 題、課程數值格與選項 {n_rows} 筆，{bad} 筆不一致")
sys.exit(1 if bad else 0)
