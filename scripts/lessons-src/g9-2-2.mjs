// 九上 2-2 圓心角、圓周角與弧的關係：由 agent 依課本與教用版答案製作的 4 堂課。
// 來源清單：content/sources/g9-2-2-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-2-2.mjs  → content/lessons/g9-2-2*.json，再執行 npm run lessons 驗證。
// 例題、隨堂、錯誤分析的視覺化依課本解法逐步呈現（左圖右式）；隨堂的示範用另一組數字（自編），錯誤分析留「？」。
// 可拖曳圓上點的樣板在 viz-g9-2-2.mjs，答案核算在 g9-2-2-check.py。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as O from './viz-g9-2-1.mjs';
import * as Q from './viz-g9-2-2.mjs';
import { textbookOnly } from './textbook-only.mjs';

const { G, C } = V;
const { circ, on, sector, rightAt, dot } = O;
const S = String.raw;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt, caption) => ({ src: `g9-2-2/${file}`, alt, ...(caption ? { caption } : {}) });
const src = (p) => `對應課本 2-2 p.${p}（題目數字同課本）`;
const srcChoice = (p) => `對應課本 2-2 p.${p}（課本是說明題，這裡改成選出關鍵理由，選項為自編）`;
const srcDemo = (p) => `對應課本 2-2 p.${p}（題目同課本，左圖的示範數字為自編）`;
const num = (id, prompt, items, explanation, extra = {}) => ({
  id,
  type: 'numeric',
  prompt,
  items: items.map(([p, a, tol]) => ({ prompt: p, answer: a, ...(tol ? { tolerance: tol } : {}) })),
  explanation,
  ...extra,
});
const rubric = (criteria, reference, graderNotes) => ({ criteria, reference, ...(graderNotes ? { graderNotes } : {}) });
const crit = (id, label, levels) => ({ id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) });
const reflect = (id, prompt, source) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  visual: 'cards',
  notes: '3 分以下的學生，下節課開頭用提取練習再做一次；可用抽籤「答錯」請同學上台說明。',
  activity: { id, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
/** 圓弧描粗：長的弧多分幾段，看起來才圓。 */
const arcLine = (c, R, a0, a1, o = {}) => O.arcLine(c, R, a0, a1, { n: Math.max(8, Math.ceil(Math.abs(a1 - a0) / 8)), ...o });
/** 弧的符號（課本寫在字母上方的弧線）。 */
const A = (s) => S`$\overset{\frown}{${s}}$`;
const L = (s) => S`$\overline{${s}}$`;
const half = S`$\dfrac{1}{2}$`;
/** 給圖形加上 focus（哪幾步發光）。 */
const F = (shapes, focus) => [shapes].flat().map((s) => ({ ...s, focus }));

/* ───────────── 圖形（座標：x 0–20、y 0–11；左邊放圖，右邊放算式） ───────────── */
const VIEW = { xMin: 0, xMax: 20, yMin: 0, yMax: 11, aspect: 'equal' };
const c0 = [5, 5.5];
const R0 = 4.3;
const oLab = (c = c0, dx = -0.45, dy = 0.4) => [dot(c), G.lab(c[0] + dx, c[1] + dy, 'O', { size: 15 })];
/** 圓上的點名：字放在圓外 R＋0.5。 */
const names = (pts, c = c0, R = R0) => Object.entries(pts).flatMap(([n, d]) => [dot(on(c, R, d)), G.lab(...on(c, R + 0.5, d), n, { size: 15 })]);
const pt = (d, c = c0, R = R0) => on(c, R, d);
const chord = (a, b, o = {}, c = c0, R = R0) => G.seg(pt(a, c, R), pt(b, c, R), { color: C.ink, width: 2.2, ...o });
const GREEN = 'rgba(132,204,22,.22)';
const BLUE = 'rgba(47,128,237,.18)';
const X = 13.8;

/* ───────────────────── 第 1 堂：圓心角與弧 ───────────────────── */
const concentric = () => {
  const R1 = 4.4, R2 = 3.5;
  return [
    circ(c0[0], c0[1], R1, { fill: 'rgba(255,201,60,.10)' }),
    circ(c0[0], c0[1], R2, { fill: GREEN }),
    ...F(arcLine(c0, R2, -40, 80, { color: C.blue, width: 4 }), [1, 2, 3, 5]),
    ...F(arcLine(c0, R1, -40, 80, { color: C.red, width: 4 }), [1, 4, 5]),
    G.seg(c0, on(c0, R1, 80), { color: C.ink }),
    G.seg(c0, on(c0, R1, -40), { color: C.ink }),
    G.angle(on(c0, R1, -40), c0, on(c0, R1, 80), '120°', { color: C.red }),
    ...oLab(c0, -0.5, 0.1),
    G.lab(...on(c0, R2 - 0.55, 88), 'A', { size: 14 }),
    G.lab(...on(c0, R1 + 0.5, 80), 'C', { size: 14 }),
    G.lab(...on(c0, R2 - 0.55, -50), 'B', { size: 14 }),
    G.lab(...on(c0, R1 + 0.5, -40), 'D', { size: 14 }),
    G.lab(c0[0] - 2, c0[1] - 1.7, 'r＝8', { size: 13, color: '#1d4fa3' }),
    G.lab(c0[0] - 2, c0[1] + 3.2, 'r＝10', { size: 13, color: C.red }),
  ];
};

const lessonA = {
  schemaVersion: 1,
  id: 'g9-2-2a',
  title: '2-2 圓心角、圓周角與弧的關係（1）圓心角與弧',
  description: '認識弧的度數，拖曳圓上的點看見「度數看圓心角，弧長還要看半徑」；用例 1～例 3 練習弧的度數與長度、等弧對等弦、等弦對等弧。例題與隨堂附課本截圖，解題過程逐步呈現，隨堂改為可即時批改的 IRS。',
  subject: '數學・九年級 2-2',
  duration: 45,
  objectives: ['能說出弧的度數就是所對圓心角的度數，並區分弧的度數與弧的長度', '能在同圓或等圓中判斷弧的度數、弧長與弦長的關係', '能用等弧對等弦、等弦對等弧解題與說明理由'],
  slides: [
    {
      id: 'a-retrieve',
      phase: '提取練習',
      eyebrow: '01 / 先想起 2-1 的弧長',
      title: '弧長 ＝ 圓周長 × x/360',
      body: '上一節學過弧長公式。先做三題，答案含 π 時只填 π 前面的數。',
      source: '銜接課本 2-1 p.88 弧長公式（題目為自編）',
      interactive: {
        view: VIEW,
        shapes: [
          circ(5, 5.5, 4.3),
          sector(c0, R0, -30, 50, { fill: 'rgba(255,138,61,.26)', color: 'rgba(0,0,0,0)', width: 0.5 }),
          ...arcLine(c0, R0, -30, 50, { color: C.red, width: 4 }),
          G.seg(c0, pt(-30), { color: C.blue, width: 3 }),
          G.seg(c0, pt(50), { color: C.blue, width: 3 }),
          G.angle(pt(-30), c0, pt(50), 'x°', { color: C.red }),
          ...oLab(c0, -0.5, 0.1),
          G.lab(X, 7.4, S`弧長 $=2\pi r\times\dfrac{x}{360}$`, { size: 21, color: C.red }),
          G.lab(X, 4.8, '圓心角：頂點在圓心的角', { size: 18, color: '#1d4fa3' }),
        ],
        caption: '半徑 r、圓心角 x° 的弧長',
      },
      activity: num(
        'a-retrieve-q',
        '提取：直接寫出答案',
        [
          ['半徑 6 的圓，周長 ＝ □π，□ ＝ ？', '12'],
          ['半徑 6、圓心角 60° 的弧長 ＝ □π，□ ＝ ？', '2'],
          ['圓心角 120° 是周角的幾分之幾？', '1/3'],
        ],
        '(1) 2π×6＝12π。(2) 12π×60/360＝2π。(3) 120/360＝1/3。',
      ),
      notes: '提取練習：第 3 題為弧的度數鋪路（圓心角占周角的幾分之幾）。',
    },
    {
      id: 'a-predict',
      phase: '預測',
      eyebrow: '02 / 先猜',
      title: '坐海盜船的中間，擺盪的角度會比較小嗎？',
      body: '課本 p.110 的海盜船：船身繞著同一個點擺動。坐船頭和坐中間，轉過的角度一樣嗎？先猜。',
      source: '對應課本 2-2 p.110 主題 1 情境（選項為自編，答案見教用版 p.112 旁注）',
      figures: [fig('ship.png', '課本 p.110 海盜船情境')],
      activity: {
        id: 'a-predict-q',
        type: 'single',
        prompt: '坐在船的哪裡，擺盪的角度最大？',
        options: ['船頭、船尾最大', '船中間最大', '每個位置都一樣大', '要看船擺得多快'],
        correct: [2],
        explanation: '角度一樣。船頭、船尾和船中間所夾的圓心角都是固定的，所以船上任一位置擺盪的角度都相同；不同的是走過的「弧長」。',
      },
      notes: '先公布統計、不公布答案，保留疑問到具體操作頁。教用版 p.112 旁注：角度一樣。',
    },
    {
      id: 'a-explore',
      phase: '具體操作',
      eyebrow: '03 / 拖拖看：弧的度數',
      title: '弧的度數就是圓心角的度數',
      body: '量角器拼成圓，圓周分成 360 等分，一等分的弧是 1°。拖橘點 C（這一頁只看小於半圓的弧），比較內外兩圈的度數和弧長。',
      source: '對應課本 2-2 p.110 圖 2 與 Key point（同心圓示範為自編）',
      figures: [fig('degree.png', '課本 p.110 弧的度數與 Key point')],
      interactive: Q.arcDegreeExplore({ deg: 60 }),
      activity: {
        id: 'a-explore-q',
        type: 'manipulate',
        prompt: S`把 C 拖到 ${A('CD')} 的度數是 120° 的位置，再按「送出我的操作」。`,
        check: `max(10,min(170,${Q.T('C')}))==120&&!(${Q.nearO('C')})`,
        record: ['Cx', 'Cy'],
        explanation: '∠COD＝120° 時，弧 CD 的度數就是 120°。內外兩圈的度數都是 120°，但弧長分別是 2π 和 10π/3。',
      },
      notes: '具體操作（CRA）。回到海盜船：船身是圓心角，坐得離轉軸遠近不同，度數一樣、弧長不同。追問：度數和弧長的單位各是什麼？',
    },
    {
      id: 'a-rule',
      phase: '圖式連結',
      eyebrow: '04 / 度數和長度',
      title: '同圓或等圓中，度數和弧長一起變',
      body: '弧的長度＝圓周長×x/360。同圓或等圓中圓周長相等，所以度數相同的弧，弧長也相等。',
      source: '對應課本 2-2 p.111（IRS 數字為自編）',
      figures: [fig('arc-rule.png', '課本 p.111 弧的度數與弧的長度')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          ...F(arcLine(c0, R0, 20, 60, { color: C.red, width: 4 }), [0, 1, 2, 3]),
          ...F(arcLine(c0, R0, 150, 190, { color: C.red, width: 4 }), [2, 3]),
          ...F(arcLine(c0, R0, 240, 320, { color: C.blue, width: 4 }), [3]),
          ...oLab(c0, -0.5, 0.1),
          ...names({ A: 60, B: 20, C: 150, D: 190, E: 240, F: 320 }),
          G.seg(c0, pt(20), { color: '#6b7394', width: 1.4 }),
          G.seg(c0, pt(60), { color: '#6b7394', width: 1.4 }),
          ...F([G.seg(c0, pt(150), { color: '#6b7394', width: 1.4 }), G.seg(c0, pt(190), { color: '#6b7394', width: 1.4 })], [2, 3]),
          ...F([G.seg(c0, pt(240), { color: '#6b7394', width: 1.4 }), G.seg(c0, pt(320), { color: '#6b7394', width: 1.4 })], [3]),
        ],
        top: 9.3,
        x: X,
        gap: 2.1,
        size: 18,
        lines: [S`${A('AB')} 的度數 ＝ ∠AOB ＝ x°`, S`${A('AB')} 的長度 ＝ 圓周長 × $\dfrac{x}{360}$`, '度數相同 ⟺ 弧長相等', '度數較大 ⟺ 弧長較長'],
        captions: ['弧的度數等於所對的圓心角', '弧長要乘上圓周長', '同一個圓的圓周長相同，所以度數相同（弧 AB、弧 CD），弧長也相等', '度數越大（弧 EF），弧長越長'],
      }),
      activity: {
        id: 'a-rule-q',
        type: 'single',
        prompt: S`同一個圓中，${A('AB')} 的度數是 50°，${A('CD')} 的度數是 70°。哪一段弧比較長？`,
        options: [A('AB'), A('CD'), '一樣長', '不知道半徑，無法判斷'],
        correct: [1],
        explanation: '同圓的圓周長相同，度數較大的弧，弧長也較長；雖然不知道半徑，還是可以比較。',
      },
      notes: '提醒：課本的 AB 上加弧可以表示弧本身、弧的度數或弧的長度，由前後文分辨。',
    },
    {
      id: 'a-ex1',
      phase: '工作範例',
      eyebrow: '05 / 例 1',
      title: '同一個圓心角，度數相等、弧長不等',
      body: '兩同心圓半徑 8、10，圓心角都是 120°。答案含 π 時只填 π 前面的數。先自己算，再按「下一步」。',
      source: src(111),
      figures: [fig('ex1.png', '課本 p.111 例 1 題目')],
      interactive: V.figSteps({
        view: VIEW,
        figure: concentric(),
        top: 9.8,
        x: X,
        gap: 1.6,
        lines: ['兩弧的度數、長度 ＝ ？', '度數 ＝ 圓心角 ＝ 120°', S`${A('AB')} $=2\pi\times8\times\dfrac{120}{360}$`, S`$=\dfrac{16}{3}\pi$`, S`${A('CD')} $=2\pi\times10\times\dfrac{120}{360}$`, S`$=\dfrac{20}{3}\pi$`],
        captions: ['題目要求兩段弧的度數和長度', '弧的度數＝圓心角，兩圈的圓心角都一樣', '內圈半徑 8，弧 AB 的長度', '約分', '外圈半徑 10，弧 CD 的長度', '度數相等，但半徑不等，弧長不相等'],
        caption: '課本例 1 的方法',
      }),
      activity: num(
        'a-ex1-q',
        '先自己算例 1',
        [
          [S`${A('AB')}、${A('CD')} 的度數都是幾度？`, '120'],
          [S`${A('AB')} 的長度 ＝ □π，□ ＝ ？`, '16/3'],
          [S`${A('CD')} 的長度 ＝ □π，□ ＝ ？`, '20/3'],
        ],
        '(1) 度數＝圓心角＝120°。(2) 2π×8×120/360＝16π/3。(3) 2π×10×120/360＝20π/3。半徑不等的兩圓，相同圓心角所對的弧度數相等，弧長不相等。',
      ),
      notes: '收斂課本結論：半徑不等長的兩圓中，相同圓心角所對弧的度數相等，弧長不相等。',
    },
    {
      id: 'a-ex1-practice',
      phase: '隨堂練習',
      eyebrow: '06 / 例 1 隨堂',
      title: '大扇形的弧比小扇形的弧長多少？',
      body: '左圖用另一組數字示範。課本的題目自己算，答案只填 π 前面的數。',
      source: srcDemo(111),
      figures: [fig('ex1-practice.png', '課本 p.111 例 1 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: (() => {
          const o = [2.2, 1.6];
          const P = on(o, 8.4, 60), Q2 = on(o, 8.4, 0), M = on(o, 4.2, 60), N = on(o, 4.2, 0);
          return [
            sector(o, 8.4, 0, 60, { fill: 'rgba(18,163,154,.20)', color: C.ink, width: 2 }),
            ...F(arcLine(o, 8.4, 0, 60, { color: C.red, width: 4 }), [1, 2, 5]),
            ...F(arcLine(o, 4.2, 0, 60, { color: C.blue, width: 4 }), [3, 4, 5]),
            G.lab(o[0] - 0.3, o[1] - 0.4, 'O', { size: 14 }),
            G.lab(P[0] - 0.1, P[1] + 0.5, 'P', { size: 14 }),
            G.lab(Q2[0] + 0.5, Q2[1] - 0.1, 'Q', { size: 14 }),
            G.lab(M[0] - 0.5, M[1] + 0.2, 'M', { size: 14 }),
            G.lab(N[0], N[1] - 0.5, 'N', { size: 14 }),
            G.angle(Q2, o, P, '60°', { color: C.red }),
            G.lab(on(o, 6.6, 68)[0], on(o, 6.6, 68)[1], '18', { size: 13, color: '#1d4fa3' }),
          ];
        })(),
        top: 9.8,
        x: 15,
        gap: 1.6,
        size: 17,
        lines: [S`示範：$\overline{OM}=9$`, S`${A('PQ')} $=2\pi\times18\times\dfrac{60}{360}$`, S`$=6\pi$`, S`${A('MN')} $=2\pi\times9\times\dfrac{60}{360}$`, S`$=3\pi$`, S`相差 $6\pi-3\pi=3\pi$`],
        captions: ['另一組數字：大扇形半徑 18；M 是中點，小扇形半徑是一半', '大扇形的弧', '約分', '圓心角相同，半徑是一半', '約分', '相減'],
      }),
      activity: num(
        'a-ex1-practice-q',
        '課本 p.111 隨堂',
        [[S`${A('PQ')} 比 ${A('MN')} 長 □π，□ ＝ ？`, '2']],
        '答案：弧 PQ＝2π×10×72/360＝4π，半徑 OM＝5，弧 MN＝2π×5×72/360＝2π，相差 2π。',
      ),
      notes: '追問：不用算弧 MN，看半徑的比能不能直接知道？（半徑一半，弧長也是一半）',
    },
    {
      id: 'a-ex2',
      phase: '工作範例',
      eyebrow: '07 / 例 2',
      title: '度數相等的兩弧，弦等長嗎？',
      body: '課本問弦 AB 與弦 CD 是否等長、為什麼。先選答案和理由，再按「下一步」看說明。',
      source: srcChoice(112),
      figures: [fig('ex2.png', '課本 p.112 例 2 題目')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0, { fill: 'rgba(47,128,237,.08)' }),
          ...F(G.poly([c0, pt(115), pt(45)], { fill: BLUE, color: C.ink }), [3, 4]),
          ...F(G.poly([c0, pt(195), pt(265)], { fill: BLUE, color: C.ink }), [3, 4]),
          ...F(arcLine(c0, R0, 45, 115, { color: C.red, width: 4 }), [0, 4]),
          ...F(arcLine(c0, R0, 195, 265, { color: C.red, width: 4 }), [0, 4]),
          G.seg(c0, pt(115), { color: C.ink }),
          G.seg(c0, pt(45), { color: C.ink }),
          G.seg(c0, pt(195), { color: C.ink }),
          G.seg(c0, pt(265), { color: C.ink }),
          ...F(chord(115, 45, { color: C.blue, width: 3 }), [4]),
          ...F(chord(195, 265, { color: C.blue, width: 3 }), [4]),
          ...oLab(c0, 0.55, -0.15),
          ...names({ A: 115, B: 45, C: 195, D: 265 }),
        ],
        top: 9.6,
        x: X,
        gap: 1.75,
        lines: ['度數相等：∠AOB ＝ ∠COD', S`${L('OA')} ＝ ${L('OC')}（圓 O 的半徑）`, S`${L('OB')} ＝ ${L('OD')}（圓 O 的半徑）`, '△AOB ≅ △COD（SAS）', S`故 ${L('AB')} ＝ ${L('CD')}`],
        captions: ['度數相等 → 圓心角相等', '半徑相等', '半徑相等', '兩邊夾一角', '對應邊相等：等弧對等弦'],
      }),
      activity: {
        id: 'a-ex2-q',
        type: 'single',
        prompt: S`例 2：弦 ${L('AB')} 與 ${L('CD')} 是否等長？用什麼理由？`,
        options: ['等長，△AOB ≅ △COD（SAS）', '等長，△AOB ≅ △COD（SSS）', '等長，△AOB ≅ △COD（RHS）', '不一定等長'],
        correct: [0],
        explanation: '半徑 OA＝OC、OB＝OD，夾角 ∠AOB＝∠COD（度數相等），由 SAS 得全等，所以 AB＝CD。SSS 還要先知道弦相等，這正是要說明的事。',
      },
      notes: '課本這題是「為什麼」，下一頁的隨堂（反過來由弦推弧）讓學生寫完整理由，這一頁只用選擇題確認關鍵步驟。',
    },
    {
      id: 'a-ex2-practice',
      phase: '隨堂練習',
      eyebrow: '08 / 例 2 隨堂',
      title: '反過來：弦相等，弧也相等嗎？',
      body: '在畫布上寫出理由，或寫在紙上拍照。左圖只給骨架，「？」要自己填。',
      source: '對應課本 2-2 p.112（題目同課本）',
      figures: [fig('ex2-practice.png', '課本 p.112 例 2 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0, { fill: 'rgba(47,128,237,.08)' }),
          G.poly([c0, pt(115), pt(45)], { fill: BLUE, color: C.ink }),
          G.poly([c0, pt(195), pt(265)], { fill: BLUE, color: C.ink }),
          ...oLab(c0, 0.55, -0.15),
          ...names({ A: 115, B: 45, C: 195, D: 265 }),
        ],
        top: 9.2,
        x: X,
        gap: 1.8,
        lines: [{ text: S`${L('AB')} ＝ ${L('CD')}`, step: 0 }, { text: S`${L('OA')} ＝ ${L('OC')}，${L('OB')} ＝ ${L('OD')}`, step: 0 }, { text: '△AOB ≅ △COD（？）', step: 1 }, { text: '對應角相等：∠AOB ＝ ？', step: 2 }, { text: '弧的度數？弧的長度？', step: 3 }],
        captions: ['題目給的和半徑', '哪一個全等性質？', '圓心角相等', '度數相等；在同一個圓裡，長度呢？'],
      }),
      activity: {
        id: 'a-ex2-practice-q',
        type: 'canvas',
        prompt: S`課本 p.112 隨堂：弦 ${L('AB')} ＝ ${L('CD')}。(1) ${A('AB')} 與 ${A('CD')} 的度數是否相等？為什麼？(2) 長度是否相等？為什麼？`,
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('basis', '推理的依據', [[0, '沒有寫出依據或依據錯誤'], [1, '有寫出依據，但條件不完整'], [2, '列齊條件，並寫出正確的依據']]),
            crit('deg', '第 (1) 小題', [[0, '未說明'], [1, '只有結論，沒有理由'], [2, '結論正確，並由前面的依據合理推得']]),
            crit('len', '第 (2) 小題', [[0, '未說明'], [1, '只有結論，沒有理由'], [2, '結論正確，並說明成立的條件']]),
          ],
          '(1) 因為 AB＝CD、OA＝OC、OB＝OD，所以 △AOB ≅ △COD（SSS）。對應角相等得 ∠AOB＝∠COD，故弧 AB 的度數＝弧 CD 的度數。(2) 由(1)知度數相等，又兩弧在相同的圓中，故弧 AB 的長度＝弧 CD 的長度。',
          '依據滿分：由 AB＝CD、OA＝OC、OB＝OD 得 △AOB ≅ △COD（SSS）。第 (1) 小題滿分：由對應角相等得 ∠AOB＝∠COD，所以兩弧度數相等。第 (2) 小題滿分：在同一個圓中，度數相等的兩弧，長度也相等。',
        ),
      },
      notes: '收斂課本結論：同圓或等圓中，度數相等的兩弧（等弧）所對弦長相等，長度相等的兩弦（等弦）所對的弧也相等。',
    },
    {
      id: 'a-ex3',
      phase: '工作範例',
      eyebrow: '09 / 例 3',
      title: '等弦對等弧的應用',
      body: '正五邊形五條邊都是圓的弦。先自己算 ∠AOC，再按「下一步」。',
      source: src(113),
      figures: [fig('ex3.png', '課本 p.113 例 3 題目'), fig('equal-arc-rule.png', '課本 p.112 等弧對等弦、等弦對等弧')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.poly([pt(90), pt(162), pt(234), pt(306), pt(18)], { fill: GREEN, color: C.ink }),
          ...F(arcLine(c0, R0, 90, 234, { color: C.red, width: 4 }), [1, 2, 3]),
          G.seg(c0, pt(90), { color: C.blue, width: 2.6 }),
          G.seg(c0, pt(234), { color: C.blue, width: 2.6 }),
          ...F(G.angle(pt(90), c0, pt(234), '？', { color: C.red }), [3]),
          ...oLab(c0, 0.5, 0),
          ...names({ A: 90, B: 162, C: 234, D: 306, E: 18 }),
        ],
        top: 9,
        x: X,
        gap: 2,
        lines: ['五條邊（弦）都相等', '等弦對等弧：五段弧相等', S`${A('ABC')} $=360^{\circ}\times\dfrac{2}{5}$`, S`∠AOC ＝ ${A('ABC')} ＝ 144°`],
        captions: ['正五邊形的五條邊都是弦', '五段弧把圓周分成 5 等分', '弧 ABC 占 2 段', '圓心角＝弧的度數'],
      }),
      activity: num('a-ex3-q', '先自己算例 3', [['∠AOC ＝ ？ 度', '144']], '答案：五段弧相等，弧 ABC 占 2 段，360°×2/5＝144°，∠AOC＝144°。'),
      notes: '弧 ABC 要寫三個字母，表示經過 B 的那一段弧。',
    },
    {
      id: 'a-ex3-practice',
      phase: '隨堂練習',
      eyebrow: '10 / 例 3 隨堂',
      title: '兩弦相交，比較旁邊的兩段弧',
      body: '左圖用另一組數字示範。課本的題目沒有數字，選出正確的結論和理由。',
      source: srcDemo(113),
      figures: [fig('ex3-practice.png', '課本 p.113 例 3 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0, { fill: 'rgba(123,97,255,.10)' }),
          // A＝150°、C＝240°、B＝300°、D＝390°：弧 ACB＝弧 DBC＝150°、弧 BC＝60°、弧 AC＝弧 BD＝90°
          ...F(arcLine(c0, R0, 150, 240, { color: C.red, width: 4 }), [2, 3]),
          ...F(arcLine(c0, R0, 300, 390, { color: C.red, width: 4 }), [2, 3]),
          ...F(arcLine(c0, R0, 240, 300, { color: C.blue, width: 4 }), [1, 3]),
          chord(150, 300),
          chord(240, 390),
          ...oLab(c0, 0, 0.5),
          ...names({ A: 150, B: 300, C: 240, D: 30 }),
        ],
        top: 8.8,
        x: X,
        gap: 2,
        lines: [S`${A('ACB')} ＝ ${A('DBC')} ＝ 150°`, S`共同的部分：${A('BC')} ＝ 60°`, S`${A('AC')} ＝ 150° － 60° ＝ 90°`, S`${A('BD')} ＝ 150° － 60° ＝ 90°`],
        captions: ['兩段大弧的度數相等（另一組數字）', '兩段都包含弧 BC', '相等的大弧扣掉同一段弧', '剩下的一樣大'],
      }),
      activity: {
        id: 'a-ex3-practice-q',
        type: 'single',
        prompt: S`課本 p.113 隨堂：圓 O 中兩弦 ${L('AB')} ＝ ${L('CD')}，${A('AC')} 與 ${A('BD')} 是否相等？`,
        options: [S`相等：等弦對等弧得 ${A('ACB')} ＝ ${A('DBC')}，兩邊都扣掉 ${A('BC')}`, S`相等：兩弦相等，所以 ${L('AC')} 一定和 ${L('BD')} 平行`, S`不相等：${A('AC')} 離圓心比較遠`, '無法判斷：要先知道圓心角的度數'],
        correct: [0],
        explanation: '由 AB＝CD 得弧 ACB＝弧 DBC（等弦對等弧）。弧 ACB＝弧 AC＋弧 BC，弧 DBC＝弧 BD＋弧 BC，所以弧 AC＝弧 BD。',
      },
      notes: '此題課本是說明題，改成選出結論與理由，讓全班都做得完；需要時請學生口頭說明。',
    },
    {
      id: 'a-error',
      phase: '錯誤分析',
      eyebrow: '11 / 找錯誤',
      title: '小華的弧長對嗎？',
      body: '兩同心圓半徑 9、6，∠AOB＝∠COD＝80°。找出小華的錯誤，寫出正確的答案和理由。',
      source: '對應課本 2-2 p.111 例 1 的結論（自編錯誤分析）',
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], 4.4, { fill: 'rgba(255,201,60,.10)' }),
          circ(c0[0], c0[1], 2.93, { fill: GREEN }),
          ...arcLine(c0, 4.4, 10, 90, { color: C.red, width: 4 }),
          ...arcLine(c0, 2.93, 10, 90, { color: C.blue, width: 4 }),
          G.seg(c0, on(c0, 4.4, 90), { color: C.ink }),
          G.seg(c0, on(c0, 4.4, 10), { color: C.ink }),
          G.angle(on(c0, 4.4, 10), c0, on(c0, 4.4, 90), '80°', { color: C.red }),
          ...oLab(c0, -0.5, -0.1),
          G.lab(...on(c0, 4.9, 90), 'A', { size: 14 }),
          G.lab(...on(c0, 4.9, 10), 'B', { size: 14 }),
          G.lab(...on(c0, 2.4, 100), 'C', { size: 14 }),
          G.lab(...on(c0, 2.4, 0), 'D', { size: 14 }),
        ],
        top: 8.8,
        x: X,
        gap: 2,
        lines: ['小華：兩弧度數相等', S`所以長度也相等`, S`都是 $2\pi\times9\times\dfrac{80}{360}=4\pi$`, S`${A('CD')} 的長度 ＝ ？`],
        captions: ['度數的部分對嗎？', '這一步要什麼條件？', '這個算式算的是哪一段弧？', '自己算出來'],
      }),
      activity: {
        id: 'a-error-q',
        type: 'canvas',
        prompt: '小華說「度數相等，所以兩段弧長都是 4π」。① 圈出錯誤 ② 算出弧 CD 正確的長度 ③ 說明理由',
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('find', '找出錯誤', [[0, '未指出錯誤'], [1, '只說有錯，沒有指出錯在哪裡'], [2, '明確指出錯的是哪一步，並說明錯在哪裡']]),
            crit('fix', '正確計算', [[0, '答案錯誤或未作答'], [1, '列式正確但計算錯'], [2, '列式與計算都正確']]),
            crit('why', '說明理由', [[0, '沒有理由'], [1, '理由不完整'], [2, '能說明這個結論要在什麼條件下才成立']]),
          ],
          '度數相等（都是 80°）是對的，但兩圓半徑不同，弧長不相等。弧 AB＝2π×9×80/360＝4π，弧 CD＝2π×6×80/360＝8π/3。只有在同圓或等圓中，度數相等才會弧長相等。',
          '找出錯誤滿分：指出兩弧半徑不同，度數相等不代表長度相等。正確計算滿分：弧 CD＝2π×6×80/360＝8π/3。說明理由滿分：要在同圓或等圓中，度數相等才能推得弧長相等；弧長還要乘圓周長。只說半徑不一樣給 1 分。',
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回；可回到具體操作頁看內外兩圈。',
    },
  ],
};

