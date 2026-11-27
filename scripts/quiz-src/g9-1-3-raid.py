r"""1-3 縮放與相似：魔王戰題庫（三類題目＋分析題，全部核算，幾何題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3-raid.py
掛在這一節最後一堂（1-3(4)）後面：content/raids/g9-1-3d.json。
範圍：1-3(1)～(4) 全部（縮放圖形、相似多邊形、AA／SAS／SSS 相似性質），先備：比例式、平行線截比例線段、內角和。不用 1-4。
- attack（記憶）：一步就能做完（線段縮放、角不變、正多邊形內角、由相似求角）。
- shield（理解）：判斷相似與依據、比例式的對應、反例。
- ultimate（應用）：多步驟（列比例式求邊、共用角、對頂角、長方形中的相似）。
- analysis（分析）：破盾題。找錯步驟（第一個錯誤分散在第②③④步）、判斷＋理由。
題庫＝四堂課後檢核題（依類型分配）＋新增換數字題與分析題（自編）。所有新題的數字避開課堂 IRS 已講解的組合。
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import Rational  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402

HERE = Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MODS = {f'g9-1-3{x}': load(f'g9-1-3{x}') for x in 'abcd'}
L = MODS['g9-1-3a'].L
R = Rational

FROM_LESSONS = {
    'g9-1-3a': {'attack': ['q1', 'q3', 'q5', 'q6', 'q7'], 'shield': ['q8', 'q9'], 'ultimate': ['q2', 'q4', 'q10']},
    'g9-1-3b': {'attack': ['q2', 'q4'], 'shield': ['q1', 'q7', 'q8', 'q10'], 'ultimate': ['q3', 'q5', 'q6', 'q9']},
    'g9-1-3c': {'attack': [], 'shield': ['q1', 'q2', 'q8', 'q10'], 'ultimate': ['q3', 'q4', 'q5', 'q6', 'q7', 'q9']},
    'g9-1-3d': {'attack': ['q6', 'q9'], 'shield': ['q1', 'q4', 'q5', 'q7'], 'ultimate': ['q2', 'q3', 'q8', 'q10']},
}


def new_attack():
    it = []
    for ab, r in [(7, 2), (8, R(3, 4)), (5, 4)]:
        it.append(('線段縮放後的長度', L.a_seg(ab, r)))
    for d, r in [(64, 3), (47, 2), (110, R(1, 3))]:
        it.append(('縮放後的角', L.a_angle(d, r)))
    for n, s, r in [(30, 2, 5), (36, 1, 3), (40, 2, R(1, 4))]:
        it.append(('正多邊形縮放後的內角', L.a_reg_angle(n, s, r)))
    for a, b, c in [(88, 102, 64), (72, 94, 118), (106, 82, 77)]:
        it.append(('相似四邊形的對應角', L.b_angle(a, b, c)))
    for a, b in [(57, 73), (46, 68), (104, 33)]:
        it.append(('相似三角形的對應角', L.d_angle_keep(a, b, 2)))
    for x in [(6, 8, 9, 12), (2, 3, 4, 10), (5, 6, 9, 20)]:
        it.append(('由相似比求最長邊', L.d_sss_side(*x)))
    return it


def new_shield():
    it = []
    for x in [(14, 8, 21, 12), (10, 4, 12, 5), (16, 10, 24, 15)]:
        it.append(('兩個長方形是否相似', L.b_rects(*x)))
    for a, b in [(70, 35), (30, 115), (85, 50)]:
        it.append(('找出相似的三角形', L.c_find(a, b)))
    it.append(('選用相似性質', L.d_which('aa2')))
    for x in [((3, 5, 7), [(6, 10, 14), (4, 6, 8), (3, 6, 7), (5, 7, 9)]), ((4, 7, 9), [(8, 14, 18), (5, 8, 10), (4, 8, 9), (8, 14, 16)])]:
        it.append(('三邊成比例的三角形', L.d_sss_pick(*x)))
    return it


def new_ultimate():
    it = []
    for x in [(6, 9, 14), (10, 4, 7), (8, 12, 11)]:
        it.append(('相似四邊形的對應邊', L.b_side(*x)))
    for x in [(5, 4, 6), (3, 5, 2), (6, 5, 7)]:
        it.append(('共用角＋一組等角求邊', L.c_cross(*x)))
    for x in [(3, 9, 4, 5, 3), (5, 7, 4, 11, 3), (6, 6, 4, 14, 5)]:
        it.append(('共用角＋夾邊成比例求邊', L.d_nest_bc(*x)))

    for x in [(7, 14), (9, 12), (8, 16)]:
        it.append(('長方形中的相似三角形', L.c_rect(*x)))
    for x in [(12, 6, 5), (9, 3, 4), (16, 8, 6)]:
        it.append(('對頂角＋夾邊成比例', L.d_scissors(*x)))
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


def first_wrong(good, lines):
    """第一個和正確步驟不同的行（1 起算）；用來確認正確選項說的步驟就是第一個錯誤。"""
    for i, (g, x) in enumerate(zip(good, lines), 1):
        if g != x:
            return i
    return None


def opt_truth(k, cands):
    """選項「第 j 步錯：…」的真假：j 要等於第一個錯的步驟 k，而且更正後的值（val）要等於正確值。"""
    return [(t, j == k and ok) for t, j, ok in cands]


def err_reg(k):
    """正 n 邊形縮放：錯在第 k 步（2、3、4）。"""
    n, s, r = {2: (6, 3, 2), 3: (8, 2, 3), 4: (5, 4, R(3, 2))}[k]
    side = s * r
    ang = R(180 * (n - 2), n)
    per = n * side
    good = [f'縮放後仍是正 ${n}$ 邊形', rf'邊長＝${s}\times{L.tex(r)}={L.tex(side)}$', rf'一個內角＝$180^\circ\times({n}-2)\div{n}={L.tex(ang)}^\circ$', rf'周長＝${n}\times{L.tex(side)}={L.tex(per)}$']
    lines = list(good)
    if k == 2:
        lines[1] = rf'邊長＝${s}+{L.tex(r)}={L.tex(s + r)}$'
        lines[3] = rf'周長＝${n}\times{L.tex(s + r)}={L.tex(n * (s + r))}$'
        right = rf'第②步錯：邊長要乘 ${L.tex(r)}$，是 ${L.tex(side)}$'
    elif k == 3:
        lines[2] = rf'一個內角＝$180^\circ\times({n}-2)\div{n}\times{L.tex(r)}={L.tex(ang * r)}^\circ$'
        right = rf'第③步錯：內角不變，是 ${L.tex(ang)}^\circ$'
    else:
        lines[3] = rf'周長＝${n}\times{s}={n * s}$'
        right = rf'第④步錯：周長要用新邊長，是 ${L.tex(per)}$'
    assert first_wrong(good, lines) == k
    W_ = {2: rf'第②步錯：邊長應是 ${L.tex(s * r * r)}$', 3: rf'第③步錯：內角應是 ${L.tex(R(360, n))}^\circ$', 4: rf'第④步錯：周長應是 ${L.tex(per * r)}$'}
    wr = [rf'第①步錯：縮放後變成正 ${2 * n}$ 邊形'] + [W_[j] for j in (2, 3, 4) if j != k]
    stem = rf'邊長 ${s}$ 的正 ${n}$ 邊形縮放 ${L.tex(r)}$ 倍。小明求縮放後的邊長、一個內角與周長：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    item = L.a_reg_angle(n, s, r)
    opts = [(right, True)] + [(w, False) for w in wr]


    v = analysis(stem, opts[:4], rf'縮放 ${L.tex(r)}$ 倍：邊長 ${L.tex(side)}$、內角不變 ${L.tex(ang)}^\circ$、周長 ${L.tex(per)}$。', '縮放後，邊長和角各會怎麼變？', figure=item['figure'])
    v['geo'] = item['geo']
    return v


def err_poly(k):
    """相似多邊形的比例式：錯在第 k 步。"""
    ab, ef, bc = {2: (10, 6, 15), 3: (8, 12, 10), 4: (9, 6, 15)}[k]
    fg = R(bc * ef, ab)
    good = [r'對應順序：$\overline{AB}\leftrightarrow\overline{EF}$、$\overline{BC}\leftrightarrow\overline{FG}$', r'$\overline{AB}:\overline{EF}=\overline{BC}:\overline{FG}$', rf'${ab}:{ef}={bc}:\overline{{FG}}$', rf'${ab}\overline{{FG}}={ef * bc}$，$\overline{{FG}}={L.tex(fg)}$']
    lines = list(good)
    if k == 2:
        lines[1] = r'$\overline{AB}:\overline{EF}=\overline{FG}:\overline{BC}$'
        lines[2] = rf'${ab}:{ef}=\overline{{FG}}:{bc}$'
        lines[3] = rf'${ef}\overline{{FG}}={ab * bc}$，$\overline{{FG}}={L.tex(R(ab * bc, ef))}$'
        right = rf'第②步錯：應為 $\overline{{AB}}:\overline{{EF}}=\overline{{BC}}:\overline{{FG}}$'
    elif k == 3:
        lines[2] = rf'${ab}:{bc}=\overline{{FG}}:{ef}$'
        lines[3] = rf'${bc}\overline{{FG}}={ab * ef}$，$\overline{{FG}}={L.tex(R(ab * ef, bc))}$'
        right = rf'第③步錯：代入應為 ${ab}:{ef}={bc}:\overline{{FG}}$'
    else:
        lines[3] = rf'${ab}\overline{{FG}}={ef * bc}$，$\overline{{FG}}={ef * bc}-{ab}={ef * bc - ab}$'
        right = rf'第④步錯：$\overline{{FG}}={ef * bc}\div{ab}={L.tex(fg)}$'
    assert first_wrong(good, lines) == k
    others = [r'第①步錯：應為 $\overline{AB}\leftrightarrow\overline{FG}$、$\overline{BC}\leftrightarrow\overline{EF}$', r'第②步錯：應為 $\overline{AB}:\overline{BC}=\overline{FG}:\overline{EF}$', rf'第③步錯：代入應為 ${ef}:{ab}={bc}:\overline{{FG}}$', rf'第④步錯：應為 $\overline{{FG}}={bc}\times{ab}\div{ef}={L.tex(R(ab * bc, ef))}$']
    opts = [(right, True)] + [(o, False) for o in others if not o.startswith(right[:4])][:3]
    item = L.b_side(ab, ef, bc)
    stem = rf'四邊形 $ABCD\sim$ 四邊形 $EFGH$（依對應順序），$\overline{{AB}}={ab}$、$\overline{{EF}}={ef}$、$\overline{{BC}}={bc}$。小華求 $\overline{{FG}}$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    v = analysis(stem, opts, rf'依對應順序：$\overline{{AB}}:\overline{{EF}}=\overline{{BC}}:\overline{{FG}}$，${ab}:{ef}={bc}:\overline{{FG}}$，$\overline{{FG}}={L.tex(fg)}$。', '比例式兩邊的「前項」是不是同一個圖形的邊？', figure=item['figure'])
    v['geo'] = item['geo']
    return v


def err_cross(k):
    """共用角＋一組等角（∠B＝∠AED）：錯在第 k 步。"""
    ad, ae, ec = {2: (3, 4, 5), 3: (2, 6, 4), 4: (5, 6, 4)}[k]
    ac = ae + ec
    ab = R(ae * ac, ad)
    bd = ab - ad
    good = [r'$\angle A$ 共用，$\angle B=\angle AED$', r'$\triangle ABC\sim\triangle AED$（AA）', r'$\overline{AB}:\overline{AE}=\overline{AC}:\overline{AD}$', rf'$\overline{{AB}}={L.tex(ab)}$，$\overline{{BD}}={L.tex(ab)}-{ad}={L.tex(bd)}$']
    lines = list(good)
    if k == 2:
        lines[1] = r'$\triangle ABC\sim\triangle ADE$（AA）'
        lines[2] = r'$\overline{AB}:\overline{AD}=\overline{AC}:\overline{AE}$'
        w = R(ad * ac, ae)
        lines[3] = rf'$\overline{{AB}}={L.tex(w)}$，$\overline{{BD}}={L.tex(w)}-{ad}={L.tex(w - ad)}$'
        right = r'第②步錯：應為 $\triangle ABC\sim\triangle AED$（$B$ 對 $E$）'
    elif k == 3:
        lines[2] = r'$\overline{AB}:\overline{AD}=\overline{AC}:\overline{AE}$'
        w = R(ad * ac, ae)
        lines[3] = rf'$\overline{{AB}}={L.tex(w)}$，$\overline{{BD}}={L.tex(w)}-{ad}={L.tex(w - ad)}$'
        right = r'第③步錯：應為 $\overline{AB}:\overline{AE}=\overline{AC}:\overline{AD}$'
    else:
        lines[3] = rf'$\overline{{AB}}={L.tex(ab)}$，$\overline{{BD}}={L.tex(ab)}+{ad}={L.tex(ab + ad)}$'
        right = rf'第④步錯：$\overline{{BD}}={L.tex(ab)}-{ad}={L.tex(bd)}$'
    assert first_wrong(good, lines) == k
    others = [r'第①步錯：$\angle B$ 和 $\angle AED$ 不是對應角，不能用 AA', r'第②步錯：應為 $\triangle ABC\sim\triangle DEA$（$A$ 對 $D$）', r'第③步錯：應為 $\overline{AD}:\overline{DB}=\overline{AE}:\overline{EC}$', rf'第④步錯：應為 $\overline{{BD}}=\overline{{AB}}+\overline{{AD}}$，等於 ${L.tex(ab + ad)}$']
    opts = [(right, True)] + [(o, False) for o in others if not o.startswith(right[:4])][:3]
    item = L.c_cross(ad, ae, ec)
    stem = rf'$D$、$E$ 分別在 $\overline{{AB}}$、$\overline{{AC}}$ 上，$\angle B=\angle AED$，$\overline{{AD}}={ad}$、$\overline{{AE}}={ae}$、$\overline{{EC}}={ec}$。小安求 $\overline{{BD}}$：' + '\n' + steps(lines) + '\n哪一步開始錯、應該怎麼改？'
    v = analysis(stem, opts, rf'等角 $\angle B=\angle AED$，所以 $B\leftrightarrow E$、$C\leftrightarrow D$：$\overline{{AB}}:{ae}={ac}:{ad}$，$\overline{{AB}}={L.tex(ab)}$，$\overline{{BD}}={L.tex(bd)}$。', '先標出相等的角，再依對應頂點寫相似。', figure=item['figure'])
    v['geo'] = item['geo']
    return v


PROPS = ['SAS 相似性質', 'SSS 相似性質', 'AA 相似性質']


def judge_tri(kind):
    """判斷＋理由：兩個三角形是否相似、依據（真假由條件規則與數值算出）。"""
    if kind == 'sas':
        item = L.d_sas_side(4, 7, 8, known=True)  # ∠A＝∠D＝55°，AB＝4、AC＝7、DE＝8、DF＝14
        stem = r'$\angle A=\angle D=55^\circ$，$\overline{AB}=4$、$\overline{AC}=7$、$\overline{DE}=8$、$\overline{DF}=14$。$\triangle ABC$ 和 $\triangle DEF$ 相似嗎？'
        sim, why = R(4, 8) == R(7, 14), 'SAS'
    elif kind == 'sss':
        item = L.d_sss_side(4, 6, 9, 6, known=True)  # △DEF 三邊 6、9、27/2
        stem = r'$\triangle ABC$ 三邊 $4$、$6$、$9$，$\triangle DEF$ 三邊 $6$、$9$、$\frac{27}{2}$。兩個三角形相似嗎？'
        sim, why = L._ssim((4, 6, 9), (6, 9, R(27, 2))), 'SSS'
    else:
        item = L.c_find(35, 65)  # 第 3 次複審：原 40°、65°、75° 和課後檢核 c q1-2 同一組角
        stem = r'$\triangle ABC$ 中 $\angle A=35^\circ$、$\angle B=65^\circ$；$\triangle DEF$ 中 $\angle D=35^\circ$、$\angle F=80^\circ$。兩個三角形相似嗎？'
        sim, why = sorted([35, 65, 180 - 35 - 65]) == sorted([35, 180 - 35 - 80, 80]), 'AA'
    opts = [('相似', sim), ('不相似', not sim), ('無法判斷', False)]
    opts = [o for o in opts if o[1]] + [o for o in opts if not o[1]]
    reasons = {'SAS': '夾角相等，夾這個角的兩組邊成比例', 'SSS': '三組對應邊的比都相同', 'AA': '用內角和算出第三角後，兩組角相等'}
    wrong = {'SAS': ['兩個角都是 55°，大小一樣', '兩組邊都差 4 和 7', '只要有一組角相等就相似'],
             'SSS': ['三邊都多 2、3、4.5', '兩個三角形都是鈍角三角形', '只要兩組邊成比例就相似'],
             'AA': ['兩個都有 35° 的角', '兩個三角形的邊長一樣', '只有一組角相等，不能判斷']}[why]
    reason = [(reasons[why], True)] + [(w, False) for w in wrong]
    exp = {'SAS': '$4:8=7:14$，夾 55° 的兩組邊成比例，SAS 相似。', 'SSS': r'$4:6:9=6:9:\frac{27}{2}$（都是 1.5 倍），SSS 相似。', 'AA': r'$\angle C=180^\circ-35^\circ-65^\circ=80^\circ=\angle F$，$\angle A=\angle D$，AA 相似。'}[why]
    v = analysis(stem, opts, exp, '先找出題目給了哪些「等角」、哪些「邊的比」。', reason=reason, figure=item.get('figure'))
    v['geo'] = item['geo']
    return v


def judge_poly(kind):
    """判斷＋理由：兩個多邊形是否相似。"""
    if kind == 'rect':
        item = L.b_rects(6, 4, 8, 5)
        stem = '長方形 $ABCD$ 長 6、寬 4，長方形 $EFGH$ 長 8、寬 5。兩個長方形相似嗎？'
        sim = R(4, 6) == R(5, 8)
        reason = [('長和寬的比不同，對應邊不成比例', not sim), ('四個角都是直角，所以相似', False), ('兩個長方形大小不同，所以不相似', False), ('長都比寬多，所以相似', False)]
    elif kind == 'reg':
        item = L.a_reg_side(5, 3, R(5, 3))
        stem = '兩個正五邊形，邊長分別是 3 和 5。它們相似嗎？'
        sim = True
        reason = [('對應邊成比例，對應角都是 108°', True), ('邊長不同，大小不一樣，所以不相似', False), ('只知道邊長，不能判斷角是否相等', False), ('五邊形的內角可以各不相同', False)]
    else:
        P = {'A': L.polar(L.pt(0, 0), 3, 60), 'B': L.pt(0, 0), 'C': L.pt(3, 0), 'D': L.polar(L.pt(3, 0), 3, 60), 'E': L.pt(5.2, 2), 'F': L.pt(5.2, 0), 'G': L.pt(7.2, 0), 'H': L.pt(7.2, 2)}
        w = L.W(P, fills=[('ABCD', L.YELLOW), ('EFGH', L.PEACH)])
        w.arc('B', 'C', 'A', '60°')
        w.side('B', 'C', '3')
        w.side('F', 'G', '2')
        item = L.rec({'figure': w.svg()}, P, [('len', 'B', 'C', 3), ('len', 'C', 'D', 3), ('len', 'D', 'A', 3), ('len', 'A', 'B', 3), ('ang', 'C', 'B', 'A', 60), ('len', 'E', 'F', 2), ('len', 'F', 'G', 2), ('len', 'G', 'H', 2), ('len', 'H', 'E', 2), ('ang', 'E', 'F', 'G', 90)], tag='judge_poly:rh')
        stem = '邊長 3 而且有一個 60° 角的菱形，和邊長 2 的正方形，相似嗎？'
        sim = False
        reason = [('對應邊成比例，但對應角不相等', True), ('四邊都相等，所以相似', False), ('邊長不同，所以不相似', False), ('菱形沒有直角，所以邊不成比例', False)]
    opts = [('相似', sim), ('不相似', not sim), ('無法判斷', False)]
    opts = [o for o in opts if o[1]] + [o for o in opts if not o[1]]
    reason = [r for r in reason if r[1]] + [r for r in reason if not r[1]]
    exp = {'rect': '4÷6＝2/3、5÷8＝5/8，不相同，對應邊不成比例，所以不相似。', 'reg': '正五邊形每邊都是 3：5，每個內角都是 108°，所以相似。', 'rh': '四邊都成比例，但菱形有 60° 的角，正方形是 90°，角不相等，所以不相似。'}[kind]
    v = analysis(stem, opts, exp, '多邊形相似要檢查哪兩件事？', reason=reason, figure=item.get('figure'))
    v['geo'] = item['geo']
    return v


ANALYSIS = [
    ('找錯：正多邊形的縮放', [err_reg(2), err_reg(3), err_reg(4)], True),
    ('找錯：相似多邊形的比例式', [err_poly(2), err_poly(3), err_poly(4)], True),
    ('找錯：共用角的相似三角形', [err_cross(2), err_cross(3), err_cross(4)], True),
    ('判斷＋理由：兩個三角形相似嗎', [judge_tri('sas'), judge_tri('sss'), judge_tri('aa')], True),
    ('判斷＋理由：兩個多邊形相似嗎', [judge_poly('rect'), judge_poly('reg'), judge_poly('rh')], True),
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
    NOFIG = {'選用相似性質'}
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
    out = dict(hostLesson='g9-1-3d', title='1-3 縮放與相似：魔王戰', section='1-3',
               source='九年級 1-3(1)～(4) 課後檢核題（依類型分配）＋新增換數字題與分析題（自編）；答案已核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g9-1-3d.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-3 魔王戰題庫：' + '、'.join(f'{kk} {len(v)} 題' for kk, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
