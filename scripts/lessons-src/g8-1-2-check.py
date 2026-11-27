r"""八上 1-2 課堂數值題核算：讀 scripts/lessons-src/g8-1-2-checks.json（由 g8-1-2.mjs 產生），每一格答案都用 SymPy 重算。

用法：python -X utf8 scripts/lessons-src/g8-1-2-check.py
規格：
- coef：expand(expr) 中 x^deg 的係數
- value：數值
- degree：化簡後的次數
- polycount：清單中是 x 的多項式（SymPy is_polynomial，且不含絕對值）的個數
- degsum／degcount：清單中各多項式次數的和／次數等於 deg 的個數
- order：依寫的順序的項 → 降冪（desc）或升冪（asc）排列後第 pos 項的係數
- like：terms 中和第 ref 項次數相同的「另一項」的係數（必須剛好一項）
- likecount：清單中和 ref 是同類項（次數相同的單項式）的個數
另外核對課本例題、隨堂的答案和備課用書紅字（OFFICIAL）一致。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Abs, Poly, Rational, expand, nsimplify, sympify, symbols

x = symbols('x')
ROOT = Path(__file__).resolve().parents[2]
data = json.loads((ROOT / 'scripts/lessons-src/g8-1-2-checks.json').read_text(encoding='utf8'))


def E(s):
    return sympify(s, locals={'x': x, 'Abs': Abs})


def deg(e):
    e = expand(E(e) if isinstance(e, str) else e)
    return Poly(e, x).degree()


def compute(c):
    k = c['kind']
    if k == 'coef':
        return Poly(expand(E(c['expr'])), x).coeff_monomial(x ** c['deg'])
    if k == 'value':
        return nsimplify(E(c['expr']))
    if k == 'degree':
        return deg(c['expr'])
    if k == 'polycount':
        return sum(1 for s in c['list'] if E(s).is_polynomial(x) and not E(s).has(Abs))
    if k == 'degsum':
        return sum(deg(s) for s in c['list'])
    if k == 'degcount':
        return sum(1 for s in c['list'] if deg(s) == c['deg'])
    if k == 'order':
        ts = [t for t in c['terms'] if t[0] != 0]
        ts = sorted(ts, key=lambda t: -t[1] if c['dir'] == 'desc' else t[1])
        degs = [t[1] for t in ts]
        assert len(set(degs)) == len(degs), f'{c["id"]}：有同類項，排列前要先合併'
        return ts[c['pos'] - 1][0]
    if k == 'like':
        ref = c['terms'][c['ref']]
        others = [t for i, t in enumerate(c['terms']) if i != c['ref'] and t[1] == ref[1]]
        assert len(others) == 1, f'{c["id"]}：同類項不是剛好一項 {others}'
        return others[0][0]
    if k == 'likecount':
        r = deg(c['ref'])
        n = 0
        for s in c['list']:
            e = E(s)
            if len(Poly(e, x).terms()) == 1 and deg(e) == r:
                n += 1
        return n
    raise ValueError(k)


# 備課用書紅字（課本例題、隨堂、自我評量）：題目 → 答案
OFFICIAL = {
    '(x**2+6*x+5)+(3*x**2+2*x+4)': '4*x**2+8*x+9',
    '(5*x**2+3*x+6)+(-2*x**2+4*x+9)': '3*x**2+7*x+15',
    '(3*x**2-2*x**3+5)+(7*x**3-3*x+6)': '5*x**3+3*x**2-3*x+11',
    '(5*x**2+6*x-5)+(3-4*x**2)': 'x**2+6*x-2',
    '(2*x**2-5*x**3+6)+(6+4*x+2*x**3)': '-3*x**3+2*x**2+4*x+12',
    '(x**2+6*x+5)-(3*x**2+2*x+4)': '-2*x**2+4*x+1',
    '(4*x**2-2*x-6)-(-2*x**2+3*x+9)': '6*x**2-5*x-15',
    '(3*x**3+x-5)-(4-2*x**2+6*x**3)': '-3*x**3+2*x**2+x-9',
    '(2*x**2-6)-(9-2*x+3*x**2)': '-x**2+2*x-15',
    '(5*x**3+2*x-4*x**2)-(-2*x**2-6*x+4)': '5*x**3-2*x**2+8*x-4',
    '(5*x**2-3)+(6*x-7)+(2*x**2+4*x-1)': '7*x**2+10*x-11',
    '(6*x**2-2)-(3*x**2+4*x)-(11*x**2-8*x+5)': '-8*x**2+4*x-7',
    '(5*x-4)+(3*x-x**2+1)-(-7*x+3*x**2)': '-4*x**2+15*x-3',
    '(-2*x+x**2)-(4*x**2+1)+(6*x-5)': '-3*x**2+4*x-6',
    '(3*x**2-4*x+5)+(-x**2+6*x-5)': '2*x**2+2*x',  # 自評 3(1)
    '(6*x**2-4*x+5)-(7*x**2-2*x+7)': '-x**2-2*x-2',  # 自評 3(2)
    '(-3*x**2-7*x+9)-(x**2+4*x-5)': '-4*x**2-11*x+14',  # 自評 4
    '(x**2-5*x+6)+(8*x**2+9*x-11)': '9*x**2+4*x-5',  # 自評 5(1)
    '(6*x**2-5)-(-6*x**2-2*x+8)': '12*x**2+2*x-13',  # 自評 5(2)
    '(3*x**2-5)+(4*x-5*x**2+1)+(4-3*x**2)': '-5*x**2+4*x',  # 自評 6(1)
    '(x**2+5)-(7*x**2-8*x)+(8*x**2-6*x-7)': '2*x**2+2*x-2',  # 自評 6(2)
    '(2*x**2+3*x+1)+(x**2+2*x+1)': '3*x**2+5*x+2',  # p.25 瓷磚
}
bad = 0
for prob, ans in OFFICIAL.items():
    if expand(E(prob) - E(ans)) != 0:
        print('✗ 官方答案不一致', prob, ans)
        bad += 1
# 課本隨堂的次數、排列（備課用書紅字）
assert [deg(s) for s in ['-x**2+6', '3*x+2', '1', '5*x**2', '-13', '5*x-9']] == [2, 1, 0, 2, 0, 1]
assert expand(E('4*x**3+9-3*x**2+x') - E('4*x**3-3*x**2+x+9')) == 0

# 來源清單 content/sources/g8-1-2-inventory.json 的每一題（有 py 的）：題目展開＝清單裡寫的官方答案
inv = json.loads((ROOT / 'content/sources/g8-1-2-inventory.json').read_text(encoding='utf8'))
n_inv = 0
for item in inv['items']:
    for pr in item['problems']:
        if 'py' not in pr:
            continue
        n_inv += 1
        ans = pr['answer'].replace('−', '-').replace('＋', '+').replace('²', '**2').replace('³', '**3')
        ans = re.sub(r'(\d)x', r'\1*x', ans)
        if expand(E(pr['py']) - E(ans)) != 0:
            print('✗ 來源清單的答案不一致', item['label'], pr['expr'], pr['answer'])
            bad += 1
# 錯誤分析頁：第一個和原式不相等的那一行＝參考解答說的第一個錯誤步驟
CIRC = '①②③④'
acts = {}
for l in 'abcd':
    for sl in json.loads((ROOT / 'content/lessons' / f'g8-1-2{l}.json').read_text(encoding='utf8'))['slides']:
        if sl.get('activity'):
            acts[sl['activity']['id']] = sl['activity']
for er in data['errors']:
    orig = expand(E(er['orig']))
    first = next(i + 1 for i, ln in enumerate(er['lines']) if expand(E(ln) - orig) != 0)
    r = acts[er['id']]['rubric']
    if first != er['first'] or not r['reference'].startswith(f'第 {CIRC[first - 1]} 步錯') or f'圈出第 {CIRC[first - 1]} 步' not in r['graderNotes']:
        print(f'✗ {er["id"]}：第一個不成立的是第 {first} 步，課程寫的是 {er["first"]}')
        bad += 1
# 錯誤分析的參考解答若用「代 x＝k」檢查，k 要能分辨同學的錯誤答案（第 1 次複審：代 x＝1 時正解與錯解都得 8）
def sub_ok(ref, orig, wrong):
    for k in re.findall(r'代 x＝(-?\d+)', ref):
        if (expand(E(orig)).subs(x, int(k)) == expand(E(wrong)).subs(x, int(k))):
            return False, int(k)
    return True, None


assert not sub_ok('或代 x＝1：原式…', '(3*x**2-4*x+2)+(x**2+6)', '4*x**2+2*x+2')[0], '回歸：代 x＝1 分不出小美的錯解要抓到'
for er in data['errors']:
    ok, k = sub_ok(acts[er['id']]['rubric']['reference'], er['orig'], er['lines'][-1])
    if not ok:
        print(f'✗ {er["id"]}：參考解答代 x＝{k} 檢查，正解和同學的錯誤答案一樣，驗不出錯誤')
        bad += 1
for c in data['checks']:
    got = compute(c)
    want = nsimplify(Rational(c['answer']) if '/' in c['answer'] else c['answer'])
    if nsimplify(got) != want:
        print(f'✗ {c["id"]}：答案 {c["answer"]}，SymPy 算出 {got}')
        bad += 1
print(f"{'✓' if not bad else '✗'} 1-2 課堂數值題 {len(data['checks'])} 格、課本官方答案 {len(OFFICIAL)} 題、來源清單 {n_inv} 題、錯誤分析 {len(data['errors'])} 題的第一個錯誤步驟：{bad} 筆不一致")
sys.exit(1 if bad else 0)
