r"""1-3(4) SAS 與 SSS 相似性質：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，幾何題附照題目數字畫的圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3d.py
範圍：1-3 全部：縮放、相似多邊形、AA、SAS（夾角＋夾邊成比例）、SSS 相似性質，選用判別方法、對應頂點與對應角、相似三角形對應角相等（度數不變）。不用 1-4 的對應高、面積比、測量應用、三角比。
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
    slot(1, '共用角的兩個三角形', [L.d_nest(3, 5, 4, 2), L.d_nest(4, 2, 6, 3), L.d_nest(3, 2, 4, 4)]),
    slot(2, '對頂角＋夾邊成比例', [L.d_scissors(12, 4, 3), L.d_scissors(9, 3, 2), L.d_scissors(8, 4, 5)]),
    slot(3, '共用角＋夾邊成比例求邊', [L.d_nest_bc(3, 5, 4, 2, 3), L.d_nest_bc(2, 4, 3, 1, 2), L.d_nest_bc(5, 7, 6, 4, 4)]),
    slot(4, '三邊成比例的三角形', [L.d_sss_pick((4, 5, 7), [(8, 10, 14), (5, 6, 8), (8, 10, 12), (4, 6, 7)]), L.d_sss_pick((2, 4, 5), [(6, 12, 15), (3, 5, 6), (4, 8, 9), (5, 7, 8)]), L.d_sss_pick((5, 6, 8), [(10, 12, 16), (6, 7, 9), (5, 6, 10), (10, 12, 15)])]),
    slot(5, '三邊成比例時的對應角', [L.d_sss_angle(4, 6, 5, 2, ('CA', 'AB', 'BC')), L.d_sss_angle(3, 5, 4, R(3, 2), ('BC', 'CA', 'AB')), L.d_sss_angle(6, 8, 7, R(1, 2), ('AB', 'BC', 'CA'))]),
    slot(6, '由相似比求最長邊', [L.d_sss_side(4, 6, 7, 10), L.d_sss_side(3, 5, 6, 6), L.d_sss_side(5, 7, 8, 10)]),
    slot(7, '選用相似性質', [L.d_which('sas'), L.d_which('sss'), L.d_which('ssa')]),
    slot(8, '夾邊成比例的邊長', [L.d_sas_side(4, 6, 14), L.d_sas_side(6, 9, 4), L.d_sas_side(5, 8, 10)]),
    slot(9, '相似三角形的對應角', [L.d_angle_keep(70, 50), L.d_angle_keep(60, 45, 2), L.d_angle_keep(85, 40, R(3, 2))]),
    slot(10, '補上一邊使兩三角形相似', [L.d_need(6, 4, 9), L.d_need(3, 5, 6), L.d_need(4, 6, 11)]),
]

if __name__ == '__main__':
    export('g9-1-3d', '1-3 縮放與相似（4）SAS 與 SSS 相似性質 課後檢核', '依課本 1-3 p.54–61（SAS、SSS 相似性質，例 6、例 7 與隨堂，自我評量 3、5，挑錯題）自編換數字題；答案已用 SymPy 核算', SLOTS)
