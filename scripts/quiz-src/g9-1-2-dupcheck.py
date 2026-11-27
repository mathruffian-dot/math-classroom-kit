r"""1-2 近重複／互給答案檢查（課堂 IRS、課後檢核、魔王戰、回家作業）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2-dupcheck.py
1. 同一堂課後檢核：題幹（去掉空白）不可重複；同一題位三題的數字組合不可相同。
2. 課堂 IRS ↔ 同一堂（與之後各堂）課後檢核：IRS 給的數字（題目＋小題，去掉 1、2、3，至少 2 個）全部出現在某一題課後檢核的題幹裡、
   而且那一題的正確選項等於 IRS 的答案 → 視為「講解過的原式與答案原樣出現」。魔王戰新題、作業也一起比。
3. 單元總測驗（各堂題庫合併）：不同堂的兩題，題幹數字集合相同且正確選項相同 → 近重複。
4. 魔王戰新增題 ↔ 課後檢核：題幹不可相同。
5. 同卷互給答案（窮舉全部題對，涵蓋任何抽法）：同一「題型家族」（同一種圖形關係，含正反向）的兩題，
   B 所求的答案明列在 A 的題幹裡，而且 B 的已知數全部出現在 A 的題幹或答案裡（同一個圖形）就算；
   文字答案（概念題）出現在 A 的題幹或選項裡也算。範圍：作業（同一堂任兩題、整節任兩題）、課後檢核（同一堂不同題位、單元總測驗跨堂）。
6. 作業同一堂不同題位：A 題的「已知數＋答案」（至少 3 個非 0～3 的數）全部出現在 B 題的題幹裡 → 列出（數字巧合也一併避開）。
數字比對把 LaTeX 拿掉後抽出所有數（含小數、分數值），中文算式、含參數的式子（x＋4）、比（3：5）也會抽到數字。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = [f'g9-1-2{x}' for x in 'abcd']
NUM = re.compile(r'\d+(?:\.\d+)?')
TRIV = {'0', '1', '2', '3'}


def plain(t):
    t = re.sub(r'\\[dt]?frac\{(\d+)\}\{(\d+)\}', lambda m: f'{m.group(1)}/{m.group(2)}', t)
    t = re.sub(r'\^\{?2\}?|\^\\circ|²|L_\d|M_\d|L\d|M\d', ' ', t)
    t = re.sub(r'p\.\d+|課本[^）]*）|第 \d 題|\(\d\)|例\s*\d+', ' ', t)
    return re.sub(r'\\[a-zA-Z]+|[{}$]', ' ', t)


def nums(t):
    return set(NUM.findall(plain(t)))


def nval(t):
    out = {str(round(float(x), 6)) for x in nums(t)}
    for m in re.finditer(r'(\d+)\s*/\s*(\d+)', plain(t)):
        out.add(str(round(int(m.group(1)) / int(m.group(2)), 6)))
    return {x for x in out if x.rstrip('0').rstrip('.') not in TRIV}


def ans_val(t):
    t = plain(t).replace('°', '').replace(' ', '')
    m = re.fullmatch(r'(\d+(?:\.\d+)?)(?:/(\d+))?', t)
    if m:
        return str(round(float(m.group(1)) / (float(m.group(2)) if m.group(2) else 1), 6))
    m = re.fullmatch(r'(\d+)：(\d+)', t)
    if m:
        return str(round(int(m.group(1)) / int(m.group(2)), 6))
    return t


problems = []
quizzes = {lid: json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8')) for lid in IDS}
raid = json.loads((ROOT / 'content/raids/g9-1-2d.json').read_text(encoding='utf8'))
homework = {lid: json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8')) for lid in IDS}

# 1
for lid, q in quizzes.items():
    stems = [re.sub(r'\s', '', v['stem']) for s in q['slots'] for v in s['variants']]
    if len(stems) != len(set(stems)):
        problems.append(f'{lid} 課後檢核有重複題幹')
    for s in q['slots']:
        sets = [tuple(sorted(nums(v['stem']))) for v in s['variants']]
        if all(sets) and len(set(sets)) < len(sets):
            problems.append(f'{lid} {s["id"]} 三題的數字組合有相同的')

# 2
for i, lid in enumerate(IDS):
    lesson = json.loads((ROOT / 'content/lessons' / f'{lid}.json').read_text(encoding='utf8'))
    pool = [(f'{l2} 課後檢核', v['stem'], v['options'][v['answer']]) for l2 in IDS[i:] for s in quizzes[l2]['slots'] for v in s['variants']]
    pool += [('魔王戰', x['stem'], x['options'][x['answer']]) for pl in raid['pools'].values() for x in pl]
    pool += [(f'{l2} 作業', v['stem'], v['answer']) for l2 in IDS[i:] for s in homework[l2]['slots'] for v in s['variants']]
    for sl in lesson['slides']:
        a = sl.get('activity') or {}
        if a.get('type') != 'numeric':
            continue
        for k, it in enumerate(a.get('items') or [dict(prompt=a['prompt'], answer=a.get('answer'))]):
            given = nums(a['prompt'] + ' ' + it['prompt']) - TRIV
            av = ans_val(it['answer'])
            if len(given) < 2:
                continue
            for where, stem, ans in pool:
                if given <= nums(stem) and ans_val(ans) == av:
                    problems.append(f'{lid} {sl["id"]}#{k + 1}（{it["prompt"]}＝{it["answer"]}）原樣出現在 {where}：{stem[:60]}')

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
qstems = {re.sub(r'\s', '', v['stem']) for q in quizzes.values() for s in q['slots'] for v in s['variants']}
for kind, pl in raid['pools'].items():
    for x in pl:
        if x['id'].startswith('new-') and re.sub(r'\s', '', x['stem']) in qstems:
            problems.append(f'魔王戰新題和課後檢核重複：{x["id"]}')

# 5 同卷互給答案（家族＝同一種圖形關係）
FAMILY = {
    'a': {'q1': 'a-area', 'q2': 'a-area', 'q5': 'a-area', 'q3': 'a-base', 'q4': 'a-trap', 'q6': 'a-de', 'q7': 'a-de', 'q9': 'a-de', 'q8': 'a-which', 'q10': 'a-equal'},
    'b': {'q1': 'b-de', 'q2': 'b-de', 'q3': 'b-de', 'q10': 'b-de', 'q8': 'b-de', 'q9': 'b-de', 'q4': 'b-parts', 'q5': 'b-par', 'q6': 'b-par', 'q7': 'b-trap'},
    'c': {'q1': 'c-mid', 'q2': 'c-mid', 'q3': 'c-mid', 'q4': 'c-mid', 'q5': 'c-mid', 'q9': 'c-mid', 'q6': 'c-thr', 'q10': 'c-thr', 'q7': 'c-fact', 'q8': 'c-medial'},
    'd': {'q1': 'd-tr', 'q2': 'd-tr', 'q3': 'd-tr', 'q10': 'd-fix', 'q4': 'd-trap', 'q5': 'd-trap', 'q9': 'd-trap', 'q6': 'd-diag', 'q7': 'd-con', 'q8': 'd-con'},
}


SEG = re.compile(r'\\overline\{([A-Z]{2})\}=(\\dfrac\{\d+\}\{\d+\}|\d+(?:\.\d+)?)')


def num_of(t):
    m = re.fullmatch(r'\\dfrac\{(\d+)\}\{(\d+)\}', t)
    return round(int(m.group(1)) / int(m.group(2)), 6) if m else round(float(t), 6)


def labeled(stem):
    """題幹裡「線段＝數」的已知（線段名排序，AB 與 BA 視為同一段）與所求的線段。"""
    given = {''.join(sorted(a)): num_of(v) for a, v in SEG.findall(stem)}
    m = re.search(r'\\overline\{([A-Z]{2})\}\$ 的長', stem)
    asked = ''.join(sorted(m.group(1))) if m else None
    return given, asked


def entry(lid, sid, stem, answer, opts=None):
    full_answer = answer
    answer = answer.split('；理由：', 1)[0]
    # 「結論：理由」的標答（第 3 次複審後把理由寫進 answer）：比對答案時只取結論，理由裡的已知數不算答案
    head = answer.split('：', 1)[0]
    if '：' in answer and re.fullmatch(r'\$[^$]*\$|[^$\d]+', head):
        answer = head
    ans_txt = re.sub(r'\$|\s', '', answer)
    is_text = not re.search(r'\d', ans_txt)
    g, asked = labeled(stem)
    av = None
    if asked and not is_text:
        try:
            av = num_of(re.sub(r'\$|\s', '', answer))
        except ValueError:
            av = None
    return dict(id=f'{lid}:{sid}', fam=FAMILY[lid[-1]][sid], stem=stem, answer=full_answer, given=nval(stem), ans=set() if is_text else nval(answer),
                text=ans_txt if is_text and len(ans_txt) >= 4 else '', opts=opts or [], seg=g, asked=asked, av=av)


def leaks(A, B):
    """A 的題幹給出 B 的答案（同一個圖形）。
    有標名的線段題：B 所求的線段在 A 裡明列為同一個值，而且 B 的每一個已知線段在 A 裡（已知或答案）都是同一個值。
    其他題（面積、比、角度、含 x 的式子）：B 的答案數值明列在 A 的題幹裡，而且 B 至少 2 個已知數全部出現在 A 的題幹或答案裡。"""
    if A['fam'] != B['fam']:
        return False
    if B['text']:
        return B['text'] in re.sub(r'\s', '', A['stem'] + ''.join(A['opts']))
    if B['asked'] and B['av'] is not None and B['seg']:
        a_all = dict(A['seg'])
        if A['asked'] and A['av'] is not None:
            a_all[A['asked']] = A['av']
        return a_all.get(B['asked']) == B['av'] and all(a_all.get(k) == v for k, v in B['seg'].items())
    if not B['ans'] or not B['ans'] <= A['given'] or len(B['given']) < 2:
        return False
    return B['given'] <= (A['given'] | A['ans'])


# 跨題型的「題幹宣告結論」（Codex 首輪實抽到：一題題幹寫「說明 △ABC 和 △DBC 面積相等」，另一題問 △DBC 的面積）：
# A 的題幹把某個關係當成已知或要說明的事實寫出來，而 B 正好要學生求這個關係裡的量，就算互給答案（不分題型家族）。
TRI = re.compile(r'\\triangle ([A-Z]{3})')
SEGR = re.compile(r'\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}')
QUESTION = re.compile(r'正確嗎|成立嗎|對嗎|是否|一定平行|會平行|平行嗎|能不能確定')


def asked_part(stem):
    i = max(stem.rfind('求'), stem.rfind('寫出'), stem.rfind('多少'))
    return stem[i:] if i >= 0 else ''


def claim_leak(A, B):
    sa, sb = A['stem'], B['stem']
    if A is B or QUESTION.search(sa):
        return False
    ask = asked_part(sb)
    # 面積相等的宣告 → B 求其中一個三角形的面積
    if re.search(r'面積相等|面積一樣', sa):
        tris = set(TRI.findall(sa))
        if len(tris) >= 2 and set(TRI.findall(sb)) >= tris and set(TRI.findall(ask)) & tris and '面積' in ask:
            return True
    # 比例式宣告（a：b 為已知事實）→ B 求式子其中一邊的比
    for m in re.finditer(r'\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}=\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}', sa):
        halves = {(m.group(1), m.group(2)), (m.group(3), m.group(4))}
        if set(SEGR.findall(ask)) & halves:
            return True
    # 周長是一半的宣告 → B 求周長
    if re.search(r'周長是[^。]*一半', sa) and '周長' in ask:
        return True
    return False


PROP = re.compile(r'\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}=\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}')


def prop_pair_leak(A, B):
    """（Codex 複審）A 的題幹不論是已知、假設還是問句（「若 X＝Y，平行嗎？」），只要印出比例式 X＝Y，
    而 B 要學生寫出和 X（或 Y）相等的比、答案正是另一邊，就算互給答案（不分題型家族、跨堂也算）。前後項同時倒過來也算。"""
    if A is B:
        return False
    pairs = set()
    for m in PROP.finditer(A['stem']):
        x, y = (m.group(1), m.group(2)), (m.group(3), m.group(4))
        for p_, q_ in ((x, y), (y, x)):
            pairs.add((p_, q_))
            pairs.add((p_[::-1], q_[::-1]))
    if not pairs:
        return False
    ask = set(SEGR.findall(asked_part(B['stem'])))
    ans = set(SEGR.findall(B.get('answer', '').split('；理由：', 1)[0]))  # 只看結論，理由裡的比例式不算答案
    return any(p_ in ask and q_ in ans for p_, q_ in pairs)


RATIO_N = re.compile(r'\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}=(\d+)：(\d+)')


def reskin(A, B):
    """（第 2 次複審）換皮重出：A、B 問同一條線段、答案相同，而 B 給的比在 A 裡由已知長度算得出來、B 的其他已知長度在 A 裡也一樣
    （例：A 給 AD＝2、DB＝6、BC＝16 求 DE；B 給 AD：DB＝1：3、BC＝16 求 DE）。"""
    if A is B or not (A['asked'] and A['asked'] == B['asked'] and A['av'] is not None and A['av'] == B['av']):
        return False
    rb = RATIO_N.findall(B['stem'])
    if not rb:
        return False
    sa = A['seg']
    for x, y, p_, q_ in rb:
        kx, ky = ''.join(sorted(x)), ''.join(sorted(y))
        if kx not in sa or ky not in sa or abs(sa[kx] * int(q_) - sa[ky] * int(p_)) > 1e-9:
            return False
    bseg = {''.join(sorted(k)): num_of(v) for k, v in SEG.findall(RATIO_N.sub('', B['stem']))}
    return all(sa.get(k) == v for k, v in bseg.items())


PAR_DECL = [re.compile(r'過 \$([A-Z])\$ 作 \$\\overline\{([A-Z]{2})\}\$ 的平行線交 [^於。]*於 \$([A-Z])\$'),
            re.compile(r'\\overline\{([A-Z]{2})\}\\,/\\!/\\,\\overline\{([A-Z]{2})\}')]


def parallel_claim_leak(A, B):
    """（第 2 次複審）A 的題幹在「中點」的圖上宣告（或作出）X // Y，B 問 X、Y 的位置關係 → 互給答案。"""
    if A is B or '中點' not in A['stem'] or '位置關係' not in B['stem']:
        return False
    pairs = set()
    for m in PAR_DECL[0].finditer(A['stem']):
        pairs.add((''.join(sorted(m.group(1) + m.group(3))), ''.join(sorted(m.group(2)))))
    for m in PAR_DECL[1].finditer(A['stem']):
        pairs.add((''.join(sorted(m.group(1))), ''.join(sorted(m.group(2)))))
    segs = {''.join(sorted(s)) for s in re.findall(r'\\overline\{([A-Z]{2})\}', B['stem'])}
    return any(x in segs and y in segs for x, y in pairs)


