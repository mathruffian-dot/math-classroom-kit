r"""1-2 比例線段：魔王戰題庫（三類題目＋分析題，全部核算，幾何題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2-raid.py
掛在這一節最後一堂（1-2(4)）後面：content/raids/g9-1-2d.json。
範圍：1-2(1)～(4) 全部（同高三角形面積比、性質①②、判斷平行、中點連線段、三平行線截兩直線、梯形中的平行線、作比例線段），
加上先備：1-1 比例式、一元一次（與自我評量 4 的一元二次）方程式、三角形面積、平行四邊形。
三類題目：attack（一步算完）、shield（判斷：比例式寫法、平行與否、面積相等、作法）、ultimate（多步驟、列方程式、梯形）。
analysis（破盾）：找錯 5 型（第一個錯誤分散在第②③④步）＋判斷＋理由 1 型。單選真假都由座標或 SymPy 判斷（g9-1-2-lib.py 的 judged）。
題庫＝四堂課後檢核題（依類型分配）＋新增換數字題與分析題（自編）。
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, nsimplify, simplify  # noqa: E402

from quizlib import ROOT, check_item, item_json, with_figure  # noqa: E402

HERE = Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MODS = {f'g9-1-2{x}': load(f'g9-1-2{x}') for x in 'abcd'}
L = MODS['g9-1-2a'].L
R = Rational
OL = L.OL

FROM_LESSONS = {
    'g9-1-2a': {'attack': ['q1', 'q3', 'q6'], 'shield': ['q4', 'q8', 'q10'], 'ultimate': ['q2', 'q5', 'q7', 'q9']},
    'g9-1-2b': {'attack': ['q1', 'q2', 'q4'], 'shield': ['q5', 'q7', 'q8'], 'ultimate': ['q3', 'q6', 'q9', 'q10']},
    'g9-1-2c': {'attack': ['q1', 'q2', 'q4', 'q5'], 'shield': ['q7'], 'ultimate': ['q3', 'q6', 'q8', 'q9', 'q10']},
    'g9-1-2d': {'attack': ['q1', 'q3', 'q7'], 'shield': ['q8'], 'ultimate': ['q2', 'q4', 'q5', 'q6', 'q9', 'q10']},
}


# ───────── 新增：換數字題（同一組產生器，數字不同） ─────────
def new_attack():
    it = []
    for a, b, c in [(3, 9, 5), (6, 4, 9), (10, 5, 4)]:
        it.append(('平行線截比例線段：求 EC', L.a_ec(a, b, c)))
    for a, b, bc in [(1, 4, 20), (5, 3, 16), (2, 7, 27)]:
        it.append(('由 AD、DB、BC 求 DE', L.b_de(a, b, bc)))
    for bc in (18, 13, 26):
        it.append(('中點連線段：由 BC 求 DE', L.c_de(bc, 'DE')))
    for ab, bc, de in [(2, 5, 4), (6, 4, 9), (8, 6, 12)]:
        it.append(('三平行線截兩直線：求一段', L.d_ef(ab, bc, de)))
    return it


def trap_area(kind):
    """梯形 AD // BC，對角線交於 O：哪兩個三角形面積一定相等（座標面積判斷）。"""
    insts = []
    for ad, bc, h, lean in [(4, 9, 5, 0.3), (3, 10, 4, 0.6)]:
        T0 = L.trap(ad, bc, h=h, lean=lean)
        A_, B_, C_, D_ = T0['A'], T0['B'], T0['C'], T0['D']
        den = (A_.x - C_.x) * (B_.y - D_.y) - (A_.y - C_.y) * (B_.x - D_.x)
        tt = ((A_.x - B_.x) * (B_.y - D_.y) - (A_.y - B_.y) * (B_.x - D_.x)) / den
        insts.append(dict(T0, O=L.lerp(A_, C_, tt)))

    def eq(u, v):
        return all(abs(L.area(*[P0[c] for c in u]) - L.area(*[P0[c] for c in v])) < 1e-9 for P0 in insts)
    pairs = {
        1: [('ABO', 'DCO'), ('AOD', 'BOC'), ('ABO', 'AOD'), ('ABC', 'ABD')],
        2: [('ABC', 'DBC'), ('ABO', 'BOC'), ('AOD', 'DCO'), ('ABD', 'BCD')],
        3: [('ABD', 'ACD'), ('ABC', 'ACD'), ('ABO', 'AOD'), ('BOC', 'DCO')],
    }[kind]
    opts = [(rf'${L.T(u)}$ 和 ${L.T(v)}$', eq(u, v)) for u, v in pairs]
    P0 = insts[0]
    f = L.F({k: P0[k] for k in 'ABCD'}, None, poly='')
    f.f.poly([f.p[k] for k in 'ABCD'], fill=L.YELLOW)
    f.add('O', P0['O'], at=(0, -1))
    f.seg('A', 'C')
    f.seg('B', 'D')
    stem = rf'如圖，梯形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("BC")}$，對角線 ${OL("AC")}$、${OL("BD")}$ 交於 $O$。下列哪兩個三角形的面積一定相等？'
    u, v = pairs[0]
    why = {1: r'$\triangle ABC=\triangle DBC$（同底 $\overline{BC}$、等高），兩邊都減去 $\triangle OBC$，得 $\triangle ABO=\triangle DCO$。',
           2: r'同底 $\overline{BC}$，$\overline{AD}\,/\!/\,\overline{BC}$ 使 $A$、$D$ 到 $\overline{BC}$ 的距離相等。',
           3: r'同底 $\overline{AD}$，$\overline{AD}\,/\!/\,\overline{BC}$ 使 $B$、$C$ 到 $\overline{AD}$ 的距離相等。'}[kind]
    return with_figure(L.judged(stem, opts, why), f.svg())


