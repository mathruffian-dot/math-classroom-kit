r"""八上 2-1：用 SymPy 核算盤點清單的官方答案，以及課程裡每一格數值答案與每一題單選／複選。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g8-2-1.mjs          # 產生 scripts/lessons-src/g8-2-1-checks.json
  python -X utf8 scripts/lessons-src/g8-2-1-check.py

規格（inventory 與 checks 共用）：
- value：expr 的精確值要等於答案。
- round1：expr 四捨五入到小數點後第一位（答案是一位小數）。
- floor1／ceil1：夾住 expr 的兩個連續一位小數中，較小／較大的那個。
- floorint／ceilint：夾住 expr 的兩個連續整數中，較小／較大的那個。
- roundint：expr 四捨五入到整數。
- solve：expr＝0（未知數 x 或 a）的唯一解。
- pm：正數 expr 的兩個平方根（答案寫成 ±…）。
- cmp：pairs 每一對 [左, 右] 的真實大小關係，必須和第一個選項的 rel 一致，其他選項都不一致。
- tf：每個敘述的 spec（SymPy 判斷式）算出的真假要和標記的 truth 一致（單選恰一個為真）。
- text：無法數值化的答案（判斷、說明），只登記不核算。
答案字串可以寫 √、−、±：−√13、-4/7、±7/4。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Rational, floor, nsimplify, simplify, solve, sqrt, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x, a = symbols('x a')


def notsquare(n):
    r = int(n ** 0.5 + 0.5)
    return r * r != n


def issquare(n):
    return not notsquare(n)


def both(p, q):
    return bool(p) and bool(q)


def eq(u, v):
    return simplify(sympify(u) - sympify(v)) == 0


NAMES = {'x': x, 'a': a, 'Rational': Rational, 'sqrt': sqrt, 'notsquare': notsquare, 'issquare': issquare, 'both': both, 'eq': eq, 'False': False, 'True': True}
bad = 0


def expr(s):
    return sympify(s, locals=NAMES, rational=True)


def num(s):
    s = str(s).replace('−', '-').replace('－', '-').replace(' ', '')
    s = re.sub(r'(\d)√', r'\1*√', s)
    s = re.sub(r'√\(', 'sqrt(', s)
    s = re.sub(r'√(\d+)', r'sqrt(\1)', s)
    return nsimplify(sympify(s, locals=NAMES, rational=True))


def tenth(v, f):
    return Rational(int(f(v * 10)), 10)


def compute(spec):
    k = spec['kind']
    if k == 'value':
        return nsimplify(expr(spec['expr']))
    v = expr(spec['expr'])
    if k == 'round1':
        q = floor(v * 10)
        return Rational(int(q) + (1 if v * 10 - q >= Rational(1, 2) else 0), 10)
    if k == 'floor1':
        assert not (v * 10).is_integer, spec
        return Rational(int(floor(v * 10)), 10)
    if k == 'ceil1':
        assert not (v * 10).is_integer, spec
        return Rational(int(floor(v * 10)) + 1, 10)
    if k == 'floorint':
        assert not v.is_integer, spec
        return int(floor(v))
    if k == 'ceilint':
        assert not v.is_integer, spec
        return int(floor(v)) + 1
    if k == 'roundint':
        q = floor(v)
        return int(q) + (1 if v - q >= Rational(1, 2) else 0)
    if k == 'solve':
        var = x if v.has(x) else a
        sols = solve(v, var)
        assert len(sols) == 1, spec
        return sols[0]
    raise ValueError(k)


def check_one(where, spec, answer):
    global bad
    k = spec['kind']
    if k == 'text':
        return
    if k == 'pm':
        v = expr(spec['expr'])
        assert v > 0
        want = num(str(answer).replace('±', ''))
        if not (simplify(want - sqrt(v)) == 0):
            bad += 1
            print(f'✗ {where}：{answer} 不是 {v} 的平方根 ±{sqrt(v)}')
        return
    if k == 'cmp':
        def rel(p, q):
            u, w = num(p), num(q)
            return '>' if u > w else '<' if u < w else '='
        truth = [rel(p, q) for p, q in spec['pairs']]
        ok = [o['rel'] == truth for o in spec['options']]
        if ok != [True] + [False] * (len(ok) - 1):
            bad += 1
            print(f'✗ {where}：比大小的選項真假 {ok}（實際 {truth}）')
        return
    if k == 'tf':
        for i, o in enumerate(spec['options']):
            got = bool(expr(o['spec'])) if not isinstance(o['spec'], bool) else o['spec']
            if got != o['truth']:
                bad += 1
                print(f'✗ {where} 選項 {i + 1}「{o["text"]}」：標記 {o["truth"]}，SymPy 算出 {got}')
        return
    want = compute(spec)
    got = num(answer)
    if want is None or simplify(got - want) != 0:
        bad += 1
        print(f'✗ {where}：答案 {answer}，核算 {want}（{spec}）')


def main():
    inv = json.loads((ROOT / 'content/sources/g8-2-1-inventory.json').read_text(encoding='utf8'))
    n_inv = 0
    for it in inv['items']:
        for part in it.get('parts', [it]):
            if 'check' not in part:
                continue
            n_inv += 1
            check_one(f"盤點 {it['id']}{part.get('label', '')}", part['check'], part.get('answerValue', part.get('answer')))
    checks = json.loads((ROOT / 'scripts/lessons-src/g8-2-1-checks.json').read_text(encoding='utf8'))
    for c in checks:
        check_one(f"課程 {c['id']}", c, c.get('answer'))
    # 每一格答案都要出現在課程 JSON 裡（避免 checks 和課程不同步）
    les = {}
    for lid in [f'g8-2-1{c}' for c in 'abcdef']:
        for s in json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))['slides']:
            act = s.get('activity') or {}
            if act.get('type') == 'numeric':
                if act.get('items'):
                    for i, itm in enumerate(act['items'], 1):
                        les[f"{act['id']}#{i}"] = itm['answer']
                else:
                    les[act['id']] = act['answer']
    ids = {c['id']: c.get('answer') for c in checks if c['kind'] not in ('cmp', 'tf')}
    global bad
    for k_, v_ in les.items():
        if ids.get(k_) != v_:
            bad += 1
            print(f'✗ 課程 {k_} 的答案 {v_} 沒有對應的核算規格（{ids.get(k_)}）')
    print(f"{'✓' if not bad else '✗'} 盤點 {n_inv} 題、課程 {len(checks)} 筆（數值格 {len(les)}）：{bad} 筆不一致")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
