r"""4-2 短答／畫布題的評量規準檢查（只讀檔；仿 g8-4-1-rubriccheck.py，2026-11-26 主 session 要求的 R1–R6）。

用法：python -X utf8 scripts/quiz-src/g8-4-2-rubriccheck.py

公開規準（criteria 的等級描述）作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）會送進 AI 批改，
所以兩者必須一致，而且不能讓「沒做事」的作答得分：
R1 批改提醒一律是「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；向度存在、分數是該向度的等級、括號裡的描述和公開規準逐字相同。
R2 同一份作答不能有兩個分數（同一向度同一舉例只能一個分數）；每個向度的每一個等級都要有舉例（含滿分）。
R3 不能靠抄前頁已公布的內容得分：每一題都要有一段 0 分的「抄」舉例；給分（＞0）的舉例不能只是前頁公布的解（解析、答案、正解、參考解答裡的 x＝r）。
R4 只重述題幹已告知的事實給 0 分：每一題都要有一段 0 分的「重述題幹／題目」舉例。
R5 只用題幹或同頁提示原字組成的作答給 0 分：每一題都要有一段 0 分的「照抄」舉例；給分的舉例拿掉引用題幹的「…」後，
   不能只剩空話（找錯向度的「圈出…」除外，圈出第一個錯誤步驟本身就是 1 分的要求）。
R6 給分的作答舉例，判斷結論必須正確：舉例裡寫了方程式和它的解（x＝…、無解、重根、判別式），用 SymPy 驗證。
另：錯誤分析的 find 向度必須是「只說有錯 0 分、指出第一個錯誤步驟 1 分、再說明錯因 2 分」。
附回歸案例（不合規的寫法必須被抓到）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import Poly, discriminant, expand, nsimplify, simplify, solve, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g842dup', HERE / 'g8-4-2-dupcheck.py')
D = importlib.util.module_from_spec(_s)
_s.loader.exec_module(D)
x = D.x
LESSONS = [f'g8-4-2{c}' for c in 'abcdef']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
FIND = {0: '只說有錯，或沒有指出錯誤的步驟', 1: '指出第一個錯誤的步驟', 2: '指出第一個錯誤的步驟，並說明錯誤的原因'}


def norm_frag(s):
    """比對用：去掉 LaTeX 記號、空白，全形符號轉半形，² 和 ^2 一樣。"""
    s = s.replace('$', '').replace(chr(92) + ' ', '').replace(' ', '').replace('^2', '²').replace('**2', '²')
    for a_, b_ in (('－', '-'), ('−', '-'), ('＋', '+'), ('＝', '='), ('（', '('), ('）', ')'), ('·', '*'), (chr(92) + 'cdot', '*')):
        s = s.replace(a_, b_)
    return s


def segments(notes):
    return [s.strip() for s in (notes or '').rstrip('。').split('；') if s.strip()]


def uni(t):
    """Unicode 算式轉成 dupcheck 能讀的寫法。"""
    t = t.replace('－', '-').replace('−', '-').replace('＋', '+').replace('＝', '=').replace('×', '*').replace('²', '**2').replace('（', '(').replace('）', ')')
    t = re.sub(r'(\d)√', r'\1*√', t)
    return re.sub(r'√\((\d+)\)|√(\d+)', lambda mm: f'sqrt({mm.group(1) or mm.group(2)})', t)


def xvals(t):
    """「x＝a 或 x＝b」「x＝a±b」：寫出的 x 值。"""
    out = []
    for mm in re.finditer(r'x=([-+0-9./*()sqrt±]+)', uni(t)):
        body = mm.group(1).rstrip('.,')
        alts = [body.replace('±', '+'), body.replace('±', '-')] if '±' in body else [body]
        for a in alts:
            e = D.parse(a)
            if e is not None and e.is_number:
                out.append(nsimplify(e))
    return out


def first_eq(t):
    for mm in re.finditer(r'([-+0-9x()*.]+(?:\*\*2)?[-+0-9x()*./]*)=([-+0-9x()*./]+)', uni(t)):
        L, R = D.parse(mm.group(1)), D.parse(mm.group(2))
        if L is None or R is None:
            continue
        e = expand(L - R)
        if x in e.free_symbols and not (e.free_symbols - {x}):
            try:
                if Poly(e, x).degree() == 2:
                    return e
            except Exception:  # noqa: BLE001
                pass
    return None


def roots(e):
    out = []
    for r in solve(e, x):
        if r.is_real and not any(simplify(r - o) == 0 for o in out):
            out.append(nsimplify(r))
    return out


def same_set(u, w):
    return len(u) == len(w) and all(any(simplify(a - b) == 0 for b in w) for a in u)


def r6(ex):
    """舉例裡的方程式與結論是否一致（None＝沒有可驗證的結論）。"""
    e = first_eq(ex)
    if e is None:
        return None
    d = discriminant(Poly(e, x))
    if '無解' in ex:
        return d < 0
    if '重根' in ex and len(xvals(ex)) <= 1:
        return d == 0
    mm = re.search(r'判別式 ?([-－−]?\d+)', ex)
    if mm and 'x=' not in uni(ex):
        return nsimplify(mm.group(1).replace('－', '-').replace('−', '-')) == d
    vs = xvals(ex)
    if len(vs) >= 2:
        return same_set(vs, roots(e))
    return None


def published(slides):
    """前面各頁公布後新增的文字裡寫出的解（每一句兩個以上的 x 值）。"""
    out = set()
    for s in slides:
        a = s.get('activity') or {}
        r = a.get('rubric') or {}
        text = '\n'.join([a.get('explanation', ''), r.get('reference', '')] + [it.get('answer', '') for it in a.get('items', [])])
        for sent in re.split(r'[\n。；？?]', text):
            vs = D.xvalues(sent) + xvals(sent)
            vs = [v for i, v in enumerate(vs) if not any(simplify(v - w) == 0 for w in vs[:i])]
            if len(vs) >= 2:
                out.add(frozenset(vs))
    return out


# R7：規準的每個向度，題幹都要明確要求，參考解答也要示範到（2026-11-26 複審：e-exit 題幹沒要求舉例卻配了舉例分）
ASK = {'find': r'圈出|找出', 'fix': r'正確|更正|改', 'check': r'驗算|檢查|代回', 'explain': r'說明|為什麼|理由', 'example': r'舉.{0,6}例|例子|舉一個'}
SHOW = {'find': r'錯在', 'fix': r'正確', 'check': r'驗算|代回|展開|相同', 'explain': r'.', 'example': r'自編例'}
METHODS = {'平方根解法': r'開平方|平方根', '配方法': r'配方', '公式解': r'公式|判別式'}


def r11(where, a, earlier_text):
    """R11（第 4 次複審 b、c、d、e 出場券）：要學生自己舉例的題目，explain 的部分分（0＜分數＜滿分）舉例要套到學生自己的式子，
    裡面要有至少一個前頁沒出現過的算式片段；只寫通則的句子可以從前頁照錄，不能給分。"""
    errs = []
    r = a.get('rubric') or {}
    if '舉' not in a.get('prompt', ''):
        return errs
    crits = {c['id']: max(lv['score'] for lv in c['levels']) for c in r.get('criteria', [])}
    seen = norm_frag(earlier_text)
    for seg in segments(r.get('graderNotes')):
        mm = SEG.match(seg)
        if not mm or mm.group(1) != 'explain' or not 0 < int(mm.group(2)) < crits.get('explain', 0):
            continue
        frags = [norm_frag(f) for f in re.findall(r'[0-9x²√＋－＝()（）/±]{3,}', mm.group(4)) if re.search(r'\d', f)]
        if not any(f not in seen for f in frags):
            errs.append(f'R11 {where}：explain {mm.group(2)} 分的舉例「{mm.group(4)[:24]}…」沒有套到學生自己的式子，可以從前頁照錄')
    return errs


def slider_texts(s):
    """視覺化文字在每一個滑桿值下學生實際看到的樣子（第 5 次複審：e-cases 拉到 c＝7 會顯示 x²＋4x＋7＝0、16－28＝－12）。"""
    it = s.get('interactive') or {}
    pars = it.get('params') or []
    texts = [str(sh.get('text', '')) for sh in it.get('shapes', []) if sh.get('text')]
    if not pars:
        return texts
    out = []
    p0 = pars[0]
    k = p0['min']
    while k <= p0['max'] + 1e-9:
        env = {p_['id']: p_.get('value', p_['min']) for p_ in pars}
        env[p0['id']] = k

        def sub(mm):
            try:
                v = sympify(sympify(mm.group(1).replace('^', '**'), locals=env)).subs(env)
                v = nsimplify(v)
                return str(v).replace('-', '－') if v.is_number else mm.group(0)
            except Exception:  # noqa: BLE001
                return mm.group(0)
        out += [re.sub(r'\{([^{}]+)\}', sub, tx) for tx in texts]
        k += p0.get('step', 1)
    return out


TOK = re.compile(r'[0-9a-zx²√＋－＝()（）/±＜＞.÷×−+=\-]{4,}')


def r12(where, s, slides, lesson):
    """R12（4-1 通則，第 5 次複審）：出場券每一個給分舉例（＞0 分）都要含學生自己在本題算出、本堂任何頁都沒出現過的式子
    （含「＝」與數字；比對本堂其他頁的看得到文字、公布後文字、每個滑桿值下的視覺化文字、課程欄位，以及 x→－x 的鏡像）。"""
    if s.get('phase') != '出場券':
        return []
    a = s.get('activity') or {}
    others = [x_ for x_ in slides if x_ is not s]
    blob = '\n'.join([D.visible(x_) + '\n' + revealed_text(x_) + '\n' + '\n'.join(slider_texts(x_)) for x_ in others]
                     + [D.visible(s), a.get('prompt', ''), lesson.get('title', ''), lesson.get('description', ''), *lesson.get('objectives', [])])
    seen = norm_frag(blob)
    seen_keys = D.keys(blob) | D.mkeys(blob)
    errs = []
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        mm = SEG.match(seg)
        if not mm or int(mm.group(2)) == 0:
            continue
        own = []
        for tok in TOK.findall(mm.group(4)):
            if '＝' not in tok or not re.search(r'\d', tok):
                continue
            nt = norm_frag(tok)
            if nt in seen:
                continue
            if 'x' not in nt and nt.split('=')[0] in seen:  # 純數字算式：等號左邊（例如 16－28）已在別頁或滑桿畫面出現
                continue
            kk = D.keys(tok) | D.mkeys(tok)
            if kk & seen_keys:
                continue
            own.append(tok)
        if not own:
            errs.append(f'R12 {where}：{mm.group(1)} {mm.group(2)} 分的舉例「{mm.group(4)[:30]}…」沒有學生自己算出、本堂沒出現過的式子')
    return errs


def r7_r8(where, a, earlier_keys):
    errs = []
    r = a.get('rubric') or {}
    prompt, ref = a.get('prompt', ''), r.get('reference', '')
    crits = {c['id']: max(lv['score'] for lv in c['levels']) for c in r.get('criteria', [])}
    full = {}
    for seg in segments(r.get('graderNotes')):
        mm = SEG.match(seg)
        if mm and int(mm.group(2)) == crits.get(mm.group(1)):
            full.setdefault(mm.group(1), []).append(mm.group(4))
    for cid in crits:
        if cid in ASK and not re.search(ASK[cid], prompt):
            errs.append(f'R7 {where}：規準有「{cid}」向度，題幹沒有要求')
        if cid in SHOW and not re.search(SHOW[cid], ref):
            errs.append(f'R7 {where}：參考解答沒有示範「{cid}」向度')
    # 參考解答的自編例不能用前頁出現過的方程式
    m_ = re.search(r'自編例[：:](.*)', ref)
    if m_:
        for kk in D.keys(m_.group(1)) & earlier_keys:
            errs.append(f'R7 {where}：參考解答的自編例用了前頁出現過的 {kk}')
    # R8：滿分舉例要涵蓋題幹要求的每一項
    if '各舉' in prompt:
        for name, pat in METHODS.items():
            if name in prompt and not all(re.search(pat, ex) for ex in full.get('example', [])):
                errs.append(f'R8 {where}：題幹要求{name}的例子，滿分舉例沒有涵蓋')
    if re.search(r'驗證|驗算', prompt) and 'example' in full:
        for ex in full['example']:
            if not re.search(r'(代回|展開)[^；]*＝', ex):
                errs.append(f'R8 {where}：題幹要求驗證，滿分舉例「{ex[:20]}…」沒有寫出可核對的代回或展開算式')
        if not re.search(r'(代回|展開)[^。]*＝', ref):
            errs.append(f'R8 {where}：題幹要求驗證，參考解答沒有示範可核對的驗證算式')
    # R10（第 3 次複審 c-exit／e-exit）：說明向度的給分舉例不能只是照錄前頁標題、步驟名稱或課本圖上的情形；
    # 有分數的舉例要有一項有效推理（「只寫…」「只列…」「照錄…」只能是 0 分）
    for seg in segments(r.get('graderNotes')):
        mm = SEG.match(seg)
        if mm and mm.group(1) == 'explain' and int(mm.group(2)) > 0 and re.match(r'(只寫|只列|只照|照錄|只說「|只抄)', mm.group(4)):
            errs.append(f'R10 {where}：explain {mm.group(2)} 分的舉例「{mm.group(4)[:24]}…」只是照錄或列出，沒有有效推理，應為 0 分')
    # R9：等價的正確答案（換順序、通分前後）不能扣分：錯誤分析的更正舉例，解集合和正確答案相同卻不是滿分
    pe = first_eq(prompt)
    if a.get('type') == 'canvas' and pe is not None:
        right = roots(pe)
        for seg in segments(r.get('graderNotes')):
            mm = SEG.match(seg)
            if mm and mm.group(1) == 'fix' and int(mm.group(2)) < crits['fix']:
                vs = xvals(mm.group(4))
                if len(vs) >= 2 and same_set(vs, right):
                    errs.append(f'R9 {where}：fix {mm.group(2)} 分的作答「{mm.group(4)}」和正確答案等價，卻沒有滿分')
    return errs


def check_activity(where, a, page_text, earlier):
    errs = []
    r = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r.get('criteria', [])}
    if a.get('type') == 'canvas' and crits.get('find') != FIND:
        errs.append(f'find {where}：找錯向度的等級不是規定的「只說有錯 0、指出第一個錯誤步驟 1、再說明錯因 2」')
    seen, covered, zero_copy, zero_restate, zero_verbatim = {}, set(), False, False, False
    for seg in segments(r.get('graderNotes')):
        mm = SEG.match(seg)
        if not mm:
            errs.append(f'R1 {where}：「{seg[:30]}…」不是「向度 分數 分（公開等級描述）：作答舉例」')
            continue
        cid, score, desc, ex = mm.group(1), int(mm.group(2)), mm.group(3), mm.group(4)
        if cid not in crits or score not in crits[cid]:
            errs.append(f'R1 {where}：{cid} {score} 分不是公開規準的等級')
            continue
        if crits[cid][score] != desc:
            errs.append(f'R1 {where}：{cid} {score} 分的描述「{desc}」和公開規準「{crits[cid][score]}」不同')
        if (cid, ex) in seen and seen[(cid, ex)] != score:
            errs.append(f'R2 {where}：{cid} 同一個作答「{ex}」給了 {seen[(cid, ex)]} 分和 {score} 分')
        seen[(cid, ex)] = score
        covered.add((cid, score))
        if score == 0:
            zero_copy |= '抄' in ex
            zero_restate |= '重述' in ex
            zero_verbatim |= '照抄' in ex
            continue
        # R3：給分的舉例不能只是前頁公布的解
        vs = set(xvals(ex))
        for rs in earlier:
            if vs and rs <= vs and first_eq(ex) is None:
                errs.append(f'R3 {where}：{cid} {score} 分的作答「{ex}」只是前頁公布的解')
        # R5：拿掉引用題幹的「…」後不能只剩空話
        rest = ex
        for q in re.findall(r'「([^」]+)」', ex):
            if q in page_text:
                rest = rest.replace(f'「{q}」', '')
        rest = re.sub(r'[，、。\s]|圈出|只寫|寫出|並', '', rest)
        if len(rest) < 3 and not (cid == 'find' and '圈出' in ex):
            errs.append(f'R5 {where}：{cid} {score} 分的作答「{ex}」只是照抄題幹或頁面上的字')
        # R5b：給分舉例裡的算式片段，若全部都已印在本頁（題目、圖上文字），就是照抄（圈出步驟的 find 除外）
        if cid != 'find':
            frags = [norm_frag(f_) for f_ in re.findall(r'[0-9x()（）＋－−+\-＝=²/·．.±√]{4,}', ex)]
            frags = [f_ for f_ in frags if re.search(r'[0-9x]', f_)]
            if frags and all(f_ in norm_frag(page_text) for f_ in frags):
                errs.append(f'R5 {where}：{cid} {score} 分的作答「{ex}」裡的算式都已印在題目或圖上，照抄就能得分')
        # R6：結論正確
        res = [r6(part) for part in re.split(r'[，、]舉|、', ex)]
        pe = first_eq(a.get('prompt', ''))
        if all(v is None for v in res) and pe is not None and len(xvals(ex)) >= 2 and a.get('type') == 'canvas':
            res = [same_set(xvals(ex), roots(pe))]  # 錯誤分析的更正：舉例只寫解，用題目的方程式驗證
        if any(v is False for v in res):
            errs.append(f'R6 {where}：{cid} {score} 分的作答「{ex}」結論不正確')
    for cid, lv in crits.items():
        for sc in lv:
            if (cid, sc) not in covered:
                errs.append(f'R2 {where}：{cid} {sc} 分沒有作答舉例')
    if not zero_copy:
        errs.append(f'R3 {where}：沒有「只抄……給 0 分」的舉例')
    if not zero_restate:
        errs.append(f'R4 {where}：沒有「只重述題幹……給 0 分」的舉例')
    if not zero_verbatim:
        errs.append(f'R5 {where}：沒有「只照抄題幹或提示……給 0 分」的舉例')
    return errs


def page_text(s):
    a = s.get('activity') or {}
    it = s.get('interactive') or {}
    return '\n'.join([s.get('title', ''), s.get('body', ''), *s.get('bullets', []), a.get('prompt', '')] + [sh.get('text', '') for sh in it.get('shapes', [])])


def regressions():
    crit = [{'id': 'explain', 'levels': [{'score': 0, 'description': '沒有說明'}, {'score': 1, 'description': '說明不完整'}, {'score': 2, 'description': '完整說明'}]}]
    base = {'type': 'short', 'prompt': '開平方為什麼要寫 ±？', 'rubric': {'criteria': crit}}
    cases = [
        ('R1', 'explain 寫到「平方不會是負的」給滿分。'),
        ('R2', 'explain 1 分（說明不完整）：只舉例 (x－3)²＝4；explain 2 分（完整說明）：只舉例 (x－3)²＝4'),
        ('R6', 'explain 2 分（完整說明）：舉 (x－2)²＝9，x＝5 或 x＝1'),
        ('R5', 'explain 2 分（完整說明）：寫「開平方為什麼要寫 ±？」'),
        ('R4', 'explain 0 分（沒有說明）：只照抄提示，也沒有抄'),
    ]
    for tag, notes in cases:
        a = json.loads(json.dumps(base))
        a['rubric']['graderNotes'] = notes
        errs = check_activity('回歸', a, '開平方為什麼要寫 ±？', set())
        assert any(e.startswith(tag) for e in errs), f'回歸 {tag} 沒有抓到：{errs}'
    a = json.loads(json.dumps(base))
    a['rubric']['graderNotes'] = 'explain 2 分（完整說明）：寫出 x＝4 或 x＝－10'
    assert any(e.startswith('R3') for e in check_activity('回歸', a, '', {frozenset([4, -10])})), '回歸 R3 沒有抓到'
    bad_find = {'type': 'canvas', 'prompt': '', 'rubric': {'criteria': [{'id': 'find', 'levels': [{'score': 0, 'description': '未指出錯誤'}, {'score': 1, 'description': '只說有錯，沒有指出錯在哪裡'}, {'score': 2, 'description': '圈出並說明'}]}]}}
    assert any(e.startswith('find') for e in check_activity('回歸', bad_find, '', set())), '回歸 find 等級沒有抓到'


def revealed_text(s):
    a = s.get('activity') or {}
    r = a.get('rubric') or {}
    return '\n'.join([a.get('explanation', ''), r.get('reference', '')] + [it.get('answer', '') for it in a.get('items', [])])


def regressions3():
    crit = [{'id': 'check', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 1, 'description': '部分'}, {'score': 2, 'description': '完成'}]}]
    a = {'type': 'canvas', 'prompt': '小華的配方', 'rubric': {'criteria': crit, 'reference': '驗算：展開',
         'graderNotes': 'check 0 分（沒有）：只寫「要驗算」；check 1 分（部分）：展開 (x－15)² 只寫出 x²－30x，常數項沒有寫；check 2 分（完成）：展開 (x－15)²＝x²－30x＋225'}}
    errs = check_activity('回歸', a, '檢查：$(x-15)^2=x^2-30x+' + chr(92) + ' ?$', set())
    assert any(e.startswith('R5') for e in errs), f'回歸 R5b 沒有抓到：{errs}'
    ex = [{'id': 'example', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 2, 'description': '有'}]}]
    a = {'type': 'short', 'prompt': '請各舉一個例子，並驗證', 'rubric': {'criteria': ex, 'reference': '自編例：…，並代回驗證',
         'graderNotes': 'example 2 分（有）：舉 x²＋4x－7＝0 配方得 x＝－2±√11，並代回驗證'}}
    assert any(e.startswith('R8') for e in r7_r8('回歸', a, set())), '回歸 R8 驗證算式沒有抓到'


def regressions4():
    ex = [{'id': 'explain', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 1, 'description': '部分'}, {'score': 2, 'description': '完整'}]}]
    a = {'type': 'short', 'prompt': '說明配方法的步驟', 'rubric': {'criteria': ex, 'reference': '',
         'graderNotes': 'explain 1 分（部分）：只寫「移項、配方、開平方」，沒有說兩邊同加的理由；explain 2 分（完整）：說明等量公理'}}
    assert any(e.startswith('R10') for e in r7_r8('回歸', a, set())), '回歸 R10 沒有抓到'
    a['rubric']['graderNotes'] = 'explain 0 分（沒有）：只照錄前頁的步驟名稱；explain 1 分（部分）：說明兩邊同加的理由，但漏了開平方'
    assert not any(e.startswith('R10') for e in r7_r8('回歸', a, set())), '回歸 R10 誤報'


def regressions5():
    ex = [{'id': 'explain', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 1, 'description': '部分'}, {'score': 2, 'description': '完整'}]}]
    a = {'type': 'short', 'prompt': '說明 x²＋mx 要加上什麼，並自己舉一個例子', 'rubric': {'criteria': ex, 'reference': '',
         'graderNotes': 'explain 1 分（部分）：說出長條平分到右邊和下面，沒有說角落要補多少'}}
    assert any(e.startswith('R11') for e in r11('回歸', a, '長條平分到右邊和下面')), '回歸 R11 沒有抓到'
    a['rubric']['graderNotes'] = 'explain 1 分（部分）：用自己的例子 x²＋30x 說明 30 條長條平分成兩組各 15 條'
    assert not r11('回歸', a, '長條平分到右邊和下面'), '回歸 R11 誤報'
    a['rubric']['graderNotes'] = 'explain 1 分（部分）：用 x²＋10x 說明長條平分'
    assert r11('回歸', a, '前頁操作 x²＋10x＋25'), '回歸 R11 沒有抓到前頁的式子'


def regressions6():
    # e-cases 滑桿拉到 c＝7 顯示的算式，不能當 e-exit 的給分例
    cases = {'id': 'e-cases', 'interactive': {'params': [{'id': 'c', 'min': 0, 'max': 8, 'step': 1, 'value': 0}],
             'shapes': [{'type': 'text', 'text': '$x^2+4x+{c}=0$'}, {'type': 'text', 'text': '$b^2-4ac=16-{4*c}$'}]}}
    ex = [{'id': 'explain', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 1, 'description': '部分'}, {'score': 2, 'description': '完整'}]}]
    exit_ = {'id': 'e-exit', 'phase': '出場券', 'activity': {'type': 'short', 'prompt': '舉一個方程式', 'rubric': {'criteria': ex, 'reference': '',
             'graderNotes': 'explain 1 分（部分）：用自己的例子 x²＋4x＋7＝0 算出 16－28＝－12'}}}
    assert r12('回歸', exit_, [cases, exit_], {}), '回歸 R12 滑桿畫面沒有抓到'
    exit_['activity']['rubric']['graderNotes'] = 'explain 1 分（部分）：用自己的例子 3x²＋5x＋4＝0 算出 25－48＝－23'
    assert not r12('回歸', exit_, [cases, exit_], {}), '回歸 R12 誤報'
    # d：把前頁的 (x－2)²＝－9 改成 (x＋2)²＝－9（鏡像）不算自己算的
    dc = {'id': 'd-cases', 'body': '$(x-2)^2=-9$ 無解'}
    exit_['activity']['rubric']['graderNotes'] = 'explain 1 分（部分）：用自己的例子 (x＋2)²＝－9 說明無解'
    assert r12('回歸', exit_, [dc, exit_], {}), '回歸 R12 鏡像沒有抓到'
    # 只寫通則（沒有式子）也不能給分
    exit_['activity']['rubric']['graderNotes'] = 'explain 2 分（完整）：說明 m 條長條平分到右邊和下面'
    assert r12('回歸', exit_, [dc, exit_], {}), '回歸 R12 通則句沒有抓到'


def regressions2():
    """複審的三種反例：e-exit 題幹沒要求舉例、f-error 等價兩根扣分、f-exit 滿分漏配方法。"""
    ex = [{'id': 'example', 'levels': [{'score': 0, 'description': '沒有'}, {'score': 2, 'description': '有'}]}]
    a1 = {'type': 'short', 'prompt': '判別式是公式解的哪一部分？為什麼？', 'rubric': {'criteria': ex, 'reference': '自編例：x²＋2x＋3＝0', 'graderNotes': ''}}
    assert any(e.startswith('R7') for e in r7_r8('回歸', a1, set())), '回歸 R7 沒有抓到'
    fx = [{'id': 'fix', 'levels': [{'score': 0, 'description': '錯'}, {'score': 1, 'description': '部分'}, {'score': 2, 'description': '對'}]}]
    a2 = {'type': 'canvas', 'prompt': '更正 －2x²＋3x＋4＝0 的解', 'rubric': {'criteria': fx, 'reference': '正確：x＝(3±√41)/4',
          'graderNotes': 'fix 1 分（部分）：寫出 x＝(－3±√41)/(－4)；fix 2 分（對）：寫出 x＝(3±√41)/4'}}
    assert any(e.startswith('R9') for e in r7_r8('回歸', a2, set())), '回歸 R9 沒有抓到'
    a3 = {'type': 'short', 'prompt': '平方根解法、配方法、公式解，請各舉一個例子', 'rubric': {'criteria': ex, 'reference': '自編例：……',
          'graderNotes': 'example 2 分（有）：舉 (x＋1)²＝5 開平方、舉 2x²＋x－3＝0 用公式解'}}
    assert any(e.startswith('R8') for e in r7_r8('回歸', a3, set())), '回歸 R8 沒有抓到'


def main():
    regressions2()
    regressions3()
    regressions4()
    regressions5()
    regressions6()
    regressions()
    bad = n_act = n_seg = 0
    for lid in LESSONS:
        lesson_ = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        slides = lesson_['slides']
        for i, s in enumerate(slides):
            a = s.get('activity') or {}
            if a.get('type') not in ('short', 'canvas') or not a.get('rubric'):
                continue
            n_act += 1
            n_seg += len(segments(a['rubric'].get('graderNotes')))
            earlier_keys = set().union(*[D.keys(D.visible(x_) + '\n' + revealed_text(x_)) for x_ in slides[:i]]) if i else set()
            earlier_txt = '\n'.join(D.visible(x_) + '\n' + revealed_text(x_) for x_ in slides[:i])
            for e in check_activity(f'{lid}:{s["id"]}', a, page_text(s), published(slides[:i])) + r7_r8(f'{lid}:{s["id"]}', a, earlier_keys) + r11(f'{lid}:{s["id"]}', a, earlier_txt) + r12(f'{lid}:{s["id"]}', s, slides, lesson_):
                bad += 1
                print('✗', e)
    print(f"{'✓' if not bad else '✗'} 4-2 規準一致性：{n_act} 個短答／畫布題、{n_seg} 段批改舉例，{bad} 筆問題（回歸案例 22 組都抓到；含 R12 給分例要有本堂沒出現過的自算式子（含滑桿畫面、鏡像）、含 R11 部分分要套到自己的例子、含 R10 照錄標題不給分、含 R7 向度有要求、R8 滿分涵蓋與可核對的驗證、R9 等價答案不扣分、R5b 照抄圖上算式）")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
