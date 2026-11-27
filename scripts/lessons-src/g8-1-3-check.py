r"""八上 1-3：用 SymPy 核算盤點清單的官方答案，以及課程裡每一格數值答案。

用法（在專案根目錄執行）：
  node scripts/lessons-src/g8-1-3.mjs          # 產生 scripts/lessons-src/g8-1-3-checks.json
  python -X utf8 scripts/lessons-src/g8-1-3-check.py

inventory（content/sources/g8-1-3-inventory.json）：
- expand：expand(sympy) 要等於教用版答案 poly。
- div：num ÷ den 的商式 q、餘式 r（sympy.div）要等於教用版。被除式次數低於除式時商式 0、餘式＝被除式。
- fill：(　)＝product ÷ known，要整除並等於 poly。
- findA：A＝cancel(sympy) 要是多項式並等於 poly（求除式時另外確認整除）。
- region：周長、面積的式子展開後要等於教用版。
checks（課程，g8-1-3.mjs 產生）：
- coef：expand(cancel(expr)) 的 x^deg 係數（cancel 之後必須是多項式）。
- divq／divr：num ÷ den 的商式 x^deg 係數／餘式（除式是單項式或一次式）。
- value：數值。
另外核對課程中操作題的 check、預測題的正確選項（PREDICT）。
"""
import json
import sys
from pathlib import Path

from sympy import Poly, Rational, cancel, div, expand, nsimplify, simplify, symbols, sympify

ROOT = Path(__file__).resolve().parents[2]
x = symbols('x')
NAMES = {'x': x, 'Rational': Rational}
bad = 0
n_ok = 0


def E(s):
    return sympify(str(s), locals=NAMES, rational=True)


def num(s):
    s = str(s).replace('−', '-').replace(' ', '')
    return nsimplify(sympify(s, rational=True))


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


def ok():
    global n_ok
    n_ok += 1


def poly_of(e, where):
    e = cancel(E(e) if isinstance(e, str) else e)
    p = Poly(expand(e), x)  # 不是多項式會丟例外
    return p


def coef(e, deg, where):
    e = cancel(E(e))
    num_, den_ = e.as_numer_denom()
    if den_.has(x):
        raise ValueError(f'{where}：{e} 不是多項式')
    return Poly(expand(e), x).coeff_monomial(x**deg)


def divide(n, d):
    if E(n).is_Integer and E(d).is_Integer:  # 整數的除法（37÷7）：商與餘數
        qq, rr = divmod(int(E(n)), int(E(d)))
        return E(qq), E(rr)
    q, r = div(Poly(E(n), x), Poly(E(d), x), domain='QQ')
    return q.as_expr(), r.as_expr()


def check_inventory():
    inv = json.loads((ROOT / 'content/sources/g8-1-3-inventory.json').read_text(encoding='utf8'))
    for it in inv['items']:
        for p in it['problems']:
            where = f"{it['label']}：{p['expr']}"
            t = p['type']
            if t == 'expand':
                got = expand(E(p['sympy']))
                (ok() if simplify(got - E(p['poly'])) == 0 else fail(f'{where} 展開得 {got}，教用版 {p["poly"]}'))
            elif t == 'div':
                q, r = divide(p['num'], p['den'])
                (ok() if simplify(q - E(p['q'])) == 0 and simplify(r - E(p['r'])) == 0 else fail(f'{where} 商 {q} 餘 {r}，教用版 {p["q"]}、{p["r"]}'))
                # 餘式的次數要比除式低
                if E(p['r']) != 0 and E(p['den']).has(x) and Poly(E(p['r']), x).degree() >= Poly(E(p['den']), x).degree():
                    fail(f'{where} 餘式次數沒有比除式低')
            elif t == 'fill':
                q, r = divide(p['product'], p['known'])
                (ok() if r == 0 and simplify(q - E(p['poly'])) == 0 else fail(f'{where} 得 {q}（餘 {r}），教用版 {p["poly"]}'))
            elif t == 'findA':
                a = cancel(E(p['sympy']))
                if a.as_numer_denom()[1].has(x):
                    fail(f'{where} A 不是多項式（沒有整除）')
                (ok() if simplify(a - E(p['poly'])) == 0 else fail(f'{where} A＝{a}，教用版 {p["poly"]}'))
            elif t == 'region':
                (ok() if simplify(expand(E(p['perimeter'])) - E(p['perimeterPoly'])) == 0 else fail(f'{where} 周長'))
                (ok() if simplify(expand(E(p['area'])) - E(p['areaPoly'])) == 0 else fail(f'{where} 面積'))
            else:
                fail(f'{where} 未知的型別 {t}')
    return sum(len(i['problems']) for i in inv['items'])


