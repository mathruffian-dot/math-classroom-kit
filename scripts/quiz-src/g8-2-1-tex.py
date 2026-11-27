r"""八上 2-1 自查腳本共用：把題目文字（LaTeX 或 Unicode 寫法）裡的數學式轉成 SymPy 值，並抽出「題目的關鍵」。

給 g8-2-1-singlecheck.py、g8-2-1-dupcheck.py、scripts/lessons-src/g8-2-1-leakcheck.py、g8-2-1-rubriccheck.py 用（只讀檔、不寫檔）。

value(tex)：一段數學式（可含 \sqrt、\dfrac、帶分數、^{k}、\times、\pm、√、＝ 以外的符號）→ SymPy 值；有 \pm 時回傳 (正, 負) 兩個值的 tuple。
keys(text)：題目在問／在講「哪一個數」的關鍵集合：
  ('r', v)：根號內（或平方根、面積、a²＝…）的數 v——同一個 v 代表同一個「開根號」的對象；
  ('lin', 根, 一次式)：「根 是 一次式 的平方根」這種反求未知數的題目。
eqvals(text)：文字裡寫在「＝」兩側、單獨是一個數的值（判斷有沒有寫出答案）。
"""
import re

from sympy import Rational, nsimplify, simplify, sqrt, sympify

R = Rational


def _brace(s, i):
    """s[i] 是 '{'，回傳對應 '}' 的位置。"""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return j
    raise ValueError('大括號不成對')


def to_py(t):
    """LaTeX／Unicode 數學式 → Python（SymPy）可讀的式子；\\pm 換成記號 PM。"""
    t = t.replace('$', '').replace(r'\left', '').replace(r'\right', '').replace(r'\displaystyle', '')
    t = t.replace('－', '-').replace('−', '-').replace('＋', '+').replace('×', '*').replace('÷', '/').replace('（', '(').replace('）', ')').replace('²', '^2')
    t = t.replace(r'\times', '*').replace(r'\cdot', '*').replace(r'\div', '/').replace(r'\pm', 'PM').replace('±', 'PM').replace(' ', '')
    t = t.replace(r'\fallingdotseq', '≒')
    # 帶分數：3\dfrac{1}{16} → (3+1/16)
    t = re.sub(r'(\d+)\\d?frac\{(\d+)\}\{(\d+)\}', r'(\1+(\2)/(\3))', t)
    out = ''
    i = 0
    while i < len(t):
        if t.startswith(r'\sqrt{', i):
            j = _brace(t, i + 5)
            out += f'sqrt({to_py(t[i + 6:j])})'
            i = j + 1
        elif t.startswith(r'\dfrac{', i) or t.startswith(r'\frac{', i):
            k = t.index('{', i)
            j = _brace(t, k)
            k2 = j + 1
            j2 = _brace(t, k2)
            out += f'(({to_py(t[k + 1:j])})/({to_py(t[k2 + 1:j2])}))'
            i = j2 + 1
        elif t[i] == '{':
            j = _brace(t, i)
            out += f'({to_py(t[i + 1:j])})'
            i = j + 1
        else:
            out += t[i]
            i += 1
    out = out.replace('^', '**')
    out = re.sub(r'√\(', 'sqrt(', out)
    out = re.sub(r'√([\d.]+)', r'sqrt(\1)', out)
    out = re.sub(r'(\d)(sqrt|\()', r'\1*\2', out)
    out = re.sub(r'\)(\(|sqrt|\d)', r')*\1', out)
    out = re.sub(r'(\d)([xa])', r'\1*\2', out)
    return out


def value(t):
    """數學式 → SymPy 值（有 ± 時回傳兩個值的 tuple）；看不懂回傳 None。"""
    try:
        p = to_py(t)
        if not p or re.search(r'[a-zA-Z]', p.replace('sqrt', '').replace('PM', '')):
            return None
        if 'PM' in p:
            a = nsimplify(sympify(p.replace('PM', '+'), rational=True))
            b = nsimplify(sympify(p.replace('PM', '-'), rational=True))
            return (a, b) if a.is_number else None
        v = nsimplify(sympify(p, rational=True))
        return v if v.is_number else None
    except Exception:  # noqa: BLE001
        return None


