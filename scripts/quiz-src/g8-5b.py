r"""第 5 章(2) 累積次數分配表與折線圖：課後形成性評量題庫（10 個題位 × 3 題換資料，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-5b.py
範圍：第 5 章(1)（相對次數）＋這一堂（課本 5-2 p.199–201）：累積次數（逐組累加）、累積次數分配表補格、
未達某個值、某個值以上（含）（全體減未達）、累積次數分配折線圖（右端點取折點、起點是第一組左端點）、
折點的意義、從累積次數折線圖讀出未達與以上（含）的人數、累積次數的性質。
不用累積相對次數（5-3）；兩個值之間、哪一組最多、兩條折線比較放在第 3 堂。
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
for _p in ['a']:
    _ps = importlib.util.spec_from_file_location(f'g85{_p}', HERE / f'g8-5{_p}.py')
    _pm = importlib.util.module_from_spec(_ps)
    _ps.loader.exec_module(_pm)
    for _sl in _pm.SLOTS:
        for _v in _sl['variants']:
            Q.ASKED.update(_v.get('asks', ()))
            Q.SHOWN.update(_v.get('shows', ()))

SPEC = [
    ('累積次數', Q.cum_of_group),
    ('未達某個值的人數', Q.below_from_table),
    ('某個值以上（含）的人數', Q.above_from_table),
    ('累積次數表補一格', Q.cum_missing),
    ('描累積次數的折點', Q.cum_point),
    ('折點的意義', Q.cum_meaning),
    ('累積次數折線圖的起點', Q.cum_start),
    ('讀圖：未達某個值', Q.read_below),
    ('讀圖：某個值以上（含）', Q.read_above),
    ('累積次數的性質', None),
]
RAW = Q.make_slots('g8-5b', [(t, f) for t, f in SPEC if f])
RAW.insert(9, ('累積次數的性質', [Q.cum_fact(None, k) for k in range(3)]))
SLOTS = [slot(i, t, [Q.quiz_item(q) for q in qs]) for i, (t, qs) in enumerate(RAW, 1)]

if __name__ == '__main__':
    export('g8-5b', '5 統計資料處理（2）累積次數分配表與折線圖：課後檢核', '八上課本 5-2 p.199–201（自編換資料題；資料與附圖由程式產生、SymPy 核算）', SLOTS)
