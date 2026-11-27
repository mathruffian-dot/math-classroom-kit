r"""2-1 近重複／互給答案檢查（只讀檔）。

用法：python -X utf8 scripts/quiz-src/g8-2-1-dupcheck.py（先跑課程、課後檢核、魔王戰、作業產生器與 npm run lessons）

「關鍵」由 g8-2-1-tex.py 的 keys() 抽出：('r', 根號內的數)、('p', 平方的底數)、('lin', |根|, 一次式)。
同一個關鍵＝同一個開根號／平方／反求未知數的對象（√(9²) 和 √81 是同一個關鍵 r81；面積 81 的正方形邊長也是 r81）。
規則：
1. 同一堂：課堂頁面問過（IRS 題目、操作題、半完成範例、錯誤分析題目）的關鍵，不可出現在同一堂的課後檢核題幹。
2. 同一堂：課後檢核不同題位不共用關鍵（派題時一題位抽一題，同卷可能同時出現）。
3. 跨堂：課後檢核任兩題的「關鍵集合」不可完全相同（換皮重出）。
4. 魔王戰新增題（含分析題）：關鍵不可和任何一堂的課堂頁面、課後檢核題相同。
5b. 回家作業同一題位的變式不共用關鍵（弱項題型一卷最多抽 3 題）。
7. 敘述型單選的正確選項不能逐字出現在公開頁面，也不能重複當另一題的正解（Codex 首輪 #6）。
抽卷程式失敗或沒有印出結果，一律算檢查失敗（Codex 首輪 #14）。
8. 不能用到八上 2-1 解說影片示範過的數（讀影片 README「影片用到的自編數字」清單）。
5. 回家作業：用平台 pickItems 實際抽卷（每堂與整節各 N 張，scripts/lessons-src/g8-2-1-hwsample.mjs），同一張卷任兩題不共用關鍵。
ALLOW：刻意的配對（寫明理由）。
"""
import functools
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_s = importlib.util.spec_from_file_location('g821tex', HERE / 'g8-2-1-tex.py')
X = importlib.util.module_from_spec(_s)
_s.loader.exec_module(X)
LESSONS = [f'g8-2-1{c}' for c in 'abcdef']
# 很常見、不構成互給答案的關鍵（例如 2 的平方、根號 2 的近似值示範）
TRIVIAL = {('p', 2), ('p', 3), ('p', 4), ('p', 5), ('r', 4), ('r', 9), ('p', 1), ('r', 1)}
# 規則 9、10 用：10 以內整數的平方（16、25、…、100）是九九乘法就知道的事實，公布了也不算給答案
SMALL = {('r', n * n) for n in range(4, 11)}
ALLOW = {
    # 規則 1：預測頁問 √(9²)，例 2(1) 就是 √(9²)（預測不設正解，下一頁講解）
}


@functools.lru_cache(maxsize=None)
def _ks(text):
    return frozenset(k for k in X.keys(text) if k not in TRIVIAL and not (k[0] == 'p' and getattr(k[1], 'is_Integer', False)))


def ks(text, rs=False):
    # 整數的平方（7² 這種出現在「夾在兩個整數之間」的說明裡）太常見，不當關鍵；非整數的平方（(√7)²、(1.2)²、(3/4)²）才算
    return set(_ks(text)) if rs else {k for k in _ks(text) if k[0] not in ('rs', 'rsF')}


def show(k):
    return f'{k[0]}:{k[1]}' + (f':{k[2]}' if len(k) > 2 else '')

VIDEO_README = ROOT.parents[1] / '八年級/影片/平方根的意義_動畫簡報_v1/README.md'


def video_avoid():
    """八上 2-1 解說影片（已渲染）用到的自編數字：讀影片 README「影片用到的自編數字」清單，轉成關鍵。
    影片改動成本高，由課程端避開（主 session 2026-11-26 要求）。讀不到 README 時回傳 None（算檢查失敗）。"""
    if not VIDEO_README.exists():
        return None
    out = {}
    on = False
    for line in VIDEO_README.read_text(encoding='utf8').splitlines():
        if line.startswith('## '):
            on = '影片用到的自編數字' in line
            continue
        m = re.match(r'- (L\d)：(.+)$', line) if on else None
        if not m:
            continue
        for item in m.group(2).split('、'):
            item = item.strip()
            # 中文以外連續的數學寫法包成 $…$（「-9 是 4x+1 的負平方根」→「$-9$ 是 $4x+1$ 的負平方根」）
            t = re.sub(r'([^\s一-鿿]+)', lambda mm: f'${mm.group(1)}$', item) if re.search(r'[一-鿿]', item) else f'${item}$'
            for k in ks(t):
                out.setdefault(k, f'{m.group(1)} {item}')
    return out


