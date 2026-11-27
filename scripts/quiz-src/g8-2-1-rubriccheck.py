r"""2-1 短答／畫布題的評量規準檢查（只讀檔；仿 g8-4-2-rubriccheck.py 的 R1–R6）。

用法：python -X utf8 scripts/quiz-src/g8-2-1-rubriccheck.py

公開規準（criteria 的等級描述）作答前就送給學生；教師批改提醒（graderNotes）與參考解答（reference）會送進 AI 批改，所以兩者必須一致：
R1 批改提醒一律是「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；向度存在、分數是該向度的等級、括號裡的描述和公開規準逐字相同。
R2 同一份作答不能有兩個分數；每個向度的每一個等級都要有舉例（含滿分）。
R3 不能靠抄前頁已公布的內容得分：每一題都要有一段 0 分的「抄」舉例。
R4 只重述題幹已告知的事實給 0 分：每一題都要有一段 0 分的「重述」舉例。
R5 只用題幹或同頁提示原字組成的作答給 0 分：每一題都要有一段 0 分的「照抄」舉例；給分的舉例拿掉「…」引號內的字後，不能只剩空話
   （找錯向度的「圈出…」除外）。
R6 給分的作答舉例，寫出的每一個「A＝B」（兩邊都是數）都要成立；寫出的「x＝…」「a＝…」要等於參考解答裡的值（SymPy 驗證）。
另：錯誤分析的 find 向度必須是「只說有錯 0 分、指出第一個錯誤步驟 1 分、再說明錯因 2 分」；成功標準不含數字、算式。
附回歸案例（不合規的寫法必須被抓到）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g821tex', HERE / 'g8-2-1-tex.py')
X = importlib.util.module_from_spec(_s)
_s.loader.exec_module(X)
LESSONS = [f'g8-2-1{c}' for c in 'abcdef']
SEG = re.compile(r'^(\w+) (\d+) 分（(.+?)）：(.+)$')
FIND = {0: '只說有錯，或沒有指出錯誤的步驟', 1: '指出第一個錯誤的步驟', 2: '指出第一個錯誤的步驟，並說明錯誤的原因'}


def segments(notes):
    return [s.strip() for s in (notes or '').rstrip('。').split('；') if s.strip()]


def uni(t):
    t = t.replace('－', '-').replace('−', '-').replace('＋', '+').replace('＝', '=').replace('×', '*').replace('（', '(').replace('）', ')')
    t = t.replace('⁴', '^4').replace('³', '^3').replace('⁶', '^6')
    t = re.sub(r'「[^」]*」', ' ', t)  # 引號內是同學（錯誤）的原話，不檢查
    return re.sub(r'[\d.]+…', 'NA', t)


def claims(text):
    """作答舉例裡的「A＝B＝C」：回傳相鄰兩邊都能算成數的配對（含字母的一側略過，例如 x−2＝9）。"""
    out = []
    t = uni(text)
    for chain in re.findall(r'[0-9A-Za-z√().²^/*+\- =±]+=[0-9A-Za-z√().²^/*+\- =±]+', t):
        parts = [p.strip() for p in chain.split('=') if p.strip()]
        vals = []
        for p in parts:
            p2 = re.sub(r'(\d+) (\d+)/(\d+)', r'(\1+\2/\3)', p)  # 帶分數 6 1/4
            v = X.value(p2.replace(' ', ''))
            vals.append((p, v))
        for (p1, v1), (p2, v2) in zip(vals, vals[1:]):
            if v1 is not None and v2 is not None:
                out.append((p1, v1, p2, v2))
    return out


def check_rubric(where, rub, prompt):
    hits = []
    crit = {c['id']: c for c in rub['criteria']}
    for c in rub['criteria']:
        for lv in c['levels']:
            if re.search(r'[0-9x²√＝=±<>＜＞]', lv['description']):
                hits.append(f'{where}：成功標準含算式「{lv["description"]}」')
    if 'find' in crit:
        got = {lv['score']: lv['description'] for lv in crit['find']['levels']}
        if got != FIND:
            hits.append(f'{where}：find 向度不是規定的三級')
    seen = {}
    have = set()
    kinds = {'抄': False, '重述': False, '照抄': False}
    for seg in segments(rub.get('graderNotes')):
        m = SEG.match(seg)
        if not m:
            hits.append(f'{where}：R1 格式不對「{seg[:30]}」')
            continue
        cid, score, desc, ex = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        if cid not in crit:
            hits.append(f'{where}：R1 沒有向度 {cid}')
            continue
        lv = next((l_ for l_ in crit[cid]['levels'] if l_['score'] == score), None)
        if not lv or lv['description'] != desc:
            hits.append(f'{where}：R1 {cid} {score} 分的描述和公開規準不同')
        key = (cid, ex)
        if key in seen and seen[key] != score:
            hits.append(f'{where}：R2 同一份作答「{ex[:20]}」有兩個分數')
        seen[key] = score
        have.add((cid, score))
        if score == 0:
            if '照抄' in ex:
                kinds['照抄'] = True
            elif '抄' in ex:
                kinds['抄'] = True
            if '重述' in ex:
                kinds['重述'] = True
        else:
            rest = re.sub(r'「[^」]*」', '', ex)
            if not (cid == 'find' and ex.startswith('圈出')) and len(re.sub(r'[\s，。、只寫有並和]', '', rest)) < 2:
                hits.append(f'{where}：R5 給分的舉例拿掉引號後只剩空話「{ex}」')
            for p1, v1, p2, v2 in claims(ex):
                if isinstance(v1, tuple) or isinstance(v2, tuple):
                    a1 = set(v1) if isinstance(v1, tuple) else {v1}
                    a2 = set(v2) if isinstance(v2, tuple) else {v2}
                    ok = {X.R(0)} != a1 and all(any(X.same(u, w) for w in a2) for u in a1)
                else:
                    ok = X.same(v1, v2)
                if not ok:
                    hits.append(f'{where}：R6 給分的舉例寫錯「{p1}＝{p2}」（{ex}）')
    for cid, c in crit.items():
        for lv in c['levels']:
            if (cid, lv['score']) not in have:
                hits.append(f'{where}：R2 {cid} {lv["score"]} 分沒有舉例')
    if not kinds['抄']:
        hits.append(f'{where}：R3 沒有 0 分的「抄前頁／抄課本」舉例')
    if not kinds['重述']:
        hits.append(f'{where}：R4 沒有 0 分的「重述題幹」舉例')
    if not kinds['照抄']:
        hits.append(f'{where}：R5 沒有 0 分的「照抄題幹或提示」舉例')
    # 參考解答裡的等式也要成立
    for p1, v1, p2, v2 in claims(rub.get('reference', '')):
        if not isinstance(v1, tuple) and not isinstance(v2, tuple) and not X.same(v1, v2):
            hits.append(f'{where}：參考解答的「{p1}＝{p2}」不成立')
    return hits


NUM = re.compile(r'(?<![\d.])\d+(?:\.\d+)?(?![\d.])')


def own_work(where, rub, prompt, others):
    """R7（仿 4-1 的 R12，第 2 次複審起）：出場券「舉例」與「說明」向度的給分舉例（＞0 分；說明向度第 3 次複審起），要含學生自己算出的等式：
    「A＝B」裡至少有一個數不在題幹、也不在本堂任何其他頁（含公布後的解析、截圖登記的式子）出現過。照抄頁面上的例子最多 0 分。"""
    seen = set(NUM.findall(prompt))
    for t in others:
        seen |= set(NUM.findall(t))
    hits = []
    for seg in segments(rub.get('graderNotes')):
        m = SEG.match(seg)
        if not m or m.group(1) not in ('example', 'explain') or int(m.group(2)) == 0:
            continue
        # 舉例裡所有的數（含引號內學生的原話；≒、＜ 的式子也算）
        nums = set(NUM.findall(m.group(4)))
        if not (nums - seen):
            hits.append(f'{where}：R7 {m.group(1)} {m.group(2)} 分舉例「{m.group(4)[:40]}」沒有學生自己算出、本堂其他頁沒出現過的等式')
    return hits


def main():
    _l = importlib.util.spec_from_file_location('g821leak', ROOT / 'scripts/lessons-src/g8-2-1-leakcheck.py')
    LK = importlib.util.module_from_spec(_l)
    _l.loader.exec_module(LK)
    hits, n = [], 0
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = json.loads((ROOT / f'content/warmups/{lid}.json').read_text(encoding='utf8'))['slides']
        for s in les['slides']:
            a = s.get('activity') or {}
            if a.get('rubric'):
                n += 1
                hits += check_rubric(f'{lid} {s["id"]}', a['rubric'], a.get('prompt', ''))
                if s.get('phase') in ('出場券', '自我解釋'):
                    others = [LK.revealed(o) for o in w + les['slides'] if o['id'] != s['id']]
                    others.append(chr(10).join([les.get('title', ''), les.get('description', ''), *les.get('objectives', [])]))
                    hits += own_work(f'{lid} {s["id"]}', a['rubric'], a.get('prompt', ''), others)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 評量規準 R1–R7：{n} 題，{len(hits)} 筆問題")
    return hits


def selftest():
    crit = [{'id': 'find', 'label': '', 'points': 2, 'levels': [{'score': k, 'description': v} for k, v in FIND.items()]}]
    bad = {'criteria': crit, 'reference': '',
           'graderNotes': 'find 0 分（只說有錯，或沒有指出錯誤的步驟）：只寫「錯了」；find 1 分（指出第一個錯誤的步驟）：圈出第②步；find 2 分（指出第一個錯誤的步驟，並說明錯誤的原因）：說明 √16＝8'}
    h = check_rubric('selftest', bad, '')
    assert any('R6' in x for x in h), h
    assert any('R3' in x for x in h) and any('R4' in x for x in h), h
    # R7 回歸：出場券舉例照抄本堂頁面上的 √196＝14 不能得分；自己選的 √1600＝40 可以
    rub = {'graderNotes': 'example 1 分（舉出正確的例子，但沒有驗證）：舉 √196＝14，沒有驗證；example 2 分（x）：舉 √(40²)＝√1600＝40'}
    h = own_work('selftest', rub, '', [r'b-perfect-practice：$\sqrt{196}=14$'])
    assert len(h) == 1 and 'example 1 分' in h[0], h
    # R7 回歸（第 3 次複審 #5）：說明向度照抄頁面上的說法（沒有自己的數）也不能得分
    rub = {'graderNotes': 'explain 2 分（x）：說明 √a 是面積 a 的正方形邊長，邊長的平方就是面積，所以 (√a)²＝a'}
    assert own_work('selftest', rub, '', ['a-def：面積 a 的正方形邊長記為 √a']), '說明向度照抄頁面沒抓到'
    assert claims('算 (5/2)²＝25/4＝6 1/4') and all(X.same(a, b) for _, a, _, b in claims('算 (5/2)²＝25/4＝6 1/4'))


if __name__ == '__main__':
    selftest()
    sys.exit(1 if main() else 0)
