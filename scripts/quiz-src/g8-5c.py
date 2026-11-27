r"""第 5 章(3) 累積次數分配折線圖的判讀：課後形成性評量題庫（10 個題位 × 3 題換資料，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-5c.py
範圍：第 5 章(1)(2)（相對次數、累積次數表與折線圖）＋這一堂（課本 5-3 p.202–203、p.209 自評 3、p.211 一題多解）：
讀累積次數折線圖求某一組的次數（相鄰兩點相減）、兩個值之間、以上（含）的百分比、人數最多／最少的一組（最陡／最平緩）、
兩條累積次數折線的比較、由累積次數還原次數、水平線段（某組沒有人）、由累積次數求某組的相對次數。
不用累積相對次數（下一堂）。資料一律隨機產生（固定種子），並排除課堂用過的資料；附圖用題目自己的數字畫。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, slot  # noqa: E402

_s = importlib.util.spec_from_file_location('g85qb', HERE / 'g8-5qb.py')
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)
# 單元總測驗會從四堂題庫同卷抽題：先登記前面各堂要算的點與附圖上的點，這一堂不出互給答案的題（第 1 次複審 D6）
for _p in ['a', 'b']:
    _ps = importlib.util.spec_from_file_location(f'g85{_p}', HERE / f'g8-5{_p}.py')
    _pm = importlib.util.module_from_spec(_ps)
    _ps.loader.exec_module(_pm)
    for _sl in _pm.SLOTS:
        for _v in _sl['variants']:
            Q.ASKED.update(_v.get('asks', ()))
            Q.SHOWN.update(_v.get('shows', ()))

SPEC = [
    ('讀圖：某一組的人數', Q.read_group),
    ('讀圖：兩個值之間', Q.read_between),
    ('讀圖：以上（含）占全班的百分比', Q.above_pct),
    ('人數最多的一組', lambda r: Q.most_group(r, True)),
    ('人數最少的一組', lambda r: Q.most_group(r, False)),
    ('兩條折線：同一組相差多少', Q.two_diff),
    ('兩條折線的比較', Q.two_compare),
    ('由累積次數還原次數', Q.from_cum_table),
    ('水平的線段', Q.flat_group),
    ('讀圖：某一組的相對次數', Q.group_pct_from_cum),
]
RAW = Q.make_slots('g8-5c', SPEC)
SLOTS = [slot(i, t, [Q.quiz_item(q) for q in qs]) for i, (t, qs) in enumerate(RAW, 1)]

if __name__ == '__main__':
    export('g8-5c', '5 統計資料處理（3）累積次數分配折線圖的判讀：課後檢核', '八上課本 5-3 p.202–203、p.209、p.211（自編換資料題；資料與附圖由程式產生、SymPy 核算）', SLOTS)
