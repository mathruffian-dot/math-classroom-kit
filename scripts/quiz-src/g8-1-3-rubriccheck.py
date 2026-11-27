"""1-3 短答／畫布題的評量規準檢查（只讀檔）。

用法：python -X utf8 scripts/quiz-src/g8-1-3-rubriccheck.py

公開規準（criteria 的等級描述）在作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）公布後才給，
兩者都會送進 AI 批改提示，所以必須一致：
R1 批改提醒一律寫成「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；向度要存在、分數要是那個向度的等級、括號裡的描述要和公開規準逐字相同。
R2 不矛盾：同一個向度裡，同一個作答舉例不能出現兩個分數；每個向度都要有 0 分與滿分的舉例。
R3 成功標準（公開等級描述）不含數字、算式、判斷結論（「不能」「錯在」等）。
R4 只重述題幹已告知的事實給 0 分：錯誤分析題（find 向度）一定要有「只寫『…錯了』」的 0 分舉例；任何給分舉例不能只是「錯了／有錯／不對」。
R5 只照抄題幹或頁面提示給 0 分：舉例裡寫「只重述題幹」「只照抄」的一定是 0 分。
R6 判斷結論必須正確：給分（＞0）的舉例不能含同學的錯誤結果（WRONG 表），滿分的更正舉例要含正確結果（RIGHT 表）。
R7 學生看到的滿分要求「驗算／舉例並驗證」時，滿分舉例要真的做到（含「代」「乘回」「驗算」「檢查」或「＝…，和…相同」）。
另附回歸案例：故意寫錯的批改提醒，每次執行都先確認抓得到。
"""
import json
import re
from fractions import Fraction
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSONS = [f'g8-1-3{c}' for c in 'abcdef']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
RESTATE = re.compile(r'只寫「[^」]*(錯了|有錯|不對)[^」]*」')
# 錯誤分析：同學的錯誤結果（給分舉例不能出現）、正確結果（滿分的更正舉例要出現）
WRONG = {'a-error-q': ['3x²−8'], 'b-error-q': ['3x²−24x＋16'], 'c-error-q': ['＝2x'], 'd-error-q': ['x＋7', '−12'], 'e-error-q': ['餘式 1/2', '＝1/2'], 'f-error-q': ['2x²−5x−7']}
RIGHT = {'a-error-q': '3x²＋10x−8', 'b-error-q': '9x²−24x＋16', 'c-error-q': '(1/2)x', 'd-error-q': '餘式 −4', 'e-error-q': '19/2', 'f-error-q': '2x²−5x＋1'}
# R9（第 2 次複審）：題目只要求「寫出正確的 A」時，等值的式子（例如沒展開的 (x−3)(2x＋1)＋4）也是正確答案
import importlib.util as _ilu  # noqa: E402
_ps = _ilu.spec_from_file_location('g813polys', Path(__file__).resolve().parent / 'g8-1-3-polys.py')
PL = _ilu.module_from_spec(_ps)
_ps.loader.exec_module(PL)
RIGHT_VAL = {'f-error-q': '2*x**2-5*x+1'}
# R13（第 5 次複審）：答案是數的題目，舉例裡寫出「和正確答案相等的算式」（例如 5＋9/2＝19/2）也是正確答案
RIGHT_NUM = {'e-error-q': Fraction(19, 2)}


def equiv_num(aid, ex):
    if aid not in RIGHT_NUM:
        return False
    for m in re.finditer(r'[0-9][0-9/＋−+\- ]*[0-9]', ex):
        t = m.group(0).replace('＋', '+').replace('−', '-').replace(' ', '')
        if not re.search(r'[+\-]', t) or t.endswith('/'):
            continue
        try:
            v = sum(Fraction(x) for x in re.findall(r'[+\-]?[0-9]+(?:/[0-9]+)?', t))
        except (ValueError, ZeroDivisionError):
            continue
        if v == RIGHT_NUM[aid]:
            return True
    return False


def equiv_right(aid, ex):
    if aid not in RIGHT_VAL:
        return False
    want = PL.parse(RIGHT_VAL[aid])
    for f in PL.MATHRUN.findall(ex):
        for pc in [PL.clean(f)] + PL.pieces(f):
            e = PL.parse(pc.strip().rstrip('('))
            if e is not None and (e - want).expand() == 0:
                return True
    return False


VERIFY = re.compile(r'代|乘回|驗算|檢查|核對|和被除式相同|和題目相同|相等|＝.*，.*＝')


def segments(notes):
    return [s.strip() for s in (notes or '').rstrip('。').split('；') if s.strip()]