def new_shield():
    it = []
    for a, b, c, d in [(2, 5, 4, 10), (6, 4, 8, 6), (3, 7, 6, 14)]:
        it.append(('判斷兩線段是否平行', L.b_test(a, b, c, d)))
    for k in (1, 2, 3):
        it.append(('梯形中面積相等的三角形', trap_area(k)))
    for p, q in [(2, 5), (5, 8)]:
        it.append(('作比例線段的作法', L.d_how(p, q)))
    return it


def new_ultimate():
    it = []
    for ad, bc, m, n in [(8, 14, 1, 2), (4, 16, 3, 1)]:
        it.append(('梯形中的平行線（連對角線）', L.d_trap(ad, bc, m, n)))
    for ab, bc, ad, be in [(4, 6, 3, 5), (3, 3, 6, 8)]:
        it.append(('截線上的線段（過一點作截線的平行線）', L.d_fix(ab, bc, ad, be)))
    for bc, m, n, ask in [(10, 2, 3, 'EF'), (18, 2, 3, 'AD')]:
        it.append(('過對角線交點的平行線', L.d_diag(bc, m, n, ask)))
    for de, db, bc in [(8, 3, 12), (9, 2, 15)]:
        it.append(('設 AD＝x 列方程式', L.b_ad(de, db, bc)))
    for ab, bc, ac in [(9, 14, 13), (16, 12, 10)]:
        it.append(('中點連成的小三角形周長', L.c_perim(ab, bc, ac)))
    return it


# ───────── 分析題 ─────────
def analysis(stem, options, explanation, hint, reason=None, figure=None):
    return dict(kind='analysis', stem=stem, options=options, reason=reason, explanation=explanation, hint=hint, figure=figure)


def check_analysis(v, where, geo):
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o[0] for o in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o[1]) for o in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
        lens = [len(t) for t in texts]
        assert lens[0] <= max(lens[1:]) + 6, f'{where}：正確選項明顯比錯誤選項長 {lens}'
    assert v['hint'] and v['explanation']
    if geo:
        assert v.get('figure'), f'{where}：幾何題要附圖'


