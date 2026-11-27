r"""八上 2-1 平方根的意義：回家作業手寫題庫（g8-2-1a～f），每個題位 5 題以上。

用法：python -X utf8 scripts/homework-src/g8-2-1.py
輸出：content/homework/g8-2-1a.json … g8-2-1f.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-2-1a..f.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「求…」「比較…並說明理由」「判斷…並改正」），再補新題；
課本例題、隨堂、自我評量 p.71–72 與備課用書會考觀測站、數問速答的題目放進對應的題位（solution 註明出處）。
範圍累積：2-1(1) 只用先備與這一堂，依此類推；不用 2-2 的化簡；不評量「負數沒有平方根」。

核算（每一題都做）：答案由 SymPy 算出（值、平方根、比大小、近似值、方程式的解），詳解用同一組數字產生；
同一題位的題目互不相同，同一課不同題位也不重複（g8-2-1-dupcheck.py 另外檢查作業同卷互給答案）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))


def _load(name):
    s = importlib.util.spec_from_file_location(name.replace('-', '_'), QS / f'{name}.py')
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    return mod


L = _load('g8-2-1lib')
from sympy import Symbol, factorint, floor, solve, sqrt  # noqa: E402

R, val, tex, dec, show = L.R, L.val, L.tex, L.dec, L.show
x = Symbol('x')
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.28（教學活動連結分析表 2-1：學習表現 n-IV-5、n-IV-6、n-IV-9）；03-…-L02 p.10（本章學習內容解析：N-8-1、N-8-2）'
GUIDE_P = '備課用書 03-115國中數學2上-備課-L02(115f231511).pdf'
CODES = {
    'n-IV-5': ('performance', '理解二次方根的意義、符號與根式的四則運算，並能運用到日常生活的情境解決問題。'),
    'n-IV-6': ('performance', '應用十分逼近法估算二次方根的近似值，並能應用計算機計算、驗證與估算，建立對二次方根的數感。'),
    'n-IV-9': ('performance', '使用計算機計算比值、複雜的數式、小數或根式等四則運算與三角比的近似值問題，並能理解計算機可能產生誤差。'),
    'N-8-1': ('content', '二次方根：二次方根的意義；根式的化簡及四則運算。'),
    'N-8-2': ('content', '二次方根的近似值：二次方根的近似值；二次方根的整數部分；十分逼近法。使用計算機「√」鍵。'),
}


def V(stem, answer, solution, space=1):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    return dict(stem=stem, answer=answer, solution=solution, space=space)


def src(p, what):
    return f'（課本 2-1 p.{p} {what}）'


def bk(p, what='會考觀測站'):
    return f'（{GUIDE_P} p.{p} {what}）'


def t_(v):
    """SymPy 值 → LaTeX（整數、分數、根號）。"""
    return tex(show(v))


def rad(s):
    """顯示字串 → 根號的 LaTeX：'15' → \\sqrt{15}、'3/4' → \\sqrt{\\dfrac{3}{4}}、'0.6' → \\sqrt{0.6}。"""
    return tex(f'√({s})' if '/' in str(s) else f'√{s}')


# ───────── 2-1(1) ─────────
def a_side(n, note=''):
    v = val(n)
    return V(rf'一個正方形的面積是 ${tex(n)}$ 平方公分，它的邊長記為多少公分？', f'${rad(n)}$', rf'面積為 ${tex(n)}$ 的正方形，邊長記為 ${rad(n)}$；驗算 $({rad(n)})^2={tex(n)}$。' + note)


def a_area(n, note=''):
    return V(rf'邊長為 ${rad(n)}$ 公分的正方形，面積是多少平方公分？', f'${tex(n)}$', rf'面積＝邊長的平方：$({rad(n)})^2={tex(n)}$。' + note)


def a_sq(n, note=''):
    v = val(n)
    big = rf'\left({rad(n)}\right)^2' if '/' in str(n) else rf'({rad(n)})^2'
    return V(rf'求 ${big}$ 的值。', f'${tex(n)}$', rf'${rad(n)}$ 是面積 ${tex(n)}$ 的正方形的邊長，邊長的平方就是面積：${big}={tex(n)}$。' + note)


def a_pos(n, note=''):
    return V(rf'若 $a>0$，且 $a^2={n}$，求 $a$。', rf'$a=\sqrt{{{n}}}$', rf'$a$ 是面積 ${n}$ 的正方形的邊長，$a=\sqrt{{{n}}}$。' + note)


def rel(u, w):
    return '>' if u > w else '<'


def a_cmp(p, q, note=''):
    u, w = val(p), val(q)
    rp, rq = rad(p), rad(q)
    r = rel(u, w)
    if '/' in str(p):
        a1, b1 = map(int, str(p).split('/'))
        a2, b2 = map(int, str(q).split('/'))
        why = rf'通分：$\dfrac{{{a1}}}{{{b1}}}=\dfrac{{{a1 * b2}}}{{{b1 * b2}}}$，$\dfrac{{{a2}}}{{{b2}}}=\dfrac{{{a2 * b1}}}{{{b1 * b2}}}$，所以 ${tex(p)}{r}{tex(q)}$'
    else:
        why = rf'${p}{r}{q}$'
    return V(rf'比較 ${rp}$ 和 ${rq}$ 的大小（用 ＞ 或 ＜ 表示），並說明理由。', f'${rp}{r}{rq}$',
             why + rf'；面積大的正方形邊長比較長，所以 ${rp}{r}{rq}$。' + note)


def a_between(n, note=''):
    lo, hi = L.lohi(sqrt(n))
    return V(rf'$\sqrt{{{n}}}$ 介於哪兩個連續整數之間？寫出理由。', rf'${lo}<\sqrt{{{n}}}<{hi}$',
             rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$，所以 ${lo}<\sqrt{{{n}}}<{hi}$。' + note)


def a_sum(p, q):
    return V(rf'兩個正方形的面積分別是 ${p}$ 和 ${q}$ 平方公分。另一個正方形的面積是這兩個面積的和，求它的邊長。', rf'$\sqrt{{{p + q}}}$ 公分',
             rf'面積是 ${p}+{q}={p + q}$，邊長記為 $\sqrt{{{p + q}}}$ 公分（不是 $\sqrt{{{p}}}+\sqrt{{{q}}}$）。')


def a_vsdec(n, d):
    D = val(d)
    r = rel(sqrt(n), D)
    return V(rf'比較 $\sqrt{{{n}}}$ 和 ${d}$ 的大小，並說明理由。', rf'$\sqrt{{{n}}}{r}{d}$',
             rf'${d}^2={dec(D * D, 2)}$，${n}{r}{dec(D * D, 2)}$，平方大的那個數比較大，所以 $\sqrt{{{n}}}{r}{d}$。')


A_SLOTS = [
    ('q1', 0, [a_side(102), a_side(15), a_side(26), a_side('5/6'), a_side(39)]),
    ('q2', 0, [a_area(103), a_area(74), a_area(29), a_area('2/7'), a_area(41)]),
    ('q3', 0, [a_sq(53), a_sq(97), a_sq(43), a_sq('0.3'), a_sq(23, bk(122))]),
    ('q4', 0, [a_sq('5/11'), a_sq('2/13'), a_sq('3/7'), a_sq('4/11'), a_sq('3/5', src(71, '自我評量第 1 題 (2)'))]),
    ('q5', 0, [a_pos(106), a_pos(51), a_pos(57), a_pos(65), a_pos(59)]),
    ('q6', 1, [a_cmp(104, 107), a_cmp(35, 37, src(71, '自我評量第 2 題 (1)')), a_cmp(62, 54), a_cmp(58, 85), a_cmp(119, 125)]),
    ('q7', 1, [a_cmp('7/6', '8/7'), a_cmp('12/13', '11/12', src(71, '自我評量第 2 題 (2)')), a_cmp('7/8', '8/9'), a_cmp('4/5', '5/7'), a_cmp('9/10', '10/11')]),
    ('q8', 2, [a_between(108), a_between(99), a_between(70), a_between(150), a_between(115)]),
    ('q9', 0, [a_sum(45, 64), a_sum(20, 28), a_sum(21, 35), a_sum(30, 57), a_sum(36, 40)]),
    ('q10', 1, [a_vsdec(12, '3.5'), a_vsdec(30, '5.5'), a_vsdec(60, '7.7'), a_vsdec(117, '10.8'), a_vsdec(88, '9.4')]),
]


# ───────── 2-1(2) ─────────
def b_sqof(n, note=''):
    return V(rf'求 $\sqrt{{{tex(n)}^2}}$ 的值。', f'${tex(n)}$', rf'$a>0$ 時 $\sqrt{{a^2}}=a$，所以 $\sqrt{{{tex(n)}^2}}={tex(n)}$。' + note)


def b_sqfrac(n, note=''):
    """√((p/q)²)；n 是分數或小數字串。"""
    inner = rf'\left({tex(n)}\right)^2' if '/' in str(n) else f'({tex(n)})^2'
    return V(rf'求 $\sqrt{{{inner}}}$ 的值。', f'${tex(n)}$', rf'$\sqrt{{{inner}}}={tex(n)}$。' + note)


def b_fracsq(p, q, note=''):
    return V(rf'求 $\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 的值。', rf'$\dfrac{{{p}}}{{{q}}}$',
             rf'$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\sqrt{{\left(\dfrac{{{p}}}{{{q}}}\right)^2}}=\dfrac{{{p}}}{{{q}}}$。' + note)


def b_neg(n, note=''):
    v = val(n)
    inner = rf'\left(-{tex(n)}\right)^2' if '/' in str(n) else f'(-{tex(n)})^2'
    sq = dec(v * v, 2) if '.' in str(n) else show(v * v)
    return V(rf'求 $\sqrt{{{inner}}}$ 的值。', f'${tex(n)}$', rf'${inner}={tex(sq)}$，$\sqrt{{{inner}}}=\sqrt{{{tex(sq)}}}={tex(n)}$（開出來是正數）。' + note)


def b_perfect(n, note=''):
    r = int(sqrt(n))
    assert r * r == n
    return V(rf'求 $\sqrt{{{n}}}$ 的值。', f'${r}$', rf'${r}^2={n}$，所以 $\sqrt{{{n}}}=\sqrt{{{r}^2}}={r}$。' + note)


def b_is_sq(n, note=''):
    r = int(sqrt(n))
    if r * r == n:
        return V(rf'判斷 ${n}$ 是不是完全平方數，並說明理由。', f'是（${n}={r}^2$）', rf'${n}={r}^2$，是某個整數的平方，所以是完全平方數。' + note)
    return V(rf'判斷 ${n}$ 是不是完全平方數，並說明理由。', '不是', rf'${r}^2={r * r}<{n}<{(r + 1) ** 2}={r + 1}^2$，${n}$ 不是任何整數的平方，所以不是完全平方數。' + note)


def b_tile(n, what, unit, note=''):
    r = int(sqrt(n))
    assert r * r == n
    return V(what.format(n=f'${n}$') + f'，求它的邊長。', f'${r}$ {unit}', rf'邊長是 $\sqrt{{{n}}}=\sqrt{{{r}^2}}={r}$ {unit}。' + note)


def b_mixed(m, p, q, note=''):
    num = m * q + p
    a, b = int(sqrt(num)), int(sqrt(q))
    assert a * a == num and b * b == q
    return V(rf'求 $\sqrt{{{m}\dfrac{{{p}}}{{{q}}}}}$ 的值。', rf'$\dfrac{{{a}}}{{{b}}}$',
             rf'帶分數先化成假分數：$\sqrt{{\dfrac{{{num}}}{{{q}}}}}=\sqrt{{\left(\dfrac{{{a}}}{{{b}}}\right)^2}}=\dfrac{{{a}}}{{{b}}}$。' + note)


def b_negout(p, q, note=''):
    return V(rf'求 $-\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 的值。', rf'$-\dfrac{{{p}}}{{{q}}}$',
             rf'$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\dfrac{{{p}}}{{{q}}}$，前面的負號留著：$-\dfrac{{{p}}}{{{q}}}$。' + note)


def b_add(a, b):
    ta = f'({a})^2' if a < 0 else f'{a}^2'
    tb = f'({b})^2' if b < 0 else f'{b}^2'
    return V(rf'求 $\sqrt{{{ta}}}+\sqrt{{{tb}}}$ 的值。', f'${abs(a) + abs(b)}$', rf'$\sqrt{{{ta}}}={abs(a)}$、$\sqrt{{{tb}}}={abs(b)}$，和是 ${abs(a) + abs(b)}$。')


B_SLOTS = [
    ('q1', 0, [b_sqof(84), b_sqof(118), b_sqof(31), b_sqof('0.9'), b_sqof(6, src(70, '重點回顧'))]),
    ('q2', 0, [b_sqfrac('5/7'), b_sqfrac('5/9'), b_sqfrac('2/11'), b_sqfrac('3.9'), b_sqfrac('3/8')]),
    ('q3', 1, [b_fracsq(9, 14), b_fracsq(6, 11), b_fracsq(7, 12), b_fracsq(8, 13), b_fracsq(15, 26, bk(123))]),
    ('q4', 0, [b_neg(2, src(61, '補給站')), b_neg(38), b_neg(103), b_neg('5.5'), b_neg('3/10')]),
    ('q5', 2, [b_perfect(49, src(61, '隨堂 (2)')), b_perfect(441), b_perfect(484), b_perfect(625), b_perfect(64, bk(123))]),
    ('q6', 2, [b_is_sq(6561), b_is_sq(340), b_is_sq(5776), b_is_sq(990), b_is_sq(850)]),
    ('q7', 2, [b_tile(2116, '一個正方形廣場的面積是 {n} 平方公尺', '公尺'),
               b_tile(676, '一塊正方形地磚的面積是 {n} 平方公分', '公分'), b_tile(729, '一個正方形花圃的面積是 {n} 平方公尺', '公尺'),
               b_tile(1024, '一張正方形色紙的面積是 {n} 平方公分', '公分'), b_tile(2025, '一個正方形棋盤共有 {n} 個邊長 1 的小方格', '')]),
    ('q8', 1, [b_mixed(2, 2, 49), b_mixed(2, 7, 9), b_mixed(1, 13, 36), b_mixed(3, 6, 25), b_mixed(1, 27, 169, bk(133))]),
    ('q9', 1, [b_negout(4, 7, src(71, '自我評量第 3 題 (1)')), b_negout(5, 8), b_negout(3, 7), b_negout(9, 4), b_negout(8, 11)]),
    ('q10', 0, [b_add(33, -61), b_add(-41, 44), b_add(47, -49), b_add(-90, 52), b_add(53, -57)]),
]


# ───────── 2-1(3) ─────────
def ftex(fs):
    return r'\times'.join(f'{p}^{{{e}}}' if e > 1 else f'{p}' for p, e in sorted(fs.items()))


def prod(fs):
    v = 1
    for p, e in fs.items():
        v *= p ** e
    return v


def half(fs):
    return {p: e // 2 for p, e in fs.items()}


def c_std(fs, note=''):
    r = prod(half(fs))
    return V(rf'求 $\sqrt{{{ftex(fs)}}}$ 的值。', f'${r}$', rf'$\sqrt{{{ftex(fs)}}}=\sqrt{{({ftex(half(fs))})^2}}={ftex(half(fs))}={r}$。' + note)


def c_big(N, note=''):
    fs = factorint(N)
    r = prod(half(fs))
    assert r * r == N
    return V(rf'利用質因數分解，求 $\sqrt{{{N}}}$ 的值。', f'${r}$', rf'${N}={ftex(fs)}=({ftex(half(fs))})^2$，$\sqrt{{{N}}}={r}$。' + note, 2)


def c_dec(s, note='', neg=False):
    v = val(s)
    r = sqrt(v)
    n100 = int(v * 100)
    a = int(sqrt(n100))
    assert a * a == n100
    sg = '-' if neg else ''
    return V(rf'求 ${sg}\sqrt{{{s}}}$ 的值。', f'${sg}{dec(r)}$',
             rf'$\sqrt{{{s}}}=\sqrt{{\dfrac{{{n100}}}{{100}}}}=\sqrt{{\left(\dfrac{{{a}}}{{10}}\right)^2}}={dec(r)}$' + ('，前面的負號留著。' if neg else '。') + note)


def c_group(fs):
    r = prod(half(fs))
    return V(rf'把 $\sqrt{{{ftex(fs)}}}$ 寫成質因數乘積的形式（指數），再求值。', f'${ftex(half(fs))}={r}$',
             rf'每個質因數平分成一模一樣的兩組：$\sqrt{{{ftex(fs)}}}=\sqrt{{({ftex(half(fs))})^2}}={ftex(half(fs))}={r}$。')


def c_is_sq(fs):
    if all(e % 2 == 0 for e in fs.values()):
        r = prod(half(fs))
        return V(rf'判斷 ${ftex(fs)}$ 是不是完全平方數；如果是，寫成某個整數的平方。', f'是，$({ftex(half(fs))})^2={r}^2$', rf'每個指數都是偶數，可以平分成兩組：${ftex(fs)}=({ftex(half(fs))})^2={r}^2$。')
    odd = [p for p, e in fs.items() if e % 2]
    return V(rf'判斷 ${ftex(fs)}$ 是不是完全平方數；如果是，寫成某個整數的平方。', '不是', rf'質因數 ${odd[0]}$ 的指數是奇數，不能平分成一模一樣的兩組，所以不是完全平方數。')


def c_frac(p, q, note=''):
    return V(rf'求 $\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}$ 的值。', rf'$\dfrac{{{p}}}{{{q}}}$',
             rf'${p * p}={ftex(factorint(p * p))}$、${q * q}={ftex(factorint(q * q))}$，$\sqrt{{\dfrac{{{p * p}}}{{{q * q}}}}}=\dfrac{{{p}}}{{{q}}}$。' + note, 2)


def c_exp(p, q, r_):
    fs = factorint(r_)
    a = 2 * fs.get(p, 0)
    assert set(fs) <= {p, q} and fs.get(q, 0) == 1 and a > 0
    return V(rf'若 $\sqrt{{{p}^a\times{q}^2}}={r_}$，求 $a$。', f'$a={a}$', rf'${r_}={ftex(fs)}$，${r_}^2={ftex({k: 2 * e for k, e in fs.items()})}$，所以 $a={a}$。')


C_SLOTS = [
    ('q1', 0, [c_std({2: 2, 3: 2, 5: 2, 7: 2}), c_std({2: 4, 7: 2, 11: 2}), c_std({2: 4, 3: 2, 5: 2}), c_std({2: 2, 5: 4}), c_std({3: 2, 7: 4})]),
    ('q2', 0, [c_big(9025), c_big(10404), c_big(1764), c_big(11664), c_big(3136), c_big(160000)]),
    ('q3', 1, [c_dec('13.69'), c_dec('21.16'), c_dec('2.89'), c_dec('5.29'), c_dec('0.64')]),
    ('q4', 0, [c_group({2: 4, 3: 2, 11: 2}), c_group({2: 2, 3: 6}), c_group({2: 2, 3: 2, 11: 2}), c_group({3: 4, 7: 2}), c_group({3: 2, 13: 2})]),
    ('q5', 0, [c_is_sq({2: 4, 23: 2}), c_is_sq({2: 3, 3: 2}), c_is_sq({3: 2, 5: 4}), c_is_sq({2: 1, 7: 4}), c_is_sq({2: 2, 41: 2})]),
    ('q6', 0, [c_big(9409), c_big(3364), c_big(4225), c_big(3025, bk(125)), c_big(9801)]),
    ('q7', 1, [c_frac(18, 25), c_frac(14, 17), c_frac(20, 27), c_frac(27, 31, bk(133)), c_frac(21, 26)]),
    ('q8', 1, [b_mixed(1, 56, 169), b_mixed(2, 14, 25), b_mixed(1, 17, 64), b_mixed(4, 21, 25), b_mixed(1, 40, 81)]),
    ('q9', 1, [c_dec('90.25', '', True), c_dec('20.25', '', True), c_dec('12.96', '', True), c_dec('1.69', '', True), c_dec('5.76', bk(123), True)]),
    ('q10', 0, [c_exp(2, 11, 176), c_exp(2, 7, 112), c_exp(2, 3, 96), c_exp(7, 2, 98), c_exp(3, 5, 135)]),
]


# ───────── 2-1(4) ─────────
def d_ints(n, note=''):
    lo, hi = L.lohi(sqrt(n))
    return V(rf'$\sqrt{{{n}}}$ 介於哪兩個連續整數之間？寫出理由。', rf'${lo}<\sqrt{{{n}}}<{hi}$', rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$，所以 ${lo}<\sqrt{{{n}}}<{hi}$。' + note)


def d_tenths(n, note=''):
    t = L.floor1(sqrt(n))
    t2 = t + R(1, 10)
    return V(rf'已知 $({dec(t)})^2={dec(t * t, 2)}$、$({dec(t2)})^2={dec(t2 * t2, 2)}$，$\sqrt{{{n}}}$ 介於哪兩個連續一位小數之間？',
             rf'${dec(t)}<\sqrt{{{n}}}<{dec(t2)}$', rf'${dec(t * t, 2)}<{n}<{dec(t2 * t2, 2)}$，所以 ${dec(t)}<\sqrt{{{n}}}<{dec(t2)}$。' + note)


def d_mid(n, note=''):
    m = L.floor1(sqrt(n)) + R(5, 100)
    r = rel(sqrt(n), m)
    return V(rf'已知 $({dec(m, 2)})^2={dec(m * m, 4)}$，比較 $\sqrt{{{n}}}$ 和 ${dec(m, 2)}$ 的大小（填 ＞ 或 ＜），並說明理由。', rf'$\sqrt{{{n}}}{r}{dec(m, 2)}$',
             rf'${dec(m * m, 4)}{">" if m * m > n else "<"}{n}=(\sqrt{{{n}}})^2$，平方大的那個數比較大，所以 $\sqrt{{{n}}}{r}{dec(m, 2)}$。' + note)


def d_round(n, note=''):
    v = sqrt(n)
    lo, hi = L.lohi(v)
    t = L.floor1(v)
    m = t + R(5, 100)
    r = L.round1(v)
    return V(rf'用十分逼近法求 $\sqrt{{{n}}}$ 的近似值，四捨五入到小數點後第一位（可以用計算機算平方）。', rf'$\sqrt{{{n}}}\fallingdotseq{dec(r)}$',
             rf'${lo}<\sqrt{{{n}}}<{hi}$；$({dec(t)})^2={dec(t * t, 2)}$、$({dec(t + R(1, 10))})^2={dec((t + R(1, 10)) ** 2, 2)}$，${dec(t)}<\sqrt{{{n}}}<{dec(t + R(1, 10))}$；'
             rf'$({dec(m, 2)})^2={dec(m * m, 4)}{">" if m * m > n else "<"}{n}$，所以 $\sqrt{{{n}}}\fallingdotseq{dec(r)}$。' + note, 2)


def d_big(n, note=''):
    lo, hi = L.lohi(sqrt(n))
    return V(rf'不用計算機，判斷 $\sqrt{{{n}}}$ 介於哪兩個連續整數之間，並寫出理由。', rf'${lo}<\sqrt{{{n}}}<{hi}$', rf'${lo}^2={lo * lo}<{n}<{hi * hi}={hi}^2$。' + note)


def d_calc(n, note=''):
    v = sqrt(val(n))
    assert v.is_rational
    return V(rf'用計算機求 $\sqrt{{{n}}}$ 的值，並驗算。', f'${dec(v) if not v.is_Integer else v}$', rf'螢幕顯示 ${dec(v) if not v.is_Integer else v}$；驗算 $({dec(v) if not v.is_Integer else v})^2={n}$，是真值。' + note)


def d_near(n):
    v = sqrt(n)
    r = L.round1(v)
    t = L.floor1(v)
    m = t + R(5, 100)
    return V(rf'求最接近 $\sqrt{{{n}}}$ 的一位小數，並說明理由（可以用計算機算平方）。', f'${dec(r)}$',
             rf'$({dec(t)})^2={dec(t * t, 2)}<{n}<{dec((t + R(1, 10)) ** 2, 2)}=({dec(t + R(1, 10))})^2$，又 $({dec(m, 2)})^2={dec(m * m, 4)}{">" if m * m > n else "<"}{n}$，最接近的是 ${dec(r)}$。', 2)


def d_int(n, note=''):
    lo = int(floor(sqrt(n)))
    return V(rf'求 $\sqrt{{{n}}}$ 的整數部分。', f'${lo}$', rf'${lo}^2={lo * lo}<{n}<{(lo + 1) ** 2}={lo + 1}^2$，$\sqrt{{{n}}}={lo}.\cdots$，整數部分是 ${lo}$。' + note)


def d_back(r):
    rv = val(r)
    lo, hi = rv - R(5, 100), rv + R(5, 100)
    cands = [n for n in range(1, 200) if L.round1(sqrt(n)) == rv]
    assert len(cands) == 1, (r, cands)
    return V(rf'若 $\sqrt{{N}}$ 四捨五入到小數點後第一位是 ${r}$，且 $N$ 是正整數，求 $N$。', f'$N={cands[0]}$',
             rf'$\sqrt{{N}}$ 在 ${dec(lo, 2)}$ 和 ${dec(hi, 2)}$ 之間：$({dec(lo, 2)})^2={dec(lo * lo, 4)}<N<{dec(hi * hi, 4)}=({dec(hi, 2)})^2$，正整數只有 ${cands[0]}$。', 2)


def d_cround(n, note=''):
    v = sqrt(n)
    return V(rf'用計算機求 $\sqrt{{{n}}}$ 的近似值（四捨五入到小數點後第一位）。', rf'$\sqrt{{{n}}}\fallingdotseq{dec(L.round1(v))}$',
             rf'螢幕顯示 ${int(floor(v * 10 ** 6)) // 10 ** 6}.{int(floor(v * 10 ** 6)) % 10 ** 6:06d}\cdots$，第二位決定捨去或進位：$\sqrt{{{n}}}\fallingdotseq{dec(L.round1(v))}$。' + note)


D_SLOTS = [
    ('q1', 0, [d_ints(78), d_ints(63), d_ints(300), d_ints(500), d_ints(90)]),
    ('q2', 0, [d_tenths(134), d_tenths(152), d_tenths(128), d_tenths(145), d_tenths(110)]),
    ('q3', 1, [d_mid(61), d_mid(71), d_mid(42), d_mid(45), d_mid(27)]),
    ('q4', 1, [d_round(126), d_round(11, src(71, '自我評量第 4 題 (4)')), d_round(28), d_round(33), d_round(44)]),
    ('q5', 0, [d_big(2022, f'（{GUIDE_P} p.126 111 會考第 6 題）'), d_big(1500), d_big(3000), d_big(800), d_big(5000)]),
    ('q6', 2, [d_calc('62.41'), d_calc('7225'), d_calc('1849'), d_calc('3481'), d_calc('5329')]),
    ('q7', 1, [d_near(55), d_near(31), d_near(66), d_near(95), d_near(77)]),
    ('q8', 0, [d_int(120), d_int(130), d_int(260), d_int(111), d_int(75)]),
    ('q9', 1, [d_back('4.7'), d_back('3.2'), d_back('5.4'), d_back('6.3'), d_back('2.8')]),
    ('q10', 2, [d_cround(610), d_cround(170), d_cround(370), d_cround(555), d_cround(820)]),
]


# ───────── 2-1(5) ─────────
def pm_tex(v):
    return rf'\pm{t_(v)}' if not (v.is_Rational and '.' in str(v)) else rf'\pm{t_(v)}'


def e_roots(s, note='', show_dec=False):
    v = val(s)
    r = sqrt(v)
    rs = dec(r) if show_dec else show(r)
    head = tex(s)
    return V(rf'求 ${head}$ 的平方根。', rf'${tex("±" + rs)}$', rf'$({tex(rs)})^2={head}$、$(-{tex(rs)})^2={head}$，所以 ${head}$ 的平方根是 ${tex("±" + rs)}$。' + note)


def e_neg(n, note=''):
    return V(rf'求 ${n}$ 的負平方根。', rf'$-\sqrt{{{n}}}$', rf'${n}$ 的平方根是 $\pm\sqrt{{{n}}}$，負的是 $-\sqrt{{{n}}}$。' + note)


def e_mixed(m, p, q, note=''):
    num = m * q + p
    a, b = int(sqrt(num)), int(sqrt(q))
    assert a * a == num and b * b == q
    return V(rf'求 ${m}\dfrac{{{p}}}{{{q}}}$ 的正平方根。', rf'$\dfrac{{{a}}}{{{b}}}$',
             rf'${m}\dfrac{{{p}}}{{{q}}}=\dfrac{{{num}}}{{{q}}}$，平方根是 $\pm\sqrt{{\left(\dfrac{{{a}}}{{{b}}}\right)^2}}=\pm\dfrac{{{a}}}{{{b}}}$，正的是 $\dfrac{{{a}}}{{{b}}}$。' + note)


def e_judge(b_, n, note=''):
    bv, nv = val(b_), val(n)
    sq = bv * bv
    ok = sq == nv
    sqt = dec(sq, 4) if '.' in str(b_) else show(sq)
    return V(rf'判別 ${tex(b_)}$ 是不是 ${tex(n)}$ 的平方根，並說明理由。', '是' if ok else '不是',
             rf'$({tex(b_)})^2={tex(sqt)}$' + (rf'，等於 ${tex(n)}$，所以是 ${tex(n)}$ 的平方根。' if ok else rf'，不等於 ${tex(n)}$，所以不是 ${tex(n)}$ 的平方根。') + note)


def e_negsq(s, note=''):
    return V(rf'求 $(-\sqrt{{{s}}})^2$ 的值。', f'${tex(s)}$', rf'$(-\sqrt{{{s}}})\times(-\sqrt{{{s}}})={tex(s)}$。' + note)


def e_tf(claim, ok, fix, why, note=''):
    return V(rf'判斷下列敘述是否正確；錯誤的請改正：{claim}', '正確' if ok else f'錯誤，{fix}', why + note)


def e_diff(s, show_dec=False):
    v = val(s)
    r = sqrt(v)
    f = (lambda z: dec(z)) if show_dec else show
    return V(rf'${tex(s)}$ 的兩個平方根，大的減去小的，差是多少？', f'${tex(f(2 * r))}$', rf'平方根是 $\pm{tex(f(r))}$，${tex(f(r))}-(-{tex(f(r))})={tex(f(2 * r))}$。')


def e_std(fs, note=''):
    r = prod(half(fs))
    return V(rf'求 ${ftex(fs)}$ 的平方根。', rf'$\pm{r}$', rf'${ftex(fs)}=({ftex(half(fs))})^2={r}^2$，平方根是 $\pm{r}$。' + note)


assert sqrt(900) == 30 and (-3) ** 2 == 9 and (-71) ** 2 == 5041 and R(32, 10) ** 2 == R(1024, 100) and sqrt(sqrt(400)) ** 2 == 20 and 20 ** 2 != sqrt(400)
E_SLOTS = [
    ('q1', 1, [e_roots('113'), e_roots('6400'), e_roots('11236'), e_roots('0.04', '', True), e_roots('122')]),
    ('q2', 1, [e_neg(69), e_neg(22), e_neg(38), e_neg(73), e_neg(10, src(70, '重點回顧'))]),
    ('q3', 1, [e_roots('49/121'), e_roots('16/81'), e_roots('49/64'), e_roots('81/49'), e_roots('25/144')]),
    ('q4', 1, [e_roots('27.04', '', True), e_roots('17.64', '', True), e_roots('43.56', '', True), e_roots('7.84', '', True), e_roots('51.84', '', True)]),
    ('q5', 1, [e_mixed(1, 15, 49), e_mixed(2, 46, 49), e_mixed(1, 9, 16, src(72, '自我評量第 6 題 (2)')), e_mixed(2, 23, 49), e_mixed(3, 13, 36)]),
    ('q6', 0, [e_judge('-77', '5929'), e_judge('-87', '7569'), e_judge('-91', '8281'), e_judge('14', '98'), e_judge('-0.13', '0.0169')]),
    ('q7', 0, [e_negsq('18', src(71, '自我評量第 1 題 (1)')), e_negsq('1.3', src(71, '自我評量第 1 題 (4)')), e_negsq('83'), e_negsq('86'), e_negsq('1.7')]),
    ('q8', 2, [e_tf(r'「$\sqrt{900}=\pm30$」', False, r'$\sqrt{900}=30$', r'$\sqrt{900}$ 只表示正的那一個，$\sqrt{900}=30$；$900$ 的平方根才是 $\pm30$。'),
               e_tf(r'「$9$ 的平方根只有 $3$」', False, r'$9$ 的平方根是 $\pm3$', r'$3^2=9$、$(-3)^2=9$，$9$ 的平方根有 $\pm3$ 兩個。'),
               e_tf(r'「$10.24$ 的平方根只有 $3.2$」', False, r'$10.24$ 的平方根是 $\pm3.2$', r'$3.2^2=10.24$、$(-3.2)^2=10.24$，平方根有兩個。'),
               e_tf(r'「$-71$ 是 $5041$ 的平方根」', True, '', r'$(-71)^2=5041$，所以正確（$-71$ 是 $5041$ 的負平方根）。'),
               e_tf(r'「$\sqrt{176400}$ 的平方根是 $\pm420$」', False, r'$\sqrt{176400}$ 的平方根是 $\pm\sqrt{420}$', r'$\sqrt{176400}=420$，$420$ 的平方根是 $\pm\sqrt{420}$。')]),
    ('q9', 1, [e_diff('1225'), e_diff('16641'), e_diff('0.36', True), e_diff('4900'), e_diff('0.25', True)]),
    ('q10', 1, [e_std({2: 2, 7: 2, 11: 2}), e_std({3: 2, 5: 2, 11: 2}), e_std({3: 2, 7: 2, 11: 2}), e_std({2: 6, 11: 2}), e_std({3: 2, 23: 2})]),
]


# ───────── 2-1(6) ─────────
def lin(p, q):
    return f'{p if p != 1 else ""}x{"+" if q > 0 else "-"}{abs(q)}'


def f_pos(s, note=''):
    v = val(s)
    sq = dec(v * v, 2) if '.' in s else show(v * v)
    return V(rf'若 ${tex(s)}$ 是 $a$ 的正平方根，求 $a$。', f'$a={tex(sq)}$', rf'$a=({tex(s)})^2={tex(sq)}$。' + note)


def f_neg(s, note=''):
    v = val(s)
    sq = dec(v * v, 2) if '.' in s else show(v * v)
    return V(rf'若 $-{tex(s)}$ 是 $a$ 的負平方根，求 $a$。', f'$a={tex(sq)}$', rf'$a=(-{tex(s)})^2={tex(sq)}$。' + note)


def f_lin(root, p, q, kind, note=''):
    rv = abs(root)
    want = solve(p * x + q - rv * rv, x)[0]
    word = {'pos': '正平方根', 'neg': '負平方根', 'pm': '平方根'}[kind]
    rt = {'pos': str(root), 'neg': str(root), 'pm': rf'\pm{rv}'}[kind]
    return V(rf'若 ${rt}$ 是 ${lin(p, q)}$ 的{word}，求 $x$。', f'$x={t_(want)}$',
             rf'${lin(p, q)}=({rt})^2={rv * rv}$，${p if p != 1 else ""}x={rv * rv - q}$，$x={t_(want)}$。' + note, 2)


def f_between(s, note=''):
    v = sqrt(val(s))
    lo, hi = L.lohi(v)
    return V(rf'若 $a$ 是 ${s}$ 的正平方根，$a$ 介於哪兩個連續整數之間？', f'${lo}<a<{hi}$', rf'${lo}^2={lo * lo}<{s}<{hi * hi}={hi}^2$，所以 ${lo}<a<{hi}$。' + note)


def f_combo(m, k):
    return V(rf'求 $(-\sqrt{{{m}}})^2+\sqrt{{(-{k})^2}}$ 的值。', f'${m + k}$', rf'$(-\sqrt{{{m}}})^2={m}$，$\sqrt{{(-{k})^2}}={k}$，和是 ${m + k}$。')


def f_near(n, note=''):
    v = sqrt(n)
    lo = int(v)
    near = lo if v - lo < R(1, 2) else lo + 1
    h = R(2 * lo + 1, 2)
    return V(rf'求最接近 ${n}$ 的正平方根的整數，並說明理由。', f'${near}$',
             rf'${lo}^2={lo * lo}<{n}<{(lo + 1) ** 2}={lo + 1}^2$，又 $({dec(h)})^2={dec(h * h, 2)}{">" if h * h > n else "<"}{n}$，所以最接近的整數是 ${near}$。' + note)


def f_two(r, q1, q2):
    xv = r * r - q1
    t = xv + q2
    s = int(sqrt(t))
    assert s * s == t
    return V(rf'若 ${r}$ 是 $x{"+" if q1 > 0 else "-"}{abs(q1)}$ 的正平方根，求 $x{"+" if q2 > 0 else "-"}{abs(q2)}$ 的平方根。', rf'$\pm{s}$',
             rf'$x{"+" if q1 > 0 else "-"}{abs(q1)}={r * r}$，$x={xv}$；$x{"+" if q2 > 0 else "-"}{abs(q2)}={t}$，平方根是 $\pm{s}$。', 2)


assert sqrt(50) ** 2 == 50 and sqrt(100) == 10 and (R(43, 4)) ** 2 != R(169, 16) and (-64) ** 2 != sqrt(4096) and sqrt(4096) == 64
F_SLOTS = [
    ('q1', 0, [f_pos('127'), f_pos('62'), f_pos('3.1'), f_pos('2/7'), f_pos('2/9')]),
    ('q2', 0, [f_neg('5', src(69, '隨堂 1')), f_neg('67'), f_neg('72'), f_neg('6.1'), f_neg('2.7')]),
    ('q3', 0, [f_lin(7, 2, -5, 'pos'), f_lin(13, 2, 1, 'pos'), f_lin(5, 2, 3, 'pos'), f_lin(8, 2, -4, 'pos'), f_lin(4, 5, 1, 'pos')]),
    ('q4', 0, [f_lin(-9, 8, 1, 'neg'), f_lin(-6, 4, -8, 'neg'), f_lin(-4, 3, 1, 'neg'), f_lin(-10, 5, 25, 'neg'), f_lin(-7, 2, 1, 'neg')]),
    ('q5', 0, [f_lin(13, 3, -2, 'pm'), f_lin(7, 2, 5, 'pm'), f_lin(9, 3, -6, 'pm'), f_lin(12, 4, -4, 'pm'), f_lin(11, 2, -1, 'pm')]),
    ('q6', 1, [e_tf(r'「$(\sqrt{118})^2=118$」', True, '', r'$(\sqrt{a})^2=a$，所以正確。'),
               e_tf(r'「$\sqrt{196}=\pm14$」', False, r'$\sqrt{196}=14$', r'$\sqrt{196}$ 只表示正的 $14$；$196$ 的平方根才是 $\pm14$。', f'（改自 {GUIDE_P} p.132 數問速答 (2)）'),
               e_tf(r'「$11\dfrac{1}{9}$ 的平方根為 $11\dfrac{1}{3}$ 和 $-11\dfrac{1}{3}$」', False, r'平方根是 $\pm\dfrac{10}{3}$', r'$11\dfrac{1}{9}=\dfrac{100}{9}$，平方根是 $\pm\dfrac{10}{3}$；$\left(11\dfrac{1}{3}\right)^2=\dfrac{1156}{9}$。', f'（改自 {GUIDE_P} p.132 數問速答 (3)）'),
               e_tf(r'「$101$ 的正平方根為 $\sqrt{101}$」', True, '', r'$101$ 的平方根是 $\pm\sqrt{101}$，正的是 $\sqrt{101}$，所以正確。', f'（改自 {GUIDE_P} p.132 數問速答 (4)）'),
               e_tf(r'「$\sqrt{4096}$ 的負平方根為 $-64$」', False, r'$\sqrt{4096}$ 的負平方根是 $-8$', r'$\sqrt{4096}=64$，$64$ 的負平方根是 $-8$。', f'（改自 {GUIDE_P} p.132 數問速答 (5)）')]),
    ('q7', 0, [f_between('150.3'), f_between('120.5'), f_between('50.2'), f_between('300.8'), f_between('600.5')]),
    ('q8', 0, [f_combo(68, 3), f_combo(34, 29), f_combo(79, 2), f_combo(82, 34), f_combo(91, 36)]),
    ('q9', 1, [f_near(450, bk(129)), f_near(310), f_near(220), f_near(600), f_near(1000)]),
    ('q10', 2, [f_two(4, -3, 6), f_two(3, 1, 8), f_two(6, -5, 8), f_two(5, -4, 7), f_two(11, 2, 25)]),
]

# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-2-1a': {'a-recall': [[], [], []], 'a-def': [['q1'], ['q3']], 'a-def-practice': [['q1'], ['q2'], ['q1']], 'a-ex1': [['q3'], ['q4']],
                'a-ex1-practice': [['q3'], ['q4'], ['q5']], 'a-compare': [['q8'], ['q8']]},
    'g8-2-1b': {'b-recall': [[], [], []], 'b-def': [['q1'], ['q2']], 'b-ex2': [['q1'], ['q3']], 'b-ex2-practice': [['q2'], ['q5'], ['q8']],
                'b-neg': [['q4'], ['q4']], 'b-perfect-practice': [['q5'], ['q5'], ['q5']], 'b-go': [['q7'], ['q7']]},
    'g8-2-1c': {'c-recall': [[], [], []], 'c-method': [['q1'], ['q1']], 'c-ex3': [['q2'], ['q1'], ['q3']], 'c-ex3-practice': [['q2'], ['q1'], ['q3']],
                'c-mix': [[], ['q2'], ['q9']]},
    'g8-2-1d': {'d-recall': [[], ['q1'], []], 'd-table': [[], [], ['q2']], 'd-steps': [[], ['q4']], 'd-practice': [['q1'], ['q2'], ['q4']],
                'd-calc': [['q6'], ['q10'], ['q6']]},
    'g8-2-1e': {'e-recall': [[], [], []], 'e-def': [['q7'], ['q2']], 'e-rule': [['q2'], []], 'e-ex4': [['q2'], ['q1'], ['q5']],
                'e-ex4-practice': [['q1'], ['q1'], ['q5']], 'e-mix': [['q4'], ['q4'], ['q10']]},
    'g8-2-1f': {'f-recall': [[], [], []], 'f-ex5': [['q1'], ['q4']], 'f-ex5-practice': [['q2'], ['q3'], ['q5']], 'f-mix': [['q8'], ['q8'], ['q7']]},
}
ACTS = {
    'g8-2-1a': {'a-def': ['q1', 'q3'], 'a-def-practice': ['q1', 'q2'], 'a-ex1': ['q3', 'q4'], 'a-ex1-faded': ['q4'], 'a-ex1-practice': ['q3', 'q4', 'q5'],
                'a-compare': ['q8'], 'a-compare-practice': ['q6', 'q7'], 'a-error': ['q7'], 'a-exit': ['q1'], 'a-explore': ['q1'], 'a-predict': ['q1']},
    'g8-2-1b': {'b-predict': ['q1'], 'b-square': ['q7'], 'b-def': ['q1', 'q2'], 'b-ex2': ['q1', 'q3'], 'b-ex2-faded': ['q3'], 'b-ex2-practice': ['q2', 'q5', 'q8'],
                'b-neg': ['q4'], 'b-perfect': ['q6'], 'b-perfect-practice': ['q5'], 'b-go': ['q7'], 'b-error': ['q8'], 'b-exit': ['q1']},
    'g8-2-1c': {'c-predict': ['q2'], 'c-group': ['q4'], 'c-method': ['q1'], 'c-ex3': ['q2', 'q1', 'q3'], 'c-ex3-faded': ['q6'], 'c-ex3-practice': ['q2', 'q1', 'q3'],
                'c-mix': ['q2', 'q9'], 'c-error': ['q3'], 'c-exit': ['q2']},
    'g8-2-1d': {'d-recall': ['q1'], 'd-predict': ['q4'], 'd-explore': ['q2'], 'd-table': ['q2'], 'd-steps': ['q4'], 'd-faded': ['q4'], 'd-practice': ['q1', 'q2', 'q4'],
                'd-calc': ['q6', 'q10'], 'd-error': ['q4'], 'd-exit': ['q4']},
    'g8-2-1e': {'e-predict': ['q1'], 'e-explore': ['q1'], 'e-def': ['q7', 'q2'], 'e-judge': ['q6'], 'e-rule': ['q2'], 'e-ex4': ['q2', 'q1', 'q5'], 'e-ex4-faded': ['q4'],
                'e-ex4-practice': ['q1', 'q5'], 'e-mix': ['q4', 'q10'], 'e-error': ['q8'], 'e-exit': ['q1']},
    'g8-2-1f': {'f-predict': ['q2'], 'f-explore': ['q4'], 'f-ex5': ['q1', 'q4'], 'f-ex5-faded': ['q3'], 'f-ex5-practice': ['q2', 'q3', 'q5'],
                'f-review': ['q6'], 'f-mix': ['q8', 'q7'], 'f-error': ['q4'], 'f-exit': ['q2']},
}
P5, C1 = ['n-IV-5'], ['N-8-1']
PD, CD = ['n-IV-6', 'n-IV-9'], ['N-8-2']
LESSONS = [
    ('g8-2-1a', '2-1(1) 根號與 √a 的意義', f'八上課本 2-1 p.58–60（探索活動、√a 的意義、例 1、比大小與隨堂）、p.71 自我評量第 1、2 題；{GUIDE}；{GUIDE_P} 第 15–17 頁（課本 p.58「對應學習內容 N-8-1」）', A_SLOTS, P5, C1),
    ('g8-2-1b', '2-1(2) √(a²) 的值與完全平方數', f'八上課本 2-1 p.61–62（例 2、補給站、完全平方數與隨堂）、p.71 自我評量第 3 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 18–19 頁', B_SLOTS, P5, C1),
    ('g8-2-1c', '2-1(3) 利用質因數分解求根號的值', f'八上課本 2-1 p.63（例 3 與隨堂）、p.71 自我評量第 3 題 (3)(4)；{GUIDE}；{GUIDE_P} 第 20 頁', C_SLOTS, P5, C1),
    ('g8-2-1d', '2-1(4) 十分逼近法與計算機', f'八上課本 2-1 p.64–66（十分逼近法、隨堂、計算機）、p.71–72 自我評量第 4、5 題；{GUIDE}；{GUIDE_P} 第 21–23 頁（課本 p.64「對應學習內容 N-8-2」）', D_SLOTS, PD, CD),
    ('g8-2-1e', '2-1(5) 平方根的意義', f'八上課本 2-1 p.67–68（平方根的意義、例 4 與隨堂）、p.72 自我評量第 6 題；{GUIDE}；{GUIDE_P} 第 24–25 頁', E_SLOTS, P5, C1),
    ('g8-2-1f', '2-1(6) 平方根的應用與總複習', f'八上課本 2-1 p.69–72（例 5 與隨堂、重點回顧、自我評量）；{GUIDE}；{GUIDE_P} 第 26–29 頁', F_SLOTS, P5, C1),
]
# 第 4 堂的整數部分、估計大數也對到 N-8-2；其餘題位用該堂的代碼


def build():
    total = 0
    for lid, title, source, slots, perf, cont in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        les = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
        n_obj = len(les['objectives'])
        slide_ids = {s['id']: s for s in les['slides']}
        for sid_, its in ITEM_LINKS[lid].items():
            assert sid_ in slide_ids and len(its) == len(slide_ids[sid_]['activity'].get('items', [])), f'{lid} {sid_} 的小題對應數量不對'
        out_slots = []
        stems_all = []
        for sid, obj, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            assert 0 <= obj < n_obj
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            stems_all += stems
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=perf, content=cont, variants=variants))
        assert len(set(stems_all)) == len(stems_all), f'{lid}：不同題位有相同的題目'
        out = dict(lessonId=lid, section='8-2-1', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in perf], content=[dict(code=c, text=CODES[c][1]) for c in cont]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
