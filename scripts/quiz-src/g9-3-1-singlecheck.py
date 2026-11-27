"""3-1 證明與推理：單選題「恰好一個正解」的逐選項檢查（只讀檔；2026-11-26 第三輪複審後新增）。

用法：python -X utf8 scripts/quiz-src/g9-3-1-singlecheck.py [--list]
範圍：課後檢核（content/quizzes/g9-3-1a..e）、魔王戰（content/raids/g9-3-1e，有選項的題）、課堂 IRS 的單選與複選（content/lessons、content/warmups）。

每一題的每一個選項都要有「真／假」的判定，而且判定不能只抄題庫的答案鍵：
  自動判定（獨立重算）
    NUM  數值選項：用 SymPy 求值，選項兩兩不相等（√12 和 2√3 算相等）；正解的值由各產生器用座標量回核算過。
    PAR  奇偶判斷（「2a＋5 所代表的數是？」「n(n＋1) 一定是？」）：整數窮舉。
    OPS  「奇數＋偶數一定是奇數」這類敘述：整數窮舉。
    COV  「恰好是全部的奇數／偶數」：k 代入 −60～60，比對 −40～40 的奇數／偶數。
    SET  「第一步的假設」：兩個數要用不同的字母、形式對（2v 或 2v＋1）、不能是特定數字。
    EXP  「寫成 2(□)＋1」「化簡成哪一個式子」：SymPy 展開比較。
    CEX  「下列哪一組數是反例」：代入，符合條件、結論不成立才是反例。
    SGN  a、b 的大小與正負（「已知 a＋b＞0、a－b＜0，a²－b² 是？」）：在符合已知的 4000 組有理數 a、b 上檢查「一定成立」。
    CRI  全等性質：由條件的位置判定（SSS／SAS／ASA／AAS／RHS 自己寫的判定，不呼叫題庫的 criterion）。
    GEO  「先證哪兩個三角形全等」「哪一個相似式寫法正確／一定成立」：從附圖 SVG 讀出各點座標，窮舉頂點對應核對全等或相似。
    ORD  書寫順序：每一行用到的事要先寫出來（依賴關係手寫在 ORDER），結論在最後；只有合法的順序算真。
    PGM  平行四邊形的判別條件：判別性質為真；其餘每一個都要有反例四邊形（座標核對符合條件、不是平行四邊形）。
    EQU  正三角形的條件：「一定是」用角度推理；其餘每一個都要有反例三角形（角度核對符合條件、不是正三角形）。
  人工判定（MANUAL）：概念題、找錯題、選理由題，每一個選項寫真／假與理由；可以自動判定的選項兩邊都要一致。
規則：單選恰好一個真，而且就是答案鍵；複選的真選項集合等於答案鍵。--list 列出每題每個選項的判定與依據。
"""
import itertools
from fractions import Fraction
import json
import math
import random
import re
import sys
from pathlib import Path

from sympy import Rational, expand, nsimplify, simplify, sqrt, symbols, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LESSONS = ['g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e']
k, m, n, p, a_, b_ = symbols('k m n p a b', integer=True)
SYM = dict(k=k, m=m, n=n, p=p, a=a_, b=b_)


def norm(t):
    t = str(t)
    for _ in range(3):
        t = re.sub(r'\\(?:overline|text|mathrm)\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', t)
    for x, y in (('\\triangle', '△'), ('\\angle', '∠'), ('\\cong', '≅'), ('\\sim', '∼'), ('\\times', '×'), ('\\square', '□'), ('\\perp', '⊥'), ('^\\circ', '°'),
                 ('\\,', ''), ('\\;', ''), ('＝', '='), ('＋', '+'), ('－', '-'), ('−', '-'), ('（', '('), ('）', ')'), ('＞', '>'), ('＜', '<'), ('，', ','), ('：', ':')):
        t = t.replace(x, y)
    return re.sub(r'[\s$]', '', t)


# ═════════ 讀題 ═════════
items = []  # (來源, 題幹, 選項, 正解集合, 附圖, 題型)
for l in LESSONS:
    q = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for i, v in enumerate(s['variants']):
            items.append((f'檢核 {l}:{s["id"]}#{i}', v['stem'], v['options'], {v['answer']}, v.get('figure', ''), 'single'))
r = json.loads((ROOT / 'content/raids/g9-3-1e.json').read_text(encoding='utf8'))
for pool, qs in r['pools'].items():
    for v in qs:
        if v.get('options'):
            items.append((f'魔王 {pool}:{v["id"]}', v['stem'], v['options'], {v['answer']}, v.get('figure', ''), 'single'))
        if v.get('reason'):  # 第二階段：選理由
            items.append((f'魔王 {pool}:{v["id"]}（理由）', v['stem'] + '【理由】', v['reason']['options'], {v['reason']['answer']}, v.get('figure', ''), 'single'))
