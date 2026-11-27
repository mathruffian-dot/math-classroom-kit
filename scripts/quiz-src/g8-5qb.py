r"""八上第 5 章：題目產生器（課後檢核、魔王戰、回家作業共用同一套出題函式）。

每個函式 f(rng, …) 回傳一個題目 Q（dict）：
  stem      題幹（課後檢核／魔王戰用；可能含「下列何者」）
  hw        手寫版題幹（回家作業用；沒有「下列何者」，要寫過程）；省略時用 stem
  figure    附圖 SVG（表或折線圖，數字和題目同一組）
  kind      'value'：數值題，ans 是 Rational，wrong 是常見錯誤的值（選項）；'choice'：敘述題，opts＝[(文字, 真假)]
  unit      數值的單位（'%'、'人'…），選項與作答都照這個單位寫
  sol       詳解（解析）
  sig       資料的「指紋」（各組次數或折線圖讀數），近重複、同卷互給答案檢查用
所有答案都由資料用 Rational 算出；選項真假也由資料算出（不手寫真假）。
"""
import importlib.util
from pathlib import Path

from sympy import Rational

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('g85lib', HERE / 'g8-5lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R = Rational
num, pct, cum, g, mid = L.num, L.pct, L.cum, L.g, L.mid


def ctx(rng, kind=None):
    """隨機情境（名稱、單位、起點、組距、計數單位）。"""
    cs = L.CONTEXTS if kind is None else [c for c in L.CONTEXTS if c[0] in kind]
    return rng.choice(cs)


def table_fig(rngs, cols, heads, title=None, hl=None):
    """統計表附圖：rngs 組距、cols＝[[格…], …]（不含組別欄）、heads 欄名。最後一列加「合計」由呼叫者決定。"""
    first = [heads[0]] + [g(a, b) for a, b in rngs]
    body = [[heads[i + 1]] + list(c) for i, c in enumerate(cols)]
    n = max(len(c) for c in [first] + body)
    first += [''] * (n - len(first))
    return L.svg_table([first] + body, title=title, hl=hl)


def V(stem, ans, wrong, sol, unit='', figure=None, hw=None, sig=None, data=None, asks=()):
    return dict(kind='value', stem=stem, ans=R(ans), wrong=[R(w) for w in wrong], sol=sol, unit=unit, figure=figure, hw=hw or stem, sig=sig, data=data,
                shows=L.take_shown() if figure else set(), asks=set(asks))


def Cq(stem, opts, sol, figure=None, hw=None, hw_ans=None, sig=None, data=None, asks=()):
    """敘述題：opts＝[(文字, 真假)]，真的必須剛好一個（排在哪裡都可以，匯出時移到第一個）。"""
    return dict(kind='choice', stem=stem, opts=opts, sol=sol, figure=figure, hw=hw, hw_ans=hw_ans, sig=sig, data=data,
                shows=L.take_shown() if figure else set(), asks=set(asks))


def show(v, unit):
    """數值的顯示：28%、18 人、47.5 公斤。"""
    s = num(v)
    if unit == '%':
        return f'{s}%'
    return f'{s} {unit}'.strip()


# ═════════ 第 1 堂：相對次数 ═════════
def rel_of_group(rng, k=5):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 50])
    cs = L.rand_counts(rng, k, n, lo=1)
    i = rng.randrange(k)
    rngs = L.ranges(lo, w, k)
    a, b = rngs[i]
    ans = pct(cs[i], n)
    fig = table_fig(rngs, [[str(c) for c in cs] + [str(n)]], [f'{name}（{u}）', f'次數（{who}）'], title=None)
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs] + ['合計'], [f'次數（{who}）'] + [str(c) for c in cs] + [str(n)]])
    return V(f'附表是某班 {n} 人的{name}次數分配表。{g(a, b)} {u}這一組的相對次數是百分之多少？', ans,
             [cs[i], pct(cs[i], n - cs[i]) if (cs[i] * 100) % (n - cs[i]) == 0 else ans + 10, 100 - ans, pct(cs[(i + 1) % k], n)],
             rf'相對次數＝$\dfrac{{{cs[i]}}}{{{n}}}\times100\%={num(ans)}\%$。',
             unit='%', figure=fig, hw=f'附表是某班 {n} 人的{name}次數分配表。求 {g(a, b)} {u}這一組的相對次數（以百分比表示）。', sig=tuple(cs))


def count_from_rel(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 40, 50, 200, 300, 400, 500])
    p = rng.choice([p for p in range(5, 60, 5) if (n * p) % 100 == 0])
    ans = R(n * p, 100)
    who_ = '某班' if n <= 50 else '某校'
    return V(f'{who_} {n} 人調查{name}，其中某一組的相對次數是 {p}%。這一組有幾人？', ans, [p, n - ans, R(n * p, 10)],
             rf'人數＝全體次數×相對次數：${n}\times{p}\%={num(ans)}$（人）。', unit='人', sig=(n, p))


def midpoint(rng):
    while True:
        name, u, lo, w, who = ctx(rng)
        k = rng.randrange(1, 5)
        a, b = lo + k * w, lo + (k + 1) * w
        if (a, b) not in L.LESSON_MIDS:
            break
    ans = mid(a, b)
    return V(f'畫{name}的相對次數分配折線圖時，{g(a, b)} {u}這一組的折點，橫坐標是多少？', ans, [a, b, b - a],
             rf'折點的橫坐標是組中點：$({a}+{b})\div2={num(ans)}$。', unit=u, sig=(a, b), asks={(f'{name}（{u}）', 'mid', a, b)})