def common_len(a, b):
    """兩段文字（去掉空白、標點）最長的共同片段長度。"""
    a, b = re.sub(r'[\s，。、]', '', a), re.sub(r'[\s，。、]', '', b)
    best = 0
    for i in range(len(a)):
        for j in range(i + best + 1, len(a) + 1):
            if a[i:j] in b:
                best = j - i
            else:
                break
    return best


def check_activity(aid, a, bad):
    rub = a.get('rubric') or {}
    crit = {c['id']: c for c in rub.get('criteria', [])}
    seen = {}
    have = {cid: set() for cid in crit}
    for seg in segments(rub.get('graderNotes')):
        m = SEG.match(seg)
        if not m:
            bad.append(f'R1 {aid}：格式不對「{seg}」')
            continue
        cid, score, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        c = crit.get(cid)
        if not c:
            bad.append(f'R1 {aid}：沒有向度 {cid}')
            continue
        lv = next((l_ for l_ in c['levels'] if l_['score'] == score), None)
        if not lv or lv['description'] != desc:
            bad.append(f'R1 {aid}：{cid} {score} 分的描述和公開規準不同')
        key = (cid, ex)
        if key in seen and seen[key] != score:
            bad.append(f'R2 {aid}：同一個舉例「{ex}」給了兩個分數')
        seen[key] = score
        have[cid].add(score)
        if score > 0 and re.fullmatch(r'只寫「?(錯了|有錯|不對|算錯了)」?', ex):
            bad.append(f'R4 {aid}：只說錯了卻給分「{ex}」')
        if ('只重述' in ex or '只照抄' in ex) and score > 0:
            bad.append(f'R5 {aid}：只重述／照抄卻給分「{ex}」')
        if score > 0 and aid in WRONG and cid == 'fix' and any(w in ex for w in WRONG[aid]) and not ex.startswith('改成'):
            bad.append(f'R6 {aid}：給分的更正舉例含錯誤結果「{ex}」')
        if aid in RIGHT and cid == 'fix' and score == c['points'] and RIGHT[aid] not in ex and not equiv_right(aid, ex):
            bad.append(f'R6 {aid}：滿分的更正舉例沒有正確結果 {RIGHT[aid]}「{ex}」')
        # R10（第 4 次複審）：求 A 的題目，「改了出錯的步驟」本身就寫出等值的正確 A，不能只給部分分；部分分只留給還沒寫出 A 的作答
        if aid in RIGHT_VAL and cid == 'fix' and 0 < score < c['points'] and '改成' in ex and '沒有寫出' not in ex:
            bad.append(f'R10 {aid}：更正了出錯的步驟就等於寫出等值的 A，不能只給 {score} 分「{ex}」')
        # R11（第 4 次複審）：「說明」給分至少要交代一個理由；只有算式、明寫「沒有說為什麼」的作答是 0 分
        if cid == 'explain' and score > 0 and re.search(r'沒有說為什麼|沒有說明為什麼', ex) and not re.search(r'為了|因為|是要|才能', ex):
            bad.append(f'R11 {aid}：說明沒有任何理由卻給 {score} 分「{ex}」')
        if cid == 'fix' and score < c['points'] and equiv_num(aid, ex):
            bad.append(f'R13 {aid}：舉例寫出和正確答案相等的算式，卻只給 {score} 分「{ex}」')
        if aid in RIGHT and cid == 'fix' and score < c['points'] and equiv_right(aid, ex):
            bad.append(f'R9 {aid}：舉例已寫出等值的正確答案，卻只給 {score} 分「{ex}」')
        if cid in ('check', 'example') and score == c['points'] and not VERIFY.search(ex):
            bad.append(f'R7 {aid}：{cid} 滿分舉例沒有實際驗算「{ex}」')
    for cid, c in crit.items():
        if 0 not in have[cid] or c['points'] not in have[cid]:
            bad.append(f'R2 {aid}：{cid} 缺 0 分或滿分的舉例')
        for lv in c['levels']:
            if re.search(r'[0-9x²√＝=±]|不能|錯在', lv['description']):
                bad.append(f'R3 {aid}：成功標準含算式或結論「{lv["description"]}」')
    # R8（Codex 首輪第 6 項）：0 分舉例引號裡的作答，不能又出現在同一向度的給分舉例裡；錯誤的停止理由（餘式是分數）只能是 0 分
    for (cid, ex), sc in seen.items():
        if sc != 0:
            continue
        for q in re.findall(r'「([^」]{2,})」', ex):
            for (cid2, ex2), sc2 in seen.items():
                if cid2 == cid and sc2 > 0 and ex2.startswith('只') and common_len(q, ex2) >= 3:
                    bad.append(f'R8 {aid}：0 分的「{q}」也出現在 {sc2} 分的舉例「{ex2}」')
    for (cid, ex), sc in seen.items():
        if cid == 'stop' and sc > 0 and re.search(r'分數，所以停|是數字，所以停', ex):
            bad.append(f'R8 {aid}：錯誤的停止理由給分「{ex}」')
    if 'find' in crit and not any(RESTATE.search(ex) and s == 0 for (cid, ex), s in seen.items() if cid == 'find'):
        bad.append(f'R4 {aid}：find 向度沒有「只寫『…錯了』給 0 分」的舉例')