for l in LESSONS:
    slides = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    for s in slides:
        a = s.get('activity') or {}
        if a.get('type') in ('single', 'multiple') and a.get('correct') is not None:
            items.append((f'課堂 {l}:{s["id"]}', a['prompt'], a['options'], set(a['correct']), '', a['type']))

# ═════════ 自動判定 ═════════
NUMRE = re.compile(r'^-?[0-9.()/√]+$')


def numval(o):
    t = norm(o).replace('倍', '').replace('°', '').replace('度', '')
    t = t.replace('\\sqrt{', '√{').replace('{', '').replace('}', '')
    t = re.sub(r'\\sqrt(\d+)', r'√\1', t).replace('\\sqrt', '√')
    if not NUMRE.match(t):
        return None
    t = re.sub(r'(\d)√(\d+)', r'\1*sqrt(\2)', t)
    t = re.sub(r'√(\d+)', r'sqrt(\1)', t)
    try:
        return float(sympify(t))
    except Exception:
        return None


def judge_num(stem, opts):
    vals = [numval(o) for o in opts]
    if any(v is None for v in vals):
        return None
    return vals  # 真假由「兩兩不相等＋產生器核算過的正解」決定（見主程式）


def ints(lo=-30, hi=31):
    return range(lo, hi)


def parity_set(e, var):
    return {int(e.subs(var, x)) % 2 for x in ints()}


def to_expr(t):
    t = norm(t).replace('{', '(').replace('}', ')')
    t = t.replace('×', '*').replace('^', '**')
    t = re.sub(r'(\d)([a-z(])', r'\1*\2', t)
    t = re.sub(r'\)([a-z(\d])', r')*\1', t)
    t = re.sub(r'([a-z])\(', r'\1*(', t)
    t = re.sub(r'([a-z])([a-z])', r'\1*\2', t)
    t = re.sub(r'([a-z])([a-z])', r'\1*\2', t)
    return sympify(t, locals=SYM)


def judge_par(stem, opts):
    mm = re.search(r'已知\$?a\$?是整數,\$?([^$]+?)\$?所代表的數是', norm(stem)) or re.search(r'\$?n\$?是整數,\$?([^$]+?)\$?一定是', norm(stem))
    if not mm:
        return None
    e = to_expr(mm.group(1))
    var = list(e.free_symbols)[0]
    ps = parity_set(e, var)
    vals = {int(e.subs(var, x)) for x in ints()}
    out = []
    for o in opts:
        o_ = norm(o)
        if o_ == '一定是奇數':
            out.append((ps == {1}, f'窮舉 {e}：餘數 {sorted(ps)}'))
        elif o_ == '一定是偶數':
            out.append((ps == {0}, f'窮舉 {e}：餘數 {sorted(ps)}'))
        elif o_.startswith('可能是奇數'):
            out.append((ps == {0, 1}, f'窮舉 {e}：餘數 {sorted(ps)}'))
        elif o_ == '一定是0':
            out.append((vals == {0}, '窮舉'))
        elif o_ == '一定是3的倍數':
            out.append((all(v % 3 == 0 for v in vals), '窮舉：' + str(sorted(vals)[:4])))
        else:
            return None
    return out


KIND = {'奇數': lambda v: 2 * v + 1, '偶數': lambda v: 2 * v}


def judge_ops(stem, opts):
    out = []
    for o in opts:
        mm = re.fullmatch(r'(奇數|偶數)([+×])(奇數|偶數)一定是(奇數|偶數)', norm(o))
        if not mm:
            return None
        x, op, y, res = mm.groups()
        vals = {(KIND[x](i) + KIND[y](j)) if op == '+' else (KIND[x](i) * KIND[y](j)) for i in range(-8, 9) for j in range(-8, 9)}
        want = 1 if res == '奇數' else 0
        out.append((all(v % 2 == want for v in vals), f'窮舉 {x}{op}{y}'))
    return out


def judge_ops_multi(stem, opts):
    if '選出「一定是奇數」' not in stem:
        return None
    if all('$' in o for o in opts):
        out = []
        for o in opts:
            e = to_expr(o)
            vals = {int(e.subs({m: i, n: j})) % 2 for i in range(-8, 9) for j in range(-8, 9)}
            out.append((vals == {1}, f'm、n 窮舉 {e}：餘數 {sorted(vals)}'))
        return out
    out = []
    for o in opts:
        mm = re.fullmatch(r'(奇數|偶數)([+×])(奇數|偶數)', norm(o))
        x, op, y = mm.groups()
        vals = {(KIND[x](i) + KIND[y](j)) if op == '+' else (KIND[x](i) * KIND[y](j)) for i in range(-8, 9) for j in range(-8, 9)}
        out.append((all(v % 2 == 1 for v in vals), f'窮舉 {x}{op}{y}'))
    return out


