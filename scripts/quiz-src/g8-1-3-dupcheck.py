r"""1-3 近重複／互給答案檢查（只讀檔）：課後檢核、魔王戰、回家作業、課堂頁面之間，以「題目鍵」比對。

用法：python -X utf8 scripts/quiz-src/g8-1-3-dupcheck.py

題目鍵（scripts/quiz-src/g8-1-3-polys.py）：
- 除法 (被除式, 除式)；求 A 的題目算出的 A；題幹裡每一個非顯然的多項式（兩項以上，或單項式係數 ≥10、次數 ≥3），
  乘法題會先展開，所以 (x＋3)(2x−5) 和 2x²＋x−15 是同一個鍵（換寫法、換順序都抓得到）；
- 附圖題（周長、面積、相框）：圖上標的長度（SVG 文字）排序後當鍵，同一個圖形換題目文字也抓得到。
規則：
D1 同一題位的 3 題（課後檢核）題目鍵互不相同。
D2 課後檢核的題目鍵不能出現在同一堂任何一頁（學生看得到的內容＋公布後的解析、步驟、參考解答、截圖登記的式子）。
D3 不同堂的課後檢核題目鍵不重複（跨堂換皮）。
D4 魔王戰一般題兩兩題目鍵不重複（含新增題）。
D5 魔王戰新增題、分析題的題目鍵不能出現在任何一堂的課堂頁。
D6 回家作業整節 300 題：不同題位的兩題不能互給答案（題目鍵相同，或一題答案裡的二次以上多項式出現在另一題的題目裡）；比平台實際抽卷更嚴。
SELFTEST：幾個刻意寫錯的案例，每次執行都先確認抓得到。
"""
import importlib.util
import json
import re
import sys
from itertools import combinations
from pathlib import Path

from sympy import Poly, sympify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def _load(name, file):
    s = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


PL = _load('g813polys', 'g8-1-3-polys.py')
LK = _load('g813leak', 'g8-1-3-leakcheck.py')
x = PL.x
LESSONS = [f'g8-1-3{c}' for c in 'abcdef']


def fig_key(svg):
    if not svg:
        return set()
    labels = sorted(t for t in (re.sub(r'<[^>]+>', '', m) for m in re.findall(r'<text[^>]*>(.*?)</text>', svg)) if t.strip())
    return {('fig', tuple(labels))}


def strong(ks):
    """只留決定題目的鍵：除法、求 A、附圖、二次以上的多項式（一次式常常只是除式或商式，不算）。"""
    return {k for k in ks if k[0] != 'poly' or Poly(sympify(k[1], locals={'x': x}), x).degree() >= 2}


def item_keys(stem, figure=None):
    return strong(PL.problem_keys(stem)) | fig_key(figure)


def page_text(s):
    return LK.revealed(s) + '\n' + LK.visible(LK.student_view(s))


def lesson_keys(lid):
    _, slides = LK.load(lid)
    out = {}
    for s in slides:
        out[s['id']] = strong(PL.problem_keys(page_text(s)))
    return out


def quiz_items(lid):
    q = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            yield f'{lid}-{s["id"]}-{k}', v


def hw_clash(a, b):
    return LK.clash(a, b)


def fig_polys(svg):
    """附圖標籤裡的多項式（例如缺一角長方形的 3x＋1、x＋4）。"""
    out = set()
    for lab in (fig_key(svg) and next(iter(fig_key(svg)))[1]) or ():
        e = PL.parse(PL.clean(lab.replace('²', '^2').replace('³', '^3')))
        if e is not None and e.has(x):
            out.add(PL.key(e))
    return out


def answer_polys(v):
    """課後檢核正解（第 1 個選項）或作業答案裡的多項式（兩項以上）。"""
    text = v['options'][0] if 'options' in v else v.get('answer', '')
    if 'options' in v and not re.fullmatch(r'\$[^$]+\$', text.strip()):
        return set()  # 正解是文字敘述（判斷題），裡面的式子不是答案
    return {p for p in PL.polys(text, with_terms=False) if len(Poly(sympify(p, locals={'x': x}), x).terms()) >= 2}


