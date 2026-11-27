r"""3-2 近重複／互給答案檢查（課堂 IRS、課後檢核、魔王戰、回家作業）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2-dupcheck.py
1. 同一堂課後檢核：題幹（去掉空白）不可重複；同一題位三題的數字組合不可相同。
2. 課堂 IRS ↔ 同一堂（與之前各堂）課後檢核：IRS 給的數字（題目＋小題）全部出現在某一題課後檢核的題幹裡、
   而且那一題的正確選項等於 IRS 的答案 → 視為「講解過的原式與答案原樣出現」。
3. 單元總測驗（各堂題庫合併）：不同堂的兩題，題幹數字集合相同且正確選項相同 → 近重複。
4. 魔王戰新增題 ↔ 課後檢核：題幹不可相同。
5. 回家作業同一份（同一堂）不同題位：A 題的「已知數字＋答案」不可全部出現在 B 題的題幹裡（互相提示）。
數字比對把 LaTeX 拿掉後抽出所有數（含小數），中文算式、含參數的式子（x＋4）也會抽到數字。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = [f'g9-3-2{x}' for x in 'abcdef']
NUM = re.compile(r'\d+(?:\.\d+)?')


def plain(t):
    t = re.sub(r'\\dfrac\{(\d+)\}\{(\d+)\}|\\frac\{(\d+)\}\{(\d+)\}', lambda m: f'{m.group(1) or m.group(3)}/{m.group(2) or m.group(4)}', t)
    t = re.sub(r'\^\{?2\}?|\^\\circ|²', '', t)
    return re.sub(r'\\[a-zA-Z]+|[{}$]', ' ', t)


def nums(t):
    return set(NUM.findall(plain(t)))


def ans_val(t):
    m = re.search(r'(\d*)\s*(?:\\sqrt\{(\d+)\}|√(\d+))', t)
    if m and re.fullmatch(r'\$?\s*\d*\s*(?:\\sqrt\{\d+\}|√\d+)\s*\$?', t.strip()):
        return str(round((int(m.group(1)) if m.group(1) else 1) * int(m.group(2) or m.group(3)) ** 0.5, 6))
    t = plain(t).replace('°', '').replace(' ', '')
    m = re.fullmatch(r'(\d+(?:\.\d+)?)(?:/(\d+))?', t)
    if not m:
        return t
    return str(round(float(m.group(1)) / (float(m.group(2)) if m.group(2) else 1), 6))


problems = []
quizzes = {lid: json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8')) for lid in IDS}

# 1
for lid, q in quizzes.items():
    stems = [re.sub(r'\s', '', v['stem']) for s in q['slots'] for v in s['variants']]
    if len(stems) != len(set(stems)):
        problems.append(f'{lid} 課後檢核有重複題幹')
    for s in q['slots']:
        sets = [tuple(sorted(nums(v['stem']))) for v in s['variants']]
        if len(set(sets)) != len(sets) and any(sets):
            if len({v['stem'] for v in s['variants']}) == len(s['variants']) and len(set(sets)) < len(sets) and all(sets):
                problems.append(f'{lid} {s["id"]} 三題的數字組合有相同的')

# 2
for i, lid in enumerate(IDS):
    lesson = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
    pool = [(l2, v) for l2 in IDS[i:] for s in quizzes[l2]['slots'] for v in s['variants']]  # 這一堂與之後各堂的題庫
    for sl in lesson['slides']:
        a = sl.get('activity') or {}
        if a.get('type') != 'numeric' or sl.get('phase') == '暖身':
            continue
        for k, it in enumerate(a.get('items') or [dict(prompt=a['prompt'], answer=a.get('answer'))]):
            strip = lambda t: re.sub(r'例\s*\d+|\(\d\)|^\d\.|p\.\d+', '', t)  # noqa: E731
            body = '。'.join(x for x in re.split('[。；]', sl.get('body', '')) if '示範' not in x)  # 「左圖示範…」是另一組數字
            # 題目的數據可能寫在 IRS 題目，也可能寫在本頁內文（「先自己算：…」），兩種都比
            ANG = {'90', '180', '360'}  # 直角、平角這類條件不算數據
            givens = [nums(strip(a['prompt'] + ' ' + it['prompt'])) - ANG, nums(strip(body + ' ' + a['prompt'] + ' ' + it['prompt'])) - ANG]
            av = ans_val(it['answer'])
            hit = set()
            for given in givens:
                if not given:
                    continue
                for l2, v in pool:
                    vg = nums(v['stem']) - ANG
                    # 課堂的數字全在題庫題幹裡，或題庫的已知數全在課堂題裡（只拿掉多餘條件），而且答案相同 → 同一個計算
                    if (given <= vg or (len(vg) >= 2 and vg <= given)) and ans_val(v['options'][v['answer']]) == av:
                        hit.add(f'{lid} {sl["id"]}#{k + 1}（{it["prompt"]}＝{it["answer"]}）原樣出現在 {l2} 課後檢核：{v["stem"][:60]}')
                for l2 in IDS[i:]:
                    hw2 = json.loads((ROOT / 'content/homework' / f'{l2}.json').read_text(encoding='utf8'))
                    for s2 in hw2['slots']:
                        for v in s2['variants']:
                            vg = nums(strip(v['stem'])) - ANG
                            # 作業：已知數完全相同，或兩題都有 2 個以上已知數且一方包含另一方（單一數字的包含太容易巧合）
                            if (given == vg or (len(given) >= 2 and given <= vg) or (len(vg) >= 2 and vg <= given)) and ans_val(v['answer']) == av:
                                hit.add(f'{lid} {sl["id"]}#{k + 1}（{it["prompt"]}＝{it["answer"]}）原樣出現在 {l2} 作業 {s2["id"]}：{v["stem"][:60]}')
                            # 第 2 次複審：反向（課堂公布「已知→答案」，作業給答案反求已知；作業多格只要其中一格是逆題就算）
                            hv = nums(v['answer'])
                            if re.fullmatch(r'\d+', av.split('.')[0]) and str(int(float(av))) in vg and given <= hv and given and str(int(float(av))) not in given:
                                hit.add(f'{lid} {sl["id"]}#{k + 1}（{it["prompt"]}＝{it["answer"]}）的逆題在 {l2} 作業 {s2["id"]}：{v["stem"][:60]}')
            problems.extend(sorted(hit))
        # 第 2 次複審：整頁多小題一起比（例 1 隨堂三格答案 50、120、60 整組出現在作業一題的答案裡）
        if a.get('items') and len(a['items']) >= 2:
            g_all = nums(re.sub(r'例\s*\d+|\(\d\)|^\d\.|p\.\d+', '', a['prompt'] + ' ' + ' '.join(x['prompt'] for x in a['items']))) - {'90', '180', '360'}
            a_all = {str(int(float(ans_val(x['answer'])))) for x in a['items'] if re.fullmatch(r'[\d.]+', ans_val(x['answer']))}
            for l2 in IDS[i:]:
                hw2 = json.loads((ROOT / 'content/homework' / f'{l2}.json').read_text(encoding='utf8'))
                for s2 in hw2['slots']:
                    for v in s2['variants']:
                        if g_all and g_all == nums(v['stem']) - {'90', '180', '360'} and len(a_all) >= 2 and a_all <= nums(v['answer']):
                            problems.append(f'{lid} {sl["id"]}（多小題 {sorted(a_all)}）整頁出現在 {l2} 作業 {s2["id"]}：{v["stem"][:60]}')

# 3
seen = {}
for lid, q in quizzes.items():
    for s in q['slots']:
        for v in s['variants']:
            key = (tuple(sorted(nums(v['stem']))), ans_val(v['options'][v['answer']]))
            if key[0] and key in seen and seen[key][0] != lid:
                problems.append(f'單元總測驗近重複：{seen[key][0]} {seen[key][1]} ↔ {lid} {s["id"]}（{v["stem"][:40]}）')
            seen.setdefault(key, (lid, s['id']))

# 4
raid = json.loads((ROOT / 'content/raids/g9-3-2f.json').read_text(encoding='utf8'))
qstems = {re.sub(r'\s', '', v['stem']) for q in quizzes.values() for s in q['slots'] for v in s['variants']}
for kind, pl in raid['pools'].items():
    for x in pl:
        if x['id'].startswith('new-') and re.sub(r'\s', '', x['stem']) in qstems:
            problems.append(f'魔王戰新題和課後檢核重複：{x["id"]}')

# 5
for lid in IDS:
    hw = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    items = [(s['id'], v) for s in hw['slots'] for v in s['variants']]
    for sa, va in items:
        key = nums(va['stem']) | nums(va['answer'])
        key -= {'1', '2', '3', '90', '180', '360'}
        if len(key) < 3:
            continue
        for sb, vb in items:
            if sa != sb and key <= nums(vb['stem']):
                problems.append(f'{lid} 作業 {sa}「{va["stem"][:30]}…＝{va["answer"]}」的數字和答案都出現在 {sb}：{vb["stem"][:40]}')

# 6. 同卷互給答案（窮舉，涵蓋任何抽法）：同一「題型家族」（同一種圖形關係，含正反向）的兩題，
#    B 所求的答案（角度、長度、比例、面積）明列在 A 的題幹裡就算；文字答案（定義題）出現在 A 的題幹或選項裡也算。
#    範圍：作業（同一堂任兩題、整節任兩題；同一題位也可能抽到兩題）、課後檢核（同一堂不同題位各一題、單元總測驗跨堂）。
FAMILY = {
    'a': {'q1': 'a-def', 'q3': 'a-def', 'q4': 'a-boc', 'q5': 'a-boc', 'q6': 'a-oab', 'q8': 'a-oab', 'q2': 'a-R', 'q10': 'a-R', 'q7': 'a-obc', 'q9': 'a-aob'},
    'b': {'q1': 'b-obt', 'q2': 'b-obt', 'q3': 'b-obt', 'q4': 'b-right', 'q5': 'b-right', 'q9': 'b-right', 'q6': 'b-ocbc', 'q7': 'b-iso', 'q8': 'b-iso', 'q10': 'b-ang'},
    'c': {'q1': 'c-def', 'q3': 'c-def', 'q8': 'c-def', 'q2': 'c-dist', 'q4': 'c-bic', 'q5': 'c-bic', 'q6': 'c-bic', 'q10': 'c-bic', 'q9': ['c-diff', 'a-boc', 'c-bic'], 'q7': 'c-par'},
    'd': {'q1': 'd-ratio', 'q2': 'd-ratio', 'q3': 'd-ratio', 'q4': 'd-rs', 'q5': 'd-rs', 'q6': 'd-rs', 'q7': 'd-right', 'q8': 'd-right', 'q9': 'd-right', 'q10': 'd-right'},
    'e': {'q1': 'e-med', 'q2': 'e-med', 'q3': 'e-med', 'q6': 'e-med', 'q9': 'e-med', 'q4': 'e-sum', 'q7': 'e-iso', 'q8': 'e-iso', 'q10': 'e-de', 'q5': 'e-def'},
    'f': {'q1': 'f-six', 'q2': 'f-six', 'q3': 'f-six', 'q4': 'f-area', 'q5': 'f-area', 'q10': 'f-area', 'q6': 'f-pg', 'q7': 'f-pg', 'q8': 'f-eg', 'q9': 'f-eg'},
}
TRIV = {'1', '2', '3', '90', '180', '360'}


def nval(t):
    out = set()
    fr = r'\d?frac\{(\d+)\}\{(\d+)\}'
    for m in re.finditer(fr, t):  # 分數是一個值，不拆成分子、分母兩個數
        out.add(str(round(int(m.group(1)) / int(m.group(2)), 6)))
    t = re.sub(fr, ' ', t)
    for x in nums(t):
        out.add(str(round(float(x), 6)))
    for m in re.finditer(r'\\dfrac\{(\d+)\}\{(\d+)\}', t):
        out.add(str(round(int(m.group(1)) / int(m.group(2)), 6)))
    for m in re.finditer(r'(\d*)\\sqrt\{(\d+)\}', t):
        out.add(str(round((int(m.group(1)) if m.group(1) else 1) * int(m.group(2)) ** 0.5, 6)))
    return {x for x in out if x.rstrip('0').rstrip('.') not in TRIV}


# 單一參數就決定整個圖形關係的題位（例如 AD、AG、GD 互推；∠A 與 ∠BIC 互推；小塊與全形面積互推）
ONE = {'a': {'q4', 'q5', 'q6', 'q2', 'q10'}, 'b': {'q1', 'q2', 'q3', 'q10'}, 'c': {'q2', 'q4', 'q5'}, 'd': set(),
       'e': {'q1', 'q2', 'q3'}, 'f': {'q1', 'q2', 'q3', 'q6', 'q8', 'q9'}}


# 題目「條件決定的量」：g9-3-2-geomcheck.py 由座標重解得到（每一個符合條件的圖形都相同的距離、角度、面積、R、r、周長）
DET_PATH = ROOT / 'scripts/quiz-src/g9-3-2-determined.json'
DET = json.loads(DET_PATH.read_text(encoding='utf8')) if DET_PATH.exists() else {}
if not DET:
    problems.append('缺少 g9-3-2-determined.json：先跑 g9-3-2-geomcheck.py')


def r3(xs):
    return {round(float(x), 3) for x in xs}


def fams(lid, sid):
    f = FAMILY[lid[-1]][sid]
    return {f} if isinstance(f, str) else set(f)


# 概念題的「同一個概念」：答案指的是哪一個心（由作法或名稱判斷）＋題目要等距的對象（三邊或三頂點）
def concept_key(stem, answer):
    a = answer + stem
    center = '內心' if re.search('內心|角平分線', answer) else '外心' if re.search('外心|中垂線', answer) else '重心' if re.search('重心|中線', answer) else ''
    target = 'sides' if re.search('三條(路|邊界|道路|直路|弦|直線)|三邊的距離|三邊等距|到三邊', stem) else 'verts' if re.search('帳篷|三戶|三人|三個頂點|三頂點的距離', stem) else ''
    return (center, target) if center and target else None


def leaks(A, B):
    """A 的題幹給出 B 的答案，或 A 已經包含 B 的整個計算。回傳理由或空字串。
    (1) 同一題型家族：B 的答案在 A 的題幹裡，且 B 是單一參數題位或 B 的已知數都在 A 的題幹或答案裡；文字答案出現在 A 的題幹或選項裡。
    (2) 不分家族（跨堂正反題，例如 a 的 ∠BOC→∠A 與 c 的 ∠A→∠BOC）：B 的答案在 A 的題幹裡，且 B 的已知數都是 A 的條件決定的量。
    (3) 重複計算：B 的已知數都在 A 的題幹裡，且 B 的答案是 A 的條件決定的量（例如兩題都給 GD＝7 求 AD）。
    (4) 同一個概念題：兩題問的是同一個「到三邊／三頂點等距的點」。"""
    same_fam = bool(A['fam'] & B['fam'])
    if B['text']:
        if same_fam and B['text'] in re.sub(r'\s', '', A['stem'] + ''.join(A.get('opts', []))):
            return '定義文字'
        if B['concept'] and B['concept'] == A['concept']:
            return '同一概念'
        return ''
    if not B['ans']:
        return ''
    known = A['given'] | A['ans']
    if same_fam and B['ans'] <= A['given'] and (B['one'] or B['given'] <= known):
        return '同家族正反向'
    ga, gb = A['geo'], B['geo']
    if ga and gb and gb['gq']:
        have = {**ga['det'], **ga['gq']}
        # B 的每個已知量都是 A 的條件決定的量：同名同值；三角形 ABC 的邊不分標籤（兩股誰叫 AC 不一定，用由小到大的 d:#1～3 比）
        b_sides = sorted(v for k, v in gb['gq'].items() if k in SIDES)
        a_sides = sorted(v for k, v in have.items() if k.startswith('d:#')) or sorted(v for k, v in have.items() if k in SIDES)
        sides_ok = multiset_in(b_sides, a_sides)
        b_given_known = sides_ok and all(has(have, k, v) for k, v in gb['gq'].items() if k not in SIDES)
        if gb['aq']:
            n, v = gb['aq']
            # (2) A 的題幹寫出 B 所求的量（同名；三角形的邊、R、r、周長、面積不分標籤）
            if b_given_known and has(ga['gq'], n, v):
                return '條件決定（跨家族正反向）'
            # (2') 第 4 次複審：A 題幹的已知量和 B 的圖形完全吻合（A 描述的就是 B 的三角形），而且 A 的題幹寫出 B 所求的量
            #      （例：A 給周長 24、r＝2 求面積；B 給兩股 6、8 求 r。A 的條件決定不了三角形，但 6、8、10 正好周長 24、r＝2）
            same_lesson = A.get('id', 'x:').split(':')[0] == B.get('id', 'y:').split(':')[0]
            if same_lesson and ga['gq'] and consistent(ga['gq'], {**gb['det'], **gb['gq']}) and has(ga['gq'], n, v):
                return '題幹給出答案（同一圖形）'
            # (3) 重複計算：B 的已知量都由 A 決定，B 的答案也是 A 要算出來的（出現在 A 的答案裡）
            if b_given_known and has(have, n, v) and any(close(x, v) for x in A['ans']):
                return '重複計算'
            # (3b) 第 3 次複審：同一個三角形（三邊完全相同）而且兩題的答案數值相同（例：8、15、17 的三角形，重心三分的一塊和六等分的兩塊都是 20）
            a_tri = sorted(x for k, x in have.items() if k.startswith('d:#'))
            b_tri = sorted(x for k, x in gb['det'].items() if k.startswith('d:#'))
            if len(a_tri) == 3 and len(b_tri) == 3 and all(close(x, y) for x, y in zip(a_tri, b_tri)) and any(close(x, v) for x in A['ans']):
                return '同一三角形同一答案'
        # (4) 第 4 次複審：多格題的一格。A 的題幹寫出某個量，B 的圖形裡同名的量就是這個值，而且是 B 答案的其中一格
        #     （例：A 給中線 AD＝27 求 AG；B 給 GD＝9、GE＝3，第一格就是 AD＝27）
        for k, x in ga['gq'].items():
            if len(B['ans']) >= 2 and consistent(ga['gq'], {**gb['det'], **gb['gq']}) and k.startswith(('d:', 'S:')) and k in gb['det'] and close(gb['det'][k], x) and any(close(y, x) for y in B['ans']) and not has(gb['gq'], k, x):
                return '多格中的一格'
    return ''


LABEL_FREE = {'R', 'r', 'P', 'S:ABC'}
SIDES = {'d:AB', 'd:AC', 'd:BC', 'd:#1', 'd:#2', 'd:#3'}
CIRCUM = {'R', 'd:AO', 'd:BO', 'd:CO'}


def consistent(gq, fig):
    """題目 A 的已知量 gq 是否全部吻合圖形 fig（B 的條件決定的量）：三角形的邊用多重集合比，其他量同名同值。"""
    sides = sorted(v for k, v in gq.items() if k in SIDES)
    fsides = sorted(v for k, v in fig.items() if k.startswith('d:#')) or sorted(v for k, v in fig.items() if k in SIDES)
    return multiset_in(sides, fsides) and all(has(fig, k, v) for k, v in gq.items() if k not in SIDES)


def multiset_in(small, big):
    big = list(big)
    for x in small:
        j = next((i for i, y in enumerate(big) if close(x, y)), None)
        if j is None:
            return False
        big.pop(j)
    return True


def has(d, k, v):
    """d（具名量）裡有沒有和 k＝v 相同的量：同名同值；k 是三角形 ABC 的邊時，任何一邊（含不分標籤的 d:#）同值也算。"""
    if k in d and close(d[k], v):
        return True
    if k in CIRCUM and any(k2 in CIRCUM and close(x, v) for k2, x in d.items()):  # 外心到頂點的距離就是外接圓半徑
        return True
    if k.startswith('a:') and close(v, 90):  # 直角：直角頂點叫 B 還是 C 不一定
        return any(k2.startswith('a:') and close(x, 90) for k2, x in d.items())
    return k in SIDES and any(k2 in SIDES and close(x, v) for k2, x in d.items())