def rel_missing(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 50])
    cs = L.rand_counts(rng, 5, n, lo=1)
    rs = [pct(c, n) for c in cs]
    i = rng.randrange(5)
    rngs = L.ranges(lo, w, 5)
    cells = [num(r) if j != i else '?' for j, r in enumerate(rs)] + ['100']
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs] + ['合計'], ['相對次數（%）'] + cells])
    others = sum(r for j, r in enumerate(rs) if j != i)
    return V(f'附表是{name}的相對次數分配表，其中一格看不清楚。「?」是多少？', rs[i], [others, cs[i], 100 - rs[i]],
             rf'各組相對次數的合計是 $100\%$：$100-({"+".join(num(r) for j, r in enumerate(rs) if j != i)})={num(rs[i])}$。',
             unit='%', figure=fig, sig=tuple(cs))


def point_of_group(rng):
    while True:  # 第 1 次複審：不問課堂公布過折點的組（例如妙麗 50～55 → (52.5, 20)）
        name, u, lo, w, who = ctx(rng)
        n = rng.choice([20, 25, 50])
        cs = L.rand_counts(rng, 5, n, lo=1)
        i = rng.randrange(1, 5)
        a, b = lo + i * w, lo + (i + 1) * w
        if (a, b) not in L.LESSON_MIDS:
            break
    r = pct(cs[i], n)
    m = mid(a, b)
    opts = [(f'({num(m)}, {num(r)})', True), (f'({num(a)}, {num(r)})', a == m), (f'({num(m)}, {cs[i]})', R(cs[i]) == r), (f'({num(b)}, {num(r)})', b == m)]
    if R(cs[i]) == r:
        opts[2] = (f'({num(m)}, {num(r / 100)})', False)
    return Cq(f'全班 {n} 人，{name} {g(a, b)} {u}這一組有 {cs[i]} 人。畫相對次數分配折線圖時（縱軸以 % 為單位），這一組要描哪一個點？', opts,
              rf'橫坐標是組中點 $({a}+{b})\div2={num(m)}$，縱坐標是相對次數 $\dfrac{{{cs[i]}}}{{{n}}}\times100\%={num(r)}\%$，所以是 $({num(m)},{num(r)})$。',
              hw=f'全班 {n} 人，{name} {g(a, b)} {u}這一組有 {cs[i]} 人。畫相對次數分配折線圖時（縱軸以 % 為單位），這一組要描的點坐標是什麼？寫出算式。',
              hw_ans=f'({num(m)}, {num(r)})', sig=(n, cs[i], a, b), asks={(f'{name}（{u}）', 'mid', a, b), (f'{name}（{u}）', '相對次數（%）', R(m), R(r))})


def rel_chart(rng, n_choices=(20, 25, 50)):
    """相對次數折線圖的資料與附圖。"""
    name, u, lo, w, who = ctx(rng)
    n = rng.choice(n_choices)
    k = rng.choice([5, 6])
    cs = L.rand_counts(rng, k, n, lo=1)
    rngs = L.ranges(lo, w, k)
    fig = L.chart_rel(f'{name}（{u}）', rngs, cs)
    return name, u, lo, w, who, n, k, cs, rngs, fig


def read_rel_sum(rng):
    name, u, lo, w, who, n, k, cs, rngs, fig = rel_chart(rng)
    j = rng.randrange(2, k - 1)
    x = rngs[j][0]
    ans = sum(pct(c, n) for c in cs[:j])
    return V(f'附圖是{name}的相對次數分配折線圖。{name}未滿 {x} {u}的占全體百分之幾？', ans, [pct(cs[j - 1], n), 100 - ans, ans + pct(cs[j], n)],
             rf'未滿 {x} {u}的是前 {j} 組：${"+".join(num(pct(c, n)) for c in cs[:j])}={num(ans)}$（%）。', unit='%', figure=fig, sig=tuple(cs))


def count_from_rel_chart(rng):
    name, u, lo, w, who, n, k, cs, rngs, fig = rel_chart(rng)
    total = rng.choice([200, 300, 400, 500, 600, 1000])
    i = rng.randrange(k)
    r = pct(cs[i], n)
    ans = total * r / 100
    a, b = rngs[i]
    return V(f'附圖是{name}的相對次數分配折線圖，共調查 {total} 人。{g(a, b)} {u}這一組有幾人？', ans, [r, total - ans, ans * 2 if ans * 2 != total else ans + 10],
             rf'讀出這一組的相對次數 ${num(r)}\%$：${total}\times{num(r)}\%={num(ans)}$（人）。', unit='人', figure=fig, sig=tuple(cs) + (total,))