def named_vals(text):
    """題幹或答案裡「線段＝數」的對照（比例式裡的數不算）。"""
    return {''.join(sorted(k)): num_of(v) for k, v in SEG.findall(RATIO_N.sub('', text))}


def swap_leak(A, B):
    """（第 3 次複審）正反向題同卷：B 所求的線段在 A 的題幹裡印出同一個值，而且 B 的已知（同名、同值）在 A 的答案裡
    （例：c q2 給 DE＝5 求 BC；c q6 給 BC＝10 求 AE、DE，答案 DE＝5）。不分題型家族。"""
    if A is B or not B['asked'] or B['av'] is None or not B['seg']:
        return False
    sa = named_vals(A['stem'])
    if sa.get(B['asked']) != B['av']:
        return False
    a_ans = named_vals(A['answer'])
    if A['asked'] and A['av'] is not None:
        a_ans.setdefault(A['asked'], A['av'])
    return all(a_ans.get(k) == v or sa.get(k) == v for k, v in B['seg'].items()) and any(a_ans.get(k) == v for k, v in B['seg'].items())


def derived(vals):
    """已知長度加上可推得的和（共用一個端點的兩段相加：AB＋BC→AC）。"""
    out = dict(vals)
    for k1, v1 in vals.items():
        for k2, v2 in vals.items():
            if k1 < k2 and len(set(k1) & set(k2)) == 1:
                out.setdefault(''.join(sorted(set(k1) ^ set(k2))), v1 + v2)
    return out