def judge_parity_multi(stem, opts):
    if '選出「一定是偶數」的式子' not in stem:
        return None
    out = []
    for o in opts:
        e = to_expr(o)
        out.append((parity_set(e, a_) == {0}, f'窮舉 {e}'))
    return out


def judge_cov(stem, opts):
    s = norm(stem)
    if '恰好是全部的' not in s:
        return None
    want = 1 if '全部的奇數' in s else 0
    out = []
    for o in opts:
        e = to_expr(norm(o).replace('(k是整數)', ''))
        vals = {int(e.subs(k, x)) for x in range(-60, 61)}
        target = {v for v in range(-40, 41) if v % 2 == want}
        ok = all(v % 2 == want for v in vals) and target <= vals
        out.append((ok, f'k＝−60～60 代入 {e}'))
    return out


def judge_set(stem, opts):
    s = norm(stem)
    mm = re.search(r'要證明「任意(兩|三)個(奇數|偶數)的(和|差|積|平方和)', s)
    if not mm or '第一步的假設' not in s:
        return None
    kind = mm.group(2)
    out = []
    for o in opts:
        o_ = norm(o)
        assigns = re.findall(r'([abc])=([^、(]+)', o_)
        letters = set(re.findall(r'\(([a-z、]+)是整數\)', o_)[0].split('、')) if '是整數' in o_ else set()
        ok, why = True, ''
        vars_ = []
        for nm, ex in assigns:
            e = to_expr(ex)
            fs = list(e.free_symbols)
            if len(fs) != 1:
                ok, why = False, f'{nm}＝{ex} 是特定的數，不是任意的{kind}'
                break
            v = fs[0]
            vars_.append(v)
            base = KIND[kind](v)
            if not simplify(e - base) == 0:
                ok, why = False, f'{nm}＝{ex} 不是「2×整數{"＋1" if kind == "奇數" else ""}」最簡單的任意寫法（受限或不是{kind}）'
                break
        if ok and len(set(vars_)) != len(vars_):
            ok, why = False, '用同一個字母，兩數被綁在一起（相等或相鄰），不是任意的兩數'
        if ok and not {str(v) for v in vars_} <= letters:
            ok, why = False, '沒有說明字母是整數'
        out.append((ok, why or '不同字母、形式正確、說明是整數'))
    return out


def judge_exp(stem, opts):
    s = norm(stem)
    mm = re.search(r'把\$?\(([^$]+?)\)\^(\d)\$?(?:展開,)?寫成\$?(2\(□\)\+1|2\(□\))', s) or re.search(r'把\(([^)]+)\)\^(\d)寫成(2\(□\)\+1|2\(□\))', s)
    if mm:
        base = to_expr('(' + mm.group(1) + ')**' + mm.group(2))
    else:
        mm = re.search(r'\$?\(([^$]+?)\)\(([^$]+?)\)\$?展開後', s) or re.search(r'\$?\(([^$]+?)\)×([^$]+?)\$?展開後', s)
        if mm:
            base = to_expr('(' + mm.group(1) + ')*(' + mm.group(2) + ')')
        else:
            mm = re.search(r'說明\$?(.+?)\$?是\$?(\d+)\$?的倍數,把它化簡', s)
            if not mm:
                return None
            base = to_expr(mm.group(1))
    out = []
    for o in opts:
        e = to_expr(o)
        out.append((simplify(expand(e - base)) == 0, f'展開 {expand(base)}'))
    return out


CLAIMS = {
    '兩個奇數的和是奇數': (2, lambda x, y: x % 2 == 1 and y % 2 == 1, lambda x, y: (x + y) % 2 == 1),
    '兩個奇數的積是3的倍數': (2, lambda x, y: x % 2 == 1 and y % 2 == 1, lambda x, y: (x * y) % 3 == 0),
    '若a是整數,則a+1是奇數': (1, lambda x: True, lambda x: (x + 1) % 2 == 1),
    '若a是整數,則a+2是偶數': (1, lambda x: True, lambda x: (x + 2) % 2 == 0),
    '若a是整數,則3a+1是偶數': (1, lambda x: True, lambda x: (3 * x + 1) % 2 == 0),
    '若a>b,則a^2必大於b^2': (2, lambda x, y: x > y, lambda x, y: x * x > y * y),
}


def judge_cex(stem, opts):
    s = norm(stem)
    if '反例' not in s:
        return None
    claim = next((c for c in CLAIMS if c in s), None)
    if not claim:
        return None
    nargs, hyp, concl = CLAIMS[claim]
    out = []
    for o in opts:
        nums = [int(x) for x in re.findall(r'-?\d+', norm(o))]
        if nargs == 2 and 'a=' in norm(o):
            mm = re.findall(r'([ab])=(-?\d+)', norm(o))
            d = dict(mm)
            nums = [int(d['a']), int(d['b'])]
        if len(nums) != nargs:
            return None
        ok = hyp(*nums) and not concl(*nums)
        out.append((ok, f'{nums}：符合條件 {hyp(*nums)}、結論成立 {concl(*nums)}'))
    return out


