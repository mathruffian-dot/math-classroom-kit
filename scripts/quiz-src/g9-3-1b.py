r"""3-1(2) 全等與相似性質的應用：課後形成性評量題庫（10 個題位 × 3 題換數字或換情境，四選一，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1b.py
範圍：這一堂的例 2（兩個正方形：SAS 證 DE＝BG）與隨堂（正三角形往外作正三角形：SAS 證 BE＝CD）、
例 3（長方形中 ∠AEF＝90°：AA 證 △ABE∼△ECF）與隨堂（正三角形中 ∠APQ＝60°：外角、AA 證 △ABP∼△PCQ），
以及 3-1(1) 的已知／求證、理由與書寫；先備：八年級全等性質、正方形與正三角形、外角定理、畢氏定理與最簡根式、九上 1-3 AA 相似與對應邊成比例。
不用平行四邊形的判別（3-1(3)）、代數證明（3-1(4)(5)）。
核算：角度、長度由題目的同一組數字算出，附圖座標也用同一組數字建，再用座標量回去核對；
「哪一個相似式對」用三邊比數值核對每一種對應；附圖照比例畫。
"""
import importlib.util
import sys
from math import radians, sin, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, latex, nsimplify, sqrt  # noqa: E402

from quizlib import export, raw, slot, statement, value, with_figure  # noqa: E402

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location('g931lib', HERE / 'g9-3-1-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
from geom import BLUE, LILAC, PEACH, YELLOW  # noqa: E402


def OL(s):
    return rf'\overline{{{s}}}'


def X(v):
    """數值選項的 LaTeX：整數、分數（dfrac）、根式。"""
    v = nsimplify(v)
    return raw(f'${latex(v).replace(chr(92) + "frac", chr(92) + "dfrac")}$', v)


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


# ───────── 圖形組態 ─────────
def out_squares(x):
    """△ABC（∠BAC＝x）往外作正方形 ABDE、ACFG。"""
    A = (0.0, 0.0)
    B, C = L.polar(A, 3.0, 250), L.polar(A, 3.3, 250 + x)
    E, G = L.polar(A, 3.0, 160), L.polar(A, 3.3, 340 + x)
    D = (B[0] + E[0], B[1] + E[1])
    F = (C[0] + G[0], C[1] + G[1])
    return {'A': A, 'B': B, 'C': C, 'D': D, 'E': E, 'F': F, 'G': G}


def out_equil(x):
    """△ABC（∠BAC＝x，AB＝AC）往外作正 △ABD、正 △ACE。"""
    A = (0.0, 0.0)
    B, C = L.polar(A, 3.0, 270 - x / 2), L.polar(A, 3.0, 270 + x / 2)
    D, E = L.polar(A, 3.0, 210 - x / 2), L.polar(A, 3.0, 330 + x / 2)
    return {'A': A, 'B': B, 'C': C, 'D': D, 'E': E}


def eq_by_angle(s, x):
    """正 △ABC（邊 s）中 ∠BAP＝x，∠APQ＝60°。"""
    A0 = (s / 2, s * 3 ** 0.5 / 2)
    Pp = L.meet(A0, L.polar(A0, 1, 240 + x), (0, 0), (s, 0))
    return L.eq_apq(s, Pp[0])


# ───────── 1. 往外作正方形：角的加法 ─────────
def sq_angle(x):
    q = out_squares(x)
    assert L.close(L.ang(q['E'], q['A'], q['C']), 90 + x) and L.close(L.ang(q['B'], q['A'], q['G']), 90 + x)
    fig = L.draw(q, polys=[('ABC', YELLOW), ('ABDE', BLUE), ('ACFG', LILAC)], segs=['CE', 'BG'], arcs=[('BAC', f'{x}°', 20), ('EAC', '?', 34)])
    return with_figure(value(rf'如圖，在 $\triangle ABC$ 的兩邊往外作正方形 $ABDE$、$ACFG$，$\angle BAC={x}^\circ$。$\angle EAC$ 是多少度？',
                             90 + x, pick(90 + x, [180 - x, x + 60, 90 - x, 2 * x, 180 + x]),
                             rf'$\angle EAC=\angle EAB+\angle BAC=90^\circ+{x}^\circ={90 + x}^\circ$；同理 $\angle BAG={90 + x}^\circ$。再加上 $\overline{{AB}}=\overline{{AE}}$、$\overline{{AG}}=\overline{{AC}}$，$\triangle ABG\cong\triangle AEC$（SAS），所以 $\overline{{BG}}=\overline{{CE}}$。'), fig)


# ───────── 2. 例 2 的長度 ─────────
def sq_len(ad, ae):
    bg = sqrt(ad ** 2 + ae ** 2)
    q = L.squares(ad, ae)
    assert L.close(L.dist(q['B'], q['G']), float(bg)) and L.close(L.dist(q['D'], q['E']), float(bg))
    fig = L.draw(q, polys=[('ABCD', YELLOW), ('AEFG', PEACH)], segs=['DE', 'BG'], sides=[('AD', str(ad)), ('GA', str(ae))])
    return with_figure(value(rf'如圖（課本例 2），正方形 $ABCD$ 的邊長 ${ad}$，正方形 $AEFG$ 的邊長 ${ae}$，$E$ 在 ${OL("AB")}$ 上。${OL("BG")}$ 的長是多少？',
                             bg, pick(bg, [ad + ae, sqrt(ad ** 2 - ae ** 2), ad * ae, ad + ae + 1, 2 * ad]),
                             rf'$\triangle ADE\cong\triangle ABG$（SAS），所以 ${OL("BG")}={OL("DE")}=\sqrt{{{ad}^2+{ae}^2}}={latex(bg)}$（直角 $\triangle ADE$ 用畢氏定理）。'), fig)


# ───────── 3. 例 2 的理由 ─────────
def sq_reason(kind):
    q = L.squares(5, 2.4)
    fig = L.draw(q, polys=[('ABCD', YELLOW), ('AEFG', PEACH)], segs=['DE', 'BG'], rights=['DAE', 'BAG'])
    head = r'如圖（課本例 2），四邊形 $ABCD$、$AEFG$ 都是正方形。證明 $\triangle ADE\cong\triangle ABG$ 時，'
    if kind == 'crit':
        # 第 6 次複審：課堂 b-ex2 已公布例 2 用 SAS，這裡換成另一個正方形的圖（E、F 在 BC、CD 上，BE＝CF）
        q2 = {'A': (0.0, 5.0), 'B': (0.0, 0.0), 'C': (5.0, 0.0), 'D': (5.0, 5.0), 'E': (2.0, 0.0), 'F': (5.0, 2.0)}
        fig = L.draw(q2, polys=[('ABCD', YELLOW)], segs=['AE', 'BF'], ticks=[('BE', 1), ('CF', 1)], rights=['ABE', 'BCF'])
        ans = L.criterion('ABE', sides=['AB', 'BE'], angles=['B'])
        assert ans == 'SAS' and L.congruent(q2, 'ABE', 'BCF')
        stem = (r'如圖，正方形 $ABCD$ 中，$E$、$F$ 分別在 $\overline{BC}$、$\overline{CD}$ 上，$\overline{BE}=\overline{CF}$。證明 $\triangle ABE\cong\triangle BCF$ 時，'
                r'直接使用 $\overline{AB}=\overline{BC}$、$\angle ABE=\angle BCF=90^\circ$、$\overline{BE}=\overline{CF}$ 這三個條件，符合哪一個全等性質？')
        opts = [(ans, True), ('SSS', False), ('ASA', False), ('RHS', False)]
        exp = r'$\overline{AB}=\overline{BC}$、$\overline{BE}=\overline{CF}$，夾角 $\angle ABE=\angle BCF=90^\circ$，兩邊夾一角是 SAS。這三個條件裡沒有三組邊，也沒有斜邊，所以不是 SSS、RHS（若先用畢氏定理算出斜邊 $\overline{AE}=\overline{BF}$，才能改用 SSS 或 RHS）。'
    elif kind == 'ang':
        stem = head + r'「$\angle DAE=\angle BAG$」直接引用的理由是？'
        opts = [('兩個角都是正方形的內角，都是 90°', True), ('對頂角相等', False), ('共用角', False), ('全等三角形的對應角相等', False)]
        exp = r'$\angle DAE$ 是正方形 $ABCD$ 的內角，$\angle BAG$ 是正方形 $AEFG$ 的內角（$E$ 在 $\overline{AB}$ 上、$G$ 在 $\overline{DA}$ 的延長線上），都是 $90^\circ$。「對應角相等」要先有全等才能用。'
    else:
        stem = head + r'「$\overline{AE}=\overline{AG}$」直接引用的理由是？'
        opts = [('四邊形 AEFG 是正方形，四邊相等', True), ('四邊形 ABCD 是正方形，四邊相等', False), ('共用邊', False), ('全等三角形的對應邊相等', False)]
        exp = r'$\overline{AE}$、$\overline{AG}$ 都是小正方形 $AEFG$ 的邊。大正方形 $ABCD$ 給的是 $\overline{AD}=\overline{AB}$。'
    assert L.close(L.ang(q['D'], q['A'], q['E']), 90) and L.close(L.ang(q['B'], q['A'], q['G']), 90)
    return with_figure(statement(stem, opts, exp), fig)


# ───────── 4. 隨堂：往外作正三角形 ─────────
def eq_angle(x):
    q = out_equil(x)
    assert L.close(L.ang(q['B'], q['A'], q['E']), 60 + x) and L.close(L.ang(q['D'], q['A'], q['C']), 60 + x)
    fig = L.draw(q, polys=[('ABC', PEACH), ('ABD', YELLOW), ('ACE', YELLOW)], segs=['BE', 'CD'], arcs=[('BAC', f'{x}°', 18), ('BAE', '?', 30)])
    nm = '正' if x == 60 else '等腰'
    return with_figure(value(rf'如圖，{nm} $\triangle ABC$ 中 $\angle BAC={x}^\circ$，在 ${OL("AB")}$、${OL("AC")}$ 往外作正 $\triangle ABD$、正 $\triangle ACE$。$\angle BAE$ 是多少度？',
                             60 + x, pick(60 + x, [x, 120 - x if x != 60 else 90, 180 - x, 60, 2 * x + 60]),
                             rf'$\angle BAE=\angle BAC+\angle CAE={x}^\circ+60^\circ={60 + x}^\circ$；同理 $\angle DAC={60 + x}^\circ$。再加上 $\overline{{AB}}=\overline{{AD}}$、$\overline{{AE}}=\overline{{AC}}$，$\triangle ABE\cong\triangle ADC$（SAS）。'), fig)


# ───────── 5. 例 3 的角 ─────────
def r3_fig(x, ab=5.0):
    be = ab * tan(radians(x))
    ec = 0.6 * ab * ab / be  # 讓 F 落在 CD 的中段（CF＝0.6×AB）
    q = L.rect_ex3(ab, be, ec)
    assert 0 < q['F'][1] < ab
    assert L.close(L.ang(q['B'], q['A'], q['E']), x) and L.close(L.ang(q['A'], q['E'], q['F']), 90)
    return q


def r3_angle(x, ask):
    q = r3_fig(x)
    real = {'3': L.ang(q['C'], q['E'], q['F']), 'EFC': L.ang(q['E'], q['F'], q['C']), '2': L.ang(q['A'], q['E'], q['B'])}[ask]
    ans = {'3': x, 'EFC': 90 - x, '2': 90 - x}[ask]
    assert L.close(real, ans)
    arcs = [('BAE', '1', 24), ({'3': 'CEF', 'EFC': 'EFC', '2': 'AEB'}[ask], '?', 24)]
    fig = L.draw(q, polys=[('ABE', YELLOW), ('ECF', YELLOW), ('ABCD', None)], segs=['AE', 'EF'], rights=['AEF', 'ABC', 'BCD'], arcs=arcs)
    name = {'3': r'$\angle 3=\angle CEF$', 'EFC': r'$\angle EFC$', '2': r'$\angle 2=\angle AEB$'}[ask]
    exp = {'3': rf'$\angle 2=90^\circ-{x}^\circ={90 - x}^\circ$，$\angle 3=90^\circ-\angle 2={x}^\circ$：$\angle 1=\angle 3$（都和 $\angle 2$ 互餘）。',
           'EFC': rf'$\angle 3=\angle 1={x}^\circ$（都和 $\angle 2$ 互餘），直角 $\triangle ECF$ 中 $\angle EFC=90^\circ-{x}^\circ={90 - x}^\circ$；這也說明 $\angle AEB=\angle EFC$。',
           '2': rf'直角 $\triangle ABE$ 中，$\angle 2=90^\circ-\angle 1=90^\circ-{x}^\circ={90 - x}^\circ$。'}[ask]
    return with_figure(value(rf'如圖（課本例 3），長方形 $ABCD$ 中 $E$、$F$ 在 ${OL("BC")}$、${OL("CD")}$ 上，$\angle AEF=90^\circ$，$\angle 1=\angle BAE={x}^\circ$。{name} 是多少度？',
                             ans, pick(ans, [90 - ans, 180 - ans, ans + 10, 2 * ans, 90 + ans]), exp), fig)


# ───────── 6. 例 3 的長度（相似對應邊成比例） ─────────
def r3_len(ab, be, ec):
    cf = Rational(be * ec, ab)
    q = L.rect_ex3(ab, be, ec)
    assert L.similar(q, 'ABE', 'ECF') and cf <= ab
    fig = L.draw(q, polys=[('ABE', YELLOW), ('ECF', YELLOW), ('ABCD', None)], segs=['AE', 'EF'], rights=['AEF', 'ABC', 'BCD'],
                 sides=[('AB', str(ab)), ('BE', str(be)), ('EC', str(ec)), ('CF', '?')])
    return with_figure(value(rf'如圖，長方形 $ABCD$ 中 $\angle AEF=90^\circ$，${OL("AB")}={ab}$、${OL("BE")}={be}$、${OL("EC")}={ec}$。${OL("CF")}$ 的長是多少？',
                             cf, pick(cf, [Rational(ab * ec, be), Rational(ab * be, ec), ab - be, ec - be, ab + ec - be, be + ec - ab + 2, Rational(ec, 2) + 1]),
                             rf'$\triangle ABE\sim\triangle ECF$（AA），對應邊成比例：$\dfrac{{{OL("CF")}}}{{{OL("BE")}}}=\dfrac{{{OL("EC")}}}{{{OL("AB")}}}$，${OL("CF")}=\dfrac{{{be}\times{ec}}}{{{ab}}}={latex(cf)}$。'), fig)


# ───────── 7. 隨堂：正三角形中的角 ─────────
def eq_apq_angle(x, ask):
    q = eq_by_angle(9, x)
    real = {'QPC': L.ang(q['Q'], q['P'], q['C']), 'PQC': L.ang(q['P'], q['Q'], q['C']), 'APB': L.ang(q['A'], q['P'], q['B'])}[ask]
    ans = {'QPC': x, 'PQC': 120 - x, 'APB': 120 - x}[ask]
    assert L.close(L.ang(q['A'], q['P'], q['Q']), 60) and L.close(L.ang(q['B'], q['A'], q['P']), x) and L.close(real, ans)
    arcs = [('PAB', f'{x}°', 22), ('APQ', '60°', 20), ({'QPC': 'QPC', 'PQC': 'PQC', 'APB': 'APB'}[ask], '?', 26)]
    fig = L.draw(q, polys=[('ABC', None), ('ABP', YELLOW), ('PCQ', YELLOW)], segs=['AP', 'PQ'], arcs=arcs)
    name = {'QPC': r'$\angle QPC$', 'PQC': r'$\angle PQC$', 'APB': r'$\angle APB$'}[ask]
    exp = {'QPC': rf'$\angle APC=\angle B+\angle BAP=60^\circ+{x}^\circ$（外角），又 $\angle APC=\angle APQ+\angle QPC=60^\circ+\angle QPC$，所以 $\angle QPC=\angle BAP={x}^\circ$（課本隨堂的 $\angle 1=\angle 2$）。',
           'PQC': rf'$\angle QPC=\angle BAP={x}^\circ$（隨堂的 $\angle 1=\angle 2$），$\triangle PCQ$ 中 $\angle PQC=180^\circ-60^\circ-{x}^\circ={120 - x}^\circ$。',
           'APB': rf'$\triangle ABP$ 中 $\angle APB=180^\circ-60^\circ-{x}^\circ={120 - x}^\circ$；$\triangle ABP\sim\triangle PCQ$，它對應 $\angle PQC$。'}[ask]
    return with_figure(value(rf'如圖，正 $\triangle ABC$ 中 $P$、$Q$ 在 ${OL("BC")}$、${OL("AC")}$ 上，$\angle APQ=60^\circ$，$\angle BAP={x}^\circ$。{name} 是多少度？',
                             ans, pick(ans, [60 - ans if ans < 60 else ans - 30, 180 - ans, ans + 20, 60, 120 + ans]), exp), fig)


# ───────── 8. 隨堂：正三角形中的長度 ─────────
def eq_apq_len(s, bp):
    cq = Rational(bp * (s - bp), s)
    q = L.eq_apq(s, bp)
    assert L.close(L.ang(q['A'], q['P'], q['Q']), 60) and L.similar(q, 'ABP', 'PCQ')
    fig = L.draw(q, polys=[('ABC', None), ('ABP', YELLOW), ('PCQ', YELLOW)], segs=['AP', 'PQ'], arcs=[('APQ', '60°', 20)],
                 sides=[('BP', str(bp)), ('AB', str(s)), ('CQ', '?', 0.3)])
    return with_figure(value(rf'如圖，正 $\triangle ABC$ 的邊長 ${s}$，$P$ 在 ${OL("BC")}$ 上、${OL("BP")}={bp}$，$Q$ 在 ${OL("AC")}$ 上且 $\angle APQ=60^\circ$。${OL("CQ")}$ 的長是多少？',
                             cq, pick(cq, [bp, s - bp, Rational(s * bp, s - bp), Rational(bp * bp, s), Rational(s, 2), s - 2 * bp + 1, bp + 1]),
                             rf'$\triangle ABP\sim\triangle PCQ$（AA），$\dfrac{{{OL("CQ")}}}{{{OL("BP")}}}=\dfrac{{{OL("PC")}}}{{{OL("AB")}}}$，${OL("CQ")}=\dfrac{{{bp}\times{s - bp}}}{{{s}}}={latex(cq).replace(chr(92) + "frac", chr(92) + "dfrac")}$。'), fig)


# ───────── 9. 相似式的對應頂點 ─────────
def sim_order(kind):
    if kind == 'rect':
        q = r3_fig(32)
        fig = L.draw(q, polys=[('ABE', YELLOW), ('ECF', YELLOW), ('ABCD', None)], segs=['AE', 'EF'], rights=['AEF', 'ABC', 'BCD'], arcs=[('BAE', '1', 24), ('AEB', '2', 24), ('CEF', '3', 24)])
        stem = r'如圖（課本例 3），長方形 $ABCD$ 中 $\angle AEF=90^\circ$，已證 $\angle 1=\angle 3$。下列哪一個相似式的寫法正確？'
        cands = [('ABE', 'ECF'), ('ABE', 'FCE'), ('ABE', 'CEF'), ('AEB', 'ECF')]
        why = r'$\angle 1$（在 $A$）$=\angle 3$（在 $E$）、$\angle B=\angle C$，所以 $A\leftrightarrow E$、$B\leftrightarrow C$、$E\leftrightarrow F$，寫成 $\triangle ABE\sim\triangle ECF$。'
    elif kind == 'eq':
        q = eq_by_angle(9, 24)
        fig = L.draw(q, polys=[('ABC', None), ('ABP', YELLOW), ('PCQ', YELLOW)], segs=['AP', 'PQ'], arcs=[('PAB', '2', 22), ('QPC', '1', 26)])
        stem = r'如圖（課本 p.137 隨堂），正 $\triangle ABC$ 中 $\angle APQ=60^\circ$，已證 $\angle 1=\angle 2$。下列哪一個相似式的寫法正確？'
        cands = [('ABP', 'PCQ'), ('ABP', 'QCP'), ('APB', 'PCQ'), ('ABP', 'CPQ')]
        why = r'$\angle 2$（在 $A$）$=\angle 1$（在 $P$）、$\angle B=\angle C$，所以 $A\leftrightarrow P$、$B\leftrightarrow C$、$P\leftrightarrow Q$，寫成 $\triangle ABP\sim\triangle PCQ$。'
    elif kind == 'par2':
        # 第 7 次複審：例 3、隨堂的相似式已在課堂公布；作業 q9 已用 adb／par，這裡用 DE // BC 的新構圖
        A, B, C = (2.0, 5.0), (0.0, 0.0), (7.0, 0.0)
        q = {'A': A, 'B': B, 'C': C, 'D': L.lerp(A, B, 0.45), 'E': L.lerp(A, C, 0.45)}
        fig = L.draw(q, polys=[('ABC', YELLOW), ('ADE', PEACH)])
        stem = r'如圖，$D$、$E$ 在 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 上，$\overline{DE}\,//\,\overline{BC}$。下列哪一個相似式一定成立？'
        cands = [('ADE', 'ABC'), ('ADE', 'ACB'), ('AED', 'ABC'), ('DAE', 'ABC')]
        why = r'$\angle A$ 共用、$\angle ADE=\angle B$（同位角），所以 $A\leftrightarrow A$、$D\leftrightarrow B$、$E\leftrightarrow C$，寫成 $\triangle ADE\sim\triangle ABC$（AA）。'
    elif kind == 'gen2':
        q = {'L': (1.0, 3.0), 'M': (0.0, 0.0), 'N': (4.6, 0.0)}
        for src, dst in (('L', 'V'), ('M', 'W'), ('N', 'U')):
            q[dst] = (1.3 * q[src][0] + 6.4, 1.3 * q[src][1])
        fig = L.draw(q, polys=[('LMN', YELLOW), ('UVW', YELLOW)], arcs=[('MLN', None, 18), ('WVU', None, 18), ('LMN', None, 16), ('LMN', None, 21), ('VWU', None, 16), ('VWU', None, 21)])
        stem = r'如圖，$\triangle LMN$ 和 $\triangle UVW$ 中，$\angle L=\angle V$、$\angle M=\angle W$。下列哪一個相似式一定成立？'
        cands = [('LMN', 'VWU'), ('LMN', 'UVW'), ('LMN', 'VUW'), ('LMN', 'WVU')]
        why = r'$L\leftrightarrow V$、$M\leftrightarrow W$，剩下的 $N\leftrightarrow U$，寫成 $\triangle LMN\sim\triangle VWU$（AA）。'
    else:
        A, B, C = (2.0, 5.0), (0.0, 0.0), (7.0, 0.0)
        # D 在 AB、E 在 AC，∠ADE＝∠C：AD·AB＝AE·AC
        AB, AC = L.dist(A, B), L.dist(A, C)
        ad = 0.45 * AC
        ae = ad * AB / AC
        q = {'A': A, 'B': B, 'C': C, 'D': L.lerp(A, B, ad / AB), 'E': L.lerp(A, C, ae / AC)}
        assert L.close(L.ang(q['A'], q['D'], q['E']), L.ang(q['A'], q['C'], q['B']))
        fig = L.draw(q, polys=[('ABC', YELLOW), ('ADE', PEACH)], arcs=[('ADE', None, 20), ('BCA', None, 20)])
        stem = r'如圖，$D$、$E$ 在 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 上，$\angle ADE=\angle C$。下列哪一個相似式一定成立？'
        cands = [('ADE', 'ACB'), ('ADE', 'ABC'), ('AED', 'ACB'), ('DAE', 'ACB')]
        why = r'$\angle A$ 共用、$\angle ADE=\angle C$，所以 $A\leftrightarrow A$、$D\leftrightarrow C$、$E\leftrightarrow B$，寫成 $\triangle ADE\sim\triangle ACB$（AA）。'
    opts = [(rf'$\triangle {t1}\sim\triangle {t2}$', L.similar(q, t1, t2)) for t1, t2 in cands]
    return with_figure(statement(stem, opts, why + '相似式的頂點順序就是對應的順序。'), fig)


# ───────── 10. 找出證明的錯誤 ─────────
def find_err(kind):
    if kind == 'alt':
        q = {'C': (0.0, 0.0), 'A': (0.0, 6.0), 'B': (8.0, 0.0)}
        q['D'] = L.foot(q['C'], q['A'], q['B'])
        assert L.similar(q, 'ACD', 'ABC')
        AD, AC, AB, BC = L.dist(q['A'], q['D']), 6.0, 10.0, 8.0
        assert L.close(AD / AC, AC / AB) and not L.close(AD / AB, AC / BC)
        fig = L.draw(q, polys=[('ABC', YELLOW), ('ACD', PEACH)], segs=['CD'], rights=['ACB', 'CDA'])
        stem = (r'如圖，直角 $\triangle ABC$ 中 $\angle ACB=90^\circ$，$\overline{CD}\perp\overline{AB}$。小華寫：' + '\n'
                + r'① $\angle A$ 共用、$\angle ADC=\angle ACB=90^\circ$，所以 $\triangle ACD\sim\triangle ABC$（AA）' + '\n'
                + r'② 所以 $\overline{AD}:\overline{AB}=\overline{AC}:\overline{BC}$' + '\n' + '哪裡有問題？')
        opts = [(r'第②步：比例的對應邊寫錯，應該是 $\overline{AD}:\overline{AC}=\overline{AC}:\overline{AB}$', True), ('第①步：應該用 SAS 相似', False), (r'第①步：$\triangle ACD$ 和 $\triangle ABC$ 不相似', False), ('沒有問題', False)]
        exp = r'依 $\triangle ACD\sim\triangle ABC$：$A\leftrightarrow A$、$C\leftrightarrow B$、$D\leftrightarrow C$，所以 $\overline{AD}$ 對應 $\overline{AC}$、$\overline{AC}$ 對應 $\overline{AB}$：$\overline{AD}:\overline{AC}=\overline{AC}:\overline{AB}$。'
    elif kind == 'sim':
        q = r3_fig(32)
        fig = L.draw(q, polys=[('ABE', YELLOW), ('ECF', YELLOW), ('ABCD', None)], segs=['AE', 'EF'], rights=['AEF', 'ABC', 'BCD'], arcs=[('BAE', '1', 24), ('AEB', '2', 24), ('CEF', '3', 24)])
        assert not L.similar(q, 'ABE', 'FCE')
        stem = (r'如圖（例 3）。小華證明：' + '\n' + r'① $\angle 1+\angle 2=90^\circ$，$\angle 3+\angle 2=90^\circ$　② 所以 $\angle 1=\angle 3$' + '\n'
                + r'③ $\angle B=\angle C=90^\circ$　④ 所以 $\triangle ABE\sim\triangle FCE$（AA）' + '\n' + '哪一步有問題？')
        opts = [(r'第④步：對應頂點寫錯，應該是 $\triangle ABE\sim\triangle ECF$', True), ('第②步：∠1 和 ∠3 不相等', False), ('第④步：應該用 SAS 相似', False), ('四步都沒有問題', False)]
        exp = r'$\angle 1$ 在 $A$、$\angle 3$ 在 $E$，所以 $A$ 要對 $E$；$B$ 對 $C$；$E$ 對 $F$。正確寫法 $\triangle ABE\sim\triangle ECF$。'
    elif kind == 'circ':
        q = L.squares(5, 2.4)
        fig = L.draw(q, polys=[('ABCD', YELLOW), ('AEFG', PEACH)], segs=['DE', 'BG'])
        stem = (r'如圖（例 2）。小美證明 $\overline{DE}=\overline{BG}$：' + '\n' + r'① $\overline{AE}=\overline{AG}$　② $\overline{AD}=\overline{AB}$　③ $\overline{DE}=\overline{BG}$' + '\n'
                + r'④ 所以 $\triangle ADE\cong\triangle ABG$（SSS），故 $\overline{DE}=\overline{BG}$' + '\n' + '哪裡有問題？')
        opts = [(r'第③步：用了要證的結論 $\overline{DE}=\overline{BG}$', True), (r'第①步：$\overline{AE}$ 和 $\overline{AG}$ 不相等', False), ('第④步：應該寫 ASA', False), ('沒有問題', False)]
        exp = r'$\overline{DE}=\overline{BG}$ 是要證的結論，不能當條件。改用兩個直角：$\overline{AE}=\overline{AG}$、$\angle DAE=\angle BAG=90^\circ$、$\overline{AD}=\overline{AB}$，SAS。'
    else:
        # 第 8 次複審：b-ex2-practice 已公布正三角形版的 ∠BAE＝∠DAC＝120°，改成等腰三角形；第 9 次：頂角 50° 和 q4-2 同構形，改 40°
        q = out_equil(40)
        fig = L.draw(q, polys=[('ABC', PEACH), ('ABD', YELLOW), ('ACE', YELLOW)], segs=['BE', 'CD'], arcs=[('BAC', '40°', 22)])
        assert L.close(L.ang(q['B'], q['A'], q['E']), 100) and L.close(L.ang(q['D'], q['A'], q['C']), 100)
        stem = (r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$、$\angle BAC=40^\circ$，往外作正 $\triangle ABD$、正 $\triangle ACE$。小安寫：' + '\n'
                + r'① $\angle DAB=\angle CAE=60^\circ$　② 所以 $\angle BAE=\angle DAC=60^\circ+60^\circ=120^\circ$' + '\n'
                + r'③ $\overline{AB}=\overline{AD}$、$\overline{AE}=\overline{AC}$　④ $\triangle ABE\cong\triangle ADC$（SAS）' + '\n' + '哪一步有問題？')
        opts = [(r'第②步：$\angle BAE$ 應該是 $40^\circ+60^\circ=100^\circ$', True), ('第①步：正三角形的角不是 60°', False), ('第④步：應該用 SSS', False), ('四步都沒有問題', False)]
        exp = r'$\angle BAE$ 由 $\angle BAC$ 和 $\angle CAE$ 兩塊組成：$40^\circ+60^\circ=100^\circ$，$\angle DAC$ 也是 $100^\circ$。結論 $\triangle ABE\cong\triangle ADC$（SAS）仍然對，但角度要寫對。'
    return with_figure(statement(stem, opts, exp), fig)


SLOTS = [
    slot(1, '往外作正方形的角', [sq_angle(40), sq_angle(55), sq_angle(70)]),
    slot(2, '例 2：兩個正方形的線段長', [sq_len(7, 1), sq_len(6, 2), sq_len(5, 2)]),
    slot(3, '例 2：條件與理由', [sq_reason('crit'), sq_reason('ang'), sq_reason('side')]),
    slot(4, '隨堂：往外作正三角形的角', [eq_angle(52), eq_angle(50), eq_angle(76)]),
    slot(5, '例 3：長方形中的角', [r3_angle(28, '2'), r3_angle(37, 'EFC'), r3_angle(44, 'EFC')]),
    slot(6, '例 3：相似三角形的對應邊', [r3_len(6, 4, 6), r3_len(8, 3, 8), r3_len(9, 6, 6)]),
    slot(7, '隨堂：正三角形中的角', [eq_apq_angle(25, 'APB'), eq_apq_angle(40, 'PQC'), eq_apq_angle(18, 'PQC')]),
    slot(8, '隨堂：正三角形中的相似與長度', [eq_apq_len(9, 3), eq_apq_len(12, 4), eq_apq_len(10, 5)]),
    slot(9, '相似式的對應頂點', [sim_order('par2'), sim_order('gen2'), sim_order('ade')]),
    slot(10, '找出證明的錯誤', [find_err('alt'), find_err('circ'), find_err('eq')]),
]

if __name__ == '__main__':
    export('g9-3-1b', '3-1 證明與推理（2）全等與相似性質的應用 課後檢核', '依課本 3-1 p.136–137（例 2、例 3 與隨堂）自編換數字、換情境題；答案已核算', SLOTS)