def compare_classes(rng):
    """人數不同的兩班比較：選出正確的敘述。"""
    while True:
        n1, n2 = rng.sample([20, 25, 40, 50], 2)
        c1 = rng.randrange(2, n1 // 2)
        c2 = rng.randrange(2, n2 // 2)
        p1, p2 = pct(c1, n1), pct(c2, n2)
        if p1 == p2 or c1 == c2 or (c1 > c2) == (p1 > p2) or abs(p1 - p2) < 2:
            continue
        if p1.q != 1 or p2.q != 1:
            continue
        break
    big = '甲' if p1 > p2 else '乙'
    small = '乙' if big == '甲' else '甲'
    more = '甲' if c1 > c2 else '乙'
    opts = [(f'{big}班 90 分以上（含）的比率比較高', True), (f'{more}班的人數比較多，所以比率比較高', False),
            ('兩班的比率一樣', p1 == p2), (f'{small}班的比率比較高', False)]
    return Cq(f'甲班 {n1} 人中有 {c1} 人 90 分以上（含），乙班 {n2} 人中有 {c2} 人 90 分以上（含）。下列哪一個敘述正確？', opts,
              rf'甲班 $\dfrac{{{c1}}}{{{n1}}}\times100\%={num(p1)}\%$，乙班 $\dfrac{{{c2}}}{{{n2}}}\times100\%={num(p2)}\%$，{big}班比較高。兩班人數不同，要比相對次數，不能只比人數。',
              hw=f'甲班 {n1} 人中有 {c1} 人 90 分以上（含），乙班 {n2} 人中有 {c2} 人 90 分以上（含）。哪一班 90 分以上（含）的比率比較高？寫出兩班的百分比。',
              hw_ans=f'{big}班（甲 {num(p1)}%、乙 {num(p2)}%）', sig=(n1, c1, n2, c2))


REL_FACTS = [
    [('各組相對次數的合計是 100%', True), ('相對次數就是各組的人數', False), ('人數比較多的班級，各組的相對次數一定比較大', False), ('相對次數分配折線圖的折點，橫坐標是各組的左端點', False)],
    [('兩班人數不同時，用相對次數比較同一組比較公平', True), ('相對次數一定是整數', False), ('相對次數分配表的合計是全體的人數', False), ('相對次數分配折線圖的縱軸單位是「人」', False)],
    [('相對次數可以用分數、小數或百分比表示', True), ('相對次數只能寫成百分比', False), ('次數最多的一組，相對次數不一定最大', False), ('相對次數分配折線圖的折點，橫坐標是各組的右端點', False)],
]


def rel_fact(rng, which):
    return Cq('關於相對次數分配表與折線圖，下列哪一個敘述正確？', list(REL_FACTS[which]),
              '相對次數＝該組次數÷全體次數，可以寫成分數、小數或百分比，各組合計是 100%；畫折線圖時以組中點取折點，縱軸是相對次數（%）。同一份資料，次數愈多的組，相對次數也愈大。',
              sig=('fact', 'rel', which))


def two_missing(rng):
    """全體 n 人，兩組的次數看不清楚：兩組相對次數的和。"""
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([50, 200, 400])
    k = 6
    for _ in range(200):
        cs = L.rand_counts(rng, k, n, lo=2, integer_pct=False)
        i, j = sorted(rng.sample(range(k), 2))
        if ((cs[i] + cs[j]) * 100) % n == 0:
            break
    rngs = L.ranges(lo, w, k)
    cells = [str(c) if t not in (i, j) else '?' for t, c in enumerate(cs)]
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs], [f'次數（{who}）'] + cells])
    ans = pct(cs[i] + cs[j], n)
    known = n - cs[i] - cs[j]
    return V(f'某社團 {n} 人{name}的次數分配表，其中兩組的次數看不清楚（附表的「?」）。這兩組的相對次數分別是 a%、b%，a＋b 是多少？', ans, [cs[i] + cs[j], 100 - ans, pct(known, n) if pct(known, n) != ans else ans + 1],
             rf'兩組合計 ${n}-{known}={cs[i] + cs[j]}$ 人，$a+b=\dfrac{{{cs[i] + cs[j]}}}{{{n}}}\times100={num(ans)}$。', figure=fig, sig=tuple(cs))


# ═════════ 第 2 堂：累積次數 ═════════
def counts_fig(name, u, who, rngs, cs, extra=None):
    rows = [[f'{name}（{u}）'] + [g(*r) for r in rngs] + ['合計'], [f'次數（{who}）'] + [str(c) for c in cs] + [str(sum(cs))]]
    if extra:
        rows.append(extra)
    return L.svg_table(rows)


def cum_of_group(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 24, 25, 30, 32, 36, 40, 45, 50])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    i = rng.randrange(1, 4)
    cu = cum(cs)
    return V(f'附表是{name}的次數分配表。{g(*rngs[i])} {u}這一組的累積次數是多少？', cu[i], [cs[i], cu[i - 1], cu[i + 1]],
             rf'一組一組加上去：${"+".join(map(str, cs[:i + 1]))}={cu[i]}$。', unit=who, figure=counts_fig(name, u, who, rngs, cs), sig=tuple(cs))