# SGN：已知條件 → 在有理數樣本上檢查選項「一定成立」
def hyp_of(stem):
    s = norm(stem)
    if not s.startswith('已知'):
        return None
    head = s.split('。')[0][2:]
    conds = []
    if re.search(r'a、?\$?b\$?(是|為)正數', head):
        conds.append('a>0 and b>0')
    if re.search(r'a、?\$?b\$?(是|為)負數', head):
        conds.append('a<0 and b<0')
    for c in re.findall(r'[-+ab0-9^]+[<>][-+ab0-9^<>]+', head.replace('$', '')):
        conds.append(c.replace('^', '**'))
    if not conds:
        return None
    return ' and '.join(f'({c})' for c in conds)


def samples(h):
    rnd = random.Random(931)
    out = []
    while len(out) < 4000:
        x, y = Fraction(rnd.randint(-60, 60), rnd.randint(1, 6)), Fraction(rnd.randint(-60, 60), rnd.randint(1, 6))
        if eval(h, {}, {'a': x, 'b': y}):
            out.append((x, y))
    return out


def judge_sgn(stem, opts):
    h = hyp_of(stem)
    if not h:
        return None
    S = samples(h)
    out = []
    for o in opts:
        o_ = norm(o)
        if o_ in ('一定是負數', '一定是正數', '一定是0') or o_.startswith('可能是正數'):
            signs = {(x * x - y * y > 0) - (x * x - y * y < 0) for x, y in S}
            want = {'一定是負數': {-1}, '一定是正數': {1}, '一定是0': {0}}.get(o_, {-1, 1})
            out.append((signs == want if o_ != '可能是正數,也可能是負數' else {-1, 1} <= signs, f'a²－b² 的正負：{sorted(signs)}'))
            continue
        if re.fullmatch(r'[-+ab0-9^]+(<|>|=)[-+ab0-9^]+', o_):
            ex = o_.replace('^', '**').replace('=', '==') if '<' not in o_ and '>' not in o_ else o_.replace('^', '**')
            ok = all(eval(ex, {}, {'a': x, 'b': y}) for x, y in S)
            out.append((ok, f'{len(S)} 組樣本'))
            continue
        return None
    return out


# CRI：全等性質由條件位置判定
def crit(tri, sides, angles, right=None):
    S = [frozenset(s) for s in sides]
    got = set()
    if right and right in angles:
        hyp = frozenset(set(tri) - {right})
        if hyp in S and len(S) >= 2:
            got.add('RHS')
    if len(S) == 3:
        got.add('SSS')
    A = [v for v in angles]
    if len(S) == 2 and len(A) == 1 and S[0] & S[1] == {A[0]}:
        got.add('SAS')
    if len(A) >= 2 and len(S) == 1:
        got.add('ASA' if S[0] == frozenset(A[:2]) else 'AAS')
    return got


CRIT_ITEMS = {  # 題幹沒有寫出條件的（課堂、例 2）：條件照課本，理由寫在後面
    '直接用路徑上的AB=CD、∠B=∠D和對頂角∠AEB=∠CED這三個條件,△ABE≅△CDE': ('ABE', ['AB'], ['B', 'E'], None, '鬼腳圖第 ② 格：AB＝CD（路徑條件）、∠B＝∠D（路徑條件）、∠AEB＝∠CED（對頂角）'),
    '例1:直接用∠A=∠A、∠ADB=∠AEC=90°、AB=AC這三個條件,△ABD≅△ACE': ('ABD', ['AB'], ['A', 'D'], 'D', '例 1：∠A 共用、∠ADB＝∠AEC＝90°、AB＝AC（AB 是 ∠D 的對邊）'),
    '證明△ABE≅△BCF時,直接使用AB=BC、∠ABE=∠BCF=90°、BE=CF這三個條件': ('ABE', ['AB', 'BE'], ['B'], 'B', '正方形 BE＝CF：AB＝BC、BE＝CF、∠ABE＝∠BCF＝90°（兩個直角三角形）'),
    '△ADE≅△ABG': ('ADE', ['AE', 'AD'], ['A'], 'A', '例 2：AE＝AG、AD＝AB、∠DAE＝∠BAG＝90°（兩個直角三角形）'),
}


def closure(tri, sides, angles, right):
    """由已知條件可以直接推得、不用到結論的條件：兩組角相等 → 第三組角相等（內角和）；
    兩個直角三角形有兩組邊相等 → 第三組邊相等（畢氏定理）。"""
    S, A = {frozenset(x) for x in sides}, set(angles)
    if len(A) >= 2:
        A = set(tri)
    if right and right in A and len(S) >= 2:
        S = {frozenset(p) for p in itertools.combinations(tri, 2)}
    return [''.join(sorted(x)) for x in S], sorted(A)


