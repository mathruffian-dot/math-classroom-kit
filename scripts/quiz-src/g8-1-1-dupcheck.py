r"""1-1 換皮重出檢查（只讀檔）：課後檢核、魔王戰的題目，不可是已公布的例題、隨堂、上課頁面的題目只換情境或寫法而數字結構相同。

用法：python -X utf8 scripts/quiz-src/g8-1-1-dupcheck.py
每一題抽出兩個特徵：
- 數字結構：題目主算式（題幹第一段 $…$；只有一個數時用整個題幹）裡出現的數的集合（分數 \dfrac{1}{2} 當成一個數 1/2；指數 ^2、² 不算）。
- 題目的值：正確答案的數值（只用「有辨識度」的值：不是整百的整數、或是小數／分數；整百的值像 40000、2500 很多題都會算到，不算）。
已公布的題目＝課本 1-1 每一題（content/sources/g8-1-1-inventory.json）＋四堂課每一頁學生看得到的題目（IRS 題目與小題，含答案的值）
與視覺化的題目行（每一頁視覺化的第一行：例題、示範、半完成範例、錯誤分析的原題）＋暖身的卡片。
D1 課後檢核、魔王戰的每一題：數字結構不可和任何已公布題目相同；有辨識度的值也不可相同（例如 32×15 和 (30＋2)(10＋5) 是同一題）。
D2 題庫內部（不同題目 ID）：數字結構不可相同，有辨識度的值也不可相同。
例外列在 ALLOW，每一筆寫理由。
"""
import json
import re
import sys
from itertools import combinations
from pathlib import Path

from sympy import Rational, nsimplify

ROOT = Path(__file__).resolve().parents[2]
LESSONS = [f'g8-1-1{c}' for c in 'abcd']


def nums(text):
    t = text or ''
    t = re.sub(r'(\d+)\\d?frac\{(\d+)\}\{(\d+)\}', r'\1 \2/\3', t)
    t = re.sub(r'\\d?frac\{(\d+)\}\{(\d+)\}', r' \1/\2 ', t)
    t = t.replace('½', ' 1/2 ')
    t = re.sub(r'\^\{?2\}?|²|\*\*2', ' ', t)
    t = re.sub(r'\\times|\\left|\\right|\\square|\\text\{[^}]*\}|[①②③④]', ' ', t)
    return frozenset(m for m in re.findall(r'\d+/\d+|\d+(?:\.\d+)?', t))


def primary(text):
    """題目主算式的數字集合：第一段 $…$（2 個數以上）；不然用整段文字。"""
    for m in re.findall(r'\$([^$]+)\$', text or ''):
        s = nums(m)
        if len(s) >= 2:
            return s
        break
    return nums(text)


def value(s):
    """答案字串（$1234$、2490.01、39999/4、$9999\\dfrac{3}{4}$）→ 有理數；不是單一個數就回傳 None。"""
    t = (s or '').strip().strip('$').replace('−', '-').replace(' 種', '').replace('$', '')
    m = re.fullmatch(r'(-?\d+)\\dfrac\{(\d+)\}\{(\d+)\}', t)
    if m:
        w, n, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return Rational(w) + Rational(n, d)
    if re.fullmatch(r'-?\d+(\.\d+)?|-?\d+/\d+', t):
        return nsimplify(t, rational=True)
    return None


def distinctive(v):
    return v is not None and (v.q != 1 or (abs(v) >= 100 and v % 100 != 0))


# 已公布的題目：(來源, 數字結構, 值)
published = []
inv = json.loads((ROOT / 'content/sources/g8-1-1-inventory.json').read_text(encoding='utf8'))
for it in inv['items']:
    for p in it['problems']:
        text = p['check'] if p['check'] != '0' else p['expr']
        published.append((f"課本 p.{it['printedPage']} {it['label']}：{p['expr']}", nums(text.replace('*', ' ')), value(p['answer'])))
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    for s in lesson['slides']:
        a = s.get('activity') or {}
        if a.get('items'):
            for it in a['items']:
                published.append((f'{l}:{s["id"]}「{it["prompt"][:30]}」', primary(it['prompt']), value(it['answer'])))
        elif a.get('prompt'):
            published.append((f'{l}:{s["id"]}「{a["prompt"][:30]}」', primary(a['prompt']), value(a.get('answer'))))
        texts = [sh['text'] for sh in (s.get('interactive') or {}).get('shapes', []) if sh.get('type') == 'text']
        if texts:
            published.append((f'{l}:{s["id"]} 視覺化第一行「{texts[0][:30]}」', primary(texts[0]), None))
    w = ROOT / 'content/warmups' / f'{l}.json'
    for s in json.loads(w.read_text(encoding='utf8'))['slides']:
        for o in (s.get('activity') or {}).get('options', []):
            published.append((f'{l}:暖身「{o}」', primary(o), None))
        a = s.get('activity') or {}
        published.append((f'{l}:暖身題目', primary(a.get('prompt', '')), value(a.get('answer'))))

bank = []
OPTS = {}  # 題目 ID → 正解選項的文字（第 1 次複審：等式寫在正解選項裡的題目，D3 也要比對；錯誤選項是不成立的式子，不會給出答案）
for l in LESSONS:
    q = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            bank.append((f'{l}-{s["id"]}-{k}', v['stem'], value(v['options'][v['answer']])))
            OPTS[f'{l}-{s["id"]}-{k}'] = v['options'][v['answer']]
