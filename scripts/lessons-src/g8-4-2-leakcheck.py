r"""4-2 洩答自查（只讀檔）：用「未公布」的學生視角模擬平台送給學生的資料，逐頁檢查有沒有給出任何 IRS 的答案。

用法：python -X utf8 scripts/lessons-src/g8-4-2-leakcheck.py

學生視角（照 worker/app.ts 的 sessionView）：刪掉 notes；activity 的 answer、correct、explanation、items 的答案、check、
rubric.reference／graderNotes 都不送；有 steps 又有 IRS 的視覺化只留第 0 步的圖形（lockSteps）。
看得到的內容：標題、內文、條列、來源、截圖 alt、題目、選項、小題、成功標準（criteria.levels）、視覺化第 0 步的文字與說明、
課本截圖裡印出的算式與答案（CROP_TEXT，人工看圖後登記）。
檢查：
1. 每一個 IRS 的答案（數值題每一小題、單選的正確選項）：在同一堂（含暖身）其他頁學生看得到的內容裡，
   - 根式答案：任何一個算式片段的值等於它就算洩漏；
   - 有理數答案：「x＝答案」「□＝答案」「k＝答案」「p＝答案」這種寫法出現就列出，人工判斷（小整數常見，不一定是洩漏）。
2. 半完成範例：公布前學生就看得到全部已完成的步驟，最後一行留「?」。
3. 錯誤分析：公布前看得到同學的每一行做法，最後一行留「?」。
4. 成功標準（criteria.levels）不含數字、算式。
"""
import json
import re
import sys
from pathlib import Path

from sympy import nsimplify, simplify, sqrt, sympify

ROOT = Path(__file__).resolve().parents[2]
LESSONS = [f'g8-4-2{c}' for c in 'abcdef']
# 課本講解框截圖裡印出的式子（人工看圖登記；題目框截圖只有題目，不列）
CROP_TEXT = {
    'sqrt-intro': '$x=\\pm7$ $x=4$ 或 $x=-10$',
    'tiles': '□＝9 $(x+3)^2$',
    'complete-def': '$x^2+6x+9=(x+3)^2$ $x^2-6x+9=(x-3)^2$',
    'method': '$(x+3)^2=5$ $x=-3\\pm\\sqrt{5}$ $x=-3+\\sqrt{5}$',
    'derive-top': '$\\left(\\dfrac{5}{6}\\right)^2$', 'derive-bottom': '$\\left(x+\\dfrac{5}{6}\\right)^2=\\dfrac{13}{36}$ $x=\\dfrac{-5+\\sqrt{13}}{6}$',
    'summary-123': '$x=1+\\sqrt{2}$ $(x-3)^2=12$ $x=3+2\\sqrt{3}$ □＝9 □＝$\\dfrac{49}{4}$',
    'rule': '', 'summary-4': '', 'cases': '', 'formula-box': '', 'neg-a': '', 'ex9-tip': '',
}
# 化簡題：題目本身（√12、√72）的值就等於答案，不算洩漏
SELF_OK = {('g8-4-2a', 'a-recall', '2√3'), ('g8-4-2e', 'e-recall', '6√2')}
# 預測、操作題的答案是「規則」不是數：寫出規則就等於給答案。這些字樣不能出現在課程層級欄位，其他頁出現列給人工確認。
RULES = {
    'g8-4-2a': {'a-predict': [r'兩個解', r'有 ?2 ?個解']},
    'g8-4-2b': {'b-predict': [r'\(m/2\)²', r'一半的平方'], 'b-tiles': [r'\(m/2\)²', r'一半的平方', r'邊長 ?m/2']},
    'g8-4-2c': {'c-predict': [r'\(x＋3\)²＝5'], 'c-balance': [r'同加 ?\(b/2\)²', r'一半的平方']},
    'g8-4-2d': {'d-predict': [r'係數化[成為] ?1', r'化簡為 ?1', r'同乘以 ?1/2', r'先同除'], 'd-cases': [r'k＝0[^，。]*重根', r'k＞0[^。]*k＝0', r'是 ?0 ?只有一個', r'0 只有一個']},
    'g8-4-2e': {'e-predict': [r'x²＋2x＋5'], 'e-cases': [r'c＞4', r'c＝5']},
    'g8-4-2f': {'f-predict': [r'a＜0[^。]*適用', r'公式解也適用'], 'f-scale': [r'同乘以? ?[－−-]4']},
}
# 刻意的配對（預測／操作頁 → 下一頁就是講解）：講解頁寫出規則是預期的；只確定課程層級欄位不能寫
RULE_ALLOW = {
    ('g8-4-2a', 'a-predict', 'a-sqrt'), ('g8-4-2b', 'b-predict', 'b-def'), ('g8-4-2b', 'b-predict', 'b-rule'), ('g8-4-2b', 'b-tiles', 'b-rule'),
    ('g8-4-2c', 'c-predict', 'c-method'), ('g8-4-2d', 'd-predict', 'd-divide'), ('g8-4-2d', 'd-predict', 'd-ex7'),
    ('g8-4-2f', 'f-predict', 'f-ex11'),
}
HIDE = ('answer', 'correct', 'explanation', 'check')


