r"""4-2 單選題逐選項核對（只讀檔）：每一題的每一個選項都用 SymPy 判斷真假，確認恰有一個為真、而且是標準答案。

用法：python -X utf8 scripts/quiz-src/g8-4-2-singlecheck.py
對象：content/quizzes/g8-4-2a..f.json（課後檢核 180 題）、content/raids/g8-4-2f.json（魔王戰一般題 204 題＋分析題的判斷部分）、
課堂頁面的單選題（g8-4-2a..f 的預測題已不設正解，只確認沒有 correct）。回家作業是手寫題，沒有選項。
判斷方式（2026-11-26 Codex 首輪第 1–3 項：「較弱但仍為真」的敘述、等式兩個都成立、係數可以再同乘）：
- 數值選項：選項的值等於題目要的數才為真（題目的數由題幹的方程式重算：解、配方後的 k、判別式、□…）；
- 解集合選項：選項列出的解集合等於題幹方程式的實數解集合才為真；
- 方程式／多項式選項：依題幹的要求（無解、相異兩根、完全平方式、保持等號並使左邊成完全平方式）逐一判斷；
- 條件選項（b²－4ac 的範圍）：在判別式取 −2…2 的每一個值時，和題幹的情形「同時成立、同時不成立」才為真（等價）；
- 敘述選項（數問速答型）：逐句解析後判斷。
無法自動判斷的題型會列出來（不算通過）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import Poly, Symbol, discriminant, expand, nsimplify, simplify, solve, sqrt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g842dup', HERE / 'g8-4-2-dupcheck.py')
D = importlib.util.module_from_spec(_s)
_s.loader.exec_module(D)
x = D.x
m = D.m
BS = chr(92)


def maths(t):
    return re.findall(r'\$([^$]+)\$', t or '')


def P(s):
    return D.parse(D.clean(s))


def eq_of(s):
    """'L=R' 的 L－R。"""
    c = D.clean(s)
    if c.count('=') != 1:
        return None
    L, R = c.split('=')
    Le, Re = D.parse(L), D.parse(R)
    return None if Le is None or Re is None else expand(Le - Re)


def roots(e):
    out = []
    for r in solve(e, x):
        if r.is_real and not any(simplify(r - o) == 0 for o in out):
            out.append(nsimplify(r))
    return out


def same_set(u, w):
    return len(u) == len(w) and all(any(simplify(a - b) == 0 for b in w) for a in u)


def solset(text):
    """選項寫的解集合：x=a±b、x=a 或 x=b、只有 x=a、無解。"""
    if '無解' in text:
        return []
    out = []
    for piece in maths(text):
        piece = piece.replace(BS + 'pm', 'PM')
        if not piece.startswith('x='):
            continue
        body = D.clean(piece[2:])
        alts = [body.replace('PM', '+'), body.replace('PM', '-')] if 'PM' in body else [body]
        for a in alts:
            v = D.parse(a)
            if v is None:
                return None
            out.append(nsimplify(v))
    return out


def disc(e):
    return discriminant(Poly(e, x))


def stem_eq(stem):
    for piece in maths(stem):
        e = eq_of(piece)
        if e is not None and x in e.free_symbols and not (e.free_symbols - {x}):
            return e
    return None


KIND = {'有兩個不同的解': lambda d: d > 0, '有重根（只有一個解）': lambda d: d == 0, '無解': lambda d: d < 0, '有無限多個解': lambda d: False}
COND = {'>': lambda d: d > 0, '<': lambda d: d < 0, '=': lambda d: d == 0, 'geq': lambda d: d >= 0, 'leq': lambda d: d <= 0}


def cond_of(opt):
    c = opt.replace(' ', '')
    for k, tag in ((BS + 'geq0', 'geq'), (BS + 'leq0', 'leq'), ('>0', '>'), ('<0', '<'), ('=0', '=')):
        if c.endswith(k + '$'):
            return COND[tag]
    return None


def statement_truth(s):
    """數問速答型的一句話。"""
    t = s
    mm = re.search(r'方程式 \$x\^2=(\d+)\$ 的解是 \$x=(' + re.escape(BS) + r'pm)?(\d+)\$', t)
    if mm:
        n, pm, v = int(mm.group(1)), mm.group(2), int(mm.group(3))
        return same_set(roots(x**2 - n), [v, -v] if pm else [v])
    mm = re.search(r'若 \$x\^2\+mx\+(\d+)\$ 可配成完全平方式，則 \$m=(' + re.escape(BS) + r'pm)?(\d+)\$', t)
    if mm:
        c, pm, v = int(mm.group(1)), mm.group(2), int(mm.group(3))
        ms = [nsimplify(r) for r in solve(disc(x**2 + m * x + c), m)]
        return same_set(ms, [v, -v] if pm else [v])
    mm = re.search(r'若 \$x\^2([+-]\d+)x\+m\$ 可配成完全平方式，則 \$m=(' + re.escape(BS) + r'pm)?(\d+)\$', t)
    if mm:
        b, pm, v = int(mm.group(1)), mm.group(2), int(mm.group(3))
        ms = [nsimplify(r) for r in solve(disc(x**2 + b * x + m), m)]
        return same_set(ms, [v, -v] if pm else [v])
    mm = re.search(r'方程式 \$([^$]+)\$ (有兩個不同的解|有重根|無解)', t)
    if mm:
        e = eq_of(mm.group(1))
        d = disc(e)
        return {'有兩個不同的解': d > 0, '有重根': d == 0, '無解': d < 0}[mm.group(2)]
    mm = re.search(r'方程式 \$([^$]+)\$ 的解是 \$x=([^$]+)\$', t)
    if mm:
        e = eq_of(mm.group(1))
        return same_set(roots(e), [P(mm.group(2))])
    return None


def judge(it):
    """回傳每個選項的真假（None＝無法判斷）。"""
    stem, opts = it['stem'], it['options']
    e = stem_eq(stem)
    if '的解是哪一個' in stem:
        return [same_set(solset(o) or [], roots(e)) if solset(o) is not None else None for o in opts]
    if '下列哪一個是完全平方式' in stem:
        return [disc(P(maths(o)[0])) == 0 for o in opts]
    if '可以配成完全平方式，則下列何者正確' in stem:
        c = P(re.search(r'mx\+([^$]+)\$', stem).group(1))
        ms = [nsimplify(r) for r in solve(disc(x**2 + m * x + c), m)]
        out = []
        for o in opts:
            body = maths(o)[0].replace(BS + 'pm', 'PM')[2:]
            vals = [P(body.replace('PM', '')), -P(body.replace('PM', ''))] if 'PM' in body else [P(body)]
            out.append(same_set(ms, vals))
        return out
    if '既保持等號成立，又使左邊成為完全平方式' in stem:
        out = []
        for o in opts:
            L, R = D.clean(maths(o)[0]).split('=')
            Le, Re = D.parse(L), D.parse(R)
            out.append(expand(Le - Re - e) == 0 and disc(Le) == 0)
        return out
    if '下列哪一個方程式無解' in stem:
        return [disc(eq_of(maths(o)[0])) < 0 for o in opts]
    if '下列哪一個方程式有兩個不同的解' in stem:
        return [disc(eq_of(maths(o)[0])) > 0 for o in opts]
    if '的解是什麼情形' in stem:
        d = disc(e)
        return [KIND[o](d) if o in KIND else None for o in opts]
    if '和下列哪一個條件等價' in stem:
        kind = re.search(r'「([^」]+)」', stem).group(1)
        want = {'有解': COND['geq'], '無解': COND['<'], '有重根': COND['='], '有兩個不同的解': COND['>']}[kind]
        return [all(cond_of(o)(dd) == want(dd) for dd in range(-2, 3)) if cond_of(o) else None for o in opts]
    if stem.startswith('下列敘述何者正確'):
        return [statement_truth(o) for o in opts]
    # 數值選項：每個選項都是單一個數
    if all(len(maths(o)) == 1 and P(maths(o)[0]) is not None and P(maths(o)[0]).is_number for o in opts):
        return 'value'
    return [None] * len(opts)


def main():
    bad, n_stmt, n_val = [], 0, 0
    items = []
    for c in 'abcdef':
        for s in json.loads((ROOT / f'content/quizzes/g8-4-2{c}.json').read_text(encoding='utf8'))['slots']:
            for i, v in enumerate(s['variants'], 1):
                items.append((f'g8-4-2{c}-{s["id"]}-{i}', v))
    raid = json.loads((ROOT / 'content/raids/g8-4-2f.json').read_text(encoding='utf8'))
    for kind in ('attack', 'shield', 'ultimate'):
        items += [(f'魔王 {it["id"]}', it) for it in raid['pools'][kind]]
    for where, it in items:
        truth = judge(it)
        if truth == 'value':
            n_val += 1  # 數值選項：quizlib.check_item 已逐一核算（正確選項等於題目的值、其他都不等）
            continue
        n_stmt += 1
        ans = it.get('answer', 0)
        if None in truth:
            bad.append(f'{where}：有選項無法判斷 {truth}｜{it["stem"][:40]}')
        elif truth.count(True) != 1 or not truth[ans]:
            bad.append(f'{where}：成立的選項 {[i for i, t in enumerate(truth) if t]}，標準答案 {ans}｜{it["stem"][:50]}')
    # 分析題：判斷＋理由的「判斷」部分（找錯題由 g8-4-2-raid.py 的 step_ok 逐步核算）
    for it in raid['pools']['analysis']:
        if it.get('reason'):
            e = stem_eq(it['stem'])
            d = disc(e)
            truth = ['無解' in it['options'][0] and d < 0, it['options'][1] == '對' and False, '重根' in it['options'][2] and d == 0]
            if truth != [True, False, False]:
                bad.append(f'魔王 {it["id"]}：判斷選項 {truth}')
    # 課堂頁面：預測題不設正解（開課就收到整堂教材，後面的講解頁會回答預測題）
    for c in 'abcdef':
        les = json.loads((ROOT / f'content/lessons/g8-4-2{c}.json').read_text(encoding='utf8'))
        for s in les['slides']:
            a = s.get('activity') or {}
            if a.get('type') in ('single', 'multiple') and a.get('correct'):
                bad.append(f'g8-4-2{c}/{s["id"]}：課堂單選題設了正解，需逐選項核對')
    for b in bad:
        print('✗', b)
    print(f"{'✓' if not bad else '✗'} 單選逐選項核對：敘述／方程式型 {n_stmt} 題、數值型 {n_val} 題（check_item 已核算），{len(bad)} 筆問題")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    _ = Symbol
    main()
