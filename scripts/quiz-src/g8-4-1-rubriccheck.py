"""4-1 短答／畫布題的評量規準檢查（只讀檔；2026-11-26 第 5 次複審後新增，第 6 次複審擴充 R4～R7）。

用法：python -X utf8 scripts/quiz-src/g8-4-1-rubriccheck.py

公開規準（criteria 的等級描述）在作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）公布後才給，
兩者都會送進 AI 批改提示（worker/ai.ts），所以必須一致：
R1 批改提醒一律寫成「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔。每一段的向度要存在，分數要是那個向度的某一個等級，
   括號裡的描述要和公開規準逐字相同（舉例恰好對應一個等級）。
R2 不矛盾：同一個向度裡，同一個作答舉例不能出現兩個分數；每個向度都要有滿分的舉例。
R3 不能靠抄前頁拿分：前面各頁公布後寫出的根（解析、答案、正解、參考解答裡的 x＝r），
   - 若這一題的題目要學生「寫出／求」那個方程式的解，批改提醒必須有一段 0 分的「只抄寫……」；
   - 任何給分（＞0）的作答舉例，不能只是把那個方程式的全部解抄出來。
R4 只重述題幹已告知的事實給 0 分：
   - 題目要學生「圈出錯誤」，就已告知有錯；只寫「錯了／算錯了／有錯／不對」的舉例必須是 0 分，
     而且有 find 向度的題目必須明定這一段 0 分；
   - 作答只由題幹已寫出的 x 值組成（沒有新的數、也沒有說明），也必須是 0 分。
R5 只由題幹或同頁提示原字構成的作答給 0 分：字面作答舉例（「只寫「…」」「只舉例 …」「只寫出 …」）
   若能完全用題目、頁標題、頁說明、提示問句、公開成功標準裡的原字（兩字以上的片段，加上虛字）拼成，必須是 0 分。
R6 判斷結論必須正確：
   - 公開等級描述若接受「作出判斷」，必須限定「判斷正確」，0 分要涵蓋判斷錯誤；
   - 依下方 CONCLUSIONS 表，給分的作答舉例不能含錯誤結論；判斷題的給分舉例必須含正確結論。
R7 教師端滿分要和學生看到的滿分一致：公開滿分要求「代回／代入」或「舉例」時，
   每一個滿分舉例（含括號裡的「或……」替代寫法）都要實際做到，不能用一句一般原則代替。
R8 頁面文字不先給出給分舉例的式子／步驟；錯誤分析頁標題中性（第 7 次）；提示卡人工審閱紀錄 HINTS_REVIEWED（第 8 次）。
R9 滿分驗算方法以 SymPy 確認能發現錯誤（第 7 次）。
R10 作答前可取得的文字（課程欄位、頁面、題幹）不能改寫成部分給分答案：概念詞表比對＋人工審閱雜湊 PRE_REVIEWED（第 9 次）。
另附回歸案例：第 5 次複審的 b-think ×2、b-exit、c 出場券；第 6 次複審的只說錯了、只抄重根、只抄代入、判斷答反、只說要驗算、一般原則代替驗算。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g841eqs', HERE / 'g8-4-1-eqs.py')
EQ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(EQ)
LESSONS = ['g8-4-1a', 'g8-4-1b', 'g8-4-1c', 'g8-4-1d']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
PUNCT = re.compile(r'[\s「」『』，。、？！：；,.?!:;]')
FUNC = set('要先了的就是也和與並')
RESTATE_ERR = re.compile(r'^(算)?錯了$|^有錯$|^不對$|^錯誤$|^是錯的$|^有錯誤$')
# R6：各題的正確／錯誤結論（只檢查給分舉例；「圈出……」是指出步驟，不算作答結論，先去掉）
CONCLUSIONS = {
    'a-error-q': {'*': {'wrong': r'不是解'}},
    'b-error-q': {'*': {'wrong': r'x＝2 或'}},
    'c-error-q': {'*': {'wrong': r'x＝17|x＝12'}},
    'd-error-q': {'*': {'wrong': r'm＝−5|另一解 x＝6'}},
    'b-exit-q': {'why': {'wrong': r'(?<!不)可以', 'right': r'不能'}},
}


def segments(notes):
    return [x.strip() for x in (notes or '').rstrip('。').split('；') if x.strip()]


def norm(t):
    return PUNCT.sub('', t or '')


def published_roots(slides):
    """這些頁公布後新增的文字（解析、小題答案、正解、參考解答）寫出的根：每一句話的 x 值（兩個以上才算一組解）。"""
    out = set()
    for s in slides:
        a = s.get('activity') or {}
        r = a.get('rubric') or {}
        text = '\n'.join([a.get('explanation', ''), r.get('reference', '')] + [a['options'][k] for k in a.get('correct', []) if a.get('options')])
        for sent in re.split(r'[\n。；？?]', text):
            vs = set(EQ.xvalues(sent))
            if len(vs) >= 2:
                out.add(frozenset(vs))
    return out


def literal_pieces(ex):
    """字面作答舉例：學生實際寫下的字。不是字面舉例（描述性的「說明……並舉例」、指出步驟的「只圈出……」）回傳 None。"""
    m = re.match(r'^只(寫出|寫|抄寫|抄|說|舉例)\s*(.*)$', ex)
    if not m:
        return None
    head = m.group(2)
    q = re.findall(r'「([^」]+)」', head)
    if q:
        # 「只寫「A」或「B」，沒有……」：只取逗號前的引號（之後是評語）
        first = head.split('，')[0]
        return re.findall(r'「([^」]+)」', first) or q[:1]
    return [head.split('，')[0]]


def covered(piece, src):
    """piece 能否完全由 src 的原字（兩字以上片段）加上虛字拼成。"""
    p = norm(piece)
    if not p:
        return False
    # 「x＝0」「m＝5」這類等式要在原字裡以獨立的等式出現（不能是 8x＝0 的一部分），否則就是學生自己算出的新值
    for t in re.findall(r'[a-z]＝[−-]?\d+(?:/\d+)?', p):
        if not re.search(r'(?<![0-9a-z])' + re.escape(t) + r'(?![0-9/])', src):
            return False
    i = 0
    while i < len(p):
        k = 0
        for L in range(len(p) - i, 1, -1):
            if p[i:i + L] in src:
                k = L
                break
        if k:
            i += k
        elif p[i] in FUNC:
            i += 1
        else:
            return False
    return True


def only_given_values(piece, stem):
    """作答只由題幹已寫出的 x 值組成。"""
    vs = set(EQ.xvalues(piece))
    if not vs:
        return False
    rest = re.sub(r'x\s*[＝=]\s*[−-]?\d+(/\d+)?', '', piece)
    rest = re.sub(r'[\s、，或和與及]|漏了|漏掉|少了|還有|也是解|沒算到', '', rest)
    return not rest and vs <= set(EQ.xvalues(stem))


def stem_text(a, slide, crits_desc):
    parts = [a.get('prompt', '')]
    if slide:
        parts += [slide.get('title', ''), slide.get('body', '')] + list(slide.get('bullets') or [])
    parts += crits_desc
    return '\n'.join(parts)


def check_activity(where, a, earlier_roots, slide=None):
    errs = []
    r = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r.get('criteria', [])}
    seen = {}
    full = {cid: max(lv) for cid, lv in crits.items()}
    has_full = set()
    copy_zero = False
    restate_zero = False
    prompt = a.get('prompt', '')
    stem = stem_text(a, slide, [d for lv in crits.values() for d in lv.values()])
    src = norm(stem)
    asks_find = '圈出錯誤' in prompt
    concl = CONCLUSIONS.get(a.get('id'), {})
    # R6（公開等級）：接受「作出判斷」的等級要限定判斷正確；有判斷的向度，0 分要涵蓋判斷錯誤
    for cid, lv in crits.items():
        judge = False
        for sc, d in lv.items():
            if re.search(r'作出判斷|有判斷', d):
                judge = True
                if sc > 0 and '正確' not in d:
                    errs.append(f'R6 {where}：{cid} {sc} 分「{d}」接受作出判斷，卻沒有限定判斷正確（答反也符合）')
        if judge and not re.search(r'判斷錯誤|說錯', lv.get(0, '')):
            errs.append(f'R6 {where}：{cid} 0 分「{lv.get(0)}」沒有涵蓋判斷錯誤')
    for seg in segments(r.get('graderNotes')):
        m = SEG.match(seg)
        if not m:
            errs.append(f'R1 {where}：批改提醒「{seg[:30]}…」不是「向度 分數 分（公開等級描述）：作答舉例」的格式')
            continue
        cid, score, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        if cid not in crits or score not in crits[cid]:
            errs.append(f'R1 {where}：{cid} {score} 分不是公開規準的等級')
            continue
        if crits[cid][score] != desc:
            errs.append(f'R1 {where}：{cid} {score} 分的描述「{desc}」和公開規準「{crits[cid][score]}」不同')
        key = (cid, ex)
        if key in seen and seen[key] != score:
            errs.append(f'R2 {where}：{cid} 同一個作答「{ex}」同時給 {seen[key]} 分和 {score} 分')
        seen[key] = score
        if score == full[cid]:
            has_full.add(cid)
        if score == 0 and '抄' in ex:
            copy_zero = True
        pieces = literal_pieces(ex)
        if pieces:
            if asks_find and any(RESTATE_ERR.match(norm(p)) for p in pieces):
                if score > 0:
                    errs.append(f'R4 {where}：{cid} {score} 分的作答「{ex}」只重述題目已告知的「有錯」')
                elif cid == 'find':
                    restate_zero = True
            if score > 0 and all(only_given_values(p, stem) for p in pieces):
                errs.append(f'R4 {where}：{cid} {score} 分的作答「{ex}」只寫出題幹已給的值')
            if score > 0 and all(covered(p, src) for p in pieces):
                errs.append(f'R5 {where}：{cid} {score} 分的作答「{ex}」只由題幹／同頁提示／成功標準的原字構成')
        if score > 0:
            vs = set(EQ.xvalues(ex)) | {EQ.nsimplify(n.replace('−', '-')) for n in re.findall(r'[−-]?\d+/\d+|[−-]?\d+', ex) if '/' in n}
            for rs in earlier_roots:
                if rs <= vs and not re.search(r'代入|說明|條件', ex):
                    errs.append(f'R3 {where}：{cid} {score} 分的作答「{ex}」只是抄出前頁已公布的解 {sorted(rs)}')
            c = concl.get(cid) or concl.get('*')
            if c:
                body = re.sub(r'(只)?圈出(「[^」]*」|[^，；]*)', '', ex)
                if c.get('wrong') and re.search(c['wrong'], body):
                    errs.append(f'R6 {where}：{cid} {score} 分的作答「{ex}」含錯誤結論')
                if c.get('right') and not re.search(c['right'], body):
                    errs.append(f'R6 {where}：{cid} {score} 分的作答「{ex}」沒有寫出正確結論')
        if score == full[cid]:
            d = crits[cid][score]
            need = []
            if re.search(r'代回|代入', d):
                need.append(('代回驗算', lambda t: re.search(r'代回|代入', t) and re.search(r'\d|x＝', t)))
            if re.search(r'舉例|例子', d):
                need.append(('舉例', lambda t: re.search(r'舉例|例如|\d', t)))
            main = re.sub(r'（或[^）]*）', '', ex)
            alts = re.findall(r'（或([^）]*)）', ex)
            for name, ok in need:
                for t in [main] + alts:
                    if not ok(t):
                        errs.append(f'R7 {where}：{cid} 滿分要求{name}，舉例的寫法「{t}」沒有做到（教師端與公開滿分不一致）')
    for cid in crits:
        if cid not in has_full:
            errs.append(f'R2 {where}：{cid} 沒有滿分的作答舉例')
    if asks_find and 'find' in crits and not restate_zero:
        errs.append(f'R4 {where}：題目要學生圈出錯誤，批改提醒卻沒有明定只寫「錯了」給 0 分')
    asks_solution = re.search(r'(寫出|求).{0,12}解', prompt)
    if asks_solution:
        eqs = EQ.eqs(prompt + '\n' + r.get('reference', ''))
        for e in eqs:
            if frozenset(EQ.roots_of(e)) in earlier_roots and not copy_zero:
                errs.append(f'R3 {where}：題目要寫出 ${e}=0$ 的解，這組解前頁已公布，批改提醒卻沒有「只抄寫……給 0 分」')
    return errs


def _act(aid, prompt, crits, notes, ref=''):
    return {'id': aid, 'type': 'short', 'prompt': prompt,
            'rubric': {'criteria': [{'id': c, 'levels': [{'score': i, 'description': d} for i, d in enumerate(lv)]} for c, lv in crits.items()],
                       'reference': ref, 'graderNotes': notes}}


def _has(errs, rule):
    return any(e.startswith(rule) for e in errs)


# ───────── 回歸案例（第 5 次複審）─────────
_ex3 = [{'activity': {'explanation': r'例 3 本身的兩個解：$x=-\dfrac{1}{3}$ 或 $x=\dfrac{2}{5}$。'}}]
_old_b_think = {'type': 'short', 'prompt': '同除以 3x＋1 需要什麼條件？請用小敏的解法說明，並寫出這個方程式的解。',
                'rubric': {'criteria': [{'id': 'check', 'levels': [{'score': 0, 'description': '沒有檢查'}, {'score': 1, 'description': '有代入檢查，但最後的解有誤'}, {'score': 2, 'description': '用代入檢查說明結論，並寫出方程式的解'}]}],
                           'reference': '(3x＋1)(5x−2)＝0，x＝−1/3 或 x＝2/5。',
                           'graderNotes': 'check 只寫 x＝2/5 給 0 分；寫出兩個解但沒有代入檢查給 1 分。'}}
assert check_activity('回歸 b-think', _old_b_think, published_roots(_ex3)), '回歸：舊 b-think 抄兩根得分沒有抓到'
_old_b_think2 = json.loads(json.dumps(_old_b_think))
_old_b_think2['rubric']['graderNotes'] = 'check 1 分（有代入檢查，但最後的解有誤）：寫出 x＝−1/3、x＝2/5；check 2 分（用代入檢查說明結論，並寫出方程式的解）：代入說明並寫出兩個解。'
assert _has(check_activity('回歸 b-think（格式化後）', _old_b_think2, published_roots(_ex3)), 'R3'), '回歸：抄兩根給 1 分沒有抓到'
_old_c_exit = {'type': 'short', 'prompt': '什麼情況下會得到重根？',
               'rubric': {'criteria': [{'id': 'double', 'levels': [{'score': 0, 'description': '沒有說明'}, {'score': 1, 'description': '只說出名稱或只舉例'}, {'score': 2, 'description': '說明什麼情況會出現重根，並舉一個例子'}]}],
                          'graderNotes': 'double 1 分（只說出名稱或只舉例）：只舉例 (x−3)²＝0；double 2 分（說明什麼情況會出現重根，並舉一個例子）：只舉例 (x−3)²＝0。'}}
assert _has(check_activity('回歸 c-exit', _old_c_exit, set()), 'R2'), '回歸：c 出場券同一作答兩個分數沒有抓到'
_old_b_exit = {'type': 'short', 'prompt': '可以直接兩邊同除以 x 嗎？',
               'rubric': {'criteria': [{'id': 'why', 'levels': [{'score': 0, 'description': '沒有作出判斷'}, {'score': 1, 'description': '有作出判斷，但沒有說明理由'}, {'score': 2, 'description': '作出判斷，用題目中的數說明理由，並檢驗結論'}]}],
                          'graderNotes': 'why 寫「會漏掉 x＝0」給滿分。'}}
assert _has(check_activity('回歸 b-exit', _old_b_exit, set()), 'R1'), '回歸：b 出場券自由格式的給分提醒沒有抓到'

# ───────── 回歸案例（第 6 次複審）─────────
FIND5 = ['未指出錯誤', '只說有錯，沒有指出錯在哪裡', '圈出第一個不成立的步驟，並說明錯在哪裡']
WHY5 = ['沒有說明', '只寫出更正後的答案', '說明錯誤的原因，並把更正後的答案代回原題驗算']
# 只說錯了：四張錯誤分析的 find 1 分
_r6_err = _act('b-error-q', '小華：2x(x−4)＝0，所以 x＝2 或 x＝4。① 圈出錯誤 ② 寫出正確的解 ③ 說明錯在哪裡', {'find': FIND5},
               f'find 2 分（{FIND5[2]}）：圈出「x＝2」這一步，並指出 2x＝0 的解是 0；find 1 分（{FIND5[1]}）：只寫「錯了」')
_e = check_activity('回歸 只說錯了', _r6_err, set())
assert _has(_e, 'R4'), '回歸：只寫「錯了」得 1 分沒有抓到'
# 只抄重根：c 出場券 double 1 分
_c_lv = ['沒有說明', '只說出名稱或只舉例', '說明什麼情況會出現重根，並舉一個例子']
_r6_c = _act('c-exit-q', '用因式分解解一元二次方程式之前，要先檢查什麼？什麼情況下會得到重根？', {'double': _c_lv},
             f'double 2 分（{_c_lv[2]}）：說明分解後兩個一次因式相同，並舉例（例如 (x−3)²＝0）；double 1 分（{_c_lv[1]}）：只舉例 (x−3)²＝0，或只寫「重根」兩個字')
assert _has(check_activity('回歸 只抄重根', _r6_c, set()), 'R5'), '回歸：只抄「重根」得分沒有抓到'
# 只抄代入：a 出場券 check、use 各 1 分（同頁提示「負數代入要注意什麼？」）
_a_slide = {'title': '怎麼知道一個數是不是方程式的解？', 'body': '用一兩句話說明，並舉一個例子。', 'bullets': ['負數代入要注意什麼？']}
_r6_a = _act('a-exit-q', '怎麼判斷一個數是不是一元二次方程式的解？', {'check': ['沒有說明或說錯', '方法方向對，但沒有說怎麼下結論', '說出判斷的方法與下結論的依據，並舉例']},
             'check 2 分（說出判斷的方法與下結論的依據，並舉例）：說明把數代入方程式、看等號是否成立，並舉例；check 1 分（方法方向對，但沒有說怎麼下結論）：只寫「代入」')
assert _has(check_activity('回歸 只抄代入', _r6_a, set(), _a_slide), 'R5'), '回歸：只抄提示的「代入」得分沒有抓到'
# 判斷答反：b 出場券 why 1 分接受「可以」
_b_lv = ['沒有作出判斷', '有作出判斷，但沒有說明理由', '作出判斷，用題目中的數說明理由，並檢驗結論']
_r6_b = _act('b-exit-q', '解 x²＝15x 時，可以直接兩邊同除以 x 嗎？為什麼？', {'why': _b_lv},
             f'why 2 分（{_b_lv[2]}）：寫「不能」，並說明 x＝0 時 0²＝15×0 成立；why 1 分（{_b_lv[1]}）：只寫「可以」')
_e = check_activity('回歸 判斷答反', _r6_b, set())
assert sum(e.startswith('R6') for e in _e) >= 3, f'回歸：判斷答反得 1 分沒有全部抓到 {_e}'
# 只說要驗算：why 1 分（「驗算」是公開成功標準的原字）
_r6_v = _act('d-error-q', '① 圈出錯誤 ② 寫出正確的 m 與另一解 ③ 說明怎麼發現錯誤', {'why': WHY5},
             f'why 2 分（{WHY5[2]}）：說明 1＋m−6＝0 應得 m＝5，並把 x＝1、x＝−6 代回 x²＋5x−6 都得 0；why 1 分（{WHY5[1]}）：只寫「要驗算」')
assert _has(check_activity('回歸 只說要驗算', _r6_v, set()), 'R5'), '回歸：只寫「要驗算」得分沒有抓到'
# 一般原則代替驗算：d-error why 滿分的「或說明分解結果要包含已知的解」
_r6_g = _act('d-error-q', '① 圈出錯誤 ② 寫出正確的 m 與另一解 ③ 說明怎麼發現錯誤', {'why': WHY5},
             f'why 2 分（{WHY5[2]}）：說明錯誤的原因，並把 x＝1、x＝−6 代回 x²＋5x−6 得 0（或說明分解結果要包含已知的解 x＝1）；why 1 分（{WHY5[1]}）：只寫 m＝5、另一解 x＝−6')
assert _has(check_activity('回歸 一般原則', _r6_g, set()), 'R7'), '回歸：一般原則取得驗算滿分沒有抓到'

# ───────── R8：頁面文字不能先給出給分舉例的關鍵式子或步驟（第 7 次複審）─────────
# 作答前學生看得到：眉標（去掉頁序）、標題、說明、提示問句、視覺化第 0 步。
# 給分舉例（＞0 分）的關鍵式子（含「＝」的算式）與引號裡的步驟，若不是題目本來就給的（題幹裡的錯誤算式），就不能出現在這些地方。
# 錯誤分析頁（題目要「圈出錯誤」）的標題與眉標還要完全中性：不含數字、文字或式子，避免點名應圈的那一步。
MATH_TOK = re.compile(r'[0-9a-zA-Z()²＋−×÷/＝≠]+')


def tex_to_plain(t):
    t = (t or '').replace('$', '').replace('\\times', '×').replace('\\ ', '').replace('^2', '²')
    return t.replace('=', '＝').replace('+', '＋').replace('-', '−')


def tok_in(k, t):
    """k 以獨立的式子出現在 t：開頭是字母或數字時，前面不能接字母或數字（8x＝0 不算 x＝0）；結尾後面不能接數字或分數線。"""
    pre = r'(?<![0-9a-z])' if k[:1].isalnum() else ''
    post = r'(?![0-9/])' if k[-1:].isalnum() else ''
    return re.search(pre + re.escape(k) + post, t)


def key_items(ex):
    out = set()
    for q in re.findall(r'「([^」]+)」', ex):
        if len(norm(q)) >= 2:
            out.add(norm(q))
    for t in MATH_TOK.findall(norm(ex)):
        if '＝' in t and len(t) >= 3:
            out.add(t)
    return out


def visible_text(slide):
    it = slide.get('interactive') or {}
    step0 = [tex_to_plain(sh.get('text', '')) for sh in it.get('shapes', []) if (sh.get('step') or 0) == 0] if it.get('steps') else []
    eb = re.sub(r'^\d+ / ', '', slide.get('eyebrow', ''))
    return [eb, slide.get('title', ''), slide.get('body', ''), *(slide.get('bullets') or []), *step0]


def check_page_text(where, slide):
    errs = []
    a = slide.get('activity') or {}
    prompt = norm(a.get('prompt', ''))
    vis = norm('\n'.join(visible_text(slide)))
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if not m or int(m.group(2)) == 0:
            continue
        for k in key_items(m.group(4)):
            if k in prompt:
                continue
            if tok_in(k, vis):
                errs.append(f'R8 {where}：{m.group(1)} {m.group(2)} 分舉例的「{k}」已出現在頁面標題／說明／提示（學生作答前就看得到）')
    if '圈出錯誤' in a.get('prompt', ''):
        eb = re.sub(r'^\d+ / ', '', slide.get('eyebrow', ''))
        for name, t in (('標題', slide.get('title', '')), ('眉標', eb)):
            if re.search(r'[0-9a-zA-Z＝=＋+−×÷²]', t):
                errs.append(f'R8 {where}：錯誤分析頁的{name}「{t}」含數字或式子，可能點出應圈的步驟')
    return errs


# ───────── R9：滿分舉例的驗算方法要真的能發現錯誤（SymPy）─────────
# 公開滿分描述要求驗算／檢查／代入時，每個滿分舉例的方法都要登錄在 VERIFY：
# 拿這一題的錯誤答案套用該方法必須驗不過，拿正確答案必須驗得過。沒有登錄的滿分驗算舉例直接報錯。
import sympy as sp  # noqa: E402

_x, _m = sp.symbols('x m')
_R = sp.Rational


def _all_zero(expr, vals):
    return all(sp.simplify(expr.subs(_x, v)) == 0 for v in vals)


def _sols(expr):
    return set(sp.solve(expr, _x))


VERIFY = [
    # (活動, 向度, 舉例關鍵字, 方法說明, 方法(答案)→是否驗得過, 錯誤答案, 正確答案)
    ('a-error-q', 'why', r'代入後左式是 0', '把 x＝−3 代入 x²＋2x−3 算出值，和「是／不是解」的結論比對',
     lambda ans: (sp.Integer(-3) ** 2 + 2 * (-3) - 3 == 0) == ans['is_root'], {'is_root': False}, {'is_root': True}),
    ('b-error-q', 'why', r'代回原式得 0', '把答案的解代回 2x²−8x，都要得 0',
     lambda ans: _all_zero(2 * _x ** 2 - 8 * _x, ans['roots']), {'roots': [2, 4]}, {'roots': [0, 4]}),
    ('c-error-q', 'why', r'代回原式得 14', '把答案的解代回 (x−3)(x＋2)，都要得 14',
     lambda ans: _all_zero((_x - 3) * (_x + 2) - 14, ans['roots']), {'roots': [17, 12]}, {'roots': [5, -4]}),
    ('d-error-q', 'why', r'代回 x²＋5x−6 都得 0', '用答案的 m 寫出方程式，把題給的 x＝1 與答案的另一解代回，都要得 0',
     lambda ans: ans['other'] != 1 and _all_zero(_x ** 2 + ans['m'] * _x - 6, [1, ans['other']]),
     [{'m': -5, 'other': 6}, {'m': 5, 'other': 6}, {'m': 5, 'other': 1}], {'m': 5, 'other': -6}),
    ('d-exit-q', 'check', r'包含 −2', '出場券 3x²＋mx−4＝0、題給 x＝−2：用答案的 m 分解出的兩個解要包含 −2，另一解不能是 −2，代回原方程式要成立',
     lambda ans: -2 in _sols(3 * _x ** 2 + ans['m'] * _x - 4) and ans['other'] != -2 and _all_zero(3 * _x ** 2 + ans['m'] * _x - 4, [ans['other']]),
     [{'m': -4, 'other': 2}, {'m': -4, 'other': _R(-2, 3)}, {'m': 4, 'other': _R(-2, 3)}, {'m': 4, 'other': -2}], {'m': 4, 'other': _R(2, 3)}),
    ('b-exit-q', 'why', r'0²＝15×0 成立', '檢查 x＝0 是否滿足 x²＝15x；滿足就必須在答案裡',
     lambda ans: (not _all_zero(_x ** 2 - 15 * _x, [0])) or 0 in ans['roots'], {'roots': [15]}, {'roots': [0, 15]}),
    ('a-exit-q', 'check', r'代入：', '出場券 (1)：把 x＝−3 正確代入 x²−2x−8（負數加括號），算出的值與結論都要一致',
     lambda ans: ans['value'] == (sp.Integer(-3) ** 2 - 2 * (-3) - 8) and ans['is_root'] == (ans['value'] == 0),
     [{'value': -11, 'is_root': False}, {'value': 7, 'is_root': True}], {'value': 7, 'is_root': False}),
    ('a-exit-q', 'use', r'代入 x＝5', '出場券 (2)：把 x＝5 代入 x²＋mx−35，用答案的 m 算要得 0',
     lambda ans: sp.Integer(25) + 5 * ans['m'] - 35 == 0, [{'m': -2}, {'m': 12}], {'m': 2}),
    ('b-think-q', 'case', r'兩邊都是 0', '把 x＝−1/3 代入 5x(3x＋1) 與 2(3x＋1)，兩邊相等就必須在答案裡',
     lambda ans: (not _all_zero(5 * _x * (3 * _x + 1) - 2 * (3 * _x + 1), [_R(-1, 3)])) or _R(-1, 3) in ans['roots'], {'roots': [_R(2, 5)]}, {'roots': [_R(-1, 3), _R(2, 5)]}),
]
NEEDS_VERIFY = re.compile(r'驗算|檢查|檢驗|代入|代回')


def verify_entry(entry):
    """回傳錯誤訊息（空字串表示方法有效）。"""
    act, cid, _, desc, fn, wrong, right = entry
    for w in (wrong if isinstance(wrong, list) else [wrong]):
        if fn(w):
            return f'R9 {act} {cid}：方法「{desc}」套在錯誤答案 {w} 也驗得過，發現不了錯誤'
    if not fn(right):
        return f'R9 {act} {cid}：方法「{desc}」連正確答案 {right} 都驗不過'
    return ''


def check_verify(where, a):
    errs = []
    r = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r.get('criteria', [])}
    for seg in segments(r.get('graderNotes')):
        m = SEG.match(seg)
        if not m:
            continue
        cid, score, ex = m.group(1), int(m.group(2)), m.group(4)
        if cid not in crits or score != max(crits[cid]) or not NEEDS_VERIFY.search(crits[cid][score]):
            continue
        hits = [e for e in VERIFY if e[0] == a.get('id') and e[1] == cid and re.search(e[2], ex)]
        if not hits:
            errs.append(f'R9 {where}：{cid} 滿分舉例「{ex}」的驗算方法沒有登錄 SymPy 檢驗')
        for e in hits:
            msg = verify_entry(e)
            if msg:
                errs.append(f'{msg}（{where}）')
    return errs


# 回歸（第 7 次複審）
_old_b_err = {'id': 'b-error', 'eyebrow': '11 / 當小老師', 'title': '小華的 2x＝0', 'body': '小華解 2x²−8x＝0，寫成 2x(x−4)＝0，所以 x＝2 或 x＝4。',
              'activity': {'id': 'b-error-q', 'prompt': '小華：2x²−8x＝0，2x(x−4)＝0，所以 x＝2 或 x＝4。① 圈出錯誤 ② 寫出正確的解',
                           'rubric': {'graderNotes': 'fix 1 分（更正了出錯的步驟，但後面的計算有誤）：有改成 2x＝0，但解成其他數'}}}
assert sum(e.startswith('R8') for e in check_page_text('回歸 b-error 標題', _old_b_err)) >= 2, '回歸：b-error 標題給出 2x＝0 沒有抓到'
_old_c_err = {'id': 'c-error', 'eyebrow': '11 / 當小老師', 'title': '小強直接令每個因式等於 14', 'body': '',
              'activity': {'id': 'c-error-q', 'prompt': '小強：(x−3)(x＋2)＝14，所以 x−3＝14 或 x＋2＝14。① 圈出錯誤', 'rubric': {'graderNotes': ''}}}
assert check_page_text('回歸 c-error 標題', _old_c_err), '回歸：c-error 標題點出應圈的步驟沒有抓到'
_old_d_exit = ('d-exit-q', 'check', '', '把自己分解出的兩個解代回自己寫的方程式（舊滿分的替代寫法）',
               lambda ans: _all_zero(_x ** 2 + ans['m'] * _x - 6, _sols(_x ** 2 + ans['m'] * _x - 6)), {'m': -5}, {'m': 5})
assert verify_entry(_old_d_exit), '回歸：d 出場券「兩個解代回自己的方程式」發現不了 m 算錯，沒有抓到'
_old_d_exit_act = _act('d-exit-q', '怎麼檢查答案？', {'check': ['沒有說明', '說要檢查，但沒說怎麼檢查', '說出具體的檢查方法，並說明它為什麼能發現錯誤']},
                       'check 2 分（說出具體的檢查方法，並說明它為什麼能發現錯誤）：把兩個解代回原方程式看等號是否成立，並說明這樣能發現 m 算錯')
assert _has(check_verify('回歸 d-exit 未登錄', _old_d_exit_act), 'R9'), '回歸：未登錄的滿分驗算方法沒有抓到'
_old_c_zero = _act('c-exit-q', '用因式分解解一元二次方程式之前，要先檢查什麼？', {'zero': ['沒有說明或說錯', '說出要檢查什麼，但沒說原因', '說出要檢查什麼，並說明原因']},
                   'zero 2 分（說出要檢查什麼，並說明原因）：寫出要先檢查右邊是不是 0；zero 1 分（說出要檢查什麼，但沒說原因）：只寫「要先移項」')
# c 出場券舊矛盾：「要先移項」沒有說出要檢查什麼，卻給「說出要檢查什麼」的 1 分 → 用 CHECK_WHAT 表抓
CHECK_WHAT = {('c-exit-q', 'zero'): r'右邊'}


def check_what(where, a):
    errs = []
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if m and int(m.group(2)) > 0 and '說出要檢查什麼' in m.group(3) and (a.get('id'), m.group(1)) in CHECK_WHAT and not re.search(CHECK_WHAT[(a.get('id'), m.group(1))], m.group(4)):
            errs.append(f'R6 {where}：{m.group(1)} {m.group(2)} 分舉例「{m.group(4)}」沒有說出要檢查的對象，卻對到「說出要檢查什麼」')
    return errs


assert check_what('回歸 c-exit zero', _old_c_zero), '回歸：c 出場券「要先移項」給 1 分的矛盾沒有抓到'
_old_d_exit2 = ('d-exit-q', 'check', '', '只由 m 重求兩根、沒有讀學生寫的另一根（第 8 次複審指出）',
                lambda ans: 1 in _sols(_x ** 2 + ans['m'] * _x - 6), [{'m': -5, 'other': 6}, {'m': 5, 'other': 6}], {'m': 5, 'other': -6})
assert verify_entry(_old_d_exit2), '回歸：m 正確、另一根錯（m＝5、另一根 6）沒有抓到'

# ───────── 提示卡人工審閱紀錄（第 8 次複審）─────────
# 字串比對攔不到改寫過的說法，提示卡（bullets）一律人工逐張讀過：確認沒有任何一張給出某個向度的得分要點。
# 這裡記下審過的原文；提示卡一改，這裡對不上就報錯，強迫重新人工審閱。
HINTS_REVIEWED = {
    'a-exit': ['先寫出你的算式。', '算式裡有負數時，要注意什麼？'],
    'b-think': ['等量公理：兩邊同除以一個數，要什麼條件？', '小敏的作法，有沒有可能少了解？', '怎麼確認一個數是不是原方程式的解？'],
    'b-exit': ['x²＝15x 兩邊同除以 x 得到什麼？', '兩邊同除以一個式子，要什麼條件？', '正確的作法是什麼？'],
    'c-exit': ['先寫出你的算式。', '說明你的判斷。'],
    'd-exit': ['先寫出你的算式。', '怎麼檢查有沒有算錯？'],
    'a-error': None, 'b-error': None, 'c-error': None, 'd-error': None,
}
_old_c_hint = {'id': 'c-exit', 'bullets': ['右邊不是 0 的方程式，可以直接令每個因式等於右邊嗎？', '什麼情況下，兩個解會一樣？']}
assert HINTS_REVIEWED['c-exit'] != _old_c_hint['bullets'], '回歸：c 出場券舊提示卡仍在審閱紀錄裡'


def check_hints(where, slide):
    sid = slide['id']
    if sid not in HINTS_REVIEWED:
        return [f'R8 {where}：短答／畫布頁的提示卡沒有人工審閱紀錄']
    if (slide.get('bullets') or None) != HINTS_REVIEWED[sid]:
        return [f'R8 {where}：提示卡和人工審閱紀錄不同，請重新逐張確認沒有給出得分要點，再更新 HINTS_REVIEWED']
    return []


_old_d_err = ('d-error-q', 'why', '', '另一根沒有排除已知的 1（第 9 次複審指出）',
              lambda ans: _all_zero(_x ** 2 + ans['m'] * _x - 6, [1, ans['other']]), [{'m': 5, 'other': 1}], {'m': 5, 'other': -6})
assert verify_entry(_old_d_err), '回歸：d-error 另一根填 1 沒有抓到'

# ───────── R10：作答前可取得的任何文字，都不能直接改寫成部分給分的答案（第 9 次複審）─────────
# 作答前可取得：課程層級欄位（title、description、objectives，開課就送到學生端）、這一頁的眉標／標題／說明／提示卡／視覺化第 0 步、作答題幹。
# 用「概念詞表」比對，攔下換句話說的寫法：部分給分（0＜分數＜滿分）的作答舉例裡出現的概念，若全部都已出現在作答前的文字裡，學生只要改寫就能拿分。
CONCEPTS = {
    '移項': r'移項',
    '提公因式': r'提(出)?公因式',
    '右邊是 0': r'右邊.{0,4}0',
    '代入求係數': r'代入.{0,8}(求|得).{0,6}(m|係數)|求(出)?(未知)?係數|求出? ?m\b',
    '代入／代回': r'代(入|回)',
    '除數不能是 0': r'(可能|會)(為|是) ?0|不能(除以|是) ?0',
    '漏解': r'漏(掉|解|了)',
    '兩個因式相同': r'兩個.{0,4}(相同|一樣)',
    '完全平方': r'完全平方',
    '包含已知解': r'包含.{0,4}(已知|題給)|(裡有|有)[^，。]{0,3}(已知|題給)的?\s*(解|根|x)',
}


def positive_part(ex):
    """作答舉例裡「但沒有／沒有……」之後是評語（缺了什麼），不是作答內容。"""
    return re.split(r'，?但?沒有|，?也沒有', ex)[0]


def concepts(t):
    return {k for k, p in CONCEPTS.items() if re.search(p, t or '')}


def pre_answer_text(meta, slide):
    a = slide.get('activity') or {}
    return '\n'.join([meta.get('title', ''), meta.get('description', ''), *(meta.get('objectives') or []), *visible_text(slide), a.get('prompt', '')])


def check_pre_answer(where, meta, slide):
    errs = []
    a = slide.get('activity') or {}
    r = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r.get('criteria', [])}
    pre = concepts(pre_answer_text(meta, slide))
    for seg in segments(r.get('graderNotes')):
        m = SEG.match(seg)
        if not m or m.group(1) not in crits:
            continue
        cid, score, ex = m.group(1), int(m.group(2)), m.group(4)
        if not 0 < score < max(crits[cid]):
            continue
        pieces = literal_pieces(ex)
        cs = concepts(' '.join(pieces) if pieces else positive_part(ex))
        if cs and cs <= pre:
            errs.append(f'R10 {where}：{cid} {score} 分舉例「{ex}」的要點 {sorted(cs)} 都已出現在作答前可取得的文字（課程說明／目標／頁面／題幹），改寫就能拿分')
    return errs


# 回歸（第 9 次複審的三處＋同類自查）
_m_b = {'title': '', 'description': '', 'objectives': ['能先移項使右邊為 0，再提出公因式解一元二次方程式', '能檢查同除的式子是否可能為 0，並說明何時會漏解']}
_s_b = {'id': 'b-exit', 'activity': _act('b-exit-q', '解 x²＝15x 時，可以直接兩邊同除以 x 嗎？', {'why': ['未判斷或判斷錯誤', '判斷正確，理由或驗證不完整', '判斷正確，用題目中的數說明理由，並檢驗結論'], 'how': ['沒有作法', '作法方向對但不完整', '寫出完整的作法與方程式的解']},
                                      'why 1 分（判斷正確，理由或驗證不完整）：只寫「不能，會漏掉 x＝0」；how 1 分（作法方向對但不完整）：只寫「移項提公因式」沒有解')}
assert sum(e.startswith('R10') for e in check_pre_answer('回歸 b 學習目標', _m_b, _s_b)) == 2, '回歸：b 學習目標給出 how／why 的 1 分要點沒有抓到'
_m_c = {'title': '', 'description': '右邊不是 0 時先展開、移項合併，再分解。', 'objectives': []}
_s_c = {'id': 'c-exit', 'activity': _act('c-exit-q', '要先檢查什麼？', {'zero': ['沒有說明、說錯，或沒有說出要檢查什麼', '說出要檢查什麼，但沒說原因', '說出要檢查什麼，並說明原因']},
                                      'zero 1 分（說出要檢查什麼，但沒說原因）：只寫「先看等號右邊是不是 0」，沒有說明原因')}
assert check_pre_answer('回歸 c 課程說明', _m_c, _s_c), '回歸：c 課程說明給出 zero 的 1 分要點沒有抓到'
_s_d = {'id': 'd-exit', 'activity': _act('d-exit-q', '方程式裡有未知係數 m（代入後能求出唯一的 m，而且方程式有兩個不同的解），要怎麼求方程式的另一個解？',
                                      {'steps': ['沒有說明或說錯', '只說出部分步驟', '按順序說出完整的步驟，並用一個例子示範']},
                                      'steps 1 分（只說出部分步驟）：只寫「先代入 x＝a 求出 m」，沒有寫後面的步驟')}
assert check_pre_answer('回歸 d 題幹括號', {'title': '', 'description': '', 'objectives': []}, _s_d), '回歸：d 題幹括號給出 steps 的第一步沒有抓到'
_s_a = {'id': 'a-exit', 'activity': _act('a-exit-q', '怎麼判斷一個數是不是解？', {'check': ['沒有說明、說錯，或只寫出名詞', '方法方向對，但沒有說怎麼下結論', '說出判斷的方法與下結論的依據，並舉例']},
                                      'check 1 分（方法方向對，但沒有說怎麼下結論）：只寫「把候選數代回原方程式」，沒有說怎麼看等號、怎麼下結論')}
assert check_pre_answer('回歸 a 課程說明', {'title': '', 'description': '用代入檢驗判斷一個數是不是方程式的解', 'objectives': []}, _s_a), '回歸：a 課程說明給出 check 的 1 分作法沒有抓到'

# 作答前文字的人工審閱紀錄：概念詞表仍可能漏掉新說法，所以課程欄位與每一張短答／畫布頁的作答前文字都人工讀過，記下雜湊；
# 任何一處改動，雜湊對不上就報錯，必須重新人工確認後再更新。
import hashlib  # noqa: E402


def pre_hash(meta, slide):
    return hashlib.sha1(pre_answer_text(meta, slide).encode('utf8')).hexdigest()[:12]


# 2026-11-26 第 9 次複審後人工逐句讀過（第 10 次複審後重讀 a-exit、d-exit；第 11 次複審後重讀改成新題的 a-exit、c-exit）（課程 title／description／objectives＋眉標／標題／說明／提示卡／第 0 步＋題幹），
# 對照每個向度的部分給分與滿分要點：沒有任何一句改寫後就能拿分。審閱結果寫在 docs/REVIEW-2026-11-26-g8-4-1.md 第 9 次段。
PRE_REVIEWED = {
    'a-error': 'd3af4dc8f47f', 'a-exit': 'bd907b23ad63',
    'b-think': 'ebfa43724c41', 'b-error': '4351236fdda1', 'b-exit': '71a8c7fe4cb4',
    'c-error': '3ca699d809fa', 'c-exit': '400b53f06c2a',
    'd-error': '3cb599f106eb', 'd-exit': 'b8b2fe1b83f6',
}


def check_pre_reviewed(where, meta, slide):
    h = pre_hash(meta, slide)
    if PRE_REVIEWED.get(slide['id']) != h:
        return [f'R10 {where}：作答前可取得的文字（課程說明／目標／頁面／題幹）和人工審閱紀錄不同（雜湊 {h}），請重新逐句確認沒有給出得分要點，再更新 PRE_REVIEWED']
    return []


# ───────── R11：整堂資料一開課就送到學生端（第 10 次複審）─────────
# 學生作答時拿得到整堂每一頁（含公布後的解析、全部步驟、截圖說明），不只本頁。
# (a) 給分舉例（＞0 分）的關鍵式子（含「＝」的算式），若不是本題題幹本來就給的，不能出現在本堂任何其他頁：否則照抄就拿分（例如照抄例 4 的 (x−3)²＝0）。
# (b) 排在作答頁後面的頁（自評頁等）與課程欄位，不能涵蓋部分給分舉例的全部概念（概念詞表 CONCEPTS）：那些頁不是「已經教過」，是提早給答案。
# (c) 出場券的作答前文字不能叫學生回看某一個例題（「例 N」「回看」）：例題頁的公開文字就是步驟。
def other_text(sl):
    a = sl.get('activity') or {}
    it = sl.get('interactive') or {}
    parts = [sl.get('eyebrow', ''), sl.get('title', ''), sl.get('body', ''), sl.get('source', ''), *(sl.get('bullets') or []),
             *[f.get('alt', '') for f in sl.get('figures') or []], a.get('prompt', ''), a.get('explanation', ''),
             *(a.get('options') or []), *[x.get('prompt', '') for x in a.get('items') or []],
             *[tex_to_plain(sh.get('text', '')) for sh in it.get('shapes', []) if sh.get('type') == 'text'], *[tex_to_plain(t) for t in it.get('steps') or []]]
    return '\n'.join(tex_to_plain(p) for p in parts)


def check_whole_lesson(where, meta, slides, i):
    errs = []
    s = slides[i]
    a = s.get('activity') or {}
    r = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r.get('criteria', [])}
    prompt = norm(a.get('prompt', ''))
    others = {sl['id']: norm(other_text(sl)) for j, sl in enumerate(slides) if j != i}
    later = concepts('\n'.join([meta.get('description', ''), *(meta.get('objectives') or [])] + [other_text(sl) for sl in slides[i + 1:]]))
    for seg in segments(r.get('graderNotes')):
        m = SEG.match(seg)
        if not m or m.group(1) not in crits or int(m.group(2)) == 0:
            continue
        cid, score, ex = m.group(1), int(m.group(2)), m.group(4)
        for k in key_items(ex):
            # 只看實質的算式（六個字以上、含數字）：x＝0、A×B＝0 這類短式或通則，出現在別頁不等於給出答案
            if '＝' not in k or k in prompt or len(k) < 6 or not re.search(r'\d', k):
                continue
            for sid, t in others.items():
                if tok_in(k, t):
                    errs.append(f'R11 {where}：{cid} {score} 分舉例的「{k}」出現在本堂 {sid}（整堂一開課就送到學生端，照抄就拿分）')
        if score < max(crits[cid]):
            pieces = literal_pieces(ex)
            cs = concepts(' '.join(pieces) if pieces else positive_part(ex))
            if cs and cs <= later:
                errs.append(f'R11 {where}：{cid} {score} 分舉例的要點 {sorted(cs)} 都寫在作答頁後面的頁或課程欄位裡')
    if s.get('phase') == '出場券':
        pre = '\n'.join([s.get('title', ''), s.get('body', ''), *(s.get('bullets') or []), a.get('prompt', '')])
        if re.search(r'例 ?\d|回看|翻回', pre):
            errs.append(f'R11 {where}：出場券的作答前文字叫學生回看例題（例題頁的公開文字就是步驟）')
    return errs


# 回歸（第 10 次複審）
_c_ex4 = {'id': 'c-ex4', 'activity': {'type': 'numeric', 'prompt': '例 4', 'explanation': '(x−3)²＝0，x＝3（重根）'}}
_old_c_exit = {'id': 'c-exit', 'phase': '出場券', 'activity': _act('c-exit-q', '什麼情況下會得到重根？', {'double': ['沒有說明', '舉出正確的例子，或說明出現的條件', '說明出現的條件，並舉一個正確的例子']},
                                                          'double 1 分（舉出正確的例子，或說明出現的條件）：只舉例 (x−3)²＝0')}
assert check_whole_lesson('回歸 c-exit 照抄例 4', {}, [_c_ex4, _old_c_exit], 1), '回歸：c 出場券照抄例 4 的 (x−3)²＝0 得分沒有抓到'
_old_c_reflect = {'id': 'c-reflect', 'title': '我能用乘法公式與十字交乘法解一元二次方程式，也知道右邊不是 0 要先整理'}
_c_exit_zero = {'id': 'c-exit', 'phase': '出場券', 'activity': _act('c-exit-q', '要先檢查什麼？', {'zero': ['沒有說明', '說出要檢查什麼，但沒說原因', '說出要檢查什麼，並說明原因']},
                                                            'zero 1 分（說出要檢查什麼，但沒說原因）：只寫「先看等號右邊是不是 0」，沒有說明原因')}
assert check_whole_lesson('回歸 c-reflect', {}, [_c_exit_zero, _old_c_reflect], 0), '回歸：c 自評頁給出 zero 的 1 分要點沒有抓到'
_old_d_exit_b = {'id': 'd-exit', 'phase': '出場券', 'bullets': ['已知的解要怎麼用？', '想一想例 7 是怎麼做的。'], 'activity': _act('d-exit-q', '怎麼求另一個解？', {'steps': ['沒有', '部分', '完整']}, '')}
assert check_whole_lesson('回歸 d-exit 回看例 7', {}, [_old_d_exit_b], 0), '回歸：d 出場券叫學生回看例 7 沒有抓到'
_old_b_think_case = _act('b-think-q', '例 3 的兩個解是 x＝−1/3、x＝2/5（可以直接使用）。小敏少考慮了哪一種情況？', {'case': ['沒有說明，或只寫出兩個解', '指出少考慮的情況，但沒有代入說明', '指出少考慮的情況，並代入原方程式說明']},
                         'case 2 分（指出少考慮的情況，並代入原方程式說明）：指出 3x＋1＝0（x＝−1/3）的情況，並寫出代入原方程式後兩邊都是 0；case 1 分（指出少考慮的情況，但沒有代入說明）：只寫「漏了 x＝−1/3」，沒有代入說明')
assert _has(check_activity('回歸 b-think 挑出題給的根', _old_b_think_case, set(), {'body': '只解出 x＝2/5。'}), 'R4'), '回歸：從題給兩根挑出漏掉的一根得分沒有抓到'
# ───────── R12：出場券與自我解釋的給分，要對應學生自己的演算（第 11 次複審）─────────
# 整堂資料一開課就送到學生端，前面教過的頁也看得到：方法、條件、例題的式子都可以照抄。
# 所以出場券與自我解釋頁的每一個給分舉例（＞0 分），都必須含至少一個「學生自己算出來」的式子：
# 含「＝」或「≠」與數字，而且不在題幹、也不在本堂任何其他頁與課程欄位。只寫方法、條件或抄例題的式子，最多 0 分。
RECALL_PHASES = ('出場券', '自我解釋')


def own_tokens(ex, prompt, texts):
    out = []
    for t in MATH_TOK.findall(norm(positive_part(ex))):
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
    prompt = norm(a.get('prompt', ''))
    texts = [norm(other_text(sl)) for j, sl in enumerate(slides) if j != i]
    texts.append(norm('\n'.join([meta.get('title', ''), meta.get('description', ''), *(meta.get('objectives') or [])])))
    texts.append(norm('\n'.join(visible_text(s))))
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if not m or int(m.group(2)) == 0:
            continue
        if not own_tokens(m.group(4), prompt, texts):
            errs.append(f'R12 {where}：{m.group(1)} {m.group(2)} 分舉例「{m.group(4)}」沒有學生自己算出的式子（只寫方法、條件或照抄別頁的式子也能拿分）')
    return errs


# 回歸（第 11 次複審）
_ex2 = {'id': 'b-ex2', 'body': '右邊不是 0，要先移項。兩題都可以提出 x。'}
_ex3 = {'id': 'b-ex3', 'interactive': {'steps': ['a', 'b'], 'shapes': [{'type': 'text', 'text': '$3x+1=0$ 或 $5x-2=0$', 'step': 1}]}}
_tbl = {'id': 'a-table', 'body': '代入左式，值是 0 就是解。'}
_dbl = {'id': 'c-double', 'title': '兩個因式一樣，就是重根'}
_mk = lambda sid, ph, aid, prompt, notes: {'id': sid, 'phase': ph, 'activity': {'id': aid, 'type': 'short', 'prompt': prompt, 'rubric': {'graderNotes': notes}}}
assert check_own_work('回歸 a-exit 抄方法', {}, [_tbl, _mk('a-exit', '出場券', 'a-exit-q', '怎麼判斷？', 'check 1 分（方法方向對，但沒有說怎麼下結論）：只寫「把候選數代回原方程式」')], 1), '回歸：a 出場券照抄代入檢驗頁的方法得分沒有抓到'
assert check_own_work('回歸 b-exit 抄例 2', {}, [_ex2, _mk('b-exit', '出場券', 'b-exit-q', '解 x²＝15x', 'how 1 分（作法方向對但不完整）：只寫「移項提公因式」沒有解')], 1), '回歸：b 出場券照抄例 2 的作法得分沒有抓到'
assert check_own_work('回歸 b-think 抄例 3', {}, [_ex3, _mk('b-think', '自我解釋', 'b-think-q', '例 3 的兩個解是 x＝−1/3、x＝2/5', 'case 1 分（指出少考慮的情況，但沒有代入說明）：指出 3x＋1＝0（也就是 x＝−1/3）時是被同除排除掉的情況，但沒有代入說明')], 1), '回歸：b-think 照抄例 3 的 3x＋1＝0 得分沒有抓到'
assert check_own_work('回歸 c-exit 抄重根頁', {}, [_dbl, _mk('c-exit', '出場券', 'c-exit-q', '什麼情況下會得到重根？', 'double 1 分（舉出正確的例子，或說明出現的條件）：只說明分解後兩個一次因式相同，沒有舉例')], 1), '回歸：c 出場券照抄重根頁的條件得分沒有抓到'
# ───────── R13：只把別頁的句子換成本題的數就能拿分（第 12 次複審）─────────
# 任何短答／畫布頁（含錯誤分析）：部分給分舉例（0＜分數＜滿分）的概念若都已寫在本堂其他頁（含公布後的解析），
# 而且舉例裡沒有學生自己算出的式子，就等於「把前頁的檢查句換成題給的數」即可得分。
def check_swap_copy(where, meta, slides, i):
    s = slides[i]
    a = s.get('activity') or {}
    r_ = a.get('rubric') or {}
    crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r_.get('criteria', [])}
    prompt = norm(a.get('prompt', ''))
    texts = [norm(other_text(sl)) for j, sl in enumerate(slides) if j != i]
    raw_others = [other_text(sl) for j, sl in enumerate(slides) if j != i]
    errs = []
    for seg in segments(r_.get('graderNotes')):
        m = SEG.match(seg)
        if not m or m.group(1) not in crits:
            continue
        cid, score, ex = m.group(1), int(m.group(2)), m.group(4)
        if not 0 < score < max(crits[cid]):
            continue
        pieces = literal_pieces(ex)
        cs = concepts(' '.join(pieces) if pieces else positive_part(ex))
        if not cs or own_tokens(ex, prompt, texts):
            continue
        for t in raw_others:
            if cs <= concepts(t):
                errs.append(f'R13 {where}：{cid} {score} 分舉例「{ex}」的要點 {sorted(cs)} 已寫在別頁，換成本題的數就能拿分（沒有學生自己算出的式子）')
                break
    return errs


_faded = {'id': 'd-ex7-faded', 'activity': {'type': 'numeric', 'explanation': '$x+11=0$，$x=-11$。分解結果裡有已知的 $x=9$，可以確認 $m$ 沒有算錯。'}}
_old_d_err = {'id': 'd-error', 'phase': '錯誤分析', 'activity': _act('d-error-q', '小安：x＝1 代入 x²＋mx−6＝0……① 圈出錯誤', {'why': ['沒有說明', '只寫出更正後的答案，或只說明原因而沒有代回驗算', '說明錯誤的原因，並把更正後的答案代回原題驗算']},
                                                            'why 1 分（只寫出更正後的答案，或只說明原因而沒有代回驗算）：只寫「分解結果要包含已知的解 x＝1」，沒有把更正後的答案代回')}
assert check_swap_copy('回歸 d-error 換數抄句', {}, [_faded, _old_d_err], 1), '回歸：d-error 把 d-ex7-faded 的檢查句換成 1 就得分沒有抓到'
N_REG = 34

bad = 0
n_act = n_seg = 0
for l in LESSONS:
    lesson_json = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    slides = lesson_json['slides']
    for i, s in enumerate(slides):
        a = s.get('activity') or {}
        if a.get('type') not in ('short', 'canvas') or not a.get('rubric'):
            continue
        n_act += 1
        n_seg += len(segments(a['rubric'].get('graderNotes')))
        w = f'{l}:{s["id"]}'
        meta = {k: lesson_json.get(k) for k in ('title', 'description', 'objectives')}
        for e in (check_activity(w, a, published_roots(slides[:i]), s) + check_page_text(w, s) + check_verify(w, a) + check_what(w, a)
                  + check_hints(w, s) + check_pre_answer(w, meta, s) + check_pre_reviewed(w, meta, s) + check_whole_lesson(w, meta, slides, i) + check_own_work(w, meta, slides, i) + check_swap_copy(w, meta, slides, i)):
            bad += 1
            print('✗', e)
for e in VERIFY:
    msg = verify_entry(e)
    if msg:
        bad += 1
        print('✗', msg)
print(f"{'✓' if not bad else '✗'} 4-1 規準一致性（R1～R13）：{n_act} 個短答／畫布題、{n_seg} 段批改舉例、{len(VERIFY)} 種滿分驗算方法（SymPy：錯誤答案驗不過、正確答案驗得過），{bad} 筆問題（回歸案例 {N_REG} 組都抓到）")
sys.exit(1 if bad else 0)