def check_lessons():
    checks = json.loads((ROOT / 'scripts/lessons-src/g8-1-3-checks.json').read_text(encoding='utf8'))
    for c in checks:
        where = f"{c['id']}（{c.get('prompt', '')}）"
        want = num(c['answer'])
        try:
            if c['kind'] == 'coef':
                got = coef(c['expr'], c['deg'], where)
            elif c['kind'] == 'divq':
                q, _ = divide(c['num'], c['den'])
                got = Poly(q, x).coeff_monomial(x**c['deg'])
            elif c['kind'] == 'divr':
                _, got = divide(c['num'], c['den'])
            elif c['kind'] == 'value':
                got = E(c['expr'])
            else:
                raise ValueError(f"未知的 kind {c['kind']}")
        except Exception as e:  # noqa: BLE001
            fail(f'{where}：{e}')
            continue
        (ok() if simplify(nsimplify(got) - want) == 0 else fail(f'{where} 算出 {got}，課程寫 {c["answer"]}'))
    return len(checks)


# 操作題與預測題（課程 JSON 裡的 check 字串、正確選項）：用 SymPy 獨立算一次
MANIP = {
    'a-tiles-q': ('a*b==8 && (a==2 || b==2)', lambda: {(a, b) for a in range(1, 7) for b in range(1, 4) if a * b == 8 and 2 in (a, b)} == {(4, 2)}),
    'b-align-q': ('s==1', lambda: True),  # 第二列（x 項 × 被乘式）次數都多 1：往左移 1 格
    'c-area-q': ('k==4', lambda: cancel(E('12*x**2') / E('3*x')) == 4 * x),
    'd-tiles-q': ('k==5', lambda: divide('x**2+7*x+10', 'x+2') == (x + 5, 0)),
    'e-frac-q': ('n==2', lambda: E('3*x') * Rational(2, 3) == 2 * x),
    'f-identity-q': ('r==6', lambda: divide('x**2+4*x+9', 'x+1') == (x + 3, 6)),
}
PREDICT = {
    'a-predict-q': ('$24x^2$', lambda: expand(E('4*x*6*x')) == 24 * x**2),
    'b-predict-q': ('4 項', lambda: len(Poly(expand(E('(x**2+2*x+3)*(x+1)')), x).terms()) == 4),
    'c-predict-q': ('$3x$', lambda: divide('6*x**2', '2*x') == (3 * x, 0)),
    'e-predict-q': ('$8$', lambda: divide('x**2+4', 'x+2')[1] == 8),
    'f-predict-q': ('$x^2+x+1$', lambda: expand(E('(x+2)*(x-1)+3')) == x**2 + x + 1),
}


def check_activities():
    n = 0
    for c in 'abcdef':
        les = json.loads((ROOT / f'content/lessons/g8-1-3{c}.json').read_text(encoding='utf8'))
        for s in les['slides']:
            a = s.get('activity') or {}
            if a.get('id') in MANIP:
                chk, fn = MANIP[a['id']]
                n += 1
                (ok() if a.get('check') == chk and fn() else fail(f"{a['id']} 的 check {a.get('check')}"))
            if a.get('id') in PREDICT:
                right, fn = PREDICT[a['id']]
                n += 1
                good = [a['options'][i] for i in a.get('correct', [])]
                (ok() if good == [right] and fn() else fail(f"{a['id']} 的正確選項 {good}"))
            if a.get('type') == 'single' and a.get('correct') and a['id'] not in PREDICT:
                fail(f"{a['id']} 有正確選項但沒有核算")
            if a.get('type') == 'manipulate' and a['id'] not in MANIP:
                fail(f"{a['id']} 操作題沒有核算")
    return n


# ───────── 示範與講解裡手寫的除法步驟（2026-11-26 Codex 複審：f-ex12-practice 的示範無法整除） ─────────
import importlib.util as _ilu  # noqa: E402
import re as _re  # noqa: E402

