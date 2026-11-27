"""3-1 證明與推理：學生視角的洩答檢查（只讀檔，不寫入課程；2026-11-26 Codex 複審後新增，仿 g8-4-1-leakcheck.py）。

用法：python -X utf8 scripts/quiz-src/g9-3-1-leakcheck.py [--dump 輸出檔]
先跑：node scripts/lessons-src/g9-3-1.mjs、python -B -X utf8 scripts/homework-src/g9-3-1.py、npm run lessons（平台抽卷要讀 content/homework.generated.json）。

一、課堂（模擬「未公布」狀態送給學生的整堂資料，照 worker/app.ts 的 sessionView、hideKeys、lockSteps）：
   - 課程層級欄位 title、subject、description、objectives 一開課就送給學生：當成一頁（lesson-meta）一起檢查；
   - 拿掉 notes；有 IRS 的頁拿掉 correct、explanation、answer、check、tolerance、practice，小題只留 prompt，規準拿掉 reference、graderNotes；
   - 有 steps 又有 IRS 的視覺化只留第 0 步的圖形（step 未設或為 0）與第 1 句說明；沒有 IRS 的頁，所有步驟都看得到；
   - 暖身頁（content/warmups）排在最前面。
   學生看得到的文字：eyebrow、title、body、bullets、source、截圖 alt、IRS 題目／選項／小題、成功標準（criteria 的 label 與等級描述）、
   視覺化的文字（含所有 show 條件的圖形：學生可以拖滑桿）與 show 條件本身、步驟說明、讀數標籤。截圖的影像內容讀不到：每張都人工看過，寫在 FIGURES。
   每一頁的「答案事實」：
     A. 單選／複選的正解選項（正規化後；SAS、共用邊這類一般用語另外配上題幹的全等式，見 B）；
     B. 正解或題幹裡的全等／相似式（△ABD≅△ACD），以及「在 △X 和 △Y 中」這類兩個三角形的配對；
     C. 數值小題「量＝答案」（∠4＝68、QE＝2√3…）；
     D. FORBID 手列的關鍵詞（證明要選的性質、理由、結論、順序；畫布題與簡答題的評分要點）。
   規則：
   L1 一頁的答案事實不能出現在同一堂其他頁學生看得到的文字（含課程層級欄位），也不能出現在自己這一頁（選項除外）。
   L2 一頁的全等／相似式（答案）裡的兩個三角形，不能在其他頁以「在 △X 和 △Y 中」之類的寫法成對出現。
   L3 一頁「公布結果」後新增的文字（解析、小題答案、正解、規準參考解答），不能給出「之後各頁」的答案事實。
   L4 成功標準（作答前就送給學生）不能寫出判斷結論或解法。
   L5 視覺化的 show 條件不能等於操作題的判定式（學生收得到 show）。
   例外列在 ALLOW，每一筆寫理由（例如預測頁→下一頁講解、出場券回顧本堂已講完的例題）。
二、課後檢核（content/quizzes，一張卷每個題位抽一個變式；單元總測驗會把五堂合在一起）：
   Q1 任一題的正解選項（夠具體的文字、全等／相似式），不能出現在另一個題位任何變式的題幹或附圖文字。
三、回家作業（同一節五堂的題庫，平台可以整節派題）：
   H1 事實標記（scripts/homework-src/g9-3-1.py 的 FACTS → g9-3-1-hwtags.json）：任兩題（含同題位的不同變式）A.ask ∩ B.give 必須是空集合；
   H2 不同題位不能問同一件事（A.ask ∩ B.ask）；
   H3 自動比對文字：一題答案裡的全等／相似式，若在另一題題幹成對出現，兩題的 cfg 必須不同（不同圖形只是字母相同）；
   H4 用平台的 pickItems 實際抽卷（scripts/lessons-src/g9-3-1-hwsample.mjs：每堂各 2000 張、整節 2000 張）。
四、回歸案例：Codex 首輪與複審點名的洩答，用當時的寫法重建，確認這支檢查抓得到。
"""
import json
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LESSONS = ['g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e']

# ───────── 截圖人工檢查（2026-11-26 第三輪逐張開圖看過；九上一律學用版）：檔名 → 圖上印了什麼 ─────────
FIGURES = {
    'ready-parallel': 'Are You Ready：L1//L2，同位角、內錯角、同側內角的填空（∠1＝____），沒有數值；a-retrieve 的數值（∠1＝68°）自編',
    'ready-perp': 'Are You Ready：中垂線與角平分線性質的勾選題，方框未勾',
    'intro-q': '課本 p.132 引例只有題目：等腰 △ABC，AB＝AC，∠BAC 的角平分線交 BC 於 D，說明 AD 平分 BC。沒有「已知／求證」框，也沒有分析圖',
    'ghost-leg': '數學好好玩鬼腳圖：四個圖形、三個條件，終點 ①弧__＝弧__ ②△ABE≅△CDE（__全等性質）③四邊形 ABCD 為__形 ④△ABE∼△ADC（__相似性質），空格都沒填',
    'ex1': '例 1 題目框（已知、求證 BD＝CE、圖），第三輪重裁到題目框為止，「想法」區（分開畫的兩個三角形）已裁掉',
    'ex1-practice': '隨堂填空骨架：(1) AD＝½AB、AE＝½____、AD＝____（空格）；(2) 大括號三行空白，右邊印理由（已知）（共用角），'
                    '末行印 ∴△ABE≅△ACD（SAS 全等性質），故 BE＝CD（對應邊相等）。a-ex1-practice 問的是空格裡的三組條件，見 ALLOW',
    'ex2': '例 2 題目框（已知兩個正方形、求證 DE＝BG、圖），第三輪重裁，「想法」區已裁掉',
    'ex2-practice': '隨堂填空骨架：∠DAB＝∠BAC＝∠CAE＝____度、∠BAE＝∠DAC＝____度（空格）；大括號三行空白，理由印（△ABD 為正三角形）（△ACE 為正三角形）；'
                    '末行印 ∴△ABE≅△ADC（SAS），故 BE＝CD。b-ex2-practice 問的是兩個空格的度數',
    'ex3-practice': '隨堂題目：正 △ABC、∠APQ＝60°，證明 (1)∠1＝∠2 (2)△ABP∼△PCQ；圖上標 1、2、60°，沒有證明',
    'right-306090': '學習時光機：直角三角形三邊比 1：√3：2 對應 30°、60°、90°（八年級已學的性質）',
    'ex4': '例 4 題目框（已知 ∠1＝∠2、兩個三角形面積相等，求證平行四邊形），不含證明；只用在 c-ex4（c-predict 已不附圖）',
    'ex4-practice': '隨堂題目：四塊三角形面積相等，證明 ABCD 為平行四邊形，不含證明',
    'ex5': '例 5 的三個摺紙步驟圖（第六輪重裁：只留圖，上方的題目句與步驟 3 的文字都裁掉），不含證明與角度',
    'comic-q': '漫畫前兩格：小翊說「奇數的平方一定是奇數」，小妍問為什麼；小翊舉 1、3、5、7、9 的平方。第三格小妍的評論已裁掉',
    'parity-practice': '隨堂題目 (1)～(5)：a＋1、a＋2、2a＋2、2a＋1、2(2a－1) 與空格，沒有答案',
    'brain': '動動腦題目：證明中可否假設 a＝2m、b＝2m＋1（m 是整數），沒有答案',
    'ex6': '例 6 題目：已知 a 是任意一個奇數，證明 a² 也是奇數',
    'ex6-practice': '隨堂題目：已知 a 是任意一個偶數，證明 a² 也是偶數',
    'square-rule': '由例 6 及隨堂練習可得：(1) 奇數的平方一定是奇數 (2) 偶數的平方一定是偶數（第三輪重裁掉右邊的色塊）。同頁畫布題要寫的是證明過程，結論本來就寫在題目裡',
    'ex7': '例 7 題目：直角三角形三邊 a、b、c（c 為斜邊），證明 a² 是 (b＋c) 的倍數',
    'ex7-practice': '隨堂題目：k 為正整數，證明 (k＋2)²－k² 是 4 的倍數',
    'ex8': '例 8 題目：a、b 為正數，a＞b，證明 a²＞b²（只有題目，Hint 已裁掉）',
    'selfcheck': '自我檢核第 1、2 題題目（第三輪重裁，第 3 題已裁掉；IRS 另有一題延伸題），是／否方框未勾',
    'find-error': '挑錯題題目：小翊、小妍兩人的論證（就是要判斷的對象），正確／錯誤方框未勾',
    # 不再引用（印了答案或解法）：intro（粉紅框列出已知）、analysis（完整分析）、flow、proof-format、pgram-rules、parity-table、even-odd-sum、
    # comic（含小妍的評論）、ex8-practice（印「證明 a＞b」）、summary-1、summary-2
}