def student_view(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity')
    if a:
        for k_ in HIDE:
            a.pop(k_, None)
        for it in a.get('items', []):
            it.pop('answer', None)
        if a.get('rubric'):
            a['rubric'].pop('reference', None)
            a['rubric'].pop('graderNotes', None)
    it = s.get('interactive')
    if it and it.get('steps') and a:
        it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
        it['steps'] = it['steps'][:1]
    return s


def platform_hints():
    """學生作答表單上平台固定顯示的提示文字（src/main.ts 的 numeric 表單；2026-11-26 複審第 1 項：原本固定寫「例如 2√3、√6/3」）。"""
    src = (ROOT / 'src/main.ts').read_text(encoding='utf8')
    return [h for h in re.findall(r'<p class="muted small-text">([^<$]+)</p>', src) if '答案' in h or '根式' in h]


HINTS = None


def visible(s):
    global HINTS
    if HINTS is None:
        HINTS = platform_hints()
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), *[it['prompt'] for it in a.get('items', [])]]
    if a.get('type') == 'numeric':
        parts += HINTS  # 平台固定提示也算這一頁學生看得到的內容
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [lv['description'] for lv in c['levels']]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    for f in s.get('figures', []):
        parts += [f['alt'], CROP_TEXT.get(f['src'].split('/')[-1].removesuffix('.png'), '')]
    return '\n'.join(p for p in parts if p)


def plainify(t):
    t = t.replace('$', ' ')
    for _ in range(3):
        t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
        t = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', t)
        t = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', t)
    for a_, b_ in [(r'\left', ''), (r'\right', ''), (r'\pm', '+'), ('{', '('), ('}', ')'), ('－', '-'), ('−', '-'), ('＝', '='), ('＋', '+'), ('±', '+')]:
        t = t.replace(a_, b_)
    t = re.sub(r'(\d)√', r'\1*√', t)
    return re.sub(r'√\(?(\d+)\)?', r'sqrt(\1)', t)


def values(t):
    """文字裡所有可以算成數的片段（含根號）。"""
    out = []
    for frag in re.findall(r'[-+0-9()/.* ]*sqrt\(?[0-9]+\)?[-+0-9()/.* sqrt]*', plainify(t)):
        frag = frag.strip().strip('+*/').strip()
        try:
            v = nsimplify(sympify(frag.replace('sqrt', 'sqrt')))
            if v.is_number:
                out.append(v)
        except Exception:  # noqa: BLE001
            pass
    return out


def num(a):
    s = a.replace('√', 'sqrt')
    s = re.sub(r'(\d)sqrt', r'\1*sqrt', s)
    s = re.sub(r'sqrt(\d+)', r'sqrt(\1)', s)
    return nsimplify(sympify(s))


def revealed(s):
    """公布後學生看得到的全部：題目、選項、解析、小題答案、視覺化全部步驟、規準參考解答。"""
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), a.get('answer', ''), *[it.get('answer', '') for it in a.get('items', [])]]
    if a.get('correct'):
        parts += [a['options'][i] for i in a['correct']]
    parts.append(((a.get('rubric') or {}).get('reference', '')))
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', [])
    return chr(10).join(p for p in parts if p)


def _dup():
    import importlib.util
    sp = importlib.util.spec_from_file_location('g842dup', ROOT / 'scripts/quiz-src/g8-4-2-dupcheck.py')
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def eqvals(D, text):
    """文字裡「＝」右邊（或左邊）單獨是一個數的值（LaTeX 與 Unicode 都算）。"""
    out = []
    pieces = [D.clean(s) for s in re.findall(r'\$([^$]+)\$', text or '')]
    pieces += [D.clean(s) for s in re.findall(r'[-+0-9()/.x ＝＋−－]*＝[-+0-9()/.x ＝＋−－]*', re.sub(r'\$[^$]+\$', ' ', text or ''))]
    for pc in pieces:
        if '=' not in pc:
            continue
        for part in pc.split('='):
            e = D.parse(part)
            if e is not None and e.is_number:
                out.append(nsimplify(e))
    return out