raid = json.loads((ROOT / 'content/raids/g8-1-1d.json').read_text(encoding='utf8'))
ids = {i for i, _, _ in bank}
for kind, items in raid['pools'].items():
    for it in items:
        if it['id'] not in ids:
            # 分析題的答案是步驟，用題目的值（解析最後「正確的值是 …」）
            v = value(re.search(r'正確的值是 \$([^$]+)\$', it['explanation']).group(1)) if kind == 'analysis' else value(it['options'][it['answer']])
            bank.append((it['id'], it['stem'], v))
            OPTS[it['id']] = it['options'][it['answer']]

ALLOW = {
    # (題目 ID, 已公布的來源開頭) → 理由
}
bad = 0
for qid, stem, v in bank:
    sig = primary(stem)
    for where, ps, pv in published:
        same_sig = len(ps) >= 2 and ps == sig
        same_val = distinctive(v) and pv is not None and pv == v
        if (same_sig or same_val) and not any(qid == a and where.startswith(b) for a, b in ALLOW):
            bad += 1
            print(f'✗ D1 {qid}「{stem[:50]}」和已公布的 {where} ' + ('數字結構相同 ' + str(sorted(ps)) if same_sig else f'的值相同（{v}）'))
for (ia, sa, va), (ib, sb, vb) in combinations(bank, 2):
    na, nb = primary(sa), primary(sb)
    if len(na) >= 2 and na == nb:
        bad += 1
        print(f'✗ D2 {ia} 和 {ib} 的數字結構相同：{sorted(na)}')
    elif distinctive(va) and va == vb:
        bad += 1
        print(f'✗ D2 {ia} 和 {ib} 的值相同：{va}')


# D3（第 1 次審核新增）：同一個底數的平方。「計算 96²」和「判斷 96²＝100²−2×100×4＋4²」數字集合不同，卻互給答案；
# 魔王戰「71²」和 c-recall 示範的 71² 也是同一題。所以題幹裡出現的平方底數（不是整十的數，或小數）也要比對：
#   題庫的平方底數不可出現在已公布的題目（課本、課堂所有看得到的算式與示範）；題庫內不同題目也不可共用。
def targets(text):
    """題目「要算的那個平方」的底數：算式開頭（或＝左邊）就是單獨一個 n² 的（「計算 $96^2$」「$96^2=100^2-…$」「$(49.9)^2$ 和 …」）。
    公式展開裡的 b²、a²（例如 100²、4²、(0.2)²）不算。"""
    t = re.sub(r'\\left|\\right', '', text or '').replace('**2', '^2').replace('²', '^2')
    out = set()
    for m in re.finditer(r'(?:^|\$|[^\d.)+\-\\^=])\(?(\d+(?:\.\d+)?)\)?\^\{?2\}?(?=\$|=|\s|，|。|和|比|的|\Z)', t):
        seg_start = t.rfind('$', 0, m.start(1))
        before = t[seg_start + 1:m.start(1)].replace('(', '').strip() if seg_start >= 0 else ''
        if before == '':  # 這一段 $…$ 就從這個平方開始
            out.add(m.group(1))
    return out


assert targets(r'利用差的平方公式，計算 $96^2$') == {'96'}, '回歸：計算 96²'
assert targets(r'$96^2=100^2-2\times100\times4+4^2$') == {'96'}, '回歸：96² 的展開式（和上一題互給答案）'
assert targets(r'利用和的平方公式，$(49.9)^2$ 的值') == {'49.9'}, '回歸：小數'
assert not targets(r'$100^2+2\times100\times4+4^2$') and not targets(r'$a^2-2ab+(0.2)^2$'), '回歸：公式裡的項'
pub_texts = [(f"課本 p.{it['printedPage']} {it['label']}", p['expr'].replace('＝', '=').replace('＋', '+').replace('−', '-')) for it in inv['items'] for p in it['problems']]
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    for s in lesson['slides']:
        a = s.get('activity') or {}
        texts = [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])], *a.get('options', [])]
        texts += [sh['text'] for sh in (s.get('interactive') or {}).get('shapes', []) if sh.get('type') == 'text']
        pub_texts += [(f'{l}:{s["id"]}', t) for t in texts]
ROUND = lambda b: '.' not in b and int(b) % 10 == 0  # noqa: E731  整十整百的平方（100²、400²）是公式的 a²，大家都會用到
pub_bases = {}
for w, t in pub_texts:
    for b in targets(t):
        if not ROUND(b):
            pub_bases.setdefault(b, w)
assert '39' in pub_bases and '49' in pub_bases, '回歸：第 1 次複審，c-error 的 39²、d-recall 的 49² 要登記'
assert '71' in pub_bases, '回歸：c-recall 示範的 71² 要登記（魔王戰舊題 71² 要被抓到）'
def full(qid, stem):
    return stem + ' ' + OPTS.get(qid, '')


assert '39' in targets(r'$39^2=40^2-2\times40\times1+1^2$'), '回歸：第 1 次複審，魔王戰選項裡的 39²（c-error 公布的正解）'
for qid, stem, _ in bank:
    for b in targets(full(qid, stem)):
        if not ROUND(b) and b in pub_bases:
            bad += 1
            print(f'✗ D3 {qid} 要算的 {b}² 已經出現在 {pub_bases[b]}')
for (ia, sa, _), (ib, sb, _) in combinations(bank, 2):
    common = {b for b in targets(full(ia, sa)) & targets(full(ib, sb)) if not ROUND(b)}
    if common:
        bad += 1
        print(f'✗ D3 {ia} 和 {ib} 要算同一個平方 {sorted(common)}')
print(f"{'✓' if not bad else '✗'} 1-1 換皮重出檢查：已公布題目 {len(published)} 個、題庫 {len(bank)} 題，{bad} 筆（D1 數字結構與值、D2 題庫內、D3 要算的平方）")
sys.exit(1 if bad else 0)