# ───────── D. 手列的答案關鍵詞（正規化後比對）：頁 id → [關鍵詞] ─────────
FORBID = {
    'a-given': ['已知條件:AB=AC、∠BAD=∠CAD', '已知條件是AB=AC', '已知條件有AB=AC', '已知:AB=AC、∠BAD=∠CAD', 'BD=CD是要證', 'BD=CD是結論'],
    'a-predict': ['只是例子', '只是舉例', '要用推理'],
    'a-explore': ['Ax==5', 'Ax=5', 'A在5'],
    'a-analyze': ['AD=AD(共用邊)', 'AD=AD,共用邊', '共用邊AD'],
    'a-write': ['②→①→③', '先寫全等', '再寫由全等', '最後用平分的定義'],
    'a-ex1': ['ACE(AAS', 'ACE(AAS', '兩角和其中一角的對邊', '∠A=∠A(共用角)、∠ADB=∠AEC'],
    'a-ex1-practice': ['AE=AD(由中點', 'AB=AC(已知)、∠A=∠A(共用角)、AE=AD'],
    'a-error': ['CE=DE(已知)', 'CE=DE,已知', '第三行', '第3行', 'AC=BD(已知)是要證', '用要證的結論當條件'],
    'a-exit': ['PR=PR(共用邊', 'PQ=PS(已知', '已知、已知(角平分線)、共用邊', '量的有誤差'],
    'b-predict': ['一樣長', 'DE=BG', 'BG=DE', 'DE與BG等長', 'DE和BG等長'],
    'b-explore': ['Ey==6', 'Ey=6', 'BG=5', 'BG也是5'],
    'b-ex2': ['ABG(SAS', 'ABG(SAS', '兩邊夾一角', '夾著直角'],
    'b-ex2-practice': ['∠BAE=∠DAC=120', 'CAE=60', '∠DAC=120'],
    'b-ex3': ['∠2=55', '∠3=35', '∠1=∠3'],
    'b-ex3-practice': ['外角等於', '外角定理', '外角性質'],
    'b-error': ['ACD∼△ABC', 'ACD∼△ABC'],
    'b-exit': ['PQT和△QRU', 'PQT≅△QRU', 'PQ=QR(正方形', 'PQT、△QRU'],
    'c-predict': ['為平行四邊形', '是平行四邊形。', '一定是。'],
    'c-explore': ['Dx==9', 'Dx=9', 'AD=6', 'D在9'],
    'c-ex4': ['一雙對邊平行且相等', '同一雙對邊', '這一雙對邊'],
    'c-ex4-practice': ['等底同高', '高相同,面積相等,底就相等', '面積相等,底就相等'],
    'c-fold': ['QE=2√3', '√12'],
    'c-ex5': ['∠EBQ=60', '∠BEQ=30', 'EBC=60', '三個角都是60', '三角都是60'],
    'c-ex5-practice': ['∠EBR=30', '∠ERB=60', 'EBR=∠CBR=30'],
    'c-error': ['等腰梯形', '同一雙對邊平行且相等', 'PS//QR且PS=QR', 'PQ和SR可能不平行'],
    'c-exit': ['量角有誤差', '和邊長無關', '證明裡沒有用到邊長'],
    'd-predict': ['只是舉例', '只舉了'],
    'd-explore': ['k=-3', '2(-3)-1', '2×(-3)-1'],
    'd-parity': ['2a+2和2(2a-1)', '2a+2、2(2a-1)'],
    'd-sum': ['相鄰的偶數和奇數', '只能是相鄰', '用不同的字母', '要用不同'],
    'd-ex6': ['49=2×24+1', '9=2×4+1', '□=24', '□=4'],
    'd-mix': ['奇數+偶數、奇數×奇數', '奇×奇=奇', '奇數×奇數是奇數', '奇數×奇數=奇數'],
    'd-error': ['同一個k', '同一個字母', '只證到a=b'],
    'd-exit': ['a=2m+1、b=2n+1、c=2p+1', 'a=2m+1,b=2n+1,c=2p+1', '2(m+n+p+1)+1'],
    'e-predict': ['不一定對', '不一定成立', 'a=-1、b=-2', 'a=-1,b=-2'],
    'e-ex7': ['=2倍', '是2倍', 'c-b=1'],
    'e-ex7-practice': ['k+1是正整數', 'k+1是整數'],
    'e-ex8': ['a+b>0且a-b>0', 'a-b>0且a+b>0', '正數乘正數'],
    'e-ex8-practice': ['a-b>0(正數)', 'a-b是正數', '證明a>b', 'a^2>b^2,所以a>b', 'a^2>b^2⇒a>b', '又a+b>0'],
    'e-check': ['第1題正確', '已知條件為AE=BE、CE=DE是對的'],
    'e-error': ['小翊錯誤', '小妍正確', 'OA:OB', 'OD:OC'],
}

# ───────── 例外：(堂, 問的頁, 出現的頁, 規則) → 理由 ─────────
ALLOW = {
    # a
    # b
    # c
    ('g9-3-1c', 'c-ex4', 'c-error', 'L1'): '',
    ('g9-3-1c', 'c-error', 'c-error', 'L1'): '',
    ('g9-3-1c', 'c-exit', 'c-ex5', 'L1'): '',
    # d
    ('g9-3-1d', 'd-sum', 'd-sum', 'L1'): '',
    ('g9-3-1d', 'd-parity', 'd-parity', 'L1'): '課本隨堂的題目就是這五個式子（截圖只列題目和空格），複選的選項本來就要列出它們',
    # e
    ('g9-3-1e', 'e-ex8-practice', 'e-retrieve', 'L1'): '',
    ('g9-3-1e', 'e-ex8-practice', 'lesson-meta', 'L1'): '',
    ('g9-3-1e', 'e-error', 'e-error', 'L1'): '',
}
ALLOW = {k: v for k, v in ALLOW.items() if v}
assert not [k for k in ALLOW if k[1].endswith('-predict')], '預測頁不能有例外'

# 「分類」題：選項本身就是題目寫出的條件（AB＝AC、∠BAD＝∠CAD），問的是哪些屬於已知；選項不當答案事實，改用 FORBID 的分類說法
CLASSIFY = {'a-given': '選項是引例題目本身寫出的條件；學生要分辨的是「已知／要推的」，所以只比對「已知條件是…」這類分類說法（FORBID）'}
GENERIC = {'SAS', 'ASA', 'AAS', 'SSS', 'RHS', 'AA', 'SAS相似', 'AA相似', '一定是', '可以', '不可以', '對', '不對', '是', '否', '一樣長', '共用邊', '共用角', '已知',
           '對頂角相等', '一定對', '不一定對', '奇數', '偶數', '一定是奇數', '一定是偶數', '都有可能', '一定是正數', '一定是負數', '正數', '負數'}
RELATION = re.compile(r'^(?=.*[<>≤≥≠])[a-z0-9^+\-<>=≤≥≠()]{1,9}$')  # 第 4 次複審：只排除大小關係；2m+2n+1 這類式子答案要比對  # 只有大小關係的答案（a<b、a^2>b^2）：要配上題幹的條件才有意義，不單獨比對


def norm(t):
    t = str(t)
    for _ in range(3):
        t = re.sub(r'\\(?:overline|mathrm|text|textbf|mathbf)\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', t)
    t = re.sub(r'\\sqrt\{([^{}]*)\}', r'√\1', t)
    for a, b in (('\\triangle', '△'), ('\\angle', '∠'), ('\\cong', '≅'), ('\\sim', '∼'), ('～', '∼'), ('∽', '∼'), ('\\times', '×'), ('\\perp', '⊥'),
                 ('\\parallel', '//'), ('^\\circ', '°'), ('^{\\circ}', '°'), ('\\circ', '°'), ('\\le', '≤'), ('\\ge', '≥'), ('\\ne', '≠'), ('\\cdot', '·'),
                 ('\\square', '□'), ('\\left', ''), ('\\right', ''), ('\\,', ''), ('\\;', ''), ('\\!', ''), ('\\ ', ''), ('\\quad', ''), ('\\Rightarrow', '⇒'),
                 ('＝', '='), ('＋', '+'), ('－', '-'), ('−', '-'), ('（', '('), ('）', ')'), ('：', ':'), ('，', ','), ('＜', '<'), ('＞', '>'), ('／', '/'),
                 ('²', '^2'), ('³', '^3'), ('′', "'"), ('\\{', ''), ('\\}', '')):
        t = t.replace(a, b)
    t = re.sub(r'[\s$]', '', t)
    t = t.replace('{', '').replace('}', '')
    return t


def figure_name(src):
    return src.split('/')[-1].rsplit('.', 1)[0]


def student_slide(s):
    """模擬未公布狀態送給學生的頁面（sessionView：notes 一律拿掉；有 IRS 的頁 hideKeys、lockSteps）。"""
    s = json.loads(json.dumps(s))
    s.pop('notes', None)
    a = s.get('activity')
    if a:
        for k in ('correct', 'explanation', 'answer', 'check', 'tolerance', 'practice'):
            a.pop(k, None)
        if a.get('items'):
            a['items'] = [{'prompt': it['prompt']} for it in a['items']]
        if a.get('rubric'):
            a['rubric'].pop('reference', None)
            a['rubric'].pop('graderNotes', None)
        it = s.get('interactive')
        if it and it.get('steps'):
            it['shapes'] = [sh for sh in it['shapes'] if (sh.get('step') or 0) == 0]
            it['steps'] = it['steps'][:1]
    return s


def shape_texts(it):
    out = []
    for sh in it.get('shapes', []):
        for k in ('text', 'label', 'show'):
            if sh.get(k):
                out.append(str(sh[k]))
    return out


def visible(s, include_options=True):
    parts = [s.get('eyebrow', ''), s.get('title', ''), s.get('body', ''), *s.get('bullets', []), s.get('source', '')]
    parts += [f.get('alt', '') for f in s.get('figures', [])]
    a = s.get('activity') or {}
    parts += [a.get('prompt', ''), *[it['prompt'] for it in a.get('items', [])]]
    if include_options:
        parts += a.get('options', [])
    for c in (a.get('rubric') or {}).get('criteria', []):
        parts += [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]
    it = s.get('interactive') or {}
    parts += shape_texts(it) + it.get('steps', []) + [it.get('caption', '')]
    parts += [r.get('label', '') for r in it.get('readouts', [])] + [p.get('label', '') for p in it.get('params', [])]
    if s.get('animation'):
        parts.append(s['animation'].get('caption', ''))
    # 截圖裡的字（人工抄在 FIGURES）與操作的初始讀值，也是學生收到的內容（第 2 次複審）
    parts += [FIGURES.get(figure_name(f['src']), '') for f in s.get('figures', [])]
    parts += initial_values(it)
    return '\n'.join(str(p) for p in parts if p)