def slider_states():
    """整個滑桿範圍的學生可見文字（g8-2-1-sliderstates.mjs 用平台 template() 實跑）；失敗回傳 None。"""
    r = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-2-1-sliderstates.mjs')], capture_output=True, text=True, encoding='utf8', cwd=ROOT)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)


def answer_vals(ans):
    """答案（LaTeX 或 Unicode）裡的數值答案：$a=3844$→3844、$\\pm80$→±80、$-\\sqrt{22}$、'1849'、'-√31'；比較式、是／不是 → []。"""
    ans = ans or ''
    ms = X.maths(ans)
    if not ms:
        try:
            return [X.num(ans)] if re.fullmatch(r'[-−]?[\d.√/()]+', ans.strip()) else []
        except Exception:
            return []
    out = []
    for m in ms:
        if re.search(r'<|>|\\lt|\\gt', m):
            continue
        last = re.split(r'=|\\fallingdotseq', m)[-1]
        v = X.value(last)
        if v is not None:
            out += list(v) if isinstance(v, tuple) else [v]
    return out


@functools.lru_cache(maxsize=None)
def _stem_info(stem):
    return X.keys(stem), tuple(X.num(t) for t in re.findall(r'\d+(?:\.\d+)?', stem))


def leaks(text, single, key, vals, ans, stem):
    """這段已公布的文字有沒有給出（關鍵 key、答案 vals）。single：滑桿的一個狀態，整個畫面算同一段。"""
    ans_vals_given = bool(vals)
    norm = lambda t: re.sub(r'\s|\$|\{|\}', '', t or '')  # noqa: E731
    # 同一題原封不動（第 3 次複審 #1）：題幹裡的式子全都出現在已公布的同一段，而且這一頁也公布了答案
    sig = [norm(m) for m in X.maths(stem) if len(norm(m)) >= 3]
    if sig and not single:
        whole = _norm(text)
        same_q = any(all(m_ in _norm(c) for m_ in sig) for c in _chunks(text))
        shown = (any(X.same(u, a) for a in vals for u in _values(text)) if vals
                 else all(norm(m) in whole for m in X.maths(ans)) and bool(X.maths(ans)))
        if same_q and shown:
            return True
    # 十進位縮放（第 3 次複審 #2）：已公布的內容寫出 (4.8)²＝23.04，題目問 √2304
    # 只算「公布的是小數的平方、問的是整數的根號」這個方向；反方向（公布 17²＝289、問 √2.89）是 c 堂教的方法本身：小數化成整數的平方
    srs = {X.scaled(k[1]) for k in ks(stem) if k[0] == 'r' and getattr(k[1], 'is_Integer', False)} - {None}
    if srs:
        for c in ([text] if single else _chunks(text)):
            if {k[1] for k in ks(c, rs=True) if k[0] == 'rsF'} & srs and any(
                    k[0] == 'r' and not getattr(k[1], 'is_Integer', False) and X.scaled(k[1]) in srs for k in ks(c)):
                return True
    # 題幹本身就寫著答案（√((−5.5)²)、√(37²) 的答案就是題幹裡的數）：公布的內容再寫出它也不算給答案
    sk, in_stem = _stem_info(stem)
    vals = [a for a in vals if not (getattr(a, 'is_rational', False) and (('p', abs(a)) in sk or any(X.same(abs(a), t) for t in in_stem)))] if vals else vals
    if ans_vals_given and not vals:
        return False
    for c in ([text] if single else _chunks(text)):
        ck = ks(c)
        if not key & ck:
            continue
        if vals:
            exact = all(getattr(v, 'is_rational', False) for v in vals)
            # 有理數答案看「＝答案」；根式、整數部分、介於哪兩數之間的答案，夾擠式或單獨寫出都算
            pool = _eqvals(c) if exact and not re.search('整數部分|介於|之間', stem) else _values(c)
            if any(X.same(u, a) for u in pool for a in vals):
                return True
            # 「256＝16²」這種寫成平方的事實：答案是底數、題目問的是那個平方數
            allk = _stem_info(c)[0]
            if any(('r', a * a) in key and ('p', abs(a)) in allk for a in vals if getattr(a, 'is_rational', False)):
                return True
        else:
            a = norm(ans)
            if len(a) >= 4 and a in norm(c):
                return True
            # 判斷是不是完全平方數、比較大小：題目的每個關鍵都在同一段，而且那段寫出了大小或平方關係
            if key <= ck and re.search(r'<|>|＜|＞|=|＝|完全平方數', c):
                return True
    return False


