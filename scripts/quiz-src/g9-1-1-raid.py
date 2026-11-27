r"""1-1 連比例：魔王戰題庫（三類題目＋分析題，全部用 SymPy 有理數核算）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-1-raid.py
掛在這一節最後一堂（1-1(3)）後面，放在 g9-1-1c 的最後。
範圍：1-1(1)～(3) 全部（連比、運算性質、化成最簡整數比、由兩個比或兩數關係求連比、連比例式、設 r、
px:qy:rz 與 (x±y)… 的連比、按比例分配、三角形內角、重疊兩段、已知差求量、配方倍數），加上七年級的比與比例式；不用 1-2 以後。
三類題目（學生自己選要做哪一類）：
- attack（記憶）：一步就能完成：讀出兩個量的比、連比的性質求□、化成最簡整數比、共同量相同直接併、由 px＝qy 寫比、由連比例式求一個量、部分占全部、按比例分配、配方倍數。
- shield（理解）：判斷：和哪一個連比相等、連比例式的意義、連比例式的設法、由連比判斷哪一個等式成立。
- ultimate（應用）：多步驟：先化成公倍數再合併、情境連比、由兩個等式求連比、ax＝by＝cz、分數的連比例式、已知和差求量、
  px:qy:rz、(x±y)…、兩式的比、先求連比再分配、三角形內角、重疊兩段、已知差求量。
- analysis（分析）：破盾題。找錯步驟（四種 × 3 組數字，第一個錯誤分散在 ①②③，也有全對的）＋判斷＋理由（3 題）。
  每一步「對不對」由 SymPy 判斷（這一行寫的比或數，和由題目條件算出的真值是否相同／成比例），每個「應改成」的改法也同樣核對。
題庫＝三堂課後檢核題（依類型分配）＋各題位另加 3 組數的換數字題（g9-1-1a..c.py 的 MAKERS 第 3 組）＋分析題。
題目 ID 一律是「課程 id-題位-第幾題」（新增的從第 4 題起編）。
"""
import importlib.util
import json
import sys
from collections import defaultdict
from math import lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sympy import Rational, nsimplify  # noqa: E402

from quizlib import ROOT, check_item, item_json  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), HERE / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g9-1-1lib')
A, B, C = load('g9-1-1a'), load('g9-1-1b'), load('g9-1-1c')
MOD = {'g9-1-1a': A, 'g9-1-1b': B, 'g9-1-1c': C}
R = Rational
rt, rtex, simp, proportional = L.rt, L.rtex, L.simp, L.proportional

FROM = {
    'g9-1-1a': {'attack': ['q1', 'q2', 'q3', 'q4', 'q6'], 'shield': ['q5'], 'ultimate': ['q7', 'q8', 'q9', 'q10']},
    'g9-1-1b': {'attack': ['q1', 'q5', 'q6'], 'shield': ['q4', 'q7', 'q8'], 'ultimate': ['q2', 'q3', 'q9', 'q10']},
    'g9-1-1c': {'attack': ['q4', 'q7', 'q10'], 'shield': [], 'ultimate': ['q1', 'q2', 'q3', 'q5', 'q6', 'q8', 'q9']},
}
_next = defaultdict(lambda: 4)


def nid(lesson, sid):
    n = _next[(lesson, sid)]
    _next[(lesson, sid)] += 1
    return f'{lesson}-{sid}-{n}'


# ───────── 分析題 ─────────
STEP = '①②③'


def analysis(stem, options, explanation, hint, reason=None):
    return dict(kind='analysis', stem=stem, options=options, reason=reason, explanation=explanation, hint=hint)


def check_analysis(v, where):
    for part, opts in (('選項', v['options']), ('理由', v['reason'])):
        if opts is None:
            continue
        texts = [o[0] for o in opts]
        assert 3 <= len(texts) <= 4 and len(set(texts)) == len(texts), f'{where}：{part}要有 3–4 個不同的 {texts}'
        truth = [bool(o[1]) for o in opts]
        assert truth == [True] + [False] * (len(opts) - 1), f'{where}：{part}的正確答案必須剛好一個而且排第一（{truth}）'
    assert v['hint'] and v['explanation']


