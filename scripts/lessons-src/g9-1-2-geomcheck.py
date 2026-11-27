r"""1-2 幾何數據自查（geomcheck）：每一題的幾何條件都要能同時成立，附圖用同一組座標畫。

用法：python -B -X utf8 scripts/lessons-src/g9-1-2-geomcheck.py（先跑 node scripts/lessons-src/g9-1-2.mjs）
1. 課堂 IRS 與示範的附圖（g9-1-2-figs.json，由 g9-1-2.mjs 依題目數據建座標並放進版面）：
   用第一個長度條件算出縮放倍率 k，其餘長度都要等於 k×題目的數、面積等於 k²×題目的數；平行、共線（點在線段上）、
   中點、角度、比都要成立。座標取到小數 2 位，長度相對誤差 1.5% 以內。
2. 課後檢核、魔王戰、回家作業（scripts/quiz-src/g9-1-2-lib.py 的出題函式）：
   讓四個課後檢核產生器、魔王戰、作業產生器共用同一份 lib，記錄每一次呼叫出題函式時量回去核對（close()）的次數；
   有數據的題目至少要核對一次（概念題只畫一般位置的圖，另列）。出題函式裡的 tri_sides 會先檢查三角形存在、
   AC 比高短時 b_angle 會擋下，所以「數據不可能成立」的題目產生不出來。
3. 不同數據的題目不可共用同一張附圖（概念題除外）。
"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QSRC = ROOT / 'scripts/quiz-src'
sys.path.insert(0, str(QSRC))
problems = []
ok = 0

# ───────── 1. 課堂附圖 ─────────
figs = json.loads((ROOT / 'scripts/lessons-src/g9-1-2-figs.json').read_text(encoding='utf8'))


def d(P, a, b):
    return math.dist(P[a], P[b])


def area(P, names):
    (x1, y1), (x2, y2), (x3, y3) = (P[n] for n in names)
    return abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2


def angle(P, v, a, b):
    u = (P[a][0] - P[v][0], P[a][1] - P[v][1])
    w = (P[b][0] - P[v][0], P[b][1] - P[v][1])
    return math.degrees(math.acos((u[0] * w[0] + u[1] * w[1]) / (math.hypot(*u) * math.hypot(*w))))


for f in figs:
    P, conds = f['pts'], f['conds']
    lens = [c for c in conds if c[0] == 'len']
    k = d(P, lens[0][1], lens[0][2]) / lens[0][3] if lens else None
    for c in conds:
        kind = c[0]
        good = True
        if kind == 'len':
            good = abs(d(P, c[1], c[2]) / (k * c[3]) - 1) < 0.015
        elif kind == 'area':
            good = abs(area(P, c[1]) / (k * k * c[2]) - 1) < 0.02
        elif kind == 'par':
            a, b, cc, dd = (P[n] for n in c[1:])
            u, v = (b[0] - a[0], b[1] - a[1]), (dd[0] - cc[0], dd[1] - cc[1])
            good = abs(u[0] * v[1] - u[1] * v[0]) / (math.hypot(*u) * math.hypot(*v)) < 0.01
        elif kind == 'on':
            good = abs(d(P, c[2], c[1]) + d(P, c[1], c[3]) - d(P, c[2], c[3])) < 0.02
        elif kind == 'mid':
            good = abs(d(P, c[1], c[2]) - d(P, c[1], c[3])) < 0.02 and abs(d(P, c[2], c[1]) + d(P, c[1], c[3]) - d(P, c[2], c[3])) < 0.02
        elif kind == 'ang':
            good = abs(angle(P, c[1], c[2], c[3]) - c[4]) < 0.6
        elif kind == 'ratio':
            good = abs(d(P, c[1], c[2]) / d(P, c[3], c[4]) / c[5] - 1) < 0.015
        if good:
            ok += 1
        else:
            problems.append(f'課堂附圖 {f["id"]} 的條件 {c} 不成立')

# ───────── 2. 課後檢核、魔王戰、作業：共用一份 lib，記錄每一題的座標核對次數 ─────────
_spec = importlib.util.spec_from_file_location('g912lib_geo', QSRC / 'g9-1-2-lib.py')
LIB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LIB)
CONCEPT = {'a_which', 'a_equal', 'c_fact', 'b_trap', 'trap_area'}  # 沒有數據的概念題：畫一般位置的圖
records = []


def wrap(name, fn):
    def inner(*a, **kw):
        before = len(LIB.GEO)
        item = fn(*a, **kw)
        records.append((name, a, len(LIB.GEO) - before, item.get('figure')))
        return item
    return inner


for name in dir(LIB):
    if name[:2] in ('a_', 'b_', 'c_', 'd_') and callable(getattr(LIB, name)):
        setattr(LIB, name, wrap(name, getattr(LIB, name)))

real_spec = importlib.util.spec_from_file_location


class _Same:
    def __init__(self):
        self.origin = str(QSRC / 'g9-1-2-lib.py')
        self.loader = self

    def exec_module(self, m):
        pass


def spec_hook(name, path, *a, **kw):
    if str(path).endswith('g9-1-2-lib.py'):
        return _Same()
    return real_spec(name, path, *a, **kw)


real_mfs = importlib.util.module_from_spec
importlib.util.spec_from_file_location = spec_hook
importlib.util.module_from_spec = lambda spec: LIB if isinstance(spec, _Same) else real_mfs(spec)
for f in ['quiz-src/g9-1-2a.py', 'quiz-src/g9-1-2b.py', 'quiz-src/g9-1-2c.py', 'quiz-src/g9-1-2d.py', 'quiz-src/g9-1-2-raid.py', 'homework-src/g9-1-2.py']:
    sp = real_spec(f.replace('/', '_').replace('-', '_').removesuffix('.py'), ROOT / 'scripts' / f)
    m = real_mfs(sp)
    sp.loader.exec_module(m)
    if f.endswith('raid.py'):
        m.new_attack(), m.new_shield(), m.new_ultimate()
importlib.util.spec_from_file_location = real_spec
importlib.util.module_from_spec = real_mfs

by_fig = {}
for name, args, n, svg in records:
    if not svg:
        problems.append(f'{name}{args}：沒有附圖')
        continue
    if name in CONCEPT:
        continue
    if n < 1:
        problems.append(f'{name}{args}：附圖沒有量回去核對題目數據')
    else:
        ok += 1
    by_fig.setdefault(svg, set()).add((name, tuple(a for a in args if not isinstance(a, str))))  # 同一組數據問不同的量（例如自我評量 5(1)(2)）可以共用
for svg, users in by_fig.items():
    if len(users) > 1:
        problems.append(f'不同數據共用同一張附圖：{sorted(users)[:3]}')
# 4. 作業每一題都要附圖（說明題附只畫已知條件的圖；Codex 首輪：說明題沒有圖、也沒交代點的位置）
for lid in ('g9-1-2a', 'g9-1-2b', 'g9-1-2c', 'g9-1-2d'):
    hwj = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    for s_ in hwj['slots']:
        for i, v in enumerate(s_['variants']):
            if v.get('figure'):
                ok += 1
            else:
                problems.append(f'作業 {lid} {s_["id"]}#{i + 1} 沒有附圖：{v["stem"][:40]}')
            # 題幹提到 D、E 卻沒交代在哪一邊上：要寫「D、E 分別在 …」或「中點」或用「如圖」配附圖
            if re.search(r'\$D\$', v['stem']) and not re.search(r'如圖|分別在|分別是|中點|在 \$\\overline', v['stem']):
                problems.append(f'作業 {lid} {s_["id"]}#{i + 1} 沒有交代點的位置：{v["stem"][:40]}')
# 5. 附圖文字互相遮住（Codex 首輪：下底長 14 和中點 M 的點名印在同一處）：任兩個文字標籤的錨點距離太近就列出
TXT = re.compile(r'<text [^>]*?x="([\d.-]+)" y="([\d.-]+)"[^>]*>([^<]*)</text>')
svgs = {}
for f_ in sorted((ROOT / 'content').glob('*/g9-1-2*.json')):
    def _walk(o, where):
        if isinstance(o, dict):
            if isinstance(o.get('figure'), str):
                svgs.setdefault(o['figure'], where + ' ' + o.get('stem', '')[:30])
            for k, v in o.items():
                _walk(v, where)
        elif isinstance(o, list):
            for v in o:
                _walk(v, where)
    _walk(json.loads(f_.read_text(encoding='utf8')), f_.name)
overlap = 0
for svg, where in svgs.items():
    ts = [(float(x), float(y), t) for x, y, t in TXT.findall(svg) if t.strip()]
    for i in range(len(ts)):
        for j in range(i + 1, len(ts)):
            (x1, y1, t1), (x2, y2, t2) = ts[i], ts[j]
            w = 4.5 * (len(t1) + len(t2))  # 兩個標籤大約的半寬和
            if abs(x1 - x2) < max(10, w) and abs(y1 - y2) < 11:
                overlap += 1
                problems.append(f'附圖文字重疊：{where}「{t1}」與「{t2}」（{x1:.0f},{y1:.0f}）／（{x2:.0f},{y2:.0f}）')
ok += len(svgs)


# 6. 只畫條件的附圖要符合題設的比（Codex 複審：b q7#4 題設 AD：AB＝AE：EC，圖上的 E 卻放在 AE：AC≈0.775）
#    從成品 SVG 量：三角形 polygon 的三個頂點依序是 A、B、C，第一條 line 是 DE（端點在 AB 上的是 D）。
#    題幹「若 …」後面的比例鏈（\overline{X}：\overline{Y}=…=p：q）每一段都要等於量出來的比。
POLY = re.compile(r'<polygon points="([^"]+)"')
LINE = re.compile(r'<line x1="([\d.-]+)" y1="([\d.-]+)" x2="([\d.-]+)" y2="([\d.-]+)"')
CHAIN = re.compile(r'若 \$([^$]+)\$')
RSEG = re.compile(r'^\\overline\{([A-Z]{2})\}：\\overline\{([A-Z]{2})\}$')
RNUM = re.compile(r'^(\d+)：(\d+)$')


def cond_fig_issue(stem, svg):
    m = CHAIN.search(stem)
    pm = POLY.search(svg or '')
    lm = LINE.search(svg or '')
    if not (m and pm and lm):
        return None
    pts = [tuple(map(float, q.split(','))) for q in pm.group(1).split()]
    if len(pts) != 3:
        return None
    P = dict(zip('ABC', pts))
    p1, p2 = (float(lm.group(1)), float(lm.group(2))), (float(lm.group(3)), float(lm.group(4)))

    def off(q, u, v):  # q 到直線 uv 的距離
        return abs((v[0] - u[0]) * (u[1] - q[1]) - (u[0] - q[0]) * (v[1] - u[1])) / math.dist(u, v)
    D, E = (p1, p2) if off(p1, P['A'], P['B']) < off(p2, P['A'], P['B']) else (p2, p1)
    if off(D, P['A'], P['B']) > 1 or off(E, P['A'], P['C']) > 1:
        return None
    P.update(D=D, E=E)
    vals = []
    for part in m.group(1).split('='):
        s = RSEG.match(part.strip())
        n = RNUM.match(part.strip())
        if s:
            (a1, a2), (b1, b2) = s.group(1), s.group(2)
            if not all(k in P for k in s.group(1) + s.group(2)):
                return None
            vals.append(math.dist(P[a1], P[a2]) / math.dist(P[b1], P[b2]))
        elif n:
            vals.append(int(n.group(1)) / int(n.group(2)))
        else:
            return None
    if len(vals) < 2:
        return None
    if max(vals) / min(vals) - 1 > 0.02:
        return f'量得 {[round(v, 3) for v in vals]}，題設要相等'
    return ''


_old = ('<svg><polygon points="172.8,44.0 125.2,216.0 314.8,216.0"/><line x1="143.3" y1="150.6" x2="282.8" y2="177.3"/></svg>')
assert cond_fig_issue(r'若 $\overline{AD}：\overline{AB}=\overline{AE}：\overline{EC}$，$\overline{DE}$ 會平行 $\overline{BC}$ 嗎？', _old), '回歸失敗：複審抓到的 b q7#4 舊圖沒抓到'
cond_checked = 0
for lid in ('g9-1-2a', 'g9-1-2b', 'g9-1-2c', 'g9-1-2d'):
    hwj = json.loads((ROOT / 'content/homework' / f'{lid}.json').read_text(encoding='utf8'))
    for s_ in hwj['slots']:
        for i, v in enumerate(s_['variants']):
            r_ = cond_fig_issue(v['stem'], v.get('figure'))
            if r_ is None:
                continue
            cond_checked += 1
            if r_:
                problems.append(f'作業 {lid} {s_["id"]}#{i + 1} 附圖不符合題設：{r_}')
            else:
                ok += 1
if cond_checked < 4:
    problems.append(f'只畫條件的附圖只量到 {cond_checked} 題（b q7 至少 4 題），量測規則可能失效')
concept = sum(1 for r in records if r[0] in CONCEPT)
print('\n'.join(problems) if problems else f'✓ geomcheck：課堂附圖 {len(figs)} 張、題庫出題呼叫 {len(records)} 次（概念題 {concept} 次）；{ok} 項核對全部通過，不同數據沒有共用附圖')
raise SystemExit(1 if problems else 0)