@functools.lru_cache(maxsize=None)
def _chunks(text):
    return tuple(LK.chunks(text))


@functools.lru_cache(maxsize=None)
def _norm(t):
    return re.sub(r'\s|\$|\{|\}', '', t or '')


@functools.lru_cache(maxsize=None)
def _eqvals(c):
    return tuple(X.eqvals(c))


@functools.lru_cache(maxsize=None)
def _values(c):
    return tuple(LK.values(c))


# 規則 9、10 刻意保留的配對：(題目, 來源頁 ID) → 理由
ALLOW9 = {
    # 兩邊都是課本原題（課堂必做，不能改數字）：e 堂例 4 與隨堂沿用 b 堂隨堂、例 2 的數，學生本來就要用前面學過的平方事實。
    ('g8-2-1e 課堂 e-judge#1', 'b-perfect-practice'): '課本 p.67 隨堂 1 判別 ±15 是不是 225 的平方根；b 堂課本隨堂 √225＝15 只給出正的那一半，判別題的重點是負的也算',
    ('g8-2-1e 課堂 e-ex4-practice#2', '*'): '課本 p.68 隨堂 (2) 144 的平方根：12²＝144 在 b 堂課本隨堂、各堂夾擠說明（11²＝121＜…＜144＝12²）都會出現，隨堂重點是加上 ±',
    ('g8-2-1e 課堂 e-ex4#2', 'b-perfect-practice'): '課本 p.68 例 4(2) 196 的平方根；b 堂課本隨堂 √196＝14 只給正的，例 4 的重點是加上 ±',
    ('g8-2-1e 課堂 e-ex4-faded#1', 'b-ex2-practice'): '課本 p.68 例 4(4) 2.25 的平方根；b 堂課本隨堂 √(9/4)＝3/2，例 4 的重點是小數化分數再加 ±',
    ('g8-2-1e 課堂 e-mix#1', 'b-neg'): '課本 p.68 隨堂 (4) 1.21 的正平方根；b 堂課本重點框截圖 √((−1.1)²)＝1.1（課本原文）',
    ('g8-2-1e 課堂 e-ex4#3', 'd-steps'): '課本 p.68 例 4(3) 3 1/16 的平方根；d 堂課本 p.65 十分逼近法示範 (1.75)²＝3.0625（課本原文），例 4 要化成假分數 49/16 再加 ±',
    ('g8-2-1e 課堂 e-mix#2', 'd-practice'): '課本 p.72 自評 6(3) 6.76 的負平方根；d 堂課本 p.66 隨堂 √7 的解答 (2.6)²＝6.76（課本隨堂的必要步驟）',
    ('g8-2-1e 課堂 e-mix#3', 'd-steps'): '課本 p.72 自評 6(4)；d 堂課本 p.65 十分逼近法示範 (1.8)²＝3.24（課本原文）',
    ('g8-2-1e 課堂 e-judge#1', '*'): '課本 p.67 隨堂 1 判別 ±15 是不是 225 的平方根：15²＝225 在 b 堂課本隨堂、例題都會出現，判別題重點是負的也算',
    ('g8-2-1e 課堂 e-mix#3', 'd-table'): '課本 p.72 自評 6(4) 2⁴×3⁴×5²（32400）；d 堂探索活動本來就要算 1.8²＝3.24（課本活動），自評要用標準分解式',
    ('g8-2-1f 課堂 f-ex5#1', 'b-perfect-practice'): '課本 p.69 例 5(1) 14 是 a 的正平方根；b 堂課本隨堂 √196＝14，例 5 的重點是反過來由平方根求 a',
}


def lesson_asked(lid):
    les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
    out = {}
    for s in les['slides']:
        a = s.get('activity') or {}
        texts = [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]
        if s['id'].endswith(('-faded', '-error', '-predict')) or a.get('type') == 'manipulate':
            texts += [s.get('body', ''), *[sh.get('text', '') for sh in (s.get('interactive') or {}).get('shapes', [])]]
        for k in ks('\n'.join(texts)):
            out.setdefault(k, []).append(s['id'])
    return out


