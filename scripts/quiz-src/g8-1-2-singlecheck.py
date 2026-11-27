r"""1-2 單選題逐選項核對（只讀 JSON，和產生器分開重算）：每一題的每一個選項都用 SymPy 判斷真假，確認恰有一個為真、而且是標準答案。

用法：python -X utf8 scripts/quiz-src/g8-1-2-singlecheck.py
對象：content/quizzes/g8-1-2a..d.json（課後檢核 120 題）、content/raids/g8-1-2d.json（魔王戰一般題；分析題另由產生器逐步驟核算）、
課堂頁面的單選題（預測頁、暖身頁一律不設正解，這裡確認沒有 correct）。回家作業是手寫題，沒有選項。
做法：從題幹解析出題目的多項式與問法（結果、係數、次數、排列、同類項、去括號、多項式判斷、省略寫法……），重算標準答案，
再逐一判斷每個選項：數值選項＝值相等才為真；多項式選項＝和答案恆等（排列題另要求次序與項數）；敘述選項依題型判斷。
無法解析的題目會列出來（不算通過）。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Abs, Poly, Rational, expand, nsimplify, symbols, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
x = symbols('x')
NAME = {'三次項的係數': 3, '二次項的係數': 2, '一次項的係數': 1, '常數項': 0}


def M(t):
    return re.findall(r'\$([^$]+)\$', t)


def P(tex):
    """本單元的 LaTeX → SymPy（含分數、絕對值）。"""
    s = tex.replace(' ', '').replace(r'\left', '').replace(r'\right', '')
    s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
    s = re.sub(r'\|([^|]*)\|', r'Abs(\1)', s)
    s = s.replace(r'\cdot', '*').replace('^', '**').replace('{', '(').replace('}', ')')
    s = re.sub(r'(\d)(x|\(|A)', r'\1*\2', s)
    s = re.sub(r'(x|\))(\(|x|\d)', r'\1*\2', s)
    return sympify(s, locals={'x': x, 'Abs': Abs})


def same(a, b):
    return expand(a - b) == 0


def terms_in_order(tex):
    """多項式 LaTeX 依寫的順序的 (係數, 次數)。"""
    out = []
    for tk in re.findall(r'[+-]?[^+-]+', tex.replace(' ', '')):
        m = re.fullmatch(r'([+-]?)(\d*)(x(?:\^(\d+))?)?', tk)
        assert m, tk
        c = (int(m.group(2)) if m.group(2) else 1) * (-1 if m.group(1) == '-' else 1)
        d = (int(m.group(4)) if m.group(4) else 1) if m.group(3) else 0
        out.append((c, d))
    return out


def coef(e, d):
    return Poly(expand(e), x).coeff_monomial(x**d)


def deg(e):
    return Poly(expand(e), x).degree()


def is_poly(e):
    return bool(e.is_polynomial(x)) and not e.has(Abs)


def num(t):
    m = M(t)
    return nsimplify(m[0]) if len(m) == 1 and re.fullmatch(r'-?\d+(/\d+)?', m[0]) else None


def tile_counts(stem):
    """「$a$ 塊 $x^2$ 磚、$b$ 塊 $x$ 磚、$c$ 塊 $1$ 磚」依序的塊數。"""
    return [int(v) for v in re.findall(r'\$(\d+)\$ 塊 \$(?:x\^2|x|1)\$ 磚', stem)]


def value_answer(stem):
    """數值題：回傳標準答案（無法解析時 None）。"""
    ms = M(stem)
    name = next((k for k in NAME if k in stem), None)
    if '是幾次多項式' in stem:
        if '的結果是幾次多項式' in stem:
            return deg(P(ms[0]))
        return deg(P(ms[0]))
    if '排列後' in stem:
        ts = [t for t in terms_in_order(ms[0]) if t[0] != 0]
        k = int(re.search(r'第 (\d) 項', stem).group(1))
        ts.sort(key=lambda t: -t[1] if '降冪' in stem else t[1])
        return ts[k - 1][0]
    if '和 $' in stem and '是同類項的有幾個' in stem:
        listing, ref = ms[:-1], P(ms[-1])
        r = deg(ref)
        return sum(1 for t in listing if len(Poly(P(t), x).terms()) == 1 and deg(P(t)) == r)
    if '是常數多項式，則' in stem:
        a_, b_ = symbols('a b')
        e = sympify(ms[2].replace('^', '**').replace(')x', ')*x'), locals={'x': x, 'a': a_, 'b': b_})
        from sympy import solve
        sol = solve([coef(e, 2), coef(e, 1)], [a_, b_])
        return sympify(ms[3], locals={'a': a_, 'b': b_}).subs(sol)
    if stem.startswith('甲區用了'):
        n = tile_counts(stem)
        e = (n[0] + n[3]) * x**2 + (n[1] + n[4]) * x + (n[2] + n[5])
        return coef(e, NAME[name])
    if '邊長依序是' in stem or '長依序是' in stem:
        sides = [P(t) for t in M(stem.split('（')[0])]
        return coef(sum(sides), NAME[name])
    if '一個多項式與' in stem and '的和是' in stem:
        return coef(P(ms[1]) - P(ms[0]), NAME[name])
    if stem.startswith('若 $A=') and ('$A+B$' in stem or '$B-A$' in stem):
        A_, B_ = P(ms[0].split('=')[1]), P(ms[1].split('=')[1])
        return coef(A_ + B_ if '$A+B$' in stem else B_ - A_, NAME[name])
    if stem.startswith('用直式計算：上面一列'):
        return coef(P(ms[0]) - P(ms[1]), NAME[name])
    if '合併同類項後' in stem:
        return coef(P(ms[0]), NAME[name])
    if '的結果（降冪排列）中' in stem:
        return coef(P(ms[0]), NAME[name])
    if stem.startswith('多項式 $') and name and '中，' not in stem:
        return coef(P(ms[0]), NAME[name])
    if stem.startswith('多項式 $') and '$x^2$ 項係數' in stem:
        return coef(P(ms[0]), 2)
    if stem.startswith('多項式 $') and '中，' in stem:
        e = P(ms[0])
        a, b, c = coef(e, 2), coef(e, 1), coef(e, 0)
        table = {'二次項係數與常數項的和': a + c, '一次項係數減去常數項': b - c, '二次項係數、一次項係數與常數項三個數的和': a + b + c}
        return next((v for k, v in table.items() if k in stem), None)
    return None


def judge_options(stem, options):
    """敘述／多項式選項：回傳每個選項的真假（無法解析時 None）。"""
    ms = M(stem)
    if stem.endswith('的結果是？'):
        r = P(ms[0])
        return [same(P(M(o)[0]), r) for o in options]
    if stem == '下列哪一個計算正確？':
        out = []
        for o in options:
            lhs, rhs = M(o)[0].split('=')
            out.append(same(P(lhs), P(rhs)))
        return out
    if '去括號後是哪一個' in stem:
        r = P(ms[0])
        return [same(P(M(o)[0]), r) for o in options]
    if '排列，正確的是' in stem:
        orig = P(ms[0])
        n = len(terms_in_order(ms[0]))
        out = []
        for o in options:
            ts = terms_in_order(M(o)[0])
            ds = [d for _, d in ts]
            ok_order = ds == sorted(ds, reverse='降冪' in stem)
            out.append(same(sum(c * x**d for c, d in ts), orig) and ok_order and len(ts) == n)
        return out
    if stem in ('下列哪一個是 $x$ 的多項式？', '下列哪一個不是 $x$ 的多項式？'):
        want = '不是' not in stem
        return [is_poly(P(M(o)[0])) == want for o in options]
    if stem == '下列哪一個簡寫是正確的？':
        return [same(P(M(o)[0]), P(M(o)[1])) for o in options]
    if '這個多項式是？' in stem:
        a, b, c = [nsimplify(v) for v in ms[-3:]]
        t = a * x**2 + b * x + c
        return [same(P(M(o)[0]), t) for o in options]
    if '拼成的圖形（如圖），面積是？' in stem:
        n = tile_counts(stem)
        t = n[0] * x**2 + n[1] * x + n[2]
        return [same(P(M(o)[0]), t) for o in options]
    if stem in ('下列哪一個是常數多項式？', '下列哪一個是零次多項式？'):
        return [deg(P(M(o)[0])) == 0 and P(M(o)[0]) != 0 for o in options]
    if stem == '下列哪一個是一次多項式？':
        return [deg(P(M(o)[0])) == 1 for o in options]
    if stem.startswith('下列哪一個和 $') and stem.endswith('是同類項？'):
        r = deg(P(ms[0]))
        return [len(Poly(P(M(o)[0]), x).terms()) == 1 and deg(P(M(o)[0])) == r for o in options]
    if stem.startswith('用直式計算 $') and '那一列要寫成哪一個' in stem and '缺項一律寫成係數 $0$' in stem:
        lhs = ms[0]
        parts = re.findall(r'\(([^()]*)\)', lhs)
        src = P(parts[0] if '上面' in stem else parts[1])
        maxd = max(deg(P(p)) for p in parts)
        out = []
        for o in options:
            ts = terms_in_order(M(o)[0])
            out.append(same(sum(c * x**d for c, d in ts), src) and [d for _, d in ts] == list(range(maxd, -1, -1)))
        return out
    return None


bad = 0
unparsed = []
checked = 0


def check(where, v):
    global bad, checked
    opts = v['options']
    ans = v.get('answer', 0)
    vals = [num(o) for o in opts]
    if all(vv is not None for vv in vals):
        want = value_answer(v['stem'])
        if want is None:
            unparsed.append(where)
            return
        truth = [vv == nsimplify(want) for vv in vals]
    else:
        truth = judge_options(v['stem'], opts)
        if truth is None:
            unparsed.append(where)
            return
    checked += 1
    if sum(truth) != 1 or not truth[ans]:
        bad += 1
        if not where.startswith('回歸'):
            print(f'✗ {where}：真假 {truth}，標準答案第 {ans + 1} 個｜{v["stem"][:60]}')


for l in 'abcd':
    q = json.loads((ROOT / 'content/quizzes' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            check(f'g8-1-2{l}-{s["id"]}-{k}', v)
raid = json.loads((ROOT / 'content/raids/g8-1-2d.json').read_text(encoding='utf8'))
n_analysis = 0
for kind, lst in raid['pools'].items():
    for it in lst:
        if kind == 'analysis':
            n_analysis += 1
            continue
        check(f'魔王戰 {it["id"]}', it)
# 課堂頁面：預測頁、暖身頁不設正解；其他單選題（本單元沒有）也要核對
lesson_single = 0
for l in 'abcd':
    for f in (ROOT / 'content/lessons' / f'g8-1-2{l}.json', ROOT / 'content/warmups' / f'g8-1-2{l}.json'):
        for s in json.loads(f.read_text(encoding='utf8'))['slides']:
            a = s.get('activity') or {}
            if a.get('type') == 'single':
                lesson_single += 1
                if a.get('correct'):
                    bad += 1
                    print(f'✗ g8-1-2{l}:{s["id"]} 是單選題且設了正解，本單元的課堂單選題（預測、暖身）都不設正解')
# 回歸：兩個選項都對、正解不是第一個，都要抓到
_b = bad
check('回歸1', {'stem': '$(x^2+1)+(2x^2-x)$ 的結果是？', 'options': ['$3x^2-x+1$', '$-x+3x^2+1$', '$3x^2+x+1$', '$3x^4$'], 'answer': 0})
check('回歸2', {'stem': '多項式 $5-x-2x^2$ 的一次項的係數是多少？', 'options': ['$1$', '$-1$', '$0$', '$5$'], 'answer': 0})
assert bad == _b + 2, '回歸：單選題核對沒有抓到錯誤'
bad, checked = _b, checked - 2
for u in unparsed:
    print('？ 無法解析：', u)
print(f"{'✓' if not bad and not unparsed else '✗'} 1-2 單選題逐選項核對：{checked} 題恰有一個正解且是標準答案；錯誤 {bad} 題；無法解析 {len(unparsed)} 題"
      f"（魔王戰分析題 {n_analysis} 題由產生器逐步驟核算；課堂單選題 {lesson_single} 題都不設正解）")
sys.exit(1 if bad or unparsed else 0)