def selftest():
    crit = [{'id': 'find', 'points': 2, 'levels': [{'score': 0, 'description': '甲'}, {'score': 1, 'description': '乙'}, {'score': 2, 'description': '丙'}]},
            {'id': 'fix', 'points': 2, 'levels': [{'score': 0, 'description': '丁'}, {'score': 1, 'description': '戊'}, {'score': 2, 'description': '己'}]}]
    cases = [
        ('find 1 分（乙）：只寫「小明錯了」；find 0 分（甲）：x；find 2 分（丙）：y；fix 0 分（丁）：z；fix 2 分（己）：3x²＋10x−8', 'R4'),
        ('find 0 分（甲）：只寫「錯了」；find 2 分（丙）：y；fix 0 分（丁）：z；fix 2 分（己）：寫出 3x²−8', 'R6'),
        ('find 0 分（甲）：只寫「錯了」；find 2 分（乙）：y；fix 0 分（丁）：z；fix 2 分（己）：3x²＋10x−8', 'R1'),
    ]
    cases += [
        ('find 0 分（甲）：只寫「錯了」；find 2 分（丙）：y；fix 0 分（丁）：只重述題目「缺項要補 0」；fix 1 分（戊）：只寫出要補 0，沒有說明；fix 2 分（己）：3x²＋10x−8', 'R8'),
    ]
    # 第 2 次複審：f-error 把等值的 A＝(x−3)(2x＋1)＋4 只給 1 分
    bad = []
    old = 'find 0 分（甲）：只寫「錯了」；find 2 分（丙）：y；fix 0 分（丁）：z；fix 1 分（戊）：改成 (x−3)(2x＋1)＋4，沒有展開；fix 2 分（己）：寫出 2x²−5x−3＋4＝2x²−5x＋1'
    check_activity('f-error-q', {'rubric': {'criteria': crit, 'graderNotes': old}}, bad)
    assert any(b.startswith('R9') for b in bad), f'SELFTEST R9 沒抓到：{bad}'
    # R10 回歸：第 3 次複審後的 f-error 1 分例
    bad = []
    old = 'find 0 分（甲）：只寫「錯了」；find 2 分（丙）：y；fix 0 分（丁）：z；fix 1 分（戊）：把第①步的 −4 改成 ＋4，但第②、③步還沒有重算；fix 2 分（己）：寫出 2x²−5x−3＋4＝2x²−5x＋1'
    check_activity('f-error-q', {'rubric': {'criteria': crit, 'graderNotes': old}}, bad)
    assert any(b.startswith('R10') for b in bad), f'SELFTEST R10 沒抓到：{bad}'
    # R11 回歸：第 3 次複審後的 b-exit 說明 1 分例（只有算式、沒有理由）
    bad = []
    old = 'explain 0 分（甲）：x；explain 2 分（丙）：y；explain 1 分（乙）：用直式寫出 (x²−3)(x＋2)＝x³＋2x²−3x−6，但沒有說為什麼要對齊、為什麼補 0'
    check_activity('b-exit', {'rubric': {'criteria': [{'id': 'explain', 'points': 2, 'levels': [{'score': i, 'description': d} for i, d in enumerate('甲乙丙')]}], 'graderNotes': old}}, bad)
    assert any(b.startswith('R11') for b in bad), f'SELFTEST R11 沒抓到：{bad}'
    # R13 回歸：第 4 次複審後的 e-error 1 分例
    bad = []
    old = 'find 0 分（甲）：x；find 1 分（乙）：y；find 2 分（丙）：z；fix 0 分（丁）：照抄；fix 1 分（戊）：改成 5＋9/2，沒有算出餘式；fix 2 分（己）：寫出商式 x−3/2、餘式 19/2'
    check_activity('e-error-q', {'rubric': {'criteria': crit, 'graderNotes': old}}, bad)
    assert any(b.startswith('R13') for b in bad), f'SELFTEST R13 沒抓到：{bad}'
    # R12 回歸：f-exit 舊的「只寫『乘回去』」1 分
    bad = []
    _sl = [{'id': 'f-relation', 'body': '被除式＝除式×商式＋餘式'}, {'id': 'f-exit', 'phase': '出場券', 'activity': {'id': 'f-exit-q', 'type': 'short', 'prompt': '怎麼用「被除式＝除式×商式＋餘式」檢查？',
           'rubric': {'graderNotes': 'explain 1 分（有說明，但不完整或理由不清楚）：只寫「乘回去」，沒有說要加餘式、和誰比較'}}}]
    check_own_work('f-exit-q', _sl, 1, bad)
    assert any(b.startswith('R12') for b in bad), 'SELFTEST R12 沒抓到'
    for notes, rule in cases:
        bad = []
        check_activity('a-error-q', {'rubric': {'criteria': crit, 'graderNotes': notes}}, bad)
        assert any(b.startswith(rule) for b in bad), f'SELFTEST {rule} 沒抓到：{bad}'
    print(f'✓ 回歸案例 {len(cases) + 5} 個都抓得到')