def maths(text):
    return re.findall(r'\$([^$]+)\$', text or '')


def same(u, w):
    try:
        return simplify(nsimplify(u) - nsimplify(w)) == 0
    except Exception:  # noqa: BLE001
        return False


def _num_after(text, pat):
    """pat 後面接的數（$…$ 或純文字）。"""
    out = []
    for m in re.finditer(pat, text):
        rest = text[m.end():]
        mm = re.match(r'\s*\$([^$]+)\$', rest) or re.match(r'\s*([0-9.]+(?:/[0-9]+)?)', rest)
        if mm:
            v = value(mm.group(1))
            if v is not None and not isinstance(v, tuple):
                out.append(v)
    return out


def _num_before(text, pat):
    out = []
    for m in re.finditer(pat, text):
        head = text[:m.start()]
        mm = re.search(r'\$([^$]+)\$\s*$', head) or re.search(r'(?<![\d.x+\-−＋])([0-9.]+(?:/[0-9]+)?|√\(?[0-9./]+\)?)\s*$', head)
        if mm:
            v = value(mm.group(1))
            if v is not None and not isinstance(v, tuple):
                out.append((v, mm.group(1)))
    return out


def radicands(text):
    """所有 \\sqrt{…} 與 √… 的根號內的值。"""
    out = []
    t = text or ''
    for m in re.finditer(r'\\sqrt\{', t):
        try:
            j = _brace(t, m.end() - 1)
        except ValueError:
            continue
        v = value(t[m.end():j])
        if v is not None and not isinstance(v, tuple):
            out.append(v)
    for m in re.finditer(r'√\(([^()]+)\)|√([0-9.]+)', t):
        inner = m.group(1) or m.group(2)
        inner = re.sub(r'^(\d+) (\d+)/(\d+)$', r'\1+\2/\3', inner)
        v = value(inner)
        if v is not None and not isinstance(v, tuple):
            out.append(v)
    return out


