r"""第 5 章(1) 相對次數分配表與折線圖：課後形成性評量題庫（10 個題位 × 3 題換資料，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-5a.py
範圍：先備 7 下第 5 章（次數分配表、次數分配折線圖、百分率）＋這一堂（課本 5-1 p.196–198）：
相對次數＝該組次數÷全體次數（以百分比表示）、相對次數合計 100%、由相對次數求人數、
相對次數分配折線圖以（組中點, 相對次數）取折點、讀相對次數折線圖、人數不同的兩班用相對次數比較。
不用累積次數、累積相對次數（5-2、5-3），題目與誘答選項都不出現「累積」。
資料一律隨機產生（固定種子），並排除課堂用過的資料（g8-5lib.LESSON_DATA）；附圖用題目自己的數字畫。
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

SPEC = [
    ('相對次數（百分比）', Q.rel_of_group),
    ('由相對次數求人數', Q.count_from_rel),
    ('折點的橫坐標', Q.midpoint),
    ('相對次數合計 100%', Q.rel_missing),
    ('描相對次數的折點', Q.point_of_group),
    ('讀相對次數折線圖：合計', Q.read_rel_sum),
    ('讀相對次數折線圖：求人數', Q.count_from_rel_chart),
    ('人數不同的兩班比較', Q.compare_classes),
    ('相對次數的意義', None),
    ('兩組相對次數的和', Q.two_missing),
]
RAW = Q.make_slots('g8-5a', [(t, f) for t, f in SPEC if f])
RAW.insert(8, ('相對次數的意義', [Q.rel_fact(None, k) for k in range(3)]))
SLOTS = [slot(i, t, [Q.quiz_item(q) for q in qs]) for i, (t, qs) in enumerate(RAW, 1)]

if __name__ == '__main__':
    export('g8-5a', '5 統計資料處理（1）相對次數分配表與折線圖：課後檢核', '八上課本 5-1 p.196–198（自編換資料題；資料與附圖由程式產生、SymPy 核算）', SLOTS)
