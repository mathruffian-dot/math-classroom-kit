r"""3-2(4) 內心與面積、內切圓半徑：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2d.py
範圍：3-2(1)～(3)＋△AIB：△BIC：△CIA＝AB：BC：CA、△ABC 面積＝½rs、直角三角形 r＝(兩股和－斜邊)÷2（切線段等長）、外接圓與內切圓半徑綜合。
先備：畢氏定理、三角形面積、圓的切線段性質。不用重心。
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
    slot(1, '內心分成的三塊面積比', [L.d_ratio(8, 7, 5), L.d_ratio(9, 7, 8), L.d_ratio(6, 9, 12)]),
    slot(2, '由三邊與面積求其中一塊', [L.d_part(21, 17, 10, 84), L.d_part(17, 10, 9, 36), L.d_part(6, 5, 5, 12)]),
    slot(3, '直角三角形中的 △ABI', [L.d_right_part(17, 15), L.d_right_part(25, 24), L.d_right_part(15, 12)]),
    slot(4, '由周長與內切圓半徑求面積', [L.d_area(6, 25, 29), L.d_area(33, 56, 65), L.d_area(7, 24, 25)]),
    slot(5, '由面積與周長求內切圓半徑', [L.d_r(10, 17, 21), L.d_r(25, 25, 14), L.d_r(9, 12, 15)]),
    slot(6, '等腰三角形的內切圓半徑', [L.d_iso(5, 6), L.d_iso(13, 24), L.d_iso(17, 16)]),
    slot(7, '直角三角形的內切圓半徑（已知兩股）', [L.d_right_r(11, 60), L.d_right_r(8, 15), L.d_right_r(9, 40)]),
    slot(8, '直角三角形的內切圓半徑（已知斜邊）', [L.d_right_r(7, 24, 'hyp'), L.d_right_r(20, 21, 'hyp'), L.d_right_r(12, 35, 'hyp')]),
    slot(9, '外接圓與內切圓的半徑', [L.d_Rr(9, 12), L.d_Rr(7, 24), L.d_Rr(20, 21)]),
    slot(10, '由斜邊與內切圓半徑求周長', [L.d_per(53, 10), L.d_per(25, 5), L.d_per(26, 4)]),
]

if __name__ == '__main__':
    export('g9-3-2d', '3-2 三角形的外心、內心與重心（4）內心與面積、內切圓半徑 課後檢核', '依課本 3-2 p.157–159（例 6～8 與隨堂、自我評量 2）自編換數字題；答案已用 SymPy 核算', SLOTS)
