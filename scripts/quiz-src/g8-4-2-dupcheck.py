r"""4-2 的「互給答案」檢查（只讀檔，不寫入）。仿 g8-4-1-dupcheck.py，比對單位是「方程式／要配方的式子」。

用法：python -X utf8 scripts/quiz-src/g8-4-2-dupcheck.py（需要 sympy）

從文字抽出的鍵（key）：
- 一元二次方程式：等號兩邊相減，只含 x、最高次數 2，清分母、提出公因數與負號後比對（2x²＋6x＋2＝0 和 x²＋3x＋1＝0 算同一個）；
- 含參數的方程式（p、q、m、k）：同樣正規化後整個比對（x²－12x＋p＝0、(x－6)²＝4 這種）；
- 配方的式子：x²＋mx＋□（□、空格底線、B）記成 ('box', 正規化的 x²＋mx 部分)。
抽取來源：$…$ 裡的 LaTeX（\dfrac、\sqrt、\textcolor、\square 轉換）與一般文字裡的 Unicode 算式（＋－＝²）。
課本截圖讀不到文字：講解框的截圖（會印出算式與答案的）在 CROPS 手動列出它的鍵，當作那一頁學生看得到的內容。
規則：
1. 同一份課後檢核，不同題位不能共用鍵（同卷互給答案）。
2. 課堂頁面學生看得到的內容（標題、內文、條列、題目、小題、選項、視覺化文字、截圖）不能出現同一堂課後檢核題目的鍵。
3. 單元總測驗會從六堂的題庫混著抽：不同堂的課後檢核也不能共用鍵。
4. 魔王戰的一般題（attack／shield／ultimate）任兩題不能共用鍵（含收進來的課後檢核）。
5. 課堂頁面學生看得到的內容不能出現魔王戰新增題（第 4 題以後）的鍵。
6. 分析題的原題不能是任何課堂頁面或一般題的鍵（避免把已訂正過的錯解原樣再考一次）。
7. 同一堂的兩個頁面：一頁 IRS 問的鍵，不能出現在另一頁學生看得到的內容（刻意的配對列在 ALLOW）。
8. 回家作業：整節作業會把六堂的題位混在同一張卷子，所以全部 300 題裡，不同題位不能共用鍵。
題目只算題幹、正確選項與解析（錯誤選項的式子不會洩漏它自己的解）；頁面算學生看得到的全部文字。
執行時先跑 SELFTEST：幾組已知會互給答案的寫法必須被抓到。
"""
import json
import re
import sys
from pathlib import Path

from sympy import Poly, Rational, Symbol, expand, lcm, nsimplify, sqrt, symbols
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

x, p, q, m, k = symbols('x p q m k')
B = Symbol('B')
TR = standard_transformations + (implicit_multiplication_application,)
ROOT = Path(__file__).resolve().parents[2]
LESSONS = [f'g8-4-2{c}' for c in 'abcdef']
UNI = [('＝', '='), ('＋', '+'), ('−', '-'), ('－', '-'), ('²', '**2'), ('×', '*'), ('（', '('), ('）', ')'), ('·', '*'), ('□', 'B'), ('÷', '/')]


def clean(t):
    t = re.sub(r'\\underline\{\\quad\}', 'B', t)
    t = t.replace(r'\square', 'B')
    for _ in range(3):
        t = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', t)
        t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', t)
        t = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', t)
    for a, b in [(r'\cdot', '*'), (r'\times', '*'), (r'\left', ''), (r'\right', ''), (r'\ ', ''), (r'\,', ''), (r'\quad', ''), ('[', '('), (']', ')'),
                 ('^', '**'), ('{', '('), ('}', ')')] + UNI:
        t = t.replace(a, b)
    return t


def norm_poly(e, syms):
    P = Poly(expand(e), x)
    cs = P.all_coeffs()
    if any(c.free_symbols - syms for c in cs):
        return None
    if not all(c.is_rational or c.free_symbols for c in cs):
        return None
    try:
        den = lcm([nsimplify(c).as_numer_denom()[1] for c in cs])
        e2 = expand(P.as_expr() * den)
        P2 = Poly(e2, x)
        cont = P2.content() if not P2.free_symbols - {x} else 1
        lead = P2.LC()
        sign = -1 if (lead.is_number and lead < 0) else 1
        return expand(e2 / cont * sign)
    except Exception:  # noqa: BLE001
        return None


def parse(s):
    s = s.strip()
    if not s or '\\' in s or re.search(r'[^-+*/()0-9xpqmkBsqrt. ]', s):
        return None
    try:
        e = parse_expr(s, transformations=TR, local_dict={'x': x, 'p': p, 'q': q, 'm': m, 'k': k, 'B': B, 'sqrt': sqrt})
    except Exception:  # noqa: BLE001
        return None
    return e


def pieces(t):
    out = [clean(s) for s in re.findall(r'\$([^$]+)\$', t or '')]
    plain = clean(re.sub(r'\$[^$]+\$', ' ', t or ''))
    out += re.findall(r'[0-9xpqmkB()+\-*/.= ]*=[0-9xpqmkB()+\-*/.= ]*', plain)
    out += re.findall(r'[0-9x()+\-*/. ]*B[0-9x()+\-*/.B ]*', plain)
    return out


def keys(t):
    out = set()
    for piece in pieces(t):
        parts = piece.split('=')
        if len(parts) == 1 and 'B' in piece:
            e = parse(piece)
            if e is not None and x in e.free_symbols and Poly(e.subs(B, 0), x).degree() == 2:
                out.add(('box', norm_poly(e.subs(B, 0) - e.subs(B, 0).coeff(x, 0), set())))
            continue
        if len(parts) == 1:
            # 沒有等號的含參數二次式（「x²＋mx＋25 可配成完全平方式」）：和「題幹列出的參數值」一起比對（Codex 首輪第 7 項）
            e = parse(piece)
            try:
                if e is not None and x in e.free_symbols and Poly(e, x).degree() == 2:
                    syms = e.free_symbols - {x}
                    n = norm_poly(e, syms)
                    if n is not None and len(syms) == 1 and any(Poly(n, x).coeff_monomial(x**dg).free_symbols & syms for dg in (1, 2)):
                        out.add(('param', n))
            except Exception:  # noqa: BLE001
                pass
            continue
        for l_, r_ in zip(parts, parts[1:]):
            Le, Re = parse(l_), parse(r_)
            if Le is None or Re is None:
                continue
            try:
                e = expand(Le - Re)
            except Exception:  # noqa: BLE001
                continue
            if e == 0 or x not in e.free_symbols:
                continue
            if B in e.free_symbols:
                for side in (Le, Re):
                    if B in side.free_symbols and x in side.free_symbols:
                        base = expand(side.subs(B, 0))
                        if base.free_symbols == {x} and Poly(base, x).degree() == 2 and base.coeff(x, 1) != 0:
                            out.add(('box', norm_poly(base - base.coeff(x, 0), set())))
                continue
            try:
                if Poly(e, x).degree() != 2:
                    continue
            except Exception:  # noqa: BLE001
                continue
            syms = e.free_symbols - {x}
            n = norm_poly(e, syms)
            # 含參數的式子只記參數乘到 x 的（例如 x²＋mx＋c）；參數只在常數項的（x²－12x＋p、(x－4)²＝k）
            # 是題目的樣板，真正的資訊在同一段文字的數字方程式裡，已經另外記了
            if n is not None and (not syms or len(syms) == 1 and any(Poly(n, x).coeff_monomial(x**dg).free_symbols & syms for dg in (1, 2))):
                out.add(('param' if syms else 'eq', n))
    out |= root_eqs(t)
    return {kk for kk in out if kk[1] is not None}


