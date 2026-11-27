"""1-2 開放式題目檢查（只讀檔）：「寫出／舉出一個多項式」這類題，題幹條件要足以唯一決定答案，否則必須改成規準評分。

用法：python -X utf8 scripts/quiz-src/g8-1-2-opencheck.py
O1 回家作業（AI 對標準答案批改）與課後檢核、魔王戰：題幹要學生「寫出／舉出」一個多項式時，
   必須寫明次數（「二次多項式」），而且從最高次到常數項每一項的係數都有給（係數個數＝次數＋1），答案才唯一；
   「寫出一個」「舉一個」「自己舉」這類開放題不能出現在有標準答案的題庫裡。
O2 課堂頁面：數值題（numeric）與有正解的單選不能是開放題；開放題（舉例、自己寫一個）只能是 short／canvas，而且一定要有評量規準。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OPEN = re.compile(r'寫出一個|舉一個|舉出|自己舉|自己寫一個|任意寫')
BUILD = re.compile(r'寫出[^。]*的 \$x\$ 的(二次|一次|三次)?多項式|寫出符合下列條件的')
DEG = {'一次': 1, '二次': 2, '三次': 3}
bad = 0
n_build = n_open = 0


def fail(m):
    global bad
    bad += 1
    print('✗', m)


def check_stem(where, stem):
    global n_build
    if OPEN.search(stem):
        fail(f'O1 {where} 是開放題，卻放在有標準答案的題庫：{stem[:50]}')
        return
    if BUILD.search(stem):
        n_build += 1
        m = re.search(r'\$x\$ 的(一次|二次|三次)多項式', stem)
        if not m:
            fail(f'O1 {where} 要寫出多項式，卻沒有寫明次數，答案不唯一：{stem[:60]}')
            return
        given = len(re.findall(r'(?:二次項|一次項|三次項)係數是 \$-?\d+\$|常數項是 \$-?\d+\$', stem))
        if given != DEG[m.group(1)] + 1:
            fail(f'O1 {where} 只給了 {given} 個係數，{m.group(1)}多項式需要 {DEG[m.group(1)] + 1} 個：{stem[:60]}')


for l in 'abcd':
    hw = json.loads((ROOT / 'content/homework' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            check_stem(f'作業 g8-1-2{l}:{s["id"]}#{k}', v['stem'])
    q = json.loads((ROOT / 'content/quizzes' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            check_stem(f'課後檢核 g8-1-2{l}-{s["id"]}-{k}', v['stem'])
    for sl in json.loads((ROOT / 'content/lessons' / f'g8-1-2{l}.json').read_text(encoding='utf8'))['slides']:
        a = sl.get('activity') or {}
        text = ' '.join([a.get('prompt', ''), *[it.get('prompt', '') for it in a.get('items', [])]])
        if OPEN.search(text):
            n_open += 1
            if a.get('type') not in ('short', 'canvas') or not (a.get('rubric') or {}).get('criteria'):
                fail(f'O2 g8-1-2{l}:{sl["id"]} 是開放題，必須是 short／canvas 並附評量規準')
raid = json.loads((ROOT / 'content/raids/g8-1-2d.json').read_text(encoding='utf8'))
for kind, lst in raid['pools'].items():
    for it in lst:
        check_stem(f'魔王戰 {it["id"]}', it['stem'])
# 回歸：漏了次數的舊寫法要抓到
_b = bad
import io, contextlib  # noqa: E401,E402
with contextlib.redirect_stdout(io.StringIO()):
    check_stem('回歸', '寫出二次項係數是 $3$、一次項係數是 $0$、常數項是 $-4$ 的 $x$ 的多項式（用課本習慣的寫法）。')
    check_stem('回歸', '寫出一個化簡前後次數不一樣的多項式。')
assert bad == _b + 2, '回歸：開放題檢查沒有抓到'
bad = _b
print(f"{'✓' if not bad else '✗'} 1-2 開放式題目檢查：「寫出多項式」題 {n_build} 題條件足以唯一決定答案；課堂開放題 {n_open} 題都是規準評分；{bad} 筆問題")
sys.exit(1 if bad else 0)
