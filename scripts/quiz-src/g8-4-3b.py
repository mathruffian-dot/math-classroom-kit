r"""4-3(2) 路寬與收費問題：課後形成性評量題庫（10 個題位 × 3 題換數字，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g8-4-3b.py
範圍：4-3(1)（四步驟、檢查合理性）＋這一堂：路寬問題（等寬道路平移到邊上，剩下的土地拼成長方形；十字形道路、
多條道路、四周等寬的邊框或水池、自評 3 型的水池）、收費問題（降價 x 元：售價 P−x、數量 N＋mx，收入＝售價×數量；
售價不得低於成本；超過預定人數或個數，每多 1 個每個減價）。方程式都能用整數係數分解（含重根），不出計算機近似值（4-3(3)）。
路寬題一律附圖（照題目的長寬與實際路寬等比例畫，所求標 x）。
誘答選項：被捨去的解、算成降價或增加的數量、少算一條路、忘了加回重疊的正方形。
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quizlib import export, slot, value, with_figure  # noqa: E402

_s = importlib.util.spec_from_file_location('g843lib', HERE / 'g8-4-3lib.py')
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)
x, rt, R = L.x, L.rt, L.R


# ───────── 路寬 ─────────
def cross(W, H, A, real):
    p = L.word(rf'長 ${W}$ 公尺、寬 ${H}$ 公尺的長方形草地內，開闢一條等寬的十字形道路（與草地的長、寬平行），剩下的草地面積是 ${A}$ 平方公尺。路寬是多少公尺？',
               (W - x) * (H - x), A, lambda r: 0 < r < min(W, H), x, rf'({W}-x)({H}-x)={A}',
               setup='設路寬 $x$ 公尺，道路移到邊上，草地拼成長 $(' + f'{W}-x' + ')$、寬 $(' + f'{H}-x' + ')$ 的長方形', unit='公尺', why=f'路寬比草地的寬 {H} 公尺還大')
    p['figure'] = L.svg_roads(W, H, real)
    assert p['kept'] == real
    return p


def cross_v(W, H, A, real):
    p = cross(W, H, A, real)
    wrong = R(W * H - A, W + H)  # 忘了加回重疊的正方形
    return L.as_value(p, [p['rejected'][0], wrong, 2 * real, real + 1])


def multi(W, H, nv, nh, A, real, layout):
    wl, hl = (f'{W}-{nv}x' if nv > 1 else f'{W}-x'), (f'{H}-{nh}x' if nh > 1 else f'{H}-x')
    what = '如圖，' + (f'在長 ${W}$ 公尺、寬 ${H}$ 公尺的長方形土地上開闢等寬的道路（直的 ${nv}$ 條、橫的 ${nh}$ 條）')
    p = L.word(what + rf'，剩下的土地面積是 ${A}$ 平方公尺。路寬是多少公尺？',
               (W - nv * x) * (H - nh * x), A, lambda r: r > 0 and W - nv * r > 0 and H - nh * r > 0, x, rf'({wl})({hl})={A}',
               setup=rf'設路寬 $x$ 公尺，直的 ${nv}$ 條、橫的 ${nh}$ 條都移到邊上，剩下的拼成長 $({wl})$、寬 $({hl})$ 的長方形', unit='公尺', why='道路總寬比土地還大')
    p['figure'] = L.svg_roads(W, H, real, nv, nh, layout)
    assert p['kept'] == real
    return p


def multi_v(W, H, nv, nh, A, real, layout):
    p = multi(W, H, nv, nh, A, real, layout)
    wrong = R(W * H - A, nv * H + nh * W)  # 只扣道路面積、忘了加回重疊
    return L.as_value(p, [p['rejected'][0], wrong, real + 1, 2 * real])


def frame(W, H, A, real, inner):
    if inner:
        stem = rf'長 ${W}$ 公尺、寬 ${H}$ 公尺的長方形土地中間挖一個長方形水池，水池四周剩下的土地寬度都相等，水池面積是 ${A}$ 平方公尺。四周土地的寬是多少公尺？'
        p = L.word(stem, (W - 2 * x) * (H - 2 * x), A, lambda r: r > 0 and H - 2 * r > 0, x, rf'({W}-2x)({H}-2x)={A}',
                   setup=rf'設四周寬 $x$ 公尺，水池長 $({W}-2x)$、寬 $({H}-2x)$', unit='公尺', why='水池的寬變成負的')
        p['figure'] = L.svg_frame(W, H, real, inner=True, unit='公尺', inner_label='水池')
    else:
        stem = rf'長 ${W}$ 公分、寬 ${H}$ 公分的照片四周加上等寬的相框，加框後的總面積是 ${A}$ 平方公分。相框的寬是多少公分？'
        p = L.word(stem, (W + 2 * x) * (H + 2 * x), A, lambda r: r > 0, x, rf'({W}+2x)({H}+2x)={A}',
                   setup=rf'設相框寬 $x$ 公分，加框後長 $({W}+2x)$、寬 $({H}+2x)$', unit='公分', why='寬度不能是負數')
        p['figure'] = L.svg_frame(W, H, real, inner=False, unit='公分', inner_label='照片', outer_label=f'總面積 {A} 平方公分')
    assert p['kept'] == real
    return p


def frame_v(W, H, A, real, inner):
    p = frame(W, H, A, real, inner)
    return L.as_value(p, [p['rejected'][0], real + 1, real * 2, -p['rejected'][0]])


def pool_half(k, d, ask):
    big = x + k
    pool = (x + k - 2 * d) * (x - 2 * d)
    pl = 'x' if k == 2 * d else f'({L.lin(1, k - 2 * d)})'
    p = L.word(rf'長方形土地的長比寬多 ${k}$ 公尺，中間挖一個長方形水池，水池四周剩下的土地都是 ${d}$ 公尺寬。若水池面積和剩下土地的面積相等，原土地的{"長" if ask == "long" else "寬"}是多少公尺？',
               pool, x * big - pool, lambda r: r - 2 * d > 0, big if ask == 'long' else x, rf'{pl}({L.lin(1, -2 * d)})=x(x+{k})-{pl}({L.lin(1, -2 * d)})',
               setup=rf'設寬 $x$ 公尺，長 $(x+{k})$；水池長 ${pl}$、寬 $({L.lin(1, -2 * d)})$', unit='公尺', why='水池的寬不能是 0 或負數')
    p['figure'] = L.svg_pool_half(k, d, p['kept'])
    return p


def pool_half_v(k, d, ask):
    p = pool_half(k, d, ask)
    other = p['kept'] if ask == 'long' else p['kept'] + k
    return L.as_value(p, [other, p['kept'] - 2 * d, p['answer'] + 2 * d, 0])


def road_eq(W, H, A, real):
    assert (W - real) * (H - real) == A and 0 < real < H  # 題目給的面積真的對應一個合理的路寬
    return L.as_eq_choice(
        rf'長 ${W}$ 公尺、寬 ${H}$ 公尺的長方形草地內，開闢一條路寬 $x$ 公尺的十字形道路，剩下的草地面積是 ${A}$ 平方公尺。可以列出哪一個方程式？',
        (W - x) * (H - x), A,
        [(rf'({W}-x)({H}-x)={A}', (W - x) * (H - x), A), (rf'{W * H}-{W}x-{H}x={A}', W * H - (W + H) * x, A),
         (rf'({W}-2x)({H}-2x)={A}', (W - 2 * x) * (H - 2 * x), A), (rf'({W}-x)({H}-x)={W * H}-{A}', (W - x) * (H - x), W * H - A)],
        rf'道路移到邊上，草地拼成長 $({W}-x)$、寬 $({H}-x)$ 的長方形：$({W}-x)({H}-x)={A}$。寫成 ${W * H}-{W}x-{H}x$ 的話，中間重疊的正方形扣了兩次，要加回 $x^2$。',
        figure=L.svg_roads(W, H, real))


# ───────── 收費 ─────────
def fee(item, P, N, m, C, Rv, ask, unit='個', per='每天'):
    price, qty = P - x, N + m * x
    mx = 'x' if m == 1 else f'{m}x'
    want = {'price': price, 'qty': qty, 'cut': x}[ask]
    q = {'price': f'{item}的售價是多少元？', 'qty': f'{per}賣出多少{unit}？', 'cut': '降價多少元？'}[ask]
    p = L.word(rf'{item}一{unit}賣 ${P}$ 元，{per}可賣 ${N}$ {unit}；每降價 $1$ 元，{per}多賣 ${m}$ {unit}。成本一{unit} ${C}$ 元，售價不得低於成本。若{per}的總收入是 ${Rv}$ 元，{q}',
                  price * qty, Rv, lambda r: r >= 0 and P - r >= C, want, rf'({P}-x)({N}+{mx})={Rv}',
                  setup=rf'設降價 $x$ 元，售價 $({P}-x)$ 元、賣出 $({N}+{mx})$ {unit}', unit={'price': '元', 'qty': unit, 'cut': '元'}[ask], why='售價低於成本')
    assert p['kept'].is_integer and p['kept'] > 0, p['stem']
    return p


def fee_v(*a, **k):
    p = fee(*a, **k)
    P, N, m = a[1], a[2], a[3]
    k0, r = p['kept'], p['rejected'][0]
    ask = a[6]
    cands = {'price': [k0, P - r, P + k0], 'qty': [k0, N + m * r, m * k0], 'cut': [P - k0, r, P - r]}[ask]
    return L.as_value(p, cands)


def fee_eq(item, P, N, m, x0):
    """收入由「實際降價 x0 元」反算（題目說的交易一定做得到，銷量是整數）。"""
    assert 0 < x0 < P and float(N + m * x0).is_integer()
    Rv = (P - x0) * (N + m * x0)
    return L.as_eq_choice(
        rf'{item}一個賣 ${P}$ 元，每天可賣 ${N}$ 個；每降價 $1$ 元，每天多賣 ${m}$ 個。設降價 $x$ 元，每天的總收入是 ${Rv}$ 元，可以列出哪一個方程式？',
        (P - x) * (N + m * x), Rv,
        [(rf'({P}-x)({N}+{m}x)={Rv}', (P - x) * (N + m * x), Rv), (rf'({P}-x)({N}+x)={Rv}', (P - x) * (N + x), Rv),
         (rf'({P}+x)({N}+{m}x)={Rv}', (P + x) * (N + m * x), Rv), (rf'({P}-{m}x)({N}+x)={Rv}', (P - m * x) * (N + x), Rv)],
        rf'降價 $x$ 元：售價 $({P}-x)$ 元；每降 $1$ 元多賣 ${m}$ 個，降 $x$ 元多賣 ${m}x$ 個，數量 $({N}+{m}x)$。收入＝售價×數量。')


def group(N0, p0, r, T, noun, unit, what):
    p = L.word(rf'{what}預定 ${N0}$ {unit}，每{unit} ${p0}$ 元；超過 ${N0}$ {unit}時，每多 $1$ {unit}，每{unit}就減少 ${r}$ 元。已知實際的{unit}數超過 ${N0}$ {unit}，總金額是 ${T}$ 元，共有多少{unit}{noun}？',
                  (N0 + x) * (p0 - r * x), T, lambda q: q > 0 and p0 - r * q > 0, N0 + x, rf'({N0}+x)({p0}-{r}x)={T}',
                  setup=rf'設多了 $x$ {unit}，共 $({N0}+x)$ {unit}，每{unit} $({p0}-{r}x)$ 元', unit=unit, why=f'不是超過 {N0} {unit}')
    assert p['kept'].is_integer, p['stem']
    # 不到 N0 時照原價收費：檢查「原價」的情況湊不出同樣的總金額（答案唯一）
    assert T % p0 != 0 or T // p0 > N0, f'{p["stem"]}：原價 {T // p0} {unit}也成立'
    return p


def group_v(*a):
    p = group(*a)
    return L.as_value(p, [p['kept'], a[0], a[0] - p['kept'] if a[0] > p['kept'] else a[0] + 2 * p['kept']])


def reject_road(p):
    r = p['rejected'][0]
    item = value(p['stem'].rsplit('。', 1)[0] + '。設寬度為 $x$ 公尺，列出方程式解出 $x$ 後，不合理、要捨去的 $x$ 是多少？',
                 r, L.npick(r, [p['kept'], -r, r - p['kept'], r + p['kept']]), L.explain(p, f'所以要捨去 $x={rt(r)}$'))
    return with_figure(item, p['figure'])


SLOTS = [
    slot(1, '路寬問題：列出方程式', [road_eq(40, 25, 814, 3), road_eq(36, 20, 612, 2), road_eq(50, 30, 1196, 4)]),
    slot(2, '十字形道路的路寬', [cross_v(30, 18, 448, 2), cross_v(40, 24, 720, 4), cross_v(26, 20, 391, 3)]),
    slot(3, '多條等寬道路的路寬', [multi_v(30, 20, 2, 1, 408, 3, 'grid'), multi_v(26, 20, 3, 3, 280, 2, 'border'), multi_v(24, 18, 1, 2, 308, 2, 'grid')]),
    slot(4, '四周等寬的邊框或水池', [frame_v(20, 14, 160, 2, True), frame_v(20, 15, 546, 3, False), frame_v(30, 24, 432, 3, True)]),
    slot(5, '水池與剩下土地面積相等', [pool_half_v(4, 2, 'long'), pool_half_v(6, 3, 'short'), pool_half_v(8, 4, 'long')]),
    slot(6, '收費問題：列出方程式', [fee_eq('飯糰', 30, 100, 5, 4), fee_eq('鬆餅', 50, 40, 4, 5), fee_eq('奶茶', 45, 80, 2, 5)]),
    slot(7, '收費問題：求售價', [fee_v('禮盒', 120, 20, 2, 60, 6000, 'price'), fee_v('便當', 60, 30, 3, 25, 3000, 'price'),
                          fee_v('雨傘', 200, 50, 1, 100, 13600, 'price', '把', '每週')]),
    slot(8, '超過預定數量的優惠', [group_v(20, 1500, 50, 31250, '參加', '人', '畢業旅行'), group_v(40, 260, 5, 10580, '被訂購', '個', '紀念品團購'),
                           group_v(30, 460, 20, 12600, '參加', '人', '戶外教學')]),
    slot(9, '路寬問題：不合理的解', [reject_road(cross(34, 22, 589, 3)), reject_road(multi(30, 24, 2, 2, 352, 4, 'grid')), reject_road(frame(18, 12, 160, 1, True))]),
    slot(10, '收費問題：賣出的數量', [fee_v('蛋塔', 90, 40, 4, 40, 6400, 'qty'), fee_v('披薩', 150, 60, 2, 80, 13000, 'qty', '片'),
                            fee_v('果汁', 40, 100, 10, 20, 5250, 'qty', '瓶')]),
]

if __name__ == '__main__':
    export('g8-4-3b', '4-3 應用問題（2）路寬與收費問題 課後檢核',
           '依課本 4-3 p.182–183、p.186–187（例 3、例 4、隨堂、自我評量第 3、4 題）自編換數字題', SLOTS)