def _ev(expr, env):
    import math
    e = str(expr).replace('^', '**')
    try:
        v = eval(e, {'__builtins__': {}}, dict(env, sqrt=math.sqrt, hypot=math.hypot, round=round, abs=abs, min=min, max=max))
    except Exception:
        return None
    return f'{v:g}' if isinstance(v, (int, float)) else str(v)


def initial_values(it):
    """操作頁一開始顯示的讀值：拖曳點的初始座標、滑桿的初始值代進 {…} 與 readouts。"""
    env = {}
    for pt in it.get('points', []) or []:
        env[pt['id'] + 'x'], env[pt['id'] + 'y'] = pt.get('x', 0), pt.get('y', 0)
    for pa in it.get('params', []) or []:
        env[pa['id']] = pa.get('value', pa.get('min', 0))
    env['t'] = 0
    if not env:
        return []
    out = []
    for sh in it.get('shapes', []):
        t = str(sh.get('text', ''))
        if '{' in t:
            out.append(re.sub(r'\{([^{}]+)\}', lambda m: _ev(m.group(1), env) or m.group(0), t))
    for r in it.get('readouts', []) or []:
        v = _ev(r.get('expr', ''), env)
        if v is not None:
            out.append(f"{r.get('label', '')}＝{v}")
    return out


def newly_published(s):
    """公布後才新增的文字：解析、答案、正解選項、小題答案、規準參考解答、後面的步驟。"""
    a = s.get('activity') or {}
    parts = [a.get('explanation', ''), a.get('answer', '')] + [str(it.get('answer', '')) for it in a.get('items', [])]
    parts += [a['options'][k] for k in a.get('correct', []) if a.get('options')]
    r = a.get('rubric') or {}
    parts += [r.get('reference', ''), r.get('graderNotes', '')]
    it = s.get('interactive') or {}
    if a and it.get('steps'):
        parts += [str(sh.get('text', '')) for sh in it.get('shapes', []) if (sh.get('step') or 0) > 0] + it['steps'][1:]
    return '\n'.join(str(p) for p in parts if p)


TRI_REL = re.compile(r'△([A-Z]{3})(≅|∼)△([A-Z]{3})')
TRI_PAIR = re.compile(r'△([A-Z]{3})(?:和|與|及|、|,)△([A-Z]{3})')


def tri_rels(t):
    return {(m.group(1), m.group(2), m.group(3)) for m in TRI_REL.finditer(norm(t))}


def tri_pairs(t):
    n = norm(t)
    out = {frozenset((m.group(1), m.group(3))) for m in TRI_REL.finditer(n)}
    out |= {frozenset((m.group(1), m.group(2))) for m in TRI_PAIR.finditer(n)}
    # 同一個三角形不同的寫法（△ABD、△ADB）視為同一個：用排序後的字母
    return {frozenset(''.join(sorted(x)) for x in p) for p in out}


EQ_IN_QUOTE = re.compile(r'「[^」]*?((?:∠|[A-Z])[A-Z0-9∠]*=(?:∠|[A-Z])[A-Z0-9∠=∠]*)[^」]*」')


def reason_facts(stem, core):
    """一般用語的答案（共用邊、已知、對頂角相等…）配上題幹引號裡的那一行等式：「AD=AD(共用邊」這種寫法才算洩答。"""
    out = []
    for m in EQ_IN_QUOTE.finditer(norm(stem)):
        eq = m.group(1)
        out.append(('等式＋理由', f'{eq}({core}'))
        out.append(('等式＋理由', f'{eq},{core}'))
    return out


QTY = re.compile(r'(∠[A-Z0-9]{1,3}|[A-Z]{2})(?:\([^)]*\))?=？')


def answer_facts(s):
    """一頁 IRS 的答案事實：[(種類, 正規化字串)]。預測頁不設正解（只看分布），沒有答案事實。"""
    a = s.get('activity') or {}
    if s.get('phase') == '預測' and not a.get('correct'):
        return []
    facts = []
    prompt = a.get('prompt', '')
    if a.get('type') in ('single', 'multiple') and a.get('correct') and s.get('id') not in CLASSIFY:
        for k in a['correct']:
            o = a['options'][k]
            n = norm(o)
            core = re.sub(r'\(.*?\)$', '', n)
            if n not in GENERIC and core not in GENERIC and len(n) >= 4 and not RELATION.match(n):
                facts.append(('選項', n))
            for rel in tri_rels(o):
                facts.append(('全等式', '△%s%s△%s' % rel))
            if n in GENERIC or core in GENERIC:
                # 一般用語（SAS、共用邊…）配上題幹的全等式：「△ABD≅△ACE(AAS」這種寫法才算洩答
                for rel in tri_rels(prompt):
                    facts.append(('全等式＋性質', '△%s%s△%s(%s' % (rel + (core,))))
                facts += reason_facts(prompt, core)
    for it in a.get('items', []):
        m = QTY.search(norm(it['prompt']))
        ans = norm(it.get('answer', ''))
        if m and ans:
            facts.append(('數值', f'{m.group(1)}={ans}'))
    facts += [('關鍵詞', norm(w)) for w in FORBID.get(s.get('id', ''), [])]
    return facts


def hit(fact, text):
    """fact 出現在 text（正規化後）；數值要整個數字比對（∠2=55 不能比到 ∠2=550）。"""
    kind, f = fact
    if kind == '三角形配對':
        a_, b_ = re.findall(r'△([A-Z]{3})', f)
        return frozenset((''.join(sorted(a_)), ''.join(sorted(b_)))) in tri_pairs(text)
    if kind == '數值':
        return re.search(re.escape(f) + r'(?![0-9./√])', text) is not None
    return f in text


def has_irs(s):
    return bool(s.get('activity')) and (s['activity'].get('type') not in ('scale',))


bad = 0
notes = []


used_allow = set()


def allowed(key):
    if key in ALLOW:
        used_allow.add(key)
        return True
    return False


def fail(msg):
    global bad
    bad += 1
    print('✗', msg)


# ───────── 回歸案例（Codex 首輪與複審點名的洩答，用當時的寫法重建）─────────
def _lesson_hits(slides, asked_id):
    stu = [student_slide(s) for s in slides]
    src = next(s for s in slides if s['id'] == asked_id)
    out = []
    for t in stu:
        txt = norm(visible(t, include_options=(t['id'] != asked_id)))
        for f in answer_facts(src):
            if hit(f, txt):
                out.append((t['id'], f))
    return out


_old_a_exit = {'id': 'a-exit', 'body': '證明每一行的理由只有兩類：已知條件或已確認的性質。', 'activity': {'type': 'short', 'prompt': '證明的理由可以寫哪些？'}}
FORBID['_old_a_exit'] = ['已知條件或已確認的性質']
_old_a_exit['id'] = '_old_a_exit'
assert _lesson_hits([_old_a_exit], '_old_a_exit'), '回歸：a-exit 正文寫出兩類理由沒有抓到'
_old_b_ex3 = {'id': 'b-ex3', 'title': '長方形裡的直角：證明 △ABE∼△ECF', 'activity': {'type': 'numeric', 'prompt': '∠1＝35°', 'items': [{'prompt': '∠2＝？', 'answer': '55'}]}}
_old_b_error = {'id': 'b-error', 'body': '小華寫 ∠1＝∠3、∠B＝∠C，所以 △ABE∼△FCE', 'activity': {'type': 'canvas', 'prompt': '改正'}}
FORBID['_old_b_error'] = ['ABE∼△ECF']
_old_b_error['id'] = '_old_b_error'
assert _lesson_hits([_old_b_ex3, _old_b_error], '_old_b_error'), '回歸：b-ex3 標題印出 b-error 要改正的相似式沒有抓到'
assert _lesson_hits([{'id': 'b-ex3', 'activity': {'type': 'numeric', 'prompt': '例 3', 'items': [{'prompt': '∠3＝？ 度', 'answer': '35'}]}}, _old_b_error], 'b-ex3'), \
    '回歸：b-error 題幹給 ∠1＝∠3（b-ex3 的關鍵）沒有抓到'
_old_c_ex4 = {'id': 'c-ex4', 'body': '先證這一雙對邊平行，再證這一雙對邊相等', 'activity': {'type': 'single', 'prompt': '判別性質？', 'options': ['一雙對邊平行且相等', '兩雙對邊分別相等'], 'correct': [0]}}
assert _lesson_hits([_old_c_ex4], 'c-ex4'), '回歸：c-ex4 正文說出要選的判別性質沒有抓到'
_old_c_explore = {'id': 'c-explore', 'activity': {'type': 'manipulate', 'prompt': '拖 D', 'check': 'Dx==9'},
                  'interactive': {'shapes': [{'type': 'text', 'text': '平行四邊形！', 'show': 'Dx==9'}]}}