def close(a, b):
    return abs(float(a) - float(b)) <= 1e-3 * max(1.0, abs(float(a)))


def entry(kind, lid, sid, vi, stem, answer, opts=None):
    ans_txt = re.sub(r'\$|\s', '', answer)
    is_text = not re.search(r'\d', ans_txt)
    geo = DET.get(f'{kind}:{lid}:{sid}#{vi}')
    return dict(id=f'{lid}:{sid}#{vi}', fam=fams(lid, sid), one=sid in ONE[lid[-1]], stem=stem, given=nval(stem), ans=set() if is_text else nval(answer),
                text=ans_txt if is_text and len(ans_txt) >= 4 else '', opts=opts or [], geo=geo,
                concept=concept_key(stem, answer) if is_text else None)


(ROOT / 'scripts/quiz-src/g9-3-2-families.json').write_text(
    json.dumps(dict(family={k: {s: sorted(fams('g9-3-2' + k, s)) for s in v} for k, v in FAMILY.items()}, one={k: sorted(v) for k, v in ONE.items()}),
               ensure_ascii=False, indent=1) + '\n', encoding='utf8')
hw_all, q_all = [], []
for lid in IDS:
    hw = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    hw_all += [(lid, entry('hw', lid, s['id'], vi, v['stem'], v['answer'])) for s in hw['slots'] for vi, v in enumerate(s['variants'])]
    for s in quizzes[lid]['slots']:
        for vi, v in enumerate(s['variants']):
            q_all.append((lid, entry('q', lid, s['id'], vi, v['stem'], v['options'][v['answer']], v['options'])))