/* ───────────────────── 第 2 堂：圓周角與弧 ───────────────────── */
/** 圓心在一邊上（課本圖 6）。 */
const caseSide = () => {
  const A1 = 100, Cc = 280, B1 = 205;
  return [
    circ(c0[0], c0[1], R0, { fill: 'rgba(132,204,22,.12)' }),
    ...F(arcLine(c0, R0, 205, 280, { color: C.red, width: 4 }), [4]),
    chord(A1, B1, { color: C.orange, width: 3 }),
    chord(A1, Cc, { color: C.orange, width: 3 }),
    ...F(G.seg(c0, pt(B1), { color: C.blue, width: 2.4, dash: true }), [0, 1, 2, 3, 4]),
    ...F(G.angle(pt(B1), pt(A1), c0, '', { color: C.red }), [1, 3, 4]),
    ...F(G.angle(pt(A1), pt(B1), c0, '', { color: C.red }), [1, 2, 3]),
    ...F(G.angle(pt(B1), c0, pt(Cc), '', { color: C.blue }), [2, 3, 4]),
    ...oLab(c0, 0.5, 0.2),
    ...names({ A: A1, B: B1, C: Cc }),
  ];
};
/** 圓心在角內、角外（課本圖 8、圖 10）。 */
const caseInOut = () => {
  const ci = [3.3, 8.1], co = [3.3, 2.75], r = 2.45;
  const small = (c, a, b, d, co2, foc) => [
    circ(c[0], c[1], r, { fill: 'rgba(123,97,255,.10)' }),
    G.seg(on(c, r, a), on(c, r, b), { color: C.orange, width: 2.6 }),
    G.seg(on(c, r, a), on(c, r, co2), { color: C.orange, width: 2.6 }),
    G.seg(on(c, r, a), on(c, r, d), { color: C.blue, width: 2, dash: true }),
    dot(c),
    ...F(arcLine(c, r, ...(b < co2 ? [b, co2] : [co2, b]), { color: C.red, width: 3.6 }), foc),
    ...[['A', a], ['B', b], ['C', co2], ['D', d]].map(([n, deg]) => G.lab(...on(c, r + 0.42, deg), n, { size: 13 })),
  ];
  return [...small(ci, 135, 250, 315, 375, [1, 2]), ...small(co, 145, 355, 325, 400, [3, 4])];
};

