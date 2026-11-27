r"""3-2 三角形的外心、內心與重心：魔王戰題庫（三類題目＋分析題，全部核算，幾何題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2-raid.py
掛在這一節最後一堂（3-2(6)）後面：content/raids/g9-3-2f.json。
範圍：3-2(1)～(6) 全部（外心、內心、重心的意義、位置與性質；∠BOC、∠BIC；外接圓、內切圓半徑；面積比、½rs；
重心 2：1、面積三等分與六等分；直角三角形斜邊中點同時是外心），加上先備：圓心角與圓周角、畢氏定理、平行四邊形、相似。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能做完（由 ∠A 求 ∠BOC、內心到三邊的距離、AG＝⅔AD、面積三等分…）。
- shield（理解）：判斷位置與等距的對象、外心內心比較、∠A 的兩種情況、到三條線或三個點等距的位置。
- ultimate（應用）：多步驟（等腰三角形的外接圓半徑、內切圓半徑、平行四邊形中的重心、素養題）。
- analysis（分析）：破盾題。找錯步驟（第一個錯誤分散在不同步）、判斷＋理由。
題庫＝六堂課後檢核題（依類型分配）＋新增換數字題與分析題（自編）。
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational, sqrt  # noqa: E402

from quizlib import ROOT, check_item, item_json, statement, value, with_figure  # noqa: E402

HERE = Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MODS = {f'g9-3-2{x}': load(f'g9-3-2{x}') for x in 'abcdef'}
L = MODS['g9-3-2a'].L
R = Rational

FROM_LESSONS = {
    'g9-3-2a': {'attack': ['q4', 'q5', 'q6', 'q10'], 'shield': ['q1', 'q3'], 'ultimate': ['q2', 'q7', 'q8', 'q9']},
    'g9-3-2b': {'attack': ['q1', 'q2', 'q4', 'q9'], 'shield': ['q3', 'q10'], 'ultimate': ['q5', 'q6', 'q7', 'q8']},
    'g9-3-2c': {'attack': ['q2', 'q4', 'q5'], 'shield': ['q1', 'q3', 'q8'], 'ultimate': ['q6', 'q7', 'q9', 'q10']},
    'g9-3-2d': {'attack': ['q3', 'q4', 'q5', 'q7'], 'shield': ['q1'], 'ultimate': ['q2', 'q6', 'q8', 'q9', 'q10']},
    'g9-3-2e': {'attack': ['q1', 'q2', 'q3'], 'shield': ['q5', 'q10'], 'ultimate': ['q4', 'q6', 'q7', 'q8', 'q9']},
    'g9-3-2f': {'attack': ['q1', 'q2', 'q3'], 'shield': ['q8'], 'ultimate': ['q4', 'q5', 'q6', 'q7', 'q9', 'q10']},
}


# ───────── 新增：換數字題（同一組產生器，數字不同） ─────────
def new_attack():
    it = []
    for a, b in [(62, 56), (78, 46), (44, 72)]:
        it.append(('銳角三角形：由 ∠A 求 ∠BOC', L.a_boc(a, b)))
    for a, b in [(66, 52), (84, 40), (42, 74)]:
        it.append(('由 ∠A 求 ∠BIC', L.c_bic(a, b)))
    for n in (36, 33, 18):
        it.append(('由中線求頂點到重心', L.e_ag('ag', n)))
    for S in (72, 63, 24):
        it.append(('重心分成的三塊', L.f_third(S, 'BCG')))
    for c in (40, 58, 20):
        it.append(('直角三角形的外心到直角頂點', L.b_median_right(c)))
    return it


def judge(stem, opts, exp):
    return statement(stem, opts, exp)


def new_shield():
    it = []
    for ang in [(40, 60, 80), (110, 30, 40), (90, 52, 38), (130, 20, 30)]:
        it.append(('外心的位置', L.a_pos(ang)))
    for m in (100, 70, 140):
        it.append(('只知道 ∠BOC 時的 ∠BAC', L.b_two(m)))
    it.append(('三個「心」的性質', judge('下列哪一個敘述正確？', [('重心把每一條中線分成 2：1', True), ('內心把每一條角平分線分成 2：1', False), ('外心到三邊等距離', False), ('重心到三頂點等距離', False)],
                                     '重心：頂點到重心是重心到對邊中點的 2 倍。外心到三頂點等距；內心到三邊等距；重心一般不到三頂點等距。')))
    it.append(('三個「心」的性質', judge('下列哪一個「心」可能落在三角形的一邊上？', [('外心', True), ('內心', False), ('重心', False), ('三個都不可能', False)],
                                     '直角三角形的外心在斜邊中點（在邊上）；內心、重心一定在內部。')))
    it.append(('三個「心」的性質', judge('正三角形的外心、內心、重心有什麼關係？', [('三個是同一點', True), ('三個都不同', False), ('只有外心和內心重合', False), ('只有內心和重心重合', False)],
                                     '正三角形的中垂線、角平分線、中線是同一組線，三心重合（課本 p.172 素養題 Q2）。')))
    it.append(('三個「心」的性質', judge('「若 G 是 △ABC 的重心，則 AG＝BG＝CG」這個說法對嗎？', [('不一定，正三角形時才相等', True), ('對，重心到三頂點等距', False), ('對，因為 AG：GD＝2：1', False), ('一定不相等', False)],
                                     '課本 p.168 自我檢核 5：只有正三角形時才相等；到三頂點等距的是外心。')))
    it.append(('三個「心」的性質', judge('「三角形的內心到其三頂點等距離」這個說法對嗎？', [('錯，內心到三邊等距離', True), ('對，內心是內切圓的圓心', False), ('對，只有直角三角形例外', False), ('錯，內心到三邊中點等距離', False)],
                                     '課本 p.168 自我檢核 3：內心到三邊等距；到三頂點等距的是外心。')))
    it.append(('內心分成的三塊面積比', L.d_ratio(10, 8, 6)))
    it.append(('內心分成的三塊面積比', L.d_ratio(13, 12, 5)))
    return it


def cards(q):
    """課本 p.172 素養題（心臟病牌堆）。"""
    if q == 1:
        stem = r'三人玩撲克牌，分別在 $A$、$B$、$C$，$\overline{AB}=30$ 公分、$\overline{BC}=40$ 公分，$\overline{AB}\perp\overline{BC}$。牌堆要放在到三人距離都相等的地方，牌堆到每個人的距離是幾公分？'
        T0 = {'A': L.pt(0, 30), 'B': L.pt(0, 0), 'C': L.pt(40, 0)}
        f = L.F(T0, L.PEACH)
        f.right('B', 'A', 'C')
        f.side('A', 'B', '30')
        f.side('B', 'C', '40')
        L.rec(f.p, [('ang', 'A', 'B', 'C', 90), ('len', 'A', 'B', 30), ('len', 'B', 'C', 40)], ('R',), 25)
        return with_figure(value(stem, 25, L.pick(25, [50, 35, 20, R(70, 3)], lambda v: L.N(v, '公分')),
                                 r'到三人等距的點是外心。$\overline{AC}=\sqrt{30^2+40^2}=50$，直角三角形外心在斜邊中點，距離＝$25$ 公分（課本 p.172 素養題 Q1）。'), f.svg())
    s = {2: 30, 3: 24, 4: 18}[q]
    T0 = {'A': L.pt(s / 2, s * 3 ** 0.5 / 2), 'B': L.pt(0, 0), 'C': L.pt(s, 0)}
    f = L.F(T0, L.PEACH)
    f.side('B', 'C', str(s))
    ans = s * sqrt(3) / 3
    L.rec(f.p, [('len', 'A', 'B', s), ('len', 'B', 'C', s), ('len', 'C', 'A', s)], ('R',), ans)
    stem = rf'三人兩兩相距 ${s}$ 公分（站成正三角形 $ABC$）。牌堆要放在到三人距離都相等的地方，牌堆到每個人的距離是幾公分？'
    item = with_figure(value(stem, ans, L.pick(ans, [s * sqrt(3) / 2, R(s, 2), s * sqrt(3) / 6, R(s, 3)], lambda v: L.N(v, '公分')),
                             rf'正三角形的外心也是重心：高＝$\frac{{\sqrt{{3}}}}{{2}}\times{s}$，距離＝高的 $\frac{{2}}{{3}}$＝${L.tex(ans)}$ 公分（課本 p.172 素養題 Q2）。'), f.svg())
    item['options'] = [(o[0], o[1], True) for o in item['options']]
    return item


def new_ultimate():
    it = []
    for leg, base in [(26, 20), (10, 16), (41, 18)]:
        it.append(('等腰三角形的外接圓半徑', L.b_isoR(leg, base)))
    for leg, base in [(10, 16), (25, 48), (15, 18)]:
        it.append(('等腰三角形的內切圓半徑', L.d_iso(leg, base)))
    for AB, AC in [(12, 16), (8, 15), (20, 21)]:
        it.append(('角平分線分成的兩塊面積比', L.d_bis(AB, AC)))
    for q in (1, 2, 3, 4):
        it.append(('素養題：牌堆的位置', cards(q)))
    for og in (5, 6, 9):
        it.append(('平行四邊形中的重心（長度）', L.f_pg_len(og)))
    for a, b, c in [(13, 14, 15), (17, 10, 9)]:
        it.append(('由面積與周長求內切圓半徑', L.d_r(a, b, c)))
    for A, b in [(64, 52), (74, 48)]:
        it.append(('同一個三角形的 ∠BOC 與 ∠BIC', L.c_diff(A, b)))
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


def err_boc(k):
    """外心：∠BOC 的找錯，錯在第 k 步（2、3、4）。"""
    A = {2: 52, 3: 58, 4: 46}[k]
    fig = L.a_boc(A, 64)['figure']
    good = [r'$O$ 是外心，以 $O$ 為圓心作外接圓', rf'$\angle BOC={L.ARC("BC")}$（圓心角）', rf'$\angle A=\frac{{1}}{{2}}{L.ARC("BC")}$（圓周角）', rf'$\angle BOC=2\angle A={2 * A}^\circ$']
    lines = list(good)
    if k == 2:
        lines[1] = rf'$\angle BOC=\frac{{1}}{{2}}{L.ARC("BC")}$（圓心角）'
        lines[3] = rf'$\angle BOC=\angle A={A}^\circ$'
        right = rf'第②步錯：圓心角等於所對弧的度數，$\angle BOC={2 * A}^\circ$'
    elif k == 3:
        lines[2] = rf'$\angle A=2{L.ARC("BC")}$（圓周角）'
        lines[3] = rf'$\angle BOC=\frac{{1}}{{2}}\angle A={R(A, 2)}^\circ$'
        right = rf'第③步錯：圓周角是弧的一半，$\angle BOC={2 * A}^\circ$'
    else:
        lines[3] = rf'$\angle BOC=180^\circ-\angle A={180 - A}^\circ$'
        right = rf'第④步錯：由②③得 $\angle BOC=2\angle A={2 * A}^\circ$'
    wrongs = [rf'第①步錯：外心不能當圓心，$\angle BOC={180 - A}^\circ$', rf'第{"②③④"[(k - 1) % 3]}步錯：應改成 $\angle BOC={180 - 2 * A}^\circ$', rf'第{"②③④"[k % 3]}步錯：應改成 $\angle BOC={90 + R(A, 2)}^\circ$']
    stem = rf'$O$ 是銳角 $\triangle ABC$ 的外心，$\angle A={A}^\circ$。小明求 $\angle BOC$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    return analysis(stem, [(right, True)] + [(w, False) for w in wrongs], rf'圓心角＝所對弧的度數、圓周角＝所對弧的一半，所以 $\angle BOC=2\angle A={2 * A}^\circ$。', '圓心角和圓周角各等於所對的弧的多少？', figure=fig)


def err_obtuse(k):
    A = {2: 116, 3: 124, 4: 108}[k]
    fig = L.obtuse_arc_fig(A, 34 if A < 120 else 30)
    lines = [r'作外接圓，$\angle BAC$ 對不含 $A$ 的優弧 $BDC$', rf'優弧 $BDC=2\times{A}^\circ={2 * A}^\circ$', rf'$\angle BOC$ 對劣弧 $BAC$', rf'$\angle BOC=360^\circ-{2 * A}^\circ={360 - 2 * A}^\circ$']
    if k == 2:
        lines[1] = rf'優弧 $BDC=\frac{{1}}{{2}}\times{A}^\circ={R(A, 2)}^\circ$'
        lines[3] = rf'$\angle BOC=360^\circ-{R(A, 2)}^\circ={360 - R(A, 2)}^\circ$'
        right = rf'第②步錯：優弧＝$2\times{A}^\circ$，$\angle BOC={360 - 2 * A}^\circ$'
    elif k == 3:
        lines[2] = rf'$\angle BOC$ 也對優弧 $BDC$'
        lines[3] = rf'$\angle BOC={2 * A}^\circ$'
        right = rf'第③步錯：$\angle BOC$ 對劣弧，等於 ${360 - 2 * A}^\circ$'
    else:
        lines[3] = rf'$\angle BOC=180^\circ-{2 * A - 180}^\circ={360 - 2 * A}^\circ$ 再乘 2'
        lines[3] = rf'$\angle BOC=360^\circ-{A}^\circ={360 - A}^\circ$'
        right = rf'第④步錯：要減掉優弧，$\angle BOC={360 - 2 * A}^\circ$'
    wrongs = [rf'第①步錯：$\angle BAC$ 對劣弧，$\angle BOC={2 * A}^\circ$', rf'第{"②③④"[(k - 1) % 3]}步錯：應改成 $\angle BOC={180 - A}^\circ$', rf'第{"②③④"[k % 3]}步錯：應改成 $\angle BOC={A}^\circ$']
    stem = rf'$O$ 是鈍角 $\triangle ABC$ 的外心，$\angle BAC={A}^\circ$。小華求 $\angle BOC$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    return analysis(stem, [(right, True)] + [(w, False) for w in wrongs], rf'鈍角的 $\angle BAC$ 對優弧（${2 * A}^\circ$），$\angle BOC$ 對劣弧＝$360^\circ-{2 * A}^\circ={360 - 2 * A}^\circ$。', r'$\angle BAC$ 和 $\angle BOC$ 各對的是哪一段弧？', figure=fig)


def err_bic(k):
    A = {2: 64, 3: 72, 4: 56}[k]
    fig = L.c_bic(A, 58)['figure']
    half = R(180 - A, 2)
    lines = [rf'$\angle ABC+\angle ACB=180^\circ-{A}^\circ={180 - A}^\circ$', rf'$\angle IBC+\angle ICB=\frac{{1}}{{2}}\times{180 - A}^\circ={half}^\circ$', rf'$\triangle IBC$ 內角和 $180^\circ$', rf'$\angle BIC=180^\circ-{half}^\circ={180 - half}^\circ$']
    if k == 2:
        lines[1] = rf'$\angle IBC+\angle ICB=2\times{180 - A}^\circ$'
        lines[3] = r'$\angle BIC$ 算不出來（是負的）'
        right = rf'第②步錯：角平分線取一半，$\angle BIC={180 - half}^\circ$'
    elif k == 3:
        lines[2] = r'$\angle BIC=\angle IBC+\angle ICB$（外角）'
        lines[3] = rf'$\angle BIC={half}^\circ$'
        right = rf'第③步錯：用內角和，$\angle BIC={180 - half}^\circ$'
    else:
        lines[3] = rf'$\angle BIC=2\angle A={2 * A}^\circ$'
        right = rf'第④步錯：應為 $180^\circ-{half}^\circ={180 - half}^\circ$'
    wrongs = [rf'第①步錯：應改成 $\angle ABC+\angle ACB={A}^\circ$', rf'第{"②③④"[(k - 1) % 3]}步錯：應改成 $\angle BIC={2 * A}^\circ$', rf'第{"②③④"[k % 3]}步錯：應改成 $\angle BIC={180 - A}^\circ$']
    stem = rf'$I$ 是 $\triangle ABC$ 的內心，$\angle A={A}^\circ$。小安求 $\angle BIC$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    return analysis(stem, [(right, True)] + [(w, False) for w in wrongs], rf'$\angle IBC+\angle ICB=\frac{{1}}{{2}}(180^\circ-{A}^\circ)={half}^\circ$，$\angle BIC=180^\circ-{half}^\circ={180 - half}^\circ$。', 'BI、CI 是角平分線；最後用哪個三角形的內角和？', figure=fig)


def err_r(k):
    a, b = {2: (9, 12), 3: (8, 15), 4: (20, 21)}[k]
    c = int(sqrt(a * a + b * b))
    r = R(a + b - c, 2)
    fig = L.d_right_r(a, b)['figure']
    lines = [rf'斜邊＝$\sqrt{{{a}^2+{b}^2}}={c}$', r'切線段等長：兩股和＝斜邊＋$2r$', rf'${a}+{b}={c}+2r$', rf'$r={r}$']
    if k == 2:
        lines[1] = r'切線段等長：兩股和＝斜邊＋$r$'
        lines[2] = rf'${a}+{b}={c}+r$'
        lines[3] = rf'$r={a + b - c}$'
        right = rf'第②步錯：C 角落有兩段 $r$，所以 $r={r}$'
    elif k == 3:
        lines[2] = rf'${a}+{b}+{c}=2r$'
        lines[3] = rf'$r={R(a + b + c, 2)}$'
        right = rf'第③步錯：應為 ${a}+{b}={c}+2r$，$r={r}$'
    else:
        lines[3] = rf'$r={a + b - c}$'
        right = rf'第④步錯：$2r={a + b - c}$，所以 $r={r}$'
    wrongs = [rf'第①步錯：斜邊應為 ${a + b}$，$r={R(a + b, 4)}$', rf'第{"②③④"[(k - 1) % 3]}步錯：應改成 $r={R(c, 2)}$', rf'第{"②③④"[k % 3]}步錯：應改成 $r={R(a * b, 2 * (a + b + c))}$']
    stem = rf'直角三角形兩股 ${a}$、${b}$，小傑求內切圓半徑 $r$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    assert R(a * b, 2 * (a + b + c)) != r and R(c, 2) != r
    return analysis(stem, [(right, True)] + [(w, False) for w in wrongs], rf'兩股和＝斜邊＋$2r$：$2r={a}+{b}-{c}={a + b - c}$，$r={r}$（也可用面積＝$\frac{{1}}{{2}}rs$ 驗算）。', '直角頂點的角落是邊長 $r$ 的正方形，兩股各多出幾段 $r$？', figure=fig)


def err_g(k):
    S = {2: 60, 3: 48, 4: 72}[k]
    fig = L.f_six(R(S, 6), 'AGE')['figure']
    six = R(S, 6)
    lines = [r'$G$ 是重心', r'$\triangle AGC=\frac{1}{3}\triangle ABC$（三等分）', r'$\overline{AE}=\overline{EC}$，$\triangle AGE=\frac{1}{2}\triangle AGC$', rf'$\triangle AGE=\frac{{1}}{{6}}\times{S}={six}$']
    if k == 2:
        lines[1] = r'$\triangle AGC=\frac{1}{2}\triangle ABC$'
        lines[3] = rf'$\triangle AGE=\frac{{1}}{{4}}\times{S}={R(S, 4)}$'
        right = rf'第②步錯：重心連頂點是三等分，$\triangle AGE={six}$'
    elif k == 3:
        lines[2] = r'$\triangle AGE=\triangle AGC$'
        lines[3] = rf'$\triangle AGE=\frac{{1}}{{3}}\times{S}={R(S, 3)}$'
        right = rf'第③步錯：$E$ 是中點，要再取一半，得 ${six}$'
    else:
        lines[3] = rf'$\triangle AGE=\frac{{1}}{{5}}\times{S}={R(S, 5)}$'
        right = rf'第④步錯：應為 $\frac{{1}}{{6}}\times{S}={six}$'
    wrongs = [rf'第①步錯：$G$ 是內心，$\triangle AGE={R(S, 4)}$', rf'第{"②③④"[(k - 1) % 3]}步錯：應改成 $\triangle AGE={R(S, 3)}$', rf'第{"②③④"[k % 3]}步錯：應改成 $\triangle AGE={R(S, 12)}$']
    stem = rf'$G$ 是 $\triangle ABC$ 的重心，$\triangle ABC$ 面積 ${S}$，$E$ 是 $\overline{{AC}}$ 的中點。小晴求 $\triangle AGE$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    return analysis(stem, [(right, True)] + [(w, False) for w in wrongs], rf'三等分再取一半：$\triangle AGE=\frac{{1}}{{6}}\times{S}={six}$（三中線把面積六等分）。', '重心連三頂點分成幾塊？中點再把一塊分成幾份？', figure=fig)


def judge_reason(kind):
    if kind == 'obt-in':
        stem = r'$\triangle ABC$ 中 $\angle A=120^\circ$。它的內心在三角形的哪裡？'
        opts = [('內部', True), ('外部', False), ('邊上', False)]
        reason = [('角平分線都在三角形裡面，交點也在裡面', True), ('鈍角三角形的「心」都在外部', False), ('內心到三頂點等距，所以在最長邊上', False), ('內心是中垂線的交點', False)]
        exp = '內心是三內角平分線的交點，角平分線都在三角形內部，內心一定在內部；在外部的是鈍角三角形的外心。'
        hint = '內心是哪三條線的交點？這些線會跑出三角形嗎？'
        T0 = L.tri_angles(120, 30)
        f = L.F(T0, L.YELLOW)
        f.arc('A', 'B', 'C', '120°', r=18)
    elif kind == 'right-o':
        stem = r'直角 $\triangle ABC$ 中 $\angle C=90^\circ$。它的外心在哪裡？'
        opts = [('斜邊的中點', True), ('三角形內部', False), ('三角形外部', False)]
        reason = [('斜邊所對的圓周角是直角，斜邊是外接圓的直徑', True), ('直角三角形的斜邊最長，外心要離它最遠', False), ('外心到三邊等距，所以一定落在斜邊上', False), ('外心一定在三角形內部，只是靠近斜邊', False)]
        exp = '直角所對的弦是直徑，外接圓的圓心在斜邊的中點；外心到三頂點等距。'
        hint = '直角是圓周角時，它對的弦是什麼？'
        T0 = L._right(6, 8)
        f = L.F(T0, L.PEACH)
        f.right('C', 'A', 'B')
    else:
        stem = r'$G$ 是 $\triangle ABC$ 的重心，$I$ 是內心。$\triangle GBC$ 的面積一定是 $\triangle ABC$ 的 $\frac{1}{3}$ 嗎？'
        opts = [('一定是', True), ('不一定', False), ('一定不是', False)]
        reason = [('$G$ 到底邊的距離是 $A$ 到底邊的 $\\frac{1}{3}$', True), ('是 $\\triangle IBC$ 才一定占 $\\frac{1}{3}$', False), ('要看 $\\overline{BC}$ 是不是三角形的最長邊', False), ('重心到三邊等距，三塊的高都一樣', False)]
        exp = r'$\overline{GD}=\frac{1}{3}\overline{AD}$，同底 $\overline{BC}$、高是 $\frac{1}{3}$，面積是 $\frac{1}{3}$。內心分成的三塊面積比是三邊的比，不一定相等。'
        hint = '同底的兩個三角形，面積比等於什麼的比？'
        T0 = dict(L.BASE_T)
        f, TT, G = L._cen(T0, meds='AD')
        f.seg('G', 'B')
        f.seg('G', 'C')
    return analysis(stem, opts, exp, hint, reason=reason, figure=f.svg())


ANALYSIS = [
    ('找錯：外心與 ∠BOC', [err_boc(2), err_boc(3), err_boc(4)], True),
    ('找錯：鈍角三角形的 ∠BOC', [err_obtuse(2), err_obtuse(3), err_obtuse(4)], True),
    ('找錯：內心與 ∠BIC', [err_bic(2), err_bic(3), err_bic(4)], True),
    ('找錯：直角三角形的內切圓半徑', [err_r(2), err_r(3), err_r(4)], True),
    ('找錯：重心與面積', [err_g(2), err_g(3), err_g(4)], True),
    ('判斷＋理由：三個「心」的位置', [judge_reason('obt-in'), judge_reason('right-o'), judge_reason('g-area')], True),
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
    NOFIG = {'三個「心」的性質', '到三條線或三個點等距的位置'}
    NEW = {'attack': new_attack(), 'shield': new_shield(), 'ultimate': new_ultimate()}
    for kind, items in NEW.items():
        for i, (topic, v) in enumerate(items, 1):
            where = f'new-{kind}-{topic}-{i}'
            check_item(v, where)
            if topic not in NOFIG:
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
    out = dict(hostLesson='g9-3-2f', title='3-2 三角形的外心、內心與重心：魔王戰', section='3-2',
               source='九年級 3-2(1)～(6) 課後檢核題（依類型分配）＋新增換數字題、課本 p.172 素養題與分析題（自編）；答案已核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g9-3-2f.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 3-2 魔王戰題庫：' + '、'.join(f'{kk} {len(v)} 題' for kk, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