def analysis_json(v):
    out = dict(stem=v['stem'], options=[o[0] for o in v['options']], answer=0, explanation=v['explanation'], hint=v['hint'])
    if v['reason']:
        out['reason'] = dict(options=[o[0] for o in v['reason']], answer=0)
    return out


def same(claim, truth):
    """一行的值是否正確：比（list）要成比例，數要相等。"""
    if isinstance(truth, list):
        return proportional(claim, truth)
    return nsimplify(claim) == nsimplify(truth)


def St(tmpl, claim, truth, fake, why):
    """一個步驟：tmpl(值) 產生這一行的文字；claim 是學生寫的值，truth 是真值，fake 是「對的步驟」配的錯誤改法。"""
    return dict(tmpl=tmpl, claim=claim, truth=truth, fake=fake, why=why)


def step_item(lead, steps, hint, expect_first, answer_tex):
    oks = [same(s['claim'], s['truth']) for s in steps]
    first = next((i for i, ok in enumerate(oks) if not ok), None)
    assert first == expect_first, (lead, oks)
    fixes = []
    for i, s in enumerate(steps):
        fixval = s['truth'] if not oks[i] else s['fake']
        assert same(fixval, s['truth']) == (not oks[i]), (lead, i)  # 錯的步驟配正確改法；對的步驟配錯誤改法
        fixes.append(s['tmpl'](fixval))
    stem = lead + '\n' + '\n'.join(f'{STEP[i]} {s["tmpl"](s["claim"])}' for i, s in enumerate(steps)) + '\n哪一步開始錯？應該怎麼改？'
    opts = [(f'從第{STEP[i]}步開始錯，應改成 {fixes[i]}', i == first) for i in range(3)] + [('每一步都對', first is None)]
    opts.sort(key=lambda o: not o[1])
    expl = '；'.join(f'{STEP[i]} {"對" if ok else "錯"}：{s["why"]}' for i, (s, ok) in enumerate(zip(steps, oks))) + '。'
    expl += ('所以' + (f'從第{STEP[first]}步開始錯，應改成 {fixes[first]}' if first is not None else '每一步都對') + f'。正確答案：{answer_tex}。')
    return analysis(stem, opts, expl, hint)


def rt_(vals):
    return f'${rtex(vals)}$'


def f_merge(name, a, b, c, d, err):
    """x:y＝a:b、y:z＝c:d 合併。err＝第幾步出錯（0、1、2）或 None。"""
    Lm = lcm(b, c)
    m1, m2 = Lm // b, Lm // c
    xy, yz = [a * m1, Lm], [Lm, d * m2]
    full = simp([a * m1, Lm, d * m2])
    c1 = [a, Lm] if err == 0 else xy
    c2 = [Lm, d] if err == 1 else yz
    c3 = [c1[0], Lm, d] if err == 2 else [c1[0], Lm, c2[1]]
    steps = [
        St(lambda v: f'$y$ 化成 ${Lm}$：$x:y={rtex(v)}$', c1, xy, [a + Lm - b, Lm], f'$x:y={a}:{b}$ 的前後項都要乘以 ${m1}$'),
        St(lambda v: f'$y:z={rtex(v)}$', c2, yz, [Lm, d + Lm - c], f'$y:z={c}:{d}$ 的前後項都要乘以 ${m2}$'),
        St(lambda v: f'$x:y:z={rtex(v)}$', c3, full, [full[0], full[1], full[2] + 1], '把對齊後的兩個比併起來'),
    ]
    return step_item(f'已知 $x:y={a}:{b}$，$y:z={c}:{d}$，{name}求 $x:y:z$：', steps, '比的前後項要同乘同一個數，比才不會變。', err, rt_(full))


