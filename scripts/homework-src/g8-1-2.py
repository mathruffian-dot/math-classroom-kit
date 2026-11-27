r"""八上 1-2 多項式的加減：回家作業手寫題庫（g8-1-2a～d），每個題位至少 5 題。

用法：python -B -X utf8 scripts/homework-src/g8-1-2.py
輸出：content/homework/g8-1-2a.json … g8-1-2d.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-1-2a..d.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「寫出…」「計算…」「判斷…並說明」），課本自我評量 p.32–33 放進對應的題位（solution 註明出處）。
範圍累積：1-2(1) 只用先備與這一堂，依此類推。
計算題的多項式用固定種子的亂數產生（係數 −9～9），再篩選：
- 每一題的運算式、結果都不和本單元課程頁面、課後檢核、魔王戰出現過的多項式相同（展開後比較）；
- 同一節的作業任兩題，題目裡的多項式與答案都不相同（整節派題時同一張卷不會互給答案）。
核算：答案由 SymPy 算出，詳解的每一個等號都用 SymPy 核對（g8-1-2lib.check_chain）。
"""
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))
_s = importlib.util.spec_from_file_location('g812lib', QS / 'g8-1-2lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

from sympy import Poly, expand  # noqa: E402

x, T, Q, pl, E = L.x, L.T, L.Q, L.pl, L.E
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
NAME = {3: '三次項的係數', 2: '二次項的係數', 1: '一次項的係數', 0: '常數項'}
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf 第 26–27 頁（教學活動連結分析表 1-2：授課 4 節；學習表現 a-IV-5，學習內容 A-8-2、A-8-3）'
GUIDE_P = '備課用書 02-115國中數學2上-備課-L01(115f231510).pdf'
CODES = {
    'a-IV-5': ('performance', '認識多項式及相關名詞，並熟練多項式的四則運算及運用乘法公式。'),
    'A-8-2': ('content', '多項式的意義：一元多項式的定義與相關名詞（多項式、項數、係數、常數項、一次項、二次項、最高次項、升冪、降冪）。'),
    'A-8-3': ('content', '多項式的四則運算：直式、橫式的多項式加法與減法；直式的多項式乘法（乘積最高至三次）；被除式為二次之多項式的除法運算。'),
}
P5 = ['a-IV-5']
C2 = ['A-8-2']
C3 = ['A-8-3']
SELF = '（課本 1-2 p.{p} 自我評量第 {n} 題）'


def V(stem, answer, solution, space=2, figure=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


# ═════════ 不重複的登記簿 ═════════
def norm(e):
    return str(expand(e))


def multi(e):
    e = expand(e)
    return e != 0 and len(Poly(e, x).terms()) >= 2


TAKEN = set()  # 已經用過的多項式（展開後；兩項以上）


def maths(text):
    return re.findall(r'\$([^$]+)\$', text or '')


def pieces(m):
    m = m.replace('＝', '=')
    for part in re.split(r'=|，|、|；|\\quad', m):
        part = part.strip()
        if not part or '\\square' in part or 'A' in part or 'B' in part or '?' in part:
            continue
        try:
            yield L.parse_tex(part)
        except Exception:
            pass


def walk(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def seed_taken():
    """本單元課程頁面（含暖身）、課後檢核、魔王戰出現過的多項式，作業都不再用。"""
    files = [ROOT / 'content/lessons' / f'g8-1-2{k}.json' for k in 'abcd'] + [ROOT / 'content/warmups' / f'g8-1-2{k}.json' for k in 'abcd']
    files += [ROOT / 'content/quizzes' / f'g8-1-2{k}.json' for k in 'abcd'] + [ROOT / 'content/raids/g8-1-2d.json']
    n = 0
    for f in files:
        data = json.loads(f.read_text(encoding='utf8'))
        for s in walk(data):
            for m in maths(s):
                for e in pieces(m):
                    try:
                        if e.free_symbols <= {x} and multi(e):
                            TAKEN.add(norm(e))
                            n += 1
                    except Exception:
                        pass
    return n


def fresh(*exprs):
    keys = [norm(e) for e in exprs if multi(e)]
    return len(set(keys)) == len(keys) and not any(k in TAKEN for k in keys)


def take(*exprs):
    for e in exprs:
        if multi(e):
            TAKEN.add(norm(e))


def claim(*exprs):
    """手選的題目：多項式不能和課程、課後檢核、魔王戰、作業其他題相同。"""
    if not fresh(*exprs):
        CONFLICTS.append([str(expand(e)) for e in exprs if norm(e) in TAKEN] or [str(expand(e)) for e in exprs])
    take(*exprs)


CONFLICTS = []


# ═════════ 亂數出題（固定種子） ═════════
RNG = random.Random(20261126)


def rand_poly(degs, lo=-9, hi=9, lead_pos=None):
    out = []
    for d in degs:
        c = 0
        while c == 0:
            c = RNG.randint(lo, hi)
        out.append((c, d))
    return out


def shuffle_terms(ts):
    ts = list(ts)
    RNG.shuffle(ts)
    return ts


def gen_ops(shape, need=None, tries=4000):
    """shape：[(符號, 次數串列, 是否打亂順序)]。need(結果) 為真才採用；運算元與結果都要沒用過。"""
    for _ in range(tries):
        ops = []
        for sg, degs, mix in shape:
            t = rand_poly(degs)
            ops.append((sg, shuffle_terms(t) if mix else t))
        r = L.ops_expr(ops)
        if r == 0 or (need and not need(r)):
            continue
        parts = [E(t) for _, t in ops] + [r]
        if fresh(*parts):
            take(*parts)
            return ops
    raise RuntimeError(f'找不到新的題目：{shape}')


def fixed_ops(s):
    """課本原題：直接採用（課本題允許和課堂頁面相同；仍登記，避免作業其他題重複）。"""
    ops = Q(s)
    take(*[E(t) for _, t in ops], L.ops_expr(ops))
    return ops


def compute(ops, src='', ask=None, space=2):
    r = L.ops_expr(ops)
    sol = L.chain_tex(ops)
    if ask is None:
        return V(f'計算 ${L.ops_tex(ops)}$。{src}', f'${L.pt(r)}$', sol, space)
    v = L.coef(r, ask)
    return V(f'計算 ${L.ops_tex(ops)}$，並寫出結果的{NAME[ask]}。{src}', f'${L.pt(r)}$；{NAME[ask]} ${v}$', sol + f'，{NAME[ask]}是 ${v}$。', space)


def all3(r):
    return all(L.coef(r, d) != 0 for d in (0, 1, 2))


# ═════════ 1-2(1) ═════════
def poly_judge(tex, sym):
    ok = L.is_poly(sym)
    why = '只由數和 $x$ 做乘法、加法組成' if ok else ('$x$ 在分母' if '/' in sym else '$x$ 在絕對值裡，要看絕對值裡面的式子是正還是負，用不同的式子表示')
    return V(f'判斷 ${tex}$ 是不是 $x$ 的多項式，並說明理由。', '是' if ok else '不是', f'{"是" if ok else "不是"}：{why}。', 1)


def nonpoly_pick(cands):
    bad = [t for t, e in cands if not L.is_poly(e)]
    listing = '、'.join(f'${t}$' for t, _ in cands)
    return V(f'在 {listing} 中，寫出所有不是 $x$ 的多項式的式子，並說明理由。', '、'.join(f'${t}$' for t in bad),
             '、'.join(f'${t}$' for t in bad) + ' 的 $x$ 在分母，或在絕對值裡（要看絕對值裡面的式子是正還是負，用不同的式子表示），不是 $x$ 的多項式；其他的只由數和 $x$ 做乘法、加法組成。', 1)


def coef_hw(s, d, src=''):
    ts = T(s)
    v = L.coef(E(ts), d)
    (take if src else claim)(E(ts))  # 課本原題可以和課堂相同
    return V(f'寫出多項式 ${pl(ts)}$ 的{NAME[d]}。{src}', f'${v}$', f'${pl(ts)}$ 的{NAME[d]}是 ${v}$（負號跟著項，係數 1 省略、缺項的係數是 0）。', 1)


def omit_hw(orig, short):
    assert L.same(L.parse_tex(orig), L.parse_tex(short))
    return V(f'依課本的習慣，把 ${orig}$ 簡寫。', f'${short}$', f'係數 0 的項省略，係數 1（不是常數項）只省略 1：${orig}={short}$。', 1)


def build_hw(a, b, c):
    t = a * x**2 + b * x + c
    claim(t)
    return V(f'寫出符合下列條件的 $x$ 的二次多項式（用課本習慣的寫法）：二次項係數是 ${a}$、一次項係數是 ${b}$、常數項是 ${c}$。', f'${L.pt(t)}$',
             f'${a}x^2+({b})x+({c})={L.pt(t)}$。', 1)


def tiles_hw(a, b, c):
    t = a * x**2 + b * x + c
    claim(t)
    return V(f'用 ${a}$ 塊 $x^2$ 磚、${b}$ 塊 $x$ 磚、${c}$ 塊 $1$ 磚拼成的圖形（如圖），面積寫成 $x$ 的多項式是什麼？', f'${L.pt(t)}$',
             f'面積＝${a}\\cdot x^2+{b}\\cdot x+{c}={L.pt(t)}$。', 1, figure=L.tiles_svg([(None, [a, b, c])]))


def combo_hw(s, what, f):
    ts = T(s)
    e = E(ts)
    claim(e)
    a, b, c = L.coef(e, 2), L.coef(e, 1), L.coef(e, 0)
    v = f(a, b, c)
    return V(f'多項式 ${pl(ts)}$ 中，求{what}。', f'${v}$', f'二次項係數 ${a}$、一次項係數 ${b}$、常數項 ${c}$，{what}是 ${v}$。', 1)


def build_a():
    return [
    ('q1', 0, P5, C2, [poly_judge(r'\dfrac{2}{3}x^2-5', 'Rational(2,3)*x**2-5'), poly_judge(r'\dfrac{9}{x}+x', '9/x+x'), poly_judge('|x-7|', 'Abs(x-7)'),
                       poly_judge(r'\dfrac{x-4}{2}', '(x-4)/2'), poly_judge(r'\dfrac{1}{x^2+1}', '1/(x**2+1)')]),
    ('q2', 0, P5, C2, [nonpoly_pick([('x^2+4', 'x**2+4'), (r'\dfrac{3}{x}', '3/x'), ('-6x', '-6*x'), ('|x+2|', 'Abs(x+2)')]),
                       nonpoly_pick([(r'\dfrac{x}{4}', 'x/4'), (r'\dfrac{4}{x}', '4/x'), ('7-x^2', '7-x**2'), (r'x-\dfrac{1}{x}', 'x-1/x')]),
                       nonpoly_pick([('|5x|', 'Abs(5*x)'), ('2x^2-x', '2*x**2-x'), (r'\dfrac{1}{x-6}', '1/(x-6)'), ('x+9', 'x+9')]),
                       nonpoly_pick([(r'\dfrac{2x+1}{3}', '(2*x+1)/3'), (r'\dfrac{3}{2x+1}', '3/(2*x+1)'), ('-x^2', '-x**2'), ('|x^2-4|', 'Abs(x**2-4)')]),
                       nonpoly_pick([('8x-1', '8*x-1'), (r'\dfrac{8}{x}-1', '8/x-1'), (r'\dfrac{1}{8}x^2', 'x**2/8'), ('|1-x|', 'Abs(1-x)')])]),
    ('q3', 1, P5, C2, [coef_hw('7x-6x^2+1', 2), coef_hw('-2+x^2-8x', 2), coef_hw('4x^2-5-9x', 2), coef_hw('-x^2+8x-6', 2), coef_hw('2x^2+9x-4', 2)]),
    ('q4', 1, P5, C2, [coef_hw('2x^2+x+9', 1), coef_hw('6-x+4x^2', 1), coef_hw('-5x^2-3x+7', 1), coef_hw('8x^2-x', 1), coef_hw('5x^2+x-8', 1, SELF.format(p=32, n=1))]),
    ('q5', 1, P5, C2, [coef_hw('-x^2+3x-11', 0), coef_hw('12-5x+2x^2', 0), coef_hw('9x^2+4x', 0), coef_hw('x-3x^2+6', 0), coef_hw('-3x+1', 0, SELF.format(p=32, n=1))]),
    ('q6', 2, P5, C2, [coef_hw('6x^2-7', 1), coef_hw('x^2+5x', 2), coef_hw('-x^2+10', 2), coef_hw('13+x', 1), V(r'寫出多項式 $4x^2-\dfrac{5}{2}x$ 的常數項。' + SELF.format(p=32, n=1), '$0$', r'$4x^2-\dfrac{5}{2}x$ 沒有常數項，常數項是 $0$。', 1)]),
    ('q7', 2, P5, C2, [omit_hw('5x^2+0x-2', '5x^2-2'), omit_hw('1x^2-4x+7', 'x^2-4x+7'), omit_hw('3x^2-1x+0', '3x^2-x'), omit_hw('-1x^2+0x+11', '-x^2+11'),
                       omit_hw('2x^2+1x-1', '2x^2+x-1')]),
    ('q8', 1, P5, C2, [build_hw(3, 0, -4), build_hw(-1, 6, 2), build_hw(5, -1, 4), build_hw(1, -9, 8), build_hw(-2, 1, -3)]),
    ('q9', 0, P5, C2, [tiles_hw(2, 5, 3), tiles_hw(1, 7, 4), tiles_hw(3, 2, 8), tiles_hw(4, 2, 1), tiles_hw(2, 6, 2)]),
    ('q10', 1, P5, C2, [combo_hw('3x^2-6x+5', '二次項係數與常數項的和', lambda a, b, c: a + c), combo_hw('-2x^2+7x+1', '一次項係數減去二次項係數', lambda a, b, c: b - a),
                        combo_hw('x-4x^2-9', '三個係數（二次項、一次項、常數項）的和', lambda a, b, c: a + b + c),
                        combo_hw('5x^2-x-3', '二次項係數與一次項係數的乘積', lambda a, b, c: a * b), combo_hw('6-2x+x^2', '常數項減去一次項係數', lambda a, b, c: c - b)]),
]


# ═════════ 1-2(2) ═════════
def degree_hw(s, simplify=False, src=''):
    ts = T(s)
    e = expand(E(ts))
    claim(E(ts))
    d = L.deg(e)
    if simplify:
        return V(f'多項式 ${pl(ts)}$ 化簡後是幾次多項式？寫出化簡的過程。{src}', f'${d}$ 次', f'${pl(ts)}={L.pt(e)}$，最高次項的次數是 ${d}$，是 ${d}$ 次多項式。', 1)
    return V(f'多項式 ${pl(ts)}$ 是幾次多項式？寫出它的最高次項。{src}', f'${d}$ 次（最高次項 ${L.tt(L.coef(e, d), d, True)}$）',
             f'最高次項是 ${L.tt(L.coef(e, d), d, True)}$，次數是 ${d}$。', 1)


def kind_pick(cands, kind):
    pred = (lambda e: L.Poly(e, x).degree() == 0 and e != 0) if kind == '常數多項式' else (lambda e: L.deg(e) == 1)
    hits = [t for t, e in cands if pred(L.sympify(e))]
    listing = '、'.join(f'${t}$' for t, _ in cands)
    return V(f'在 {listing} 中，寫出所有{kind}。', '、'.join(f'${t}$' for t in hits),
             '、'.join(f'${t}$' for t in hits) + (' 只有常數項，是常數多項式。' if kind == '常數多項式' else ' 的最高次項是一次項，是一次多項式。'), 1)


def arrange_hw(s, direction, src=''):
    ts = T(s)
    claim(E(ts))
    arr = L.desc(ts) if direction == 'desc' else L.asc(ts)
    name = '降冪' if direction == 'desc' else '升冪'
    return V(f'把多項式 ${pl(ts)}$ 依{name}排列。{src}', f'${pl(arr)}$', f'次數由{"高到低" if direction == "desc" else "低到高"}，每一項連同正負號一起搬：${pl(arr)}$。', 1)


def nth_hw(s, direction, k):
    ts = T(s)
    claim(E(ts))
    arr = L.desc(ts) if direction == 'desc' else L.asc(ts)
    name = '降冪' if direction == 'desc' else '升冪'
    return V(f'把多項式 ${pl(ts)}$ 依{name}排列，並寫出第 {k} 項的係數。', f'${pl(arr)}$；第 {k} 項的係數 ${arr[k - 1][0]}$',
             f'{name}排列：${pl(arr)}$，第 {k} 項是 ${L.tt(*arr[k - 1], True)}$，係數 ${arr[k - 1][0]}$。', 1)


def like_pick(ref_tex, ref, cands):
    r = L.deg(L.sympify(ref))
    hits = [t for t, e in cands if len(L.Poly(L.sympify(e), x).terms()) == 1 and L.deg(L.sympify(e)) == r]
    listing = '、'.join(f'${t}$' for t, _ in cands)
    return V(f'在 {listing} 中，寫出所有和 ${ref_tex}$ 是同類項的式子，並說明理由。', '、'.join(f'${t}$' for t in hits),
             '、'.join(f'${t}$' for t in hits) + f' 的文字符號都是 $x$、次數都是 ${r}$，和 ${ref_tex}$ 是同類項。', 1)


def like_count(ref_tex, ref, cands):
    r = L.deg(L.sympify(ref))
    hits = [t for t, e in cands if len(L.Poly(L.sympify(e), x).terms()) == 1 and L.deg(L.sympify(e)) == r]
    listing = '、'.join(f'${t}$' for t, _ in cands)
    return V(f'{listing} 中，和 ${ref_tex}$ 是同類項的有幾個？把它們寫出來。', f'${len(hits)}$ 個：' + '、'.join(f'${t}$' for t in hits),
             f'次數是 ${r}$ 的有 ' + '、'.join(f'${t}$' for t in hits) + f'，共 ${len(hits)}$ 個。', 1)


def const_param_hw(p2, q1, c0):
    a, b = -p2, -q1

    def lin(sym, k):
        return f'({sym}{"+" if k > 0 else "-"}{abs(k)})'
    return V(f'已知 $a$、$b$ 為常數，若 ${lin("a", p2)}x^2+{lin("b", q1)}x{"+" if c0 > 0 else "-"}{abs(c0)}$ 是常數多項式，求 $a$、$b$ 的值。',
             f'$a={a}$，$b={b}$', f'常數多項式只有常數項，二次項、一次項的係數都是 0：$a={a}$、$b={b}$。', 1)


def build_b():
    return [
    ('q1', 0, P5, C2, [degree_hw('5x^2-2x^3+x'), degree_hw('8-3x'), degree_hw('x^3+7x^2-1'), degree_hw('-4x^2+9x+2'), degree_hw('6x+x^2-x^3')]),
    ('q2', 0, P5, C2, [degree_hw('4x^3+2x-4x^3+3x^2', True), degree_hw('x^2-5x-x^2+3', True), degree_hw('-2x^3+6x^2+2x^3-6x^2+1', True),
                       degree_hw('3x^2+x^3-8-x^3', True), degree_hw('7x-2x^2+2x^2', True)]),
    ('q3', 0, P5, C2, [kind_pick([('-9', '-9'), ('9x', '9*x'), (r'\dfrac{2}{7}', '2/7'), ('x^2-9', 'x**2-9')], '常數多項式'),
                       kind_pick([('4', '4'), ('-4x', '-4*x'), ('x^2', 'x**2'), ('-1', '-1')], '常數多項式'),
                       kind_pick([(r'-\dfrac{5}{6}', '-5/6'), ('6x-5', '6*x-5'), ('11', '11'), ('5x^3', '5*x**3')], '常數多項式'),
                       kind_pick([('2x+5', '2*x+5'), ('13', '13'), ('-x^2+3', '-x**2+3'), ('-7', '-7')], '常數多項式'),
                       kind_pick([('x^3-x', 'x**3-x'), ('-20', '-20'), (r'\dfrac{1}{4}', '1/4'), ('4x', '4*x')], '常數多項式')]),
    ('q4', 0, P5, C2, [kind_pick([('3x-1', '3*x-1'), ('3x^2-1', '3*x**2-1'), ('-x', '-x'), ('3', '3')], '一次多項式'),
                       kind_pick([('x^2+x', 'x**2+x'), (r'\dfrac{x}{2}+5', 'x/2+5'), ('7', '7'), ('-6x+1', '-6*x+1')], '一次多項式'),
                       kind_pick([('2-9x', '2-9*x'), ('x^3+2', 'x**3+2'), ('-2x^2', '-2*x**2'), ('8x', '8*x')], '一次多項式'),
                       kind_pick([('-x^2+4x', '-x**2+4*x'), ('4x+1', '4*x+1'), ('-15', '-15'), ('x-x^3', 'x-x**3')], '一次多項式'),
                       kind_pick([('9-x', '9-x'), ('5x^2', '5*x**2'), ('10x-3', '10*x-3'), ('x^3', 'x**3')], '一次多項式')]),
    ('q5', 1, P5, C2, [arrange_hw('2x-x^3+6-4x^2', 'desc'), arrange_hw('-7+3x^2+x-5x^3', 'desc'), arrange_hw('x^2-8x^3+2-x', 'desc'),
                       arrange_hw('9x-2+x^3+4x^2', 'desc'), arrange_hw('-6+4x+x^2-2x^3', 'desc', SELF.format(p=32, n='2(2)'))]),
    ('q6', 1, P5, C2, [arrange_hw('3x^3-x+5x^2-4', 'asc'), arrange_hw('-x^2+6x^3+8-3x', 'asc'), arrange_hw('2x+7x^3-1-x^2', 'asc'),
                       arrange_hw('-4x^3+x^2+9-5x', 'asc'), arrange_hw('2x^3-7-5x^2+x', 'asc', SELF.format(p=32, n='2(1)'))]),
    ('q7', 1, P5, C2, [nth_hw('8-x^3+2x-3x^2', 'desc', 2), nth_hw('x^2-4x+5x^3-6', 'asc', 3), nth_hw('-3x+x^3+7-2x^2', 'desc', 3),
                       nth_hw('6x^2+1-x+4x^3', 'asc', 2), nth_hw('-5+2x^2-x^3+9x', 'desc', 4)]),
    ('q8', 2, P5, C2, [like_pick('-5x^2', '-5*x**2', [('5x', '5*x'), ('x^2', 'x**2'), ('-5x^3', '-5*x**3'), (r'\dfrac{2}{3}x^2', '2*x**2/3')]),
                       like_pick('4x', '4*x', [('-x', '-x'), ('4x^2', '4*x**2'), ('4', '4'), ('9x', '9*x')]),
                       like_pick('x^3', 'x**3', [('3x^2', '3*x**2'), ('-2x^3', '-2*x**3'), ('x', 'x'), (r'\dfrac{x^3}{5}', 'x**3/5')]),
                       like_pick('-8', '-8', [('-8x', '-8*x'), ('3', '3'), ('x^2', 'x**2'), (r'\dfrac{1}{2}', '1/2')]),
                       like_pick('6x^2', '6*x**2', [('-x^2', '-x**2'), ('6x', '6*x'), ('2x^2', '2*x**2'), ('6x^3', '6*x**3')])]),
    ('q9', 2, P5, C2, [like_count('-2x', '-2*x', [('x', 'x'), ('-2x^2', '-2*x**2'), ('5x', '5*x'), ('-2', '-2'), (r'\dfrac{x}{3}', 'x/3')]),
                       like_count('3x^2', '3*x**2', [('-x^2', '-x**2'), ('3x', '3*x'), ('x^2', 'x**2'), ('3x^3', '3*x**3'), ('-4x^2', '-4*x**2')]),
                       like_count('x^3', 'x**3', [('-x^3', '-x**3'), ('x^2', 'x**2'), ('5x^3', '5*x**3'), ('3x', '3*x'), ('x', 'x')]),
                       like_count('7', '7', [('7x', '7*x'), ('-2', '-2'), ('x^2', 'x**2'), ('15', '15'), (r'\dfrac{3}{4}', '3/4')]),
                       like_count('-x', '-x', [('x', 'x'), ('-x^2', '-x**2'), ('-3x', '-3*x'), ('6x', '6*x'), ('-1', '-1')])]),
    ('q10', 0, P5, C2, [const_param_hw(-5, 2, 8), const_param_hw(3, -7, -2), const_param_hw(-1, -1, 6), const_param_hw(4, 9, 1), const_param_hw(-8, 3, -5)]),
]


# ═════════ 1-2(3) ═════════
def merge_hw(s, d):
    ts = T(s)
    e = E(ts)
    claim(e)
    v = L.coef(e, d)
    return V(f'化簡 ${pl(ts)}$，並寫出結果的{NAME[d]}。', f'${L.pt(e)}$；{NAME[d]} ${v}$', f'${pl(ts)}={L.group_tex(ts)}={L.pt(e)}$，{NAME[d]}是 ${v}$。', 1)


def vertical_hw(ops, src=''):
    r = L.ops_expr(ops)
    maxd = max(d for _, t in ops for _, d in t)
    rows = [pl([(L.coef(E(t), d), d) for d in range(maxd, -1, -1)]) for _, t in ops]
    opname = '加' if ops[1][0] == '+' else '減'
    return V(f'用直式計算 ${L.ops_tex(ops)}$（先寫出依降冪排列、缺項補 0 的兩列）。{src}', f'${L.pt(r)}$',
             f'上列 ${rows[0]}$，下列 ${rows[1]}$，每一欄係數相{opname}：${L.pt(r)}$。', 2)


def judge_hw(ops, claimed):
    r = L.ops_expr(ops)
    ok = L.same(E(claimed), r)
    take(E(claimed))
    return V(f'判斷下面的計算是否正確；若不正確，寫出正確的結果：${L.ops_tex(ops)}={pl(claimed)}$。', '正確' if ok else f'不正確，應為 ${L.pt(r)}$',
             f'{L.chain_tex(ops)}，' + ('和題目的結果相同，正確。' if ok else f'題目寫 ${pl(claimed)}$，不正確。'), 2)


def ab_hw(ops, minus=False):
    (_, A), (_, B) = ops
    r = L.ops_expr(ops)
    op = 'B-A' if minus else 'A+B'
    return V(f'已知 $A={pl(A if not minus else B)}$，$B={pl(B if not minus else A)}$，求 ${op}$。', f'${L.pt(r)}$', f'${op}={L.ops_tex(ops)}$，{L.chain_tex(ops)}。', 2)


def tiles_sum_hw(Aa, Bb):
    ta = [(Aa[0], 2), (Aa[1], 1), (Aa[2], 0)]
    tb = [(Bb[0], 2), (Bb[1], 1), (Bb[2], 0)]
    ops = [('+', ta), ('+', tb)]
    r = L.ops_expr(ops)
    claim(E(ta), E(tb), r)
    return V(f'甲區用了 ${Aa[0]}$ 塊 $x^2$ 磚、${Aa[1]}$ 塊 $x$ 磚、${Aa[2]}$ 塊 $1$ 磚，乙區用了 ${Bb[0]}$ 塊 $x^2$ 磚、${Bb[1]}$ 塊 $x$ 磚、${Bb[2]}$ 塊 $1$ 磚（如圖）。'
             '分別寫出兩區的面積，再求兩區的總面積。', f'甲 ${pl(ta)}$，乙 ${pl(tb)}$，總面積 ${L.pt(r)}$', f'總面積＝${L.ops_tex(ops)}={L.pt(r)}$。', 2, figure=L.tiles_svg([('甲區', Aa), ('乙區', Bb)]))


def degree_of_hw(ops):
    r = L.ops_expr(ops)
    d = L.deg(r)
    return V(f'計算 ${L.ops_tex(ops)}$，並寫出結果是幾次多項式。', f'${L.pt(r)}$；${d}$ 次', f'{L.chain_tex(ops)}，最高次項的次數是 ${d}$。', 2)


def cancel_top(sign='+', top=3):
    """和（差）的最高次項會相消的題目：第二式的最高次項係數設成相反數（或相同）。"""
    for _ in range(4000):
        A_ = rand_poly([top] + RNG.sample(range(top), 2))
        Bc = -A_[0][0] if sign == '+' else A_[0][0]
        B_ = [(Bc, top)] + rand_poly(RNG.sample(range(top), 2))
        ops = [('+', A_), (sign, B_)]
        r = L.ops_expr(ops)
        if r == 0 or L.deg(r) != top - 1:
            continue
        parts = [E(A_), E(B_), r]
        if fresh(*parts):
            take(*parts)
            return ops
    raise RuntimeError('cancel_top')


def build_c():
    return [
        ('q1', 2, P5, C3, [merge_hw('5x^2+2x-3x^2+6x', 1), merge_hw('-x^3+4x+3x^3-9', 3), merge_hw('7-2x^2+x^2-9', 0), merge_hw('6x-x^2-8x+5x^2', 2), merge_hw('x^3+2x^2-5x^3+x', 3)]),
        ('q2', 0, P5, C3, [compute(gen_ops([('+', [2, 1, 0], False), ('+', [2, 1, 0], False)], all3)) for _ in range(4)]
         + [compute(gen_ops([('+', [2, 1, 0], True), ('+', [2, 1, 0], True)], all3))]),  # 自評 5(1) 已在 c-self 公布，不放作業
        ('q3', 0, P5, C3, [compute(gen_ops([('+', [2, 1, 0], True), ('+', [2, 1, 0], True)], all3), ask=d) for d in (2, 1, 0, 1, 0)]),
        ('q4', 1, P5, C3, [compute(gen_ops([('+', [3, 1, 0], True), ('+', [2, 1, 0], True)])), compute(gen_ops([('+', [2, 0], True), ('+', [3, 1, 0], True)])),
                           compute(gen_ops([('+', [3, 2, 0], True), ('+', [3, 1], True)])), compute(gen_ops([('+', [3, 2, 1], True), ('+', [2, 0], True)])),
                           compute(gen_ops([('+', [3, 0], False), ('+', [2, 1, 0], False)]))]),
        ('q5', 1, P5, C3, [vertical_hw(gen_ops([('+', [3, 1, 0], False), ('+', [2, 1, 0], False)])), vertical_hw(gen_ops([('+', [3, 2, 0], False), ('+', [3, 1, 0], False)])),
                           vertical_hw(gen_ops([('+', [2, 0], False), ('+', [3, 2, 1], False)])), vertical_hw(gen_ops([('+', [3, 1], False), ('+', [2, 1, 0], False)])),
                           vertical_hw(gen_ops([('+', [2, 1, 0], False), ('+', [3, 1, 0], False)]))]),  # 自評 3(1) 已在 c-self 公布，不放作業
        ('q6', 1, P5, C3, [compute(gen_ops([('+', [3, 2, 0], True), ('+', [3, 1, 0], True)]), ask=d) for d in (3, 2, 1, 3, 0)]),
        ('q7', 2, P5, C3, [judge_hw(o, w) for o, w in judge_cases('+')]),
        ('q8', 0, P5, C3, [ab_hw(gen_ops([('+', [2, 1, 0], False), ('+', [2, 1, 0], False)], all3)) for _ in range(3)]
         + [ab_hw(gen_ops([('+', [3, 2, 0], False), ('+', [2, 1, 0], False)])) for _ in range(2)]),
        ('q9', 0, P5, C3, [tiles_sum_hw([6, 1, 2], [1, 7, 3]), tiles_sum_hw([2, 3, 6], [2, 5, 1]), tiles_sum_hw([2, 9, 1], [5, 2, 4]),
                           tiles_sum_hw([7, 2, 5], [1, 9, 2]), tiles_sum_hw([8, 2, 4], [1, 3, 9])]),
        ('q10', 1, P5, C3, [degree_of_hw(cancel_top('+', 3)), degree_of_hw(cancel_top('+', 2)), degree_of_hw(cancel_top('+', 3)),
                            degree_of_hw(gen_ops([('+', [3, 1, 0], True), ('+', [2, 1], True)])), degree_of_hw(cancel_top('+', 2))]),
    ]


def judge_cases(sign):
    """判斷題：一半正確、一半常見錯誤（加法：把不是同類項的合併；減法：只把第一項變號）。"""
    out = []
    for k in range(5):
        ops = gen_ops([('+', [2, 1, 0], False), (sign, [2, 1, 0], False)], all3)
        r = L.ops_expr(ops)
        if k in (1, 3):
            claimed = [(L.coef(r, d), d) for d in (2, 1, 0)]
        elif sign == '+':
            claimed = [(L.coef(r, 2), 2), (L.coef(r, 1) + L.coef(r, 0), 1)]  # 把一次項和常數項合併（不是同類項）
        else:
            A_, B_ = ops[0][1], ops[1][1]
            wrong = L.combine(list(A_) + [(-B_[0][0], B_[0][1])] + list(B_[1:]))  # 只把第一項變號
            claimed = wrong
        out.append((ops, claimed))
    return out


# ═════════ 1-2(4) ═════════
def neg_hw(s):
    ts = T(s)
    claim(E(ts), -E(ts))
    right = [(-c, d) for c, d in ts]
    return V(f'把 $-({pl(ts)})$ 去括號。', f'${pl(right)}$', f'括號前是負號，括號內每一項都變號：$-({pl(ts)})={pl(right)}$。', 1)


def inverse_hw(ops_known_total):
    (_, Tt), (_, K) = ops_known_total
    r = L.ops_expr(ops_known_total)
    return V(f'已知一個多項式與 ${pl(K)}$ 的和是 ${pl(Tt)}$，求這個多項式。', f'${L.pt(r)}$', f'這個多項式＝和－已知的式子：{L.chain_tex(ops_known_total)}。', 2)


def build_d():
    return [
        ('q1', 0, P5, C3, [neg_hw('6x^2-x+2'), neg_hw('-5x^2+3x-9'), neg_hw('x^2+8x-1'), neg_hw('-2x^2-7x+4'), neg_hw('4x^3-x^2+6')]),
        ('q2', 0, P5, C3, [compute(gen_ops([('+', [2, 1, 0], False), ('-', [2, 1, 0], False)], all3)) for _ in range(4)]
         + [compute(fixed_ops('(6x^2-5)-(-6x^2-2x+8)'), SELF.format(p=33, n='5(2)'))]),
        ('q3', 0, P5, C3, [compute(gen_ops([('+', [2, 1, 0], True), ('-', [2, 1, 0], True)], all3), ask=d) for d in (2, 1, 0, 0, 1)]),
        ('q4', 1, P5, C3, [compute(gen_ops([('+', [3, 1, 0], True), ('-', [2, 1, 0], True)])), compute(gen_ops([('+', [2, 0], True), ('-', [3, 1, 0], True)])),
                           compute(gen_ops([('+', [3, 2, 0], True), ('-', [3, 1], True)])), compute(gen_ops([('+', [3, 2, 1], True), ('-', [2, 0], True)])),
                           compute(gen_ops([('+', [3, 1, 0], True), ('-', [3, 2, 0], True)]))]),
        ('q5', 1, P5, C3, [vertical_hw(gen_ops([('+', [2, 1, 0], False), ('-', [2, 1, 0], False)], all3)), vertical_hw(gen_ops([('+', [3, 1, 0], False), ('-', [2, 1, 0], False)])),
                           vertical_hw(gen_ops([('+', [3, 2, 0], False), ('-', [3, 1, 0], False)])), vertical_hw(gen_ops([('+', [2, 1, 0], False), ('-', [3, 2, 0], False)])),
                           vertical_hw(fixed_ops('(6x^2-4x+5)-(7x^2-2x+7)'), SELF.format(p=32, n='3(2)'))]),
        ('q6', 2, P5, C3, [compute(gen_ops([('+', [2, 0], True), ('+', [1, 0], True), ('-', [2, 1], True)]), space=3),
                           compute(gen_ops([('+', [2, 1], True), ('-', [2, 0], True), ('-', [2, 1, 0], True)]), space=3),
                           compute(gen_ops([('+', [2, 1, 0], True), ('-', [1, 0], True), ('+', [2, 0], True)]), space=3),
                           compute(fixed_ops('(3x^2-5)+(4x-5x^2+1)+(4-3x^2)'), SELF.format(p=33, n='6(1)'), space=3),
                           compute(fixed_ops('(x^2+5)-(7x^2-8x)+(8x^2-6x-7)'), SELF.format(p=33, n='6(2)'), space=3)]),
        ('q7', 2, P5, C3, [inverse_hw(gen_ops([('+', [2, 1, 0], False), ('-', [2, 1, 0], False)], all3)) for _ in range(4)]
         + [inverse_hw(gen_ops([('+', [2, 1, 0], True), ('-', [2, 1, 0], True)], all3))]),  # 自評 4 已在 d-inverse 公布，不放作業
        ('q8', 2, P5, C3, [judge_hw(o, w) for o, w in judge_cases('-')]),
        ('q9', 2, P5, C3, [ab_hw(gen_ops([('+', [2, 1, 0], False), ('-', [2, 1, 0], False)], all3), minus=True) for _ in range(5)]),
        ('q10', 1, P5, C3, [degree_of_hw(cancel_top('-', 3)), degree_of_hw(cancel_top('-', 2)), degree_of_hw(cancel_top('-', 3)),
                            degree_of_hw(gen_ops([('+', [3, 2, 0], True), ('-', [2, 1, 0], True)])), degree_of_hw(cancel_top('-', 2))]),
    ]


# 多小題的 IRS 頁：每一小題各自對到的題型（順序＝課程 JSON 的 items 順序）
ITEM_LINKS = {
    'g8-1-2a': {'a-define': [['q1'], ['q5']], 'a-terms': [['q3'], ['q4'], ['q5']], 'a-omit': [['q3'], ['q6']], 'a-practice': [['q4'], ['q6'], ['q3']]},
    'g8-1-2b': {'b-degree': [['q1'], ['q2']]},
    'g8-1-2c': {'c-recall': [['q1'], ['q1'], []], 'c-self': [['q5'], ['q3']]},
    'g8-1-2d': {'d-recall': [[], ['q1'], []]},
}
ACTS = {
    'g8-1-2a': {'a-predict': ['q1'], 'a-tiles': ['q9'], 'a-define': ['q1', 'q5'], 'a-terms': ['q3', 'q4', 'q5'], 'a-omit': ['q3', 'q6'], 'a-faded': ['q4'],
                'a-practice': ['q4', 'q6', 'q3'], 'a-error': ['q4'], 'a-exit': ['q4', 'q6']},
    'g8-1-2b': {'b-predict': ['q2'], 'b-degree': ['q1', 'q2'], 'b-degree-practice': ['q1'], 'b-order': ['q7'], 'b-order-faded': ['q5'], 'b-order-practice': ['q7'],
                'b-like': ['q8'], 'b-like-practice': ['q9'], 'b-tiles': ['q8'], 'b-error': ['q5'], 'b-exit': ['q2']},
    'g8-1-2c': {'c-recall': ['q1'], 'c-predict': ['q7'], 'c-link': ['q3'], 'c-ex1': ['q3'], 'c-ex1-faded': ['q3'], 'c-ex1-practice': ['q3'], 'c-ex2': ['q4'], 'c-ex2-faded': ['q5'],
                'c-ex2-practice': ['q4'], 'c-self': ['q5', 'q3'], 'c-error': ['q7'], 'c-exit': ['q5']},
    'g8-1-2d': {'d-recall': ['q1'], 'd-predict': ['q1'], 'd-rule': ['q1'], 'd-ex3': ['q3'], 'd-ex3-faded': ['q3'], 'd-ex3-practice': ['q3'], 'd-ex4': ['q4'], 'd-ex4-practice': ['q4'],
                'd-ex5': ['q6'], 'd-ex5-practice': ['q6'], 'd-inverse': ['q7'], 'd-error': ['q8'], 'd-exit': ['q8']},
}


def build():
    n_seed = seed_taken()
    LESSONS = [
        ('g8-1-2a', '1-2(1) 多項式、項與係數', f'八上課本 1-2 p.22–23（多項式、項與係數、隨堂）、p.32 自我評量第 1 題；{GUIDE}；{GUIDE_P} 第 25–26 頁（課本 p.22「對應學習內容 A-8-2」）', build_a()),
        ('g8-1-2b', '1-2(2) 次數、升冪與降冪、同類項', f'八上課本 1-2 p.24–25（次數、升冪降冪、同類項與隨堂）、p.32 自我評量第 1、2 題；{GUIDE}；{GUIDE_P} 第 27–28 頁（備課用書 p.72 會考觀測站）', build_b()),
        ('g8-1-2c', '1-2(3) 多項式的加法', f'八上課本 1-2 p.25–27（瓷磚、例 1、例 2 與隨堂）、p.32–33 自我評量第 3(1)、5(1) 題；{GUIDE}；{GUIDE_P} 第 28–30 頁（課本 p.25「對應學習內容 A-8-3」）', build_c()),
        ('g8-1-2d', '1-2(4) 多項式的減法與加減混合', f'八上課本 1-2 p.28–30（例 3、例 4、例 5 與隨堂）、p.32–33 自我評量第 3(2)、4、5(2)、6 題；{GUIDE}；{GUIDE_P} 第 31–36 頁', build_d()),
    ]
    total = 0
    for lid, title, source, slots in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        used_p = sorted({c for s in slots for c in s[2]}, key=list(CODES).index)
        used_c = sorted({c for s in slots for c in s[3]}, key=list(CODES).index)
        out_slots = []
        for sid, obj, perf, cont, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=perf, content=cont, variants=variants))
        out = dict(lessonId=lid, section='8-1-2', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p],
                                   content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid]))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[4]) for s in slots)} 題 → content/homework/{lid}.json')
    assert not CONFLICTS, f'作業題目和已用過的多項式重複：{CONFLICTS}'
    print(f'（避開課程／課後檢核／魔王戰已用過的多項式 {n_seed} 筆）')
    print(f'{total} 題全部一致')


if __name__ == '__main__':
    build()