def sq_eq_keys(t):
    """寫出來的完全平方三項式（含首項係數不是 1）：視同公布了「三項式＝0」的重根方程式（第 6 次複審 b-ex3-practice → e 檢核 q6）。"""
    out = set()
    for piece in [clean(s_) for s_ in re.findall(r'\$([^$]+)\$', t or '')] + [pc for pc in re.findall(r'\$([^$]+)\$', dollarize(t))]:
        for part in piece.split('='):
            if ')**2' in part or 'B' in part:
                continue
            e = parse(part)
            try:
                if e is None or e.free_symbols != {x} or Poly(e, x).degree() != 2:
                    continue
                c2, c1, c0 = Poly(e, x).all_coeffs()
                if c1 != 0 and expand(c1**2 - 4 * c2 * c0) == 0:
                    n = norm_poly(e, set())
                    out.add(('eq', n))
            except Exception:  # noqa: BLE001
                pass
    return out


def expanded_only(t):
    """頁面上寫出的展開式（$…$ 與全形文字都算），不含 (x＋2)² 這種因式寫法。"""
    parts = []
    for pc in [clean(s_) for s_ in re.findall(r'\$([^$]+)\$', t or '')] + pieces(re.sub(r'\$[^$]+\$', ' ', t or '')):
        sides = [pt.strip() for pt in pc.split('=') if pt.strip()]
        # 因式寫法只在「恆等式」（另一邊也有 x，例如 x²＋5x＋25/4＝(x＋5/2)²）或單獨寫出時算；(x＋2)²＝3 是方程式，不算
        keep_f = len(sides) == 1 or all('x' in sd for sd in sides)
        parts += [pt for pt in sides if keep_f or ')**2' not in pt]
    return ' '.join(f'${pt}$' for pt in parts)


def pub_keys(t):
    """公布內容的鍵：方程式、x→－x 鏡像、寫出的完全平方式。"""
    base = keys(t) | sq_eq_keys(t)
    return base | {k_ for k_ in mkeys(t, base) if k_[1] in ('eq', 'box')}


def mkeys(t, base=None):
    """第 5 次複審：x→－x 的鏡像（('m', 'eq', 代表式)），以及首項係數 1 的完全平方方程式給出的補方（x²－12x＋36＝0 → x²－12x＋□）。
    只用在同卷抽題（規則 1、3、9、14）與公布後再計分（規則 11b、15）。"""
    out = set()
    for kk in (keys(t) if base is None else base):
        if kk[0] not in ('eq', 'box') or kk[1] is None:
            continue
        out.add(('m',) + canon(kk))
        if kk[0] == 'eq':
            try:
                c2, c1, c0 = Poly(kk[1], x).all_coeffs()
                if c1 != 0 and expand(c1**2 - 4 * c2 * c0) == 0:  # 第 6 次複審：首項係數不是 1 也同除後比對
                    out.add(('m',) + canon(('box', norm_poly(x**2 + (c1 / c2) * x, set()))))
            except Exception:  # noqa: BLE001
                pass
    return out


def square_consts(t, mode):
    """完全平方式的常數項：題幹寫出「x²＋40x＋400」這種完全平方式，就回答了「x²＋mx＋400 是完全平方式，求 m」。
    兩邊都記成 ('sqc', 常數項／首項係數)（Codex 首輪第 7 項：q4 給出 x²＋40x＋400，q5 問 x²＋mx＋400）。"""
    out = set()
    for piece in re.findall(r'\$([^$]+)\$', t or ''):
        for part in clean(piece).split('='):
            if mode == 'given' and ')**2' in part:  # 寫成 (x－5)² 的因式形式不算「寫出完全平方式的展開式」
                continue
            e = parse(part)
            try:
                if e is None or x not in e.free_symbols or Poly(e, x).degree() != 2 or B in e.free_symbols:
                    continue
                P = Poly(e, x)
                a2, a1, a0 = P.all_coeffs()
                syms = e.free_symbols - {x}
                if mode == 'given' and not syms and a1 != 0 and expand(a1**2 - 4 * a2 * a0) == 0:
                    out.add(('sqc', str(nsimplify(a0 / a2))))
                elif mode == 'asked' and syms and a1.free_symbols and not a0.free_symbols and not a2.free_symbols:
                    out.add(('sqc', str(nsimplify(a0 / a2))))
            except Exception:  # noqa: BLE001
                pass
    return out


# 「配成完全平方式」一族的題目（b 堂全部、d q10 有重根求常數）：同一個 (x±h)² 是同一個計算（2026-11-26 複審第 3 項：
# 拼 8 條 x 磚和補 x²＋8x＋□ 是同一題；x²－8x＋16 寫在題幹就回答了 x²－8x＋c＝0 有重根的 c）。
# 第 2 次複審：f q9（x²＋bx＋25＝0 有重根求 b）、f q10（訂正「x²＋30x＋m … m＝±225」）也是同一族
def dollarize(t):
    """沒有 $ 的全形算式（參考解答、解析）也拿出來，包成 $…$ 給 half_keys 用（第 4 次複審：b-exit 參考解答的 x²＋48x＋576）。"""
    # 只取展開式（(x＋2)²＝3 這種因式寫法只是方程式，不是寫出完全平方式的展開）
    return ' '.join(f'${pt.strip()}$' for pc in pieces(re.sub(r'\$[^$]+\$', ' ', t or '')) for pt in pc.split('=') if pt.strip() and ')**2' not in pt)


def disc_keys(t):
    """判別式族（第 4 次複審）：方程式整理成 ax²＋bx＋c＝0（照題目指定，不再同乘同除）後的 (|b|, 4ac)，兩題一樣就是同一份判別式計算。"""
    out = set()
    for piece in pieces(t):
        parts = piece.split('=')
        if len(parts) != 2:
            continue
        L_, R_ = parse(parts[0]), parse(parts[1])
        try:
            if L_ is None or R_ is None:
                continue
            e = expand(L_ - R_)
            if e.free_symbols != {x} or Poly(e, x).degree() != 2:
                continue
            a2, a1, a0 = Poly(e, x).all_coeffs()
            out.add(('disc', str(abs(a1)), str(4 * a2 * a0 * (1 if a2 > 0 else 1))))
        except Exception:  # noqa: BLE001
            pass
    return out


