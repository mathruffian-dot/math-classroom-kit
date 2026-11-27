"""4-3 的「互給答案」與「洩答」檢查（只讀檔，不寫入）。仿 g8-4-1-dupcheck.py，比對單位改成「方程式」與「情境數字」。

用法：python -X utf8 scripts/quiz-src/g8-4-3-dupcheck.py（需要 sympy；先跑過課程、題庫、魔王戰、作業產生器）

一、方程式：從學生看得到的文字抽出每一個 $…$ 裡的等式（含 x(x-4)=120-3、(24-x)(12-x)=189、180(180-x)=x^2、
    中文算式裡的全形符號），移項後是 x 的二次式（有理係數）才算；整理成首項為正、係數互質（2x²−6x＝0 和 x²＝3x 算同一個）。
    課程每一格數值答案的方程式另外從 scripts/lessons-src/g8-4-3-checks.json 讀（不靠文字）。
二、情境數字：應用題的題幹去掉 x 的式子後，剩下的數字集合（至少 3 個數）一樣，就算同一題（換了說法也抓得到）。
檢查：
1. 同一份課後檢核，不同題位不共用方程式或情境；三堂之間也不行（單元總測驗混著抽）。
2. 課堂頁面（學生在公布前看得到的部分，模擬 worker/app.ts 的 sessionView：有步驟的頁只留第 0 步）不能出現
   同一堂課後檢核、魔王戰新增題的方程式或情境。
3. 同一堂的每一個 IRS：它的方程式與答案不能出現在同一堂「其他頁」學生看得到的內容（後頁給前頁答案、前頁給後頁答案）。
   答案數字逐頁列出出現的位置（數字 ≥10 或小數才算，太小的數到處都有），人工看過的放在 REVIEWED。
4. 魔王戰一般題兩兩不共用方程式或情境；分析題寫到的方程式不能是一般題要問的。
5. 回家作業不同題位不共用方程式或情境（同卷互給答案；整節作業混三課，所以三課一起比）。
題目只算題幹、正確選項與解析（錯誤選項的方程式不會洩漏它自己的解）；頁面算學生看得到的全部文字。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Poly, Rational, expand, lcm, nsimplify, solve, symbols, sympify
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

x = symbols('x')
TR = standard_transformations + (implicit_multiplication_application,)
ROOT = Path(__file__).resolve().parents[2]
LESSONS = ['g8-4-3a', 'g8-4-3b', 'g8-4-3c']
bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def clean(m):
    for _ in range(3):
        m = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', m)
    m = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', m)
    m = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', m)
    for a, b in [(r'\cdot', '*'), (r'\times', '*'), (r'\div', '/'), (r'\left', ''), (r'\right', ''), (r'\ ', ''), (r'\,', ''), ('[', '('), (']', ')'),
                 ('^', '**'), ('−', '-'), ('－', '-'), ('＋', '+'), ('×', '*'), ('＝', '='), ('（', '('), ('）', ')'), ('²', '**2'), ('{', '('), ('}', ')')]:
        m = m.replace(a, b)
    return m


def norm(e):
    p = Poly(expand(e), x)
    cs = p.all_coeffs()
    den = lcm([sympify(c).q for c in cs])
    p = Poly(expand(p.as_expr() * den), x)
    c = p.content() * (1 if p.LC() > 0 else -1)
    return expand(p.as_expr() / c)


def parse(s):
    s = s.strip()
    if not s or '\\' in s or re.search(r'[^-+*/()0-9x. sqrt]', s):
        return None
    try:
        e = parse_expr(s, transformations=TR, local_dict={'x': x})
    except Exception:
        return None
    return e if not (e.free_symbols - {x}) else None


def eqs(t):
    out = set()
    for m in re.findall(r'\$([^$]+)\$', t or '') + re.findall(r'[0-9x(（][0-9x()（）＋+\-−×*²^ ]*[＝=][0-9x()（）＋+\-−×*²^ ]+', t or ''):
        parts = clean(m).split('=')
        for l_, r_ in zip(parts, parts[1:]):
            Lh, Rh = parse(l_), parse(r_)
            if Lh is None or Rh is None:
                continue
            e = expand(Lh - Rh)
            if e != 0 and e.free_symbols == {x} and e.is_polynomial(x) and Poly(e, x).degree() == 2 and all(cc.is_rational for cc in Poly(e, x).all_coeffs()):
                out.add(norm(e))
    return out


def scen(stem):
    """情境數字：去掉 $…$ 裡含 x 的式子後，題幹的數字集合。"""
    t = re.sub(r'\$[^$]*x[^$]*\$', ' ', stem or '')
    nums = tuple(sorted(set(re.findall(r'\d+(?:\.\d+)?', t))))
    return nums if len(nums) >= 3 else None


def quiz_text(v):
    return '\n'.join([v['stem'], v['options'][v.get('answer', 0)], v.get('explanation', '')])


def visible(s):
    """學生在公布前看得到的內容（模擬 sessionView：有 IRS 且有步驟的頁，只留第 0 步的圖形與第 1 句說明）。"""
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', []), *[f.get('alt', '') for f in s.get('figures', [])]]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), *[it['prompt'] for it in a.get('items', [])]]
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [lv['description'] for lv in c.get('levels', [])]
    it = s.get('interactive') or {}
    shapes, steps = it.get('shapes', []), it.get('steps', [])
    if steps and a:
        shapes = [sh for sh in shapes if (sh.get('step') or 0) == 0]
        steps = steps[:1]
    parts += [sh.get('text', '') for sh in shapes] + steps + [it.get('caption', '')] + [r.get('label', '') for r in it.get('readouts', [])]
    return '\n'.join(p for p in parts if p)


quizzes = {l: json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8')) for l in LESSONS}
lessons = {l: json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8')) for l in LESSONS}
raid = json.loads((ROOT / 'content/raids/g8-4-3c.json').read_text(encoding='utf8'))
homework = {l: json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8')) for l in LESSONS}
checks = json.loads((ROOT / 'scripts/lessons-src/g8-4-3-checks.json').read_text(encoding='utf8'))

# 1：題庫內、跨堂
owner, sown = {}, {}
for l in LESSONS:
    for s in quizzes[l]['slots']:
        for k, v in enumerate(s['variants'], 1):
            tag = (l, s['id'])
            for e in eqs(quiz_text(v)):
                prev = owner.get(e)
                if prev and prev[:2] != tag:
                    fail(f'{l}-{s["id"]}-{k} 和 {prev[0]}-{prev[1]}-{prev[2]} 共用 ${e}=0$')
                owner.setdefault(e, (l, s['id'], k))
            sc = scen(v['stem'])
            if sc:
                prev = sown.get(sc)
                if prev and prev[:2] != tag:
                    fail(f'{l}-{s["id"]}-{k} 和 {prev[0]}-{prev[1]}-{prev[2]} 情境數字相同 {sc}')
                sown.setdefault(sc, (l, s['id'], k))

# 2：頁面 vs 同一堂題庫、魔王戰新增題
general = [it for k in ('attack', 'shield', 'ultimate') for it in raid['pools'][k]]
new_ids = {it['id'] for it in general if int(it['id'].rsplit('-', 1)[1]) >= 4}
raid_eq, raid_sc = {}, {}
for it in general:
    for e in eqs(quiz_text(it)):
        if e in raid_eq and raid_eq[e] != it['id']:
            fail(f'魔王戰 {it["id"]} 和 {raid_eq[e]} 共用 ${e}=0$')
        raid_eq.setdefault(e, it['id'])
    sc = scen(it['stem'])
    if sc:
        if sc in raid_sc and raid_sc[sc] != it['id']:
            fail(f'魔王戰 {it["id"]} 和 {raid_sc[sc]} 情境數字相同 {sc}')
        raid_sc.setdefault(sc, it['id'])
for l in LESSONS:
    qe, qs = {}, {}
    for s in quizzes[l]['slots']:
        for k, v in enumerate(s['variants'], 1):
            for e in eqs(quiz_text(v)):
                qe.setdefault(e, f'{l}-{s["id"]}-{k}')
            if scen(v['stem']):
                qs.setdefault(scen(v['stem']), f'{l}-{s["id"]}-{k}')
    for e, i in raid_eq.items():
        if i in new_ids:
            qe.setdefault(e, i)
    for sc, i in raid_sc.items():
        if i in new_ids:
            qs.setdefault(sc, i)
    for sl in lessons[l]['slides']:
        full = '\n'.join([visible(sl)] + [sh.get('text', '') for sh in (sl.get('interactive') or {}).get('shapes', [])])
        for e in eqs(full) & set(qe):
            fail(f'{l}:{sl["id"]} 出現題庫 {qe[e]} 的 ${e}=0$')
        for piece in [sl.get('body', ''), (sl.get('activity') or {}).get('prompt', '')] + [it['prompt'] for it in (sl.get('activity') or {}).get('items', [])]:
            if scen(piece) in qs:
                fail(f'{l}:{sl["id"]} 的情境數字和 {qs[scen(piece)]} 相同')

# 3：同一堂各頁互給答案
#   公布前：每一頁學生看得到的內容（visible）不能給出同一堂其他頁 IRS 的方程式或答案。
#   公布後：第 i 頁公布後多出來的內容（解析、正解選項、完整的步驟與圖形文字）不能給出之後各頁（j > i）IRS 的方程式或答案。
#   填空題（□）另外檢查：其他頁不能寫出同一個恆等式（例如 3x²＋2 的展開被後頁直接列出）。
#   答案數字：所有大小都比對，列出出現的位置供人工確認（REVIEWED 記錄看過、確定是不同題目的巧合）。
def revealed(s):
    a = s.get('activity') or {}
    it = s.get('interactive') or {}
    parts = [visible(s), a.get('explanation', '')]
    parts += [a['options'][k] for k in (a.get('correct') or [])]
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', [])
    return '\n'.join(p for p in parts if p)


def identities(t):
    """學生看得到的 $左＝右$（兩邊都是 x 的多項式）。"""
    out = []
    for m in re.findall(r'\$([^$]+)\$', t or ''):
        parts = clean(m).split('=')
        for l_, r_ in zip(parts, parts[1:]):
            Lh, Rh = parse(l_), parse(r_)
            if Lh is not None and Rh is not None:
                out.append((expand(Lh), expand(Rh)))
    return out


REVIEWED = set()
for l in LESSONS:
    slides = lessons[l]['slides']
    order = {s['id']: k for k, s in enumerate(slides)}
    vis = {s['id']: visible(s) for s in slides}
    rev = {s['id']: revealed(s) for s in slides}
    for s in slides:
        if '教學眉批' in vis[s['id']]:
            fail(f'{l}:{s["id"]} 學生看得到的文字有「教學眉批」（教學提示要放 notes）')
    for c in checks:
        sid = c['id'].split('#')[0].rsplit('-q', 1)[0]
        if not sid.startswith(l[-1] + '-'):
            continue
        texts = [(o, vis[o], '公布前') for o in vis if o != sid] + [(o, rev[o], '公布後') for o in rev if order[o] < order[sid]]
        if c['kind'] == 'word':
            e = norm(sympify(c['lhs'], locals={'x': x}) - sympify(c['rhs'], locals={'x': x}))
            for o, t, when in texts:
                if e in eqs(t):
                    fail(f'{l}:{o}（{when}）寫出了 {c["id"]} 的方程式 ${e}=0$')
        if c['kind'] == 'fill':
            lhs = expand(sympify(c['lhs'], locals={'x': x}))
            for o, t, when in texts:
                for Lh, Rh in identities(t):
                    if expand(Lh - Rh) == 0 and (expand(Lh - lhs) == 0 or expand(Rh - lhs) == 0):
                        fail(f'{l}:{o}（{when}）寫出了 {c["id"]} 的恆等式')
        ans = c['answer']
        # 只看「寫成結果」的數：＝N、是 N、約 N、≈N，或 N 後面接單位（指數、係數裡的數字不算，太吵）
        num = re.escape(ans.lstrip('-'))
        pat = re.compile(rf'(?:(?:=|＝|是|約|approx|≈)\s*\$?\s*-?{num}(?![\d.])|(?<![\d.^]){num}\$?\s*(?:公尺|公分|元|人|個|歲|枝|顆|包|杯|盒|本|瓶|片)(?![\d.]))')
        for o, t, when in texts:
            if pat.search(t) and (sid, ans, o) not in REVIEWED:
                print(f'  ? {l}:{o}（{when}）出現數字 {ans}（{c["id"]} 的答案）')

# 3b：操作題（manipulate）的解集合、單選的正解運算式也納入跨頁比對（複審意見）
#   - 操作題的 check（x==a || x==b）是正解集合 S：其他頁（公布前全部、公布後之前各頁）寫出的二次方程式，
#     只要它的解包含 S 的全部元素，就算給出操作題的答案（例：前頁寫 x²＝49、x＝±7，後頁操作題接受 ±7）。
#   - 有正解的單選，正解若是 x 的式子：其他頁的圖形文字、讀數、顯示條件裡的運算式（學生資料都收得到）不能和它等價。
def raw_exprs(s):
    it = s.get('interactive') or {}
    out = [r.get('expr', '') for r in it.get('readouts', [])]
    for sh in it.get('shapes', []):
        out += re.findall(r'\{([^{}]+)\}', sh.get('text', '') or '')
        out += [sh.get('show', '')] if sh.get('show') else []
        for k in ('x', 'y', 'w', 'h'):
            if isinstance(sh.get(k), str):
                out.append(sh[k])
    res = []
    for e in out:
        for part in re.split(r'==|!=|<=|>=|<|>|&&|\|\|', e or ''):
            try:
                v = sympify(part.replace('^', '**'), locals={'x': x})
            except Exception:
                continue
            if v.free_symbols == {x}:
                res.append(expand(v))
    return res


for l in LESSONS:
    slides = lessons[l]['slides']
    for j, sl in enumerate(slides):
        a = sl.get('activity') or {}
        if a.get('type') == 'manipulate' and a.get('check'):
            S = {Rational(v) for v in re.findall(r'x\s*==\s*(-?\d+)', a['check'])}
            for i, o in enumerate(slides):
                if i == j:
                    continue
                for t, when in ((visible(o), '公布前'),) + (((revealed(o), '公布後'),) if i < j else ()):
                    for e in eqs(t):
                        rs = {nsimplify(r) for r in solve(e, x)}
                        if S and S <= rs:
                            fail(f'{l}:{o["id"]}（{when}）的方程式 ${e}=0$ 給出了操作題 {sl["id"]} 的答案 {sorted(S)}')
                        elif S & rs:
                            print(f'  ? {l}:{o["id"]}（{when}）的方程式 ${e}=0$ 的解 {sorted(rs)} 和操作題 {sl["id"]} 可送出的值 {sorted(S)} 有交集——人工確認')
        if a.get('type') == 'single' and a.get('correct'):
            opt = plain_opt = re.sub(r'[$\s]', '', a['options'][a['correct'][0]])
            try:
                ref = expand(sympify(re.sub(r'(\d)x', r'\1*x', re.sub(r'(\d)\(', r'\1*(', plain_opt)).replace(')(', ')*(').replace('^', '**'), locals={'x': x}))
            except Exception:
                ref = None
            if ref is not None and ref.free_symbols == {x}:
                for o in slides:
                    if o is not sl and any(expand(e - ref) == 0 for e in raw_exprs(o)):
                        fail(f'{l}:{o["id"]} 的學生資料（圖形運算式）等價於 {sl["id"]} 的正解 {a["options"][a["correct"][0]]}')

# 4：分析題
for it in raid['pools']['analysis']:
    for e in eqs(it['stem'] + '\n' + it['explanation']) & set(raid_eq):
        fail(f'分析題 {it["id"]} 寫到一般題 {raid_eq[e]} 的 ${e}=0$')

# 5：作業同卷（整節作業會混三課，所以三課一起比）
seen, ssc = {}, {}
for l in LESSONS:
    for s in homework[l]['slots']:
        for k, v in enumerate(s['variants'], 1):
            for e in eqs(v['stem'] + '\n' + v['solution']):
                if e in seen and seen[e][0] != (l, s['id']):
                    fail(f'作業 {l}-{s["id"]}-{k} 和 {seen[e][0]}-{seen[e][1]} 共用 ${e}=0$')
                seen.setdefault(e, ((l, s['id']), k))
            sc = scen(v['stem'])
            if sc:
                if sc in ssc and ssc[sc][0] != (l, s['id']):
                    fail(f'作業 {l}-{s["id"]}-{k} 和 {ssc[sc][0]}-{ssc[sc][1]} 情境數字相同 {sc}')
                ssc.setdefault(sc, ((l, s['id']), k))

# 6：課程層級欄位（title、subtitle、description、objectives 也會送到學生端）不能給出任何 IRS 的方程式或答案
def nums(t):
    return {str(Rational(m)) for m in re.findall(r'-?\d+(?:\.\d+)?', (t or '').replace('−', '-'))}


from sympy import Rational  # noqa: E402

for l in LESSONS:
    les = lessons[l]
    head = '\n'.join([les.get('title', ''), les.get('subtitle', ''), les.get('description', ''), *les.get('objectives', [])])
    hn = nums(re.sub(r'\d-\d|（\d）', ' ', head))  # 單元代號「4-3」與堂次「（1）」不算題目的數字
    for c in checks:
        if not c['id'].startswith(l[-1] + '-'):
            continue
        if c['kind'] == 'word':
            e = norm(sympify(c['lhs'], locals={'x': x}) - sympify(c['rhs'], locals={'x': x}))
            if e in eqs(head):
                fail(f'{l} 課程層級文字寫出 {c["id"]} 的方程式')
        if str(Rational(c['answer'])) in hn:
            fail(f'{l} 課程層級文字出現 {c["id"]} 的答案 {c["answer"]}')
    for s in les['slides']:
        a = s.get('activity') or {}
        for i in a.get('correct', []) or []:
            opt = re.sub(r'[$\s]', '', a['options'][i])
            if opt and opt in re.sub(r'[$\s]', '', head):
                fail(f'{l} 課程層級文字出現 {s["id"]} 的正解選項 {a["options"][i]}')
        if a.get('check'):
            for v in re.findall(r'==\s*(-?\d+)', a['check']):
                if v in hn:
                    fail(f'{l} 課程層級文字出現 {s["id"]} 的操作答案 {v}')
    print(f'  課程層級 {l}：{head.replace(chr(10), " ／ ")}')

# 7：回家作業用平台的 pickItems 實際抽卷（每堂各 2000 張＋整節 2000 張），規則見 scripts/lessons-src/g8-4-3-hwsample.mjs
import subprocess  # noqa: E402
import tempfile  # noqa: E402

info = {}
for l in LESSONS:
    for s in homework[l]['slots']:
        for k, v in enumerate(s['variants']):
            is_eq_answer = '整理成' in v['answer']  # 「列出方程式」題：答案是方程式，不是數
            info[f'{l}:{s["id"]}#{k}'] = dict(
                eq=sorted(str(e) for e in eqs(v['stem'] + '\n' + v['solution'])),
                give=sorted(nums(re.sub(r'\$[^$]*x[^$]*\$', ' ', v['stem']))),
                ans=[] if is_eq_answer else sorted(nums(v['answer'].split('答：')[-1])),
            )
with tempfile.TemporaryDirectory() as td:
    kp = Path(td) / 'hwinfo.json'
    kp.write_text(json.dumps(info, ensure_ascii=False), encoding='utf8')
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-4-3-hwsample.mjs'), '2000', str(kp)], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip())
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷互給答案（見上）' + res.stderr.strip()[:300])

print(f"{'✓' if not bad else '✗'} 4-3 互給答案／洩答檢查：{bad} 筆")
sys.exit(1 if bad else 0)