def all_methods(tri, sides, angles, right):
    """把（推得後的）條件任取三個，看能用哪些全等性質：這就是所有合法證法。"""
    S, A = closure(tri, sides, angles, right)
    conds = [('s', x) for x in S] + [('a', x) for x in A]
    got = set()
    for comb in itertools.combinations(conds, 3):
        got |= crit(tri, [x for k, x in comb if k == 's'], [x for k, x in comb if k == 'a'], right)
    return got


def judge_cri(stem, opts):
    if not all(norm(o) in ('SAS', 'ASA', 'AAS', 'SSS', 'RHS') for o in opts):
        return None
    s = norm(stem)
    spec = next((v for kk, v in CRIT_ITEMS.items() if kk in s), None)
    if spec:
        tri, sides, angles, right, why = spec
    else:
        head = s.split('。')[0]
        sides = [mm[0] for mm in re.findall(r'([A-F]{2})=([A-F]{2})', head) if mm[0][0] in 'ABC']
        angles = [mm for mm in re.findall(r'∠([A-C])=∠[D-F]', head)]
        right = None
        mm = re.search(r'∠([A-C])=∠[D-F]=90', head)
        if mm:
            right = mm.group(1)
        tri, why = 'ABC', f'邊 {sides}、角 {angles}' + (f'、直角 {right}' if right else '')
        if not sides and not angles:
            return None
    direct = '直接用' in norm(stem) or '直接使用' in norm(stem)
    got = crit(tri, sides, angles, right) if direct else all_methods(tri, sides, angles, right)
    how = '只用題目明列的三個條件' if direct else '列舉所有合法證法（含推得的條件）'
    return [(norm(o) in got, f'{why}；{how} → {sorted(got)}') for o in opts]


# GEO：從 SVG 讀座標
def svg_points(svg):
    cand = []
    for pts in re.findall(r'<polygon points="([^"]+)"', svg):
        cand += [tuple(map(float, xy.split(','))) for xy in pts.split()]
    lines = [tuple(map(float, x)) for x in re.findall(r'<line x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"', svg)]
    long_ = [ln for ln in lines if math.hypot(ln[2] - ln[0], ln[3] - ln[1]) > 25]
    for x1, y1, x2, y2 in long_:
        cand += [(x1, y1), (x2, y2)]
    for (a1, b1, a2, b2), (c1, d1, c2, d2) in itertools.combinations(long_, 2):
        den = (a2 - a1) * (d2 - d1) - (b2 - b1) * (c2 - c1)
        if abs(den) < 1e-9:
            continue
        t = ((c1 - a1) * (d2 - d1) - (d1 - b1) * (c2 - c1)) / den
        u = ((c1 - a1) * (b2 - b1) - (d1 - b1) * (a2 - a1)) / den
        if 0.02 < t < 0.98 and 0.02 < u < 0.98:
            cand.append((a1 + t * (a2 - a1), b1 + t * (b2 - b1)))
    labels = re.findall(r'<text[^>]*x="([-\d.]+)" y="([-\d.]+)"[^>]*font-style="italic"[^>]*>([A-Z])</text>', svg)
    pts = {}
    for x, y, nm in labels:
        x, y = float(x), float(y) - 6  # 文字基線往上半個字高
        best = min(cand, key=lambda c: math.hypot(c[0] - x, c[1] - y))
        if math.hypot(best[0] - x, best[1] - y) < 32:
            pts[nm] = best
    return pts


def d(P, Q):
    return math.hypot(P[0] - Q[0], P[1] - Q[1])


def sides_of(q, t):
    return [d(q[t[0]], q[t[1]]), d(q[t[1]], q[t[2]]), d(q[t[2]], q[t[0]])]


def similar(q, t1, t2, eps=1e-2):
    s1, s2 = sides_of(q, t1), sides_of(q, t2)
    r = [x / y for x, y in zip(s1, s2)]
    return max(r) - min(r) < eps * max(r)


def congruent(q, t1, t2, eps=1.0):
    return all(abs(x - y) < eps for x, y in zip(sides_of(q, t1), sides_of(q, t2)))


def judge_geo(stem, opts, svg):
    if not svg:
        return None
    s = norm(stem)
    if '可以先證明哪兩個三角形全等' in s:
        mm = re.search(r'要證明([A-Z]{2})=([A-Z]{2})', s)
        g1, g2 = mm.groups()
        q = svg_points(svg)
        out = []
        for o in opts:
            t1, t2 = re.findall(r'△([A-Z]{3})', norm(o))
            ok = False
            for perm in itertools.permutations(t2):
                t2p = ''.join(perm)
                if set(g1) <= set(t1) and congruent(q, t1, t2p):
                    mp = dict(zip(t1, t2p))
                    if {mp[g1[0]], mp[g1[1]]} == set(g2):
                        ok = True
            out.append((ok, '座標窮舉對應：全等且兩線段是對應邊'))
        return out
    if '相似式' in s and ('寫法正確' in s or '一定成立' in s):
        q = svg_points(svg)
        out = []
        for o in opts:
            t1, t2 = re.findall(r'△([A-Z]{3})', norm(o))
            out.append((similar(q, t1, t2), f'座標比對 {t1}∼{t2} 對應邊成比例'))
        return out
    return None