def given_leak(A, B):
    """（第 4 次複審）B 的已知全部在 A 裡（同名同值，含 A 的答案與兩段相加推得的長度；比要一字相同），而 B 所求的線段在 A 題幹印成同一個值
    （例：d q5 給 BC＝12、AE：EB＝1：3、AD＝4 求 EF；d q6 給 BC＝12、AE：EB＝1：3 求 AD）。不分題型家族。"""
    if A is B or not B['asked'] or B['av'] is None:
        return False
    sa = named_vals(A['stem'])
    if sa.get(B['asked']) != B['av']:
        return False
    pool = derived({**named_vals(A['answer'].split('；理由：')[0]), **sa})
    if A['asked'] and A['av'] is not None:
        pool.setdefault(A['asked'], A['av'])
    pool = derived(pool)
    rb = {(x, y, round(int(p_) / int(q_), 9)) for x, y, p_, q_ in RATIO_N.findall(B['stem'])}
    ra = {(x, y, round(int(p_) / int(q_), 9)) for x, y, p_, q_ in RATIO_N.findall(A['stem'])}
    gb = {k: v for k, v in named_vals(B['stem']).items()}
    return bool(gb or rb) and rb <= ra and all(abs(pool.get(k, -1) - v) < 1e-9 for k, v in gb.items())


