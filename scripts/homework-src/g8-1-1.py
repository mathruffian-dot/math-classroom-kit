r"""八上 1-1 乘法公式：回家作業手寫題庫（g8-1-1a～d），每個題位 5 題。

用法：python -X utf8 scripts/homework-src/g8-1-1.py
輸出：content/homework/g8-1-1a.json … g8-1-1d.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-1-1a..d.json）一一對應：同 id、同 topic。
每個題位：前 3 題是課後檢核的同一組數字改成手寫題（拿掉選項，改成「利用…計算…，寫出過程」「判斷…並寫出正確的式子」），
後 2 題是新的數字，或課本、備課用書會考觀測站中課堂沒有公布解法的題目（solution 註明出處）。範圍累積：1-1(1) 只用分配律，依此類推。
第 2 次複審：課堂上已公布解法的題目（例題、隨堂、半完成範例、自評、Thinking）一律不放進作業，leakcheck H2 會檢查。
面積題附 SVG 圖（用題目自己的數字、照實際比例畫，和課後檢核同一套畫法 scripts/quiz-src/g8-1-1lib.py）。

核算：每一題的答案由 SymPy 從題目的數字算出（課後檢核的產生器已核算正確選項＝題目的值；新題同樣由產生器計算），
判斷題的「成立／不成立」也由 SymPy 比較兩邊的值；最後印出「N 題全部一致」。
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


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), QS / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-1-1lib')
A, B, C, D = load('g8-1-1a'), load('g8-1-1b'), load('g8-1-1c'), load('g8-1-1d')
from sympy import nsimplify  # noqa: E402

R, Q, tex = L.R, L.Q, L.tex
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.26–27（教學活動連結分析表 1-1：學習表現 a-IV-5，學習內容 A-8-1）'
GUIDE_P = '備課用書 02-115國中數學2上-備課-L01(115f231510).pdf'
CODES = {
    'a-IV-5': ('performance', '認識多項式及相關名詞，並熟練多項式的四則運算及運用乘法公式。'),
    'A-8-1': ('content', '二次式的乘法公式：(a＋b)²＝a²＋2ab＋b²；(a−b)²＝a²−2ab＋b²；(a＋b)(a−b)＝a²−b²；(a＋b)(c＋d)＝ac＋ad＋bc＋bd。'),
}
P5 = ['a-IV-5']
C1 = ['A-8-1']
N = 0


def V(stem, answer, solution, space=2, figure=None):
    global N
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    N += 1
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


def q(item, stem, src='', space=2, fig=False, mixed=True):
    """課後檢核的題目（已由 quizlib 核算：正確選項＝題目的值）改成手寫題：答案＝題目的值，詳解＝課後檢核的解析。"""
    assert nsimplify(item["options"][0][1]) == nsimplify(item["expect"]), stem  # 產生器算出的答案＝題目的值（選項的誘答不用）
    return V(stem, f"${tex(item['expect'], mixed)}$", item['explanation'] + src, space, item.get('figure') if fig else None)


def judge(lhs_tex, lhs, rhs_tex, rhs, right_tex, why):
    """判斷 lhs＝rhs 是否成立；不成立時寫出正確的式子。答案由 SymPy 比較兩邊的值。"""
    ok = nsimplify(lhs) == nsimplify(rhs)
    ans = '成立' if ok else f'不成立，應為 ${lhs_tex}={right_tex}$'
    return V(rf'判斷 ${lhs_tex}={rhs_tex}$ 是否成立？若不成立，寫出正確的式子。', ans,
             (rf'${lhs_tex}={tex(lhs)}$，${rhs_tex}={tex(rhs)}$，' + ('兩邊相等，成立。' if ok else f'兩邊不相等。{why}')), 1)


src = lambda p, what: f'（課本 1-1 p.{p} {what}）'  # noqa: E731
bk = lambda p: f'（{GUIDE_P} p.{p} 會考觀測站）'  # noqa: E731


# ═════════ 1-1(1) 分配律 ═════════
def a_q1(a, base, c, s=''):
    return q(A.dist_plus(a, base, c), rf'利用分配律計算 ${a}\times{base + c}$，寫出拆數的過程。', s, 1)


def a_q2(base, c, a, s=''):
    return q(A.dist_minus(base, c, a), rf'利用分配律計算 ${base - c}\times{a}$，寫出拆數的過程。', s, 1)


def a_q3(n, k, base, d):
    assert Q(n) == Q(base) - Q(d)
    t = Q(n) * Q(k)
    return V(rf'把 ${n}$ 寫成 ${base}-{d}$，利用分配律計算 ${n}\times{k}$，寫出過程。', f'${t}$',
             rf'${n}\times{k}=({base}-{d})\times{k}={base}\times{k}-{d}\times{k}={base * k}-{d * k}={t}$。', 1)


def a_q4(a, b, c, d):
    t = (a + b) * (c + d)
    return V(rf'把 $({a}+{b})({c}+{d})$ 展開成四項的和（寫出每一項），再求值。', rf'${a}\times{c}+{a}\times{d}+{b}\times{c}+{b}\times{d}={t}$',
             rf'$({a}+{b})({c}+{d})={a}\times{c}+{a}\times{d}+{b}\times{c}+{b}\times{d}={a * c}+{a * d}+{b * c}+{b * d}={t}$。', 1)


def a_q5(p, qq, r, s, wrongs):
    return q(A.outfit(p, qq, r, s, wrongs), rf'上衣有 ${p}$ 件襯衫、${qq}$ 件 T 恤，褲子有 ${r}$ 條長褲、${s}$ 條短褲。上衣和褲子各挑一件來穿，一共有幾種搭配？寫出算式。', '', 1)


def a_q6(a, b, c, d, ask):
    it = A.four_area(a, b, c, d, ask)
    stem = rf'如圖，大長方形被切成四塊，四段邊長是 ${a}$、${b}$、${c}$、${d}$。' + ('求大長方形的面積，並寫出四塊面積相加的算式。' if ask == 'total' else '求右上那一塊的面積。')
    return q(it, stem, '', 2, True)


def a_q7(a, b, c, d, s=''):
    return q(A.prod_plus(a, b, c, d), rf'利用分配律計算 ${a + b}\times{c + d}$，寫出拆數與四項。', s)


def a_q8(a, b, c, d, s=''):
    return q(A.prod_minus(a, b, c, d), rf'利用分配律計算 ${a + b}\times{c + d}$，寫出拆數與四項（注意正負號）。', s)


def a_q9(a, b, c, d):
    return q(A.missing_term(a, b, c, d), rf'$({a}+{b})({c}+{d})={a}\times{c}+{a}\times{d}+\square+{b}\times{d}$，□ 應填哪兩個數相乘？它的值是多少？', '', 1) | {
        'answer': rf'$\square={b}\times{c}={b * c}$'}


def a_q10(a, b, c, d, s=''):
    return q(A.prod_frac(a, b, c, d), rf'利用分配律計算 $\left({a}+{tex(b, "frac")}\right)\left({c}+{tex(d, "frac")}\right)$，答案寫成帶分數。', s, mixed='mixed')


A_SLOTS = [
    ('q1', 0, [a_q1(37, 100, 1), a_q1(48, 100, 2), a_q1(15, 100, 3), a_q1(64, 100, 2), a_q1(29, 300, 1)]),
    ('q2', 0, [a_q2(200, 1, 30), a_q2(50, 1, 12), a_q2(300, 2, 5), a_q2(100, 2, 36), a_q2(1000, 1, 567, src(20, '自我評量第 1 題 (1)'))]),
    ('q3', 2, [a_q3(198, 35, 200, 2), a_q3(97, 24, 100, 3), a_q3(396, 15, 400, 4), a_q3(499, 16, 500, 1), a_q3(95, 42, 100, 5)]),
    ('q4', 1, [a_q4(30, 2, 40, 5), a_q4(20, 3, 50, 4), a_q4(60, 1, 10, 7), a_q4(80, 4, 20, 3), a_q4(10, 6, 90, 2)]),
    ('q5', 1, [a_q5(4, 2, 3, 1, [14, 10, 12]), a_q5(3, 5, 2, 2, [16, 12, 30]), a_q5(2, 4, 3, 2, [14, 11, 48]), a_q5(5, 1, 2, 4, [12, 14, 20]), a_q5(3, 3, 4, 3, [13, 21, 9])]),
    ('q6', 1, [a_q6(30, 5, 20, 4, 'total'), a_q6(25, 6, 18, 5, 'bc'), a_q6(40, 7, 30, 6, 'total'), a_q6(40, 6, 30, 9, 'total'), a_q6(30, 9, 25, 4, 'bc')]),
    ('q7', 2, [a_q7(30, 1, 200, 5), a_q7(40, 2, 100, 3), a_q7(10, 2, 300, 5), a_q7(50, 2, 100, 4), a_q7(100, 6, 100, 2)]),
    ('q8', 2, [a_q8(20, -1, 100, -2), a_q8(30, -1, 100, -3), a_q8(50, -1, 100, 3), a_q8(1000, -1, 400, 1, bk(59)), a_q8(200, -1, 400, -1)]),
    ('q9', 1, [a_q9(50, 3, 200, 4), a_q9(70, 4, 300, 6), a_q9(40, 5, 100, 9), a_q9(90, 2, 500, 3), a_q9(60, 7, 200, 8)]),
    ('q10', 2, [a_q10(10, R(1, 2), 20, R(1, 4)), a_q10(20, R(1, 3), 30, R(1, 2)), a_q10(40, R(1, 5), 10, R(1, 2)), a_q10(30, R(1, 5), 20, R(1, 3), '（課本 1-1 p.19 重點回顧的例）'),
                a_q10(50, R(1, 2), 10, R(1, 4))]),
]


# ═════════ 1-1(2) 和的平方 ═════════
def b_q1(a, b, s=''):
    return q(B.sq_sum(a, b), rf'利用和的平方公式計算 ${a + b}^2$，寫出過程。', s)


def b_q2(a, b, s=''):
    return q(B.combine(a, b), rf'利用和的平方公式計算 ${a}^2+2\times{a}\times{b}+{b}^2$。', s, 1)


def b_q3(a, b):
    t = (a + b) ** 2
    return V(rf'利用和的平方公式，把 $({a}+{b})^2$ 寫成 $a^2+2ab+b^2$ 的形式（寫出每一項），再求值。', rf'${a}^2+2\times{a}\times{b}+{b}^2={t}$',
             rf'$({a}+{b})^2={a}^2+2\times{a}\times{b}+{b}^2={a * a}+{2 * a * b}+{b * b}={t}$。三項都要有，中間項是 $2$ 倍的乘積。', 1)


def b_q4(a, b, ask):
    it = B.square_pic(a, b, ask)
    stem = rf'如圖，邊長 ${a}+{b}$ 的正方形被切成四塊。求兩塊深藍色長方形的面積合計。' if ask == 'ab2' else rf'如圖，邊長 ${a}+{b}$ 的正方形被切成四塊。求大正方形的面積，並寫出四塊面積相加的算式。'
    return q(it, stem, '', 2, True)


def b_q5(n, a):
    return q(B.two_ab(n, a), rf'把 ${n}^2$ 寫成 $({a}+{n - a})^2$，用和的平方公式展開成三項。求中間那一項的值，再求 ${n}^2$。', '', 1) | {
        'answer': rf'中間項 ${2 * a * (n - a)}$，${n}^2={n * n}$'}


def b_q6(a, b):
    return q(B.middle(a, b), rf'$({a}+{b})^2={a}^2+\square+{b}^2$，求 □ 的值。', '', 1)


def b_q7(a, b, s=''):
    return q(B.dec_sq(a, b), rf'利用和的平方公式計算 $({tex(Q(a) + Q(b))})^2$，寫出過程。', s)


def b_q8(a, b, s=''):
    return q(B.dec_combine(a, b), rf'利用和的平方公式計算 $({tex(Q(a))})^2+2\times{tex(Q(a))}\times{tex(Q(b))}+({tex(Q(b))})^2$。', s, 1)


def b_q9(a, b):
    return q(B.more(a, b), rf'$({a}+{b})^2$ 比 ${a}^2+{b}^2$ 多多少？用和的平方公式說明。', '', 1)


def b_q10(a, b):
    return q(B.frac_sq(a, b), rf'利用和的平方公式計算 $\left({a}+{tex(b, "frac")}\right)^2$，答案寫成帶分數。', '', mixed='mixed')


B_SLOTS = [
    ('q1', 2, [b_q1(100, 6), b_q1(200, 3), b_q1(500, 1), b_q1(300, 1), b_q1(100, 3, '（課本 1-1 p.19 重點回顧的例）')]),
    ('q2', 2, [b_q2(87, 3), b_q2(595, 5), b_q2(797, 3), b_q2(118, 2), b_q2(695, 5)]),
    ('q3', 0, [b_q3(300, 4), b_q3(50, 7), b_q3(600, 3), b_q3(700, 6), b_q3(80, 9)]),
    ('q4', 0, [b_q4(40, 5, 'ab2'), b_q4(30, 7, 'total'), b_q4(50, 9, 'ab2'), b_q4(50, 8, 'total'), b_q4(25, 4, 'ab2')]),
    ('q5', 2, [b_q5(803, 800), b_q5(65, 60), b_q5(1002, 1000), b_q5(905, 900), b_q5(43, 40)]),
    ('q6', 2, [b_q6(500, 3), b_q6(70, 4), b_q6(900, 2), b_q6(600, 8), b_q6(40, 9)]),
    ('q7', 2, [b_q7(20, '0.1'), b_q7(30, '0.5'), b_q7(3, '0.02'), b_q7(40, '0.2'), b_q7(5, '0.1')]),
    ('q8', 2, [b_q8('14.6', '0.4'), b_q8('15.8', '0.2'), b_q8('8.6', '0.4'), b_q8('12.6', '0.4'), b_q8('13.8', '0.2')]),
    ('q9', 0, [b_q9(30, 5), b_q9(60, 9), b_q9(200, 8), b_q9(80, 7), b_q9(500, 6)]),
    ('q10', 2, [b_q10(20, R(1, 2)), b_q10(10, R(1, 3)), b_q10(30, R(1, 4)), b_q10(40, R(1, 2)), b_q10(60, R(1, 3))]),
]


# ═════════ 1-1(3) 差的平方 ═════════
def c_q1(a, b, s=''):
    return q(C.sq_diff(a, b), rf'利用差的平方公式計算 ${a - b}^2$，寫出過程。', s)


def c_q2(a, b, s=''):
    return q(C.combine(a, b), rf'利用差的平方公式計算 ${a}^2-2\times{a}\times{b}+{b}^2$。', s, 1)


def c_q3(a, b, s=''):
    return q(C.dec_sq(a, b), rf'利用差的平方公式計算 $({tex(Q(a) - Q(b))})^2$，寫出過程。', s)


def c_q4(a, b):
    t = (a - b) ** 2
    return V(rf'利用差的平方公式，把 $({a}-{b})^2$ 寫成 $a^2-2ab+b^2$ 的形式（寫出每一項），再求值。', rf'${a}^2-2\times{a}\times{b}+{b}^2={t}$',
             rf'$({a}-{b})^2={a}^2-2\times{a}\times{b}+{b}^2={a * a}-{2 * a * b}+{b * b}={t}$。最後一項是 $(-{b})\times(-{b})=+{b}^2$。', 1)


def c_q5(a, b, s=''):
    return q(C.find_x(a, b), rf'若 ${a - b}^2={a}^2-2\times{a}\times x+{b}^2$，求 $x$ 的值。', s, 1)


def c_q6(a, b, s=''):
    return q(C.find_k(a, b), rf'若 $({tex(Q(a) - Q(b))})^2={tex(Q(a))}^2-k+({tex(Q(b))})^2$，求 $k$ 的值。', s, 1)


def c_q7(a, b):
    return q(C.sum_two(a, b), rf'利用完全平方公式計算 ${a + b}^2+{a - b}^2$，寫出過程。', '')


def c_q8(a, b):
    return q(C.paper(a, b), rf'如圖，邊長 ${a}$ 的正方形色紙，沿虛線剪去右邊寬 ${b}$ 的長方形，再剪去下面寬 ${b}$ 的長方形。利用差的平方公式求剩下的正方形面積。', '', 2, True)


def c_q9(n, rhs_tex, rhs, right_tex, why):
    return judge(f'{n}^2', n * n, rhs_tex, rhs, right_tex, why)


def c_q10(a, b):
    return q(C.sum_minus(a, b), rf'利用完全平方公式計算 $({a}+{b})^2-({a}-{b})^2$，寫出過程。', '')


C_SLOTS = [
    ('q1', 2, [c_q1(100, 4), c_q1(400, 5), c_q1(200, 1), c_q1(300, 2), c_q1(400, 7, '（課本 1-1 p.19 重點回顧的例）')]),
    ('q2', 2, [c_q2(503, 3), c_q2(82, 2), c_q2(1004, 4), c_q2(925, 25), c_q2(77, 7)]),
    ('q3', 2, [c_q3(30, '0.1'), c_q3(8, '0.1'), c_q3(100, '0.2'), c_q3(50, '0.3'), c_q3(4, '0.1')]),
    ('q4', 0, [c_q4(600, 2), c_q4(80, 3), c_q4(1000, 6), c_q4(300, 8), c_q4(50, 4)]),
    ('q5', 2, [c_q5(300, 4), c_q5(800, 15), c_q5(500, 9), c_q5(400, 12), c_q5(700, 6)]),
    ('q6', 2, [c_q6(50, '0.2'), c_q6(40, '0.1'), c_q6(10, '0.3'), c_q6(100, '0.05', bk(63)), c_q6(60, '0.1')]),
    ('q7', 2, [c_q7(100, 4), c_q7(50, 2), c_q7(1000, 3), c_q7(30, 1), c_q7(200, 6)]),
    ('q8', 1, [c_q8(30, 4), c_q8(25, 3), c_q8(40, 7), c_q8(48, 7), c_q8(19, 2)]),
    ('q9', 0, [c_q9(93, r'100^2-2\times100\times7+7^2', 100**2 - 1400 + 49, '', ''),
               c_q9(109, r'100^2+100\times9+9^2', 100**2 + 900 + 81, r'100^2+2\times100\times9+9^2', '中間項是 $2ab$，要乘 $2$。'),
               c_q9(91, r'100^2-2\times100\times9-9^2', 100**2 - 1800 - 81, r'100^2-2\times100\times9+9^2', '最後一項是 $(-9)\times(-9)=+9^2$。'),
               c_q9(102, r'100^2+100\times2+2^2', 100**2 + 200 + 4, r'100^2+2\times100\times2+2^2', '中間項是 $2ab$，要乘 $2$。'),
               c_q9(95, r'100^2-2\times100\times5-5^2', 100**2 - 1000 - 25, r'100^2-2\times100\times5+5^2', '最後一項是 $(-5)\times(-5)=+5^2$。')]),
    ('q10', 2, [c_q10(100, 3), c_q10(60, 4), c_q10(200, 7), c_q10(40, 3), c_q10(1000, 2)]),
]


# ═════════ 1-1(4) 平方差 ═════════
def d_q1(a, b, s=''):
    return q(D.mul(a, b), rf'利用平方差公式計算 ${a + b}\times{a - b}$，寫出過程。', s, 1)


def d_q2(m, n, s=''):
    return q(D.sqsub(m, n), rf'利用平方差公式計算 ${m}^2-{n}^2$，寫出過程。', s, 1)


def d_q3(p, qq):
    a, b = (Q(p) + Q(qq)) / 2, (Q(p) - Q(qq)) / 2
    t = Q(p) * Q(qq)
    return V(rf'用平方差公式計算 ${tex(p)}\times{tex(qq)}$：寫成 $(a+b)(a-b)$，令 $a+b={tex(p)}$、$a-b={tex(qq)}$，求出 $a$、$b$，再求值。', rf'$a={tex(a)}$、$b={tex(b)}$，${tex(p)}\times{tex(qq)}={tex(t)}$',
             rf'$a+b={tex(p)}$、$a-b={tex(qq)}$，$a={tex(a)}$、$b={tex(b)}$：${tex(p)}\times{tex(qq)}={tex(a)}^2-{tex(b)}^2={tex(a * a)}-{tex(b * b)}={tex(t)}$。', 1)


def d_q4(sq, dd):
    return q(D.compare(sq, dd), rf'如圖，甲是邊長 ${sq}$ 的正方形，乙是長 ${sq + dd}$、寬 ${sq - dd}$ 的長方形。比較甲、乙的面積，並用平方差公式求出相差多少。', '', 2, True) | {
        'answer': f'甲比較大，大 ${dd * dd}$'}


def d_q5(s_, t_, s=''):
    return q(D.corner(s_, t_), rf'如圖，邊長 ${tex(Q(s_))}$ 公分的正方形色紙，剪去兩個腰長 ${tex(Q(t_))}$ 公分的等腰直角三角形。求剩下的色紙面積。', s, 2, True)


def d_q6(A_, a_, s=''):
    return q(D.frame(A_, a_), rf'如圖，邊長 ${A_}$ 公分的大正方形中間放一個邊長 ${a_}$ 公分的小正方形。求藍色邊框的面積。', s, 2, True)


def d_q7(a, b, s=''):
    p, qq = Q(a) + Q(b), Q(a) - Q(b)
    return q(D.frac_mul(a, b), rf'利用平方差公式計算 ${tex(p, "mixed")}\times{tex(qq, "mixed")}$，答案寫成帶分數。', s, mixed='mixed')


def d_q8(a, b, s=''):
    return q(D.dec_mul(a, b), rf'利用平方差公式計算 ${tex(Q(a) + Q(b))}\times{tex(Q(a) - Q(b))}$，寫出過程。', s, 1)


def d_q9(m, n):
    t = m * m - n * n
    return V(rf'利用平方差公式，把 ${m}^2-{n}^2$ 寫成兩數相乘，再求值。', rf'$({m}+{n})({m}-{n})={t}$',
             rf'${m}^2-{n}^2=({m}+{n})({m}-{n})={m + n}\times{m - n}={t}$。', 1)


def d_q10(L_, l_, s=''):
    return q(D.tri(L_, l_), rf'如圖，三角板是腰長 ${tex(Q(L_))}$ 公分的等腰直角三角形，中間挖空一個腰長 ${tex(Q(l_))}$ 公分的等腰直角三角形。求三角板不含中空部分的面積。', s, 2, True)


D_SLOTS = [
    ('q1', 1, [d_q1(100, 2), d_q1(60, 1), d_q1(1000, 7), d_q1(40, 1), d_q1(300, 4)]),
    ('q2', 1, [d_q2(58, 42), d_q2(125, 25), d_q2(73, 27), d_q2(107, 7), d_q2(2023, 23)]),
    ('q3', 1, [d_q3(106, 94), d_q3(85, 75), d_q3(Q('4.2'), Q('3.8')), d_q3(107, 93), d_q3(36, 24)]),
    ('q4', 2, [d_q4(70, 9), d_q4(40, 5), d_q4(120, 1), d_q4(60, 8), d_q4(80, 13)]),
    ('q5', 2, [d_q5('15.5', '4.5'), d_q5('12.5', '2.5'), d_q5('16.5', '3.5'), d_q5('18.5', '1.5'), d_q5('9.5', '2.5')]),
    ('q6', 2, [d_q6(38, 32), d_q6(55, 45), d_q6(29, 21), d_q6(46, 44), d_q6(34, 26)]),
    ('q7', 2, [d_q7(50, R(1, 2)), d_q7(20, R(1, 3)), d_q7(30, R(1, 4)), d_q7(200, R(1, 2)), d_q7(120, R(1, 2))]),
    ('q8', 2, [d_q8(40, '0.2'), d_q8(7, '0.1'), d_q8(100, '0.3'), d_q8(30, '0.5', '（課本 1-1 p.19 重點回顧的例）'), d_q8(20, '0.4')]),
    ('q9', 1, [d_q9(105, 95), d_q9(203, 197), d_q9(56, 44), d_q9(71, 29), d_q9(64, 36)]),
    ('q10', 2, [d_q10('12.5', '4.5'), d_q10('9.5', '3.5'), d_q10('14.5', '4.5'), d_q10('13.5', '5.5'), d_q10('11.5', '3.5')]),
]

# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-1-1a': {'a-recall': [['q1'], [], []], 'a-area': [['q1'], ['q2']], 'a-p9': [['q2'], ['q2'], ['q1']], 'a-outfit': [['q5'], ['q5']], 'a-practice': [['q7'], ['q8'], ['q8']]},
    'g8-1-1b': {'b-recall': [[], ['q5'], []], 'b-practice': [['q9'], ['q2'], ['q9']], 'b-mix': [['q9'], ['q2']]},
    'g8-1-1c': {'c-recall': [[], ['q3'], []], 'c-schema': [['q8'], ['q1']], 'c-practice': [['q3'], ['q2'], ['q2']]},
    'g8-1-1d': {'d-recall': [[], [], ['q2']], 'd-derive': [[], ['q1']], 'd-think': [['q3'], ['q3']], 'd-practice': [['q1'], ['q7'], ['q1']],
                'd-ex5-practice': [['q6'], ['q6'], ['q10']], 'd-mix': [[], ['q1'], ['q2']]},
}
LESSONS = [
    ('g8-1-1a', '1-1(1) 分配律', f'八上課本 1-1 p.8–11（分配律、隨堂、衣服搭配、探索活動、例 1 與隨堂）、p.19 重點回顧、p.20 自我評量第 1 題；{GUIDE}；{GUIDE_P} 第 10–13 頁（課本 p.8「對應學習內容 A-8-1」）',
     A_SLOTS,
     {'a-recall': ['q1'], 'a-area': ['q1', 'q2'], 'a-p9': ['q2', 'q1'], 'a-outfit': ['q5'], 'a-explore': ['q6'], 'a-formula': ['q4'], 'a-ex1': ['q7'], 'a-ex1b': ['q8'],
      'a-faded': ['q7'], 'a-practice': ['q7', 'q8'], 'a-error': ['q8'], 'a-exit': ['q4']}),
    ('g8-1-1b', '1-1(2) 和的平方公式', f'八上課本 1-1 p.12–13（探索活動、和的平方公式、例 2 與隨堂）、p.21 自我評量第 3 題 (1)(2)；{GUIDE}；{GUIDE_P} 第 14–15 頁',
     B_SLOTS,
     {'b-recall': ['q5'], 'b-explore': ['q4'], 'b-schema': ['q5'], 'b-derive': ['q3'], 'b-ex2': ['q1'], 'b-ex2b': ['q2'], 'b-faded': ['q6'], 'b-practice': ['q9', 'q2'], 'b-mix': ['q9', 'q2'],
      'b-error': ['q1'], 'b-exit': ['q9']}),
    ('g8-1-1c', '1-1(3) 差的平方公式', f'八上課本 1-1 p.14–15（剪色紙、差的平方公式、例 3 與隨堂）、p.20 自我評量第 2 題 (1)、p.21 第 3 題 (3)(4)；{GUIDE}；{GUIDE_P} 第 16–17 頁（含 p.63 會考觀測站）',
     C_SLOTS,
     {'c-recall': ['q3'], 'c-explore': ['q8'], 'c-schema': ['q8', 'q1'], 'c-derive': ['q4'], 'c-ex3': ['q3'], 'c-ex3b': ['q2'], 'c-faded': ['q1'], 'c-practice': ['q3', 'q2'],
      'c-mix': ['q9'], 'c-error': ['q1'], 'c-exit': ['q4']}),
    ('g8-1-1d', '1-1(4) 平方差公式', f'八上課本 1-1 p.16–18（探索活動、平方差公式、例 4、例 5、Thinking 與隨堂）、p.19 重點回顧、p.20–21 自我評量；{GUIDE}；{GUIDE_P} 第 18–23 頁（含 p.64–66、p.69 會考觀測站）',
     D_SLOTS,
     {'d-recall': ['q2'], 'd-explore': ['q2'], 'd-derive': ['q1'], 'd-ex4': ['q4'], 'd-think': ['q3'], 'd-practice': ['q1', 'q7'], 'd-ex5': ['q5'], 'd-faded': ['q2'],
      'd-ex5-practice': ['q6', 'q10'], 'd-mix': ['q1', 'q2'], 'd-error': ['q1'], 'd-exit': ['q3']}),
]


def build():
    total = 0
    for lid, title, source, slots, acts in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        out_slots = []
        for sid, obj, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=P5, content=C1, variants=variants))
        out = dict(lessonId=lid, section='8-1-1', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in P5], content=[dict(code=c, text=CODES[c][1]) for c in C1]),
                   slots=out_slots, links=dict(activities=acts, items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致（答案由題目的數字以 SymPy 算出；課後檢核同組數字已由 quizlib 核算）')


if __name__ == '__main__':
    build()