CONFLICTS = []
for name, pool, same_slot in (('作業', hw_all, True), ('課後檢核', q_all, False)):
    for la, A in pool:
        for lb, B in pool:
            if A is B or (not same_slot and A['id'].split('#')[0] == B['id'].split('#')[0]):
                continue
            why = leaks(A, B)
            if why:
                CONFLICTS.append(dict(kind=name, a=A['id'], b=B['id'], why=why))
                problems.append(f'{name}同卷互給答案（{why}）：{A["id"]}「{A["stem"][:40]}」→ {B["id"]}「{B["stem"][:40]}」')
# 給 hwsample 用：互斥的題目組（現在應該是空的）
(ROOT / 'scripts/quiz-src/g9-3-2-conflicts.json').write_text(json.dumps(CONFLICTS, ensure_ascii=False, indent=1) + '\n', encoding='utf8')

# 7. 數學分隔符：每段文字的 $ 要成對，$…$ 裡不能有中文（多一個 $ 會讓中文跑進數學模式，例如「$由 $B$ 經…」）
CJK = re.compile(r'[\u4e00-\u9fff]')


def texts_of(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k != 'figure':
                yield from texts_of(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from texts_of(v)


def math_ok(t):
    t = t.replace(r'\$', '')
    if t.count('$') % 2:
        return False
    return not any(CJK.search(re.sub(r'\\text\{[^}]*\}', '', seg)) for seg in t.split('$')[1::2])


docs = [('課後檢核 ' + lid, q) for lid, q in quizzes.items()] + [('魔王戰', raid)]
docs += [('作業 ' + lid, json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))) for lid in IDS]
for name, d in docs:
    for t in texts_of(d):
        if not math_ok(t):
            problems.append(f'{name} 數學分隔符錯位：{t[:60]}')
