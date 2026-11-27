r"""九上 1-3 近重複／互給答案檢查（只讀檔）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3-dupcheck.py（先跑課後檢核、魔王戰、回家作業產生器與 npm run lessons）
1. 課後檢核同一個題位的三題：已知數的組合不可相同。
2. 課堂 IRS（題幹、小題、頁說明）已講解過的原題：同一組已知數＋同一個答案，不可出現在這一堂及之後各堂的課後檢核、魔王戰、
   回家作業（含中文敘述的題目：比的是題幹裡所有的數，不只 $…$ 裡的式子）。
3. 單元總測驗：四堂的題目兩兩比較，已知數組合相同且答案相同的算重複。
4. 回家作業任兩題（同一堂、跨堂都窮舉）：同一題型家族（g9-1-3-families.json）中，B 所求的答案明列在 A 的題幹裡，
   而且 B 的已知數全部出現在 A 的題幹或答案裡（同一個圖形的正反向互推），就是互給答案；文字答案出現在 A 的題幹裡也算。
   0、1、2、3、90、180、360 這類到處都有的數不算。
"""
import json
import re
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDS = [f'g9-1-3{x}' for x in 'abcd']
TRIVIAL = {'0', '1', '2', '3', '90', '180', '360'}
FAM = json.loads((ROOT / 'scripts/quiz-src/g9-1-3-families.json').read_text(encoding='utf8'))


def plain(t):
    t = re.sub(r'\\[dt]?frac\{(\d+)\}\{(\d+)\}', lambda m: str(Fraction(int(m.group(1)), int(m.group(2)))), t)
    t = re.sub(r'\^\{?\\prime\}?|\^\\circ|\^\{?2\}?|²|°', ' ', t)
    return re.sub(r'\\[a-zA-Z]+|[{}$]', ' ', t)


def nums(t):
    out = []
    for x in re.findall(r'\d+(?:\.\d+)?(?:/\d+)?', plain(t or '')):
        v = str(Fraction(x)) if '/' in x else str(Fraction(x).limit_denominator(1000))
        if v not in TRIVIAL:
            out.append(v)
    return out


def ans_key(a):
    v = nums(str(a))
    return tuple(sorted(v)) if v else str(a).strip()


bad = []
quiz = {i: json.loads((ROOT / 'content/quizzes' / f'{i}.json').read_text(encoding='utf8')) for i in IDS}
# 1. 同題位三題
for i, q in quiz.items():
    for s in q['slots']:
        keys = [tuple(sorted(nums(v['stem']))) for v in s['variants']]
        for a, b in combinations(range(len(keys)), 2):
            if keys[a] and keys[a] == keys[b]:
                bad.append(f'{i} {s["id"]}：第 {a + 1}、{b + 1} 題已知數相同 {keys[a]}')

# 2. 課堂 IRS 原題不可在之後原樣出現（已知數組合＋答案）
lessons = {i: json.loads((ROOT / 'content/lessons' / f'{i}.json').read_text(encoding='utf8')) for i in IDS}
raid = json.loads((ROOT / 'content/raids/g9-1-3d.json').read_text(encoding='utf8'))
hw = {i: json.loads((ROOT / 'content/homework' / f'{i}.json').read_text(encoding='utf8')) for i in IDS}
irs = []
for k, i in enumerate(IDS):
    for s in lessons[i]['slides']:
        a = s.get('activity') or {}
        if a.get('type') != 'numeric':
            continue
        base = set(nums(a.get('prompt', '')))
        for it in a.get('items') or [{'prompt': a.get('prompt'), 'answer': a.get('answer')}]:
            g = base | set(nums(it['prompt']))
            if len(g) >= 2:
                irs.append((k, f'{i}:{s["id"]}', g, ans_key(it['answer'])))
targets = []
for k, i in enumerate(IDS):
    for s in quiz[i]['slots']:
        for n, v in enumerate(s['variants']):
            targets.append((k, f'{i} 課後檢核 {s["id"]}-{n + 1}', set(nums(v['stem'])), ans_key(v['options'][v['answer']])))
    for s in hw[i]['slots']:
        for n, v in enumerate(s['variants']):
            targets.append((k, f'{i} 作業 {s["id"]}-{n + 1}', set(nums(v['stem'])), ans_key(v['answer'])))
