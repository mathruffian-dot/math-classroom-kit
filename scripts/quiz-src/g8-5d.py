r"""第 5 章(4) 累積相對次數分配表與折線圖：課後形成性評量題庫（10 個題位 × 3 題換資料，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-5d.py
範圍：第 5 章全部（相對次數、累積次數、累積次數折線圖判讀）＋這一堂（課本 5-3 p.204–206、p.209 自評 4）：
累積相對次數（相對次數逐組累加、累積次數÷全體×100%）、累積相對次數折線圖讀未達／以上（含）／某一組／兩個值之間、
由百分比與總人數求人數、多條折線比較以上（含）、男女相對次數差距最大的一組、累積相對次數的性質。
資料一律隨機產生（固定種子），並排除課堂用過的資料；附圖用題目自己的數字畫。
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
for _p in ['a', 'b', 'c']:
    _ps = importlib.util.spec_from_file_location(f'g85{_p}', HERE / f'g8-5{_p}.py')
    _pm = importlib.util.module_from_spec(_ps)
    _ps.loader.exec_module(_pm)
    for _sl in _pm.SLOTS:
        for _v in _sl['variants']:
            Q.ASKED.update(_v.get('asks', ()))
            Q.SHOWN.update(_v.get('shows', ()))

SPEC = [
    ('累積相對次數：相對次數累加', Q.cumrel_from_rel),
    ('累積相對次數：累積次數÷全體', Q.cumrel_from_cum),
    ('讀圖：未達的百分比', Q.cr_below),
    ('讀圖：以上（含）的百分比', Q.cr_above),
    ('讀圖：某一組的相對次數', Q.cr_group),
    ('讀圖：由百分比求人數', Q.cr_count),
    ('比較：以上（含）的百分比', Q.cr_compare_above),
    ('累積相對次數的性質', None),
    ('相對次數差距最大的一組', Q.cr_max_gap),
    ('讀圖：兩個值之間的百分比', Q.cr_between),
]
RAW = Q.make_slots('g8-5d', [(t, f) for t, f in SPEC if f])
RAW.insert(7, ('累積相對次數的性質', [Q.cr_fact(None, k) for k in range(3)]))
SLOTS = [slot(i, t, [Q.quiz_item(q) for q in qs]) for i, (t, qs) in enumerate(RAW, 1)]

if __name__ == '__main__':
    export('g8-5d', '5 統計資料處理（4）累積相對次數分配表與折線圖：課後檢核', '八上課本 5-3 p.204–206、p.209（自編換資料題；資料與附圖由程式產生、SymPy 核算）', SLOTS)