def after_reveal(notes_):
    """第 i 頁公布後看得到的內容，不能給出第 j＞i 頁 IRS 的答案（2026-11-26 第 3 次複審的規則）。
    根式答案：值相同就算；有理數答案：第 j 頁問的方程式也出現在第 i 頁公布後的內容，而且寫出「＝答案」才算（只有其一列給人工確認）。"""
    D = _dup()
    hits = []
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = ROOT / f'content/warmups/{lid}.json'
        slides = (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']
        rev = [revealed(s) for s in slides]
        rkeys = [D.keys(r) for r in rev]
        for j, sj in enumerate(slides):
            a = sj.get('activity') or {}
            if a.get('type') != 'numeric':
                continue
            asked = D.keys(D.asked_text(sj))
            answers = [it['answer'] for it in a.get('items', [])] or [a['answer']]
            prompts = [it['prompt'] for it in a.get('items', [])] or [a['prompt']]
            for ans, pr in zip(answers, prompts):
                v = num(ans)
                ak = D.keys(pr) or asked or D.keys(visible(sj))
                for i in range(j):
                    si = slides[i]
                    if '√' in ans:
                        if any(simplify(u - v) == 0 for u in values(rev[i])):
                            hits.append(f'{lid}：{si["id"]} 公布後的內容給出後面 {sj["id"]} 的答案 {ans}')
                        continue
                    shown = any(u == v for u in eqvals(D, rev[i]))
                    share = ak & rkeys[i]
                    if share and shown:
                        hits.append(f'{lid}：{si["id"]} 公布後寫出 {sj["id"]} 問的式子 {sorted(map(str, share))[0]} 和答案 {ans}')
                    elif shown and (not v.is_Integer or abs(v) >= 10):
                        notes_.append(f'{lid}：{si["id"]} 公布後寫出「＝{ans}」，等於後面 {sj["id"]} 的答案（式子不同，人工確認）')
                    elif share:
                        notes_.append(f'{lid}：{si["id"]} 公布後出現 {sj["id"]} 問的式子（沒寫出答案 {ans}，人工確認）')
    return hits


def unused_assets(asset_dir, texts):
    """第 3 次複審：素材資料夾裡每個檔都必須被課程（課程、暖身）引用；撤下的截圖要刪掉。"""
    blob = '\n'.join(texts)
    return sorted(f.name for f in Path(asset_dir).iterdir() if f.is_file() and f.name not in blob)


def computed_hits(s):
    """第 3 次複審（c-balance）：視覺化文字裡「會算的模板」{含運算的式子}，拉到某個參數值時直接算出 IRS 答案，就是在圖上給答案。
    只看單一數值答案的頁；裸參數 {n} 是學生自己拉的數，不算。"""
    a = s.get('activity') or {}
    it = s.get('interactive') or {}
    if a.get('type') != 'numeric' or not it.get('params'):
        return []
    answers = [i_['answer'] for i_ in a.get('items', [])] or [a.get('answer')]
    if len(answers) != 1 or answers[0] is None or '√' in answers[0]:
        return []
    v = num(answers[0])
    pars = it['params']
    out = []
    for sh in it.get('shapes', []):
        for src in re.findall(r'\{([^{}]+)\}', str(sh.get('text', ''))):
            if src.strip() in {p_['id'] for p_ in pars} or not re.search(r'[-+*/]', src):
                continue
            p0 = pars[0]
            k = p0['min']
            while k <= p0['max'] + 1e-9:
                env = {p_['id']: p_.get('value', p_['min']) for p_ in pars}
                env[p0['id']] = k
                try:
                    val = sympify(src.replace('^', '**'), locals=env).subs(env)
                except Exception:  # noqa: BLE001
                    break
                if val.is_number and simplify(val - v) == 0:
                    out.append(f'{s["id"]} 的視覺化文字「{{{src}}}」在 {p0["id"]}＝{k} 時直接顯示答案 {answers[0]}')
                    break
                k += p0.get('step', 1)
    return out


def selftest():
    # 回歸：c-balance 舊版 {-9+n} 拉到 16 會顯示 7；新版 -9+{n} 不算
    old = {'id': 'x', 'activity': {'type': 'numeric', 'items': [{'answer': '7'}]},
           'interactive': {'params': [{'id': 'n', 'min': 0, 'max': 24, 'step': 1, 'value': 0}], 'shapes': [{'type': 'text', 'text': '$(x+4)^2={-9+n}$'}]}}
    assert computed_hits(old)
    old['interactive']['shapes'][0]['text'] = '$(x+4)^2=-9+{n}$'
    assert not computed_hits(old)
    # 回歸：撤下的 self2.png 留在資料夾就要報
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'self1.png').write_bytes(b'')
        (Path(d) / 'self2.png').write_bytes(b'')
        assert unused_assets(d, ['/lesson-assets/g8-4-2/self1.png']) == ['self2.png']