for pool in raid['pools'].values():
    for v in pool:
        targets.append((3, f'魔王戰 {v["id"]}', set(nums(v['stem'])), ans_key(v['options'][v['answer']])))
for k0, where0, g0, a0 in irs:
    for k1, where1, g1, a1 in targets:
        if k1 >= k0 and g0 <= g1 and a0 == a1:
            bad.append(f'{where1} 和課堂 IRS {where0} 同一組數字、同一個答案 {sorted(g0)}→{a0}')

# 3. 單元總測驗：四堂題庫兩兩比較
allq = [(f'{i} {s["id"]}-{n + 1}', tuple(sorted(nums(v['stem']))), ans_key(v['options'][v['answer']]), v['stem']) for i in IDS for s in quiz[i]['slots'] for n, v in enumerate(s['variants'])]
for (wa, ga, aa, sa), (wb, gb, ab, sb) in combinations(allq, 2):
    if ga and ga == gb and aa == ab and len(ga) >= 2:
        bad.append(f'單元總測驗近重複：{wa}、{wb}')

# 4. 回家作業互給答案（窮舉）
info = {}
for i in IDS:
    x = i[-1]
    for s in hw[i]['slots']:
        for n, v in enumerate(s['variants']):
            a = re.sub(r'\$|\s', '', v['answer'])
            info[f'{i}:{s["id"]}#{n}'] = dict(answer=v['answer'], fam=FAM['family'][x][s['id']], one=s['id'] in FAM['one'][x], stem=v['stem'], given=set(nums(re.sub(r'（課本[^）]*）|p\.\d+', '', v['stem']))),
                                             ans=set(nums(v['answer'])), text='' if re.search(r'\d', a) or len(a) < 4 else a)


def norm_tex(x):
    x = re.sub(r'\^\{?\\prime\}?', '′', x)
    x = re.sub(r'\\overline\{([^}]*)\}', r'\1', x)
    x = re.sub(r'\\triangle\s*', '△', x).replace('\\sim', '∼')
    x = re.sub(r'\\angle\s*', '∠', x)
    return re.sub(r'[\s${}]', '', x).replace('＝', '=')


def key_tokens(ans):
    return re.findall(r'△[A-Z]{3}∼△[A-Z]{3}|∠[A-Z]=∠[A-Z]|SAS|SSS|(?<![A-Z])AA(?![A-Z′^])', norm_tex(ans))


IMPLIED = [(r'長方形[^。]*\d[^。]*長方形[^。]*\d', r'(四組|多邊形)對應角(都)?相等|兩個長方形一定相似', r'不是長方形'), (r'菱形[^。]*正方形|正方形[^。]*菱形', r'四組對應邊(都)?成比例', r'不是菱形')]
EXAMPLE_CONDS = [r'四組對應邊都成比例', r'四組對應角都相等', r'兩組對應邊成比例', r'一組對應角相等']
RULES = [(r'(兩組對應角相等|對應角都相等|兩組角相等).{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])', 'AA'), (r'夾.{0,12}成比例.{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])', 'SAS'), (r'三組對應邊成比例.{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])', 'SSS')]