def keys(text):
    """題目的關鍵（見檔案開頭）。"""
    t = text or ''
    ks = set()
    for v in radicands(t):
        ks.add(('r', nsimplify(v)))
    for v in _num_after(t, r'面積(?:為|是)'):
        ks.add(('r', v))
    for v in _num_after(t, r'a\^2='):
        ks.add(('r', v))
    # 「1444 的兩個平方根」也算（Codex 第 2 次複審：e 作業 q9 的題幹沒抽出關鍵）
    for v, raw in _num_before(t, r'\s*的(?:兩個|正|負)?平方根'):
        if '\\sqrt' not in raw and '√' not in raw:
            ks.add(('r', v))
    for v in _num_after(t, r'(?:有|共有)'):
        if re.search(r'小(?:正方形)?方格', t):
            ks.add(('r', v))
    for m in re.finditer(r'(\$[^$]+\$|[-−]?\d+|±\d+)\s*是\s*\$([^$]+)\$\s*的(?:正|負)?平方根', t):
        root = value(m.group(1))
        lin = to_py(m.group(2))
        if re.search(r'[a-z]', lin.replace('sqrt', '')):
            r0 = root[0] if isinstance(root, tuple) else root
            ks.add(('lin', nsimplify(abs(r0)) if r0 is not None else None, lin))
            if re.fullmatch(r'[a-z]', lin) and r0 is not None:
                # 「21 是 a 的正平方根」就是 a＝21²：和「√441」「441 的平方根」是同一個配對（Codex 首輪 #8）
                ks.add(('r', nsimplify(r0 * r0)))
    # 題幹或頁面寫出的「已知事實」（Codex 複審 #2、#5）：
    #   \sqrt{X}＝N（N 單獨是一個數）→ 根號內是 N²；N＝k²、k²＝N、(−k)²＝N → 根號內是 N
    facts = set()
    for mth in maths(t):
        # 以 ＝、＜、＞ 切開，只看「＝」相鄰的兩段（15^2=225<250<256=16^2 也要抓到 256＝16²）
        toks = re.split(r'(=|<|>)', mth.replace(r'\left', '').replace(r'\right', ''))
        pairs = [(toks[i - 1], toks[i + 1]) for i in range(1, len(toks) - 1, 2) if toks[i] == '=']
        for a_, b_ in pairs:
            for lhs, rhs in ((a_, b_), (b_, a_)):
                if re.fullmatch(r'\s*\\sqrt\{.+\}\s*', lhs):
                    v = value(rhs)
                    if v is not None and not isinstance(v, tuple) and re.fullmatch(r'\s*-?[\d.]+\s*', rhs):
                        ks.add(('r', nsimplify(v * v)))
                        facts.add(nsimplify(v * v))
                # (1.5)^2、1.5\times1.5（同一個數自乘，第 3 次複審 #4：d-recall 的 1.5×1.5＝2.25）
                sq = re.fullmatch(r'\s*\(?-?[\d.]+\)?\^\{?2\}?\s*', lhs) or re.fullmatch(r'\s*\(?(-?[\d.]+)\)?\s*\\times\s*\(?\1\)?\s*', lhs)
                if sq and re.fullmatch(r'\s*[\d.]+\s*', rhs):
                    ks.add(('r', nsimplify(value(rhs))))
                    facts.add(nsimplify(value(rhs)))
                    if sq.lastindex:  # 1.5\times1.5：底數也記成平方的底數（和 (1.5)^2 一樣）
                        ks.add(('p', nsimplify(abs(value(sq.group(1))))))
    # 夾擠：6^2=36<40<49=7^2、51.84<52<53.29 → 中間單獨的數就是被判斷（不是完全平方數／開根號範圍）的對象（Codex 第 2 次複審 #2）
    for mth in maths(t):
        parts = re.split(r'<|>|\\lt|\\gt', mth)
        for mid in parts[1:-1]:
            if re.fullmatch(r'\s*\d+(?:\.\d+)?\s*', mid):
                ks.add(('r', nsimplify(mid.strip())))
    m = re.search(r'判斷\s*\$([^$]+)\$\s*是不是完全平方數', t)
    if m and value(m.group(1)) is not None:
        ks.add(('r', nsimplify(value(m.group(1)))))
    # 兩個正方形面積相加：「面積分別是 p 和 q……面積的和」→ 根號內是 p＋q（Codex 首輪 #11）
    m = re.search(r'面積分別是\s*\$(\d+)\$\s*和\s*\$(\d+)\$', t)
    if m and '和' in t[m.end():]:
        ks.add(('r', int(m.group(1)) + int(m.group(2))))
    # 平方：(1.2)²、\left(\dfrac{3}{4}\right)^2、(\sqrt{11})^2、7^2、「邊長 7 的正方形，面積」→ ('p', 底數)
    for mth in maths(t):
        plain = mth.replace(r'\left', '').replace(r'\right', '')
        for mm in re.finditer(r'\(((?:[^()]|\([^()]*\))*)\)\^\{?2\}?|(?<![\w.{])(\d+(?:\.\d+)?)\^\{?2\}?', plain):
            b = value(mm.group(1) or mm.group(2))
            if b is not None and not isinstance(b, tuple):
                ks.add(('p', nsimplify(abs(b))))
    for v in _num_after(t, r'邊長(?:為|是)?'):
        if '面積' in t:
            ks.add(('p', v))
    for m in re.finditer(r'(\$[^$]+\$|[-−]?\d+|±\d+)\s*是\s*([0-9]+[x]?[-+−＋][0-9]+|[0-9]*x[-+−＋][0-9]+)\s*的(?:正|負)?平方根', t):
        root = value(m.group(1))
        r0 = root[0] if isinstance(root, tuple) else root
        ks.add(('lin', nsimplify(abs(r0)) if r0 is not None else None, to_py(m.group(2))))
    # 十進位縮放（Codex 第 2 次複審 #3）：(7.3)^2=53.29 和 √5329＝73 只差小數點，等式兩邊換算就互給答案。
    # 根號內是完全平方數（含有限小數）時，再加一個 ('rs', 去掉小數點與成對 0 的整數)；平方根小於 10 的太常見，不加。
    # 題幹「寫出」這個等式（(7.3)^2=53.29、√X＝N）的一方標成 'rsF'；兩邊都只是在問（√5329、53.29 的平方根）不算互給答案，用 linked() 比對。
    for k in list(ks):
        if k[0] == 'r' and k[1] is not None:
            c = scaled(k[1])
            if c is not None:
                ks.add(('rsF' if k[1] in facts else 'rs', c))
    return ks