assert not math_ok('$由 $B$ 經 $G$ 延長') and math_ok(r'由 $B$ 經 $G$，$\text{面積}$')


# 回歸案例（Codex 複審實抽到的跨堂正反題、重複計算）：規則必須抓到
_A = dict(fam={'c-diff'}, given={'78.0'}, ans={'156.0', '129.0'}, stem='', text='', concept=None, geo=dict(gq={'a:BAC': 78}, det={'a:BOC': 156, 'a:BIC': 129}, aq=None))
_B = dict(fam={'a-boc'}, one=False, given={'156.0'}, ans={'78.0'}, stem='', text='', concept=None, geo=dict(gq={'a:BOC': 156}, det={}, aq=['a:BAC', 78]))
assert leaks(_A, _B) == '條件決定（跨家族正反向）'
_A = dict(fam={'e-med'}, given={'7.0', '4.0'}, ans={'21.0', '12.0'}, stem='', text='', concept=None, geo=dict(gq={'d:DG': 7, 'd:EG': 4}, det={'d:AD': 21}, aq=None))
_B = dict(fam={'x'}, one=False, given={'7.0'}, ans={'21.0'}, stem='', text='', concept=None, geo=dict(gq={'d:DG': 7}, det={}, aq=['d:AD', 21]))
assert leaks(_A, _B) == '重複計算'


