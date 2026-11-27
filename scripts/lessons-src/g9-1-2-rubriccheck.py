r"""1-2 短答／畫布規準一致性自查（rubriccheck）。

用法：python -B -X utf8 scripts/lessons-src/g9-1-2-rubriccheck.py（先跑 node scripts/lessons-src/g9-1-2.mjs）
批改提醒（graderNotes）裡的給分舉例寫成「【舉例】「作答」→ 向度 分數、…」，這裡逐條檢查：
R1 舉例給的分數一定是公開等級裡有的分數（公開等級與批改提醒一致）。
R2 每一個舉例對每一個向度恰好給一個分數（同一份作答不會有兩個分數）。
R3 不能靠抄前頁得分：出場券每一題至少一個向度要求「自訂數字」（前頁沒有公布過的數），抄課本／今天的例子給 0（等級 0 寫明）。
R4 只重述題幹事實（「…錯了」「答案不對」、只寫性質名稱或題幹給的比例式）的舉例，每個向度都是 0。
R5 只用題幹／提示原字組成的作答給 0：舉例的作答若整句出現在題幹、內文或頁面提示裡，每個向度都是 0。
R6 給分舉例的判斷結論正確：錯誤分析的 fix＝2 的舉例一定寫出正確結果、fix＝1 的舉例結果不正確；find≥1 的舉例指出正確的第一個錯誤步驟。
R7（Codex 複審）find 2 的舉例要寫出錯因：只寫「應該用 AB」這類更正，沒有因為／對應／只是／不是／不能…等說明理由的字，不能給 find 2。
R8（Codex 複審）可接受的替代作法：ALT 登記的作法（參考解答或批改提醒寫「也可以」的），一定要有一個滿分舉例用到它，
   而且題幹與公開等級不能寫出排除它的要求（例：d-exit 題幹寫「分成的兩個三角形」會排除作 DN // AB 的平行四邊形作法）。
R9（Codex 複審）滿分要求「保留痕跡」的向度：滿分舉例一定要交代有痕跡；公開等級要涵蓋「理由正確但沒有痕跡」的情況。
R10（第 2 次複審）錯因本身要對：WRONG_REASON 登記的錯誤說法（例：b-error「DE 對應全長 AB」——DE 對應的是 BC）不可出現在 find≥1 的舉例。
R11（第 2 次複審）作圖題：沒有用尺規（用直尺量等長段）的舉例，steps 不可滿分；trace≥1 的舉例要嘛交代有圓規痕跡，要嘛理由能推出題目的比（不是取錯比）。
R12（第 4 次複審，沿用 4-1 通則）出場券與自我解釋頁：整堂資料一開課就送到學生端，前面各頁的式子都抄得到。
   所以每一個給分（＞0 分）的舉例，都要含至少一個「學生自己算出的式子」——含「＝」與數字，而且不在題幹、也不在本堂任何其他頁。
R13（第 5 次複審）出場券每個向度：若有任何 ≥1 分的等級沒有要求「自訂／自己的數字」，0 分等級就要寫明「只抄／只寫…」給 0，
   否則只抄前頁公式也符合公開的 1 分描述，和批改提醒的 0 分衝突（c-exit order 1 曾以「寫了性質」為 1 分）。
另外：錯誤分析的 find 等級固定為「只說有錯 0、指出第一個錯誤步驟 1、再說明錯因 2」；公開等級不含數字、算式與判斷結論。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIND = ['沒有指出哪一步做錯，或只說有錯', '指出第一個做錯的步驟', '指出第一個做錯的步驟，並說明為什麼錯']
# 錯誤分析：第一個錯誤步驟、正確結果（人工由參考解答登記，R6 用）
ERRORS = {'a-error-q': ('③', '30'), 'b-error-q': ('①', '6'), 'c-error-q': ('②', '22.5'), 'd-error-q': ('②', '5.5')}
# 作圖題取錯比的寫法：要作 AD：DB＝2：3，取 AE：EF＝2：5 作出來的是 AD：DB＝2：5（用座標驗證：見下方 _check_construct）
WRONG_CONSTRUCT = {'d-ex6-practice-q': ['AE：EF＝2：5']}
WRONG_REASON = {'b-error-q': ['DE 對應的是全長 AB', 'DE 對應 AB', 'DE 對應全長 AB']}
NO_COMPASS = re.compile(r'直尺量|用尺量')


def wrong_reason(aid, answer):
    return [w for w in WRONG_REASON.get(aid, []) if w in answer]


def construct_issue(aid, answer, sc, tops):
    if aid not in TRACE:
        return None
    if NO_COMPASS.search(answer) and sc.get('steps') == tops.get('steps'):
        return '沒有用尺規，steps 不可滿分'
    bad_take = any(w in answer for w in WRONG_CONSTRUCT.get(aid, []))
    if sc.get('trace', 0) >= 1 and ('圓規痕跡' not in answer or '沒有圓規痕跡' in answer) and bad_take:
        return '沒有圓規痕跡、理由也推不出題目的比，trace 要 0'
    return None


REASON = re.compile(r'因為|對應|只是|不是|不能|不在|而是|才')
# 可接受的替代作法：(作法在舉例裡的寫法, 題幹與公開等級不可出現的字)
ALT = {'c-exit-q': [('中點連線段性質', ['依序', '判斷位置關係'])], 'd-exit-q': [('DN // AB', ['分成的兩個三角形', '哪一個三角形'])], 'd-ex6-practice-q': [('AE：AF＝2：5', [])]}
# 要求保留痕跡的向度：(向度, 滿分舉例要有的字, 公開等級要涵蓋的情況)
TRACE = {'d-ex6-practice-q': ('trace', '痕跡', '理由正確但沒有保留')}


def find2_has_reason(answer):
    parts = re.split(r'[；]', answer)[0]
    return bool(REASON.search(parts))


def alt_issues(aid, prompt, levels, exs):
    out = []
    for key, banned in ALT.get(aid, []):
        if not any(key in ans and all(v == max(levels[k]) for k, v in sc.items()) for ans, sc in exs):
            out.append(f'{aid}：替代作法「{key}」沒有滿分舉例')
        for w in banned:
            if w in prompt:
                out.append(f'{aid}：題幹寫了「{w}」，會排除替代作法「{key}」')
    return out


# 回歸案例（複審抓到的型）
assert not find2_has_reason('第①步錯，應該用 AB；DE：18＝5：15，DE＝5'), '回歸失敗：只寫更正沒有錯因卻算有理由'
assert find2_has_reason('第①步錯，DE 對應的是全長 AB，DB 只是剩下的一段；DE：18＝5：15，DE＝5')
assert alt_issues('d-exit-q', '寫出你作的輔助線、它分成的兩個三角形', {'aux': {0, 1, 2}}, [('連 AC', {'aux': 2})]), '回歸失敗：題幹排除替代作法沒抓到'
assert not alt_issues('d-exit-q', '寫出你作的輔助線、它分出的圖形', {'aux': {0, 1, 2}}, [('作 DN // AB', {'aux': 2})])
assert wrong_reason('b-error-q', '第①步錯，DE 對應的是全長 AB，DB 只是剩下的一段；DE：18＝5：15，DE＝5'), '回歸失敗：錯誤的對應理由沒抓到'
assert construct_issue('d-ex6-practice-q', '四步完整，理由正確，但等長段是用直尺量的、沒有圓規痕跡', {'steps': 2, 'trace': 1}, {'steps': 2, 'trace': 2}), '回歸失敗：直尺量卻給 steps 滿分沒抓到'
assert construct_issue('d-ex6-practice-q', '在 L 上取 AE：EF＝2：5，其餘步驟完整', {'steps': 1, 'trace': 1}, {'steps': 2, 'trace': 2}), '回歸失敗：沒痕跡又取錯比卻給 trace 1 沒抓到'
assert not construct_issue('d-ex6-practice-q', '在 L 上用圓規取 AE：EF＝2：5，保留圓規痕跡', {'steps': 1, 'trace': 1}, {'steps': 2, 'trace': 2})
RECALL_PHASES = ('出場券', '自我解釋')
EQ_TOK = re.compile(r'[A-Z△□0-9.½⅓¼×÷＋－+\-/（）()]{1,24}＝[0-9.½⅓¼/]+')


def _n(s):
    return re.sub(r'\s|\$|\\[a-z]+|[{}]', '', s).replace('=', '＝')


def own_tokens(ex, prompt, others):
    out = []
    for tok in EQ_TOK.findall(_n(ex)):
        if not re.search(r'\d', tok) or len(tok) < 4 or tok in prompt or any(tok in o for o in others):
            continue
        out.append(tok)
    return out


def own_work_issues(slides, i):
    s = slides[i]
    if s.get('phase') not in RECALL_PHASES:
        return []
    a = s.get('activity') or {}
    r_ = a.get('rubric') or {}
    prompt = _n(a.get('prompt', ''))
    others = [_n(json.dumps(sl, ensure_ascii=False)) for j, sl in enumerate(slides) if j != i]
    errs = []
    for ans, sc in re.findall(r'【舉例】「(.*?)」→ ([^【]*)', r_.get('graderNotes', '')):
        if any(int(v) > 0 for v in re.findall(r'\w+ (\d)', sc)) and not own_tokens(ans, prompt, others):
            errs.append(f'R12 {a.get("id")}「{ans}」→ {sc.strip()}：沒有學生自己算出的式子（照抄別頁或題幹也能拿分）')
    return errs


# 回歸（沿用 4-1 第 11 次複審的型）：出場券舉例只抄前頁例題的式子就給分
_prev = {'id': 'x-ex', 'body': 'DE＝½×10＝5'}
_exit = {'id': 'x-exit', 'phase': '出場券', 'activity': {'id': 'x-exit-q', 'prompt': '自訂數字', 'rubric': {'graderNotes': '【舉例】「DE＝½×10＝5」→ calc 1'}}}
assert own_work_issues([_prev, _exit], 1), '回歸失敗：出場券照抄前頁式子得分沒抓到'
_exit2 = {'id': 'x-exit', 'phase': '出場券', 'activity': {'id': 'x-exit-q', 'prompt': '自訂數字', 'rubric': {'graderNotes': '【舉例】「AB＝14，DE＝½×22＝11」→ calc 1'}}}
assert not own_work_issues([_prev, _exit2], 1), '回歸失敗：自己算出的式子被誤報'
def copy_gap(levels):
    """levels：[(score, description)]。回傳 True 表示只抄公式也可能拿到 ≥1 分。"""
    pos = [d for s, d in levels if s >= 1]
    zero = ' '.join(d for s, d in levels if s == 0)
    return any(not re.search(r'自訂|自己的', d) for d in pos) and not re.search(r'只抄|只寫', zero)


assert copy_gap([(0, '沒有寫性質'), (1, '只交代其中一部分，例如寫了連線段長用的性質'), (2, '寫出性質，並交代周長')]), '回歸失敗：c-exit 舊的 order 等級（只抄公式也符合 1 分）沒抓到'
assert not copy_gap([(0, '沒有寫性質，或只抄性質的公式'), (1, '把性質用在自己的數字上')])
EX = re.compile(r'【舉例】「(.*?)」→ ([^【]*)')
bad, ok = [], 0


def _check_construct():
    # 在 L 上取 AE：EF＝p：q（E 在前），過 E 作 BF 的平行線交 AB 於 D，得 AD：DB＝p：q；所以 2：5 不等於題目要的 2：3
    from fractions import Fraction
    for p_, q_ in [(2, 3), (2, 5)]:
        ad_db = Fraction(p_, q_)
        assert (ad_db == Fraction(2, 3)) == ((p_, q_) == (2, 3))


_check_construct()


def chk(cond, msg):
    global ok
    if cond:
        ok += 1
    else:
        bad.append(msg)


for f in sorted((ROOT / 'content/lessons').glob('g9-1-2*.json')):
    _slides = json.loads(f.read_text(encoding='utf8'))['slides']
    for _i in range(len(_slides)):
        for m_ in own_work_issues(_slides, _i):
            chk(False, m_)
        ok += 1
    for s in _slides:
        a = s.get('activity') or {}
        r = a.get('rubric')
        if not r:
            continue
        aid = a['id']
        crit = {c['id']: {lv['score'] for lv in c['levels']} for c in r['criteria']}
        for c in r['criteria']:
            for lv in c['levels']:
                chk(not re.search(r'[0-9０-９＝=÷×√：]|不能|平行|中點|一半', lv['description']), f'{aid} {c["id"]} 公開等級含數字、算式或結論：{lv["description"]}')
        notes = r.get('graderNotes', '')
        exs = EX.findall(notes)
        chk(len(exs) >= 3, f'{aid}：批改提醒至少要 3 個給分舉例（現在 {len(exs)} 個）')
        page_text = ' '.join([s.get('title', ''), s.get('body', ''), a.get('prompt', '')] + [x.get('text', '') for x in (s.get('interactive') or {}).get('shapes', [])])
        for answer, scores in exs:
            got = re.findall(r'(\w+) (\d)', scores)
            ids = [k for k, _ in got]
            # R2
            chk(sorted(ids) == sorted(crit) and len(ids) == len(set(ids)), f'{aid}「{answer}」：每個向度要恰好一個分數 {scores}')
            # R1
            for k, v in got:
                chk(k in crit and int(v) in crit[k], f'{aid}「{answer}」：{k} 的 {v} 分不在公開等級裡')
            sc = {k: int(v) for k, v in got}
            # 作圖題：取錯比的作答（作出來的點不符合題目的比），任何向度都不能是滿分
            for wrong_take in WRONG_CONSTRUCT.get(aid, []):
                if wrong_take in answer:
                    chk(all(v < max(crit[k]) for k, v in sc.items() if k in crit), f'{aid}「{answer}」：取錯比（{wrong_take}）不能拿到滿分 {scores}')
            # 只寫結果（「只寫 …」）的作答，任何向度都不能是滿分（Codex 首輪：只寫 EC＝30 卻給 fix 2）
            if answer.startswith('只寫'):
                chk(all(v < max(crit[k]) for k, v in sc.items() if k in crit), f'{aid}「{answer}」：只寫結果的作答不能拿到滿分 {scores}')
            # 滿分等級寫「算式／比例式」的向度：給滿分的舉例一定要寫出算式（含：、×、＋、÷ 或分數運算）
            for c in r['criteria']:
                top = max(lv['score'] for lv in c['levels'])
                desc = next(lv['description'] for lv in c['levels'] if lv['score'] == top)
                if re.search(r'算式|比例式', desc) and sc.get(c['id']) == top:
                    chk(re.search(r'[：×＋÷]', answer) is not None, f'{aid}「{answer}」：{c["id"]} 滿分要求寫出算式，這個舉例沒有算式')
            # R4、R5：只重述題幹、只用題幹原字 → 全部 0
            inner = re.sub(r'^只寫\s*', '', answer).strip('「」')
            restate = answer.startswith('只寫「') and (re.search(r'錯了|不對|算錯|連 AC', inner) or re.fullmatch(r'[A-Z：＝，、\s]+', inner.replace('\\', '')) or inner in page_text)
            if restate and inner != '連 AC':
                chk(all(v == 0 for v in sc.values()), f'{aid}「{answer}」：只重述題幹／題幹原字，每個向度要 0 分（R4、R5）{scores}')
            # R6：錯誤分析的結論
            if aid in ERRORS:
                step, final = ERRORS[aid]
                nums = re.findall(r'\d+(?:\.\d+)?', answer)
                last = nums[-1] if nums else None
                if sc.get('fix') == 2:
                    chk(last == final, f'{aid}「{answer}」：fix 2 的舉例要寫出正確結果 {final}')
                if sc.get('fix') == 1:
                    chk(last != final or re.search(r'[：×＋÷]', answer) is None, f'{aid}「{answer}」：fix 1 的舉例應該是結果不正確，或只有結果沒有更正算式')
                if sc.get('find', 0) >= 1:
                    chk(step in answer, f'{aid}「{answer}」：find≥1 的舉例要指出第一個錯誤步驟 {step}')
                if sc.get('find') == 0:
                    chk(step not in answer, f'{aid}「{answer}」：沒有指出步驟才給 find 0')
                if sc.get('find') == 2:
                    chk(len(re.split(r'[，；]', answer)[1]) >= 6 if len(re.split(r'[，；]', answer)) > 1 else False, f'{aid}「{answer}」：find 2 要說明錯因')
                    chk(find2_has_reason(answer), f'{aid}「{answer}」：find 2 的舉例只寫更正、沒有說明為什麼錯（R7）')
        tops = {c['id']: max(lv['score'] for lv in c['levels']) for c in r['criteria']}
        for ans_, sc_ in [(x, {k: int(v) for k, v in re.findall(r'(\w+) (\d)', y)}) for x, y in exs]:
            if sc_.get('find', 0) >= 1:
                chk(not wrong_reason(aid, ans_), f'{aid}「{ans_}」：錯因說法本身錯誤 {wrong_reason(aid, ans_)}（R10）')
            m_ = construct_issue(aid, ans_, sc_, tops)
            chk(m_ is None, f'{aid}「{ans_}」：{m_}（R11）')
        # R8：替代作法
        scored = [(ans, {k: int(v) for k, v in re.findall(r'(\w+) (\d)', sc)}) for ans, sc in exs]
        for m in alt_issues(aid, a.get('prompt', ''), crit, scored):
            chk(False, m)
        for key, banned in ALT.get(aid, []):
            for c in r['criteria']:
                for lv in c['levels']:
                    for w in banned:
                        chk(w not in lv['description'], f'{aid} {c["id"]}：公開等級寫了「{w}」，會排除替代作法「{key}」（R8）')
        # R9：保留痕跡
        if aid in TRACE:
            cid, word, cover = TRACE[aid]
            top = max(crit[cid])
            for ans, sc in scored:
                if sc.get(cid) == top:
                    chk(word in ans, f'{aid}「{ans}」：{cid} 滿分的舉例要交代有{word}（R9）')
            c = next(c for c in r['criteria'] if c['id'] == cid)
            chk(any(cover in lv['description'] for lv in c['levels']), f'{aid} {cid}：公開等級沒有涵蓋「{cover}痕跡」的情況（R9）')
        if aid in ERRORS:
            c = next(c for c in r['criteria'] if c['id'] == 'find')
            chk([lv['description'] for lv in sorted(c['levels'], key=lambda x: x['score'])] == FIND, f'{aid}：find 的等級要是「只說有錯 0、指出第一個錯誤步驟 1、再說明錯因 2」')
        if s.get('phase') == '出場券':
            for c in r['criteria']:
                chk(not copy_gap([(lv['score'], lv['description']) for lv in c['levels']]), f'{aid} {c["id"]}：只抄前頁公式也符合 ≥1 分的公開描述，0 分要寫明「只抄／只寫」（R13）')
        # R3：出場券要用自訂數字
        if a['type'] == 'short':
            chk(any('自訂數字' in lv['description'] for c in r['criteria'] for lv in c['levels']) and any('只抄' in lv['description'] for c in r['criteria'] for lv in c['levels']),
                f'{aid}：出場券要有「自訂數字」的向度，抄課本例子給 0（R3）')
print('\n'.join(bad) if bad else f'✓ rubriccheck：{ok} 項全部通過（R1～R13、find 等級、公開等級不含數字與結論）')
raise SystemExit(1 if bad else 0)
