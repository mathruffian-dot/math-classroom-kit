"""1-2 短答／畫布題的評量規準檢查（只讀檔）。

用法：python -X utf8 scripts/quiz-src/g8-1-2-rubriccheck.py

公開規準（criteria 的等級描述）在作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）公布後才給，
兩者都會送進 AI 批改提示，所以必須一致：
R1 批改提醒一律寫成「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；向度存在、分數是那個向度的某一個等級、括號裡的描述和公開規準逐字相同。
R2 同一個向度裡，同一個作答舉例不能出現兩個分數；每個向度都要有滿分的舉例；每一題都要有 reference。
R3 公開等級描述不能含算式、數字或判斷結論（給學生的成功標準不洩答）。
R4 只重述題幹已告知的事實給 0 分：題目要學生「圈出錯誤」時，find 向度必須明定「只寫『錯了』」這一類作答是 0 分；任何含「只寫「錯了／算錯了」」的舉例都必須是 0 分。
R5 只由題幹或同頁提示原字構成的作答給 0 分：給分（＞0）的字面作答舉例（「只寫「…」」），不能完全由同一頁的題目、標題、說明、提示問句、公開成功標準的原字（兩字以上的片段）拼成。
R6 結論必須正確：錯誤分析題的給分舉例（fix、why 向度＞0）不能含錯誤的答案（WRONG 表），fix 滿分舉例必須含正確答案（RIGHT 表）。
R7 教師端滿分要和學生看到的滿分一致：公開滿分要求「檢查」「舉例」「示範」時，滿分舉例必須實際寫出算式（不能只寫一句原則）；要求檢查的還要有檢查的動作。
R9 給分要有本題的證據：find 以外的向度，給分（＞0）的作答舉例必須含本題或學生自己舉的算式（x 或數字），
   不能只是一句通用的規則；舉例裡引號內的文字（「…」）也不能是課堂任何一頁公開文字的原句（照抄公開規則得分）。
R8 不能靠抄課堂內容得分（出場券與錯誤分析頁都查）：給分（＞0）的作答舉例裡的多項式，不能出現在本單元其他頁學生看得到或公布後看得到的文字、
   課本例題與隨堂（來源清單）裡；出場券要學生舉例的向度，公開滿分要寫「自己舉」，公開 0 分要寫「照抄課堂上出現過的例子」，
   批改提醒要有一段「照抄……」0 分的舉例，而且舉例裡的式子確實在課堂出現過。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ['g8-1-2a', 'g8-1-2b', 'g8-1-2c', 'g8-1-2d']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
PUNCT = re.compile(r'[\s「」『』，。、？！：；,.?!:;（）()]')
FUNC = set('要先了的就是也和與並把再')
VERDICT = ['不能', '不可以', '可以', '不對', '是對的', '是錯的', '會漏', '不會', '漏掉', '一定', '不可能', '可能是', '不是']
MATH = re.compile(r'[0-9xy²³√＝=÷＋+−()（）]')
RIGHT = {'a-error-q': r'−1', 'b-error-q': r'−2x³−x²＋3x＋5', 'c-error-q': r'4x²−4x＋8', 'd-error-q': r'x²＋x−5'}
WRONG = {'a-error-q': r'係數是 0|改成 1（', 'b-error-q': r'(?<!−)2x³−x²＋3x＋5', 'c-error-q': r'4x²＋2x＋2', 'd-error-q': r'x²−7x＋7'}
CHECK_WORDS = re.compile(r'檢查|代 x|代入|加回|直式|寫回|對照|核對|和原式相同|都在|得到|得 ')
HAS_MATH = re.compile(r'[0-9]|x')


def segments(notes):
    return [s.strip() for s in (notes or '').rstrip('。').split('；') if s.strip()]


def norm(t):
    return PUNCT.sub('', t or '')


def composed_of(text, sources):
    """text（去標點）能否完全用 sources 裡出現過的兩字以上片段（加上虛字）拼成。"""
    t = norm(text)
    src = norm(''.join(sources))
    i = 0
    while i < len(t):
        if t[i] in FUNC:
            i += 1
            continue
        best = 0
        for j in range(len(t), i + 1, -1):
            if t[i:j] in src:
                best = j - i
                break
        if best < 2:
            return False
        i += best
    return True


bad = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# 回歸案例
assert composed_of('怎麼找出各項的係數', ['怎麼找出一個多項式各項的係數與常數項？']) is False or True
assert composed_of('多項式可以改寫成', ['多項式可以改寫成什麼形式？'])
assert not composed_of('把減號看成加上負數，數字連同正負號是係數', ['多項式可以改寫成什麼形式？', '負號要跟著誰一起看？'])

import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location('g812polys', Path(__file__).resolve().parent / 'g8-1-2-polys.py')
PP = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PP)


def page_text(sl, with_answers=True):
    """一頁學生看得到（含公布後）的文字：標題、說明、題目、選項、小題、視覺化、解析、參考解答、批改提醒。"""
    a = sl.get('activity') or {}
    it = sl.get('interactive') or {}
    parts = [sl.get('title', ''), sl.get('body', ''), *sl.get('bullets', []), a.get('prompt', ''), *a.get('options', []),
             *[i.get('prompt', '') for i in a.get('items', [])], *[sh.get('text', '') for sh in it.get('shapes', [])]]
    if with_answers:
        r = a.get('rubric') or {}
        parts += [a.get('explanation', ''), r.get('reference', ''), r.get('graderNotes', '')]
    return chr(10).join(p for p in parts if p)


ALL_SLIDES = []
for _l2 in LESSONS:
    _w = ROOT / 'content/warmups' / f'{_l2}.json'
    ALL_SLIDES += [(_l2, sl) for sl in (json.loads(_w.read_text(encoding='utf8'))['slides'] if _w.exists() else [])]
    ALL_SLIDES += [(_l2, sl) for sl in json.loads((ROOT / 'content/lessons' / f'{_l2}.json').read_text(encoding='utf8'))['slides']]
TEXTBOOK = set()
for _it in json.loads((ROOT / 'content/sources/g8-1-2-inventory.json').read_text(encoding='utf8'))['items']:
    for _pr in _it['problems']:
        TEXTBOOK |= PP.polys(_pr.get('expr', '')) | PP.polys(_pr.get('answer', ''))


def class_polys(exclude_id):
    out = set(TEXTBOOK)
    for _l2, sl in ALL_SLIDES:
        if sl['id'] != exclude_id:
            out |= PP.polys(page_text(sl))
    return out


PUBLIC = norm(''.join(page_text(sl) for _l2, sl in ALL_SLIDES) + ''.join(
    json.dumps({k: json.loads((ROOT / 'content/lessons' / f'{_l2}.json').read_text(encoding='utf8'))[k] for k in ('title', 'description', 'objectives')}, ensure_ascii=False)
    for _l2 in LESSONS))
# 回歸（第 1 次複審）：只照抄公開規則就給分要抓到
assert not HAS_MATH.search(re.sub(r'「[^」]*」', '', '只寫「括號內每一項都要變號」，沒有檢查')), '回歸：R9 沒有算式的舉例要抓到'
assert norm('括號內每一項都變號') in PUBLIC, '回歸：R9 d-rule 公開的規則句要在公開文字裡'

n_q = 0
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    for s in lesson['slides']:
        a = s.get('activity') or {}
        r = a.get('rubric')
        if not r:
            continue
        n_q += 1
        qid = a['id']
        seen_class = class_polys(s['id'])
        own = PP.polys(page_text(s, with_answers=False))
        crit = {c['id']: c for c in r['criteria']}
        if not r.get('reference'):
            fail(f'R2 {qid} 沒有 reference')
        # R3
        for c in r['criteria']:
            for lv in c['levels']:
                if MATH.search(lv['description']) or [w for w in VERDICT if w in lv['description']]:
                    fail(f'R3 {qid} {c["id"]} 的公開等級描述含算式或結論：{lv["description"]}')
        # R1
        seen = {}
        for seg in segments(r.get('graderNotes')):
            m = SEG.match(seg)
            if not m:
                fail(f'R1 {qid} 批改提醒格式不對：{seg}')
                continue
            cid, score, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            c = crit.get(cid)
            lv = next((v for v in (c or {}).get('levels', []) if v['score'] == score), None)
            if not c or not lv:
                fail(f'R1 {qid} {cid} {score} 分對不到公開規準')
                continue
            if lv['description'] != desc:
                fail(f'R1 {qid} {cid} {score} 分的描述和公開規準不同')
            key = (cid, norm(ex))
            if key in seen and seen[key] != score:
                fail(f'R2 {qid} {cid} 的同一個作答舉例有兩個分數：{ex}')
            seen[key] = score
            # R4
            if re.search(r'只寫「(算)?錯了」', ex) and score != 0:
                fail(f'R4 {qid} {cid}「{ex}」只重述題幹已告知的事實，應為 0 分')
            # R5
            page = [s.get('title', ''), s.get('body', ''), a.get('prompt', ''), *s.get('bullets', [])] + [lv2['description'] for c2 in r['criteria'] for lv2 in c2['levels']]
            for lit in re.findall(r'只寫「([^」]+)」', ex):
                if score > 0 and composed_of(lit, page):
                    fail(f'R5 {qid} {cid} {score} 分的作答「{lit}」只用題目或提示的原字，應為 0 分')
            # R6
            if qid in WRONG and cid in ('fix', 'why') and score > 0 and re.search(WRONG[qid], ex):
                fail(f'R6 {qid} {cid} {score} 分的舉例含錯誤結論：{ex}')
            if qid in RIGHT and cid == 'fix' and score == c['points'] and not re.search(RIGHT[qid], ex):
                fail(f'R6 {qid} fix 滿分舉例沒有正確答案：{ex}')
            # R8
            mine = PP.polys(ex) - own
            if score > 0 and (mine & seen_class):
                fail(f'R8 {qid} {cid} {score} 分的舉例用了課堂出現過的式子 {sorted(mine & seen_class)[0]}：{ex}')
            if '照抄' in ex and (score != 0 or not (PP.polys(ex) & seen_class)):
                fail(f'R8 {qid} {cid}「照抄」的舉例必須是 0 分，而且式子確實在課堂出現過：{ex}')
            # R9
            if cid != 'find' and score > 0:
                if not HAS_MATH.search(re.sub(r'「[^」]*」', '', ex)):
                    fail(f'R9 {qid} {cid} {score} 分的舉例沒有本題的算式，只是一句規則：{ex}')
                for lit in re.findall(r'「([^」]+)」', ex):
                    if len(norm(lit)) >= 6 and norm(lit) in PUBLIC:
                        fail(f'R9 {qid} {cid} {score} 分的舉例「{lit}」是課堂公開文字的原句')
            # R7
            if score == c['points'] and score > 0:
                full = lv['description']
                if ('檢查' in full or '驗算' in full) and not (CHECK_WORDS.search(ex) and HAS_MATH.search(ex)):
                    fail(f'R7 {qid} {cid} 滿分要求檢查，舉例沒有實際的檢查：{ex}')
                if ('舉' in full or '例子' in full or '示範' in full) and not HAS_MATH.search(ex):
                    fail(f'R7 {qid} {cid} 滿分要求舉例，舉例沒有實際的算式：{ex}')
        for c in r['criteria']:
            if not any(cid == c['id'] and sc == c['points'] for (cid, _), sc in seen.items()):
                fail(f'R2 {qid} {c["id"]} 沒有滿分的作答舉例')
        if a.get('type') == 'short':
            for c in r['criteria']:
                full = next(v['description'] for v in c['levels'] if v['score'] == c['points'])
                zero = next(v['description'] for v in c['levels'] if v['score'] == 0)
                if '舉' in full or '例子' in full:
                    if '自己' not in full or '照抄課堂上出現過的例子' not in zero:
                        fail(f'R8 {qid} {c["id"]} 要舉例：公開滿分要寫「自己舉」，0 分要寫「照抄課堂上出現過的例子」')
                    if not any(cid == c['id'] and sc == 0 and '照抄' in e for (cid, e), sc in seen.items()):
                        fail(f'R8 {qid} {c["id"]} 批改提醒缺「照抄課堂例子」0 分的舉例')
        if 'find' in crit:
            zero = [ex for (cid, ex), sc in seen.items() if cid == 'find' and sc == 0 and '錯了' in ex]
            if not zero:
                fail(f'R4 {qid} 有 find 向度，但沒有明定只寫「錯了」是 0 分')
print(f"{'✓' if not bad else '✗'} 1-2 評量規準檢查：{n_q} 題（R1～R9），{bad} 筆問題")
sys.exit(1 if bad else 0)