# 8. 第 2 次複審：課後檢核、作業不可換皮重出課堂的錯誤分析頁（同一情境、同一個判斷）。
#    題幹是判斷同學說法的題目，且去掉 LaTeX、空白、標點後的 3 字片段有 ≥ 30% 出現在錯誤分析頁（內文＋圖內文字）→ 算重出
def grams(t, k=4):
    t = re.sub(r'\[a-zA-Z]+|[{}$\s，。、：；（）「」？！．,.]', '', t)
    return {t[i:i + k] for i in range(len(t) - k + 1)}


def reskin(stem, page):
    """同一個情境（3 字片段有 ≥ 30% 出現在錯誤分析頁）而且也是判斷同學說法的題目。"""
    g = grams(stem, 3)
    judge = re.search(r'小[一-鿿](說|的寫法|算)|判斷.{0,6}說法|誰對', stem)
    return bool(judge) and len(g) >= 8 and len(g & grams(page, 3)) / len(g) >= 0.3


ERR_PAGES = []
for lid in IDS:
    for sl in json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))['slides']:
        if sl.get('phase') == '錯誤分析':
            txt = sl.get('body', '') + ''.join(sh['text'] for sh in (sl.get('interactive') or {}).get('shapes', []) if isinstance(sh.get('text'), str))
            ERR_PAGES.append((lid, sl['id'], txt))