def f_eq(name, p, q, r_, s, err):
    """px＝qy、r y＝s z。"""
    xy, yz = simp([q, p]), simp([s, r_])
    val, _, _, _ = L.merge([('x', 'y', *xy), ('y', 'z', *yz)])
    full = [val['x'], val['y'], val['z']]
    c1 = [p, q] if err == 0 else xy
    c2 = [r_, s] if err == 1 else yz
    if err == 2:
        c3 = [full[0], full[1], full[2] + full[1]]
    elif err in (0, 1):
        v2, _, _, _ = L.merge([('x', 'y', *simp(c1)), ('y', 'z', *simp(c2))])
        c3 = [v2['x'], v2['y'], v2['z']]
    else:
        c3 = full
    steps = [
        St(lambda v: f'由 ${p}x={q}y$ 得 $x:y={rtex(v)}$', c1, xy, [p, q], f'外項乘積＝內項乘積：$x:y={q}:{p}$'),
        St(lambda v: f'由 ${r_}y={s}z$ 得 $y:z={rtex(v)}$', c2, yz, [r_, s], f'外項乘積＝內項乘積：$y:z={s}:{r_}$'),
        St(lambda v: f'$x:y:z={rtex(v)}$', c3, full, [full[2], full[1], full[0]], '兩個比的 $y$ 化成公倍數再合併'),
    ]
    return step_item(f'已知 $x$、$y$、$z$ 都不為 $0$，${p}x={q}y$，${r_}y={s}z$，{name}求 $x:y:z$：', steps, '外項乘積＝內項乘積：把寫出的比還原成等式，看看和題目一不一樣。', err, rt_(full))


def f_share(name, total, ratio, err):
    """total 按 ratio 分，求第一份。"""
    s = sum(ratio)
    rr = R(total, s)
    first = ratio[0] * rr
    c1 = ratio[0] + ratio[1] if err == 0 else s
    c2 = R(total, s - ratio[0]) if err == 1 else R(total, c1)  # 錯法：除以「其他兩份」的份數
    c3 = ratio[1] * c2 if err == 2 else ratio[0] * c2
    steps = [
        St(lambda v: f'一共 ${rt(v)}$ 份', c1, s, s + 1, f'${"+".join(map(str, ratio))}={s}$'),
        St(lambda v: f'每一份 $r={rt(v)}$', c2, rr, rr + 1, f'$r={total}\\div{s}={rt(rr)}$'),
        St(lambda v: f'第一份是 ${rt(v)}$', c3, first, first + rr, f'第一份是 ${ratio[0]}$ 份：${ratio[0]}\\times{rt(rr)}={rt(first)}$'),
    ]
    return step_item(f'${total}$ 元按 ${rtex(ratio)}$ 分成三份，{name}求第一份：', steps, '先算一共幾份，再算一份是多少。', err, f'${rt(first)}$ 元')