def below_from_table(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([24, 28, 30, 32, 36, 40, 45])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    k = rng.randrange(2, 5)
    x = rngs[k][0]
    ans = sum(cs[:k])
    return V(f'附表是某班 {n} 人{name}的次數分配表。{name}未達 {x} {u}的有幾人？', ans, [ans + cs[k], n - ans, cs[k - 1]],
             rf'未達 {x} {u}是前 {k} 組：${"+".join(map(str, cs[:k]))}={ans}$（人），就是 {g(*rngs[k - 1])} 這一組的累積次數。', unit=who, figure=counts_fig(name, u, who, rngs, cs), sig=tuple(cs))


def above_from_table(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([24, 28, 30, 32, 36, 40, 45])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    k = rng.randrange(1, 4)
    x = rngs[k][0]
    below = sum(cs[:k])
    ans = n - below
    return V(f'附表是某班 {n} 人{name}的次數分配表。{name} {x} {u}以上（含）的有幾人？', ans, [below, ans - cs[k], cs[k]],
             rf'未達 {x} {u}的有 ${below}$ 人，所以 {x} {u}以上（含）有 ${n}-{below}={ans}$（人）。', unit=who, figure=counts_fig(name, u, who, rngs, cs), sig=tuple(cs))


def cum_missing(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([24, 30, 36, 40, 45, 50])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    cu = cum(cs)
    i = rng.randrange(1, 4)
    cells = [str(v) if j != i else '?' for j, v in enumerate(cu)]
    fig = counts_fig(name, u, who, rngs, cs, ['累積次數'] + cells + [''])
    return V(f'附表是{name}的累積次數分配表，其中一格是「?」。「?」是多少？', cu[i], [cs[i], cu[i - 1] + cs[i + 1], cu[i + 1] - cs[i]],
             rf'「?」＝前一格的累積次數＋這一組的次數：${cu[i - 1]}+{cs[i]}={cu[i]}$。', unit=who, figure=fig, sig=tuple(cs))


def cum_point(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([25, 30, 36, 40])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    i = rng.randrange(1, 4)
    a, b = rngs[i]
    cu = cum(cs)
    m = mid(a, b)
    opts = [(f'({num(b)}, {cu[i]})', True), (f'({num(m)}, {cu[i]})', False), (f'({num(b)}, {cs[i]})', cs[i] == cu[i]), (f'({num(a)}, {cu[i]})', False)]
    return Cq(f'附表是{name}的次數分配表。畫累積次數分配折線圖時，{g(a, b)} {u}這一組要描哪一個點？', opts,
              rf'累積次數的折點在右端點：累積次數 ${"+".join(map(str, cs[:i + 1]))}={cu[i]}$，點是 $({num(b)},{cu[i]})$。',
              figure=counts_fig(name, u, who, rngs, cs),
              hw=f'附表是{name}的次數分配表。畫累積次數分配折線圖時，{g(a, b)} {u}這一組的折點坐標是什麼？寫出算式。', hw_ans=f'({num(b)}, {cu[i]})', sig=tuple(cs), asks={(f'{name}（{u}）', '累積次數（人）', R(b), R(cu[i]))})


def cum_meaning(rng):
    name, u, lo, w, who = ctx(rng)
    x = lo + rng.randrange(2, 5) * w
    y = rng.randrange(8, 30)
    opts = [(f'{name}未達 {x} {u}的有 {y} {who}', True), (f'{name}剛好 {x} {u}的有 {y} {who}', False),
            (f'{name} {g(x - w, x)} {u}這一組有 {y} {who}', False), (f'{name} {x} {u}以上（含）的有 {y} {who}', False)]
    return Cq(f'{name}的累積次數分配折線圖上，有一個折點是 ({x}, {y})。這個點表示什麼？', opts,
              rf'累積次數的折點畫在各組的右端點，$({x},{y})$ 表示從最小的一組累加到 {g(x - w, x)} 這一組，共 ${y}$ {who}，也就是未達 {x} {u}的有 ${y}$ {who}。',
              hw=f'{name}的累積次數分配折線圖上，有一個折點是 ({x}, {y})。用一句話寫出這個點表示什麼。', hw_ans=f'{name}未達 {x} {u}的有 {y} {who}', sig=('meaning', x, y))


def cum_start(rng):
    name, u, lo, w, who = ctx(rng)
    while lo == 0:
        name, u, lo, w, who = ctx(rng)
    c1 = rng.randrange(1, 9)
    opts = [(f'({lo}, 0)', True), (f'({lo}, {c1})', False), (f'({num(mid(lo, lo + w))}, 0)', False), (f'({lo + w}, {c1})', False)]
    return Cq(f'某班{name}的次數分配表中，第一組是 {g(lo, lo + w)} {u}（有 {c1} {who}）。畫累積次數分配折線圖時，起點是哪一個點？', opts,
              rf'沒有人低於 {lo} {u}，所以起點是 $({lo},0)$；第一組的折點才是 $({lo + w},{c1})$。',
              hw=f'某班{name}的次數分配表中，第一組是 {g(lo, lo + w)} {u}（有 {c1} {who}）。畫累積次數分配折線圖時，起點和第一個折點的坐標各是什麼？',
              hw_ans=f'起點 ({lo}, 0)、第一個折點 ({lo + w}, {c1})', sig=('start', lo, w), asks={(f'{name}（{u}）', '累積次數（人）', R(lo + w), R(c1))})


def cum_chart(rng, n_choices=(30, 36, 40, 45, 50, 60), k_choices=(5, 6), integer_pct=False, kind=None):
    name, u, lo, w, who = ctx(rng, kind)
    n = rng.choice(n_choices)
    k = rng.choice(k_choices)
    cs = L.rand_counts(rng, k, n, lo=1, integer_pct=integer_pct)
    rngs = L.ranges(lo, w, k)
    cu = cum(cs)
    fig = L.chart_cum(f'{name}（{u}）', rngs, cu)
    return name, u, lo, w, who, n, k, cs, rngs, cu, fig


def read_below(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{name}未達 {x} {u}的有幾人？', cu[j], [n - cu[j], cs[j], cu[j + 1]],
             rf'讀折點 $({x},{cu[j]})$：未達 {x} {u}的有 ${cu[j]}$ 人。', unit=who, figure=fig, sig=tuple(cs))


def read_above(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    ans = n - cu[j]
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{name} {x} {u}以上（含）的有幾人？', ans, [cu[j], ans - cs[j + 1], cs[j + 1]],
             rf'未達 {x} {u}的有 ${cu[j]}$ 人，{x} {u}以上（含）有 ${n}-{cu[j]}={ans}$（人）。', unit=who, figure=fig, sig=tuple(cs))


CUM_FACTS = [
    [('累積次數分配折線圖由左到右不會下降', True), ('累積次數折線圖最後一點的縱坐標，等於最後一組的次數', False), ('累積次數分配折線圖的折點，橫坐標是組中點', False), ('累積次數折線圖的起點是（第一組右端點, 0）', False)],
    [('累積次數分配表最後一組的累積次數，等於全部的次數', True), ('累積次數折線圖的起點一定是原點 (0, 0)', False), ('累積次數分配表的合計，要把各組的累積次數加起來', False), ('累積次數一定比相對次數大', False)],
    [('累積次數折線圖上，畫在組界的折點 (x, y) 表示未達 x 的有 y 個', True), ('累積次數折線圖上，畫在組界的折點 (x, y) 表示 x 以上（含）的有 y 個', False), ('累積次數分配表中，最後一組的累積次數等於最後一組的次數', False), ('累積次數分配折線圖的折點在各組的左端點', False)],
]


def cum_fact(rng, which):
    return Cq('關於累積次數分配表與折線圖，下列哪一個敘述正確？', list(CUM_FACTS[which]),
              '累積次數是一組一組加上去，所以不會變小，最後一組等於全部的次數（不是把累積次數再加起來）；折點在右端點，畫在組界的折點 (x, y) 表示未達 x 的有 y 個；起點是（第一組左端點, 0）。',
              sig=('fact', 'cum', which))


# ═════════ 第 3 堂：累積次數折線圖的判讀 ═════════
def read_group(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng)
    j = rng.randrange(1, k)
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{g(*rngs[j])} {u}這一組有幾人？', cs[j], [cu[j], cu[j - 1], n - cu[j]],
             rf'右端點減左端點：${cu[j]}-{cu[j - 1]}={cs[j]}$（人）。', unit=who, figure=fig, sig=tuple(cs))


def read_between(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng)
    i = rng.randrange(0, k - 2)
    j = rng.randrange(i + 2, k)
    a, b = rngs[i][1], rngs[j][1]
    ans = cu[j] - cu[i]
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{name}在 {a} {u}以上（含）、未達 {b} {u}的有幾人？', ans, [cu[j], ans + cs[i], cs[j]],
             rf'未達 {b} 的有 ${cu[j]}$ 人，未達 {a} 的有 ${cu[i]}$ 人：${cu[j]}-{cu[i]}={ans}$（人）。', unit=who, figure=fig, sig=tuple(cs))


def above_pct(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng, n_choices=(20, 25, 40, 50), integer_pct=True)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    ans = pct(n - cu[j], n)
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{name} {x} {u}以上（含）的占全班百分之幾？', ans, [n - cu[j], pct(cu[j], n), 100 - (n - cu[j])],
             rf'{x} {u}以上（含）有 ${n}-{cu[j]}={n - cu[j]}$ 人，占 $\dfrac{{{n - cu[j]}}}{{{n}}}\times100\%={num(ans)}\%$。', unit='%', figure=fig, sig=tuple(cs))


def most_group(rng, most=True):
    while True:
        name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng)
        t = max(cs) if most else min(cs)
        if cs.count(t) == 1 and (cs.index(t) != k - 1 or not most):
            break
    i = cs.index(t)
    others = [j for j in range(k) if j != i]
    rng.shuffle(others)
    opts = [(f'{g(*rngs[i])} {u}', True)] + [(f'{g(*rngs[j])} {u}', cs[j] == t) for j in others[:3]]
    if most:
        last = k - 1
        if last != i and all(o[0] != f'{g(*rngs[last])} {u}' for o in opts):
            opts[3] = (f'{g(*rngs[last])} {u}', False)
    word = '最多' if most else '最少'
    return Cq(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。哪一組的人數{word}？', opts,
              rf'各組人數＝相鄰兩點相減：{"、".join(map(str, cs))}，{g(*rngs[i])} 這一組{word}（{t} 人）。' + ('各組組距相同，圖上這一段折線最陡。' if most else '各組組距相同，圖上這一段折線最平緩。'),
              figure=fig, hw=f'附圖是某班 {n} 人{name}的累積次數分配折線圖。哪一組的人數{word}？有幾人？寫出算式。', hw_ans=f'{g(*rngs[i])} {u}，{t} 人', sig=tuple(cs))


