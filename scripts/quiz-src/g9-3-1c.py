r"""3-1(3) 判別平行四邊形與特殊三角形：課後形成性評量題庫（10 個題位 × 3 題換數字或換情境，四選一，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1c.py
範圍：這一堂的例 4（內錯角相等得平行、等高的三角形面積相等得底相等、一雙對邊平行且相等）與隨堂（四塊面積相等：兩對角線互相平分）、
例 5（正方形摺紙：1：√3：2 的直角三角形、頂角 60° 的等腰三角形是正三角形）與隨堂（BR＝2ER），以及 3-1(1)(2) 的證明書寫；
先備：八年級平行四邊形的判別性質、三角形面積、30°－60°－90° 直角三角形的邊長比、畢氏定理與最簡根式。
不用代數證明（3-1(4)(5)）。
核算：長度、角度由題目的同一組數字算出，附圖座標也由同一組數字建，再用座標量回去核對；
「哪一個條件能判別平行四邊形」的錯誤選項都附一個反例四邊形，用座標核對它符合條件卻不是平行四邊形。
"""
import importlib.util
import sys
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


# ───────── 四邊形的座標檢查 ─────────
def parallel(u1, u2, v1, v2):
    return L.close((u2[0] - u1[0]) * (v2[1] - v1[1]) - (u2[1] - u1[1]) * (v2[0] - v1[0]), 0)


def is_pgram(q):
    A, B, C, D = q
    return parallel(A, B, D, C) and parallel(A, D, B, C)


TRAP = [(1, 2), (0, 0), (4, 0), (3, 2)]  # 等腰梯形 ABCD：AD // BC、AB＝CD、對角線相等
KITE = [(0, 0), (1.5, -2), (5, 0), (1.5, 2)]  # 箏形 ABCD：AB＝AD、CB＝CD、對角線垂直、∠B＝∠D
COND = {
    'pe': ('一雙對邊平行且相等', None),
    'ab': ('一雙對邊平行、另一雙對邊相等', (TRAP, lambda A, B, C, D: parallel(A, D, B, C) and L.close(L.dist(A, B), L.dist(C, D)))),
    'deq': ('兩條對角線相等', (TRAP, lambda A, B, C, D: L.close(L.dist(A, C), L.dist(B, D)))),
    'adj': ('一組鄰邊相等', (KITE, lambda A, B, C, D: L.close(L.dist(A, B), L.dist(A, D)))),
    'bis': ('兩對角線互相平分', None),
    'perp': ('兩對角線互相垂直', (KITE, lambda A, B, C, D: L.close((C[0] - A[0]) * (D[0] - B[0]) + (C[1] - A[1]) * (D[1] - B[1]), 0))),
    'oneang': ('一雙對角相等', (KITE, lambda A, B, C, D: L.close(L.ang(A, B, C), L.ang(C, D, A)))),
    'twoang': ('兩雙對角分別相等', None),
    'onepar': ('一雙對邊平行', (TRAP, lambda A, B, C, D: parallel(A, D, B, C))),
}


def cond_q(keys):
    opts = []
    for kk in keys:
        text, ce = COND[kk]
        if ce is None:
            opts.append((text, True))
        else:
            quad, pred = ce
            assert pred(*quad) and not is_pgram(quad), f'{kk} 的反例不成立'
            opts.append((text, False))
    q = {'A': (1.2, 3.0), 'B': (0, 0), 'C': (5, 0), 'D': (6.2, 3.0)}
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
    return with_figure(statement('四邊形 $ABCD$ 符合下列哪一個條件，就「一定」是平行四邊形？', opts,
                                 '平行四邊形的判別：兩雙對邊分別相等、兩雙對角分別相等、一雙對邊平行且相等、兩對角線互相平分（課本 p.138 學習時光機）。'
                                 '其他條件都有反例：等腰梯形一雙對邊平行、另一雙相等、對角線也相等；箏形一組鄰邊相等、對角線垂直、一雙對角相等。'), fig)


