r"""1-2(3) 三角形兩邊中點連線段性質：課後形成性評量題庫（10 題位 × 3 題，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2c.py
範圍：1-2(1)(2) 全部，加上兩邊中點連線段平行第三邊且長度是一半、過一邊中點且平行另一邊的直線通過第三邊中點、
中點三角形的周長、列方程式。不用三平行線截兩直線（1-2(4)）。
附圖座標由題目數據建出並量回去核對。
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from quizlib import export, slot  # noqa: E402

_spec = importlib.util.spec_from_file_location('g912lib', Path(__file__).parent / 'g9-1-2-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
R = L.R

SLOTS = [
    slot(1, '中點連線段：由 BC 求 DE', [L.c_de(14, 'DE'), L.c_de(9, 'DE'), L.c_de(22, 'DE')]),
    slot(2, '中點連線段：由 DE 求 BC', [L.c_de(6, 'BC'), L.c_de(R(13, 2), 'BC'), L.c_de(8, 'BC')]),
    slot(3, '中點連成的小三角形周長', [L.c_perim(7, 9, 12), L.c_perim(6, 8, 10), L.c_perim(11, 13, 16)]),
    slot(4, '由 AD、DE 求 AB＋BC', [L.c_sum(3, 4), L.c_sum(5, 6), L.c_sum(7, 3)]),
    slot(5, '由 AB、BC 求 AD－DE', [L.c_diff(10, 4), L.c_diff(12, 7), L.c_diff(9, 5)]),
    slot(6, '過一邊中點作平行線', [L.c_through(10, 8, 3, 'AE'), L.c_through(26, 24, 5, 'DE'), L.c_through(15, 13, 4, 'AE')]),
    slot(7, '中點連線段的性質', [L.c_fact(1), L.c_fact(2), L.c_fact(3)]),
    slot(8, '三邊中點連成的三角形', [L.c_medial(7, 8, 9), L.c_medial(12, 15, 17), L.c_medial(9, 10, 11)]),
    slot(9, '中點連線段：列方程式', [L.c_alg(1, 2, 3, -2), L.c_alg(2, 1, 3, 4), L.c_alg(1, 3, 1, 10)]),
    slot(10, '過中點的平行線：列方程式', [L.c_alg(1, 2, 2, -3, 'par'), L.c_alg(3, 1, 2, 4, 'par'), L.c_alg(2, 5, 3, 1, 'par')]),
]

if __name__ == '__main__':
    export('g9-1-2c', '1-2 比例線段（3）三角形兩邊中點連線段 課後檢核', '依課本 1-2 p.29–30（中點連線段性質、例 4 與隨堂、過中點作平行線與隨堂、自我評量 3）自編換數字題；答案已用 SymPy 核算、單選真假由座標判斷', SLOTS)
