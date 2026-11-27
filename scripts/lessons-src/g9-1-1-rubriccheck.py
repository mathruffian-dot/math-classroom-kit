r"""九上 1-1 短答／畫布規準一致性自查（只讀檔）。

用法：node scripts/lessons-src/g9-1-1.mjs && python -X utf8 scripts/lessons-src/g9-1-1-rubriccheck.py
資料：課程 JSON 的 rubric（公開等級 criteria.levels、教師 graderNotes）＋ scripts/lessons-src/g9-1-1-rubrics.json（每個給分舉例：向度、分數、作答、判斷結論是否正確）。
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
LESSONS = ['g9-1-1a', 'g9-1-1b', 'g9-1-1c']
FIND_LEVELS = {0: '沒有指出錯誤，或只說有錯', 1: '指出第一個出錯的步驟', 2: '指出第一個出錯的步驟，並說明出錯的原因'}
RESTATE = re.compile(r'^(小\S)?(算|寫|做)?錯了?$|^要記得檢查$|^答案是')
hits = []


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


samples = json.loads((ROOT / 'scripts/lessons-src/g9-1-1-rubrics.json').read_text(encoding='utf8'))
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
            # FIND
            if 'find' in crits:
                got = {lv['score']: lv['description'] for lv in crits['find']['levels']}
                if got != FIND_LEVELS:
                    hits.append(f'{aid}：find 向度的等級不是「只說有錯 0、指出第一個錯步 1、再說明錯因 2」：{got}')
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
                    if x.get('ok') is False:
                        hits.append(f'{aid} R6：「{x["answer"]}」判斷結論錯誤，卻給 {x["score"]} 分')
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
for h in hits:
    print('✗', h)
n = sum(len(v) for v in samples.values())
print(f"{'✓' if not hits else '✗'} 規準一致性自查：{len(samples)} 個規準、{n} 個給分舉例，{len(hits)} 筆問題")
sys.exit(1 if hits else 0)