# ORD：書寫順序（依賴關係：每一行 → 它用到的行；最後一行要是結論）
ORDER = {
    '①KX=NX②△KLX≅△NMX': ({'③': set(), '②': {'③'}, '①': {'②'}}, '①', 'ASA 要先有兩組內錯角（和已知 KL＝MN）；KX＝NX 由全等得到，是結論'),
    '①WY=XZ②△WXY≅△XWZ': ({'③': set(), '②': {'③'}, '①': {'②'}}, '①', 'SAS 要先有兩邊與夾角；對角線相等由全等得到，是結論'),
    '①∠BAM=∠CAM②△ABM≅△ACM(SSS)③BM=CM(中點)、AM=AM(共用邊)': ({'③': set(), '②': {'③'}, '①': {'②'}}, '①', 'SSS 要先有三組邊；要證的角由全等得到，是結論'),
    '①BD=CD②△ABD≅△ACD③AD=AD': ({'③': set(), '②': {'③'}, '①': {'②'}}, '①', '全等要先有三組條件（AD＝AD 共用邊與兩個已知），對應邊 BD＝CD 由全等得到，是結論'),
    '①△ABD≅△ACE②BD=CE③∠ADB=∠AEC=90°': ({'③': set(), '①': {'③'}, '②': {'①'}}, '②', '直角是全等的條件，BD＝CE 由全等得到'),
    '①AD=AE②△ABE≅△ACD③AD=(1)/(2)AB': ({'③': set(), '①': {'③'}, '②': {'①'}, '④': {'②'}}, '④', '先由中點得兩段各是腰的一半，才有 AD＝AE；全等用到 AD＝AE；BE＝CD 由全等得到'),
    '①BD=CD②△ABD≅△ACD③AD平分BC,三行的順序': ({'②': set(), '①': {'②'}, '③': {'①'}}, '③', 'BD＝CD 由全等得到，「AD 平分 BC」由 BD＝CD 得到，是求證結論'),
}


def judge_ord(stem, opts):
    s = norm(stem)
    spec = next((v for kk, v in ORDER.items() if kk in s), None)
    if not spec:
        return None
    deps, last, why = spec
    out = []
    for o in opts:
        seq = re.findall(r'[①②③④]', o)
        seen, ok = set(), len(seq) == len(deps) and seq[-1] == last
        for x in seq:
            ok = ok and deps[x] <= seen
            seen.add(x)
        out.append((ok, why))
    return out


# PGM：平行四邊形的判別條件
def is_pgram(Q):
    A, B, C, D = Q
    return abs((A[0] + C[0]) - (B[0] + D[0])) < 1e-9 and abs((A[1] + C[1]) - (B[1] + D[1])) < 1e-9


def par(P1, P2, P3, P4):
    return abs((P2[0] - P1[0]) * (P4[1] - P3[1]) - (P2[1] - P1[1]) * (P4[0] - P3[0])) < 1e-9


def ang(P, V, Q):
    a1 = math.atan2(P[1] - V[1], P[0] - V[0])
    a2 = math.atan2(Q[1] - V[1], Q[0] - V[0])
    x = abs(math.degrees(a1 - a2)) % 360
    return min(x, 360 - x)


TRAP = [(1, 2), (0, 0), (4, 0), (3, 2)]  # 等腰梯形 ABCD：AD // BC、AB＝CD
KITE = [(0, 0), (1.5, -2), (5, 0), (1.5, 2)]  # 箏形 ABCD：AB＝AD、CB＝CD
COND = {
    '一雙對邊平行且相等': (True, None, None, '判別性質（八年級）'),
    '兩對角線互相平分': (True, None, None, '判別性質'),
    '兩雙對角分別相等': (True, None, None, '判別性質'),
    '兩雙對邊分別相等': (True, None, None, '判別性質'),
    '一雙對邊平行、另一雙對邊相等': (False, TRAP, lambda A, B, C, D: par(A, D, B, C) and abs(d(A, B) - d(C, D)) < 1e-9, '等腰梯形'),
    '兩條對角線相等': (False, TRAP, lambda A, B, C, D: abs(d(A, C) - d(B, D)) < 1e-9, '等腰梯形'),
    '一組鄰邊相等': (False, KITE, lambda A, B, C, D: abs(d(A, B) - d(A, D)) < 1e-9, '箏形'),
    '兩對角線互相垂直': (False, KITE, lambda A, B, C, D: abs((C[0] - A[0]) * (D[0] - B[0]) + (C[1] - A[1]) * (D[1] - B[1])) < 1e-9, '箏形'),
    '一雙對角相等': (False, KITE, lambda A, B, C, D: abs(ang(A, B, C) - ang(C, D, A)) < 1e-6, '箏形 ∠B＝∠D'),
    '一雙對邊平行': (False, TRAP, lambda A, B, C, D: par(A, D, B, C), '梯形'),
}


