r"""1-2(1) 三角形面積與底邊、平行線截比例線段性質①：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2a.py
範圍：同高三角形面積比＝底邊比、同底等高面積相等、梯形中點分成的三塊、平行線截比例線段性質①（三種比例式）、
用面積說明性質①（△BDE＝△CDE）、列一元一次方程式。
先備：1-1 比例式與連比、三角形面積、平行線間的距離、一元一次方程式。不用性質②（DE：BC）、中點連線、截線性質。
題目與附圖都由 g9-1-2-lib.py 依同一組數字產生：附圖座標由題目數據建出並量回去核對，數值答案由 SymPy 算出，
單選真假由座標判斷；數字避開課堂 IRS 講解過的組合。
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from quizlib import export, slot  # noqa: E402

_spec = importlib.util.spec_from_file_location('g912lib', Path(__file__).parent / 'g9-1-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

SLOTS = [
    slot(1, '同高三角形的面積比', [L.a_area_ratio(4, 7), L.a_area_ratio(5, 2), L.a_area_ratio(3, 8)]),
    slot(2, '由面積比求面積', [L.a_area_part(30, 2, 3, 'ADC'), L.a_area_part(42, 4, 3, 'DBC'), L.a_area_part(45, 4, 5, 'ADC')]),
    slot(3, '平行線間的兩個三角形', [L.a_same_base(20, 4, 9), L.a_same_base(27, 5, 8), L.a_same_base(16, 3, 10)]),
    slot(4, '梯形中被分成的三個三角形', [L.a_trap_mid(5, 14), L.a_trap_mid(9, 10), L.a_trap_mid(4, 6)]),
    slot(5, '底邊分成三段的面積', [L.a_split3(24, 1, 2, 3), L.a_split3(40, 2, 3, 5), L.a_split3(36, 1, 4, 4)]),
    slot(6, '平行線截比例線段：求 EC', [L.a_ec(4, 6, 6), L.a_ec(5, 10, 3), L.a_ec(8, 4, 10)]),
    slot(7, '平行線截比例線段：由全長求一段', [L.a_ae(10, 15, 6, 'AE'), L.a_ae(14, 21, 6, 'EC'), L.a_ae(9, 12, 6, 'AE')]),
    slot(8, '比例式的寫法', [L.a_which(1), L.a_which(2), L.a_which(3)]),
    slot(9, '平行線截比例線段：列方程式', [L.a_alg(3, 5, 4), L.a_alg(4, 7, 6), L.a_alg(2, 5, 6)]),
    slot(10, '用面積說明比例線段', [L.a_equal(1), L.a_equal(2), L.a_equal(3)]),
]

if __name__ == '__main__':
    export('g9-1-2a', '1-2 比例線段（1）面積與底邊、平行線截比例線段 課後檢核', '依課本 1-2 p.20–24（Key point、例 1、例 2 與隨堂、問題探索）自編換數字題；答案已用 SymPy 核算、單選真假由座標判斷', SLOTS)
