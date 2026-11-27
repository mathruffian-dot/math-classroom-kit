r"""3-2(3) 內心的意義與性質：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2c.py
範圍：3-2(1)(2)＋內心＝三內角平分線的交點、到三邊等距（內切圓）、一定在內部、和外心比較；∠BIC＝180°－½(∠ABC＋∠ACB)；內心與平行線（自我評量 3）；到三條直線等距的點（挑錯題）。
先備：角平分線性質與判別性質、三角形內角和、平行線內錯角、等腰三角形、弦與弦心距（2-1）。不用內心與面積（3-2(4)）、重心。
題目與附圖都由 g9-3-2-lib.py 依同一組數字產生，答案由 SymPy 算出、附圖座標量回去核對；數字避開課堂 IRS 已講解過的組合。
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from quizlib import export, slot  # noqa: E402

_spec = importlib.util.spec_from_file_location('g932lib', Path(__file__).parent / 'g9-3-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
R = L.R

SLOTS = [
    slot(1, '內心的意義', [L.c_def('lines'), L.c_def('dist'), L.c_def('circle')]),
    slot(2, '內心到三邊的距離', [L.c_dist(3), L.c_dist(5), L.c_dist(8)]),
    slot(3, '外心與內心的位置', [L.c_cmp('obt'), L.c_right_centers(), L.c_cmp('fact')]),
    slot(4, '由 ∠A 求 ∠BIC', [L.c_bic(68, 56), L.c_bic(56, 64), L.c_bic(110, 40)]),
    slot(5, '由 ∠BIC 求 ∠A', [L.c_inv(64, 60), L.c_inv(36, 80), L.c_inv(96, 40)]),
    slot(6, '由 ∠IBC、∠ICB 求 ∠A', [L.c_half(64, 56), L.c_half(66, 40), L.c_half(50, 76)]),
    slot(7, '內心與平行線：三角形的周長', [L.c_par(6, 8, 9), L.c_par(7, 9, 10), L.c_par(8, 6, 7)]),
    slot(8, '到三條線或三個點等距的位置', [L.c_stage('lines'), L.c_stage('road'), L.c_stage('well')]),
    slot(9, '同一個三角形的 ∠BOC 與 ∠BIC', [L.c_diff(70, 60), L.c_diff(62, 56), L.c_diff(80, 50)]),
    slot(10, '由 ∠ABC、∠ACB 求 ∠BIC', [L.c_bc(60, 40), L.c_bc(72, 50), L.c_bc(34, 86)]),
]

if __name__ == '__main__':
    export('g9-3-2c', '3-2 三角形的外心、內心與重心（3）內心的意義與性質 課後檢核', '依課本 3-2 p.154–156、p.169 自我評量 3、p.171 挑錯題自編換數字題；答案已用 SymPy 核算', SLOTS)
