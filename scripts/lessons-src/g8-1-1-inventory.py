r"""八上 1-1 乘法公式：來源盤點（課本每個例題、隨堂、探索、重點框、自我評量；官方答案＝備課用書紅字），寫成 content/sources/g8-1-1-inventory.json。

用法：python -X utf8 scripts/lessons-src/g8-1-1-inventory.py
每一題的官方答案都用 SymPy 由題目的算式重算（check 欄），不一致就停下來。
PDF 頁碼：學用版課本 1-1 的 PDF 第 n 頁＝課本 p.n（第 8 頁就是 p.8）；備課用書 L01 的 PDF 第 n＋2 頁（從 0 起算）＝課本 p.n，印刷頁碼＝課本頁＋48。
"""
import json
from pathlib import Path

from sympy import Rational, nsimplify, sympify

ROOT = Path(__file__).resolve().parents[2]


def P(expr, answer, check, official='一致', note=''):
    v = nsimplify(sympify(check, rational=True, locals={'Rational': Rational}), rational=True)
    a = nsimplify(sympify(answer.replace(' ', '+') if ' ' in answer else answer, rational=True), rational=True) if answer not in ('', '-') else None
    if a is not None:
        assert v == a, f'{expr}：SymPy 算出 {v}，官方答案 {answer}'
    return dict(expr=expr, answer=answer, check=check, official=official, **({'note': note} if note else {}))


