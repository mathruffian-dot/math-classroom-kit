r"""2-1 單選題逐選項核對（只讀檔）：從輸出的 JSON 文字重新解析題幹與選項，每個選項都用 SymPy 判斷真假，
確認恰有一個為真、而且是標準答案（和產生器的核算互相獨立）。

用法：python -X utf8 scripts/quiz-src/g8-2-1-singlecheck.py
對象：content/quizzes/g8-2-1a..f.json（180 題）、content/raids/g8-2-1f.json 的 attack／shield／ultimate（新增題含在內）、
課堂頁面有正解的單選／複選（比大小、完全平方數、判別平方根、重點回顧敘述）；預測、暖身「哪一個不一樣」不設正解，只確認沒有 correct。
分析題（找錯、判斷＋理由）由 g8-2-1-raid.py 逐步驟用 SymPy 判斷（check_analysis），這裡只確認選項結構。
判斷方式依題幹分類（看不懂的題型會列出來，不算通過）：
- 「…等於多少」「求值」類：題幹的式子算出值，選項的值相等才為真；
- 面積↔邊長、a²＝n、正／負平方根、由平方根求 a 或 x、整數部分、計算機、四捨五入：由題幹的數重算答案；
- 「介於…之間」：選項的兩端把題目的數夾住才為真；比大小：選項的不等式成立才為真；
- 「的平方根是下列哪一個」：選項表示的集合（±）要等於全部平方根；「是…的平方根」：選項平方後等於該數；
- 敘述題：每一句拆成「A＝B」「X 的平方根是 Y」「X 是 Y 的平方根」「X 的負平方根是 Y」「X 只有一個平方根」「X 的平方根只有 Y」逐句判斷。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import Rational, floor, nsimplify, simplify, solve, sqrt, Symbol, factorint

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g821tex', HERE / 'g8-2-1-tex.py')
X = importlib.util.module_from_spec(_s)
_s.loader.exec_module(X)
R = Rational
x = Symbol('x')
V, same, maths = X.value, X.same, X.maths


def round1(v):
    q = floor(v * 10)
    return R(int(q) + (1 if v * 10 - q >= R(1, 2) else 0), 10)


def ov(o):
    """選項的值：整個選項是一個數學式。"""
    m = maths(o)
    return V(m[0]) if len(m) == 1 and o.strip().startswith('$') and o.strip().endswith('$') else None


def eq_val(o, want):
    v = ov(o)
    if v is None or isinstance(v, tuple):
        return False
    return same(v, want)


def as_set(o):
    v = ov(o)
    if v is None:
        return None
    return {nsimplify(z) for z in (v if isinstance(v, tuple) else (v,))}


def between_truth(o, v):
    nums = [V(z) for z in maths(o)]
    if len(nums) == 2 and '之間' in o:
        return bool(nums[0] < v < nums[1])
    m = re.match(r'\$(-?[\d.]+)<a<(-?[\d.]+)\$', o)
    if m:
        return bool(V(m.group(1)) < v < V(m.group(2)))
    return None


def ineq_truth(o):
    m = maths(o)
    if len(m) != 1:
        return False if '無法' in o else None
    t = m[0]
    for op, f in (('>', lambda a, b: a > b), ('<', lambda a, b: a < b), ('=', lambda a, b: same(a, b))):
        if op in t:
            a, b = t.split(op, 1)
            va, vb = V(a), V(b)
            if va is None or vb is None:
                return None
            return bool(f(va, vb))
    return None


def roots_of(v):
    r = sqrt(v)
    return {nsimplify(r), nsimplify(-r)} if v != 0 else {0}


def stmt_truth(o):
    """敘述題的一句。"""
    t = o.replace(' ', '')
    m = re.fullmatch(r'\$([^$]+)\$只有一個平方根', t)
    if m:
        return len(roots_of(V(m.group(1)))) == 1
    m = re.fullmatch(r'\$([^$]+)\$的平方根只有\$([^$]+)\$', t)
    if m:
        return roots_of(V(m.group(1))) == {nsimplify(V(m.group(2)))}
    m = re.fullmatch(r'\$([^$]+)\$的(正|負)?平方根(?:是|為)\$([^$]+)\$(?:和\$([^$]+)\$)?', t)
    if m:
        a = V(m.group(1))
        rs = roots_of(a)
        if m.group(2) == '正':
            rs = {max(rs)}
        elif m.group(2) == '負':
            rs = {min(rs)}
        claim = V(m.group(3))
        cs = set(claim) if isinstance(claim, tuple) else {claim}
        if m.group(4):
            cs.add(V(m.group(4)))
        return {nsimplify(z) for z in cs} == rs
    m = re.fullmatch(r'\$([^$]+)\$是\$([^$]+)\$的平方根', t)
    if m:
        return same(V(m.group(1)) ** 2, V(m.group(2)))
    m = re.fullmatch(r'\$([^$]+)=([^$]+)\$', t)
    if m:
        a, b = V(m.group(1)), V(m.group(2))
        if isinstance(b, tuple):  # √100＝±10：等號右邊是兩個數，左邊只有一個 → 不成立
            return False
        return same(a, b)
    return None


def judge(stem, opts):
    """回傳每個選項的真假（list）；看不懂回傳 None。"""
    s = stem.replace(' ', '')
    mm = maths(stem)
    # 若 a 是 s 的正平方根，下列關係式
    m = re.search(r'若\$a\$是\$([^$]+)\$的正平方根，則下列關係式', s)
    if m:
        v = sqrt(V(m.group(1)))
        return [between_truth(o, v) for o in opts]
    # √N 四捨五入 … 是 r：N 可能是
    m = re.search(r'若\$\\sqrt\{N\}\$四捨五入到小數點後第一位是\$([\d.]+)\$', s)
    if m:
        r = V(m.group(1))
        return [round1(sqrt(V(o.strip('$').split('=')[1]))) == r for o in opts]
    # 介於…之間
    if '介於' in s and ('之間' in s):
        v = V(mm[0]) if mm else None
        m2 = re.search(r'\$\\sqrt\{(\d+)\}\$(?:的值)?介於', s)
        if m2:
            v = sqrt(int(m2.group(1)))
        return [between_truth(o, v) for o in opts]
    # 比較 A 和 B 的大小 / 下列關於 √n 的敘述
    if '比較' in s and '大小' in s or '下列關於' in s:
        return [ineq_truth(o) for o in opts]
    if '下列敘述何者正確' in s:
        return [stmt_truth(o) for o in opts]
    if '完全平方數' in s:
        def sq(o):
            v = ov(o)
            return v is not None and v.is_Integer and v >= 0 and int(sqrt(v)) ** 2 == v
        tr = [sq(o) for o in opts]
        return [not z for z in tr] if '不是' in s else tr
    # 平方根是下列哪一個（集合）
    m = re.search(r'的平方根是下列哪一個', s)
    if m:
        if s.startswith('若'):  # 兩步驟：若 r 是 x+q1 的正平方根，則 x+q2 的平方根
            m2 = re.search(r'若\$(\d+)\$是\$x([-+]\d+)\$的正平方根，則\$x([-+]\d+)\$', s)
            r, q1, q2 = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
            target = r * r - q1 + q2
        else:
            target = V(mm[0])
        want = roots_of(target)
        return [as_set(o) == want for o in opts]
    m = re.search(r'下列哪一個是\$([^$]+)\$的平方根', s)
    if m:
        n = V(m.group(1))
        return [same(ov(o) ** 2, n) if ov(o) is not None and not isinstance(ov(o), tuple) else False for o in opts]
    # 最接近
    m = re.search(r'最接近\$\\sqrt\{(\d+)\}\$', s) or re.search(r'最接近\$(\d+)\$的正平方根', s)
    if m:
        v = sqrt(int(m.group(1)))
        d = [abs(ov(o) - v) for o in opts]
        best = min(d)
        return [z == best and sum(1 for w in d if w == best) == 1 for z in d]
    # 等於下列哪一個（c q4：分組寫成平方）
    if '等於下列哪一個' in s:
        want = V(mm[0])
        return [eq_val(o, want) for o in opts]
    # ───── 數值題：算出題目要的數 want，選項的值相等才為真 ─────
    want = None
    if re.search(r'^\$[^$]+\$等於多少', s):
        want = V(mm[0])
    elif re.search(r'面積為\$[^$]+\$平方公分的正方形，邊長', s):
        want = sqrt(V(mm[0]))
    elif re.search(r'邊長為\$[^$]+\$公分的正方形，面積', s):
        want = V(mm[0]) ** 2
    elif '的面積分別是' in s:
        want = sqrt(V(mm[0]) + V(mm[1]))
    elif re.search(r'若\$a>0\$，且\$a\^2=', s):
        want = sqrt(V(mm[1].split('=')[1]))
    elif re.search(r'面積是\$\d+\$平方(公分|公尺)，它的邊長', s):
        want = sqrt(V(mm[0]))
    elif re.search(r'若\$\\sqrt\{(\d+)\^a\\times(\d+)\^2\}=(\d+)\$', s):
        g = re.search(r'若\$\\sqrt\{(\d+)\^a\\times(\d+)\^2\}=(\d+)\$', s)
        p, q, r = map(int, g.groups())
        a = Symbol('a')
        sol = [z for z in solve(p ** a * q ** 2 - r ** 2, a) if z.is_real]
        want = sol[0]
    elif '四捨五入到小數點後第一位' in s and ('已知' in s or '計算機' in s):
        n = re.search(r'\\sqrt\{(\d+)\}', s)
        want = round1(sqrt(int(n.group(1))))
    elif re.search(r'用計算機算\$\\sqrt\{(\d+)\}\$，螢幕顯示', s):
        want = sqrt(int(re.search(r'\\sqrt\{(\d+)\}', s).group(1)))
    elif '的整數部分' in s:
        want = floor(sqrt(int(re.search(r'\\sqrt\{(\d+)\}', s).group(1))))
    elif re.search(r'的負平方根是多少', s):
        want = -sqrt(V(mm[0]))
    elif re.search(r'的正平方根是多少', s):
        want = sqrt(V(mm[0]))
    elif '兩個平方根，大的減去小的' in s:
        want = 2 * sqrt(V(mm[0]))
    elif re.search(r'是\$a\$的(正|負)平方根，則\$a\$', s):
        want = V(mm[0]) ** 2
    elif re.search(r'的(正|負)?平方根，則\$x\$是多少', s):
        root = V(mm[0])
        r0 = root[0] if isinstance(root, tuple) else root
        lin = X.to_py(mm[1])
        from sympy import sympify
        want = solve(sympify(lin) - r0 ** 2, x)[0]
    if want is None:
        return None
    return [eq_val(o, want) for o in opts]


def main():
    bad, unknown, n = [], [], 0
    for lid in [f'g8-2-1{c}' for c in 'abcdef']:
        q = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        for s in q['slots']:
            for k, v in enumerate(s['variants'], 1):
                n += 1
                tr = judge(v['stem'], v['options'])
                where = f"{lid}-{s['id']}-{k}（{s['topic']}）"
                if tr is None or None in tr:
                    unknown.append(f'{where}：{v["stem"][:40]} {tr}')
                elif tr != [i == v['answer'] for i in range(4)]:
                    bad.append(f'{where}：真假 {tr}，標準答案第 {v["answer"] + 1} 個')
    raid = json.loads((ROOT / 'content/raids/g8-2-1f.json').read_text(encoding='utf8'))
    for kind in ('attack', 'shield', 'ultimate'):
        for it in raid['pools'][kind]:
            n += 1
            tr = judge(it['stem'], it['options'])
            if tr is None or None in tr:
                unknown.append(f"魔王戰 {it['id']}：{it['stem'][:40]} {tr}")
            elif tr != [i == it['answer'] for i in range(len(it['options']))]:
                bad.append(f"魔王戰 {it['id']}：真假 {tr}")
    for it in raid['pools']['analysis']:
        if it['answer'] != 0 or len(set(it['options'])) != len(it['options']) or (it.get('reason') and it['reason']['answer'] != 0):
            bad.append(f"魔王戰分析題 {it['id']}：結構不對")
    # 課堂頁面
    for lid in [f'g8-2-1{c}' for c in 'abcdef']:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = json.loads((ROOT / f'content/warmups/{lid}.json').read_text(encoding='utf8'))['slides']
        for sl in w + les['slides']:
            a = sl.get('activity') or {}
            if a.get('type') not in ('single', 'multiple'):
                continue
            if sl.get('phase') in ('預測', '暖身'):
                if a.get('correct'):
                    bad.append(f'{lid} {sl["id"]}：預測／暖身不應設正解')
                continue
            n += 1
            opts = a['options']
            if sl['id'].endswith('compare-practice'):
                # (1) √13 □ √16 (2) √(5/4) □ √(6/5)：選項是兩格的 ＞／＜ 組合
                rel = ['<' if 13 < 16 else '>', '>' if R(5, 4) > R(6, 5) else '<']
                tr = [re.findall(r'[＞＜]', o) == [{'<': '＜', '>': '＞'}[z] for z in rel] for o in opts]
            elif sl['id'] == 'e-judge':
                truth = [15 ** 2 == 225, (-15) ** 2 == 225]
                tr = [[z == '是' for z in re.findall(r'\(\d\) (是|不是)', o)] == truth for o in opts]
            elif sl['id'] == 'f-review':
                tr = [stmt_truth(o) if stmt_truth(o) is not None else None for o in opts]
                if tr[2] is None:  # 1 9/16 的平方根為 1 3/4 和 −1 3/4
                    tr[2] = roots_of(1 + R(9, 16)) == {1 + R(3, 4), -(1 + R(3, 4))}
                if tr[4] is None:
                    tr[4] = min(roots_of(sqrt(16))) == -4
            else:
                tr = judge(a['prompt'], opts)
            if tr is None or None in tr:
                unknown.append(f'{lid} {sl["id"]}：{a["prompt"][:40]} {tr}')
            elif [i for i, z in enumerate(tr) if z] != sorted(a.get('correct', [])):
                bad.append(f'{lid} {sl["id"]}：真假 {tr}，標準答案 {a.get("correct")}')
    for u in unknown:
        print('？', u)
    for b in bad:
        print('✗', b)
    print(f"{'✓' if not bad and not unknown else '✗'} 單選逐選項核對：{n} 題，{len(bad)} 題不符、{len(unknown)} 題無法自動判斷")
    sys.exit(1 if bad or unknown else 0)


if __name__ == '__main__':
    main()
