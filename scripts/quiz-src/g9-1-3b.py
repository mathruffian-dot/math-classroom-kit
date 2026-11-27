r"""1-3(2) 相似多邊形：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，幾何題附照題目數字畫的圖）。

用法：python -B -X utf8 scripts/quiz-src/g9-1-3b.py
範圍：1-3(1) 縮放＋相似多邊形的意義與記法（依對應順序）、只看角或只看邊不一定相似、正 n 邊形都相似、由相似求角與邊（比例式、多邊形內角和）。不用三角形的 AA／SAS／SSS 判別（1-3(3)、(4)）。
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
    slot(1, '一定相似的圖形', [L.b_def('sq'), L.b_def('tri'), L.b_def('hex')]),
    slot(2, '相似四邊形的對應角', [L.b_angle(80, 95, 70), L.b_angle(100, 85, 60), L.b_angle(75, 110, 90)]),
    slot(3, '相似四邊形的對應邊', [L.b_side(10, 4, 15), L.b_side(6, 9, 8), L.b_side(12, 8, 9)]),
    slot(4, '相似五邊形的邊', [L.b_pent(4, R(3, 2)), L.b_pent(6, R(2, 3)), L.b_pent(5, 3)]),
    slot(5, '相似長方形的邊長差', [L.b_rect(4, 6, 3), L.b_rect(6, 8, 4), L.b_rect(5, 10, 4)]),
    slot(6, '相似多邊形列方程式', [L.b_alg(6, 10, 4), L.b_alg(4, 7, 6), L.b_alg(5, 8, 3)]),
    slot(7, '兩個長方形是否相似', [L.b_rects(6, 4, 9, 6), L.b_rects(8, 5, 12, 6), L.b_rects(10, 4, 15, 6)]),
    slot(8, '只看角或只看邊', [L.b_only('angle'), L.b_only('side'), L.b_only('rh')]),
    slot(9, '相似五邊形的對應角', [L.b_pang((100, 110, 120, 95, 115)), L.b_pang((120, 100, 90, 130, 100)), L.b_pang((105, 115, 100, 110, 110))]),
    slot(10, '依對應順序寫比例式', [L.b_prop('a'), L.b_prop('b'), L.b_prop('c')]),
]

if __name__ == '__main__':
    export('g9-1-3b', '1-3 縮放與相似（2）相似多邊形 課後檢核', '依課本 1-3 p.47–50（相似多邊形的意義、隨堂、例 3、例 4 與隨堂）、p.60 自我評量 2 自編換數字題；答案已用 SymPy 核算', SLOTS)
