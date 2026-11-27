r"""九上 1-1 連比例：回家作業手寫題庫（g9-1-1a～c），每個題位 5 題。

用法：python -X utf8 scripts/homework-src/g9-1-1.py
輸出：content/homework/g9-1-1a.json … g9-1-1c.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g9-1-1a..c.json）一一對應：同 id、同 topic。
每個題位的 5 題＝課後檢核的 3 組數（改成手寫：拿掉選項，改成「求…」「判斷…並說明」）＋另加的 2 組數；
產生函式和課後檢核共用（scripts/quiz-src/g9-1-1a..c.py 的 MAKERS），題目、答案、詳解都由同一組數字算出（SymPy 有理數運算）。
課本自我評量 p.18–19 的第 2、3(1)、3(2)、4、6 題放進對應題位（題幹註明出處）；第 5 題改成同型題（註明原題）；挑錯題（2x＝3y＝4z）的答案 6:4:3 正好是第 3(2) 題的連比，同卷會互給答案，所以不放（同型題在 b-error 頁與 q3）。
範圍累積：1-1(1) 只用先備與這一堂，依此類推。重疊兩段、三角形內角的題目附 SVG 圖（照題目的數字畫）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))


def load(name):
    s = importlib.util.spec_from_file_location(name.replace('-', '_'), QS / f'{name}.py')
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


MODS = {'g9-1-1a': load('g9-1-1a'), 'g9-1-1b': load('g9-1-1b'), 'g9-1-1c': load('g9-1-1c')}
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
TEXTBOOK = '九上教用課本 01_115國中數學3上課本_1-1 連比例(教).pdf'
CUR = {
    'n-IV-4': ('performance', '理解比、比例式、正比、反比和連比的意義和推理，並能運用到日常生活的情境解決問題。'),
    'N-9-1': ('content', '連比例：連比的記錄；連比推理；連比例式；及其基本運算與相關應用問題；涉及複雜數值時使用計算機協助計算。'),
}
PERF, CONT = ['n-IV-4'], ['N-9-1']
# 題位 → 這一課 objectives 的第幾條
OBJ = {
    'g9-1-1a': {'q1': 0, 'q2': 1, 'q3': 1, 'q4': 1, 'q5': 1, 'q6': 2, 'q7': 2, 'q8': 2, 'q9': 2, 'q10': 2},
    'g9-1-1b': {'q1': 0, 'q2': 0, 'q3': 0, 'q4': 1, 'q5': 2, 'q6': 2, 'q7': 1, 'q8': 1, 'q9': 2, 'q10': 2},
    'g9-1-1c': {'q1': 0, 'q2': 0, 'q3': 0, 'q4': 1, 'q5': 1, 'q6': 1, 'q7': 1, 'q8': 2, 'q9': 1, 'q10': 1},
}
META = {
    'g9-1-1a': dict(title='1-1(1) 連比與由兩個比求連比',
                    source=f'九上課本 1-1 p.5–10（PDF 第 2–7 頁：比例式、連比、運算性質、例 1、例 2 與隨堂）；{TEXTBOOK} 頁邊「學習內容 N-9-1」標於 p.9 例 1、p.10 例 2；學習表現依數學領綱 N-9-1 的對應學習表現（教用課本沒有標，待老師核對）。題目自編，答案已用 SymPy 核算',
                    acts={'a-recall': ['q3', 'q4'], 'a-predict': ['q5'], 'a-milk': ['q2'], 'a-props': ['q2'], 'a-juice': ['q1'], 'a-props-practice': ['q2'],
                          'a-ex1': ['q6'], 'a-ex1-practice': ['q6'], 'a-align': ['q8'], 'a-ex2': ['q8'], 'a-ex2-faded': ['q8'], 'a-ex2-practice': ['q7'],
                          'a-error': ['q7'], 'a-exit': ['q6', 'q8']},
                    items={'a-recall': [[], ['q3'], ['q4']]}),
    'g9-1-1b': dict(title='1-1(2) 由兩數關係求連比、連比例式',
                    source=f'九上課本 1-1 p.11–13（PDF 第 8–10 頁：例 3、連比例式、數學好好玩、例 4、動動腦與隨堂）、p.18–19 自我評量第 2、3 題與挑錯題；{TEXTBOOK} 頁邊「學習內容 N-9-1」標於 p.11 例 3、p.13 例 4；學習表現依數學領綱（待老師核對）。題目自編，答案已用 SymPy 核算',
                    acts={'b-recall': ['q1'], 'b-predict': ['q1'], 'b-bars': ['q1'], 'b-ex3': ['q2'], 'b-ex3-faded': ['q2'], 'b-ex3-practice': ['q2'],
                          'b-def': ['q5', 'q10'], 'b-game': ['q4'], 'b-ex4': ['q6'], 'b-ex4-practice': ['q5'], 'b-think': ['q8'], 'b-error': ['q3'], 'b-exit': ['q1']},
                    items={'b-recall': [['q1'], [], []], 'b-def': [['q5'], ['q5'], ['q10']]}),
    'g9-1-1c': dict(title='1-1(3) 連比例式的運算與應用',
                    source=f'九上課本 1-1 p.14–19（PDF 第 11–16 頁：例 5、例 6、例 7 與隨堂、自我檢核、自我評量第 4～6 題）；{TEXTBOOK} 頁邊「學習內容 N-9-1」標於 p.14 例 5、p.15 例 6、p.16 例 7；學習表現依數學領綱（待老師核對）。題目自編，答案已用 SymPy 核算',
                    acts={'c-predict': ['q2'], 'c-ex5': ['q1'], 'c-ex5-faded': ['q2'], 'c-ex5-practice': ['q1'], 'c-ex5-practice2': ['q2'], 'c-share': ['q4'],
                          'c-ex6': ['q4'], 'c-ex6-practice': ['q10'], 'c-ex7': ['q8'], 'c-ex7-practice': ['q8'], 'c-error': ['q8'], 'c-exit': ['q4']},
                    items={}),
}
RAID_SKIP = []


def variants(lid):
    m = MODS[lid]
    q, extra = m.build(0), m.build(1)
    out = {}
    for sid in q:
        vs = []
        for it in q[sid] + extra[sid]:
            h = it['hw']
            assert not DIAG.search(h['stem']), f'{lid} {sid} 像選擇題：{h["stem"]}'
            v = dict(stem=h['stem'], answer=h['answer'], solution=h['solution'], space=h['space'])
            if h.get('figure') or it.get('figure'):
                v['figure'] = h.get('figure') or it.get('figure')
            vs.append(v)
        out[sid] = vs
    return out


def raid_links():
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    used = {}
    for q in (x for pool in raid['pools'].values() for x in pool):
        lid, sid = re.match(r'^(g9-1-1[abc])-(q\d+)-\d+$', q['id']).groups()
        topic = q['topic']
        tgt = f'{lid}:{sid}'
        assert used.get(topic, tgt) == tgt, f'魔王戰 topic「{topic}」對到兩個題位'
        used[topic] = tgt
    return dict(raidTopics=used, raidSkip=RAID_SKIP)


def build():
    total = 0
    for lid, meta in META.items():
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        vs = variants(lid)
        assert list(vs) == list(topics), f'{lid}：題位和課後檢核不一致'
        slots = []
        for sid, items in vs.items():
            assert len(items) >= 5, f'{lid} {sid} 只有 {len(items)} 題'
            stems = [v['stem'] for v in items]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            total += len(items)
            slots.append(dict(id=sid, topic=topics[sid], objective=OBJ[lid][sid], performance=PERF, content=CONT, variants=items))
        links = dict(activities=meta['acts'], **({'items': meta['items']} if meta['items'] else {}))
        if lid == 'g9-1-1c' and (ROOT / 'content/raids/g9-1-1c.json').exists():
            links.update(raid_links())
        out = dict(lessonId=lid, section='9-1-1', title=meta['title'], source=meta['source'],
                   curriculum=dict(performance=[dict(code=c, text=CUR[c][1]) for c in PERF], content=[dict(code=c, text=CUR[c][1]) for c in CONT]),
                   slots=slots, links=links)
        (ROOT / 'content/homework' / f'{lid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s["variants"]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致（答案與詳解由產生函式以 SymPy 有理數算出）')


if __name__ == '__main__':
    build()
