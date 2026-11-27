r"""1-1(3) 差的平方公式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-1c.py
範圍：1-1(1)(2) 分配律、和的平方＋這一堂（課本 1-1 p.14–15）：(a−b)²＝a²−2ab＋b²（剪色紙、分配律推導）、
拆成整十整百的差求平方（含小數）、把 a²−2ab＋b² 合成 (a−b)²、完全平方公式的判斷與綜合（備課用書 p.63 會考觀測站的反推題）。
不用平方差公式（1-1(4)），所以題目不出現 (a＋b)(a−b)、a²−b² 的算法，誘答選項也不用平方差的寫法（a²−b² 只當「錯把差的平方寫成…」的誘答值出現在選項的數值裡）。
錯誤選項是常見錯法：最後一項寫成 −b²、漏掉 2ab、中間項不乘 2、小數平方的位數錯。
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


# ───────── 1. 差的平方求值 ─────────
def sq_diff(a, b):
    n = a - b
    want = n * n
    return value(rf'利用差的平方公式，${n}^2$ 的值是多少？', want,
                 npick(want, [a * a - b * b, a * a - 2 * a * b - b * b, a * a - a * b + b * b]),
                 rf'${n}^2=({a}-{b})^2={a}^2-2\times{a}\times{b}+{b}^2={a * a}-{2 * a * b}+{b * b}={want}$。最後一項是 $+{b}^2$。')


# ───────── 2. 合成 (a−b)² ─────────
def combine(a, b):
    want = (a - b) ** 2
    return value(rf'利用差的平方公式，${a}^2-2\times{a}\times{b}+{b}^2$ 的值是多少？', want,
                 npick(want, [(a + b) ** 2, a * a - b * b, (a - b) * 2]),
                 rf'這是 $a^2-2ab+b^2$ 的樣子（$a={a}$、$b={b}$），合成 $({a}-{b})^2={a - b}^2={want}$。')


# ───────── 3. 小數 ─────────
def dec_sq(a, b):
    a, b = Q(a), Q(b)
    n = a - b
    want = n * n
    return value(rf'利用差的平方公式，$({tex(n)})^2$ 的值是多少？', want,
                 npick(want, [a * a - b * b, a * a - 2 * a * b + 10 * b, a * a - a * b + b * b]),
                 rf'$({tex(a)}-{tex(b)})^2={tex(a)}^2-2\times{tex(a)}\times{tex(b)}+({tex(b)})^2={tex(a * a)}-{tex(2 * a * b)}+{tex(b * b)}={tex(want)}$。注意 $({tex(b)})^2={tex(b * b)}$。')


# ───────── 4. 哪一個等於 (a−b)² ─────────
def which_eq(a, b):
    want = R((a - b) ** 2)
    opts = [(rf'${a}^2-2\times{a}\times{b}+{b}^2$', want, R(a * a - 2 * a * b + b * b)),
            (rf'${a}^2-{b}^2$', want, R(a * a - b * b)),
            (rf'${a}^2-2\times{a}\times{b}-{b}^2$', want, R(a * a - 2 * a * b - b * b)),
            (rf'${a}^2+2\times{a}\times{b}+{b}^2$', want, R(a * a + 2 * a * b + b * b))]
    return statement(rf'下列哪一個等於 $({a}-{b})^2$？', opts,
                     rf'差的平方公式：$({a}-{b})^2={a}^2-2\times{a}\times{b}+{b}^2$。中間項是減，最後一項是 $(-{b})\times(-{b})=+{b}^2$。')


# ───────── 5. 反推 x（備課用書 p.63） ─────────
def find_x(a, b):
    n = a - b
    want = b
    return value(rf'若 ${n}^2={a}^2-2\times{a}\times x+{b}^2$，則 $x$ 是多少？', want,
                 npick(want, [2 * b, -b, a - b]),
                 rf'${n}=({a}-{b})$，$({a}-{b})^2={a}^2-2\times{a}\times{b}+{b}^2$，所以 $x={b}$。')


# ───────── 6. 反推 k（備課用書 p.63） ─────────
def find_k(a, b):
    a, b = Q(a), Q(b)
    n = a - b
    want = 2 * a * b
    return value(rf'若 $({tex(n)})^2={tex(a)}^2-k+({tex(b)})^2$，則 $k$ 是多少？', want,
                 npick(want, [a * b, b * b, 2 * b]),
                 rf'$({tex(a)}-{tex(b)})^2={tex(a)}^2-2\times{tex(a)}\times{tex(b)}+({tex(b)})^2$，所以 $k=2\times{tex(a)}\times{tex(b)}={tex(want)}$。')


# ───────── 7. 和的平方＋差的平方 ─────────
def sum_two(a, b):
    want = (a + b) ** 2 + (a - b) ** 2
    return value(rf'利用完全平方公式，${a + b}^2+{a - b}^2$ 的值是多少？', want,
                 npick(want, [2 * a * a, 2 * a * a + b * b, 2 * a * a + 4 * a * b]),
                 rf'${a + b}^2=({a}+{b})^2={a * a}+{2 * a * b}+{b * b}$，${a - b}^2=({a}-{b})^2={a * a}-{2 * a * b}+{b * b}$；中間項一加一減抵消，和是 ${2 * a * a}+{2 * b * b}={want}$。')


# ───────── 8. 剪色紙（附圖） ─────────
def paper(a, b):
    want = (a - b) ** 2
    item = value(rf'如圖，邊長 ${a}$ 的正方形色紙，沿虛線剪去右邊寬 ${b}$ 的長方形，再剪去下面寬 ${b}$ 的長方形。剩下的正方形面積是多少？', want,
                 npick(want, [a * a - b * b, a * a - 2 * a * b, a * a - 2 * a * b - b * b]),
                 rf'剩下邊長 ${a}-{b}={a - b}$ 的正方形：$({a}-{b})^2={a * a}-{2 * a * b}+{b * b}={want}$。兩條長方形 ${a}\times{b}$ 和 ${b}\times{a - b}$ 合計 ${a * b + b * (a - b)}$，不是 $2\times{a}\times{b}$。')
    return with_figure(item, L.svg_paper(a, b))


# ───────── 9. 判斷敘述 ─────────
def judge(right, w1, w2, w3, note):
    """每個敘述 (tex, 左, 右)；第一個是唯一成立的。"""
    return statement('下列哪一個等式成立？', [right, w1, w2, w3], note)


def eqn(n, rhs_tex, rhs_val):
    return (rf'${n}^2={rhs_tex}$', R(n * n), R(rhs_val))


# ───────── 10. 和的平方－差的平方 ─────────
def sum_minus(a, b):
    want = (a + b) ** 2 - (a - b) ** 2
    return value(rf'利用完全平方公式，$({a}+{b})^2-({a}-{b})^2$ 的值是多少？', want,
                 npick(want, [0, 2 * b * b, 2 * a * b]),
                 rf'$({a}+{b})^2={a}^2+{2 * a * b}+{b}^2$，$({a}-{b})^2={a}^2-{2 * a * b}+{b}^2$，相減只剩 $2\times{2 * a * b}={want}$（就是 $4ab$）。')


SLOTS = [
    slot(1, '差的平方求值', [sq_diff(100, 4), sq_diff(400, 5), sq_diff(200, 1)]),
    slot(2, '合成 (a−b)²', [combine(503, 3), combine(82, 2), combine(1004, 4)]),
    slot(3, '小數的差的平方', [dec_sq(30, '0.1'), dec_sq(8, '0.1'), dec_sq(100, '0.2')]),
    slot(4, '差的平方展開式', [which_eq(600, 2), which_eq(80, 3), which_eq(1000, 6)]),
    slot(5, '反推：x 是多少', [find_x(300, 4), find_x(800, 15), find_x(500, 9)]),
    slot(6, '反推：k 是多少', [find_k(50, '0.2'), find_k(40, '0.1'), find_k(10, '0.3')]),
    slot(7, '和的平方＋差的平方', [sum_two(100, 4), sum_two(50, 2), sum_two(1000, 3)]),
    slot(8, '剪色紙的面積', [paper(30, 4), paper(25, 3), paper(40, 7)]),
    slot(9, '完全平方公式的判斷', [
        # 第 1 次審核：原本第 1 題是 96²，和 q1 的「計算 96²」同卷互給展開式；改用 q1、作業都沒有的底數
        judge(eqn(93, r'100^2-2\times100\times7+7^2', 100**2 - 1400 + 49), eqn(108, r'100^2+100\times8+8^2', 100**2 + 800 + 64),
              eqn(98, r'100^2-2^2', 100**2 - 4), eqn(91, r'100^2-2\times100\times9-9^2', 100**2 - 1800 - 81),
              r'$93=100-7$，差的平方：$100^2-2\times100\times7+7^2$。$108^2$ 的中間項要乘 $2$；$98^2$ 漏了中間項，最後一項也應該是 $+2^2$；$91^2$ 的最後一項是 $+9^2$。'),
        judge(eqn(204, r'200^2+2\times200\times4+4^2', 200**2 + 1600 + 16), eqn(196, r'200^2-2\times200\times4-4^2', 200**2 - 1600 - 16),
              eqn(203, r'200^2+3^2', 200**2 + 9), eqn(198, r'200^2-200\times2+2^2', 200**2 - 400 + 4),
              r'$204=200+4$，和的平方：$200^2+2\times200\times4+4^2$。$196^2$ 的最後一項是 $+4^2$；$203^2$ 漏了中間項；$198^2$ 的中間項要乘 $2$。'),
        # 第 1 次複審：原本 49²＝50²−2×50×1＋1² 就是 d-recall 公布的示範，換成課堂沒有出現過的底數
        judge(eqn(69, r'70^2-2\times70\times1+1^2', 4900 - 140 + 1), eqn(72, r'70^2+70\times2+2^2', 4900 + 140 + 4),
              eqn(68, r'70^2-2\times70\times2-2^2', 4900 - 280 - 4), eqn(73, r'70^2+3^2', 4900 + 9),
              r'$69=70-1$，差的平方：$70^2-2\times70\times1+1^2$。$72^2$ 的中間項要乘 $2$；$68^2$ 的最後一項是 $+2^2$；$73^2$ 漏了中間項。'),
    ]),
    slot(10, '和的平方減差的平方', [sum_minus(100, 3), sum_minus(60, 4), sum_minus(200, 7)]),
]

if __name__ == '__main__':
    export('g8-1-1c', '1-1 乘法公式（3）差的平方公式 課後檢核', '依課本 1-1 p.14–15（差的平方公式、例 3 與隨堂）、備課用書 p.63 會考觀測站的題型自編換數字題', SLOTS)