def pconst_keys(t):
    """常數項是參數的二次式（x²＋4x＋c、x²＋4x＋k）：參數改名也是同一題（第 4 次複審：e-cases 的 c＝5 原樣出現在作業 q10）。"""
    out = set()
    tt = clean(re.sub(r'\$', ' ', t or ''))
    for mm in re.finditer(r'(\d*)x\*\*2([+-]\d*)x\+([ckmpb])(?![a-z])', tt):
        out.add(('pconst', mm.group(1) or '1', mm.group(2)))
    return out


DISC_FAMILY = {'g8-4-2e': {'q2', 'q6', 'q8'}, 'g8-4-2f': {'q2', 'q8'}}


HALF_FAMILY = {'g8-4-2b': None, 'g8-4-2d': {'q4', 'q10'}, 'g8-4-2f': {'q1', 'q5', 'q7', 'q9', 'q10'}}


def in_family(lid, sid):
    return lid in HALF_FAMILY and (HALF_FAMILY[lid] is None or sid in HALF_FAMILY[lid])


def half_keys(stem, given=False):
    """題幹裡的 x²＋bx 型（首項係數 1）：一次項係數一半的絕對值 ('half', |b|/2)；x²＋mx＋c（m 未知）用 √c；拼磚題用條數的一半。
    given＝True（「給出了什麼」）：只算寫出來的完全平方式（判別式＝0），以及同一段文字也寫出參數值（m＝…）的含參數式子；
    不是完全平方的式子（例如錯誤選項 x²－4x＋16）不算給出答案。"""
    out = set()
    if not given:
        for mm in re.finditer(r'與 \$(\d+)\$ 個長為', stem or ''):
            out.add(('half', str(nsimplify(int(mm.group(1))) / 2)))
    states_param = bool(re.search(r'\$[mbc]=', stem or ''))
    for piece in re.findall(r'\$([^$]+)\$', stem or ''):
        c_ = clean(piece)
        if c_.count('=') != 1:
            continue
        L_, R_ = (parse(z) for z in c_.split('='))
        try:
            if L_ is None or R_ is None:
                continue
            e = expand(L_ - R_)
            if e.free_symbols != {x} or Poly(e, x).degree() != 2:
                continue
            lc, a1, a0 = Poly(e, x).all_coeffs()
            s_ = nsimplify(abs(lc))**Rational(1, 2)
            if a1 != 0 and expand(a1**2 - 4 * lc * a0) == 0:
                out.add(('root', str(abs(nsimplify(a1 / (2 * lc))))))  # 重根題：要求的是重根（只看絕對值）
                if lc == 1:  # 第 4 次複審：x²＋100＝20x 移項是 (x－10)²＝0，和拼 20 條磚、補 x²＋20x＋□ 同一個 10
                    out.add(('half', str(abs(nsimplify(a1)) / 2)))
        except Exception:  # noqa: BLE001
            pass
    for piece in re.findall(r'\$([^$]+)\$', stem or ''):
        cp_ = re.sub(r'(?<![a-z])[bc](?![a-wyz])', 'k', clean(piece))
        # 不含 □、參數的普通方程式（例如重根題 9x²－6x＋1＝0）要求的是解，不是補常數：只在上面的「整個方程式」判斷
        if not given and '=' in cp_ and not re.search(r'[Bkmpq]', cp_):
            continue
        for part in cp_.split('='):
            e = parse(part)
            try:
                if e is None or x not in e.free_symbols:
                    continue
                e = expand(e.subs(B, 0))
                P = Poly(e, x)
                if P.degree() != 2:
                    continue
                lc, a1, a0 = P.all_coeffs()
                if lc.free_symbols:
                    continue
                s_ = nsimplify(abs(lc))**Rational(1, 2)
                if not s_.is_rational:
                    continue
                # 換元 u＝s·x：lc·x²＋a1·x＝u²＋(a1/s)·u，常數項看成 a0/... 只用一次項的一半
                if lc < 0:
                    a1, a0 = -a1, -a0
                a1 = a1 / s_ if a1.is_number else a1
                a0 = a0 if not a0.is_number else a0
                if a1.is_number and a1 != 0:
                    is_sq = a0.is_number and expand(a1**2 - 4 * a0) == 0
                    if given and not is_sq:
                        continue
                    out.add(('half', str(abs(nsimplify(a1)) / 2)))
                    if given and is_sq:
                        out.add(('root', str(abs(nsimplify(a1) / (2 * s_)))))  # 寫出的完全平方 (sx＋r)² 給出了 |r/s|
                elif a1.free_symbols and a0.is_number and a0 > 0 and (states_param or not given):
                    r_ = nsimplify(a0)**Rational(1, 2)
                    if r_.is_rational:
                        out.add(('half', str(r_)))
            except Exception:  # noqa: BLE001
                pass
    return out


def xvalues(sent):
    """一句話裡寫出的「x＝v」：v 可以含 ±（拆成兩個值）、根號、分數。"""
    vs = []
    for piece in re.findall(r'\$([^$]+)\$', sent or ''):
        piece = piece.replace(r'\pm', 'PM')
        c = clean(piece)
        for mt in re.finditer(r'(?<![A-Za-z0-9)])x=([^=,，]+)', c):
            raw = mt.group(1).strip()
            alts = [raw.replace('PM', '+'), raw.replace('PM', '-')] if 'PM' in raw else [raw]
            for a_ in alts:
                e = parse(a_)
                if e is not None and e.is_number:
                    vs.append(nsimplify(e))
    return vs


def canon(kk):
    """('eq'|'box', 多項式)：和 x→－x 的鏡像取同一個代表，兩題只差 x 的正負號就是同一個計算。"""
    if kk[0] in ('eq', 'box') and kk[1] is not None:
        try:
            m_ = norm_poly(expand(kk[1].subs(x, -x)), set())
            if m_ is not None and str(m_) < str(kk[1]):
                return (kk[0], m_)
        except Exception:  # noqa: BLE001
            pass
    return kk


def after_txt(s_):
    """公布後學生拿得到的文字：解析、參考解答、批改提醒的作答舉例（第 5 次複審：a-exit 的給分例會送到學生的課堂回應）。"""
    a_ = s_.get('activity') or {}
    r_ = a_.get('rubric') or {}
    return '\n'.join([a_.get('explanation', ''), r_.get('reference', ''), r_.get('graderNotes', '')] + [str(it.get('answer', '')) for it in a_.get('items', [])])