const lessonB = {
  schemaVersion: 1,
  id: 'g9-2-2b',
  title: '2-2 圓心角、圓周角與弧的關係（2）圓周角與弧',
  description: '認識圓周角，拖曳圓上的頂點看見「圓周角是所對弧度數的一半」、同弧所對的圓周角相等，再依課本問題探索的三種情形說明原因；用例 4、例 5 與隨堂練習求角度與弧度。',
  subject: '數學・九年級 2-2',
  duration: 45,
  objectives: ['能辨認圓周角與它所對的弧', '能說明圓周角的度數是所對弧度數的一半，也是所對圓心角的一半', '能用同弧所對的圓周角相等、半圓弧 180° 求角度與弧度'],
  slides: [
    {
      id: 'b-retrieve',
      phase: '提取練習',
      eyebrow: '01 / 先想起要用的工具',
      title: '弧的度數、等腰三角形、外角',
      body: '等一下說明圓周角要用到這三件事，先想起來。',
      source: '銜接課本 2-2 p.110 弧的度數；七年級三角形的內角與外角（題目為自編）',
      interactive: {
        view: VIEW,
        shapes: [
          circ(c0[0], c0[1], R0),
          G.poly([c0, pt(150), pt(30)], { fill: BLUE, color: C.ink }),
          ...arcLine(c0, R0, 30, 150, { color: C.red, width: 4 }),
          ...oLab(c0, 0, -0.5),
          ...names({ A: 150, B: 30 }),
          G.lab(X, 8, S`圓心角 ＝ 所對弧的度數`, { size: 19, color: C.red }),
          G.lab(X, 5.7, S`${L('OA')} ＝ ${L('OB')}：底角相等`, { size: 19, color: '#1d4fa3' }),
          G.lab(X, 3.4, '外角 ＝ 不相鄰兩內角的和', { size: 19, color: '#5a3fd6' }),
        ],
        caption: '半徑相等，所以 △OAB 是等腰三角形',
      },
      activity: num(
        'b-retrieve-q',
        '提取：直接寫出答案',
        [
          ['圓心角 ∠AOB ＝ 70°，所對弧的度數 ＝ ？', '70'],
          ['等腰△OAB 中 OA＝OB，∠OAB ＝ 25°，∠OBA ＝ ？', '25'],
          ['三角形兩內角是 25° 和 25°，與這兩個內角都不相鄰的外角 ＝ ？', '50'],
        ],
        '(1) 弧的度數＝圓心角＝70°。(2) 等腰三角形底角相等，25°。(3) 外角＝不相鄰兩內角的和，25°＋25°＝50°（和 25° 相鄰的外角是 155°，不是這一題問的）。',
      ),
      notes: '這三題就是圓心在一邊上時的完整推導：外角＝2 倍底角。',
    },
    {
      id: 'b-predict',
      phase: '預測',
      eyebrow: '02 / 先猜',
      title: '頂點從圓心移到圓周上，角度怎麼變？',
      body: '兩弦相交在圓周上形成的角叫圓周角。弧 BC 是 100°，A 在弧 BC 的另一側，圓周角 ∠BAC 是幾度？先猜，等一下拖拖看。',
      source: '對應課本 2-2 p.114（預測題自編）',
      figures: [fig('inscribed-def.png', '課本 p.114 圓周角的定義')],
      activity: {
        id: 'b-predict-q',
        type: 'single',
        prompt: S`${A('BC')} 的度數是 100°，A 在 ${A('BC')} 的另一側，圓周角 ∠BAC 是幾度？`,
        options: ['200°', '100°', '50°', '要看 A 在哪裡才知道'],
        correct: [2],
        explanation: '圓周角是所對弧度數的一半，50°；而且只要 A 還在弧 BC 的另一側，不管 A 在哪裡都是 50°。',
      },
      notes: '先公布統計、不公布答案，保留疑問到具體操作頁。選 100° 的同學把圓周角當成圓心角。',
    },
    {
      id: 'b-explore',
      phase: '具體操作',
      eyebrow: '03 / 拖拖看：圓周角',
      title: '拖曳頂點 A，看圓周角和弧',
      body: '拖橘點 A，看圓周角會不會變，圓心在角的哪裡。再調滑桿改變弧 BC，比較弧和角。',
      source: '對應課本 2-2 p.114–115 問題探索（拖曳操作為自編）',
      interactive: Q.inscribedExplore({ x: 100, deg: 110 }),
      activity: {
        id: 'b-explore-q',
        type: 'manipulate',
        prompt: S`把 ${A('BC')} 調到 120°，再把 A 拖到「圓心 O 在 ∠BAC 裡面」的位置，看圓周角幾度，然後按「送出我的操作」。`,
        check: `x==120&&abs(mod(${Q.T('A')}+90,360)-180)<60&&!(${Q.nearO('A')})`,
        record: ['x', 'Ax', 'Ay'],
        explanation: '弧 BC＝120° 時，圓周角 ∠BAC＝60°，是弧的一半。A 移動時，圓心可能在角內、邊上或角外，角度都不變。',
      },
      notes: '具體操作（CRA）。請學生報告三種位置：圓心在邊上、角內、角外，對應課本問題探索 1、2、3。A 拖到弧 BC 上時，所對的弧換成另一邊。',
    },
    {
      id: 'b-case1',
      phase: '圖式連結',
      eyebrow: '04 / 問題探索 1',
      title: '圓心在一邊上：外角是底角的 2 倍',
      body: '先看最簡單的情形。連接 OB，看等腰三角形和外角。按「下一步」，對照課本的填空。',
      source: '對應課本 2-2 p.114 問題探索 1（IRS 數字為自編）',
      figures: [fig('explore-1.png', '課本 p.114 問題探索 1')],
      interactive: V.figSteps({
        view: VIEW,
        figure: caseSide(),
        top: 9.6,
        x: X,
        gap: 1.8,
        lines: [S`連接 ${L('OB')}：${L('OA')} ＝ ${L('OB')}`, '△OAB 等腰：∠A ＝ ∠ABO', '∠BOC 是 △OAB 的外角', '∠BOC＝∠A＋∠ABO＝2∠A', S`∠A ＝ ${half}∠BOC ＝ ${half}${A('BC')}`],
        captions: ['半徑相等', '底角相等', '對照課本 (3)', '外角＝兩內角和＝2 倍', '圓周角是所對弧度數的一半'],
      }),
      activity: num(
        'b-case1-q',
        '圓心在 ∠BAC 的一邊上，∠A ＝ 25°',
        [
          ['∠ABO ＝ ？', '25'],
          [S`∠BOC ＝ ？（也就是 ${A('BC')} 的度數）`, '50'],
        ],
        '(1) OA＝OB，底角相等，∠ABO＝25°。(2) 外角 ∠BOC＝25°＋25°＝50°，弧 BC＝50°，正好是 ∠A 的 2 倍。',
      ),
      notes: '課本 p.114 的 (1)–(4)：弧 BC、∠ABO、∠A＋∠ABO、∠A＝½弧 BC。請學生把紅字寫進課本。',
    },
    {
      id: 'b-case23',
      phase: '圖式連結',
      eyebrow: '05 / 問題探索 2、3',
      title: '圓心在角內、角外：作直徑切成情形 1',
      body: '過 A 作直徑 AD，每個角都變成「圓心在一邊上」。角內用加的，角外用減的。',
      source: '對應課本 2-2 p.115 問題探索 2、3（IRS 數字為自編）',
      figures: [fig('explore-2.png', '課本 p.115 問題探索 2'), fig('explore-3.png', '課本 p.115 問題探索 3')],
      interactive: V.figSteps({
        view: VIEW,
        figure: caseInOut(),
        top: 9.6,
        x: 13.2,
        gap: 1.9,
        size: 17,
        lines: [S`過 A 作直徑 ${L('AD')}，都用情形 1`, '角內：∠BAC＝∠BAD＋∠CAD', S`$=\dfrac{1}{2}$${A('BD')} $+\dfrac{1}{2}$${A('CD')} $=\dfrac{1}{2}$${A('BC')}`, '角外：∠BAC＝∠CAD－∠BAD', S`$=\dfrac{1}{2}$${A('CD')} $-\dfrac{1}{2}$${A('BD')} $=\dfrac{1}{2}$${A('BC')}`],
        captions: ['把角切開', '上圖：兩個角相加', '兩段弧合起來是弧 BC', '下圖：兩個角相減', '兩段弧相減也是弧 BC'],
      }),
      activity: num(
        'b-case23-q',
        '用情形 1 的結果算（弧＝角的 2 倍）',
        [
          [S`圓心在角內：∠BAD ＝ 20°，∠CAD ＝ 35°，${A('BC')} ＝ ？`, '110'],
          [S`圓心在角外：∠CAD ＝ 50°，∠BAD ＝ 20°，${A('BC')} ＝ ？`, '60'],
        ],
        '(1) ∠BAC＝20°＋35°＝55°，弧 BC＝110°。(2) ∠BAC＝50°－20°＝30°，弧 BC＝60°。',
      ),
      notes: '由問題探索得到：圓周角的度數等於其所對弧度數的一半。三種情形合起來才算說明完整。',
    },
    {
      id: 'b-same-arc',
      phase: '具體操作',
      eyebrow: '06 / 拖拖看：同弧',
      title: '同一段弧，三個圓周角',
      body: '拖 B、C、D 三個頂點，三個圓周角的讀數會不會變？調滑桿改變弧 AE 再試一次。',
      source: '對應課本 2-2 p.116 圖 11（拖曳操作為自編）',
      figures: [fig('same-arc.png', '課本 p.116 同弧所對的圓周角相等')],
      interactive: Q.sameArcExplore({ x: 100, degs: [150, 90, 40] }),
      activity: {
        id: 'b-same-arc-q',
        type: 'manipulate',
        prompt: S`把 ${A('AE')} 調到 120°，把 B、C、D 拖到紅弧的另一側三個不同的位置，再按「送出我的操作」。`,
        check: (() => {
          const t = (id) => Q.T(id);
          const out = (id) => `abs(mod(${t(id)}-90,360)-180)>60`;
          const far = (id) => `!(${Q.nearO(id)})`;
          return `x==120&&${out('B')}&&${out('C')}&&${out('D')}&&${t('B')}!=${t('C')}&&${t('C')}!=${t('D')}&&${t('B')}!=${t('D')}&&${far('B')}&&${far('C')}&&${far('D')}`;
        })(),
        record: ['x', 'Bx', 'By', 'Cx', 'Cy', 'Dx', 'Dy'],
        explanation: '弧 AE＝120° 時，三個圓周角都是 60°。同圓中，同弧所對的圓周角相等，因為都是這段弧度數的一半。',
      },
      notes: '追問：頂點跑到紅弧上時，為什麼角度變了？（所對的弧變成另一段，不是同弧了）',
    },
    {
      id: 'b-ex4',
      phase: '工作範例',
      eyebrow: '07 / 例 4',
      title: '用同弧、半圓弧求圓周角',
      body: '∠ABC 和 ∠ADC 對同一段弧 AC。直徑把圓分成兩個半圓，半圓弧 180°。先算再看步驟。',
      source: src(116),
      figures: [fig('ex4.png', '課本 p.116 例 4 題目')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          chord(180, 0, { color: C.blue, width: 2.6 }),
          chord(60, 288),
          G.poly([pt(180), pt(60), pt(0), pt(288)], { fill: BLUE, color: C.ink }),
          ...F(arcLine(c0, R0, 60, 180, { color: C.red, width: 4 }), [1]),
          ...F(arcLine(c0, R0, 288, 360, { color: C.teal, width: 4 }), [2, 3]),
          ...F(arcLine(c0, R0, 180, 288, { color: C.red, width: 4 }), [3, 4]),
          G.lab(...on(c0, R0 - 1.1, 268), '60°', { size: 13, color: C.red }),
          ...oLab(c0, 0, -0.5),
          ...names({ A: 180, B: 0, C: 60, D: 288 }),
        ],
        top: 9.8,
        x: X,
        gap: 1.6,
        size: 18,
        lines: [{ text: S`∠ADC＝60°，${A('BD')}＝72°`, step: 0 }, { text: '求 ∠ABC＝？，∠ACD＝？', step: 0 }, { text: S`(1) ∠ABC ＝ ∠ADC ＝ 60°`, step: 1 }, { text: S`(2) 半圓 ${A('ADB')} ＝ 180°`, step: 2 }, { text: S`${A('AD')} ＝ 180° － 72° ＝ 108°`, step: 3 }, { text: S`∠ACD $=\dfrac{1}{2}\times108^{\circ}=54^{\circ}$`, step: 4 }],
        captions: ['先看已知條件和要求的角，自己算', '同弧所對的圓周角相等', '半圓弧 180°', '扣掉弧 BD', '圓周角是弧的一半'],
        caption: '課本例 4 的方法',
      }),
      activity: num(
        'b-ex4-q',
        '先自己算例 4',
        [
          ['(1) ∠ABC ＝ ？ 度', '60'],
          ['(2) ∠ACD ＝ ？ 度', '54'],
        ],
        '(1) 同弧 AC，∠ABC＝∠ADC＝60°。(2) 弧 AD＝180°－72°＝108°，∠ACD＝108°÷2＝54°。',
      ),
      notes: '常見錯誤：(2) 直接寫 72°÷2。請學生說清楚 ∠ACD 對的是哪一段弧。',
    },
    {
      id: 'b-ex4-practice',
      phase: '隨堂練習',
      eyebrow: '08 / 例 4 隨堂',
      title: '同弧、半圓弧再練一次',
      body: '左圖用另一組數字示範（∠ADC＝30°、弧 BD＝70°）。課本的題目自己算。',
      source: srcDemo(116),
      figures: [fig('ex4-practice.png', '課本 p.116 例 4 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.poly([pt(150), pt(40), pt(330), pt(210)], { fill: GREEN, color: C.ink }),
          chord(150, 330, { color: C.blue, width: 2.6 }),
          chord(40, 210),
          ...F(arcLine(c0, R0, 150, 210, { color: C.red, width: 4 }), [0]),
          ...F(arcLine(c0, R0, 40, 150, { color: C.red, width: 4 }), [1, 2, 3]),
          ...F(arcLine(c0, R0, 330, 400, { color: C.teal, width: 4 }), [1]),
          ...oLab(c0, 0.5, 0.1),
          ...names({ A: 150, B: 330, C: 210, D: 40 }),
        ],
        top: 9.2,
        x: X,
        gap: 2,
        lines: ['(1) ∠ABC＝∠ADC＝30°', S`(2) ${A('AD')}＝180°－70°＝110°`, S`∠ABD $=\dfrac{1}{2}\times110^{\circ}=55^{\circ}$`, '(3) ∠ACD＝∠ABD＝55°'],
        captions: ['同弧 AC（另一組數字）', '半圓扣掉弧 BD', '弧的一半', '同弧 AD'],
      }),
      activity: num(
        'b-ex4-practice-q',
        '課本 p.116 隨堂：∠ADC ＝ 44°，弧 BD ＝ 100°',
        [
          ['(1) ∠ABC ＝ ？ 度', '44'],
          ['(2) ∠ABD ＝ ？ 度', '40'],
          ['(3) ∠ACD ＝ ？ 度', '40'],
        ],
        '(1) 同弧 AC，∠ABC＝∠ADC＝44°。(2) 弧 AD＝180°－100°＝80°，∠ABD＝40°。(3) 同弧 AD，∠ACD＝∠ABD＝40°。',
      ),
      notes: '先請學生在圖上描出每個角對的弧。',
    },
    {
      id: 'b-ex5',
      phase: '半完成範例',
      eyebrow: '09 / 例 5：補關鍵步驟',
      title: '圓周角是圓心角的一半：看清楚對哪段弧',
      body: '例 4 看過完整的做法，這一題換你接手：答題區的算式留了空格，把關鍵的數補上，再看步驟對答案。',
      source: src(117),
      figures: [fig('ex5.png', '課本 p.117 例 5 題目'), fig('half-central.png', '課本 p.117 圓周角是圓心角的一半')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.poly([pt(130), pt(60), pt(0), pt(245)], { fill: BLUE, color: C.ink }),
          G.seg(c0, pt(130), { color: C.ink }),
          G.seg(c0, pt(0), { color: C.ink }),
          G.angle(pt(0), c0, pt(130), '130°', { color: C.red }),
          ...F(arcLine(c0, R0, 0, 130, { color: C.red, width: 4 }), [0, 1, 2]),
          ...F(arcLine(c0, R0, 130, 360, { color: C.teal, width: 4 }), [3, 4]),
          ...oLab(c0, -0.1, -0.5),
          ...names({ A: 130, B: 245, C: 0, D: 60 }),
        ],
        top: 9.6,
        x: X,
        gap: 1.8,
        size: 18,
        lines: [S`(1) ∠ABC 對 ${A('ADC')}`, S`∠ABC $=\dfrac{1}{2}\times130^{\circ}=65^{\circ}$`, S`(2) ${A('ADC')} ＝ 130°`, S`${A('ABC')} ＝ 360° － 130°`, S`∠ADC $=\dfrac{1}{2}\times230^{\circ}=115^{\circ}$`],
        captions: ['先找所對的弧', '圓周角是圓心角的一半', '弧的度數等於圓心角 ∠AOC', '∠ADC 所對的是另一段弧', '還是弧的一半'],
        caption: '課本例 5 的方法',
      }),
      activity: num(
        'b-ex5-q',
        '補完例 5 的關鍵步驟（∠AOC ＝ 130°）',
        [
          [S`(1) ∠ABC $=\dfrac{1}{2}$∠AOC ＝ □，□ ＝ ？ 度`, '65'],
          [S`(2) ∠ADC 所對的弧是 ${A('ABC')}：${A('ABC')} ＝ 360° － □，算出 ${A('ABC')} ＝ ？ 度`, '230'],
          [S`∠ADC $=\dfrac{1}{2}$${A('ABC')} ＝ □，□ ＝ ？ 度`, '115'],
        ],
        '(1) ∠ABC＝130°÷2＝65°。(2) 弧 ABC＝360°－130°＝230°，∠ADC＝230°÷2＝115°。',
      ),
      notes: '半完成範例：例 4 是完整示範，這一頁只留關鍵步驟給學生補，下一頁隨堂再完全獨立。課本 p.117：一弧所對圓周角的度數等於其所對圓心角度數的一半。例 5 (2) 容易誤用 130°÷2。',
    },
    {
      id: 'b-ex5-practice',
      phase: '隨堂練習',
      eyebrow: '10 / 例 5 隨堂',
      title: '三張圖，先找角對的弧',
      body: '左圖用另一組數字示範三種圖。課本的題目自己算，只填度數。',
      source: srcDemo(117),
      figures: [fig('ex5-practice.png', '課本 p.117 例 5 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: (() => {
          const r = 2.6, y = 7.4;
          const c1 = [3.2, y], c2 = [10, y], c3 = [16.8, y];
          const f = (c, a, b, v, st) => [
            { ...circ(c[0], c[1], r), focus: [0, 1, 2] },
            { ...G.poly([c, on(c, r, a), on(c, r, v), on(c, r, b)], { fill: GREEN, color: C.ink, width: 1.8 }), step: st },
            { ...dot(c), focus: [0, 1, 2] },
          ];
          return [
            ...f(c1, 200, 340, 90, 0),
            G.lab(c1[0], c1[1] - 0.9, '140°', { size: 13, color: C.red, step: 0 }),
            G.lab(...on(c1, r - 0.65, 90), '∠1', { size: 13, color: '#5a3fd6', step: 0 }),
            G.lab(c1[0], 3.3, '∠1 ＝ 70°', { size: 16, step: 0 }),
            ...f(c2, 329, 31, 180, 1),
            G.lab(c2[0] + 1.15, c2[1], '∠2', { size: 13, color: '#5a3fd6', step: 1 }),
            G.lab(...on(c2, r - 0.7, 180), '31°', { size: 13, color: C.red, step: 1 }),
            G.lab(c2[0], 3.3, '∠2 ＝ 62°', { size: 16, step: 1 }),
            ...f(c3, 210, 330, 270, 2),
            G.lab(c3[0], c3[1] - 0.7, '120°', { size: 13, color: C.red, step: 2 }),
            G.lab(...on(c3, r - 0.7, 270), '∠3', { size: 13, color: '#5a3fd6', step: 2 }),
            G.lab(c3[0], 3.3, '∠3 ＝ 120°', { size: 16, step: 2 }),
          ];
        })(),
        top: 1.2,
        x: 10,
        gap: 1,
        lines: [],
        captions: ['示範一：已知圓心角，求圓周角（另一組數字）：140°÷2＝70°', '示範二：已知圓周角，求圓心角：31°×2＝62°', '示範三：圓周角對的是另一段弧：(360°－120°)÷2＝120°'],
      }),
      activity: num(
        'b-ex5-practice-q',
        '課本 p.117 隨堂：求角的度數',
        [
          ['(1) ∠1 ＝ ？ 度', '50'],
          ['(2) ∠2 ＝ ？ 度', '48'],
          ['(3) ∠3 ＝ ？ 度', '110'],
        ],
        '(1) ∠1＝100°÷2＝50°。(2) ∠2＝2×24°＝48°。(3) ∠3＝(360°－140°)÷2＝110°。',
      ),
      notes: '第 3 小題最容易錯成 70°：∠3 對的是不含 ∠3 頂點的那段弧。',
    },
    {
      id: 'b-error',
      phase: '錯誤分析',
      eyebrow: '11 / 找錯誤',
      title: '小安的圓周角對嗎？',
      body: 'A、B、C、D 在圓 O 上，∠AOC＝110°，D 在較短的弧 AC 上。小安算 ∠ADC＝55°，找出錯在哪裡。',
      source: '對應課本 2-2 p.117 例 5 (2)（自編錯誤分析）',
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.seg(c0, pt(120), { color: C.ink }),
          G.seg(c0, pt(10), { color: C.ink }),
          G.angle(pt(10), c0, pt(120), '110°', { color: C.red }),
          chord(120, 65, { color: C.orange, width: 3 }),
          chord(10, 65, { color: C.orange, width: 3 }),
          ...oLab(c0, -0.1, -0.5),
          ...names({ A: 120, C: 10, D: 65, B: 250 }),
        ],
        top: 8.8,
        x: X,
        gap: 2,
        lines: [S`小安：∠ADC $=\dfrac{1}{2}$∠AOC`, S`$=\dfrac{1}{2}\times110^{\circ}=55^{\circ}$`, '∠ADC 對哪一段弧？', '∠ADC ＝ ？'],
        captions: ['小安的第一行', '小安的第二行', '描出來：頂點 D 對面的那段弧', '自己算出來'],
      }),
      activity: {
        id: 'b-error-q',
        type: 'canvas',
        prompt: '小安寫「∠ADC＝½∠AOC＝55°」。① 圈出錯誤 ② 寫出正確算法與答案 ③ 說明理由',
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('find', '找出錯誤', [[0, '未指出錯誤'], [1, '只說有錯，沒有指出錯在哪裡'], [2, '明確指出錯的是哪一步，並說明錯在哪裡']]),
            crit('fix', '正確計算', [[0, '答案錯誤或未作答'], [1, '列式正確但計算錯'], [2, '列式與計算都正確']]),
            crit('why', '說明理由', [[0, '沒有理由'], [1, '只寫公式'], [2, '能用學過的性質說明為什麼要這樣算']]),
          ],
          'D 在較短的弧 AC 上，∠ADC 所對的弧是不含 D 的弧 ABC＝360°－110°＝250°，所以 ∠ADC＝250°÷2＝125°。小安把所對的弧弄成含 D 的那一段了。',
          '找出錯誤滿分：指出 ∠ADC 所對的弧不是 110° 那一段，而是另一段弧 ABC。正確計算滿分：弧 ABC＝360°－110°＝250°，∠ADC＝125°。說明理由滿分：圓周角所對的弧是不含頂點的那一段，圓周角是那段弧度數的一半。也可以用圓內接四邊形對角互補檢查（第 4 堂才教）：∠ABC＝55°，∠ADC＝180°－55°＝125°。',
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回；可回到具體操作頁把 A 拖到弧 BC 上。',
    },
  ],
};