CN = {'二': 2, '三': 3, '四': 4, '五': 5, '六': 6}


def cut_triple(E_):
    """（第 5 次複審）把三角形內截線題換成同一種表示：(截線在 AB 上的位置 t＝AD/AB, BC, 截線長)。
    AD、DB 的長，AD：DB、AD：AB 的比，或「D、E、H 把 AB 分成四等分」都換成 t；約分、換點名後相同的題就一樣。"""
    v = {**named_vals(E_['answer'].split('；理由：')[0]), **named_vals(E_['stem'])}  # 不用 derived：AD＋AE 會被誤當成 DE
    if E_['asked'] and E_['av'] is not None:
        v.setdefault(E_['asked'], E_['av'])
    t_, cut = None, None
    if 'AD' in v and 'BD' in v:
        t_ = v['AD'] / (v['AD'] + v['BD'])
    elif 'AD' in v and 'AB' in v:
        t_ = v['AD'] / v['AB']
    for x, y, p_, q_ in RATIO_N.findall(E_['stem']):
        if (x, y) == ('AD', 'DB'):
            t_ = int(p_) / (int(p_) + int(q_))
        elif (x, y) == ('AD', 'AB'):
            t_ = int(p_) / int(q_)
    cut = v.get('DE')
    m = re.search(r'\$([A-Z](?:、[A-Z])*)\$ 把 \$\\overline\{AB\}\$ 分成(.)等分', E_['stem'])
    if m and E_['asked']:
        pts = m.group(1).split('、')
        first = [p_ for p_ in pts if p_ in E_['asked']]
        if first:
            t_ = (pts.index(first[0]) + 1) / CN.get(m.group(2), 0)
            cut = E_['av']
    # 第 6 次複審：所求是線段和（BC＋AE）時題幹沒有 BC，由截線長與位置補算（DE＝t×BC）
    if t_ and cut is not None and 'BC' not in v:
        v['BC'] = round(cut / t_, 9)
    if t_ is None or cut is None or 'BC' not in v:
        return None
    return (round(t_, 9), round(v['BC'], 9), cut)


def pos_leak(A, B):
    """同一個截線位置、同一個底、同一個截線長：一題的所求就是另一題印出的長度（不論點名、比有沒有約分）。"""
    if A is B:
        return False
    ta, tb = cut_triple(A), cut_triple(B)
    return ta is not None and ta == tb


def same_measure(A, B):
    """（第 3 次複審）同堂兩題給同一條線段同一個值，又求出同名線段的同一個值（例：c q1 由 BC＝7 求 DE＝3.5；c q6 由 BC＝7 求 AE、DE＝3.5）。"""
    if A is B or A['id'] == B['id']:
        return False
    ga, gb = named_vals(A['stem']), named_vals(B['stem'])
    if A['id'].split(':')[0] == B['id'].split(':')[0]:
        small, big = (ga, gb) if len(ga) <= len(gb) else (gb, ga)
        if not small or not all(big.get(k) == v for k, v in small.items()):
            return False
    else:
        # 跨堂（第 4 次複審：b q1 與 c q6 都由 BC＝14、一半求 DE＝7）：底邊同名同值，求出的同名線段也同值
        if not any(ga.get(k) == v for k, v in gb.items() if k in ('BC', 'AC', 'AB')):
            return False
    aa, ab = named_vals(A['answer']), named_vals(B['answer'])
    for E_, d_ in ((A, aa), (B, ab)):
        if E_['asked'] and E_['av'] is not None:
            d_.setdefault(E_['asked'], E_['av'])
    return any(aa.get(k) == v for k, v in ab.items())