def f_overlap(name, ab, bc, bc2, cd, total, err):
    """竹竿 AC、掃把 BD 重疊 BC；AB:BC＝ab:bc，BC:CD＝bc2:cd，全長 total，求 AC。"""
    val, _, _, _ = L.merge([('x', 'y', ab, bc), ('y', 'z', bc2, cd)])
    full = [val['x'], val['y'], val['z']]
    s = sum(full)
    part = full[0] + full[1]
    ac = R(total * part, s)
    c1 = [ab, bc, cd] if err == 0 else full
    c1s = simp(c1)
    c2 = c1s[0] if err == 1 else c1s[0] + c1s[1]
    c3 = R(total * c2, sum(c1s)) + (10 if err == 2 else 0)
    ov = r'\overline{AB}:\overline{BC}:\overline{CD}'
    steps = [
        St(lambda v: f'${ov}={rtex(v)}$', c1, full, [full[0] + 1, full[1], full[2]], f'$\\overline{{BC}}$ 化成公倍數再合併：${ov}={rtex(full)}$'),
        St(lambda v: f'竹竿 $\\overline{{AC}}$ 占 ${rt(v)}$ 份', c2, part, full[0], f'竹竿是 $\\overline{{AB}}+\\overline{{BC}}$，占 ${full[0]}+{full[1]}={part}$ 份'),
        St(lambda v: f'竹竿長 ${rt(v)}$ 公分', c3, ac, ac + 5, f'${total}\\times\\dfrac{{{part}}}{{{s}}}={rt(ac)}$'),
    ]
    return step_item(f'竹竿 $\\overline{{AC}}$ 和掃把 $\\overline{{BD}}$ 綁在一起，重疊 $\\overline{{BC}}$，全長 ${total}$ 公分，'
                     f'$\\overline{{AB}}:\\overline{{BC}}={ab}:{bc}$，$\\overline{{BC}}:\\overline{{CD}}={bc2}:{cd}$。{name}求竹竿長：', steps,
                     '竹竿和掃把重疊的那一段，兩根都有。', err, f'${rt(ac)}$ 公分')


def judge_coef(a, b, c, claim):
    """小明說：x:y:z＝a:b:c，所以 claim[0]x＝claim[1]y＝claim[2]z。判斷＋理由（理由只寫檢驗方法與方向，不寫算好的數）。"""
    P = L.param((a, b, c))
    p, q, s_ = claim
    holds = L.ident(P, [f'{p}*x-{q}*y', f'{q}*y-{s_}*z'])
    co = lambda k, v: v if k == 1 else f'{k}{v}'  # noqa: E731
    eq = f'{co(p, "x")}={co(q, "y")}={co(s_, "z")}'
    stem = rf'小明說：「已知 $x:y:z={a}:{b}:{c}$（$x$、$y$、$z$ 都不為 $0$），所以 ${eq}$。」他說得對嗎？'
    # 「只有在 x＝a 時才對」：等式成立與否和 r 無關（每一項都是 r 的倍數），所以這個說法一定是錯的
    opts = [('對', holds), ('不對', not holds), (f'只有在 $x={a}$ 時才對', False)]
    opts.sort(key=lambda o: not o[1])
    sub = rf'設 $x={L.cr(a)}$、$y={L.cr(b)}$、$z={L.cr(c)}$ 代入三個式子比較'
    # 理由三選一：只寫「用什麼方法判斷」，不寫判斷的結果（兩段同時顯示，理由不能透露第一段的答案）
    reason = [(sub, True), ('看等式的係數和連比的數是不是依序相同', False), ('看三個係數的和是不是等於連比三個數的和', False)]
    vals = [p * a, q * b, s_ * c]
    fr = lambda v, k: v if k == 1 else rf'\dfrac{{{v}}}{{{k}}}'  # noqa: E731
    expl = (rf'設 $x={L.cr(a)}$、$y={L.cr(b)}$、$z={L.cr(c)}$：${co(p, "x")}={L.cr(vals[0])}$、${co(q, "y")}={L.cr(vals[1])}$、${co(s_, "z")}={L.cr(vals[2])}$，'
            + ('都相等，所以小明對。' if holds else '不會都相等，所以小明不對。') + rf'由連比例式的性質，${fr("x", a)}={fr("y", b)}={fr("z", c)}$。')
    assert holds == (len(set(vals)) == 1)
    return analysis(stem, opts, expl, '等號兩邊可以怎麼檢查？', reason=reason)