# ───────── R12（第 3 次複審，照 4-1 的通則）：出場券的給分舉例要含學生自己算出的式子 ─────────
# 整堂資料一開課就送到學生端：方法、條件、例題的式子都可以照抄。所以出場券每一個給分舉例（＞0 分），
# 都必須含至少一個學生自己算出來的式子（含「＝」與數字、至少 4 個字），而且不在題幹、也不在本堂任何其他頁（含公布後的內容）。
MATH_TOK = re.compile(r'[0-9x²³＋−＝×÷·()/a-d ]{4,}')


def _norm(t):
    return re.sub(r'\s', '', (t or '').replace('+', '＋').replace('-', '−').replace('=', '＝').replace('^2', '²').replace('^3', '³').replace('$', ''))


def own_tokens(ex, prompt, texts):
    out = []
    for t in MATH_TOK.findall(_norm(ex)):
        t = t.strip('()')
        if '＝' not in t or not re.search(r'\d', t) or len(t) < 4 or t in prompt:
            continue
        if any(t in x_ for x_ in texts):
            continue
        out.append(t)
    return out


def page_all_text(s):
    """一頁學生可能看到的全部文字（公布前後、步驟、說明、截圖登記的式子），轉成全形比對。"""
    a = s.get('activity') or {}
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', []), a.get('prompt', ''), a.get('explanation', ''),
             *a.get('options', []), *[it.get('prompt', '') + ' ' + it.get('answer', '') for it in a.get('items', [])], (a.get('rubric') or {}).get('reference', '')]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    return _norm(' '.join(parts))


def check_own_work(aid, slides, i, bad):
    s = slides[i]
    if s.get('phase') != '出場券':
        return
    a = s.get('activity') or {}
    prompt = _norm(a.get('prompt', ''))
    texts = [page_all_text(sl) for j, sl in enumerate(slides) if j != i]
    for seg in segments((a.get('rubric') or {}).get('graderNotes')):
        m = SEG.match(seg)
        if not m or int(m.group(2)) == 0:
            continue
        # 第 4 次複審：「說明」向度的部分分（未滿分）可以只有正確但不完整的方法敘述（例如「用乘積除以已知的單項式」）；
        # 滿分的說明、以及「舉例」向度的給分，仍要含學生自己算出的式子
        crit_ = next((c for c in (a.get('rubric') or {}).get('criteria', []) if c['id'] == m.group(1)), None)
        if m.group(1) == 'explain' and crit_ and int(m.group(2)) < crit_['points']:
            continue
        if not own_tokens(m.group(4), prompt, texts):
            bad.append(f'R12 {aid}：{m.group(1)} {m.group(2)} 分舉例「{m.group(4)}」沒有學生自己算出的式子（只寫方法、條件或照抄別頁的式子也能拿分）')


def main():
    selftest()
    bad = []
    n = 0
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        for i, s in enumerate(les['slides']):
            a = s.get('activity') or {}
            if a.get('type') in ('short', 'canvas'):
                n += 1
                check_activity(a['id'], a, bad)
                check_own_work(a['id'], les['slides'], i, bad)
    for b in bad:
        print('✗', b)
    print(f"{'✓' if not bad else '✗'} 評量規準檢查：{n} 題（錯誤分析 6、出場券 6），{len(bad)} 筆")
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
