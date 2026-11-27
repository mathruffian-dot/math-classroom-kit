r"""4-3(1) 解題步驟、支付與整數問題：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-3a.py
範圍：先備 4-1 因式分解法、4-2 平方根解法（x²＝k）＋這一堂：應用問題的四個步驟（設、列、解、依題意寫答），
檢查每個解合不合題意（價格、錢數、年齡不能是負數；題目說正整數或負整數）、支付問題（單價×數量＝實付金額）、
整數問題（兩數的差與積、連續整數／連續偶數或奇數的平方和）、年齡問題、倍數關係。
方程式都能用整數分解或開平方解出整數答案；不出路寬、收費（4-3(2)），也不出要用計算機的近似值（4-3(3)）。
誘答選項：被捨去的解、算成另一個量（數量、幾年後的年齡、x 本身）、正負號。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, slot, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g843lib', HERE / 'g8-4-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, rt = L.x, L.rt


# ───────── 支付問題 ─────────
def pay(item, unit, k, rel, paid, change, name='小明'):
    cnt = x - k if rel == 'less' else x + k
    word = '少' if rel == 'less' else '多'
    return L.word(
        rf'{name}買{item}，買的數量比{item}的單價{word} ${k}$，結帳時付了 ${paid}$ 元並找回 ${change}$ 元。{item}每{unit}賣多少元？',
        x * cnt, paid - change, lambda r: r > 0 and cnt.subs(x, r) > 0, x,
        rf'x({L.lin(1, -k if rel == "less" else k)})={paid}-{change}',
        setup=rf'設單價 $x$ 元，數量 $({L.lin(1, -k if rel == "less" else k)})$ {unit}', unit='元', why='價格不能是負數')


def pay_v(item, unit, k, rel, paid, change, name='小明'):
    p = pay(item, unit, k, rel, paid, change, name)
    r = p['rejected'][0]
    cnt = p['kept'] - k if rel == 'less' else p['kept'] + k
    return L.as_value(p, [-r, cnt, r, p['answer'] + k], f'答：每{unit} ${rt(p["answer"])}$ 元（買 ${cnt}$ {unit}，${rt(p["answer"])}\\times{cnt}={paid - change}$）')


def pay_eq(item, unit, k, rel, paid, change):
    s = '-' if rel == 'less' else '+'
    o = '+' if rel == 'less' else '-'
    cnt = x - k if rel == 'less' else x + k
    bad = x + k if rel == 'less' else x - k
    # 題目說的交易要做得到：單價、數量都是正整數
    ok = L.word('t', x * cnt, paid - change, lambda r: r > 0 and cnt.subs(x, r) > 0, x, '')['kept']
    assert ok.is_integer, (item, ok)
    return L.as_eq_choice(
        rf'買{item}的數量比單價{"少" if rel == "less" else "多"} ${k}$，付了 ${paid}$ 元並找回 ${change}$ 元。設單價 $x$ 元，可以列出哪一個方程式？',
        x * cnt, paid - change,
        [(rf'x(x{s}{k})={paid}-{change}', x * cnt, paid - change), (rf'x(x{s}{k})={paid}+{change}', x * cnt, paid + change),
         (rf'x(x{o}{k})={paid}-{change}', x * bad, paid - change), (rf'x+(x{s}{k})={paid}-{change}', 2 * x + (cnt - x), paid - change)],
        rf'數量 $(x{s}{k})$ {unit}，總價＝單價×數量；找回 ${change}$ 元，實際付了 ${paid}-{change}={paid - change}$ 元：$x(x{s}{k})={paid}-{change}$。')


# ───────── 不合題意的解 ─────────
def reject_v(p, what):
    r = p['rejected'][0]
    k0 = p['kept']
    return value(p['stem'].rsplit('。', 1)[0] + rf'。{what}列出方程式解出 $x$ 後，不合題意、要捨去的 $x$ 是多少？',
                 r, L.npick(r, [k0, -k0, -r, k0 + 1, r - 1, 2 * r]), L.explain(p, f'所以要捨去 $x={rt(r)}$'))


# ───────── 兩數的差與積 ─────────
def twonum(sign, d, prod, ask):
    kind = '正整數' if sign > 0 else '負整數'
    return L.word(
        rf'兩個{kind}相差 ${d}$，乘積是 ${prod}$。這兩個數中，較{"大" if ask == "big" else "小"}的數是多少？',
        x * (x + d), prod, (lambda r: r > 0) if sign > 0 else (lambda r: r + d < 0), x + d if ask == 'big' else x,
        rf'x(x+{d})={prod}', setup=rf'設較小的數為 $x$，較大的數為 $x+{d}$', why=f'不是{kind}')


def twonum_v(sign, d, prod, ask):
    p = twonum(sign, d, prod, ask)
    k0, r = p['kept'], p['rejected'][0]
    other = k0 if ask == 'big' else k0 + d
    return L.as_value(p, [other, -p['answer'], r + d if ask == 'big' else r, -other], f'兩數是 ${rt(k0)}$、${rt(k0 + d)}$，答：${rt(p["answer"])}$')


# ───────── 連續整數的平方和 ─────────
def consec(s, kind, total, sign, ask):
    want = {'max': x + s, 'min': x - s, 'mid': x}[ask]
    cond = (lambda r: r - s > 0) if sign > 0 else (lambda r: r + s < 0)
    return L.word(
        rf'有三個{kind}，它們的平方和是 ${total}$。這三個數中，{"最大" if ask == "max" else "最小" if ask == "min" else "中間"}的數是多少？',
        (x - s)**2 + x**2 + (x + s)**2, total, cond, want,
        rf'(x-{s})^2+x^2+(x+{s})^2={total}', setup=rf'設三數為 $x-{s}$、$x$、$x+{s}$', why=f'不是{kind}')


def consec_v(s, kind, total, sign, ask):
    p = consec(s, kind, total, sign, ask)
    k0, r = p['kept'], p['rejected'][0]
    a = p['answer']
    cands = [k0, -a, k0 - s if ask == 'max' else k0 + s, r, a + 1]
    return L.as_value(p, cands, rf'三數是 ${rt(k0 - s)}$、${rt(k0)}$、${rt(k0 + s)}$，答：${rt(a)}$')


# ───────── 年齡問題（自評 1 型） ─────────
def age(D, n):
    return L.word(
        rf'爸爸比兒子大 ${D}$ 歲，${n}$ 年後，兒子年齡的平方剛好是爸爸的年齡。兒子現在幾歲？',
        (x + n)**2, x + D + n, lambda r: r > 0, x, rf'(x+{n})^2=x+{D}+{n}',
        setup=rf'設兒子現在 $x$ 歲，爸爸 $(x+{D})$ 歲；${n}$ 年後兒子 $(x+{n})$ 歲、爸爸 $(x+{D + n})$ 歲', unit='歲', why='年齡不能是負數')


def age_v(D, n):
    p = age(D, n)
    k0, r = p['kept'], p['rejected'][0]
    return L.as_value(p, [k0 + n, -r, k0 + D, k0 + 1], rf'兒子現在 ${k0}$ 歲（爸爸 ${k0 + D}$ 歲，${n}$ 年後 ${(k0 + n)**2}=({k0 + n})^2$）')


# ───────── 倍數關係與乘積（例 1 隨堂型） ─────────
def mult(a, b, prod, n1, n2, ask):
    rel = f'${a}$ 倍{"多" if b > 0 else "少"} ${abs(b)}$ 元'
    big = a * x + b
    return L.word(
        rf'{n2}身上的錢是{n1}的 {rel}，兩人的錢數相乘得 ${prod}$。{n1 if ask == "small" else n2}身上有多少元？',
        x * big, prod, lambda r: r > 0 and big.subs(x, r) > 0, x if ask == 'small' else big,
        rf'x({L.lin(a, b)})={prod}', setup=rf'設{n1}有 $x$ 元，{n2}有 $({L.lin(a, b)})$ 元', unit='元', why='錢數不能是負數')


def mult_v(a, b, prod, n1, n2, ask):
    p = mult(a, b, prod, n1, n2, ask)
    k0, r = p['kept'], p['rejected'][0]
    other = a * k0 + b if ask == 'small' else k0
    return L.as_value(p, [other, a * k0, -p['answer'], p['answer'] + 1], rf'{n1} ${k0}$ 元、{n2} ${a * k0 + b}$ 元')


# ───────── 數的平方與倍數 ─────────
def sqmul(k, m):
    return L.word(rf'某個正數的平方比它的 ${k}$ 倍多 ${m}$。這個數是多少？', x**2, k * x + m, lambda r: r > 0, x,
                  rf'x^2={k}x+{m}', setup='設這個數為 $x$', why='題目說是正數')


def sqmul_v(k, m):
    p = sqmul(k, m)
    r = p['rejected'][0]
    return L.as_value(p, [r, -r, -p['answer'], p['answer'] + k])


SLOTS = [
    slot(1, '支付問題：列出方程式', [
        pay_eq('筆記本', '本', 6, 'less', 500, 25), pay_eq('彩色筆', '枝', 4, 'more', 400, 80), pay_eq('貼紙', '張', 2, 'less', 400, 40)]),
    slot(2, '支付問題：求單價', [
        pay_v('原子筆', '枝', 3, 'less', 200, 20), pay_v('鉛筆', '枝', 5, 'less', 100, 16, '小美'), pay_v('橡皮擦', '個', 2, 'more', 100, 1, '小華')]),
    slot(3, '檢查解：要捨去的解', [
        reject_v(pay('膠帶', '捲', 7, 'less', 200, 2, '阿明'), '設單價 $x$ 元，'),
        reject_v(mult(2, 3, 90, '妹妹', '姊姊', 'small'), '設妹妹有 $x$ 元，'),
        reject_v(twonum(1, 4, 96, 'small'), '設較小的數為 $x$，')]),
    slot(4, '兩個正整數的差與積', [twonum_v(1, 6, 112, 'big'), twonum_v(1, 7, 120, 'big'), twonum_v(1, 9, 136, 'big')]),
    slot(5, '兩個負整數的差與積', [twonum_v(-1, 4, 117, 'small'), twonum_v(-1, 5, 126, 'small'), twonum_v(-1, 8, 128, 'small')]),
    slot(6, '三個連續整數的平方和', [consec_v(1, '連續正整數', 590, 1, 'max'), consec_v(1, '連續正整數', 302, 1, 'max'), consec_v(1, '連續正整數', 677, 1, 'min')]),
    slot(7, '連續偶數或奇數的平方和', [consec_v(2, '連續正偶數', 980, 1, 'max'), consec_v(2, '連續正奇數', 83, 1, 'min'), consec_v(2, '連續負偶數', 776, -1, 'max')]),
    slot(8, '年齡問題', [age_v(30, 1), age_v(56, 2), age_v(20, 2)]),
    slot(9, '倍數關係與乘積', [mult_v(2, -1, 91, '弟弟', '哥哥', 'big'), mult_v(3, 1, 80, '小芳', '小安', 'small'), mult_v(4, -3, 126, '小玉', '小傑', 'big')]),
    slot(10, '數的平方與倍數', [sqmul_v(3, 28), sqmul_v(5, 36), sqmul_v(2, 48)]),
]

if __name__ == '__main__':
    export('g8-4-3a', '4-3 應用問題（1）解題步驟、支付與整數問題 課後檢核',
           '依課本 4-3 p.180–181、p.185–186（解題步驟、例 1、例 2、隨堂、重點回顧、自我評量第 1、2 題）自編換數字題', SLOTS)
