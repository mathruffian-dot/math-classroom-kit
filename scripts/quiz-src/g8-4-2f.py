r"""4-2(6) 判別式等於或小於 0、係數為分數或負數：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-2f.py
範圍：4-2 全部（平方根解法、配方法、公式解、判別式）：這一堂加上判別式＝0 的重根 x＝－b/(2a)、判別式＜0 無解（例 10）、
分數係數先用等量公理化成整數、a＜0 時公式解也適用（例 11）、移項整理後再判斷（會考觀測站）、數問速答的敘述判斷。
題目的方程式都避開這一堂課堂頁面用過的式子（scripts/quiz-src/g8-4-2-dupcheck.py 檢查）。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, expand, ilcm, nsimplify  # noqa: E402

from quizlib import export, slot, statement, value  # noqa: E402

_s = importlib.util.spec_from_file_location('g842lib', HERE / 'g8-4-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x = L.x
R = Rational
rt, npick, pt, eq_tex = L.rt, L.npick, L.pt, L.eq_tex


def frac(e, which):
    """分數係數：先同乘分母的最小公倍數，再用公式解。"""
    a, b, c = L.abc(e)
    k_ = ilcm(ilcm(a.q, b.q), c.q) * (1 if a > 0 else -1)
    e2 = expand(e * k_)
    rs = L.roots(e)
    want = rs[-1] if which == '大' else rs[0]
    return value(rf'用公式解解方程式 ${eq_tex(e)}$，較{which}的解是多少？', want, npick(want, L.auto_wrongs(rs, want)),
                 rf'等號兩邊同乘以 ${k_}$：${eq_tex(e2)}$，' + '，'.join(L.formula_steps(e2)) + '。')


def moved(lhs, rhs, which, show=None):
    """先移項整理，再用公式解（重根）。"""
    e = expand(lhs - rhs)
    if L.abc(e)[0] < 0:
        e = -e
    rs = L.roots(e)
    assert len(rs) == 1
    want = rs[0]
    return value(rf'用公式解解方程式 ${show or eq_tex(lhs, rhs)}$，它的解是多少？', want, npick(want, [-want, 2 * want, want / 2, want + 1]),
                 rf'{"展開、" if show else ""}移項整理：${eq_tex(e)}$，' + '，'.join(L.formula_steps(e)) + '。（備課用書 p.257 會考觀測站的型）')


def moved_disc(lhs, rhs, show):
    e = expand(lhs - rhs)
    D = L.disc(e)
    a, b, c = L.abc(e)
    return value(rf'把方程式 ${show}$ 展開，右邊的各項移到左邊、合併同類項（不再同乘或同除），寫成 $ax^2+bx+c=0$ 後，判別式 $b^2-4ac$ 是多少？', D,
                 npick(D, [b * b + 4 * a * c, -D, D + 8, b * b]),
                 rf'展開、移項：${eq_tex(e)}$，' + '，'.join(L.formula_steps(e)[:2]) + '，小於 $0$，所以無解。')


def double_b(a, c_):
    """ax²＋bx＋c＝0 有重根，b 的正值。"""
    want = nsimplify(4 * a * c_)**R(1, 2)
    return value(rf'若方程式 ${pt(a * x**2)}+bx+{c_}=0$ 有重根，$b$ 的正值是多少？', want, npick(want, [4 * a * c_, 2 * a * c_, want / 2, a * c_]),
                 rf'有重根時判別式 $b^2-4ac=b^2-4\times{a}\times{c_}=b^2-{4 * a * c_}=0$，$b=\pm{rt(want)}$，正值是 ${rt(want)}$。')


def tf(good, bads, expl):
    return statement('下列敘述何者正確？', [(good, True)] + [(b_, False) for b_ in bads], expl)


# 第 10 題位各敘述的真假用 SymPy 核對（statement 只存真假，這裡先算過）
_d, _sq = L.disc, lambda e: L.square_box(e, L.p)
assert L.roots(x**2 - 169) == [-13, 13] and _sq(x**2 + 10 * x + L.p) == [25] and _d(2 * x**2 + 3 * x + 4) < 0 and L.roots((x + 2)**2 + 1) == []
assert _sq(x**2 + L.p * x + 36) == [-12, 12] and L.roots(x**2 - 121) == [-11, 11] and _sq(x**2 - 12 * x + L.p) == [36] and _d(x**2 + x + 1) < 0
assert _d(5 * x**2 + 2 * x + 3) < 0 and L.roots(x**2 - 196) == [-14, 14] and _sq(x**2 + 6 * x + L.p) == [9] and _d(x**2 + 60 * x + 900) == 0

S = L.solve_item
SLOTS = [
    slot(1, '公式解求解（一）', [S(9 * x**2 - 30 * x + 25, '重', 'formula'), S(81 * x**2 + 36 * x + 4, '重', 'formula'), S(144 * x**2 - 24 * x + 1, '重', 'formula')]),
    slot(2, '計算判別式並判斷解的情形', [L.disc_item(2 * x**2 - x + 1), L.disc_item(x**2 + 5 * x + 9), L.disc_item(3 * x**2 - 2 * x + 2)]),
    slot(3, 'x² 的係數是負數', [S(-x**2 + 5 * x + 2, '大', 'formula'), S(-2 * x**2 + 6 * x + 3, '大', 'formula'), S(-x**2 - 3 * x + 5, '大', 'formula')]),
    slot(4, '係數是分數', [frac(R(1, 2) * x**2 - x - 1, '大'), frac(R(1, 3) * x**2 + R(1, 2) * x - 1, '大'), frac(R(3, 4) * x**2 - x - R(1, 2), '大')]),
    slot(5, '先移項再用公式解', [moved(49 * x**2 + 4, 28 * x, '重'), moved(x**2 + 5184, 144 * x, '重'), moved(81 * x**2 + 1, 18 * x, '重')]),
    slot(6, 'x² 的係數是負數（二）', [S(-x**2 + 2 * x + 24, '大', 'formula'), S(-2 * x**2 + x + 10, '小', 'formula'), S(-3 * x**2 + 7 * x + 6, '小', 'formula')]),
    slot(7, '展開整理後求解', [moved(x * (5 * x + 172), (x + 43) * (x - 43), '重', 'x(5x+172)=(x+43)(x-43)'), moved(x * (2 * x + 82), (x + 41) * (x - 41), '重', 'x(2x+82)=(x+41)(x-41)'), moved(x * (5 * x + 244), (x + 61) * (x - 61), '重', 'x(5x+244)=(x+61)(x-61)')]),
    slot(8, '整理後的判別式', [moved_disc((x + 1)**2, -7, '(x+1)^2=-7'), moved_disc((x - 1)**2, -x - 6, '(x-1)^2=-x-6'), moved_disc((2 * x + 1)**2, x - 1, '(2x+1)^2=x-1')]),
    slot(9, '有重根時的一次項係數', [double_b(2, 8), double_b(9, 729), double_b(1, 676)]),
    slot(10, '判斷敘述', [
        tf(r'方程式 $x^2=169$ 的解是 $x=\pm13$', [r'若 $x^2+10x+m$ 可配成完全平方式，則 $m=\pm25$', r'方程式 $2x^2+3x+4=0$ 有兩個不同的解', r'方程式 $(x+2)^2=-1$ 的解是 $x=-3$'],
           r'$x^2=169$，$x=\pm13$。$x^2+10x+25=(x+5)^2$，$m=25$（只有一個值）；$2x^2+3x+4=0$ 的判別式 $9-32<0$，無解；任何數的平方都不是負數，$(x+2)^2=-1$ 無解。（備課用書 p.259 數問速答的型）'),
        tf(r'若 $x^2+mx+2704$ 可配成完全平方式，則 $m=\pm104$', [r'方程式 $x^2=121$ 的解是 $x=11$', r'若 $x^2-104x+m$ 可配成完全平方式，則 $m=\pm2704$', r'方程式 $x^2+x+1=0$ 有重根'],
           r'$x^2\pm104x+2704=(x\pm52)^2$，$m=\pm104$。$x^2=121$ 的解是 $x=\pm11$；$x^2-104x+2704=(x-52)^2$，$m=2704$；$x^2+x+1=0$ 的判別式 $1-4<0$，無解。（備課用書 p.259 數問速答的型）'),
        tf(r'方程式 $5x^2+2x+3=0$ 無解', [r'方程式 $x^2=196$ 的解是 $x=14$', r'若 $x^2+6x+m$ 可配成完全平方式，則 $m=\pm9$', r'方程式 $x^2+60x+900=0$ 有兩個不同的解'],
           r'$5x^2+2x+3=0$ 的判別式 $4-60<0$，無解。$x^2=196$ 的解是 $x=\pm14$；$x^2+6x+9=(x+3)^2$，$m=9$；$x^2+60x+900=(x+30)^2=0$ 是重根。（備課用書 p.259 數問速答的型）'),
    ]),
]

if __name__ == '__main__':
    export('g8-4-2f', '4-2 配方法與公式解（6）重根、無解與係數為分數或負數 課後檢核',
           '依課本 4-2 p.175–177（例 10、例 11 與隨堂、重點回顧）、p.179 自我評量第 5 題、備課用書 p.257–259 會考觀測站與數問速答題型自編換數字題', SLOTS)
