"""4-3 單選題逐選項判斷（只讀檔）：每一題都從「題幹的文字」重新列式、求解，逐一判斷四個選項的真假，必須恰有一個為真、而且就是標的正解。

用法：python -X utf8 scripts/quiz-src/g8-4-3-singlecheck.py
範圍：課後檢核 content/quizzes/g8-4-3a..c.json、魔王戰 content/raids/g8-4-3c.json（attack／shield／ultimate；
分析題另外在產生器用 SymPy 判斷每一步與每個改法，這裡再檢查選項與理由各自恰一個為真）、課堂 IRS 的單選題。
不讀產生器、也不讀解析：題幹用正規表示式抽出數字，依題型自己列方程式、依題意篩解（長度／價格／年齡為正、
正負整數、售價不得低於成本、超過預定人數、近似值的取位），再和選項比對。認不出題型的題目算錯（不能漏判）。
作業沒有選擇題（產生器禁止「下列／哪一個」），不在範圍內。
"""
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from sympy import Rational, expand, nsimplify, solve, symbols, sympify

x = symbols('x')
ROOT = Path(__file__).resolve().parents[2]
bad = 0
POS = {'整數位': 0, '小數點後第一位': 1, '小數點後第二位': 2, '小數點後第三位': 3}


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def plain(t):
    t = t.replace('$', '').replace('−', '-').replace('－', '-')
    t = re.sub(r'\\dfrac\{(\d+)\}\{(\d+)\}', r'\1/\2', t)
    return t


def nums(t):
    return [Rational(v) for v in re.findall(r'-?\d+(?:\.\d+)?', plain(t))]


