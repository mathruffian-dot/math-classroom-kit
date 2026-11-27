r"""3-1(5) 代數證明（倍數與大小）：課後形成性評量題庫（10 個題位 × 3 題換數字或換情境，四選一；幾何題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1e.py
範圍：這一堂的平方差公式算數、例 7（直角三角形三邊為正整數：a²＝(c＋b)(c－b) 是 (b＋c) 的倍數）、
隨堂 (k＋2)²－k² 是 4 的倍數、自我評量 (5p＋2)²－44 是 5 的倍數、例 8（a＞b＞0 ⇒ a²＞b²）與隨堂（a²＞b²、a、b 為正數 ⇒ a＞b）、
Hint 的兩負數情形、自我檢核 3 的反例、挑錯題（SAS 相似性質的對應邊）；以及 3-1(4) 的奇偶表示。
先備：八上乘法公式與平方差公式、畢氏定理、九上 1-3 SAS 相似性質。
核算：數值題用 SymPy；「寫成 □×（ ）」的選項用 SymPy 展開比較，並窮舉 k＝1～59 確認是倍數；
大小與正負的敘述用多組數字（含負數、分數）窮舉核對；挑錯題的相似用座標三邊比核對。
"""
import importlib.util
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, expand, factor, latex, nsimplify, symbols  # noqa: E402

