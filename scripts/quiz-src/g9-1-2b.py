r"""1-2(2) 平行線截比例線段性質②、利用截比例線段判斷平行：課後形成性評量題庫（10 題位 × 3 題，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2b.py
範圍：1-2(1) 全部，加上性質②（DE：BC＝AD：AB）、例 3 列方程式、等分點的平行線段、利用截比例線段判斷平行與同位角、
「DE：BC＝AD：AB 不能判斷平行」的注意事項。不用中點連線性質、截線性質（1-2(3)(4)）。
附圖座標由題目數據建出（AB、BC、AC 同時符合）並量回去核對。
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
    slot(1, '由 AD、DB、BC 求 DE', [L.b_de(2, 3, 15), L.b_de(4, 2, 15), L.b_de(3, 5, 24)]),
    slot(2, '由 DE 反求 BC', [L.b_bc(6, 4, 3), L.b_bc(8, 3, 6), L.b_bc(10, 5, 3)]),
    slot(3, '設 AD＝x 列方程式', [L.b_ad(4, 6, 10), L.b_ad(6, 4, 9), L.b_ad(5, 9, 8)]),
    slot(4, '等分點的平行線段', [L.b_parts(3, 15, 1), L.b_parts(4, 20, 3), L.b_parts(3, 21, 2)]),
    slot(5, '判斷兩線段是否平行', [L.b_test(3, 6, 4, 8), L.b_test(4, 6, 6, 8), L.b_test(5, 2, 10, 4)]),
    slot(6, '判斷平行後求角', [L.b_angle(3, 6, 4, 8, 40), L.b_angle(4, 10, 2, 5, 55), L.b_angle(6, 3, 8, 4, 35)]),
    slot(7, '判斷平行的條件', [L.b_trap(1), L.b_trap(2), L.b_trap(3)]),
    slot(8, '由 DE：BC 求 AD：DB', [L.b_ratio_db(2, 5), L.b_ratio_db(3, 7), L.b_ratio_db(4, 9)]),
    slot(9, '兩個性質一起用', [L.b_mix(2, 3, 8, 16), L.b_mix(3, 1, 6, 10), L.b_mix(5, 3, 15, 20)]),
    slot(10, '由 AD：DB 與 BC 求 DE', [L.b_de_ratio(1, 2, 18), L.b_de_ratio(3, 4, 14), L.b_de_ratio(2, 3, 25)]),
]

if __name__ == '__main__':
    export('g9-1-2b', '1-2 比例線段（2）性質②與判斷平行 課後檢核', '依課本 1-2 p.25–28（性質②、例 3 與隨堂、利用截比例線段判斷平行與隨堂）自編換數字題；答案已用 SymPy 核算、單選真假由座標判斷', SLOTS)
