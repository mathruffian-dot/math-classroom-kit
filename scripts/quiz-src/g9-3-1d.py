r"""3-1(4) 代數證明（奇數與偶數）：課後形成性評量題庫（10 個題位 × 3 題換數字或換情境，四選一）。

用法：python -B -X utf8 scripts/quiz-src/g9-3-1d.py
範圍：這一堂的舉例與證明的不同、偶數 2k 與奇數 2k＋1、2k－1（k 是整數）的表示、判斷式子的奇偶（隨堂 p.142）、
偶數＋奇數＝奇數的證明與「不能用同一個字母」（動動腦）、例 6 奇數的平方是奇數、隨堂偶數的平方是偶數、
奇偶的加法與乘法（重點整理 p.145）、反例；先備：八上乘法公式、分配律、提公因數。
不用平方差公式證倍數與大小（3-1(5)）。代數題不附圖。
核算：式子的奇偶用 SymPy 把整數 −30～30（兩個字母時 −12～12）代入窮舉；「哪一種寫法表示所有奇數」再核對涵蓋 −20～20 每一個奇數；
「化成 2(□)＋1」的選項用 SymPy 展開比較；每一題正確的敘述剛好一個。
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sympy import expand, symbols  # noqa: E402

from quizlib import export, slot, statement  # noqa: E402

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location('g931lib', HERE / 'g9-3-1-lib.py')
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
a, k, m, n = symbols('a k m n', integer=True)


# ───────── 1. 判斷式子的奇偶 ─────────
def parity_q(expr, tex, form):
    got = L.parity_of(expr, a)
    opts = [('一定是奇數', got == 'odd'), ('一定是偶數', got == 'even'), ('可能是奇數，也可能是偶數', got == 'both'), ('一定是 0', False)]
    opts.sort(key=lambda o: not o[1])
    return statement(rf'已知 $a$ 是整數，${tex}$ 所代表的數是？', opts, f'{form}，所以{"是" + L.PAR[got] if got != "both" else "都有可能"}。課本 p.142 隨堂：a＋1、a＋2 都有可能；2a＋2、2(2a－1) 是偶數；2a＋1 是奇數。')


# ───────── 2. 用代數式表示所有的奇數／偶數 ─────────
def rep_q(target, cands, tex, note):
    opts = [(rf'${t}$（$k$ 是整數）', L.covers(e, target, k) and L.parity_of(e, k) == target) for e, t in cands]
    word = L.PAR[target]
    return statement(rf'$k$ 代入所有的整數，下列哪一個代數式的值「恰好是全部的{word}」（每一個{word}都會出現，也不會出現{word}以外的數）？', opts,
                     rf'${tex}$ 才符合：寫成 $2\times$整數{"＋1" if target == "odd" else ""} 的形式，而且 $k$ 走遍整數時每一個{word}都取得到。{note}')


# ───────── 3. 奇偶的加法與乘法 ─────────
OPS = {
    '奇數＋偶數': ((2 * m + 1) + 2 * n), '偶數＋偶數': (2 * m + 2 * n), '奇數＋奇數': ((2 * m + 1) + (2 * n + 1)),
    '奇數×奇數': ((2 * m + 1) * (2 * n + 1)), '偶數×偶數': (2 * m * 2 * n), '奇數×偶數': ((2 * m + 1) * 2 * n),
}


def op_q(items):
    """items：[(運算, 說成奇或偶)]，正確的剛好一個。"""
    opts = [(f'{op}一定是{L.PAR[say]}', L.parity_of2(OPS[op], m, n) == say) for op, say in items]
    return statement('下列哪一個敘述正確？', opts,
                     '用代數式算：奇＋偶＝2(m＋n)＋1 是奇數；偶＋偶＝2(m＋n)；奇＋奇＝2(m＋n＋1)；奇×奇＝2(2mn＋m＋n)＋1 是奇數；偶×偶、奇×偶都是 2 的倍數。')


# ───────── 4. 證明時的假設（動動腦） ─────────
def assume_q(kind):
    if kind == 'oo':
        claim = '任意兩個奇數的和是偶數'
        opts = [('$a=2m+1$、$b=2n+1$（$m$、$n$ 是整數）', True), ('$a=2m+1$、$b=2m+1$（$m$ 是整數）', False), ('$a=2m+1$、$b=2m+3$（$m$ 是整數）', False), ('$a=1$、$b=3$', False)]
        exp = '兩個奇數彼此沒有關係，要用不同的字母。用同一個 m 等於 a＝b；用 2m＋1、2m＋3 只說明相鄰的兩個奇數；a＝1、b＝3 只是舉例。'
    elif kind == 'od':
        # 2026-11-26 複審：不用「偶數＋奇數」（會給出 q3 的答案），也不用和 q7、q10 題幹相同的寫法
        claim = '任意兩個奇數的差是偶數'
        opts = [('$a=2m+1$、$b=2n+1$（$m$、$n$ 是整數）', True), ('$a=2m+1$、$b=2m-1$（$m$ 是整數）', False), ('$a=2m+1$、$b=2m+1$（$m$ 是整數）', False), ('$a=7$、$b=3$', False)]
        exp = '兩個奇數彼此沒有關係，要用不同的字母：a－b＝(2m＋1)－(2n＋1)＝2(m－n)，m－n 是整數，所以是偶數。2m＋1、2m－1 只說到相差 2 的兩個奇數。'
    else:
        claim = '任意兩個偶數的積是 4 的倍數'
        opts = [('$a=2m$、$b=2n$（$m$、$n$ 是整數）', True), ('$a=2m$、$b=2m$（$m$ 是整數）', False), ('$a=2m$、$b=2m+2$（$m$ 是整數）', False), ('$a=4$、$b=6$', False)]
        exp = '兩個任意的偶數用不同的字母：a＝2m、b＝2n，ab＝4mn，mn 是整數，所以是 4 的倍數。同一個字母只證到 a＝b 的情形；2m＋2 只說到相鄰的偶數。'
    return statement(f'要證明「{claim}」，第一步的假設哪一個正確？', opts, exp)


# ───────── 5. 例 6：化成 2(□)＋1 ─────────
def odd_square_q(c, shift_tex, base):
    """(2k＋c)² 化成 2(□)＋1（c 為奇數）。"""
    e = (2 * k + c) ** 2
    right = expand((e - 1) / 2)
    cands = [right, expand(right + 1), expand(2 * right), expand(right + 2 * k)]
    opts = [(rf'$2({L.sympify(cc)})+1$'.replace('**', '^').replace('*', ''), L.same(e, 2 * cc + 1)) for cc in cands]
    return statement(rf'把 $({base})^2$ 展開，寫成 $2(\square)+1$ 的形式，正確的是？', opts,
                     rf'$({base})^2$ 展開後減 $1$ 再除以 $2$，就是括號裡的式子：$({base})^2=2({str(right).replace("**", "^").replace("*", "")})+1$。括號裡是整數，所以是奇數（例 6）。')


def even_power_q(expr, base, inner):
    e = expand(expr)
    cands = [expand(e / 2), expand(e), expand(e / 4), expand(e / 2 + 1)]
    opts = [(rf'$2({str(cc).replace("**", "^").replace("*", "")})$', L.same(e, 2 * cc)) for cc in cands]
    return statement(rf'$k$ 是整數，把 ${base}$ 寫成 $2(\square)$ 的形式，正確的是？', opts,
                     rf'${base}={str(e).replace("**", "^").replace("*", "")}=2({inner})$，括號裡是整數，所以是偶數（隨堂：偶數的平方是偶數）。')


# ───────── 7. 奇×奇等：化成 2(□)＋1 或 2(□) ─────────
def product_q(expr, tex, odd):
    e = expand(expr)
    core = expand((e - 1) / 2) if odd else expand(e / 2)
    # 第 3 次複審：干擾選項要同時有奇數形與偶數形（全部都是 2(…)＋1 會直接透露「奇×奇是奇數」，給出 q3 的答案）
    def fm(c, plus1):
        body = str(c).replace("**", "^").replace("*", "")
        return rf'$2({body})+1$' if plus1 else rf'$2({body})$'
    cand = [(core, odd), (expand(core + 1), odd), (core, not odd), (expand(2 * core), not odd)]
    opts = [(fm(c, o), L.same(e, 2 * c + (1 if o else 0))) for c, o in cand]
    assert sum(ok for _, ok in opts) == 1 and len({t for t, _ in opts}) == 4
    fmt = lambda c: fm(c, odd)  # noqa: E731
    return statement(rf'$m$、$n$ 是整數，${tex}$ 展開後可以寫成？', opts,
                     rf'${tex}={str(e).replace("**", "^").replace("*", "")}$，提出 $2$：{fmt(core)}，括號裡是整數，所以是{"奇數" if odd else "偶數"}（課本 p.147 自我評量第 4 題是奇×奇）。')


# ───────── 8. 反例 ─────────
def counter_q(claim, test, pairs, show):
    """test(x, y) 為真表示「說法不成立」（是反例）。"""
    opts = [(show(p), test(*p)) for p in pairs]
    return statement(f'下列哪一組數是「{claim}」這個說法的反例？', opts,
                     f'反例要符合說法的條件，結論卻不成立。{show(pairs[0])} 符合條件，結論卻不對；只要有一個反例，就說明這個說法不一定成立。')


# ───────── 9. 連續整數的奇偶 ─────────
def consec_q(expr, tex, reason):
    got = L.parity_of(expr, n)
    opts = [('一定是奇數', got == 'odd'), ('一定是偶數', got == 'even'), ('可能是奇數，也可能是偶數', got == 'both'), ('一定是 3 的倍數', all(int(expr.subs(n, v)) % 3 == 0 for v in L.RANGE))]
    opts.sort(key=lambda o: not o[1])
    return statement(rf'$n$ 是整數，${tex}$ 一定是？', opts, reason)


# ───────── 10. 找出證明的錯誤 ─────────
def err_q(kind):
    if kind == 'sum3':
        # 第 8 次複審：d-error 已公布「同一個 k」的原稿與訂正，檢核改成課堂沒有的錯誤類型
        stem = ('小華證明「三個連續整數的和是 3 的倍數」：' + '\n' + r'① 設三個數是 $n$、$n+1$、$n+2$（$n$ 是整數）' + '\n' + r'② 和 $=3n+2$' + '\n' + r'③ 所以和是 $3$ 的倍數' + '\n' + '哪一步有問題？')
        opts = [(r'第②步：$n+(n+1)+(n+2)=3n+3$，不是 $3n+2$', True), ('第①步：連續整數不能設成 n、n＋1、n＋2', False), ('第③步：應該是偶數', False), ('三步都沒有問題', False)]
        exp = r'和 $=3n+3=3(n+1)$，$n+1$ 是整數，所以是 $3$ 的倍數；$3n+2$ 除以 $3$ 餘 $2$，反而不是 $3$ 的倍數。'
        assert L.same(n + (n + 1) + (n + 2), 3 * (n + 1)) and not L.same(n + (n + 1) + (n + 2), 3 * n + 2)
    elif kind == 'same':
        stem = ('小華證明「兩個奇數的和是偶數」：' + '\n' + r'① 設 $a=2k+1$、$b=2k+1$（$k$ 是整數）' + '\n' + r'② $a+b=4k+2=2(2k+1)$' + '\n' + r'③ $2k+1$ 是整數，所以 $a+b$ 是偶數' + '\n' + '哪一步有問題？')
        opts = [('第①步：用同一個 k，只證到 a＝b 的情形', True), ('第②步：4k＋2 不能提出 2', False), ('第③步：2k＋1 不是整數', False), ('三步都沒有問題', False)]
        exp = '同一個 k 表示兩數相等。正確：a＝2m＋1、b＝2n＋1，a＋b＝2(m＋n＋1)。'
        assert L.same((2 * k + 1) * 2, 4 * k + 2)
    elif kind == 'example':
        stem = ('小美證明「奇數的平方是奇數」：' + '\n' + r'① $1^2=1$，$3^2=9$，$5^2=25$' + '\n' + r'② $7^2=49$，$9^2=81$' + '\n' + '③ 都是奇數，所以奇數的平方一定是奇數' + '\n' + '這樣的證明有什麼問題？')
        opts = [('只是舉例，沒有說明所有的奇數都成立', True), ('①算錯了', False), ('要舉 10 個例子才夠', False), ('沒有問題', False)]
        exp = '課本 p.140 的漫畫：舉例不是證明。要設 a＝2k＋1（k 是整數），a²＝2(2k²＋2k)＋1。'
        assert all(v * v % 2 == 1 for v in (1, 3, 5, 7, 9))
    else:
        # 2026-11-26 複審：原本是「偶數＋奇數」，題幹的假設正是 q4 的答案；改成「奇數減偶數」
        stem = ('小安證明「奇數減偶數是奇數」：' + '\n' + r'① 設 $a=2m+1$、$b=2n$（$m$、$n$ 是整數）' + '\n' + r'② $a-b=2m+1-2n=2(m-n)+1$' + '\n' + r'③ 所以 $a-b$ 是偶數' + '\n' + '哪一步有問題？')
        opts = [('第③步：2(m－n)＋1 是奇數，結論寫錯', True), ('第①步：b 應該設成 2n＋1', False), ('第②步：不能提出 2', False), ('三步都沒有問題', False)]
        exp = '2(m－n) 是偶數，再加 1 是奇數；結論應該是「a－b 是奇數」。'
        assert L.parity_of2(2 * m + 1 - 2 * n, m, n) == 'odd'
    return statement(stem, opts, exp)


SLOTS = [
    slot(1, '判斷式子的奇偶', [parity_q(2 * a + 5, '2a+5', '2a＋5＝2(a＋2)＋1，是 2×整數＋1'), parity_q(4 * a - 2, '4a-2', '4a－2＝2(2a－1)，是 2×整數'), parity_q(3 * a + 1, '3a+1', 'a＝1 時 3a＋1＝4，a＝2 時是 7，一個偶一個奇')]),
    slot(2, '用代數式表示奇數、偶數', [
        rep_q('odd', [(2 * k - 3, '2k-3'), (4 * k + 1, '4k+1'), (k + 3, 'k+3'), (2 * k + 4, '2k+4')], '2k-3', r'$2k-3=2(k-2)+1$。$4k+1$ 都是奇數卻取不到 $3$、$7$；$k+3$ 有時是偶數；$2k+4$ 都是偶數。'),
        rep_q('even', [(2 * k + 6, '2k+6'), (4 * k, '4k'), (k + 6, 'k+6'), (2 * k + 3, '2k+3')], '2k+6', r'$2k+6=2(k+3)$。$4k$ 都是偶數卻取不到 $2$、$6$；$k+6$ 有時是奇數；$2k+3$ 都是奇數。'),
        rep_q('odd', [(2 * k + 5, '2k+5'), (4 * k - 1, '4k-1'), (3 * k + 1, '3k+1'), (k * k, 'k^2')], '2k+5', r'$2k+5=2(k+2)+1$。$4k-1$ 都是奇數卻取不到 $1$、$5$；$3k+1$、$k^2$ 有時是偶數。'),
    ]),
    slot(3, '奇偶的加法與乘法', [
        op_q([('奇數＋偶數', 'odd'), ('奇數＋奇數', 'odd'), ('奇數×偶數', 'odd'), ('奇數×奇數', 'even')]),
        op_q([('偶數＋偶數', 'even'), ('奇數＋偶數', 'even'), ('奇數×奇數', 'even'), ('偶數×偶數', 'odd')]),
        op_q([('奇數×奇數', 'odd'), ('奇數＋奇數', 'odd'), ('偶數×偶數', 'odd'), ('奇數×偶數', 'odd')]),
    ]),
    slot(4, '證明的第一步假設', [assume_q('oo'), assume_q('od'), assume_q('ee')]),
    slot(5, '例 6：奇數的平方化成 2(□)＋1', [odd_square_q(7, '', '2k+7'), odd_square_q(-1, '', '2k-1'), odd_square_q(3, '', '2k+3')]),
    slot(6, '隨堂：偶數的平方、立方化成 2(□)', [even_power_q((2 * k + 4) ** 2, '(2k+4)^2', '2k^2+8k+8'), even_power_q((2 * k) ** 4, '(2k)^4', '8k^4'), even_power_q((2 * k + 2) ** 2, '(2k+2)^2', '2k^2+4k+2')]),
    slot(7, '奇數、偶數相乘的證明', [product_q((2 * m + 3) * (2 * n + 5), '(2m+3)(2n+5)', True), product_q((2 * m + 1) * 2 * n, '(2m+1)\\times2n', False), product_q((2 * m + 1) * (2 * n + 3), '(2m+1)(2n+3)', True)]),
    slot(8, '用反例說明說法不一定成立', [
        counter_q('兩個奇數的和是奇數', lambda x, y: x % 2 == 1 and y % 2 == 1 and (x + y) % 2 == 0, [(3, 5), (2, 3), (4, 6), (3, 4)], lambda p: f'${p[0]}$ 和 ${p[1]}$'),
        counter_q('若 a 是整數，則 a＋1 是奇數', lambda x, _: (x + 1) % 2 == 0, [(3, 0), (2, 0), (4, 0), (0, 0)], lambda p: f'$a={p[0]}$'),
        counter_q('若 a 是整數，則 a＋2 是偶數', lambda x, _: (x + 2) % 2 == 1, [(5, 0), (6, 0), (-2, 0), (0, 0)], lambda p: f'$a={p[0]}$'),
    ]),
    slot(9, '連續整數的奇偶', [
        consec_q(n + (n + 1), 'n+(n+1)', 'n＋(n＋1)＝2n＋1，是奇數：連續兩個整數的和一定是奇數。'),
        consec_q(n * (n + 1), 'n(n+1)', 'n 和 n＋1 一定一個奇數、一個偶數；乘上偶數就是偶數，所以 n(n＋1) 一定是偶數。'),
        consec_q(n ** 2 + n + 1, 'n^2+n+1', 'n²＋n＋1＝n(n＋1)＋1：n(n＋1) 是偶數，再加 1 是奇數。'),
    ]),
    slot(10, '找出代數證明的錯誤', [err_q('sum3'), err_q('example'), err_q('concl')]),
]

if __name__ == '__main__':
    export('g9-3-1d', '3-1 證明與推理（4）代數證明：奇數與偶數 課後檢核', '依課本 3-1 p.140–143（漫畫、奇偶數的表示、隨堂、偶數＋奇數、動動腦、例 6 與隨堂）、p.145 重點整理自編題；答案已用 SymPy 核算', SLOTS)
