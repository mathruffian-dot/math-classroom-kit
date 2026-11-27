r"""3-2(1) 外心的意義與性質：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2a.py
範圍：外心＝三邊中垂線的交點、到三頂點等距（外接圓）、只要作兩條中垂線、外心在銳角／直角／鈍角三角形的位置；銳角三角形用圓心角＝2 倍圓周角求 ∠BOC、∠A，外心連頂點成等腰三角形。
先備：中垂線性質與判別性質、2-2 圓心角與圓周角、三角形內角和、一元一次方程式。不用鈍角三角形的 ∠BOC 計算（3-2(2)）、內心、重心。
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
    slot(1, '外心的意義', [L.a_def('lines'), L.a_def('equal'), L.a_def('min')]),
    slot(2, '外心到頂點等距（列方程式）', [L.a_alg(4, -3, 2, 9), L.a_alg(6, -5, 2, 19), L.a_alg(7, -10, 4, 2)]),
    slot(3, '外心的位置', [L.a_pos((50, 60, 70)), L.a_pos((100, 45, 35)), L.a_pos((90, 35, 55))]),
    slot(4, '銳角三角形：由 ∠A 求 ∠BOC', [L.a_boc(58, 62), L.a_boc(72, 50), L.a_boc(46, 70)]),
    slot(5, '銳角三角形：由 ∠BOC 求 ∠A', [L.a_inv(54, 60), L.a_inv(68, 52), L.a_inv(76, 48)]),
    slot(6, '外心與等腰三角形 OAB', [L.a_iso(29), L.a_iso(24), L.a_iso(38)]),
    slot(7, '外心與 ∠OBC', [L.a_obc(56, 62), L.a_obc(64, 58), L.a_obc(48, 70)]),
    slot(8, '由 ∠AOC、∠ABO 求 ∠ACB', [L.a_acb(96, 28), L.a_acb(110, 35), L.a_acb(120, 36)]),
    slot(9, '由 ∠A、∠B 求 ∠AOB', [L.a_aob(64, 58), L.a_aob(70, 48), L.a_aob(56, 66)]),
    slot(10, '外心與外接圓的大小', [L.a_diam(7), L.a_diam(9), L.a_diam(12)]),
]

if __name__ == '__main__':
    export('g9-3-2a', '3-2 三角形的外心、內心與重心（1）外心的意義與性質 課後檢核', '依課本 3-2 p.148–150（外心性質、例 1 與隨堂、自我評量 1）自編換數字題；答案已用 SymPy 核算', SLOTS)