def gives(A, B):
    st = norm_tex(A['stem'])
    # 第 3 次複審：A 的圖形本身就滿足條件（兩個長方形、菱形和正方形），B 要舉例或判斷這個條件夠不夠 ⇒ A 給了反例
    for ra, cond, excl in IMPLIED:
        if re.search(ra, A['stem']) and A['stem'] != B['stem'] and re.search(cond, B['stem']) and not re.search(excl, B['stem']) and (re.search(r'舉.{0,3}例|例子', B['stem']) or re.search(r'不一定|不正確|不對', B.get('answer') or '')):
            return True
    if re.search(r'舉.{0,3}例|例子', B['stem']):
        for c in EXAMPLE_CONDS:
            if re.search(c, B['stem']) and re.search(c, A['stem']) and len(re.findall(r'\d+', A['stem'])) >= 2 and A['stem'] != B['stem']:
                return True
    for rx, tok in RULES:
        if re.search(rx, st) and tok in key_tokens(B['answer']):
            return True
    for k in key_tokens(B['answer']):
        if k.startswith('△'):
            rev = '∼'.join(k.split('∼')[::-1])
            if any(m in (k, rev) for m in re.findall(r'△[A-Z]{3}∼△[A-Z]{3}', st)):
                return True
        elif re.search(r'(?<![A-Z])' + re.escape(k) + r'(?![A-Z′^])', st):
            return True
    if A['fam'] != B['fam']:
        return False
    if B['text']:
        return B['text'] in re.sub(r'\s', '', A['stem'])
    if not B['ans'] or not B['ans'] <= A['given']:
        return False
    return B['one'] or B['given'] <= (A['given'] | A['ans'])


pairs = 0
for a, b in combinations(info, 2):
    for x, y in ((a, b), (b, a)):
        pairs += 1
        if gives(info[x], info[y]):
            bad.append(f'作業互給答案：{x} → {y}')

# 第 3 次複審回歸：q7-2 的兩個長方形（長寬比不同）給了舊 q8-1（舉例）與舊 q8-4（說法正確嗎）的反例；q8-3 的菱形與正方形給了舊 q8-2 的反例
_b = dict(fam='x', one=False, given=set(), ans=set(), text='', answer='')
_q72 = dict(_b, stem='長方形 $ABCD$ 的長、寬是 $9$、$4$，長方形 $EFGH$ 的長、寬是 $12$、$5$。判斷兩個長方形是否相似，並說明理由。', answer='不相似')
_o81 = dict(_b, stem='四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應角都相等，它們一定相似嗎？舉例說明。', answer='不一定相似')
_o84 = dict(_b, stem='「若兩個多邊形對應角相等，則兩個多邊形就一定相似」這個說法正確嗎？說明理由。', answer='不正確')
_n81 = dict(_o81, stem='四邊形 $ABCD$ 和四邊形 $EFGH$ 都不是長方形，而且四組對應角都相等。它們一定相似嗎？舉一個例子說明。')
_rh = dict(_b, stem='菱形 $ABCD$ 和正方形 $EFGH$ 一定相似嗎？說明理由。', answer='不一定相似')
_o82 = dict(_o81, stem='四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應邊都成比例，它們一定相似嗎？舉例說明。')
assert gives(_q72, _o81) and gives(_q72, _o84) and not gives(_q72, _n81) and gives(_rh, _o82), '回歸：圖形本身就是反例沒抓到'
# 第 4 次複審回歸：q7-2 的長方形給舊 q1-1「兩個長方形一定相似」對不對
assert gives(_q72, dict(_b, stem='「兩個正方形一定相似」「兩個長方形一定相似」這兩句話各對不對？說明理由。', answer='第一句對；第二句不對')), '回歸：q7→q1-1 沒抓到'

# 第 3 次複審：要舉例或判斷「一定相似嗎」的作業題不可附圖（原 q8-1～3 附的圖就是反例）
ASK_EX = r'舉.{0,3}例|例子|一定相似嗎'
assert re.search(ASK_EX, _o81['stem']) and re.search(ASK_EX, _rh['stem'])
for i in IDS:
    for s in hw[i]['slots']:
        for n, v in enumerate(s['variants']):
            if (re.search(r'舉.{0,3}例|例子', v['stem']) or v['answer'].startswith('不一定')) and v.get('figure'):
                bad.append(f'{i} 作業 {s["id"]}-{n + 1}：要舉例／判斷一定相似嗎的題目附了圖（圖就是答案）')


# 第 3 次複審：決定答案的條件相同也算換皮（換邊長、倍率，答案不變）
CN = {'三': '3', '四': '4', '五': '5', '六': '6', '七': '7', '八': '8', '九': '9', '十': '10', '十二': '12'}


