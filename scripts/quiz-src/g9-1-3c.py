r"""1-3(3) 相似三角形的判別：角：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，幾何題附照題目數字畫的圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3c.py
範圍：1-3(1)(2)＋AAA（AA）相似性質、依對應頂點寫相似式與比例式、平行線（同位角、內錯角）與共用角找相似三角形、同角的餘角相等。先備：平行線截比例線段、三角形內角和。不用 SAS、SSS 相似性質（1-3(4)），也不用 1-4 的對應高、面積比。
題目、附圖、答案都由 g9-1-3-lib.py 依同一組數字產生：先建座標、量回去核對，再由座標記錄給 g9-1-3-geomcheck.py 驗證；
「哪一個正確」的選項真假由數值或座標算出。數字避開課堂 IRS 已講解過的組合。
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from quizlib import export, slot  # noqa: E402

_spec = importlib.util.spec_from_file_location('g913lib', Path(__file__).parent / 'g9-1-3-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
R = L.R

SLOTS = [
    slot(1, '找出相似的三角形', [L.c_find(50, 60), L.c_find(40, 75), L.c_find(35, 90)]),
    slot(2, '依對應順序寫相似', [L.c_corr(50, 60), L.c_corr(45, 70), L.c_corr(30, 100)]),
    slot(3, '平行線：由 AE、EC 求底邊', [L.c_par(5, 6, 4, 4), L.c_par(6, 4, 5, 5), L.c_par(7, 5, 6, 3)]),
    slot(4, '平行線：由 AD、DB 求底邊', [L.c_par2(2, 3, 4), L.c_par2(4, 2, 6), L.c_par2(3, 3, 7)]),
    slot(5, '共用角＋一組等角求邊', [L.c_cross(3, 6, 4), L.c_cross(2, 5, 3), L.c_cross(4, 5, 7)]),
    slot(6, '共用角求線段', [L.c_cross2(4, 12, 8), L.c_cross2(3, 8, 6), L.c_cross2(6, 10, 12)]),
    slot(7, '長方形中的相似三角形', [L.c_rect(4, 8), L.c_rect(6, 9), L.c_rect(8, 10)]),
    slot(8, '寫出正確的比例式', [L.c_ratio('aed'), L.c_ratio('par'), L.c_ratio('ade')]),
    slot(9, '兩平行線間的交叉三角形', [L.c_bow(4, 10, 7), L.c_bow(3, 6, 4), L.c_bow(5, 4, 10)]),
    slot(10, '用角判斷相似', [L.c_concept('one'), L.c_concept('iso'), L.c_concept('right')]),
]

if __name__ == '__main__':
    export('g9-1-3c', '1-3 縮放與相似（3）相似三角形的判別：角 課後檢核', '依課本 1-3 p.51–53（AAA、AA 相似性質，例 5 與隨堂）、p.61 自我評量 4 自編換數字題；答案已用 SymPy 核算', SLOTS)