def main():
    selftest()
    hits, notes_ = [], []
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = ROOT / f'content/warmups/{lid}.json'
        slides = (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']
        views = {s['id']: visible(student_view(s)) for s in slides}
        # 課程層級欄位（標題、副標、說明、學習目標）一開課就送給學生：當作一個看得到的「頁面」一起比對（數值答案與規則型答案）
        views['〔課程說明〕'] = chr(10).join([les.get('title', ''), les.get('subtitle', ''), les.get('description', ''), *les.get('objectives', [])])
        for sid_, pats in RULES.get(lid, {}).items():
            for sid, text in views.items():
                if (lid, sid_, sid) in RULE_ALLOW:
                    continue
                if sid == sid_:  # 本頁：除了 IRS 題目本身，其他文字（內文、來源、圖說、截圖）也不能寫出規則（Codex 首輪第 4 項）
                    me = next(x_ for x_ in slides if x_['id'] == sid_)
                    text = text.replace((me.get('activity') or {}).get('prompt', ''), '')
                    for o_ in (me.get('activity') or {}).get('options', []):
                        text = text.replace(o_, '')
                for pt_ in pats:
                    if re.search(pt_, text):
                        (hits if sid in ('〔課程說明〕', sid_) else notes_).append(f'{lid}：{sid_} 的答案（規則「{pt_}」）出現在 {sid}')
        for s in slides:
            a = s.get('activity') or {}
            answers = []
            if a.get('type') == 'numeric':
                answers = [it['answer'] for it in a.get('items', [])] or [a['answer']]
            for ans in answers:
                v = num(ans)
                for sid, text in views.items():
                    if sid == s['id'] and '√' not in ans:
                        if not (v.is_Integer and abs(v) < 10):
                            own = student_view(s)
                            own_txt = chr(10).join([own.get('title', ''), own.get('body', ''), own.get('source', ''), *own.get('bullets', []),
                                                    (own.get('interactive') or {}).get('caption', ''), *[f['alt'] for f in own.get('figures', [])]])
                            if re.search(r'(?<![0-9/.])' + re.escape(ans.replace('-', '−')) + r'(?![0-9/.])', own_txt.replace('-', '−')) or any(u == v for u in eqvals(_dup(), own_txt)):
                                hits.append(f'{lid}：{s["id"]} 的答案 {ans} 寫在本頁的內文／來源／圖說')
                        continue
                    if '√' in ans:  # 根式答案：同一頁（公布前）也不能出現
                        if sid == s['id'] and (lid, sid, ans) in SELF_OK:
                            continue
                        if any(simplify(u - v) == 0 for u in values(text)):
                            hits.append(f'{lid}：{s["id"]} 的答案 {ans} 出現在 {sid}')
                    else:
                        pat = re.escape(ans.replace('-', '−'))
                        t2 = plainify(text).replace('-', '−').replace(' ', '')
                        if re.search(rf'(?:x|□|k|p|q|m)=(?:{pat}|{re.escape(ans)})(?![0-9/])', t2):
                            notes_.append(f'{lid}：{s["id"]} 的答案 {ans} 以「＝{ans}」出現在 {sid}（人工確認）')
            if a.get('type') == 'single' and a.get('correct'):
                good = a['options'][a['correct'][0]]
                for sid, text in views.items():
                    if sid != s['id'] and good in text and len(good) > 3:
                        notes_.append(f'{lid}：{s["id"]} 的正確選項「{good}」出現在 {sid}（人工確認）')
            if s['id'].endswith(('-faded', '-error')):
                vs = student_view(s)
                lines = [sh['text'] for sh in vs['interactive']['shapes'] if sh['type'] == 'text']
                if len(lines) != len(s['interactive']['shapes']) or not re.search('[?？]', lines[-1]):
                    hits.append(f'{lid}：{s["id"]} 公布前看不到全部步驟，或最後一行沒有留空')
            for c in (a.get('rubric') or {}).get('criteria', []):
                for lv in c['levels']:
                    if re.search(r'[0-9x²√＝=±]', lv['description']):
                        hits.append(f'{lid}：{s["id"]} 的成功標準含算式：{lv["description"]}')
    hits += after_reveal(notes_)
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        for s in les['slides']:
            hits += [f'{lid}：{h}' for h in computed_hits(s)]
    texts = [(ROOT / f'content/{k}/{lid}.json').read_text(encoding='utf8') for lid in LESSONS for k in ('lessons', 'warmups')
             if (ROOT / f'content/{k}/{lid}.json').exists()]
    for f in unused_assets(ROOT / 'public/lesson-assets/g8-4-2', texts):
        hits.append(f'素材 public/lesson-assets/g8-4-2/{f} 沒有被任何頁引用（撤下的截圖要刪掉，crop 腳本與 boxes.json 也要移除）')
    for n in notes_:
        print('△', n)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 洩答自查：{len(hits)} 筆確定洩漏、{len(notes_)} 筆待人工確認")
    sys.exit(1 if hits else 0)


if __name__ == '__main__':
    main()