reskins = []
for lid in IDS:
    hw = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    items = [('作業', s['id'], v['stem']) for s in hw['slots'] for v in s['variants']] + [('課後檢核', s['id'], v['stem']) for s in quizzes[lid]['slots'] for v in s['variants']]
    for kind, sid, stem in items:
        for l2, pid, txt in ERR_PAGES:
            if reskin(stem, txt):
                reskins.append(f'{kind} {lid}:{sid}「{stem[:40]}」換皮重出課堂錯誤分析 {pid}')
problems.extend(reskins)
print('\n'.join(reskins) if reskins else '課後檢核、作業沒有換皮重出課堂錯誤分析頁')
# 回歸案例：上一版作業 c q8 的小翊題
assert reskin('圓形劇場的三條弦 AB、CD、EF 不一樣長，所在直線兩兩相交圍成三角形。小翊說「圓心 O 到三條弦等距」。判斷他的說法是否正確並說明理由。',
              '圓形劇場的三條弦 AB、CD、EF 不一樣長。舞臺中心要到三條弦等距。小翊選圓心 O，小妍選 △MNP 的內心 I。誰對？')
print(f'換皮重出 共 {len(reskins)} 筆')


# 回歸案例（第 2 次複審實抽：兩股標籤互換、跨堂 b↔d、同一個三角形兩題都求 r）
_A = dict(fam={'d-right'}, given={'17.0', '3.0'}, ans={'40.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'd:AB': 17, 'r': 3}, det={'a:ACB': 90, 'd:#1': 8, 'd:#2': 15, 'd:#3': 17, 'r': 3, 'P': 40}, aq=['P', 40]))
_B = dict(fam={'d-right'}, one=False, given={'15.0', '8.0'}, ans={'3.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'd:AC': 15, 'd:BC': 8}, det={}, aq=['r', 3]))
assert leaks(_A, _B) == '條件決定（跨家族正反向）'
_A = dict(fam={'d-right'}, given={'16.0', '30.0'}, ans={'17.0', '6.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ABC': 90, 'd:AB': 16, 'd:BC': 30}, det={'a:ABC': 90, 'd:#1': 16, 'd:#2': 30, 'd:#3': 34, 'R': 17, 'r': 6}, aq=None))
_B = dict(fam={'b-right'}, one=False, given={'17.0', '16.0'}, ans={'30.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'R': 17, 'd:BC': 16}, det={}, aq=['d:AC', 30]))
assert leaks(_A, _B) == '條件決定（跨家族正反向）'
_B = dict(fam={'d-right'}, one=False, given={'16.0', '34.0'}, ans={'6.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'd:BC': 16, 'd:AB': 34}, det={}, aq=['r', 6]))
assert leaks(_A, _B) == '重複計算'

# 9. 第 3 次複審：課堂某一頁公布後的內容（內文、IRS 題目與答案、解析、全部步驟）已經包含作業／檢核一題的全部已知數和全部答案 → 學生可照抄
#    （例：a-semi 公布 ∠A＝70°、∠BOC＝140°，作業倒過來給 ∠BOC＝140° 求 ∠A；e-error 公布 AD＝18→AG＝12，作業 AD＝18 求 AG）
def revealed_nums(sl):
    a = sl.get('activity') or {}
    parts = [sl.get('body', ''), a.get('prompt', ''), a.get('explanation', '') or '']
    parts += [f"{x.get('prompt', '')} {x.get('answer', '')}" for x in a.get('items', [])]
    it = sl.get('interactive') or {}
    parts += [sh['text'] for sh in it.get('shapes', []) if isinstance(sh.get('text'), str)] + list(it.get('steps', []))
    rb = a.get('rubric') or {}
    parts.append(rb.get('reference', '') or '')
    t = ' '.join(parts)
    t = re.sub('[^。；]*示範[^。；]*', ' ', t)  # 示範用另一組數字
    return nval(t)


REV = []
for i, lid in enumerate(IDS):
    for sl in json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))['slides']:
        REV.append((i, lid, sl['id'], revealed_nums(sl)))
for j, lid in enumerate(IDS):
    hw = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    items = [('作業', s['id'], v['stem'], v['answer']) for s in hw['slots'] for v in s['variants']]
    items += [('課後檢核', s['id'], v['stem'], v['options'][v['answer']]) for s in quizzes[lid]['slots'] for v in s['variants']]
    for kind, sid, stem, ans in items:
        g, an = nval(stem), nval(ans)
        if not g or not an or len(g | an) < 2 or an <= g or min(float(x) for x in g | an) < 10:  # 10 以下的小數字太常巧合
            continue
        for i, l2, pid, R in REV:
            if i == j and g <= R and an <= R:  # 同一堂（跨堂的數字巧合太多，跨堂改由第 6 節的「條件決定的量」判斷）
                problems.append(f'{kind} {lid}:{sid}「{re.sub(chr(92) + "[a-z]+|[{}$]", "", stem)[:60]}」＝{ans} 的已知數與答案都在課堂 {pid} 公布的內容裡')
assert {'70.0', '140.0'} <= nval('∠A＝70°，∠BOC＝2∠A＝140°') and nval('∠BOC＝140°，求 ∠A') <= nval('∠A＝70°，∠BOC＝140°')  # 回歸：a-semi


# 回歸案例（第 3 次複審實抽）：b q5 給 R＝17（一股 16）↔ b q9 斜邊 34 求外心到直角頂點的距離 17；f q4、q10 同一個 8、15、17 三角形、答案都是 20
_A = dict(fam={'b-right'}, given={'17.0', '16.0'}, ans={'30.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'R': 17, 'd:BC': 16}, det={'a:ACB': 90, 'R': 17, 'd:#1': 16, 'd:#2': 30, 'd:#3': 34}, aq=['d:AC', 30]))
_B = dict(fam={'b-right2'}, one=False, given={'34.0'}, ans={'17.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'd:AB': 34}, det={}, aq=['d:CO', 17]))
assert leaks(_A, _B) == '條件決定（跨家族正反向）'
_A = dict(fam={'f-area'}, given={'15.0', '8.0'}, ans={'20.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:BAC': 90, 'd:AB': 15, 'd:AC': 8}, det={'d:#1': 8, 'd:#2': 15, 'd:#3': 17}, aq=None))
_B = dict(fam={'f-area2'}, one=False, given={'15.0', '17.0'}, ans={'20.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ABC': 90, 'd:AB': 15, 'd:AC': 17}, det={'d:#1': 8, 'd:#2': 15, 'd:#3': 17}, aq=['S:ACG', 20]))
assert leaks(_A, _B) == '同一三角形同一答案'


# 回歸案例（第 4 次複審實抽）
_A = dict(id='g9-3-2d:q4#2', fam={'d-rs'}, given={'24.0'}, ans={'24.0'}, stem='', text='', concept=None, geo=dict(gq={'P': 24, 'r': 2}, det={'P': 24, 'r': 2}, aq=['S:ABC', 24]))
_B = dict(id='g9-3-2d:q9#0', fam={'d-right'}, one=False, given={'6.0', '8.0'}, ans={'5.0'}, stem='', text='', concept=None,
          geo=dict(gq={'a:ACB': 90, 'd:AC': 6, 'd:BC': 8}, det={'d:#1': 6, 'd:#2': 8, 'd:#3': 10, 'P': 24, 'r': 2, 'R': 5}, aq=['r', 2]))
assert leaks(_A, _B) == '題幹給出答案（同一圖形）'
_A = dict(fam={'e-med'}, given={'27.0'}, ans={'18.0'}, stem='', text='', concept=None, geo=dict(gq={'d:AD': 27}, det={'d:AD': 27, 'd:AG': 18}, aq=['d:AG', 18]))
_B = dict(fam={'e-two'}, one=False, given={'9.0', '3.0'}, ans={'27.0', '9.0'}, stem='', text='', concept=None,
          geo=dict(gq={'d:DG': 9, 'd:EG': 3}, det={'d:AD': 27, 'd:BE': 9}, aq=None))
assert leaks(_A, _B) == '多格中的一格'
assert ans_val('$18\\sqrt{3}$') == ans_val('18√3')

print('\n'.join(problems) if problems else '沒有發現近重複或互給答案')
print(f'共 {len(problems)} 筆')