def main():
    global LK
    hits, notes = [], []
    quiz = {lid: json.loads((ROOT / f'content/quizzes/{lid}.json').read_text(encoding='utf8')) for lid in LESSONS}
    asked = {lid: lesson_asked(lid) for lid in LESSONS}
    # 規則 1、2
    for lid in LESSONS:
        slot_keys = {}
        for s in quiz[lid]['slots']:
            for k_, v in enumerate(s['variants'], 1):
                kk = ks(v['stem'])
                if not kk:
                    notes.append(f'{lid}-{s["id"]}-{k_}：題幹抽不出關鍵（人工確認）：{v["stem"][:30]}')
                for k in kk:
                    if k in asked[lid] and (lid, s['id'], k) not in ALLOW and k not in SMALL:
                        hits.append(f'規則1 {lid}-{s["id"]}-{k_} 的關鍵 {show(k)} 已在同堂課堂頁 {asked[lid][k]} 問過')
                    slot_keys.setdefault(k, set()).add(s['id'])
        for k, sl in slot_keys.items():
            if len(sl) > 1:
                hits.append(f'規則2 {lid}：題位 {sorted(sl)} 共用關鍵 {show(k)}')
    # 規則 3
    seen = {}
    for lid in LESSONS:
        for s in quiz[lid]['slots']:
            for k_, v in enumerate(s['variants'], 1):
                kk = frozenset(ks(v['stem']))
                if not kk:
                    continue
                if kk in seen and seen[kk][0] != lid:
                    hits.append(f'規則3 {lid}-{s["id"]}-{k_} 和 {seen[kk][1]} 的關鍵完全相同 {sorted(map(show, kk))}')
                seen.setdefault(kk, (lid, f'{lid}-{s["id"]}-{k_}'))
    # 規則 4
    raid = json.loads((ROOT / 'content/raids/g8-2-1f.json').read_text(encoding='utf8'))
    allq = {}
    for lid in LESSONS:
        for s in quiz[lid]['slots']:
            for k_, v in enumerate(s['variants'], 1):
                for k in ks(v['stem']):
                    allq.setdefault(k, []).append(f'{lid}-{s["id"]}-{k_}')
    for kind, items in raid['pools'].items():
        for it in items:
            if int(it['id'].rsplit('-', 1)[1]) <= 3:
                continue  # 課後檢核原題
            for k in ks(it['stem']) - SMALL:  # 九九乘法的平方（36、49…）出現在夾擠說明裡很常見，不算
                where = [f'{lid} 課堂 {asked[lid][k]}' for lid in LESSONS if k in asked[lid]]
                if where:
                    hits.append(f'規則4 魔王戰 {it["id"]} 的關鍵 {show(k)} 和 {where[0]} 相同')
                if k in allq:
                    hits.append(f'規則4 魔王戰 {it["id"]} 的關鍵 {show(k)} 和課後檢核 {allq[k][0]} 相同')
    # 規則 6：任何一堂公開的頁面（含暖身、公布後的解析、參考解答）不能寫出任何一題課後檢核／魔王戰新增題的「關鍵＋答案」
    #（單元總測驗與魔王戰在最後一堂抽六堂的題目；用 leakcheck 的句段比對）
    _l = importlib.util.spec_from_file_location('g821leak', ROOT / 'scripts/lessons-src/g8-2-1-leakcheck.py')
    LK = importlib.util.module_from_spec(_l)
    _l.loader.exec_module(LK)
    pages = []
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = json.loads((ROOT / f'content/warmups/{lid}.json').read_text(encoding='utf8'))['slides']
        pages += [(lid, s['id'], LK.revealed(s)) for s in w + les['slides']]
        pages.append((lid, '〔課程說明〕', '\n'.join([les.get('title', ''), les.get('description', ''), *les.get('objectives', [])])))
    qitems = [(f'{lid}-{s["id"]}-{k_}', v) for lid in LESSONS for s in quiz[lid]['slots'] for k_, v in enumerate(s['variants'], 1)]
    qitems += [(it['id'], it) for kind in ('attack', 'shield', 'ultimate') for it in raid['pools'][kind] if int(it['id'].rsplit('-', 1)[1]) > 3]
    n6 = 0
    for qid, v in qitems:
        key = ks(v['stem'])
        ans = X.value(X.maths(v['options'][v.get('answer', 0)])[0]) if X.maths(v['options'][v.get('answer', 0)]) else None
        if not key or ans is None:
            continue
        vals = list(ans) if isinstance(ans, tuple) else [ans]
        n6 += 1
        for lid, sid, text in pages:
            for c in LK.chunks(text):
                if key & ks(c) and any(X.same(u, a) for u in X.eqvals(c) for a in vals):
                    hits.append(f'規則6 {lid} {sid} 寫出了 {qid} 的關鍵 {sorted(map(show, key & ks(c)))} 和答案')
                    break
    skipped = [qid for qid, v in qitems if not ks(v['stem'])]
    notes.append(f'規則6 比對了 {n6} 題課後檢核／魔王戰新增題 × {len(pages)} 頁；題幹抽不出關鍵、改由規則 7 比對的 {len(skipped)} 題：' + '、'.join(skipped))
    # 規則 7：敘述型單選（下列敘述何者正確、哪一個是完全平方數…）的正確選項，不能逐字出現在任何一堂公開頁面，也不能是另一題的正確選項
    norm = lambda t: re.sub(r'\s|\$', '', t or '')  # noqa: E731
    pagetext = [(lid, sid, norm(text)) for lid, sid, text in pages]
    seen7 = {}
    for qid, v in qitems:
        good = norm(v['options'][v.get('answer', 0)])
        if len(good) < 6 or not re.search(r'[\u4e00-\u9fff]', good):
            continue
        for lid, sid, text in pagetext:
            if good in text:
                hits.append(f'規則7 {lid} {sid} 寫出了 {qid} 的正確敘述「{v["options"][v.get("answer", 0)]}」')
        if good in seen7 and seen7[good].split('-q')[0] != qid.split('-q')[0] or good in seen7 and seen7[good] != qid and seen7[good].rsplit('-', 1)[0] != qid.rsplit('-', 1)[0]:
            hits.append(f'規則7 {qid} 的正確敘述和 {seen7[good]} 相同')
        seen7.setdefault(good, qid)
    # 規則 5b：同一個作業題位最多會抽到 3 題（弱項題型），同一題位的變式也不能共用關鍵
    for lid in LESSONS:
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for s_ in hw['slots']:
            kv = [ks(v['stem'], rs=True) for v in s_['variants']]
            for i in range(len(kv)):
                for j in range(i + 1, len(kv)):
                    if X.linked(kv[i], kv[j]):  # 共同關鍵，或十進位縮放相同且一方寫出等式
                        hits.append(f'規則5b {lid} 作業 {s_["id"]} 第 {i + 1}、{j + 1} 題共用關鍵 {sorted(map(show, kv[i] & kv[j])) or "（十進位縮放）"}')
    # 規則 8：不能用到影片示範過的數（影片 README 的避開清單；課程頁面、課後檢核、魔王戰、作業都算）
    va = video_avoid()
    if va is None:
        hits.append(f'規則8 讀不到影片 README（{VIDEO_README}），不能宣稱沒有撞到影片的數')
    else:
        notes.append(f'規則8 影片避開清單 {len(va)} 個關鍵')
        srcs = []
        for lid in LESSONS:
            les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
            w = json.loads((ROOT / f'content/warmups/{lid}.json').read_text(encoding='utf8'))['slides']
            srcs += [(f'{lid} 課堂 {sl["id"]}', LK.revealed(sl)) for sl in w + les['slides']]
            hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
            srcs += [(f'{lid} 作業 {sl["id"]}#{k_ + 1}', v['stem']) for sl in hw['slots'] for k_, v in enumerate(sl['variants'])]
        srcs += [(qid, v['stem'] + ' ' + ' '.join(v['options'])) for qid, v in qitems]
        srcs += [(it['id'], it['stem']) for it in raid['pools']['analysis']]
        for where, text in srcs:
            for k in ks(text) & set(va):
                hits.append(f'規則8 {where} 用到影片示範過的 {show(k)}（{va[k]}）')
    # 規則 9、10（Codex 第 2 次複審）：先前已公布的內容（課堂頁公布後、暖身、課本截圖登記的式子、整個滑桿範圍、
    # 前幾堂的課後檢核含解析）不能給出後面題目的答案。
    #   9：回家作業（該堂與之前各堂的頁面與滑桿、之前各堂的檢核）、課後檢核與魔王戰新增題（滑桿、之前各堂的檢核）
    #  10：課堂 IRS／預測／操作題（之前各堂的頁面、滑桿、檢核；同一堂的滑桿）
    states = slider_states()
    if states is None:
        hits.append('規則9 滑桿狀態列舉程式失敗，不能宣稱滑桿沒有洩答')
        states = []
    notes.append(f'規則9 滑桿共列舉 {len(states)} 個狀態（{len({(s["lid"], s["sid"]) for s in states})} 頁）')
    idx = {lid: i for i, lid in enumerate(LESSONS)}
    pub_pages = {lid: [(f'{lid} {sid}', text, False) for lid2, sid, text in pages if lid2 == lid] for lid in LESSONS}
    pub_slider = {lid: [(f'{s["lid"]} {s["sid"]} 滑桿 {s["vars"]}', s['text'], True, s['sid']) for s in states if s['lid'] == lid] for lid in LESSONS}
    pub_quiz = {lid: [(f'{lid}-{s["id"]}-{k_} 檢核', v['stem'] + '\n' + v['options'][v.get('answer', 0)] + '\n' + v.get('explanation', ''), False)
                      for s in quiz[lid]['slots'] for k_, v in enumerate(s['variants'], 1)] for lid in LESSONS}

    pub_raid = [(f'魔王戰 {it["id"]}', chr(10).join([it['stem'], it['options'][it.get('answer', 0)], it.get('explanation', '')]), False)
                for kind in raid['pools'] for it in raid['pools'][kind] if it.get('options')]

    def sources(lid, pages_upto, quiz_before=True, sliders_upto=True, skip_sid=None):
        out = []
        for l2 in LESSONS:
            if idx[l2] <= idx[lid] - (0 if pages_upto else 1):
                out += pub_pages[l2]
            if idx[l2] <= idx[lid] - (0 if sliders_upto else 1):
                out += [s[:3] for s in pub_slider[l2] if s[3] != skip_sid]
            if quiz_before and idx[l2] < idx[lid]:
                out += pub_quiz[l2]
        return out

    def check(target, stem, ans, srcs):
        key = ks(stem) - SMALL
        if not key:
            return
        vals = answer_vals(ans)
        for where, text, single in srcs:
            if (target, where.split(' ')[1] if ' ' in where else where) in ALLOW9 or (target, '*') in ALLOW9:
                continue
            if leaks(text, single, key, vals, ans, stem):
                # 作業變式和課後檢核（或魔王戰沿用的檢核題）是同一題（關鍵完全相同）：設計上的鏡像題，另外列出待主 session 決定
                if ' 作業 ' in target and ('檢核' in where or re.search(r'魔王戰 g8-2-1\w-q\d+-[123]$', where)) and ks(text.split(chr(10))[0]) - SMALL == key:
                    mirror.append(f'{target} ＝ {where}')
                    return
                # 作業（或魔王戰）的答案來自課後檢核、魔王戰：魔王戰新增題沿用作業的數、前堂檢核的小數平方換算出作業答案。
                # 主 session 決定（第 3 次複審）列為最終已知限制、不換數字：作業前幾個變式沿用檢核數字是 AUTHORING／HOMEWORK 的設計
                if (' 作業 ' in target or target.startswith('魔王戰')) and ('檢核' in where or where.startswith('魔王戰')):
                    carry.append(f'{target} ← {where}')
                    return
                hits.append(f'規則9 {where} 已公布的內容給出 {target} 的答案（關鍵 {sorted(map(show, key))}）')
                return

    n9 = 0
    mirror = []
    carry = []
    for lid in LESSONS:
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        # 作業：該堂與之前各堂的頁面、滑桿、課後檢核（同一堂的檢核也先公布，第 3 次複審 #3），以及魔王戰（整節作業可能在魔王戰之後派，#2）
        s_hw = sources(lid, True) + pub_quiz[lid] + pub_raid
        for s_ in hw['slots']:
            for k_, v in enumerate(s_['variants'], 1):
                n9 += 1
                check(f'{lid} 作業 {s_["id"]}#{k_}', v['stem'], v['answer'], s_hw)
        s_q = [x for x in sources(lid, False) if x not in pub_pages[lid]] + [s[:3] for s in pub_slider[lid]]
        for s_ in quiz[lid]['slots']:
            for k_, v in enumerate(s_['variants'], 1):
                n9 += 1
                check(f'{lid}-{s_["id"]}-{k_} 檢核', v['stem'], v['options'][v.get('answer', 0)], s_q)
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        for sl in les['slides']:
            if sl['id'].endswith('-recall'):
                continue  # 舊經驗提取頁：本來就是要學生提取前幾堂學過（已公布）的事實
            items = LK.items_of(sl) + LK.PREDICT.get(sl['id'], [])
            a_ = sl.get('activity') or {}
            if a_.get('type') == 'single' and a_.get('correct') and sl['id'] not in LK.PREDICT:
                items.append((a_['prompt'], a_['options'][a_['correct'][0]]))  # 單選（例如判別題）：正解選項
            s_l = sources(lid, False, sliders_upto=True, skip_sid=sl['id'])
            for j, (prompt, ans) in enumerate(items, 1):
                n9 += 1
                check(f'{lid} 課堂 {sl["id"]}#{j}', prompt, ans, s_l)
    s_r = sources('g8-2-1f', False) + [s[:3] for s in pub_slider['g8-2-1f']]
    s_r = [x for x in s_r if x not in pub_pages['g8-2-1f']]
    for it in [it for kind in ('attack', 'shield', 'ultimate') for it in raid['pools'][kind] if int(it['id'].rsplit('-', 1)[1]) > 3]:
        n9 += 1
        check(f'魔王戰 {it["id"]}', it['stem'], it['options'][it.get('answer', 0)], s_r)
    notes.append(f'規則9 放行（最終已知限制）作業與檢核鏡像題（同一題，檢核公布後作業可照抄）{len(mirror)} 題：' + '、'.join(mirror))
    notes.append(f'規則9 放行（最終已知限制）答案來自課後檢核或魔王戰（魔王戰沿用作業的數、前堂檢核的小數平方）{len(carry)} 筆：' + '、'.join(carry))
    notes.append(f'規則9、10 比對了 {n9} 題（作業、檢核、魔王戰新增題、課堂 IRS／預測／操作）；刻意保留 {len(ALLOW9)} 組：' + '；'.join(f'{a}←{b}（{r}）' for (a, b), r in ALLOW9.items()))
    # 規則 5：作業抽卷（平台 pickItems）
    table = {}
    for lid in LESSONS:
        hw = json.loads((ROOT / f'content/homework/{lid}.json').read_text(encoding='utf8'))
        for s_ in hw['slots']:
            for k_, v in enumerate(s_['variants']):
                table[f'{lid}:{s_["id"]}#{k_}'] = sorted(show(k) for k in ks(v['stem'], rs=True))
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf8') as f:
        json.dump(table, f, ensure_ascii=False)
        path = f.name
    r = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g8-2-1-hwsample.mjs'), sys.argv[1] if len(sys.argv) > 1 else '2000', path],
                       capture_output=True, text=True, encoding='utf8', cwd=ROOT)
    Path(path).unlink()
    out = (r.stdout or '') + (r.stderr or '')
    for line in out.strip().splitlines():
        (hits if line.startswith('✗') else notes).append('規則5 ' + line)
    if r.returncode != 0 and not any(line.startswith('✗ 同卷') for line in out.splitlines()):
        hits.append(f'規則5 抽卷程式失敗（退出碼 {r.returncode}，不能宣稱 0 組）：{out[-300:]}')
    if '平台 pickItems 實際抽' not in out:
        hits.append('規則5 抽卷程式沒有印出抽卷結果，不能宣稱 0 組')
    for n in notes:
        print('△', n)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 近重複／互給答案：{len(hits)} 筆")
    sys.exit(1 if hits else 0)