def linked(a, b):
    """兩組關鍵有沒有互給答案的關係：共同的一般關鍵；或十進位縮放相同、而且至少一方寫出等式（rsF）。"""
    a, b = set(a), set(b)
    if {k for k in a & b if k[0] not in ('rs', 'rsF')}:
        return True
    sa = {k[1]: k[0] for k in a if k[0] in ('rs', 'rsF')}
    sb = {k[1]: k[0] for k in b if k[0] in ('rs', 'rsF')}
    return any('rsF' in (sa[c], sb[c]) for c in set(sa) & set(sb))


def scaled(v):
    """完全平方數 v（整數或有限小數）去掉小數點與成對的 0：53.29、5329、532900 → 5329；不是完全平方數、或平方根小於 10 → None。"""
    try:
        v = Rational(nsimplify(v))
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    for _ in range(4):
        if v.q == 1:
            break
        v *= 100
    if v.q != 1:
        return None
    p = int(v)
    while p % 100 == 0:
        p //= 100
    r = sqrt(p)
    if not r.is_Integer or r < 10:
        return None
    return p


def eqvals(text):
    """文字裡「＝」左右單獨是一個數的值（LaTeX 與 Unicode 都算），也包含 ± 的兩個值。"""
    out = []
    t = text or ''
    pieces = maths(t) + re.findall(r'[-−+0-9()/.√± ＝＋]*＝[-−+0-9()/.√± ＝＋]*', re.sub(r'\$[^$]+\$', ' ', t))
    for pc in pieces:
        pc = pc.replace('＝', '=').replace('≒', '=').replace(r'\fallingdotseq', '=')
        if '=' not in pc:
            continue
        for part in pc.split('='):
            # 只算「單獨一個數」的那一側（整數、小數、分數、帶 ± 或負號）；有根號、次方、運算的那一側是題目或算式，不算寫出答案
            if re.search(r'sqrt|√|\^|\\times|[*]|[<>]', part) or re.search(r'\d\s*[-+]\s*\d', part.replace(r'\pm', '')):
                continue
            v = value(part)
            if v is None:
                continue
            out += list(v) if isinstance(v, tuple) else [v]
    return out


def num(ans):
    """答案字串（√、−、分數、小數）→ SymPy 值。"""
    s = str(ans).replace('−', '-').replace(' ', '')
    s = re.sub(r'(\d)√', r'\1*√', s)
    s = re.sub(r'√\(([^)]+)\)', r'sqrt(\1)', s)
    s = re.sub(r'√([\d.]+)', r'sqrt(\1)', s)
    return nsimplify(sympify(s, rational=True))