def root_eqs(t):
    """題幹明列兩個根（或「x＝a±√b」、「x＝r（重根）」）就等於給出 (x−r)(x−s)＝0（g8-4-1-eqs.py 的 root_eqs 規則）。"""
    out = set()
    for sent in re.split(r'[\n。；？?]', t or ''):
        vs = []
        for v in xvalues(sent):
            if not any(simplify_eq(v, w) for w in vs):
                vs.append(v)
        if len(vs) >= 2:
            for i in range(len(vs)):
                for j in range(i + 1, len(vs)):
                    n = norm_poly(expand((x - vs[i]) * (x - vs[j])), set())
                    if n is not None:
                        out.add(('eq', n))
        elif len(vs) == 1 and '重根' in sent:
            out.add(('eq', norm_poly(expand((x - vs[0])**2), set())))
    return out


def simplify_eq(u, w):
    from sympy import simplify as _s
    return _s(u - w) == 0


def given_values(t):
    """題幹寫出的特定數值（判別式、k、p、□ 的值）：分數、根式或絕對值 ≥10 的整數才記，小整數太常見。"""
    out = set()
    for piece in re.findall(r'\$([^$]+)\$', t or ''):
        c = clean(piece.replace(r'\pm', 'PM'))
        if 'PM' in c:
            continue
        for mt in re.finditer(r'(?:b\*\*2-4\*a\*c|k|p|q|m|B)=([^=,，]+)$', c):
            e = parse(mt.group(1))
            if e is not None and e.is_number and (not e.is_Integer or abs(e) >= 10):
                out.add(('val', str(nsimplify(e))))
    return out


def answer_values(ans):
    """作業答案裡的數值（只記非小整數）。"""
    out = set()
    for piece in re.findall(r'\$([^$]+)\$', ans or ''):
        c = clean(piece.replace(r'\pm', 'PM'))
        if 'PM' in c:
            continue
        rhs = c.split('=')[-1]
        e = parse(rhs)
        if e is not None and e.is_number and (not e.is_Integer or abs(e) >= 10):
            out.add(('val', str(nsimplify(e))))
    return out


def quiz_text(v):
    return '\n'.join([v['stem'], v['options'][v.get('answer', 0)], v.get('explanation', '')])


def slide_text(s):
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), *[it['prompt'] for it in a.get('items', [])]]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    parts += [f['alt'] for f in s.get('figures', [])]
    return '\n'.join(p_ for p_ in parts if p_)


def asked_text(s):
    a = s.get('activity') or {}
    if a.get('type') not in ('numeric', 'single', 'multiple', 'manipulate'):
        return ''
    return '\n'.join([a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]])


# 講解框截圖（會印出算式或答案）裡的式子：當作頁面上看得到的內容
CROPS = {
    'sqrt-intro': '$x^2=49$ $(x+3)^2=49$',
    'tiles': '$x^2+6x+\\square$',
    'complete-def': '$x^2+6x+9=0$ $x^2-6x+9=0$',
    'rule': '',
    'method': '$x^2+6x+4=0$',
    'derive-top': '$3x^2+5x+1=0$', 'derive-bottom': '$3x^2+5x+1=0$',
    'summary-123': '$(x-1)^2=2$ $x^2-6x-3=0$ $x^2+6x+\\square$ $x^2-7x+\\square$',
    'summary-4': '', 'cases': '', 'formula-box': '', 'neg-a': '', 'ex9-tip': '',
}
# 刻意共用的頁面（問的頁 → 出現的頁）：理由
ALLOW = {
    ('g8-4-2a', 'a-predict', 'a-sqrt'): '預測頁先猜 x²＝49 有幾個解，下一頁就是講解（課本引言）',
    ('g8-4-2b', 'b-predict', 'b-def'): '預測頁先猜 x²＋6x＋□ 的 □，下一頁就是課本的拼正方形講解',
    ('g8-4-2c', 'c-predict', 'c-method'): '預測頁先猜 x²＋6x＋4＝0 配方後的右邊，下一頁就是課本的講解',
    ('g8-4-2d', 'd-predict', 'd-ex7'): '預測頁先猜例 7 的第一步，下一頁就是例 7 的講解（預測頁沒有寫出解）',
    ('g8-4-2f', 'f-predict', 'f-ex11-practice'): '預測頁問 －x²＋3x＋1＝0 能不能直接代公式（不問解），隨堂再求解；兩頁都沒有寫出對方的答案',
    ('g8-4-2f', 'f-ex11-practice', 'f-predict'): '同上',
    ('g8-4-2b', 'b-ex3-faded', 'b-rule-practice'): '隨堂 2 的左圖示範刻意用半完成範例的 x²＋3x，讓學生看到兩格的關係（示範在半完成範例之後，答案 9/4 在半完成範例頁已公布）',
}
# 示範頁的反向：隨堂頁的示範用了前面頁問過的式子（後頁寫出前頁所問的答案）不允許，只有上面列出的例外。


def load(p_):
    return json.loads((ROOT / p_).read_text(encoding='utf8'))


def built_slides(lid):
    """課程 JSON＋暖身頁（npm run lessons 會把暖身插在最前面）。"""
    les = load(f'content/lessons/{lid}.json')
    w = ROOT / f'content/warmups/{lid}.json'
    warm = json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []
    return warm + les['slides']


def visible(s):
    t = slide_text(s)
    for f in s.get('figures', []):
        name = f['src'].split('/')[-1].removesuffix('.png')
        t += '\n' + CROPS.get(name, '')
    return t


def item_repeats(lessons_slides):
    """規則 15（第 4 次複審 c-ex4-practice）：IRS 數值格的方程式，不能和前面各頁（含前面各堂）已公布解答的方程式等價
    （x²＋4x＋1＝0 和 a 堂公布的 (x＋2)²＝3 是同一個方程式，答案可以直接沿用）。"""
    out, seen = [], {}
    for lid, slides in lessons_slides:
        for s_ in slides:
            a_ = s_.get('activity') or {}
            if a_.get('type') == 'numeric':
                for it in a_.get('items', []):
                    textbook_ = re.search(r'自評|會考|隨堂|例 ?\d|課本|基測', it.get('prompt', ''))
                    for kk in keys(it.get('prompt', '')) | (set() if textbook_ else {k_ for k_ in mkeys(it.get('prompt', '')) if k_[1] == 'eq'}):
                        if kk[0] in ('eq', 'm') and kk in seen:
                            out.append(f'規則 15 {lid}/{s_["id"]}：數值格「{it["prompt"][:30]}」和 {seen[kk]} 公布的方程式等價 {kk}')
            pubt = '\n'.join([after_txt(s_)] + [it.get('prompt', '') for it in a_.get('items', [])])
            for kk in keys(pubt) | mkeys(pubt):
                if kk[0] in ('eq', 'm'):
                    seen.setdefault(kk, f'{lid}/{s_["id"]}')
    return out


