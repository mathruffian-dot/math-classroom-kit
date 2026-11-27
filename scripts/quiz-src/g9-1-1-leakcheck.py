r"""九上 1-1 連比例：洩答與互給答案自查（只讀檔；課程、課後檢核、魔王戰、回家作業一起查）。

用法：npm run lessons && python -X utf8 scripts/quiz-src/g9-1-1-leakcheck.py [--dump]

比對的單位（「事實」）：從文字抽出（LaTeX 與全形符號都算）
- P：兩個量的比，例如 x:y＝4:5；由等式 2x＝3y 也換成 x:y＝3:2（同一個鍵）。
- T：三項的連比（不看字母），例如 x:y:z＝12:15:14、a:b:c＝2:3:4、15:20:25（一律化成最簡整數比）。
- E3：ax＝by＝cz 的係數（換成 T 鍵：1/a:1/b:1/c）。
一題 IRS 的「題目」＝它的題幹（小題沒有寫條件時，加上同一頁內文）裡的 P／T 事實；「答案」＝連比題的整串最簡整數比（三格一起），或數值。

學生視角（照 worker/app.ts 的 sessionView／hideKeys／lockSteps）：未公布時刪掉 notes、answer、correct、explanation、check、tolerance、
小題答案、rubric.reference／graderNotes；有 steps 又有 IRS 的視覺化只留第 0 步。課程層級欄位（title、subtitle、description、objectives）當作一開課就送出的一頁。
課本截圖：人工看圖登記在 CROP_TEXT（截圖裡學生看得到的連比與比）。

規則：
- L1 公布前：某一頁學生看得到的內容裡，出現另一頁 IRS 連比答案（成比例）→ 洩漏；出現另一頁 IRS 的整組題目條件 → 列出（要確認沒有寫答案）。
- L4 公布後：第 i 頁公布後看得到的內容（解析、小題答案、全部步驟），不能出現第 j＞i 頁 IRS 的連比答案；有第 j 頁的整組條件又寫出第 j 頁的數值答案也算。
- L3 單選題的正解文字不能出現在同一堂其他頁學生看得到的內容（人工確認）。
- F 半完成範例、錯誤分析：公布前看得到全部步驟，最後一行留「?」。
- D1 課後檢核、作業、魔王戰的題目不能是同一堂（魔王戰：整個單元）課堂 IRS 的原題（題目條件相同）。
- D2 同一堂課後檢核（會同卷）、同一節作業：一題的答案（連比）不能是另一題題幹明列的連比；不同題位不能共用同一組條件。
- H 平台實際抽卷：呼叫 scripts/lessons-src/g9-1-1-hwsample.mjs（worker/homework.ts 的 pickItems）抽 2000×4 張，同卷互給答案要 0 組。
例外寫在 ALLOW，每一筆都附理由。
"""
import json
import re
import subprocess
import sys
from math import gcd
from pathlib import Path

from sympy import Rational, nsimplify, solve, sympify, symbols

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ['g9-1-1a', 'g9-1-1b', 'g9-1-1c']
x, y, z, a, b, c, r = symbols('x y z a b c r')
NAMES = {'x': x, 'y': y, 'z': z, 'a': a, 'b': b, 'c': c, 'r': r}

# 課本截圖裡學生看得到的連比與比（人工看圖登記；題目框只有題目）
CROP_TEXT = {
    'def': '3:4:5 3:4 4:5 3:5',
    'props': '3:4:5 9:12:15 1.5:2:2.5 的連比是一樣的 3:4:5=9:12:15 3:4:5=1.5:2:2.5 連比的運算性質',
    'juice': '3 杯 2 杯 5 杯', 'props-practice': '15:20:25=□:△:5',
    'ex1': 'a:b=2:3 b:c=3:4', 'ex1-practice': 'x:z=3:2 y:z=7:2', 'ex2': 'x:y=4:5 x:z=6:7', 'ex2-practice': 'x:y=3:4 y:z=2:7',
    'ex3': 'x、y、z 皆不為 0 2x=3y 4y=5z', 'ex3-practice': 'x、y、z 皆不為 0 9x=2z 6y=5z', 'def2': '', 'game': 'x:y:z=2:3:4 x:2=y:3 2x=3y=4z x:z=1:2 2z=3y',
    'ex4': '3:x:y=2:3:5', 'ex4-practice': 'x:y:z=1:2:4', 'think': 'x:y:z=2:3:5 5x=3y=2z',
    'ex5': 'x:y=5:4 y:z=6:7', 'ex5-practice': 'x:y=2:3 y:z=4:3', 'ex6': '690 9:6:8', 'ex6-practice': '360 1:4:1',
    'ex7': '220 AB:BC=5:2 BC:CD=1:2', 'ex7-practice': '200 AB:BC=2:1 BC:CD=1:1', 'selfcheck': 'x:y:z=5:2:4 1:2:3 3:6:9 x:y=2:3 y:z=3:5 2:3:5 x:y:z=2:5:1 2x=5y=z',
}
# 例外（每一筆附理由）：(課程, 出現的頁, 被洩的頁, 規則)
ALLOW = {
    ('g9-1-1b', 'b-def', 'b-game', 'R'): '猜猜我是誰是緊接在連比例式重點框後的練習（課本 p.12 同一頁的編排）：重點框教的就是 B、E 的寫法，遊戲要學生套用到 2:3:4 並排除 C、T',
}
# 規則型答案（預測、操作、遊戲的答案是一句結論，不是數）：這些字樣出現在其他頁（公布前看得到的內容）就列出；課程層級欄位一律不可
RULES = {
    'g9-1-1a': {'a-predict': [r'1:2:4', r'加一樣多', r'同加', r'加.{0,6}比.{0,2}變']},
    'g9-1-1b': {'b-predict': [r'x:y ?= ?5:3', r'係數交叉'], 'b-game': [r'可設 ?x ?= ?2r', r'x/2 ?= ?y/3', r'BEAR']},
    'g9-1-1c': {'c-predict': [r'可以直接', r'1:\(?-2\)?:1']},
}
HIDE = ('answer', 'correct', 'explanation', 'check', 'tolerance', 'practice')