ANALYSIS = [
    ('g9-1-1a', 'q7', '找錯：合併兩個比', [f_merge('小明', 2, 7, 3, 4, 0), f_merge('小明', 4, 3, 2, 7, 1), f_merge('小明', 5, 6, 4, 9, None)]),
    ('g9-1-1b', 'q2', '找錯：由等式求連比', [f_eq('小華', 3, 7, 4, 9, 1), f_eq('小華', 5, 3, 4, 7, 2), f_eq('小華', 4, 11, 7, 3, 0)]),
    ('g9-1-1c', 'q4', '找錯：按比例分配', [f_share('小美', 720, (5, 3, 4), 2), f_share('小美', 450, (2, 7, 6), None), f_share('小美', 840, (4, 5, 3), 1)]),
    ('g9-1-1c', 'q8', '找錯：重疊的兩段', [f_overlap('小安', 3, 1, 2, 5, 260, 1), f_overlap('小安', 4, 3, 1, 2, 260, 0), f_overlap('小安', 5, 1, 1, 3, 180, 2)]),
    ('g9-1-1b', 'q8', '判斷＋理由：連比與等式', [judge_coef(3, 5, 4, (3, 5, 4)), judge_coef(3, 8, 6, (8, 3, 4)), judge_coef(6, 1, 5, (6, 1, 5))]),
]


def main():
    pools = {'attack': [], 'shield': [], 'ultimate': [], 'analysis': []}
    used = {}
    for lesson, kinds in FROM.items():
        m = MOD[lesson]
        slots = {s['id']: s for s in m.SLOTS}
        for kind, ids in kinds.items():
            for sid in ids:
                assert (lesson, sid) not in used, f'{lesson}-{sid} 分配到兩類'
                used[(lesson, sid)] = kind
                s = slots[sid]
                for k, v in enumerate(s['variants'], 1):
                    where = f'{lesson}-{sid}-{k}'
                    check_item(v, where)
                    pools[kind].append(dict(id=where, topic=s['topic'], **item_json(v)))
        assert len(used) == 10 * (list(FROM).index(lesson) + 1), f'{lesson}：每個題位都要分配'
        # 和 content/quizzes 一致
        bank = json.loads((ROOT / 'content/quizzes' / f'{lesson}.json').read_text(encoding='utf8'))
        for s in bank['slots']:
            for k, v in enumerate(s['variants'], 1):
                mine = next(it for p in pools.values() for it in p if it['id'] == f"{lesson}-{s['id']}-{k}")
                assert {kk: mine[kk] for kk in v} == v, f"{lesson}-{s['id']}-{k} 和 content/quizzes 不一樣（先重跑課後檢核產生器）"
        # 新增：每個題位第 3 組數（MAKERS 的魔王戰另加）
        extra = m.build(2)
        for sid, items in extra.items():
            kind = used[(lesson, sid)]
            for v in items:
                qid = nid(lesson, sid)
                check_item(v, qid)
                pools[kind].append(dict(id=qid, topic=slots[sid]['topic'], **item_json(v)))
    for lesson, sid, topic, items in ANALYSIS:
        for v in items:
            qid = nid(lesson, sid)
            check_analysis(v, qid)
            pools['analysis'].append(dict(id=qid, topic=topic, **analysis_json(v)))

    ids = [it['id'] for p in pools.values() for it in p]
    assert len(ids) == len(set(ids)), '題目 ID 重複'
    keys = [(it['stem'], tuple(sorted(it['options']))) for p in pools.values() for it in p]
    assert len(keys) == len(set(keys)), '有完全相同的題目'
    for kind in ('attack', 'shield', 'ultimate'):
        assert len(pools[kind]) >= 10, f'{kind} 題數不足'
    assert len(pools['analysis']) >= 4
    out = dict(hostLesson='g9-1-1c', title='1-1 連比例：魔王戰', section='1-1',
               source='九年級 1-1(1)～(3) 課後檢核題（依類型分配）＋各題位換數字題與分析題（自編）；答案已用 SymPy 核算',
               pools=pools)
    path = ROOT / 'content/raids' / 'g9-1-1c.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('✓ 1-1 魔王戰題庫：' + '、'.join(f'{k} {len(v)} 題' for k, v in pools.items()) + f' → {path.name}（全部核算通過）')


if __name__ == '__main__':
    main()