assert _lesson_hits([_old_c_explore], 'c-explore'), '回歸：show 條件等於操作判定沒有抓到'
_old_d_ex6 = {'id': 'd-ex6', 'activity': {'type': 'numeric', 'prompt': 'k＝3 時 a＝7，a²＝49', 'items': [{'prompt': '□＝？', 'answer': '24'}]}}
_old_d_retrieve = {'id': 'd-retrieve', 'activity': {'type': 'numeric', 'prompt': '直接寫出答案', 'items': [{'prompt': '$7^2$＝？', 'answer': '49'}]}}
FORBID['d-retrieve-old'] = ['7^2=49', 'a^2=49']
_old_d_retrieve['id'] = 'd-retrieve-old'
assert _lesson_hits([_old_d_ex6, _old_d_retrieve], 'd-retrieve-old'), '回歸：d-ex6 題幹給出 d-retrieve 的 49 沒有抓到'
_old_e_meta = {'id': 'lesson-meta', 'body': '例 8：a、b 為正數，a＞b，因為 a＋b＞0 且 a－b＞0，正數乘正數是正數'}
assert _lesson_hits([_old_e_meta, {'id': 'e-ex8', 'activity': {'type': 'single', 'prompt': '為什麼？', 'options': ['$a+b>0$ 且 $a-b>0$，正數乘正數是正數'], 'correct': [0]}}], 'e-ex8'), \
    '回歸：課程說明寫出 e-ex8 的理由沒有抓到'
assert tri_pairs('在 $\\triangle ABD$ 和 $\\triangle ACD$ 中') & tri_pairs('$\\triangle ABD\\cong\\triangle ACD$（SAS）'), '回歸：「在 △X 和 △Y 中」配對沒有抓到'
_bx = next(x for x in json.loads((ROOT / 'content/lessons/g9-3-1b.json').read_text(encoding='utf8'))['slides'] if x['id'] == 'b-explore')
_iv = initial_values(_bx['interactive'])
assert any('DE＝4.27' in t for t in _iv) and any('BG＝4.27' in t for t in _iv), f'回歸：b-explore 的操作初值（DE、BG 都是 4.27）沒有讀出來：{_iv}'
assert '求證' in FIGURES['ex2'] or 'DE＝BG' in FIGURES['ex2'], '回歸：例 2 截圖的求證文字要進入比對'
# 回歸（第 4 次複審）：d-sum 公布後的完整式子給出 d-mix 的正解（式子答案不能被「大小關係」規則排除）
_old_mix = {'id': 'd-mix', 'activity': {'type': 'multiple', 'prompt': '選出一定是奇數的式子', 'options': ['$(2m+1)(2n+1)$', '$2m+2n+1$'], 'correct': [0, 1]}}
_old_sum = {'id': 'd-sum', 'activity': {'type': 'single', 'explanation': '$(2m)+(2n+1)=2m+2n+1=2(m+n)+1$，是奇數'}}
assert any(hit(f, norm(newly_published(_old_sum))) for f in answer_facts(_old_mix)), '回歸：d-sum 公布後給出 d-mix 的式子答案沒有抓到'
for k in [k for k in FORBID if k.startswith(('_old', 'd-retrieve-old'))]:
    del FORBID[k]

def hw_all_items():
    out = []
    for l in LESSONS:
        d = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
        for s_ in d['slots']:
            for k, v in enumerate(s_['variants']):
                out.append((f'{l}:{s_["id"]}#{k}', v))
    return out


# ───────── 一、課堂 ─────────
dump = []
used_figs = set()
for l in LESSONS:
    lesson = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))
    w = ROOT / 'content/warmups' / f'{l}.json'
    meta = {'id': 'lesson-meta', 'title': lesson.get('title', ''), 'eyebrow': lesson.get('subject', ''),
            'body': lesson.get('description', ''), 'bullets': lesson.get('objectives', [])}
    raw = [meta] + (json.loads(w.read_text(encoding='utf8'))['slides'] if w.exists() else []) + lesson['slides']
    stu = [student_slide(s) for s in raw]
    vis_all = {s['id']: norm(visible(s)) for s in stu}
    for s in stu:
        for f in s.get('figures', []):
            nm = figure_name(f['src'])
            used_figs.add(nm)
            if nm not in FIGURES:
                fail(f'{l}:{s["id"]} 的截圖 {nm} 還沒有人工檢查紀錄（FIGURES）')
        dump.append(f'═══ {l}:{s["id"]}（{s.get("phase", "")}）\n{visible(s)}\n')
    for i, s in enumerate(raw):
        if not has_irs(s):
            continue
        facts = answer_facts(s)
        if s.get('phase') == '預測' and (s.get('activity') or {}).get('correct'):
            fail(f'P1 {l}:{s["id"]} 預測頁設了正解：作答時整堂的標題、截圖、操作初值、課程簡介都已送到學生端，預測頁一律只看分布')
        # L1
        for j, t in enumerate(stu):
            text = norm(visible(t, include_options=(i != j)))
            for f in facts:
                if hit(f, text):
                    key = (l, s['id'], t['id'], 'L1')
                    if not allowed(key):
                        fail(f'L1 {l}:{s["id"]} 的答案「{f[1]}」（{f[0]}）出現在 {t["id"]} 學生看得到的文字')
                    break
        # L2：答案的全等／相似式，兩個三角形在其他頁成對出現
        a = s.get('activity') or {}
        ans_pairs = set()
        for k in a.get('correct', []) if a.get('options') else []:
            ans_pairs |= tri_pairs(a['options'][k])
        for w_ in FORBID.get(s['id'], []):
            ans_pairs |= tri_pairs(w_)
        for j, t in enumerate(stu):
            common = ans_pairs & tri_pairs(visible(t, include_options=(i != j)))
            if common and not allowed((l, s['id'], t['id'], 'L2')):
                fail(f'L2 {l}:{s["id"]} 答案的三角形 {sorted(next(iter(common)))} 在 {t["id"]} 成對出現')
        # L3：公布後新增的文字給出之後各頁的答案
        pub = norm(newly_published(s))
        for t in raw[i + 1:]:
            if not has_irs(t) or t['id'] == s['id']:
                continue
            for f in answer_facts(t):
                if f[0] in ('數值', '全等式', '關鍵詞', '選項') and hit(f, pub) and not allowed((l, t['id'], s['id'], 'L3')):
                    fail(f'L3 {l}:{s["id"]} 公布後寫出 {t["id"]} 的答案「{f[1]}」')
                    break
        # L4：成功標準
        for c in (a.get('rubric') or {}).get('criteria', []):
            for text in [c.get('label', '')] + [lv.get('description', '') for lv in c.get('levels', [])]:
                if re.search(r'[A-Z]{2}|[=＝∠△≅∼²√]', text):
                    fail(f'L4 {l}:{s["id"]} 的成功標準「{text}」寫出數學內容')
                bad_words = [wd for wd in ('同一個', '反例', '等腰梯形', '箏形', '共用', '對頂角', '錯在', '結論當', '不同的字母', '同一個字母') if wd in text]
                if bad_words:
                    fail(f'L4 {l}:{s["id"]} 的成功標準「{text}」寫出解法用語「{bad_words[0]}」')
        # L5：show 條件
        chk = (a.get('check') or '').replace(' ', '')
        if chk:
            for t in stu:
                for sh in (t.get('interactive') or {}).get('shapes', []):
                    if str(sh.get('show', '')).replace(' ', '') == chk:
                        fail(f'L5 {l}:{t["id"]} 的圖形 show「{sh["show"]}」等於 {s["id"]} 的操作判定')

for k in sorted(set(ALLOW) - used_allow):
    fail(f'ALLOW 有一筆沒有用到（資料已改，請刪掉）：{k}')
# 資料夾裡的每一個檔都要被課程引用：沒有引用的截圖部署時仍會上傳，學生用網址就拿得到（第 4 次複審）
asset_dir = ROOT / 'public/lesson-assets/g9-3-1'
for f_ in sorted(asset_dir.iterdir()) if asset_dir.exists() else []:
    if f_.stem not in used_figs:
        fail(f'A1 public/lesson-assets/g9-3-1/{f_.name} 沒有被任何一頁引用（撤下的截圖要刪掉，需要時由 crop 腳本重製）')
_boxes = json.loads((ROOT / 'scripts/textbook-crops/g9-3-1-boxes.json').read_text(encoding='utf8'))
for k_ in sorted(set(_boxes) - used_figs):
    fail(f'A1 scripts/textbook-crops/g9-3-1-boxes.json 的 {k_} 沒有被引用（重跑 crop 腳本會把它放回資料夾）')
assert 'analysis' not in used_figs and 'parity-table' not in used_figs  # 回歸：撤下的解答截圖若還在資料夾，A1 會報錯
unused = sorted(set(FIGURES) - used_figs)
if unused:
    notes.append(f'FIGURES 有 {len(unused)} 筆沒有被引用：{unused}')

# L6（第 5 次複審）：教師流程在作答前請學生量角，而下一個 IRS 正是問角度
def measure_before(notes, next_prompts):
    return '量' in notes and '公布後' not in notes.split('量')[0][-30:] and not re.search(r'不量|公布後[^。]*量', notes) and any('∠' in q and '度' in q for q in next_prompts)


for l in LESSONS:
    sl = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    for i, s_ in enumerate(sl):
        nxt = next((t for t in sl[i + 1:] if (t.get('activity') or {}).get('type') in ('numeric', 'single')), None)
        if not nxt:
            continue
        qs = [it['prompt'] for it in (nxt['activity'].get('items') or [])] + [nxt['activity'].get('prompt', '')]
        if measure_before(s_.get('notes', ''), qs):
            fail(f'L6 {l}:{s_["id"]} 的教師流程在 {nxt["id"]} 作答前請學生量角，量到的就是答案')
assert measure_before('摺完先讓學生量 △BCE 的三個角，但先不說量到幾度；例 5 的 IRS 公布後，再追問', ['∠EBQ＝？ 度']), '回歸：c-fold 先量角沒有抓到'

# ───────── 二、課後檢核（同卷）─────────
quiz_items = []
for l in LESSONS:
    qz = json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))
    for s in qz['slots']:
        for k, v in enumerate(s['variants']):
            quiz_items.append((f'{l}:{s["id"]}#{k}', f'{l}:{s["id"]}', v))