def same_prop(A, B):
    """同一題位兩題考同一個命題（例如兩題都問「DE：BC＝AD：AB 能否推出平行」）。"""
    if A is B or A['id'] != B['id']:
        return False
    pa = {m.group(0) for m in re.finditer(r'\\overline\{[A-Z]{2}\}：\\overline\{[A-Z]{2}\}=\\overline\{[A-Z]{2}\}：\\overline\{[A-Z]{2}\}', A['stem'])}
    pb = {m.group(0) for m in re.finditer(r'\\overline\{[A-Z]{2}\}：\\overline\{[A-Z]{2}\}=\\overline\{[A-Z]{2}\}：\\overline\{[A-Z]{2}\}', B['stem'])}
    return bool(pa & pb) and bool(QUESTION.search(A['stem'])) and bool(QUESTION.search(B['stem']))


def gives_any(A, B):
    return leaks(A, B) or claim_leak(A, B) or same_prop(A, B) or prop_pair_leak(A, B) or reskin(A, B) or reskin(B, A) or parallel_claim_leak(A, B) or swap_leak(A, B) or same_measure(A, B) or given_leak(A, B) or pos_leak(A, B)


# 回歸案例（Codex 首輪實抽到的類型）：題幹宣告面積相等、同題位重複同一命題、題幹宣告比例式
_A = dict(id='x:q10', stem=r'說明為什麼 $\triangle ABC$ 和 $\triangle DBC$ 的面積相等。', fam='a', text='', ans=set(), given=set(), opts=[], seg={}, asked=None, av=None)
_B = dict(id='x:q3', stem=r'如圖，$\triangle ABC$ 面積是 $24$，求 $\triangle DBC$ 面積。', fam='b', text='', ans={'24.0'}, given={'24.0'}, opts=[], seg={}, asked=None, av=None)
assert claim_leak(_A, _B), 'claim_leak 沒抓到「題幹宣告面積相等」'
_C = dict(_A, id='x:q7', stem=r'若 $\overline{DE}：\overline{BC}=\overline{AD}：\overline{AB}$，能不能確定平行？')
_D = dict(_A, id='x:q7', stem=r'「當 $\overline{DE}：\overline{BC}=\overline{AD}：\overline{AB}$ 時 DE // BC」這個說法正確嗎？')
assert same_prop(_C, _D), 'same_prop 沒抓到同題位重複命題'
_E = dict(_A, stem=r'已知 $\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}$，說明 …')
_F = dict(_B, stem=r'如圖，$DE // BC$，求 $\overline{AE}：\overline{EC}$。')
assert claim_leak(_E, _F), 'claim_leak 沒抓到「題幹宣告比例式」'

