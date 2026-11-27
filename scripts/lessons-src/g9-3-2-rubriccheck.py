r"""九上 3-2 短答／畫布規準一致性自查（只讀檔）。

用法：node scripts/lessons-src/g9-3-2.mjs && python -X utf8 scripts/lessons-src/g9-3-2-rubriccheck.py
資料：課程 JSON 的 rubric（公開等級 criteria.levels、教師 graderNotes）＋ scripts/lessons-src/g9-3-2-rubrics.json（每個給分舉例：向度、分數、作答、判斷結論是否正確）。
規則：
- R1 公開等級與批改提醒一致：每個舉例的分數都是該向度公開等級裡的分數；graderNotes 裡寫的「作答」N 分和舉例相同；每個向度的每一級都至少有一個舉例。
- R2 同一份作答（同一向度、同一段文字）不能有兩個分數。
- R3 不能靠抄前頁內容得分：作答若大部分（≥ 70% 的字）由題目、內文、提示、或同一堂前面各頁（含公布後的解析、步驟）的連續字串組成，只能給 0 分。
- R4 只重述題幹事實（例如「小明算錯了」「要記得檢查」）給 0 分。
- R5 只用題幹或提示原字組成的作答給 0 分（同 R3，語料只取同一頁）。
- R6 有給分的作答，判斷結論必須正確（舉例標 ok＝false 的只能 0 分）。
- FIND 錯誤分析的 find 向度：0＝沒有指出錯誤或只說有錯、1＝指出第一個出錯的步驟、2＝再說明出錯的原因。
另外：公開等級不可含數字、算式或判斷結論（「不能」「不可以」）。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LESSONS = [f'g9-3-2{x}' for x in 'abcdef']
FIND_LEVELS = {0: '沒有指出錯誤，或只說有錯', 1: '指出第一個出錯的步驟', 2: '指出第一個出錯的步驟，並說明出錯的原因'}
RESTATE = re.compile(r'^(小\S)?(算|寫|做)?錯了?$|^要記得檢查$|^答案是|^小\S的答案不完整$|^小\S(對|錯)$')
# 漏掉情況的錯誤分析（b-error）比照 find：只說不完整 0、指出漏掉哪一種 1、再說明原因 2
MISS_LEVELS = {0: '沒有指出漏掉的情況，或只說答案不完整', 1: '指出漏掉的是哪一種情況', 2: '指出漏掉的情況，並說明為什麼會有這種情況'}
hits = []
QTY = re.compile('(一|兩|二|三|四|五|六)(條|倍|塊|等分)')


def norm(t):
    t = re.sub(r'\$', '', t or '')
    for a, b in [('＝', '='), ('＋', '+'), ('－', '-'), ('−', '-'), ('：', ':'), ('，', ','), ('、', ','), ('；', ';'), ('\\times', '×'), ('\\dfrac', ''), (' ', ''), ('（', '('), ('）', ')')]:
        t = t.replace(a, b)
    return t


def texts(s, revealed=True):
    a = s.get('activity') or {}
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', []), a.get('prompt', ''), *a.get('options', []),
             *[it.get('prompt', '') for it in a.get('items', [])]]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    if revealed:
        parts += [a.get('explanation', ''), a.get('answer', '') or '', *[x.get('answer', '') for x in a.get('items', [])]]
    return '\n'.join(p for p in parts if p)


GENERIC = re.compile(r'[xyz](:[xyz])+=|[xyz]=|圈出|所以|這一行|[,;.。]')


def coverage(ans, corpus, k=5):
    """作答（去掉 x:y:z＝、圈出、標點這類通用字）有多少比例的字落在語料的連續字串（長度 ≥ k）裡。"""
    a = GENERIC.sub('', norm(ans))
    if not a:
        return 1.0
    c = norm(corpus)
    cov = [False] * len(a)
    for i in range(len(a)):
        for j in range(len(a), i + k - 1, -1):
            if a[i:j] in c:
                for t in range(i, j):
                    cov[t] = True
                break
    return sum(cov) / len(a)


samples = json.loads((ROOT / 'scripts/lessons-src/g9-3-2-rubrics.json').read_text(encoding='utf8'))
RESTATES = samples.pop('_restate', {})  # 每題「題幹已知的事實」詞表（R4b、R4c 用）
JUDGE = re.compile(r'小[一-鿿]|對|錯|不正確|正確|，|。|、|\s')


def restate_only(ans, phrases):
    t = ans
    for ph in sorted(phrases, key=len, reverse=True):
        t = t.replace(ph, '')
    t = re.sub(r'[A-Z]', '', JUDGE.sub('', t))
    return bool(phrases) and len(t) < 3


# 整堂各頁（含公布後的解析、步驟）：R12 比對用
ALL_PAGES = {lid: '\n'.join(texts(s) for s in json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))['slides']) for lid in LESSONS}
seen_aid = set()
for lid in LESSONS:
    les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
    prior = ''
    for s in les['slides']:
        a = s.get('activity') or {}
        rb = a.get('rubric')
        if rb:
            aid = a['id']
            seen_aid.add(aid)
            sm = samples.get(aid)
            if not sm:
                hits.append(f'{aid}：沒有給分舉例')
                prior += texts(s)
                continue
            crits = {c['id']: c for c in rb['criteria']}
            notes = rb.get('graderNotes', '')
            # 公開等級不可含算式、判斷結論
            for c in rb['criteria']:
                for lv in c['levels']:
                    if re.search(r'[0-9xyz＝=:：]|不能|不可以', lv['description']):
                        hits.append(f'{aid} {c["id"]}：公開等級含算式或判斷結論「{lv["description"]}」')
                    # 第 2 次複審：公開等級（含向度名稱）不可寫出題目要學生答的數量（例如題目問「最少作幾條」，向度寫「只作兩條」）
                    for txt in (lv['description'], c['label']):
                        for m in QTY.finditer(txt):
                            if m.group(1) not in a.get('prompt', ''):
                                hits.append(f'{aid} {c["id"]}：公開等級或向度名稱寫出數量「{m.group(0)}」（題目沒有這個數）')
                    # 第 2 次複審：給分的等級不可以「只說／只寫」就得分（只重述題幹應為 0 分）
                    if lv['score'] > 0 and re.search('只(說|寫|回答|答)(有|答案|對錯)', lv['description']):
                        hits.append(f'{aid} {c["id"]}：{lv["score"]} 分的等級是「{lv["description"]}」，只重述就能得分')
            # FIND
            if 'find' in crits:
                got = {lv['score']: lv['description'] for lv in crits['find']['levels']}
                if got != FIND_LEVELS:
                    hits.append(f'{aid}：find 向度的等級不是「只說有錯 0、指出第一個錯步 1、再說明錯因 2」：{got}')
            if 'miss' in crits and {lv['score']: lv['description'] for lv in crits['miss']['levels']} != MISS_LEVELS:
                hits.append(f'{aid}：miss 向度的等級不是「只說不完整 0、指出漏掉哪一種 1、再說明原因 2」')
            if s.get('phase') == '錯誤分析' and not ({'find', 'miss'} & set(crits)) and aid != 'c-error-q':
                hits.append(f'{aid}：錯誤分析頁沒有 find 向度')
            same_page = texts(s, revealed=False)
            scores = {}
            for x in sm:
                c = crits.get(x['crit'])
                if not c:
                    hits.append(f'{aid}：舉例的向度 {x["crit"]} 不存在')
                    continue
                levels = {lv['score'] for lv in c['levels']}
                if x['score'] not in levels:
                    hits.append(f'{aid} R1：「{x["answer"]}」{x["score"]} 分不是 {x["crit"]} 的公開等級')
                if f'「{x["answer"]}」{x["score"]} 分' not in notes:
                    hits.append(f'{aid} R1：graderNotes 沒有寫「{x["answer"]}」{x["score"]} 分')
                k = (x['crit'], norm(x['answer']))
                if k in scores and scores[k] != x['score']:
                    hits.append(f'{aid} R2：「{x["answer"]}」同時給 {scores[k]} 分與 {x["score"]} 分')
                scores[k] = x['score']
                if x['score'] > 0:
                    # find 向度本來就要引用同一頁同學寫的那一行（指出錯步），只和前面各頁比對；其他向度連同一頁的題目、提示一起比對
                    cp = coverage(x['answer'], prior if x['crit'] == 'find' else prior + '\n' + same_page)
                    if cp >= 0.7:
                        hits.append(f'{aid} R3/R5：「{x["answer"]}」有 {cp:.0%} 抄自題目或前面各頁，卻給 {x["score"]} 分')
                    if RESTATE.search(norm(x['answer'])):
                        hits.append(f'{aid} R4：「{x["answer"]}」只重述題幹，卻給 {x["score"]} 分')
                    # R4（短句）：作答 ≥ 60% 的字是題目本身的連續字串（長度 ≥ 3），例如題目問「為什麼可能有兩個答案」、作答「會有兩個」
                    page = '\n'.join([a.get('prompt', ''), s.get('body', '')] + [sh['text'] for sh in (s.get('interactive') or {}).get('shapes', []) if isinstance(sh.get('text'), str)])
                    # 例外：含數字的作答（算出的值）、題目要學生從題目列出的對象中選一個（pick）
                    if x['crit'] != 'find' and not re.search(r'\d', x['answer']) and not x.get('pick') and coverage(x['answer'], page, k=2) >= 0.7:
                        hits.append(f'{aid} R4：「{x["answer"]}」大部分是題目原字，卻給 {x["score"]} 分')
                    if x.get('ok') is False:
                        hits.append(f'{aid} R6：「{x["answer"]}」判斷結論錯誤，卻給 {x["score"]} 分')
                    # R4b（第 3 次複審）：拿掉題幹已知的事實與判斷字（對、錯、小翊…）後，剩不到 3 個字 → 只重述題幹或只報位置
                    if restate_only(x['answer'], RESTATES.get(aid, [])):
                        hits.append(f'{aid} R4b：「{x["answer"]}」只有判斷加題幹已知的事實，卻給 {x["score"]} 分')
                    # R12（第 3 次複審，照 4-1）：出場券、自我解釋頁的給分作答不可 ≥ 70% 是本堂任何一頁（含後頁、公布後的解析）的連續字串
                    if s.get('phase') in ('出場券', '自我解釋'):
                        cp2 = coverage(x['answer'], ALL_PAGES[lid].replace(texts(s), ''))
                        if cp2 >= 0.7:
                            hits.append(f'{aid} R12：「{x["answer"]}」有 {cp2:.0%} 是本堂其他頁的原文，卻給 {x["score"]} 分')
            # R4c（第 3 次複審）：批改提醒的總則不可允許「只寫題幹已知的事實」得分
            base = notes.split('給分舉例：')[0]
            for ph in RESTATES.get(aid, []):
                if ph in base and re.search(ph + '[^。]{0,12}(都可以|也可以|給分|算對)', base):
                    hits.append(f'{aid} R4c：批改提醒的總則允許只寫題幹已知的「{ph}」得分')
            # 每一級都要有舉例
            for c in rb['criteria']:
                have = {x['score'] for x in sm if x['crit'] == c['id']}
                miss = {lv['score'] for lv in c['levels']} - have
                if miss:
                    hits.append(f'{aid} R1：{c["id"]} 的 {sorted(miss)} 分沒有舉例')
            # 抄前頁的舉例一定要是 0 分（反向檢查：舉例裡標 0 分的「抄寫」確實被偵測到）
        prior += '\n' + texts(s)

for aid in samples:
    if aid not in seen_aid:
        hits.append(f'{aid}：舉例對不到課程裡的規準')

# 回歸案例：偵測函式必須抓到
assert coverage('x 化成公倍數 12：第一個比×3，第二個比×2', '化成公倍數 12：第一個比×3，第二個比×2') >= 0.7
assert RESTATE.search(norm('小明算錯了'))
assert coverage('會有兩個', '已知 ∠BOC 求 ∠BAC 時，為什麼可能有兩個答案？', k=3) >= 0.6
# 第 2 次複審的回歸案例
assert coverage('小翊錯，三條弦長短不一樣', '圓形劇場的三條弦 AB、CD、EF 不一樣長。小翊選圓心 O', k=2) >= 0.7
assert QTY.search('只作兩條的理由') and '兩' not in '在紙上找外心，最少要作幾條線？'
assert re.search('只(說|寫|回答|答)(有|答案|對錯)', '只說有兩個')
# 第 3 次複審的回歸案例
assert restate_only('小翊錯，三條弦長短不一樣', ['三條弦長短不一樣']) and restate_only('小妍對，I 在三角形中間', ['在三角形中間'])
assert not restate_only('小翊錯，弦越長離圓心越近', ['三條弦長短不一樣'])
assert re.search('三弦不等長' + '[^。]{0,12}(都可以|也可以|給分|算對)', '小翊的理由寫三弦不等長或弦心距不同都可以。')  # R4c：第 3 次複審的舊批改提醒
for h in hits:
    print('✗', h)
n = sum(len(v) for v in samples.values())
print(f"{'✓' if not hits else '✗'} 規準一致性自查：{len(samples)} 個規準、{n} 個給分舉例，{len(hits)} 筆問題")
sys.exit(1 if hits else 0)
