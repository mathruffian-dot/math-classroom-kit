r"""1-1(1) 分配律：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-1a.py
範圍：先備 7 上分配律、去括號＋這一堂（課本 1-1 p.8–11）：
a(b＋c)＝ab＋ac、a(b−c)＝ab−ac（面積說明）、拆數成整十整百的和或差求值、衣服搭配、
(a＋b)(c＋d)＝ac＋ad＋bc＋bd（四塊長方形、求值、含減法與帶分數）。
不用和的平方、差的平方、平方差公式（1-1(2) 起），所以題目不出現 (a±b)²、a²−b² 的寫法，誘答選項也不用公式的錯法。
錯誤選項是常見錯法：只乘一項（漏乘）、只寫「頭乘頭、尾乘尾」兩項、正負號錯、加減算錯。
課本例題、隨堂、上課頁面用過的數字都不再出（scripts/quiz-src/g8-1-1-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, raw, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g811lib', HERE / 'g8-1-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, Q, tex, npick = L.R, L.Q, L.tex, L.npick


def sgn(v):
    return f'+{v}' if v >= 0 else f'-{-v}'


# ───────── 1. a(b＋c) ─────────
def dist_plus(a, base, c):
    """a × (base＋c)。"""
    want = a * (base + c)
    return value(rf'利用分配律，${a}\times{base + c}={a}\times({base}+{c})$ 的值是多少？', want,
                 npick(want, [a * base + c, a * base, a * (base - c)]),
                 rf'${a}\times{base}+{a}\times{c}={a * base}+{a * c}={want}$。括號裡的兩項都要乘 ${a}$。')


# ───────── 2. a(b−c) ─────────
def dist_minus(base, c, a):
    """(base−c) × a。"""
    want = (base - c) * a
    return value(rf'利用分配律，${base - c}\times{a}=({base}-{c})\times{a}$ 的值是多少？', want,
                 npick(want, [base * a - c, base * a + c * a, base * a - c * a * 10]),
                 rf'${base}\times{a}-{c}\times{a}={base * a}-{c * a}={want}$。減去的那一項也要乘 ${a}$。')


# ───────── 3. 拆數的方法 ─────────
def split_way(n, k, base, d):
    """n×k，n＝base−d：哪一個寫法正確。"""
    want = n * k
    opts = [(rf'$({base}-{d})\times{k}$', R(want), R((base - d) * k)),
            (rf'${base}\times{k}-{d}$', R(want), R(base * k - d)),
            (rf'$({base}-{d})\times({k}-{d})$', R(want), R((base - d) * (k - d))),
            (rf'${base}\times{k}+{d}\times{k}$', R(want), R(base * k + d * k))]
    return statement(rf'下列哪一個算式的值等於 ${n}\times{k}$？', opts,
                     rf'${n}={base}-{d}$，所以 ${n}\times{k}=({base}-{d})\times{k}={base}\times{k}-{d}\times{k}$。只寫 $-{d}$ 是漏乘了 ${k}$。')


# ───────── 4. (a＋b)(c＋d) 有四項 ─────────
def four_terms(a, b, c, d):
    want = (a + b) * (c + d)
    opts = [(rf'${a}\times{c}+{a}\times{d}+{b}\times{c}+{b}\times{d}$', R(want), R(a * c + a * d + b * c + b * d)),
            (rf'${a}\times{c}+{b}\times{d}$', R(want), R(a * c + b * d)),
            (rf'${a}\times{c}+{a}\times{d}+{b}\times{c}$', R(want), R(a * c + a * d + b * c)),
            (rf'${a}\times{b}+{c}\times{d}$', R(want), R(a * b + c * d))]
    return statement(rf'下列哪一個等於 $({a}+{b})({c}+{d})$？', opts,
                     rf'$({a}+{b})$ 的每一項都要乘 $({c}+{d})$ 的每一項，共四項：${a}\times{c}+{a}\times{d}+{b}\times{c}+{b}\times{d}={want}$。')


# ───────── 5. 搭配問題 ─────────
def outfit(p, q, r, s, wrongs):
    want = (p + q) * (r + s)
    return value(rf'上衣有 ${p}$ 件襯衫、${q}$ 件 T 恤，褲子有 ${r}$ 條長褲、${s}$ 條短褲。上衣和褲子各挑一件來穿，一共有幾種搭配？',
                 want, npick(want, wrongs, ' 種'),
                 rf'上衣 ${p}+{q}={p + q}$ 件、褲子 ${r}+{s}={r + s}$ 條，每一件上衣都能配每一條褲子：$({p}+{q})\times({r}+{s})={want}$ 種'
                 rf'（$={p}\times{r}+{p}\times{s}+{q}\times{r}+{q}\times{s}$）。')


# ───────── 6. 四塊長方形（附圖） ─────────
def four_area(a, b, c, d, ask):
    """ask：'total' 大長方形面積；'bc' 右上那一塊。"""
    if ask == 'total':
        want = (a + b) * (c + d)
        item = value(rf'如圖，大長方形被切成四塊，邊長如圖所示。大長方形的面積是多少？', want,
                     npick(want, [a * c + b * d, (a + b) * (c + d) - b * d, 2 * (a + b + c + d)]),
                     rf'長 ${a}+{b}={a + b}$、寬 ${c}+{d}={c + d}$，面積 ${a + b}\times{c + d}={want}$；也等於四塊相加 ${a * c}+{b * c}+{a * d}+{b * d}={want}$。')
        return with_figure(item, L.svg_four(a, b, c, d))
    want = b * c
    item = value(rf'如圖，大長方形被切成四塊，邊長如圖所示。右上那一塊的面積是多少？', want,
                 npick(want, [a * c, b * d, b + c]),
                 rf'右上那一塊的長是 ${b}$、寬是 ${c}$，面積 ${b}\times{c}={want}$。四塊依序是 ${a}\times{c}$、${b}\times{c}$、${a}\times{d}$、${b}\times{d}$。')
    return with_figure(item, L.svg_four(a, b, c, d, '?'))


# ───────── 7. (a＋b)(c＋d) 求值 ─────────
def prod_plus(a, b, c, d):
    """(a＋b)(c＋d)，a、c 是整十整百。"""
    want = (a + b) * (c + d)
    return value(rf'利用分配律，${a + b}\times{c + d}$ 的值是多少？', want,
                 npick(want, [a * c + b * d, a * c + a * d + b * c, a * c + b * c + b * d]),
                 rf'$({a}+{b})({c}+{d})={a * c}+{a * d}+{b * c}+{b * d}={want}$。四項都要有。')


# ───────── 8. 含減法 ─────────
def prod_minus(a, b, c, d):
    """(a＋b)(c＋d)，b、d 可以是負數（寫成減法）。"""
    want = (a + b) * (c + d)
    t = [a * c, a * d, b * c, b * d]
    wrong_last = a * c + a * d + b * c - b * d  # 最後一項正負號錯
    wrong_mid = a * c - a * d + b * c + b * d if d < 0 else a * c + a * d - b * c + b * d
    return value(rf'利用分配律，${a + b}\times{c + d}=({a}{sgn(b)})({c}{sgn(d)})$ 的值是多少？', want,
                 npick(want, [wrong_last, wrong_mid, a * c + b * d]),
                 '$=' + '+'.join(rf'{par(x)}\times {par(y)}' for x, y in ((a, c), (a, d), (b, c), (b, d)))
                 + rf'={t[0]}{sgn(t[1])}{sgn(t[2])}{sgn(t[3])}={want}$。每一項都帶著自己的正負號。')


def par(v):
    return f'({v})' if v < 0 else str(v)


# ───────── 9. 填空：缺的那一項 ─────────
def missing_term(a, b, c, d):
    want = b * c
    return value(rf'$({a}+{b})({c}+{d})={a}\times{c}+{a}\times{d}+\square+{b}\times{d}$，□ 的值是多少？', want,
                 npick(want, [b * d, a * b, c * d]),
                 rf'四項是「${a}$、${b}$ 各乘 ${c}$、${d}$」：${a}\times{c}$、${a}\times{d}$、${b}\times{c}$、${b}\times{d}$，缺的是 ${b}\times{c}={want}$。')


# ───────── 10. 帶分數 ─────────
def prod_frac(a, b, c, d):
    """(a＋b)(c＋d)，b、d 是分數。"""
    a, b, c, d = Q(a), Q(b), Q(c), Q(d)
    want = (a + b) * (c + d)
    return value(rf'利用分配律，$\left({tex(a)}+{tex(b, "frac")}\right)\left({tex(c)}+{tex(d, "frac")}\right)$ 的值是多少？', want,
                 npick(want, [a * c + b * d, a * c + a * d + b * c, a * c + a * d + b * c + b], mixed='mixed'),
                 rf'$={tex(a * c, 'mixed')}+{tex(a * d, 'mixed')}+{tex(b * c, 'mixed')}+{tex(b * d, 'frac')}={tex(want, 'mixed')}$。')


SLOTS = [
    slot(1, 'a(b＋c) 求值', [dist_plus(37, 100, 1), dist_plus(48, 100, 2), dist_plus(15, 100, 3)]),
    slot(2, 'a(b−c) 求值', [dist_minus(200, 1, 30), dist_minus(50, 1, 12), dist_minus(300, 2, 5)]),
    slot(3, '拆數的方法', [split_way(198, 35, 200, 2), split_way(97, 24, 100, 3), split_way(396, 15, 400, 4)]),
    slot(4, '(a＋b)(c＋d) 的展開', [four_terms(30, 2, 40, 5), four_terms(20, 3, 50, 4), four_terms(60, 1, 10, 7)]),
    slot(5, '搭配問題', [outfit(4, 2, 3, 1, [14, 10, 12]), outfit(3, 5, 2, 2, [16, 12, 30]), outfit(2, 4, 3, 2, [14, 11, 48])]),
    slot(6, '四塊長方形的面積', [four_area(30, 5, 20, 4, 'total'), four_area(25, 6, 18, 5, 'bc'), four_area(40, 7, 30, 6, 'total')]),
    slot(7, '(a＋b)(c＋d) 求值', [prod_plus(30, 1, 200, 5), prod_plus(40, 2, 100, 3), prod_plus(10, 2, 300, 5)]),
    slot(8, '含減法的分配律', [prod_minus(20, -1, 100, -2), prod_minus(30, -1, 100, -3), prod_minus(50, -1, 100, 3)]),
    slot(9, '找出缺的那一項', [missing_term(50, 3, 200, 4), missing_term(70, 4, 300, 6), missing_term(40, 5, 100, 9)]),
    slot(10, '帶分數的分配律', [prod_frac(10, R(1, 2), 20, R(1, 4)), prod_frac(20, R(1, 3), 30, R(1, 2)), prod_frac(40, R(1, 5), 10, R(1, 2))]),
]

if __name__ == '__main__':
    export('g8-1-1a', '1-1 乘法公式（1）分配律 課後檢核', '依課本 1-1 p.8–11（分配律、衣服搭配、(a＋b)(c＋d)、例 1 與隨堂）自編換數字題', SLOTS)
