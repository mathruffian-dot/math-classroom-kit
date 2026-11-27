r"""1-3(1) 縮放圖形：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，幾何題附照題目數字畫的圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3a.py
範圍：以一點為中心縮放線段、角、多邊形；縮放後對應線段平行（或共線）且長度為 r 倍、角度不變、n 邊形仍為 n 邊形、中心位置不影響縮放圖形的大小；正多邊形的內角。先備：放大圖、比例、平行線同位角、多邊形內角和。不用相似多邊形的符號與判別（1-3(2) 以後）。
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
    slot(1, '線段縮放後的長度', [L.a_seg(4, 3), L.a_seg(6, R(3, 2)), L.a_seg(9, R(2, 3))]),
    slot(2, '由對應點求縮放倍率', [L.a_ratio(3, 6), L.a_ratio(4, 2), L.a_ratio(4, 8)]),
    slot(3, '縮放後的角', [L.a_angle(55, 2), L.a_angle(72, 3), L.a_angle(38, R(1, 2))]),
    slot(4, '縮放圖形的周長', [L.a_perim(5, 6, 7, 2), L.a_perim(3, 4, 6, 3), L.a_perim(8, 10, 12, R(1, 2))]),
    slot(5, '由縮放圖形求原來的邊', [L.a_back(12, 3), L.a_back(15, R(5, 2)), L.a_back(10, R(1, 2))]),
    slot(6, '正多邊形縮放後的內角', [L.a_reg_angle(9, 1, 2), L.a_reg_angle(10, 3, R(1, 2)), L.a_reg_angle(18, 1, 4)]),
    slot(7, '正多邊形縮放後的周長', [L.a_reg_side(6, 2, 3), L.a_reg_side(5, R(3, 2), 4), L.a_reg_side(8, 1, R(5, 2))]),
    slot(8, '縮放前後的關係', [L.a_fact('par'), L.a_fact('line'), L.a_fact('poly')]),
    slot(9, '換一個縮放中心', [L.a_center(2, ('外部', '內部')), L.a_center(R(1, 2), ('頂點', '內部')), L.a_center(3, ('邊上', '外部'))]),
    slot(10, '方格上的縮放', [L.a_grid(6, -4, R(1, 2), 'x'), L.a_grid(2, 3, 2, 'y'), L.a_grid(-3, 2, 3, 'x')]),
]

if __name__ == '__main__':
    export('g9-1-3a', '1-3 縮放與相似（1）縮放圖形 課後檢核', '依課本 1-3 p.39–46（線段、角、多邊形的縮放，例 1、例 2 與隨堂）自編換數字題；答案已用 SymPy 核算', SLOTS)
