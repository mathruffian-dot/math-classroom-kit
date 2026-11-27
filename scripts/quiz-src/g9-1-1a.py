r"""1-1 連比例（1）連比與由兩個比求連比：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-1a.py
範圍：先備 7 下比與比例式（比值、最簡整數比、外項乘積＝內項乘積）＋這一堂：
連比的意義（三個量連續的比、由連比讀出兩兩的比）、連比的運算性質（三項同乘／同除一個不為 0 的數）、
化成最簡整數比（含小數、分數）、由兩個比求連比（共同的量對應的數相同直接併；不同時先化成公倍數）。
不用 1-1(2) 的「由 ax＝by 求比」與連比例式（設 x＝ar…），也不用 1-1(3) 的按比例分配，誘答選項也不出現這些寫法。

每個題位的 MAKERS[題位] ＝ (topic, 產生函式, 課後檢核 3 組數, 回家作業另加的數, 魔王戰另加的數)；
課後檢核、回家作業（g9-1-1.py）、魔王戰（g9-1-1-raid.py）都用同一個產生函式，答案只算一次。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, nsimplify  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402

_s = importlib.util.spec_from_file_location('g911lib', HERE / 'g9-1-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R = Rational
rt, rtex, R_, simp, key, merge, merge_wrongs, ratio_choice, num_choice, proportional = (
    L.rt, L.rtex, L.R_, L.simp, L.key, L.merge, L.merge_wrongs, L.ratio_choice, L.num_choice, L.proportional)


def done(item, hw_stem, hw_answer, given=(), asks=(), space=1, figure=None):
    """在題目上附回家作業版本（手寫）與互給答案比對用的鍵。"""
    item['hw'] = dict(stem=hw_stem, answer=hw_answer, solution=item['explanation'], space=space)
    item['given'], item['asks'] = list(given), list(asks)
    return item


def rel_tex(u, v, a, b):
    return f'${u}:{v}={a}:{b}$'


def rel_key(u, v, a, b):
    """兩個量的比（含字母）的鍵：xy:2:3（字母依 xyz 排序）。"""
    if u > v:
        u, v, a, b = v, u, b, a
    return f'P{u}{v}:{key([a, b])}'


# ───────── 1. 由連比讀出兩個量的比 ─────────
DRINK = ['紅茶', '綠茶', '牛奶']


def read_pair(cups, i, j, names=DRINK):
    a, b, c = cups
    vals = cups
    stem = (rf'用同樣大小的杯子，把 ${a}$ 杯{names[0]}、${b}$ 杯{names[1]}、${c}$ 杯{names[2]}混合。'
            rf'{names[i]}與{names[j]}杯數的比是多少？')
    want = [vals[i], vals[j]]
    k = 3 - i - j
    wrongs = [[vals[j], vals[i]], [vals[i], vals[k]], [vals[k], vals[j]], [vals[i], vals[i] + vals[j]], [vals[i], sum(vals)]]
    expl = rf'連比 {names[0]}：{names[1]}：{names[2]}$={a}:{b}:{c}$，取出{names[i]}和{names[j]}對應的數：${vals[i]}:{vals[j]}$。'
    item = ratio_choice(stem, want, wrongs, expl)
    return done(item, stem.replace('是多少？', '是多少？寫出最簡整數比。'), R_(simp(want)), given=[f'T:{key(cups)}'], asks=[])


# ───────── 2. 連比的運算性質：求 □ ─────────
def fill_box(left, right, pos):
    """left＝a:b:c，right 是乘以（或除以）同一個數後的連比，pos 位置留 □。"""
    k = nsimplify(R(right[(pos + 1) % 3]) / left[(pos + 1) % 3])
    assert all(nsimplify(R(rv)) == nsimplify(lv * k) for lv, rv in zip(left, right))
    want = right[pos]
    shown = [rt(v) if i != pos else r'\square' for i, v in enumerate(right)]
    stem = rf'${rtex(left)}={":".join(shown)}$，$\square$ 是多少？'
    other = right[(pos + 1) % 3]
    wrongs = [left[pos] + (other - left[(pos + 1) % 3]), left[pos] * other, nsimplify(left[pos] / k) if k != 1 else left[pos] + 1, left[pos], want + 1, want - 1]
    word = '乘以' if k > 1 else '除以'
    kk = k if k > 1 else 1 / k
    expl = rf'對照有數字的項：${rt(left[(pos + 1) % 3])}\to{rt(other)}$ 是{word} ${rt(kk)}$。連比的三項要同{word}同一個數，所以 $\square={rt(left[pos])}{r"\times" if k > 1 else r"\div"}{rt(kk)}={rt(want)}$。'
    item = num_choice(stem, want, wrongs, expl)
    return done(item, stem.replace('是多少？', '的值是多少？'), f'${rt(want)}$', given=[f'T:{key(left)}'], asks=[])


# ───────── 3、4. 化成最簡整數比 ─────────
def simplest(vals, how):
    want = simp(vals)
    g = [nsimplify(v) for v in vals]
    stem = rf'把 ${rtex(g) if all(v.q == 1 for v in g) else ":".join(d for d in how[0])}$ 化成最簡整數比，結果是哪一個？'
    wrongs = how[1]
    item = ratio_choice(stem, want, wrongs, how[2])
    return done(item, stem.replace('，結果是哪一個？', '。'), R_(want), given=[], asks=[f'T:{key(want)}'])


def simplest_int(vals):
    from math import gcd
    g = gcd(gcd(vals[0], vals[1]), vals[2])
    want = simp(vals)
    # 錯誤：只約掉兩項的公因數、只除第一個公因數、順序寫反
    from math import gcd as G
    g12 = G(vals[0], vals[1])
    w = [[vals[0] // g12, vals[1] // g12, vals[2]], [want[0], want[1], want[2] + 1], list(reversed(want)), [want[1], want[0], want[2]], [want[0], want[2], want[1]]]
    expl = rf'三項的最大公因數是 ${g}$，同除以 ${g}$：${rtex(vals)}=({vals[0]}\div{g}):({vals[1]}\div{g}):({vals[2]}\div{g})={rtex(want)}$。'
    return simplest(vals, ([rtex(vals)], w, expl))


def simplest_frac(vals, tex):
    """vals 是小數或分數（Rational），tex 是題目上的寫法。"""
    want = simp(vals)
    den = 1
    for v in vals:
        den = den * nsimplify(v).q // __import__('math').gcd(den, nsimplify(v).q)
    w = [[nsimplify(v).p for v in vals], [nsimplify(v).q for v in vals], list(reversed(want)), [want[0], want[1], want[2] + 1], [want[1], want[0], want[2]]]
    ints = [nsimplify(v) * den for v in vals]
    expl = rf'三項同乘以 ${den}$（去掉小數、分母）：${tex}={rtex(ints)}' + (rf'={rtex(want)}' if ints != want else '') + '$。'
    stem = rf'把 ${tex}$ 化成最簡整數比，結果是哪一個？'
    item = ratio_choice(stem, want, w, expl)
    return done(item, rf'把 ${tex}$ 化成最簡整數比。', R_(want), given=[], asks=[f'T:{key(want)}'])


# ───────── 5. 和哪一個連比相等 ─────────
def equal_to(base, good, bads):
    opts = [(R_(good), proportional(good, base))] + [(R_(b), proportional(b, base)) for b in bads]
    kk = nsimplify(R(good[0]) / base[0])
    word = rf'同乘以 ${rt(kk)}$' if kk > 1 else rf'同除以 ${rt(1 / kk)}$'
    expl = rf'${rtex(base)}$ 的三項{word}，得 ${rtex(good)}$。其他選項不是三項同乘（除）同一個數（例如三項同加一個數、只改其中兩項，或順序不同），比就變了。'
    item = statement(rf'下列哪一個連比和 ${rtex(base)}$ 相等？', opts, expl)
    return done(item, rf'寫出兩個和 ${rtex(base)}$ 相等的連比，並說明理由。',
                '例：$' + rtex([v * 2 for v in base]) + '$、$' + rtex([v * 3 for v in base]) + '$（三項同乘以同一個不為 $0$ 的數；答案不唯一）', given=[f'T:{key(base)}'], asks=[])


# ───────── 6～9. 由兩個比求連比 ─────────
def two_ratios(rels, ask='xyz', ctx=None):
    val, expl, common, ms = merge(rels)
    full = [val['x'], val['y'], val['z']]
    rs = '，'.join(rel_tex(*rl) for rl in rels)
    given = [rel_key(*rl) for rl in rels]
    if ask == 'xyz':
        stem = rf'已知 {rs}，$x:y:z$ 化成最簡整數比是哪一個？'
        item = ratio_choice(stem, full, merge_wrongs(rels), expl, extra=[list(reversed(full)), [full[1], full[0], full[2]]])
        return done(item, rf'已知 {rs}，求 $x:y:z$（化成最簡整数比）。'.replace('整数', '整數'), R_(full), given=given, asks=[f'T:{key(full)}'], space=2)
    u, v = ask
    want = simp([val[u], val[v]])
    ws = [[w['xyz'.index(u)], w['xyz'.index(v)]] for w in merge_wrongs(rels)]
    third = 'xyz'.replace(u, '').replace(v, '')
    stem = rf'已知 {rs}，${u}:{v}$ 化成最簡整數比是哪一個？'
    expl2 = expl[:-1] + rf'，取出 ${u}$、${v}$ 對應的數：${u}:{v}={val[u]}:{val[v]}' + (rf'={rtex(want)}$。' if [val[u], val[v]] != want else '$。')
    item = ratio_choice(stem, want, ws, expl2, extra=[[want[1], want[0]], [val[u], val[third]]])
    return done(item, rf'已知 {rs}，求 ${u}:{v}$（化成最簡整數比）。', R_(simp(want)), given=given, asks=[f'P{u}{v}:{key(want)}', f'T:{key(full)}'], space=2)


def story(names, rels, unit_words):
    """情境：甲:乙＝a:b、乙:丙＝c:d（names 三個名稱，對到 x、y、z）。"""
    val, expl, common, ms = merge(rels)
    full = [val['x'], val['y'], val['z']]
    mp = dict(zip('xyz', names))
    rs = '，'.join(rf'{mp[u]}與{mp[v]}的{unit_words}比是 ${a}:{b}$' for u, v, a, b in rels)
    stem = rf'{rs}。{names[0]}、{names[1]}、{names[2]}的{unit_words}連比化成最簡整數比是哪一個？'
    ex = expl
    for k_, nm in mp.items():
        ex = ex.replace(f'${k_}$', nm)
    ex = ex.replace('x:y:z', '甲:乙:丙') if False else ex
    item = ratio_choice(stem, full, merge_wrongs(rels), f'設{names[0]}、{names[1]}、{names[2]}為 $x$、$y$、$z$。' + expl, extra=[list(reversed(full))])
    return done(item, stem.replace('化成最簡整數比是哪一個？', '是多少？寫出最簡整數比。'), R_(full), given=[rel_key(*rl) for rl in rels], asks=[f'T:{key(full)}'], space=2)


MAKERS = {
    'q1': ('由連比讀出兩個量的比', read_pair,
           [((4, 1, 3), 0, 2), ((2, 5, 3), 1, 2), ((6, 1, 4), 0, 1)],
           [((3, 8, 5), 2, 0), ((7, 2, 9), 1, 0)],
           [((5, 2, 9), 0, 2), ((1, 6, 7), 2, 1), ((8, 3, 5), 1, 0)]),
    'q2': ('連比的性質：求□', fill_box,
           [((4, 6, 10), (6, 9, 15), 0), ((20, 12, 8), (5, 3, 2), 1), ((R(12, 5), R(8, 5), 4), (3, 2, 5), 2)],
           [((3, 7, 2), (12, 28, 8), 1), ((36, 24, 42), (6, 4, 7), 0)],
           [((5, 2, 6), (20, 8, 24), 2), ((27, 18, 45), (3, 2, 5), 0), ((2, 9, 4), (5, R(45, 2), 10), 1)]),
    'q3': ('化成最簡整數比（整數）', simplest_int,
           [((24, 36, 84),), ((45, 30, 135),), ((16, 40, 88),)],
           [((84, 36, 60),), ((18, 63, 27),)],
           [((60, 75, 105),), ((32, 48, 20),), ((99, 66, 33),)]),
    'q4': ('化成最簡整數比（小數、分數）', simplest_frac,
           [((R(6, 10), R(15, 10), R(27, 10)), '0.6:1.5:2.7'), ((R(1, 2), R(2, 3), R(3, 4)), r'\dfrac{1}{2}:\dfrac{2}{3}:\dfrac{3}{4}'),
            ((R(1, 3), R(1, 4), R(1, 6)), r'\dfrac{1}{3}:\dfrac{1}{4}:\dfrac{1}{6}')],
           [((R(12, 10), R(18, 10), R(3, 10)), '1.2:1.8:0.3'), ((R(2, 5), R(1, 2), R(3, 10)), r'\dfrac{2}{5}:\dfrac{1}{2}:\dfrac{3}{10}')],
           [((R(25, 10), R(15, 10), R(35, 10)), '2.5:1.5:3.5'), ((R(3, 4), R(1, 2), R(5, 6)), r'\dfrac{3}{4}:\dfrac{1}{2}:\dfrac{5}{6}'),
            ((R(4, 10), R(1, 1), R(14, 10)), '0.4:1:1.4')]),
    'q5': ('哪一個連比和它相等', equal_to,
           [((3, 4, 7), (9, 12, 21), [(5, 6, 9), (6, 8, 7), (4, 3, 7)]), ((4, 1, 6), (12, 3, 18), [(6, 3, 8), (8, 2, 6), (1, 4, 6)]),
            ((6, 10, 8), (3, 5, 4), [(5, 9, 7), (3, 5, 8), (6, 5, 4)])],
           [((3, 7, 4), (9, 21, 12), []), ((5, 2, 8), (15, 6, 24), [])],
           [((7, 2, 3), (21, 6, 9), [(9, 4, 5), (14, 4, 3), (2, 7, 3)]), ((10, 15, 25), (2, 3, 5), [(5, 10, 20), (2, 3, 25), (3, 2, 5)]),
            ((1, 4, 2), (R(1, 2), 2, 1), [(2, 5, 3), (R(1, 2), 4, 2), (4, 1, 2)])]),
    'q6': ('兩個比的共同量對應的數相同', two_ratios,
           [([('x', 'y', 3, 5), ('y', 'z', 5, 2)],), ([('x', 'z', 4, 3), ('y', 'z', 7, 3)],), ([('x', 'y', 2, 7), ('x', 'z', 2, 9)],)],
           [([('x', 'y', 6, 5), ('y', 'z', 5, 4)],), ([('x', 'z', 1, 4), ('y', 'z', 9, 4)],)],
           [([('x', 'y', 5, 3), ('y', 'z', 3, 8)],), ([('x', 'z', 7, 6), ('y', 'z', 5, 6)],), ([('x', 'y', 4, 9), ('x', 'z', 4, 1)],)]),
    'q7': ('共同量在中間：先化成公倍數', two_ratios,
           [([('x', 'y', 2, 3), ('y', 'z', 4, 5)],), ([('x', 'y', 5, 6), ('y', 'z', 4, 3)],), ([('x', 'y', 3, 2), ('y', 'z', 3, 4)],)],
           [([('x', 'y', 4, 3), ('y', 'z', 2, 7)],), ([('x', 'y', 7, 4), ('y', 'z', 6, 5)],)],
           [([('x', 'y', 7, 2), ('y', 'z', 3, 5)],), ([('x', 'y', 1, 6), ('y', 'z', 4, 7)],), ([('x', 'y', 3, 8), ('y', 'z', 6, 1)],)]),
    'q8': ('共同量在兩端：先化成公倍數', two_ratios,
           [([('x', 'y', 3, 5), ('x', 'z', 2, 7)],), ([('x', 'z', 4, 5), ('y', 'z', 3, 2)],), ([('x', 'y', 6, 5), ('x', 'z', 4, 3)],)],
           [([('x', 'y', 5, 2), ('x', 'z', 3, 4)],), ([('x', 'z', 5, 6), ('y', 'z', 7, 4)],)],
           [([('x', 'y', 4, 7), ('x', 'z', 6, 5)],), ([('x', 'z', 3, 8), ('y', 'z', 5, 6)],), ([('x', 'y', 9, 2), ('x', 'z', 6, 5)],)]),
    'q9': ('由兩個比求另外兩個量的比', two_ratios,
           [([('x', 'y', 3, 4), ('y', 'z', 6, 7)], 'xz'), ([('x', 'y', 5, 2), ('y', 'z', 3, 4)], 'xz'), ([('x', 'y', 4, 3), ('y', 'z', 5, 6)], 'xz')],
           [([('x', 'z', 2, 7), ('y', 'z', 3, 4)], 'xy'), ([('x', 'y', 7, 3), ('x', 'z', 2, 5)], 'yz')],
           [([('x', 'y', 2, 5), ('y', 'z', 3, 2)], 'xz'), ([('x', 'z', 3, 4), ('y', 'z', 5, 6)], 'xy'), ([('x', 'y', 5, 6), ('x', 'z', 3, 2)], 'yz')]),
    'q10': ('情境：三個量的連比', story,
            [(('甲', '乙', '丙'), [('x', 'y', 2, 3), ('y', 'z', 5, 4)], '存款'), (('國文', '英文', '數學'), [('x', 'y', 4, 5), ('y', 'z', 3, 2)], '讀書時間'),
             (('紅球', '白球', '藍球'), [('x', 'y', 3, 7), ('x', 'z', 4, 5)], '個數')],
            [(('哥哥', '弟弟', '妹妹'), [('x', 'y', 5, 4), ('y', 'z', 6, 5)], '身高'), (('A 班', 'B 班', 'C 班'), [('x', 'z', 7, 6), ('y', 'z', 4, 9)], '人數')],
            [(('甲', '乙', '丙'), [('x', 'y', 3, 4), ('y', 'z', 10, 7)], '體重'), (('白米', '糙米', '小米'), [('x', 'y', 5, 3), ('x', 'z', 2, 1)], '重量'),
             (('蘋果', '梨子', '橘子'), [('x', 'z', 3, 2), ('y', 'z', 9, 4)], '個數')]),
}


def build(which):
    """which＝0：課後檢核 3 題；1：回家作業另加；2：魔王戰另加。回傳 {題位: [題目…]}。"""
    out = {}
    for sid, (topic, fn, *params) in MAKERS.items():
        out[sid] = [fn(*p) for p in params[which]]
    return out


QUIZ = build(0)
SLOTS = [slot(i, MAKERS[f'q{i}'][0], QUIZ[f'q{i}']) for i in range(1, 11)]

if __name__ == '__main__':
    export('g9-1-1a', '1-1 連比例（1）連比與由兩個比求連比 課後檢核',
           '依九上課本 1-1 p.6–10（連比的意義、運算性質、例 1、例 2 與隨堂）自編換數字題', SLOTS)