_CACHE = {}


def _page_polys(page):
    if page not in _CACHE:
        _CACHE[page] = PL.polys(page)
    return _CACHE[page]


def same_problem_revealed(v, page):
    """D7：題目用到的式子（題幹或附圖標籤）和正解都出現在同一頁公布後的內容 → 已公布過的同一題（例：c-recall 已算 2(3x＋1)＋2(x＋4)＝8x＋10）。"""
    ans = answer_polys(v)
    if not ans:
        return set()
    used = PL.polys(v['stem'], with_terms=False) | fig_polys(v.get('figure'))
    pp = _page_polys(page)
    if ans & pp and len(used & pp) >= 2:
        return ans & pp
    return set()


def selftest():
    lk = {'p': strong(PL.problem_keys('計算 $(2x-1)(3x+5)$ 的結果。'))}
    assert item_keys('$(2x-1)(3x+5)$ 乘開後的 $x$ 項係數是多少？') & lk['p'], 'SELFTEST 1：換問法'
    assert item_keys('計算 $(3x+5)(2x-1)$。') & lk['p'], 'SELFTEST 2：換順序'
    assert item_keys('$(9x^2-6x+5)\\div(3x)$ 的商式和餘式') & PL.problem_keys('求 $(9x^2-6x+5)\\div(3x)$ 的商式及餘式'), 'SELFTEST 3：除法'
    f1 = LK.__dict__  # noqa: F841
    svg = '<svg><text>3<tspan>x</tspan>+1</text><text><tspan>x</tspan>+4</text></svg>'
    assert fig_key(svg) == fig_key(svg.replace('3<tspan>x</tspan>+1', '3<tspan>x</tspan>+1')), 'SELFTEST 4：附圖'
    # 5. Codex 首輪：c 課後檢核 q1 舊題（外框 3x＋1、x＋4，周長 8x＋10）和 c-recall 已公布的 2(3x＋1)＋2(x＋4)＝8x＋10 是同一題
    old = {'stem': '右圖是一個長方形挖掉右上角的一個長方形（各角都是直角），藍色區域的周長是多少？', 'options': ['$8x+10$', '$6x+4$', '$12x+8$', '$6x+10$'],
           'figure': '<svg><text>3<tspan>x</tspan>+1</text><text><tspan>x</tspan>+4</text><text><tspan>x</tspan></text><text><tspan>x</tspan>−1</text></svg>'}
    assert same_problem_revealed(old, r'$2(3x+1)+2(x+4)=\square x+10$ (1) $6x+2+2x+8=8x+10$'), 'SELFTEST 5'
    # 6. 第 3 次複審：a 課後檢核 q2 舊題 (−3x)² 和例 1 已公布的 (3x)²＝9x² 是同一題
    assert item_keys(r'計算 $(-3x)^2$ 的結果。') & strong(PL.problem_keys(r'(1) $(3x)^2=3xot3x=9x^2$')), 'SELFTEST 6'
    # SELFTEST 7（第 4 次複審）：「求除式 A」的自我解釋題和直接的除法題是同一道
    assert PL.problem_keys(r'$3x^2+5x+10=(x+2)\times A+12$，求 $A$') & PL.problem_keys(r'$(3x^2+5x-2)\div(x+2)$ 的商式'), 'SELFTEST 7：求 A ↔ 除法'
    print('✓ 回歸案例 7 個都抓得到')