def selftest():
    # 第 2 次複審回歸案例（規則 9、10）：已公布的內容給出後面題目的答案，一定要抓到
    global LK
    _l = importlib.util.spec_from_file_location('g821leak', ROOT / 'scripts/lessons-src/g8-2-1-leakcheck.py')
    LK = importlib.util.module_from_spec(_l)
    _l.loader.exec_module(LK)

    def hit(text, stem, ans, single=False):
        return leaks(text, single, ks(stem) - SMALL, answer_vals(ans), ans, stem)
    # #1 a 堂隨堂解析公布 √13<√16，作業再問同一對
    assert hit(r'$13<16$，所以 $\sqrt{13}<\sqrt{16}$', r'比較 $\sqrt{13}$ 和 $\sqrt{16}$ 的大小（用 ＞ 或 ＜ 表示），並說明理由。', r'$\sqrt{13}<\sqrt{16}$')
    # #2 b-perfect 舊解析：夾擠寫出 40 不是完全平方數；15²＝225<250<256＝16² 給出棋盤題 √256
    assert hit(r'$6^2=36<40<49=7^2$', '判斷 $40$ 是不是完全平方數，並說明理由。', '不是')
    assert hit(r'$15^2=225<250<256=16^2$', '一個正方形棋盤共有 $256$ 個邊長 1 的小方格，棋盤的邊長是多少？', '$16$')
    # #4 課本截圖：√3 的整數部分為 1
    assert hit(LK.CROP_TEXT['approx-intro'], r'求 $\sqrt{3}$ 的整數部分。', '$1$')
    # #5 e-rule 滑桿拉到 22（舊版標籤會代入數字）
    assert hit('$a=22$\n$-\\sqrt{22}$\n$a={22}$ 的平方根：$\\pm\\sqrt{22}$', '$22$ 的負平方根是下列哪一個？', r'$-\sqrt{22}$', single=True)
    # #6 c 出場券參考解答公布 √5184＝72，f 作業問「−72 是 a 的負平方根」；d 檢核公布 43²＝1849，f 預測問 −43
    assert hit('自編例：5184＝2⁶×3⁴＝(2³×3²)²，√5184＝72，驗證 72²＝5184。', '若 $-72$ 是 $a$ 的負平方根，求 $a$。', '$a=5184$')
    assert hit('輸入 $1849$、按 SHIFT、再按 $x^2$，螢幕顯示 $43$；驗算 $43^2=1849$', r'若 $-43$ 是 $a$ 的負平方根', '1849')
    # 第 3 次複審回歸案例：課堂原題原封不動（答案就是題幹裡的數也算）、魔王戰題幹的十進位縮放、d-recall 的 1.5×1.5
    assert hit('(1) $\\sqrt{9^2}$\n(1) $\\sqrt{9^2}=9$', r'求 $\sqrt{9^2}$ 的值。', '$9$')
    assert hit('若 $9$ 是 $2x+1$ 的正平方根\n$2x+1=81$，$x=40$', '若 $9$ 是 $2x+1$ 的正平方根，求 $x$。', '$x=40$')
    assert hit(r'已知 $(4.8)^2=23.04$、$(4.9)^2=24.01$，$\sqrt{24}$ 介於哪兩個連續一位小數之間？', r'利用質因數分解，求 $\sqrt{2304}$ 的值。', '$48$')
    assert hit(r'(1) $1.5\times1.5=2.25$。', '$2.25$ 的正平方根是多少？', '1.5')
    # 改成不代入數字的滑桿標籤，不算洩漏
    assert not hit('$a=22$\n$-\\sqrt{\\,a}$\n$a={22}$ 的平方根：$\\pm\\sqrt{\\,a}$\n$-\\sqrt{a}\\approx$ −4.69', '$22$ 的負平方根是下列哪一個？', r'$-\sqrt{22}$', single=True)
    va = video_avoid()
    assert va and ('r', 4624) in va and ('r', 6241) in va and ('r', 6889) in va and ('r', 93) in va, '影片避開清單沒讀到'
    """回歸案例（Codex 首輪 #8 實際抽到的兩組）：必須被認成同一個關鍵。"""
    # Codex 複審：反推指數題的題幹寫出另一題的答案；判斷完全平方數 vs 判別平方根；同一個標準分解式換問法
    assert ks(r'若 $\sqrt{2^a\times3^2}=24$，求 $a$。') & ks(r'利用質因數分解，求 $\sqrt{576}$ 的值。')
    assert ks('判斷 $361$ 是不是完全平方數，並說明理由。') & ks('判別 $-19$ 是不是 $361$ 的平方根，並說明理由。')
    assert ks(r'判斷 $3^{2}\times5^{4}$ 是不是完全平方數；如果是，寫成某個整數的平方。') & ks(r'求 $3^{2}\times5^{4}$ 的平方根。')
    assert ks('判斷下列敘述是否正確；錯誤的請改正：「$-5$ 是 $25$ 的平方根」') & ks('若 $-5$ 是 $a$ 的負平方根，求 $a$。')
    assert ks(r'求 $\sqrt{441}$ 的值。') & ks('若 $21$ 是 $a$ 的正平方根，求 $a$。')
    assert ks('兩個正方形的面積分別是 $4$ 和 $7$ 平方公分。另一個正方形的面積是這兩個面積的和，求它的邊長。') & ks('兩個正方形的面積分別是 $3$ 和 $8$ 平方公分。另一個正方形的面積是這兩個面積的和，求它的邊長。')


if __name__ == '__main__':
    selftest()
    main()