# 回歸案例（Codex 複審實抽到的跨堂洩答）：b 題幹用問句「若 AD：DB＝AE：EC，平行嗎？」→ a 題要寫和 AD：DB 相等的比
_G = dict(_A, id='g9-1-2b:q7', stem=r'若 $\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}$，$\overline{DE}$ 和 $\overline{BC}$ 平行嗎？說明理由。', answer='一定平行')
_H = dict(_A, id='g9-1-2a:q8', stem=r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$。寫出和 $\overline{AD}：\overline{DB}$ 相等的比（用 $\overline{AE}$、$\overline{EC}$、$\overline{AC}$ 表示），並說明理由。', answer=r'$\overline{AE}：\overline{EC}$')
assert gives_any(_G, _H), '回歸失敗：問句題幹印出的比例式（跨堂）沒抓到'
_I = dict(_G, stem=r'若 $\overline{AD}：\overline{AB}=\overline{AE}：\overline{EC}$，會平行嗎？')
_J = dict(_H, stem=r'寫出和 $\overline{AD}：\overline{AB}$ 相等的比。', answer=r'$\overline{AE}：\overline{AC}$')
assert not prop_pair_leak(_I, _J), '回歸失敗：混搭的比例式（不是答案）被當成洩答'
_K = dict(_G, stem=r'若 $\overline{DB}：\overline{AD}=\overline{EC}：\overline{AE}$，平行嗎？')
assert prop_pair_leak(_K, _H), '回歸失敗：前後項倒過來的比例式沒抓到'

# 回歸案例（第 2 次複審）：b q1#4 與 q10#1 換皮；c q7#5 的作圖宣告平行 → c q7#1 問位置關係
_L = entry('g9-1-2b', 'q1', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=2$、$\overline{DB}=6$、$\overline{BC}=16$。求 $\overline{DE}$ 的長。', '$4$')
_M = entry('g9-1-2b', 'q10', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}：\overline{DB}=1：3$，$\overline{BC}=16$。求 $\overline{DE}$ 的長。', '$4$')
assert reskin(_L, _M), '回歸失敗：比與長度換算後同一組資料（換皮）沒抓到'
assert not reskin(entry('g9-1-2b', 'q1', _L['stem'].replace('16', '20'), '$5$'), _M), '回歸失敗：換了數據仍誤報'
_N = entry('g9-1-2c', 'q7', r'如圖，$D$ 是 $\triangle ABC$ 的 $\overline{AB}$ 中點，過 $D$ 作 $\overline{BC}$ 的平行線交 $\overline{AC}$ 於 $E$。說明為什麼 $E$ 是 $\overline{AC}$ 的中點。', r'$\overline{AE}：\overline{EC}=1：1$')
_O = entry('g9-1-2c', 'q7', r'如圖，$D$、$E$ 分別是 $\triangle ABC$ 的 $\overline{AB}$、$\overline{AC}$ 的中點。$\overline{DE}$ 和 $\overline{BC}$ 有什麼位置關係？', r'$\overline{DE}\,/\!/\,\overline{BC}$')
assert parallel_claim_leak(_N, _O), '回歸失敗：作圖宣告的平行（同卷給出位置關係）沒抓到'

# 回歸案例（第 3 次複審）：c q2#1 ↔ q6#5 正反向互給；c q1#3 ↔ q6#3 同一個 BC＝7 求 DE
_P = entry('g9-1-2c', 'q2', r'如圖，$D$、$E$ 分別是 $\overline{AB}$、$\overline{AC}$ 的中點，$\overline{DE}=5$。求 $\overline{BC}$ 的長。', '$10$')
_Q = entry('g9-1-2c', 'q6', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=\overline{DB}=4$、$\overline{AC}=11$、$\overline{BC}=10$。求 $\overline{AE}$ 與 $\overline{DE}$ 的長。', r'$\overline{AE}=\dfrac{11}{2}$、$\overline{DE}=5$')
assert swap_leak(_Q, _P), '回歸失敗：正反向題（題幹印出對方所求）沒抓到'
_R = entry('g9-1-2c', 'q1', r'如圖，$D$、$E$ 分別是 $\overline{AB}$、$\overline{AC}$ 的中點，$\overline{BC}=7$。求 $\overline{DE}$ 的長。', r'$\dfrac{7}{2}$')
_S = entry('g9-1-2c', 'q6', _Q['stem'].replace('11', '25').replace('=4', '=12').replace('10', '7'), r'$\overline{AE}=\dfrac{25}{2}$、$\overline{DE}=\dfrac{7}{2}$')
assert same_measure(_R, _S), '回歸失敗：同一個 BC 求同一個 DE（重複測量）沒抓到'
assert not same_measure(_R, entry('g9-1-2c', 'q6', _Q['stem'].replace('10', '9'), r'$\overline{AE}=\dfrac{11}{2}$、$\overline{DE}=\dfrac{9}{2}$')), '回歸失敗：換數據仍誤報'

# 回歸案例（第 4 次複審）：d q5#2 → q6#2（已知全同，題幹印出所求）；d q1#1 → q3#1（AC、DF 由兩段相加推得）；b q1#3 ↔ c q6#5 跨堂重複測量
_T = entry('g9-1-2d', 'q5', r'如圖，四邊形 $ABCD$ 中 $\overline{AD}\,/\!/\,\overline{EF}\,/\!/\,\overline{BC}$，$\overline{AB}\,/\!/\,\overline{DN}$，$\overline{AE}：\overline{EB}=1：3$，$\overline{AD}=4$、$\overline{BC}=12$。求 $\overline{EF}$ 的長。', '$6$')
_U = entry('g9-1-2d', 'q6', r'如圖，四邊形 $ABCD$ 中 $\overline{AD}\,/\!/\,\overline{BC}$，過 $G$ 作 $\overline{EF}\,/\!/\,\overline{BC}$。$\overline{AE}：\overline{EB}=1：3$，$\overline{BC}=12$。求 $\overline{AD}$ 的長。', '$4$')
assert given_leak(_T, _U), '回歸失敗：已知全同、題幹印出所求（d q5→q6）沒抓到'
_V = entry('g9-1-2d', 'q1', r'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$\overline{AB}=3$、$\overline{BC}=5$、$\overline{DE}=6$。求 $\overline{EF}$ 的長。', '$10$')
_W = entry('g9-1-2d', 'q3', r'如圖，$L_1\,/\!/\,L_2\,/\!/\,L_3$，$\overline{AB}=3$、$\overline{AC}=8$、$\overline{DF}=16$。求 $\overline{DE}$ 的長。', '$6$')
assert given_leak(_V, _W), '回歸失敗：已知由兩段相加推得（d q1→q3）沒抓到'
assert not given_leak(entry('g9-1-2d', 'q1', _V['stem'].replace('=6', '=9'), '$15$'), _W), '回歸失敗：換數據仍誤報'
_X = entry('g9-1-2b', 'q1', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=5$、$\overline{DB}=5$、$\overline{BC}=14$。求 $\overline{DE}$ 的長。', '$7$')
_Y = entry('g9-1-2c', 'q6', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=\overline{DB}=4$、$\overline{AC}=11$、$\overline{BC}=14$。求 $\overline{AE}$ 與 $\overline{DE}$ 的長。', r'$\overline{AE}=\dfrac{11}{2}$、$\overline{DE}=7$')
assert same_measure(_X, _Y), '回歸失敗：跨堂重複測量（b q1#3 ↔ c q6#5）沒抓到'

# 回歸案例（第 5 次複審）：b q2#5 ↔ q10#4（8：2 約成 4：1）；b q2#3 ↔ q4#5（換點名、四等分第 3 點＝3/4 處）
_Z1 = entry('g9-1-2b', 'q2', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=8$、$\overline{DB}=2$、$\overline{DE}=12$。求 $\overline{BC}$ 的長。', '$15$')
_Z2 = entry('g9-1-2b', 'q10', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}：\overline{DB}=4：1$，$\overline{BC}=15$。求 $\overline{DE}$ 的長。', '$12$')
assert pos_leak(_Z1, _Z2), '回歸失敗：約分後同一組資料沒抓到'
_Z3 = entry('g9-1-2b', 'q2', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=6$、$\overline{DB}=2$、$\overline{DE}=9$。求 $\overline{BC}$ 的長。', '$12$')
_Z4 = entry('g9-1-2b', 'q4', r'如圖，$D、E、H$ 把 $\overline{AB}$ 分成四等分，$\overline{DF}\,/\!/\,\overline{EG}\,/\!/\,\overline{HI}\,/\!/\,\overline{BC}$，$\overline{BC}=12$。求 $\overline{HI}$ 的長。', '$9$')
assert pos_leak(_Z3, _Z4), '回歸失敗：換點名的同一截線位置沒抓到'
assert not pos_leak(_Z3, entry('g9-1-2b', 'q4', _Z4['stem'].replace('=12', '=16'), '$12$')), '回歸失敗：換數據仍誤報'

# 回歸案例（第 6 次複審）：b q1#3（中點、BC＝14 求 DE）↔ q9#5（AD＝DB＝5、DE＝7 求 BC＋AE）
_Z5 = entry('g9-1-2b', 'q1', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=5$、$\overline{DB}=5$、$\overline{BC}=14$。求 $\overline{DE}$ 的長。', '$7$')
_Z6 = entry('g9-1-2b', 'q9', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=5$、$\overline{DB}=5$、$\overline{DE}=7$、$\overline{AC}=12$。求 $\overline{BC}+\overline{AE}$。', '$20$')
assert pos_leak(_Z5, _Z6), '回歸失敗：加總題的中間量（BC）印在另一題沒抓到'

# 10. 課堂隨堂公布後的答案不可在課後檢核／作業以同一組（位置、底、截線長）重出（第 6 次複審：b-ex3-practice 公布 BC＝12、2/3 處、EG＝8，課後檢核 b q1#2 同一組）
#     課堂頁的題幹格式不同，這裡人工登記（位置 t, BC, 截線長）
LESSON_TRIPLES = {(round(2 / 3, 9), 12, 8): 'b-ex3-practice（EG）', (round(1 / 3, 9), 12, 4): 'b-ex3-practice（DF）'}
_Z7 = entry('g9-1-2b', 'q1', r'如圖，$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{AD}=4$、$\overline{DB}=2$、$\overline{BC}=12$。求 $\overline{DE}$ 的長。', '$8$')
assert cut_triple(_Z7) in LESSON_TRIPLES, '回歸失敗：沿用隨堂公布答案的課後檢核沒抓到'
for lid in IDS:
    for s_ in quizzes[lid]['slots']:
        for v in s_['variants']:
            tr = cut_triple(entry(lid, s_['id'], v['stem'], v['options'][v['answer']], v['options']))
            if tr in LESSON_TRIPLES:
                problems.append(f'課後檢核 {lid} {s_["id"]} 和課堂 {LESSON_TRIPLES[tr]} 同一組（位置、底、截線長）：{v["stem"][:40]}')
    for s_ in homework[lid]['slots']:
        for v in s_['variants']:
            tr = cut_triple(entry(lid, s_['id'], v['stem'], v['answer']))
            if tr in LESSON_TRIPLES:
                problems.append(f'作業 {lid} {s_["id"]} 和課堂 {LESSON_TRIPLES[tr]} 同一組（位置、底、截線長）：{v["stem"][:40]}')
# 作業與課後檢核同一題（數字、所求都一樣）：作業要另換數據（第 6 次複審：b 作業 q4#5 ＝ 檢核 q4#2）
same_as_quiz = []  # 只列出（作業允許把選擇題改成手寫題；第 6 次複審只把 b q4#5 列應修，已改），不算錯
_qe = [entry(lid, s_['id'], v['stem'], v['options'][v['answer']], v['options']) for lid in IDS for s_ in quizzes[lid]['slots'] for v in s_['variants']]
for lid in IDS:
    for s_ in homework[lid]['slots']:
        for v in s_['variants']:
            h_ = entry(lid, s_['id'], v['stem'], v['answer'])
            if '課本' in v['stem'] or not h_['given']:
                continue
            for q_ in _qe:
                if q_['id'] == h_['id'] and q_['given'] == h_['given'] and q_['ans'] == h_['ans'] and q_['asked'] == h_['asked']:
                    same_as_quiz.append(f'作業 {lid} {s_["id"]} 和課後檢核的數據、所求完全相同：{v["stem"][:40]}')
                    break

# 9. 作業說明題的標答不可只是題幹結論（第 3 次複審：c q7#1 標答「面積相等」——平台批改「和標答等價就判對」，學生抄題幹結論就對）
#    題幹要「說明／理由」的題，answer 若只是題幹已寫出的結論、或是非型結論（平行／不平行…），要寫出理由（含「所以／因為／：／；」之一）。
WHY_ASK = re.compile(r'說明|理由')
REASON_MARK = re.compile(r'所以|因為|：|；')
# 是非型結論（「平行嗎？」的「不平行」）：猜也有一半機會，只寫結論不可判對；數值、比值的答案不在此限（要自己算）
VERDICT = re.compile(r'(一定|不會|不)?平行|不能確定|不一定|(不)?成立|(不)?正確|兩組對邊分別平行|面積相等|是|不是')


def bare_answer(stem, answer):
    """第 4 次複審加嚴：題幹要說明／理由，answer 就要有理由（所以／因為／由／；理由），比、數值也一樣（只交末答會等價於標答）。"""
    if not WHY_ASK.search(stem):
        return False
    return not re.search(r'所以|因為|由|；理由', answer)


assert bare_answer(r'說明 $\triangle DBC$ 和 $\triangle EBC$ 的面積相等。', '面積相等'), '回歸失敗：標答只抄題幹結論沒抓到'
assert bare_answer('說明四邊形 $DBFE$ 是平行四邊形。', '兩組對邊分別平行'), '回歸失敗：標答沒有理由沒抓到'
assert not bare_answer('說明理由。', r'梯形：$\overline{DE}\,/\!/\,\overline{BC}$，所以…')
assert bare_answer(r'寫出和 $\overline{AD}：\overline{DB}$ 相等的比，並說明理由。', r'$\overline{AE}：\overline{EC}$'), '回歸失敗（第 4 次複審）：理由題只有比的標答沒抓到'
assert bare_answer('求 AC：CB，並說明理由。', '2：5'), '回歸失敗（第 4 次複審）：理由題只有末答沒抓到'
for lid in IDS:
    for s_ in homework[lid]['slots']:
        for i_, v in enumerate(s_['variants']):
            if bare_answer(v['stem'], v['answer']):
                problems.append(f'作業 {lid} {s_["id"]}#{i_ + 1} 是說明題，標答只有結論（平台以標答判對，要把理由寫進 answer）：{v["answer"][:40]}')

# 8. 魔王戰分析題不可沿用戰內既有題的整組數據（看過前題解析就知道終值）
raid_other = [x for kind, pl in raid['pools'].items() if kind != 'analysis' for x in pl]
for x in raid['pools']['analysis']:
    gx = nval(x['stem'].split('\n')[0])
    for y in raid_other:
        if gx and len(gx) >= 3 and gx == nval(y['stem']):
            problems.append(f'魔王戰分析題沿用 {y["id"]} 的整組數據：{x["id"]}')

hw_all, q_all = [], []
for lid in IDS:
    hw_all += [entry(lid, s['id'], v['stem'], v['answer']) for s in homework[lid]['slots'] for v in s['variants']]
    q_all += [entry(lid, s['id'], v['stem'], v['options'][v['answer']], v['options']) for s in quizzes[lid]['slots'] for v in s['variants']]
pairs = 0
for name, pool, same_slot in (('作業', hw_all, True), ('課後檢核', q_all, False)):
    for A in pool:
        for B in pool:
            if A is B or (not same_slot and A['id'] == B['id']):
                continue
            pairs += 1
            if gives_any(A, B):
                problems.append(f'{name}同卷互給答案：{A["id"]} 已知 {sorted(A["given"])} 答 {sorted(A["ans"])} → {B["id"]} 已知 {sorted(B["given"])} 答 {sorted(B["ans"]) or B["text"]}')

# 6
for lid in IDS:
    items = [(s['id'], v) for s in homework[lid]['slots'] for v in s['variants']]
    for sa, va in items:
        key = (nums(va['stem']) | nums(va['answer'])) - TRIV
        if len(key) < 3:
            continue
        for sb, vb in items:
            if sa != sb and key <= nums(vb['stem']):
                problems.append(f'{lid} 作業 {sa}「{va["stem"][:30]}…＝{va["answer"]}」的數字和答案都出現在 {sb}：{vb["stem"][:40]}')

# 7. 平台實抽的同卷題對（g9-1-2-hwsample.mjs 用 worker/homework.ts 的 pickItems 抽卷後傳進來）：用第 5 節同一套 leaks() 判斷
import sys  # noqa: E402
if '--pairs' in sys.argv:
    hw_key = {}
    for lid in IDS:
        for s_ in homework[lid]['slots']:
            for i, v in enumerate(s_['variants']):
                hw_key[f'{lid}:{s_["id"]}#{i}'] = entry(lid, s_['id'], v['stem'], v['answer'])
    drawn = json.loads(Path(sys.argv[sys.argv.index('--pairs') + 1]).read_text(encoding='utf8'))
    hits = [f'{a} → {b}' for a, b in drawn if gives_any(hw_key[a], hw_key[b])]
    print('\n'.join(f'✗ 實抽同卷互給答案：{h}' for h in hits) if hits else f'✓ 實抽的 {len(drawn)} 組同卷題對沒有互給答案')
    raise SystemExit(1 if hits else 0)

print('\n'.join(f'（提醒）{x}' for x in same_as_quiz))
print('\n'.join(problems) if problems else f'沒有發現近重複或互給答案（同卷互給答案比對 {pairs} 組題對）')
print(f'共 {len(problems)} 筆')