# ───────── 2. 例 4：平行線間的兩個三角形 ─────────
def ex4_len(bc, ratio, word):
    ad = bc * ratio
    h = 3.0
    q = {'A': (1.0, h), 'B': (0.0, 0.0), 'C': (float(bc), 0.0)}
    q['D'] = (1.0 + float(ad), h)
    s1 = bc * h / 2
    s2 = float(ad) * h / 2
    assert L.close(s2 / s1, float(ratio))
    fig = L.draw(q, polys=[('ABC', BLUE), ('ACD', PEACH)], arcs=[('CAD', '1', 20), ('ACB', '2', 20)], sides=[('BC', str(bc)), ('AD', '?')])
    return with_figure(value(rf'如圖，四邊形 $ABCD$ 中 $\angle 1=\angle 2$，${OL("BC")}={bc}$，{word}。${OL("AD")}$ 的長是多少？',
                             ad, pick(ad, [bc, bc + 2, Rational(bc, 2), 2 * bc + 1, ad + 3]),
                             rf'$\angle 1=\angle 2$（內錯角相等），所以 ${OL("AD")}\,//\,{OL("BC")}$，兩個三角形的高都是兩平行線的距離 $h$。'
                             rf'面積比就是底的比：${OL("AD")}={latex(ad)}$。'), fig)


# ───────── 3. 等高的三角形：面積比＝底的比 ─────────
def same_h(bd, dc, known, ask):
    u = 6.0 / (bd + dc)  # 底邊畫成 6 個單位長，BD：DC 照題目的比例
    q = {'A': (2.0, 3.6), 'B': (0.0, 0.0), 'C': (6.0, 0.0), 'D': (bd * u, 0.0)}
    parts = {'ABD': bd, 'ADC': dc, 'ABC': bd + dc}
    unit = Rational(known[1], parts[known[0]])
    ans = unit * parts[ask]
    fig = L.draw(q, polys=[('ABD', BLUE), ('ADC', PEACH)], sides=[('BD', str(bd)), ('DC', str(dc))])
    name = {'ABD': r'\triangle ABD', 'ADC': r'\triangle ADC', 'ABC': r'\triangle ABC'}
    return with_figure(value(rf'如圖，$D$ 在 ${OL("BC")}$ 上，${OL("BD")}={bd}$、${OL("DC")}={dc}$，${name[known[0]]}$ 的面積是 ${known[1]}$。${name[ask]}$ 的面積是多少？',
                             ans, pick(ans, [known[1], unit * (bd + dc) + 1, ans * 2, ans + 4, Rational(known[1], 2)]),
                             rf'三個三角形的高都是 $A$ 到 ${OL("BC")}$ 的距離（同高），面積比＝底的比 ${bd}:{dc}:{bd + dc}$。所以 ${name[ask]}$ 面積 $={latex(ans)}$。'), fig)


# ───────── 4. 隨堂：四塊面積相等 ─────────
def diag_q(kind):
    # 依每一題的半對角線長建座標（AO＝CO、BO＝DO），量圖和標示一致
    ao, bo = {'sum': (3.5, 5), 'ao': (6, 4), 'od': (4, 7)}[kind]
    O = (0.0, 0.0)
    A_, B_ = L.polar(O, ao, 150), L.polar(O, bo, 205)
    q = {'A': A_, 'B': B_, 'C': (-A_[0], -A_[1]), 'D': (-B_[0], -B_[1]), 'O': O}
    assert L.close(L.dist(q['A'], O), ao) and L.close(L.dist(q['B'], O), bo)
    fig_sides = {'sum': [('AO', '3.5'), ('BO', '5')], 'ao': [('AC', '12', 0.25)], 'od': [('OD', '7'), ('AO', '4')]}[kind]
    fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'], sides=fig_sides)
    head = r'如圖，四邊形 $ABCD$ 的對角線交於 $O$，$\triangle AOB$、$\triangle BOC$、$\triangle COD$、$\triangle AOD$ 的面積都相等。'
    if kind == 'sum':
        ans, stem = Rational(7) + 10, head + r'$\overline{AO}=3.5$、$\overline{BO}=5$，$\overline{AC}+\overline{BD}$ 是多少？'
        cands, exp = [Rational(17, 2), 15, 12, 20], r'等高、等面積推得 $\overline{AO}=\overline{CO}$、$\overline{BO}=\overline{DO}$（兩對角線互相平分），$\overline{AC}=7$、$\overline{BD}=10$，和是 $17$。'
    elif kind == 'ao':
        ans, stem = 6, head + r'$\overline{AC}=12$，$\overline{AO}$ 是多少？'
        cands, exp = [12, 4, 8, 3], r'$\triangle AOD$、$\triangle COD$ 同高（$D$ 到 $\overline{AC}$），面積相等所以 $\overline{AO}=\overline{CO}$，$\overline{AO}=12\div2=6$。'
    else:
        ans, stem = 8, head + r'$\overline{AO}=4$、$\overline{OD}=7$，$\overline{AC}$ 是多少？'
        cands, exp = [4, 11, 14, 7], r'$\overline{AO}=\overline{CO}=4$（等底同高的逆推），$\overline{AC}=8$。$\overline{OD}=7$ 告訴我們 $\overline{BD}=14$，和 $\overline{AC}$ 無關。'
    return with_figure(value(stem, ans, pick(ans, cands), exp), fig)


