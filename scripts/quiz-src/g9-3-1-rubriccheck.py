"""3-1 證明與推理：短答／畫布規準的一致性檢查（只讀檔；2026-11-26 第三輪後新增）。

用法：python -X utf8 scripts/quiz-src/g9-3-1-rubriccheck.py [--list]
範圍：五堂所有有 rubric 的頁（畫布、短答）。教師批改提醒（graderNotes）一律寫成
  「【向度名稱】0 分：「作答」／「作答」（說明）。1 分：「作答」。2 分：「作答」。」
每個舉例是一份具體作答，只落在一個公開等級。檢查：
  R0 每一個向度都有批改提醒段落，每一個公開等級（0、1、2…）都至少有一個舉例；每個舉例都有分數。
  R1 舉例的分數一定是那個向度公開等級的分數（不能出現公開等級沒有的分數），向度名稱和公開的 label 一致。
  R2 同一份作答不能有兩個分數：同一向度裡同一句舉例只能出現在一個分數；批改提醒不能寫分數範圍（1–2 分、1～2 分）或「最多給」。
  R3 給分的舉例不能靠抄前頁已公布的內容：和本頁之前各頁公布後看得到的文字（解析、答案、規準參考解答、所有步驟、內文）最長共同子字串少於 14 字。
  R4 只重述題幹已告知的事實（例如題目說「其中有問題」，作答只寫「錯了」）一定是 0 分：給分的舉例去掉標點後不能是題幹或同頁提示的一段。
  R5 只用題幹、同頁提示或公開成功標準的原字組成的作答給 0 分：給分的舉例，每一個詞（兩字以上的片段）都出現在題幹或提示裡，就算只用原字。
  R6 有給分的舉例，判斷結論必須正確：判斷型向度（JUDGE）的給分舉例要以正確的判斷開頭；0 分的「判斷錯」舉例要以錯誤的判斷開頭。
  R7 每一個作答舉例只能對到一個分數：舉例說明裡寫「照抄」「只抄」「只有判斷」「只重述」的一定是 0 分；
     而且這類 0 分舉例，公開的 0 分等級也要寫出這種情形（「只抄」「只寫判斷」「只說有錯」…），否則同一份作答依公開等級會是 1 分。
  R8 用前頁（含本頁）IRS 選項的原文當作答，不能得分；給分的舉例不能等於任何前頁選項。
  F  錯誤分析的「找出問題」：0 分＝只說有錯或沒指出步驟；1 分＝指出第一個錯誤步驟；2 分＝再說明錯因（等級文字核對），
     而且 1、2 分的舉例都要點到第一個錯的步驟（FIRST）。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LESSONS = ['g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e']
# 判斷型向度：(頁, 向度) → (正確的判斷開頭, 錯誤的判斷開頭)
JUDGE = {('c-error', 'judge'): ('不對', '對'), ('e-error', 'yi'): ('錯誤', '正確'), ('e-error', 'yan'): ('正確', '錯誤'), ('c-exit', 'apply'): ('是', '不是')}
# 錯誤分析第一個錯的步驟：給分的「找出問題」舉例一定要提到這一段
FILLER = re.compile(r'所以|因為|因此|故|∴|∵|就是|一定|也|的|是')
FIRST = {'a-error': ['第四行'], 'b-error': ['△ACD∼△CBA'], 'd-error': ['第一行']}


def plain(t):
    t = str(t)
    for x, y in (('＝', '='), ('＋', '+'), ('－', '-'), ('−', '-'), ('＞', '>'), ('＜', '<'), ('×', '*'), ('²', '^2'), ('³', '^3')):
        t = t.replace(x, y)
    return re.sub(r'[\s$，。、：；「」『』（）()！？,.:;!?／/…]', '', t)


def lcs(a, b):
    """最長共同子字串長度。"""
    best = 0
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    return best


def bigram_cover(ex, hint, min_grams=4):
    """作答（去掉連接詞）的相鄰兩字有多少比例出現在提示（題幹、同頁提示、公開標準，也去掉連接詞）裡。"""
    e, h = FILLER.sub('', plain(ex)), FILLER.sub('', hint)
    # 數學記號（邊名、角名、式子）一定要都出自提示；中文字只看相鄰兩字，至少 4 組才算
    if any(m not in h for m in re.findall(r'[A-Za-z0-9∠△≅∼=+\-^]+', e)):
        return 0.0
    cjk = ''.join(ch for ch in e if '一' <= ch <= '鿿')
    grams = [cjk[i:i + 2] for i in range(len(cjk) - 1)]
    return sum(g in h for g in grams) / len(grams) if len(grams) >= min_grams else 0.0


MATH = re.compile(r'[A-Za-z0-9∠△≅∼=+\-^]+')
LINK = re.compile(r'[和與是的都、及也]')


def only_labels(ex, hint):
    """給分例只是把題目已列的記號（性質名、角名、邊名）重抄一遍，再加上很短的標籤（「是夾角」）：
    數學記號全部出自題幹，去掉記號與連接字後剩下的中文不到 4 個字（第 4 次複審）。"""
    e = plain(ex)
    toks = MATH.findall(e)
    if not toks or any(t not in hint for t in toks):
        return False
    rest = LINK.sub('', FILLER.sub('', MATH.sub('', e)))
    return len(rest) < 4


def relations(text):
    """把「BE 還是 BQ 的 2 倍」「∠EBQ 一樣是 60°」這類敘述改寫成 BE=2BQ、∠EBQ=60，取出所有關係式。"""
    t = plain(text)
    t = re.sub(r'([A-Z]{2})(?:還|也|仍|一樣)?是([A-Z]{2})的(\d+)倍', r'\1=\3\2', t)
    t = re.sub(r'(∠[A-Z]{3})(?:還|也|仍|一樣)?是(\d+)°?', r'\1=\2', t)
    return set(re.findall(r'[∠A-Z]+[0-9]*=[0-9]*[∠A-Z0-9]+', t.replace('°', '')))


# R12 不適用的向度（考的是說明或理由類別，答案本來就不是式子；這些向度的給分例另由 R3、R5、R9 檢查不能抄前頁或題幹）
R12_EXEMPT = {
    ('g9-3-1a', 'a-exit', 'basis'): '替新圖 PQRS 的三行填理由，答案是理由的類別名稱（已知、共用邊），不是式子',
    ('g9-3-1a', 'a-exit', 'why'): '說明量出來的為什麼不能當理由；本堂沒有任何頁寫出這段說明',
    ('g9-3-1c', 'c-exit', 'why'): '說明摺好量過為什麼還要證明；本堂沒有任何頁寫出這段說明（量角的追問在備註、例 5 公布後才做）',
}
R12_EXEMPT_KEYS = {(p_, c_) for _, p_, c_ in R12_EXEMPT}


def own_tokens(ex, prompt, others):
    """R12（照 4-1 的通則）：出場券的給分例要含學生「在本題自己寫出」的式子或關係——
    數學記號片段（邊名、角名、等式、數值）不在題幹，也不在本堂任何其他頁（含公布後的內容與教師備註）。"""
    out = []
    for t in MATH.findall(plain(ex)):
        if len(t) < 2 or t in prompt:
            continue
        if any(t in o for o in others):
            continue
        out.append(t)
    return out


def parse_notes(gn):
    """【label】N 分：「…」（…）／「…」。 → {label: [(score, example, note)]}"""
    out = {}
    for label, body in re.findall(r'【([^】]+)】(.*?)(?=【|$)', gn or '', flags=re.S):
        exs = []
        for score, seg in re.findall(r'(\d+)\s*分：(.*?)(?=\d+\s*分：|$)', body, flags=re.S):
            for ex, note in re.findall(r'「([^」]*)」(（[^）]*）)?', seg):
                exs.append((int(score), ex, note))
        out[label] = exs
    return out


bad = 0
listing = []
n_rub = n_ex = 0


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# 回歸：舊的寫法要抓得到
_old = '找出問題滿分：指出第四行；只寫「AC 不是夾角的邊」也算找到問題（給 1–2 分）。'
assert re.search(r'\d\s*[–～~-]\s*\d\s*分|最多給', _old) and not parse_notes(_old), '回歸：舊的批改提醒（分數範圍、沒有分段）沒有抓到'
# 回歸（第 6 次複審，R12）：出場券只寫方法或抄別頁的式子不能得分
assert not own_tokens('找兩個全等的三角形', plain('要證明 AE＝BF'), [plain('想法：找包含 DE、BG 的兩個全等三角形')]), '回歸：出場券只寫方法沒有抓到'
assert not own_tokens('是，BE＝2BQ，∠EBQ＝60°', plain('換成邊長 10 的紙'), [plain('∴ BE＝2BQ，∠EBQ＝60°')]), '回歸：出場券抄例 5 的式子沒有抓到'
assert own_tokens('是，BQ＝5、BE＝10', plain('換成邊長 10 的紙'), [plain('∴ BE＝2BQ，∠EBQ＝60°')]), 'R12 要接受學生自己算出的式子'
# 回歸（第 5 次複審）：c-exit「是，BE 還是 BQ 的 2 倍」就是例 5 公布的 BE＝2BQ
assert relations('是，BE 還是 BQ 的 2 倍') <= relations('∴ BE＝2BQ，三邊比 1：2：√3，∠EBQ＝60°'), '回歸：c-exit 照抄例 5 公布的關係沒有抓到'
# 回歸（第 4 次複審）：「SAS，∠AEC 和 ∠BED 是夾角」只抄題目的記號；「找兩個全等的三角形」抄前頁策略
assert only_labels('SAS，∠AEC 和 ∠BED 是夾角', plain('∴ △AEC≅△BED（SAS），∠AEC＝∠BED（對頂角）')), '回歸：a-error 只抄記號的 1 分例沒有抓到'
assert not only_labels('SAS，∠AEC 夾在 AE、CE 之間', plain('∴ △AEC≅△BED（SAS），∠AEC＝∠BED（對頂角），AE＝BE、CE＝DE'))
assert bigram_cover('找兩個全等的三角形', plain('想法：找包含 DE、BG 的兩個全等三角形')) >= 0.8, '回歸：b-exit 抄前頁策略沒有抓到'
# 回歸（第 3 次複審）：原文 SAS ＋ 公開標準「兩邊和夾角的關係」拼起來的作答要被認出只用原字
assert bigram_cover('SAS，兩邊和它們的夾角相等', plain('∴ △AEC≅△BED（SAS）。說出兩邊和它們的夾角相等的關係，但沒有指出是哪兩邊、哪個角')) >= 0.8, '回歸：a-error 拼公開標準得 1 分沒有抓到'
# 回歸（第 2 次複審點名）：只寫「SAS」公開 1 分、例子 0 分；抄例 4 選項得 2 分；抄待證結論得 1 分
assert re.search(r'照抄|只抄', '（只抄小明寫過的性質名稱）') and not re.search(r'抄|只寫', '沒有說明'), '回歸：a-error 的「SAS」公開等級與例子不一致沒有抓到'
assert plain('兩雙對邊分別相等') in {plain(o) for o in ['一雙對邊平行且相等', '兩雙對邊分別相等']}, '回歸：c-error 抄例 4 選項沒有抓到'
_toks = [FILLER.sub('', plain(t)) for t in re.split(r'[，。、：；,;（）()「」\s]+', '所以 a² 是偶數')]
assert all(t in plain('已知 a 是任意一個偶數，證明 a² 也是偶數。') for t in _toks if len(t) >= 2), '回歸：d-ex6-practice 抄待證結論沒有抓到'
assert lcs(plain('設a=2m+1、b=2n+1(m、n是整數)'), plain('正確：設 a＝2m＋1、b＝2n＋1（m、n 是整數），a＋b')) >= 14, '回歸：抄前頁沒有抓到'

for l in LESSONS:
    _all = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    page_text = {x['id']: plain(' '.join([x.get('title', ''), x.get('body', ''), x.get('notes', ''), json.dumps(x.get('activity') or {}, ensure_ascii=False),
                                         ' '.join(str(sh.get('text', '')) for sh in (x.get('interactive') or {}).get('shapes', []))] + (x.get('interactive') or {}).get('steps', [])))
                 for x in _all}
    slides = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    earlier = []  # 之前各頁公布後看得到的文字
    prior_opts = set()  # 之前各頁（含本頁）IRS 選項的原文
    for s in slides:
        a = s.get('activity') or {}
        r = a.get('rubric')
        it = s.get('interactive') or {}
        steps = [str(sh.get('text', '')) for sh in it.get('shapes', [])] + it.get('steps', [])
        # 作答時（未公布）看得到的提示：有 IRS 的逐步視覺化只送第 0 步（sessionView 的 lockSteps）
        if a and it.get('steps'):
            vis_steps = [str(sh.get('text', '')) for sh in it.get('shapes', []) if (sh.get('step') or 0) == 0] + it['steps'][:1]
        else:
            vis_steps = steps
        # 公開的成功標準（等級描述）作答前就看得到，也算提示：把標準的字和題幹拼起來不能得分（第 3 次複審）
        level_txt = [lv.get('description', '') for c in ((a.get('rubric') or {}).get('criteria', [])) for lv in c.get('levels', [])]
        here_hint = plain(' '.join([s.get('title', ''), s.get('body', ''), a.get('prompt', '')] + vis_steps + level_txt))
        prior_opts |= {plain(o) for o in a.get('options', [])}
        if r:
            n_rub += 1
            notes = parse_notes(r.get('graderNotes'))
            gn = r.get('graderNotes') or ''
            if re.search(r'\d\s*[–～~-]\s*\d\s*分|最多給', gn):
                fail(f'R2 {l}:{s["id"]} 批改提醒寫了分數範圍或「最多給」')
            for c in r['criteria']:
                levels = {lv['score']: lv['description'] for lv in c['levels']}
                exs = notes.get(c['label'])
                if exs is None:
                    fail(f'R0 {l}:{s["id"]} 向度「{c["label"]}」在批改提醒沒有對應的【{c["label"]}】段落（有：{list(notes)}）')
                    continue
                got = {sc for sc, _, _ in exs}
                if got - set(levels):
                    fail(f'R1 {l}:{s["id"]}「{c["label"]}」舉例的分數 {sorted(got - set(levels))} 不是公開等級')
                if set(levels) - got:
                    fail(f'R0 {l}:{s["id"]}「{c["label"]}」公開等級 {sorted(set(levels) - got)} 沒有舉例')
                seen = {}
                for sc, ex, note in exs:
                    n_ex += 1
                    key = plain(ex)
                    if key in seen and seen[key] != sc:
                        fail(f'R2 {l}:{s["id"]}「{c["label"]}」同一份作答「{ex}」有 {seen[key]} 分和 {sc} 分')
                    seen[key] = sc
                    listing.append(f'{l}:{s["id"]}｜{c["label"]}｜{sc} 分｜「{ex}」{note}｜等級：{levels.get(sc, "？")}')
                    if sc > 0:
                        prev_txt = plain(' '.join(earlier))
                        cov_prev = bigram_cover(ex, prev_txt, min_grams=6)  # 「…是整數，所以是偶數」這類固定說法太短，不算
                        if cov_prev >= 0.8:
                            fail(f'R3 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」有 {cov_prev:.0%} 的字組出自前頁公布的內容（照搬前頁的說法）')
                        rel = relations(ex)
                        if rel and rel <= relations(' '.join(earlier)) and not re.search(r'\d', MATH.sub('', plain(ex))) and not (set(re.findall(r'=(\d+)', plain(ex))) - set(re.findall(r'=(\d+)', plain(' '.join(earlier))))):
                            fail(f'R10 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」的關係 {sorted(rel)} 前頁都公布過（照抄前頁的關係）')
                        longest = max((lcs(key, plain(e)) for e in earlier), default=0)
                        if longest >= 14:
                            fail(f'R3 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」和前頁公布的內容共有 {longest} 字（可以照抄得分）')
                        if key and key in here_hint:
                            fail(f'R4 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」只是題幹或提示的一段')
                        toks = [FILLER.sub('', plain(t)) for t in re.split(r'[，。、：；,;（）()「」\s]+', ex)]
                        toks = [t for t in toks if len(t) >= 2]
                        if toks and all(t in here_hint for t in toks):
                            fail(f'R5 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」全部是題幹或提示的原字')
                        if only_labels(ex, here_hint):
                            fail(f'R9 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」只是重抄題目已列的記號，沒有說出新的關係')
                        cov = bigram_cover(ex, here_hint)
                        if cov >= 0.8:
                            fail(f'R5 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」有 {cov:.0%} 的字組出自題幹、提示或公開標準（換句話拼湊）')
                    if re.search(r'照抄|只抄|只有判斷|只重述|只舉例|只說有錯', note) and sc != 0:
                        fail(f'R7 {l}:{s["id"]}「{c["label"]}」作答「{ex}」{note} 卻給 {sc} 分')
                    if sc == 0 and re.search(r'照抄|只抄', note) and not re.search(r'抄|只寫', levels[0]):
                        fail(f'R7 {l}:{s["id"]}「{c["label"]}」作答「{ex}」{note} 給 0 分，但公開的 0 分等級「{levels[0]}」沒有寫這種情形')
                    if sc == 0 and re.search(r'只有判斷', note) and not re.search(r'只寫判斷|只有判斷', levels[0]):
                        fail(f'R7 {l}:{s["id"]}「{c["label"]}」作答「{ex}」只有判斷給 0 分，但公開的 0 分等級「{levels[0]}」沒有寫這種情形')
                    if sc > 0 and key in prior_opts:
                        fail(f'R8 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」就是前頁選項的原文')
                    if sc > 0 and s.get('phase') == '出場券' and (s['id'], c['id']) not in R12_EXEMPT_KEYS:
                        others = [t for pid, t in page_text.items() if pid != s['id']]
                        if not own_tokens(ex, plain(a.get('prompt', '')), others):
                            fail(f'R12 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」沒有學生在本題自己寫出的式子或關係（只寫方法、性質名稱或照抄別頁也能拿分）')
                    j = JUDGE.get((s['id'], c['id']))
                    if j:
                        right, wrong = j
                        if sc > 0 and not plain(ex).startswith(right):
                            fail(f'R6 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」判斷不是「{right}」')
                        if sc > 0 and plain(ex).startswith(wrong) and not plain(ex).startswith(right):
                            fail(f'R6 {l}:{s["id"]}「{c["label"]}」{sc} 分的作答「{ex}」判斷錯誤卻給分')
                    if c['id'] == 'find' and sc > 0 and s['id'] in FIRST and not any(w in ex for w in FIRST[s['id']]):
                        fail(f'F {l}:{s["id"]} 找出問題 {sc} 分的作答「{ex}」沒有點到第一個錯的步驟')
                if c['id'] == 'find':
                    d0, d1, d2 = levels.get(0, ''), levels.get(1, ''), levels.get(2, '')
                    if not ('只說有錯' in d0 and '第一個' in d1 and '沒有說明' in d1 and '第一個' in d2 and '說明原因' in d2):
                        fail(f'F {l}:{s["id"]} 找出問題的等級要是「只說有錯 0／指出第一個錯誤步驟 1／再說明錯因 2」：{levels}')
                    if not any(sc == 0 and ('只重述' in note or '只說' in note or plain(ex) in here_hint or '錯了' in ex or '有問題' in ex) for sc, ex, note in exs):
                        fail(f'F {l}:{s["id"]} 找出問題缺「只說有錯＝0 分」的舉例')
        # 這一頁公布後看得到的內容，給之後的頁比對（R3）
        pub = [s.get('body', ''), a.get('explanation', ''), str(a.get('answer', ''))] + [str(i.get('answer', '')) for i in a.get('items', [])]
        if r:
            pub += [r.get('reference', '')]
        pub += steps
        earlier += [p for p in pub if p]

if '--list' in sys.argv:
    print('\n'.join(listing))
print(f"{'✓' if not bad else '✗'} 3-1 規準一致性：{n_rub} 份規準、{n_ex} 個批改舉例（R0～R12、找出問題 F；R12 例外 {len(R12_EXEMPT)} 個向度有理由）；問題 {bad} 筆")
sys.exit(1 if bad else 0)
