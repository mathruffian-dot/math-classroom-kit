r"""1-2 LaTeX 反斜線自查：Windows 上用 heredoc／一般字串寫 LaTeX 時反斜線可能被吃掉（\t 變成 Tab、\overline 變成 overline）。

用法：python -B -X utf8 scripts/lessons-src/g9-1-2-texcheck.py
掃描 content/*/g9-1-2*.json（課程、暖身、課後檢核、魔王戰、作業）所有字串：不可含控制字元（Tab、\f、\b…），
LaTeX 指令名稱前面一定要有反斜線。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CMD = re.compile(r'(?<![\\A-Za-z])(overline|triangle|frac|dfrac|tfrac|times|angle|circ|prime|sqrt|perp|div)(?![A-Za-z])')
bad = []
n = 0


def walk(o, where):
    global n
    if isinstance(o, str):
        if o.startswith('<svg'):
            return
        n += 1
        if any(ch in o for ch in '\t\f\b\a\v\r'):
            bad.append(f'{where}：含控制字元 {o[:50]!r}')
        for m in CMD.finditer(o):
            # 中文說明裡的英文單字不會出現；只要出現在 $…$ 裡就是少了反斜線
            before = o[: m.start()]
            if before.count('$') % 2 == 1:
                bad.append(f'{where}：「{m.group(1)}」前面少了反斜線：{o[max(0, m.start() - 15): m.end() + 5]}')
    elif isinstance(o, dict):
        for k, v in o.items():
            walk(v, f'{where}.{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f'{where}[{i}]')


for f in sorted((ROOT / 'content').glob('*/g9-1-2*.json')):
    walk(json.loads(f.read_text(encoding='utf8')), f.relative_to(ROOT).as_posix())

# 文字標示核對：寫「內項／外項」「交叉相乘」的地方，從同一段文字裡的比例式 a：b＝c：□ 自動算出外項乘積（a×□）
# 與內項乘積（b×c），和文字裡寫的乘法式比對；「同位角」「平行四邊形」等理由由出題函式用座標核對（g9-1-2-geomcheck.py）。
PROP = re.compile(r'(\d+)：(\d+)＝(\d+)：(?:\$?\\overline\{([A-Z]{2})\}\$?|([A-Z]{2}))')
labels = 0


def plain(t):
    return re.sub(r'\$|\\overline\{([A-Z]{2})\}', lambda m: m.group(1) or '', t).replace('\\times', '×')


def labwalk(o, where):
    global labels
    if isinstance(o, str):
        if not re.search(r'內項|外項|交叉相乘', o):
            return
        t = plain(o)
        for m in re.finditer(r'(\d+)：(\d+)＝(\d+)：([A-Z]{2})', t):
            a, b, c, seg = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
            rest = t[m.end():]
            # 外項乘積 a×seg、內項乘積 b×c：文字裡寫的「a×seg＝…」或「aseg＝…」等號右邊要等於 b×c
            mm = re.search(rf'{a}\s*×?\s*{seg}\s*＝\s*(?:{b}\s*×\s*{c}|{c}\s*×\s*{b}|(\d+))', rest)
            if mm:
                labels += 1
                if mm.group(1) and int(mm.group(1)) != b * c:
                    bad.append(f'{where}：{a}：{b}＝{c}：{seg} 的外項乘積應等於內項乘積 {b * c}，文字寫 {mm.group(1)}')
    elif isinstance(o, dict):
        for k, v in o.items():
            labwalk(v, f'{where}.{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o):
            labwalk(v, f'{where}[{i}]')


for f in sorted((ROOT / 'content').glob('*/g9-1-2*.json')):
    labwalk(json.loads(f.read_text(encoding='utf8')), f.relative_to(ROOT).as_posix())
print('\n'.join(bad) if bad else f'✓ {n} 個字串的 LaTeX 反斜線與控制字元都正常；內項／外項的文字標示 {labels} 處與比例式一致')
raise SystemExit(1 if bad else 0)