def selftest():
    # 第 6 次複審應修：e 檢核 q8 的干擾選項 2x²＋x＋1＝0 與 f 檢核 q2 的 2x²－x＋1＝0 共用 D＝1－8
    assert disc_keys('$2x^2+x+1=0$') & disc_keys('方程式 $2x^2-x+1=0$ 的判別式')
    # 第 6 次複審回歸
    assert mkeys('$x^2+\\dfrac{1}{2}x+\\square$') & mkeys('$16x^2+8x+1=0$'), '同除首項係數後的補方'
    assert mkeys('$x^2+\\dfrac{4}{5}x+\\square$') & mkeys('$25x^2+4=20x$') or mkeys('$x^2-\\dfrac{4}{5}x+\\square$') & mkeys('$25x^2+4=20x$')
    assert pub_keys('$x^2-12x+36=(x-6)^2$') & keys('方程式 $x^2-12x+36=0$ 的解是什麼情形')
    assert pub_keys('$x^2+5x+\\dfrac{25}{4}=(x+\\dfrac{5}{2})^2$') & mkeys('$x^2-5x+c=0$ 有重根') or half_keys('$x^2+5x+\\dfrac{25}{4}$', given=True) & half_keys('若方程式 $x^2-5x+c=0$ 有重根')
    assert pub_keys('$9x^2+6x+1=0$，$x=-\\dfrac{1}{3}$（重根）') & mkeys('$9x^2+1=6x$')
    # 第 5 次複審回歸：課堂補方題的 \square 要算進「問過」（原本 regex 把 \square 讀成 \s＋quare，b-rule 的 81 漏掉）
    assert re.search(r'□|' + chr(92) * 2 + 'square', '$x^2+18x+' + chr(92) + 'square$')
    assert half_keys('$x^2+18x+' + chr(92) + 'square$') & half_keys('若方程式 $x^2-18x+c=0$ 有重根')
    # f 檢核 q5 的 x²＋1764＝84x（重根 42）＝ d 作業 x²－84x＋c＝0 有重根
    assert half_keys('用公式解解方程式 $x^2+1764=84x$', given=True) & half_keys('若方程式 $x^2-84x+c=0$ 有重根')
    # 第 5 次複審回歸：x→－x 的鏡像、完全平方方程式給出補方、批改提醒算公布
    assert mkeys('$x^2-3x-5=0$') & mkeys('$-x^2-3x+5=0$')
    assert mkeys('$3x^2-x-2=0$') & mkeys('$3x^2+x-2=0$')
    assert mkeys('方程式 $(x+5)^2=3$ 的解') & mkeys('方程式 $(x-5)^2=3$ 的兩個解相加')
    assert mkeys('$x^2-12x+' + chr(92) + 'square$') & mkeys('方程式 $x^2-12x+36=0$')
    assert not (keys('$x^2-3x-5=0$') & keys('$-x^2-3x+5=0$')), '一般鍵不含鏡像'
    assert keys(after_txt({'activity': {'rubric': {'graderNotes': 'explain 1 分（部分）：用自己的例子 (x－3)²＝16 說明'}}})) & keys('解方程式 $(x-3)^2=16$')
    # 第 4 次複審回歸：c 隨堂 x²＋4x＋1＝0 ＝ a 隨堂公布的 (x＋2)²＝3
    sa = [{'id': 'a-p', 'activity': {'type': 'numeric', 'items': [{'prompt': '(1) $(x+2)^2=3$ 較小的解'}], 'explanation': '$(x+2)^2=3$，$x=-2\\pm\\sqrt{3}$'}}]
    sc = [{'id': 'c-p', 'activity': {'type': 'numeric', 'items': [{'prompt': '(2) $x^2+4x+1=0$ 較小的解'}]}}]
    assert item_repeats([('a', sa), ('c', sc)]), '回歸規則 15 沒有抓到'
    sc[0]['activity']['items'][0]['prompt'] = '(2) $x^2+4x-2=0$ 較小的解'
    assert not item_repeats([('a', sa), ('c', sc)]), '回歸規則 15 誤報'
    # 第 4 次複審回歸
    assert ('half', '24') in half_keys(dollarize('自編例：x²＋48x 加上 24²＝576，配成 (x＋24)²；展開 (x＋24)²＝x²＋48x＋576 驗證'), given=True)
    assert half_keys('有 $1$ 個邊長為 $x$ 的正方形與 $20$ 個長為 $x$') & half_keys('用公式解解方程式 $x^2+100=20x$')
    assert disc_keys('求方程式 $3x^2-4x+2=0$ 的判別式') == disc_keys('求方程式 $2x^2-4x+3=0$ 的判別式')
    assert disc_keys('$(x+1)^2=x-2$') == disc_keys('$x^2+x+3=0$')
    assert pconst_keys('方程式 x²＋4x＋c＝0，找出無解的最小整數 c') & pconst_keys('若方程式 $x^2+4x+k=0$ 無解')
    # 第 3 次複審回歸：4x²＋12x＋m（u＝2x）＝6 條磚；(x＋8)² 的展開式 ＝ x²＋64＝16x 的重根
    assert half_keys('若 $4x^2+12x+m$ 是一個完全平方式') & half_keys('有 $1$ 個邊長為 $x$ 的正方形與 $6$ 個長為 $x$')
    assert ('root', '8') in half_keys('$x^2+16x+64$', given=True) and ('root', '8') in half_keys('用公式解解方程式 $x^2+64=16x$')
    assert not (half_keys('解 $9x^2-6x+1=0$') & half_keys('解 $x^2-2x+1=0$')), '(3x－1)² 和 (x－1)² 的重根不同，不算同一題'
    # 第 2 次複審回歸：x²＋mx＋25 求 m ＝ x²＋bx＋25＝0 有重根求 b
    assert half_keys('若 $x^2+mx+25$ 是一個完全平方式') & half_keys('若方程式 $x^2+bx+25=0$ 有重根')
    # 複審第 3 項回歸：拼 8 條 x 磚＝補 x²＋8x＋□；題幹的 x²－8x＋16 ＝ x²－8x＋c 有重根
    assert half_keys('有 $1$ 個邊長為 $x$ 的正方形與 $8$ 個長為 $x$') & half_keys('在 □ 中填入適當的數，使 $x^2+8x+' + chr(92) + 'square$ 成為完全平方式')
    assert half_keys('判斷 $x^2-8x+16$ 是不是完全平方式') & half_keys('若方程式 $x^2-8x+c=0$ 有重根')
    # Codex 首輪第 7 項的回歸案例：題幹寫出「x²＋mx＋25 … m＝±10」對上另一題「x²＋mx＋25 是完全平方式，求 m」
    assert ('param', expand(x**2 + m * x + 25)) in keys('若 $x^2+mx+25$ 可配成完全平方式，則 $m=' + chr(92) + 'pm10$')
    assert ('param', expand(x**2 + m * x + 25)) in keys('若 $x^2+mx+25$ 是一個完全平方式，求 $m$ 的值。')
    assert ('sqc', '400') in square_consts('$x^2+40x+400=(x+' + chr(92) + 'triangle)^2$', 'given') and ('sqc', '400') in square_consts('若 $x^2+mx+400$ 是一個完全平方式', 'asked')
    assert (('eq', expand(x**2 + 6 * x + 4))) in keys(r'$(x+3)^2=5$'), keys(r'$(x+3)^2=5$')
    assert keys('x²＋6x＋4＝0') == keys(r'$2x^2+12x+8=0$')
    assert (('box', expand(x**2 + 8 * x))) in keys(r'$x^2+8x+\square$')
    assert (('box', expand(x**2 - 16 * x))) in keys(r'$x^2-16x+\underline{\quad}=(x-\underline{\quad})^2$')
    assert (('eq', expand(x**2 - 12 * x + 32))) in keys(r'若方程式 $x^2-12x+p=0$ 可配方化成 $(x-6)^2=4$')
    assert any(kk[0] == 'param' for kk in keys(r'用配方法解 $9x^2+mx-20=0$'))
    assert (('eq', expand(2 * x**2 + 5 * x + 2))) in keys(r'$x^2+\dfrac{5}{2}x+1=0$')
    assert (('eq', expand(4 * x**2 - 4 * x - 1))) in keys(r'得 $x=\dfrac{1\pm\sqrt{2}}{2}$，求 $m$')
    assert (('eq', expand(x**2 + 3 * x - 28))) in keys(r'兩個解是 $x=4$ 或 $x=-7$')
    assert (('eq', expand(x**2 - 10 * x + 25))) in keys(r'$x=5$（重根）')