# ───────── 5. 30°－60°－90° 的邊長 ─────────
def r30(kind):
    if kind == 'hyp':
        s, ans = 5, 10
        known, ask = ('BC', '5'), ('AB', '?')
        stem = r'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$、$\angle A=30^\circ$，$\overline{BC}=5$。斜邊 $\overline{AB}$ 是多少？'
        cands, exp = [5 * sqrt(3), Rational(5, 2), 15, 5 * sqrt(2)], r'對 $30^\circ$ 的邊是斜邊的一半：$\overline{AB}=2\times5=10$（三邊比 $1:\sqrt{3}:2$）。'
    elif kind == 'long':
        s = 6
        ans = 6 * sqrt(3)
        known, ask = ('AB', '12'), ('AC', '?')
        stem = r'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$、$\angle A=30^\circ$，斜邊 $\overline{AB}=12$。$\overline{AC}$ 是多少？'
        cands, exp = [6, 12 * sqrt(3), 4 * sqrt(3), 6 * sqrt(2)], r'$\overline{BC}:\overline{AC}:\overline{AB}=1:\sqrt{3}:2$，$\overline{BC}=6$，$\overline{AC}=6\sqrt{3}$。'
    else:
        s = 4
        ans = 4
        known, ask = ('AC', '4√3'), ('BC', '?')
        stem = r'如圖，直角 $\triangle ABC$ 中 $\angle C=90^\circ$、$\angle A=30^\circ$，$\overline{AC}=4\sqrt{3}$。$\overline{BC}$ 是多少？'
        cands, exp = [4 * sqrt(3), 8, 12, 2 * sqrt(3)], r'$\overline{BC}:\overline{AC}=1:\sqrt{3}$，$\overline{BC}=4\sqrt{3}\div\sqrt{3}=4$。'
    q = {'C': (0.0, 0.0), 'A': (s * 3 ** 0.5, 0.0), 'B': (0.0, float(s))}
    assert L.close(L.ang(q['B'], q['A'], q['C']), 30)
    fig = L.draw(q, polys=[('ABC', YELLOW)], rights=['ACB'], arcs=[('CAB', '30°', 30)], sides=[known, ask])
    return with_figure(value(stem, ans, pick(ans, cands), exp), fig)


# ───────── 6. 例 5：摺紙的 QE ─────────
def fold_fig(s, extra_segs=(), sides=(), arcs=(), rights=('BQE',)):
    q = L.fold_pts(s)
    assert L.close(L.dist(q['B'], q['E']), s) and L.close(L.ang(q['E'], q['B'], q['C']), 60)
    # 第二次摺疊的摺痕 BR 一律畫出來（虛線）：摺痕通過 B，C 才會摺到 BE＝BC 的 E
    crease = [] if 'BR' in extra_segs else ['BR']
    return q, L.draw(q, polys=[('ABCD', PEACH)], dashed=['PQ', *crease], segs=['BE', 'CE', *extra_segs], rights=list(rights), sides=list(sides), arcs=list(arcs))


