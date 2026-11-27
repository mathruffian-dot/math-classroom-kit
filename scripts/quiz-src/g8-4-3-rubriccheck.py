"""4-3 短答／畫布題的評量規準檢查（只讀檔；複製自 g8-4-1-rubriccheck.py 後改成 4-3 版，2026-11-26 第 2 次複審後新增）。

用法：python -X utf8 scripts/quiz-src/g8-4-3-rubriccheck.py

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
4-3 另加：
R8 錯誤分析的 find 分界：0 分＝只說有錯或圈錯步驟，1 分＝圈對第一個錯誤的步驟，2 分＝再指出具體的錯因（公開等級要照這個寫）。
R9 只抄前頁已公布的一般說法給 0 分：給分（＞0）的舉例不能是「抄……」；
   只重述題幹已告知的事實或通用口號（GENERIC：有錯、代回去、要驗算、要檢查、寬比長小……）給 0 分。
R10 舉例要真的落在標的等級：給分（＞0）的「只……」部分作答，標的公開等級不能要求「每個／每一個／全部」（部分作答不符合）；
    0 分的等級描述若寫「沒有……任何……」，0 分舉例不能已經做到一部分（以 R11 的重述表為準）。
R11 1 分描述不能被「只重述題幹已給的數或句子」滿足：RESTATE 表列出每題可能的重述作答，批改提醒必須把它明定為 0 分。
R12 錯誤分析與出場券的頁標題、眉標、body 不能出現任何給分舉例的關鍵式子（含運算符號、≈ 或小數的算式片段）。
附 4-3 回歸案例：第 2 次複審的 a-error 只說有錯、a-exit 只寫代回去、b-exit 抄一般說法、c-error 98.89 兩個分數、c-exit 寬比長小。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g843eqs', HERE / 'g8-4-3-eqs.py')
EQ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(EQ)
LESSONS = ['g8-4-3a', 'g8-4-3b', 'g8-4-3c']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
PUNCT = re.compile(r'[\s「」『』，。、？！：；,.?!:;]')
FUNC = set('要先了的就是也和與並')
RESTATE_ERR = re.compile(r'^(算)?錯了$|^有錯$|^不對$|^錯誤$|^是錯的$|^有錯誤$')
# R6：各題的正確／錯誤結論（只檢查給分舉例；「圈出……」是指出步驟，不算作答結論，先去掉）
CONCLUSIONS = {
    'a-error-q': {'find': {'wrong': r'第[①②④]步'}, 'fix': {'wrong': r'單價 12 元'}},
    'b-error-q': {'find': {'wrong': r'第[①③④]步'}, 'fix': {'wrong': r'40/21|路寬 40 公尺'}},
    'c-error-q': {'find': {'wrong': r'第[①②④]步'}, 'fix': {'wrong': r'198'}},
    'a-exit-q': {'answer': {'wrong': r'小芳對', 'right': r'−10、−9'}},
    'b-exit-q': {'check': {'wrong': r'捨去 x＝15|售價 15', 'right': r'68'}},
    'c-exit-q': {'how': {'wrong': r'2\.8'}},
}
# R11：只重述題幹已給的數或句子的作答（要在批改提醒裡明定 0 分）
RESTATE = {
    'b-exit-q': {'road': ['760 是剩下的草地面積']},
    'c-exit-q': {'check': ['寬比長小']},
    'a-exit-q': {'check': ['代回去']},
}
# R11 補強：公開 1 分必須要求一項題幹沒有直接給的動作（關鍵詞）
LEVEL1_NEEDS = {
    'b-exit-q': {'road': '扣掉路寬'},
    'c-exit-q': {'check': '正確檢查'},
}
GENERIC = re.compile(r'^(有錯|錯了|算錯了|不對|代回去|要代回|要驗算|要檢查|檢查一下|寬比長小|四塊草地拼成一個長方形)$')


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
    rest = re.sub(r'[\s、，或和與及]', '', rest)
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
    asks_find = '圈出' in prompt and '錯' in prompt
    concl = CONCLUSIONS.get(a.get('id'), {})
    # R8：find 的公開分界
    if 'find' in crits:
        f = crits['find']
        if not ('有錯' in f.get(0, '') and '圈對第一個' in f.get(1, '') and '錯因' not in f.get(1, '').replace('沒有說明錯因', '') and '錯因' in f.get(2, '')):
            errs.append(f'R8 {where}：find 的公開等級不是「0 只說有錯／1 圈對第一個錯步／2 再指出錯因」：{f}')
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
        # R9：只抄（前頁的一般說法、同學的答案）不能給分；只重述題幹或通用口號不能給分
        # R10：部分作答不能落在要求「每個／全部」的等級
        if score > 0 and ex.startswith('只') and re.search(r'每個|每一個|全部', crits[cid][score]):
            errs.append(f'R10 {where}：{cid} {score} 分的作答「{ex}」只做了一部分，公開等級「{crits[cid][score]}」卻要求每個／全部')
        if score > 0 and re.match(r'^只?抄', ex):
            errs.append(f'R9 {where}：{cid} {score} 分的作答「{ex}」只是抄寫')
        for q in re.findall(r'「([^」]+)」', ex) if ex.startswith('只') else []:
            if score > 0 and GENERIC.match(norm(q)):
                errs.append(f'R9 {where}：{cid} {score} 分的作答「{ex}」只是重述題幹或通用口號')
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
    for cid, kw in LEVEL1_NEEDS.get(a.get('id'), {}).items():
        if kw not in crits.get(cid, {}).get(1, ''):
            errs.append(f'R11 {where}：{cid} 公開 1 分「{crits.get(cid, {}).get(1)}」沒有要求「{kw}」，只重述題幹就可能符合')
    for cid, outs in RESTATE.get(a.get('id'), {}).items():
        for t in outs:
            if not any(SEG.match(g) and SEG.match(g).group(1) == cid and int(SEG.match(g).group(2)) == 0 and t in SEG.match(g).group(4)
                       for g in segments(r.get('graderNotes'))):
                errs.append(f'R11 {where}：只重述題幹的「{t}」沒有明定 {cid} 0 分')
            for g in segments(r.get('graderNotes')):
                mm = SEG.match(g)
                if mm and mm.group(1) == cid and int(mm.group(2)) > 0 and norm(t) == norm(''.join(re.findall(r'「([^」]+)」', mm.group(4)))):
                    errs.append(f'R11 {where}：只重述題幹的「{t}」給了 {mm.group(2)} 分')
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


def page_leaks(where, slide, a):
    """R12：頁標題、眉標、body 不能出現給分舉例的關鍵式子。"""
    errs = []
    keep = lambda t: re.sub(r'[\s「」『』，。、？！：；,?!:;]', '', t or '')  # noqa: E731  保留小數點（1.405 和 1405 不同）
    page = keep(' '.join([slide.get('title', ''), slide.get('eyebrow', ''), slide.get('body', '')]))
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if not m or int(m.group(2)) == 0:
            continue
        for tok in re.findall(r'[0-9x(（√−-][0-9x()（）＋+\-−×÷＝=.≈/√²]{2,}', m.group(4)):
            t = keep(tok).rstrip('.')
            if re.search(r'\d', t) and (re.search(r'[×÷＝=≈]|\)\(|）（', t) or re.search(r'\d\.\d', t)) and len(t) >= 3 and t in page:
                errs.append(f'R12 {where}：頁面標題／眉標／body 出現給分舉例的關鍵式「{tok}」')
    return errs


def _act(aid, prompt, crits, notes, ref=''):
    return {'id': aid, 'type': 'short', 'prompt': prompt,
            'rubric': {'criteria': [{'id': c, 'levels': [{'score': i, 'description': d} for i, d in enumerate(lv)]} for c, lv in crits.items()],
                       'reference': ref, 'graderNotes': notes}}


def _has(errs, rule):
    return any(e.startswith(rule) for e in errs)


# ───────── 回歸案例（4-3 第 2 次複審）─────────
_FIND_OLD = ['未指出錯誤', '只說有錯，沒有指出錯在哪裡', '圈出第一個不成立的步驟，並說明錯在哪裡']
_r = _act('a-error-q', '小華……① 圈出第一個錯的步驟 ② 寫出正確的過程與答案', {'find': _FIND_OLD},
          f'find 2 分（{_FIND_OLD[2]}）：圈出第③步並指出正負號放反；find 1 分（{_FIND_OLD[1]}）：只寫「錯了」')
_e = check_activity('回歸 a-error 只說有錯', _r, set())
assert _has(_e, 'R8') and _has(_e, 'R4'), f'回歸：a-error 只說有錯得 1 分沒有抓到 {_e}'
_A = ['沒有檢查', '只檢查其中一個解，或沒有對照題目的條件', '逐一把每個解對照題目的條件檢查']
_r = _act('a-exit-q', '小芳……她的答案對嗎？', {'check': _A}, f'check 2 分（{_A[2]}）：檢查 x＝9 與 x＝−10 兩組；check 1 分（{_A[1]}）：只寫「代回去」')
assert _has(check_activity('回歸 a-exit 代回去', _r, set()), 'R9'), '回歸：a-exit 只寫代回去得 1 分沒有抓到'
_B = ['沒有說明或說錯', '說了一般的理由，但沒有對應到這一題的算式', '說明這樣列式的理由，並把這一題算式的每一部分對應到圖形中的長度與面積']
_r = _act('b-exit-q', '(1) 說明 (40−x)(22−x)＝760 為什麼可以這樣列', {'road': _B},
          f'road 2 分（{_B[2]}）：說明 40−x、22−x、760 各代表什麼；road 1 分（{_B[1]}）：抄課堂上的一般說法，沒有對應這一題')
assert _has(check_activity('回歸 b-exit 抄一般說法', _r, set()), 'R9'), '回歸：b-exit 抄一般說法得 1 分沒有抓到'
_F = ['沒有更正或更正錯誤', '更正了出錯的步驟，但後面的計算或結論有誤', '從出錯的步驟起重算，題目要的答案正確']
_r = _act('c-error-q', '小傑……', {'fix': _F}, f'fix 2 分（{_F[2]}）：正根約 98.89 公分，負根不合；fix 1 分（{_F[1]}）：正根約 98.89 公分，負根不合')
assert _has(check_activity('回歸 c-error 98.89', _r, set()), 'R2'), '回歸：c-error 同一作答兩個分數沒有抓到'
_C = ['沒有說明', '有檢查，但沒有判斷每個解，或驗證的方法確認不了答案', '依題意判斷每個解是否合理，並用題目的一個條件驗證答案']
_r = _act('c-exit-q', '長方形的長比寬多 5 公分……', {'check': _C}, f'check 2 分（{_C[2]}）：說明 x≈−6.4 不合，並算 1.4×6.4＝8.96；check 1 分（{_C[1]}）：只寫「寬比長小」')
assert _has(check_activity('回歸 c-exit 寬比長小', _r, set()), 'R9'), '回歸：c-exit 只寫寬比長小得 1 分沒有抓到'
_B1 = ['沒有解釋這一題算式的任何一部分', '解釋了這一題算式中的一部分代表什麼', '說明這樣列式的理由，並把這一題算式的每一部分對應到圖形中的長度與面積']
_r = _act('b-exit-q', '(1) 長 40 公尺、寬 22 公尺的草地……剩下 760 平方公尺。說明 (40−x)(22−x)＝760 為什麼可以這樣列', {'road': _B1},
          f'road 2 分（{_B1[2]}）：說明 40−x、22−x、760 各代表什麼；road 1 分（{_B1[1]}）：說明 40−x 是長方向剩下的長度')
assert _has(check_activity('回歸 b-exit 重述 760', _r, set()), 'R11'), '回歸：b-exit 只重述 760 沒有明定 0 分沒有抓到'
_C1 = ['沒有對解作任何實際的檢查', '依題意判斷了每個解是否合理，或實際驗證了答案，只做到其中一項', '依題意判斷每個解是否合理，並用題目的一個條件實際驗證答案']
_r = _act('c-exit-q', '長方形的長比寬多 5 公分……', {'check': _C1},
          f'check 2 分（{_C1[2]}）：說明 x≈−6.4 不合，並算 1.4×6.4＝8.96；check 1 分（{_C1[1]}）：只說明 x≈−6.4 是負數、寬不能是負的；check 0 分（{_C1[0]}）：只寫「寬比長小」')
assert _has(check_activity('回歸 c-exit 只檢查負根', _r, set()), 'R10'), '回歸：c-exit 只檢查一個解卻落在「每個解」的等級沒有抓到'
_s12 = {'title': '小華算出的單價', 'body': '提示：14×12＝168', 'eyebrow': '13 / 當小老師'}
_r = _act('a-error-q', '① 圈出第一個錯的步驟', {'why': ['沒有', '一項', '兩項']}, 'why 2 分（兩項）：說明正負號放反，並代回 14×12＝168')
assert _has(page_leaks('回歸 頁面寫出關鍵式', _s12, _r), 'R12'), '回歸：頁面 body 寫出給分舉例的關鍵式沒有抓到'
_r = _act('b-exit-q', '(1) ……剩下 760 平方公尺', {'road': _B1},
          f'road 2 分（{_B1[2]}）：說明 40−x、22−x、760 各代表什麼；road 0 分（{_B1[0]}）：只寫「760 是剩下的草地面積」（題目已告知）')
assert _has(check_activity('回歸 b-exit 舊 1 分描述', _r, set()), 'R11'), '回歸：公開 1 分退回舊文沒有抓到'
_r = _act('c-exit-q', '……', {'how': ['沒有', '取位錯', '完整']}, 'how 1 分（取位錯）：算出 1.405，沒有取到小數點後第一位；how 2 分（完整）：先算 √61≈7.81，再得 1.4')
assert _has(page_leaks('回歸 body 寫出 1.405', {'title': 't', 'body': '計算結果是 1.405'}, _r), 'R12'), '回歸：body 寫出小數 1.405 沒有抓到'
N_REG = 10

bad = 0
n_act = n_seg = 0
for l in LESSONS:
    slides = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    for i, s in enumerate(slides):
        a = s.get('activity') or {}
        if a.get('type') not in ('short', 'canvas') or not a.get('rubric'):
            continue
        n_act += 1
        n_seg += len(segments(a['rubric'].get('graderNotes')))
        for e in check_activity(f'{l}:{s["id"]}', a, published_roots(slides[:i]), s) + page_leaks(f'{l}:{s["id"]}', s, a):
            bad += 1
            print('✗', e)
print(f"{'✓' if not bad else '✗'} 4-3 規準一致性（R1～R12）：{n_act} 個短答／畫布題、{n_seg} 段批改舉例，{bad} 筆問題（回歸案例 {N_REG} 組都抓到）")
sys.exit(1 if bad else 0)
