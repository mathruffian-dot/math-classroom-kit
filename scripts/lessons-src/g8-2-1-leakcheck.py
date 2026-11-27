r"""2-1 洩答自查（只讀檔）：用「未公布」的學生視角模擬平台送給學生的資料，逐頁檢查有沒有給出任何 IRS 的答案。

用法：python -X utf8 scripts/lessons-src/g8-2-1-leakcheck.py（先跑 node scripts/lessons-src/g8-2-1.mjs、warmups-g8-2-1.mjs）

學生視角（照 worker/app.ts 的 sessionView）：刪掉 notes；activity 的 answer、correct、explanation、items 的答案、check、
rubric.reference／graderNotes 都不送；有 steps 又有 IRS 的視覺化只留第 0 步的圖形（lockSteps）。
看得到的內容：課程標題／說明／學習目標、每頁的標題、內文、條列、來源、截圖 alt、題目、選項、小題、成功標準（criteria.levels）、
視覺化第 0 步的文字與圖說、課本截圖裡印出的算式（CROP_TEXT，人工看圖後登記）、平台固定的作答提示。
檢查（「關鍵」由 scripts/quiz-src/g8-2-1-tex.py 的 keys() 抽出：根號內的數、面積、a²＝…、某數的平方根、「r 是 一次式 的平方根」）：
1. 每一個數值 IRS 小題（含暖身、操作題的目標）：
   - 根式答案（√13、−√19）：其他頁（含課程層級欄位）任何一個數學片段的值等於它就算洩漏；本頁也不能出現（題目本身除外）。
   - 有理數答案：同一個「句段」裡同時出現這一題的關鍵和「＝答案」就算洩漏；只有「＝答案」而關鍵不同、答案又不是個位數，列給人工確認。
2. 公布後：第 i 頁公布後看得到的一切（解析、答案、正解選項、全部步驟、參考解答）不能給出第 j＞i 頁的答案（同上規則）。
3. 半完成範例、錯誤分析：公布前就看得到全部已完成的步驟（不逐步揭示），最後一行留「?」。
4. 成功標準（criteria.levels）不含數字、算式。
5. 有正解的單選：正確選項的文字出現在別頁的，列給人工確認。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

from sympy import nsimplify, simplify

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location('g821tex', ROOT / 'scripts/quiz-src/g8-2-1-tex.py')
X = importlib.util.module_from_spec(_s)
_s.loader.exec_module(X)
LESSONS = [f'g8-2-1{c}' for c in 'abcdef']
# 課本講解框截圖裡印出的式子（人工看圖登記；題目框截圖只有題目，不列）
CROP_TEXT = {
    'def': r'$(\sqrt{2})^2=2$ $(\sqrt{5})^2=5$',
    'def-box': r'$(\sqrt{a})^2=a$',
    'sq-value': r'$4^2=16$ $\sqrt{16}=\sqrt{4^2}=4$',
    'neg-box': r'$\sqrt{2^2}=2$ $(-2)^2=4$ $\sqrt{(-2)^2}=\sqrt{2^2}=2$ $\sqrt{(-1.1)^2}=\sqrt{(1.1)^2}=1.1$ $\sqrt{\left(-\dfrac{2}{3}\right)^2}=\sqrt{\left(\dfrac{2}{3}\right)^2}=\dfrac{2}{3}$',
    'perfect-def': r'$81=9^2$ $289=17^2$',
    'approx-intro': r'$1^2=1<3$，$2^2=4>3$，$1<\sqrt{3}<2$，$\sqrt{3}=1.\ldots$，$\sqrt{3}$ 的整數部分為 $1$',
    'sqroot-def': r'$(\sqrt{2})^2=2$ $(-\sqrt{2})^2=2$',
    'sqroot-box': r'$\sqrt{0}=0$',
    'summary': r'$(\sqrt{7})^2=7$ $\sqrt{6^2}=6$ $\pm\sqrt{10}$ $\sqrt{0}=0$',
}
# 題目本身（例如化簡題的式子）就是答案的值，不算洩漏
SELF_OK = set()
# 操作題的目標（不是 numeric，但答案同樣不能被前後頁說出）：頁 ID → (關鍵所在的題目文字, 答案)
MANIP = {
    'b-square': ('面積 $529$ 的正方形，$\\sqrt{529}$', '23'),
    'c-group': ('$\\sqrt{2025}$', '45'),
    'e-explore': ('$36$ 的平方根', '6'),
    'f-explore': ('$-7$ 是 $3x+1$ 的負平方根', '16'),
}
# 預測題（不設正解）的「答案」：題目文字（抽關鍵用）與答案，跨堂檢查不能被任何一頁說出（Codex 複審 #5）
PREDICT = {
    'b-predict': [(r'$\sqrt{9^2}$', '9')],
    'c-predict': [(r'$\sqrt{784}$', '28')],
    'e-predict': [('$25$ 的平方根', '5')],
    'f-predict': [(r'若 $-86$ 是 $a$ 的負平方根', '7396')],
}
HIDE = ('answer', 'correct', 'explanation', 'check')


def student_view(s):
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity')
    if a:
        for k_ in HIDE:
            a.pop(k_, None)
        for it in a.get('items', []):
            it.pop('answer', None)
        if a.get('rubric'):
            a['rubric'].pop('reference', None)
            a['rubric'].pop('graderNotes', None)
    it = s.get('interactive')
    if it and it.get('steps') and a:
        it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
        it['steps'] = it['steps'][:1]
    return s


def platform_hints():
    """學生作答表單上平台固定顯示的提示文字（src/main.ts 的 numeric 表單）。"""
    src = (ROOT / 'src/main.ts').read_text(encoding='utf8')
    return [h for h in re.findall(r'<p class="muted small-text">([^<$]+)</p>', src) if '答案' in h or '根式' in h]


HINTS = None


def visible(s):
    global HINTS
    if HINTS is None:
        HINTS = platform_hints()
    parts = [s.get('title', ''), s.get('body', ''), s.get('source', ''), *s.get('bullets', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *a.get('options', []), *[it['prompt'] for it in a.get('items', [])]]
    if a.get('type') == 'numeric':
        parts += HINTS
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [lv['description'] for lv in c['levels']]
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', []) + [it.get('caption', '')]
    for f in s.get('figures', []):
        parts += [f['alt'], CROP_TEXT.get(f['src'].split('/')[-1].removesuffix('.png'), '')]
    return '\n'.join(p for p in parts if p)


def revealed(s):
    """公布後學生看得到的全部：題目、選項、解析、小題答案、視覺化全部步驟、規準參考解答。"""
    a = s.get('activity') or {}
    parts = [visible(s), a.get('explanation', ''), a.get('answer', ''), *[it.get('answer', '') for it in a.get('items', [])]]
    if a.get('correct'):
        parts += [a['options'][i] for i in a['correct']]
    parts.append(((a.get('rubric') or {}).get('reference', '')))
    it = s.get('interactive') or {}
    parts += [sh.get('text', '') for sh in it.get('shapes', [])] + it.get('steps', [])
    return '\n'.join(p for p in parts if p)


def chunks(text):
    """切成句段：$…$ 裡面不切；$ 外的 。；？（換行）切開（逗號不切：「若 −8 是 5x＋4 的負平方根，x＝12」算同一句）。"""
    out, cur, inm = [], '', False
    for ch in text or '':
        if ch == '$':
            inm = not inm
        if not inm and ch in '。；\n？':
            if cur.strip():
                out.append(cur)
            cur = ''
            continue
        cur += ch
    if cur.strip():
        out.append(cur)
    return out


def values(text):
    """文字裡所有能算成數的數學片段（$…$ 整段，以及以 ＝／＜／＞ 切開的每一段）。"""
    out = []
    for m in X.maths(text) + re.findall(r'√\(?[0-9./ ]+\)?|[-−]?√[0-9.]+', text or ''):
        for part in re.split(r'[=<>≒]|\\fallingdotseq', m):
            v = X.value(part)
            if v is None:
                continue
            out += list(v) if isinstance(v, tuple) else [v]
    return out


def is_rad(ans):
    return '√' in ans


def leaks_in(text, key, ans):
    """text 是否給出「關鍵 key、答案 ans」：根式看值；有理數看同一句段有關鍵也寫出＝答案。"""
    v = X.num(ans)
    if is_rad(ans):
        return any(X.same(u, v) for u in values(text))
    for c in chunks(text):
        if key & X.keys(c) and any(X.same(u, v) for u in X.eqvals(c)):
            return True
    return False


def items_of(s):
    """這一頁的數值題：[(提示文字, 答案)]；操作題用 MANIP。"""
    a = s.get('activity') or {}
    if a.get('type') == 'numeric':
        if a.get('items'):
            return [(it['prompt'] + ' ' + a.get('prompt', ''), it['answer']) for it in a['items']]
        return [(a['prompt'] + ' ' + s.get('body', ''), a['answer'])]
    if s['id'] in MANIP:
        return [MANIP[s['id']]]
    return []


def main():
    hits, notes_ = [], []
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = ROOT / f'content/warmups/{lid}.json'
        slides = (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + les['slides']
        views = {s['id']: visible(student_view(s)) for s in slides}
        views['〔課程說明〕'] = '\n'.join([les.get('title', ''), les.get('subtitle', ''), les.get('description', ''), *les.get('objectives', [])])
        revs = [revealed(s) for s in slides]
        for j, s in enumerate(slides):
            for prompt, ans in items_of(s):
                key = X.keys(prompt)
                if not key and not is_rad(ans):
                    notes_.append(f'{lid}：{s["id"]} 的小題「{prompt[:30]}」抽不出關鍵，只能人工確認')
                for sid, text in views.items():
                    if sid == s['id']:
                        own = student_view(s)
                        a = own.get('activity') or {}
                        # 本頁：題目本身除外的文字（內文、來源、條列、圖說、截圖、視覺化第 0 步）
                        txt = text
                        for p_ in [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])], *a.get('options', [])]:
                            if p_:
                                txt = txt.replace(p_, '')
                        if (lid, sid, ans) not in SELF_OK and leaks_in(txt, key, ans):
                            hits.append(f'{lid}：{s["id"]} 的答案 {ans} 在本頁公布前就看得到')
                        continue
                    if leaks_in(text, key, ans):
                        hits.append(f'{lid}：{s["id"]} 的答案 {ans} 出現在 {sid}')
                    elif not is_rad(ans):
                        v = X.num(ans)
                        if any(X.same(u, v) for u in X.eqvals(text)) and not (v.is_Integer and abs(v) < 10):
                            notes_.append(f'{lid}：{s["id"]} 的答案 {ans} 以「＝{ans}」出現在 {sid}（關鍵不同，人工確認）')
                # 公布後：前面各頁公布後的內容不能給出這一頁的答案
                for i in range(j):
                    if leaks_in(revs[i], key, ans):
                        hits.append(f'{lid}：{slides[i]["id"]} 公布後的內容給出後面 {s["id"]} 的答案 {ans}')
            a = s.get('activity') or {}
            if a.get('type') in ('single', 'multiple') and a.get('correct'):
                for k_ in a['correct']:
                    good = a['options'][k_]
                    for sid, text in views.items():
                        if sid != s['id'] and good in text and len(good) > 4:
                            notes_.append(f'{lid}：{s["id"]} 的正確選項「{good}」出現在 {sid}（人工確認）')
            if s['id'].endswith(('-faded', '-error')):
                vs = student_view(s)
                lines = [sh['text'] for sh in vs['interactive']['shapes'] if sh['type'] == 'text']
                if len(lines) != len(s['interactive']['shapes']) or not re.search('[?？]', lines[-1]) or s['interactive'].get('steps'):
                    hits.append(f'{lid}：{s["id"]} 公布前看不到全部步驟，或最後一行沒有留空')
            for c in (a.get('rubric') or {}).get('criteria', []):
                for lv in c['levels']:
                    if re.search(r'[0-9x²√＝=±<>＜＞]', lv['description']):
                        hits.append(f'{lid}：{s["id"]} 的成功標準含算式：{lv["description"]}')
    allv = []
    for lid in LESSONS:
        les = json.loads((ROOT / f'content/lessons/{lid}.json').read_text(encoding='utf8'))
        w = json.loads((ROOT / f'content/warmups/{lid}.json').read_text(encoding='utf8'))['slides']
        allv += [(lid, s['id'], visible(student_view(s)), s) for s in w + les['slides']]
    # 跨堂（Codex 複審 #5）：預測、操作題的答案不能出現在這一堂或之前各堂學生看得到的內容（截圖、示範、解析都算）
    for lid, sid, _, s in allv:
        for prompt, ans in PREDICT.get(sid, []) + ([MANIP[sid]] if sid in MANIP else []):
            key = X.keys(prompt)
            for lid2, sid2, text2, _ in allv:
                if sid2 != sid and lid2 <= lid and leaks_in(text2, key, ans):  # 同一堂或之前各堂（之後的堂學生還沒拿到）
                    hits.append(f'{lid}：{sid} 的答案 {ans} 出現在 {lid2} {sid2}')
    # 「哪一個（不）是完全平方數」這類單選（Codex 複審 #1）：選項的數若在同一堂任何一頁已寫成 N＝k²，作答前就能判斷
    for lid, sid, _, s in allv:
        a = s.get('activity') or {}
        if a.get('type') in ('single', 'multiple') and a.get('correct') and '完全平方數' in a.get('prompt', ''):
            for o in a['options']:
                v = X.value(o)
                for lid2, sid2, text2, _ in allv:
                    if lid2 == lid and v is not None and ('r', v) in X.keys(text2):
                        hits.append(f'{lid}：{sid} 的選項 {o} 在 {sid2} 已寫成某數的平方')
    # 截圖資料夾（共通規則）：public/lesson-assets/g8-2-1/ 每個檔都要被課程引用，沒引用的也會部署、學生用網址拿得到
    used = {f['src'].split('/')[-1] for _, _, _, s in allv for f in s.get('figures', [])}
    folder = ROOT / 'public/lesson-assets/g8-2-1'
    files = {p.name for p in folder.iterdir()} if folder.exists() else set()
    for f in sorted(files - used):
        hits.append(f'截圖 {f} 沒有被任何一頁引用（會跟著部署），請刪掉並移除 crop 腳本的對應項')
    for f in sorted(used - files):
        hits.append(f'截圖 {f} 被引用但檔案不存在')
    boxes = json.loads((ROOT / 'scripts/textbook-crops/g8-2-1-boxes.json').read_text(encoding='utf8'))
    for f in sorted(set(boxes) - {u.removesuffix('.png') for u in used}):
        hits.append(f'crop 設定 {f} 沒有被任何一頁引用')
    for n in notes_:
        print('△', n)
    for h in hits:
        print('✗', h)
    print(f"{'✓' if not hits else '✗'} 洩答自查：{len(hits)} 筆確定洩漏、{len(notes_)} 筆待人工確認")
    return hits


def selftest():
    """回歸案例：故意寫出答案的句子一定要被抓到。"""
    assert leaks_in(r'因為 $14^2=196$，所以 $\sqrt{196}=14$', X.keys(r'$\sqrt{196}$'), '14')
    assert leaks_in(r'$\sqrt{\dfrac{49}{81}}=\dfrac{7}{9}$', X.keys(r'$\sqrt{\dfrac{49}{81}}$'), '7/9')
    assert leaks_in(r'$-\sqrt{13}$ 是負平方根', X.keys('$13$ 的負平方根記為？'), '-√13')
    assert leaks_in(r'若 $-8$ 是 $5x+4$ 的負平方根，$x=12$', X.keys(r'若 $-8$ 是 $5x+4$ 的負平方根'), '12')
    assert not leaks_in(r'$\sqrt{196}$ 是多少？', X.keys(r'$\sqrt{196}$'), '14')
    assert leaks_in(r'$\sqrt{1.96}=\sqrt{\dfrac{196}{100}}=1.4$', X.keys(r'$\sqrt{1.96}$'), '1.4')
    # 複審回歸案例：b 堂截圖的 289＝17² 給出「−17 是 a 的負平方根」的 a；e 堂示範 (−9)²＝81 給出「−9 是 a 的負平方根」
    assert leaks_in(r'$81=9^2$ $289=17^2$', X.keys(r'若 $-17$ 是 $a$ 的負平方根'), '289')
    assert leaks_in(r'算 $(-9)^2=81$', X.keys(r'若 $-9$ 是 $a$ 的負平方根'), '81')


if __name__ == '__main__':
    selftest()
    sys.exit(1 if main() else 0)