def poly_n(t):
    return set(re.findall(r'正\s*\$?(\d+)\$?\s*邊形', t)) | {CN[x] for x in re.findall(r'正(十二|[三四五六七八九十])邊形', t)}


def degs(t):
    return set(re.findall(r'(\d+(?:\.\d+)?)\s*(?:\^\\circ|\^\{\\circ\}|°)', t))


def cond_sentence(t):
    return re.sub(r'\s|\$', '', re.sub(r'^如圖，', '', t)).split('。')[0]


def same_determiner(R, X):
    if '內角' in R and '內角' in X and poly_n(R) and poly_n(R) == poly_n(X):
        return '同一個正 n 邊形的內角'
    if len(degs(R)) >= 3 and degs(R) == degs(X):
        return f'同一組角 {sorted(degs(R), key=float)}'
    c = cond_sentence(R)
    if len(c) >= 10 and '，' in c and not re.search(r'[0-9]', R) and c == cond_sentence(X):  # 沒有數據的題，條件句就決定答案
        return f'同一個條件句「{c}」'
    return ''


assert same_determiner('邊長 $2$ 的正 $12$ 邊形縮放 $5$ 倍，一個內角是幾度？', '邊長 $1$ 的正 $12$ 邊形縮放 $3$ 倍後，求一個內角')
assert same_determiner(r'$\angle A=70^\circ$、$\angle B=45^\circ$ 兩個內角是 $65^\circ$、$70^\circ$', r'$\angle A=65^\circ$、$\angle B=45^\circ$；$\angle P=65^\circ$、$\angle Q=70^\circ$')
assert same_determiner(r'$\triangle ABC$ 和 $\triangle DEF$ 中，$\angle B=\angle E$，$\angle C=\angle F$。根據這些條件，下列何者正確？', r'$\triangle ABC$ 和 $\triangle DEF$ 中，$\angle B=\angle E$，$\angle C=\angle F$。兩個三角形一定相似嗎？')
targets_hq = [(f'{i} 作業 {s["id"]}-{n + 1}', v['stem']) for i in IDS for s in hw[i]['slots'] for n, v in enumerate(s['variants'])]
targets_hq += [(f'{i} 課後檢核 {s["id"]}-{n + 1}', v['stem'] + ' ' + v['options'][v['answer']]) for i in IDS for s in quiz[i]['slots'] for n, v in enumerate(s['variants'])]
# 第 4 次複審：課堂單選／複選的選項（公布後就是答案）不可和魔王戰題目用同一個正 n 邊形、同一組數據
def lesson_raid_same(opt, stem):
    return bool(poly_n(opt)) and poly_n(opt) == poly_n(stem) and len(re.findall(r'[0-9]+', opt)) >= 2 and sorted(re.findall(r'[0-9]+', opt)) == sorted(re.findall(r'[0-9]+', stem))


assert lesson_raid_same('邊長 3 的正五邊形和邊長 5 的正五邊形相似', '邊長 $3$ 的正五邊形和邊長 $5$ 的正五邊形相似嗎？'), '回歸：課堂選項與魔王戰重出沒抓到'
_choices = json.loads((ROOT / 'scripts/lessons-src/g9-1-3-choices.json').read_text(encoding='utf8'))
for q_ in _choices:
    for o_ in q_['options']:
        for p_ in raid['pools'].values():
            for v in p_:
                if lesson_raid_same(o_['t'], v['stem']):
                    bad.append(f'課堂 {q_["id"]} 選項「{o_["t"]}」和魔王戰 {v["id"]} 同一組數據')
for p_ in raid['pools'].values():
    for v in p_:
        if not v['id'].startswith('new-'):
            continue
        R = v['stem'] + ' ' + v['options'][v['answer']]
        for w2, X in targets_hq:
            why = same_determiner(R, X)
            if why:
                bad.append(f'換皮重出（{why}）：魔王戰 {v["id"]} 和 {w2}')