def main():
    selftest()
    bad = []
    quiz_keys = {}
    gv_all = []
    for lid in LESSONS:
        bank = load(f'content/quizzes/{lid}.json')
        per = {}
        for s in bank['slots']:
            for i, v in enumerate(s['variants'], 1):
                # 第 6 次複審應修：判別式族的選項（干擾選項也算）共用 (|b|, 4ac)，同卷就能代替另一題的計算
                dk_ = disc_keys(v['stem'] + '\n' + '\n'.join(v['options'])) if s['id'] in DISC_FAMILY.get(lid, ()) else set()
                for kk in keys(quiz_text(v)) | mkeys(v['stem']) | dk_:
                    per.setdefault(kk, set()).add(f"{lid}-{s['id']}-{i}")
        for kk, where in per.items():
            if len({w.rsplit('-', 1)[0] for w in where}) > 1:
                bad.append(f'規則 1 {lid}：{sorted(where)} 共用 {kk}')
        gv = [(f"{lid}-{s['id']}", square_consts(v['stem'], 'given'), square_consts(v['stem'], 'asked')) for s in bank['slots'] for v in s['variants']]
        for sa, ga, _ in gv:
            for sb, _, ab in gv:
                if sa != sb and ga & ab:
                    bad.append(f'規則 1 {lid}：{sa} 題幹給出的完全平方式回答了 {sb}（{sorted(ga & ab)}）')
        quiz_keys[lid] = per
        gv_all.extend(gv)
    # 單元總測驗混抽六堂：跨堂也不能用題幹的完全平方式回答另一題
    for sa, ga, _ in gv_all:
        for sb, _, ab in gv_all:
            if sa.rsplit('-', 1)[0] != sb.rsplit('-', 1)[0] and ga & ab:
                bad.append(f'規則 3：{sa} 題幹給出的完全平方式回答了 {sb}（{sorted(ga & ab)}）')
    fam = []
    for lid in LESSONS:
        for s in load(f'content/quizzes/{lid}.json')['slots']:
            if in_family(lid, s['id']):
                for v in s['variants']:
                    fam.append((f"{lid}-{s['id']}", half_keys(v['stem'] + '\n' + '\n'.join(v['options']), given=True), half_keys(v['stem'])))
    for sa, ga, ka in fam:
        for sb, gb, kb in fam:
            if sa < sb and (ka & kb or ga & kb or gb & ka):
                bad.append(f'規則 10：配方族 {sa} 與 {sb} 是同一個完全平方 {sorted((ka & kb) | (ga & kb) | (gb & ka))}（同卷做完一題就有另一題的答案）')
    textbook_pub = set()
    for lid in LESSONS:
        pubtext = '\n'.join(visible(s_) + '\n' + after_txt(s_) for s_ in built_slides(lid))
        pk = {kk for kk in pub_keys(pubtext) if kk[0] == 'eq' or kk[:2] == ('m', 'eq')}
        crop_k = pub_keys('\n'.join(CROPS.get(f_['src'].split('/')[-1].removesuffix('.png'), '') for s_ in built_slides(lid) for f_ in s_.get('figures', [])))
        for other in LESSONS:
            for s in load(f'content/homework/{other}.json')['slots']:
                for i_, v in enumerate(s['variants'], 1):
                    for kk in (keys(v['stem']) | mkeys(v['stem'])) & crop_k:
                        if kk[0] == 'eq' or kk[:2] == ('m', 'eq'):
                            bad.append(f'規則 11d：作業 {other}-{s["id"]}-{i_} 的 {kk} 在 {lid} 的課本截圖裡已印出結果（課本原題也要換計分變式）')
        for other in LESSONS:
            for s in load(f'content/homework/{other}.json')['slots']:
                for i_, v in enumerate(s['variants'], 1):
                    tb_ = '課本 4-2 p.' in v['solution'] or '會考' in v['solution'] or '基測' in v['solution'] or '觀測站' in v['solution']
                    for kk in (keys(v['stem']) | mkeys(v['stem'])) & pk:
                        if tb_:  # 第 7 次複審：課本原題在課堂公布過答案仍進計分作業，列出待老師決定（最終已知限制）
                            textbook_pub.add(f'{other}-{s["id"]}-{i_}')
                        else:
                            bad.append(f'規則 11b：作業 {other}-{s["id"]}-{i_} 的 {kk} 已在 {lid} 的課堂頁面公布過（計分變式要換係數）')
    for lid in LESSONS:
        pubtext = '\n'.join(visible(s_) + '\n' + after_txt(s_) + '\n' + (s_.get('activity') or {}).get('prompt', '')
                            + '\n'.join(it.get('prompt', '') for it in (s_.get('activity') or {}).get('items', [])) for s_ in built_slides(lid))
        # 判別式：只算課堂上真的算出判別式的頁（提到判別式或 b²－4ac）
        dtext = '\n'.join(visible(s_) + '\n' + after_txt(s_) + '\n'.join(it.get('prompt', '') for it in (s_.get('activity') or {}).get('items', []))
                           for s_ in built_slides(lid) if re.search(r'判別式|b\^2-4ac|b²－4ac', visible(s_) + (s_.get('activity') or {}).get('explanation', '')))
        pdk, ppk = disc_keys(dtext), pconst_keys(pubtext)
        for other in LESSONS[LESSONS.index(lid):]:
            for kind_, path_ in (('作業', f'content/homework/{other}.json'), ('課後檢核', f'content/quizzes/{other}.json')):
                for s in load(path_)['slots']:
                    for i_, v in enumerate(s['variants'], 1):
                        if '課本 4-2 p.' in v.get('solution', v.get('explanation', '')) or '會考' in v.get('solution', '') or '基測' in v.get('solution', ''):
                            continue
                        hit = pconst_keys(v['stem']) & ppk
                        if s['id'] in DISC_FAMILY.get(other, ()):
                            hit |= disc_keys(v['stem']) & pdk
                        for kk in hit:
                            bad.append(f'規則 11c：{kind_} {other}-{s["id"]}-{i_} 的 {kk} 已在 {lid} 的課堂頁面公布過')
    bad += item_repeats([(lid, built_slides(lid)) for lid in LESSONS])
    qpub = {}
    for lid in LESSONS:
        for s in load(f'content/quizzes/{lid}.json')['slots']:
            for i_, v in enumerate(s['variants'], 1):
                txt_ = '\n'.join([v['stem'], *v['options'], v.get('explanation', '')])
                for kk in {k_ for k_ in half_keys(txt_ + '\n' + dollarize(txt_), given=True) if k_[0] == 'half'}:
                    qpub.setdefault(kk, set()).add(lid)
    for lid in LESSONS:
        for s in load(f'content/homework/{lid}.json')['slots']:
            if not in_family(lid, s['id']):
                continue
            for i_, v in enumerate(s['variants'], 1):
                if '課本 4-2 p.' in v['solution'] or '觀測站' in v['solution'] or '會考' in v['solution'] or '基測' in v['solution']:
                    continue
                for kk in half_keys(v['stem']) & set(qpub):
                    if qpub[kk] - {lid}:  # 同堂作業本來就沿用檢核題（補強），只看別堂檢核公布的
                        bad.append(f'規則 12q：作業 {lid}-{s["id"]}-{i_} 要求的 {kk} 已由 {sorted(qpub[kk] - {lid})} 的課後檢核公布（整節作業可能在檢核之後派發）')
    print(f'△ 規則 11b（待老師決定）：課本原題在課堂公布過答案、仍在計分作業的變式 {len(textbook_pub)} 題：{sorted(textbook_pub)}')
    # 規則 12（第 2 次複審）：課堂上已公布的完全平方（頁面、公布後的解析、參考解答），不能再當後面配方族題目或補方操作的答案
    pub, per_lesson_pub, prev_pub = set(), {}, set()
    for lid in LESSONS:
        for s_ in built_slides(lid):
            a_ = s_.get('activity') or {}
            rtxt = after_txt(s_)
            prompts_ = [it['prompt'] for it in a_.get('items', [])] or [a_.get('prompt', '')]
            asks = set().union(*[half_keys(pq) for pq in prompts_ if re.search(r'□|' + chr(92) * 2 + 'square|補|拼|underline', pq)]) if a_.get('type') in ('numeric', 'single') else set()
            if a_.get('type') == 'manipulate':
                asks = half_keys(asked_text(s_))
            for kk in (asks & prev_pub) if s_['id'] not in ('b-def', 'c-balance') else ():
                bad.append(f'規則 12 {lid}/{s_["id"]}：要學生補的完全平方 {kk} 在前面的課已公布過')
            # 第 6 次複審：頁面上（含工作範例的步驟）寫出的完全平方式也算公布（b-ex3 的 x²＋5x＋25/4）
            vtxt = visible(s_)
            pub |= half_keys(rtxt + '\n' + dollarize(rtxt) + '\n' + expanded_only(vtxt), given=True) | asks
        per_lesson_pub[lid] = set(pub)
        prev_pub = set(pub)
    for lid in LESSONS:
        for s in load(f'content/quizzes/{lid}.json')['slots']:
            if in_family(lid, s['id']):
                for i_, v in enumerate(s['variants'], 1):
                    for kk in half_keys(v['stem']) & per_lesson_pub[lid]:
                        bad.append(f'規則 12：{lid}-{s["id"]}-{i_} 要求的完全平方 {kk} 在課堂上已公布過')
    for i, a in enumerate(LESSONS):
        for b in LESSONS[i + 1:]:
            for kk in set(quiz_keys[a]) & set(quiz_keys[b]):
                bad.append(f'規則 3：{sorted(quiz_keys[a][kk])} 與 {sorted(quiz_keys[b][kk])} 共用 {kk}')
    raid = load('content/raids/g8-4-2f.json')
    gen = [it for kind in ('attack', 'shield', 'ultimate') for it in raid['pools'][kind]]
    rk = {}
    for it in gen:
        for kk in keys(quiz_text(it)):
            rk.setdefault(kk, set()).add(it['id'])
    for kk, ids in rk.items():
        if len(ids) > 1:
            bad.append(f'規則 4：{sorted(ids)} 共用 {kk}')
    new_keys = {kk: ids for kk, ids in rk.items() if any(int(i.rsplit('-', 1)[1]) >= 4 for i in ids)}
    page_keys = {}
    for lid in LESSONS:
        slides = built_slides(lid)
        vis = {s['id']: keys(visible(s)) for s in slides}
        ask = {s['id']: keys(asked_text(s)) for s in slides}
        for sid, ks in vis.items():
            page_keys.setdefault(lid, set()).update(ks)
            for kk in ks & set(quiz_keys[lid]):
                bad.append(f'規則 2 {lid}/{sid}：頁面出現課後檢核 {sorted(quiz_keys[lid][kk])} 的 {kk}')
            # 規則 11（複審第 3 項）：單元總測驗與魔王戰會抽到六堂的課後檢核，任何一堂公開的頁面（含暖身）都不能出現別堂檢核題的方程式
            for other in LESSONS:
                if other == lid:
                    continue
                for kk in ks & set(quiz_keys[other]):
                    if kk[0] == 'eq':
                        bad.append(f'規則 11 {lid}/{sid}：頁面出現 {other} 課後檢核 {sorted(quiz_keys[other][kk])} 的 {kk}（單元總測驗、魔王戰會抽到）')
            for kk in ks & set(new_keys):
                bad.append(f'規則 5 {lid}/{sid}：頁面出現魔王戰新增題 {sorted(new_keys[kk])} 的 {kk}')
        for s1, ks in ask.items():
            for s2, vs in vis.items():
                if s1 == s2:
                    continue
                for kk in ks & vs:
                    if (lid, s1, s2) not in ALLOW:
                        bad.append(f'規則 7 {lid}：{s1} 問的 {kk} 出現在 {s2}')
    # 規則 16（第 6 次複審）：課堂上學生看得到的內容（頁面、截圖、公布後的解析與批改提醒）不能回答任何一堂課後檢核或魔王戰題
    # （含鏡像、寫出的完全平方式、同除首項係數後的補方）
    qk = {}
    for lid in LESSONS:
        for s in load(f'content/quizzes/{lid}.json')['slots']:
            for i_, v in enumerate(s['variants'], 1):
                for kk in keys(v['stem']) | mkeys(v['stem']):
                    qk.setdefault(kk, set()).add(f'{lid}-{s["id"]}-{i_}')
    for it in gen:
        for kk in keys(it['stem']) | mkeys(it['stem']):
            qk.setdefault(kk, set()).add(it['id'])
    for lid in LESSONS:
        for s_ in built_slides(lid):
            for kk in pub_keys(visible(s_) + chr(10) + after_txt(s_)) & set(qk):
                if kk[0] in ('eq', 'm'):
                    bad.append(f'規則 16 {lid}/{s_["id"]}：課堂公布的 {kk} 回答了 {sorted(qk[kk])}')
    # 規則 5m（第 5 次複審 c-ex4 → 魔王戰 c-q9-5）：魔王戰新增題不能是課堂公布內容（含公布後的解析、批改提醒）的 x→－x 鏡像
    new_m = {}
    for it in gen:
        if int(it['id'].rsplit('-', 1)[1]) >= 4:
            for kk in mkeys(it['stem']):
                if kk[1] == 'eq':
                    new_m.setdefault(kk, set()).add(it['id'])
    for lid in LESSONS:
        for s_ in built_slides(lid):
            for kk in mkeys(visible(s_) + chr(10) + after_txt(s_)) & set(new_m):
                bad.append(f'規則 5m {lid}/{s_["id"]}：課堂公布的方程式和魔王戰新增題 {sorted(new_m[kk])} 只差 x→－x {kk}')
    allpages = set().union(*page_keys.values())
    for it in raid['pools']['analysis']:
        first = it['stem'].split('\n')[0]
        for kk in keys(first):
            if kk in allpages:
                bad.append(f'規則 6：分析題 {it["id"]} 的原題 {kk} 在課堂頁面出現過')
            if kk in rk:
                bad.append(f'規則 6：分析題 {it["id"]} 的原題 {kk} 是一般題 {sorted(rk[kk])} 問的')
    hk = {}
    n_hw = 0
    for lid in LESSONS:
        hw = load(f'content/homework/{lid}.json')
        for s in hw['slots']:
            for i, v in enumerate(s['variants'], 1):
                n_hw += 1
                for kk in keys('\n'.join([v['stem'], v['answer'], v['solution']])):
                    hk.setdefault(kk, set()).add(f"{lid}-{s['id']}")
    for kk, where in hk.items():
        if len(where) > 1:
            bad.append(f'規則 8：作業 {sorted(where)} 共用 {kk}')
    # 規則 9：用平台的 pickItems 實際抽卷（每堂各 2000 張＋整節 2000 張）。比對「題幹給出的」與「另一題要求的」：
    # 方程式、題幹明列的根（root_eqs）、題幹寫出的特定數值（判別式、k、p、m 的值）對上另一題答案的數值。
    hw_keys = {}
    for lid in LESSONS:
        hw = load(f'content/homework/{lid}.json')
        for s in hw['slots']:
            for i, v in enumerate(s['variants']):
                tb_ = '課本 4-2 p.' in v['solution'] or '觀測站' in v['solution'] or '會考' in v['solution'] or '基測' in v['solution']
                mk_ = set() if tb_ else mkeys(v['stem'])
                g = keys(v['stem']) | mk_ | root_eqs(v['stem']) | given_values(v['stem']) | square_consts(v['stem'], 'given')
                a_ = keys('\n'.join([v['stem'], v['answer'], v['solution']])) | mk_ | root_eqs(v['answer']) | answer_values(v['answer']) | square_consts(v['stem'], 'asked')
                if s['id'] in DISC_FAMILY.get(lid, ()):
                    dk_ = disc_keys(v['stem'])
                    g, a_ = g | dk_, a_ | dk_
                if in_family(lid, s['id']):
                    hk_ = half_keys(v['stem'])
                    g, a_ = g | hk_, a_ | hk_
                    for kk in (hk_ & per_lesson_pub[lid]) if '課本' not in v['solution'] and '觀測站' not in v['solution'] else ():
                        bad.append(f'規則 12：作業 {lid}-{s["id"]} 要求的完全平方 {kk} 在課堂上已公布過')
                hw_keys[f"{lid}:{s['id']}#{i}"] = dict(g=sorted(map(str, g)), a=sorted(map(str, a_)))
    import subprocess
    import tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as fh:
        json.dump(hw_keys, fh, ensure_ascii=False)
    res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-4-2-hwsample.mjs'), '2000', fh.name], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
    Path(fh.name).unlink()
    print(res.stdout.strip())
    if res.returncode != 0:
        bad.append('規則 9：pickItems 實際抽卷有同卷互給答案（見上）')
    def ac_key(stem):
        mm = re.search(r'\$(\d*)x\^2\+bx\+(\d+)=0\$', stem)
        return {('ac', int(mm.group(1) or 1) * int(mm.group(2)))} if mm else set()
    for lid in LESSONS:
        for kind_, path_ in (('課後檢核', f'content/quizzes/{lid}.json'), ('作業', f'content/homework/{lid}.json')):
            for s in load(path_)['slots']:
                ks_ = [(i_, ((keys(v['stem']) | half_keys(v['stem']) | ac_key(v['stem'])) if in_family(lid, s['id']) else (keys(v['stem']) | ac_key(v['stem'])))
                        | (disc_keys(v['stem']) if s['id'] in DISC_FAMILY.get(lid, ()) else set()))
                       for i_, v in enumerate(s['variants'], 1)]
                for i1, k1 in ks_:
                    for i2, k2 in ks_:
                        if i1 < i2 and k1 & k2:
                            bad.append(f'規則 14 {kind_} {lid}-{s["id"]}：第 {i1}、{i2} 題是同一個計算 {sorted(map(str, k1 & k2))}（補強作業會同卷）')
    KIND_WORDS = ['無解', '重根', '相異兩根', '兩個不同的解', '小於 0', '等於 0', '大於 0', '平方數', '整數解', '有理數']
    for lid in LESSONS:
        stems = {}
        for s in load(f'content/quizzes/{lid}.json')['slots']:
            stems.setdefault(s['id'], (s['topic'], []))[1].extend(v['stem'] for v in s['variants'])
        for s in load(f'content/homework/{lid}.json')['slots']:
            stems.setdefault(s['id'], (s['topic'], []))[1].extend(v['stem'] for v in s['variants'])
        for sid, (topic, sts) in stems.items():
            for w in KIND_WORDS:
                if w in topic and not all(w in st for st in sts):
                    bad.append(f'規則 13 {lid}-{sid}：題型名稱「{topic}」寫出「{w}」，但不是每一題的題幹都這樣說（學生端收得到題型名稱）')
    for b_ in bad:
        print('✗', b_)
    n_keys = sum(len(v) for v in quiz_keys.values())
    print(f"{'✓' if not bad else '✗'} 互給答案 {len(bad)} 筆（課後檢核 {n_keys} 個鍵、魔王戰一般題 {len(gen)} 題、作業 {n_hw} 題）")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