/* ───────────────────── 第 3 堂：圓周角的應用、半圓、平行弦 ───────────────────── */
const parallelFig = (showAux, o = {}) => {
  const [a, b, cc, d] = o.deg ?? [170, 350, 205, 315];
  return [
    circ(c0[0], c0[1], R0, { fill: 'rgba(18,163,154,.12)' }),
    chord(a, b, { color: C.blue, width: 2.8 }),
    chord(cc, d, { color: C.violet, width: 2.8 }),
    ...names({ A: a, B: b, C: cc, D: d }),
    ...(showAux ?? []),
  ];
};

const lessonC = {
  schemaVersion: 1,
  id: 'g9-2-2c',
  title: '2-2 圓心角、圓周角與弧的關係（3）半圓與平行弦',
  description: '用圓周角與弧的關係解例 6；拖曳圓上的點看見半圓所對的圓周角永遠是直角；調整兩弦看見平行弦所截的弧相等，並寫出例 7 與隨堂的說明。',
  subject: '數學・九年級 2-2',
  duration: 45,
  objectives: ['能把圓周角所對的弧拆成幾段弧的和，求角度與弧度', '能說明並使用「直徑或半圓所對的圓周角是直角」', '能說明一圓中兩弦平行與所截兩弧相等的關係'],
  slides: [
    {
      id: 'c-retrieve',
      phase: '提取練習',
      eyebrow: '01 / 先想起圓周角',
      title: '圓周角 ＝ 所對弧度數的一半',
      body: '對照上一節的 Key point，直接寫出答案。',
      source: '對應課本 2-2 p.118 Key point（題目為自編）',
      figures: [fig('keybox-inscribed.png', '課本 p.118 Key point 圓周角的度數')],
      activity: num(
        'c-retrieve-q',
        '提取：直接寫出答案',
        [
          ['弧的度數 100°，所對圓周角 ＝ ？', '50'],
          ['圓心角 140°，同弧所對圓周角 ＝ ？', '70'],
          ['同弧的兩個圓周角，一個 35°，另一個 ＝ ？', '35'],
        ],
        '(1) 100°÷2＝50°。(2) 140°÷2＝70°。(3) 同弧所對的圓周角相等，35°。',
      ),
      notes: '答錯比例高時，先回上一堂的具體操作頁拖一次。',
    },
    {
      id: 'c-ex6',
      phase: '工作範例',
      eyebrow: '02 / 例 6',
      title: '所對的弧可以拆成幾段',
      body: '∠ABC 對弧 ADC，∠DAB 對弧 DCB，都可以拆成兩段弧相加。先算再看步驟。',
      source: src(118),
      figures: [fig('ex6.png', '課本 p.118 例 6 題目')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.poly([pt(160), pt(230), pt(300), c0, pt(80)], { fill: BLUE, color: C.ink }),
          G.lab(...on(c0, 1.5, 120), '80°', { size: 13, color: C.red }),
          G.lab(...on(c0, R0 - 1, 228), '110°', { size: 13, color: C.red }),
          ...F(arcLine(c0, R0, 160, 230, { color: C.red, width: 4 }), [1, 2]),
          ...F(arcLine(c0, R0, 80, 160, { color: C.teal, width: 4 }), [0, 1, 2, 3, 4]),
          ...F(arcLine(c0, R0, -60, 80, { color: C.orange, width: 4 }), [3, 4, 5]),
          ...oLab(c0, 0.1, -0.5),
          ...names({ A: 230, B: 300, C: 80, D: 160 }),
        ],
        top: 9.8,
        x: X,
        gap: 1.6,
        size: 18,
        lines: [S`(1) ${A('CD')} ＝ ∠COD ＝ 80°`, S`∠ABC $=\dfrac{1}{2}($${A('AD')} ＋ ${A('CD')}$)$`, S`$=\dfrac{1}{2}(70^{\circ}+80^{\circ})=75^{\circ}$`, S`(2) ∠DAB $=\dfrac{1}{2}$${A('CD')} $+\dfrac{1}{2}$${A('BC')}`, S`$110^{\circ}=\dfrac{1}{2}\times80^{\circ}+\dfrac{1}{2}$${A('BC')}`, S`${A('BC')} ＝ 140°`],
        captions: ['圓心角等於弧的度數', '弧 ADC＝弧 AD＋弧 CD', '代入', '弧 DCB＝弧 CD＋弧 BC', '代入', '解出弧 BC'],
        caption: '課本例 6 的方法',
      }),
      activity: num(
        'c-ex6-q',
        '先自己算例 6',
        [
          ['(1) ∠ABC ＝ ？ 度', '75'],
          [S`(2) ${A('BC')} ＝ ？ 度`, '140'],
        ],
        '(1) ∠ABC＝(70°＋80°)÷2＝75°。(2) 110°＝½×80°＋½ 弧 BC，弧 BC＝140°。',
      ),
      notes: '檢查：弧 AD＋弧 CD＋弧 BC＝290°，剩下的弧 AB＝70°，四段合起來 360°。',
    },
    {
      id: 'c-ex6-practice',
      phase: '隨堂練習',
      eyebrow: '03 / 例 6 隨堂',
      title: '等分點：先算一格幾度',
      body: '左圖用 10 等分點示範第一小題的想法。課本是 8 等分點，自己算。',
      source: srcDemo(118),
      figures: [fig('ex6-practice.png', '課本 p.118 例 6 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0, { fill: GREEN }),
          ...Array.from({ length: 10 }, (_, i) => dot(pt(i * 36 + 18))),
          ...F(arcLine(c0, R0, 54, 126, { color: C.red, width: 4 }), [1, 2]),
          chord(54, 198, { color: C.orange, width: 2.6 }),
          chord(126, 198, { color: C.orange, width: 2.6 }),
          ...oLab(c0, 0.3, -0.45),
          ...names({ A: 54, B: 126, C: 198 }),
        ],
        top: 8.6,
        x: X,
        gap: 2.2,
        lines: [S`一格 $360^{\circ}\div10=36^{\circ}$`, S`${A('AB')} $=36^{\circ}\times2=72^{\circ}$`, S`∠ACB $=\dfrac{1}{2}\times72^{\circ}=36^{\circ}$`],
        captions: ['另一組數字：10 等分', '弧 AB 占 2 格', '圓周角是弧的一半'],
      }),
      activity: num(
        'c-ex6-practice-q',
        '課本 p.118 隨堂：8 個等分點',
        [
          ['(1) ∠ACB ＝ ？ 度', '45'],
          ['(2) ∠ABC ＋ ∠ADC ＝ ？ 度', '180'],
        ],
        '(1) 弧 AB 占 2 格，360°×2/8＝90°，∠ACB＝45°。(2) 兩個角對的弧 ADC、ABC 合起來是整個圓，½×360°＝180°。',
      ),
      notes: '第 2 小題預告圓內接四邊形對角互補，下一堂會再遇到。',
    },
    {
      id: 'c-predict',
      phase: '預測',
      eyebrow: '04 / 先猜',
      title: 'C 在半圓上移動，∠ACB 會怎麼變？',
      body: 'AB 是圓的直徑，C 是圓上一點。C 從靠近 A 慢慢移到靠近 B，∠ACB 會怎麼變？先猜，再拖拖看。',
      source: '對應課本 2-2 p.119（預測題自編）',
      visual: 'cards',
      activity: {
        id: 'c-predict-q',
        type: 'single',
        prompt: 'C 從靠近 A 移到靠近 B，∠ACB 會？',
        options: ['越來越大', '越來越小', '先變大再變小', '都不會變'],
        correct: [3],
        explanation: '∠ACB 對的都是半圓，半圓弧 180°，所以 ∠ACB 永遠是 90°。',
      },
      notes: '先公布統計、不公布答案，保留疑問到具體操作頁。',
    },
    {
      id: 'c-semi-explore',
      phase: '具體操作',
      eyebrow: '05 / 拖拖看：半圓',
      title: '直徑對面的圓周角',
      body: '拖橘點 C，看直角記號和三個角的讀數。三角形的形狀變了，什麼沒有變？',
      source: '對應課本 2-2 p.119 圖 13（拖曳操作為自編）',
      interactive: Q.semicircleExplore({ deg: 130 }),
      activity: {
        id: 'c-semi-explore-q',
        type: 'manipulate',
        prompt: '把 C 拖到 ∠CAB＝30° 的位置，看 ∠ACB 和 ∠CBA 各是幾度，再按「送出我的操作」。',
        check: `max(10,min(170,${Q.T('C')}))==60&&!(${Q.nearO('C')})`,
        record: ['Cx', 'Cy'],
        explanation: '∠CAB＝30° 時 C 的圓心角是 60°（弧 BC＝60°），∠ACB＝90°，∠CBA＝60°。',
      },
      notes: '具體操作（CRA）。追問：∠CAB 和 ∠CBA 的和是多少？為什麼一直是 90°？',
    },
    {
      id: 'c-semi-proof',
      phase: '圖式連結',
      eyebrow: '06 / 為什麼是直角',
      title: '直徑所對的圓周角是幾度？',
      body: '把拖出來的現象和上一節的結論連起來。按「下一步」，再回答。',
      source: '對應課本 2-2 p.119 圖 13 與 Key point',
      figures: [fig('semicircle.png', '課本 p.119 半圓的圓周角與 Key point')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          chord(180, 0, { color: C.blue, width: 2.8 }),
          chord(180, 125, { color: C.teal, width: 2.8 }),
          chord(0, 125, { color: C.teal, width: 2.8 }),
          ...F(arcLine(c0, R0, 180, 360, { color: C.red, width: 4 }), [1, 2]),
          ...rightAt(pt(125), pt(180), pt(0), 0.45, { step: 3 }),
          ...oLab(c0, 0, -0.5),
          ...names({ A: 180, B: 0, C: 125, D: 300 }),
        ],
        top: 9.2,
        x: X,
        gap: 2,
        lines: [S`${L('AB')} 是直徑，${A('ADB')} ＝ ？`, S`${A('ADB')} ＝ 180°`, S`∠ACB 對半圓 ${A('ADB')}`, S`∠ACB $=\dfrac{1}{2}\times180^{\circ}=90^{\circ}$`],
        captions: ['題目給的條件，先自己算', '直徑把圓分成兩個半圓', '找所對的弧', '直徑或半圓所對的圓周角是直角'],
      }),
      activity: num(
        'c-semi-proof-q',
        '課本 p.119 圖 13：AB 是直徑',
        [
          [S`${A('ADB')} ＝ ？ 度`, '180'],
          ['∠ACB ＝ ？ 度', '90'],
        ],
        '(1) 半圓弧 180°。(2) ∠ACB＝180°÷2＝90°。',
      ),
      notes: '課本 Key point：直徑或半圓所對的圓周角是直角。',
    },
    {
      id: 'c-semi-practice',
      phase: '隨堂練習',
      eyebrow: '07 / 半圓 隨堂',
      title: '先寫出直角，再用內角和',
      body: '左圖用另一組數字示範。課本的題目自己算。',
      source: srcDemo(119),
      figures: [fig('semi-practice.png', '課本 p.119 半圓的圓周角隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          ...O.arcPts(c0, R0, 0, 180).slice(1).map((q, i) => G.seg(O.arcPts(c0, R0, 0, 180)[i], q, { color: C.ink, width: 2 })),
          chord(180, 0, { color: C.ink, width: 2.4 }),
          chord(180, 56, { color: C.teal, width: 2.6 }),
          chord(0, 56, { color: C.teal, width: 2.6 }),
          ...F(rightAt(pt(56), pt(180), pt(0), 0.45), [0, 1]),
          G.lab(c0[0] - 2.8, c0[1] + 0.6, '28°', { size: 13, color: C.red }),
          ...oLab(c0, 0, -0.5),
          G.lab(c0[0] - R0 - 0.45, c0[1], 'A', { size: 15 }),
          G.lab(c0[0] + R0 + 0.45, c0[1], 'B', { size: 15 }),
          G.lab(...on(c0, R0 + 0.5, 56), 'C', { size: 15 }),
        ],
        top: 9,
        x: X,
        gap: 2,
        lines: [{ text: S`${L('AB')} 是直徑：∠ACB＝90°`, step: 0 }, { text: '∠CAB ＝ 28°', step: 1 }, { text: '∠ABC＝180°－90°－28°', step: 2 }, { text: '＝ 62°', step: 2 }],
        captions: ['半圓所對的圓周角是直角', '另一組數字', '三角形內角和'],
      }),
      activity: num('c-semi-practice-q', '課本 p.119 隨堂', [['∠ABC ＝ ？ 度', '54']], '答案：AB 為直徑，∠ACB＝90°，∠ABC＝180°－90°－36°＝54°。'),
      notes: '課本圖畫了直角記號，但題目沒有寫，要由直徑推出。',
    },
    {
      id: 'c-parallel-explore',
      phase: '具體操作',
      eyebrow: '08 / 調調看：平行弦',
      title: '兩弦平行時，旁邊的兩段弧呢？',
      body: '調三個滑桿，看紅色兩段弧的度數。什麼時候兩段弧一樣大？',
      source: '對應課本 2-2 p.120（滑桿操作為自編）',
      interactive: Q.parallelChordsExplore({ a1: 50, a2: 110, k: 15 }),
      activity: {
        id: 'c-parallel-explore-q',
        type: 'manipulate',
        prompt: S`把兩弦調成平行，而且 ${A('AC')} ＝ 40°，再按「送出我的操作」。`,
        check: 'k==0&&a2-a1==40',
        record: ['a1', 'a2', 'k'],
        explanation: '傾斜 0° 時 AB ∥ CD，弧 AC＝弧 BD。滑桿 a2－a1＝40 時，兩段弧都是 40°。',
      },
      notes: '具體操作（CRA）。追問：傾斜不是 0° 時，兩段弧還相等嗎？這就是下一頁例 7 與隨堂的兩個方向。',
    },
    {
      id: 'c-ex7',
      phase: '工作範例',
      eyebrow: '09 / 例 7',
      title: '連一條弦，把平行變成圓周角',
      body: '連接 BC，圖上多了兩個圓周角 ∠1、∠2。先選關鍵理由，再按「下一步」看完整說明。',
      source: srcChoice(120),
      figures: [fig('ex7.png', '課本 p.120 例 7 題目'), fig('ex7-rule.png', '課本 p.120 平行弦的截弧')],
      interactive: V.figSteps({
        view: VIEW,
        figure: parallelFig([
          ...F(G.seg(pt(350), pt(205), { color: C.red, width: 2.2, dash: true }), [0, 1, 2, 3]),
          ...F(G.angle(pt(170), pt(350), pt(205), '1', { color: C.red }), [1, 2, 3]),
          ...F(G.angle(pt(350), pt(205), pt(315), '2', { color: C.red }), [1, 2, 3]),
          ...F(arcLine(c0, R0, 170, 205, { color: C.teal, width: 4 }), [2, 3]),
          ...F(arcLine(c0, R0, 315, 350, { color: C.orange, width: 4 }), [2, 3]),
        ]),
        top: 9.6,
        x: X,
        gap: 1.7,
        lines: [{ text: S`連接 ${L('BC')}`, step: 0 }, { text: '∠1 ＝ ∠2（內錯角）', step: 1 }, { text: S`∠1 $=\dfrac{1}{2}$${A('AC')}`, step: 2 }, { text: S`∠2 $=\dfrac{1}{2}$${A('BD')}`, step: 2 }, { text: S`故 ${A('AC')} ＝ ${A('BD')}`, step: 3 }],
        captions: ['輔助線', 'AB // CD，平行線的截角性質', '圓周角是弧的一半', '兩邊都是一半，所以兩弧相等：一圓中兩弦平行，所截的弧度數相等'],
        caption: '課本例 7 的說明',
      }),
      activity: {
        id: 'c-ex7-q',
        type: 'single',
        prompt: '例 7：連接 BC 之後，∠1 ＝ ∠2 的理由是什麼？',
        options: ['AB // CD，內錯角相等', '同弧所對的圓周角相等', '等腰三角形底角相等', '半圓所對的圓周角是直角'],
        correct: [0],
        explanation: '∠1、∠2 是平行線 AB、CD 被 BC 所截的內錯角。接著才用圓周角：∠1＝½ 弧 AC，∠2＝½ 弧 BD，所以兩弧相等。',
      },
      notes: '課本這題是說明題，下一頁的隨堂（反過來由弧推平行）讓學生寫完整理由，這一頁只用選擇題確認關鍵步驟。',
    },
    {
      id: 'c-ex7-practice',
      phase: '隨堂練習',
      eyebrow: '10 / 例 7 隨堂',
      title: '反過來：兩弧相等，兩弦平行嗎？',
      body: '在畫布上寫出說明，或寫在紙上拍照。左圖只給骨架，「？」要自己填。',
      source: '對應課本 2-2 p.120（題目同課本）',
      figures: [fig('ex7-practice.png', '課本 p.120 例 7 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: parallelFig(
          [
            ...F(G.seg(pt(170), pt(330), { color: C.red, width: 2.2, dash: true }), [0, 1, 2, 3]),
            ...F(G.angle(pt(30), pt(170), pt(330), '2', { color: C.red }), [1, 2, 3]),
            ...F(G.angle(pt(170), pt(330), pt(230), '1', { color: C.red }), [1, 2, 3]),
          ],
          { deg: [170, 30, 230, 330] },
        ),
        top: 9,
        x: X,
        gap: 2,
        lines: [S`連接 ${L('AD')}`, '用弧表示 ∠1、∠2', '所以 ∠1 ？ ∠2', '兩角是什麼關係？所以？'],
        captions: ['輔助線', '圓周角和所對的弧', '弧 AC＝弧 BD，兩個圓周角的關係', '想一想兩個角的位置，兩直線的關係'],
      }),
      activity: {
        id: 'c-ex7-practice-q',
        type: 'canvas',
        prompt: S`課本 p.120 隨堂：若 ${A('AC')} ＝ ${A('BD')}，試說明 ${L('AB')} 和 ${L('CD')} 互相平行。`,
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('aux', '輔助線與關係式', [[0, '沒有輔助線，也沒有寫出關係'], [1, '有輔助線，但關係沒有寫清楚'], [2, '輔助線和相關的關係都寫清楚']]),
            crit('eq', '中間的推理', [[0, '未說明'], [1, '只有結論，沒有理由'], [2, '由題目條件推得中間結論，理由正確']]),
            crit('par', '最後的結論', [[0, '未說明'], [1, '只有結論，沒有理由'], [2, '寫出判定依據，推得要說明的結論']]),
          ],
          '連接 AD。因為 ∠1＝½ 弧 AC，∠2＝½ 弧 BD，又弧 AC＝弧 BD，所以 ∠1＝∠2。AB、CD 被 AD 所截的內錯角相等，所以 AB // CD。',
          '輔助線滿分：連接 AD，寫出 ∠1＝½ 弧 AC、∠2＝½ 弧 BD。中間推理滿分：由弧 AC＝弧 BD 得 ∠1＝∠2。結論滿分：∠1、∠2 是 AB、CD 被 AD 所截的內錯角，內錯角相等所以 AB // CD。連接 BC 也可以，角的名稱不同，只要內錯角和所對的弧正確即可。',
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。',
    },
    {
      id: 'c-error',
      phase: '錯誤分析',
      eyebrow: '11 / 找錯誤',
      title: '小華的第三段弧對嗎？',
      body: 'AB // CD，弧 AC＝弧 BD＝50°，弧 AB＝100°，求弧 CD。找出小華的錯誤，寫出正確答案和理由。',
      source: '對應課本 2-2 p.120 例 7（自編錯誤分析）',
      interactive: V.figSteps({
        view: VIEW,
        figure: parallelFig(
          [
            ...arcLine(c0, R0, 140, 190, { color: C.red, width: 4 }),
            ...arcLine(c0, R0, 350, 400, { color: C.red, width: 4 }),
            ...arcLine(c0, R0, 40, 140, { color: C.teal, width: 4 }),
            ...oLab(c0, 0, 0.45),
          ],
          { deg: [140, 40, 190, 350] },
        ),
        top: 8.8,
        x: X,
        gap: 2,
        lines: [S`小華：${L('AB')} // ${L('CD')}`, S`所以 ${A('CD')} ＝ ${A('AB')} ＝ 100°`, '平行保證哪兩段弧相等？', S`${A('CD')} ＝ ？`],
        captions: ['題目給的', '小華的結論', '回想例 7', '四段弧合起來是多少？'],
      }),
      activity: {
        id: 'c-error-q',
        type: 'canvas',
        prompt: '小華說「兩弦平行，所以弧 CD＝弧 AB＝100°」。① 圈出錯誤 ② 算出弧 CD ③ 說明理由',
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('find', '找出錯誤', [[0, '未指出錯誤'], [1, '只說有錯，沒有指出錯在哪裡'], [2, '明確指出錯的是哪一步，並說明錯在哪裡']]),
            crit('fix', '正確計算', [[0, '答案錯誤或未作答'], [1, '列式正確但計算錯'], [2, '列式與計算都正確']]),
            crit('why', '說明理由', [[0, '沒有理由'], [1, '理由不完整'], [2, '能用學過的性質說明為什麼要這樣算']]),
          ],
          '兩弦平行時，相等的是兩弦之間的弧 AC、BD，弧 AB 和弧 CD 不一定相等。四段弧的和是 360°，所以弧 CD＝360°－100°－50°－50°＝160°。',
          '找出錯誤滿分：指出平行只保證夾在兩弦之間的弧 AC、BD 相等，不保證弧 AB、弧 CD 相等。正確計算滿分：弧 CD＝360°－100°－50°－50°＝160°。說明理由滿分：由例 7 說明平行弦所截的是中間兩段弧，再用整圓 360° 求第四段；只說四段和 360° 給 1 分。',
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回；可回到調滑桿頁，看平行時弧 AB、弧 CD 不相等。',
    },
  ],
};