def _selftest():
    assert value(r'\sqrt{\dfrac{25}{36}}') == R(5, 6)
    assert value(r'\sqrt{1\dfrac{11}{25}}') == R(6, 5)
    assert value(r'\sqrt{2^{4}\times3^{2}\times7^{2}}') == 84
    assert value(r'\left(\sqrt{\dfrac{2}{3}}\right)^2') == R(2, 3)
    assert value(r'(-\sqrt{18})^2') == 18
    assert value(r'\pm\dfrac{7}{4}') == (R(7, 4), -R(7, 4))
    assert value('√(3/4)') == sqrt(R(3, 4))
    assert ('r', 196) in keys(r'(1) $\sqrt{196}$')
    assert ('r', 13) in keys(r'若 $a>0$，且 $a^2=13$')
    assert ('r', 10) in keys('面積為 $10$ 的正方形，邊長記為？')
    assert ('r', 29) in keys('(1) $29$ 的正平方根')
    assert ('r', R(16, 9)) in keys(r'(3) $1\dfrac{7}{9}$ 的負平方根')
    assert ('r', 324) in keys('圍棋棋盤上有 $324$ 個邊長都是 $1$ 的小正方形方格')
    assert any(k[0] == 'lin' for k in keys(r'若 $-8$ 是 $5x+4$ 的負平方根'))
    assert any(k[0] == 'lin' for k in keys('小婷解「−3 是 x−2 的負平方根，求 x」'))
    assert 14 in eqvals(r'$\sqrt{196}=14$') and R(7, 5) in eqvals(r'$=\dfrac{7}{5}=1.4$')
    # 複審回歸案例：題幹寫出的已知事實要和問同一個數的題目對上
    assert ('r', 576) in keys(r'若 $\sqrt{2^a\times3^2}=24$，則 $a$ 是多少？')
    assert ('r', 289) in keys(r'例如：$81=9^2$，$289=17^2$')
    assert ('r', 81) in keys(r'算 $(-9)^2=81$')
    assert ('r', 361) in keys(r'判斷 $361$ 是不是完全平方數，並說明理由。')
    assert ('r', 289) in keys(r'若 $-17$ 是 $a$ 的負平方根，$a$ 是多少？')
    assert R(3, 2) in eqvals(r'$\pm\sqrt{\dfrac{9}{4}}=\pm\dfrac{3}{2}$')
    # 第 2 次複審回歸案例：十進位縮放（7.3²＝53.29 ↔ √5329）、夾擠寫出的非平方數、「兩個平方根」
    assert linked(keys(r'已知 $(7.2)^2=51.84$、$(7.3)^2=53.29$，$\sqrt{52}$ 介於哪兩個連續一位小數之間？'), keys(r'用計算機求 $\sqrt{5329}$ 的值，並驗算。'))
    assert linked(keys(r'$(4.8)^2=23.04$'), keys(r'利用質因數分解，求 $\sqrt{2304}$ 的值。'))
    assert linked(keys(r'$(5.6)^2=31.36$'), keys(r'利用質因數分解，求 $\sqrt{3136}$ 的值。'))
    assert linked(keys(r'$(7.2)^2=51.84$'), keys('若 $-72$ 是 $a$ 的負平方根，求 $a$。'))
    assert ('rsF', 144) in keys(r'$(1.2)^2=1.44$') and ('rs', 16) not in keys(r'$\sqrt{0.16}$')
    # 兩邊都只是問（沒有寫出等式）：√5329 和 53.29 的平方根不算互給答案
    assert not linked(keys(r'求 $\sqrt{5329}$'), keys('求 $53.29$ 的平方根'))
    assert ('r', 40) in keys(r'$6^2=36<40<49=7^2$') and ('r', 52) in keys(r'$51.84<52<53.29$')
    assert ('r', 1444) in keys('$1444$ 的兩個平方根，大的減去小的，差是多少？')
    # 第 3 次複審回歸案例：d-recall 的 1.5×1.5＝2.25 要和「2.25 的平方根」對上
    assert ('r', R(9, 4)) in keys(r'(1) $1.5\times1.5=2.25$')


_selftest()
