r"""3-2(5) 重心的意義與性質：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2e.py
範圍：3-2(1)～(4)＋中線、重心＝三中線的交點、重心一定在內部、AG：GD＝2：1（AG＝⅔AD）、兩邊中點連線段與 AA 相似的說明。
先備：兩邊中點連線段性質、相似三角形、畢氏定理、一元一次方程式。不用重心與面積（3-2(6)）。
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
    slot(1, '由中線求頂點到重心', [L.e_ag('ag', 60), L.e_ag('ag', 63), L.e_ag('ag', 57)]),
    slot(2, '由頂點到重心求另一段', [L.e_ag('gd', 36), L.e_ag('gd', 32), L.e_ag('gd', 28)]),
    slot(3, '由重心到中點求中線', [L.e_ag('ad', 23), L.e_ag('ad', 8), L.e_ag('ad', 22)]),
    slot(4, '三段頂點到重心的和', [L.e_sum(21, 18, 24), L.e_sum(9, 12, 15), L.e_sum(27, 24, 30)]),
    slot(5, '重心的性質', [L.e_fact('ratio'), L.e_fact('inside'), L.e_fact('point')]),
    slot(6, '重心與方程式', [L.e_alg(4, 2), L.e_alg(1, 5), L.e_alg(2, 8)]),
    slot(7, '等腰三角形的重心', [L.e_iso(13, 10), L.e_iso(17, 16), L.e_iso(5, 8)]),
    slot(8, '正三角形的重心', [L.e_eq(6), L.e_eq(9), L.e_eq(12)]),
    slot(9, '由兩段求兩條中線', [L.e_two(4, 3), L.e_two(5, 2), L.e_two(6, 7)]),
    slot(10, '兩條中線與中點連線段', [L.e_de(20), L.e_de(18), L.e_de(11)]),
]

if __name__ == '__main__':
    export('g9-3-2e', '3-2 三角形的外心、內心與重心（5）重心的意義與性質 課後檢核', '依課本 3-2 p.160–163（問題探索、說明、隨堂、自我檢核 4、5、素養題）自編換數字題；答案已用 SymPy 核算', SLOTS)
