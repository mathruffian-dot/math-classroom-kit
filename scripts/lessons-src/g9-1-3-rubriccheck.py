r"""九上 1-3 短答／畫布題的評量規準自查（只讀檔）。

用法：python -B -X utf8 scripts/lessons-src/g9-1-3-rubriccheck.py（先跑 node scripts/lessons-src/g9-1-3.mjs）
公開規準（criteria 的等級描述）作答前就送給學生；教師批改提醒（graderNotes）與參考解答公布後才給，兩者都進 AI 批改提示，所以要一致：
R1 批改提醒每一段都寫成「向度 分數 分（公開等級描述）：作答舉例」，向度存在、分數是那個向度的等級、描述和公開規準逐字相同。
R2 同一個向度裡，同一個作答舉例不能有兩個分數；每個向度都要有滿分舉例。
R3 不能靠抄前頁得分：每一題都要有「只抄／只重述」的 0 分舉例；給分舉例不能只是前面各頁公布的答案或參考解答原句。
R4 只重述題幹已告知的事實給 0 分：錯誤分析題已告知「有錯」，find 向度的 0 分等級要涵蓋「只說有錯」，而且批改提醒要有
   「錯了／不對」的 0 分舉例；find 1 分＝指出第一個錯步、2 分＝再說明錯因。
R5 只用題幹或同頁原字組成的作答給 0 分：「只寫「…」」的引號作答若完全由題目、頁標題、頁說明的原字組成，必須是 0 分。
R7 照抄錯誤分析裡同學的錯式（WRONG 表）不得給分。R8 判斷多人說法的題，作答舉例判斷對的人數＝分數。
R6 判斷結論要正確：公開等級提到判斷時要寫「判斷對」；給分的作答舉例要含正確結論、不能含錯誤結論（CONCL 表）。
R9 公開等級要求「舉例／數據」，題目就要明寫。
R10 同一作答不能同時落在兩個等級：0 分舉例是「只寫結論」時，1 分等級不可寫成「有結論／判斷對了，但沒有…」（第 3 次複審 c 出場券）。
R12 出場券、自我解釋的每個給分舉例（＞0 分）都要含學生在本題自己算出的式子：含「＝」或「≠」與數字，
    不在題幹、也不在本堂任何其他頁（含公布後的解析、參考解答）與課程欄位。只寫方法、條件或照抄別頁的式子最多 0 分（照 4-1 通則）。
另外：公開等級描述不含數字、算式、判斷結論（產生器 crit() 已擋，這裡再檢查一次）。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = [f'g9-1-3{x}' for x in 'abcd']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
BANNED = re.compile(r'[0-9＝=÷＋+−△∠°]|不能|不可以|不相似|一定|錯誤的|正確的是')
# R7：錯誤分析的同學錯式（照抄就是沒更正）：含這些字的作答舉例只能是 0 分
WRONG = {'a-exit-q': ['172.5'], 'a-error-q': ['120°'], 'b-error-q': ['FG＝16', '＝16'], 'c-error-q': ['20/3', '8/3', '△ADE∼△ABC']}
# R8：判斷兩人（或多人）說法的題：作答舉例裡判斷對的人數＝分數（照公開等級「只有一人判斷對 1、兩人都判斷對 2」）
JUDGE = {'d-error-q': {'小妍': '錯', '小翊': '對'}}
# 回歸案例（第 2 次複審）：c 出場券題目原本沒寫「舉例」
assert not re.search(r'舉.{0,3}例|例子', '為什麼兩個三角形只要兩組對應角相等就相似？如果目前只知道一組對應角相等、其餘角度未知呢？')
# R6：給分舉例必須含的正確結論、不能含的錯誤結論
CONCL = {
    'b-ex3-q': {'judge': {'right': r'不一定', 'wrong': r'^「?一定相似'}},
    # 第 3 次複審：c 出場券改成新情境 (1) △ABC∼△EDF (2) 有一個 40° 角的兩個三角形不一定相似
    'c-exit-q': {'two': {'right': r'△ABC∼△EDF', 'wrong': r'不相似|△ABC∼△DEF', 'min': 2}, 'one': {'right': r'不一定', 'wrong': r'^「?一定相似'}},
    'b-exit-q': {'judge': {'right': r'不相似', 'wrong': r'^「?相似'}},
    # 第 2 次複審：「角的兩邊平行」不是完整理由（要同方向），只寫這句不可給分；滿分要有「同方向」或「同位角」
    'a-exit-q': {'ang': {'right': r'同方向|同位角', 'wrong': r'^只寫「角的兩邊平行」', 'min': 2}},
}
# R9：公開等級要求「舉例」，題目就必須要求舉例（否則回應了題目的作答會被扣分）
ASK_WORDS = {'舉例': r'舉.{0,3}例|例子', '數據': r'數據|數字'}
bad, n_rub, n_seg = [], 0, 0

# ───────── R10：0 分「只寫結論」和 1 分等級描述不可重疊 ─────────
CONCL_ONLY = re.compile(r'^(一定|不一定)?(相似|不相似)$|^(對|錯|正確|錯誤|不一定)$')
LV1_LOOSE = re.compile(r'有結論|有判斷|判斷對了，但沒有(理由|說明|舉例)')


def check_r10(where, crits, segs):
    out = []
    for cid, lv in crits.items():
        zero = [q for g in segs if (m := SEG.match(g)) and m.group(1) == cid and m.group(2) == '0' for q in re.findall(r'只寫「([^」]+)」', m.group(4))]
        if any(CONCL_ONLY.match(re.sub(r'[\s，。、]', '', q)) for q in zero) and LV1_LOOSE.search(lv.get(1, '')):
            out.append(f'{where} {cid}：0 分舉例只寫結論，但 1 分等級「{lv[1]}」也涵蓋只寫結論（R10）')
    return out


# 回歸（第 3 次複審）：舊 c 出場券 two 向度
assert check_r10('回歸', {'two': {0: '沒有說明', 1: '有結論，但推理依據不完整', 2: '…'}}, ['two 0 分（沒有說明）：只抄題目「兩組對應角相等」，或只寫「一定相似」']), '回歸：R10 沒抓到'

# ───────── R13：要舉反例的向度，給分等級必須要求例子真的是反例（第 4 次複審：兩個都是 40°、70°、70° 的三角形相似，卻能拿滿分）─────────
CE_CRITS = {'c-exit-q': {'one': ('內角組合不同', '內角組合相同')}}


def check_r13(where, aid, crits):
    out = []
    for cid, (need, zero) in CE_CRITS.get(aid, {}).items():
        lv = crits.get(cid, {})
        if any(need not in d for sc, d in lv.items() if sc > 0) or zero not in lv.get(0, ''):
            out.append(f'{where} {cid}：給分等級沒有要求例子真的是反例（要寫「{need}」，0 分要涵蓋「{zero}」）（R13）')
    return out


assert check_r13('回歸', 'c-exit-q', {'one': {0: '判斷不對，或沒有用內角說明', 1: '判斷對了，並寫出兩個三角形的內角，但沒有檢查內角和', 2: '判斷對了，寫出兩個三角形的內角，檢查內角和，並比較兩組內角'}}), '回歸：R13 沒抓到'

# ───────── R12：出場券、自我解釋的給分要對應學生自己的演算 ─────────
RECALL_PHASES = ('出場券', '自我解釋')
MATH_TOK = re.compile(r'[0-9A-Za-z∠△°′.＋+－−\-×÷／/：:＝=≠∼()（）]+')


def mnorm(t):
    t = t or ''
    t = re.sub(r'\^\{?\\circ\}?', '°', t)
    t = re.sub(r"\^\{?\\prime\}?|'", '′', t)
    for a, b in ((r'\angle', '∠'), (r'\triangle', '△'), (r'\sim', '∼'), (r'\neq', '≠'), (r'\ne', '≠'), (r'\div', '÷'), (r'\times', '×'), (r'\overline', '')):
        t = t.replace(a, b)
    t = re.sub(r'\\[dt]?frac\{([^}]*)\}\{([^}]*)\}', r'\1/\2', t)
    t = re.sub(r'[\s${}]', '', t)
    return t.replace('=', '＝').replace('-', '－').replace('−', '－').replace('+', '＋').replace(':', '：').replace('(', '（').replace(')', '）')


def strings(x, skip=('notes', 'graderNotes')):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from strings(y, skip)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in skip:
                yield from strings(v, skip)


def own_tokens(ex, prompt, texts):
    out = []
    for t in MATH_TOK.findall(mnorm(ex)):
        if not re.search(r'[＝≠]', t) or not re.search(r'\d', t) or len(t) < 4 or t in prompt:
            continue
        if any(t in x for x in texts):
            continue
        out.append(t)
    return out


def check_r12(where, meta, slides, i):
    sl = slides[i]
    if sl.get('phase') not in RECALL_PHASES:
        return []
    a = sl.get('activity') or {}
    prompt = mnorm(a.get('prompt', ''))
    texts = [mnorm('\n'.join(strings(x))) for j, x in enumerate(slides) if j != i]
    texts.append(mnorm('\n'.join(strings(meta))))
    me = {k: v for k, v in sl.items() if k != 'activity'}
    texts.append(mnorm('\n'.join(strings(me))))
    out = []
    for g in [x.strip() for x in (a.get('rubric') or {}).get('graderNotes', '').rstrip('。').split('；') if x.strip()]:
        m = SEG.match(g)
        if not m or int(m.group(2)) == 0:
            continue
        if not own_tokens(m.group(4), prompt, texts):
            out.append(f'{where} {m.group(1)} {m.group(2)} 分舉例「{m.group(4)}」沒有學生自己算出的式子（只寫方法、條件或照抄別頁也能拿分）（R12）')
    return out


# 回歸（第 3 次複審）：舊 c 出場券的推理在 c-aa 公布解析裡；舊 a 出場券只寫性質
_aa = {'id': 'c-aa', 'activity': {'explanation': '內角和 180°，第三角也相等，三組角相等的三角形相似'}}
_mk = lambda sid, prompt, notes: {'id': sid, 'phase': '出場券', 'activity': {'id': sid + '-q', 'prompt': prompt, 'rubric': {'graderNotes': notes}}}
assert check_r12('回歸', {}, [_aa, _mk('c-exit', '兩組對應角相等時一定相似嗎？', 'two 2 分（…）：「內角和 180°，第三角也相等，三組角相等的三角形相似」')], 1), '回歸：R12 沒抓到照抄公布解析'
assert check_r12('回歸', {}, [_mk('a-exit', '縮放 r 倍，邊長、角度怎麼變？', 'what 2 分（…）：「邊長變 r 倍，角度不變」')], 0), '回歸：R12 沒抓到只寫性質'
assert not check_r12('回歸', {}, [_aa, _mk('c-exit', '∠A＝50°、∠B＝75°', 'two 1 分（…）：只寫「∠C＝180°－50°－75°＝55°」')], 1), '回歸：R12 誤判自己算的式子'


def norm(t):
    return re.sub(r'[\s「」，。、？！：；,.?!:;（）()]', '', t or '')


for lid in IDS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
    published = []  # 前面各頁公布後的文字（解析、參考解答）
    meta = {k: lesson.get(k) for k in ('title', 'description', 'objectives')}
    for si, s in enumerate(lesson['slides']):
        a = s.get('activity') or {}
        r = a.get('rubric')
        if r:
            n_rub += 1
            where = f"{lid} {s['id']}"
            crits = {c['id']: {lv['score']: lv['description'] for lv in c['levels']} for c in r['criteria']}
            for cid, lv in crits.items():
                for d in lv.values():
                    if BANNED.search(d):
                        bad.append(f'{where} {cid}：公開等級含數字、算式或結論「{d}」')
                    if '判斷' in d and not re.search(r'判斷對|判斷不對|沒有判斷', d):
                        bad.append(f'{where} {cid}：等級提到判斷，要寫「判斷對」（R6）')
                if sorted(lv) != list(range(max(lv) + 1)):
                    bad.append(f'{where} {cid}：等級分數要從 0 連續')
            segs = [x.strip() for x in r.get('graderNotes', '').rstrip('。').split('；') if x.strip()]
            seen, full, zero_copy = {}, set(), False
            for g in segs:
                n_seg += 1
                m = SEG.match(g)
                if not m:
                    bad.append(f'{where}：批改提醒格式不對「{g[:30]}」（R1）')
                    continue
                cid, sc, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
                if cid not in crits or sc not in crits[cid] or crits[cid][sc] != desc:
                    bad.append(f'{where}：「{cid} {sc} 分（{desc}）」和公開規準不一致（R1）')
                    continue
                for e in re.split(r'，或|或', ex):
                    k = (cid, norm(e))
                    if k in seen and seen[k] != sc:
                        bad.append(f'{where} {cid}：同一個舉例「{e}」有兩個分數（R2）')
                    seen[k] = sc
                if sc == max(crits[cid]):
                    full.add(cid)
                if sc == 0 and re.search(r'只抄|只重述|錯了|不對', ex):
                    zero_copy = True
                # R5：只寫「…」完全由題目、頁標題、頁說明的原字組成 ⇒ 0 分
                src = norm(a.get('prompt', '') + s.get('title', '') + s.get('body', ''))
                for q in re.findall(r'只寫「([^」]+)」', ex):
                    if norm(q) and norm(q) in src and sc != 0:
                        bad.append(f'{where} {cid}：只寫題幹原字「{q}」卻給 {sc} 分（R5）')
                # R3：給分舉例不能只是前頁公布的句子
                if sc > 0:
                    for q in re.findall(r'「([^」]+)」', ex):
                        if len(norm(q)) >= 6 and any(norm(q) in norm(p) for p in published):
                            bad.append(f'{where} {cid}：給分舉例「{q}」是前頁公布過的原句（R3）')
                # R7：照抄錯式不給分
                for w in WRONG.get(a['id'], []):
                    if sc > 0 and w in ex and not re.search(r'改成|應為|更正', ex.split(w)[0][-6:]):
                        bad.append(f'{where} {cid} {sc} 分：舉例含同學的錯式「{w}」（R7）')
                # R8：判斷人數一致
                if a['id'] in JUDGE and cid == 'judge':
                    truth = JUDGE[a['id']]
                    for e in re.split(r'，或', ex):
                        said = {}
                        m2 = re.search(r'兩人都(正確|錯誤)', e)
                        if m2:
                            said = {n: '對' if m2.group(1) == '正確' else '錯' for n in truth}
                        for n in truth:
                            m3 = re.search(n + r'(正確|錯誤|對|錯)', e)
                            if m3:
                                said[n] = '對' if m3.group(1) in ('正確', '對') else '錯'
                        n_right = sum(1 for n, v in said.items() if truth[n] == v)
                        if n_right != sc:
                            bad.append(f'{where} judge：「{e}」判斷對 {n_right} 人，卻給 {sc} 分（R8）')
                # R6：結論
                rule = CONCL.get(a['id'], {}).get(cid)
                if rule and sc > 0:
                    if sc >= rule.get('min', 1) and not re.search(rule['right'], ex):
                        bad.append(f'{where} {cid} {sc} 分：給分舉例沒有正確結論「{ex}」（R6）')
                    if re.search(rule['wrong'], ex):
                        bad.append(f'{where} {cid} {sc} 分：給分舉例含錯誤結論「{ex}」（R6）')
            for cid, lv in crits.items():
                for w, rx in ASK_WORDS.items():
                    if any(w in d for d in lv.values()) and not re.search(rx, a.get('prompt', '')):
                        bad.append(f'{where} {cid}：等級要求「{w}」，題目卻沒有要求（R9）')
            bad += check_r10(where, crits, segs) + check_r12(where, meta, lesson['slides'], si) + check_r13(where, a['id'], crits)
            for cid in crits:
                if cid not in full:
                    bad.append(f'{where} {cid}：沒有滿分舉例（R2）')
            if not zero_copy:
                bad.append(f'{where}：沒有「只抄／只重述／只說錯了」的 0 分舉例（R3、R4）')
            if 'find' in crits:
                f = crits['find']
                if '只說有錯' not in f[0] or '第一個' not in f[1] or '原因' not in f[2]:
                    bad.append(f'{where} find：等級要是「只說有錯 0／指出第一個錯步 1／再說明錯因 2」（R4）')
                if not any(g.startswith('find 0 分') and re.search(r'錯了|不對', g) for g in segs):
                    bad.append(f'{where} find：要有「只說錯了」的 0 分舉例（R4）')
        published += [a.get('explanation', ''), (a.get('rubric') or {}).get('reference', '')]

print(f'短答／畫布題 {n_rub} 題、批改提醒 {n_seg} 段')
if bad:
    print('\n'.join(bad))
    print(f'✗ {len(bad)} 項')
    sys.exit(1)
print('✓ R1～R13（無 R11）全部通過：舉的例子必須真的是反例（R13）、出場券給分要有學生自己算的式子（R12）、只寫結論不會同時是 0 分和 1 分（R10）、題目沒要求的不扣分（R9）、照抄同學錯式只給 0 分（R7）、判斷題的分數＝判斷對的人數（R8）、公開等級與批改提醒一致、沒有兩個分數、抄前頁／重述題幹／只用題幹原字都是 0 分、給分舉例的結論正確')