def two_lines(rng, n=None):
    """兩條累積次數折線（同一組距，總數相同）。"""
    name, u, lo, w, who = ctx(rng)
    n = n or rng.choice([100, 200, 400, 500])
    k = 5
    while True:
        a = L.rand_scaled(rng, k, n, 10 if n >= 200 else 5)
        b = L.rand_scaled(rng, k, n, 10 if n >= 200 else 5)
        if a != b and all(x != y for x, y in zip(cum(a)[:-1], cum(b)[:-1])):
            break
    rngs = L.ranges(lo, w, k)
    fig = L.chart_cum(f'{name}（{u}）', rngs, [cum(a), cum(b)], series_names=['甲校', '乙校'])
    return name, u, who, n, k, a, b, rngs, fig


def two_diff(rng):
    name, u, who, n, k, a, b, rngs, fig = two_lines(rng)
    while True:
        j = rng.randrange(1, k)
        if a[j] != b[j]:
            break
    ans = abs(a[j] - b[j])
    ca, cb = cum(a), cum(b)
    return V(f'附圖是甲、乙兩校各 {n} 人{name}的累積次數分配折線圖。{g(*rngs[j])} {u}這一組，兩校的人數相差多少人？', ans, [abs(ca[j] - cb[j]) if abs(ca[j] - cb[j]) != ans else ans + 10, a[j] + b[j], max(a[j], b[j])],
             rf'甲校 ${ca[j]}-{ca[j - 1]}={a[j]}$，乙校 ${cb[j]}-{cb[j - 1]}={b[j]}$，相差 ${ans}$ 人。', unit='人', figure=fig, sig=tuple(a) + tuple(b))


