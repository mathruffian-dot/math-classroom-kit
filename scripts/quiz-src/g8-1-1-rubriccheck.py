r"""1-1 短答／畫布題的評量規準檢查（只讀檔；照 g8-4-1-rubriccheck.py 的規則改寫成 1-1 的版本）。

用法：python -X utf8 scripts/quiz-src/g8-1-1-rubriccheck.py

公開規準（criteria 的等級描述）在作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）公布後才給，
兩者都會送進 AI 批改提示（worker/ai.ts），所以必須一致：
R1 批改提醒一律寫成「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；向度要存在，分數要是那個向度的某一個等級，
   括號裡的描述要和公開規準逐字相同。
R2 不矛盾：同一個向度裡，同一個作答舉例不能出現兩個分數；每個向度都要有滿分的舉例。
R3 公開等級描述不可含算式、數字或答案（等級會送給學生）；也不可含判斷結論（能／不能、對／錯、漏掉……）。
R4 只重述題幹已告知的事實給 0 分：題目要學生「圈出錯誤」（已告知有錯），find 向度必須明定「只寫「算錯了」」這一段是 0 分；
   任何給分的舉例都不能只是「錯了／算錯了／有錯」。
R5 只由題幹或同頁原字組成的字面作答（「只寫「…」」）必須是 0 分。
R6 結論必須正確：錯誤分析的參考解答要寫出正確的值（由 SymPy 算出），給分（＞0）的舉例不可寫出同學原本的錯誤結果；
   出場券的滿分舉例裡寫出的等式都要成立。
R7 公開滿分要求「驗算」「舉例」「數字」時，每一個滿分舉例都要實際做到（有驗算的算式、有具體的數）。
R8（第 1 次審核新增）要學生自己舉例的題目，給分的舉例不能用同一堂視覺化已示範過的數字（照抄示範給 0 分）；
   R6 也擴充成所有給分（＞0）的舉例裡的等式都要成立。
R10～R12 見下方程式內的說明（第 2、3 次複審）。
R13（第 4 次複審，照 4-1 的 R12）出場券的每一個給分舉例，都要含學生在本題自己算出、而且本堂任何頁都沒出現過的式子。
R14（第 4 次複審）舉例括號裡標的錯誤類型（少了幾項、大小說反、加總算錯），要寫在同一級的公開描述裡，別的分數不能也符合。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Rational, nsimplify, sympify

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ['g8-1-1a', 'g8-1-1b', 'g8-1-1c', 'g8-1-1d']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '會漏', '不會', '漏掉', '一定', '不可能', '可能是']
RESTATE = re.compile(r'^只寫「(算)?錯了」|^只寫「有錯」|^只寫「不對」')
# 錯誤分析：同學的錯誤結果、正確的值（SymPy 由原題算）
ERRORS = {
    'a-error-q': ('1942', '19*102'),
    'b-error-q': ('2604', '52**2'),
    'c-error-q': ('1519', '39**2'),
    'd-error-q': ('1598', '38*42'),
}
bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def segments(notes):
    return [x.strip() for x in (notes or '').rstrip('。').split('；') if x.strip()]


def eq_ok(text):
    """舉例裡的數字等式（只含數字與 ＋−×÷²() 的「a＝b＝c」）都要成立。"""
    t = text.replace('＋', '+').replace('−', '-').replace('×', '*').replace('÷', '/').replace('²', '**2').replace('＝', '=').replace(')(', ')*(')
    for chain in re.findall(r'[\d.()+\-*/ ]+(?:\*\*2)?(?:\s*=\s*[\d.()+\-*/ ]+(?:\*\*2)?)+', t):
        parts = [p.strip() for p in chain.split('=') if p.strip()]
        try:
            vals = [nsimplify(sympify(p, rational=True)) for p in parts]
        except Exception:
            continue
        if len(set(vals)) > 1:
            return chain
    return None


def norm_eq(t):
    """選項或舉例裡的算式正規化：去 $、空白，LaTeX→全形符號，＝＋ 的正號去掉。"""
    t = (t or '').replace('$', '').replace('\\times', '×').replace(' ', '').replace('-', '−').replace('+', '＋').replace('=', '＝').replace('^2', '²')
    return t.replace('＝＋', '＝')


def copies_option(ex, pub_opts):
    """舉例的內容（去掉「寫出／只寫出」開頭、第一個「，」之後的補充）若和某個公開選項相同，回傳那一頁。"""
    body = re.sub(r'^(只寫出|寫出|只寫)\s*', '', ex).split('，')[0]
    body = re.sub(r'（[^）]*）$', '', body)
    nb = norm_eq(body)
    return next((sid for o, sid in pub_opts if nb and nb == o), None)


assert copies_option('寫出 (−b)×(−b)＝b²，但沒有說明中間項怎麼來', [(norm_eq(r'$(-b)\times(-b)=+b^2$'), 'c-derive')]) == 'c-derive', '回歸：第 3 次複審 c-exit 的 1 分示例'


def diff_ok(top):
    return not re.search(r'相差|差多少', top) or '正確算出相差' in top


assert not diff_ok('選一組數字，兩邊都正確算出來並比較差多少'), '回歸：第 3 次複審 b-exit 兩邊對、差值錯可以拿滿分'


def mixed_ok(levels):
    zero = next((lv['description'] for lv in levels if lv['score'] == 0), '')
    for lv in levels:
        if lv['score'] > 0 and '其中一' in lv['description'] and re.search(r'有錯|算錯', zero) and '算錯' not in lv['description']:
            return False
    return True


assert not mixed_ok([{'score': 0, 'description': '沒有驗證，或算出的值有錯'}, {'score': 1, 'description': '選一組數字，正確算出其中一邊，但沒有算另一邊或沒有比較'}]), '回歸：第 2 次複審 b-exit 的 0、1 分重疊'


def both_found(ex):
    return bool(re.search(r'a＝\(', ex) and re.search(r'b＝\(', ex))


assert not both_found('寫出 71×69，a＝(71＋69)÷2＝70，b＝1，70²−1²＝4899'), '回歸：第 1 次複審 d-exit 滿分示例只算 a'
assert eq_ok('只寫出 (3＋2)²＝20') is not None, '回歸：第 1 次複審 b-exit「只算錯一邊」要被等式檢查抓到（不能列 1 分）'
# ───────── R13（第 4 次複審，照 4-1 的 R12）：出場券的給分只給學生自己算出的式子 ─────────
# 整堂資料一開課就送到學生端，前面各頁（含公布後的解析、全部步驟、截圖說明）都看得到。
# 所以出場券（與自我解釋頁）的每一個給分舉例（＞0 分），都必須含至少一個「學生自己算出來」的式子：
# 含「＝」與數字、至少 4 個字，而且不在題幹、本頁作答前文字、課程欄位，也不在本堂任何其他頁。只寫方法、說明或照抄別頁的式子，最多 0 分。
RECALL_PHASES = ('出場券', '自我解釋')
PUNCT = re.compile(r'[\s「」『』，。、？！：；,.?!:;]')
MATH_TOK = re.compile(r'[0-9a-zA-Z()²＋−×÷/＝≠]+')


def pnorm(t):
    return PUNCT.sub('', t or '')


def tex_to_plain(t):
    t = (t or '').replace('$', '').replace('\\times', '×').replace('\\square', '□').replace('\\ ', '').replace('^2', '²').replace('^{2}', '²')
    t = t.replace('\\left', '').replace('\\right', '').replace('\\,', '')
    return t.replace('=', '＝').replace('+', '＋').replace('-', '−')


def tok_in(k, t):
    pre = r'(?<![0-9a-z])' if k[:1].isalnum() else ''
    post = r'(?![0-9/])' if k[-1:].isalnum() else ''
    return re.search(pre + re.escape(k) + post, t)


def positive_part(ex):
    """作答舉例裡「但沒有／沒有……」之後是評語（缺了什麼），不是作答內容。"""
    return re.split(r'，?但?沒有|，?也沒有', ex)[0]


def all_strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from all_strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from all_strings(v)


def other_text(sl):
    a = sl.get('activity') or {}
    it = sl.get('interactive') or {}
    parts = [sl.get('eyebrow', ''), sl.get('title', ''), sl.get('body', ''), sl.get('source', ''), *(sl.get('bullets') or []),
             *[f.get('alt', '') for f in sl.get('figures') or []], a.get('prompt', ''), a.get('explanation', ''),
             *(a.get('options') or []), *[x.get('prompt', '') for x in a.get('items') or []],
             *[sh.get('text', '') for sh in it.get('shapes', []) if sh.get('type') == 'text'], *[str(t) for t in it.get('steps') or []],
             *[str(x) for x in (it.get('lines') or [])]]
    # 視覺化（stepsViz 等）的文字可能放在別的欄位：整個 interactive 也一併納入
    parts += list(all_strings(it))
    return '\n'.join(tex_to_plain(p) for p in parts)


def visible_text(slide):
    eb = re.sub(r'^\d+ / ', '', slide.get('eyebrow', ''))
    return [eb, slide.get('title', ''), slide.get('body', ''), *(slide.get('bullets') or [])]


def own_tokens(ex, prompt, texts):
    out = []
    for t in MATH_TOK.findall(pnorm(positive_part(ex))):
        if not re.search(r'[＝≠]', t) or not re.search(r'\d', t) or len(t) < 4 or t in prompt:
            continue
        if any(tok_in(t, x) for x in texts):
            continue
        out.append(t)
    return out


def check_own_work(where, meta, slides, i):
    s = slides[i]
    if s.get('phase') not in RECALL_PHASES:
        return []
    errs = []
    a = s.get('activity') or {}
    prompt = pnorm(tex_to_plain(a.get('prompt', '')))
    texts = [pnorm(other_text(sl)) for j, sl in enumerate(slides) if j != i]
    texts.append(pnorm('\n'.join([meta.get('title', ''), meta.get('description', ''), *(meta.get('objectives') or [])])))
    texts.append(pnorm('\n'.join(visible_text(s))))
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if not m or int(m.group(2)) == 0:
            continue
        if not own_tokens(m.group(4), prompt, texts):
            errs.append(f'R13 {where}：{m.group(1)} {m.group(2)} 分舉例「{m.group(4)}」沒有學生自己算出、別頁沒出現過的式子')
    return errs


_mk = lambda sid, ph, aid, prompt, notes: {'id': sid, 'phase': ph, 'activity': {'id': aid, 'type': 'short', 'prompt': prompt, 'rubric': {'graderNotes': notes}}}
_c_derive = {'id': 'c-derive', 'activity': {'explanation': '兩個括號裡的 $-b$ 相乘：$(-b)\\times(-b)=+b^2$'}}
assert check_own_work('回歸 c-exit 抄 c-derive 解析', {}, [_c_derive, _mk('c-exit', '出場券', 'c-exit-q', '比較兩個公式',
       'reason 1 分（x）：說明最後一項是兩個括號各取 −b 相乘，(−b)×(−b)＝b²，但沒有說明中間項怎麼來')], 1), '回歸：第 4 次複審 c-exit 照抄 c-derive 解析得 1 分沒有抓到'
assert check_own_work('回歸 a-exit 只說明', {}, [_mk('a-exit', '出場券', 'a-exit-q', '為什麼有四項',
       'reason 1 分（x）：說明 a 要乘 c 和 d，但沒有說 b 也要乘 c 和 d')], 0), '回歸：沒有式子的說明得分沒有抓到'
assert not check_own_work('回歸 自己的式子', {}, [_c_derive, _mk('c-exit', '出場券', 'c-exit-q', '比較兩個公式',
       'reason 1 分（x）：寫出 (−4)×(−4)＝16，但沒有說明中間項怎麼來')], 1), '回歸：自己算出的式子不該被擋'

# ───────── R14（第 4 次複審）：舉例括號裡標的錯誤類型，要寫在同一級的公開描述裡 ─────────
# a-exit 的「少了兩項就寫出結果」標 0 分，公開 1 分卻寫「沒有寫完全部的項」：同一份作答落入兩級。
# b-exit 的「大小說反」：公開等級要明寫「哪一邊比較大」算錯落在哪一級。
# 舉例括號（…）裡出現下列錯誤類型時，該分數的公開描述必須含對應的字；其他分數的描述不能含（否則兩級都符合），
# 除非寫成「正確說出…」「正確…」（那一級要求這部分做對）。
ERR_KIND = {
    '少項': (r'漏項|少了.?項|少寫', r'少了'),
    '大小': (r'說反|寫反|大小', r'哪一邊比較大'),
    '加總': (r'加總算錯|最後加錯', r'加總算錯'),
}


def kind_conflicts(where, levels, notes):
    desc = {lv['score']: lv['description'] for lv in levels}
    errs = []
    for seg in segments(notes):
        m = SEG.match(seg)
        if not m:
            continue
        score, ex = int(m.group(2)), m.group(4)
        tags = ' '.join(re.findall(r'（([^）]*)）', ex))
        for kind, (pat, need) in ERR_KIND.items():
            if not re.search(pat, tags):
                continue
            if need not in desc.get(score, ''):
                errs.append(f'R14 {where}：{m.group(1)} {score} 分舉例標「{kind}」，但 {score} 分的公開描述沒有寫「{need}」')
            for s2, d2 in desc.items():
                # 別的分數也寫到同一類，只有寫成「正確說出／正確……」（要求做對）才不算重疊
                if s2 != score and re.search(r'(?<!正確說出)(?<!正確)' + need, d2):
                    errs.append(f'R14 {where}：{m.group(1)} 「{kind}」的作答同時符合 {score} 分與 {s2} 分（{d2}）')
    return errs


_old_a = [{'score': 0, 'description': '沒有例子，或例子裡有算錯的乘積'}, {'score': 1, 'description': '拆數與寫出的乘積都正確，但沒有寫完全部的項、沒有算出結果，或最後加錯'}, {'score': 2, 'description': '寫出拆數、每一項與正確的結果'}]
assert kind_conflicts('回歸 a-exit', _old_a, 'example 0 分（沒有例子，或例子裡有算錯的乘積）：寫出 21×103＝2000＋3＝2003（乘積漏項，結果錯）'), '回歸：第 4 次複審 a-exit 漏項 0 分與公開 1 分衝突沒有抓到'
_old_b = [{'score': 0, 'description': '沒有驗證'}, {'score': 1, 'description': '選一組數字，至少正確算出其中一邊，但另一邊、比較或相差有缺漏或算錯'}, {'score': 2, 'description': '選一組數字，兩邊都正確算出來，並正確算出相差多少'}]
assert kind_conflicts('回歸 b-exit', _old_b, 'verify 1 分（選一組數字，至少正確算出其中一邊，但另一邊、比較或相差有缺漏或算錯）：(3＋2)²＝25，3²＋2²＝13，右邊比較大，相差 12（大小說反）'), '回歸：第 4 次複審 b-exit 大小說反沒有明列在公開等級沒有抓到'
_new_b = [{'score': 0, 'description': '沒有驗證'}, {'score': 1, 'description': '選一組數字，至少正確算出其中一邊，但另一邊、哪一邊比較大或相差有缺漏或算錯'}, {'score': 2, 'description': '選一組數字，兩邊都正確算出來，正確說出哪一邊比較大，並正確算出相差多少'}]
assert not kind_conflicts('回歸 b-exit 新版', _new_b, 'verify 1 分（x）：(5＋3)²＝64、5²＋3²＝34，5²＋3² 比較大，相差 30（大小說反）'), '回歸：「正確說出哪一邊比較大」不該算重疊'


checked = 0
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    # 這一堂視覺化裡的示範題（「示範：…」那一行）的數字
    demos = []
    for s in lesson['slides']:
        for sh in (s.get('interactive') or {}).get('shapes', []):
            if sh.get('type') == 'text' and '示範' in sh.get('text', ''):
                ds = set(re.findall(r'\d+', re.sub(r'\^2|\^\{2\}', '', sh['text'])))
                if len(ds) >= 2:
                    demos.append((ds, f'{s["id"]} 的示範'))
    # 這一堂前面各頁的選擇題選項（第 3 次複審：c-exit 的 1 分示例就是 c-derive 的公開選項）
    pub_opts = []
    for s in lesson['slides']:
        a = s.get('activity') or {}
        pub_opts += [(norm_eq(o), s['id']) for o in a.get('options', []) if len(norm_eq(o)) >= 6]
    for i, s in enumerate(lesson['slides']):
        a = s.get('activity') or {}
        r = a.get('rubric')
        if not r:
            continue
        checked += 1
        for e in check_own_work(a['id'], lesson, lesson['slides'], i):
            fail(e)
        for c in r['criteria']:
            notes_c = '；'.join(x for x in segments(r.get('graderNotes')) if x.startswith(c['id'] + ' '))
            for e in kind_conflicts(f"{a['id']} {c['id']}", c['levels'], notes_c):
                fail(e)
        aid = a['id']
        crit = {c['id']: c for c in r['criteria']}
        page_words = ' '.join([a.get('prompt', ''), s.get('title', ''), s.get('body', ''), *s.get('bullets', [])])
        seen = {}
        # R3
        for c in r['criteria']:
            for lv in c['levels']:
                d = lv['description']
                if '；' in d:
                    fail(f'R3 {aid} {c["id"]} 等級描述含「；」（批改提醒用「；」分段，會切壞）：{d}')
                if re.search(r'[0-9²√＝=÷＋+−×()（）]', d):
                    fail(f'R3 {aid} {c["id"]} 等級描述含算式或數字：{d}')
                if [w for w in VERDICT if w in d]:
                    fail(f'R3 {aid} {c["id"]} 等級描述含判斷結論：{d}')
        # R10（第 2 次複審）：0 分寫「有錯」、較高分寫「其中一（邊／個）」時，一對一錯的混合作答同時符合兩級。
        # 較高的那一級必須明寫另一部分「算錯」也落在這一級，0 分也不能用「有錯」概括。
        for c in r['criteria']:
            if not mixed_ok(c['levels']):
                fail(f'R10 {aid} {c["id"]} 一對一錯的作答同時符合 0 分與較高分：{[lv["description"] for lv in c["levels"]]}')
            # R12（第 3 次複審）：滿分要「比較／相差」時，必須寫明相差也要算對（兩邊對、差值錯不能拿滿分）
            top = max(c['levels'], key=lambda lv: lv['score'])['description']
            if not diff_ok(top):
                fail(f'R12 {aid} {c["id"]} 滿分要相差，卻沒有寫明相差要算對：{top}')
        segs = segments(r.get('graderNotes'))
        for seg in segs:
            m = SEG.match(seg)
            if not m:
                fail(f'R1 {aid} 批改提醒格式不對：{seg}')
                continue
            cid, score, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            c = crit.get(cid)
            lv = next((x for x in (c or {}).get('levels', []) if x['score'] == score), None)
            if not c or not lv:
                fail(f'R1 {aid} {cid} {score} 分對不到公開規準')
                continue
            if lv['description'] != desc:
                fail(f'R1 {aid} {cid} {score} 分的描述和公開規準不同：{desc}')
            if (cid, ex) in seen and seen[(cid, ex)] != score:
                fail(f'R2 {aid} {cid} 同一個舉例兩個分數：{ex}')
            seen[(cid, ex)] = score
            # R4
            if RESTATE.match(ex) and score > 0:
                fail(f'R4 {aid} {cid} 只重述題幹（只說錯了）卻給 {score} 分：{ex}')
            # R5：只寫「…」的字面作答，原字都在題幹／頁面裡 → 必須 0 分
            q = re.match(r'^只寫「([^」]+)」', ex)
            if q and score > 0 and all(ch in page_words for ch in re.sub(r'[\s，。、]', '', q.group(1))):
                fail(f'R5 {aid} {cid} 只用題幹原字的作答給了 {score} 分：{ex}')
            # R6
            if aid in ERRORS and score > 0 and re.search(rf'(?<!\d){ERRORS[aid][0]}(?!\d)', ex):
                fail(f'R6 {aid} {cid} 給分的舉例寫出同學原本的錯誤結果 {ERRORS[aid][0]}：{ex}')
            # 第 1 次審核：不只滿分，所有給分（＞0）的舉例裡寫的等式都要成立（舊 a-exit 用錯誤等式當 1 分示例）
            # 舉例明寫「（…算錯）」的，是刻意示範「一邊對、一邊錯」的作答（第 2 次複審），不檢查那個錯的等式
            if score > 0 and '算錯' not in ex:
                chain = eq_ok(ex)
                if chain:
                    fail(f'R6 {aid} {cid} 給 {score} 分的舉例等式不成立：{chain}')
            # R11（第 3 次複審）：給分的舉例不能只是抄前頁的公開選項（例如 c-derive 的 (−b)×(−b)＝＋b²）
            if score > 0 and copies_option(ex, pub_opts):
                fail(f'R11 {aid} {cid} 給 {score} 分的舉例只是照抄 {copies_option(ex, pub_opts)} 的選項：{ex}')
            # R8（第 1 次審核）：「自己舉例」的題目，給分的舉例不能是同一堂已公布的示範（例如 d-think 的 62×58）
            if score > 0 and '舉' in (a.get('prompt', '') + page_words):
                for dsig, where in demos:
                    if dsig <= set(re.findall(r'\d+', ex)):
                        fail(f'R8 {aid} {cid} 給 {score} 分的舉例用了 {where} 已示範的數字 {sorted(dsig)}')
            if score == c['points']:
                top = lv['description']
                # 第 1 次複審：公開滿分要求「a、b 的找法」，滿分舉例兩個都要寫出怎麼找（不能只寫 b＝1）
                if 'a、b 的找法' in top and not both_found(ex):
                    fail(f'R7 {aid} {cid} 公開滿分要寫 a、b 的找法，滿分舉例沒有兩個都交代：{ex}')
                if '驗算' in top and not ('驗算' in ex and re.search(r'\d', ex)) and '代回' not in ex:
                    fail(f'R7 {aid} {cid} 公開滿分要驗算，滿分舉例沒有驗算的算式：{ex}')
                if re.search(r'舉例|例子|數字|一組', top) and not re.search(r'\d', ex):
                    fail(f'R7 {aid} {cid} 公開滿分要舉例，滿分舉例沒有具體的數：{ex}')
        for cid, c in crit.items():
            if not any(k[0] == cid and v == c['points'] for k, v in seen.items()):
                fail(f'R2 {aid} {cid} 沒有滿分的舉例')
        if a.get('type') == 'canvas' and 'find' in crit:
            if not any(k[0] == 'find' and v == 0 and RESTATE.match(k[1]) for k, v in seen.items()):
                fail(f'R4 {aid} 沒有明定「只寫「算錯了」」是 0 分')
        if aid in ERRORS:
            want = nsimplify(sympify(ERRORS[aid][1]))
            if not re.search(rf'(?<!\d){want}(?!\d)', r['reference']):
                fail(f'R6 {aid} 參考解答沒有寫出正確的值 {want}')
            if re.search(rf'(?<!\d){want}(?!\d)', a['prompt']):
                fail(f'R6 {aid} 題目就寫出了正確的值 {want}')

# 回歸案例：檢查器本身
assert RESTATE.match('只寫「算錯了」，沒有指出哪一步')
assert eq_ok('寫出 21×103＝(20＋1)(100＋3)＝2000＋3＝2003（只寫兩項）') is not None, '回歸：第 1 次審核 a-exit 的 1 分示例等式不成立'
assert re.match(r'^只寫「([^」]+)」', '只寫「因為是減」'), '回歸：c-exit「因為是減」要當成字面作答'
assert eq_ok('21×103＝(20＋1)(100＋3)＝2000＋3＝2003') is not None
assert eq_ok('寫出 21×103＝(20＋1)(100＋3)＝2000＋60＋100＋3＝2163') is None
print(f"{'✓' if not bad else '✗'} 1-1 評量規準檢查：{checked} 題（R1～R8、R10～R14），{bad} 筆")
sys.exit(1 if bad else 0)
