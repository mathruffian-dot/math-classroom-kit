"""1-2 課堂文字裡的等號鏈核算（只讀檔）：解析、參考解答、批改提醒、視覺化的每一行，只要寫成 A＝B（＝C…），每一個等號兩邊都用 SymPy 核對。

用法：python -X utf8 scripts/lessons-src/g8-1-2-texcheck.py
- 文字欄位：activity.explanation、小題答案、rubric.reference、rubric.graderNotes（「作答舉例」也算：舉例裡寫出的等式都必須成立，錯誤的作答用文字描述）；
- 視覺化：同一個 interactive 裡，以「$=」開頭的一行要等於上一行最後一段（錯誤分析頁的同學作答除外：故意寫錯）；
- 也核對課後檢核、魔王戰、回家作業的解析與詳解（題幹裡同學的錯誤步驟除外）。
等號兩邊只要有一邊不是 x 的多項式（例如中文、□、?、x＝1 這類代值），那一個等號就略過。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location('g812polys', ROOT / 'scripts/quiz-src/g8-1-2-polys.py')
PP = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PP)
expand, x = PP.expand, PP.x

bad = 0
checked = 0


def parse(piece):
    piece = piece.strip()
    if not piece or re.search(r'[?？□\\square]|[^\x00-\x7f]', piece.replace('−', '-').replace('＋', '+').replace('²', '^2').replace('³', '^3').replace('·', '*').replace('×', '*')):
        return None
    return PP._parse(PP.clean(piece)) if 'x' in piece else _num(piece)


def _num(piece):
    try:
        s = PP.clean(piece).replace('^', '**').replace(' ', '')
        if re.fullmatch(r'[0-9+\-*/().]+', s):
            return PP.sympify(s)
    except Exception:
        return None
    return None


def chains(text):
    t = PP.clean(text)
    out = re.findall(r'\$([^$]+)\$', t)
    rest = re.sub(r'\$[^$]+\$', ' ', t)
    out += re.findall(r'[0-9x^()+\-*/. ]+(?:=[0-9x^()+\-*/. ]+)+', rest)
    return out


def check_text(where, text):
    global bad, checked
    for c in chains(text):
        if '=' not in c:
            continue
        parts = [parse(p) for p in c.split('=')]
        for a, b in zip(parts, parts[1:]):
            if a is None or b is None or a == x or b == x:  # x＝1 這類代值
                continue
            if a.free_symbols - {x} or b.free_symbols - {x}:
                continue
            checked += 1
            if expand(a - b) != 0:
                bad += 1
                print(f'✗ {where}：{c}')


for l in 'abcd':
    lesson = json.loads((ROOT / 'content/lessons' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    warm = json.loads((ROOT / 'content/warmups' / f'g8-1-2{l}.json').read_text(encoding='utf8'))['slides']
    for s in warm + lesson['slides']:
        a = s.get('activity') or {}
        where = f'g8-1-2{l}:{s["id"]}'
        check_text(where, a.get('explanation', ''))
        for it in a.get('items', []):
            check_text(where, str(it.get('answer', '')))
        r = a.get('rubric') or {}
        check_text(where + ' reference', r.get('reference', ''))
        check_text(where + ' graderNotes', r.get('graderNotes', ''))
        it = s.get('interactive') or {}
        if it and s.get('phase') != '錯誤分析':
            prev = None
            for sh in sorted([sh for sh in it.get('shapes', []) if sh.get('type') == 'text'], key=lambda z: (z.get('step', 0), -float(z.get('y', 0)) if isinstance(z.get('y'), (int, float)) else 0)):
                t = PP.clean(sh['text'])
                m = re.fullmatch(r'\$=([^$]+)\$', t.strip())
                if m and prev is not None:
                    a_, b_ = parse(prev), parse(m.group(1))
                    if a_ is not None and b_ is not None:
                        checked += 1
                        if expand(a_ - b_) != 0:
                            bad += 1
                            print(f'✗ {where} 視覺化：{prev} ≠ {m.group(1)}')
                mm = re.search(r'\$([^$]+)\$\s*$', t.strip())  # 行末的算式（含 x）當成上一行；「示範：」「(2) 」這類前綴不影響
                if mm and 'x' in mm.group(1) and parse(mm.group(1).split('=')[-1]) is not None:
                    prev = mm.group(1).split('=')[-1]
for l in 'abcd':
    q = json.loads((ROOT / 'content/quizzes' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    for s in q['slots']:
        for k, v in enumerate(s['variants'], 1):
            check_text(f'課後檢核 g8-1-2{l}-{s["id"]}-{k}', v['explanation'])
    hw = json.loads((ROOT / 'content/homework' / f'g8-1-2{l}.json').read_text(encoding='utf8'))
    for s in hw['slots']:
        for k, v in enumerate(s['variants']):
            check_text(f'作業 g8-1-2{l}:{s["id"]}#{k}', v['solution'])
raid = json.loads((ROOT / 'content/raids/g8-1-2d.json').read_text(encoding='utf8'))
for kind, lst in raid['pools'].items():
    for it in lst:
        text = it['explanation']
        if kind == 'analysis':  # 找錯題的解析會引用同學的錯誤行：只核「正確的結果：…」那一段
            text = text.split('正確的結果：')[-1] if '正確的結果：' in text else ''
        check_text(f'魔王戰 {it["id"]}', text)
_b, _c = bad, checked
import io, contextlib  # noqa: E401
with contextlib.redirect_stdout(io.StringIO()):
    check_text('回歸', '$(x+1)+(x+2)=2x+4$；小安算 (2x²−3x＋1)−(x²−4x＋6)＝x²−7x＋7')
assert bad == _b + 2, '回歸：等號鏈核算沒有抓到錯誤'
bad, checked = _b, _c
print(f"{'✓' if not bad else '✗'} 1-2 等號鏈核算：{checked} 個等號，{bad} 個不成立")
sys.exit(1 if bad else 0)