_ps = _ilu.spec_from_file_location('g813polys', ROOT / 'scripts/quiz-src/g8-1-3-polys.py')
PL = _ilu.module_from_spec(_ps)
_ps.loader.exec_module(PL)


def _P(s):
    return PL.parse(PL.clean(s))


def long_steps(n, d):
    """直式除法每一次商：(商的一項, 乘回的式子, 相減後的式子)。"""
    cur = Poly(expand(n), x)
    pd = Poly(expand(d), x)
    out = []
    while not cur.is_zero and cur.degree() >= pd.degree():
        t = (cur.LC() / pd.LC()) * x**(cur.degree() - pd.degree())
        prod = expand(t * d)
        cur = Poly(expand(cur.as_expr() - prod), x)
        out.append((t, prod, cur.as_expr()))
    return out


DIV_RE = _re.compile(r'\(([^()]+)\) ÷ \(([^()]+)\)')


def check_demo_text(slide_id, captions, body=''):
    """captions：逐步說明。第一個寫出「(N) ÷ (D)」的地方定出除法，其後每一句的「商 Q」「÷ (…) ＝ Q」「乘回 P」「相減得 E」
    依序和 SymPy 的直式除法比對；body 裡的「剩下 E」要等於第一次相減的結果。回傳 (比對項數, 錯誤清單)。"""
    text = ' '.join(captions) + ' ' + body
    m = next((mm for mm in DIV_RE.finditer(text) if (lambda e: e is not None and e.has(x) and Poly(e, x).degree() >= 2)(_P(mm.group(1)))), None)
    if not m:
        return 0, []  # 只有「(−6x) ÷ (3x)」這種單項式相除的說明，沒有寫出整題的除法
    n, d = _P(m.group(1)), _P(m.group(2))
    steps = long_steps(n, d)
    errs, cnt, k = [], 0, 0
    for cap in captions:
        if not _re.search(r'商 |＝ |乘回 |相減得 ', cap) or '已做好' in cap or DIV_RE.search(cap) and '商' not in cap and '乘回' not in cap:
            continue
        if k >= len(steps):
            break
        t, prod, diff = steps[k]
        mq = _re.search(r'商 ([^，]+?)(?:，|$)', cap) or _re.search(r'÷ \([^()]+\) ＝ ([^，]+?)(?:，|$)', cap)
        mp = _re.search(r'乘回 ([^，]+?)(?:，|$)', cap)
        me = _re.search(r'相減得 ([^，：]+?)(?:，|：|$)', cap)
        if mq:
            cnt += 1
            v = _P(mq.group(1).replace('＋', '+'))
            if v is None or expand(v - t) != 0:
                errs.append(f'{slide_id}：「{cap}」的商應該是 {t}')
        if mp:
            cnt += 1
            v = _P(mp.group(1))
            if v is None or expand(v - prod) != 0:
                errs.append(f'{slide_id}：「{cap}」乘回應該是 {prod}')
        if me:
            cnt += 1
            v = _P(me.group(1))
            if v is None or expand(v - diff) != 0:
                errs.append(f'{slide_id}：「{cap}」相減應該得 {diff}')
        k += 1
    mb = _re.search(r'剩下 ([^：，。]+?)[：，。]', body)
    if mb and steps:
        cnt += 1
        v = _P(mb.group(1))
        if v is None or expand(v - steps[0][2]) != 0:
            errs.append(f'{slide_id}：內文「剩下 {mb.group(1)}」應該是 {steps[0][2]}')
    return cnt, errs