def judge_pgm(stem, opts):
    if '就「一定」是平行四邊形' not in stem:
        return None
    out = []
    for o in opts:
        truth, quad, pred, why = COND[norm(o).replace(',', '、')]
        if not truth:
            assert pred(*quad) and not is_pgram(quad), f'反例不成立：{o}'
        out.append((truth, why if truth else f'反例：{why}（座標核對）'))
    return out


# EQU：正三角形的條件（反例用角度核對）
EQUI = {
    '頂角是60°的等腰三角形': (True, None, '兩底角 (180°－60°)÷2＝60°'),
    '三個角都相等的三角形': (True, None, '三角各 60°'),
    '有一個角是60°的等腰三角形': (True, None, '60° 是頂角或底角，三個角都是 60°'),
    '底角是50°的等腰三角形': (False, (50, 50, 80), ''),
    '兩股相等的直角三角形': (False, (45, 45, 90), ''),
    '三邊比1:√3:2的三角形': (False, (30, 60, 90), ''),
    '有兩個角相等的三角形': (False, (70, 70, 40), ''),
    '有一個角是60°的三角形': (False, (60, 80, 40), ''),
    '有一個角是30°的直角三角形': (False, (30, 60, 90), ''),
    '有一個角是60°的直角三角形': (False, (60, 30, 90), ''),
    '兩邊相等的三角形': (False, (70, 70, 40), ''),
    '兩個角都是45°的三角形': (False, (45, 45, 90), ''),
}


def judge_equ(stem, opts):
    if '「一定」是正三角形' not in stem:
        return None
    out = []
    for o in opts:
        truth, tri, why = EQUI[norm(o)]
        if not truth:
            assert sum(tri) == 180 and len(set(tri)) > 1
            why = f'反例：三個角 {tri}'
        out.append((truth, why))
    return out


AUTO = [judge_par, judge_ops, judge_ops_multi, judge_parity_multi, judge_cov, judge_set, judge_exp, judge_cex, judge_sgn, judge_cri, judge_ord, judge_pgm, judge_equ]

# ═════════ 人工判定：題幹關鍵字 → [(選項開頭, 真假, 理由)] ═════════
from g931_single_manual import MANUAL  # noqa: E402  （同資料夾的判定表）

# 回歸：判定器要能抓到「兩個正解」與「答案鍵錯」
assert [v for v, _ in judge_ops('', ['奇數＋偶數一定是奇數', '偶數＋偶數一定是偶數', '奇數×奇數一定是偶數'])] == [True, True, False]
assert [v for v, _ in judge_ord('①$\\overline{BD}=\\overline{CD}$　②$\\triangle ABD\\cong\\triangle ACD$　③$\\overline{AD}=\\overline{AD}$', ['③→②→①', '②→③→①'])] == [True, False]
assert [v for v, _ in judge_sgn('已知 $a+b>0$、$a-b<0$。$a^2-b^2$ 是？', ['一定是負數', '一定是正數'])] == [True, False]
assert [v for v, _ in judge_set('要證明「任意兩個奇數的和是偶數」，第一步的假設哪一個正確？', ['$a=2m+1$、$b=2n+1$（$m$、$n$ 是整數）', '$a=2m+1$、$b=2m+3$（$m$ 是整數）'])] == [True, False]
assert sum(v for v, _ in judge_cri('如圖，$\\triangle ABC$ 和 $\\triangle DEF$ 中，$\\angle A=\\angle D$、$\\angle B=\\angle E$、$\\overline{AC}=\\overline{DF}$。可以用哪一個全等性質說明？', ['AAS', 'ASA', 'SAS', 'SSS'])) == 2, '回歸：檢核 q2-2 的 ASA 第二證法沒有抓到'
assert sum(v for v, _ in judge_cri('如圖（課本例 2），四邊形 ABCD、AEFG 都是正方形。證明 △ADE≅△ABG 時，用的是哪一個全等性質？', ['SAS', 'SSS', 'ASA', 'RHS'])) == 3, '回歸：例 2 的 SSS、RHS 第二證法沒有抓到'
_old_b3p = '課本隨堂 (1)：證明裡「∠B＋∠2＝∠APC」的理由是？'
assert '直接' not in _old_b3p and '理由' in _old_b3p, '回歸：b-ex3-practice 沒有限定直接引用要被抓到'
assert re.search(r'[a-z]=-?\d', norm('$a=-1$、$b=-2$ 時 $a>b$，但 $a^2<b^2$')), '回歸：魔王分析題理由寫出反例沒有抓到'
assert [v for v, _ in judge_pgm('就「一定」是平行四邊形', ['一雙對邊平行且相等', '兩條對角線相等'])] == [True, False]