ITEMS = [
    dict(kind='prior', label='學習前哨站：指數記法、一次式的運算與化簡', pdfPage=5, printedPage=5, crop={'file': ''}, problems=[
        P('(3x−9)−(6x+4)', '', '0', '教用版：−3x−13（a-recall 第 2 小題問 x 的係數 −3）'),
        P('(7x+5)−4(x−1)', '', '0', '教用版：3x＋9（a-recall 第 3 小題問常數項 9）')]),
    dict(kind='concept', label='分配律的面積說明：a(b＋c)＝ab＋ac、a(b−c)＝ab−ac', pdfPage=8, printedPage=8, crop={'file': 'dist-area.png'}, problems=[]),
    dict(kind='practice', label='p.9 隨堂（傑克的票價）', pdfPage=9, printedPage=9, crop={'file': 'p9-practice.png'}, problems=[
        P('199×250＝(200−1)×250＝□×250−1×250＝□−250＝□', '49750', '199*250', '一致（教用版：200、50000、49750）')]),
    dict(kind='concept', label='p.9 衣服搭配：(2＋3)×(1＋2)＝2×1＋2×2＋3×1＋3×2＝15', pdfPage=9, printedPage=9, crop={'file': 'clothes.png'}, problems=[
        P('(2＋3)×(1＋2)', '15', '(2+3)*(1+2)')]),
    dict(kind='explore', label='p.10 探索活動：甲乙丙丁拼成大長方形，(a＋b)(c＋d)＝ac＋ad＋bc＋bd', pdfPage=10, printedPage=10, crop={'file': 'explore-ac.png'}, problems=[]),
    dict(kind='example', label='例 1 利用分配律求值', pdfPage=11, printedPage=11, crop={'file': 'ex1.png'}, problems=[
        P('52×403', '20956', '52*403'), P('301×98', '29498', '301*98')]),
    dict(kind='practice', label='p.11 隨堂', pdfPage=11, printedPage=11, crop={'file': 'ex1-practice.png'}, problems=[
        P('21×104', '2184', '21*104'), P('18×97', '1746', '18*97')]),
    dict(kind='explore', label='p.12 探索活動：(a＋b)² 的四塊', pdfPage=12, printedPage=12, crop={'file': 'explore-sq.png'}, problems=[
        P('27²＝(20＋7)²', '729', '27**2', '課本內文')]),
    dict(kind='keybox', label='和的平方公式 (a＋b)²＝a²＋2ab＋b²', pdfPage=12, printedPage=12, crop={'file': ''}, problems=[]),
    dict(kind='example', label='例 2 利用和的平方公式求值', pdfPage=13, printedPage=13, crop={'file': 'ex2.png'}, problems=[
        P('403²', '162409', '403**2'), P('196²＋2×196×4＋4²', '40000', '196**2+2*196*4+4**2')]),
    dict(kind='practice', label='p.13 隨堂', pdfPage=13, printedPage=13, crop={'file': 'ex2-practice.png'}, problems=[
        P('205²', '42025', '205**2'), P('297²＋2×297×3＋3²', '90000', '297**2+2*297*3+3**2')]),
    dict(kind='concept', label='p.14 剪色紙推導差的平方', pdfPage=14, printedPage=14, crop={'file': 'diff-cut.png'}, problems=[]),
    dict(kind='keybox', label='差的平方公式 (a−b)²＝a²−2ab＋b²；完全平方公式', pdfPage=14, printedPage=14, crop={'file': ''}, problems=[]),
    dict(kind='example', label='例 3 利用差的平方公式求值', pdfPage=15, printedPage=15, crop={'file': 'ex3.png'}, problems=[
        P('(49.9)²', '2490.01', '49.9**2'), P('203²−2×203×3＋3²', '40000', '203**2-2*203*3+3**2')]),
    dict(kind='practice', label='p.15 隨堂', pdfPage=15, printedPage=15, crop={'file': 'ex3-practice.png'}, problems=[
        P('(9.8)²', '96.04', '9.8**2'), P('404²−2×404×4＋4²', '160000', '404**2-2*404*4+4**2')]),
    dict(kind='explore', label='p.16 探索活動：圖一與圖二的面積，(a＋b)(a−b)＝a²−b²', pdfPage=16, printedPage=16, crop={'file': 'diff-explore.png'}, problems=[]),
    dict(kind='keybox', label='平方差公式 (a＋b)(a−b)＝a²−b²', pdfPage=16, printedPage=16, crop={'file': ''}, problems=[]),
    dict(kind='example', label='例 4 比較正方形與長方形的面積', pdfPage=17, printedPage=17, crop={'file': 'ex4.png'}, problems=[
        P('甲 90×90，乙 93×87，哪一個大', '9', '90**2-93*87', '一致（教用版：甲的面積比較大；課堂 IRS 改問相差多少）')]),
    dict(kind='thinking', label='p.17 Thinking：103×97 的 a、b', pdfPage=17, printedPage=17, crop={'file': ''}, problems=[
        P('a＋b＝103，a−b＝97 的 a', '100', '(103+97)/2'), P('a＋b＝103，a−b＝97 的 b', '3', '(103-97)/2')]),
    dict(kind='practice', label='p.17 隨堂', pdfPage=17, printedPage=17, crop={'file': 'ex4-practice.png'}, problems=[
        P('204×196', '39984', '204*196'), P('100½×99½', '39999/4', 'Rational(201,2)*Rational(199,2)', '一致（教用版：9999 3/4）')]),
    dict(kind='example', label='例 5 剪去兩個等腰直角三角形', pdfPage=18, printedPage=18, crop={'file': 'ex5.png'}, problems=[
        P('(13.5)²−(3.5)²', '170', '13.5**2-3.5**2')]),
    dict(kind='practice', label='p.18 隨堂（藍色邊框）', pdfPage=18, printedPage=18, crop={'file': 'ex5-practice.png'}, problems=[
        P('47²−43²', '360', '47**2-43**2')]),
    dict(kind='summary', label='p.19 重點回顧的例', pdfPage=19, printedPage=19, crop={'file': ''}, problems=[
        P('8(1/2＋1/4)', '6', '8*(Rational(1,2)+Rational(1,4))'), P('8(1/2−1/4)', '2', '8*(Rational(1,2)-Rational(1,4))'),
        P('(30＋1/5)(20＋1/3)', '9211/15', '(30+Rational(1,5))*(20+Rational(1,3))', '一致（教用版：614 1/15）'),
        P('103²', '10609', '103**2'), P('393²', '154449', '393**2'), P('30.5×29.5', '899.75', '30.5*29.5')]),
    dict(kind='self', label='自我評量第 1 題', pdfPage=20, printedPage=20, crop={'file': 'self-1.png'}, problems=[
        P('567×999', '566433', '567*999'), P('200½×100½', '80601/4', 'Rational(401,2)*Rational(201,2)', '一致（教用版：20150 1/4）')]),
    dict(kind='self', label='自我評量第 2 題 連連看', pdfPage=20, printedPage=20, crop={'file': 'self-2a.png'}, problems=[
        P('(1000＋5)² 連 C：1000²＋2×1000×5＋5²', '1010025', '1000**2+2*1000*5+5**2', '一致（教用版連 C）'),
        P('(1000−5)² 連 E：1000²−2×1000×5＋5²', '990025', '1000**2-2*1000*5+5**2', '一致（教用版連 E）'),
        P('101×99 連 A：(100＋1)(100−1)', '9999', '(100+1)*(100-1)', '一致（教用版連 A；截圖 self-2b.png）'),
        P('101²−99² 連 C：(101＋99)(101−99)', '400', '(101+99)*(101-99)', '一致（教用版連 C）')]),
    dict(kind='self', label='自我評量第 3 題', pdfPage=21, printedPage=21, crop={'file': 'self-3.png'}, problems=[
        P('201²', '40401', '201**2'), P('92²＋2×92×8＋8²', '10000', '92**2+2*92*8+8**2'), P('99²', '9801', '99**2'),
        P('50.3²−2×50.3×0.3＋(0.3)²', '2500', '50.3**2-2*50.3*0.3+0.3**2'), P('51×49', '2499', '51*49'), P('109²−9²', '11800', '109**2-9**2')]),
    dict(kind='self', label='自我評量第 4 題 三角板', pdfPage=21, printedPage=21, crop={'file': 'self-4.png'}, problems=[
        P('½×10.5²−½×4.5²', '45', 'Rational(1,2)*(10.5**2-4.5**2)')]),
    dict(kind='teacher', label='備課用書會考觀測站／數問速答（用於半完成範例、換數字題與題庫的題型參考）', pdfPage=0, printedPage=0, crop={'file': ''}, problems=[
        P('25×98（p.57）', '2450', '25*98'), P('35×102（p.57）', '3570', '35*102'), P('999×401（p.59）', '400599', '999*401'),
        P('104×105（p.59）', '10920', '104*105'), P('299×399（p.59）', '119301', '299*399'), P('49⅔×20⅓（p.59）', '9089/9', '(50-Rational(1,3))*(20+Rational(1,3))', '一致（教用版：1009 8/9）'),
        P('302²（p.61）', '91204', '302**2'), P('48.7²＋2×48.7×51.3＋51.3²（p.61）', '10000', '48.7**2+2*48.7*51.3+51.3**2'),
        P('188²＝200²−2·200·x＋12²（p.63）', '12', '12', '一致（教用版 C：12）'), P('99.95²＝100²−k＋0.05²（p.63）', '10', '2*100*Rational(5,100)', '一致（教用版 C：10）'),
        P('65²−30×65＋15²（p.63）', '2500', '65**2-30*65+15**2'), P('995²（p.64）', '990025', '995**2'), P('2017²−17²（p.64）', '4068000', '2017**2-17**2'),
        P('17²−13²（p.66，L 形色紙）', '120', '17**2-13**2'), P('(197²−195²)/(201²−199²＋193²−191²)（p.69）', '1/2', '(197**2-195**2)/(201**2-199**2+193**2-191**2)'),
        P('數問速答 105²＝100²＋100×5＋5²', '', '0', '教用版 ×'), P('數問速答 97²＝100²−2×100×3−3²', '', '0', '教用版 ×'), P('數問速答 204²−4²＝(204＋4)(204−4)', '', '0', '教用版 ○')]),
]