def check_chain(slide_id, lines):
    """逐步解題的算式鏈：「…÷(D)」的下一行「＝E」要整除且等於商；「N 除以 A 得商式 Q，餘式 R」要能整除（A 是多項式），
    「A 除以 D 得商式 Q，餘式 R」的最後一行要等於 D·Q＋R。回傳 (比對項數, 錯誤清單)。"""
    tex = [PL.clean(t) for t in lines]
    errs, cnt = [], 0
    for i, t in enumerate(tex[:-1]):
        if '÷' in t and tex[i + 1].strip().startswith('='):
            left = t.split('=')[-1]
            a, b = left.split('÷')
            na, nb, e = _P(a), _P(b), _P(tex[i + 1].strip()[1:])
            if None in (na, nb, e):
                continue
            cnt += 1
            q, r = div(Poly(na, x), Poly(nb, x), domain='QQ')
            if r.as_expr() != 0 or expand(q.as_expr() - e) != 0:
                errs.append(f'{slide_id}：{lines[i]} → {lines[i + 1]} 不對（商 {q.as_expr()}，餘 {r.as_expr()}）')
    joined = ' '.join(lines)
    m = _re.search(r'\$([^$]+)\$ 除以 A\s*(?:得商式)?\s*.*?商式 \$([^$]+)\$，餘式 \$([^$]+)\$', joined)
    if m:
        n, q, r = (_P(g) for g in m.groups())
        if None not in (n, q, r):
            cnt += 1
            qq, rr = div(Poly(expand(n - r), x), Poly(q, x), domain='QQ')
            last = _P(PL.clean(lines[-1]).split('=')[-1])
            if rr.as_expr() != 0:
                errs.append(f'{slide_id}：「{m.group(0)}」移項後無法整除，A 不是多項式')
            elif last is not None and expand(last - qq.as_expr()) != 0:
                errs.append(f'{slide_id}：最後一行 {lines[-1]} 應該是 A＝{qq.as_expr()}')
    m = _re.search(r'A 除以 \$([^$]+)\$\s*(?:得)?商式 \$([^$]+)\$，餘式 \$([^$]+)\$', joined)
    if m:
        dd, q, r = (_P(g) for g in m.groups())
        last = _P(PL.clean(lines[-1]).split('=')[-1])
        if None not in (dd, q, r, last):
            cnt += 1
            if expand(dd * q + r - last) != 0:
                errs.append(f'{slide_id}：最後一行 {lines[-1]} 應該是 {expand(dd * q + r)}')
    return cnt, errs


def check_demos():
    n = 0
    for c in 'abcdef':
        les = json.loads((ROOT / f'content/lessons/g8-1-3{c}.json').read_text(encoding='utf8'))
        for s in les['slides']:
            if s['id'].endswith('-error') or not s.get('interactive'):
                continue  # 錯誤分析刻意寫錯
            it = s['interactive']
            k1, e1 = check_demo_text(s['id'], it.get('steps', []), s.get('body', ''))
            lines = [sh['text'] for sh in it['shapes'] if sh.get('type') == 'text' and sh.get('text')]
            k2, e2 = check_chain(s['id'], lines)
            n += k1 + k2
            for e in e1 + e2:
                fail(e)
            if k1 + k2 and not (e1 + e2):
                for _ in range(k1 + k2):
                    ok()
    return n


def demo_selftest():
    """回歸案例：Codex 複審抓到的 f-ex12-practice 舊示範、故意改錯的直式說明，都要抓得到。"""
    old = ['示範：$2x^2+9x+1$ 除以 A', '得商式 $x+4$，餘式 $5$', '$2x^2+9x-4=A\\times(x+4)$', '$A=(2x^2+9x-4)\\div(x+4)$', '$=2x-1$']
    assert check_chain('old', old)[1], 'DEMO SELFTEST 1'
    assert check_demo_text('old', ['示範（另一題）：(3x²＋7x−4) ÷ (x＋3)', '商 3x，乘回 3x²＋9x，相減得 −2x＋4', '商 −2，乘回 −2x−6，相減得 2'])[1], 'DEMO SELFTEST 2'
    assert not check_demo_text('ok', ['示範（另一題）：(3x²＋7x−4) ÷ (x＋3)', '商 3x，乘回 3x²＋9x，相減得 −2x−4', '商 −2，乘回 −2x−6，相減得 2'])[1], 'DEMO SELFTEST 3'
    print('✓ 示範除法的回歸案例 3 個都抓得到')


if __name__ == '__main__':
    ni = check_inventory()
    nl = check_lessons()
    na = check_activities()
    demo_selftest()
    nd = check_demos()
    print(f"{'✓' if not bad else '✗'} 盤點 {ni} 題、課程數值格 {nl} 筆、操作與預測 {na} 筆、示範與講解的除法 {nd} 項：{n_ok} 項一致，{bad} 項不一致")
    sys.exit(1 if bad else 0)