# ───────── 文字 → 事實 ─────────
def clean(t):
    t = t or ''
    t = t.replace('$', ' ')
    for _ in range(3):
        t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1/\2)', t)
        t = re.sub(r'\\(?:overline|textcolor\{[^{}]*\})\{([^{}]*)\}', r'\1', t)
    for a_, b_ in [('＝', '='), ('：', ':'), ('－', '-'), ('−', '-'), ('＋', '+'), ('\\left', ''), ('\\right', ''), ('\\ ', ' '), ('\\times', '×'),
                   ('\\square', '□'), ('\\triangle', '△'), ('\\bigcirc', '○'), ('{', ''), ('}', '')]:
        t = t.replace(a_, b_)
    return t


NUM = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?\)?'


def val(s):
    s = s.strip('()')
    return nsimplify(Rational(s)) if '.' not in s else nsimplify(s, rational=True)


def simp(vals):
    vs = [nsimplify(v) for v in vals]
    if any(v == 0 for v in vs):
        return None
    from sympy import lcm
    den = lcm([v.q for v in vs])
    ints = [int(v * den) for v in vs]
    g = 0
    for i in ints:
        g = gcd(g, abs(i))
    out = [i // g for i in ints]
    if out[0] < 0:
        out = [-i for i in out]
    return out


def facts(text, split=True):
    """回傳 (P 鍵集合, T 鍵集合)。"""
    t = clean(text)
    P, T = set(), set()
    # u:v=a:b（兩個字母）
    for m in re.finditer(r'\b([xyzabc]|AB|BC|CD|AC|BD)\s*:\s*([xyzabc]|AB|BC|CD|AC|BD)\s*=\s*(' + NUM + r')\s*:\s*(' + NUM + r')(?!\s*:)', t):
        u, v, p, q = m.group(1), m.group(2), val(m.group(3)), val(m.group(4))
        if u > v:
            u, v, p, q = v, u, q, p
        k = simp([p, q])
        if k:
            P.add(f'P{u}{v}:{k[0]}:{k[1]}')
    # px=qy（只有兩項的等式）
    for m in re.finditer(r'(?<![=\w])(\d*)([xyz])\s*=\s*(\d*)([xyz])(?!\s*=)', t):
        p, u, q, v = int(m.group(1) or 1), m.group(2), int(m.group(3) or 1), m.group(4)
        if u == v:
            continue
        # p u = q v → u:v = q:p
        if u > v:
            u, v, p, q = v, u, q, p
        k = simp([q, p])
        P.add(f'P{u}{v}:{k[0]}:{k[1]}')
    # px=qy=rz → 連比 1/p:1/q:1/r
    for m in re.finditer(r'(\d*)x\s*=\s*(\d*)y\s*=\s*(\d*)z', t):
        p, q, s_ = (int(g or 1) for g in m.groups())
        T.add('T:' + ':'.join(map(str, simp([Rational(1, p), Rational(1, q), Rational(1, s_)]))))
    # u:v:w＝a:b:c（三個字母）：也拆成兩兩的比（split＝False 時不拆：判斷「同一題」只看題目直接給的兩項比）
    for m in ([] if not split else re.finditer(r'([xyz])\s*:\s*([xyz])\s*:\s*([xyz])\s*=\s*(' + NUM + r')\s*:\s*(' + NUM + r')\s*:\s*(' + NUM + r')', t)):
        names_, vs = m.groups()[:3], [val(g) for g in m.groups()[3:]]
        for i_ in range(3):
            for j_ in range(i_ + 1, 3):
                u, v, p, q = names_[i_], names_[j_], vs[i_], vs[j_]
                if u > v:
                    u, v, p, q = v, u, q, p
                k = simp([p, q])
                if k:
                    P.add(f'P{u}{v}:{k[0]}:{k[1]}')
    # 三項的連比（純數字）
    for m in re.finditer(r'(?<![\d/.])(' + NUM + r')\s*:\s*(' + NUM + r')\s*:\s*(' + NUM + r')(?![\d/.:])', t):
        try:
            k = simp([val(g) for g in m.groups()])
        except Exception:  # noqa: BLE001
            continue
        if k:
            T.add('T:' + ':'.join(map(str, k)))
    return P, T


def ans_facts(stem, ans):
    """答案給出的事實：答案裡的連比（T），以及題幹問「u:v」時，答案的兩項比（P，含字母與順序）。"""
    out = set(facts(ans)[1])
    m = re.search(r'求\$?([xyz]):([xyz])(?![:\w])', clean(stem).replace(' ', ''))
    m2 = re.search(r'(' + NUM + r')\s*:\s*(' + NUM + r')', clean(ans))
    if m and m2:
        u, v = m.group(1), m.group(2)
        p, q = val(m2.group(1)), val(m2.group(2))
        if u > v:
            u, v, p, q = v, u, q, p
        k = simp([p, q])
        if k:
            out.add(f'P{u}{v}:{k[0]}:{k[1]}')
    return out


def numstruct(text):
    """數字結構（不看文字、字母、人名）：出現的比（兩項、三項，數字原樣，依出現順序）與 10 以上的其他整數。"""
    t = clean(text)
    ratios = []
    for m in re.finditer(r'(?<![\d/.])(' + NUM + r')\s*:\s*(' + NUM + r')(?:\s*:\s*(' + NUM + r'))?(?![\d/.])', t):
        try:
            k = tuple(val(g) for g in m.groups() if g)  # 不約分：只換情境的題目，數字原樣不變
        except Exception:  # noqa: BLE001
            continue
        ratios.append(k)
    rest = re.sub(r'(?<![\d/.])' + NUM + r'(\s*:\s*' + NUM + r')+', ' ', t)
    totals = {int(n) for n in re.findall(r'(?<![\d.])(\d{2,})(?![\d.])', rest) if int(n) >= 10}
    return ratios, totals


def numbers(text):
    t = clean(text)
    out = set()
    for m in re.finditer(r'=\s*(' + NUM + r')(?![\d:])', t):
        try:
            out.add(val(m.group(1)))
        except Exception:  # noqa: BLE001
            pass
    return out


# ───────── 學生視角 ─────────
def student_view(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a_ = s.get('activity')
    if a_:
        for k in HIDE:
            a_.pop(k, None)
        if a_.get('items'):
            a_['items'] = [{'prompt': it['prompt']} for it in a_['items']]
        if a_.get('rubric'):
            a_['rubric'].pop('reference', None)
            a_['rubric'].pop('graderNotes', None)
    it = s.get('interactive')
    if it and it.get('steps') and a_:
        it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
        it['steps'] = it['steps'][:1]
    return s


def visible(s):
    a_ = s.get('activity') or {}
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', []), a_.get('prompt', ''), *a_.get('options', []),
             *[it['prompt'] for it in a_.get('items', [])]]
    for cr in (a_.get('rubric') or {}).get('criteria', []):
        parts += [lv['description'] for lv in cr['levels']]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    for f in s.get('figures', []):
        parts += [f['alt'], CROP_TEXT.get(f['src'].split('/')[-1].removesuffix('.png'), '')]
    return '\n'.join(p for p in parts if p)


def revealed(s):
    a_ = s.get('activity') or {}
    parts = [visible(s), a_.get('explanation', ''), a_.get('answer', '') or '', *[it.get('answer', '') for it in a_.get('items', [])],
             ((a_.get('rubric') or {}).get('reference', ''))]
    if a_.get('correct'):
        parts += [a_['options'][i] for i in a_['correct']]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', [])
    return '\n'.join(p for p in parts if p)


# ───────── 課程 IRS 的題目與答案（由 checks.json 用 SymPy 算） ─────────
def E(s):
    return sympify(str(s), locals=NAMES, rational=True)


def ratio_of(eqs, target):
    syms = sorted({s for e in eqs for s in E(e).free_symbols} | {s for t in target for s in E(t).free_symbols}, key=str)
    sol = solve([E(e) for e in eqs], syms[:-1], dict=True)[0]
    return simp([E(t).subs(sol).subs(syms[-1], 1) for t in target])


def irs_table():
    cks = json.loads((ROOT / 'scripts/lessons-src/g9-1-1-checks.json').read_text(encoding='utf8'))
    out = {}  # activity id → {'triples': set, 'nums': set}
    for ck in cks:
        aid = ck['id'].split('#')[0]
        d = out.setdefault(aid, {'triples': set(), 'nums': set()})
        if ck['kind'] == 'ratio' and len(ck['target']) == 3:
            d['triples'].add('T:' + ':'.join(map(str, ratio_of(ck['eqs'], ck['target']))))
        d['nums'].add(nsimplify(Rational(ck['answer'])))
    return out


def load_slides(lid):
    les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
    w = ROOT / f'content/warmups/{lid}.json'
    slides = (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']
    course = {'id': '〔課程說明〕', 'title': les.get('title', ''), 'body': '\n'.join([les.get('subtitle', ''), les.get('description', ''), *les.get('objectives', [])])}
    return les, slides, course


def problem_facts(s):
    a_ = s.get('activity') or {}
    P, T = facts('\n'.join([a_.get('prompt', ''), *[it['prompt'] for it in a_.get('items', [])]]))
    if len(P) < 2 and not T:
        P2, T2 = facts(s.get('body', ''))
        P |= P2
        T |= T2
    return P, T


hits, notes = [], []


def hit(lid, where, whom, rule, msg):
    if (lid, where, whom, rule) in ALLOW:
        return
    hits.append(f'{rule} {lid}：{msg}')


def lesson_checks(dump=False):
    tab = irs_table()
    for lid in LESSONS:
        les, slides, course = load_slides(lid)
        views = {s['id']: visible(student_view(s)) for s in slides}
        views['〔課程說明〕'] = visible(course)
        for sid_, pats in RULES.get(lid, {}).items():
            for k, txt in views.items():
                if k == sid_:
                    continue
                for pt in pats:
                    if re.search(pt, clean(txt)):
                        if k == '〔課程說明〕':
                            hits.append(f'R {lid}：{sid_} 的答案（「{pt}」）寫在課程層級欄位')
                        elif (lid, k, sid_, 'R') not in ALLOW:
                            hits.append(f'R {lid}：{sid_} 的答案（「{pt}」）出現在 {k}')
        if dump:
            print(f'\n════ {lid} ════')
            for k, v in views.items():
                print(f'── {k}\n{v}')
        revs = [revealed(s) for s in slides]
        for j, sj in enumerate(slides):
            a_ = sj.get('activity') or {}
            info = tab.get(a_.get('id'), {'triples': set(), 'nums': set()})
            pP, pT = problem_facts(sj)
            # L1：答案（連比）出現在其他頁（公布前）
            for k, txt in views.items():
                if k == sj['id']:
                    continue
                P, T = facts(txt)
                for t in info['triples']:
                    if t in T:
                        hit(lid, k, sj['id'], 'L1', f'{k} 公布前看得到 {sj["id"]} 的答案 {t}')
                if len(pP) >= 2 and pP <= P:
                    notes.append(f'L1 {lid}：{k} 出現 {sj["id"]} 的整組條件 {sorted(pP)}（確認沒有寫答案）')
            # L4：前面的頁公布後
            for i in range(j):
                P, T = facts(revs[i])
                for t in info['triples']:
                    if t in T:
                        hit(lid, slides[i]['id'], sj['id'], 'L4', f'{slides[i]["id"]} 公布後寫出 {sj["id"]} 的答案 {t}')
                if len(pP) >= 2 and pP <= P and info['nums'] & numbers(revs[i]) - {nsimplify(0)}:
                    hit(lid, slides[i]['id'], sj['id'], 'L4', f'{slides[i]["id"]} 公布後有 {sj["id"]} 的整組條件與數值答案')
            # W：單一數值答案（小數、分數）不能在同一頁公布前的文字（含暖身的提示步驟卡）出現
            if a_.get('type') == 'numeric' and a_.get('answer') and not re.fullmatch(r'-?\d+', a_['answer']):
                if re.search(r'(?<![\d.])' + re.escape(a_['answer']) + r'(?![\d])', clean(views[sj['id']])):
                    hit(lid, sj['id'], sj['id'], 'W', f'{sj["id"]} 公布前的文字就寫出答案 {a_["answer"]}')
            # L3：單選正解文字
            if a_.get('type') == 'single' and a_.get('correct'):
                good = a_['options'][a_['correct'][0]]
                for k, txt in views.items():
                    if k != sj['id'] and len(good) > 3 and good in txt:
                        notes.append(f'L3 {lid}：{sj["id"]} 的正解「{good}」出現在 {k}（人工確認）')
            # F：半完成範例、錯誤分析
            if sj['id'].endswith(('-faded', '-error')):
                vs = student_view(sj)
                lines = [sh['text'] for sh in vs['interactive']['shapes'] if sh['type'] == 'text']
                if len(lines) != len(sj['interactive']['shapes']) or not re.search('[?？]', lines[-1]):
                    hits.append(f'F {lid}：{sj["id"]} 公布前看不到全部步驟，或最後一行沒有留空')
    return tab


# ───────── 題庫（課後檢核、魔王戰、作業） ─────────
def bank_checks(tab):
    lesson_probs = {}  # lid → [(slide id, P 集合, T 集合)]
    for lid in LESSONS:
        _, slides, _ = load_slides(lid)
        lesson_probs[lid] = [(s['id'],) + problem_facts(s) for s in slides if s.get('activity', {}).get('type') == 'numeric']

    def same_problem(P, T, probs):
        for sid, pP, pT in probs:
            if len(pP) >= 2 and pP == P:  # 只給一個連比的題目，由 D3 的數字結構（含總量）比對
                return sid
        return None

    # D1：課後檢核、作業不能是同一堂課堂 IRS 的原題；魔王戰不能是整個單元任何一堂的原題
    for lid in LESSONS:
        quiz = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for kind, slots in (('課後檢核', quiz['slots']), ('作業', hw['slots'])):
            for s in slots:
                for k, v in enumerate(s['variants'], 1):
                    P, T = facts(v['stem'], split=False)
                    sid = same_problem(P, T, lesson_probs[lid])
                    if sid:
                        hits.append(f'D1 {lid}：{kind} {s["id"]}-{k} 和課堂 {sid} 的條件相同')
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    allp = [p for lid in LESSONS for p in lesson_probs[lid]]
    for pool, items in raid['pools'].items():
        for it in items:
            P, T = facts(it['stem'], split=False)
            sid = same_problem(P, T, allp)
            if sid:
                hits.append(f'D1 魔王戰 {it["id"]} 和課堂 {sid} 的條件相同')
            # 魔王戰也不能把課堂 IRS 的連比答案寫在題幹
            for aid, info in tab.items():
                for t in info['triples']:
                    if t in T and len(P) >= 1:
                        notes.append(f'D1 魔王戰 {it["id"]} 題幹有課堂 {aid} 的答案 {t}（人工確認）')

    # D2：同一堂課後檢核（會同卷）：答案連比不能是別題題幹明列的連比；不同題位不能共用同一組條件
    def give_take(items):
        """items：[(名稱, 題幹, 答案文字)]。回傳互給答案的配對。"""
        out = []
        F = [(n, facts(st), ans_facts(st, ans)) for n, st, ans in items]
        for n1, (P1, T1), A1 in F:
            for n2, (P2, T2), A2 in F:
                if n1 == n2 or n1.split('-')[0] == n2.split('-')[0] and n1.rsplit('-', 1)[0] == n2.rsplit('-', 1)[0]:
                    continue
                if A2 and A2 & (T1 | P1):
                    out.append(f'{n1} 的題幹寫出 {n2} 的答案 {sorted(A2 & (T1 | P1))}')
                if len(P1) >= 2 and P1 == P2 and n1 < n2:
                    out.append(f'{n1} 和 {n2} 的條件相同')
        return out

    for lid in LESSONS:
        quiz = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        items = [(f'{s["id"]}-{k}', v['stem'], v['options'][v['answer']]) for s in quiz['slots'] for k, v in enumerate(s['variants'], 1)]
        for m in give_take(items):
            hits.append(f'D2 {lid} 課後檢核：{m}')
    hw_items = []
    for lid in LESSONS:
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        hw_items += [(f'{lid}:{s["id"]}-{k}', v['stem'], v['answer']) for s in hw['slots'] for k, v in enumerate(s['variants'], 1)]
    for m in give_take(hw_items):
        hits.append(f'D2 作業（整節）：{m}')
    return hw_items


def struct_checks():
    """D3 數字結構：課後檢核、作業（同一堂）與魔王戰（整個單元）的題目，不能是課堂任何一頁（含錯誤分析、出場券、公布後的解析）
    已講過的題目只換姓名或情境：題幹的比（數字原樣；兩個以上，或一個比加上相同的總量）全部出現在同一頁的同一句（一行）。"""
    pages = {}
    for lid in LESSONS:
        _, slides, _ = load_slides(lid)
        pages[lid] = []
        for sl in slides:
            if sl['id'] == 'warmup':
                continue
            txt = revealed(sl) + chr(10) + str(((sl.get('activity') or {}).get('rubric') or {}).get('reference', ''))
            # 以「一句題目」為單位比對（一行或一句），同一頁不同題目的數字湊在一起不算
            for unit in re.split('[' + chr(10) + '。]', txt):
                st = numstruct(unit)
                if st[0]:
                    pages[lid].append((sl['id'], st))

    def same(stem, plist):
        r_, t_ = numstruct(stem)
        if not r_:
            return None
        for sid, (pr, pt) in plist:
            it_ = iter(pr)
            if all(x_ in it_ for x_ in r_) and (len(r_) >= 2 or (t_ and t_ <= pt)):  # 依出現順序的子序列
                return sid
        return None

    for lid in LESSONS:
        quiz = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for kind, slots in (('課後檢核', quiz['slots']), ('作業', hw['slots'])):
            for s_ in slots:
                for k, v in enumerate(s_['variants'], 1):
                    sid = same(v['stem'], pages[lid])
                    if sid and '課本' not in v['stem']:
                        hits.append(f'D3 {lid}：{kind} {s_["id"]}-{k} 的數字結構和課堂 {sid} 相同（只換情境）')
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    allp = [p for lid in LESSONS for p in pages[lid]]
    for pool, items in raid['pools'].items():
        for it in items:
            sid = same(it['stem'], allp)
            if sid:
                hits.append(f'D3 魔王戰 {it["id"]} 的數字結構和課堂 {sid} 相同（只換情境）')


def name_checks():
    """S：分配、求某一個量的題目（課後檢核、魔王戰、作業），所問的名稱一定要在題幹前面出現（比依序對應到誰要寫清楚）。"""
    def ok(stem):
        m = re.search(r'([^，。、]+?)(?:是|需要)多少', stem.split('。')[-1] if '。' in stem else stem)
        if not m:
            return True
        name = m.group(1).replace('$', '').strip()
        name = re.sub(r'^.*，', '', name).removeprefix('則').strip()
        if '與' in name or '的比' in name or 'square' in name:
            return True
        if not name or re.fullmatch(r'[xyz]', name) or '∠' in name or '\angle' in m.group(1):
            return True
        head = stem[:stem.rfind(m.group(0))]
        return name in head.replace('$', '') or (len(name) > 3 and name[:2] in head)
    banks = []
    for lid in LESSONS:
        banks += [(f'{lid} 課後檢核 {s_["id"]}-{k}', v['stem']) for s_ in json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))['slots'] for k, v in enumerate(s_['variants'], 1)]
        banks += [(f'{lid} 作業 {s_["id"]}-{k}', v['stem']) for s_ in json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))['slots'] for k, v in enumerate(s_['variants'], 1)]
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    banks += [(f'魔王戰 {it["id"]}', it['stem']) for p_ in raid['pools'].values() for it in p_]
    for where, stem in banks:
        if not ok(stem):
            hits.append(f'S {where}：所問的對象沒有在題幹前面依序列出：{stem[:60]}')
    assert not ok('$360$ 顆彈珠按 $1:3:5$ 分給三個小朋友。小樂是多少顆？')  # Codex 首輪的彈珠題


