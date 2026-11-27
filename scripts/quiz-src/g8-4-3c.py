r"""4-3(3) 利用計算機求解的近似值：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-3c.py
範圍：4-3(1)(2)＋這一堂：列出不能用整數分解的一元二次方程式（黃金比例的比例式、面積、數的關係、直角三角形三邊），
用 4-2 的公式解（或配方法）寫出解，用計算機求近似值，依題目要求四捨五入；捨去負的或超出範圍的近似解。
先備：2-1 平方根、2-3 畢氏定理、4-2 判別式與公式解。
誘答選項：沒有除以 2a、四捨五入到錯的位數或無條件捨去、算成上半身或另一段、負的近似解。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, slot, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g843lib', HERE / 'g8-4-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, rt, R, rnd, dec = L.x, L.rt, L.R, L.rnd, L.dec
POS = {0: '整數位', 1: '小數點後第一位', 2: '小數點後第二位', 3: '小數點後第三位'}


def approx_wrongs(p):
    """近似值題的常見錯法：沒除以 2a、無條件捨去、負的近似解取絕對值、多取一位。"""
    d = p['digits']
    k0, val = p['kept'], p['value']
    t = p['tidy']
    a_ = t.coeff(x, 2)
    nodiv = rnd(val * 2 * a_, d) if a_ != 0 else None
    step = R(1, 10**d)
    trunc = rnd(val - step / 2, d) if rnd(val - step / 2, d) != p['answer'] else rnd(val + step, d)
    neg = rnd(-p['rejected'][0], d) if p['rejected'] else None
    return [nodiv, trunc, neg, p['answer'] + step]


def golden(H):
    return L.word(rf'黃金比例身材是指「全身長：下半身長＝下半身長：上半身長」。一位擁有黃金比例身材的人身高 ${H}$ 公分，下半身長約多少公分？（可用計算機，四捨五入到整數位）',
                  H * (H - x), x**2, lambda r: 0 < r < H, x, rf'{H}({H}-x)=x^2', digits=0,
                  setup=rf'設下半身長 $x$ 公分，${H}:x=x:({H}-x)$', unit='公分', why='身長不能是負數')


def golden_v(H):
    p = golden(H)
    return L.as_value(p, [rnd(H - p['value'], 0)] + approx_wrongs(p))


def shoes(Ht, Lo):
    up = Ht - Lo
    return L.word(rf'某人身高 ${Ht}$ 公分、下半身長 ${Lo}$ 公分，想穿上鞋子讓身材符合黃金比例（全身長：下半身長＝下半身長：上半身長）。鞋子要高約多少公分？（可用計算機，四捨五入到整數位）',
                  (x + Lo)**2, up * (x + Ht), lambda r: r > 0, x, rf'(x+{Lo})^2={up}(x+{Ht})', digits=0,
                  setup=rf'設鞋高 $x$ 公分，全身 $(x+{Ht})$、下半身 $(x+{Lo})$、上半身 ${up}$；$(x+{Ht}):(x+{Lo})=(x+{Lo}):{up}$', unit='公分', why='高度不能是負數')


def shoes_v(Ht, Lo):
    p = shoes(Ht, Lo)
    return L.as_value(p, [rnd(p['value'] + Lo, 0)] + approx_wrongs(p))


def area(k, A, d):
    p = L.word(rf'長方形的長比寬多 ${k}$ 公分，面積是 ${A}$ 平方公分。寬約多少公分？（可用計算機，四捨五入到{POS[d]}）',
                  x * (x + k), A, lambda r: r > 0, x, rf'x(x+{k})={A}', digits=d, setup=rf'設寬 $x$ 公分，長 $(x+{k})$ 公分', unit='公分', why='長度不能是負數')
    p['figure'] = L.svg_rect_k(k, p['value'], f'面積 {A} 平方公分')
    return p


def area_v(k, A, d):
    p = area(k, A, d)
    return L.as_value(p, [rnd(p['value'] + k, d)] + approx_wrongs(p))


def squares(s, d=3):
    p = L.word(rf'如圖，甲是邊長 ${s}$ 公分的正方形，乙是長方形，甲、乙面積相等。把甲疊在乙上、兩個鄰邊對齊，乙露出的部分是正方形丙。丙的邊長約多少公分？（可用計算機，四捨五入到{POS[d]}）',
               x * (x + s), s * s, lambda r: r > 0, x, rf'x(x+{s})={s}^2', digits=d,
               setup=rf'設丙的邊長 $x$ 公分，乙的長 $(x+{s})$、寬 $x$', unit='公分', why='長度不能是負數')
    p['figure'] = L.svg_squares(s, float(p['value']))
    return p


def squares_v(s, d=3):
    p = squares(s, d)
    return L.as_value(p, [rnd(p['value'] + s, d)] + approx_wrongs(p))


def sqmul(k, m, d):
    return L.word(rf'某個正數的平方比它的 ${k}$ 倍多 ${m}$。這個數約是多少？（可用計算機，四捨五入到{POS[d]}）',
                  x**2, k * x + m, lambda r: r > 0, x, rf'x^2={k}x+{m}', digits=d, setup='設這個數為 $x$', why='題目說是正數')


def sqmul_v(k, m, d):
    p = sqmul(k, m, d)
    return L.as_value(p, approx_wrongs(p))


def right_tri(k, h, d=1):
    p = L.word(rf'直角三角形的兩股相差 ${k}$ 公分，斜邊長 ${h}$ 公分。較短的股長約多少公分？（可用計算機，四捨五入到{POS[d]}）',
                  x**2 + (x + k)**2, h * h, lambda r: r > 0, x, rf'x^2+(x+{k})^2={h}^2', digits=d,
                  setup=rf'設較短的股長 $x$ 公分，另一股 $(x+{k})$ 公分，由畢氏定理', unit='公分', why='長度不能是負數')
    p['figure'] = L.svg_right_tri(k, h, p['value'])
    return p


def right_tri_v(k, h, d=1):
    p = right_tri(k, h, d)
    return L.as_value(p, [rnd(p['value'] + k, d)] + approx_wrongs(p))


def square_side(A, d=2):
    p = L.word(rf'正方形花圃的面積是 ${A}$ 平方公尺，邊長約多少公尺？（可用計算機，四捨五入到{POS[d]}）',
                  x**2, A, lambda r: r > 0, x, rf'x^2={A}', digits=d, setup='設邊長 $x$ 公尺', unit='公尺', why='長度不能是負數')
    p['figure'] = L.svg_square(A, p['value'])
    return p


def square_side_v(A, d=2):
    p = square_side(A, d)
    return L.as_value(p, [rnd(R(A, 2), d), rnd(R(A, 4), d), rnd(p['value'], d + 1) if rnd(p['value'], d + 1) != p['answer'] else None, p['answer'] - R(1, 10**d)])


def disc(p, how):
    t = p['tidy']
    a_, b_, c_ = [t.coeff(x, k) for k in (2, 1, 0)]
    D = b_**2 - 4 * a_ * c_
    q = p['stem'].split('？')[0]
    base = q[:max(q.rfind('，'), q.rfind('。'))]
    item = value(base + f'。{how}列出方程式並整理成 $ax^2+bx+c=0$（$a$ 為正數、係數沒有公因數），$b^2-4ac$ 是多少？',
                 D, L.npick(D, [b_**2 + 4 * a_ * c_, b_**2 - 2 * a_ * c_, -D, 4 * a_ * c_ - b_**2]),
                 rf'{p["steps"][0]}：${p["steps"][1][1:-1]}$，{p["steps"][2]}；$a={a_}$、$b={b_}$、$c={c_}$，$b^2-4ac={rt(b_**2)}-4\times{a_}\times({c_})={D}$。')
    return with_figure(item, p['figure']) if p.get('figure') else item


def interval(p):
    n = int(p['value'] // 1)
    fmt = lambda v: f'${v}$ 和 ${v + 1}$ 之間'  # noqa: E731
    stem = p['stem'].split('（可用計算機')[0].replace('約多少', '是多少').replace('約是多少', '是多少')
    item = value(stem + ' 它的值介於哪兩個連續整數之間？', n, L.npick(n, [n - 1, n + 1, n + 2, n - 2], fmt),
                 L.explain(p, rf'$x\approx{L.approx(p["value"])}$，介於 ${n}$ 和 ${n + 1}$ 之間'))
    return with_figure(item, p['figure']) if p.get('figure') else item


def golden_eq(H):
    return L.as_eq_choice(
        rf'黃金比例身材是指「全身長：下半身長＝下半身長：上半身長」。身高 ${H}$ 公分、擁有黃金比例身材的人，設下半身長 $x$ 公分，可以列出哪一個方程式？',
        H * (H - x), x**2,
        [(rf'{H}({H}-x)=x^2', H * (H - x), x**2), (rf'{H}x=x({H}-x)', H * x, x * (H - x)),
         (rf'x^2={H}({H}+x)', x**2, H * (H + x)), (rf'({H}-x)^2={H}x', (H - x)**2, H * x)],
        rf'上半身長 $({H}-x)$ 公分；${H}:x=x:({H}-x)$，外項乘積＝內項乘積：${H}({H}-x)=x^2$。')


SLOTS = [
    slot(1, '公式解的判別式', [disc(area(5, 30, 1), '設寬 $x$ 公分，'), disc(golden(120), '設下半身長 $x$ 公分，'), disc(sqmul(4, 7, 2), '設這個數為 $x$，')]),
    slot(2, '黃金比例：下半身長', [golden_v(150), golden_v(165), golden_v(175)]),
    slot(3, '黃金比例：鞋子的高度', [shoes_v(162, 98), shoes_v(170, 102), shoes_v(156, 93)]),
    slot(4, '長方形面積求近似值', [area_v(4, 30, 1), area_v(6, 50, 2), area_v(2, 10, 1)]),
    slot(5, '疊放的正方形與長方形', [squares_v(4), squares_v(6, 2), squares_v(3)]),
    slot(6, '數的平方與倍數（近似值）', [sqmul_v(4, 3, 2), sqmul_v(6, 1, 1), sqmul_v(3, 2, 2)]),
    slot(7, '正的解在哪兩個整數之間', [interval(area(7, 40, 2)), interval(sqmul(3, 5, 2)), interval(golden(130))]),
    slot(8, '黃金比例：列出方程式', [golden_eq(140), golden_eq(168), golden_eq(176)]),
    slot(9, '直角三角形的邊長（近似值）', [right_tri_v(3, 10), right_tri_v(1, 8), right_tri_v(4, 12)]),
    slot(10, '正方形的邊長（近似值）', [square_side_v(50), square_side_v(30), square_side_v(72, 1)]),
]

if __name__ == '__main__':
    export('g8-4-3c', '4-3 應用問題（3）利用計算機求解的近似值 課後檢核',
           '依課本 4-3 p.184、p.187（例 5、隨堂、自我評量第 5 題）自編換數字題', SLOTS)