/* ───────────────────── 第 4 堂：圓內接四邊形、作切線 ───────────────────── */
const tangentFig = () => {
  const o = [3.8, 5.2], r = 2.6, P = [11.2, 6.4];
  const q = [(o[0] + P[0]) / 2, (o[1] + P[1]) / 2];
  const rq = Math.hypot(P[0] - o[0], P[1] - o[1]) / 2;
  const d = rq * 2, base = Math.atan2(P[1] - o[1], P[0] - o[0]) * (180 / Math.PI), off = Math.acos(r / d) * (180 / Math.PI);
  const M = on(o, r, base + off), N = on(o, r, base - off);
  const longer = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  return [
    circ(o[0], o[1], r, { fill: 'rgba(255,201,60,.30)' }),
    dot(o),
    G.lab(o[0] - 0.45, o[1] - 0.2, 'O', { size: 15 }),
    dot(P),
    G.lab(P[0] + 0.4, P[1] + 0.3, 'P', { size: 15 }),
    G.seg(o, P, { color: C.red, width: 2.2, step: 0, focus: [0, 1, 3] }),
    { type: 'point', x: q[0], y: q[1], color: C.red, step: 1 },
    G.lab(q[0], q[1] + 0.5, 'Q', { size: 15, color: C.red, step: 1 }),
    { ...circ(q[0], q[1], rq, { color: C.red, width: 1.8 }), step: 1, focus: [1, 3] },
    G.seg(P, longer(P, M, 1.25), { color: C.blue, width: 2.8, step: 2, focus: [2, 3] }),
    G.seg(P, longer(P, N, 1.25), { color: C.blue, width: 2.8, step: 2, focus: [2, 3] }),
    { type: 'point', x: M[0], y: M[1], color: C.blue, step: 2 },
    { type: 'point', x: N[0], y: N[1], color: C.blue, step: 2 },
    G.lab(M[0] - 0.05, M[1] + 0.55, 'M', { size: 15, color: '#1d4fa3', step: 2 }),
    G.lab(N[0] - 0.05, N[1] - 0.55, 'N', { size: 15, color: '#1d4fa3', step: 2 }),
    G.seg(o, M, { color: '#6b7394', width: 1.8, dash: true, step: 3 }),
    G.seg(o, N, { color: '#6b7394', width: 1.8, dash: true, step: 3 }),
    ...rightAt(M, o, P, 0.35, { step: 3 }),
    ...rightAt(N, o, P, 0.35, { step: 3 }),
  ];
};