def figure_ask(stem, svg):
    """附圖上的「?」標在哪一個對象（重疊兩段：上桿 AC、下桿 BD；三角形：最近的頂點），題幹問的又是哪一個。回傳問題描述或 None。"""
    qs = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>\?</text>', svg)]
    if '<polygon' in svg:
        verts = {m.group(3): (float(m.group(1)), float(m.group(2))) for m in re.finditer(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*font-style="italic">([ABC])</text>', svg)}
        asked = re.search(r'\\angle\s*([ABC])\$?\s*是幾度', stem)
        for qx, qy in qs:
            near = min(verts, key=lambda k: (verts[k][0] - qx) ** 2 + (verts[k][1] - qy) ** 2)
            if not asked or asked.group(1) != near:
                return f'「?」標在 ∠{near}，題幹問的是 {asked.group(1) if asked else "（沒有寫出角）"}'
        return None
    seg = {43.0: 'AC', 67.0: 'BD'}
    asked = re.search(r'\\overline\{(\w\w)\}\$?\s*長多少', stem)
    for qx, qy in qs:
        on = seg.get(qy, '?')
        if not asked or asked.group(1) != on:
            return f'「?」標在 {on}，題幹問的是 {asked.group(1) if asked else "（沒有直接寫出哪一段）"}'
    return None


def figure_checks():
    """F2：課後檢核、作業、魔王戰的附圖，「?」只能標在題幹明問的對象上（不能替學生決定要取哪一段）。"""
    items = []
    for lid in LESSONS:
        for kind in ('quizzes', 'homework'):
            d = json.loads((ROOT / f'content/{kind}/{lid}.json').read_text(encoding='utf8'))
            items += [(f'{lid} {kind} {s_["id"]}-{k}', v) for s_ in d['slots'] for k, v in enumerate(s_['variants'], 1)]
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    items += [(f'魔王戰 {it["id"]}', it) for p_ in raid['pools'].values() for it in p_]
    n = 0
    for where, v in items:
        if v.get('figure'):
            n += 1
            pr = figure_ask(v['stem'], v['figure'])
            if pr:
                hits.append(f'F2 {where}：{pr}')
    return n


def eqkeys(text):
    """只取「px＝qy」這種兩項等式（不含 a:b 的比），回傳 {(p, u, q, v)}。"""
    out = set()
    for m in re.finditer(r'(?<![=\w])(\d*)([xyz])\s*=\s*(\d*)([xyz])(?!\s*=)', clean(text)):
        out.add((int(m.group(1) or 1), m.group(2), int(m.group(3) or 1), m.group(4)))
    return out


def hint_leak(it):
    """H2：延時提示和正確選項／正確理由共有、而錯誤選項都沒有的 4 字以上片段。"""
    good = [it['options'][it['answer']]] + ([it['reason']['options'][it['reason']['answer']]] if it.get('reason') else [])
    bad_ = [o for i, o in enumerate(it['options']) if i != it['answer']]
    if it.get('reason'):
        bad_ += [o for i, o in enumerate(it['reason']['options']) if i != it['reason']['answer']]
    h = clean(it['hint']).replace(' ', '')
    for g in good:
        gg = clean(g).replace(' ', '')
        for i in range(len(h) - 3):
            frag = h[i:i + 4]
            if frag in gg and not any(frag in clean(o).replace(' ', '') for o in bad_):
                return f'提示的「{frag}」只出現在正確選項／理由「{g}」'
    return None


def extra_checks():
    """第 2 次複審新增：
    U  截圖資料夾裡每一個檔都要被課程引用（撤下的截圖部署時仍會上傳，學生用網址就拿得到）。
    H2 魔王戰分析題的延時提示不能只對應單一選項（提示和正確選項或正確理由共有、而錯誤選項都沒有的 4 字以上片段）。
    D4 魔王戰分析題的已知連比全部出現在課後檢核、作業某一題的條件或答案裡、總量也相同（同一組數字只換問法，例：4:6:3 與 3x＝2y＝4z）。
    C1 「倒進／裝進」瓶子的分配題要寫「恰好都裝滿」，否則容量比只限制瓶子大小，不限制倒進多少。"""
    import os
    used = set()
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        for sl in les['slides']:
            for f in sl.get('figures', []):
                used.add(f['src'])
            if sl.get('animation'):
                used.update(v for k, v in sl['animation'].items() if k in ('src', 'poster') and v)
    folder = ROOT / 'public/lesson-assets/g9-1-1'
    files = sorted(os.listdir(folder)) if folder.exists() else []
    for f in files:
        if f'g9-1-1/{f}' not in used:
            hits.append(f'U public/lesson-assets/g9-1-1/{f} 沒有被任何一頁引用（部署時仍會上傳），請刪除')
    for u in sorted(used):
        if u.split('/')[-1] not in files:
            hits.append(f'U 課程引用的 {u} 不存在')
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    for it in raid['pools'].get('analysis', []):
        if hint_leak(it):
            hits.append(f'H2 魔王戰 {it["id"]}：{hint_leak(it)}')
    for it in []:
        good = [it['options'][it['answer']]] + ([it['reason']['options'][it['reason']['answer']]] if it.get('reason') else [])
        bad_ = [o for i, o in enumerate(it['options']) if i != it['answer']]
        if it.get('reason'):
            bad_ += [o for i, o in enumerate(it['reason']['options']) if i != it['reason']['answer']]
        h = clean(it['hint']).replace(' ', '')
        for g in good:
            gg = clean(g).replace(' ', '')
            for i in range(len(h) - 3):
                frag = h[i:i + 4]
                if frag in gg and not any(frag in clean(o).replace(' ', '') for o in bad_):
                    hits.append(f'H2 魔王戰 {it["id"]}：提示的「{frag}」只出現在正確選項／理由「{g}」')
                    break
    banks = []
    for lid in LESSONS:
        for kind in ('quizzes', 'homework'):
            d = json.loads((ROOT / f'content/{kind}/{lid}.json').read_text(encoding='utf8'))
            for s_ in d['slots']:
                for k, v in enumerate(s_['variants'], 1):
                    ans = v['options'][v['answer']] if 'options' in v else v['answer']
                    P, T = facts(v['stem'])
                    banks.append((f'{lid} {kind} {s_["id"]}-{k}', T | facts(ans)[1], numstruct(v['stem'])[1]))
    for it in raid['pools'].get('analysis', []):
        P, T = facts(it['stem'])
        tot = numstruct(it['stem'].split(chr(10))[0])[1]
        for where, ts, btot in banks:
            # 已知的連比都出現在那一題的條件或答案裡，而且總量（10 以上的數）也相同：同一組數字只換問法
            if T and T <= ts and tot == btot:
                hits.append(f'D4 魔王戰 {it["id"]} 的已知連比 {sorted(T & ts)} 和 {where} 的條件或答案相同')
    # D5（第 3 次複審）：同一場魔王戰，分析題題幹給的等式（第一行）不能是別的題目的題幹等式（那一題公布後就給出更正的寫法）
    others = [(it['id'], eqkeys(it['stem'])) for k_, p_ in raid['pools'].items() if k_ != 'analysis' for it in p_]
    for it in raid['pools'].get('analysis', []):
        P0 = eqkeys(it['stem'].split(chr(10))[0])
        for oid, P in others:
            if P0 & P:
                hits.append(f'D5 魔王戰 {it["id"]} 題幹的 {sorted(P0 & P)} 和 {oid} 的題幹相同（同一場公布後會給出更正）')
    for lid in LESSONS:
        for kind in ('quizzes', 'homework'):
            d = json.loads((ROOT / f'content/{kind}/{lid}.json').read_text(encoding='utf8'))
            for s_ in d['slots']:
                for k, v in enumerate(s_['variants'], 1):
                    if re.search(r'倒進|裝進', v['stem']) and '恰好' not in v['stem']:
                        hits.append(f'C1 {lid} {kind} {s_["id"]}-{k}：倒進瓶子的分配題沒有寫「恰好都裝滿」')
    for p_ in raid['pools'].values():
        for it in p_:
            if re.search(r'倒進|裝進', it['stem']) and '恰好' not in it['stem']:
                hits.append(f'C1 魔王戰 {it["id"]}：倒進瓶子的分配題沒有寫「恰好都裝滿」')
    return len(files)


CROP_FORBID = ('解答', '答案', '詳見')


def crop_text(box, doc):
    """截圖範圍內（扣掉塗白的區塊）的課本 PDF 文字。box＝[PDF 頁, x0, y0, x1, y1, (遮蓋…)]（110 dpi 座標）。"""
    import pymupdf
    pg, x0, y0, x1, y1, *rest = box
    masks = rest[0] if rest else []
    k = 72 / 110
    clip = pymupdf.Rect(x0 * k, y0 * k, x1 * k, y1 * k)
    words = [w for w in doc[pg - 1].get_text('words', clip=clip)
             if not any(pymupdf.Rect(w[:4]).intersects(pymupdf.Rect(a * k, b * k, c * k, d * k)) for a, b, c, d in masks)]
    return ''.join(w[4] for w in words)


def crop_checks():
    """X（第 3 次複審）：課本截圖裡不能有指向解答的字（「解答詳見 P.14」→ 學生翻到解答頁就能反推正解）。直接讀學用版 PDF 在截圖範圍內的文字。"""
    import pymupdf
    pdf = ROOT.parents[1] / '九年級/01_115國中數學3上課本PDF/02_115國中數學3上課本PDF(學)/01_115國中數學3上課本_1-1 連比例(學).pdf'
    if not pdf.exists():
        notes.append('X 找不到學用版 PDF，截圖文字沒有檢查')
        return 0
    doc = pymupdf.open(pdf)
    boxes = json.loads((ROOT / 'scripts/textbook-crops/g9-1-1-boxes.json').read_text(encoding='utf8'))
    for name, box in boxes.items():
        t = crop_text(box, doc)
        if any(f in t for f in CROP_FORBID):
            hits.append(f'X 截圖 {name}.png 有指向解答的字：{t[:40]}')
    # 回歸案例：猜猜我是誰不遮蓋時一定抓得到
    assert any(f in crop_text(boxes['game'][:5], doc) for f in CROP_FORBID), 'X 回歸案例沒有抓到「解答詳見」'
    return len(boxes)


def hw_sample(hw_items):
    """把每一題的「事實」寫成表，交給 hwsample.mjs 用平台 pickItems 實抽。鍵：課程:題位#變式（0 起）。"""
    keys = {}
    for name, stem, ans in hw_items:
        lid, rest = name.split(':')
        sid, k = rest.rsplit('-', 1)
        P, T = facts(stem)
        keys[f'{lid}:{sid}#{int(k) - 1}'] = {'given': sorted(P | T), 'answer': sorted(ans_facts(stem, ans))}
    import tempfile
    path = Path(tempfile.gettempdir()) / 'g9-1-1-hwkeys.json'
    path.write_text(json.dumps(keys, ensure_ascii=False), encoding='utf8')
    r_ = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g9-1-1-hwsample.mjs'), '2000', str(path)], capture_output=True, text=True, encoding='utf8')
    print(r_.stdout.strip())
    if r_.returncode != 0:
        hits.append('H 平台抽卷：' + (r_.stdout.strip().splitlines() or [r_.stderr.strip()])[-1])


def selftest():
    """回歸案例：偵測函式必須抓到。"""
    P, T = facts(r'設 $x:y=4:5$，$x:z=6:7$，求 $x:y:z$')
    assert P == {'Pxy:4:5', 'Pxz:6:7'}, P
    assert facts('由 $2x=3y$')[0] == {'Pxy:3:2'}
    assert facts('$x:y:z=12:15:14$')[1] == {'T:12:15:14'}
    assert facts('$24:30:28$')[1] == {'T:12:15:14'}
    assert facts('$2x=3y=4z$')[1] == {'T:6:4:3'}
    assert facts(r'$\dfrac{1}{2}:\dfrac{1}{3}:\dfrac{1}{4}$')[1] == {'T:6:4:3'}
    assert facts('$3:(-2):(-1)$')[1] == {'T:3:-2:-1'}
    assert 'Pyz:3:8' in facts('$x:y:z=5:3:8$')[0]
    # 複審：摺疊傘作業的「?」標在 BD 上，題幹卻沒有直接問 BD（等於提示要取哪一段）
    assert figure_ask('若把傘柄縮到最短，傘柄的長度是多少公分？', '<svg><rect/><text x="200" y="67" text-anchor="middle">?</text></svg>')
    assert figure_ask(r'$\overline{BD}$ 長多少公分？', '<svg><rect/><text x="200" y="67" text-anchor="middle">?</text></svg>') is None
    # 第 2 次複審：魔王戰 4:6:3／3x＝2y＝4z 和作業同一組（D4 用 T 鍵比對，兩種寫法要得到同一個鍵）
    assert facts('已知 $x:y:z=4:6:3$，所以 $3x=2y=4z$')[1] == {'T:4:6:3'}
    # 第 2 次複審：果汁倒進瓶子沒寫「恰好都裝滿」（C1）
    assert re.search(r'倒進|裝進', '1200 毫升的果汁倒進大、中、小三個瓶子') and '恰好' not in '1200 毫升的果汁倒進大、中、小三個瓶子'
    # 第 3 次複審：魔王戰找錯題的 4x＝9y 和攻擊題 4x＝9y（D5 用題幹第一行的兩項等式比對）
    assert eqkeys('已知 $x$、$y$、$z$ 都不為 $0$，$4x=9y$，$3y=2z$，小華求 $x:y:z$：') & eqkeys('已知 $4x=9y$（$x$、$y$ 都不為 $0$），$x:y$ 是哪一個？')
    # 第 2 次複審：延時提示「設 x＝ar…代入三個式子比比看」直接對應唯一的正確理由
    assert hint_leak({'hint': '設 x＝ar…代入三個式子比比看。', 'options': ['不對', '對', '只有在 $x=3$ 時才對'], 'answer': 0,
                      'reason': {'options': ['設 $x=3r$、$y=5r$、$z=4r$ 代入三個式子比較', '看等式的係數和連比的數是不是依序相同', '看三個係數的和'], 'answer': 0}})
    # Codex 首輪：暖身提示卡寫出答案 0.4
    assert re.search(r'(?<![\d.])' + re.escape('0.4') + r'(?![\d])', clean('5÷13 和 5÷12.5＝0.4 差不多'))
    assert ans_facts('已知 $8y=3z$，求 $y:z$（最簡整數比）。', '$3:8$') == {'Pyz:3:8'}
    # Codex 首輪：魔王戰體重題和 a-error 同一組數字（只換情境）
    assert numstruct('甲與乙的體重比是 $3:4$，乙與丙的體重比是 $6:5$')[0] <= numstruct('小明：$x:y=3:4$，$y:z=6:5$；x:y:z＝9:12:10')[0]


def main():
    selftest()
    dump = '--dump' in sys.argv
    tab = lesson_checks(dump)
    hw_items = bank_checks(tab)
    struct_checks()
    name_checks()
    nfig = figure_checks()
    print(f'附圖「?」位置核對 {nfig} 張')
    nfiles = extra_checks()
    print(f'截圖資料夾 {nfiles} 個檔逐一核對是否被引用')
    print(f'課本截圖 {crop_checks()} 張，逐張讀 PDF 範圍內文字檢查有沒有指向解答的字')
    hw_sample(hw_items)
    for n in notes:
        print('△', n)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 1-1 洩答／互給答案自查：{len(hits)} 筆確定問題、{len(notes)} 筆待人工確認；例外 {len(ALLOW)} 筆（附理由）")
    sys.exit(1 if hits else 0)


if __name__ == '__main__':
    main()
