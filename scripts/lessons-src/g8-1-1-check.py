r"""1-1 乘法公式：課程裡每一格數值答案、每一題有正解的選擇題，用 SymPy 核算。

用法：node scripts/lessons-src/g8-1-1.mjs && python -X utf8 scripts/lessons-src/g8-1-1-check.py
讀 scripts/lessons-src/g8-1-1-checks.json（產生器寫出的驗算規格）：
- value：答案＝算式的值（小數一律轉成分數精確比較，例如 49.9**2 → 249001/100）。
- coef：算式化簡後 x 的某一次項係數。
- truth：選擇題每個選項是一個等式 [左式, 右式]；正確選項必須恰好是等式成立的那幾個。
另外核對：課程 JSON 裡每一格的答案都有核算到（沒有漏掉的 numeric），答案字串可以被平台解析成同一個數。
"""
import json
import sys
from pathlib import Path

from sympy import Poly, Rational, nsimplify, symbols, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
x = symbols('x')


def val(s):
    return nsimplify(sympify(s, rational=True, locals={'Rational': Rational}), rational=True)


def ans(s):
    """平台答案字串（整數、小數、a/b）→ 有理數。"""
    s = s.replace('−', '-')
    if '/' in s:
        p, q = s.split('/')
        return Rational(int(p), int(q))
    return nsimplify(s, rational=True)


checks = json.loads((HERE / 'g8-1-1-checks.json').read_text(encoding='utf8'))
spec = {c['id']: c for c in checks}
bad = 0
seen = set()
for c in checks:
    seen.add(c['id'])
    if c['kind'] == 'value':
        ok = val(c['expr']) == ans(c['answer'])
        what = f"{c['expr']} = {val(c['expr'])}"
    elif c['kind'] == 'coef':
        got = Poly(sympify(c['expr'], rational=True), x).coeff_monomial(x**c['deg'])
        ok = got == ans(c['answer'])
        what = f"{c['expr']} 的 x^{c['deg']} 係數 = {got}"
    elif c['kind'] == 'choice-value':
        # 求值的單選：正解選項＝算式的值，其他選項都不相等，四個選項互不相同
        vals = [ans(o) for o in c['options']]
        want = val(c['expr'])
        ok = vals[c['correct']] == want and sum(v == want for v in vals) == 1 and len(set(vals)) == len(vals)
        what = f"{c['expr']} = {want}，選項 {c['options']}，正解 {c['correct']}"
    elif c['kind'] == 'truth':
        truth = [i for i, e in enumerate(c['eqs']) if e and val(e[0]) == val(e[1])]
        ok = truth == sorted(c['correct']) and all(c['eqs'])
        what = f'成立的選項 {truth}，標的正解 {c["correct"]}'
    else:
        ok, what = False, f"不認得的規格 {c['kind']}"
    if not ok:
        bad += 1
        print('✗', c['id'], what, '≠', c.get('answer', ''))

# 課程 JSON 裡的每一格數值答案都要有核算規格；有正解的選擇題（概念題除外）也要有
CONCEPT = {'b-derive-q', 'c-derive-q'}  # 概念題（選性質／理由），人工核對：見審核檔
total = 0
for l in 'abcd':
    lesson = json.loads((ROOT / 'content/lessons' / f'g8-1-1{l}.json').read_text(encoding='utf8'))
    for s in lesson['slides']:
        a = s.get('activity') or {}
        if a.get('type') == 'numeric':
            pairs = [(f"{a['id']}#{i + 1}", it['answer']) for i, it in enumerate(a['items'])] if a.get('items') else [(a['id'], a['answer'])]
            for k, given in pairs:
                total += 1
                if k not in seen:
                    bad += 1
                    print('✗ 沒有核算規格：', k)
                # 第 1 次審核：直接比對課程 JSON 裡的答案（不只看規格檔），改錯 JSON 也抓得到
                elif ans(given) != ans(spec[k]['answer']) or (spec[k]['kind'] == 'value' and ans(given) != val(spec[k]['expr'])):
                    bad += 1
                    print('✗ 課程 JSON 的答案和核算規格不一致：', k, given)
        if a.get('type') in ('single', 'multiple') and a.get('correct') and a['id'] not in CONCEPT:
            total += 1
            if a['id'] not in seen:
                bad += 1
                print('✗ 選擇題沒有核算規格：', a['id'])
            elif spec[a['id']]['kind'] == 'choice-value':
                c = spec[a['id']]
                if a['correct'] != [c['correct']] or [o.strip('$') for o in a['options']] != c['options']:
                    bad += 1
                    print('✗ 課程 JSON 的選項／正解和核算規格不一致：', a['id'])
print(f"{'✓' if not bad else '✗'} 1-1 課程答案核算：{len(checks)} 筆規格、課程裡 {total} 格答案，{bad} 筆不一致")
sys.exit(1 if bad else 0)