def fig_text(svg):
    return ' '.join(re.findall(r'>([^<>]+)</text>', svg or ''))


def quiz_facts(v):
    o = v['options'][v['answer']]
    n = norm(o)
    out = []
    core = re.sub(r'\(.*?\)$', '', n)
    if n not in GENERIC and core not in GENERIC and len(n) >= 4 and not re.fullmatch(r'[-0-9./√°]+', n) and not RELATION.match(n):
        out.append(('選項', n))
    if n in GENERIC or core in GENERIC:
        out += reason_facts(v['stem'], core)
        out += [('全等式＋性質', '△%s%s△%s(%s' % (r + (core,))) for r in tri_rels(v['stem'])]
    if re.search(r'哪兩個三角形|相似式|全等式|寫法正確|對應頂點', v['stem']):
        out += [('全等式', '△%s%s△%s' % r) for r in tri_rels(o)]
        out += [('三角形配對', '△%s和△%s' % tuple(sorted(p))) for p in tri_pairs(o)]
    return out


def shared_option_fact(v):
    """四個選項共同透露的事（第 3 次複審）：展開題的選項全部是 2(…)＋1（或全部是 2(…)），
    不必選對就知道題幹的乘積一定是奇數（偶數）。回傳「奇數×奇數一定是奇數」這種敘述（正規化），沒有就回傳 None。"""
    ops = [norm(o) for o in v['options']]
    if all(re.fullmatch(r'2\(.+\)\+1', o) for o in ops):
        res = '奇數'
    elif all(re.fullmatch(r'2\(.+\)', o) for o in ops):
        res = '偶數'
    else:
        return None
    m_ = re.search(r'\$([^$]+)\$展開後', norm(v['stem']).replace('$', '$'))
    tex = re.search(r'\$([^$]*\)[^$]*)\$\s*展開後', v['stem'])
    if not tex:
        return None
    facs = re.findall(r'\(([^()]+)\)|(2[a-z])', tex.group(1).replace('\\times', ''))
    kinds = []
    for a_, b_ in facs:
        f = a_ or b_
        kinds.append('奇數' if re.search(r'[+-]\d+$', f) and int(re.search(r'(\d+)$', f).group(1)) % 2 == 1 else '偶數')
    if len(kinds) != 2:
        return None
    return norm(f'{kinds[0]}×{kinds[1]}一定是{res}')


q_pairs = 0
for (ka, sa, va), (kb, sb, vb) in combinations(quiz_items, 2):
    if sa == sb:
        continue  # 同一個題位的變式不會同卷
    q_pairs += 1
    for (k1, v1), (k2, v2) in (((ka, va), (kb, vb)), ((kb, vb), (ka, va))):
        text = norm(v2['stem'] + ' ' + fig_text(v2.get('figure')))
        for f in quiz_facts(v1):
            if hit(f, text):
                fail(f'Q1 課後檢核 {k1} 的正解「{f[1]}」出現在可同卷的 {k2} 題幹')
                break
        sh = shared_option_fact(v2)
        if sh and norm(v1['options'][v1['answer']]) == sh:
            fail(f'Q2 課後檢核 {k2} 的四個選項都是同一種形式，透露「{sh}」，正是可同卷的 {k1} 的正解')
# 回歸（第 3 次複審）：舊 q7-1 的四個選項都是 2(…)＋1，透露 q3-3 的「奇數×奇數一定是奇數」
_old_q71 = {'stem': r'$m$、$n$ 是整數，$(2m+1)(2n+1)$ 展開後可以寫成？', 'options': ['$2(2mn+m+n)+1$', '$2(2mn+m+n+1)+1$', '$2(4mn+2m+2n)+1$', '$2(2mn+n)+1$'], 'answer': 0}
assert shared_option_fact(_old_q71) == norm('奇數×奇數一定是奇數'), f'回歸：選項共同透露奇×奇沒有抓到：{shared_option_fact(_old_q71)}'
# 回歸：Codex 複審點名的 d 檢核 q10-3 → q4-2、q4-2 → q3-1（用當時的寫法）
_q42 = {'stem': '要證明「一個偶數加一個奇數是奇數」，第一步怎麼假設？', 'options': ['設 $a=2m$、$b=2n+1$（$m$、$n$ 是整數）', '設 $a=2m$、$b=2m+1$'], 'answer': 0}
_q103 = {'stem': '小安證明「偶數加奇數是奇數」：\n① 設 $a=2m$、$b=2n+1$（$m$、$n$ 是整數）\n② $a+b=2(m+n)+1$\n③ 所以 $a+b$ 是偶數'}
assert any(hit(f, norm(_q103['stem'])) for f in quiz_facts(_q42)), '回歸：d 檢核 q10-3 → q4-2 沒有抓到'
_q31 = {'stem': '下列哪一個敘述正確？', 'options': ['一個偶數加一個奇數是奇數', '兩個奇數的和是奇數'], 'answer': 0}
assert any(hit(f, norm(_q42['stem'])) for f in quiz_facts(_q31)), '回歸：d 檢核 q4-2 → q3-1 沒有抓到'

_q31b = {'stem': '證明時寫「在 $\\triangle ABD$ 和 $\\triangle ACD$ 中，$\\overline{AD}=\\overline{AD}$」，這一行的理由是？', 'options': ['共用邊', '共用角'], 'answer': 0}
_q51b = {'stem': '下面幾行應該依什麼順序寫？\n①$\\overline{BD}=\\overline{CD}$　③$\\overline{AD}=\\overline{AD}$（共用邊）'}
assert any(hit(f, norm(_q51b['stem'])) for f in quiz_facts(_q31b)), '回歸：檢核 q5-1 的排序列印出 q3-1 的理由沒有抓到'

# Q3、Q4（第 6 次複審）：課後檢核與魔王題的正解，不能已經寫在課堂任何地方（選項、公布後的解析與步驟、教師備註）
def lesson_all_text(l):
    sl = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    return [norm(visible(student_slide(s_)) + ' ' + ' '.join((s_.get('activity') or {}).get('options', [])) + ' ' + newly_published(s_) + ' ' + s_.get('notes', '')) for s_ in sl]


ALL_LESSON_TEXT = {l: lesson_all_text(l) for l in LESSONS}
raid = json.loads((ROOT / 'content/raids/g9-3-1e.json').read_text(encoding='utf8'))
scored = [(k, v) for k, _, v in quiz_items] + [(f'魔王 {v["id"]}', v) for pool in raid['pools'].values() for v in pool if v.get('options')]


def assigns(text):
    return set(re.findall(r'([a-z])=(-?\d+)(?![a-z0-9.])', norm(text)))


for k_, v_ in scored:
    lid = re.search(r'g9-3-1[a-e]', k_)
    lessons_ = [lid.group(0)] if lid else LESSONS
    texts = [t for l in lessons_ for t in ALL_LESSON_TEXT[l]]
    for f in [x for x in quiz_facts(v_) if x[0] in ('等式＋理由', '全等式＋性質')]:
        if any(hit(f, t) for t in texts):
            fail(f'Q3 {k_} 的正解「{f[1]}」已經寫在課堂（選項、解析或備註），可以照抄')
            break
    want = assigns(v_['stem']) | assigns(v_['options'][v_['answer']])
    if len(want) >= 2 and any(want <= assigns(t) for t in texts):
        fail(f'Q4 {k_} 的答案 {sorted(want)} 整組出現在課堂（含教師備註）')
# Q5（第 7 次複審）：問「哪兩個三角形」「哪一個相似式」的計分題，正解的三角形配對／相似式不能已經在課堂出現
# （含截圖文字、公布後的步驟、錯誤分析的原稿與訂正）。a-error 列出 △AEC、△BED，檢核 q4-1 只要選這一對；
# b-ex3 最後一步、ex3-practice.png 印出 q9-1、q9-2 的完整相似式。
Q5_KINDS = ('全等式', '三角形配對')
for k_, v_ in scored:
    lid = re.search(r'g9-3-1[a-e]', k_)
    texts = [t for l in ([lid.group(0)] if lid else LESSONS) for t in ALL_LESSON_TEXT[l]]
    for f in [x for x in quiz_facts(v_) if x[0] in Q5_KINDS]:
        if any(hit(f, t) for t in texts):
            fail(f'Q5 {k_} 的正解「{f[1]}」已經在課堂出現（含截圖、公布後步驟、錯誤分析），可以照抄')
            break
_old_q41 = {'stem': '如圖，$\\overline{AB}$ 與 $\\overline{CD}$ 互相平分於 $E$。要證明 $\\overline{AC}=\\overline{BD}$，可以先證明哪兩個三角形全等？', 'options': ['$\\triangle AEC$ 和 $\\triangle BED$', '$\\triangle AEC$ 和 $\\triangle CED$'], 'answer': 0}
assert any(hit(f, t) for f in quiz_facts(_old_q41) if f[0] in Q5_KINDS for t in ALL_LESSON_TEXT['g9-3-1a']), '回歸（第 7 次複審）：a 檢核舊 q4-1 照抄 a-error 的三角形配對沒有抓到'
_old_q91 = {'stem': '如圖（課本例 3），長方形 $ABCD$ 中 $\\angle AEF=90^\\circ$。下列哪一個相似式的寫法正確？', 'options': ['$\\triangle ABE\\sim\\triangle ECF$', '$\\triangle ABE\\sim\\triangle FCE$'], 'answer': 0}
assert any(hit(f, t) for f in quiz_facts(_old_q91) if f[0] in Q5_KINDS for t in ALL_LESSON_TEXT['g9-3-1b']), '回歸（第 7 次複審）：b 檢核舊 q9-1 照抄 b-ex3 的相似式沒有抓到'
_old_q92 = {'stem': '如圖（課本 p.137 隨堂），正 $\\triangle ABC$ 中 $\\angle APQ=60^\\circ$。下列哪一個相似式的寫法正確？', 'options': ['$\\triangle ABP\\sim\\triangle PCQ$', '$\\triangle ABP\\sim\\triangle QCP$'], 'answer': 0}
assert any(hit(f, t) for f in quiz_facts(_old_q92) if f[0] in Q5_KINDS for t in ALL_LESSON_TEXT['g9-3-1b']), '回歸（第 7 次複審）：b 檢核舊 q9-2 照抄隨堂截圖的相似式沒有抓到'