const lessonD = {
  schemaVersion: 1,
  id: 'g9-2-2d',
  title: '2-2 圓心角、圓周角與弧的關係（4）圓內接四邊形',
  description: '拖曳四個頂點看見圓內接四邊形對角互補，用弧的和說明原因；用例 8 與隨堂練習外角等於內對角；由半圓所對圓周角是直角學會過圓外一點作切線，最後做自我檢核與挑錯題。',
  subject: '數學・九年級 2-2',
  duration: 45,
  objectives: ['能說明圓內接四邊形的對角互補', '能用對角互補與外角關係求角度、寫出說明', '能依步驟過圓外一點作圓的切線，並說明為什麼是切線'],
  slides: [
    {
      id: 'd-retrieve',
      phase: '提取練習',
      eyebrow: '01 / 先想起要用的工具',
      title: '互補、圓周角、整圓 360°',
      body: '等一下的說明會用到這三件事，先想起來。',
      source: '銜接課本 2-2 p.118 圓周角；p.121 學習時光機（互補）（題目為自編）',
      interactive: {
        view: VIEW,
        shapes: [
          circ(c0[0], c0[1], R0),
          ...arcLine(c0, R0, 200, 340, { color: C.red, width: 4 }),
          ...arcLine(c0, R0, 340, 560, { color: C.blue, width: 4 }),
          chord(100, 200, { color: C.orange, width: 2.6 }),
          chord(100, 340, { color: C.orange, width: 2.6 }),
          ...names({ A: 100, B: 200, C: 340 }),
          G.lab(X, 8, '互補：兩角的和是 180°', { size: 19, color: '#5a3fd6' }),
          G.lab(X, 5.7, '圓周角 ＝ 所對弧的一半', { size: 19, color: C.red }),
          G.lab(X, 3.4, '整個圓的弧 ＝ 360°', { size: 19, color: '#1d4fa3' }),
        ],
        caption: '紅弧和藍弧合起來是整個圓',
      },
      activity: num(
        'd-retrieve-q',
        '提取：直接寫出答案',
        [
          ['∠1 和 ∠2 互補，∠1 ＝ 65°，∠2 ＝ ？', '115'],
          ['弧的度數 140°，所對圓周角 ＝ ？', '70'],
          ['圓被分成兩段弧，一段 140°，另一段 ＝ ？', '220'],
        ],
        '(1) 180°－65°＝115°。(2) 140°÷2＝70°。(3) 360°－140°＝220°。',
      ),
      notes: '第 2、3 題合起來：另一段弧 220° 所對的圓周角是 110°，和 70° 互補，預告今天的主題。',
    },
    {
      id: 'd-predict',
      phase: '預測',
      eyebrow: '02 / 先猜',
      title: '四個頂點都在圓上，對角有什麼關係？',
      body: '四邊形 ABCD 的四個頂點都在圓周上，叫做圓內接四邊形。∠A＝70°，∠C 會是多少？先猜。',
      source: '對應課本 2-2 p.121（預測題自編）',
      figures: [fig('cyclic-def.png', '課本 p.121 圓內接四邊形的定義')],
      activity: {
        id: 'd-predict-q',
        type: 'single',
        prompt: '圓內接四邊形 ABCD 中，∠A＝70°，∠C 是幾度？',
        options: ['70°', '110°', '140°', '條件不夠，不一定'],
        correct: [1],
        explanation: '∠A、∠C 對的兩段弧合起來是整個圓，所以 ∠A＋∠C＝180°，∠C＝110°。',
      },
      notes: '先公布統計、不公布答案，保留疑問到具體操作頁。選 70° 的同學把平行四邊形的性質搬過來了。',
    },
    {
      id: 'd-explore',
      phase: '具體操作',
      eyebrow: '03 / 拖拖看：對角',
      title: '拖曳四個頂點，看對角的和',
      body: '先固定 A、C，拖 B 或 D 把 ∠A 調成 110°；再拖 A 觀察 ∠A 有沒有變。紅色是一組對角、藍色是另一組。四邊形的形狀變了，什麼沒有變？',
      source: '對應課本 2-2 p.121（拖曳操作為自編）',
      interactive: Q.cyclicExplore({ degs: [140, 210, 320, 50] }),
      activity: {
        id: 'd-explore-q',
        type: 'manipulate',
        prompt: '拖曳頂點，把 ∠A 調成 110°，看 ∠C 是幾度，再按「送出我的操作」。',
        check: `mod(${Q.T('D')}-${Q.T('B')},360)==220`,
        record: ['Ax', 'Ay', 'Bx', 'By', 'Cx', 'Cy', 'Dx', 'Dy'],
        explanation: '∠A＝110° 時，它對的弧 BCD＝220°，另一段弧 BAD＝140°，∠C＝70°，∠A＋∠C＝180°。',
      },
      notes: '具體操作（CRA）。提示：∠A 由 B、D 的位置決定，A 自己移動不會改變 ∠A。請學生觀察這件事和同弧圓周角的關係。',
    },
    {
      id: 'd-proof',
      phase: '圖式連結',
      eyebrow: '04 / 為什麼互補',
      title: '對角所對的兩段弧，合起來是整個圓',
      body: '∠A 對弧 BCD，∠C 對弧 BAD。按「下一步」，把拖出來的現象用弧說明。',
      source: '對應課本 2-2 p.121 說明與 Key point（IRS 數字為自編）',
      figures: [fig('cyclic-def.png', '課本 p.121 圓內接四邊形的定義'), fig('keybox-cyclic.png', '課本 p.121 Key point 圓內接四邊形的性質')],
      interactive: V.figSteps({
        view: VIEW,
        figure: [
          circ(c0[0], c0[1], R0),
          G.poly([pt(145), pt(235), pt(320), pt(30)], { fill: GREEN, color: C.ink }),
          ...F(arcLine(c0, R0, 235, 390, { color: C.red, width: 4 }), [0, 1, 2, 3]),
          ...F(arcLine(c0, R0, 30, 235, { color: C.blue, width: 4 }), [0, 1, 2, 3]),
          ...F(G.angle(pt(30), pt(145), pt(235), '', { color: C.red }), [0, 1, 2, 3]),
          ...F(G.angle(pt(235), pt(320), pt(30), '', { color: C.blue }), [0, 1, 2, 3]),
          ...names({ A: 145, B: 235, C: 320, D: 30 }),
        ],
        top: 9.8,
        x: X,
        gap: 1.6,
        lines: [{ text: S`∠A $=\dfrac{1}{2}$${A('BCD')}`, step: 0 }, { text: S`∠C $=\dfrac{1}{2}$${A('BAD')}`, step: 0 }, { text: '∠A ＋ ∠C', step: 1 }, { text: S`$=\dfrac{1}{2}($${A('BCD')} ＋ ${A('BAD')}$)$`, step: 1 }, { text: S`$=\dfrac{1}{2}\times360^{\circ}=180^{\circ}$`, step: 2 }, { text: '同理，∠B＋∠D＝180°', step: 3 }],
        captions: ['每個角都是對面那段弧的一半', '兩段弧合起來', '合起來就是整個圓', '圓內接四邊形的對角互補'],
      }),
      activity: num(
        'd-proof-q',
        '圓內接四邊形 ABCD',
        [
          ['∠A ＝ 70°，∠C ＝ ？ 度', '110'],
          ['∠B ＝ 95°，∠D ＝ ？ 度', '85'],
        ],
        '(1) 180°－70°＝110°。(2) 180°－95°＝85°。對角互補。',
      ),
      notes: '課本 p.121 說明。回到預測頁：∠C＝110°。',
    },
    {
      id: 'd-ex8',
      phase: '半完成範例',
      eyebrow: '05 / 例 8：補關鍵步驟',
      title: '圓內接四邊形的外角',
      body: '上一頁看過完整的說明，這一題換你接手：題目留了空格，在畫布上補完並寫出理由，或寫在紙上拍照；公布後再按「下一步」對照。',
      source: src(121),
      figures: [fig('ex8.png', '課本 p.121 例 8 題目')],
      interactive: V.figSteps({
        view: VIEW,
        figure: (() => {
          const a = 130, b = 205, cc = 305, d = 70;
          const E = (() => {
            const pb = pt(b), pc = pt(cc);
            return [pc[0] + (pc[0] - pb[0]) * 0.32, pc[1] + (pc[1] - pb[1]) * 0.32];
          })();
          return [
            circ(c0[0], c0[1], R0),
            G.poly([pt(a), pt(b), pt(cc), pt(d)], { fill: 'rgba(47,128,237,.10)', color: C.ink }),
            G.seg(pt(cc), E, { color: C.ink }),
            ...F(G.angle(pt(d), pt(a), pt(b), '', { color: C.blue }), [0, 3, 4]),
            ...F(G.angle(pt(b), pt(cc), pt(d), '', { color: C.teal }), [0, 1, 2]),
            ...F(G.angle(E, pt(cc), pt(d), '1', { color: C.red }), [1, 2, 3, 4]),
            ...names({ A: a, B: b, C: cc, D: d }),
          ];
        })(),
        top: 9.6,
        x: X,
        gap: 1.75,
        lines: ['圓內接四邊形 ABCD', '∠BAD ＋ ∠BCD ＝ 180°', '又 ∠1 ＋ ∠BCD ＝ 180°', '兩式的左邊相等', '故 ∠BAD ＝ ∠1'],
        captions: ['確認條件', '對角互補', '∠1 和 ∠BCD 組成平角', '都等於 180°：∠BAD＋∠BCD＝∠1＋∠BCD', '兩邊都扣掉 ∠BCD'],
        caption: '課本例 8 的說明',
      }),
      activity: {
        id: 'd-ex8-q',
        type: 'canvas',
        prompt: '課本 p.121 例 8：四邊形 ABCD 為圓內接四邊形，試說明 ∠1＝∠BAD。補完空格並寫出理由：① ∠BAD＋∠BCD＝□，理由？ ② ∠1＋∠BCD＝□，理由？ ③ 由 ①、② 說明 ∠1＝∠BAD。',
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('step1', '步驟 ①', [[0, '沒有補或補錯'], [1, '空格正確，但缺理由'], [2, '空格和理由都正確']]),
            crit('step2', '步驟 ②', [[0, '沒有補或補錯'], [1, '空格正確，但缺理由'], [2, '空格和理由都正確']]),
            crit('end', '步驟 ③', [[0, '沒有結論'], [1, '只寫結論，沒有推理'], [2, '由前兩步推得結論，過程完整']]),
          ],
          '因為四邊形 ABCD 是圓內接四邊形，所以 ∠BAD＋∠BCD＝180°。又 ∠1＋∠BCD＝180°，得 ∠BAD＋∠BCD＝∠1＋∠BCD，故 ∠BAD＝∠1。',
          '步驟 ① 滿分：∠BAD＋∠BCD＝180°，理由是圓內接四邊形對角互補。步驟 ② 滿分：∠1＋∠BCD＝180°，理由是兩角組成平角。步驟 ③ 滿分：由兩式相等，同減 ∠BCD，得 ∠1＝∠BAD。',
        ),
      },
      notes: '半完成範例：d-proof 是完整說明，這一頁留關鍵步驟給學生補，下一頁隨堂再完全獨立。先讓學生寫，收件後再按「下一步」對照。結論：圓內接四邊形的外角等於它的內對角，下一頁隨堂第 2 小題會用到。',
    },
    {
      id: 'd-ex8-practice',
      phase: '隨堂練習',
      eyebrow: '06 / 例 8 隨堂',
      title: '對角互補、外角等於內對角',
      body: '左圖用另一組數字示範。課本的題目自己算。',
      source: srcDemo(122),
      figures: [fig('ex8-practice.png', '課本 p.122 例 8 隨堂練習')],
      interactive: V.figSteps({
        view: VIEW,
        figure: (() => {
          const a = 150, b = 210, cc = 350, d = 60;
          const pb = pt(b), pc = pt(cc);
          const E = [pc[0] + (pc[0] - pb[0]) * 0.2, pc[1] + (pc[1] - pb[1]) * 0.2];
          return [
            circ(c0[0], c0[1], R0),
            G.poly([pt(a), pt(b), pt(cc), pt(d)], { fill: GREEN, color: C.ink }),
            G.seg(pt(cc), E, { color: C.ink }),
            dot(E),
            G.lab(E[0] + 0.35, E[1] + 0.3, 'E', { size: 15 }),
            G.lab(...on(c0, R0 - 1, 150), '105°', { size: 13, color: C.red }),
            G.lab(...on(c0, R0 - 0.9, 212), '80°', { size: 13, color: C.red }),
            ...names({ A: a, B: b, C: cc, D: d }),
          ];
        })(),
        top: 9.4,
        x: X,
        gap: 1.8,
        lines: [{ text: '∠ABC ＝ 80°', step: 0 }, { text: '∠BAD ＝ 105°', step: 0 }, { text: '∠ADC ＝ 180° － 80°', step: 1 }, { text: '＝ 100°', step: 1 }, { text: '∠DCE ＝ ∠BAD ＝ 105°', step: 2 }],
        captions: ['另一組數字', '對角互補', '外角等於內對角'],
      }),
      activity: num(
        'd-ex8-practice-q',
        '課本 p.122 隨堂：∠ABC ＝ 70°，∠BAD ＝ 115°',
        [
          ['(1) ∠ADC ＝ ？ 度', '110'],
          ['(2) ∠DCE ＝ ？ 度', '115'],
        ],
        '(1) 對角互補，∠ADC＝180°－70°＝110°。(2) 外角等於內對角，∠DCE＝∠BAD＝115°。',
      ),
      notes: '可以請學生用第 1 小題的方法驗算：∠BCD＝180°－115°＝65°，∠DCE＝180°－65°＝115°。',
    },
    {
      id: 'd-tangent',
      phase: '圖式連結',
      eyebrow: '07 / 過圓外一點作切線',
      title: '怎麼找到切點？',
      body: '要讓 PM 是切線，就要找到 M 使 ∠OMP＝90°。先在紙上用尺規照課本作一次，按「下一步」看作法，再回答為什麼。',
      source: '對應課本 2-2 p.122 圖 14、圖 15（尺規作圖在紙上做；理由選擇題為自編）',
      figures: [fig('tangent-construct.png', '課本 p.122 過圓外一點作切線')],
      interactive: V.figSteps({
        view: VIEW,
        figure: tangentFig(),
        top: 9.4,
        x: 16.2,
        gap: 1.7,
        size: 16,
        lines: [S`(1) 連接 ${L('OP')}`, S`(2) 以 ${L('OP')} 為直徑作圓 Q`, { text: '(3) 交圓 O 於 M、N', step: 2 }, { text: '作直線 PM、PN', step: 2 }, { text: '∠OMP ＝ ∠ONP ＝ 90°', step: 3 }],
        captions: ['想法：找到 M，使 ∠OMP＝90°', 'Q 是 OP 的中點，也是新圓的圓心', '兩圓的交點 M、N 就是切點', '半圓所對的圓周角是直角，半徑垂直 PM，所以 PM 是切線'],
      }),
      activity: {
        id: 'd-tangent-q',
        type: 'single',
        prompt: '直接使用哪個性質可知 ∠OMP＝90°？',
        options: ['OP 是圓 Q 的直徑，半圓所對的圓周角是直角', '切線段 PM、PN 等長', '圓內接四邊形的對角互補', '弦心距垂直平分弦'],
        correct: [0],
        explanation: 'M 在圓 Q 上，OP 是圓 Q 的直徑，所以 ∠OMP 是半圓所對的圓周角，90°。半徑 OM 垂直 PM，PM 就是圓 O 的切線。',
      },
      notes: '學生在紙上用尺規作圖，老師巡視。課本 QR Code 有作圖影片（未收入，需要時老師自行開啟）。四邊形 PMON 是圓 Q 的內接四邊形。',
    },
    {
      id: 'd-check',
      phase: '交錯練習',
      eyebrow: '08 / 自我檢核',
      title: '課本的自我檢核：哪些說法正確？',
      body: '四個說法各對應一個重點。先在腦中判斷，再把正確的都勾起來。',
      source: '對應課本 2-2 p.123 自我檢核 1–4',
      figures: [fig('selfcheck-1.png', '課本 p.123 自我檢核 1、2'), fig('selfcheck-2.png', '課本 p.123 自我檢核 3、4')],
      activity: {
        id: 'd-check-q',
        type: 'multiple',
        prompt: '選出所有正確的說法',
        options: [S`第 1 題：${A('AB')} ＝ 60°，則 ∠AOB ＝ 60°`, S`第 2 題：${A('AC')} ＝ 60°，則 ∠ABC ＝ 60°`, '第 3 題：∠AOC ＝ 80°，則 ∠ABC ＝ 40°', S`第 4 題：${L('AB')} 為直徑，則 △ABC 為直角三角形`],
        correct: [0, 2, 3],
        explanation: '第 2 題錯：∠ABC 是圓周角，∠ABC＝½×60°＝30°。其他三題正確：圓心角等於弧的度數，圓周角是圓心角的一半，直徑所對的圓周角是直角。',
      },
      notes: '課本 p.123 自我檢核，教用版答案：1 是、2 否、3 是、4 是。',
    },
    {
      id: 'd-error',
      phase: '錯誤分析',
      eyebrow: '09 / 挑錯題',
      title: '小翊和小妍，誰說得對？',
      body: 'AC 是直徑。判斷兩人的說法是否正確，並說明理由。提示：角的頂點在哪裡？',
      source: '對應課本 2-2 p.125 挑錯題（判斷兩人說法同課本；③ 比較兩弧大小是依教用版解析改寫的延伸小題）',
      figures: [fig('find-error.png', '課本 p.125 挑錯題')],
      activity: {
        id: 'd-error-q',
        type: 'canvas',
        prompt: '判斷小翊、小妍的說法是否正確。① 圈出錯誤 ② 寫出理由 ③ 比較弧 AB 和弧 CD 哪一個比較大',
        canvas: 'grid',
        allowPhoto: true,
        aiAllowed: true,
        rubric: rubric(
          [
            crit('yi', '小翊', [[0, '判斷錯誤'], [1, '判斷正確，但沒有理由'], [2, '判斷正確，理由完整']]),
            crit('yan', '小妍', [[0, '判斷錯誤'], [1, '判斷正確，但理由不清楚'], [2, '判斷正確，理由完整']]),
            crit('fix', '比較兩弧（延伸）', [[0, '沒有比較'], [1, '只寫出大小，沒有推理'], [2, '比較結果正確，推理完整']]),
          ],
          '小翊正確：∠CAB 和 ∠CDB 所對的弧都是弧 BC。小妍錯誤：E 不是圓心，∠AEB、∠CED 不是圓心角。弧 AB＝∠AOB＞∠AEB＝∠CED＞∠COD＝弧 CD（外角大於不相鄰的內角），故弧 AB＞弧 CD。',
          '小翊滿分：正確，∠CAB、∠CDB 都是弧 BC 所對的圓周角，同弧所對的圓周角相等。小妍滿分：錯誤，∠AEB、∠CED 的頂點 E 不是圓心，也不在圓上，不能由這兩個角相等推得兩弧相等；學生只指出 E 不是圓心、不能推得兩弧相等，這個向度就可得滿分。比較兩弧滿分：用外角比較，弧 AB＝∠AOB＞∠AEB＝∠CED＞∠COD＝弧 CD，所以弧 AB＞弧 CD。③ 就是教用版 p.125 寫的理由，依圖中 O、E 的位置（E 在 O 和 C 之間）用外角比較。',
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。對照教用版 p.125：小翊正確、小妍錯誤。',
    },
  ],
};

// 只用課本原題：題目 ID → 保留前幾小題。2-2 的隨堂一開始就只寫課本原題，這裡確認題數，並整理解析。
textbookOnly([lessonA, lessonB, lessonC, lessonD], {
  'a-ex1-practice-q': 1,
  'b-ex4-practice-q': 3,
  'b-ex5-practice-q': 3,
  'c-ex6-practice-q': 2,
  'c-semi-practice-q': 1,
  'd-ex8-practice-q': 2,
});

// 手機上圖會縮小、字級不變，行距跟著變窄：逐步算式的分數用 \tfrac（較矮），上下兩行才不會疊在一起。
for (const lesson of [lessonA, lessonB, lessonC, lessonD])
  for (const slide of lesson.slides)
    for (const shape of slide.interactive?.shapes ?? [])
      if (shape.type === 'text' && shape.step !== undefined) shape.text = shape.text.replaceAll(S`\dfrac`, S`\tfrac`);

for (const lesson of [lessonA, lessonB, lessonC, lessonD]) {
  const file = join(root, 'content/lessons', `${lesson.id}.json`);
  await writeFile(file, JSON.stringify(lesson, null, 2) + '\n');
  console.log(`寫入 ${file}（${lesson.slides.length} 頁）`);
}
