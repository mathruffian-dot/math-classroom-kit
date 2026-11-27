r"""八上 4-3 應用問題：用 SymPy 核算盤點清單的官方答案，以及課程裡每一格數值答案。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g8-4-3.mjs          # 產生 scripts/lessons-src/g8-4-3-checks.json
  python -X utf8 scripts/lessons-src/g8-4-3-check.py

word（盤點與課程共用）：解 lhs＝rhs 的全部實數解，用 cond（題意限制，全部成立才保留）篩選，必須剩剛好一個；
  答案＝ans（x 的式子）；digits 有值時四捨五入到小數點後 digits 位（ROUND_HALF_UP，用 50 位精度算）。
  盤點另外核對：全部解（roots，精確值或近似值）與被捨去的解都和教用版一致。
value：運算式的值。fill：□＝B 使兩式恆等。coef：展開後 x^deg 的係數。round：值四捨五入。
"""
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from sympy import Poly, Rational, expand, nsimplify, solve, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x, B = symbols('x B')
NAMES = {'x': x, 'B': B}
bad = 0


def expr(s):
    return sympify(str(s), locals=NAMES, rational=True)


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def rnd(v, digits):
    d = Decimal(str(v.evalf(50)))
    q = Decimal(1).scaleb(-digits)
    return Rational(str(d.quantize(q, rounding=ROUND_HALF_UP)))


def word(lhs, rhs, cond, ans, digits):
    e = expand(expr(lhs) - expr(rhs))
    sols = sorted({nsimplify(s) for s in solve(e, x) if s.is_real}, key=lambda s: float(s))
    kept = [s for s in sols if all(bool(expr(c).subs(x, s)) for c in cond)]
    dropped = [s for s in sols if s not in kept]
    if len(kept) != 1:
        return sols, kept, dropped, None
    v = expand(expr(ans).subs(x, kept[0]))
    return sols, kept, dropped, (rnd(v, digits) if digits is not None else nsimplify(v))


def num(s):
    return Rational(str(s).replace('−', '-'))


inventory = json.loads((ROOT / 'content/sources/g8-4-3-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for item in inventory['items']:
    for pr in item.get('problems', []):
        n_inv += 1
        where = f"{item['label']}：{pr['ask']}"
        sols, kept, dropped, got = word(pr['lhs'], pr['rhs'], pr['cond'], pr.get('ans', 'x'), pr.get('digits'))
        if got is None:
            fail(f'{where}：保留的解 {kept}（全部 {sols}）')
            continue
        if got != num(pr['answer']):
            fail(f'{where}：算出 {got}，教用版 {pr["answer"]}')
        want_roots = [expr(r) for r in pr['roots']]
        if 'rootsDigits' in pr:  # 教用版只寫近似值：比對四捨五入後的值
            if sorted(rnd(s, pr['rootsDigits']) for s in sols) != sorted(num(r) for r in pr['roots']):
                fail(f'{where}：解的近似值 {[rnd(s, pr["rootsDigits"]) for s in sols]}，教用版 {pr["roots"]}')
        elif sorted(sols, key=float) != sorted({nsimplify(r) for r in want_roots}, key=float):
            fail(f'{where}：解是 {sols}，教用版 {pr["roots"]}')
        if 'rejected' in pr:
            rj = [expr(r) for r in pr['rejected']]
            if 'rootsDigits' in pr:
                ok = sorted(rnd(s, pr['rootsDigits']) for s in dropped) == sorted(num(r) for r in pr['rejected'])
            else:
                ok = sorted(dropped, key=float) == sorted(rj, key=float)
            if not ok:
                fail(f'{where}：捨去的解 {dropped}，教用版 {pr["rejected"]}')

rows = json.loads((ROOT / 'scripts/lessons-src/g8-4-3-checks.json').read_text(encoding='utf8'))
for r in rows:
    k = r['kind']
    want = num(r['answer'])
    if k == 'word':
        sols, kept, dropped, got = word(r['lhs'], r['rhs'], r['cond'], r['ans'], r['digits'])
        if got != want:
            fail(f"{r['id']}：{r['lhs']}={r['rhs']} 的解 {sols}，保留 {kept}，答案 {got}，填的是 {r['answer']}")
    elif k == 'value':
        if nsimplify(expr(r['expr'])) != want:
            fail(f"{r['id']}：值是 {expr(r['expr'])}")
    elif k == 'round':
        if rnd(expr(r['expr']), r['digits']) != want:
            fail(f"{r['id']}：四捨五入是 {rnd(expr(r['expr']), r['digits'])}")
    elif k == 'coef':
        if Poly(expand(expr(r['expr'])), x).coeff_monomial(x**r['deg']) != want:
            fail(f"{r['id']}：係數不是 {want}")
    elif k == 'fill':
        diff = expand(expr(r['lhs']) - expr(r['rhs']))
        coeffs = Poly(diff, x).all_coeffs()
        sols = {s for c in coeffs if c.has(B) for s in solve(c, B)}
        valid = [s for s in sols if all(expand(c.subs(B, s)) == 0 for c in coeffs)]
        if valid != [want]:
            fail(f"{r['id']}：□ 的解是 {valid}")
    else:
        fail(f"{r['id']}：不認得的 kind {k}")

print(f"{'✓' if not bad else '✗'} 官方答案 {n_inv} 題、課程數值格 {len(rows)} 筆，{bad} 筆不一致")
sys.exit(1 if bad else 0)
