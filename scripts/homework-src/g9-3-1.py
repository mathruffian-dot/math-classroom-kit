r"""九上 3-1 證明與推理：回家作業手寫題庫（g9-3-1a～e），每個題位 5 題。

用法：python -B -X utf8 scripts/homework-src/g9-3-1.py
輸出：content/homework/g9-3-1a.json … g9-3-1e.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g9-3-1a..e.json）一一對應：同 id、同 topic。
課後檢核的選擇題改成手寫題（拿掉選項，改成「求…」「寫出…」「證明…」「判斷並說明…」），換數字或換情境；
課本自我評量 p.146–147 第 1～5 題放進對應的題位（題目標註）。範圍累積：3-1(1) 只用這一堂與先備，依此類推。
幾何題每一題附圖（用 scripts/quiz-src 的 g9-3-1 產生器，題目自己的數字畫）；代數題不附圖。

核算：
1. 數值答案：由題目的同一組數字用 SymPy 算出，再和附圖的座標量回去的值比對（產生器裡的 assert）。
2. 證明題：關鍵的等式（例如 (2k＋1)²＝2(2k²＋2k)＋1、(5p＋2)²－44＝5(5p²＋4p－8)）用 SymPy 展開比較；
   全等、相似的條件由座標數值核對（g9-3-1-lib 的 congruent、similar、criterion）。
3. 反例：代入核對「符合條件、結論不成立」。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QSRC = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QSRC))

from sympy import Rational, expand, latex, nsimplify, sqrt, symbols  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_') + '_hw', QSRC / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A, B, C, D, E = (load(f'g9-3-1{x}') for x in 'abcde')
L = A.L
k, m, n, p, a = symbols('k m n p a', integer=True)
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
YELLOW, PEACH, BLUE = A.YELLOW, A.PEACH, A.BLUE


def T(e):
    return latex(nsimplify(e)).replace('\\frac', '\\dfrac')


def H(stem, answer, solution, space=2, fig=None, check=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    if check:
        assert check() is not False, f'核算失敗：{stem}'
    return dict(stem=stem, **({'figure': fig} if fig else {}), answer=answer, solution=solution, space=space)


def F(item):
    return item['figure']


OL = A.OL


# ═════════════════ 3-1(1) 幾何證明的意義與寫法 ═════════════════
def a_given(kind):
    if kind == 'mid':
        return H(r'如圖，$\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$M$ 是 $\overline{BC}$ 的中點。求證：$\overline{AM}\perp\overline{BC}$。寫出這一題的「已知條件」和「求證結論」。',
                 r'已知：$\overline{AB}=\overline{AC}$、$\overline{BM}=\overline{CM}$；求證：$\overline{AM}\perp\overline{BC}$',
                 r'題目給的是已知條件：$\overline{AB}=\overline{AC}$，$M$ 是中點所以 $\overline{BM}=\overline{CM}$。要推出的 $\overline{AM}\perp\overline{BC}$ 是求證結論。', 1, F(A.given_q('mid')))
    if kind == 'par':
        return H(r'如圖，四邊形 $ABCD$ 中 $\overline{AB}\,//\,\overline{CD}$ 且 $\overline{AB}=\overline{CD}$。求證：$\overline{AD}=\overline{BC}$。寫出這一題的「已知條件」和「求證結論」。',
                 r'已知：$\overline{AB}\,//\,\overline{CD}$、$\overline{AB}=\overline{CD}$；求證：$\overline{AD}=\overline{BC}$',
                 r'題目給的兩個條件是已知；$\overline{AD}=\overline{BC}$ 是要證的結論。$\triangle ABD\cong\triangle CDB$ 是推理的過程，不是已知。', 1, F(A.given_q('par')))
    if kind == 'bis':
        return H(r'如圖，$\overline{AB}$ 與 $\overline{CD}$ 互相平分於 $E$ 點。求證：$\angle A=\angle B$。寫出這一題的「已知條件」和「求證結論」（課本 p.145 自我檢核 1）。',
                 r'已知：$\overline{AE}=\overline{BE}$、$\overline{CE}=\overline{DE}$；求證：$\angle A=\angle B$',
                 r'互相平分就是 $\overline{AE}=\overline{BE}$、$\overline{CE}=\overline{DE}$。$\angle AEC=\angle BED$ 是對頂角，屬於已確認的性質。', 1, F(A.given_q('bisect')))
    if kind == 'alt':
        q = L.alt_iso(10, 9)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)])
        return H(r'如圖（課本例 1），等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{BD}$、$\overline{CE}$ 分別是 $\overline{AC}$、$\overline{AB}$ 上的高。求證：$\overline{BD}=\overline{CE}$。寫出「已知條件」和「求證結論」。',
                 r'已知：$\overline{AB}=\overline{AC}$、$\overline{BD}\perp\overline{AC}$、$\overline{CE}\perp\overline{AB}$；求證：$\overline{BD}=\overline{CE}$',
                 r'「高」就是垂直：$\angle ADB=\angle AEC=90^\circ$。求證是 $\overline{BD}=\overline{CE}$。', 1, fig)
    q = L.iso_pts(10, 9)
    q['D'] = (0.0, 0.0)
    fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], ticks=[('AB', 1), ('AC', 1)], arcs=[('BAD', None, 26), ('DAC', None, 32)])
    return H(r'如圖（課本 p.132），等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\angle BAC$ 的角平分線交 $\overline{BC}$ 於 $D$。說明 $\overline{AD}$ 平分 $\overline{BC}$。寫出「已知條件」和「求證結論」。',
             r'已知：$\overline{AB}=\overline{AC}$、$\angle BAD=\angle CAD$；求證：$\overline{AD}$ 平分 $\overline{BC}$（$\overline{BD}=\overline{CD}$）',
             r'角平分線給的是 $\angle BAD=\angle CAD$；要推出 $\overline{BD}=\overline{CD}$。', 1, fig)


def a_crit(kind):
    sh = 6.2
    if kind in ('SAS', 'AAS', 'RHS'):
        item = A.crit_q(kind)
        words = {'SAS': r'$\overline{AB}=\overline{DE}$、$\overline{AC}=\overline{DF}$、$\angle A=\angle D$', 'AAS': r'$\angle A=\angle D$、$\angle B=\angle E$、$\overline{AC}=\overline{DF}$',
                 'RHS': r'$\angle C=\angle F=90^\circ$、$\overline{AB}=\overline{DE}$、$\overline{AC}=\overline{DF}$'}[kind]
        fig = F(item)
    elif kind == 'ASA':
        Aa, Bb, Cc = (1.4, 3.0), (0.0, 0.0), (4.4, 0.0)
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': (Aa[0] + sh, Aa[1]), 'E': (sh, 0.0), 'F': (Cc[0] + sh, 0.0)}
        assert L.criterion('ABC', sides=['BC'], angles=['B', 'C']) == 'ASA' and L.congruent(q, 'ABC', 'DEF')
        fig = L.draw(q, polys=[('ABC', YELLOW), ('DEF', YELLOW)], ticks=[('BC', 1), ('EF', 1)], arcs=[('ABC', None), ('DEF', None), ('BCA', None, 16), ('BCA', None, 21), ('EFD', None, 16), ('EFD', None, 21)])
        words = r'$\angle B=\angle E$、$\angle C=\angle F$、$\overline{BC}=\overline{EF}$'
    else:
        Aa, Bb, Cc = (1.0, 3.3), (0.0, 0.0), (4.5, 0.0)
        q = {'A': Aa, 'B': Bb, 'C': Cc, 'D': (Aa[0] + sh, Aa[1]), 'E': (sh, 0.0), 'F': (Cc[0] + sh, 0.0)}
        assert L.criterion('ABC', sides=['AB', 'BC', 'CA']) == 'SSS'
        fig = L.draw(q, polys=[('ABC', YELLOW), ('DEF', YELLOW)], ticks=[('AB', 1), ('DE', 1), ('BC', 2), ('EF', 2), ('CA', 3), ('FD', 3)])
        words = r'$\overline{AB}=\overline{DE}$、$\overline{BC}=\overline{EF}$、$\overline{CA}=\overline{FD}$'
    why = {'SAS': '兩邊和它們的夾角 ∠A', 'AAS': '兩角和其中一角的對邊（AC 不在 ∠A、∠B 之間）', 'RHS': '直角三角形的斜邊和一股', 'ASA': '兩角和它們的夾邊 BC', 'SSS': '三組邊'}[kind]
    return H(rf'如圖，$\triangle ABC$ 和 $\triangle DEF$ 中，{words}。直接使用這三個條件，可以用什麼全等性質說明 $\triangle ABC\cong\triangle DEF$？寫出性質並說明條件的位置。',
             kind, f'{why}對應相等，所以是 {kind} 全等性質。', 1, fig)


def two_tris(n1, n2, shift=6.0, pts=((1.2, 3.0), (0.0, 0.0), (4.4, 0.0))):
    """兩個全等三角形（第二個平移），回傳座標 dict。"""
    q = {}
    for c, (x, y) in zip(n1, pts):
        q[c] = (x, y)
    for c, (x, y) in zip(n2, pts):
        q[c] = (x + shift, y)
    return q


# 3-1(1) 的「理由」題：每題用自己的一張圖與字母，不和本堂其他題位共用圖形（避免題幹印出別題要寫的兩個三角形）
def a_reason(kind):
    if kind == 'side':
        q = {'P': (0.0, 4.2), 'Q': (-2.6, 1.2), 'R': (0.0, -1.4), 'S': (2.6, 1.2)}
        fig = L.draw(q, polys=[('PQRS', PEACH)], segs=['PR'], ticks=[('PQ', 1), ('PS', 1), ('QR', 2), ('SR', 2)])
        return H(r'如圖，四邊形 $PQRS$ 中 $\overline{PQ}=\overline{PS}$、$\overline{QR}=\overline{SR}$。證明時寫「在 $\triangle PQR$ 和 $\triangle PSR$ 中，$\overline{PR}=\overline{PR}$」，寫出這一行直接引用的理由。',
                 '共用邊', r'$\overline{PR}$ 同時是兩個三角形的邊，理由寫「共用邊」。', 1, fig, lambda: L.congruent(q, 'PQR', 'PSR'))
    if kind == 'angle':
        q = {'K': (0.0, 5.0), 'L': (-3.0, 0.0), 'M': (3.0, 0.0)}
        q['U'] = (q['K'][0] + 0.45 * (q['L'][0] - q['K'][0]), q['K'][1] + 0.45 * (q['L'][1] - q['K'][1]))
        q['V'] = (-q['U'][0], q['U'][1])
        fig = L.draw(q, polys=[('KLM', YELLOW)], segs=['LV', 'MU'], ticks=[('KL', 1), ('KM', 1)], arcs=[('KLV', None, 20), ('KMU', None, 20)])
        return H(r'如圖，$U$、$V$ 分別在 $\overline{KL}$、$\overline{KM}$ 上，$\overline{KL}=\overline{KM}$，$\angle KLV=\angle KMU$。證明時寫「在 $\triangle KLV$ 和 $\triangle KMU$ 中，$\angle K=\angle K$」，寫出這一行直接引用的理由。',
                 '共用角', r'$\angle K$ 同時是兩個三角形的角，理由寫「共用角」。', 1, fig, lambda: L.congruent(q, 'KLV', 'KMU'))
    if kind == 'vert':
        q = {'O': (0.0, 0.0), 'G': (-3.0, 1.5), 'H': (-2.6, -1.5)}
        q['J'], q['I'] = (-0.9 * q['G'][0], -0.9 * q['G'][1]), (-0.9 * q['H'][0], -0.9 * q['H'][1])
        fig = L.draw(q, segs=['GJ', 'HI', 'GH', 'IJ'])
        return H(r'如圖，$\overline{GJ}$ 與 $\overline{HI}$ 交於 $O$。證明時寫「在 $\triangle GHO$ 和 $\triangle JIO$ 中，$\angle GOH=\angle JOI$」，寫出這一行直接引用的理由。',
                 '對頂角相等', r'$\angle GOH$ 和 $\angle JOI$ 是兩條直線相交形成的對頂角。', 1, fig, lambda: L.close(L.ang(q['G'], q['O'], q['H']), L.ang(q['J'], q['O'], q['I'])))
    if kind == 'given':
        q = two_tris('LMN', 'RST')
        fig = L.draw(q, polys=[('LMN', PEACH), ('RST', PEACH)], ticks=[('LM', 1), ('RS', 1), ('MN', 2), ('ST', 2)], arcs=[('LMN', None), ('RST', None)])
        return H(r'如圖，題目給 $\overline{LM}=\overline{RS}$、$\angle M=\angle S$、$\overline{MN}=\overline{ST}$，要證 $\triangle LMN\cong\triangle RST$。證明時寫「$\overline{LM}=\overline{RS}$」，寫出這一行直接引用的理由。',
                 '已知', r'$\overline{LM}=\overline{RS}$ 是題目給的條件，理由寫「已知」。', 1, fig, lambda: L.congruent(q, 'LMN', 'RST'))
    q = two_tris('DEF', 'QRS', pts=((1.6, 3.2), (0.0, 0.0), (4.6, 0.6)))
    fig = L.draw(q, polys=[('DEF', YELLOW), ('QRS', YELLOW)])
    return H(r'如圖，已證得 $\triangle DEF\cong\triangle QRS$。接著寫「$\overline{EF}=\overline{RS}$」，寫出這一行直接引用的理由。',
             '對應邊相等（全等三角形的對應邊相等）', r'依 $\triangle DEF\cong\triangle QRS$ 的寫法，$E\leftrightarrow R$、$F\leftrightarrow S$，$\overline{EF}$ 和 $\overline{RS}$ 是對應邊。', 1, fig,
             lambda: L.corresponding('DEF', 'QRS', 'EF', 'RS'))


def a_back(kind):
    if kind in ('base', 'kite'):
        item = A.back_q(kind)
        t1, t2, crit, sol = {
            'base': ('ABD', 'ACE', 'SAS', r'包含 $\overline{AD}$、$\overline{AE}$ 的是 $\triangle ABD$、$\triangle ACE$（$A\leftrightarrow A$、$B\leftrightarrow C$、$D\leftrightarrow E$）：$\overline{AB}=\overline{AC}$（已知）、$\angle B=\angle C$（等腰三角形底角相等）、$\overline{BD}=\overline{CE}$（已知），SAS，對應邊 $\overline{AD}=\overline{AE}$。'),
            'kite': ('ABC', 'ADC', 'SAS', r'包含 $\overline{BC}$、$\overline{DC}$ 的是 $\triangle ABC$、$\triangle ADC$（$B\leftrightarrow D$）：$\overline{AB}=\overline{AD}$（已知）、$\angle BAC=\angle DAC$（已知）、$\overline{AC}$ 共用，SAS，對應邊 $\overline{BC}=\overline{DC}$。'),
        }[kind]
        stem = item['stem'].replace('可以先證明哪兩個三角形全等？', '可以先證明哪兩個三角形全等？寫出兩個三角形、三組條件和要用的全等性質。')
        return H(stem, rf'$\triangle {t1}\cong\triangle {t2}$（{crit}）', sol, 2, F(item))
    if kind == 'par':
        q = {'A': (0, 4), 'B': (7, 4), 'C': (9, 0), 'D': (2, 0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['BD'], ticks=[('AB', 1), ('CD', 1)])
        return H(r'如圖，四邊形 $ABCD$ 中 $\overline{AB}\,//\,\overline{CD}$ 且 $\overline{AB}=\overline{CD}$。要證 $\overline{AD}=\overline{BC}$，可以先證明哪兩個三角形全等？寫出兩個三角形、三組條件和要用的全等性質。',
                 r'$\triangle ABD\cong\triangle CDB$（SAS）', r'$\overline{AB}=\overline{CD}$（已知）、$\angle ABD=\angle CDB$（$\overline{AB}\,//\,\overline{CD}$，內錯角相等）、$\overline{BD}$ 共用，SAS；$A\leftrightarrow C$、$D\leftrightarrow B$，對應邊 $\overline{AD}=\overline{CB}$。', 2, fig,
                 lambda: A.tri_ok(q, 'ABD', 'CDB', 'AD', 'BC'))
    if kind == 'bis':
        q = L.iso_pts(10, 9)
        q['D'] = (0.0, 0.0)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], ticks=[('AB', 1), ('AC', 1)], arcs=[('BAD', None, 26), ('DAC', None, 32)])
        return H(r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{AD}$ 平分 $\angle BAC$。要證 $\overline{BD}=\overline{CD}$，可以先證明哪兩個三角形全等？寫出兩個三角形和要用的全等性質。',
                 r'$\triangle ABD\cong\triangle ACD$（SAS）', r'包含 $\overline{BD}$、$\overline{CD}$ 的是 $\triangle ABD$、$\triangle ACD$：$\overline{AB}=\overline{AC}$、$\angle BAD=\angle CAD$、$\overline{AD}$ 共用，SAS（課本 p.132 分析過程）。', 2, fig,
                 lambda: A.tri_ok(q, 'ABD', 'ACD', 'BD', 'CD'))
    if kind == 'third':
        q = L.frac_iso(Rational(1, 3), 12, 9)
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'])
        return H(r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{AD}=\frac{1}{3}\overline{AB}$、$\overline{AE}=\frac{1}{3}\overline{AC}$。要證 $\overline{BE}=\overline{CD}$，可以先證明哪兩個三角形全等？寫出兩個三角形和要用的全等性質。',
                 r'$\triangle ABE\cong\triangle ACD$（SAS）', r'$\overline{AD}=\overline{AE}$（兩腰的三分之一），加上 $\overline{AB}=\overline{AC}$、$\angle A$ 共用，SAS。', 2, fig,
                 lambda: A.tri_ok(q, 'ABE', 'ACD', 'BE', 'CD'))
    # 平行四邊形的對角線（八年級已學：平行四邊形兩雙對邊分別平行、相等）
    q = {'A': (1.6, 3.6), 'B': (0.0, 0.0), 'C': (6.4, 0.0), 'D': (8.0, 3.6)}
    q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
    return H(r'如圖，平行四邊形 $ABCD$ 的兩條對角線交於 $O$。要證 $\overline{AO}=\overline{CO}$，可以先證明哪兩個三角形全等？寫出兩個三角形、三組條件和要用的全等性質。',
             r'$\triangle AOB\cong\triangle COD$（ASA）', r'$\angle OAB=\angle OCD$（$\overline{AB}\,//\,\overline{CD}$，內錯角相等）、$\overline{AB}=\overline{CD}$（平行四邊形對邊相等）、$\angle OBA=\angle ODC$（內錯角相等），ASA；對應邊 $\overline{AO}=\overline{CO}$。（也可以寫 $\triangle AOD\cong\triangle COB$。）', 2, fig,
             lambda: L.congruent(q, 'AOB', 'COD') and L.close(L.dist(q['A'], q['O']), L.dist(q['C'], q['O'])))


def a_write(kind):
    # 第 9 次複審：bis、alt、mid 的完整證明已在 a-write、a-ex1、a-ex1-practice 公布，作業改用 zx、rectW、rhE（課堂沒有的構形）
    if kind == 'zx':
        q = {'K': (0.0, 3.0), 'L': (4.0, 3.0), 'M': (2.0, 0.0), 'N': (6.0, 0.0)}
        q['X'] = L.meet(q['K'], q['N'], q['L'], q['M'])
        fig = L.draw(q, segs=['KL', 'MN', 'KN', 'LM'], ticks=[('KL', 1), ('MN', 1)])
        return H(r'如圖，$\overline{KL}\,//\,\overline{MN}$ 且 $\overline{KL}=\overline{MN}$，$\overline{KN}$ 與 $\overline{LM}$ 交於 $X$。寫出完整的證明：$\overline{KX}=\overline{NX}$。',
                 r'$\triangle KLX\cong\triangle NMX$（ASA），故 $\overline{KX}=\overline{NX}$',
                 r'∵ $\overline{KL}\,//\,\overline{MN}$，∴ $\angle LKX=\angle MNX$、$\angle KLX=\angle NMX$（內錯角相等）。在 $\triangle KLX$ 和 $\triangle NMX$ 中，∵ $\angle LKX=\angle MNX$、$\overline{KL}=\overline{NM}$（已知）、$\angle KLX=\angle NMX$，∴ $\triangle KLX\cong\triangle NMX$（ASA），故 $\overline{KX}=\overline{NX}$（對應邊相等）。', 3, fig,
                 lambda: L.congruent(q, 'KLX', 'NMX'))
    if kind == 'rectW':
        q = {'W': (0.0, 3.0), 'X': (0.0, 0.0), 'Y': (5.0, 0.0), 'Z': (5.0, 3.0)}
        fig = L.draw(q, polys=[('WXYZ', PEACH)], segs=['WY', 'XZ'], rights=['WXY', 'XWZ'])
        return H(r'如圖，四邊形 $WXYZ$ 是長方形。寫出完整的證明：對角線 $\overline{WY}=\overline{XZ}$。',
                 r'$\triangle WXY\cong\triangle XWZ$（SAS），故 $\overline{WY}=\overline{XZ}$',
                 r'在 $\triangle WXY$ 和 $\triangle XWZ$ 中，∵ $\overline{XY}=\overline{WZ}$（長方形的對邊相等）、$\angle WXY=\angle XWZ=90^\circ$（長方形的內角）、$\overline{WX}=\overline{XW}$（共用邊），∴ $\triangle WXY\cong\triangle XWZ$（SAS），故 $\overline{WY}=\overline{XZ}$（對應邊相等）。', 3, fig,
                 lambda: L.congruent(q, 'WXY', 'XWZ'))
    if kind == 'rhE':
        # pgO 和 q4-5（平行四邊形對角線，問全等性質）重複，改用菱形 EFGH
        q = {'E': (0.0, 3.0), 'F': (-2.2, 0.0), 'G': (0.0, -3.0), 'H': (2.2, 0.0)}
        fig = L.draw(q, polys=[('EFGH', PEACH)], segs=['EG'], ticks=[('EF', 1), ('FG', 1), ('GH', 1), ('HE', 1)])
        return H(r'如圖，四邊形 $EFGH$ 是菱形（四邊等長）。寫出完整的證明：對角線 $\overline{EG}$ 平分 $\angle FEH$。',
                 r'$\triangle EFG\cong\triangle EHG$（SSS），故 $\angle FEG=\angle HEG$',
                 r'在 $\triangle EFG$ 和 $\triangle EHG$ 中，∵ $\overline{EF}=\overline{EH}$、$\overline{FG}=\overline{HG}$（菱形四邊等長）、$\overline{EG}=\overline{EG}$（共用邊），∴ $\triangle EFG\cong\triangle EHG$（SSS），故 $\angle FEG=\angle HEG$（對應角相等），即 $\overline{EG}$ 平分 $\angle FEH$。', 3, fig,
                 lambda: L.congruent(q, 'EFG', 'EHG'))
    if kind == 'bis':
        fig = F(A.order_q('bis'))
        return H(r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{AD}$ 平分 $\angle BAC$。用「∵…∴…」寫出完整的證明：$\overline{AD}$ 平分 $\overline{BC}$。',
                 r'$\triangle ABD\cong\triangle ACD$（SAS），得 $\overline{BD}=\overline{CD}$，故 $\overline{AD}$ 平分 $\overline{BC}$',
                 r'在 $\triangle ABD$ 和 $\triangle ACD$ 中，∵ $\overline{AB}=\overline{AC}$（已知）、$\angle BAD=\angle CAD$（已知）、$\overline{AD}=\overline{AD}$（共用邊），∴ $\triangle ABD\cong\triangle ACD$（SAS），得 $\overline{BD}=\overline{CD}$（對應邊相等），故 $\overline{AD}$ 平分 $\overline{BC}$。', 3, fig)
    if kind == 'alt':
        fig = F(A.order_q('alt'))
        return H(r'如圖（課本例 1），等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{BD}$、$\overline{CE}$ 是兩腰上的高。寫出完整的證明：$\overline{BD}=\overline{CE}$。',
                 r'$\triangle ABD\cong\triangle ACE$（AAS），故 $\overline{BD}=\overline{CE}$',
                 r'在 $\triangle ABD$ 和 $\triangle ACE$ 中，∵ $\angle A=\angle A$（共用角）、$\angle ADB=\angle AEC=90^\circ$（高）、$\overline{AB}=\overline{AC}$（已知），∴ $\triangle ABD\cong\triangle ACE$（AAS），故 $\overline{BD}=\overline{CE}$（對應邊相等）。', 3, fig)
    if kind == 'mid':
        fig = F(A.order_q('mid'))
        return H(r'如圖（課本 p.135 隨堂），等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$D$、$E$ 分別是 $\overline{AB}$、$\overline{AC}$ 的中點。寫出完整的證明：$\overline{BE}=\overline{CD}$。',
                 r'$\triangle ABE\cong\triangle ACD$（SAS），故 $\overline{BE}=\overline{CD}$',
                 r'(1) ∵ $D$、$E$ 是中點，∴ $\overline{AD}=\frac{1}{2}\overline{AB}$、$\overline{AE}=\frac{1}{2}\overline{AC}$，又 $\overline{AB}=\overline{AC}$，得 $\overline{AD}=\overline{AE}$。(2) 在 $\triangle ABE$ 和 $\triangle ACD$ 中，∵ $\overline{AB}=\overline{AC}$（已知）、$\angle A=\angle A$（共用角）、$\overline{AE}=\overline{AD}$，∴ $\triangle ABE\cong\triangle ACD$（SAS），故 $\overline{BE}=\overline{CD}$（對應邊相等）。', 3, fig)
    if kind == 'cross':
        q = {'E': (0, 0), 'A': (-3.2, -1.4), 'B': (3.2, 1.4), 'C': (-2.6, 1.6), 'D': (2.6, -1.6)}
        fig = L.draw(q, segs=['AB', 'CD', 'AC', 'BD'], ticks=[('AE', 1), ('BE', 1), ('CE', 2), ('DE', 2)])
        return H(r'如圖，$\overline{AB}$ 與 $\overline{CD}$ 互相平分於 $E$ 點（課本 p.145 自我檢核 1 的圖）。寫出完整的證明：$\angle A=\angle B$。',
                 r'$\triangle AEC\cong\triangle BED$（SAS），故 $\angle A=\angle B$',
                 r'在 $\triangle AEC$ 和 $\triangle BED$ 中，∵ $\overline{AE}=\overline{BE}$（已知）、$\angle AEC=\angle BED$（對頂角相等）、$\overline{CE}=\overline{DE}$（已知），∴ $\triangle AEC\cong\triangle BED$（SAS），故 $\angle A=\angle B$（對應角相等）。', 3, fig,
                 lambda: L.congruent(q, 'AEC', 'BED'))
    # 課本 p.146 自我評量第 1 題
    q = {'A': (0, 0), 'B': (6, 0), 'C': (4.6, 3.4), 'D': (1.4, 3.4)}
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'], arcs=[('ABC', None, 18), ('DAB', None, 18), ('CAB', None, 30), ('ABD', None, 30)])
    return H(r'如圖，四邊形 $ABCD$ 中，$\angle CBA=\angle DAB$，$\angle CAB=\angle DBA$。證明：$\overline{AC}=\overline{BD}$（課本 p.146 自我評量第 1 題）。',
             r'$\triangle ABC\cong\triangle BAD$（ASA），故 $\overline{AC}=\overline{BD}$',
             r'在 $\triangle ABC$ 和 $\triangle BAD$ 中，∵ $\angle CBA=\angle DAB$（已知）、$\overline{AB}=\overline{AB}$（共用邊）、$\angle CAB=\angle DBA$（已知），∴ $\triangle ABC\cong\triangle BAD$（ASA），故 $\overline{AC}=\overline{BD}$（對應邊相等）。', 3, fig,
             lambda: L.congruent(q, 'ABC', 'BAD') and L.criterion('ABC', sides=['AB'], angles=['A', 'B']) == 'ASA')


def a_alt(leg, base):
    h = sqrt(leg ** 2 - Rational(base, 2) ** 2)
    ce = Rational(base) * h / leg
    q = L.alt_iso(leg, base)
    fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['BD', 'CE'], rights=['ADB', 'AEC'], ticks=[('AB', 1), ('AC', 1)], sides=[('BC', str(base)), ('AB', str(leg), 0.75)])
    return H(rf'如圖，等腰 $\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$，$\overline{{BC}}={base}$，$\overline{{BD}}$、$\overline{{CE}}$ 分別是兩腰上的高。求 $\overline{{CE}}$ 的長，並寫出過程。',
             f'${T(ce)}$', rf'底邊上的高 $=\sqrt{{{leg}^2-{T(Rational(base, 2))}^2}}={T(h)}$，面積 $=\frac{{1}}{{2}}\times{base}\times{T(h)}={T(base * h / 2)}$；又面積 $=\frac{{1}}{{2}}\times{leg}\times\overline{{CE}}$，$\overline{{CE}}={T(ce)}$（$=\overline{{BD}}$）。', 2, fig,
             lambda: L.close(L.dist(q['C'], q['E']), float(ce)))


def a_frac(t, leg, ask):
    q = L.frac_iso(t, leg, 9)
    fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CD'], sides=[('AB', str(leg), float(t) / 2 if t >= Rational(1, 2) else float(1 + t) / 2)])
    tt = T(t)
    if ask == 'AE':
        # 只問長度；不在題幹點名兩個三角形（那是題位 q5、q9 要學生自己寫的）
        ans, bd = t * leg, (1 - t) * leg
        return H(rf'如圖，等腰 $\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$，$\overline{{AD}}={tt}\overline{{AB}}$、$\overline{{AE}}={tt}\overline{{AC}}$。求 $\overline{{AE}}$ 和 $\overline{{BD}}$ 的長。',
                 rf'$\overline{{AE}}={T(ans)}$、$\overline{{BD}}={T(bd)}$', rf'$\overline{{AE}}={tt}\times{leg}={T(ans)}$；$\overline{{AD}}={tt}\times{leg}={T(ans)}$，$\overline{{BD}}={leg}-{T(ans)}={T(bd)}$。', 1, fig,
                 lambda: L.close(L.dist(q['A'], q['E']), float(ans)) and L.close(L.dist(q['B'], q['D']), float(bd)))
    ans = (1 - t) * leg
    return H(rf'如圖，等腰 $\triangle ABC$ 中 $\overline{{AB}}=\overline{{AC}}={leg}$，$\overline{{AD}}={tt}\overline{{AB}}$、$\overline{{AE}}={tt}\overline{{AC}}$。求 $\overline{{EC}}$ 的長。',
             f'${T(ans)}$', rf'$\overline{{AE}}={tt}\times{leg}={T(t * leg)}$，$\overline{{EC}}={leg}-{T(t * leg)}={T(ans)}$。', 1, fig, lambda: L.close(L.dist(q['E'], q['C']), float(ans)))


def a_proof_vs(kind):
    texts = {
        1: ('小翊量了 5 個等腰三角形，頂角平分線都把底邊平分，於是說「所有等腰三角形都是這樣」。這樣算是證明嗎？說明理由。', '不算；只是舉例', '5 個只是例子，等腰三角形有無限多個，而且量測有誤差。要用已知條件和已確認的性質推理（例如 SAS 證 △ABD≅△ACD）才是證明。'),
        2: ('小妍在課堂上拖動等腰三角形的頂點 A，試了 8 個不同的位置，BD 和 CD 都一樣長，就說「頂角平分線一定平分底邊」。說明為什麼還需要證明。', '試的只是 8 個例子，量也有誤差', '等腰三角形有無限多個，試再多次也只是例子；要用已知條件（AB＝AC、AD 平分 ∠BAC）和已確認的性質（SAS 全等、對應邊相等）推理，才能說明每一個都成立。'),
        3: ('證明時，可以寫「∵ BD＝CD（看起來一樣長）」嗎？說明可以當理由的有哪些。', '不可以；理由要是已知條件或已確認的性質', '看起來、量起來都不能當理由。可以當理由的：題目的已知、共用邊、共用角、對頂角、全等性質、對應邊相等、平行線截角性質…'),
        4: ('寫證明時，能不能把要證的結論寫在「∵」的條件裡？說明理由。', '不能', '要證的結論在證出來之前不能用，否則等於「用結論證明結論」（循環論證）。'),
        5: ('說明「逆推分析」和「書寫證明」的順序有什麼不同。', '分析由結論往回找；書寫由已知往結論推', '逆推分析：從要證的結論出發，問「要得到它，需要先知道什麼」，一路往回找到已知條件。書寫證明：反過來，從已知條件出發，每一步寫出理由，一路推到結論。'),
    }
    stem, ans, sol = texts[kind]
    q = L.iso_pts(10, 9)
    q['D'] = (0.0, 0.0)
    fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], ticks=[('AB', 1), ('AC', 1)], arcs=[('BAD', None, 26), ('DAC', None, 32)])
    return H(stem, ans, sol, 2, fig)


# 找錯題：每題用自己的字母與圖，不印出本節其他題位（q4、q5）要寫的全等式
def a_err(kind):
    if kind == 'corr':
        item = A.find_err(kind)
        stem = item['stem'].replace('哪一步有問題？', '指出哪一步有問題，並改正。').replace('哪裡有問題？', '指出哪裡有問題，並改正。')
        return H(stem, item['options'][0][0], item['explanation'], 2, F(item))
    if kind == 'circular':
        q = {'X': (0.0, 0.0), 'Y': (6.0, 0.0), 'W': (1.2, 3.2), 'Z': (4.8, 3.2)}
        fig = L.draw(q, polys=[('WXYZ', PEACH)], segs=['WY', 'ZX'], ticks=[('WX', 1), ('ZY', 1), ('WY', 2), ('ZX', 2)])
        return H('如圖，$\\overline{WX}=\\overline{ZY}$、$\\overline{WY}=\\overline{ZX}$。小明證明 $\\angle XWY=\\angle YZX$：\n'
                 '① $\\overline{WX}=\\overline{ZY}$（已知）\n② $\\overline{WY}=\\overline{ZX}$（已知）\n③ $\\angle XWY=\\angle YZX$（已知）\n'
                 '④ $\\triangle WXY\\cong\\triangle ZYX$（SAS），故 $\\angle XWY=\\angle YZX$\n指出哪一步有問題，並改正。',
                 r'第③步：$\angle XWY=\angle YZX$ 是要證的結論，不能當條件', r'③ 應改成 $\overline{XY}=\overline{YX}$（共用邊），用 SSS 得 $\triangle WXY\cong\triangle ZYX$，故 $\angle XWY=\angle YZX$（對應角相等）。', 2, fig,
                 lambda: L.congruent(q, 'WXY', 'ZYX'))
    if kind == 'ssa':
        q = two_tris('GHI', 'JKL', pts=((1.0, 3.2), (0.0, 0.0), (4.6, 0.0)))
        fig = L.draw(q, polys=[('GHI', YELLOW), ('JKL', YELLOW)], ticks=[('GH', 1), ('JK', 1), ('GI', 2), ('JL', 2)], arcs=[('GHI', None), ('JKL', None)])
        return H(r'如圖，小華寫：「在 $\triangle GHI$ 和 $\triangle JKL$ 中，$\overline{GH}=\overline{JK}$、$\overline{GI}=\overline{JL}$、$\angle H=\angle K$，所以 $\triangle GHI\cong\triangle JKL$（SAS）。」這樣寫對嗎？指出問題並改正。',
                 r'不對：$\angle H$ 不是 $\overline{GH}$、$\overline{GI}$ 的夾角，不能用 SAS', r'SAS 的角要夾在兩組邊之間：$\overline{GH}$、$\overline{GI}$ 的夾角是 $\angle G$。要改成「$\angle G=\angle J$」才能用 SAS；只有 $\angle H=\angle K$ 時兩個三角形不一定全等。', 2, fig,
                 lambda: L.criterion('GHI', sides=['GH', 'GI'], angles=['H']) is None)
    if kind == 'reason':
        q = two_tris('STU', 'VWX', pts=((1.4, 3.0), (0.0, 0.0), (4.6, 0.0)))
        fig = L.draw(q, polys=[('STU', PEACH), ('VWX', PEACH)], ticks=[('SU', 1), ('VX', 1)], arcs=[('TSU', None, 18), ('WVX', None, 18), ('STU', None, 16), ('STU', None, 21), ('VWX', None, 16), ('VWX', None, 21)])
        return H(r'如圖，小華寫：「∵ $\angle S=\angle V$（已知）、$\angle T=\angle W$（已知）、$\overline{SU}=\overline{VX}$（已知），∴ $\triangle STU\cong\triangle VWX$（ASA）」。指出錯誤並改正。',
                 '全等性質寫錯，應該是 AAS', r'$\overline{SU}$ 不在 $\angle S$、$\angle T$ 之間（它是 $\angle T$ 的對邊），所以是 AAS，不是 ASA。', 2, fig,
                 lambda: L.criterion('STU', sides=['SU'], angles=['S', 'T']) == 'AAS')
    q = two_tris('EFG', 'HIJ', pts=((1.2, 3.0), (0.0, 0.0), (4.4, 0.0)))
    fig = L.draw(q, polys=[('EFG', YELLOW), ('HIJ', YELLOW)], ticks=[('EF', 1), ('HI', 1)], arcs=[('FEG', None), ('IHJ', None)])
    return H(r'如圖，小安要證 $\triangle EFG\cong\triangle HIJ$，寫：「∵ $\overline{EF}=\overline{HI}$（已知）、$\angle E=\angle H$（已知），∴ $\triangle EFG\cong\triangle HIJ$（SAS）」。這個證明少了什麼？把它補完整。',
             r'少了第二組邊 $\overline{EG}=\overline{HJ}$', r'SAS 要兩組邊和它們的夾角：$\angle E$ 夾在 $\overline{EF}$、$\overline{EG}$ 之間，所以要再有 $\overline{EG}=\overline{HJ}$（題目要給出或先證出），才能用 SAS。', 2, fig)


def a_par(x, kind):
    item = A.par_angle(x, kind)
    ans = item['options'][0][0]
    return H(item['stem'].replace('標「?」的角是多少度？', '求標「?」的角，並寫出理由。'), ans + '°' if not ans.startswith('$') else ans.replace('$', '') + '°', item['explanation'], 1, F(item))


A_SLOTS = [
    ('q1', 0, [a_given('mid'), a_given('par'), a_given('bis'), a_given('alt'), a_given('intro')]),
    ('q2', 2, [a_crit('SAS'), a_crit('AAS'), a_crit('RHS'), a_crit('ASA'), a_crit('SSS')]),
    ('q3', 1, [a_reason('side'), a_reason('angle'), a_reason('vert'), a_reason('given'), a_reason('corr')]),
    ('q4', 1, [a_back('base'), a_back('kite'), a_back('third'), a_back('par'), a_back('pgram')]),
    ('q5', 1, [a_write('zx'), a_write('rectW'), a_write('rhE'), a_write('cross'), a_write('self1')]),
    ('q6', 2, [a_alt(10, 12), a_alt(5, 6), a_alt(25, 14), a_alt(17, 16), a_alt(13, 10)]),
    ('q7', 2, [a_frac(Rational(1, 2), 12, 'AE'), a_frac(Rational(1, 3), 12, 'AE'), a_frac(Rational(1, 4), 16, 'EC'), a_frac(Rational(1, 2), 14, 'EC'), a_frac(Rational(2, 3), 9, 'AE')]),
    ('q8', 0, [a_proof_vs(i) for i in (1, 2, 3, 4, 5)]),
    ('q9', 1, [a_err('circular'), a_err('ssa'), a_err('corr'), a_err('reason'), a_err('missing')]),
    ('q10', 0, [a_par(62, 'corr'), a_par(55, 'alt'), a_par(70, 'co'), a_par(48, 'alt'), a_par(66, 'co')]),
]


# ═════════════════ 3-1(2) 全等與相似性質的應用 ═════════════════
def num_ans(item):
    o = item['options'][0][0]
    return o


def b_from(item, ask_new, space=2):
    stem = re.sub(r'是多少度？$', '是多少度？寫出過程。', item['stem'])
    stem = re.sub(r'的長是多少？$', '的長是多少？寫出過程。', stem)
    stem = stem if stem != item['stem'] else item['stem'] + ask_new
    return H(stem, num_ans(item), item['explanation'], space, item.get('figure'))


def b_reason(kind):
    q = L.squares(5, 2.4)
    fig = L.draw(q, polys=[('ABCD', YELLOW), ('AEFG', PEACH)], segs=['DE', 'BG'], rights=['DAE', 'BAG'])
    if kind == 'full':
        return H(r'如圖（課本例 2），四邊形 $ABCD$、$AEFG$ 都是正方形，$E$ 在 $\overline{AB}$ 上。寫出完整的證明：$\overline{DE}=\overline{BG}$。',
                 r'$\triangle ADE\cong\triangle ABG$（SAS），故 $\overline{DE}=\overline{BG}$',
                 r'在 $\triangle ADE$ 和 $\triangle ABG$ 中，∵ $\overline{AE}=\overline{AG}$（$AEFG$ 為正方形）、$\overline{AD}=\overline{AB}$（$ABCD$ 為正方形）、$\angle DAE=\angle BAG=90^\circ$（皆為正方形），∴ $\triangle ADE\cong\triangle ABG$（SAS），故 $\overline{DE}=\overline{BG}$（對應邊相等）。', 3, fig,
                 lambda: L.congruent(q, 'ADE', 'ABG'))
    if kind == 'sqbf':
        q = {'A': (0.0, 5.0), 'B': (0.0, 0.0), 'C': (5.0, 0.0), 'D': (5.0, 5.0), 'E': (2.0, 0.0), 'F': (5.0, 2.0)}
        fig = L.draw(q, polys=[('ABCD', YELLOW)], segs=['AE', 'BF'], ticks=[('BE', 1), ('CF', 1)])
        return H(r'如圖，正方形 $ABCD$ 中，$E$、$F$ 分別在 $\overline{BC}$、$\overline{CD}$ 上，且 $\overline{BE}=\overline{CF}$。寫出完整的證明：$\overline{AE}=\overline{BF}$。',
                 r'$\triangle ABE\cong\triangle BCF$（SAS），故 $\overline{AE}=\overline{BF}$',
                 r'在 $\triangle ABE$ 和 $\triangle BCF$ 中，∵ $\overline{AB}=\overline{BC}$（正方形四邊相等）、$\angle ABE=\angle BCF=90^\circ$（正方形的內角）、$\overline{BE}=\overline{CF}$（已知），∴ $\triangle ABE\cong\triangle BCF$（SAS），故 $\overline{AE}=\overline{BF}$（對應邊相等）。', 3, fig,
                 lambda: L.congruent(q, 'ABE', 'BCF'))
    if kind == 'rhomb':
        import math
        A_, B_ = (0.0, 0.0), (5.0, 0.0)
        D_ = (5 * math.cos(math.radians(70)), 5 * math.sin(math.radians(70)))
        q = {'A': A_, 'B': B_, 'D': D_, 'C': (B_[0] + D_[0], D_[1]), 'E': (2.0, 0.0), 'F': (0.4 * D_[0], 0.4 * D_[1])}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['CE', 'CF'], ticks=[('AE', 1), ('AF', 1)])
        return H(r'如圖，菱形 $ABCD$ 中，$E$、$F$ 分別在 $\overline{AB}$、$\overline{AD}$ 上，且 $\overline{AE}=\overline{AF}$。寫出完整的證明：$\overline{CE}=\overline{CF}$。',
                 r'$\triangle CBE\cong\triangle CDF$（SAS），故 $\overline{CE}=\overline{CF}$',
                 r'∵ $\overline{AB}=\overline{AD}$（菱形四邊相等）、$\overline{AE}=\overline{AF}$（已知），∴ $\overline{BE}=\overline{DF}$。在 $\triangle CBE$ 和 $\triangle CDF$ 中，∵ $\overline{CB}=\overline{CD}$（菱形四邊相等）、$\angle B=\angle D$（平行四邊形對角相等）、$\overline{BE}=\overline{DF}$，∴ $\triangle CBE\cong\triangle CDF$（SAS），故 $\overline{CE}=\overline{CF}$（對應邊相等）。', 3, fig,
                 lambda: L.congruent(q, 'CBE', 'CDF'))
    if kind == 'eqfull':
        fig2 = F(B.eq_angle(40))
        return H(r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$、$\angle BAC=40^\circ$，在兩腰往外作正 $\triangle ABD$、正 $\triangle ACE$。先求 $\angle BAE$、$\angle DAC$，再寫出完整的證明：$\overline{BE}=\overline{CD}$。',
                 r'$\triangle ABE\cong\triangle ADC$（SAS），故 $\overline{BE}=\overline{CD}$',
                 r'(1) $\angle DAB=\angle CAE=60^\circ$，得 $\angle BAE=\angle DAC=40^\circ+60^\circ=100^\circ$。(2) 在 $\triangle ABE$ 和 $\triangle ADC$ 中，∵ $\overline{AB}=\overline{AD}$（$\triangle ABD$ 為正三角形）、$\angle BAE=\angle DAC$、$\overline{AE}=\overline{AC}$（$\triangle ACE$ 為正三角形），∴ $\triangle ABE\cong\triangle ADC$（SAS），故 $\overline{BE}=\overline{CD}$。', 3, fig2,
                 lambda: L.congruent(B.out_equil(40), 'ABE', 'ADC') and L.close(L.ang(B.out_equil(40)['B'], (0.0, 0.0), B.out_equil(40)['E']), 100))
    fig2 = F(B.sq_angle(50))
    return H(r'如圖，$\triangle ABC$ 中 $\angle BAC$ 是銳角，在兩邊往外作正方形 $ABDE$、$ACFG$。寫出完整的證明：$\overline{BG}=\overline{CE}$。',
             r'$\triangle ABG\cong\triangle AEC$（SAS），故 $\overline{BG}=\overline{CE}$',
             r'$\angle BAG=\angle BAC+90^\circ=\angle EAC$；∵ $\overline{AB}=\overline{AE}$、$\angle BAG=\angle EAC$、$\overline{AG}=\overline{AC}$（正方形），∴ $\triangle ABG\cong\triangle AEC$（SAS），故 $\overline{BG}=\overline{CE}$。', 3, fig2,
             lambda: L.congruent(B.out_squares(50), 'ABG', 'AEC'))


# 相似式的寫法：五題各用自己的圖。例 3（長方形）與隨堂（正三角形）的圖只留給 q5～q8 算角度與長度，
# 這裡不再印「已證 ∠1＝∠3」「已證 ∠1＝∠2」這類 q5、q7 要用的關鍵等式。
SIM_WRITE = '寫出相似的兩個三角形（頂點順序要對應），並說明對應的頂點。'


def b_sim(kind):
    if kind == 'ade':
        item = B.sim_order(kind)
        stem = item['stem'].replace('下列哪一個相似式一定成立？', SIM_WRITE)
        assert SIM_WRITE in stem
        return H(stem, item['options'][0][0], item['explanation'], 2, F(item))
    if kind == 'adb':
        q = {'B': (0.0, 0.0), 'C': (8.0, 0.0), 'A': (2.0, 4.0)}
        q['D'] = (L.dist(q['A'], q['B']) ** 2 / 8.0, 0.0)
        fig = L.draw(q, polys=[('ABC', YELLOW)], segs=['AD'], arcs=[('BAD', None, 24), ('ACB', None, 24)])
        return H(r'如圖，$D$ 在 $\triangle ABC$ 的 $\overline{BC}$ 上，$\angle BAD=\angle C$。' + SIM_WRITE,
                 r'$\triangle BAD\sim\triangle BCA$', r'$\angle B$ 共用、$\angle BAD=\angle BCA$（已知），AA 相似。對應頂點 $B\leftrightarrow B$、$A\leftrightarrow C$、$D\leftrightarrow A$，寫成 $\triangle BAD\sim\triangle BCA$。', 2, fig,
                 lambda: L.similar(q, 'BAD', 'BCA'))
    if kind == 'par':
        q = {'C': (0.0, 0.0), 'A': (-3.4, 2.2), 'B': (-1.0, 2.2)}
        q['E'], q['D'] = (-1.4 * q['A'][0], -1.4 * q['A'][1]), (-1.4 * q['B'][0], -1.4 * q['B'][1])
        fig = L.draw(q, segs=['AE', 'BD', 'AB', 'DE'])
        return H(r'如圖，$\overline{AE}$ 與 $\overline{BD}$ 交於 $C$，且 $\overline{AB}\,//\,\overline{DE}$。' + SIM_WRITE,
                 r'$\triangle ABC\sim\triangle EDC$', r'$\angle BAC=\angle DEC$（內錯角相等）、$\angle ACB=\angle ECD$（對頂角相等），AA 相似。對應頂點 $A\leftrightarrow E$、$B\leftrightarrow D$、$C\leftrightarrow C$，寫成 $\triangle ABC\sim\triangle EDC$。', 2, fig,
                 lambda: L.similar(q, 'ABC', 'EDC'))
    if kind == 'alt2':
        q = {'A': (2.2, 5.0), 'B': (0.0, 0.0), 'C': (6.0, 0.0)}
        q['E'] = L.foot(q['B'], q['A'], q['C'])
        q['F'] = L.foot(q['C'], q['A'], q['B'])
        fig = L.draw(q, polys=[('ABC', PEACH)], segs=['BE', 'CF'], rights=['AEB', 'AFC'])
        return H(r'如圖，$\overline{BE}$、$\overline{CF}$ 分別是 $\triangle ABC$ 中 $\overline{AC}$、$\overline{AB}$ 上的高。' + SIM_WRITE,
                 r'$\triangle ABE\sim\triangle ACF$', r'$\angle A$ 共用、$\angle AEB=\angle AFC=90^\circ$，AA 相似。對應頂點 $A\leftrightarrow A$、$B\leftrightarrow C$、$E\leftrightarrow F$，寫成 $\triangle ABE\sim\triangle ACF$。', 2, fig,
                 lambda: L.similar(q, 'ABE', 'ACF'))
    q = {'A': (1.2, 3.0), 'B': (0.0, 0.0), 'C': (4.2, 0.0)}
    # △DEF 是 △ABC 放大 1.3 倍後重新命名：A→E、B→F、C→D
    for src, dst in (('A', 'E'), ('B', 'F'), ('C', 'D')):
        q[dst] = (1.3 * q[src][0] + 6.0, 1.3 * q[src][1])
    fig = L.draw(q, polys=[('ABC', YELLOW), ('DEF', YELLOW)], arcs=[('BAC', None, 18), ('FED', None, 18), ('ABC', None, 16), ('ABC', None, 21), ('EFD', None, 16), ('EFD', None, 21)])
    return H(r'如圖，$\triangle ABC$ 和 $\triangle DEF$ 中，$\angle A=\angle E$、$\angle B=\angle F$。' + SIM_WRITE,
             r'$\triangle ABC\sim\triangle EFD$', r'兩組角相等，AA 相似。對應頂點 $A\leftrightarrow E$、$B\leftrightarrow F$，剩下的 $C\leftrightarrow D$，寫成 $\triangle ABC\sim\triangle EFD$。', 2, fig,
             lambda: L.similar(q, 'ABC', 'EFD'))


# 找錯題：除了直角三角形斜邊上的高（ratio），其餘用自己的字母與圖，不印出例 2、例 3、隨堂的關鍵步驟
def b_err(kind):
    if kind == 'simgen':
        q = {'K': (1.0, 3.0), 'L': (0.0, 0.0), 'M': (4.4, 0.0)}
        for src, dst in (('K', 'U'), ('L', 'W'), ('M', 'V')):
            q[dst] = (1.25 * q[src][0] + 6.0, 1.25 * q[src][1])
        fig = L.draw(q, polys=[('KLM', YELLOW), ('UVW', YELLOW)], arcs=[('LKM', None, 18), ('WUV', None, 18), ('KLM', None, 16), ('KLM', None, 21), ('UWV', None, 16), ('UWV', None, 21)])
        return H(r'如圖，$\angle K=\angle U$、$\angle L=\angle W$。小華寫：「∴ $\triangle KLM\sim\triangle UVW$（AA）」。指出錯誤並改正。',
                 r'對應頂點寫錯，應該是 $\triangle KLM\sim\triangle UWV$', r'$K\leftrightarrow U$、$L\leftrightarrow W$，剩下 $M\leftrightarrow V$，相似式要照對應順序寫成 $\triangle KLM\sim\triangle UWV$。', 2, fig,
                 lambda: L.similar(q, 'KLM', 'UWV') and not L.similar(q, 'KLM', 'UVW'))
    if kind == 'circgen':
        q = {'E': (0.0, 2.0), 'F': (2.6, 4.0), 'G': (7.0, 2.0), 'H': (2.6, 0.0)}
        fig = L.draw(q, polys=[('EFGH', PEACH)], segs=['EG'], ticks=[('EF', 1), ('EH', 1), ('FG', 2), ('HG', 2)])
        return H('如圖，$\\overline{EF}=\\overline{EH}$、$\\overline{FG}=\\overline{HG}$。小美證明 $\\angle F=\\angle H$：\n'
                 '① $\\overline{EF}=\\overline{EH}$（已知）　② $\\overline{FG}=\\overline{HG}$（已知）　③ $\\angle F=\\angle H$\n'
                 '④ 所以 $\\triangle EFG\\cong\\triangle EHG$（SAS），故 $\\angle F=\\angle H$\n指出哪一步有問題，並改正。',
                 r'第③步：用了要證的結論 $\angle F=\angle H$', r'③ 應改成 $\overline{EG}=\overline{EG}$（共用邊），用 SSS 得 $\triangle EFG\cong\triangle EHG$，故 $\angle F=\angle H$（對應角相等）。', 2, fig,
                 lambda: L.congruent(q, 'EFG', 'EHG'))
    if kind == 'sassim':
        q = {'P': (1.0, 2.4), 'Q': (0.0, 0.0), 'R': (3.4, 0.0)}
        for c in 'PQR':
            q['STU'['PQR'.index(c)]] = (1.5 * q[c][0] + 5.0, 1.5 * q[c][1])
        fig = L.draw(q, polys=[('PQR', PEACH), ('STU', PEACH)], arcs=[('PQR', None), ('STU', None)])
        return H(r'如圖，$\triangle PQR$ 和 $\triangle STU$ 中 $\overline{PQ}:\overline{ST}=\overline{PR}:\overline{SU}=2:3$，$\angle Q=\angle T$。小安說：「所以 $\triangle PQR\sim\triangle STU$（SAS 相似性質）。」指出錯誤並改正。',
                 r'$\angle Q$ 不是 $\overline{PQ}$、$\overline{PR}$ 的夾角，不能用 SAS 相似性質', r'SAS 相似性質的角要夾在成比例的兩邊之間：$\overline{PQ}$、$\overline{PR}$ 的夾角是 $\angle P$，要有 $\angle P=\angle S$ 才能用。', 2, fig)
    if kind == 'rhsleg':
        q = {'Z': (0.0, 0.0), 'X': (0.0, 3.0), 'Y': (4.0, 0.0)}
        for c, d in (('Z', 'W'), ('X', 'U'), ('Y', 'V')):
            q[d] = (q[c][0] + 6.0, q[c][1])
        fig = L.draw(q, polys=[('XYZ', YELLOW), ('UVW', YELLOW)], rights=['XZY', 'UWV'], ticks=[('XZ', 1), ('UW', 1), ('YZ', 2), ('VW', 2)])
        return H(r'如圖，$\triangle XYZ$ 和 $\triangle UVW$ 中 $\angle Z=\angle W=90^\circ$、$\overline{XZ}=\overline{UW}$、$\overline{YZ}=\overline{VW}$。小美寫：「∴ $\triangle XYZ\cong\triangle UVW$（RHS）」。指出錯誤並改正。',
                 '性質寫錯：兩組相等的邊都是股，應該用 SAS', r'RHS 要斜邊和一股相等。$\overline{XZ}$、$\overline{YZ}$ 都是股，它們的夾角是直角 $\angle Z=\angle W$，所以是 SAS。', 2, fig,
                 lambda: L.congruent(q, 'XYZ', 'UVW'))
    if kind == 'ratio':
        item = B.find_err('alt')
        q = {'C': (0.0, 0.0), 'A': (0.0, 6.0), 'B': (8.0, 0.0)}
        q['D'] = L.foot(q['C'], q['A'], q['B'])
        fig = L.draw(q, polys=[('ABC', YELLOW), ('ACD', PEACH)], segs=['CD'], rights=['ACB', 'CDA'], sides=[('AC', '6'), ('BC', '8'), ('AB', '10')])
        return H(r'如圖，直角 $\triangle ABC$ 中 $\angle ACB=90^\circ$，$\overline{CD}\perp\overline{AB}$，$\overline{AC}=6$、$\overline{BC}=8$、$\overline{AB}=10$。小華由 $\triangle ACD\sim\triangle ABC$ 寫 $\overline{AD}:\overline{AB}=\overline{AC}:\overline{BC}$，算出 $\overline{AD}=7.5$。指出錯誤，並求出正確的 $\overline{AD}$。',
                 r'比例的對應邊寫錯；$\overline{AD}=3.6$', r'$A\leftrightarrow A$、$C\leftrightarrow B$、$D\leftrightarrow C$，$\overline{AD}:\overline{AC}=\overline{AC}:\overline{AB}$，$\overline{AD}=\dfrac{6\times6}{10}=3.6$。', 2, fig,
                 lambda: L.close(L.dist(q['A'], q['D']), 3.6) and L.similar(q, 'ACD', 'ABC'))
    if kind == 'ratio-old':
        item = B.r3_len(6, 4, 6)
        return H(r'如圖，長方形 $ABCD$ 中 $\angle AEF=90^\circ$，$\overline{AB}=6$、$\overline{BE}=4$、$\overline{EC}=6$。小華由 $\triangle ABE\sim\triangle ECF$ 寫 $\overline{AB}:\overline{EC}=\overline{BE}:\overline{EF}$，算出 $\overline{EF}=4$。指出錯誤並求出正確的 $\overline{CF}$。',
                 r'$\overline{BE}$ 對應 $\overline{CF}$ 不是 $\overline{EF}$；$\overline{CF}=4$',
                 r'$A\leftrightarrow E$、$B\leftrightarrow C$、$E\leftrightarrow F$，所以 $\overline{AB}:\overline{EC}=\overline{BE}:\overline{CF}$，$6:6=4:\overline{CF}$，$\overline{CF}=4$。$\overline{EF}$ 對應的是 $\overline{AE}$。', 2, F(item),
                 lambda: L.close(L.dist(L.rect_ex3(6, 4, 6)['C'], L.rect_ex3(6, 4, 6)['F']), 4))
    item = B.sq_reason('crit')
    return H(r'如圖（例 2）。小美寫：「∵ $\overline{AD}=\overline{AB}$、$\overline{AE}=\overline{AG}$、$\angle ADE=\angle ABG$ ∴ $\triangle ADE\cong\triangle ABG$（SAS）」。指出錯誤並改正。',
             r'$\angle ADE=\angle ABG$ 還沒證明，也不是夾角；應改成 $\angle DAE=\angle BAG=90^\circ$',
             r'SAS 的角要夾在兩組邊之間：$\overline{AD}$、$\overline{AE}$ 的夾角是 $\angle DAE$。$\angle ADE=\angle ABG$ 是全等之後才知道的對應角。', 2, F(item),
             lambda: L.criterion('ADE', sides=['AD', 'AE'], angles=['D']) is None)


B_SLOTS = [
    ('q1', 1, [b_from(B.sq_angle(x), '') for x in (40, 55, 70, 35, 62)]),
    ('q2', 0, [b_from(B.sq_len(*v), '') for v in ((9, 2), (6, 2), (5, 2), (8, 6), (7, 3))]),
    ('q3', 0, [b_reason('full'), b_reason('sqbf'), b_reason('rhomb'), b_reason('eqfull'), b_reason('outsq')]),
    ('q4', 1, [b_from(B.eq_angle(x), '') for x in (58, 50, 76, 44, 72)]),
    ('q5', 1, [b_from(B.r3_angle(*v), '') for v in ((28, '3'), (37, 'EFC'), (40, '2'), (22, '3'), (50, '2'))]),
    ('q6', 2, [b_from(B.r3_len(*v), '') for v in ((6, 4, 6), (8, 3, 8), (9, 6, 6), (12, 4, 9), (10, 5, 6))]),
    ('q7', 1, [b_from(B.eq_apq_angle(*v), '') for v in ((25, 'QPC'), (40, 'PQC'), (35, 'APB'), (18, 'QPC'), (50, 'PQC'))]),
    ('q8', 2, [b_from(B.eq_apq_len(*v), '') for v in ((9, 3), (12, 4), (10, 5), (8, 2), (15, 5))]),
    ('q9', 2, [b_sim('ade'), b_sim('adb'), b_sim('par'), b_sim('alt2'), b_sim('gen')]),
    ('q10', 2, [b_err('simgen'), b_err('circgen'), b_err('sassim'), b_err('ratio'), b_err('rhsleg')]),
]


# ═════════════════ 3-1(3) 判別平行四邊形與特殊三角形 ═════════════════
# 判別條件：五個說法和題位 q10 的五個說法都不同；也不放「一雙對邊平行且相等」「兩對角線互相平分」，
# 那兩個是例 4（q2）、隨堂（q4）的證明要寫的判別性質。附圖都是「符合條件、剛好是平行四邊形」的例子，不直接畫反例。
COND_HW = dict(C.COND, opp=('兩雙對邊分別相等', None))


def c_cond(kind):
    text, ce = COND_HW[kind]
    if kind == 'adj':
        q = {'A': (0.0, 2.0), 'B': (3.0, 0.0), 'C': (6.0, 2.0), 'D': (3.0, 4.0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], ticks=[('AB', 1), ('AD', 1)])
    else:
        q = {'A': (1.2, 3.0), 'B': (0, 0), 'C': (5, 0), 'D': (6.2, 3.0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)])
    assert C.is_pgram([q['A'], q['B'], q['C'], q['D']])
    if ce is None:
        return H(f'四邊形 $ABCD$ 中，若「{text}」，$ABCD$ 一定是平行四邊形嗎？判斷並說明（寫出用的是什麼判別性質）。' + PG_FIG_NOTE, '一定是', f'「{text}」是平行四邊形的判別性質（課本 p.138 學習時光機）。', 2, fig)
    quad, pred = ce
    assert pred(*quad) and not C.is_pgram(quad)
    name = '等腰梯形' if quad is C.TRAP else '箏形'
    return H(f'四邊形 $ABCD$ 中，若「{text}」，$ABCD$ 一定是平行四邊形嗎？判斷並說明，不一定的話畫出一個反例。' + PG_FIG_NOTE, f'不一定（反例：{name}）',
             f'{name}符合「{text}」，卻不是平行四邊形。判別平行四邊形要用：兩雙對邊分別相等、兩雙對角分別相等、一雙對邊平行且相等、兩對角線互相平分。', 2, fig)


def c_ex4_proof():
    q = {'A': (1.0, 3.0), 'B': (0.0, 0.0), 'C': (6.0, 0.0), 'D': (7.0, 3.0)}
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC'], arcs=[('CAD', '1', 20), ('ACB', '2', 20)])
    return H(r'如圖（課本例 4），四邊形 $ABCD$ 中 $\angle 1=\angle 2$，且 $\triangle ABC$ 面積與 $\triangle ACD$ 面積相等。寫出完整的證明：四邊形 $ABCD$ 為平行四邊形。',
             '一雙對邊平行且相等', r'∵ $\angle 1=\angle 2$，∴ $\overline{AD}\,//\,\overline{BC}$（內錯角相等）…①。設平行線間的距離為 $h$，∵ 兩三角形面積相等，∴ $\frac{1}{2}\times\overline{BC}\times h=\frac{1}{2}\times\overline{AD}\times h$，$\overline{BC}=\overline{AD}$…②。由①②，$ABCD$ 為平行四邊形（一雙對邊平行且相等）。', 3, fig,
             lambda: C.is_pgram([q['A'], q['B'], q['C'], q['D']]))


def c_diag_proof():
    q = {'A': (1.4, 3.6), 'B': (0, 0), 'C': (6, 0), 'D': (7.4, 3.6)}
    q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
    return H(r'如圖（課本 p.138 隨堂），四邊形 $ABCD$ 的對角線交於 $O$，$\triangle AOB$、$\triangle BOC$、$\triangle COD$、$\triangle AOD$ 面積皆相等。寫出完整的證明：$ABCD$ 為平行四邊形。',
             '兩對角線互相平分', r'∵ $\triangle AOB$ 面積 $=\triangle AOD$ 面積，∴ $\overline{BO}=\overline{DO}$（等底同高）…①；∵ $\triangle AOD$ 面積 $=\triangle COD$ 面積，∴ $\overline{AO}=\overline{CO}$…②。由①②，$ABCD$ 為平行四邊形（兩對角線互相平分）。', 3, fig)


def c_diag_num():
    O = (0.0, 0.0)
    A_, B_ = L.polar(O, 5, 150), L.polar(O, 8, 205)
    q = {'A': A_, 'B': B_, 'C': (-A_[0], -A_[1]), 'D': (-B_[0], -B_[1]), 'O': O}
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'], sides=[('AO', '5'), ('BD', '16', 0.25)])
    return H(r'如圖，四邊形 $ABCD$ 的對角線交於 $O$，$\triangle AOB$、$\triangle BOC$、$\triangle COD$、$\triangle AOD$ 的面積都相等，$\overline{AO}=5$、$\overline{BD}=16$。求 $\overline{AC}+\overline{BO}$，並說明理由。',
             '$18$', r'等高、等面積推得 $\overline{AO}=\overline{CO}$、$\overline{BO}=\overline{DO}$：$\overline{AC}=10$、$\overline{BO}=8$，和是 $18$。', 2, fig)


def c_r30(s, kind):
    q = {'C': (0.0, 0.0), 'A': (s * 3 ** 0.5, 0.0), 'B': (0.0, float(s))}
    if kind == 'hyp':
        fig = L.draw(q, polys=[('ABC', YELLOW)], rights=['ACB'], arcs=[('CAB', '30°', 30)], sides=[('BC', str(s)), ('AB', '?')])
        return H(rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$、$\angle A=30^\circ$，$\overline{{BC}}={s}$。求斜邊 $\overline{{AB}}$ 和 $\overline{{AC}}$。', rf'$\overline{{AB}}={2 * s}$、$\overline{{AC}}={s}\sqrt{{3}}$',
                 rf'三邊比 $1:\sqrt{{3}}:2$：$\overline{{AB}}=2\times{s}={2 * s}$，$\overline{{AC}}={s}\sqrt{{3}}$。', 2, fig, lambda: L.close(L.dist(q['A'], q['B']), 2 * s))
    fig = L.draw(q, polys=[('ABC', YELLOW)], rights=['ACB'], arcs=[('CAB', '30°', 30)], sides=[('AB', str(2 * s)), ('AC', '?')])
    return H(rf'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$、$\angle A=30^\circ$，斜邊 $\overline{{AB}}={2 * s}$。求 $\overline{{AC}}$。', rf'${s}\sqrt{{3}}$',
             rf'$\overline{{BC}}=\frac{{1}}{{2}}\overline{{AB}}={s}$，$\overline{{AC}}={s}\sqrt{{3}}$（三邊比 $1:\sqrt{{3}}:2$）。', 2, fig, lambda: L.close(L.dist(q['A'], q['C']), s * 3 ** 0.5))


def c_fold_ang(name):
    q = L.fold_pts(6)
    tri = {'EBR': ('E', 'B', 'R'), 'ERC': ('E', 'R', 'C'), 'AED': ('A', 'E', 'D'), 'CED': ('C', 'E', 'D'), 'EAD': ('E', 'A', 'D')}[name]
    ans = {'EBR': 30, 'ERC': 120, 'AED': 150, 'CED': 75, 'EAD': 15}[name]
    assert L.close(L.ang(q[tri[0]], q[tri[1]], q[tri[2]]), ans)
    _, fig = C.fold_fig(6, extra_segs=['AE', 'DE'] if name in ('AED', 'CED', 'EAD') else ['BR', 'ER'], arcs=[(''.join(tri), '?', 22)], rights=('BCD',) if name in ('AED', 'CED', 'EAD') else ('BER', 'BCD'))
    sol = {'EBR': r'$\overline{BR}$ 是摺痕，平分 $\angle EBC=60^\circ$，$\angle EBR=30^\circ$。',
           'ERC': r'$\angle BRE=\angle BRC=90^\circ-30^\circ=60^\circ$，$\angle ERC=60^\circ+60^\circ=120^\circ$。',
           'AED': r'$\triangle BCE$ 兩邊相等、夾角 $60^\circ$，是正三角形，$\overline{CE}=\overline{CB}=\overline{CD}$，$\angle ECD=90^\circ-60^\circ=30^\circ$，$\angle CED=(180^\circ-30^\circ)\div2=75^\circ$；同理 $\angle BEA=75^\circ$。$\angle AED=360^\circ-60^\circ-75^\circ-75^\circ=150^\circ$。',
           'CED': r'$\triangle BCE$ 兩邊相等、夾角 $60^\circ$，是正三角形，$\overline{CE}=\overline{CB}=\overline{CD}$，$\angle ECD=90^\circ-60^\circ=30^\circ$，等腰 $\triangle CDE$ 的底角 $\angle CED=(180^\circ-30^\circ)\div2=75^\circ$。',
           'EAD': r'$\triangle BCE$ 是正三角形，$\overline{BA}=\overline{BC}=\overline{BE}$，$\angle ABE=90^\circ-60^\circ=30^\circ$，等腰 $\triangle ABE$ 的底角 $\angle BAE=(180^\circ-30^\circ)\div2=75^\circ$，$\angle EAD=90^\circ-75^\circ=15^\circ$。'}[name]
    nm = {'EBR': r'\angle EBR', 'ERC': r'\angle ERC', 'AED': r'\angle AED', 'CED': r'\angle CED', 'EAD': r'\angle EAD'}[name]
    sol = r'由摺紙得 $\overline{BE}=\overline{BC}=2\overline{BQ}$，直角 $\triangle EBQ$ 三邊比 $1:2:\sqrt{3}$，$\angle EBC=60^\circ$（例 5）。' + sol
    return H(r'如圖（課本例 5 的摺紙），' + FOLD_TXT + rf'求 ${nm}$，並寫出理由。', rf'${ans}^\circ$', sol, 2, fig)


# 摺紙的角：題幹只描述摺法，不寫「△BCE 是正三角形」（那是題位 q9 要學生證明的結論）
FOLD_TXT = r'正方形 $ABCD$ 對摺出 $\overline{PQ}$，再沿通過 $B$ 的摺痕 $\overline{BR}$ 把 $C$ 摺到 $\overline{PQ}$ 上的 $E$。'


def c_qe(s_):
    item = C.fold_qe(s_)
    stem = item['stem'].replace(r'（$\overline{BE}=\overline{BC}$）', '')
    assert stem != item['stem'] and 'BE}=\\overline{BC}' not in stem
    return b_from(dict(item, stem=stem, explanation=r'$B$ 在摺痕上、$C$ 摺到 $E$，所以 $\overline{BE}=\overline{BC}$。' + item['explanation']), '')


def c_fold_from(ask):
    item = C.fold_angle(ask)
    stem = item['stem'].replace(r'$\triangle BCE$ 是正三角形。', FOLD_TXT)
    assert stem != item['stem'] and '正三角形' not in stem
    sol = r'由摺紙得 $\overline{BE}=\overline{BC}=2\overline{BQ}$，直角 $\triangle EBQ$ 三邊比 $1:2:\sqrt{3}$，$\angle EBQ=60^\circ$，$\triangle BCE$ 是正三角形（例 5）。' + item['explanation']
    return b_from(dict(item, stem=stem, explanation=sol), '')


def c_fold_proof(kind):
    q = L.fold_pts(6)
    if kind == 'ex5':
        _, fig = C.fold_fig(6)
        return H(r'如圖（課本例 5），把正方形 $ABCD$ 對摺出 $\overline{PQ}$，再沿通過 $B$ 的摺痕 $\overline{BR}$ 把 $C$ 摺到 $\overline{PQ}$ 上的 $E$。寫出完整的證明：$\triangle BCE$ 為正三角形。',
                 r'$\angle EBC=60^\circ$ 且 $\overline{BE}=\overline{BC}$',
                 r'∵ $B$ 在摺痕上、$C$ 摺到 $E$，∴ $\overline{BE}=\overline{BC}$，且 $\overline{BC}=2\overline{BQ}$，∴ $\overline{BE}=2\overline{BQ}$。直角 $\triangle EBQ$ 中 $\overline{BQ}:\overline{BE}:\overline{QE}=1:2:\sqrt{3}$，故 $\triangle EBQ$ 是 $30^\circ$、$60^\circ$、$90^\circ$ 的直角三角形，$\angle EBQ=60^\circ$。在 $\triangle BCE$ 中，$\angle EBC=60^\circ$ 且 $\overline{BE}=\overline{BC}$，∴ $\triangle BCE$ 為正三角形。', 3, fig,
                 lambda: L.close(L.ang(q['E'], q['B'], q['C']), 60))
    _, fig = C.fold_fig(6, extra_segs=['BR', 'ER'], rights=('BER', 'BCD'))
    # 第 8 次複審：q7-4（∠EBR）、q9-6（例 5 證明）是 c-ex5、c-ex5-practice 公布的答案，q7 換成 ∠AED、q9 拿掉。
    # 第 7 次複審（另：q5-1、q6-1、q6-2 原是課本例 6／隨堂原題，課堂已公布完整證明，改成課堂沒算過的式子）：原本證 BR＝2ER，題幹的比例配上 ∠BER＝90° 會直接推出同卷 q7 問的 ∠EBR、∠BRC → 改證 ER＝CR
    return H(r'承例 5，$\overline{BR}$ 是摺痕，$C$ 摺到 $E$。寫出完整的證明：$\overline{ER}=\overline{CR}$。',
             r'$\triangle BRE\cong\triangle BRC$（SAS）',
             r'∵ $C$ 摺到 $E$，∴ $\overline{BE}=\overline{BC}$，$\angle EBR=\angle CBR$（摺痕兩側的角相等），又 $\overline{BR}=\overline{BR}$（共用邊），∴ $\triangle BRE\cong\triangle BRC$（SAS），故 $\overline{ER}=\overline{CR}$（對應邊相等）。', 3, fig,
             lambda: L.close(L.dist(q['E'], q['R']), L.dist(q['C'], q['R'])) and L.congruent(q, 'BRE', 'BRC'))


def c_equi(kind):
    texts = {
        1: ('頂角是 60° 的等腰三角形', '一定是', '兩底角 (180°－60°)÷2＝60°，三個角都是 60°。'),
        2: ('底角是 60° 的等腰三角形', '一定是', '兩底角都是 60°，頂角 180°－120°＝60°。'),
        3: ('有一個角是 60° 的三角形', '不一定', '例如三個角 60°、80°、40° 的三角形。'),
        4: ('有兩邊相等的三角形', '不一定', '例如三邊 5、5、8 的等腰三角形，三邊不全相等。'),
        5: ('兩個角都是 60° 的三角形', '一定是', '第三個角 180°－120°＝60°，三個角都相等。'),
    }
    t, ans, why = texts[kind]
    # 核對：「一定是」的條件畫出來是正三角形；「不一定」的反例（詳解裡的例子）不是正三角形
    q = C.tri_from_angles(*{1: (60, 60), 2: (60, 60), 3: (80, 40), 4: (70, 70), 5: (60, 60)}[kind])
    eq = L.close(L.dist(q['A'], q['B']), L.dist(q['B'], q['C'])) and L.close(L.dist(q['A'], q['C']), L.dist(q['B'], q['C']))
    assert eq == (ans == '一定是')
    # 附圖一律畫符合條件的正三角形（圖本身不是反例）
    fig = L.draw(C.tri_from_angles(60, 60), polys=[('ABC', BLUE)])
    return H(f'「{t}」一定是正三角形嗎？判斷並說明理由（不一定的話舉一個例子）。（圖是符合這個條件的一個三角形。）', ans, why, 1, fig)


# 判別的錯誤：附圖畫「符合條件、剛好也是平行四邊形」的例子（圖不能直接就是反例，反例要學生自己找）；
# 五個說法和題位 q1 的五個說法都不同，避免同卷兩題問同一件事。
PG_FIG_NOTE = '（圖是符合這個條件的一個四邊形。）'


def c_err(kind):
    pg = {'A': (1.2, 3.0), 'B': (0.0, 0.0), 'C': (5.0, 0.0), 'D': (6.2, 3.0)}
    if kind == 'area':
        fig = L.draw(pg, polys=[('ABC', BLUE), ('ACD', PEACH)])
        A_, B_, C_ = (1.0, 3.0), (0.0, 0.0), (4.0, 0.0)
        D_ = (5.5, 2.5)
        s1 = abs((B_[0] - A_[0]) * (C_[1] - A_[1]) - (C_[0] - A_[0]) * (B_[1] - A_[1])) / 2
        s2 = abs((C_[0] - A_[0]) * (D_[1] - A_[1]) - (D_[0] - A_[0]) * (C_[1] - A_[1])) / 2
        return H(r'小美說：「四邊形 $ABCD$ 中，$\triangle ABC$ 的面積等於 $\triangle ACD$ 的面積，所以是平行四邊形。」這個判斷對嗎？說明理由。' + PG_FIG_NOTE,
                 r'不對：沒有 $\overline{AD}\,//\,\overline{BC}$，兩個三角形的高不一定相等', r'例 4 要先由 $\angle 1=\angle 2$ 得到 $\overline{AD}\,//\,\overline{BC}$，兩個三角形才同高，面積相等才推得 $\overline{AD}=\overline{BC}$。反例：$A(1,3)$、$B(0,0)$、$C(4,0)$、$D(5.5,2.5)$，兩個三角形面積都是 $6$，但 $ABCD$ 不是平行四邊形。', 2, fig,
                 lambda: L.close(s1, s2) and not C.is_pgram([A_, B_, C_, D_]))
    if kind == 'deq':
        q = {'A': (0.0, 3.0), 'B': (0.0, 0.0), 'C': (5.0, 0.0), 'D': (5.0, 3.0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
        return H(r'小華說：「四邊形 $ABCD$ 的兩條對角線 $\overline{AC}=\overline{BD}$，所以是平行四邊形。」這個判斷對嗎？說明理由。' + PG_FIG_NOTE,
                 '不對（等腰梯形是反例）', '等腰梯形的兩條對角線也相等，卻不是平行四邊形。對角線要「互相平分」才能判別平行四邊形。', 2, fig,
                 lambda: L.close(L.dist(C.TRAP[0], C.TRAP[2]), L.dist(C.TRAP[1], C.TRAP[3])) and not C.is_pgram(C.TRAP))
    if kind == 'perp':
        q = {'A': (0.0, 2.0), 'B': (3.0, 0.0), 'C': (6.0, 2.0), 'D': (3.0, 4.0)}
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
        return H(r'小華說：「四邊形 $ABCD$ 的兩條對角線互相垂直，所以是平行四邊形。」這個判斷對嗎？說明理由。' + PG_FIG_NOTE, '不對（箏形是反例）',
                 '箏形的對角線互相垂直，卻不是平行四邊形。對角線要「互相平分」才能判別平行四邊形。', 2, fig, lambda: not C.is_pgram(C.KITE))
    if kind == 'half':
        q = dict(pg)
        q['O'] = L.meet(q['A'], q['C'], q['B'], q['D'])
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'], ticks=[('BO', 1), ('OD', 1)])
        return H(r'小安說：「四邊形 $ABCD$ 中，對角線 $\overline{AC}$ 通過 $\overline{BD}$ 的中點，所以是平行四邊形。」這個判斷對嗎？說明理由。' + PG_FIG_NOTE, '不對（箏形是反例）',
                 r'箏形 $ABCD$（$\overline{AB}=\overline{AD}$、$\overline{CB}=\overline{CD}$）的對角線 $\overline{AC}$ 通過 $\overline{BD}$ 的中點，卻不是平行四邊形。只有一條對角線被平分不夠，要「兩條對角線互相平分」。', 2, fig,
                 lambda: not C.is_pgram(C.KITE))
    fig = L.draw(pg, polys=[('ABCD', PEACH)], arcs=[('ABC', None, 18), ('CDA', None, 18)])
    Aq, Bq, Cq, Dq = C.KITE
    return H(r'小安說：「四邊形 $ABCD$ 中 $\angle B=\angle D$，所以是平行四邊形。」這個判斷對嗎？說明理由。' + PG_FIG_NOTE, '不對（箏形是反例）',
             '一雙對角相等不夠，箏形就是反例；要「兩雙對角分別相等」才是平行四邊形。', 2, fig, lambda: L.close(L.ang(Aq, Bq, Cq), L.ang(Cq, Dq, Aq)) and not C.is_pgram(C.KITE))


C_SLOTS = [
    ('q1', 0, [c_cond(x) for x in ('twoang', 'opp', 'adj', 'ab', 'onepar')]),
    ('q2', 0, [b_from(C.ex4_len(*v), '') for v in ((8, 1, r'$\triangle ACD$ 的面積等於 $\triangle ABC$ 的面積'), (5, 2, r'$\triangle ACD$ 的面積是 $\triangle ABC$ 的 $2$ 倍'), (6, Rational(3, 2), r'$\triangle ACD$ 和 $\triangle ABC$ 的面積比是 $3:2$'), (9, 1, r'$\triangle ACD$ 的面積等於 $\triangle ABC$ 的面積'), (4, 3, r'$\triangle ACD$ 的面積是 $\triangle ABC$ 的 $3$ 倍'))] + [c_ex4_proof()]),
    ('q3', 1, [b_from(C.same_h(*v), '') for v in ((1, 2, ('ABC', 24), 'ABD'), (3, 3, ('ABD', 15), 'ABC'), (3, 5, ('ADC', 20), 'ABD'), (2, 3, ('ABC', 30), 'ADC'), (4, 1, ('ADC', 9), 'ABD'))]),
    ('q4', 0, [b_from(C.diag_q(x), '') for x in ('sum', 'ao', 'od')] + [c_diag_num(), c_diag_proof()]),
    ('q5', 2, [b_from(C.r30(x), '') for x in ('hyp', 'long', 'short')] + [c_r30(7, 'hyp'), c_r30(5, 'long')]),
    ('q6', 2, [c_qe(s) for s in (16, 28, 10, 20, 8)]),
    ('q7', 2, [c_fold_from(x) for x in ('ABE', 'ECD')] + [c_fold_ang('CED'), c_fold_ang('EAD'), c_fold_ang('AED')]),
    ('q8', 2, [b_from(C.fold_br(*v), '') for v in ((15, 'BR'), (9, 'ER'), (3, 'BR'), (12, 'ER'), (21, 'BR'))]),
    ('q9', 2, [c_equi(i) for i in (1, 2, 3, 4, 5)]),
    ('q10', 0, [c_err(x) for x in ('area', 'deq', 'perp', 'half', 'oneang')]),
]


# ═════════════════ 3-1(4) 代數證明：奇數與偶數 ═════════════════
def d_parity(expr, tex, ans, why):
    got = L.parity_of(expr, a)
    assert L.PAR[got] == ans or (got == 'both' and ans == '都有可能')
    return H(rf'已知 $a$ 是整數，判斷 ${tex}$ 是奇數、偶數，還是都有可能，並說明理由。', ans, why, 1)


# 用代數式表示奇數、偶數：五題都是「這個式子能不能表示全部的奇數（偶數）」的判斷；
# 所問的式子不出現在本堂其他題位的題幹（q5、q7、q9、q10 題幹裡的 2k＋1、2k＋3、2m＋1… 都不拿來問）。
def d_rep(kind):
    texts = {
        '2k+7': ('小華用 $2k+7$（$k$ 是整數）表示任意一個奇數，這樣可以嗎？說明理由。', '可以', r'$2k+7=2(k+3)+1$，$k+3$ 是整數，所以 $2k+7$ 都是奇數；而且任何奇數 $2j+1$ 都可以取 $k=j-3$ 寫成 $2k+7$。', 2 * k + 7, 'odd', True),
        '4k+1': ('小美用 $4k+1$（$k$ 是整數）表示任意一個奇數，這樣可以嗎？說明理由。', '不可以', r'$4k+1$ 都是奇數，但寫不出 $3$、$7$、$-1$ 這些奇數（它們除以 $4$ 餘 $3$）。', 4 * k + 1, 'odd', False),
        '2k+6': ('小安用 $2k+6$（$k$ 是整數）表示任意一個偶數，這樣可以嗎？說明理由。', '可以', r'$2k+6=2(k+3)$，$k+3$ 是整數，所以都是偶數；任何偶數 $2j$ 都可以取 $k=j-3$ 寫成 $2k+6$。', 2 * k + 6, 'even', True),
        '4k+2': ('小翊用 $4k+2$（$k$ 是整數）表示任意一個偶數，這樣可以嗎？說明理由。', '不可以', r'$4k+2=2(2k+1)$ 都是偶數，但寫不出 $0$、$4$、$8$ 這些 $4$ 的倍數。', 4 * k + 2, 'even', False),
        'why4k': ('小華用 $4k$（$k$ 是整數）表示任意的偶數，這樣可以嗎？說明理由。', '不可以', r'$4k$ 都是偶數，但寫不出 $2$、$6$、$10$ 這些偶數；任意的偶數要寫成 $2k$。', 4 * k, 'even', False),
    }
    stem, ans, sol, e, kind_, full = texts[kind]

    def check():
        vals = {int(e.subs(k, x)) for x in range(-40, 41)}
        target = {v for v in range(-20, 21) if v % 2 == (1 if kind_ == 'odd' else 0)}
        ok_par = all(v % 2 == (1 if kind_ == 'odd' else 0) for v in vals)
        return ok_par and (target <= vals) == full
    return H(stem, ans, sol, 1, check=check)


# 奇偶的加法與乘法：五個說法和題位 q4（第一步假設）、q7（乘積）、q10（找錯）的說法都不同
def d_op(kind):
    pp = symbols('p', integer=True)
    texts = {
        'ee': ('兩個偶數的和', 2 * m + 2 * n, 0, r'設兩個偶數 $2m$、$2n$，$2m+2n=2(m+n)$，$m+n$ 是整數，所以是偶數', 2),
        'eo': ('一個偶數乘一個奇數', 2 * m * (2 * n + 1), 0, r'設偶數 $2m$、奇數 $2n+1$，$2m(2n+1)=2(2mn+m)$，$2mn+m$ 是整數，所以是偶數', 2),
        'ooo': ('三個奇數的和', (2 * m + 1) + (2 * n + 1) + (2 * pp + 1), 1, r'設三個奇數 $2m+1$、$2n+1$、$2p+1$，和 $=2m+2n+2p+3=2(m+n+p+1)+1$，$m+n+p+1$ 是整數，所以是奇數', 3),
        'eeo': ('兩個偶數與一個奇數的和', 2 * m + 2 * n + (2 * pp + 1), 1, r'設 $2m$、$2n$、$2p+1$，和 $=2(m+n+p)+1$，$m+n+p$ 是整數，所以是奇數', 3),
        'ooe': ('兩個奇數與一個偶數的和', (2 * m + 1) + (2 * n + 1) + 2 * pp, 0, r'設 $2m+1$、$2n+1$、$2p$，和 $=2(m+n+p+1)$，$m+n+p+1$ 是整數，所以是偶數', 3),
    }
    t, e, odd, sol, nv = texts[kind]
    word = '奇數' if odd else '偶數'
    letters = '$m$、$n$' if nv == 2 else '$m$、$n$、$p$'

    def check():
        r = expand(e - odd)
        half = expand(r / 2)
        return all(c.is_integer for c in half.as_coefficients_dict().values()) and L.same(e, 2 * half + odd)
    return H(f'證明：{t}是{word}（設 {letters} 是整數）。', f'是{word}', sol + '。', 2, check=check)


def d_assume(kind):
    # 五個說法都不出現在本堂其他題位（q3 的和、q7 的積、q10 找錯的說法）
    texts = {
        'oo-diff': ('任意兩個奇數的差是偶數', r'設 $a=2m+1$、$b=2n+1$（$m$、$n$ 是整數）'),
        'ee-diff': ('任意兩個偶數的差是偶數', r'設 $a=2m$、$b=2n$（$m$、$n$ 是整數）'),
        'oo-prod': ('任意兩個奇數的積是奇數（課本 p.147 自我評量第 4 題）', r'設 $a=2m+1$、$b=2n+1$（$m$、$n$ 是整數）'),
        'eee': ('任意三個偶數的和是偶數', r'設 $a=2m$、$b=2n$、$c=2p$（$m$、$n$、$p$ 是整數）'),
        'brain': ('一個偶數加一個奇數是奇數（課本動動腦：可以假設 $a=2m$、$b=2m+1$ 嗎？）', r'不可以；要設 $a=2m$、$b=2n+1$'),
    }
    t, ans = texts[kind]
    return H(f'要證明「{t}」，寫出第一步的假設，並說明為什麼要用不同的字母。', ans, '這些數是「任意」的，彼此沒有關係。用同一個字母會限制兩數相等或相鄰（例如 a＝2m、b＝2m＋1 只能是 4、5 這種相鄰的數），就不是任意了。', 1)


def d_oddsq(c, base):
    e = (2 * k + c) ** 2
    core = expand((e - 1) / 2)
    return H(rf'已知 $k$ 是整數，證明 $({base})^2$ 是奇數。', rf'$({base})^2=2({T(core)})+1$',
             rf'$({base})^2={T(expand(e))}=2({T(core)})+1$，其中 ${T(core)}$ 是整數，所以 $2({T(core)})$ 是偶數，$({base})^2$ 是奇數。', 2,
             check=lambda: L.same(e, 2 * core + 1) and L.parity_of(e, k) == 'odd')


def d_oddsq_book():
    return H(r'已知 $a$ 是任意一個奇數，證明 $a^2$ 也是奇數（課本例 6）。', r'$a^2=2(2k^2+2k)+1$ 是奇數',
             r'∵ $a$ 是奇數，設 $a=2k+1$（$k$ 是整數），∴ $a^2=(2k+1)^2=4k^2+4k+1=2(2k^2+2k)+1$，其中 $2k^2+2k$ 是整數，所以 $2(2k^2+2k)$ 是偶數，得 $a^2$ 是奇數。', 3,
             check=lambda: L.same((2 * k + 1) ** 2, 2 * (2 * k ** 2 + 2 * k) + 1))


def d_even(expr, tex, note=''):
    e = expand(expr)
    inner = expand(e / 2)
    return H(rf'已知 $a$ 是任意一個偶數，證明 ${tex}$ 也是偶數。{note}', rf'${tex}=2({T(inner)})$',
             rf'設 $a=2k$（$k$ 是整數），${tex}={T(e)}=2({T(inner)})$，括號裡是整數，所以是偶數。', 2,
             check=lambda: L.same(e, 2 * inner) and L.parity_of(e, k) == 'even')


def d_prod(expr, tex, odd, note=''):
    e = expand(expr)
    core = expand((e - 1) / 2) if odd else expand(e / 2)
    form = rf'2({T(core)})+1' if odd else rf'2({T(core)})'
    return H(rf'已知 $m$、$n$ 是整數，證明 ${tex}$ 是{"奇數" if odd else "偶數"}。{note}', f'${form}$',
             rf'${tex}={T(e)}={form}$，括號裡是整數，所以是{"奇數" if odd else "偶數"}。', 2,
             check=lambda: L.same(e, 2 * core + (1 if odd else 0)) and L.parity_of2(e, m, n) == ('odd' if odd else 'even'))


def d_counter(claim, test, ex, why):
    assert test(*ex)
    return H(f'舉一個反例，說明「{claim}」不一定成立。', f'例如 {why}', f'{why}：符合說法的條件，結論卻不成立，所以這個說法不一定成立（答案不只一種）。', 1)


def d_consec(expr, tex, word, sol):
    got = L.parity_of(expr, n)
    assert L.PAR[got] == word
    return H(rf'已知 $n$ 是整數，證明 ${tex}$ 一定是{word}。', f'是{word}', sol, 2)


# 找出代數證明的錯誤：五個說法和 q3～q7 的說法都不同（不再放「奇數的平方」，那是例 6／q5 要學生寫的證明）
def d_err(kind):
    if kind == 'concl':
        # 第 4 次複審：不用「奇數的平方加 1」（只差一個常數，會給出 q5 例 6 的展開 4k²＋4k＋1）
        return H('小安證明「奇數的 5 倍加 1 是偶數」：\n① 設 $a=2k+1$（$k$ 是整數）\n② $5a+1=10k+6=2(5k+3)$\n③ 所以 $5a+1$ 是奇數\n指出哪一步有問題，並寫出正確的證明。',
                 '第③步：2(5k＋3) 是偶數，結論寫錯', r'問題：第③步結論寫錯。正確證明：設 $a=2k+1$（$k$ 是整數），$5a+1=10k+6=2(5k+3)$，其中 $5k+3$ 是整數，所以 $5a+1$ 是偶數。', 2,
                 check=lambda: L.same(5 * (2 * k + 1) + 1, 2 * (5 * k + 3)))
    if kind in ('same', 'sum3'):
        item = D.err_q(kind)
        stem = item['stem'].replace('哪一步有問題？', '指出哪一步有問題，並寫出正確的證明。')
        full = {
            'same': r'問題：用同一個 $k$ 等於假設 $a=b$，只證到特殊情形。正確證明：設 $a=2m+1$、$b=2n+1$（$m$、$n$ 是整數），$a+b=2m+2n+2=2(m+n+1)$，其中 $m+n+1$ 是整數，所以 $a+b$ 是偶數。',
            'sum3': r'問題：第②步加錯。正確證明：設三個數是 $n$、$n+1$、$n+2$（$n$ 是整數），和 $=3n+3=3(n+1)$，其中 $n+1$ 是整數，所以和是 $3$ 的倍數。',
            'concl': r'問題：第③步結論寫錯，$2(m-n)+1$ 是奇數。正確證明：設 $a=2m+1$、$b=2n$（$m$、$n$ 是整數），$a-b=2m+1-2n=2(m-n)+1$，其中 $m-n$ 是整數，所以 $2(m-n)$ 是偶數，$a-b$ 是奇數。',
        }[kind]
        assert ('a-b' in item['stem']) == (kind == 'concl')
        return H(stem, item['options'][0][0], full, 2)
    if kind == 'evensq':
        return H('小美證明「偶數的平方是 $4$ 的倍數」：\n① $2^2=4$，$4^2=16$\n② $6^2=36$，$8^2=64$\n③ 都是 $4$ 的倍數，所以偶數的平方一定是 $4$ 的倍數\n這樣的證明有什麼問題？寫出正確的證明。',
                 '只是舉例，沒有說明所有的偶數都成立', r'問題：只是舉例。正確證明：設 $a=2k$（$k$ 是整數），$a^2=4k^2$，其中 $k^2$ 是整數，所以 $a^2$ 是 $4$ 的倍數。', 2,
                 check=lambda: L.same((2 * k) ** 2, 4 * k ** 2))
    if kind == 'cube':
        core = expand(((2 * k + 1) ** 3 - 1) / 2)
        return H(r'小美證明「奇數的立方是奇數」時寫：「設 $a=2k+1$，$a^3=8k^3+12k^2+6k+1=2(4k^3+6k^2+3k)+1$，所以 $a^3$ 是奇數」。少了哪一句？補完整。',
                 '少了「k 是整數」與「4k³＋6k²＋3k 是整數」', r'要說明 $k$ 是整數（$2k+1$ 才表示任意奇數），以及 $4k^3+6k^2+3k$ 是整數（才知道 $2(4k^3+6k^2+3k)$ 是偶數）。', 2,
                 check=lambda: L.same((2 * k + 1) ** 3, 8 * k ** 3 + 12 * k ** 2 + 6 * k + 1) and L.same(core, 4 * k ** 3 + 6 * k ** 2 + 3 * k))
    return H('小安證明「兩個偶數的積是 4 的倍數」：「設 $a=2k$、$b=2k$，$ab=4k^2$，所以是 4 的倍數」。指出問題並寫出正確的證明。',
             '兩數用了同一個字母；應設 a＝2m、b＝2n，ab＝4mn', '同一個字母只證到 a＝b。正確：a＝2m、b＝2n（m、n 是整數），ab＝4mn，mn 是整數，所以是 4 的倍數。', 2,
             check=lambda: L.same(2 * m * 2 * n, 4 * m * n))


D_SLOTS = [
    ('q1', 1, [d_parity(2 * a + 5, '2a+5', '奇數', r'$2a+5=2(a+2)+1$，是 2×整數＋1'), d_parity(6 * a - 2, '6a-2', '偶數', r'$6a-2=2(3a-1)$'), d_parity(3 * a + 1, '3a+1', '都有可能', r'$a=1$ 時是 $4$，$a=2$ 時是 $7$'),
               d_parity(a + 1, 'a+1', '都有可能', '課本隨堂 (1)：a＝1 時是 2，a＝2 時是 3'), d_parity(2 * (2 * a - 1), '2(2a-1)', '偶數', '課本隨堂 (5)：2 乘整數')]),
    ('q2', 1, [d_rep(x) for x in ('2k+7', '4k+1', '2k+6', '4k+2', 'why4k')]),
    ('q3', 2, [d_op(x) for x in ('ee', 'eo', 'ooo', 'eeo', 'ooe')]),
    ('q4', 1, [d_assume(x) for x in ('oo-diff', 'ee-diff', 'oo-prod', 'eee', 'brain')]),
    ('q5', 2, [d_oddsq(9, '2k+9'), d_oddsq(-1, '2k-1'), d_oddsq(3, '2k+3'), d_oddsq(5, '2k+5'), d_oddsq(-3, '2k-3')]),
    ('q6', 2, [d_even((2 * k) ** 4, 'a^4'), d_even((2 * k) ** 2 + 2 * (2 * k), 'a^2+2a'), d_even((2 * k) ** 2 + 2 * k, 'a^2+a'), d_even(3 * (2 * k) ** 2, '3a^2'), d_even((2 * k) ** 2 - 2 * k, 'a^2-a')]),
    # q7 只放奇數×奇數（偶數×奇數的乘積是 q3 要證的說法，不在題幹先寫出代數式）
    # q7 不用「任意兩個奇數」的寫法 (2m＋1)(2n＋1)：那正是 q4 要學生自己寫的第一步假設（第 2 次複審）
    ('q7', 2, [d_prod((2 * m + 1) * (2 * m + 3), '(2m+1)(2m+3)', True, '（連續兩個奇數的積）'), d_prod((2 * m - 1) * (2 * m + 1), '(2m-1)(2m+1)', True),
               d_prod((4 * m + 1) * (4 * n + 3), '(4m+1)(4n+3)', True), d_prod((4 * m + 3) * (4 * n + 3), '(4m+3)(4n+3)', True), d_prod((6 * m + 1) * (6 * n + 5), '(6m+1)(6n+5)', True)]),
    # q8 的說法不用 q1 判斷過的式子（a＋1、3a＋1），免得反例題直接告訴 q1 的答案
    ('q8', 2, [d_counter('兩個奇數的和是奇數', lambda x, y: (x + y) % 2 == 0, (3, 5), '3＋5＝8 是偶數'), d_counter('若 a 是整數，則 a＋3 是奇數', lambda x: (x + 3) % 2 == 0, (1,), 'a＝1 時 a＋3＝4 是偶數'),
               d_counter('若 a 是整數，則 a＋2 是偶數', lambda x: (x + 2) % 2 == 1, (5,), 'a＝5 時 a＋2＝7 是奇數'), d_counter('兩個奇數的積是 3 的倍數', lambda x, y: (x * y) % 3 != 0, (5, 7), '5×7＝35 不是 3 的倍數'),
               d_counter('若 a 是整數，則 4a＋1 是 3 的倍數', lambda x: (4 * x + 1) % 3 != 0, (1,), 'a＝1 時 4a＋1＝5 不是 3 的倍數')]),
    ('q9', 2, [d_consec(n + (n + 1), 'n+(n+1)', '奇數', r'$n+(n+1)=2n+1$，$n$ 是整數，所以是奇數。'),
               d_consec(n * (n + 1), 'n(n+1)', '偶數', r'$n$ 和 $n+1$ 一個奇一個偶。$n$ 是偶數時 $n=2k$，$n(n+1)=2k(n+1)$；$n$ 是奇數時 $n+1=2k$，$n(n+1)=2kn$。都是 2 的倍數。'),
               d_consec(2 * n ** 2 + 2 * n + 1, '2n^2+2n+1', '奇數', r'$2n^2+2n+1=2(n^2+n)+1$，$n^2+n$ 是整數，所以是奇數。'),
               d_consec(4 * n ** 2 + 1, '4n^2+1', '奇數', r'$4n^2+1=2(2n^2)+1$，$2n^2$ 是整數，所以是奇數。'),  # 第 6 次複審：(n+1)²－n²＝2n＋1 就是 q9-1 的 n＋(n＋1)
               d_consec((2 * n + 1) + (2 * n + 3), '(2n+1)+(2n+3)', '偶數', r'$(2n+1)+(2n+3)=4n+4=2(2n+2)$：連續兩個奇數的和是偶數。')]),
    ('q10', 2, [d_err('sum3'), d_err('evensq'), d_err('concl'), d_err('cube'), d_err('samek')]),
]


# ═════════════════ 3-1(5) 代數證明：倍數與大小 ═════════════════
def e_diff(x, y):
    ans = x * x - y * y
    return H(rf'利用平方差公式計算 ${x}^2-{y}^2$，寫出過程。', f'${ans}$', rf'$({x}+{y})({x}-{y})={x + y}\times{x - y}={ans}$。', 1, check=lambda: ans == (x + y) * (x - y))


def e_ex7(a_, b_, c_):
    item = E.ex7(a_, b_, c_, 'times')
    ans = (c_ - b_)
    return H(rf'如圖，直角三角形的三邊長 $a={a_}$、$b={b_}$、斜邊 $c={c_}$。$a^2$ 是 $(b+c)$ 的幾倍？寫出過程。', f'${ans}$ 倍',
             item['explanation'], 2, F(item), lambda: a_ ** 2 == (b_ + c_) * ans)


def e_ex7_proof():
    q = {'C': (0.0, 0.0), 'B': (4.0, 0.0), 'A': (0.0, 3.0)}
    fig = L.draw(q, polys=[('ABC', YELLOW)], rights=['ACB'], sides=[('CA', 'a'), ('CB', 'b'), ('AB', 'c')])
    return H(r'有一直角三角形的三邊長為 $a$、$b$、$c$（都是正整數），$c$ 為斜邊長。證明 $a^2$ 是 $(b+c)$ 的倍數（課本例 7）。', r'$a^2=(c+b)(c-b)$',
             r'∵ $c$ 為斜邊，∴ $a^2+b^2=c^2$，$a^2=c^2-b^2=(c+b)(c-b)$，其中 $c+b$、$c-b$ 皆是正整數，故 $a^2$ 是 $(b+c)$ 的倍數。', 3, fig)


def e_mult(expr, tex, d, var=k, cond='$k$ 是正整數', note=''):
    e = expand(expr)
    core = expand(e / d)
    return H(rf'已知 {cond}，證明 ${tex}$ 是 ${d}$ 的倍數。{note}', rf'${tex}={d}({T(core)})$',
             rf'${tex}={T(e)}={d}({T(core)})$，其中 ${T(core)}$ 是整數，所以 ${tex}$ 是 ${d}$ 的倍數。', 2,
             check=lambda: L.same(e, d * core) and L.always_multiple(e, d, var))


def e_sign(kind):
    texts = {
        'pos': (r'已知 $a$、$b$ 為正數，且 $a>b$，證明 $a^2>b^2$（課本例 8）。', r'$(a+b)(a-b)>0$', r'$a^2-b^2=(a+b)(a-b)$，∵ $a>b>0$，∴ $a+b>0$、$a-b>0$，則 $(a+b)(a-b)>0$，即 $a^2-b^2>0$，故 $a^2>b^2$。'),
        'inv': (r'已知 $a$、$b$ 為正數，且 $a^2>b^2$，證明 $a>b$（課本例 8 隨堂）。', r'$a-b>0$', r'$a^2-b^2=(a+b)(a-b)$，∵ $a^2>b^2$，∴ $(a+b)(a-b)>0$；又 $a+b>0$，得 $a-b>0$，故 $a>b$。'),
        # 第 9 次複審：pos、inv 就是例 8 與隨堂原題（課堂已公布完整證明），作業改用 plus5、minus7
        'plus5': (r'已知 $a>b>0$，證明 $(a+5)^2>(b+5)^2$。', r'$(a+b+10)(a-b)>0$', r'$(a+5)^2-(b+5)^2=[(a+5)+(b+5)][(a+5)-(b+5)]=(a+b+10)(a-b)$，∵ $a>b>0$，∴ $a+b+10>0$、$a-b>0$，乘積是正數，故 $(a+5)^2>(b+5)^2$。'),
        'minus7': (r'已知 $a>b>7$，證明 $(a-7)^2>(b-7)^2$。', r'$(a+b-14)(a-b)>0$', r'$(a-7)^2-(b-7)^2=[(a-7)+(b-7)][(a-7)-(b-7)]=(a+b-14)(a-b)$，∵ $a>b>7$，∴ $a+b>14$、$a-b>0$，乘積是正數，故 $(a-7)^2>(b-7)^2$。'),
        # 不放負數的情形（a＜b＜0 ⇒ a²＞b² 會直接給出題位 q6 反例的答案）
        'plus1': (r'已知 $a>b>0$，證明 $(a+1)^2>(b+1)^2$。', r'$(a+b+2)(a-b)>0$', r'$(a+1)^2-(b+1)^2=[(a+1)+(b+1)][(a+1)-(b+1)]=(a+b+2)(a-b)$，∵ $a>b>0$，∴ $a+b+2>0$、$a-b>0$，乘積是正數，故 $(a+1)^2>(b+1)^2$。'),
        'minus3': (r'已知 $a>b>3$，證明 $(a-3)^2>(b-3)^2$。', r'$(a+b-6)(a-b)>0$', r'$(a-3)^2-(b-3)^2=[(a-3)+(b-3)][(a-3)-(b-3)]=(a+b-6)(a-b)$，∵ $a>b>3$，∴ $a+b>6$、$a-b>0$，乘積是正數，故 $(a-3)^2>(b-3)^2$。'),
        'less': (r'已知 $a$、$b$ 為正數，且 $a<b$，證明 $a^2<b^2$。', r'$(a+b)(a-b)<0$', r'$a+b>0$、$a-b<0$，正×負＝負，$a^2-b^2<0$，故 $a^2<b^2$。'),
    }
    stem, ans, sol = texts[kind]
    x, y = symbols('x y')
    chk = {'plus1': lambda: L.same((x + 1) ** 2 - (y + 1) ** 2, (x + y + 2) * (x - y)),
           'minus3': lambda: L.same((x - 3) ** 2 - (y - 3) ** 2, (x + y - 6) * (x - y)),
           'plus5': lambda: L.same((x + 5) ** 2 - (y + 5) ** 2, (x + y + 10) * (x - y)),
           'minus7': lambda: L.same((x - 7) ** 2 - (y - 7) ** 2, (x + y - 14) * (x - y))}.get(kind, lambda: L.same(x ** 2 - y ** 2, (x + y) * (x - y)))
    return H(stem, ans, sol, 3, check=chk)


def e_counter(x, y, claim='若 $a>b$，則 $a^2>b^2$'):
    assert x > y and x * x <= y * y
    return H(f'「{claim}」不一定成立。取 $b={y}$，找一個整數 $a$，使 $a>b$ 但 $a^2>b^2$ 不成立，並算出 $a^2$、$b^2$ 驗證。', f'例如 $a={x}$：$a^2={x * x}$、$b^2={y * y}$（答案不只一種）',
             rf'$a={x}>b={y}$，但 $a^2={x * x}\le b^2={y * y}$，所以 $a^2>b^2$ 不成立。其他符合 $a>b$、$a+b\le 0$ 的整數 $a$ 也可以。', 2)


def e_cmp(kind):
    texts = {
        'eq': (r'已知 $a$、$b$ 是正數，$a^2=b^2$。判斷 $a$、$b$ 的大小並說明。', r'$a=b$', r'$(a+b)(a-b)=a^2-b^2=0$，$a+b>0$，所以 $a-b=0$，$a=b$。', (3, 3)),
        'negeq': (r'已知 $a$、$b$ 是負數，$a^2=b^2$。判斷 $a$、$b$ 的大小並說明。', r'$a=b$', r'$(a+b)(a-b)=0$，$a+b<0$（不是 $0$），所以 $a-b=0$，$a=b$。', (-4, -4)),
        'mixed1': (r'已知 $a>0>b$，而且 $a^2<b^2$。判斷 $a+b$ 是正數還是負數，並說明。', r'$a+b$ 是負數', r'$a^2-b^2=(a+b)(a-b)<0$；$a>b$，所以 $a-b>0$，得 $a+b<0$。例：$a=2$、$b=-3$。', (2, -3)),
        'mixed2': (r'已知 $a<0<b$，而且 $a^2<b^2$。判斷 $a+b$ 是正數還是負數，並說明。', r'$a+b$ 是正數', r'$a^2-b^2=(a+b)(a-b)<0$；$a<b$，所以 $a-b<0$，得 $a+b>0$。例：$a=-2$、$b=3$。', (-2, 3)),
        'num': (r'已知 $a+b=7$、$a-b=3$。不必求出 $a$、$b$，求 $a^2-b^2$，並判斷 $a^2$、$b^2$ 的大小。', r'$a^2-b^2=21$，$a^2$ 比較大', r'$a^2-b^2=(a+b)(a-b)=7\times3=21>0$，所以 $a^2>b^2$。', (5, 2)),
    }
    stem, ans, sol, (x, y) = texts[kind]
    ok = {'eq': x == y and x > 0, 'negeq': x == y and x < 0, 'mixed1': x > 0 > y and x * x < y * y and x + y < 0,
          'mixed2': x < 0 < y and x * x < y * y and x + y > 0, 'num': x + y == 7 and x - y == 3 and x * x - y * y == 21}[kind]
    assert ok
    return H(stem, ans, sol, 2)


def e_dsign(kind):
    texts = {
        'pn': (r'已知 $a+b>0$、$a-b<0$，判斷 $a^2-b^2$ 的正負並說明。', '負數', r'$a^2-b^2=(a+b)(a-b)$，正×負＝負。'),
        'nn': (r'已知 $a+b<0$、$a-b<0$，判斷 $a^2-b^2$ 的正負並說明。', '正數', r'負×負＝正。'),
        'np': (r'已知 $a+b<0$、$a-b>0$，判斷 $a^2-b^2$ 的正負並說明。', '負數', r'負×正＝負。'),
        'pp': (r'已知 $a+b>0$、$a-b>0$，判斷 $a^2-b^2$ 的正負並說明。', '正數', r'正×正＝正（例 8）。'),
        'zero': (r'已知 $a+b=0$，$a\ne b$，判斷 $a^2-b^2$ 的值並說明。', '$0$', r'$(a+b)(a-b)=0\times(a-b)=0$。'),
    }
    stem, ans, sol = texts[kind]
    return H(stem, ans, sol, 1)


def e_sas(r1, r2, names, swap, first_right):
    """第 8 次複審：不再用 e-error 的 ABCD、2:3 與同一組說法。換字母與比值；swap 時條件改成 O□:O□＝O□:O□ 的另一種配法；
    first_right 決定說對的是第一個人還是第二個人。"""
    A, B, C, D = names
    item = E.sas_err(r1, r2, names, swap=swap)
    good = rf'\triangle {A}O{D}\sim\triangle {C}O{B}' if swap else rf'\triangle {A}O{B}\sim\triangle {C}O{D}'
    bad = rf'\triangle {A}O{B}\sim\triangle {C}O{D}' if swap else rf'\triangle {A}O{D}\sim\triangle {B}O{C}'
    p1, p2 = (good, bad) if first_right else (bad, good)
    stem = item['stem'].replace('下列哪一個相似式一定成立？', rf'小傑說 ${p1}$（SAS 相似性質），小芸說 ${p2}$（SAS 相似性質）。判斷兩人的說法是否正確並說明理由。')
    assert stem != item['stem']
    ans = '小傑正確、小芸錯誤' if first_right else '小傑錯誤、小芸正確'
    sol = item['explanation'].replace('其他兩個選項的頂點順序也對不上比例。', '').replace('（課本 p.147 挑錯題）', '') + f'所以{ans}。'
    assert '選項' not in sol
    return H(stem, ans, sol, 3, F(item))


E_SLOTS = [
    ('q1', 0, [e_diff(37, 33), e_diff(101, 99), e_diff(65, 35), e_diff(83, 17), e_diff(205, 195)]),
    ('q2', 0, [e_ex7(12, 35, 37), e_ex7(9, 40, 41), e_ex7(20, 21, 29), e_ex7(11, 60, 61), e_ex7(13, 84, 85)]),
    ('q3', 0, [e_mult((k + 7) ** 2 - k ** 2, '(k+7)^2-k^2', 7), e_mult((k + 11) ** 2 - k ** 2, '(k+11)^2-k^2', 11), e_mult((k + 4) ** 2 - k ** 2, '(k+4)^2-k^2', 8),
               e_mult((k + 5) ** 2 - k ** 2, '(k+5)^2-k^2', 5), e_mult((k + 6) ** 2 - k ** 2, '(k+6)^2-k^2', 12)]),
    ('q4', 0, [e_mult((5 * p + 2) ** 2 - 44, '(5p+2)^2-44', 5, var=p, cond='$p$ 為正整數', note='（課本 p.147 自我評量第 5 題）'), e_mult((3 * p + 1) ** 2 - 1, '(3p+1)^2-1', 3, var=p, cond='$p$ 為正整數'),
               e_mult((4 * p + 3) ** 2 - 9, '(4p+3)^2-9', 8, var=p, cond='$p$ 為正整數'), e_mult((6 * p + 1) ** 2 - 25, '(6p+1)^2-25', 12, var=p, cond='$p$ 為正整數'), e_mult((2 * p + 7) ** 2 - 9, '(2p+7)^2-9', 4, var=p, cond='$p$ 為正整數')]),
    ('q5', 1, [e_sign(x) for x in ('plus5', 'minus7', 'plus1', 'minus3', 'less')]),
    ('q6', 1, [e_counter(-5, -6), e_counter(-3, -4), e_counter(1, -3), e_counter(0, -1), e_counter(2, -5)]),
    ('q7', 1, [e_cmp(x) for x in ('eq', 'negeq', 'mixed1', 'mixed2', 'num')]),
    ('q8', 1, [e_dsign(x) for x in ('pn', 'nn', 'np', 'pp', 'zero')]),
    ('q9', 0, [e_mult((2 * k + 1) ** 2 - (2 * k - 1) ** 2, '(2k+1)^2-(2k-1)^2', 8), e_mult((2 * k + 2) ** 2 - (2 * k) ** 2, '(2k+2)^2-(2k)^2', 4), e_mult((2 * k + 5) ** 2 - (2 * k - 1) ** 2, '(2k+5)^2-(2k-1)^2', 24),
               e_mult((2 * k + 4) ** 2 - (2 * k) ** 2, '(2k+4)^2-(2k)^2', 16), e_mult((k + 9) ** 2 - (k - 1) ** 2, '(k+9)^2-(k-1)^2', 20)]),
    ('q10', 2, [e_sas(2, 5, 'JKLM', False, True), e_sas(3, 7, 'RSTU', True, False), e_sas(4, 5, 'DEFG', False, False), e_sas(5, 8, 'MNPQ', True, True), e_sas(3, 8, 'HJKL', False, True)]),
]


# ═════════════════ 課綱、對應與匯出 ═════════════════
TEXTBOOK = '九年級/01_115國中數學3上課本PDF/01_115國中數學3上課本PDF(教)/09_115國中數學3上課本_3-1 證明與推理_課本(教).pdf'
# S-9-11 抄自教用課本頁邊「學習內容 S-9-11」；敘述與各學習表現的敘述依國家教育研究院數學領綱（待老師以九上備課用書核對）。
CODES = {
    's-IV-7': ('performance', '理解畢氏定理與其逆敘述，並能應用於數學解題與日常生活的問題。'),
    's-IV-8': ('performance', '理解特殊三角形（如正三角形、等腰三角形、直角三角形）、特殊四邊形（如正方形、矩形、平行四邊形、菱形、箏形、梯形）和正多邊形的幾何性質及相關問題。'),
    's-IV-9': ('performance', '理解三角形的邊角關係，利用邊角對應相等，判斷兩個三角形的全等，並能應用於解決幾何與日常生活的問題。'),
    's-IV-10': ('performance', '理解三角形相似的性質，利用對應角相等或對應邊成比例，判斷兩個三角形的相似，並能應用於解決幾何與日常生活的問題。'),
    'a-IV-1': ('performance', '理解並應用符號及文字敘述表達概念、運算、推理及證明。'),
    'S-9-11': ('content', '證明的意義：幾何推理（須說明所依據的幾何性質）；代數推理（須說明所依據的代數性質）。'),
}
S11 = ['S-9-11']
PERF = {
    'g9-3-1a': (['s-IV-9'], {}),
    'g9-3-1b': (['s-IV-9'], {'q2': ['s-IV-9', 's-IV-7'], 'q5': ['s-IV-10'], 'q6': ['s-IV-10'], 'q7': ['s-IV-10'], 'q8': ['s-IV-10'], 'q9': ['s-IV-10'], 'q10': ['s-IV-9', 's-IV-10']}),
    'g9-3-1c': (['s-IV-8'], {'q5': ['s-IV-8', 's-IV-7'], 'q6': ['s-IV-8', 's-IV-7'], 'q8': ['s-IV-8', 's-IV-7']}),
    'g9-3-1d': (['a-IV-1'], {}),
    'g9-3-1e': (['a-IV-1'], {'q2': ['a-IV-1', 's-IV-7'], 'q10': ['s-IV-10']}),
}
ITEM_LINKS = {
    'g9-3-1a': {},
    'g9-3-1b': {'b-retrieve': [['q4'], ['q1'], ['q9']]},
    'g9-3-1c': {'c-retrieve': [['q5'], ['q3']]},
    'g9-3-1d': {'d-retrieve': [['q5'], ['q2'], ['q5']]},
    'g9-3-1e': {'e-retrieve': [['q1'], ['q3'], ['q1']]},
}
ACTS = {
    'g9-3-1a': {'a-retrieve': ['q10'], 'a-predict': ['q8'], 'a-explore': ['q8'], 'a-given': ['q1'], 'a-analyze': ['q4'], 'a-write': ['q5'], 'a-game': ['q2'], 'a-ex1': ['q2'],
                'a-ex1-practice': ['q4'], 'a-error': ['q9'], 'a-exit': ['q8']},
    'g9-3-1b': {'b-retrieve': ['q4', 'q1', 'q9'], 'b-predict': ['q2'], 'b-explore': ['q2'], 'b-ex2': ['q3'], 'b-ex2-practice': ['q4'], 'b-ex3': ['q5'], 'b-ex3-practice': ['q7'], 'b-error': ['q9'], 'b-exit': ['q3']},
    'g9-3-1c': {'c-retrieve': ['q5', 'q3'], 'c-predict': ['q1'], 'c-explore': ['q2'], 'c-ex4': ['q1'], 'c-ex4-practice': ['q4'], 'c-fold': ['q6'], 'c-ex5': ['q7'], 'c-ex5-practice': ['q8'], 'c-error': ['q10'], 'c-exit': ['q9']},
    'g9-3-1d': {'d-retrieve': ['q5', 'q2'], 'd-predict': ['q10'], 'd-explore': ['q2'], 'd-parity': ['q1'], 'd-sum': ['q4'], 'd-ex6': ['q5'], 'd-ex6-practice': ['q6'], 'd-mix': ['q3'], 'd-error': ['q10'], 'd-exit': ['q4']},
    'g9-3-1e': {'e-retrieve': ['q1', 'q3'], 'e-predict': ['q6'], 'e-ex7': ['q2'], 'e-ex7-practice': ['q3'], 'e-ex8': ['q5'], 'e-ex8-practice': ['q7'], 'e-check': ['q6'], 'e-error': ['q10'], 'e-exit': ['q5']},
}
# 魔王戰（g9-3-1e，涵蓋整節）分析題的 topic 對不回題位：手動對到最接近的題型
RAID_MANUAL = {
    '幾何證明找錯（一）': 'g9-3-1a:q9',
    '幾何證明找錯（二）': 'g9-3-1a:q2',
    '幾何證明找錯（三）': 'g9-3-1b:q9',
    '判斷＋理由（幾何）': 'g9-3-1c:q1',
    '代數證明找錯': 'g9-3-1d:q10',
    '判斷＋理由（代數）': 'g9-3-1e:q7',
}
LESSONS = [
    ('g9-3-1a', '3-1(1) 幾何證明的意義與寫法', 'p.131–135、p.146 自我評量第 1 題', A_SLOTS),
    ('g9-3-1b', '3-1(2) 全等與相似性質的應用', 'p.136–137', B_SLOTS),
    ('g9-3-1c', '3-1(3) 判別平行四邊形與特殊三角形', 'p.138–139', C_SLOTS),
    ('g9-3-1d', '3-1(4) 代數證明：奇數與偶數', 'p.140–143、p.147 自我評量第 4 題', D_SLOTS),
    ('g9-3-1e', '3-1(5) 代數證明：倍數與大小', 'p.144–147（含自我評量第 5 題、挑錯題）', E_SLOTS),
]


# ═════════════════ 同卷互給答案的事實標記 ═════════════════
# 每個變式標三件事（給 scripts/quiz-src/g9-3-1-leakcheck.py 與 scripts/lessons-src/g9-3-1-hwsample.mjs 檢查）：
#   cfg ：用的是哪一張圖／哪一個情境（同一個 cfg＝同一個圖形結構，換數字也算同一個）
#   ask ：這一題要學生寫出的事實（所求的值、全等／相似式、性質、結論、第一步假設…）
#   give：題幹或附圖「明列」的值、結論或性質（不含這一題自己的已知條件中沒有人會問的部分）
# 規則：同一張卷上，任何一題的 ask 不能出現在另一題的 give；token 沒有冒號時自動加上「cfg:」。
# 數值題的 ask 寫成「量(參數)」，只有同一組參數才會相撞。
def _f(cfg, ask, give=''):
    return (cfg, ask, give)


def _nums(cfg, name, params):
    return [_f(cfg, f'{name}({p})') for p in params]


FACTS = {
    'g9-3-1a': {
        'q1': [_f('isoM', 'gp'), _f('par', 'gp'), _f('cross', 'gp'), _f('alt', 'gp'), _f('isobis', 'gp')],
        'q2': [_f('critSAS', 'crit'), _f('critAAS', 'crit'), _f('critRHS', 'crit'), _f('critASA', 'crit'), _f('critSSS', 'crit')],
        'q3': [_f('kitePQRS', 'reason', 'tri'), _f('isoKLM', 'reason', 'tri'), _f('bowGO', 'reason', 'tri'), _f('triLMN', 'reason', 'tri'), _f('triDEF', 'reason', 'tri')],
        'q4': [_f('base', 'tri crit'), _f('kite', 'tri crit'), _f('third', 'tri crit'), _f('par', 'tri crit'), _f('pgramO', 'tri crit')],
        'q5': [_f('zxKLMN', 'tri crit proof'), _f('rectWXYZ', 'tri crit proof'), _f('rhombEFGH', 'tri crit proof'), _f('cross', 'tri crit proof'), _f('self1', 'tri crit proof')],
        'q6': _nums('alt', 'CE', ['10,12', '5,6', '25,14', '17,16', '13,10']),
        'q7': [_f('mid', 'AE,BD(1/2,12)'), _f('frac', 'AE,BD(1/3,12)'), _f('frac', 'EC(1/4,16)'), _f('mid', 'EC(1/2,14)'), _f('frac', 'AE,BD(2/3,9)')],
        'q8': [_f('isobis', 'concept:example', 'claim'), _f('isobis', 'concept:need-proof', 'claim'), _f('isobis', 'concept:reasons'), _f('isobis', 'concept:circular'), _f('isobis', 'concept:analysis-vs-writing')],
        'q9': [_f('trapWXYZ', 'err', 'tri'), _f('triGHI', 'err', 'tri'), _f('triPQR', 'err', 'tri crit'), _f('triSTU', 'err', 'tri'), _f('triEFG', 'err', 'tri')],
        'q10': _nums('parlines', 'angle', ['62corr', '55alt', '70co', '48alt', '66co']),
    },
    'g9-3-1b': {
        'q1': _nums('outsq', 'EAC', [40, 55, 70, 35, 62]),
        'q2': _nums('sq2', 'BG', ['9,2', '6,2', '5,2', '8,6', '7,3']),
        'q3': [_f('sq2', 'tri crit proof'), _f('sqbf', 'tri crit proof'), _f('rhomb', 'tri crit proof'), _f('eqout40', 'tri crit proof BAE=100'), _f('outsq', 'tri crit proof')],
        'q4': _nums('eqout', 'BAE', [58, 50, 76, 44, 72]),
        'q5': _nums('rect', 'angle', ['28,3', '37,EFC', '40,2', '22,3', '50,2']),
        'q6': _nums('rect', 'CF', ['6,4,6', '8,3,8', '9,6,6', '12,4,9', '10,5,6']),
        'q7': _nums('eqapq', 'angle', ['25,QPC', '40,PQC', '35,APB', '18,QPC', '50,PQC']),
        'q8': _nums('eqapq', 'CQ', ['9,3', '12,4', '10,5', '8,2', '15,5']),
        'q9': [_f('ade', 'sim'), _f('adb', 'sim'), _f('parbow', 'sim'), _f('alt2', 'sim'), _f('simDEF', 'sim')],
        'q10': [_f('simKLM', 'err', 'wrongsim'), _f('kiteEFGH', 'err', 'tri'), _f('simPQR', 'err', 'claim'), _f('altright', 'err AD', 'sim'), _f('rtXYZ', 'err', 'tri')],
    },
    'g9-3-1c': {
        'q1': [_f('quad', 'cond:twoang'), _f('quad', 'cond:opp'), _f('quad', 'cond:adj'), _f('quad', 'cond:ab'), _f('quad', 'cond:onepar')],
        'q2': _nums('ex4', 'AD', ['8,1', '5,2', '6,3/2', '9,1', '4,3']) + [_f('ex4', 'proof cond:pe step:ex4:AD//BC step:ex4:AD=BC')],
        'q3': _nums('sameh', 'area', ['1,2', '3,3', '3,5', '2,3', '4,1']),
        'q4': _nums('diag4', 'len', ['sum', 'ao', 'od', 'AC+BO']) + [_f('diag4', 'proof cond:bis step:diag:AO=CO step:diag:BO=DO')],
        'q5': _nums('r30', 'side', ['hyp', 'long', 'short', '7,hyp', '5,long']),
        'q6': [_f('fold', f'QE({s})') for s in (16, 28, 10, 20, 8)],
        'q7': [_f('fold', f'angle({x})') for x in ('ABE', 'ECD', 'CED', 'EAD', 'AED')],
        'q8': _nums('fold', 'len', ['15,BR', '9,ER', '3,BR', '12,ER', '21,BR']),
        'q9': [_f('equi', f'equi({i})') for i in range(1, 6)],
        'q10': [_f('quad', 'cond:area'), _f('quad', 'cond:deq'), _f('quad', 'cond:perp'), _f('quad', 'cond:half'), _f('quad', 'cond:oneang')],
    },
    'g9-3-1d': {
        'q1': [_f('alg', f'par:{e}') for e in ('2a+5', '6a-2', '3a+1', 'a+1', '2(2a-1)')],
        'q2': [_f('alg', f'rep:{e}') for e in ('2k+7', '4k+1', '2k+6', '4k+2', '4k')],
        # 第一步假設另外標「pair:」（兩個任意的數各是什麼形式）：題幹印出這種假設就算給答案；pair: 不參加「不同題位問同一件事」
        'q3': [_f('alg', f'proof:{c} setup:{c} pair:{t}') for c, t in (('ee-sum', 'ee'), ('eo-prod', 'eo'), ('ooo-sum', 'ooo'), ('eeo-sum', 'eeo'), ('ooe-sum', 'ooe'))],
        'q4': [_f('alg', f'setup:{c} pair:{t}') for c, t in (('oo-diff', 'oo'), ('ee-diff', 'ee'), ('oo-prod', 'oo'), ('eee-sum', 'eee'), ('eo-sum', 'eo'))],
        'q5': [_f('alg', f'proof:{c}') for c in ('sq(2k+9)', 'sq(2k-1)', 'sq(2k+3)', 'sq(2k+5)', 'sq(2k-3)')],
        'q6': [_f('alg', f'proof:{c}') for c in ('even-a4', 'even-a2+2a', 'even-a2+a', 'even-3a2', 'even-a2-a')],
        'q7': [_f('alg', f'proof:{c}') for c in ('(2m+1)(2m+3)', '(2m-1)(2m+1)', '(4m+1)(4n+3)', '(4m+3)(4n+3)', '(6m+1)(6n+5)')],
        'q8': [_f('alg', 'counter:oo-sum-odd'), _f('alg', 'counter:a+3', 'par:a+3'), _f('alg', 'counter:a+2', 'par:a+2'), _f('alg', 'counter:oo-prod-3'), _f('alg', 'counter:4a+1-mult3')],
        'q9': [_f('alg', f'proof:{c}') for c in ('n+(n+1)', 'n(n+1)', '2n2+2n+1', '4n2+1', '(2n+1)+(2n+3)')],
        'q10': [_f('alg', 'proof:sum3-consec'), _f('alg', 'proof:even-sq-4'), _f('alg', 'proof:5odd+1'), _f('alg', 'proof:odd-cube', 'setup:odd-cube'),
                _f('alg', 'proof:ee-prod-4 setup:ee-prod-4 pair:ee')],
    },
    'g9-3-1e': {
        'q1': [_f('alg', f'sqdiff:{p}') for p in ('37,33', '101,99', '65,35', '83,17', '205,195')],
        'q2': _nums('ex7', 'times', ['12,35,37', '9,40,41', '20,21,29', '11,60,61', '13,84,85']),
        'q3': [_f('alg', f'mult:(k+{j})^2-k^2') for j in (7, 11, 4, 5, 6)],
        'q4': [_f('alg', f'mult:{e}') for e in ('(5p+2)^2-44', '(3p+1)^2-1', '(4p+3)^2-9', '(6p+1)^2-25', '(2p+7)^2-9')],
        # q5 的題幹寫出完整的命題（已知＋結論），所以 give＝命題；a、b 對調視為同一個命題（less＝pos 對調）
        'q5': [_f('alg', 'proof:plus5', 'thm:plus5'), _f('alg', 'proof:minus7', 'thm:minus7'), _f('alg', 'proof:plus1', 'thm:plus1'), _f('alg', 'proof:minus3', 'thm:minus3'),
               _f('alg', 'proof:pos-gt', 'thm:pos-gt')],
        'q6': [_f('alg', f'counter:b={b}') for b in (-6, -4, -3, -1, -5)],
        'q7': [_f('alg', f'cmp:{c}') for c in ('pos-sqeq', 'neg-sqeq', 'mixed1', 'mixed2', 'num(7,3)')],
        'q8': [_f('alg', f'dsign:{c}') for c in ('pn', 'nn', 'np', 'pp', 'zero')],
        'q9': [_f('alg', f'mult:{e}') for e in ('(2k+1)^2-(2k-1)^2', '(2k+2)^2-(2k)^2', '(2k+5)^2-(2k-1)^2', '(2k+4)^2-(2k)^2', '(k+9)^2-(k-1)^2')],
        'q10': [_f('e10', f'sim({r})', f'ratio({r})') for r in ('2,3', '3,5', '1,2', '3,4', '2,5')],
    },
}


def tags_of(lid, sid, i):
    cfg, ask, give = FACTS[lid][sid][i]

    def norm(s):
        return sorted({t if ':' in t else f'{cfg}:{t}' for t in s.split()})
    return dict(cfg=cfg, ask=norm(ask), give=norm(give))


def raid_links(lid, banks):
    path = ROOT / 'content/raids' / f'{lid}.json'
    if not path.exists():
        return {}
    qs = [q for pool in json.loads(path.read_text(encoding='utf8'))['pools'].values() for q in pool]
    seen, need = {}, []
    for q in qs:
        mm = re.match(r'^(g[\w-]+?)-(q\d+)-\d+$', q['id'])
        if mm and mm.group(2) in banks.get(mm.group(1), ()):
            seen.setdefault(q['topic'], f'{mm.group(1)}:{mm.group(2)}')
        elif q['topic'] not in need:
            need.append(q['topic'])
    used = {}
    for t in need:
        ref = seen.get(t) or RAID_MANUAL.get(t)
        assert ref, f'{lid} 魔王戰 topic「{t}」沒有對應題型（加進 RAID_MANUAL）'
        lid2, s = ref.split(':')
        assert s in banks.get(lid2, ()), f'{lid} 魔王戰 topic「{t}」對到不存在的 {ref}'
        used[t] = ref
    return dict(raidTopics=used) if used else {}


def build():
    total = 0
    tags = {}
    banks = {lid: {s[0] for s in slots} for lid, _, _, slots in LESSONS}
    for lid, title, pages, slots in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        default, per = PERF[lid]
        out_slots = []
        for sid, obj, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            assert len(FACTS[lid][sid]) == len(variants), f'{lid} {sid}：事實標記 {len(FACTS[lid][sid])} 筆、題目 {len(variants)} 題'
            for i in range(len(variants)):
                tags[f'{lid}:{sid}#{i}'] = tags_of(lid, sid, i)
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=per.get(sid, default), content=S11, variants=variants))
        used_p = sorted({c for s in out_slots for c in s['performance']}, key=list(CODES).index)
        out = dict(lessonId=lid, section='9-3-1', title=title,
                   source=f'九上教用課本 3-1 {pages}（{TEXTBOOK}；頁邊標「學習內容 S-9-11」）。學習表現與 S-9-11 的敘述依數學領綱（待以九上備課用書核對）。題目自編或改寫自課本，答案已核算',
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p], content=[dict(code='S-9-11', text=CODES['S-9-11'][1])]),
                   slots=out_slots, links=dict(activities=ACTS[lid], items=ITEM_LINKS[lid], **(raid_links(lid, banks) if lid == 'g9-3-1e' else {})))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[2]) for s in slots)} 題 → content/homework/{lid}.json')
    (ROOT / 'scripts/lessons-src/g9-3-1-hwtags.json').write_text(json.dumps(tags, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print(f'{total} 題全部一致；事實標記 {len(tags)} 筆 → scripts/lessons-src/g9-3-1-hwtags.json')


if __name__ == '__main__':
    build()