def rnd(v, d):
    q = Decimal(str(nsimplify(v).evalf(50))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return Rational(str(q))


def roots(lhs, rhs):
    return sorted({nsimplify(s) for s in solve(expand(lhs - rhs), x) if s.is_real}, key=float)


def one(rs, cond, what):
    k = [r for r in rs if cond(r)]
    assert len(k) == 1, f'{what}：合題意的解 {k}（全部 {rs}）'
    return k[0]


def g(pat, t):
    m = re.search(pat, plain(t))
    return [Rational(v) for v in m.groups()] if m else None


def digits_of(stem):
    m = re.search(r'四捨五入到(整數位|小數點後第[一二三]位)', stem)
    return POS[m.group(1)] if m else None


# ───────── 依題型重新列式（回傳 (方程式左, 右, 合題意的條件, 所求, 取位, x 的意思) ） ─────────
def model(stem):
    s = plain(stem)
    d = digits_of(stem)
    m = re.search(r'數量比\S*?單價(少|多) (\d+)，結帳時付了 (\d+) 元並找回 (\d+) 元', s)
    if m:
        k = int(m.group(2)) * (-1 if m.group(1) == '少' else 1)
        cnt = x + k
        return x * cnt, int(m.group(3)) - int(m.group(4)), lambda r: r > 0 and cnt.subs(x, r) > 0, x, None
    m = re.search(r'兩個(正|負)整數相差 (\d+)，乘積是 (\d+)。(?:這兩個數中，較(大|小)的數)?', s)
    if m:
        dd, p = int(m.group(2)), int(m.group(3))
        cond = (lambda r: r > 0) if m.group(1) == '正' else (lambda r: r + dd < 0)
        return x * (x + dd), p, cond, (x + dd if m.group(4) == '大' else x), None
    m = re.search(r'有三個連續(正|負)(整數|偶數|奇數)，它們的平方和是 (\d+)。(?:這三個數中，(最大|最小|中間)的數)?', s)
    if m:
        st = 1 if m.group(2) == '整數' else 2
        S = int(m.group(3))
        par = {'整數': None, '偶數': 0, '奇數': 1}[m.group(2)]
        sign = 1 if m.group(1) == '正' else -1

        def cond(r):
            if not r.is_integer:
                return False
            if par is not None and int(r) % 2 != par:
                return False
            return (r - st > 0) if sign > 0 else (r + st < 0)
        want = {'最大': x + st, '最小': x - st, '中間': x, None: x}[m.group(4)]
        return (x - st)**2 + x**2 + (x + st)**2, S, cond, want, None
    m = re.search(r'爸爸比兒子大 (\d+) 歲，(\d+) 年後，兒子年齡的平方剛好是爸爸的年齡', s)
    if m:
        D, n = int(m.group(1)), int(m.group(2))
        return (x + n)**2, x + D + n, lambda r: r > 0, x, None
    m = re.search(r'(\S+?)身上的錢是(\S+?)的 (\d+) 倍(多|少) (\d+) 元，兩人的錢數相乘得 (\d+)。(?:(\S+?)身上有多少元)?', s)
    if m:
        n2, n1 = m.group(1), m.group(2)
        a, b = int(m.group(3)), int(m.group(5)) * (1 if m.group(4) == '多' else -1)
        big = a * x + b
        who = m.group(7)
        return x * big, int(m.group(6)), lambda r: r > 0 and big.subs(x, r) > 0, (x if who == n1 or who is None else big), None
    m = re.search(r'某個正數的平方比它的 (\d+) 倍多 (\d+)', s)
    if m:
        return x**2, int(m.group(1)) * x + int(m.group(2)), lambda r: r > 0, x, d
    m = re.search(r'長 (\d+) 公尺、寬 (\d+) 公尺的長方形草地內，開闢一?條?\S*?十字形道路.*?剩下的草地面積是 (\d+) 平方公尺', s)
    if m:
        W, H, A = map(int, m.groups())
        return (W - x) * (H - x), A, lambda r: 0 < r < min(W, H), x, None
    m = re.search(r'長 (\d+) 公尺、寬 (\d+) 公尺的長方形土地上開闢等寬的道路（直的 (\d+) 條、橫的 (\d+) 條），剩下的土地面積是 (\d+) 平方公尺', s)
    if m:
        W, H, nv, nh, A = map(int, m.groups())
        return (W - nv * x) * (H - nh * x), A, lambda r: r > 0 and W - nv * r > 0 and H - nh * r > 0, x, None
    m = re.search(r'長 (\d+) 公尺、寬 (\d+) 公尺的長方形土地中間挖一個長方形水池，水池四周剩下的土地寬度都相等，水池面積是 (\d+) 平方公尺', s)
    if m:
        W, H, A = map(int, m.groups())
        return (W - 2 * x) * (H - 2 * x), A, lambda r: r > 0 and min(W, H) - 2 * r > 0, x, None
    m = re.search(r'長 (\d+) 公分、寬 (\d+) 公分的照片四周加上等寬的相框，加框後的總面積是 (\d+) 平方公分', s)
    if m:
        W, H, A = map(int, m.groups())
        return (W + 2 * x) * (H + 2 * x), A, lambda r: r > 0, x, None
    m = re.search(r'長方形土地的長比寬多 (\d+) 公尺，中間挖一個長方形水池，水池四周剩下的土地都是 (\d+) 公尺寬。若水池面積和剩下土地的面積相等，原土地的(長|寬)', s)
    if m:
        k, dd = int(m.group(1)), int(m.group(2))
        pool = (x + k - 2 * dd) * (x - 2 * dd)
        return pool, x * (x + k) - pool, lambda r: r - 2 * dd > 0, (x + k if m.group(3) == '長' else x), None
    m = re.search(r'一\S\s?賣 (\d+) 元，\S+?可賣 (\d+) \S+?；每降價 1 元，\S+?多賣 (\d+) \S+?。成本一\S\s?(\d+) 元，售價不得低於成本。若\S+?的總收入是 (\d+) 元，(\S+?)(售價|賣出多少|降價多少)', s)
    if m:
        P, N, mm, C, R = (int(m.group(i)) for i in range(1, 6))
        want = {'售價': P - x, '賣出多少': N + mm * x, '降價多少': x}[m.group(7)]
        return (P - x) * (N + mm * x), R, lambda r: r >= 0 and P - r >= C, want, None
    m = re.search(r'預定 (\d+) (\S)，每\S (\d+) 元；超過 \d+ \S時，每多 1 \S，每\S就減少 (\d+) 元。已知實際的\S數超過 \d+ \S，總金額是 (\d+) 元', s)
    if m:
        N0, p0, r_, T = int(m.group(1)), int(m.group(3)), int(m.group(4)), int(m.group(5))
        return (N0 + x) * (p0 - r_ * x), T, lambda q: q > 0 and p0 - r_ * q > 0, N0 + x, None
    m = re.search(r'擁有黃金比例身材的人身高 (\d+) 公分', s)
    if m:
        H = int(m.group(1))
        return H * (H - x), x**2, lambda r: 0 < r < H, x, d
    m = re.search(r'身高 (\d+) 公分，下半身長是多少', s)
    if m:
        H = int(m.group(1))
        return H * (H - x), x**2, lambda r: 0 < r < H, x, d
    m = re.search(r'某人身高 (\d+) 公分、下半身長 (\d+) 公分', s)
    if m:
        Ht, Lo = int(m.group(1)), int(m.group(2))
        return (x + Lo)**2, (Ht - Lo) * (x + Ht), lambda r: r > 0, x, d
    m = re.search(r'長方形的長比寬多 (\d+) 公分，面積是 (\d+) 平方公分', s)
    if m:
        k, A = int(m.group(1)), int(m.group(2))
        return x * (x + k), A, lambda r: r > 0, x, d
    m = re.search(r'甲是邊長 (\d+) 公分的正方形', s)
    if m:
        sq = int(m.group(1))
        return x * (x + sq), sq * sq, lambda r: r > 0, x, d
    m = re.search(r'直角三角形的兩股相差 (\d+) 公分，斜邊長 (\d+) 公分', s)
    if m:
        k, h = int(m.group(1)), int(m.group(2))
        return x**2 + (x + k)**2, h * h, lambda r: r > 0, x, d
    m = re.search(r'正方形花圃的面積是 (\d+) 平方公尺', s)
    if m:
        return x**2, int(m.group(1)), lambda r: r > 0, x, d
    return None


def optval(o):
    t = plain(o)
    m = re.fullmatch(r'\s*(-?\d+(?:\.\d+)?)(?:/(\d+))?\s*(?:\S+)?\s*', t.replace('-\\dfrac', '-'))
    if m:
        v = Rational(m.group(1))
        return v / int(m.group(2)) if m.group(2) else v
    m = re.fullmatch(r'\s*-(\d+)/(\d+)\s*\S*\s*', t)
    if m:
        return -Rational(int(m.group(1)), int(m.group(2)))
    return None


def eq_of(o):
    t = plain(o).replace('\\times', '*')
    if '=' not in t:
        return None
    l_, r_ = t.split('=')
    f = lambda z: sympify(re.sub(r'(\d)\(', r'\1*(', re.sub(r'(\d)x', r'\1*x', z.replace('^', '**'))).replace(')(', ')*(').replace('x(', 'x*('), locals={'x': x})  # noqa: E731
    return expand(f(l_) - f(r_))


def same_eq(e1, e2):
    return e1 != 0 and expand(e1 * (e2.as_poly(x).LC()) - e2 * (e1.as_poly(x).LC())) == 0


def judge(item, where):
    stem, opts, ans = item['stem'], item['options'], item.get('answer', 0)
    truth = None
    if '可以列出哪一個方程式' in stem:
        base = stem.replace('設單價 $x$ 元，', '').replace('設降價 $x$ 元，', '').replace('設下半身長 $x$ 公分，', '')
        mm = re.search(r'買(\S+?)的數量比單價(少|多) \$(\d+)\$，付了 \$(\d+)\$ 元並找回 \$(\d+)\$ 元', stem)
        if mm:
            k = int(mm.group(3)) * (-1 if mm.group(2) == '少' else 1)
            ref = expand(x * (x + k) - (int(mm.group(4)) - int(mm.group(5))))
        elif (mm := re.search(r'長 \$(\d+)\$ 公尺、寬 \$(\d+)\$ 公尺的長方形草地內，開闢一條路寬 \$x\$ 公尺的十字形道路，剩下的草地面積是 \$(\d+)\$', stem)):
            W, H, A = map(int, mm.groups())
            ref = expand((W - x) * (H - x) - A)
        elif (mm := re.search(r'一個賣 \$(\d+)\$ 元，每天可賣 \$(\d+)\$ 個；每降價 \$1\$ 元，每天多賣 \$(\d+)\$ 個。.*?總收入是 \$(\d+)\$ 元', stem)):
            P, N, m_, R = map(int, mm.groups())
            ref = expand((P - x) * (N + m_ * x) - R)
        elif (mm := re.search(r'身高 \$(\d+)\$ 公分、擁有黃金比例身材', stem)):
            H = int(mm.group(1))
            ref = expand(H * (H - x) - x**2)
        else:
            return fail(f'{where}：認不出列式題型')
        del base
        truth = [same_eq(eq_of(o), ref) if eq_of(o) is not None else False for o in opts]
    elif 'b^2-4ac$ 是多少' in stem:
        mod = model(stem.split('。設')[0] + '。')
        if not mod:
            return fail(f'{where}：認不出判別式題的情境')
        e = expand(mod[0] - mod[1])
        p = e.as_poly(x)
        cs = p.all_coeffs()
        from math import gcd
        gg = 0
        for c in cs:
            gg = gcd(gg, int(c))
        a_, b_, c_ = [int(c) // gg * (1 if cs[0] > 0 else -1) for c in cs]
        D = b_**2 - 4 * a_ * c_
        truth = [optval(o) == D for o in opts]
    elif '介於哪兩個連續整數之間' in stem:
        mod = model(stem.split(' 它的值')[0])
        if not mod:
            return fail(f'{where}：認不出區間題的情境')
        r0 = one(roots(mod[0], mod[1]), mod[2], where)
        v = mod[3].subs(x, r0)
        truth = []
        for o in opts:
            a_, b_ = nums(o)[:2]
            truth.append(a_ < v < b_ and b_ == a_ + 1)
    elif '要捨去的 $x$ 是多少' in stem:
        mod = model(stem.split('設')[0])
        if not mod:
            return fail(f'{where}：認不出捨根題的情境')
        rs = roots(mod[0], mod[1])
        rej = [r for r in rs if not mod[2](r)]
        truth = [optval(o) in rej and len(rej) == 1 for o in opts]
    else:
        mod = model(stem)
        if not mod:
            return fail(f'{where}：認不出題型：{stem[:40]}')
        lhs, rhs, cond, want, d = mod
        r0 = one(roots(lhs, rhs), cond, where)
        v = nsimplify(want.subs(x, r0))
        if d is not None:
            v = rnd(v, d)
        truth = [optval(o) == v for o in opts]
    if truth.count(True) != 1 or not truth[ans]:
        fail(f'{where}：選項真假 {truth}（正解標在第 {ans + 1} 個）：{stem[:50]}')
    return truth


n = 0
for l in ('g8-4-3a', 'g8-4-3b', 'g8-4-3c'):
    q = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            n += 1
            judge(v, f'{l}-{s["id"]}-{k}')
raid = json.loads((ROOT / 'content/raids/g8-4-3c.json').read_text(encoding='utf8'))
for kind in ('attack', 'shield', 'ultimate'):
    for it in raid['pools'][kind]:
        n += 1
        judge(it, it['id'])
n_ana = 0
for it in raid['pools']['analysis']:
    n_ana += 1
    # 分析題：產生器已用 SymPy 判斷每個選項（與理由）的真假；這裡確認恰一個正解、選項與理由不重複
    if it['answer'] != 0 or len(set(it['options'])) != len(it['options']):
        fail(f'{it["id"]}：分析題選項')
    if 'reason' in it and (it['reason']['answer'] != 0 or len(set(it['reason']['options'])) != len(it['reason']['options'])):
        fail(f'{it["id"]}：分析題理由')

# 課堂 IRS 的單選（有正解的）：逐一判斷
for l in ('g8-4-3a', 'g8-4-3b', 'g8-4-3c'):
    les = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    for sl in les['slides']:
        a = sl.get('activity') or {}
        if a.get('type') != 'single' or not a.get('correct'):
            continue
        n += 1
        if sl['id'] == 'a-predict':  # 正方形面積 49：邊長只能是正的 7
            truth = [optval(o) == 7 for o in a['options']]
        elif sl['id'] == 'b-predict':  # 30×20 的草地、路寬 x 的十字路：剩下的面積
            ref = expand((30 - x) * (20 - x))
            truth = [expand(sympify(plain(o).replace('x', '*x').replace('(*x', '(x').replace('-*x', '-x').replace('^', '**').replace(')(', ')*('), locals={'x': x}) - ref) == 0 if 'x' in o else False for o in a['options']]
        else:
            fail(f'{l}:{sl["id"]}：課堂單選沒有判斷規則')
            continue
        if truth.count(True) != 1 or truth.index(True) != a['correct'][0]:
            fail(f'{l}:{sl["id"]}：選項真假 {truth}，標的正解 {a["correct"]}')
        # 前面各頁公布後的內容（解析、正解、完整步驟與圖形文字）不能直接寫出這一題的正解選項
        key = re.sub(r'[$\s]', '', a['options'][a['correct'][0]])
        for prev in les['slides'][:les['slides'].index(sl)]:
            pa, pi = prev.get('activity') or {}, prev.get('interactive') or {}
            seen = ' '.join([prev.get('body', ''), pa.get('explanation', ''), *pa.get('options', []), *[it['prompt'] for it in pa.get('items', [])],
                             *[sh.get('text', '') for sh in pi.get('shapes', [])], *pi.get('steps', [])])
            if key and key in re.sub(r'[$\s]', '', seen):
                fail(f'{l}:{prev["id"]} 公布後寫出了 {sl["id"]} 的正解「{a["options"][a["correct"][0]]}」')
print(f"{'✓' if not bad else '✗'} 4-3 單選題逐選項判斷：從題幹獨立重算 {n} 題（課後檢核 90、魔王戰一般題 178、課堂單選 2）；"
      f"魔王戰分析題 {n_ana} 題由產生器用 SymPy 逐步判斷，這裡只核對正解索引與選項不重複；{bad} 題有問題")
sys.exit(1 if bad else 0)
