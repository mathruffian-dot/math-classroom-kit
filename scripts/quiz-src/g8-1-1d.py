r"""1-1(4) 平方差公式：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-1-1d.py
範圍：1-1(1)～(3) 分配律、完全平方公式＋這一堂（課本 1-1 p.16–18、自我評量 p.20–21）：
(a＋b)(a−b)＝a²−b²（拼圖、分配律推導）、找出 a、b（Thinking）、兩數相乘與兩個平方相減求值（含小數、帶分數）、
比較面積（例 4）、剪角與邊框的面積（例 5、隨堂）、三角板（自我評量第 4 題）、連連看（自我評量第 2 題 (2)）。
錯誤選項是常見錯法：寫成 a²＋b²、減 b 沒有平方、a、b 找錯、三角形忘了除以 2。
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


# ───────── 1. 兩數相乘 ─────────
def mul(a, b):
    want = (a + b) * (a - b)
    return value(rf'利用平方差公式，${a + b}\times{a - b}$ 的值是多少？', want,
                 npick(want, [a * a + b * b, (a - b) ** 2, a * a - 2 * b * b]),
                 rf'${a + b}\times{a - b}=({a}+{b})({a}-{b})={a}^2-{b}^2={a * a}-{b * b}={want}$。')


# ───────── 2. 兩個平方相減 ─────────
def sqsub(m, n):
    want = m * m - n * n
    return value(rf'利用平方差公式，${m}^2-{n}^2$ 的值是多少？', want,
                 npick(want, [(m - n) ** 2, m - n, (m + n) * (m - n) * 2]),
                 rf'${m}^2-{n}^2=({m}+{n})({m}-{n})={m + n}\times{m - n}={want}$。')


# ───────── 3. 找出 a、b ─────────
def find_ab(p, q, ask):
    a, b = Q(p + q) / 2, Q(p - q) / 2
    want = a if ask == 'a' else b
    wrong = [b, p - q, p + q] if ask == 'a' else [a, p - q, (p - q) / Q(4)]
    # 第 1 次審核：只說 a、b 是正數時答案不唯一（103×97＝9991×1），改成直接令 a＋b、a−b
    return value(rf'用平方差公式計算 ${tex(p)}\times{tex(q)}$，寫成 $(a+b)(a-b)$，令 $a+b={tex(p)}$、$a-b={tex(q)}$，${ask}$ 是多少？', want,
                 npick(want, wrong),
                 rf'$a+b={tex(p)}$、$a-b={tex(q)}$，所以 $a=({tex(p)}+{tex(q)})\div2={tex(a)}$、$b=({tex(p)}-{tex(q)})\div2={tex(b)}$：${tex(p)}\times{tex(q)}={tex(a)}^2-{tex(b)}^2$。')


# ───────── 4. 比較面積（例 4） ─────────
def compare(sq, d):
    w, h = sq + d, sq - d
    want = d * d
    item = value(rf'如圖，甲是邊長 ${sq}$ 的正方形，乙是長 ${w}$、寬 ${h}$ 的長方形。甲的面積比乙大多少？', want,
                 npick(want, [0, 2 * d, 4 * d * d]),
                 rf'乙 $={w}\times{h}=({sq}+{d})({sq}-{d})={sq}^2-{d}^2$，所以甲比乙大 ${d}^2={want}$。周長一樣，面積不一定一樣。')
    return with_figure(item, L.svg_compare(sq, w, h))


# ───────── 5. 剪角（例 5，附圖） ─────────
def corner(s, t):
    s, t = Q(s), Q(t)
    want = s * s - t * t
    item = value(rf'如圖，邊長 ${tex(s)}$ 公分的正方形色紙，剪去兩個腰長 ${tex(t)}$ 公分的等腰直角三角形。剩下的色紙面積是多少平方公分？', want,
                 npick(want, [s * s - t * t / 2, s * s - 2 * t * t, (s - t) ** 2]),
                 rf'兩個等腰直角三角形拼成邊長 ${tex(t)}$ 的正方形：$({tex(s)})^2-({tex(t)})^2=({tex(s)}+{tex(t)})({tex(s)}-{tex(t)})={tex(s + t)}\times{tex(s - t)}={tex(want)}$。')
    return with_figure(item, L.svg_corner(s, t))


# ───────── 6. 邊框（隨堂，附圖） ─────────
def frame(A, a):
    want = A * A - a * a
    item = value(rf'如圖，邊長 ${A}$ 公分的大正方形中間放一個邊長 ${a}$ 公分的小正方形。圖中藍色邊框的面積是多少平方公分？', want,
                 npick(want, [(A - a) ** 2, 4 * (A - a), (A - a) * A]),
                 rf'${A}^2-{a}^2=({A}+{a})({A}-{a})={A + a}\times{A - a}={want}$。')
    return with_figure(item, L.svg_frame(A, a))


# ───────── 7. 帶分數 ─────────
def frac_mul(a, b):
    a, b = Q(a), Q(b)
    want = (a + b) * (a - b)
    p, q = a + b, a - b
    return value(rf'利用平方差公式，${tex(p, "mixed")}\times{tex(q, "mixed")}$ 的值是多少？', want,
                 npick(want, [a * a + b * b, a * a, a * a - b], mixed='mixed'),
                 rf'$=\left({a}+{tex(b, "frac")}\right)\left({a}-{tex(b, "frac")}\right)={a}^2-\left({tex(b, "frac")}\right)^2={a * a}-{tex(b * b, "frac")}={tex(want, "mixed")}$。')


# ───────── 8. 小數 ─────────
def dec_mul(a, b):
    a, b = Q(a), Q(b)
    want = (a + b) * (a - b)
    return value(rf'利用平方差公式，${tex(a + b)}\times{tex(a - b)}$ 的值是多少？', want,
                 npick(want, [a * a + b * b, a * a - b, a * a - 2 * a * b]),
                 rf'$=({tex(a)}+{tex(b)})({tex(a)}-{tex(b)})={tex(a)}^2-({tex(b)})^2={tex(a * a)}-{tex(b * b)}={tex(want)}$。注意 $({tex(b)})^2={tex(b * b)}$。')


# ───────── 9. 相等的式子（自我評量第 2 題 (2)） ─────────
def same(m, n, mid):
    """m²−n²：哪一個寫法相等。mid＝(m＋n)/2。"""
    want = R(m * m - n * n)
    d = m - mid
    opts = [(rf'$({m}+{n})({m}-{n})$', want, R((m + n) * (m - n))),
            (rf'$({m}-{n})^2$', want, R((m - n) ** 2)),
            (rf'$({mid}+{d})({mid}-{d})$', want, R((mid + d) * (mid - d))),
            (rf'${m}^2-{n}$', want, R(m * m - n))]
    return statement(rf'下列哪一個等於 ${m}^2-{n}^2$？', opts,
                     rf'平方差公式：${m}^2-{n}^2=({m}+{n})({m}-{n})$。$({mid}+{d})({mid}-{d})={m}\times{2 * mid - m}$，是 ${m}$ 和 ${2 * mid - m}$ 相乘，不是兩個平方相減。')


# ───────── 10. 三角板（自我評量第 4 題，附圖） ─────────
def tri(L_, l_):
    L_, l_ = Q(L_), Q(l_)
    want = (L_ * L_ - l_ * l_) / 2
    item = value(rf'如圖，三角板是腰長 ${tex(L_)}$ 公分的等腰直角三角形，中間挖空一個腰長 ${tex(l_)}$ 公分的等腰直角三角形。三角板不含中空部分的面積是多少平方公分？', want,
                 npick(want, [L_ * L_ - l_ * l_, (L_ - l_) ** 2 / 2, (L_ * L_ - l_) / 2]),
                 rf'$\dfrac{{1}}{{2}}\times({tex(L_)})^2-\dfrac{{1}}{{2}}\times({tex(l_)})^2=\dfrac{{1}}{{2}}({tex(L_)}+{tex(l_)})({tex(L_)}-{tex(l_)})=\dfrac{{1}}{{2}}\times{tex(L_ + l_)}\times{tex(L_ - l_)}={tex(want)}$。')
    return with_figure(item, L.svg_tri(L_, l_))


SLOTS = [
    slot(1, '兩數相乘：平方差', [mul(100, 2), mul(60, 1), mul(1000, 7)]),
    slot(2, '兩個平方相減', [sqsub(58, 42), sqsub(125, 25), sqsub(73, 27)]),
    slot(3, '找出 a、b', [find_ab(106, 94, 'b'), find_ab(85, 75, 'a'), find_ab(Q('4.2'), Q('3.8'), 'b')]),
    slot(4, '比較面積', [compare(70, 9), compare(40, 5), compare(120, 1)]),
    slot(5, '剪角的面積', [corner('15.5', '4.5'), corner('12.5', '2.5'), corner('16.5', '3.5')]),
    slot(6, '邊框的面積', [frame(38, 32), frame(55, 45), frame(29, 21)]),
    slot(7, '帶分數的平方差', [frac_mul(50, R(1, 2)), frac_mul(20, R(1, 3)), frac_mul(30, R(1, 4))]),
    slot(8, '小數的平方差', [dec_mul(40, '0.2'), dec_mul(7, '0.1'), dec_mul(100, '0.3')]),
    slot(9, '相等的式子', [same(105, 95, 100), same(203, 197, 200), same(56, 44, 50)]),
    slot(10, '三角板的面積', [tri('12.5', '4.5'), tri('9.5', '3.5'), tri('14.5', '4.5')]),
]

if __name__ == '__main__':
    export('g8-1-1d', '1-1 乘法公式（4）平方差公式 課後檢核', '依課本 1-1 p.16–18（平方差公式、例 4、例 5、Thinking 與隨堂）、p.20–21 自我評量自編換數字題', SLOTS)