from quizlib import export, raw, slot, statement, value, with_figure  # noqa: E402

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location('g931lib', HERE / 'g9-3-1-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
from geom import BLUE, PEACH, YELLOW  # noqa: E402

k, p = symbols('k p', integer=True)


def X(v):
    v = nsimplify(v)
    return raw('$' + latex(v).replace('\\frac', '\\dfrac') + '$', v)


def pick(correct, cands):
    out, seen = [X(correct)], [nsimplify(correct)]
    for c in cands:
        c = nsimplify(c)
        if c > 0 and all((c - s).simplify() != 0 for s in seen):
            out.append(X(c))
            seen.append(c)
        if len(out) == 4:
            return out
    raise AssertionError(f'錯誤選項不夠：{correct} {cands}')


def T(e):
    return latex(e).replace('\\left', '').replace('\\right', '')


# ───────── 1. 平方差公式算數 ─────────
def diff_sq(x, y):
    ans = x * x - y * y
    return value(rf'利用平方差公式計算 ${x}^2-{y}^2$。', ans, pick(ans, [(x - y) ** 2, x * x + y * y, (x + y) * (x - y) + 2 * y, 2 * (x - y) * x]),
                 rf'${x}^2-{y}^2=({x}+{y})({x}-{y})={x + y}\times{x - y}={ans}$。')


# ───────── 2. 例 7：直角三角形的三邊 ─────────
def ex7(a_, b_, c_, ask):
    assert a_ ** 2 + b_ ** 2 == c_ ** 2
    q = {'C': (0.0, 0.0), 'B': (float(b_), 0.0), 'A': (0.0, float(a_))}
    fig = L.draw(q, polys=[('ABC', YELLOW)], rights=['ACB'], sides=[('CA', str(a_)), ('CB', str(b_)), ('AB', str(c_))])
    if ask == 'times':
        ans = Rational(a_ ** 2, b_ + c_)
        assert ans.q == 1 and ans == c_ - b_
        stem = rf'如圖，直角三角形的三邊長 $a={a_}$、$b={b_}$、斜邊 $c={c_}$。$a^2$ 是 $(b+c)$ 的幾倍？'
        cands = [c_ + b_, Rational(a_, 2), a_, ans + 1]
    else:
        ans = c_ - b_
        stem = rf'如圖，直角三角形的三邊長 $a={a_}$、$b={b_}$、斜邊 $c={c_}$。例 7 說 $a^2=(c+b)\times\square$，□ 是多少？'
        cands = [c_ + b_, a_, Rational(a_ ** 2, 2), ans + 2]
    return with_figure(value(stem, ans, pick(ans, cands), rf'$a^2=c^2-b^2=(c+b)(c-b)$：${a_}^2={a_ ** 2}=({c_}+{b_})({c_}-{b_})={c_ + b_}\times{c_ - b_}$，是 $(b+c)$ 的 ${c_ - b_}$ 倍。'), fig)


# ───────── 3、4. 寫成 □×（ ），說明是倍數 ─────────
def mult_q(expr, tex, d, var=k, cond='$k$ 是正整數', wrong=()):
    e = expand(expr)
    core = expand(e / d)
    assert L.always_multiple(e, d, var), f'{tex} 不一定是 {d} 的倍數'
    cands = [core, *wrong]
    opts = [(rf'${d}({T(c)})$', L.same(e, d * c)) for c in cands]
    return statement(rf'{cond}。要說明 ${tex}$ 是 ${d}$ 的倍數，把它化簡成哪一個式子最直接？', opts,
                     rf'${tex}={T(e)}={d}({T(core)})$，括號裡是整數，所以是 ${d}$ 的倍數（例 7 隨堂、自我評量第 5 題的寫法）。')


# ───────── 5. 例 8：為什麼 (a＋b)(a－b)＞0 ─────────
def sign_reason(kind):
    samples = [Rational(x, 2) for x in range(-12, 13) if x != 0]
    if kind == 'pos':
        cond = lambda x, y: x > y > 0  # noqa: E731
        stem = r'已知 $a>b>0$，證明 $a^2>b^2$ 時，為什麼 $(a+b)(a-b)>0$？'
        opts = [(r'$a+b>0$ 且 $a-b>0$，正數乘正數是正數', all((x + y > 0 and x - y > 0) for x, y in product(samples, samples) if cond(x, y))),
                (r'因為 $a^2>b^2$', False), (r'$a+b<0$ 且 $a-b<0$', False), (r'因為 $a$、$b$ 都是整數', False)]
        exp = r'$a$、$b$ 是正數，$a+b>0$；$a>b$，$a-b>0$。「因為 $a^2>b^2$」是要證的結論；題目也沒說 $a$、$b$ 是整數。'
    elif kind == 'neg':
        cond = lambda x, y: x < y < 0  # noqa: E731
        stem = r'已知 $a<b<0$（兩個負數），證明 $a^2>b^2$ 時，為什麼 $(a+b)(a-b)>0$？'
        opts = [(r'$a+b<0$ 且 $a-b<0$，負數乘負數是正數', all((x + y < 0 and x - y < 0) for x, y in product(samples, samples) if cond(x, y))),
                (r'$a+b>0$ 且 $a-b>0$', False), (r'$a+b>0$ 且 $a-b<0$', False), ('因為負數的平方是負數', False)]
        exp = r'兩個負數相加是負數：$a+b<0$；$a<b$，小減大：$a-b<0$。負×負＝正（課本例 8 的 Hint）。'
    else:
        cond = lambda x, y: x > 0 and y > 0 and x * x > y * y  # noqa: E731
        stem = r'已知 $a$、$b$ 是正數，$a^2>b^2$。由 $(a+b)(a-b)>0$ 又 $a+b>0$，可以得到什麼？'
        opts = [(r'$a-b>0$，所以 $a>b$', all(x - y > 0 for x, y in product(samples, samples) if cond(x, y))), (r'$a-b<0$，所以 $a<b$', False),
                (r'$a-b=0$，所以 $a=b$', False), (r'無法判斷 $a$、$b$ 的大小', False)]
        exp = r'兩數相乘是正數，其中一個 $a+b$ 是正數，另一個 $a-b$ 也一定是正數，所以 $a>b$（例 8 隨堂）。若 $a-b=0$，乘積會是 $0$，不是正數。'
    pairs = [(x, y) for x, y in product(samples, samples) if cond(x, y)]
    assert pairs and all((x + y) * (x - y) > 0 for x, y in pairs)
    return statement(stem, opts, exp)


# ───────── 6. 反例：若 a＞b，則 a²＞b² ─────────
def counter(pairs):
    opts = [(rf'$a={x}$、$b={y}$', x > y and x * x <= y * y) for x, y in pairs]
    return statement(r'「若 $a>b$，則 $a^2$ 必大於 $b^2$」不一定成立。下列哪一組 $a$、$b$ 是反例？', opts,
                     rf'反例要符合 $a>b$，但 $a^2>b^2$ 不成立：$a={pairs[0][0]}$、$b={pairs[0][1]}$ 時 $a>b$，$a^2={pairs[0][0] ** 2}\le b^2={pairs[0][1] ** 2}$（課本 p.145 自我檢核 3）。其他選項 $a^2>b^2$ 都成立，或不符合 $a>b$。')


# ───────── 7. 由平方的大小判斷數的大小 ─────────
def square_cmp(kind):
    samples = [Rational(x, 2) for x in range(-12, 13) if x != 0]
    if kind == 'pos-less':
        cond = lambda x, y: x > 0 and y > 0 and x * x < y * y  # noqa: E731
        stem = r'已知 $a$、$b$ 是正數，$a^2<b^2$。下列哪一個一定正確？'
        cands = [(r'$a<b$', lambda x, y: x < y), (r'$a>b$', lambda x, y: x > y), (r'$a=b$', lambda x, y: x == y), (r'$a+b<0$', lambda x, y: x + y < 0)]
        exp = r'$a^2-b^2=(a+b)(a-b)<0$，又 $a+b>0$，所以 $a-b<0$，$a<b$。'
    elif kind == 'neg':
        cond = lambda x, y: x < 0 and y < 0 and x * x > y * y  # noqa: E731
        stem = r'已知 $a$、$b$ 是負數，$a^2>b^2$。下列哪一個一定正確？'
        cands = [(r'$a<b$', lambda x, y: x < y), (r'$a>b$', lambda x, y: x > y), (r'$a=b$', lambda x, y: x == y), (r'$a+b>0$', lambda x, y: x + y > 0)]
        exp = r'$(a+b)(a-b)>0$，而 $a+b<0$（兩負數相加），所以 $a-b<0$，$a<b$。例如 $a=-3$、$b=-2$：$9>4$，$-3<-2$。'
    else:
        cond = lambda x, y: x > y and x + y > 0  # noqa: E731
        stem = r'已知 $a>b$，而且 $a+b>0$。下列哪一個一定正確？'
        cands = [(r'$a^2>b^2$', lambda x, y: x * x > y * y), (r'$a^2<b^2$', lambda x, y: x * x < y * y), (r'$a^2=b^2$', lambda x, y: x * x == y * y), (r'$b>0$', lambda x, y: y > 0)]
        exp = r'$a^2-b^2=(a+b)(a-b)$，$a+b>0$、$a-b>0$，乘積是正的，$a^2>b^2$。$b$ 不一定是正數：$a=3$、$b=-1$ 也符合。'
    pairs = [(x, y) for x, y in product(samples, samples) if cond(x, y)]
    opts = [(t, all(f(x, y) for x, y in pairs)) for t, f in cands]
    return statement(stem, opts, exp)


# ───────── 8. a²－b² 的正負 ─────────
def diff_sign(kind):
    samples = [Rational(x, 2) for x in range(-12, 13) if x != 0]
    conds = {'pn': (lambda x, y: x + y > 0 and x - y < 0, r'$a+b>0$、$a-b<0$'), 'nn': (lambda x, y: x + y < 0 and x - y < 0, r'$a+b<0$、$a-b<0$'),
             'np': (lambda x, y: x + y < 0 and x - y > 0, r'$a+b<0$、$a-b>0$')}
    cond, words = conds[kind]
    pairs = [(x, y) for x, y in product(samples, samples) if cond(x, y)]
    vals = [(x * x - y * y) for x, y in pairs]
    opts = [('一定是負數', all(v < 0 for v in vals)), ('一定是正數', all(v > 0 for v in vals)), ('一定是 0', all(v == 0 for v in vals)), ('可能是正數，也可能是負數', any(v > 0 for v in vals) and any(v < 0 for v in vals))]
    opts.sort(key=lambda o: not o[1])
    return statement(rf'已知 {words}。$a^2-b^2$ 是？', opts,
                     r'$a^2-b^2=(a+b)(a-b)$：同號相乘是正數，異號相乘是負數（例 8 的 Hint）。')


# ───────── 9. 連續奇數、偶數的平方差 ─────────
def consec_sq(expr, tex, d, wrong, what):
    return mult_q(expr, tex, d, cond=f'兩個連續的{what}（$k$ 是正整數），大的平方減小的平方', wrong=wrong)


# ───────── 10. 挑錯題：SAS 相似性質的對應邊 ─────────
def sas_err(r1, r2, names='ABCD', swap=False):
    """課本 p.147 挑錯題的換數字版。第 7 次複審：e-error 已公布「△AOB∼△COD」，課後檢核改用別的字母（names），
    swap=True 時條件改成 OA:OC＝OD:OB（成立的變成 △AOD∼△COB），作業沿用預設的 ABCD。"""
    A, B, C, D = names
    O = (0.0, 0.0)
    s = 1.2
    t = Rational(7, 5)  # 另一組邊是 1.4 倍，避免 △AOD 和 △BOC 剛好全等
    rb, rd = (r2 * t, r1 * t) if swap else (r1 * t, r2 * t)
    q = {'O': O, A: L.polar(O, r1 * s, 150), C: L.polar(O, r2 * s, 330), B: L.polar(O, float(rb) * s, 205), D: L.polar(O, float(rd) * s, 25)}
    T3 = lambda x: ''.join({'A': A, 'B': B, 'C': C, 'D': D}.get(ch, ch) for ch in x)  # noqa: E731
    fig = L.draw(q, polys=[(T3('ABCD'), None), (T3('AOB'), BLUE), (T3('COD'), BLUE), (T3('AOD'), PEACH), (T3('BOC'), PEACH)], segs=[T3('AC'), T3('BD')],
                 sides=[(T3('OA'), str(r1)), (T3('OB'), f'{float(rb):g}'), (T3('OC'), str(r2)), (T3('OD'), f'{float(rd):g}')])
    if swap:
        cands = [('AOD', 'COB'), ('AOB', 'COD'), ('AOD', 'BOC'), ('AOB', 'DOC')]
        cond = rf'\overline{{O{A}}}:\overline{{O{C}}}=\overline{{O{D}}}:\overline{{O{B}}}={r1}:{r2}'
        why = (rf'$\angle {A}O{D}=\angle {C}O{B}$（對頂角），夾角的兩邊 ${cond}$，$\triangle {A}O{D}\sim\triangle {C}O{B}$（SAS 相似性質）。'
               rf'寫成 $\triangle {A}O{B}\sim\triangle {C}O{D}$ 時要比 $\overline{{O{A}}}:\overline{{O{C}}}$ 和 $\overline{{O{B}}}:\overline{{O{D}}}$，本圖是 ${r1}:{r2}$ 和 ${float(rb):g}:{float(rd):g}$，不相等。其他兩個選項的頂點順序也對不上比例。')
    else:
        cands = [('AOB', 'COD'), ('AOD', 'BOC'), ('AOB', 'AOD'), ('AOB', 'DOC')]
        cond = rf'\overline{{O{A}}}:\overline{{O{C}}}=\overline{{O{B}}}:\overline{{O{D}}}={r1}:{r2}'
        why = (rf'$\angle {A}O{B}=\angle {C}O{D}$（對頂角），夾角的兩邊 ${cond}$，$\triangle {A}O{B}\sim\triangle {C}O{D}$（SAS 相似性質）。'
               rf'寫成 $\triangle {A}O{D}\sim\triangle {B}O{C}$ 時 ${A}\leftrightarrow {B}$、${D}\leftrightarrow {C}$，要比 $\overline{{O{A}}}:\overline{{O{B}}}$ 和 $\overline{{O{D}}}:\overline{{O{C}}}$，題目無法保證相等（本圖 ${r1}:{float(rb):g}$ 和 ${float(rd):g}:{r2}$ 就不相等），所以不一定相似（課本 p.147 挑錯題）。其他兩個選項的頂點順序也對不上比例。')
    opts = [(rf'$\triangle {T3(t1)}\sim\triangle {T3(t2)}$', L.similar(q, T3(t1), T3(t2))) for t1, t2 in cands]
    return with_figure(statement(rf'如圖，四邊形 ${T3("ABCD")}$ 的對角線交於 $O$，${cond}$。下列哪一個相似式一定成立？', opts, why), fig)


SLOTS = [
    slot(1, '平方差公式算數', [diff_sq(37, 33), diff_sq(101, 99), diff_sq(65, 35)]),
    slot(2, '例 7：直角三角形三邊的倍數關係', [ex7(12, 35, 37, 'times'), ex7(9, 40, 41, 'box'), ex7(20, 21, 29, 'times')]),
    slot(3, '隨堂：(k＋n)²－k² 是倍數', [
        mult_q((k + 7) ** 2 - k ** 2, '(k+7)^2-k^2', 7, wrong=(k + 7, 2 * k + 1, 2 * k + 14)),
        mult_q((k + 9) ** 2 - k ** 2, '(k+9)^2-k^2', 9, wrong=(2 * k + 1, k + 9, 2 * k + 18)),
        mult_q((k + 4) ** 2 - k ** 2, '(k+4)^2-k^2', 8, wrong=(k + 4, k + 1, 2 * k + 2)),
    ]),
    slot(4, '自我評量 5：化簡後提出公因數', [
        mult_q((5 * p + 2) ** 2 - 44, '(5p+2)^2-44', 5, var=p, cond='$p$ 是正整數', wrong=(5 * p ** 2 + 4 * p, 5 * p ** 2 + 4 * p + 8, 5 * p ** 2 + 20 * p - 8)),
        mult_q((3 * p + 1) ** 2 - 1, '(3p+1)^2-1', 3, var=p, cond='$p$ 是正整數', wrong=(3 * p ** 2 + 2 * p + 1, 3 * p ** 2 + 6 * p, p ** 2 + 2 * p)),
        mult_q((4 * p + 3) ** 2 - 9, '(4p+3)^2-9', 8, var=p, cond='$p$ 是正整數', wrong=(2 * p ** 2 + 3 * p + 1, 4 * p ** 2 + 3 * p, 2 * p ** 2 + 6 * p)),
    ]),
    slot(5, '例 8：為什麼 (a＋b)(a－b)＞0', [sign_reason('pos'), sign_reason('neg'), sign_reason('inv')]),
    slot(6, '反例：若 a＞b，則 a²＞b²', [counter([(-6, -7), (3, 2), (2, -1), (-7, -6)]), counter([(-3, -4), (5, 1), (4, -3), (-4, -3)]), counter([(1, -3), (2, 1), (3, -2), (-3, 1)])]),
    slot(7, '由平方的大小判斷數的大小', [square_cmp('pos-less'), square_cmp('neg'), square_cmp('sum')]),
    slot(8, '用 (a＋b)(a－b) 判斷 a²－b² 的正負', [diff_sign('pn'), diff_sign('nn'), diff_sign('np')]),
    slot(9, '連續奇數、偶數的平方差', [
        consec_sq((2 * k + 1) ** 2 - (2 * k - 1) ** 2, '(2k+1)^2-(2k-1)^2', 8, wrong=(2 * k, k + 1, 4 * k), what='奇數'),
        consec_sq((2 * k + 2) ** 2 - (2 * k) ** 2, '(2k+2)^2-(2k)^2', 4, wrong=(2 * k + 2, k + 1, 4 * k + 1), what='偶數'),
        consec_sq((2 * k + 3) ** 2 - (2 * k + 1) ** 2, '(2k+3)^2-(2k+1)^2', 8, wrong=(k + 2, 2 * k + 1, k + 4), what='奇數'),
    ]),
    slot(10, '挑錯題：SAS 相似性質的對應邊', [sas_err(3, 4, 'PQRS'), sas_err(3, 5, 'EFGH', swap=True), sas_err(1, 2, 'WXYZ')]),
]

if __name__ == '__main__':
    export('g9-3-1e', '3-1 證明與推理（5）代數證明：倍數與大小 課後檢核', '依課本 3-1 p.144–147（例 7、例 8 與隨堂、自我檢核、自我評量 5、挑錯題）自編換數字、換情境題；答案已用 SymPy 核算', SLOTS)
