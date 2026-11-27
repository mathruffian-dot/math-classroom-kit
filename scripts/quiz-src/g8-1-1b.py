r"""1-1(2) 和的平方公式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-1b.py
範圍：1-1(1) 分配律＋這一堂（課本 1-1 p.12–13）：(a＋b)²＝a²＋2ab＋b²（正方形切割圖、分配律推導）、
拆成整十整百的和求平方、把 a²＋2ab＋b² 合成 (a＋b)²、小數與帶分數。
不用差的平方、平方差公式（1-1(3) 起），誘答選項也不出現 a²−2ab＋b²、a²−b² 的寫法。
錯誤選項是常見錯法：漏掉 2ab（a²＋b²）、中間項只寫 ab、小數平方的位數錯、合成時 a＋b 算成 a×b。
課本例題、隨堂、上課頁面用過的數字都不再出（scripts/quiz-src/g8-1-1-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, slot, statement, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g811lib', HERE / 'g8-1-1lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
R, Q, tex, npick = L.R, L.Q, L.tex, L.npick


# ───────── 1. 和的平方求值 ─────────
def sq_sum(a, b):
    n = a + b
    want = n * n
    return value(rf'利用和的平方公式，${n}^2$ 的值是多少？', want,
                 npick(want, [a * a + b * b, a * a + a * b + b * b, a * a + 2 * a * b]),
                 rf'${n}^2=({a}+{b})^2={a}^2+2\times{a}\times{b}+{b}^2={a * a}+{2 * a * b}+{b * b}={want}$。')


# ───────── 2. 合成 (a＋b)² ─────────
def combine(a, b):
    want = (a + b) ** 2
    return value(rf'利用和的平方公式，${a}^2+2\times{a}\times{b}+{b}^2$ 的值是多少？', want,
                 npick(want, [a * a + b * b, (a + b) * 2, (a * b) ** 2]),
                 rf'這是 $a^2+2ab+b^2$ 的樣子（$a={a}$、$b={b}$），合成 $({a}+{b})^2={a + b}^2={want}$。')


# ───────── 3. 哪一個等於 (a＋b)²（漏掉 2ab） ─────────
def which_eq(a, b):
    want = R((a + b) ** 2)
    opts = [(rf'${a}^2+2\times{a}\times{b}+{b}^2$', want, R(a * a + 2 * a * b + b * b)),
            (rf'${a}^2+{b}^2$', want, R(a * a + b * b)),
            (rf'${a}^2+{a}\times{b}+{b}^2$', want, R(a * a + a * b + b * b)),
            (rf'${a}^2+2\times{a}\times{b}$', want, R(a * a + 2 * a * b))]
    return statement(rf'下列哪一個等於 $({a}+{b})^2$？', opts,
                     rf'和的平方公式：$({a}+{b})^2={a}^2+2\times{a}\times{b}+{b}^2$，三項都要有，中間項是 $2$ 倍的乘積。')


# ───────── 4. 正方形切割圖（附圖） ─────────
def square_pic(a, b, ask):
    if ask == 'ab2':
        want = 2 * a * b
        item = value(rf'如圖，邊長 ${a}+{b}$ 的正方形被切成四塊。圖中兩塊深藍色長方形的面積合計是多少？', want,
                     npick(want, [a * b, b * b, a * a + b * b]),
                     rf'每一塊深藍色長方形長 ${a}$、寬 ${b}$，面積 ${a * b}$；兩塊合計 $2\times{a}\times{b}={want}$，就是公式的中間項 $2ab$。')
        return with_figure(item, L.svg_square_split(a, b, shade_ab=True))
    want = (a + b) ** 2
    item = value(rf'如圖，正方形被切成四塊，邊長如圖所示。大正方形的面積是多少？', want,
                 npick(want, [a * a + b * b, a * a + a * b + b * b, 4 * (a + b)]),
                 rf'四塊相加：${a * a}+{a * b}+{a * b}+{b * b}={want}$，也就是 $({a}+{b})^2={a + b}^2$。')
    return with_figure(item, L.svg_square_split(a, b))


# ───────── 5. 2ab 是多少（拆數） ─────────
def two_ab(n, a):
    b = n - a
    want = 2 * a * b
    # 第 1 次審核：只寫 (a+b)²＝a²＋2ab＋b² 時 a、b 不唯一（801＋2 也行），改成指明拆成哪兩個數、問展開後的中間項
    return value(rf'把 ${n}^2$ 寫成 $({a}+{b})^2$，用和的平方公式展開成三項。中間那一項的值是多少？', want,
                 npick(want, [a * b, b * b, 2 * (a + b)]),
                 rf'$({a}+{b})^2={a}^2+2\times{a}\times{b}+{b}^2$，中間項 $2\times{a}\times{b}={want}$。')


# ───────── 6. 填空：中間項 ─────────
def middle(a, b):
    want = 2 * a * b
    return value(rf'$({a}+{b})^2={a}^2+\square+{b}^2$，□ 的值是多少？', want,
                 npick(want, [a * b, b * b, 2 * a + 2 * b]),
                 rf'中間項是 $2\times{a}\times{b}={want}$（兩塊長方形）。')


# ───────── 7. 小數的和的平方 ─────────
def dec_sq(a, b):
    a, b = Q(a), Q(b)
    n = a + b
    want = n * n
    return value(rf'利用和的平方公式，$({tex(n)})^2$ 的值是多少？', want,
                 npick(want, [a * a + b * b, a * a + 2 * a * b + b * 10, a * a + a * b + b * b]),
                 rf'$({tex(a)}+{tex(b)})^2={tex(a)}^2+2\times{tex(a)}\times{tex(b)}+({tex(b)})^2={tex(a * a)}+{tex(2 * a * b)}+{tex(b * b)}={tex(want)}$。注意 $({tex(b)})^2={tex(b * b)}$。')


# ───────── 8. 合成（小數） ─────────
def dec_combine(a, b):
    a, b = Q(a), Q(b)
    want = (a + b) ** 2
    return value(rf'利用和的平方公式，$({tex(a)})^2+2\times{tex(a)}\times{tex(b)}+({tex(b)})^2$ 的值是多少？', want,
                 npick(want, [a * a + b * b, 2 * (a + b), a + b]),
                 rf'合成 $({tex(a)}+{tex(b)})^2={tex(a + b)}^2={tex(want)}$。')


# ───────── 9. (a＋b)² 比 a²＋b² 多多少 ─────────
def more(a, b):
    want = 2 * a * b
    return value(rf'$({a}+{b})^2$ 比 ${a}^2+{b}^2$ 多多少？', want,
                 npick(want, [a * b, 0, b * b]),
                 rf'$({a}+{b})^2={a}^2+2\times{a}\times{b}+{b}^2$，多了中間項 $2\times{a}\times{b}={want}$（兩塊長方形）。')


# ───────── 10. 帶分數的和的平方 ─────────
def frac_sq(a, b):
    a, b = Q(a), Q(b)
    want = (a + b) ** 2
    return value(rf'利用和的平方公式，$\left({a}+{tex(b, "frac")}\right)^2$ 的值是多少？', want,
                 npick(want, [a * a + b * b, a * a + a * b + b * b, a * a + 2 * a * b + b], mixed='mixed'),
                 rf'$={a}^2+2\times{a}\times{tex(b, "frac")}+\left({tex(b, "frac")}\right)^2={a * a}+{tex(2 * a * b, "mixed")}+{tex(b * b, "frac")}={tex(want, "mixed")}$。')


SLOTS = [
    slot(1, '和的平方求值', [sq_sum(100, 6), sq_sum(200, 3), sq_sum(500, 1)]),
    slot(2, '合成 (a＋b)²', [combine(87, 3), combine(595, 5), combine(797, 3)]),
    slot(3, '和的平方展開式', [which_eq(300, 4), which_eq(50, 7), which_eq(600, 3)]),
    slot(4, '正方形切割圖', [square_pic(40, 5, 'ab2'), square_pic(30, 7, 'total'), square_pic(50, 9, 'ab2')]),
    slot(5, '拆數後的 2ab', [two_ab(803, 800), two_ab(65, 60), two_ab(1002, 1000)]),
    slot(6, '填空：中間項', [middle(500, 3), middle(70, 4), middle(900, 2)]),
    slot(7, '小數的和的平方', [dec_sq(20, '0.1'), dec_sq(30, '0.5'), dec_sq(3, '0.02')]),
    slot(8, '合成（小數）', [dec_combine('14.6', '0.4'), dec_combine('15.8', '0.2'), dec_combine('8.6', '0.4')]),
    slot(9, '(a＋b)² 比 a²＋b² 多多少', [more(30, 5), more(60, 9), more(200, 8)]),
    slot(10, '帶分數的和的平方', [frac_sq(20, R(1, 2)), frac_sq(10, R(1, 3)), frac_sq(30, R(1, 4))]),
]

if __name__ == '__main__':
    export('g8-1-1b', '1-1 乘法公式（2）和的平方公式 課後檢核', '依課本 1-1 p.12–13（和的平方公式、例 2 與隨堂）自編換數字題', SLOTS)