def fold_qe(s):
    ans = sqrt(3) * s / 2
    q, fig = fold_fig(s, sides=[('BC', str(s), 0.25), ('QE', '?', 0.5)])
    assert L.close(L.dist(q['Q'], q['E']), float(ans))
    return with_figure(value(rf'如圖（課本例 5），把邊長 ${s}$ 的正方形 $ABCD$ 對摺出 $\overline{{PQ}}$，再沿通過 $B$ 的摺痕 $\overline{{BR}}$ 把 $C$ 摺到 $\overline{{PQ}}$ 上的 $E$（$\overline{{BE}}=\overline{{BC}}$）。$\overline{{QE}}$ 是多少？',
                             ans, pick(ans, [Rational(s, 2), s, sqrt(2) * s / 2, s * sqrt(3), s - Rational(s, 2) + 1]),
                             rf'$\overline{{BQ}}={latex(Rational(s, 2))}$、$\overline{{BE}}={s}$，直角 $\triangle EBQ$ 中 $\overline{{QE}}=\sqrt{{{s}^2-({latex(Rational(s, 2))})^2}}={latex(ans)}$；三邊比 $1:2:\sqrt{{3}}$，所以 $\angle EBQ=60^\circ$。'), fig)


# ───────── 7. 例 5：摺紙的角 ─────────
def fold_angle(ask):
    q = L.fold_pts(6)
    tri = {'ABE': ('A', 'B', 'E'), 'BRC': ('B', 'R', 'C'), 'ECD': ('E', 'C', 'D')}[ask]
    real = L.ang(q[tri[0]], q[tri[1]], q[tri[2]])
    ans = {'ABE': 30, 'BRC': 60, 'ECD': 30}[ask]
    assert L.close(real, ans)
    extra = ['BR', 'ER'] if ask == 'BRC' else []
    _, fig = fold_fig(6, extra_segs=extra, arcs=[(''.join(tri), '?', 22)], rights=('BQE',) if ask != 'BRC' else ('BQE', 'BER'))
    name = {'ABE': r'\angle ABE', 'BRC': r'\angle BRC', 'ECD': r'\angle ECD'}[ask]
    exp = {'ABE': r'例 5 證得 $\angle EBC=60^\circ$，$\angle ABE=90^\circ-60^\circ=30^\circ$。',
           'BRC': r'$\overline{BR}$ 是摺痕，平分 $\angle EBC$：$\angle CBR=30^\circ$，直角 $\triangle BRC$ 中 $\angle BRC=90^\circ-30^\circ=60^\circ$。',
           'ECD': r'$\triangle BCE$ 是正三角形，$\angle ECB=60^\circ$，$\angle ECD=90^\circ-60^\circ=30^\circ$。'}[ask]
    return with_figure(value(rf'如圖（課本例 5 的摺紙），$\triangle BCE$ 是正三角形。${name}$ 是多少度？', ans, pick(ans, [60 if ans == 30 else 30, 90 - ans + 15, 45, 120, 15]), exp), fig)


# ───────── 8. 隨堂：BR＝2ER ─────────
def fold_br(s, ask):
    q = L.fold_pts(s)
    er, br = sqrt(3) * s / 3, 2 * sqrt(3) * s / 3
    assert L.close(L.dist(q['E'], q['R']), float(er)) and L.close(L.dist(q['B'], q['R']), float(br)) and L.close(L.ang(q['B'], q['E'], q['R']), 90)
    ans = {'BR': br, 'ER': er}[ask]
    _, fig = fold_fig(s, extra_segs=['BR', 'ER'], sides=[('BC', str(s), 0.25), (ask, '?')], rights=('BER', 'BCD'))
    other = er if ask == 'BR' else br
    return with_figure(value(rf'如圖，邊長 ${s}$ 的正方形 $ABCD$ 照例 5 摺出 $E$、摺痕 $\overline{{BR}}$。${OL(ask)}$ 是多少？',
                             ans, pick(ans, [other, s * sqrt(3), Rational(s, 2), 2 * s, s * sqrt(2)]),
                             rf'$\triangle BRE$ 是 $30^\circ$、$60^\circ$、$90^\circ$ 的直角三角形，$\overline{{BE}}={s}$ 對 $60^\circ$。'
                             rf'$\overline{{ER}}:\overline{{BE}}:\overline{{BR}}=1:\sqrt{{3}}:2$，$\overline{{ER}}={latex(er)}$、$\overline{{BR}}={latex(br)}$（$\overline{{BR}}=2\overline{{ER}}$）。'), fig)