bad = 0
listing = []
counts = {'自動': 0, '人工': 0, '兩者一致': 0}


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


for src, stem, opts, key, svg, typ in items:
    verdict = [None] * len(opts)
    how = [''] * len(opts)
    vals = judge_num(stem, opts)
    if vals is not None:
        if len({round(v, 9) for v in vals}) != len(vals):
            fail(f'{src} 數值選項有相等的值：{opts}')
        verdict = [i in key for i in range(len(opts))]
        how = ['NUM：產生器用座標量回核算的正解' if i in key else f'NUM：值 {vals[i]:.4g} ≠ 正解 {vals[min(key)]:.4g}' for i in range(len(opts))]
        counts['自動'] += len(opts)
    else:
        auto = None
        for f in AUTO:
            auto = f(stem, opts) if f is not judge_geo else None
            if auto:
                tag = f.__name__[6:].upper()
                break
        if not auto:
            auto = judge_geo(stem, opts, svg)
            tag = 'GEO'
        keys_ = sorted((kk for kk in MANUAL if kk in norm(stem)), key=lambda kk: ('【理由】' in kk, len(kk)))
        man = MANUAL[keys_[-1]] if keys_ else None  # 取最長（最具體）的鍵
        if man is not None:
            if len(man) != len(opts):
                fail(f'{src} 人工判定 {len(man)} 筆、選項 {len(opts)} 個')
                continue
            for i, o in enumerate(opts):
                hits = [(pre, tv, why) for pre, tv, why in man if norm(o).startswith(norm(pre))]
                if len(hits) != 1:
                    fail(f'{src} 選項「{o}」對到 {len(hits)} 筆人工判定')
                    continue
                verdict[i], how[i] = hits[0][1], f'人工：{hits[0][2]}'
            counts['人工'] += len(opts)
        if auto:
            for i, (tv, why) in enumerate(auto):
                if verdict[i] is not None and verdict[i] != tv:
                    fail(f'{src} 選項「{opts[i]}」人工判 {verdict[i]}、自動 {tag} 判 {tv}（{why}）')
                if verdict[i] is not None:
                    counts['兩者一致'] += 1
                verdict[i] = tv
                how[i] = f'{tag}：{why}' + (f'；{how[i]}' if how[i] else '')
            counts['自動'] += len(opts)
    if all(norm(o) in ('SAS', 'ASA', 'AAS', 'SSS', 'RHS') for o in opts) and not any(h.startswith('CRI') for h in how):
        fail(f'{src} 問全等性質，卻沒有經過「列舉所有合法證法」的判定')
    if '【理由】' in stem:
        right = [o for i, o in enumerate(opts) if i in key][0]
        if re.search(r'[a-z]=-?\d', norm(right)) or re.search(r'等腰梯形|箏形|反例', right):
            fail(f'{src} 第二段理由的正解「{right}」寫出具體反例，和第一段一起送出時會直接給出判斷')
    PROPS = ('外角', '內角和', '對頂角', '共用', '內錯角', '同位角', '正方形', '全等三角形', '高相同', '平行四邊形', '已知')
    if '理由' in norm(stem) and '【理由】' not in stem and sum(any(w in o for w in PROPS) for o in opts) >= 2 and '直接' not in stem:
        fail(f'{src} 選理由題沒有寫明「直接引用」：其他性質也可能串成合法的推理（例如外角定理 vs 內角和＋平角）')
    if None in verdict:
        fail(f'{src} 有選項沒有判定：{[o for o, v in zip(opts, verdict) if v is None]}｜題幹：{stem[:80]}')
        continue
    truths = {i for i, v in enumerate(verdict) if v}
    if typ == 'single' and len(truths) != 1:
        fail(f'{src} 單選題有 {len(truths)} 個真選項：{[opts[i] for i in truths]}')
    if truths != key:
        fail(f'{src} 判定為真的選項 {sorted(truths)} 和答案鍵 {sorted(key)} 不同')
    listing.append(f'{src}｜{stem[:60]}')
    listing += [f'   {"真" if v else "假"} {o}｜{h}' for o, v, h in zip(opts, verdict, how)]

if '--list' in sys.argv:
    print('\n'.join(listing))
n_items = len(items)
print(f"{'✓' if not bad else '✗'} 3-1 單選恰一正解：{n_items} 題（檢核 150、魔王有選項 {sum(1 for x in items if x[0].startswith('魔王'))}、課堂 {sum(1 for x in items if x[0].startswith('課堂'))}），"
      f"選項 {sum(len(x[2]) for x in items)} 個逐一判定（自動 {counts['自動']}、人工 {counts['人工']}，兩者都判的 {counts['兩者一致']} 個一致）；問題 {bad} 筆")
sys.exit(1 if bad else 0)