# Q6（第 7 次複審）：計分題的正解選項（夠具體的式子）不能已經寫在同一堂課堂任何地方。
# d-ex6 題幹印 2(2k²＋2k)＋1，正是舊 q5-1 要選的；e-ex7-practice 印 (k＋2)²－k²＝4(k＋1)，正是舊 q3-1 要選的。
def opt_fact(v):
    n = norm(v['options'][v['answer']])
    # 只比夠具體的代數式（含字母與括號），避免「不一定」「共用邊」這類一般字詞誤判
    return n if re.search(r'[a-z]', n) and '(' in n and len(n) >= 6 and not re.search(r'[一-鿿]', n) else None


for k_, v_ in scored:
    f = opt_fact(v_)
    if not f:
        continue
    lid = re.search(r'g9-3-1[a-e]', k_)
    if any(f in t for l in ([lid.group(0)] if lid else LESSONS) for t in ALL_LESSON_TEXT[l]):
        fail(f'Q6 {k_} 的正解選項「{f}」已經寫在課堂，可以照抄')
assert opt_fact({'options': ['$2(2k^2+2k)+1$'], 'answer': 0}) in ' '.join(ALL_LESSON_TEXT['g9-3-1d']), '回歸（第 7 次複審）：d 檢核舊 q5-1 照抄例 6 題幹沒有抓到'
assert opt_fact({'options': ['$4(k+1)$'], 'answer': 0}) is None or opt_fact({'options': ['$4(k+1)$'], 'answer': 0}) in ' '.join(ALL_LESSON_TEXT['g9-3-1e']), '回歸（第 7 次複審）：e 檢核舊 q3-1 照抄隨堂沒有抓到'

# D1（第 7 次複審）：課堂演示／出場券規準用過的「具體數字實例」，不能是後續計分題（檢核、作業、魔王）問的同一個實例。
# 課堂用過的邊長：c-fold 4、c-ex5-practice 示範 6、c-exit 26。摺紙（例 5）的實例由邊長決定：邊長 s → BQ＝s/2、BE＝s、QE＝(√3/2)s，課堂公布任何一個就等於給了答案。
DERIVE = {
    'fold': (re.compile(r'摺'), re.compile(r'邊長\$?(\d+)\$?(?:的正方形|正方形)')),
}


def derive_keys(kind, text):
    ctx, num = DERIVE[kind]
    return set(num.findall(text)) if ctx.search(text) else set()


lesson_fold = set()
for t in ALL_LESSON_TEXT['g9-3-1c']:
    lesson_fold |= derive_keys('fold', t)
scored_all = scored + [(f'作業 {k}', v) for k, v in hw_all_items()]
for k_, v_ in scored_all:
    both = derive_keys('fold', norm(v_['stem'])) & lesson_fold
    if both:
        fail(f'D1 {k_} 的摺紙邊長 {sorted(both)} 已在課堂演示或出場券規準算完（BQ、BE、QE 都公布了）')
assert {'10'} <= derive_keys('fold', norm('如果改用邊長 10 的正方形色紙照同樣的步驟摺')), '回歸（第 7 次複審）：c-exit 邊長 10 的實例沒有抓到'
print(f'・D1 課堂用過的摺紙邊長：{sorted(lesson_fold, key=int)}')