# ───────── 9. 什麼時候是正三角形 ─────────
def tri_from_angles(a1, a2, base=5.0):
    """由兩個底角畫三角形 ABC（B、C 在底邊）。"""
    B, C = (0.0, 0.0), (base, 0.0)
    A = L.meet(B, L.polar(B, 1, a1), C, L.polar(C, 1, 180 - a2))
    return {'A': A, 'B': B, 'C': C}


def equi_q(kind):
    if kind == 1:
        q = tri_from_angles(60, 60)
        opts = [('頂角是 60° 的等腰三角形', True), ('底角是 50° 的等腰三角形', False), ('兩股相等的直角三角形', False), ('三邊比 1：√3：2 的三角形', False)]
        checks = [(tri_from_angles(50, 50), False), (tri_from_angles(45, 45), False), (tri_from_angles(30, 60), False)]
    elif kind == 2:
        q = tri_from_angles(60, 60)
        opts = [('三個角都相等的三角形', True), ('有兩個角相等的三角形', False), ('有一個角是 60° 的三角形', False), ('有一個角是 30° 的直角三角形', False)]
        checks = [(tri_from_angles(70, 70), False), (tri_from_angles(60, 80), False), (tri_from_angles(30, 90), False)]
    else:
        q = tri_from_angles(60, 60)
        opts = [('有一個角是 60° 的等腰三角形', True), ('有一個角是 60° 的直角三角形', False), ('兩邊相等的三角形', False), ('兩個角都是 45° 的三角形', False)]
        checks = [(tri_from_angles(30, 90), False), (tri_from_angles(40, 40), False), (tri_from_angles(45, 45), False)]
    eq = lambda t: L.close(L.dist(t['A'], t['B']), L.dist(t['B'], t['C'])) and L.close(L.dist(t['A'], t['C']), L.dist(t['B'], t['C']))  # noqa: E731
    assert eq(q) and all(eq(t) == ok for t, ok in checks)
    fig = L.draw(q, polys=[('ABC', BLUE)])
    exp = {1: '頂角 60° 的等腰三角形：兩底角 (180°－60°)÷2＝60°，三個角都是 60°，是正三角形（例 5 的最後一步）。其他選項都有反例：底角 50°、等腰直角、30°－60°－90° 等。',
           2: '三個角都相等：內角和 180°，每個角 180°÷3＝60°；等角對等邊，三邊都相等，是正三角形。其他選項都有反例：70°、70°、40°；60°、80°、40°；30°、60°、90°。',
           3: '等腰三角形有一個角是 60°：若它是頂角，兩底角 (180°－60°)÷2＝60°；若它是底角，另一個底角也是 60°，頂角 180°－120°＝60°。三個角都是 60°，是正三角形。其他選項都有反例：30°、60°、90°；40°、40°、100°；45°、45°、90°。'}[kind]
    return with_figure(statement('下列哪一種三角形「一定」是正三角形？', opts, exp), fig)