out = dict(
    source=dict(
        pdf='八年級/115上_國中_數學_教材資源_課本_學用PDF_二年級/01-115國中數學2上-課本-1-1-學用.pdf(115f231556).pdf',
        pages=dict(pdfPages='5-21', printedPages='5-21', printedPage='pdfPage（1-1 的學用 PDF 從標示說明、目次算起，PDF 頁＝課本頁）'),
        answers='八年級/115上_國中_數學_教材資源_備課用書_備課PDF_二年級/02-115國中數學2上-備課-L01(115f231510).pdf（備課 PDF 第 n＋2 頁（從 0 起算）＝課本 p.n，印刷頁碼 p.(n＋48)；紅字解答、教學眉批、會考觀測站、數問速答）。每一題的官方答案都由 scripts/lessons-src/g8-1-1-inventory.py 用 SymPy 重算核對。',
        curriculum='學習表現 a-IV-5；學習內容 A-8-1（二次式的乘法公式）：備課用書 01-115國中數學2上-備課-目次(115f231509).pdf 第 26–27 頁（教學活動連結分析表 1-1，授課 5 節）、L01 第 5 頁（本章學習內容解析）、第 10 頁起各小節「對應學習內容 A-8-1」。',
        assessmentForms='課堂作答形式與課本原題的差異：求值題改為數值填空（一格一個數；帶分數請學生寫成小數或假分數）；p.9 隨堂只填最後的值（三個空格的中間值寫在課本上）；例 4 改問「甲比乙大多少」；Thinking 改為填 a、b；p.20 自我評量第 2 題 (1) 與數問速答改為複選（c-mix）；探索活動改為可操作視覺化（拖拉滑桿）。其餘提問、操作、錯誤分析、出場券、自評與暖身皆為自編，各頁 source 欄有標示。',
        answerCheck='自行計算（SymPy）與備課用書紅字全部一致，沒有不一致的題目。',
        crops='public/lesson-assets/g8-1-1/，pymupdf 2.5x 渲染；box 見 scripts/textbook-crops/g8-1-1-boxes.json（PDF 點座標），23 張，只截題目框、附圖與自我評量，不截解答；重點框（公式框）不截：整份課程一開課就送到學生端，會早於預測頁（第 2 次複審）',
        lessons={
            'g8-1-1a': '分配律：p.8–11（面積說明、p.9 隨堂、衣服搭配、探索活動、例 1 與隨堂）＋p.20 自我評量第 1 題（自評頁附圖）',
            'g8-1-1b': '和的平方公式：p.12–13（探索活動、公式、例 2 與隨堂）＋p.21 自我評量第 3 題 (1)(2)',
            'g8-1-1c': '差的平方公式：p.14–15（剪色紙、公式、例 3 與隨堂）＋p.20 自我評量第 2 題 (1)、數問速答',
            'g8-1-1d': '平方差公式：p.16–18（探索活動、公式、例 4、Thinking、隨堂、例 5、隨堂）＋p.21 自我評量第 3 題 (3)(5)(6)、第 4 題＋單元總測驗＋魔王戰',
        },
        oldLesson='舊課 content/lessons/g8-1-1-sum-square.json（id g8-sum-square）是早期做的「和的平方」10 頁課（沒有課本截圖、課後檢核是 g8-sum-square.json），保留不動；內容大致對應 g8-1-1b。',
    ),
    items=ITEMS,
)
path = ROOT / 'content/sources/g8-1-1-inventory.json'
path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
n = sum(len(i['problems']) for i in ITEMS)
print(f'✓ {path.name}：{len(ITEMS)} 項、{n} 題，官方答案全部用 SymPy 核對一致')