# ───────── 第 8 次複審新增 ─────────
LESSON_SLIDES = {l: json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides'] for l in LESSONS}


def lesson_of(k_):
    m_ = re.search(r'g9-3-1[a-e]', k_)
    return [m_.group(0)] if m_ else LESSONS


# O1：排序題的正確順序（每一行的式子依序）已在課堂某一頁出現（a-write 公布後逐行列出 AD＝AD → 全等 → BD＝CD）
def order_steps(v):
    if '順序' not in v['stem'] or not re.fullmatch(r'[①②③④](→[①②③④])+', v['options'][v['answer']]):
        return None
    listing = v['stem'].split('\n')[-1]
    parts = re.split(r'([①②③④])', listing)
    st = {parts[i_]: norm(re.sub(r'（[^）]*）', '', parts[i_ + 1])) for i_ in range(1, len(parts) - 1, 2)}
    return [st[c] for c in v['options'][v['answer']].split('→')]


def in_order(steps, text):
    pos = 0
    for st_ in steps:
        j_ = text.find(st_, pos)
        if j_ < 0:
            return False
        pos = j_ + len(st_)
    return True


for k_, v_ in scored:
    steps_ = order_steps(v_)
    if steps_ and any(in_order(steps_, t) for l in lesson_of(k_) for t in ALL_LESSON_TEXT[l]):
        fail(f'O1 {k_} 的正確順序 {steps_} 已在課堂依序寫出')
_old_q51 = {'stem': '如圖，等腰 $\\triangle ABC$ 中，$\\overline{AD}$ 平分 $\\angle BAC$。寫證明時，每一行用到的事要先寫出來，下面幾行應該依什麼順序寫？\n①$\\overline{BD}=\\overline{CD}$　②$\\triangle ABD\\cong\\triangle ACD$　③$\\overline{AD}=\\overline{AD}$', 'options': ['③→②→①', '②→③→①'], 'answer': 0}
assert any(in_order(order_steps(_old_q51), t) for t in ALL_LESSON_TEXT['g9-3-1a']), '回歸（第 8 次複審）：a 檢核舊 q5-1 照抄 a-write 的順序沒有抓到'

# D2：兩個正方形（例 2）的實例由兩個邊長決定；課堂操作頁公布過的（大、小）邊長組合，不能是計分題的實例
def sq_pairs_lesson(t):
    big = re.findall(r'大正方形邊長(\d+)', t)
    small = re.findall(r'小正方形(?:的)?邊長(?:是)?(\d+)', t)
    return {(b_, s_) for b_ in big for s_ in small}


def sq_pair_item(stem):
    m_ = re.search(r'正方形ABCD的邊長(\d+),正方形AEFG的邊長(\d+)', norm(stem))
    return (m_.group(1), m_.group(2)) if m_ else None


lesson_sq = set().union(*[sq_pairs_lesson(t) for t in ALL_LESSON_TEXT['g9-3-1b']])
for k_, v_ in scored + [(f'作業 {k}', v) for k, v in hw_all_items()]:
    pr = sq_pair_item(v_['stem'])
    if pr and pr in lesson_sq:
        fail(f'D2 {k_} 的兩個正方形邊長 {pr} 已在課堂操作頁公布答案')
assert ('4', '3') in sq_pairs_lesson(norm('拖橘點 E（大正方形邊長 4）。小正方形邊長 3 時 BG＝5')), '回歸（第 8 次複審）：b 檢核舊 q2-1（4、3）沒有抓到'


# A2／H7：計分題要的角度（選項或作業答案）已在同一堂寫成「∠XYZ＝…＝N°」
def angle_taught(name, val, texts):
    pat = re.compile(rf'∠{name}=[^,。;:]*?(?<![0-9.]){val}°')
    return any(pat.search(t) for t in texts)


def asked_angle(v):
    o = norm(v['options'][v['answer']]) if v.get('options') else norm(v.get('answer', ''))
    m_ = re.search(r'∠([A-Z]{3})應該是[^°]*?(\d+)°$', o)
    if m_:
        return m_.group(1), m_.group(2)
    m_ = re.search(r'求∠([A-Z]{3})', norm(v['stem']))
    a_ = re.fullmatch(r'(\d+)°', o)
    return (m_.group(1), a_.group(1)) if m_ and a_ else None


for k_, v_ in scored + [(f'作業 {k}', v) for k, v in hw_all_items()]:
    aa = asked_angle(v_)
    if aa and angle_taught(*aa, [t for l in lesson_of(k_) for t in ALL_LESSON_TEXT[l]]):
        fail(f'A2 {k_} 要的 ∠{aa[0]}＝{aa[1]}° 已在課堂寫出')
assert angle_taught('BAE', '120', ALL_LESSON_TEXT['g9-3-1b']) and asked_angle({'stem': '', 'options': ['第②步：$\\angle BAE$ 應該是 $120^\\circ$'], 'answer': 0}) == ('BAE', '120'), '回歸（第 8 次複審）：b 檢核舊 q10-3 沒有抓到'
assert angle_taught('EBR', '30', ALL_LESSON_TEXT['g9-3-1c']) and asked_angle({'stem': '如圖，求 $\\angle EBR$，並寫出理由。', 'answer': '$30^\\circ$'}) == ('EBR', '30'), '回歸（第 8 次複審）：c 作業舊 q7-4 沒有抓到'

# F1：找錯題的說法（「…」）和課堂錯誤分析頁是同一個說法：公布的原稿與訂正可以直接照抄
ERR_CLAIMS = {}
for l in LESSONS:
    for s_ in LESSON_SLIDES[l]:
        if s_.get('phase') == '錯誤分析':
            for c_ in re.findall(r'「([^「」]{6,})」', ' '.join([s_.get('title', ''), s_.get('body', ''), (s_.get('activity') or {}).get('prompt', '')])):
                ERR_CLAIMS.setdefault(l, set()).add(norm(c_))
for k_, v_ in scored + [(f'作業 {k}', v) for k, v in hw_all_items()]:
    m_ = re.search(r'證明「([^」]+)」', v_['stem'])
    if m_ and any(norm(m_.group(1)) in ERR_CLAIMS.get(l, set()) for l in lesson_of(k_)):
        fail(f'F1 {k_} 的找錯說法「{m_.group(1)}」就是課堂錯誤分析頁的說法，公布的訂正可以照抄')
assert norm('兩個奇數的和是偶數') in ERR_CLAIMS.get('g9-3-1d', set()) or any('兩個奇數的和是偶數' in norm(s_.get('title', '')) for s_ in LESSON_SLIDES['g9-3-1d']), '回歸（第 8 次複審）：d 舊 q10-1 的說法沒有抓到'

# H8：作業題幹的相似／全等式（兩個以上）整組出現在同一堂的某一頁（e 作業舊 q10-1 原樣重出 e-error）
for k_, v_ in hw_all_items():
    rels = set(tri_rels(norm(v_['stem'])))
    if len(rels) >= 2 and any(rels <= set(tri_rels(t)) for t in ALL_LESSON_TEXT[k_.split(':')[0]]):
        fail(f'H8 作業 {k_} 題幹的 {sorted(rels)} 整組出現在課堂同一頁')
assert len(set(tri_rels(norm('小翊說 △AOD∼△BOC（SAS），小妍說 △AOB∼△COD（SAS）')))) == 2 and any(set(tri_rels(norm('小翊說 △AOD∼△BOC（SAS），小妍說 △AOB∼△COD（SAS）'))) <= set(tri_rels(t)) for t in ALL_LESSON_TEXT['g9-3-1e']), '回歸（第 8 次複審）：e 作業舊 q10-1 沒有抓到'

def e1_bad(vx, vy):
    """兩個變式共用同一段解析，而解析只寫到 vx 的正解、沒寫到 vy 的正解（一般性的解析不算）。"""
    if vx['explanation'] != vy['explanation']:
        return False
    ex_ = norm(vx['explanation']).replace('是', '')
    ax, ay = (norm(v['options'][v['answer']]).replace('是', '') for v in (vx, vy))
    return ax != ay and ax in ex_ and ay not in ex_


_e1x = {'explanation': '頂角 60° 的等腰三角形：兩底角 60°。', 'options': ['頂角是 60° 的等腰三角形'], 'answer': 0}
_e1y = {'explanation': '頂角 60° 的等腰三角形：兩底角 60°。', 'options': ['三個角都相等的三角形'], 'answer': 0}
assert e1_bad(_e1x, _e1y), '回歸（第 8 次複審）：c 檢核舊 q9-2 沿用 q9-1 的解析沒有抓到'


# E1：同一題位的變式，正解不同卻共用同一段解析（c 檢核 q9-2、q9-3 沿用頂角 60° 的解析）
for l in LESSONS:
    for s_ in json.loads((ROOT / 'content/quizzes' / f'{l}.json').read_text(encoding='utf8'))['slots']:
        vs = s_['variants']
        for x_, y_ in combinations(range(len(vs)), 2):
            if e1_bad(vs[x_], vs[y_]) or e1_bad(vs[y_], vs[x_]):
                fail(f'E1 {l}:{s_["id"]}#{x_} 和 #{y_} 共用一段只解釋其中一題正解的解析')

assert any(hit(f, norm('若要用SAS證明…還缺哪一組相等的邊？AD＝AD（共用邊）')) for f in quiz_facts({'stem': '證明時寫「在 △ABD 和 △ACD 中，$\\overline{AD}=\\overline{AD}$」，這一行直接引用的理由是？', 'options': ['共用邊', '共用角'], 'answer': 0})), '回歸：檢核 q3-1 抄課堂 a-analyze 選項沒有抓到'
assert assigns('下列哪一組是反例？ $a=-1$、$b=-2$') <= assigns(norm('a＝－1、b＝－2 時 a＞b，但 a²＝1＜b²＝4')), '回歸：檢核 q6-1 用課堂備註的反例沒有抓到'

# L7（第 6 次複審）：有 IRS 的頁，作答前就看得到待證的結論（標題、截圖文字、第 0 步），可以倒填
GOAL = re.compile(r'證明\s*(?:\$?\\triangle|△)[A-Z]{3}\s*(?:\$?\\sim|∼|～|≅|\\cong)|證明\s*(?:\$?\\triangle|△)\s*[A-Z]{3}\$?\s*(?:是|為)正三角形|(?:\$?\\triangle|△)[A-Z]{3}\$?\s*(?:即為所求|是正三角形)')


def goal_shown(s_):
    if not (s_.get('activity') or {}).get('type') in ('numeric', 'single', 'multiple'):
        return None
    st = student_slide(s_)
    txt = ' '.join([st.get('title', ''), st.get('body', '')] + [FIGURES.get(figure_name(f['src']), '') for f in st.get('figures', [])]
                   + [str(sh.get('text', '')) for sh in (st.get('interactive') or {}).get('shapes', [])])
    m = GOAL.search(txt)
    return m.group(0) if m else None


for l in LESSONS:
    for s_ in json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']:
        g = goal_shown(s_)
        if g:
            fail(f'L7 {l}:{s_["id"]} 作答前就看得到待證的結論「{g}」（標題、截圖或第 0 步），可以倒填 IRS')
assert goal_shown({'id': 'b-ex3', 'title': '長方形裡的直角：證明 △ABE∼△ECF', 'activity': {'type': 'numeric', 'items': [{'prompt': '∠3＝？'}]}}), '回歸：b-ex3 標題印出待證相似式沒有抓到'
assert goal_shown({'id': 'c-ex5', 'title': '證明 △BCE 是正三角形', 'activity': {'type': 'numeric', 'items': [{'prompt': '∠EBQ＝？'}]}}), '回歸：c-ex5 標題印出待證結論沒有抓到'

# ───────── 三、回家作業 ─────────
tags = json.loads((ROOT / 'scripts/lessons-src/g9-3-1-hwtags.json').read_text(encoding='utf8'))
hw = {}
for l in LESSONS:
    d = json.loads((ROOT / 'content/homework' / f'{l}.json').read_text(encoding='utf8'))
    for s in d['slots']:
        for k, v in enumerate(s['variants']):
            hw[f'{l}:{s["id"]}#{k}'] = v
if set(hw) != set(tags):
    fail(f'H0 事實標記和題庫對不上：缺 {sorted(set(hw) - set(tags))[:5]}，多 {sorted(set(tags) - set(hw))[:5]}')


def h_conflicts(A, B):
    return sorted(set(A['ask']) & set(B['give'])) + sorted(set(B['ask']) & set(A['give']))


h_pairs = h_diffcfg = h_same = 0
for ka, kb in combinations(sorted(hw), 2):
    A, B = tags[ka], tags[kb]
    h_pairs += 1
    c = h_conflicts(A, B)
    if c:
        fail(f'H1 回家作業 {ka} 和 {kb} 互給答案（{c[0]}）')
    if ka.split('#')[0] == kb.split('#')[0] and set(A['ask']) & set(B['ask']):
        h_same += 1
    if ka.split('#')[0] != kb.split('#')[0]:
        d = sorted(t for t in set(A['ask']) & set(B['ask']) if not t.startswith(('pair:', 'step:')))
        if d:
            fail(f'H2 回家作業 {ka} 和 {kb} 兩個題位問同一件事（{d[0]}）')
    # H3：答案的全等／相似式在另一題題幹成對出現
    for (k1, T1), (k2, T2) in (((ka, A), (kb, B)), ((kb, B), (ka, A))):
        common = tri_pairs(hw[k1]['answer']) & tri_pairs(hw[k2]['stem'] + ' ' + fig_text(hw[k2].get('figure')))
        if common:
            if T1['cfg'] == T2['cfg']:
                fail(f'H3 回家作業 {k1} 答案的三角形 {sorted(next(iter(common)))} 在同一個圖形的 {k2} 題幹成對出現')
            else:
                h_diffcfg += 1
# H4（第 4 次複審）：同卷可直接搬用的證明步驟——兩題題幹裡的二次以上式子只差一個常數
# （例如一題要證 a² 是奇數，另一題印出 a²＋1＝4k²＋4k＋2，減 1 就是前一題的關鍵展開）
from sympy import Poly, expand as _expand, sympify as _sympify, symbols as _symbols  # noqa: E402
_SYM = {c: _symbols(c, integer=True) for c in 'akmnp'}


def stem_polys(stem):
    out = set()
    for chunk in re.findall(r'\$([^$]+)\$', stem):
        t = chunk.replace('\\times', '*').replace('^', '**').replace('{', '(').replace('}', ')')
        if re.search(r'[^0-9a-z+\-*/()=\s.]', t):
            continue
        for side in t.split('='):
            side = re.sub(r'(\d)\s*([a-z(])', r'\1*\2', side.strip())
            side = re.sub(r'\)\s*([a-z(\d])', r')*\1', side)
            side = re.sub(r'([a-z])\(', r'\1*(', side)
            try:
                e = _expand(_sympify(side, locals=_SYM))
            except Exception:
                continue
            fs = e.free_symbols
            if len(fs) == 1 and Poly(e, *fs).total_degree() >= 2:
                out.add(e)
    return out


def const_diff(stem_a, stem_b):
    """兩題題幹中的式子，用同一個字母改寫後只差一個非 0 常數（含「a＝2k＋1」代入）。"""
    def forms(stem):
        es = stem_polys(stem)
        k_ = _SYM['k']
        if re.search(r'a=2k\+1', stem.replace(' ', '')) or '任意一個奇數' in stem:
            es |= {_expand(e.subs(_SYM['a'], 2 * k_ + 1)) for e in es if _SYM['a'] in e.free_symbols}
            es |= {_expand((2 * k_ + 1) ** 2)} if 'a^2' in stem.replace(' ', '') else set()
        return es
    for x in forms(stem_a):
        for y in forms(stem_b):
            d = _expand(x - y)
            if d.is_number and d != 0 and x.free_symbols == y.free_symbols:
                return x, y
    # 第 6 次複審：兩題的式子展開後完全一樣（寫法不同），一題的結論就是另一題的結論
    xs, ys = stem_exprs(stem_a), stem_exprs(stem_b)
    for (tx, x) in xs:
        for (ty, y) in ys:
            if tx != ty and x.free_symbols == y.free_symbols and _expand(x - y) == 0:
                return x, y
    return None


def stem_exprs(stem):
    """題幹裡要證或已知的單一字母式子（一次以上），保留原寫法，用來比對「寫法不同、展開相同」。"""
    out = []
    for chunk in re.findall(r'\$([^$]+)\$', stem):
        t = chunk.replace('\\times', '*').replace('^', '**').replace('{', '(').replace('}', ')')
        if re.search(r'[^0-9a-z+\-*/()\s.]', t) or not re.search(r'[a-z]', t):
            continue
        u = re.sub(r'(\d)\s*([a-z(])', r'\1*\2', t)
        u = re.sub(r'\)\s*([a-z(\d])', r')*\1', u)
        u = re.sub(r'([a-z])\(', r'\1*(', u)
        try:
            e = _expand(_sympify(u, locals=_SYM))
        except Exception:
            continue
        if len(e.free_symbols) == 1 and not e.is_number and len(t.replace(' ', '')) > 2:
            out.append((t.replace(' ', ''), e))
    return out


SQD = re.compile(r'\((\d*)k([+-]\d+)?\)\^2-\(?(\d*)k([+-]\d+)?\)?\^2')


def sqdiff_keys(stem):
    """(ck＋a)²－(ck＋b)² 的「平移類別」：k → k＋t 只會讓 a、b 同時加 ct，所以 (c, a－b, a mod c) 相同的兩個式子化簡步驟完全一樣。"""
    out = {}
    for m in SQD.finditer(stem.replace(' ', '')):
        c1, a_, c2, b_ = m.groups()
        c1, c2 = int(c1 or 1), int(c2 or 1)
        if c1 != c2:
            continue
        a_, b_ = int(a_ or 0), int(b_ or 0)
        out[(c1, a_ - b_, a_ % c1)] = m.group(0)
    return out


def shift_equiv(stem_a, stem_b):
    """第 7 次複審：兩題的平方差只差一個平移（k → k＋t），例如 (k＋5)²－(k－1)² 與 (k＋6)²－k²，一題的化簡可以直接搬到另一題。"""
    ka_, kb_ = sqdiff_keys(stem_a), sqdiff_keys(stem_b)
    for key in ka_:
        if key in kb_ and ka_[key] != kb_[key]:
            return ka_[key], kb_[key]
    return None


h_const = 0
for ka, kb in combinations(sorted(hw), 2):
    if ka.split(':')[0] == kb.split(':')[0]:  # 第 8 次複審：同題位也比（答錯補題時可能同卷）
        se = shift_equiv(hw[ka]['stem'], hw[kb]['stem'])
        if se:
            h_const += 1
            fail(f'H4 回家作業 {ka} 和 {kb} 的式子只差一個平移（{se[0]} 和 {se[1]}），化簡的結果可以直接搬過去')
    if ka.split(':')[0] != kb.split(':')[0]:
        continue  # 只比同一堂（代數式都在 d、e 堂；整節派題也會抽到，但不同堂的式子字母不同）
    cd = const_diff(hw[ka]['stem'], hw[kb]['stem'])
    if cd:
        h_const += 1
        fail(f'H4 回家作業 {ka} 和 {kb} 的題幹式子只差一個常數（{cd[0]} 和 {cd[1]}），一題印出的步驟可以直接搬到另一題')
assert const_diff('已知 $a$ 是任意一個奇數，證明 $a^2$ 也是奇數。', '① 設 $a=2k+1$\n② $a^2+1=4k^2+4k+2=2(2k^2+2k+1)$'), '回歸：d 作業 q5-1 與舊 q10-3 只差一個常數沒有抓到'
assert const_diff('已知 $n$ 是整數，證明 $n(n+1)$ 一定是偶數。', '已知 $n$ 是整數，證明 $n^2+n+1$ 一定是奇數。'), '回歸（第 5 次複審）：d 作業 q9-2 印出 q9-3 要用的結論沒有抓到'
assert shift_equiv('證明 $(k+6)^2-k^2$ 是 12 的倍數', '證明 $(k+5)^2-(k-1)^2$ 是 12 的倍數'), '回歸（第 7 次複審）：e 作業 q3-5／q9-5 只差平移沒有抓到'
assert const_diff('已知 $n$ 是整數，證明 $n+(n+1)$ 一定是奇數。', '已知 $n$ 是整數，證明 $(n+1)^2-n^2$ 一定是奇數。'), '回歸（第 6 次複審）：d 作業 q9-1／q9-4 展開相同沒有抓到'

# H6（第 5 次複審）：作業的參考答案（數值指定）整組出現在同一堂課堂的文字裡（含教師備註，老師會照著講）
lesson_text = {}
for l in LESSONS:
    sl = json.loads((ROOT / 'content/lessons' / f'{l}.json').read_text(encoding='utf8'))['slides']
    lesson_text[l] = [norm(' '.join([s_.get('body', ''), s_.get('notes', ''), (s_.get('activity') or {}).get('explanation', ''), (s_.get('activity') or {}).get('prompt', '')]
                                    + [str(sh.get('text', '')) for sh in (s_.get('interactive') or {}).get('shapes', [])])) for s_ in sl]


def assign_set(text):
    return set(re.findall(r'([a-z])=(-?\d+)(?![a-z0-9.])', norm(text).replace('－', '-')))


def taught_answer(stem, answer, texts):
    want = assign_set(stem) | assign_set(answer)
    if len(want) < 2:
        return None
    for t in texts:
        if want <= assign_set(t):
            return want
    return None


for k_, v_ in sorted(hw.items()):
    got = taught_answer(v_['stem'], v_['answer'], lesson_text[k_.split(':')[0]])
    if got:
        fail(f'H6 回家作業 {k_} 的答案 {sorted(got)} 整組出現在同一堂課堂（含教師備註）')
assert taught_answer('取 $b=-2$，找一個整數 $a$', '例如 $a=-1$', [norm('a＝－1、b＝－2 時 a＞b，但 a²＝1＜b²＝4')]), '回歸：e 作業 q6-1 重用 e-predict 的反例沒有抓到'

# 回歸：Codex 複審點名的作業組合（當時的題幹與標記）
_old = {
    'a:q3-1': ({'cfg': 'isobis', 'ask': ['isobis:reason'], 'give': ['isobis:tri']}, r'如圖，等腰 $\triangle ABC$ 中 $\overline{AB}=\overline{AC}$，$\overline{AD}$ 平分 $\angle BAC$。證明時寫「在 $\triangle ABD$ 和 $\triangle ACD$ 中，$\overline{AD}=\overline{AD}$」'),
    'a:q4-3': ({'cfg': 'isobis', 'ask': ['isobis:tri', 'isobis:crit'], 'give': []}, r'$\triangle ABD\cong\triangle ACD$（SAS）'),
    'b:q9-1': ({'cfg': 'rect', 'ask': ['rect:sim'], 'give': ['rect:1=3']}, ''),
    'b:q5-1': ({'cfg': 'rect', 'ask': ['rect:angle(28,3)', 'rect:1=3'], 'give': []}, ''),
}
assert h_conflicts(_old['a:q3-1'][0], _old['a:q4-3'][0]), '回歸：a 作業 q3-1 → q4-3 的標記沒有抓到'
assert tri_pairs(_old['a:q4-3'][1]) & tri_pairs(_old['a:q3-1'][1]), '回歸：a 作業 q3-1 → q4-3 的文字比對沒有抓到'
assert h_conflicts(_old['b:q9-1'][0], _old['b:q5-1'][0]), '回歸：b 作業 q9-1 → q5-1 的標記沒有抓到'

res = subprocess.run(['node', str(ROOT / 'scripts/lessons-src/g9-3-1-hwsample.mjs'), '2000'], cwd=ROOT, capture_output=True, text=True, encoding='utf8')
print(res.stdout.strip().splitlines()[-1] if res.stdout.strip() else res.stderr[:300])
if res.returncode != 0:
    fail('平台抽題 pickItems 抽到同卷互給答案（見上）' + res.stderr.strip()[:300])

if '--dump' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--dump') + 1])
    out.write_text('\n'.join(dump), encoding='utf8')
    print(f'學生視角的每頁文字 → {out}')
for n_ in notes:
    print('・', n_)
print(f'課後檢核：比對 {q_pairs} 組可同卷的題目；回家作業：比對 {h_pairs} 組（含同題位），不同圖形但字母相同的三角形配對 {h_diffcfg} 組（不算洩答）；同題位問同一件事的變式 {h_same} 組（平台依答錯紀錄補題時可能同卷，屬適性重複，不算互給答案）')
print(f"{'✓' if not bad else '✗'} 3-1 洩答檢查：{bad} 筆（課堂 L1～L7、檢核 Q1～Q6、排序 O1、實例 D1～D2、角度 A2、找錯 F1、解析 E1、作業 H0～H8、截圖 A1、平台抽卷；例外 {len(ALLOW)} 筆有理由；截圖 {len(used_figs)} 張已人工檢查）")
sys.exit(1 if bad else 0)