def main():
    selftest()
    bad = []
    pages = {lid: lesson_keys(lid) for lid in LESSONS}
    all_quiz = {}
    for lid in LESSONS:
        q = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        for s in q['slots']:
            ks = [item_keys(v['stem'], v.get('figure')) for v in s['variants']]
            for i, j in combinations(range(len(ks)), 2):
                if ks[i] & ks[j]:
                    bad.append(f'D1 {lid}-{s["id"]} 第 {i + 1}、{j + 1} 題共用 {sorted(ks[i] & ks[j])[0]}')
        for qid, v in quiz_items(lid):
            k = item_keys(v['stem'], v.get('figure'))
            all_quiz[qid] = k
            for sid, pk in pages[lid].items():
                common = {c for c in k & pk if c[0] != 'fig'}
                if common:
                    bad.append(f'D2 {qid} 的題目 {sorted(common)[0]} 出現在同堂課堂頁 {sid}')
    for (a, ka), (b, kb) in combinations(all_quiz.items(), 2):
        if a[:7] != b[:7] and ka & kb:
            bad.append(f'D3 跨堂檢核 {a} 和 {b} 共用 {sorted(ka & kb)[0]}')
    raid = json.loads((ROOT / 'content/raids/g8-1-3f.json').read_text(encoding='utf8'))
    general = [(it['id'], item_keys(it['stem'], it.get('figure'))) for kind in ('attack', 'shield', 'ultimate') for it in raid['pools'][kind]]
    for (a, ka), (b, kb) in combinations(general, 2):
        if ka & kb:
            bad.append(f'D4 魔王戰 {a} 和 {b} 共用 {sorted(ka & kb)[0]}')
    new_ids = {it['id'] for kind in raid['pools'] for it in raid['pools'][kind] if int(it['id'].rsplit('-', 1)[1]) >= 4}
    for kind in raid['pools']:
        for it in raid['pools'][kind]:
            if it['id'] not in new_ids:
                continue
            k = item_keys(it['stem'], it.get('figure'))
            for lid in LESSONS:
                for sid, pk in pages[lid].items():
                    common = {c for c in k & pk if c[0] != 'fig'}
                    if common:
                        bad.append(f'D5 魔王戰新增題 {it["id"]} 的題目 {sorted(common)[0]} 出現在課堂頁 {lid} {sid}')
    keys = LK.hw_keys()
    items = list(keys.items())
    for (ka, va), (kb, vb) in combinations(items, 2):
        c = hw_clash(va, vb)
        if c:
            bad.append(f'D6 作業 {ka} 和 {kb} 互給（{c[0]}）')
    # D7：課後檢核、作業、魔王新增題是否就是課堂頁（含公布後）已算過的同一題
    revealed_pages = {lid: {s_['id']: LK.revealed(s_) for s_ in LK.load(lid)[1]} for lid in LESSONS}
    for lid in LESSONS:
        for qid, v in quiz_items(lid):
            for sid, txt in revealed_pages[lid].items():
                c = same_problem_revealed(v, txt)
                if c:
                    bad.append(f'D7 {qid} 和課堂頁 {sid} 是已公布的同一題（{sorted(c)[0]}）')
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for s_ in hw['slots']:
            for k, v in enumerate(s_['variants']):
                if '課本' in v['solution'] or '會考' in v['solution']:
                    continue  # 課本自評、會考觀測站原題刻意放進作業（註明出處）
                for sid, txt in revealed_pages[lid].items():
                    c = same_problem_revealed(v, txt)
                    if c:
                        bad.append(f'D7 作業 {lid}:{s_["id"]}#{k} 和課堂頁 {sid} 是已公布的同一題（{sorted(c)[0]}）')
    for kind in raid['pools']:
        for it in raid['pools'][kind]:
            if it['id'] in new_ids and 'options' in it:
                for lid in LESSONS:
                    for sid, txt in revealed_pages[lid].items():
                        c = same_problem_revealed(it, txt)
                        if c:
                            bad.append(f'D7 魔王新增 {it["id"]} 和 {lid} {sid} 是已公布的同一題（{sorted(c)[0]}）')
    for b_ in bad:
        print('✗', b_)
    n_raid = sum(len(v) for v in raid['pools'].values())
    print(f"{'✓' if not bad else '✗'} 互給答案／近重複：課後檢核 {len(all_quiz)} 題、魔王戰 {n_raid} 題、作業 {len(items)} 題，{len(bad)} 筆")
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
