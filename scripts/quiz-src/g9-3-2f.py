r"""3-2(6) 重心與面積、應用：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一，每題附圖或為概念題）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-2f.py
範圍：3-2 全部：重心與三頂點連線段把面積三等分、三中線把面積六等分、直角三角形與等腰三角形的重心面積、平行四邊形中的重心、直角三角形斜邊中點同時是外心（例 12）、自我評量 5(1)。
先備：平行四邊形對角線互相平分、畢氏定理、三角形面積。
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
    slot(1, '重心分成的三塊', [L.f_third(33, 'ABG'), L.f_third(69, 'BCG'), L.f_third(96, 'ACG')]),
    slot(2, '由一小塊求整個三角形', [L.f_six(9, 'GBD'), L.f_six(2, 'AGF'), L.f_six(14, 'GCE')]),
    slot(3, '由整個三角形求一小塊', [L.f_six(78, 'GBD', 'part'), L.f_six(66, 'AGE', 'part'), L.f_six(102, 'GDC', 'part')]),
    slot(4, '直角三角形中的重心與面積', [L.f_right(5, 13), L.f_right(9, 15), L.f_right(8, 17)]),
    slot(5, '等腰三角形中的重心與面積', [L.f_iso(10, 12), L.f_iso(17, 16), L.f_iso(25, 14)]),
    slot(6, '平行四邊形中的重心（長度）', [L.f_pg_len(4), L.f_pg_len(3), L.f_pg_len(7)]),
    slot(7, '平行四邊形中的重心（面積）', [L.f_pg_area(4), L.f_pg_area(6), L.f_pg_area(2)]),
    slot(8, '直角三角形：由斜邊求 EG', [L.f_eg(30), L.f_eg(66), L.f_eg(36)]),
    slot(9, '直角三角形：由 EG 求斜邊', [L.f_eg(42, True), L.f_eg(48, True), L.f_eg(54, True)]),
    slot(10, '重心圍成的四邊形面積', [L.f_quad(6, 8), L.f_quad(10, 12), L.f_quad(9, 14)]),
]

if __name__ == '__main__':
    export('g9-3-2f', '3-2 三角形的外心、內心與重心（6）重心與面積、應用 課後檢核', '依課本 3-2 p.164–167（例 9～12 與隨堂、自我評量 5）自編換數字題；答案已用 SymPy 核算', SLOTS)