# ───────── 10. 判別平行四邊形的錯誤 ─────────
def pg_err(kind):
    if kind == 'trap':
        A, B, C, D = TRAP
        q = {'A': A, 'B': B, 'C': C, 'D': D}
        assert parallel(A, D, B, C) and L.close(L.dist(A, B), L.dist(C, D)) and not is_pgram(TRAP)
        stem = r'小安說：「四邊形 $ABCD$ 中 $\overline{AD}\,//\,\overline{BC}$、$\overline{AB}=\overline{CD}$，所以是平行四邊形。」這個判斷對嗎？'
        opts = [('不對，等腰梯形也符合這兩個條件', True), ('對，一雙對邊平行、一雙對邊相等就夠了', False), ('對，因為兩組對邊都有條件', False), ('不對，要三組條件才可以', False)]
        exp = '等腰梯形 AD // BC、AB＝CD，卻不是平行四邊形。要「同一雙」對邊平行且相等，例如 AD // BC 且 AD＝BC。'
        fig = L.draw(q, polys=[('ABCD', PEACH)], ticks=[('AB', 1), ('CD', 1)])
    elif kind == 'area':
        A, B, C = (1.0, 3.0), (0.0, 0.0), (4.0, 0.0)
        D = (5.5, 2.5)
        s1 = abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2
        s2 = abs((C[0] - A[0]) * (D[1] - A[1]) - (D[0] - A[0]) * (C[1] - A[1])) / 2
        assert L.close(s1, s2) and not is_pgram([A, B, C, D])
        q = {'A': A, 'B': B, 'C': C, 'D': D}
        stem = r'四邊形 $ABCD$ 中，$\triangle ABC$ 的面積等於 $\triangle ACD$ 的面積（例 4 少了 $\angle 1=\angle 2$）。$ABCD$ 一定是平行四邊形嗎？'
        opts = [(r'不一定，沒有 $\overline{AD}\,//\,\overline{BC}$，兩個三角形的高不一定相等', True), ('一定是，面積相等就夠了', False), ('一定是長方形', False), ('一定是梯形', False)]
        exp = r'例 4 要先由 $\angle 1=\angle 2$ 得到 $\overline{AD}\,//\,\overline{BC}$，兩個三角形才同高，面積相等才推得 $\overline{AD}=\overline{BC}$。左圖就是面積相等、卻不是平行四邊形的例子。'
        fig = L.draw(q, polys=[('ABC', BLUE), ('ACD', PEACH)])
    else:
        A, B, C, D = TRAP
        q = {'A': A, 'B': B, 'C': C, 'D': D}
        assert L.close(L.dist(A, C), L.dist(B, D)) and not is_pgram(TRAP)
        stem = r'小華說：「四邊形 $ABCD$ 的兩條對角線 $\overline{AC}=\overline{BD}$，所以是平行四邊形。」這個判斷對嗎？'
        opts = [('不對，等腰梯形的對角線也相等', True), ('對，對角線相等就是平行四邊形', False), ('對，而且一定是正方形', False), ('不對，要對角線互相垂直才對', False)]
        exp = '對角線相等不能判別平行四邊形（等腰梯形就是反例）。對角線要「互相平分」才是平行四邊形；互相垂直也不行（箏形）。'
        fig = L.draw(q, polys=[('ABCD', PEACH)], segs=['AC', 'BD'])
    return with_figure(statement(stem, opts, exp), fig)


SLOTS = [
    slot(1, '平行四邊形的判別條件', [cond_q(['pe', 'ab', 'deq', 'adj']), cond_q(['bis', 'perp', 'deq', 'oneang']), cond_q(['twoang', 'oneang', 'onepar', 'deq'])]),
    slot(2, '例 4：平行線間的兩個三角形', [ex4_len(8, 1, r'$\triangle ACD$ 的面積等於 $\triangle ABC$ 的面積'), ex4_len(5, 2, r'$\triangle ACD$ 的面積是 $\triangle ABC$ 的 $2$ 倍'), ex4_len(6, Rational(3, 2), r'$\triangle ACD$ 和 $\triangle ABC$ 的面積比是 $3:2$')]),
    slot(3, '同一頂點的三角形面積', [same_h(1, 2, ('ABC', 24), 'ABD'), same_h(3, 3, ('ABD', 15), 'ABC'), same_h(3, 5, ('ADC', 20), 'ABD')]),
    slot(4, '隨堂：四塊面積相等的四邊形', [diag_q('sum'), diag_q('ao'), diag_q('od')]),
    slot(5, '30°－60°－90° 直角三角形的邊長', [r30('hyp'), r30('long'), r30('short')]),
    slot(6, '例 5：摺紙的長度', [fold_qe(14), fold_qe(24), fold_qe(10)]),
    slot(7, '例 5：摺紙的角', [fold_angle('ABE'), fold_angle('BRC'), fold_angle('ECD')]),
    slot(8, '隨堂：BR＝2ER', [fold_br(12, 'BR'), fold_br(9, 'ER'), fold_br(3, 'BR')]),
    slot(9, '什麼時候是正三角形', [equi_q(1), equi_q(2), equi_q(3)]),
    slot(10, '判別平行四邊形的錯誤', [pg_err('trap'), pg_err('area'), pg_err('diag')]),
]

if __name__ == '__main__':
    export('g9-3-1c', '3-1 證明與推理（3）判別平行四邊形與特殊三角形 課後檢核', '依課本 3-1 p.138–139（例 4、例 5 與隨堂、學習時光機）自編換數字、換情境題；答案已核算', SLOTS)