def two_compare(rng):
    name, u, who, n, k, a, b, rngs, fig = two_lines(rng)
    ca, cb = cum(a), cum(b)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    more = '甲校' if ca[j] > cb[j] else '乙校'
    less = '乙校' if more == '甲校' else '甲校'
    opts = [(f'未達 {x} {u}的人數，{more}比較多', True), (f'未達 {x} {u}的人數，{less}比較多', False),
            (f'{x} {u}以上（含）的人數，{more}比較多', False), ('兩校未達 ' + f'{x} {u}的人數一樣多', ca[j] == cb[j])]
    return Cq(f'附圖是甲、乙兩校各 {n} 人{name}的累積次數分配折線圖。下列哪一個敘述正確？', opts,
              rf'讀橫坐標 {x}：甲校 ${ca[j]}$ 人、乙校 ${cb[j]}$ 人，未達 {x} {u}的人數 {more}比較多；以上（含）則是 {n} 減去未達，{less}比較多。',
              figure=fig, hw=f'附圖是甲、乙兩校各 {n} 人{name}的累積次數分配折線圖。哪一校 {x} {u}以上（含）的人數比較多？多幾人？',
              hw_ans=f'{less}，多 {abs(ca[j] - cb[j])} 人', sig=tuple(a) + tuple(b))


def from_cum_table(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([30, 36, 40, 45, 50])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    rngs = L.ranges(lo, w, 5)
    cu = cum(cs)
    i = rng.randrange(1, 5)
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs], ['累積次數'] + [str(v) for v in cu]])
    return V(f'附表是{name}的累積次數分配表。{g(*rngs[i])} {u}這一組有幾人？', cs[i], [cu[i], cu[i] + cu[i - 1], cu[i - 1]],
             rf'這一組的次數＝這一組的累積次數－前一組的累積次數：${cu[i]}-{cu[i - 1]}={cs[i]}$。', unit=who, figure=fig, sig=tuple(cs))


def flat_group(rng):
    while True:
        name, u, lo, w, who = ctx(rng)
        n = rng.choice([30, 36, 40])
        k = 6
        cs = L.rand_counts(rng, k, n, lo=1, integer_pct=False)
        z = rng.randrange(1, k - 1)
        cs[z - 1] += cs[z]
        cs[z] = 0
        if tuple(cs) not in L.LESSON_DATA:
            break
    rngs = L.ranges(lo, w, k)
    cu = cum(cs)
    fig = L.chart_cum(f'{name}（{u}）', rngs, cu)
    others = [j for j in range(k) if j != z]
    rng.shuffle(others)
    opts = [(f'{g(*rngs[z])} {u}', True)] + [(f'{g(*rngs[j])} {u}', cs[j] == 0) for j in others[:3]]
    return Cq(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。哪一組沒有人？', opts,
              rf'{g(*rngs[z])} 這一段是水平的：${cu[z]}-{cu[z - 1]}=0$，這一組沒有人。', figure=fig,
              hw=f'附圖是某班 {n} 人{name}的累積次數分配折線圖。哪一組沒有人？說明你怎麼從圖上看出來。', hw_ans=f'{g(*rngs[z])} {u}（這一段是水平的）', sig=tuple(cs))


def group_pct_from_cum(rng):
    name, u, lo, w, who, n, k, cs, rngs, cu, fig = cum_chart(rng, n_choices=(20, 25, 40, 50), integer_pct=True)
    j = rng.randrange(1, k)
    ans = pct(cs[j], n)
    return V(f'附圖是某班 {n} 人{name}的累積次數分配折線圖。{g(*rngs[j])} {u}這一組的相對次數是百分之多少？', ans, [pct(cu[j], n), cs[j], pct(cu[j - 1], n) if pct(cu[j - 1], n) != ans else ans + 5],
             rf'這一組有 ${cu[j]}-{cu[j - 1]}={cs[j]}$ 人，相對次數 $\dfrac{{{cs[j]}}}{{{n}}}\times100\%={num(ans)}\%$。', unit='%', figure=fig, sig=tuple(cs))


# ═════════ 第 4 堂：累積相對次數 ═════════
def cumrel_from_rel(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 50])
    cs = L.rand_counts(rng, 5, n, lo=1)
    rs = [pct(c, n) for c in cs]
    cr = [pct(v, n) for v in cum(cs)]
    rngs = L.ranges(lo, w, 5)
    i = rng.randrange(1, 4)
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs] + ['合計'], ['相對次數（%）'] + [num(r) for r in rs] + ['100']])
    return V(f'附表是{name}的相對次數分配表。{g(*rngs[i])} {u}這一組的累積相對次數是百分之多少？', cr[i], [rs[i], cr[i - 1], 100 - cr[i]],
             rf'相對次數一組一組加上去：${"+".join(num(r) for r in rs[:i + 1])}={num(cr[i])}$（%）。', unit='%', figure=fig, sig=tuple(cs))


def cumrel_from_cum(rng):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 40, 50])
    cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=True)
    if n == 40:
        cs = L.rand_counts(rng, 5, n, lo=1, integer_pct=False)
    cu = cum(cs)
    rngs = L.ranges(lo, w, 5)
    i = rng.randrange(1, 4)
    for _ in range(50):
        if (cu[i] * 100) % n == 0:
            break
        i = rng.randrange(1, 4)
    ans = pct(cu[i], n)
    if ans.q != 1:
        return cumrel_from_cum(rng)
    fig = L.svg_table([[f'{name}（{u}）'] + [g(*r) for r in rngs], ['累積次數'] + [str(v) for v in cu]])
    return V(f'某班 {n} 人{name}的累積次數分配表如附表。{g(*rngs[i])} {u}這一組的累積相對次數是百分之多少？', ans, [cu[i], pct(cs[i], n), 100 - ans],
             rf'累積相對次數＝累積次數÷全體次數×100%：$\dfrac{{{cu[i]}}}{{{n}}}\times100\%={num(ans)}\%$。', unit='%', figure=fig, sig=tuple(cs))


