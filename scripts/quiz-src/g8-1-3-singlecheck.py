r"""1-3 單選題逐選項核對（只讀檔）：每一題的每一個選項都由題目文字（與附圖標籤）重新解析、用 SymPy 判斷真假，
確認恰有一個為真、而且是標準答案（第 1 個選項）。不讀產生器的中間資料，只讀匯出的 JSON。

用法：python -X utf8 scripts/quiz-src/g8-1-3-singlecheck.py
對象：content/quizzes/g8-1-3a..f.json（180 題）、content/raids/g8-1-3f.json 的一般題（202 題）與「判斷＋理由」分析題；
課堂頁的單選題（預測題）在 g8-1-3-check.py 核對。
判斷方式：
- 計算／乘開／某一項係數／最高次項／直式的一列／第一次相減：由題幹的式子重算，選項的值相等才為真；
- 除法：「商式 …，餘式 …」選項要和 SymPy 的商式、餘式都相同；整除題看餘式是否為 0；
- 求 A、加減後整除、由等式求 A：由題幹重算 A；
- 判斷等式：選項「左式＝右式」兩邊展開相同才為真；驗算題、判斷商式餘式題另外要求餘式的次數比除式低；
- 附圖題：從 SVG 讀出標籤（缺一角長方形：下、左、缺口直邊、缺口橫邊；長方形：長、寬；相框：外長、外寬、內長、內寬）重算周長、面積；
- 文字敘述題（什麼時候停、名稱）：依課本 p.39–40 的定義逐句判斷（CONCEPT 表）。
找錯分析題的每一步、每個改法已在 g8-1-3-raid.py 產生時用 SymPy 核對（step_item），這裡只核對「判斷＋理由」題。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import Poly, cancel, div, expand

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g813polys', HERE / 'g8-1-3-polys.py')
PL = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PL)
x = PL.x
BS = chr(92)
MATH = re.compile(r'\$([^$]+)\$')


def P(s):
    return PL.parse(PL.clean(s))


def maths(t):
    return MATH.findall(t or '')


def same(a, b):
    return a is not None and b is not None and expand(a - b) == 0


def divide(n, d):
    q, r = div(Poly(n, x), Poly(d, x), domain='QQ')
    return q.as_expr(), r.as_expr()


def deg(e):
    e = expand(e)
    return Poly(e, x).degree() if e.has(x) else 0


def pair(opt):
    m = re.match(r'商式 \$([^$]+)\$，餘式 \$([^$]+)\$', opt)
    return (P(m.group(1)), P(m.group(2))) if m else None


def first_div(stem):
    m = re.search(r'\$\(([^$]+?)\)' + re.escape(BS) + r'div(?:\(([^$]+)\)| x)\$', stem)
    if not m:
        return None
    return P(m.group(1)), (P(m.group(2)) if m.group(2) else x)


def fig_labels(svg):
    return [re.sub(r'<[^>]+>', '', t).replace('−', '-') for t in re.findall(r'<text[^>]*>(.*?)</text>', svg or '')]


CONCEPT = {
    '做到餘式為 0，或餘式的次數比除式低，就停': True, '一定要做到餘式為 0 才停': False, '餘式的次數可以和除式一樣': False, '商式的項數一定和除式一樣多': False,
    '還要繼續除，直到餘式為 0': False, '還要繼續除，一直除到餘式為 0': False,
}


def truth(stem, opt, fig):
    """回傳這個選項的真假（None＝無法判斷）。"""
    ms = maths(stem)
    lab = fig_labels(fig)
    if '「不可能」是餘式' in stem:
        dv = P(re.search(r'除以 \$([^$]+)\$', stem).group(1))
        return deg(P(maths(opt)[0])) >= deg(dv)
    if '下列哪一個可能是它的餘式' in stem:
        dv = P(re.search(r'除以 \$([^$]+)\$', stem).group(1))
        return deg(P(maths(opt)[0])) < deg(dv)
    if '下列哪一個除法是整除' in stem:
        n, d = first_div(opt)
        return divide(n, d)[1] == 0
    if '下列哪一組正確' in stem:
        n, d = first_div(stem)
        q, r = pair(opt)
        return same(d * q + r, n) and (r == 0 or deg(r) < deg(d))
    if '下列哪一個等式可以驗算這個結果' in stem:
        lhs, rhs = maths(opt)[0].split('=')
        return same(P(lhs), P(rhs))
    if '下列哪一個計算正確' in stem or '下列哪一個等式成立' in stem:
        lhs, rhs = maths(opt)[0].split('=')
        return same(P(lhs), P(rhs))
    if '的直式除法中，下列敘述何者正確' in stem:
        n, d = first_div(stem)
        q, r = divide(n, d)
        m = re.match(r'(商式|除式|被除式|餘式)是 \$([^$]+)\$', opt)
        role, val = m.group(1), P(m.group(2))
        return same({'商式': q, '除式': d, '被除式': n, '餘式': r}[role], val)
    if '下列敘述何者正確' in stem and '相減後剩下' in stem:
        n, d = first_div(stem)
        q1 = P(re.search(r'商 \$([^$]+)\$', stem).group(1))
        shown = P(re.search(r'剩下 \$([^$]+)\$', stem).group(1))
        assert same(shown, n - q1 * d), '題幹的相減結果算錯'
        cont = deg(shown) >= deg(d)
        if opt.startswith('還要繼續除：'):
            return cont
        if opt.startswith('可以停，餘式是'):
            return (not cont) and same(P(maths(opt)[0]), shown)
        return CONCEPT.get(opt)
    if '下列敘述何者正確' in stem and '做到剩下' in stem:
        n, d = first_div(stem)
        q, r = divide(n, d)
        if opt.startswith('$5$ 的次數'):
            return same(r, 5) and deg(r) < deg(d)
        if opt.startswith('餘式要寫成'):
            return same(P(maths(opt)[0]), r)
        if opt.startswith('商式是'):
            return same(P(maths(opt)[0]), q)
        return CONCEPT.get(opt)
    if '下列敘述何者正確' in stem:
        return CONCEPT.get(opt)
    if '可以表示藍色區域的面積' in stem:
        B, L_, V, H = (P(t) for t in lab[:4])
        return same(P(maths(opt)[0]), B * L_ - V * H)
    val = P(maths(opt)[0]) if maths(opt) else None
    pr = pair(opt)
    if '的商式和餘式分別是什麼' in stem:
        n, d = first_div(stem)
        q, r = divide(n, d)
        return pr is not None and same(pr[0], q) and same(pr[1], r)
    if '的餘式是多少' in stem:
        n, d = first_div(stem)
        return same(val, divide(n, d)[1])
    if '的商式中，常數項是多少' in stem:
        n, d = first_div(stem)
        return same(val, Poly(divide(n, d)[0], x).coeff_monomial(1))
    if '第一次商' in stem:
        n, d = first_div(stem)
        q1 = P(re.search(r'第一次商 \$([^$]+)\$', stem).group(1))
        return same(val, n - q1 * d)
    if '乘上去的那一列' in stem:
        prod = P(re.search(r'計算 \$([^$]+)\$', stem).group(1))  # noqa: F841
        f_, g_ = re.findall(r'\(([^()]+)\)', re.search(r'計算 \$([^$]+)\$', stem).group(1))
        e = int(re.search(r'常數項 \$(-?\d+)\$', stem).group(1))
        return same(val, e * P(f_))
    if '次數最高的那一項' in stem:
        e = P(ms[0])
        p_ = Poly(e, x)
        return same(val, p_.LC() * x**p_.degree())
    if '項的係數是多少' in stem or '常數項是多少' in stem:
        e = P(ms[0])
        k = 0 if '常數項' in stem else (1 if '$x$ 項' in stem else int(re.search(r'x\^(\d)\$ 項', stem).group(1)))
        return same(val, Poly(e, x).coeff_monomial(x**k))
    if stem.startswith('計算 $'):
        e = ms[0]
        if BS + 'div' in e:
            n, d = first_div(stem)
            return same(val, cancel(n / d))
        return same(val, P(e))
    if BS + 'times(' + BS + 'quad)' in stem:
        known, prod = re.match(r'(.+)' + re.escape(BS) + r'times\(' + re.escape(BS) + r'quad\)=(.+)', ms[0]).groups()
        return same(val, cancel(P(prod) / P(known)))
    if '另一邊（標 ?）' in stem:
        return same(val, cancel(P(ms[0]) / P(ms[1])))
    if '長方形的長是' in stem:
        f_, g_ = P(ms[0]), P(ms[1])
        return same(val, f_ * g_ if '面積' in stem else 2 * f_ + 2 * g_)
    if '藍色區域的周長' in stem:
        B, L_ = P(lab[0]), P(lab[1])
        return same(val, 2 * B + 2 * L_)
    if '藍色區域的面積' in stem:
        B, L_, V, H = (P(t) for t in lab[:4])
        return same(val, B * L_ - V * H)
    if '相框' in stem:
        ow, oh, iw, ih = (P(t) for t in lab[:4])
        return same(val, ow * oh - iw * ih)
    if '加' in stem and '後可被' in stem or '減' in stem and '後可被' in stem:
        k = int(re.search(r'[加減] \$(\d+)\$', stem).group(1))
        dv, q = P(ms[1]), P(ms[2])
        return same(val, dv * q - k if '加' in stem.split('後可被')[0] else dv * q + k)
    rel = PL.rels(stem)
    if rel:
        a = PL.parse(next(iter(rel))[1].replace('**', '^').replace('^', '**'))
        return same(val, a)
    return None


def judge_analysis(it):
    """判斷＋理由：『某人寫 n＝d·q＋r，所以商式 q、餘式 r』。"""
    ms = maths(it['stem'])
    lhs, rhs = ms[0].split('=')
    n = P(lhs)
    m = re.match(r'\(([^()]+)\)' + re.escape(BS) + r'cdot(.+)\+\((.+)\)$', rhs.replace(' ', ''))
    d, q, r = P(m.group(1)), P(m.group(2).strip('()')), P(m.group(3))
    holds = same(d * q + r, n)
    lower = deg(r) < deg(d) or not expand(r).has(x)
    want = '對' if holds and lower else ('不對，還要繼續除' if holds else '不對，等號兩邊不相等')
    ok_opt = [o == want for o in it['options']]
    # 理由：只有「餘式的次數比較」那一句、而且說法和實際相符才為真；「等號乘開不相等」與「餘式一定要是 0」都是錯的說法
    r_ok = [('的次數是' in o and (('沒有比' in o) != lower)) or ('乘開不等於' in o and not holds) for o in it['reason']['options']]
    return ok_opt == [True] + [False] * (len(ok_opt) - 1) and r_ok == [True] + [False] * (len(r_ok) - 1)


def formula_sign(it):
    """第 2 次複審：乘法公式找錯題的解析與提示，中間項的正負號要和 (px＋q)² 的 q 同號（差的平方是 −2ab）。"""
    m = re.search(r'計算 \$\(([^$]+)\)\^2\$', it['stem'])
    if not m:
        return True
    e = P(m.group(1))
    q = Poly(e, x).coeff_monomial(1)
    txt = it['explanation'] + it.get('hint', '')
    if q < 0:
        return '$2ab$' not in txt and '(a＋b)²' not in txt
    return '$-2ab$' not in txt and '(a−b)²' not in txt


def main():
    bad, n, unknown = [], 0, []
    items = []
    for c in 'abcdef':
        q = json.loads((ROOT / f'content/quizzes/g8-1-3{c}.json').read_text(encoding='utf8'))
        for s in q['slots']:
            for k, v in enumerate(s['variants'], 1):
                items.append((f'g8-1-3{c}-{s["id"]}-{k}', v))
    raid = json.loads((ROOT / 'content/raids/g8-1-3f.json').read_text(encoding='utf8'))
    for kind in ('attack', 'shield', 'ultimate'):
        items += [(it['id'], it) for it in raid['pools'][kind] if int(it['id'].rsplit('-', 1)[1]) >= 4]
    for qid, v in items:
        ts = []
        for o in v['options']:
            try:
                t = truth(v['stem'], o, v.get('figure'))
            except Exception as e:  # noqa: BLE001
                t = None
                unknown.append(f'{qid}：{o}（{e}）')
            ts.append(t)
        n += 1
        if None in ts:
            unknown.append(f'{qid}：{v["stem"][:40]}… 有選項無法判斷 {ts}')
        elif ts != [True, False, False, False]:
            bad.append(f'{qid}：{v["stem"][:50]}… 真假 {ts}')
    nf = 0
    old = {'stem': '小華用乘法公式計算 $(4x-7)^2$：', 'explanation': '① 錯：中間項是 $2ab$，漏了 2', 'hint': '(a＋b)² 的中間項是什麼？'}
    assert not formula_sign(old), 'SELFTEST：舊的 g8-1-3b-q7-4 解析要抓到'
    for it in raid['pools']['analysis']:
        if '乘法公式' in it['topic']:
            nf += 1
            if not formula_sign(it):
                bad.append(f'{it["id"]}：解析或提示的中間項正負號和題目不符')
        if it.get('reason'):
            n += 1
            if not judge_analysis(it):
                bad.append(f'{it["id"]}：判斷＋理由不一致')
    for b_ in bad:
        print('✗', b_)
    for u in unknown:
        print('？', u)
    print(f"{'✓' if not bad and not unknown else '✗'} 單選題逐選項核對：{n} 題（課後檢核 180＋魔王戰新增 {n - 180 - 3} 題＋判斷理由 3 題；魔王戰其他一般題就是課後檢核題）、乘法公式找錯題解析符號 {nf} 題，{len(bad)} 題不符、{len(unknown)} 個選項無法判斷")
    return bad or unknown


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
