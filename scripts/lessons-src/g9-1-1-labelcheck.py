r"""九上 1-1：文字標示自查（內項／外項、外項乘積＝內項乘積、由等式寫比、化成公倍數、同乘／同除）。

用法：python -X utf8 scripts/lessons-src/g9-1-1-labelcheck.py
從算式自動判斷，再和文字標示比對（課程每一頁的文字、步驟說明、解析、規準參考解答、教師備註，以及課後檢核、魔王戰、作業的解析／詳解）：
- K1「外項 P、Q；內項 R、S」：同一頁的比例式 a:b＝c:d，外項必須是 {a, d}、內項是 {b, c}。
- K2「外項乘積＝內項乘積：L＝R」：同一頁（或同一段解析）裡要有一個比例式 a:b＝c:d，使 {L, R}＝{a·d, b·c}。
- K3「由 px＝qy 得 u:v＝a:b」：u:v 要等於由等式算出的比。
- K4「對應 m 和 n，化成公倍數 L」：L 要是 m、n 的公倍數。
- K5「同（是）乘以 k／除以 k」緊接「A＝B」的連比，或逐步解題中上一行 A、這一行「同除以 k」、下一行「＝B」：B 要等於 A 的每一項乘（除）以 k。
- K6 濃淡、味道這類沒有算式可核對的結論不寫（複審：果汁題濃淡方向說反）。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import Rational, expand, nsimplify, simplify, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location('g911leak', ROOT / 'scripts/quiz-src/g9-1-1-leakcheck.py')
LK = importlib.util.module_from_spec(_s)
_s.loader.exec_module(LK)
clean = LK.clean
x, y, z, r = symbols('x y z r')
NAMES = {'x': x, 'y': y, 'z': z, 'r': r}
hits, counts = [], {'K1': 0, 'K2': 0, 'K3': 0, 'K4': 0, 'K5': 0, 'K6': 0}
TERM = r'[0-9xyz.\/()]+'


def E(s):
    s = s.replace('×', '*').replace('\\times', '*')
    s = re.sub(r'(\d)([xyz(])', r'\1*\2', s)
    return sympify(s, locals=NAMES, rational=True)


def proportions(text):
    """a:b＝c:d（每一項是數或一個字母）。"""
    out = []
    for m in re.finditer(r'(?<![:\w])(' + TERM + r')\s*:\s*(' + TERM + r')\s*=\s*(' + TERM + r')\s*:\s*(' + TERM + r')(?![:\w])', clean(text)):
        try:
            out.append(tuple(E(g) for g in m.groups()))
        except Exception:  # noqa: BLE001
            pass
    return out


def check_block(where, texts):
    """texts：同一頁（或同一題）的所有文字。"""
    allt = '\n'.join(t for t in texts if t)
    props = proportions(allt)
    c = clean(allt)
    # K1
    for m in re.finditer(r'外項(?:是)?\s*(' + TERM + r')\s*[、,]\s*(' + TERM + r')\s*[；;，,]\s*內項(?:是)?\s*(' + TERM + r')\s*[、,]\s*(' + TERM + r')', c):
        counts['K1'] += 1
        o, i_ = {E(m.group(1)), E(m.group(2))}, {E(m.group(3)), E(m.group(4))}
        if not any(o == {a, d} and i_ == {b, cc} for a, b, cc, d in props):
            hits.append(f'K1 {where}：「{m.group(0)}」和比例式 {props} 對不上')
    # K2
    for m in re.finditer(r'外項乘積\s*=\s*內項乘積\s*[:：]?\s*(' + r'[0-9xyz×*.\/()]+' + r')\s*=\s*([0-9xyz×*.\/()]+)', c):
        counts['K2'] += 1
        L, R = E(m.group(1)), E(m.group(2))
        if not any({expand(L), expand(R)} == {expand(a * d), expand(b * cc)} for a, b, cc, d in props):
            hits.append(f'K2 {where}：「{m.group(0)}」不是同一頁任何比例式的外項乘積＝內項乘積（{props}）')
    # K3
    for m in re.finditer(r'由\s*(\d*)([xyz])\s*=\s*(\d*)([xyz])\s*[，,]?\s*得\s*([xyz])\s*:\s*([xyz])\s*=\s*(\d+)\s*:\s*(\d+)', c):
        counts['K3'] += 1
        p, u, q, v = int(m.group(1) or 1), m.group(2), int(m.group(3) or 1), m.group(4)
        u2, v2, a, b = m.group(5), m.group(6), int(m.group(7)), int(m.group(8))
        want = {u: q, v: p}  # p u＝q v → u:v＝q:p
        if {u2, v2} != {u, v} or Rational(a, b) != Rational(want[u2], want[v2]):
            hits.append(f'K3 {where}：「{m.group(0)}」寫錯（應為 {u}:{v}＝{q}:{p}）')
    # K4
    for m in re.finditer(r'對應\s*(\d+)\s*和\s*(\d+)[^。；]{0,12}?公倍數\s*(\d+)', c):
        counts['K4'] += 1
        mm, nn, L = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if L % mm or L % nn:
            hits.append(f'K4 {where}：「{m.group(0)}」{L} 不是 {mm}、{nn} 的公倍數')
    # K5
    for m in re.finditer(r'同(乘|除)以\s*(\d+)[^=。\n]{0,4}?[:：]?\s*((?:' + TERM + r'\s*:\s*){2}' + TERM + r')\s*=\s*((?:' + TERM + r'\s*:\s*){2}' + TERM + r')', c):
        counts['K5'] += 1
        k = int(m.group(2))
        A = [E(t) for t in m.group(3).split(':')]
        B = [E(t) for t in m.group(4).split(':')]
        want = [a_ * k if m.group(1) == '乘' else a_ / k for a_ in A]
        if any(simplify(b_ - w) != 0 for b_, w in zip(B, want)):
            hits.append(f'K5 {where}：「{m.group(0)}」不是每一項{m.group(1)}以 {k}')
    # K5（逐步解題）：一行寫「同乘／同除以 k」，上一行的連比 A（等號左邊）與下一行「＝B」要相符
    lines = [clean(t) for t in texts]
    trip = r'((?:' + TERM + r'\s*:\s*){2}' + TERM + r')'
    for i in range(1, len(lines) - 1):
        m = re.search(r'同(乘|除)以\s*(\d+)', lines[i])
        ma = re.search(trip, lines[i - 1])
        mb = re.match(r'\s*=\s*' + trip, lines[i + 1])
        if m and ma and mb:
            counts['K5'] += 1
            k = int(m.group(2))
            A = [E(t) for t in ma.group(1).split(':')]
            B = [E(t) for t in mb.group(1).split(':')]
            want = [a_ * k if m.group(1) == '乘' else a_ / k for a_ in A]
            if any(simplify(b_ - w) != 0 for b_, w in zip(B, want)):
                hits.append(f'K5 {where}：「{lines[i - 1]}／{lines[i]}／{lines[i + 1]}」不是每一項{m.group(1)}以 {k}')
    # K6 濃淡、多少這類「比以外的結論」沒有算式可核對，一律不寫（複審：果汁題把濃淡方向說反）
    for t in texts:
        for m in re.finditer(r'變淡|變濃|比較淡|比較濃|味道', t or ''):
            counts['K6'] += 1
            hits.append(f'K6 {where}：出現無法由比核對的結論「{m.group(0)}」')


def slide_texts(s):
    a = s.get('activity') or {}
    t = [s.get('title', ''), s.get('body', ''), s.get('notes', ''), *s.get('bullets', []), a.get('prompt', ''), a.get('explanation', ''),
         *a.get('options', []), *[it.get('prompt', '') for it in a.get('items', [])], ((a.get('rubric') or {}).get('reference', ''))]
    it = s.get('interactive') or {}
    t += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    return t


def selftest():
    hits_before = len(hits)
    check_block('自測', [r'示範：$2:5=x:15$', '外項 2、x；內項 5、15'])  # Codex 首輪：內外項標錯
    check_block('自測', [r'示範：$2:5=x:15$', r'外項乘積＝內項乘積：$5x=2\times15$', '外項 2、15；內項 5、x'])
    check_block('自測', [r'由 $2x=3y$，得 $x:y=2:3$'])
    check_block('自測', [r'示範：$14:21:35=\square:	riangle:5$', r'$35	o5$：三項同除以 $5$', r'$=2:3:5$'])  # 同除以 5 寫錯
    check_block('自測', ['比變了（味道也變淡了）'])
    assert len(hits) - hits_before == 5, hits[hits_before:]
    del hits[hits_before:]


def main():
    selftest()
    for k in counts:
        counts[k] = 0
    for lid in ('g9-1-1a', 'g9-1-1b', 'g9-1-1c'):
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = ROOT / f'content/warmups/{lid}.json'
        for s in (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']:
            check_block(f'{lid} {s["id"]}', slide_texts(s))
        quiz = json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8'))
        for sl in quiz['slots']:
            for k, v in enumerate(sl['variants'], 1):
                check_block(f'{lid} 課後檢核 {sl["id"]}-{k}', [v['stem'], v['explanation']])
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for sl in hw['slots']:
            for k, v in enumerate(sl['variants'], 1):
                check_block(f'{lid} 作業 {sl["id"]}-{k}', [v['stem'], v['solution']])
    raid = json.loads((ROOT / 'content/raids/g9-1-1c.json').read_text(encoding='utf8'))
    for pool, items in raid['pools'].items():
        for it in items:
            if pool == 'analysis':  # 找錯題的題幹與選項刻意含有錯的步驟或錯的改法，只核對詳解
                check_block(f'魔王戰 {it["id"]}', [it['explanation']])
            else:
                check_block(f'魔王戰 {it["id"]}', [it['stem'], it['explanation'], *it['options']])
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 文字標示自查：" + '、'.join(f'{k} {v} 處' for k, v in counts.items()) + f'，{len(hits)} 筆不一致')
    sys.exit(1 if hits else 0)


if __name__ == '__main__':
    main()