def cumrel_chart(rng, k_choices=(5, 6)):
    name, u, lo, w, who = ctx(rng)
    n = rng.choice([20, 25, 50])
    k = rng.choice(k_choices)
    cs = L.rand_counts(rng, k, n, lo=1)
    rngs = L.ranges(lo, w, k)
    cr = [pct(v, n) for v in cum(cs)]
    fig = L.chart_cum(f'{name}（{u}）', rngs, cr, ylabel='累積相對次數（%）', ystep=10, ymax=100)
    return name, u, lo, w, who, n, k, cs, rngs, cr, fig


def cr_below(rng):
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = cumrel_chart(rng)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    return V(f'附圖是{name}的累積相對次數分配折線圖。{name}未達 {x} {u}的占全體百分之幾？', cr[j], [100 - cr[j], pct(cs[j], n), cr[j + 1]],
             rf'讀折點 $({x},{num(cr[j])})$：未達 {x} {u}的占 ${num(cr[j])}\%$。', unit='%', figure=fig, sig=tuple(cs))


def cr_above(rng):
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = cumrel_chart(rng)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    ans = 100 - cr[j]
    return V(f'附圖是{name}的累積相對次數分配折線圖。{name} {x} {u}以上（含）的占全體百分之幾？', ans, [cr[j], ans - pct(cs[j + 1], n), 100 - cr[j + 1]],
             rf'未達 {x} {u}的占 ${num(cr[j])}\%$，以上（含）占 $100\%-{num(cr[j])}\%={num(ans)}\%$。', unit='%', figure=fig, sig=tuple(cs))


def cr_group(rng):
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = cumrel_chart(rng)
    j = rng.randrange(1, k)
    ans = pct(cs[j], n)
    return V(f'附圖是{name}的累積相對次數分配折線圖。{g(*rngs[j])} {u}這一組的相對次數是百分之多少？', ans, [cr[j], cr[j - 1], 100 - cr[j]],
             rf'右端點減左端點：${num(cr[j])}-{num(cr[j - 1])}={num(ans)}$（%）。', unit='%', figure=fig, sig=tuple(cs))


def cr_count(rng):
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = cumrel_chart(rng)
    total = rng.choice([200, 300, 400, 500, 800, 1000])
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    ans = total * (100 - cr[j]) / 100
    return V(f'附圖是某校 {total} 位學生{name}的累積相對次數分配折線圖。{name} {x} {u}以上（含）的有幾人？', ans, [total * cr[j] / 100, 100 - cr[j], total - (100 - cr[j])],
             rf'{x} {u}以上（含）占 $100\%-{num(cr[j])}\%={num(100 - cr[j])}\%$，人數 ${total}\times{num(100 - cr[j])}\%={num(ans)}$（人）。', unit='人', figure=fig, sig=tuple(cs) + (total,))


def multi_cr(rng, m=2):
    """兩、三條累積相對次數折線（各組讀數都是 5 的倍數，標數值）。"""
    name, u, lo, w, who = ctx(rng)
    k = 5
    names = ['七年級', '八年級', '九年級'][:m] if m == 3 else ['男生', '女生']
    while True:
        ss = [L.rand_counts(rng, k, 20, lo=1) for _ in range(m)]
        crs = [[pct(v, 20) for v in cum(s)] for s in ss]
        if all(len({c[j] for c in crs}) == m for j in range(k - 1)):
            break
    rngs = L.ranges(lo, w, k)
    fig = L.chart_cum(f'{name}（{u}）', rngs, crs, ylabel='累積相對次數（%）', ystep=10, ymax=100, series_names=names)
    return name, u, who, k, names, ss, crs, rngs, fig


def cr_compare_above(rng):
    name, u, who, k, names, ss, crs, rngs, fig = multi_cr(rng, m=2)
    j = rng.randrange(1, k - 1)
    x = rngs[j][1]
    vals = [100 - c[j] for c in crs]
    best = names[vals.index(max(vals))]
    opts = [(nm, nm == best) for nm in names] + ([('兩組一樣', False), ('無法判斷', False)] if len(names) == 2 else [('三個年級一樣', False)])
    return Cq(f'附圖是{name}的累積相對次數分配折線圖。{name} {x} {u}以上（含）的百分比，哪一個最高？', opts[:4],
              rf'看橫坐標 {x}：未達 {x} 的百分比依序是 {"、".join(num(c[j]) + "%" for c in crs)}；以上（含）＝100% 減未達，未達最低的 {best} 以上（含）最高（{num(max(vals))}%）。',
              figure=fig, hw=f'附圖是{name}的累積相對次數分配折線圖。{name} {x} {u}以上（含）的百分比，哪一組最高？是百分之多少？', hw_ans=f'{best}，{num(max(vals))}%', sig=tuple(sum(ss, [])))


def cr_max_gap(rng):
    name, u, who, k, names, ss, crs, rngs, fig = multi_cr(rng, m=2)
    gaps = [abs(pct(ss[0][j], 20) - pct(ss[1][j], 20)) for j in range(k)]
    t = max(gaps)
    if gaps.count(t) != 1:
        return cr_max_gap(rng)
    i = gaps.index(t)
    others = [j for j in range(k) if j != i]
    rng.shuffle(others)
    opts = [(f'{g(*rngs[i])} {u}', True)] + [(f'{g(*rngs[j])} {u}', gaps[j] == t) for j in others[:3]]
    rel0 = [num(pct(c, 20)) for c in ss[0]]
    rel1 = [num(pct(c, 20)) for c in ss[1]]
    return Cq(f'附圖是男、女生{name}的累積相對次數分配折線圖。哪一組男、女生的相對次數差距最大？', opts,
              rf'各組相對次數＝相鄰兩點相減。男生：{"、".join(rel0)}；女生：{"、".join(rel1)}（%）。差距最大的是 {g(*rngs[i])}（相差 {num(t)} 個百分點）。',
              figure=fig, hw=f'附圖是男、女生{name}的累積相對次數分配折線圖。哪一組男、女生的相對次數差距最大？相差幾個百分點？', hw_ans=f'{g(*rngs[i])} {u}，相差 {num(t)} 個百分點', sig=tuple(sum(ss, [])))


