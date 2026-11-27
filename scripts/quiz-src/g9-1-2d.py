r"""1-2(4) 平行線截比例線段性質的應用：課後形成性評量題庫（10 題位 × 3 題，每題附圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-2d.py
範圍：1-2 全部：三平行線截兩直線 AB：BC＝DE：EF（含全長、列方程式、過 A 作 M3 的挑錯題型）、
梯形中的平行線（例 5 連對角線、隨堂作 DN // AB、自我評量 5 對角線交點）、尺規作圖作比例線段的概念。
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

SLOTS = [
    slot(1, '三平行線截兩直線：求一段', [L.d_ef(4, 6, 8), L.d_ef(5, 3, 15), L.d_ef(6, 9, 4)]),
    slot(2, '三平行線截兩直線：列方程式', [L.d_alg(1, 2, 2, 1, 10, 15), L.d_alg(2, -1, 1, 2, 9, 6), L.d_alg(1, 1, 1, 5, 6, 9)]),
    slot(3, '三平行線截兩直線：用全長', [L.d_total(2, 5, 10), L.d_total(3, 7, 14), L.d_total(4, 10, 25)]),
    slot(4, '梯形中的平行線（連對角線）', [L.d_trap(4, 10, 1, 2), L.d_trap(6, 15, 2, 1), L.d_trap(5, 11, 1, 2)]),
    slot(5, '梯形中的平行線（作腰的平行線）', [L.d_trap_dn(3, 11, 1, 3), L.d_trap_dn(5, 13, 3, 1), L.d_trap_dn(2, 10, 3, 5)]),
    slot(6, '過對角線交點的平行線', [L.d_diag(15, 1, 2, 'EF'), L.d_diag(16, 3, 4, 'AD'), L.d_diag(20, 1, 4, 'AD')]),
    slot(7, '作比例線段的原理', [L.d_construct(2, 3), L.d_construct(3, 4), L.d_construct(1, 4)]),
    slot(8, '作比例線段的作法', [L.d_how(3, 5), L.d_how(2, 7), L.d_how(4, 7)]),
    slot(9, '梯形：由中間的平行線反求下底', [L.d_trap_inv(4, 6, 1, 1), L.d_trap_inv(3, 7, 1, 2), L.d_trap_inv(6, 8, 2, 1)]),
    slot(10, '截線上的線段（過一點作截線的平行線）', [L.d_fix(3, 6, 2, 4), L.d_fix(4, 2, 5, 7), L.d_fix(2, 4, 4, 5)]),
]

if __name__ == '__main__':
    export('g9-1-2d', '1-2 比例線段（4）平行線截比例線段的應用 課後檢核', '依課本 1-2 p.31–38（截線性質與隨堂、例 5、例 6 與隨堂、自我評量 4～6、挑錯題）自編換數字題；答案已用 SymPy 核算、單選真假由座標判斷', SLOTS)
