r"""3-2(2) 鈍角、直角、等腰三角形的外心：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2b.py
範圍：3-2(1)＋鈍角三角形 ∠BOC＝360°－2∠A、已知 ∠BOC 求 ∠A 分銳角／鈍角兩種情況、直角三角形外心在斜邊中點（外接圓半徑＝斜邊的一半）、等腰三角形外接圓半徑用畢氏定理列方程式。
先備：畢氏定理、一元一次方程式、等腰三角形與箏形。不用內心、重心。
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
    slot(1, '鈍角三角形：由 ∠A 求 ∠BOC', [L.b_obtuse(115, 35), L.b_obtuse(125, 25), L.b_obtuse(105, 40)]),
    slot(2, '鈍角三角形：由 ∠BOC 求 ∠A', [L.b_obt_inv(124, 30), L.b_obt_inv(134, 22), L.b_obt_inv(118, 32)]),
    slot(3, '只知道 ∠BOC 時的 ∠BAC', [L.b_two(96), L.b_two(84), L.b_two(126)]),
    slot(4, '直角三角形的外接圓半徑', [L.b_right(5, 12), L.b_right(9, 12), L.b_right(15, 8)]),
    slot(5, '直角三角形：由外接圓半徑求一股', [L.b_leg(29, 40), L.b_leg(37, 24), L.b_leg(10, 12)]),
    slot(6, '外心在斜邊上：求面積', [L.b_ocbc(2), L.b_ocbc(8), L.b_ocbc(10)]),
    slot(7, '等腰三角形的外接圓半徑（外心在內部）', [L.b_isoR(15, 18), L.b_isoR(17, 16), L.b_isoR(25, 14)]),
    slot(8, '等腰三角形的外接圓半徑（外心在外部）', [L.b_isoR(5, 8), L.b_isoR(17, 30), L.b_isoR(15, 24)]),
    slot(9, '直角三角形的外心到直角頂點', [L.b_median_right(26), L.b_median_right(34), L.b_median_right(50)]),
    slot(10, '直角三角形的外心與角', [L.b_right_angle(32), L.b_right_angle(25), L.b_right_angle(40)]),
]

if __name__ == '__main__':
    export('g9-3-2b', '3-2 三角形的外心、內心與重心（2）鈍角、直角、等腰三角形的外心 課後檢核', '依課本 3-2 p.151–153（例 2～4 與隨堂）自編換數字題；答案已用 SymPy 核算', SLOTS)