def cr_between(rng):
    name, u, lo, w, who, n, k, cs, rngs, cr, fig = cumrel_chart(rng)
    i = rng.randrange(0, k - 2)
    j = rng.randrange(i + 2, k)
    a, b = rngs[i][1], rngs[j][1]
    ans = cr[j] - cr[i]
    return V(f'附圖是{name}的累積相對次數分配折線圖。{name}在 {a} {u}以上（含）、未達 {b} {u}的占全體百分之幾？', ans, [cr[j], 100 - cr[i], ans + pct(cs[i], n)],
             rf'未達 {b} 占 ${num(cr[j])}\%$，未達 {a} 占 ${num(cr[i])}\%$：${num(cr[j])}-{num(cr[i])}={num(ans)}$（%）。', unit='%', figure=fig, sig=tuple(cs))


CR_FACTS = [
    [('累積相對次數分配折線圖最後一點的縱坐標是 100%', True), ('累積相對次數分配折線圖的折點，橫坐標是組中點', False), ('累積相對次數＝累積次數×全體次數', False), ('累積相對次數折線圖最後一點的縱坐標等於全體的人數', False)],
    [('累積相對次數＝累積次數÷全體次數×100%', True), ('相對次數愈大的組，累積相對次數一定愈大', False), ('累積相對次數分配折線圖由左到右可能下降', False), ('累積相對次數的起點坐標是（第一組右端點, 0）', False)],
    [('累積相對次數也可以把相對次數一組一組加上去得到', True), ('累積相對次數分配表中，各組的累積相對次數加起來是 100%', False), ('兩班人數不同時，不能用累積相對次數比較', False), ('畫在組界的折點 (x, y) 表示 x 以上（含）的占 y%', False)],
]


def cr_fact(rng, which):
    return Cq('關於累積相對次數分配表與折線圖，下列哪一個敘述正確？', list(CR_FACTS[which]),
              '累積相對次數＝累積次數÷全體次數×100%，也等於相對次數逐組累加；最後一組一定是 100%（各組的累積相對次數不能相加）；折點在右端點，畫在組界的折點 (x, y) 表示未達 x 的占 y%；人數不同也可以比較。',
              sig=('fact', 'cumrel', which))


# ═════════ 轉成課後檢核／魔王戰的四選一題、回家作業的手寫題 ═════════
def quiz_item(q):
    """quizlib 的題目：value（四個數值選項，第一個正確）或 statement（敘述真假，正確的移到第一個）。"""
    import quizlib as QL
    if q['kind'] == 'value':
        wrong = []
        for w in q['wrong']:
            if w > 0 and w != q['ans'] and w not in wrong:
                wrong.append(w)
        step = 1 if q['unit'] != '%' else 5
        k = 1
        while len(wrong) < 3:
            for cand in (q['ans'] + k * step, q['ans'] - k * step):
                if cand > 0 and cand != q['ans'] and cand not in wrong and len(wrong) < 3:
                    wrong.append(cand)
            k += 1
        opts = [(show(v, q['unit']), v, True) for v in [q['ans']] + wrong[:3]]
        item = QL.value(q['stem'], q['ans'], opts, q['sol'])
    else:
        opts = sorted(q['opts'], key=lambda o: not o[1])
        assert [o[1] for o in opts].count(True) == 1, f'{q["stem"]}：正確敘述必須剛好一個 {q["opts"]}'
        item = QL.statement(q['stem'], [(t, bool(v)) for t, v in opts], q['sol'])
    if q.get('figure'):
        item['figure'] = q['figure']
    item['sig'] = q.get('sig')
    item['shows'], item['asks'] = q.get('shows', set()), q.get('asks', set())
    return item


def hw_item(q, space=2, src=''):
    """回家作業的手寫題（沒有選項）。"""
    if q['kind'] == 'value':
        stem, ans = q['hw'], show(q['ans'], q['unit'])
    else:
        assert q.get('hw') and q.get('hw_ans'), f'敘述題沒有手寫版：{q["stem"]}'
        stem, ans = q['hw'], q['hw_ans']
    out = dict(stem=stem, answer=ans, solution=q['sol'] + src, space=space)
    if q.get('figure'):
        out['figure'] = q['figure']
    out['sig'] = q.get('sig')
    out['shows'], out['asks'] = q.get('shows', set()), q.get('asks', set())
    return out


ASKED, SHOWN = set(), set()


def make_slots(lesson, spec, n=3, used=None):
    """spec＝[(題型名稱, 出題函式)]：每個題型出 n 題（換資料），資料指紋（sig）在 used 裡不重複。回傳 [(題型, [Q…])]。"""
    import random
    used = set() if used is None else used
    out = []
    for i, (topic, fn) in enumerate(spec, 1):
        qs = []
        k = 0
        while len(qs) < n:
            rng = random.Random(f'{lesson}-q{i}-{k}')
            k += 1
            q = fn(rng)
            key = (q['stem'], q.get('sig'))
            if q.get('sig') in used or any(x['stem'] == q['stem'] for x in qs):
                continue
            if q['asks'] & (ASKED | SHOWN) or q['shows'] & ASKED:  # 同卷互給答案（點、組中點）
                continue
            ASKED.update(q['asks'])
            SHOWN.update(q['shows'])
            used.add(q.get('sig'))
            qs.append(q)
        out.append((topic, qs))
    return out