def analysis_json(v):
    out = dict(stem=v['stem'], **({'figure': v['figure']} if v.get('figure') else {}), options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


def steps(lines):
    marks = '①②③④⑤'
    return '\n'.join(f'{marks[i]} {t}' for i, t in enumerate(lines))


def t(v):
    return L.tex(v)


def finder(stem, lines, k, right_text, correct, wrongs, exp, hint, fig):
    """找錯題：right_text 是「第 k 步錯」的更正；wrongs＝[(步驟, 錯誤的更正值)]（值都不能等於正解）。"""
    marks = '①②③④'
    for _, _, w in wrongs:
        assert simplify(nsimplify(w) - nsimplify(correct)) != 0, f'錯誤選項的值等於正解 {w}'
    opts = [(f'第{marks[k - 1]}步錯：{right_text}', True)] + [(f'第{marks[s - 1]}步錯：{why}，得 ${t(w)}$', False) for s, why, w in wrongs]
    return analysis(stem + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？', opts, exp, hint, figure=fig)


def others(k):
    """另外兩個「錯在第幾步」的步驟（不等於 k、不含第①步以外的重複）：讓干擾選項的步驟也分散。"""
    return [s for s in (2, 3, 4) if s != k]


def err_ec(k):
    a, b, c = {2: (3, 5, 6), 3: (4, 12, 6), 4: (6, 9, 10)}[k]
    ec = R(b * c, a)
    fig = L.a_ec(a, b, c)['figure']
    lines = [rf'${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}$', rf'${a}：{b}={c}：{OL("EC")}$', rf'${a}\times{OL("EC")}={b}\times{c}$', rf'${OL("EC")}={b * c}\div{a}={t(ec)}$']
    if k == 2:
        lines[1] = rf'${a}：{a + b}={c}：{OL("EC")}$'
        lines[2] = rf'${a}\times{OL("EC")}={a + b}\times{c}$'
        lines[3] = rf'${OL("EC")}={t(R((a + b) * c, a))}$'
        right = rf'$\overline{{DB}}={b}$ 不是 ${a + b}$，$\overline{{EC}}={t(ec)}$'
    elif k == 3:
        lines[2] = rf'${b}\times{OL("EC")}={a}\times{c}$'
        lines[3] = rf'${OL("EC")}={t(R(a * c, b))}$'
        right = rf'外項乘外項：${a}\overline{{EC}}={b * c}$，得 ${t(ec)}$'
    else:
        lines[3] = rf'${OL("EC")}={b * c}\times{a}={b * c * a}$'
        right = rf'要除以 ${a}$：$\overline{{EC}}={t(ec)}$'
    # 干擾選項：步驟編號和更正內容一致（第②步的內容是比例式、第③步是交叉相乘、第④步是最後的計算），不和學生已寫的錯法相同
    pool = {2: (r'比例式要用全長 $\overline{AB}$', R((a + b) * c, a)), 3: (rf'應為 ${b}\times\overline{{EC}}={a}\times{c}$', R(a * c, b)), 4: (rf'最後要乘：${b * c}\times{a}$', b * c * a)}
    del pool[k]
    wrongs = [(1, rf'應寫 ${OL("AD")}：{OL("AB")}={OL("AE")}：{OL("EC")}$', R(c * (a + b), a))] + [(s_, w, v) for s_, (w, v) in pool.items()]
    return finder(rf'${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("AD")}={a}$、${OL("DB")}={b}$、${OL("AE")}={c}$。小明求 ${OL("EC")}$：', lines, k, right, ec, wrongs,
                  rf'${OL("AD")}：{OL("DB")}={OL("AE")}：{OL("EC")}$，${a}\overline{{EC}}={b * c}$，$\overline{{EC}}={t(ec)}$。', '比例式的內項、外項各是哪兩個數？同一邊的線段要對同一邊。', fig)


def err_ad(k):
    d, b, c = {2: (2, 5, 4), 3: (6, 10, 9), 4: (4, 9, 7)}[k]
    xv = R(d * b, c - d)
    fig = L.b_ad(d, b, c)['figure']
    lines = [rf'設 ${OL("AD")}=x$，${OL("AD")}：{OL("AB")}={OL("DE")}：{OL("BC")}$', rf'$x：(x+{b})={d}：{c}$', rf'${c}x={d}x+{d * b}$', rf'$x={t(xv)}$']
    if k == 2:
        lines[1] = rf'$x：{b}={d}：{c}$'
        lines[2] = rf'${c}x={d * b}$'
        lines[3] = rf'$x={t(R(d * b, c))}$'
        right = rf'$\overline{{AB}}=x+{b}$，解得 $x={t(xv)}$'
    elif k == 3:
        lines[2] = rf'${c}x={d}x+{b}$'
        lines[3] = rf'$x={t(R(b, c - d))}$'
        right = rf'${d}$ 要乘進括號：${c}x={d}x+{d * b}$，$x={t(xv)}$'
    else:
        lines[3] = rf'$x={t(R(d * b, c + d))}$'
        right = rf'移項是 $({c}-{d})x={d * b}$，$x={t(xv)}$'
    pool = {2: (rf'應為 $x：{b}={d}：{c}$', R(d * b, c)), 3: (rf'應為 ${d}x={c}x+{c * b}$', R(c * b, c + d)), 4: (rf'應為 $x={d * b}\div({c}+{d})$', R(d * b, c + d))}
    del pool[k]
    wrongs = [(1, rf'應寫 ${OL("AD")}：{OL("DB")}={OL("DE")}：{OL("BC")}$', R(d * b, c))] + [(s_, w, v) for s_, (w, v) in pool.items()]
    return finder(rf'${OL("DE")}\,/\!/\,{OL("BC")}$，${OL("DE")}={d}$、${OL("DB")}={b}$、${OL("BC")}={c}$。小華求 ${OL("AD")}$：', lines, k, right, xv, wrongs,
                  rf'$x：(x+{b})={d}：{c}$，${c}x={d}x+{d * b}$，$x={t(xv)}$。', 'DE：BC 對的是 AD 和哪一段的比？AB 要怎麼用 x 表示？', fig)


def err_mid(k):
    ab, bc, ac = {2: (11, 12, 9), 3: (14, 18, 12), 4: (9, 13, 11)}[k]
    per = R(ab + bc + ac, 2)
    fig = L.c_perim(ab, bc, ac)['figure']
    lines = [rf'${OL("AD")}=\frac{{1}}{{2}}\times{ab}={t(R(ab, 2))}$', rf'${OL("AE")}=\frac{{1}}{{2}}\times{ac}={t(R(ac, 2))}$', rf'${OL("DE")}=\frac{{1}}{{2}}\times{bc}={t(R(bc, 2))}$', rf'周長＝${t(per)}$']
    if k == 2:
        lines[1] = rf'${OL("AE")}={ac}$'
        lines[3] = rf'周長＝${t(R(ab, 2) + ac + R(bc, 2))}$'
        right = rf'$\overline{{AE}}$ 是一半＝${t(R(ac, 2))}$，周長＝${t(per)}$'
    elif k == 3:
        lines[2] = rf'${OL("DE")}=2\times{bc}={2 * bc}$'
        lines[3] = rf'周長＝${t(R(ab, 2) + R(ac, 2) + 2 * bc)}$'
        right = rf'$\overline{{DE}}$ 是一半，周長＝${t(per)}$'
    else:
        lines[3] = rf'周長＝${t(R(ab, 2))}+{t(R(ac, 2))}+{bc}={t(R(ab + ac, 2) + bc)}$'
        right = rf'第三邊用 $\overline{{DE}}$，周長＝${t(per)}$'
    pool = {2: (rf'${OL("AE")}$ 不用減半', R(ab, 2) + ac + R(bc, 2)), 3: (rf'${OL("DE")}$ 應是 ${OL("BC")}$ 的 2 倍', R(ab + ac, 2) + 2 * bc), 4: (rf'第三邊要用 ${OL("BC")}$', R(ab + ac, 2) + bc)}
    del pool[k]
    wrongs = [(1, rf'應為 ${OL("AD")}={ab}$，三邊都不用減半', ab + bc + ac)] + [(s_, w, v) for s_, (w, v) in pool.items()]
    return finder(rf'$D$、$E$ 是 ${OL("AB")}$、${OL("AC")}$ 的中點，${OL("AB")}={ab}$、${OL("BC")}={bc}$、${OL("AC")}={ac}$。小晴求 ${L.T("ADE")}$ 的周長：', lines, k, right, per, wrongs,
                  rf'三邊都是原來的一半：周長＝$\frac{{1}}{{2}}({ab}+{bc}+{ac})={t(per)}$。', '中點連線段 DE 和 BC 的長度有什麼關係？', fig)


def err_trap(k):
    ad, bc, m, n = {2: (3, 15, 1, 2), 3: (4, 12, 3, 1), 4: (6, 10, 1, 3)}[k]
    ef, eg, gf = L.trap_ef(ad, bc, m, n)
    fig = L.d_trap(ad, bc, m, n)['figure']
    lines = [rf'連 ${OL("AC")}$ 交 ${OL("EF")}$ 於 $G$', rf'${OL("EG")}={bc}\times\frac{{{m}}}{{{m + n}}}={t(eg)}$', rf'${OL("GF")}={ad}\times\frac{{{n}}}{{{m + n}}}={t(gf)}$', rf'${OL("EF")}={t(ef)}$']
    if k == 2:
        eg2 = R(bc * n, m + n)
        lines[1] = rf'${OL("EG")}={bc}\times\frac{{{n}}}{{{m + n}}}={t(eg2)}$'
        lines[3] = rf'${OL("EF")}={t(eg2 + gf)}$'
        right = rf'EG 要用 ${m}：{m + n}$，EF＝${t(ef)}$'
    elif k == 3:
        gf2 = R(ad * m, m + n)
        lines[2] = rf'${OL("GF")}={ad}\times\frac{{{m}}}{{{m + n}}}={t(gf2)}$'
        lines[3] = rf'${OL("EF")}={t(eg + gf2)}$'
        right = rf'GF 要用 ${n}：{m + n}$，EF＝${t(ef)}$'
    else:
        lines[3] = rf'${OL("EF")}=\frac{{{ad}+{bc}}}{{2}}={t(R(ad + bc, 2))}$'
        right = rf'EF＝EG＋GF＝${t(ef)}$'
    pool = {2: (rf'${OL("EG")}$ 應用 ${n}：{m + n}$', R(bc * n, m + n) + gf), 3: (rf'${OL("GF")}$ 也用 ${m}：{m + n}$', eg + R(ad * m, m + n)), 4: (r'$\overline{EF}$ 應取上底、下底的平均', R(ad + bc, 2))}
    del pool[k]
    wrongs = [(1, r'要連 $\overline{BD}$，不是 $\overline{AC}$', R(bc * m + ad * m, m + n) if R(bc * m + ad * m, m + n) != ef else ef + 1)] + [(s_, w, v) for s_, (w, v) in pool.items()]
    return finder(rf'四邊形 $ABCD$ 中 ${OL("AD")}\,/\!/\,{OL("EF")}\,/\!/\,{OL("BC")}$，${OL("AE")}：{OL("EB")}={m}：{n}$，${OL("AD")}={ad}$、${OL("BC")}={bc}$。小安求 ${OL("EF")}$：', lines, k, right, ef, wrongs,
                  rf'${T_("ABC")}$ 中 $\overline{{EG}}={t(eg)}$，${T_("CAD")}$ 中 $\overline{{GF}}={t(gf)}$，$\overline{{EF}}={t(ef)}$。', '連對角線後，EG、GF 各在哪個三角形裡？各對應哪兩段的比？', fig)


def T_(s):
    return rf'\triangle {s}'


def err_cf(k):
    ab, bc, ad, be = {2: (2, 6, 3, 5), 3: (4, 4, 2, 5), 4: (3, 3, 4, 6)}[k]
    bg = be - ad
    ch = R(bg * (ab + bc), ab)
    cf = ch + ad
    fig = L.d_fix(ab, bc, ad, be)['figure']
    lines = [r'過 $A$ 作 $M_3\,/\!/\,M_2$ 交 $L_2$、$L_3$ 於 $G$、$H$', rf'${OL("BG")}={be}-{ad}={bg}$', rf'${OL("CH")}={bg}\times\frac{{{ab + bc}}}{{{ab}}}={t(ch)}$', rf'${OL("CF")}={t(ch)}+{ad}={t(cf)}$']
    if k == 2:
        lines[1] = rf'${OL("BG")}={OL("BE")}={be}$'
        lines[2] = rf'${OL("CH")}={be}\times\frac{{{ab + bc}}}{{{ab}}}={t(R(be * (ab + bc), ab))}$'
        lines[3] = rf'${OL("CF")}={t(R(be * (ab + bc), ab) + ad)}$'
        right = rf'$\overline{{BG}}={be}-{ad}={bg}$，$\overline{{CF}}={t(cf)}$'
    elif k == 3:
        ch2 = R(bg * bc, ab)
        lines[2] = rf'${OL("CH")}={bg}\times\frac{{{bc}}}{{{ab}}}={t(ch2)}$'
        lines[3] = rf'${OL("CF")}={t(ch2 + ad)}$'
        right = rf'用 $\overline{{AB}}：\overline{{AC}}$，$\overline{{CF}}={t(cf)}$'
    else:
        lines[3] = rf'${OL("CF")}={OL("CH")}={t(ch)}$'
        right = rf'還要加 $\overline{{HF}}={ad}$，$\overline{{CF}}={t(cf)}$'
    pool = {2: (rf'${OL("BG")}$ 應等於 ${OL("BE")}$', R(be * (ab + bc), ab) + ad), 3: (rf'${OL("CH")}$ 應用 ${OL("BC")}：{OL("AB")}$', R(bg * bc, ab) + ad), 4: (rf'${OL("CF")}$ 就是 ${OL("CH")}$', ch)}
    del pool[k]
    wrongs = [(1, r'不用輔助線，直接用 $\overline{AB}：\overline{AC}=\overline{BE}：\overline{CF}$', R(be * (ab + bc), ab))] + [(s_, w, v) for s_, (w, v) in pool.items()]
    return finder(rf'$L_1\,/\!/\,L_2\,/\!/\,L_3$，${OL("AB")}={ab}$、${OL("BC")}={bc}$、${OL("AD")}={ad}$、${OL("BE")}={be}$。小妍求 ${OL("CF")}$：', lines, k, right, cf, wrongs,
                  rf'$\overline{{BG}}={bg}$，$\overline{{AB}}：\overline{{AC}}=\overline{{BG}}：\overline{{CH}}$，$\overline{{CH}}={t(ch)}$，$\overline{{CF}}={t(cf)}$。', 'AD、BE、CF 在平行線上，不在截線上；作輔助線後它們變成什麼？', fig)


def judge_reason(case):
    ad, db, ae, ec = {1: (3, 5, 6, 10), 2: (4, 6, 5, 8), 3: (6, 2, 9, 3)}[case]
    par = R(ad, db) == R(ae, ec)
    item = L.b_test(ad, db, ae, ec)
    stem = rf'${OL("AD")}={ad}$、${OL("DB")}={db}$、${OL("AE")}={ae}$、${OL("EC")}={ec}$。${OL("DE")}$ 和 ${OL("BC")}$ 平行嗎？'
    opts = [('平行', par), ('不平行', not par), ('無法判斷', False)]
    opts = [o for o in opts if o[1]] + [o for o in opts if not o[1]]
    reason = [
        (rf'${OL("AD")}：{OL("DB")}$ 和 ${OL("AE")}：{OL("EC")}$ ' + ('相等' if par else '不相等'), True),
        (rf'${OL("AD")}+{OL("DB")}$ 和 ${OL("AE")}+{OL("EC")}$ ' + ('不相等' if ad + db != ae + ec else '相等'), False),
        (r'沒有給 $\overline{DE}$、$\overline{BC}$ 的長，不能比', False),
        (rf'${OL("AD")}$ 比 ${OL("AE")}$ ' + ('短' if ad < ae else '長'), False),
    ]
    exp = rf'${OL("AD")}：{OL("DB")}={L.ratio_txt(ad, db)}$，${OL("AE")}：{OL("EC")}={L.ratio_txt(ae, ec)}$，' + ('相等，由截比例線段判斷平行。' if par else '不相等，所以不平行。')
    return analysis(stem, opts, exp, '判斷平行要比哪兩個比？', reason=reason, figure=item['figure'])


ANALYSIS = [
    ('找錯：性質①求 EC', [err_ec(2), err_ec(3), err_ec(4)], True),
    ('找錯：性質②列方程式', [err_ad(2), err_ad(3), err_ad(4)], True),
    ('找錯：中點連成的三角形周長', [err_mid(2), err_mid(3), err_mid(4)], True),
    ('找錯：梯形中的平行線', [err_trap(2), err_trap(3), err_trap(4)], True),
    ('找錯：截線上的線段', [err_cf(2), err_cf(3), err_cf(4)], True),
    ('判斷＋理由：是否平行', [judge_reason(1), judge_reason(2), judge_reason(3)], True),
]


def main():
    pools = {'attack': [], 'shield': [], 'ultimate': [], 'analysis': []}
    used = {}
    for lesson, kinds in FROM_LESSONS.items():
        slots = {s['id']: s for s in MODS[lesson].SLOTS}
        for kind, ids in kinds.items():
            for sid in ids:
                assert (lesson, sid) not in used, f'{lesson}-{sid} 分配到兩類'
                used[(lesson, sid)] = kind
                s = slots[sid]
                for kk, v in enumerate(s['variants'], 1):
                    where = f'{lesson}-{sid}-{kk}'
                    check_item(v, where)
                    pools[kind].append(dict(id=where, topic=s['topic'], **item_json(v)))
        assert len(kinds['attack'] + kinds['shield'] + kinds['ultimate']) == len(slots) == 10, f'{lesson}：每個題位都要分配'
    for lesson in FROM_LESSONS:
        bank = json.loads((ROOT / 'content/quizzes' / f'{lesson}.json').read_text(encoding='utf8'))
        for s in bank['slots']:
            for kk, v in enumerate(s['variants'], 1):
                mine = next((x for pl in pools.values() for x in pl if x['id'] == f"{lesson}-{s['id']}-{kk}"), None)
                assert mine, f"{lesson}-{s['id']}-{kk} 沒有放進魔王戰"
                assert {key: mine[key] for key in v} == v, f"{lesson}-{s['id']}-{kk} 和 content/quizzes 的題目不一樣（先重跑課後檢核產生器）"
    NEW = {'attack': new_attack(), 'shield': new_shield(), 'ultimate': new_ultimate()}
    for kind, items in NEW.items():
        for i, (topic, v) in enumerate(items, 1):
            where = f'new-{kind}-{topic}-{i}'
            check_item(v, where)
            assert v.get('figure'), f'{where}：幾何題要附圖'
            pools[kind].append(dict(id=where, topic=topic, **item_json(v)))
    for topic, items, geo in ANALYSIS:
        firsts = []
        for kk, v in enumerate(items, 1):
            where = f'new-analysis-{topic}-{kk}'
            check_analysis(v, where, geo)
            firsts.append(v['options'][0][0][:3])
            pools['analysis'].append(dict(id=where, topic=topic, **analysis_json(v)))
        if topic.startswith('找錯'):
            assert len(set(firsts)) == 3, f'{topic}：第一個錯誤步驟要分散 {firsts}'
    ids = [x['id'] for pl in pools.values() for x in pl]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    keys = [(x['stem'], tuple(x['options'])) for pl in pools.values() for x in pl]
    dup = {kk for kk in keys if keys.count(kk) > 1}
    assert not dup, f'重複的題目：{list(dup)[:3]}'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    out = dict(hostLesson='g9-1-2d', title='1-2 比例線段：魔王戰', section='1-2',
               source='九年級 1-2(1)～(4) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；答案已核算、單選真假由座標判斷',
               pools=pools)
    path = ROOT / 'content/raids' / 'g9-1-2d.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-2 魔王戰題庫：' + '、'.join(f'{kk} {len(v)} 題' for kk, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