# 第 5 次複審：同一堂作業兩題的相似對應（同字母）其實一樣（∠B＝∠AED 與 ∠ADE＝∠C 都是 A↔A、B↔E、C↔D）＝重複測同一件事
def corr(ans):
    out = set()
    for a, b in re.findall(r'△([A-Z]{3})∼△([A-Z]{3})', norm_tex(ans)):
        out.add(frozenset(zip(a, b)))
    return out


assert corr('$\\triangle AED\\sim\\triangle ABC$') == corr('$\\triangle ADE\\sim\\triangle ACB$'), '回歸：等價對應沒抓到'
for i in IDS:
    # 只比沒有數據的題（只給條件、問對應）：有數據的變式要各自代數判斷，不算重出
    vs = [(f'{s["id"]}-{n + 1}', corr(v['answer'])) for s in hw[i]['slots'] for n, v in enumerate(s['variants']) if not re.search(r'[0-9]', re.sub(r'（課本[^）]*）', '', v['stem']))]
    for (w1, c1), (w2, c2) in combinations(vs, 2):
        if c1 and c1 == c2:
            bad.append(f'{i} 作業 {w1} 和 {w2}：相似對應完全相同（換條件寫法重出）')

# 5. 公布後的評量重題：作業、課後檢核、魔王戰之間題幹（去掉「如圖」與課本出處）完全相同的算重題
def plain_stem(t):
    t = re.sub(r'^如圖，|（課本[^）]*）|（[^）]*自我評量[^）]*）', '', t)
    return re.sub(r'\s|\$', '', t)


pool = []
for i in IDS:
    for s in quiz[i]['slots']:
        pool += [(f'{i} 課後檢核 {s["id"]}', plain_stem(v['stem'])) for v in s['variants']]
    for s in hw[i]['slots']:
        pool += [(f'{i} 作業 {s["id"]}', plain_stem(v['stem'])) for v in s['variants']]
raid_new = [(f'魔王戰 {v["id"]}', plain_stem(v['stem'])) for p in raid['pools'].values() for v in p if v['id'].startswith('new-')]
raid_nums = [(f'魔王戰 {v["id"]}', v['topic'], sorted(nums(v['stem']) + nums(v['options'][v['answer']]))) for p in raid['pools'].values() for v in p if v['id'].startswith('new-')]
hw_nums = [(f'{i} 作業 {s["id"]}-{n + 1}', s['topic'], sorted(nums(v['stem']))) for i in IDS for s in hw[i]['slots'] for n, v in enumerate(s['variants'])]
for w, tp, a in raid_nums:
    for w2, tp2, b2 in hw_nums:
        if tp == tp2 and len(a) >= 3 and a == b2:
            bad.append(f'換皮重出：{w} 的題幹＋正解已知數 {a} 和 {w2} 題幹相同')
# 回歸案例（第 2 次複審）：c_find(65,45) 的題幹＋正解「65°、70°」＝作業「∠A＝65°、∠B＝45°；∠P＝65°、∠Q＝70°」
assert sorted(nums('∠A＝65°、∠B＝45°') + nums('兩個內角是 65° 和 70° 的三角形')) == sorted(nums('∠A＝65°、∠B＝45°；∠P＝65°、∠Q＝70°'))
for w, t in raid_new:
    for w2, t2 in pool:
        if t == t2:
            bad.append(f'重題：{w} 和 {w2} 題幹相同')
for (w, t), (w2, t2) in combinations([x for x in pool if '作業' in x[0]] + [x for x in pool if '課後檢核' in x[0]], 2):
    if t == t2 and ('作業' in w) != ('作業' in w2):
        bad.append(f'重題：{w} 和 {w2} 題幹相同')

print(f'課後檢核 {len(allq)} 題、課堂 IRS 原題 {len(irs)} 筆、比對對象 {len(targets)} 題、作業有序題對 {pairs} 組')
if bad:
    print('\n'.join(bad[:60]))
    print(f'✗ {len(bad)} 筆')
    sys.exit(1)
print('✓ 同題位不重複、課堂原題沒有原樣出現在之後的題庫／作業／魔王戰、單元總測驗沒有近重複、作業任兩題不互給答案')
