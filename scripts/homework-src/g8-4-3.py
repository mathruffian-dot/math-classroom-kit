r"""八上 4-3 應用問題：回家作業手寫題庫（g8-4-3a～c），每個題位 5 題。

用法：python -X utf8 scripts/homework-src/g8-4-3.py
輸出：content/homework/g8-4-3a.json … g8-4-3c.json（格式見 docs/HOMEWORK.md）

題位和課後檢核題庫（content/quizzes/g8-4-3a..c.json）一一對應：同 id、同 topic。
每個題位＝課後檢核的 3 題改成手寫題（拿掉選項，改成「求…」「列出…」）＋ 2 題新題；
課本例題、隨堂、自我評量第 1～5 題與備課用書會考觀測站的原題放進對應題位（solution 註明出處）。範圍累積：4-3(1) 只用先備與這一堂，依此類推。
路寬、邊框、水池、疊放正方形的題目附 SVG 圖（用題目自己的數字、照實際比例畫）。

核算：每一題都由 scripts/quiz-src/g8-4-3lib.py 的 word() 產生——SymPy 解出全部解、依題意篩到剛好一個、算出所求（近似值依要求四捨五入），
answer 與 solution 都由同一組數字寫出。「列出方程式」的題目，答案是整理後的方程式（SymPy 展開核對）。
同一課的作業：所有題目（不同題位之間）不可共用同一個方程式（避免同卷互給答案），build() 會檢查。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QS = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QS))


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), QS / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load('g8-4-3lib')
A, B, C = load('g8-4-3a'), load('g8-4-3b'), load('g8-4-3c')
from sympy import expand  # noqa: E402

x, rt, dec = L.x, L.rt, L.dec
DIAG = re.compile(r'下列何者|下列哪|哪一個|哪一項|何者')
GUIDE = '備課用書 01-115國中數學2上-備課-目次(115f231509).pdf p.36–37（教學活動連結分析表 4-3：學習表現 a-IV-6、n-IV-9，學習內容 A-8-6、A-8-7）'
GUIDE_P = '備課用書 05-115國中數學2上-備課-L04(115f231513).pdf'
CODES = {
    'a-IV-6': ('performance', '理解一元二次方程式及其解的意義，能以因式分解和配方法求解和驗算，並能運用到日常生活的情境解決問題。'),
    'n-IV-9': ('performance', '使用計算機計算比值、複雜的數式、小數或根式等四則運算與三角比的近似值問題，並能理解計算機可能產生誤差。'),
    'A-8-6': ('content', '一元二次方程式的意義：一元二次方程式及其解，具體情境中列出一元二次方程式。'),
    'A-8-7': ('content', '一元二次方程式的解法與應用：利用因式分解、配方法、公式解一元二次方程式；應用問題；使用計算機計算一元二次方程式根的近似值。'),
}
P6, P9 = ['a-IV-6'], ['a-IV-6', 'n-IV-9']
C6, C7, C67 = ['A-8-6'], ['A-8-7'], ['A-8-6', 'A-8-7']
EQS = {}  # 這一課作業用到的方程式（整理後）→ 題位，檢查同卷互給答案


def _reg(lid, sid, e):
    # 整節作業會混三課、弱項會抽同一題型的 3 個變式：三課所有題目（含同題位的不同變式）兩兩都不能共用方程式
    key = L.tidy(expand(e))[0]
    prev = EQS.get(key)
    assert prev is None, f'{lid}:{sid} 和 {prev} 共用方程式 {key}＝0'
    EQS[key] = f'{lid}:{sid}'


def V(stem, answer, solution, space=2, figure=None):
    assert not DIAG.search(stem), f'像選擇題：{stem}'
    out = dict(stem=stem, answer=answer, solution=solution, space=space)
    if figure:
        out['figure'] = figure
    return out


def W(p, src='', space=2):
    """應用問題 → 手寫題：寫出四個步驟與答案。"""
    a = p['answer']
    ans = (f'約 ${dec(a)}$' if p['digits'] is not None else f'${rt(a)}$') + (f' {p["unit"]}' if p['unit'] else '')
    v = V(p['stem'] + '（寫出設的未知數、方程式、解與檢查）', ans, '；'.join(p['steps']) + f'；答：{ans}' + (f'（{src}）' if src else '') + '。', space, p.get('figure'))
    v['_eq'] = p['e']
    return v


def EQ(stem, lhs, rhs, tex, why, figure=None):
    """列出方程式並整理：答案是整理後的方程式。"""
    t = L.tidy(expand(lhs - rhs))[0]
    v = V(stem, f'${tex}$，整理成 ${L.eq_tex(t)}$', f'{why}：${tex}$；展開、移項整理：${L.eq_tex(t)}$。', 1, figure)
    v['_eq'] = lhs - rhs
    return v


def REJ(p, lead, ask):
    """ask：明寫最後要寫的量（例如「單價是多少元」），不只說「題目要的答案」。"""
    r = p['rejected'][0]
    v = V(p['stem'].rsplit('。', 1)[0] + f'。{lead}列出方程式並解出 $x$。(1) 要捨去的解是多少？說明理由。(2) {ask}？',
          f'(1) 捨去 $x={rt(r)}$；(2) ${rt(p["answer"])}$ {p["unit"]}'.rstrip(), '；'.join(p['steps']) + '。', 2, p.get('figure'))
    v['_eq'] = p['e']
    return v


def DISC(p, lead):
    t = p['tidy']
    a_, b_, c_ = [t.coeff(x, k) for k in (2, 1, 0)]
    q = p['stem'].split('？')[0]
    base = q[:max(q.rfind('，'), q.rfind('。'))]
    v = V(base + f'。{lead}列出方程式並整理成 $ax^2+bx+c=0$（$a$ 為正數、係數沒有公因數），求 $b^2-4ac$。', f'${b_**2 - 4 * a_ * c_}$',
          f'{p["steps"][0]}：{p["steps"][1]}，{p["steps"][2]}；$b^2-4ac={rt(b_**2)}-4\\times{a_}\\times({c_})={b_**2 - 4 * a_ * c_}$。', 1, p.get('figure'))
    v['_eq'] = p['e']
    return v


def INT(p):
    n = int(p['value'] // 1)
    stem = p['stem'].split('（可用計算機')[0].replace('約多少', '是多少').replace('約是多少', '是多少')
    a2 = L.dec(L.rnd(p['value'], 2))
    v = V(stem + ' 用計算機求出它的近似值（四捨五入到小數點後第二位），並寫出它介於哪兩個連續整數之間。', f'約 ${a2}$，介於 ${n}$ 和 ${n + 1}$ 之間',
          '；'.join(p['steps']) + f'；介於 ${n}$ 和 ${n + 1}$ 之間。', 2, p.get('figure'))
    v['_eq'] = p['e']
    return v


def pay_eq(item, unit, k, rel, paid, change):
    s = '-' if rel == 'less' else '+'
    cnt = x - k if rel == 'less' else x + k
    assert L.word('t', x * cnt, paid - change, lambda r: r > 0 and cnt.subs(x, r) > 0, x, '')['kept'].is_integer, item  # 交易做得到
    return EQ(rf'買{item}的數量比單價{"少" if rel == "less" else "多"} ${k}$，付了 ${paid}$ 元並找回 ${change}$ 元。設單價 $x$ 元，列出方程式並整理成 $x^2+bx+c=0$ 的形式。',
              x * cnt, paid - change, rf'x(x{s}{k})={paid}-{change}', rf'數量 $(x{s}{k})$ {unit}，總價＝單價×數量＝實付金額')


def road_eq(W_, H, Ar, real):
    assert (W_ - real) * (H - real) == Ar and 0 < real < H  # 題目給的面積對應一個合理的路寬
    return EQ(rf'長 ${W_}$ 公尺、寬 ${H}$ 公尺的長方形草地內，開闢一條路寬 $x$ 公尺的十字形道路，剩下的草地面積是 ${Ar}$ 平方公尺。列出方程式並整理成 $x^2+bx+c=0$ 的形式（不用解）。',
              (W_ - x) * (H - x), Ar, rf'({W_}-x)({H}-x)={Ar}', '道路移到邊上，草地拼成長方形', L.svg_roads(W_, H, real))


def fee_eq(item, P, N, m, x0):
    assert 0 < x0 < P
    Rv = (P - x0) * (N + m * x0)  # 收入由實際降價 x0 元反算，題目說的交易做得到
    return EQ(rf'{item}一個賣 ${P}$ 元，每天可賣 ${N}$ 個；每降價 $1$ 元，每天多賣 ${m}$ 個。設降價 $x$ 元，每天的總收入是 ${Rv}$ 元，列出方程式並整理成 $x^2+bx+c=0$ 的形式（不用解）。',
              (P - x) * (N + m * x), Rv, rf'({P}-x)({N}+{m}x)={Rv}', rf'售價 $({P}-x)$ 元、賣出 $({N}+{m}x)$ 個，收入＝售價×數量')


def golden_eq(H):
    return EQ(rf'黃金比例身材是指「全身長：下半身長＝下半身長：上半身長」。身高 ${H}$ 公分、擁有黃金比例身材的人，設下半身長 $x$ 公分，列出方程式並整理成 $x^2+bx+c=0$ 的形式（不用解）。',
              H * (H - x), x**2, rf'{H}({H}-x)=x^2', rf'上半身長 $({H}-x)$，${H}:x=x:({H}-x)$，外項乘積＝內項乘積')


SRC = '課本 4-3 '
A_SLOTS = [
    ('q1', 0, P6, C6, [pay_eq('筆記本', '本', 6, 'less', 500, 25), pay_eq('彩色筆', '枝', 4, 'more', 400, 80), pay_eq('貼紙', '張', 2, 'less', 400, 40),
                       pay_eq('自動鉛筆', '枝', 4, 'more', 150, 10), pay_eq('卡片', '張', 5, 'less', 150, 24)]),
    ('q2', 2, P6, C7, [W(A.pay('原子筆', '枝', 3, 'less', 200, 20)), W(A.pay('鉛筆', '枝', 5, 'less', 100, 16, '小美')), W(A.pay('橡皮擦', '個', 2, 'more', 100, 1, '小華')),
                       W(A.pay('原子筆', '枝', 4, 'less', 120, 3, '艾美'), SRC + 'p.180 例 1'), W(A.pay('便條紙', '本', 2, 'less', 50, 15))]),
    ('q3', 1, P6, C7, [REJ(A.pay('膠帶', '捲', 7, 'less', 200, 2, '阿明'), '設單價 $x$ 元，', '膠帶每捲賣多少元'), REJ(A.mult(2, 3, 90, '妹妹', '姊姊', 'small'), '設妹妹有 $x$ 元，', '妹妹身上有多少元'),
                       REJ(A.twonum(1, 4, 96, 'small'), '設較小的數為 $x$，', '較小的正整數是多少'), REJ(A.pay('水彩', '盒', 9, 'less', 100, 10, '小青'), '設單價 $x$ 元，', '水彩每盒賣多少元'),
                       REJ(A.twonum(1, 5, 66, 'small'), '設較小的數為 $x$，', '較小的正整數是多少')]),
    ('q4', 2, P6, C7, [W(A.twonum(1, 6, 112, 'big')), W(A.twonum(1, 7, 120, 'big')), W(A.twonum(1, 9, 136, 'big')), W(A.twonum(1, 2, 168, 'big')), W(A.twonum(1, 9, 90, 'big'))]),
    ('q5', 2, P6, C7, [W(A.twonum(-1, 4, 117, 'small')), W(A.twonum(-1, 5, 126, 'small')), W(A.twonum(-1, 8, 128, 'small')),
                       W(A.twonum(-1, 3, 180, 'small'), SRC + 'p.181 隨堂，兩數為 −15、−12'), W(A.twonum(-1, 5, 84, 'small'))]),
    ('q6', 2, P6, C7, [W(A.consec(1, '連續正整數', 590, 1, 'max')), W(A.consec(1, '連續正整數', 302, 1, 'max')), W(A.consec(1, '連續正整數', 677, 1, 'min')),
                       W(A.consec(1, '連續正整數', 434, 1, 'max'), SRC + 'p.181 例 2，三數為 11、12、13'), W(A.consec(1, '連續負整數', 50, -1, 'min'))]),
    ('q7', 2, P6, C7, [W(A.consec(2, '連續正偶數', 980, 1, 'max')), W(A.consec(2, '連續正奇數', 83, 1, 'min')), W(A.consec(2, '連續負偶數', 776, -1, 'max')),
                       W(A.consec(2, '連續正偶數', 200, 1, 'max'), SRC + 'p.186 自我評量第 2 題，三數為 6、8、10'), W(A.consec(2, '連續正奇數', 371, 1, 'max'))]),
    ('q8', 2, P6, C7, [W(A.age(30, 1)), W(A.age(56, 2)), W(A.age(20, 2)), W(A.age(42, 3), SRC + 'p.186 自我評量第 1 題，爸爸 46 歲'), W(A.age(72, 2))]),
    ('q9', 2, P6, C7, [W(A.mult(2, -1, 91, '弟弟', '哥哥', 'big')), W(A.mult(3, 1, 80, '小芳', '小安', 'small')), W(A.mult(4, -3, 126, '小玉', '小傑', 'big')),
                       W(A.mult(3, 2, 85, '安琪', '傑克', 'small'), SRC + 'p.180 隨堂，傑克 17 元'), W(A.mult(2, -3, 104, '小明', '小強', 'big'))]),
    ('q10', 2, P6, C7, [W(A.sqmul(3, 28)), W(A.sqmul(5, 36)), W(A.sqmul(2, 48)), W(A.sqmul(4, 21)), W(A.sqmul(2, 15))]),
]
B_SLOTS = [
    ('q1', 0, P6, C6, [road_eq(40, 25, 814, 3), road_eq(36, 20, 612, 2), road_eq(50, 30, 1196, 4), road_eq(45, 25, 800, 5), road_eq(32, 24, 560, 4)]),
    ('q2', 2, P6, C7, [W(B.cross(30, 18, 448, 2)), W(B.cross(40, 24, 720, 4)), W(B.cross(26, 20, 391, 3)), W(B.cross(24, 12, 189, 3), SRC + 'p.182 隨堂'),
                       W(B.cross(35, 25, 651, 4), GUIDE_P + ' p.264 會考觀測站')]),
    ('q3', 2, P6, C7, [W(B.multi(30, 20, 2, 1, 408, 3, 'grid')), W(B.multi(26, 20, 3, 3, 280, 2, 'border')), W(B.multi(24, 18, 1, 2, 308, 2, 'grid')),
                       W(B.multi(20, 16, 3, 3, 140, 2, 'border'), SRC + 'p.182 例 3（花圃占 7/16，即 140 平方公尺）'), W(B.multi(40, 25, 1, 2, 798, 2, 'grid'))]),
    ('q4', 2, P6, C7, [W(B.frame(20, 14, 160, 2, True)), W(B.frame(20, 15, 546, 3, False)), W(B.frame(30, 24, 432, 3, True)), W(B.frame(16, 10, 72, 2, True)), W(B.frame(12, 8, 192, 2, False))]),
    ('q5', 2, P6, C7, [W(B.pool_half(4, 2, 'long')), W(B.pool_half(6, 3, 'short')), W(B.pool_half(8, 4, 'long')),
                       W(B.pool_half(2, 1, 'long'), SRC + 'p.186 自我評量第 3 題，長 8 公尺、寬 6 公尺'), W(B.pool_half(12, 6, 'short'))]),
    ('q6', 1, P6, C6, [fee_eq('飯糰', 30, 100, 5, 4), fee_eq('鬆餅', 50, 40, 4, 5), fee_eq('奶茶', 45, 80, 2, 5), fee_eq('麵包', 35, 60, 4, 5), fee_eq('飲料', 50, 100, 10, 8)]),
    ('q7', 1, P6, C7, [W(B.fee('禮盒', 120, 20, 2, 60, 6000, 'price')), W(B.fee('便當', 60, 30, 3, 25, 3000, 'price')), W(B.fee('雨傘', 200, 50, 1, 100, 13600, 'price', '把', '每週')),
                       W(B.fee('神祕福袋', 100, 30, 10, 50, 11700, 'price', '個', '每小時'), SRC + 'p.183 例 4'), W(B.fee('杯子', 50, 40, 2, 30, 2208, 'price'))]),
    ('q8', 1, P6, C7, [W(B.group(20, 1500, 50, 31250, '參加', '人', '畢業旅行')), W(B.group(40, 260, 5, 10580, '被訂購', '個', '紀念品團購')), W(B.group(30, 460, 20, 12600, '參加', '人', '戶外教學')),
                       W(B.group(30, 5000, 100, 160000, '參加', '人', '旅行社的墾丁三天兩夜旅遊'), SRC + 'p.183 隨堂'),
                       W(B.group(32, 400, 10, 12960, '被買走', '個', '收納盒一次採購'), SRC + 'p.187 自我評量第 4 題')]),
    ('q9', 2, P6, C7, [REJ(B.cross(34, 22, 589, 3), '設路寬 $x$ 公尺，', '路寬是多少公尺'), REJ(B.multi(30, 24, 2, 2, 352, 4, 'grid'), '設路寬 $x$ 公尺，', '路寬是多少公尺'), REJ(B.frame(18, 12, 160, 1, True), '設四周寬 $x$ 公尺，', '四周土地的寬是多少公尺'),
                       REJ(B.cross(44, 26, 1008, 2), '設路寬 $x$ 公尺，', '路寬是多少公尺'), REJ(B.frame(22, 16, 160, 3, True), '設四周寬 $x$ 公尺，', '四周土地的寬是多少公尺')]),
    ('q10', 1, P6, C7, [W(B.fee('蛋塔', 90, 40, 4, 40, 6400, 'qty')), W(B.fee('披薩', 150, 60, 2, 80, 13000, 'qty', '片')), W(B.fee('果汁', 40, 100, 10, 20, 5250, 'qty', '瓶')),
                        W(B.fee('餅乾', 80, 50, 5, 30, 7480, 'qty', '包')), W(B.fee('蛋糕', 120, 40, 2, 50, 8000, 'qty'))]),
]
C_SLOTS = [
    ('q1', 0, P9, C7, [DISC(C.area(5, 30, 1), '設寬 $x$ 公分，'), DISC(C.golden(120), '設下半身長 $x$ 公分，'), DISC(C.sqmul(4, 7, 2), '設這個數為 $x$，'),
                       DISC(C.area(4, 20, 1), '設寬 $x$ 公分，'), DISC(C.golden(135), '設下半身長 $x$ 公分，')]),
    ('q2', 1, P9, C7, [W(C.golden(150)), W(C.golden(165)), W(C.golden(175)), W(C.golden(180), SRC + 'p.184 例 5'), W(C.golden(145))]),
    ('q3', 1, P9, C7, [W(C.shoes(162, 98)), W(C.shoes(170, 102)), W(C.shoes(156, 93)), W(C.shoes(150, 90), SRC + 'p.184 隨堂，精確值 −60＋30√5'), W(C.shoes(172, 104))]),
    ('q4', 1, P9, C7, [W(C.area(4, 30, 1)), W(C.area(6, 50, 2)), W(C.area(2, 10, 1)), W(C.area(5, 32, 1)), W(C.area(2, 30, 2))]),
    ('q5', 1, P9, C7, [W(C.squares(4)), W(C.squares(6, 2)), W(C.squares(3)), W(C.squares(2), SRC + 'p.187 自我評量第 5 題，精確值 (−1＋√5) 公分'), W(C.squares(8, 2))]),
    ('q6', 1, P9, C7, [W(C.sqmul(4, 3, 2)), W(C.sqmul(6, 1, 1)), W(C.sqmul(3, 2, 2)), W(C.sqmul(2, 4, 2)), W(C.sqmul(5, 5, 1))]),
    ('q7', 1, P9, C7, [INT(C.area(7, 40, 2)), INT(C.sqmul(3, 5, 2)), INT(C.golden(130)), INT(C.area(9, 30, 2)), INT(C.sqmul(7, 3, 2))]),
    ('q8', 0, P6, C6, [golden_eq(140), golden_eq(168), golden_eq(176), golden_eq(144), golden_eq(154)]),
    ('q9', 1, P9, C7, [W(C.right_tri(3, 10)), W(C.right_tri(1, 8)), W(C.right_tri(4, 12)), W(C.right_tri(3, 12)), W(C.right_tri(1, 10))]),
    ('q10', 1, P9, C7, [W(C.square_side(50)), W(C.square_side(30)), W(C.square_side(72, 1)), W(C.square_side(80)), W(C.square_side(120))]),
]

ITEM_LINKS = {
    'g8-4-3a': {'a-recall': [[], ['q2'], []], 'a-steps': [['q3'], ['q3']], 'a-ex1-practice': [['q9'], ['q9'], ['q9']], 'a-ex2-practice': [['q5'], ['q5'], ['q4']],
                'a-mix': [['q8'], ['q7'], ['q2']]},
    'g8-4-3b': {'b-recall': [['q2'], [], ['q6']], 'b-ex3-practice': [['q2'], ['q5'], ['q2']], 'b-ex4-practice': [['q8'], ['q8'], ['q8']]},
    'g8-4-3c': {'c-recall': [['q1'], [], []], 'c-calc': [['q10'], ['q6']], 'c-ex5-practice': [['q3'], ['q5'], ['q3']], 'c-mix': [['q6'], [], ['q4']]},
}
LESSONS = [
    ('g8-4-3a', '4-3(1) 解題步驟、支付與整數問題',
     f'八上課本 4-3 p.180–181（解題步驟、例 1、例 2 與隨堂）、p.185 重點回顧、p.186 自我評量第 1、2 題；{GUIDE}；{GUIDE_P} 第 43–44、48–49 頁',
     A_SLOTS,
     {'a-recall': ['q2'], 'a-predict': ['q3'], 'a-steps': ['q3'], 'a-price': ['q2'], 'a-ex1': ['q2'], 'a-ex1-faded': ['q2'], 'a-ex1-practice': ['q9'],
      'a-consec': ['q6'], 'a-ex2': ['q6'], 'a-ex2-faded': ['q6'], 'a-ex2-practice': ['q5', 'q4'], 'a-mix': ['q8', 'q7', 'q2'], 'a-error': ['q2'], 'a-exit': ['q3']}),
    ('g8-4-3b', '4-3(2) 路寬與收費問題',
     f'八上課本 4-3 p.182–183（例 3、例 4 與隨堂）、p.186–187 自我評量第 3、4 題；{GUIDE}；{GUIDE_P} 第 45–46、49–50 頁（會考觀測站 p.264–265）',
     B_SLOTS,
     {'b-recall': ['q2', 'q6'], 'b-predict': ['q1'], 'b-road': ['q2'], 'b-ex3': ['q3'], 'b-ex3-faded': ['q3'], 'b-ex3-practice': ['q2', 'q5'], 'b-fee': ['q7'],
      'b-ex4': ['q7'], 'b-ex4-faded': ['q7'], 'b-ex4-practice': ['q8'], 'b-error': ['q1']}),  # b-exit 兩小題考不同能力，無法從一次作答判斷弱項，只算整體
    ('g8-4-3c', '4-3(3) 利用計算機求解的近似值',
     f'八上課本 4-3 p.184（例 5、計算機按鍵與隨堂）、p.187 自我評量第 5 題；{GUIDE}；{GUIDE_P} 第 47、50 頁',
     C_SLOTS,
     {'c-recall': ['q1'], 'c-predict': ['q2'], 'c-golden': ['q2'], 'c-ex5': ['q2'], 'c-calc': ['q10', 'q6'], 'c-ex5-faded': ['q2'], 'c-ex5-practice': ['q3', 'q5'],
      'c-mix': ['q6', 'q4'], 'c-error': ['q2'], 'c-exit': ['q4']}),
]


def build():
    total = 0
    for lid, title, source, slots, acts in LESSONS:
        quiz = json.loads((ROOT / 'content/quizzes' / f'{lid}.json').read_text(encoding='utf8'))
        topics = {s['id']: s['topic'] for s in quiz['slots']}
        assert [s[0] for s in slots] == list(topics), f'{lid}：題位和課後檢核不一致'
        used_p = sorted({c for s in slots for c in s[2]}, key=list(CODES).index)
        used_c = sorted({c for s in slots for c in s[3]}, key=list(CODES).index)
        out_slots = []
        for sid, obj, perf, cont, variants in slots:
            assert len(variants) >= 5, f'{lid} {sid} 只有 {len(variants)} 題'
            stems = [v['stem'] for v in variants]
            assert len(set(stems)) == len(stems), f'{lid} {sid} 有重複的題目'
            for v in variants:
                _reg(lid, sid, v.pop('_eq'))
            total += len(variants)
            out_slots.append(dict(id=sid, topic=topics[sid], objective=obj, performance=perf, content=cont, variants=variants))
        out = dict(lessonId=lid, section='8-4-3', title=title, source=source,
                   curriculum=dict(performance=[dict(code=c, text=CODES[c][1]) for c in used_p],
                                   content=[dict(code=c, text=CODES[c][1]) for c in used_c]),
                   slots=out_slots, links=dict(activities=acts, items={k: v for k, v in ITEM_LINKS[lid].items() if any(v)}))
        path = ROOT / 'content/homework' / f'{lid}.json'
        path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'✓ {lid}：{len(slots)} 個題型、{sum(len(s[4]) for s in slots)} 題 → content/homework/{lid}.json')
    print(f'{total} 題全部一致（答案與詳解由 SymPy 算出；三課所有題目兩兩沒有共用方程式）')


if __name__ == '__main__':
    build()
