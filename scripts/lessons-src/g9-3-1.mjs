// 九上 3-1 證明與推理：由 agent 依課本與教用版紅字答案製作的 5 堂課。
// 來源清單：content/sources/g9-3-1-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-3-1.mjs  → content/lessons/g9-3-1*.json，再執行 npm run lessons 驗證。
// 幾何證明的例題、隨堂、錯誤分析：左圖右式逐行呈現（已知 → 推論 → 理由），這一行用到的邊、角同一步亮起來（viz-g9-3-1.mjs 的 proof）。
// 隨堂的示範用另一組數字或另一個同結構的題目（自編）；錯誤分析只給同學的寫法，有問題的地方留「？」。
// 數值題答案的核算在 g9-3-1-check.py（讀 scripts/lessons-src/g9-3-1-checks.json）。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as P from './viz-g9-3-1.mjs';
import { textbookOnly } from './textbook-only.mjs';

const { G } = V;
const { pt, lerp, foot, meet, polar, poly, shade, line, hi, tick, right, ang, names, dot, proof, VIEW } = P;
const { RED, BLUE, ORANGE, TEAL, VIOLET, INK, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK } = P;
const { OL, AN, TR, CONG, SIM, PAR } = P;
const S = String.raw;
/** 出場券等作答頁的示意圖：沒有步驟（學生端作答時步驟會鎖住、圖變暗），整張圖一直清楚顯示。 */
const staticFig = ({ figure, lines, x = 14.6, top = 8.8, gap = 1.5, size = 17, caption }) => ({
  view: VIEW,
  shapes: [
    ...figure.flat(3),
    ...lines.map((l, i) => ({ type: 'text', x, y: top - i * gap, text: l.text, size, color: INK })),
  ],
  ...(caption ? { caption } : {}),
});
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g9-3-1/${file}.png`, alt });
const src = (p) => `對應課本 3-1 p.${p}（題目同課本）`;
const srcDemo = (p) => `對應課本 3-1 p.${p}（IRS 是課本原題；左圖的示範題目與數字為自編）`;
const srcChoice = (p) => `對應課本 3-1 p.${p}（課本是證明題，這裡改成選出關鍵的一步或理由，選項為自編）`;

/* ───────────── 數值題：每一小題帶驗算式，寫進 checks 檔由 g9-3-1-check.py 用 SymPy 核算 ───────────── */
const checks = [];
const num = (id, prompt, items, explanation, extra = {}) => {
  items.forEach(([p, a, chk], i) => {
    if (!chk) throw new Error(`${id} 第 ${i + 1} 小題沒有驗算式`);
    checks.push({ id: `${id}#${i + 1}`, prompt: p, answer: a, check: chk });
  });
  return { id, type: 'numeric', prompt, items: items.map(([p, a]) => ({ prompt: p, answer: a })), explanation, ...extra };
};
// 正解放在哪一個位置由題目 id 決定（雜湊），不要都在第一個；其他選項維持原來的相對順序
const spot = (id, n) => [...id].reduce((h, c) => (h * 37 + c.charCodeAt(0)) % 9973, 11) % n;
const single = (id, prompt, options, correct, explanation) => {
  const opts = options.filter((_, i) => i !== correct);
  const at = spot(id, options.length);
  opts.splice(at, 0, options[correct]);
  return { id, type: 'single', prompt, options: opts, correct: [at], explanation };
};
const multiple = (id, prompt, options, correct, explanation) => ({ id, type: 'multiple', prompt, options, correct, explanation });
const rubric = (criteria, reference, graderNotes) => ({ criteria, reference, ...(graderNotes ? { graderNotes } : {}) });
// 規準等級會送到學生端（成功標準），只寫能力描述；本題的算式與答案放 reference、graderNotes（公布前會遮蔽）。
const crit = (id, label, levels) => {
  for (const [, d] of levels) if (/[0-9xy²√＝=÷＋+−()（）△∠]/.test(d)) throw new Error(`${id} 的等級描述不可含算式或答案：${d}`);
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
// 錯誤分析的「找出問題」：只說有錯 0 分；指出第一個錯的步驟 1 分；再說明錯因 2 分（三堂共用）
const FIND_LEVELS = [[0, '沒有指出是哪一步，或只說有錯'], [1, '指出第一個有問題的步驟，但沒有說明原因'], [2, '指出第一個有問題的步驟，並說明原因']];
const canvas = (id, prompt, r) => ({ id, type: 'canvas', prompt, canvas: 'grid', allowPhoto: true, aiAllowed: true, rubric: r });
const short = (id, prompt, r) => ({ id, type: 'short', prompt, aiAllowed: true, rubric: r });
const reflect = (id, prompt, source) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  visual: 'cards',
  notes: '3 分以下的學生，下節課開頭用提取練習再做一次；證明題可以請 4、5 分的同學上台口述每一行的理由。',
  activity: { id: `${id}-q`, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
const lesson = (id, n, sub, description, objectives, slides) => ({
  schemaVersion: 1,
  id,
  title: `3-1 證明與推理（${n}）${sub}`,
  description,
  subject: '數學・九年級 3-1',
  duration: 45,
  objectives,
  slides,
});
const WORKED = '鷹架安排：工作範例先讓學生看圖說出「已知」和「求證」，再按「下一步」一行一行看證明；每一行都問「這一行的理由是什麼？」。';
const SOLO = '鷹架安排：隨堂先請學生在課本上獨立寫完，再開放 IRS；左圖是同結構的另一題，寫完再看。';
const ERR = '收件後按「AI 批改」，覆核後發回。挑一兩份典型的錯誤投影出來，請全班說出「哪一行、為什麼、怎麼改」。';

/* ═════════════════════ 圖形 ═════════════════════ */
// 等腰三角形（引例、證明的寫法）
const iso = { A: pt(4.6, 9.6), B: pt(1, 1.6), C: pt(8.2, 1.6), D: pt(4.6, 1.6) };
const isoBase = (o = {}) => [
  poly([iso.A, iso.B, iso.C], fYELLOW),
  line(iso.A, iso.D, { color: INK }),
  ...(o.marks === false ? [] : [...tick(iso.A, iso.B), ...tick(iso.A, iso.C), ang(iso.B, iso.A, iso.D, '', RED), ang(iso.D, iso.A, iso.C, '', RED)]),
  ...names({ A: [iso.A, 0, 0.45], B: [iso.B, -0.4, -0.3], C: [iso.C, 0.4, -0.3], D: [iso.D, 0, -0.55] }),
];

// 例 1：等腰三角形兩腰上的高
const e1 = (() => {
  const A = pt(4.6, 9.8), B = pt(1, 1.4), C = pt(8.2, 1.4);
  return { A, B, C, D: foot(B, A, C), E: foot(C, A, B) };
})();
const e1Base = (extra = []) => [
  poly([e1.A, e1.B, e1.C], fYELLOW),
  line(e1.B, e1.D, { color: RED, width: 2.2 }),
  line(e1.C, e1.E, { color: BLUE, width: 2.2 }),
  ...right(e1.D, e1.A, e1.B),
  ...right(e1.E, e1.A, e1.C),
  ...names({ A: [e1.A, 0, 0.45], B: [e1.B, -0.4, -0.3], C: [e1.C, 0.4, -0.3], D: [e1.D, 0.45, 0.1], E: [e1.E, -0.45, 0.1] }),
  ...extra,
];
// 隨堂：中點（課本）／三等分點（示範）
const midFig = (t, extra = []) => {
  const A = pt(4.6, 9.8), B = pt(1, 1.4), C = pt(8.2, 1.4);
  const D = lerp(A, B, t), E = lerp(A, C, t);
  return {
    A, B, C, D, E,
    base: [
      poly([A, B, C], fPINK),
      line(B, E),
      line(C, D),
      ...names({ A: [A, 0, 0.45], B: [B, -0.4, -0.3], C: [C, 0.4, -0.3], D: [D, -0.45, 0.1], E: [E, 0.45, 0.1] }),
      ...extra,
    ],
  };
};

/* ═════════════════════ 第 1 堂：幾何證明的意義與寫法 ═════════════════════ */
const lessonA = (() => {
  // 平行線截角（Are You Ready）
  const T1 = [7.2, 10.2], T2 = [2.4, 0.8];
  const L1 = 7.5, L2 = 3.5;
  const P1 = meet(T1, T2, [0, L1], [1, L1]), P2 = meet(T1, T2, [0, L2], [1, L2]);
  const ex = (() => {
    const { A, B, C, D, E } = e1;
    return { A, B, C, D, E };
  })();
  const mid = midFig(1 / 2);
  const tri3 = midFig(1 / 3);
  const bow = { A: pt(1, 9), B: pt(2, 2), C: pt(9, 9), D: pt(8, 2), E: pt(5, 5) };
  const xa = { E: pt(4.8, 5.6), A: pt(1.4, 3.8), B: pt(8.2, 7.4), C: pt(2.0, 8.0), D: pt(7.6, 3.2) };
  return lesson(
    'g9-3-1a',
    1,
    '幾何證明的意義與寫法',
    '認識幾何證明：分清楚題目給了什麼、要推出什麼，學會分析證明的路徑，再一行一行寫出有理由的證明。例 1 與隨堂附課本截圖，證明逐行呈現、圖上同步亮出用到的邊和角。',
    ['能分辨一個證明題的條件與要證明的事', '能分析證明的路徑，並寫出有條理的證明', '能利用三角形全等性質證明兩線段相等，並寫出每一步的理由'],
    [
      {
        id: 'a-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起八下的平行線',
        title: '平行線的截角性質',
        body: '證明時常用到八下學過的性質。先想起平行線的三種截角，再做兩題。',
        source: '對應課本 3-1 p.131 Are You Ready（IRS 的角度為自編）',
        figures: [fig('ready-parallel', '課本 p.131 Are You Ready 平行線的截角性質'), fig('ready-perp', '課本 p.131 Are You Ready 中垂線與角平分線的判別性質')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            line([0.4, L1], [9.4, L1], { width: 2.2 }),
            line([0.4, L2], [9.4, L2], { width: 2.2 }),
            line(T1, T2, { width: 2.2 }),
            G.lab(9.7, L1 + 0.35, '$L_1$', { size: 15 }),
            G.lab(9.7, L2 + 0.35, '$L_2$', { size: 15 }),
            { ...ang([0.4, L1], P1, T2, '1', RED), focus: [0, 1, 2, 3] },
            { ...ang([0.4, L2], P2, T2, '4', BLUE), focus: [1, 3] },
            { ...ang([9.4, L2], P2, T1, '3', ORANGE), focus: [2, 3] },
            { ...ang(T1, P2, [0.4, L2], '2', TEAL), focus: [3] },
          ],
          top: 9.4,
          x: 14.8,
          gap: 1.9,
          size: 17,
          lines: [S`$L_1\;//\;L_2$`, '同位角相等：∠1＝∠4', '內錯角相等：∠1＝∠3', '同側內角互補：∠1＋∠2＝180°'],
          captions: ['兩平行線被一直線所截', '同位角：位置一樣（都在左下）', '內錯角：在兩線之間、截線的兩側', '同側內角：在兩線之間、截線的同一側，加起來 180°'],
        }),
        activity: num(
          'a-retrieve-q',
          '左圖中 L₁ // L₂，∠1＝68°',
          [
            ['∠4（同位角）＝？ 度', '68', '68'],
            ['∠2（同側內角）＝？ 度', '112', '180-68'],
          ],
          '(1) 同位角相等，∠4＝∠1＝68°。(2) 同側內角互補，∠2＝180°－68°＝112°。這些性質都可以當作證明的理由。',
        ),
        notes: '課本 p.131 Are You Ready 的教用答案：(1) ∠1＝∠4 (2) ∠1＝∠3 (3) ∠1＋∠2＝180°；中垂線、角平分線兩題：F 在 AE 的中垂線上；F 在 ∠E 的角平分線上。中垂線與角平分線的判別性質只放截圖，口頭複習即可。',
      },
      {
        id: 'a-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '量了 5 個，就能說「一定」嗎？',
        body: '小翊畫了 5 個等腰三角形，量出頂角平分線都把底邊平分，於是說「所有等腰三角形都會這樣」。先猜。',
        source: '對應課本 3-1 p.132 引例（情境與選項為自編）',
        figures: [fig('intro-q', '課本 p.132 引例的題目')],
        activity: single(
          'a-predict-q',
          '小翊這樣說，可以嗎？',
          ['可以，5 個都成立就夠了', '不行，要量 100 個以上才夠', '不行，量再多個都只是例子，要用推理說明', '不行，這件事不一定成立'],
          2,
          '量得再多也只是「舉例」，等腰三角形有無限多個，量不完；量也會有誤差。要用已知條件和已確認的性質一步一步推理，才是「證明」。這件事是對的，今天就來證明它。',
        ),
        notes: '先公布統計、不公布答案，保留疑問到下一頁的拖拉操作。',
      },
      {
        id: 'a-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '角平分線什麼時候會平分底邊？',
        body: '拖橘點 A，紫色線一直平分 ∠A。看 BD、CD 什麼時候一樣長。',
        source: '對應課本 3-1 p.132 引例（可拖曳的三角形為自編）',
        interactive: P.bisectorExplore(),
        activity: {
          id: 'a-explore-q',
          type: 'manipulate',
          prompt: '把 A 拖到 BD＝CD 的位置，再按「送出我的操作」。',
          check: 'Ax==5',
          record: ['Ax', 'Ay'],
          explanation: 'A 要在 BC 的正上方中間（AB＝AC，等腰）時，BD 才等於 CD。拖到不同高度都成立——但拖再多次也還是例子，下一頁開始證明。',
        },
        notes: '具體操作（CRA）。追問：A 拖到等腰的位置，換不同高度，BD＝CD 都成立嗎？這樣算證明了嗎？（還不算：只試了幾個位置）',
      },
      {
        id: 'a-given',
        phase: '圖式連結',
        eyebrow: '04 / 已知與求證',
        title: '題目給了什麼？要推出什麼？',
        body: '證明的第一步：把題目分成「已知條件」和「求證結論」。按「下一步」，看它們在圖上的位置。',
        source: '對應課本 3-1 p.132（IRS 選項為自編）',
        figures: [fig('intro-q', '課本 p.132 引例的題目')],
        interactive: proof({
          figure: isoBase({ marks: false }),
          rows: [
            { t: '等腰 △ABC，AD 平分 ∠BAC', s: 0 },
            { t: S`已知：${OL('AB')}＝${OL('AC')}`, s: 1, color: '#1d4fa3', hl: [hi(iso.A, iso.B, BLUE), hi(iso.A, iso.C, BLUE), ...tick(iso.A, iso.B), ...tick(iso.A, iso.C)] },
            { t: S`已知：${AN('BAD')}＝${AN('CAD')}`, s: 2, color: '#1d4fa3', hl: [ang(iso.B, iso.A, iso.D, '', RED), ang(iso.D, iso.A, iso.C, '', RED)] },
            { t: S`求證：${OL('AD')} 平分 ${OL('BC')}`, s: 3, hl: [hi(iso.B, iso.D, ORANGE, { dash: true }), hi(iso.D, iso.C, ORANGE, { dash: true })] },
          ],
          captions: ['題目：等腰 △ABC 中，∠BAC 的平分線交 BC 於 D', '已知條件 1：兩腰等長（題目給的）', '已知條件 2：AD 是 ∠BAC 的平分線（題目給的）', '求證結論：要推出 BD＝CD（還不知道，要證明）'],
          top: 9.4,
          gap: 1.9,
          size: 17,
        }),
        activity: multiple(
          'a-given-q',
          '這一題的「已知條件」有哪些？（可複選）',
          [S`${OL('AB')}＝${OL('AC')}`, S`${AN('BAD')}＝${AN('CAD')}`, S`${OL('BD')}＝${OL('CD')}`, CONG('ABD', 'ACD')],
          [0, 1],
          '題目給的才是已知條件：AB＝AC（等腰）、∠BAD＝∠CAD（角平分線）。BD＝CD 是要證明的結論，△ABD≅△ACD 是推理的中間步驟，都不是已知。',
        ),
        notes: '課本 p.132：已知條件 AB＝AC、∠BAD＝∠CAD；求證結論 AD 平分 BC。提醒：看起來相等、量起來相等，都不能當已知。',
      },
      {
        id: 'a-analyze',
        phase: '圖式連結',
        eyebrow: '05 / 從結論往回找',
        title: '逆推分析：要證什麼，就先找需要什麼',
        body: '像走迷宮從出口往回走：由「求證」一步一步往回問「要知道這個，需要什麼？」直到用上已知條件。',
        source: '對應課本 3-1 p.132–134 分析過程（IRS 選項為自編）',
        interactive: proof({
          figure: isoBase({ marks: false }),
          rows: [
            { t: S`要證 ${OL('AD')} 平分 ${OL('BC')}`, s: 0, hl: [hi(iso.A, iso.D, VIOLET, { width: 3 })] },
            { t: S`⇐ 只要 ${OL('BD')}＝${OL('CD')}`, s: 1, hl: [hi(iso.B, iso.D, BLUE), hi(iso.D, iso.C, ORANGE)] },
            { t: S`⇐ 只要 ${CONG('ABD', 'ACD')}`, s: 2, hl: [shade([iso.A, iso.B, iso.D], fBLUE), shade([iso.A, iso.D, iso.C], fORANGE)] },
            { t: S`⇐ ${OL('AB')}＝${OL('AC')}（已知）`, s: 3, hl: [...tick(iso.A, iso.B, 1, { color: RED }), ...tick(iso.A, iso.C, 1, { color: RED })] },
            { t: S`${AN('BAD')}＝${AN('CAD')}（已知）`, s: 3, hl: [ang(iso.B, iso.A, iso.D, '', RED), ang(iso.D, iso.A, iso.C, '', RED)] },
            { t: S`${OL('AD')}＝${OL('AD')}（共用邊）`, s: 3, hl: [hi(iso.A, iso.D, RED, { width: 3.5 })] },
            { t: 'SAS：找到路了！', s: 4 },
          ],
          captions: ['出口：求證結論', '平分底邊，就是 BD＝CD', '想要兩段相等，找包含它們的兩個全等三角形', '回到入口：已知條件（加上共用邊）', '已確認性質：SAS 全等性質把它們連起來'],
          top: 10.2,
          gap: 1.35,
        }),
        activity: single(
          'a-analyze-q',
          S`若要用 SAS 證明 ${CONG('ABD', 'ACD')}，除了題目給的兩個條件，還缺哪一組相等的邊？`,
          [S`${OL('AD')}＝${OL('AD')}（共用邊）`, S`${OL('BD')}＝${OL('CD')}`, S`${OL('AB')}＝${OL('BC')}`, S`${OL('AC')}＝${OL('BC')}`],
          0,
          'SAS 的角 ∠BAD、∠CAD 夾在 AB、AD 與 AC、AD 之間，所以還缺 AD＝AD（共用邊）。BD＝CD 正是要證的結論，不能拿來用；AB＝BC、AC＝BC 題目沒有給。（也可以先由等腰三角形底角相等得 ∠B＝∠C，再用 ASA；這一題指定用 SAS。）',
        ),
        notes: '課本 p.134：逆推是無法直接證明時的思考方式之一。可以和「迷宮遊戲由出口往回走」連結。追問：為什麼不能用 BD＝CD？（那是要證明的事）',
      },
      {
        id: 'a-write',
        phase: '工作範例',
        eyebrow: '06 / 證明的寫法',
        title: '寫的時候倒過來：已知 → 推論 → 結論',
        body: '分析是往回找，書寫是往前推。按「下一步」，看每一行和它的理由。',
        source: '對應課本 3-1 p.133 證明過程與完整寫法（IRS 選項為自編）',
        interactive: proof({
          figure: isoBase({ marks: false }),
          rows: [
            { t: '在 △ABD 和 △ACD 中，', s: 0, hl: [shade([iso.A, iso.B, iso.D], fBLUE), shade([iso.A, iso.D, iso.C], fORANGE)] },
            { t: S`∵ ${OL('AB')}＝${OL('AC')}（已知）`, s: 1, hl: [hi(iso.A, iso.B, RED), hi(iso.A, iso.C, RED), ...tick(iso.A, iso.B), ...tick(iso.A, iso.C)] },
            { t: S`${AN('BAD')}＝${AN('CAD')}（已知）`, s: 2, hl: [ang(iso.B, iso.A, iso.D, '', RED), ang(iso.D, iso.A, iso.C, '', RED)] },
            { t: S`${OL('AD')}＝${OL('AD')}（共用邊）`, s: 3, hl: [hi(iso.A, iso.D, RED)] },
            { t: S`∴ ${CONG('ABD', 'ACD')}（SAS）`, s: 4 },
            { t: S`得 ${OL('BD')}＝${OL('CD')}（對應邊相等）`, s: 5, hl: [hi(iso.B, iso.D, BLUE), hi(iso.D, iso.C, ORANGE)] },
            { t: S`故 ${OL('AD')} 平分 ${OL('BC')}`, s: 6 },
          ],
          captions: ['先說明在哪兩個三角形中', '已知條件 1，括號寫理由', '已知條件 2', '已確認的事：共用邊一定相等', '三組條件湊成 SAS 全等性質', '全等三角形的對應邊相等', '得到求證結論'],
        }),
        activity: single(
          'a-write-q',
          S`換一題：等腰 △ABC 中 ${OL('AB')}＝${OL('AC')}，M 是 ${OL('BC')} 的中點，要證 ${AN('BAM')}＝${AN('CAM')}。寫證明時，① ${AN('BAM')}＝${AN('CAM')} ② ${CONG('ABM', 'ACM')}（SSS） ③ ${OL('BM')}＝${OL('CM')}（中點）、${OL('AM')}＝${OL('AM')}（共用邊），三行的順序是？`,
          ['③ → ② → ①', '② → ③ → ①', '① → ② → ③', '③ → ① → ②'],
          0,
          '書寫證明要由已知往結論推：先寫三組條件（AB＝AC、BM＝CM、AM＝AM），才得到 △ABM≅△ACM（SSS），再由對應角相等得到要證的 ∠BAM＝∠CAM。結論寫在最後。',
        ),
        notes: `公布後可以直接翻課本 p.133 的證明過程與完整寫法（截圖 flow.png、proof-format.png 印了答案，不放進課程）。課本 p.133：「∵」讀作因為、「∴」讀作所以；大括號裡的三個條件要對應同一組三角形。${WORKED}`,
      },
      {
        id: 'a-game',
        phase: '交錯練習',
        eyebrow: '07 / 數學好好玩：鬼腳圖',
        title: '每條路徑上的條件，推出哪一個結論？',
        body: '課本 p.134 的鬼腳圖：每個圖形往下走，沿途撿到條件，終點寫出結論。先看蝴蝶結那一條。',
        source: '對應課本 3-1 p.134 數學好好玩（IRS 為其中第 ② 格）',
        figures: [fig('ghost-leg', '課本 p.134 幾何性質鬼腳圖')],
        interactive: proof({
          figure: [
            poly([bow.A, bow.B, bow.E], fBLUE),
            poly([bow.C, bow.D, bow.E], fORANGE),
            ...names({ A: [bow.A, -0.4, 0.2], B: [bow.B, -0.4, -0.3], C: [bow.C, 0.4, 0.2], D: [bow.D, 0.4, -0.3], E: [bow.E, 0, 0.6] }),
          ],
          rows: [
            { t: S`${AN('B')}＝${AN('D')}（已知）`, s: 0, hl: [ang(bow.A, bow.B, bow.E, '', RED), ang(bow.E, bow.D, bow.C, '', RED)] },
            { t: S`${OL('AB')}＝${OL('CD')}（已知）`, s: 1, hl: [hi(bow.A, bow.B, RED), hi(bow.C, bow.D, RED), ...tick(bow.A, bow.B), ...tick(bow.C, bow.D)] },
            { t: S`${AN('AEB')}＝${AN('CED')}（對頂角）`, s: 2, hl: [ang(bow.A, bow.E, bow.B, '', BLUE), ang(bow.C, bow.E, bow.D, '', BLUE)] },
            { t: S`∴ ${CONG('ABE', 'CDE')}（？）`, s: 3 },
          ],
          captions: ['蝴蝶結走到 ∠B＝∠ADC 那一橫：∠ADC 就是 ∠D', '再走到 AB＝CD 那一橫', '圖上本來就有的：對頂角相等', '兩角和一邊，是哪一個全等性質？'],
          top: 9,
          gap: 1.9,
          size: 17,
        }),
        activity: single(
          'a-game-q',
          S`第 ② 格：直接用路徑上的 AB＝CD、∠B＝∠D 和對頂角 ∠AEB＝∠CED 這三個條件，${CONG('ABE', 'CDE')} 符合哪一個全等性質？`,
          ['AAS', 'ASA', 'SAS', 'SSS'],
          0,
          '兩組角 ∠B＝∠D、∠AEB＝∠CED，加上一組邊 AB＝CD；AB 不在 ∠B 和 ∠AEB 之間（夾在 ∠A、∠B 之間），所以是 AAS，不是 ASA。',
        ),
        notes: '課本 p.134 鬼腳圖教用答案：① 弧 AC＝弧 BD（平行弦截等弧）② AAS ③ 平行四邊形（一雙對邊平行且相等）④ AA。可以請學生先在課本上走完四條路徑，再全班對答案。',
      },
      {
        id: 'a-ex1',
        phase: '工作範例',
        eyebrow: '08 / 例 1',
        title: '等腰三角形兩腰上的高相等',
        body: '想法：找包含 BD、CE 的兩個全等三角形，而且 BD 和 CE 是對應邊。先自己想，再按「下一步」。',
        source: src(135),
        figures: [fig('ex1', '課本 p.135 例 1')],
        interactive: proof({
          figure: e1Base(),
          rows: [
            { t: S`已知 ${OL('AB')}＝${OL('AC')}，${OL('BD')}、${OL('CE')} 是高`, s: 0 },
            { t: '在 △ABD 和 △ACE 中，', s: 1, hl: [shade([ex.A, ex.B, ex.D], fBLUE), shade([ex.A, ex.C, ex.E], fORANGE)] },
            { t: S`∵ ${AN('A')}＝${AN('A')}（共用角）`, s: 2, hl: [ang(ex.B, ex.A, ex.C, '', RED)] },
            { t: S`${AN('ADB')}＝${AN('AEC')}＝90°（高）`, s: 3, hl: [...right(ex.D, ex.A, ex.B, { color: RED, width: 2.6 }), ...right(ex.E, ex.A, ex.C, { color: RED, width: 2.6 })] },
            { t: S`${OL('AB')}＝${OL('AC')}（已知）`, s: 4, hl: [hi(ex.A, ex.B, RED), hi(ex.A, ex.C, RED), ...tick(ex.A, ex.B), ...tick(ex.A, ex.C)] },
            { t: S`∴ ${CONG('ABD', 'ACE')}（？）`, s: 5 },
            { t: S`故 ${OL('BD')}＝${OL('CE')}（對應邊相等）`, s: 6, hl: [hi(ex.B, ex.D, RED), hi(ex.C, ex.E, BLUE)] },
          ],
          captions: ['已知與求證：BD＝CE', '包含 BD 的 △ABD、包含 CE 的 △ACE', '兩個三角形共用 ∠A', '高和底邊垂直', '題目給的兩腰相等', '兩角和一邊，是哪一個全等性質？', '全等三角形的對應邊相等'],
        }),
        activity: single(
          'a-ex1-q',
          S`例 1：直接用 ${AN('A')}＝${AN('A')}、${AN('ADB')}＝${AN('AEC')}＝90°、${OL('AB')}＝${OL('AC')} 這三個條件，${CONG('ABD', 'ACE')} 符合哪一個全等性質？`,
          ['AAS', 'ASA', 'SAS', 'RHS'],
          0,
          '∠A＝∠A、∠ADB＝∠AEC＝90°、AB＝AC。AB 夾在 ∠A 和 ∠ABD 之間，不在 ∠A 和 ∠ADB 之間，所以是 AAS。RHS 要兩個直角三角形的斜邊和一股相等，這裡斜邊 AB＝AC，卻沒有已知的一股相等。',
        ),
        notes: `課本 p.135 例 1（教用版：AAS 全等性質）。Hint 的另一種方法：△ABC 面積＝½×AC×BD＝½×AB×CE，又 AB＝AC，所以 BD＝CE。${WORKED}`,
      },
      {
        id: 'a-ex1-practice',
        phase: '隨堂練習',
        eyebrow: '09 / 例 1 隨堂',
        title: '兩腰的中點連到對面的頂點',
        body: '左圖是同結構的另一題（三等分點）。課本的題目（中點）先在課本上填完，再選答案。',
        source: srcDemo(135),
        figures: [fig('ex1-practice', '課本 p.135 例 1 隨堂練習')],
        interactive: proof({
          figure: tri3.base,
          rows: [
            { t: S`${OL('AD')}＝$\frac{1}{3}$${OL('AB')}，${OL('AE')}＝$\frac{1}{3}$${OL('AC')}`, s: 0, hl: [hi(tri3.A, tri3.D, VIOLET), hi(tri3.A, tri3.E, VIOLET)] },
            { t: S`又 ${OL('AB')}＝${OL('AC')}，得 ${OL('AD')}＝${OL('AE')}`, s: 1 },
            { t: '在 △ABE 和 △ACD 中，', s: 2, hl: [shade([tri3.A, tri3.B, tri3.E], fBLUE), shade([tri3.A, tri3.C, tri3.D], fORANGE)] },
            { t: S`∵ ${OL('AB')}＝${OL('AC')}（已知）`, s: 3, hl: [hi(tri3.A, tri3.B, RED), hi(tri3.A, tri3.C, RED)] },
            { t: S`${AN('A')}＝${AN('A')}（共用角）`, s: 3, hl: [ang(tri3.B, tri3.A, tri3.C, '', RED)] },
            { t: S`${OL('AE')}＝${OL('AD')}（已證）`, s: 3 },
            { t: S`∴ ${CONG('ABE', 'ACD')}（SAS）`, s: 4 },
            { t: S`故 ${OL('BE')}＝${OL('CD')}`, s: 5, hl: [hi(tri3.B, tri3.E, BLUE), hi(tri3.C, tri3.D, ORANGE)] },
          ],
          captions: ['示範：D、E 是兩腰靠近 A 的三等分點', '兩腰相等，三分之一也相等', '包含 BE、CD 的兩個三角形', '兩邊夾一角', 'SAS 全等性質', '對應邊相等'],
        }),
        activity: single(
          'a-ex1-practice-q',
          '課本隨堂（D、E 是中點）：第 (2) 步大括號裡的三組條件，依序是？',
          [S`${OL('AB')}＝${OL('AC')}、${AN('A')}＝${AN('A')}、${OL('AE')}＝${OL('AD')}`, S`${OL('AB')}＝${OL('AC')}、${AN('B')}＝${AN('C')}、${OL('BE')}＝${OL('CD')}`, S`${OL('AD')}＝${OL('AE')}、${AN('ADC')}＝${AN('AEB')}、${OL('BC')}＝${OL('BC')}`, S`${OL('BE')}＝${OL('CD')}、${AN('A')}＝${AN('A')}、${OL('AE')}＝${OL('AD')}`],
          0,
          '第 (1) 步：AE＝½AC，又 AB＝AC，得 AD＝AE。第 (2) 步：AB＝AC（已知）、∠A＝∠A（共用角）、AE＝AD，SAS 得 △ABE≅△ACD。BE＝CD 是要證的結論，不能放進條件；∠ADC＝∠AEB 還沒證明。',
        ),
        notes: `課本 p.135 隨堂教用答案：(1) AE＝½AC，AD＝AE (2) AB＝AC（已知）、∠A＝∠A（共用角）、AE＝AD。${SOLO}`,
      },
      {
        id: 'a-error',
        phase: '錯誤分析',
        eyebrow: '10 / 找錯誤',
        title: '小明的證明哪裡有問題？',
        body: '題目：AB 與 CD 互相平分於 E，證明 AC＝BD。右邊是小明寫的整份證明，其中有問題。',
        source: '對應課本 3-1 p.132–135 證明的寫法（題目與同學的寫法為自編）',
        interactive: proof({
          figure: [
            line(xa.A, xa.B),
            line(xa.C, xa.D),
            line(xa.A, xa.C),
            line(xa.B, xa.D),
            ...tick(xa.A, xa.E), ...tick(xa.E, xa.B),
            ...tick(xa.C, xa.E, 2), ...tick(xa.E, xa.D, 2),
            shade([xa.A, xa.E, xa.C], fBLUE), shade([xa.B, xa.E, xa.D], fORANGE),
            ...names({ A: [xa.A, -0.4, -0.2], B: [xa.B, 0.4, 0.2], C: [xa.C, -0.35, 0.3], D: [xa.D, 0.4, -0.2], E: [xa.E, 0, 0.6] }),
          ],
          rows: [
            { t: '在 △AEC 和 △BED 中，', s: 0 },
            { t: S`∵ ${OL('AE')}＝${OL('BE')}（已知）`, s: 0 },
            { t: S`${AN('AEC')}＝${AN('BED')}（對頂角）`, s: 0 },
            { t: S`${OL('AC')}＝${OL('BD')}（已知）`, s: 0 },
            { t: S`∴ ${CONG('AEC', 'BED')}（SAS）`, s: 0 },
            { t: S`故 ${OL('AC')}＝${OL('BD')}`, s: 0 },
          ],
          captions: ['小明的證明（整份都在這裡）：哪一行有問題？'],
        }),
        activity: canvas(
          'a-error-q',
          '題目：AB 與 CD 互相平分於 E，證明 AC＝BD。小明寫：「在 △AEC 和 △BED 中，∵ AE＝BE（已知）、∠AEC＝∠BED（對頂角）、AC＝BD（已知），∴ △AEC≅△BED（SAS），故 AC＝BD。」① 指出第一個有問題的行，說明原因 ② 改成可以成立的寫法，寫出理由 ③ 說明改完後用的全等性質為什麼符合。',
          rubric(
            [
              crit('find', '找出問題', FIND_LEVELS),
              crit('fix', '改正', [[0, '沒有改正'], [1, '改正的方向對，但缺理由或不完整'], [2, '寫出可以成立的步驟，每一步都有理由']]),
              crit('why', '說明用到的性質', [[0, '沒有說明，或只抄題目已寫的性質名稱、角名'], [1, '說出其中一個角夾在哪兩條邊之間'], [2, '說出兩個角各夾在哪兩條邊之間，說明條件為什麼符合']]),
            ],
            '第四行 AC＝BD 是要證明的結論，題目沒有給，不能當條件（用結論證明結論）；而且 AC 也不在 ∠AEC 的兩邊，湊不成 SAS。改成：CE＝DE（已知，互相平分）。∠AEC 夾在 AE、CE 之間，∠BED 夾在 BE、DE 之間，所以 △AEC≅△BED（SAS），故 AC＝BD（對應邊相等）。',
            '【找出問題】0 分：「小明的證明錯了」（題目已說有問題，只重述）／「最後用 SAS 不對」（不是第一個錯的步驟）。1 分：「第四行 AC＝BD 有問題」。2 分：「第四行 AC＝BD 是要證的結論，題目沒有給，不能寫已知」／「第四行 AC＝BD 不能當條件，而且 AC 不在 ∠AEC 的兩邊，湊不成 SAS」。【改正】0 分：「把第四行刪掉」。1 分：「改成 CE＝DE」（沒有理由）。2 分：「第四行改成 CE＝DE（已知，互相平分）」。【說明用到的性質】0 分：「SAS」（只抄小明寫過的性質名稱）／「SAS，兩邊和它們的夾角相等」（沒有說出本圖的邊）／「SAS，∠AEC 和 ∠BED 是夾角」（只抄題目已寫的角名）。1 分：「SAS，∠AEC 夾在 AE、CE 之間」（只說了一個角）。2 分：「SAS，∠AEC 夾在 AE、CE 之間，∠BED 夾在 BE、DE 之間」。',
          ),
        ),
        notes: `常見錯誤：用要證的結論當條件（循環論證）。題目刻意不用隨堂那一題，避免隨堂的課本寫法直接給出訂正。${ERR}`,
      },
      {
        id: 'a-exit',
        phase: '出場券',
        eyebrow: '11 / 出場券',
        title: '證明的每一行，憑什麼？',
        body: '用自己的話回答。',
        source: '對應課本 3-1 p.132–135、p.145 重點整理 1（自編出場券）',
        // 老師 2026-11-27：幾何的出場券要附圖。只畫題目給的條件（PQ＝PS、PR 平分 ∠QPS），不標理由
        interactive: (() => {
          const P0 = pt(4.8, 9.6), Q0 = pt(1.4, 1.6), S0 = pt(8.2, 1.6), R0 = pt(4.8, 1.6);
          return staticFig({
            figure: [
              poly([P0, Q0, S0], fYELLOW),
              line(P0, R0),
              tick(P0, Q0, 1),
              tick(P0, S0, 1),
              ang(Q0, P0, R0, '', RED),
              ang(R0, P0, S0, '', RED),
              names({ P: [P0, 0, 0.5], Q: [Q0, -0.45, -0.3], S: [S0, 0.45, -0.3], R: [R0, 0, -0.6] }),
            ],
            lines: [{ text: S`已知：$\overline{PQ}=\overline{PS}$`, step: 0 }, { text: S`$\overline{PR}$ 平分 $\angle QPS$`, step: 0 }],
            caption: '示意圖：只畫出題目給的條件',
            top: 8.6,
            x: 14.6,
            gap: 1.5,
            size: 17,
          });
        })(),
        activity: short(
          'a-exit-q',
          '題目給：PQ＝PS，PR 平分 ∠QPS。小翊寫「在 △PQR 和 △PSR 中，PQ＝PS（　）、∠QPR＝∠SPR（　）、PR＝PR（　），∴ △PQR≅△PSR（SAS）」。① 依序寫出三個括號裡的理由 ② 有人在 PR＝PR 後面寫「量出來一樣長」，為什麼不行？',
          rubric(
            [
              crit('basis', '括號裡的理由', [[0, '沒有寫，或只寫對一個'], [1, '寫對兩個'], [2, '三個都寫對']]),
              crit('why', '為什麼不能量', [[0, '沒有說明'], [1, '說明不完整'], [2, '說明清楚，理由合理']]),
            ],
            '① 已知、已知（PR 平分 ∠QPS）、共用邊。② 量出來的只是這一個圖，量測也有誤差；證明要保證所有符合條件的圖形都成立。PR 是兩個三角形共有的邊，理由寫「共用邊」，每一行的理由要是已知條件或已確認的性質。',
            '【括號裡的理由】0 分：「看圖、量的、一樣」。1 分：「已知、已知、已知」（前兩個對）。2 分：「已知、已知（角平分線）、共用邊」。【為什麼不能量】0 分：「因為不行」。1 分：「量的不準」。2 分：「量的有誤差，也只是這一個圖；要用已知條件或已確認的性質」。',
          ),
        ),
      },
      reflect('a-reflect', '我能分辨已知與求證，並用「∵…∴…」寫出有理由的證明', '自編自評：對應課本 3-1 p.132–135 重點'),
    ],
  );
})();

/* ═════════════════════ 第 2 堂：全等與相似性質的應用 ═════════════════════ */
const lessonB = (() => {
  // 例 2：正方形 ABCD（邊長 4）、AEFG（邊長 2.4）
  const sq = (() => {
    const A = pt(4, 9), B = pt(4, 5), C = pt(8, 5), D = pt(8, 9);
    const s = 2.4;
    return { A, B, C, D, E: pt(4, 9 - s), F: pt(4 - s, 9 - s), G: pt(4 - s, 9) };
  })();
  const sqBase = () => [
    poly([sq.A, sq.B, sq.C, sq.D], fYELLOW),
    poly([sq.A, sq.E, sq.F, sq.G], fORANGE),
    line(sq.D, sq.E, { color: RED, width: 2.2 }),
    line(sq.B, sq.G, { color: BLUE, width: 2.2 }),
    ...names({ A: [sq.A, 0.15, 0.45], B: [sq.B, 0, -0.5], C: [sq.C, 0.35, -0.4], D: [sq.D, 0.35, 0.4], E: [sq.E, 0.4, -0.35], F: [sq.F, -0.4, -0.3], G: [sq.G, -0.35, 0.4] }),
  ];
  // 隨堂示範：△ABC（∠BAC＝50°）往外作正方形 ABDE、ACFG
  const dm = (() => {
    const A = pt(4.9, 4.7);
    const B = polar(A, 2.9, 235), C = polar(A, 3.1, 285);
    const E = polar(A, 2.9, 145), G = polar(A, 3.1, 15);
    const D = pt(B[0] + E[0] - A[0], B[1] + E[1] - A[1]), F = pt(C[0] + G[0] - A[0], C[1] + G[1] - A[1]);
    return { A, B, C, D, E, F, G };
  })();
  // 例 3：長方形 ABCD，∠AEF＝90°
  const r3 = (() => {
    const A = pt(0.8, 9.4), B = pt(0.8, 3.4), C = pt(9.2, 3.4), D = pt(9.2, 9.4), E = pt(3.2, 3.4);
    const F = meet(E, [E[0] + 6, E[1] + 2.4], C, D);
    return { A, B, C, D, E, F };
  })();
  const r3Base = (o = {}) => [
    poly([r3.A, r3.B, r3.C, r3.D], 'rgba(255,255,255,0)'),
    shade([r3.A, r3.B, r3.E], fYELLOW),
    shade([r3.E, r3.C, r3.F], fYELLOW),
    line(r3.A, r3.E),
    line(r3.E, r3.F),
    ...right(r3.E, r3.A, r3.F),
    ...right(r3.B, r3.A, r3.C),
    ...right(r3.C, r3.B, r3.D),
    ...(o.nums === false ? [] : [ang(r3.B, r3.A, r3.E, '1', RED), ang(r3.A, r3.E, r3.B, '2', ORANGE), ang(r3.C, r3.E, r3.F, '3', BLUE)]),
    ...names({ A: [r3.A, -0.3, 0.35], B: [r3.B, -0.35, -0.4], C: [r3.C, 0.35, -0.4], D: [r3.D, 0.35, 0.35], E: [r3.E, 0, -0.55], F: [r3.F, 0.4, 0] }),
  ];
  // 錯誤分析：直角 △ABC（∠C＝90°），CD⊥AB
  const rt = (() => {
    const C = pt(1.2, 1.4), A = pt(1.2, 8.6), B = pt(9.4, 1.4);
    return { A, B, C, D: foot(C, A, B) };
  })();
  // 例 3 隨堂示範：等腰 △ABC，∠B＝∠C＝∠APQ＝55°
  const is55 = (() => {
    const B = pt(0.8, 2), C = pt(9.2, 2), A = pt(5, 2 + 4.2 * Math.tan((55 * Math.PI) / 180));
    const Pp = pt(3.2, 2);
    const dir = P.dirDeg(Pp, A) - 55;
    const Q = meet(Pp, polar(Pp, 3, dir), A, C);
    return { A, B, C, P: Pp, Q };
  })();
  return lesson(
    'g9-3-1b',
    2,
    '全等與相似性質的應用',
    '用三角形的全等與相似性質寫證明（例 2：兩個正方形；例 3：長方形中的直角）；拖曳小正方形觀察線段的長度。證明逐行呈現，每一行附理由。',
    ['能在圖形中找出適合的兩個三角形，並用正方形、正三角形的性質寫出條件與理由', '能用學過的角的關係找出相等的角', '能用相似性質證明兩三角形相似，並寫出對應頂點'],
    [
      {
        id: 'b-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起要用的性質',
        title: '正三角形、正方形與 AA 相似',
        body: '今天的證明會用到這三個性質。先在腦中說出每一個性質，再做三題。',
        source: '銜接八下正三角形、正方形與九上 1-3 AA 相似性質（IRS 數字為自編）',
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            poly([pt(0.8, 6), pt(4.6, 6), pt(2.7, 9.3)], fORANGE),
            ...tick(pt(0.8, 6), pt(4.6, 6)), ...tick(pt(4.6, 6), pt(2.7, 9.3)), ...tick(pt(2.7, 9.3), pt(0.8, 6)),
            poly([pt(5.6, 6), pt(9, 6), pt(9, 9.4), pt(5.6, 9.4)], fBLUE),
            ...right(pt(5.6, 6), pt(9, 6), pt(5.6, 9.4)), ...right(pt(9, 9.4), pt(5.6, 9.4), pt(9, 6)),
            poly([pt(0.8, 1), pt(4, 1), pt(1.6, 3.8)], fTEAL),
            poly([pt(5, 1), pt(9.4, 1), pt(6.1, 4.85)], fTEAL),
            { ...ang(pt(4, 1), pt(0.8, 1), pt(1.6, 3.8), '', RED), focus: [2] },
            { ...ang(pt(9.4, 1), pt(5, 1), pt(6.1, 4.85), '', RED), focus: [2] },
            { ...ang(pt(0.8, 1), pt(4, 1), pt(1.6, 3.8), '', BLUE), focus: [2] },
            { ...ang(pt(5, 1), pt(9.4, 1), pt(6.1, 4.85), '', BLUE), focus: [2] },
          ],
          top: 9.2,
          x: 14.8,
          gap: 2.6,
          size: 17,
          lines: [{ text: '正三角形：三邊等長、三角相等', step: 0 }, { text: '正方形：四邊等長、四角都是直角', step: 1 }, { text: 'AA：兩組角對應相等 ⇒ 相似', step: 2 }],
          captions: ['正三角形的邊和角', '正方形的邊和角', '兩個三角形有兩組角對應相等，就相似'],
        }),
        activity: num(
          'b-retrieve-q',
          '直接寫出答案',
          [
            ['正三角形一個內角的一半是幾度？', '30', '180/3/2'],
            ['正方形的一個內角是幾度？', '90', '360/4'],
            ['△ABC∼△DEF，∠A＝50°、∠B＝60°，∠F＝？ 度', '70', '180-50-60'],
          ],
          '(1) 正三角形的內角 180°÷3，再一半是 30°。(2) 360°÷4＝90°。(3) ∠C＝180°－50°－60°＝70°，∠F 和 ∠C 是對應角，∠F＝70°。',
        ),
        notes: '第 3 題提醒：相似三角形寫的順序就是對應頂點的順序（A↔D、B↔E、C↔F）。',
      },
      {
        id: 'b-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '小正方形變大，DE 怎麼變？',
        body: '兩個正方形 ABCD、AEFG 共用頂點 A，E 在 AB 上。連 DE，先猜。',
        source: '對應課本 3-1 p.136 例 2（圖同課本，選項為自編）',
        interactive: V.figSteps({ view: VIEW, figure: sqBase(), lines: [{ text: '先猜，再拖下一頁的圖', step: 0 }], captions: ['兩個正方形 ABCD、AEFG'], top: 6, x: 14.7 }),
        activity: single('b-predict-q', S`小正方形 AEFG 慢慢變大（大正方形不變），${OL('DE')} 會怎麼變？`, ['變長', '變短', '不變', '先變長再變短'], 0, 'DE 是直角 △ADE 的斜邊，AD 不變、AE 變大，DE 就變長。下一頁拖拖看，也看看 BG 怎麼變。'),
        notes: '先公布統計、不公布答案。',
      },
      {
        id: 'b-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '小正方形變大變小，DE 和 BG 呢？',
        body: '拖橘點 E 改變小正方形的大小（大正方形邊長 4）。看兩條線段的長度。',
        source: '對應課本 3-1 p.136 例 2（可拖曳的圖為自編）',
        interactive: P.squaresExplore(),
        activity: {
          id: 'b-explore-q',
          type: 'manipulate',
          prompt: '把 E 拖到 DE＝5 的位置，再按「送出我的操作」。（這時 BG 是多少，用說的）',
          check: 'Ey==6',
          record: ['Ey'],
          explanation: 'AD＝4，DE＝5 時 AE＝3（3、4、5 直角三角形），E 在 y＝6 的位置；這時 BG 也是 5。拖到哪裡 DE 都等於 BG——下一頁證明為什麼。',
        },
        notes: '具體操作（CRA）。藍色 △ADE 和綠色 △ABG 看起來是「轉了 90°」的同一個三角形，引導學生說出全等。',
      },
      {
        id: 'b-ex2',
        phase: '工作範例',
        eyebrow: '04 / 例 2',
        title: '兩個正方形：證明 DE＝BG',
        body: '想法：找包含 DE、BG 的兩個全等三角形。先說出要用哪兩個三角形，再按「下一步」。',
        source: src(136),
        figures: [fig('ex2', '課本 p.136 例 2')],
        interactive: proof({
          figure: sqBase(),
          rows: [
            { t: S`求證：${OL('DE')}＝${OL('BG')}`, s: 0 },
            { t: '在 △ADE 和 △ABG 中，', s: 1, hl: [shade([sq.A, sq.D, sq.E], fBLUE), shade([sq.A, sq.B, sq.G], fTEAL)] },
            { t: S`∵ ${OL('AE')}＝${OL('AG')}（正方形 AEFG）`, s: 2, hl: [hi(sq.A, sq.E, RED), hi(sq.A, sq.G, RED)] },
            { t: S`${OL('AD')}＝${OL('AB')}（正方形 ABCD）`, s: 3, hl: [hi(sq.A, sq.D, ORANGE), hi(sq.A, sq.B, ORANGE)] },
            { t: S`${AN('DAE')}＝${AN('BAG')}＝90°（正方形）`, s: 4, hl: [...right(sq.A, sq.D, sq.E, { color: RED, width: 2.6 }), ...right(sq.A, sq.B, sq.G, { color: RED, width: 2.6 })] },
            { t: S`∴ ${CONG('ADE', 'ABG')}（SAS）`, s: 5 },
            { t: S`故 ${OL('DE')}＝${OL('BG')}（對應邊相等）`, s: 6, hl: [hi(sq.D, sq.E, RED), hi(sq.B, sq.G, BLUE)] },
          ],
          captions: ['求證兩線段相等', '包含 DE 的 △ADE、包含 BG 的 △ABG', '小正方形的兩邊', '大正方形的兩邊', '兩個直角就是夾角', '兩邊夾一角', '全等三角形的對應邊相等'],
        }),
        activity: single(
          'b-ex2-q',
          S`例 2：直接用 ${OL('AE')}＝${OL('AG')}、${OL('AD')}＝${OL('AB')}、${AN('DAE')}＝${AN('BAG')}＝90° 這三個條件，${CONG('ADE', 'ABG')} 符合哪一個全等性質？`,
          ['SAS', 'ASA', 'SSS', 'RHS'],
          0,
          'AE＝AG、AD＝AB，夾角 ∠DAE＝∠BAG＝90°：直接用這三個條件，兩邊夾一角是 SAS。若先用畢氏定理算出斜邊 DE＝BG，也可以改用 SSS 或 RHS，但這一題問的是直接用這三個條件。',
        ),
        notes: `課本 p.136 例 2（教用版：SAS 全等性質）。${WORKED}`,
      },
      {
        id: 'b-ex2-practice',
        phase: '隨堂練習',
        eyebrow: '05 / 例 2 隨堂',
        title: '正三角形往外再作正三角形',
        body: '左圖是同結構的另一題：往外作的是正方形、∠BAC＝50°。課本的題目先在課本上填完，再填角度。',
        source: srcDemo(136),
        figures: [fig('ex2-practice', '課本 p.136 例 2 隨堂練習')],
        interactive: proof({
          figure: [
            poly([dm.A, dm.B, dm.C], fYELLOW),
            poly([dm.A, dm.B, dm.D, dm.E], fBLUE),
            poly([dm.A, dm.C, dm.F, dm.G], fTEAL),
            line(dm.B, dm.G, { color: RED, width: 2.2 }),
            line(dm.C, dm.E, { color: BLUE, width: 2.2 }),
            ang(dm.B, dm.A, dm.C, '50°', VIOLET),
            ...names({ A: [dm.A, 0, 0.5], B: [dm.B, -0.1, -0.5], C: [dm.C, 0.2, -0.5], D: [dm.D, -0.4, -0.2], E: [dm.E, -0.3, 0.4], F: [dm.F, 0.4, -0.2], G: [dm.G, 0.35, 0.35] }),
          ],
          rows: [
            { t: '示範：往外作正方形 ABDE、ACFG', s: 0 },
            { t: S`${AN('BAE')}＝${AN('CAG')}＝90°`, s: 1, hl: [...right(dm.A, dm.B, dm.E, { color: RED, width: 2.6 }), ...right(dm.A, dm.C, dm.G, { color: RED, width: 2.6 })] },
            { t: S`${AN('EAC')}＝90°＋50°＝140°`, s: 2, hl: [ang(dm.E, dm.A, dm.C, '', ORANGE)] },
            { t: S`${AN('BAG')}＝50°＋90°＝140°`, s: 2, hl: [ang(dm.B, dm.A, dm.G, '', TEAL)] },
            { t: S`${OL('AB')}＝${OL('AE')}，${OL('AG')}＝${OL('AC')}`, s: 3 },
            { t: S`∴ ${CONG('ABG', 'AEC')}（SAS）`, s: 4, hl: [shade([dm.A, dm.B, dm.G], fORANGE), shade([dm.A, dm.E, dm.C], fVIOLET)] },
            { t: S`故 ${OL('BG')}＝${OL('CE')}`, s: 5 },
          ],
          captions: ['另一題：往外作正方形', '正方形的直角', '同加 ∠BAC：兩個角都是 140°', '正方形的邊', '兩邊夾一角', '對應邊相等'],
        }),
        activity: num(
          'b-ex2-practice-q',
          '課本隨堂：正 △ABC 往外作正 △ABD、正 △ACE，填出第 (1) 步的角度',
          [
            ['∠DAB＝∠BAC＝∠CAE＝？ 度', '60', '180/3'],
            ['∠BAE＝∠DAC＝？ 度', '120', '60+60'],
          ],
          '(1) 三個都是正三角形，每個角 60°。(2) ∠BAE＝∠BAC＋∠CAE＝120°，∠DAC＝∠DAB＋∠BAC＝120°。第 (2) 步：AB＝AD（△ABD 為正三角形）、∠BAE＝∠DAC、AE＝AC（△ACE 為正三角形），SAS 得 △ABE≅△ADC，BE＝CD。',
        ),
        notes: `課本 p.136 隨堂教用答案：(1) 60、120 (2) AB＝AD、∠BAE＝∠DAC、AE＝AC。${SOLO}`,
      },
      {
        id: 'b-ex3',
        phase: '工作範例',
        eyebrow: '06 / 例 3',
        title: '例 3：長方形裡的直角',
        body: '想法：∠B＝∠C＝90°，只要再找一組角相等就能用 AA。先猜 ∠1 和哪個角相等，再按「下一步」。',
        source: '對應課本 3-1 p.137 例 3（IRS 的角度為自編）',
        interactive: proof({
          figure: r3Base(),
          rows: [
            { t: S`已知：${AN('AEF')}＝90°`, s: 0 },
            { t: S`∠B＝90°，∠1＋∠2＝90° …①`, s: 1, hl: [shade([r3.A, r3.B, r3.E], fORANGE)] },
            { t: S`∠AEF＝90°，∠3＋∠2＝90° …②`, s: 2, hl: [...right(r3.E, r3.A, r3.F, { color: RED, width: 2.6 })] },
            { t: '由 ①、②，∠1＝∠3', s: 3, hl: [ang(r3.B, r3.A, r3.E, '', RED), ang(r3.C, r3.E, r3.F, '', RED)] },
            { t: '在 △ABE 和 △ECF 中，', s: 4, hl: [shade([r3.A, r3.B, r3.E], fBLUE), shade([r3.E, r3.C, r3.F], fTEAL)] },
            { t: S`∵ ${AN('B')}＝${AN('C')}＝90°，∠1＝∠3`, s: 4, hl: [...right(r3.B, r3.A, r3.C, { color: RED, width: 2.6 }), ...right(r3.C, r3.B, r3.D, { color: RED, width: 2.6 })] },
            { t: S`∴ ${SIM('ABE', 'ECF')}（AA）`, s: 5 },
          ],
          captions: ['先找出圖上的直角', '直角三角形 ABE 的兩銳角互餘', 'B、E、C 在一直線上，∠2＋90°＋∠3＝180°', '都和 ∠2 互餘，所以相等', '兩組角對應相等', 'AA 相似性質；對應頂點 A↔E、B↔C、E↔F'],
        }),
        activity: num(
          'b-ex3-q',
          '例 3 的圖中（圖為示意圖，角度不按比例），若 ∠1＝35°',
          [
            ['∠2＝？ 度', '55', '90-35'],
            ['∠3＝？ 度', '35', '90-(90-35)'],
          ],
          '(1) △ABE 中 ∠B＝90°，∠2＝90°－35°＝55°。(2) ∠AEF＝90°，∠3＝90°－55°＝35°，所以 ∠1＝∠3。',
        ),
        notes: `課本 p.137 例 3（教用版：AA 相似性質）。寫相似時頂點順序要對應：A↔E、B↔C、E↔F。${WORKED}`,
      },
      {
        id: 'b-ex3-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 例 3 隨堂',
        title: '正三角形裡的 60° 角',
        body: '左圖是同結構的另一題：等腰三角形，∠B＝∠C＝∠APQ＝55°。課本的題目先在課本上寫完，再選答案。',
        source: srcChoice(137),
        figures: [fig('ex3-practice', '課本 p.137 例 3 隨堂練習')],
        interactive: proof({
          figure: [
            poly([is55.A, is55.B, is55.C], 'rgba(255,255,255,0)'),
            shade([is55.A, is55.B, is55.P], fYELLOW),
            shade([is55.P, is55.C, is55.Q], fYELLOW),
            line(is55.A, is55.P),
            line(is55.P, is55.Q),
            ang(is55.A, is55.P, is55.Q, '55°', VIOLET),
            ang(is55.P, is55.A, is55.B, '2', RED),
            ang(is55.C, is55.P, is55.Q, '1', RED),
            ...names({ A: [is55.A, 0, 0.45], B: [is55.B, -0.4, -0.3], C: [is55.C, 0.4, -0.3], P: [is55.P, 0, -0.55], Q: [is55.Q, 0.45, 0.15] }),
          ],
          rows: [
            { t: '示範：∠B＝∠C＝∠APQ＝55°', s: 0, hl: [ang(is55.C, is55.B, is55.A, '', BLUE), ang(is55.A, is55.C, is55.B, '', BLUE)] },
            { t: '∠APC＝∠B＋∠2（外角）', s: 1, hl: [ang(is55.C, is55.P, is55.A, '', ORANGE)] },
            { t: '∠APC＝∠APQ＋∠1', s: 2 },
            { t: '∠B＝∠APQ，得 ∠1＝∠2', s: 3 },
            { t: S`又 ${AN('B')}＝${AN('C')}`, s: 4 },
            { t: S`∴ ${SIM('ABP', 'PCQ')}（AA）`, s: 4, hl: [shade([is55.A, is55.B, is55.P], fBLUE), shade([is55.P, is55.C, is55.Q], fTEAL)] },
          ],
          captions: ['另一題：三個 55° 的角', '△ABP 的外角', '∠APC 也可以拆成兩塊', '兩式都等於 ∠APC，同減 55°', 'AA 相似性質'],
        }),
        activity: single(
          'b-ex3-practice-q',
          '課本隨堂 (1)：證明裡「∠B＋∠2＝∠APC」這一行，直接引用的是哪一條性質？',
          ['三角形的一個外角等於兩個內對角的和', '對頂角相等', '兩直線平行，內錯角相等', '三角形的內角和是 180°'],
          0,
          '∠APC 是 △ABP 在頂點 P 的外角，等於兩個內對角 ∠B、∠2（∠BAP）的和。又 ∠APC＝∠APQ＋∠1，∠B＝∠APQ＝60°，所以 ∠1＝∠2。(2) ∠B＝∠C＝60°、∠2＝∠1，△ABP∼△PCQ（AA）。',
        ),
        notes: `課本 p.137 隨堂教用答案：(1) ∵△ABC 為正三角形，∴∠B＝60°＝∠APQ，又 ∠B＋∠2＝∠APC＝∠APQ＋∠1，故 ∠1＝∠2 (2) ∠B＝∠C＝60°、∠2＝∠1，△ABP∼△PCQ（AA 相似性質）。${SOLO}`,
      },
      {
        id: 'b-error',
        phase: '錯誤分析',
        eyebrow: '08 / 找錯誤',
        title: '小華的相似寫對了嗎？',
        body: '直角 △ABC 中 ∠ACB＝90°，CD⊥AB。右邊是小華寫的整份證明，其中有問題。',
        source: '對應課本 3-1 p.137 例 3（題目與同學的寫法為自編）',
        interactive: proof({
          figure: [
            poly([rt.A, rt.B, rt.C], fYELLOW),
            line(rt.C, rt.D),
            ...right(rt.C, rt.A, rt.B),
            ...right(rt.D, rt.A, rt.C),
            ...names({ A: [rt.A, -0.35, 0.3], B: [rt.B, 0.4, -0.3], C: [rt.C, -0.4, -0.3], D: [rt.D, 0.35, 0.35] }),
          ],
          rows: [
            { t: S`${AN('A')}＝${AN('A')}（共用角）`, s: 0 },
            { t: S`${AN('ADC')}＝${AN('ACB')}＝90°`, s: 0 },
            { t: S`∴ ${SIM('ACD', 'CBA')}（AA）`, s: 0 },
          ],
          captions: ['小華的證明（整份都在這裡）：這樣寫可以嗎？'],
          top: 9,
          gap: 1.9,
          size: 17,
        }),
        activity: canvas(
          'b-error-q',
          '直角 △ABC 中 ∠ACB＝90°，CD⊥AB。小華寫：「∠A＝∠A（共用角）、∠ADC＝∠ACB＝90°，∴ △ACD∼△CBA（AA）。」① 指出問題 ② 改成正確的寫法 ③ 說明你怎麼決定的。',
          rubric(
            [
              crit('find', '找出問題', FIND_LEVELS),
              crit('fix', '改正', [[0, '沒有改正，或照抄原來的寫法'], [1, '改正的方向對，但缺理由或不完整'], [2, '寫出可以成立的步驟，每一步都有理由']]),
              crit('why', '說明理由', [[0, '沒有說明'], [1, '說明不完整'], [2, '說明清楚，每一步都有依據']]),
            ],
            '∠A 共用：A↔A；∠ADC＝∠ACB：D↔C；剩下 C↔B。正確寫法是 △ACD∼△ABC（AA 相似性質）。小華寫成 △ACD∼△CBA，把 A 對到 C、C 對到 B、D 對到 A，對應頂點的順序錯了。',
            '【找出問題】0 分：「小華寫錯了」（題目已說有問題，只重述）／「∠A＝∠A 那一行錯」（那一行是對的）。1 分：「△ACD∼△CBA 這一行有問題」。2 分：「△ACD∼△CBA 這一行把 A 對到 C，頂點順序和相等的角對不起來」。【改正】0 分：「△ACD∼△CBA（AA）」（照抄）。1 分：「△ACD∼△ABC」（沒有理由）。2 分：「∠A 共用、∠ADC＝∠ACB＝90°，所以 △ACD∼△ABC（AA）」／「∠A 共用、兩個直角，△ADC∼△ACB（AA）」。【說明理由】0 分：「因為 AA」。1 分：「由 ∠A 共用，知道頂點 A 對到 A」（只說了一組對應）。2 分：「∠A 共用得 A↔A，兩個直角得 D↔C，剩下 C↔B」。',
          ),
        ),
        notes: `相似三角形「寫的順序就是對應的順序」，順序錯了後面求對應邊比也會錯。題目刻意不用例 3，避免例 3 的課本寫法直接給出訂正。${ERR}`,
      },
      {
        id: 'b-exit',
        phase: '出場券',
        eyebrow: '09 / 出場券',
        title: '證明兩線段相等，怎麼找方向？',
        body: '用今天例 2 的想法，做一題新的。',
        source: '對應課本 3-1 p.136–137（自編出場券）',
        // 老師 2026-11-27：幾何的出場券要附圖。只畫題目給的條件與要證的兩條線段，不塗哪兩個三角形
        interactive: (() => {
          const P0 = pt(1.2, 9.8), Q0 = pt(1.2, 1.4), R0 = pt(9.6, 1.4), S0 = pt(9.6, 9.8);
          const T0 = lerp(Q0, R0, 0.38), U0 = lerp(R0, S0, 0.38);
          return staticFig({
            figure: [
              poly([P0, Q0, R0, S0], fYELLOW),
              line(P0, T0, { color: BLUE, width: 2.6 }),
              line(Q0, U0, { color: ORANGE, width: 2.6 }),
              tick(Q0, T0, 2),
              tick(R0, U0, 2),
              names({ P: [P0, -0.45, 0.35], Q: [Q0, -0.45, -0.35], R: [R0, 0.45, -0.35], S: [S0, 0.45, 0.35], T: [T0, 0, -0.6], U: [U0, 0.5, 0] }),
            ],
            lines: [{ text: S`正方形 $PQRS$`, step: 0 }, { text: S`已知：$\overline{QT}=\overline{RU}$`, step: 0 }, { text: S`要證：$\overline{PT}=\overline{QU}$`, step: 0 }],
            caption: '示意圖：只畫出題目給的條件',
            top: 8.8,
            x: 14.6,
            gap: 1.5,
            size: 17,
          });
        })(),
        activity: short(
          'b-exit-q',
          '正方形 PQRS 中，T、U 分別在 QR、RS 上，而且 QT＝RU。要證明 PT＝QU，你會先找哪兩個三角形？說明為什麼選它們，並寫出三組條件、理由和全等性質。',
          rubric(
            [
              crit('plan', '怎麼選三角形', [[0, '沒有說明，或只寫要找全等的三角形'], [1, '指出本題一個三角形和它包含的待證線段'], [2, '說出兩個三角形各包含哪一條待證線段，而且是對應邊']]),
              crit('use', '條件與性質', [[0, '沒有寫、三角形選錯，或照抄例子'], [1, '三角形選對，但條件、理由或性質不完整'], [2, '三角形選對，條件、理由與性質都寫出來']]),
            ],
            '找分別包含 PT、QU 的兩個三角形，而且 PT、QU 是對應邊：△PQT 和 △QRU。PQ＝QR（正方形四邊相等）、∠PQT＝∠QRU＝90°（正方形的內角）、QT＝RU（已知），SAS，故 PT＝QU（對應邊相等）。',
            '【怎麼選三角形】0 分：「不知道」／「找兩個全等的三角形」（只抄前頁的策略，沒有對到本題）。1 分：「△PQT 包含 PT」。2 分：「△PQT 包含 PT、△QRU 包含 QU，PT、QU 是對應邊」。【條件與性質】0 分：「△ADE 和 △ABG」（照抄例 2，不是這一題）。1 分：「△PQT 和 △QRU，SAS」。2 分：「△PQT 和 △QRU：PQ＝QR（正方形）、∠Q＝∠R＝90°（正方形的內角）、QT＝RU（已知），SAS」。',
          ),
        ),
      },
      reflect('b-reflect', '我能找出兩個全等（或相似）的三角形，寫出條件和理由', '自編自評：對應課本 3-1 p.136–137 重點'),
    ],
  );
})();

/* ═════════════════════ 第 3 堂：判別平行四邊形、特殊三角形 ═════════════════════ */
const lessonC = (() => {
  const pg = { A: pt(2.8, 8), B: pt(0.8, 2.5), C: pt(6.8, 2.5), D: pt(8.8, 8) };
  const pgBase = () => [
    poly([pg.A, pg.B, pg.C, pg.D], fORANGE),
    line(pg.A, pg.C),
    ang(pg.C, pg.A, pg.D, '1', RED),
    ang(pg.A, pg.C, pg.B, '2', RED),
    ...names({ A: [pg.A, -0.2, 0.45], B: [pg.B, -0.35, -0.4], C: [pg.C, 0.35, -0.4], D: [pg.D, 0.35, 0.4] }),
  ];
  // 隨堂：對角線交於 O（平行四邊形，示範用不同的面積數字）
  const dg = (() => {
    const A = pt(2.8, 8.4), B = pt(0.8, 2.6), C = pt(7, 2.6), D = pt(9, 8.4);
    return { A, B, C, D, O: meet(A, C, B, D) };
  })();
  // 例 5：正方形摺紙（邊長 7）
  const fd = (() => {
    const s = 7, B = pt(1, 1.2), C = pt(1 + s, 1.2), D = pt(1 + s, 1.2 + s), A = pt(1, 1.2 + s);
    const Pp = pt(1 + s / 2, 1.2 + s), Q = pt(1 + s / 2, 1.2);
    const E = pt(1 + s / 2, 1.2 + Math.sqrt(s * s - (s / 2) ** 2));
    const R = pt(1 + s, 1.2 + s * Math.tan(Math.PI / 6));
    return { A, B, C, D, P: Pp, Q, E, R };
  })();
  const fdNames = (o = {}) => names({ A: [fd.A, -0.35, 0.35], B: [fd.B, -0.35, -0.35], C: [fd.C, 0.35, -0.35], D: [fd.D, 0.35, 0.35], P: [fd.P, 0, 0.45], Q: [fd.Q, 0, -0.5], ...(o.E === false ? {} : { E: [fd.E, -0.45, 0.15] }), ...(o.R === false ? {} : { R: [fd.R, 0.45, 0] }) });
  return lesson(
    'g9-3-1c',
    3,
    '判別平行四邊形與特殊三角形',
    '證明四邊形是平行四邊形（例 4）；用色紙摺出三角形，再證明它的形狀（例 5）。拖曳頂點、逐步摺紙，證明逐行呈現。',
    ['能用平行四邊形的判別性質證明四邊形是平行四邊形', '能用三角形面積的關係推得線段相等', '能用特殊直角三角形與等腰三角形的性質寫證明'],
    [
      {
        id: 'c-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起要用的性質',
        title: '平行四邊形的判別與 30°－60°－90°',
        body: '課本頁邊的「學習時光機」：三邊比 1：√3：2 的直角三角形。先做兩題。',
        source: '對應課本 3-1 p.138、p.139 學習時光機（IRS 數字為自編）',
        figures: [fig('right-306090', '課本 p.139 學習時光機：30°、60°、90° 的直角三角形')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            poly([pt(0.8, 1.2), pt(0.8 + 3.464 * 2.2, 1.2), pt(0.8 + 3.464 * 2.2, 1.2 + 2 * 2.2)], fYELLOW),
            ...right(pt(0.8 + 3.464 * 2.2, 1.2), pt(0.8, 1.2), pt(0.8 + 3.464 * 2.2, 5.6)),
            ang(pt(0.8 + 3.464 * 2.2, 1.2), pt(0.8, 1.2), pt(0.8 + 3.464 * 2.2, 5.6), '30°', RED),
            ang(pt(0.8, 1.2), pt(0.8 + 3.464 * 2.2, 5.6), pt(0.8 + 3.464 * 2.2, 1.2), '60°', BLUE),
            { ...G.lab(4.6, 0.55, S`$\sqrt{3}$`, { size: 16 }), focus: [0, 1] },
            { ...G.lab(8.95, 3.4, '1', { size: 16 }), focus: [0, 1] },
            { ...G.lab(3.9, 4.0, '2', { size: 16 }), focus: [0, 1] },
            poly([pt(1.6, 7), pt(7, 7), pt(8.6, 9.8), pt(3.2, 9.8)], fORANGE),
          ],
          top: 9.6,
          x: 14.8,
          gap: 1.3,
          size: 16,
          lines: [{ text: '邊長比 1：√3：2', step: 0 }, { text: '⇔ 角是 30°、60°、90°', step: 0 }, { text: '最短邊（對 30°）是斜邊的一半', step: 1 }, { text: '三角形面積＝½×底×高', step: 2 }],
          captions: ['邊長比 1：√3：2 和角度 30°、60°、90° 互相對應', '斜邊是最短邊的 2 倍', '平行四邊形的判別性質，等一下再一起整理'],
        }),
        activity: num(
          'c-retrieve-q',
          '直接寫出答案',
          [
            ['30°、60°、90° 的直角三角形，最短邊長 4，斜邊長＝？', '8', '4*2'],
            ['兩平行線的距離是 5，底邊 8 的三角形頂點在一條線上、底在另一條線上，面積＝？', '20', '8*5/2'],
          ],
          '(1) 最短邊：斜邊＝1：2，斜邊＝8。(2) 兩平行線間的距離就是高，面積＝½×8×5＝20。',
        ),
        notes: '第 2 題鋪陳例 4：兩平行線之間的三角形，高都一樣。',
      },
      {
        id: 'c-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: 'D 往右移，面積怎麼變？',
        body: '四邊形 ABCD 中，∠1＝∠2（∠DAC＝∠ACB）。先猜。',
        source: '對應課本 3-1 p.138 例 4（題目同課本，選項為自編）',
        interactive: V.figSteps({ view: VIEW, figure: pgBase(), lines: [{ text: '先猜', step: 0 }], captions: ['四邊形 ABCD，∠1＝∠2'], top: 6, x: 14.7 }),
        activity: single('c-predict-q', '∠1＝∠2 不變，把 D 沿著通過 A 的平行線往右移，△ACD 的面積會怎樣？', ['變大', '變小', '不變', '不一定'], 0, '變大。AD // BC，△ACD 的高不變，底 AD 變長，面積變大。下一頁拖拖看：拖到哪裡兩個三角形的面積會相等？'),
        notes: '先公布統計、不公布答案。',
      },
      {
        id: 'c-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '讓兩個三角形面積相等',
        body: '∠1＝∠2，所以 D 只能在通過 A、平行 BC 的線上。拖橘點 D，讓藍、橘兩個三角形面積相等。',
        source: '對應課本 3-1 p.138 例 4（可拖曳的圖與數字為自編）',
        interactive: P.pgramExplore(),
        activity: {
          id: 'c-explore-q',
          type: 'manipulate',
          prompt: '把 D 拖到 △ACD 面積＝△ABC 面積的位置，再按「送出我的操作」。',
          check: 'Dx==9',
          record: ['Dx'],
          explanation: '兩個三角形的高都是 h＝5。△ABC 面積 15，要 △ACD 也是 15，底 AD 就要等於 BC＝6：D 在 x＝9 的位置，這時 ABCD 是平行四邊形。',
        },
        notes: '具體操作（CRA）：同高的三角形，面積相等 ⇔ 底相等。',
      },
      {
        id: 'c-ex4',
        phase: '工作範例',
        eyebrow: '04 / 例 4',
        title: '判別平行四邊形',
        body: '∠1＝∠2 和兩個三角形面積相等，各能推出什麼？先自己想，再按「下一步」。',
        source: src(138),
        figures: [fig('ex4', '課本 p.138 例 4')],
        interactive: proof({
          figure: pgBase(),
          rows: [
            { t: '∵ ∠1＝∠2', s: 0, hl: [ang(pg.C, pg.A, pg.D, '', BLUE), ang(pg.A, pg.C, pg.B, '', BLUE)] },
            { t: S`∴ ${PAR('AD', 'BC')}（內錯角相等）…①`, s: 1, hl: [hi(pg.A, pg.D, RED), hi(pg.B, pg.C, RED)] },
            { t: '設平行線間的距離為 h', s: 2, hl: [line(pg.A, pt(pg.A[0], 2.5), { dash: true, color: VIOLET }), line(pt(pg.C[0], 8), pg.C, { dash: true, color: VIOLET }), G.lab(2.45, 5.2, 'h', { size: 15, color: VIOLET }), G.lab(7.15, 5.2, 'h', { size: 15, color: VIOLET })] },
            { t: S`$\frac{1}{2}$×${OL('BC')}×h＝$\frac{1}{2}$×${OL('AD')}×h`, s: 3, hl: [shade([pg.A, pg.B, pg.C], fBLUE), shade([pg.A, pg.C, pg.D], fTEAL)] },
            { t: S`得 ${OL('BC')}＝${OL('AD')} …②`, s: 4 },
            { t: '由①②：一雙對邊平行且相等', s: 5 },
            { t: '故 ABCD 為平行四邊形', s: 5 },
          ],
          captions: ['已知：∠1＝∠2', '內錯角相等，兩直線平行', '兩平行線間的距離處處相等', '△ABC 面積＝△ACD 面積', '高一樣，底也一樣', '平行四邊形的判別性質'],
        }),
        activity: single(
          'c-ex4-q',
          '例 4 最後用的是平行四邊形的哪一個判別性質？',
          ['一雙對邊平行且相等', '兩雙對邊分別相等', '兩雙對角分別相等', '兩對角線互相平分'],
          0,
          '① AD // BC（內錯角相等），② AD＝BC（面積相等、高相等），同一雙對邊 AD、BC 平行而且相等。',
        ),
        notes: `課本 p.138 例 4（教用版：一雙對邊平行且相等）。追問：只有 ① 或只有 ② 夠嗎？（不夠：只平行可能是梯形）${WORKED}`,
      },
      {
        id: 'c-ex4-practice',
        phase: '隨堂練習',
        eyebrow: '05 / 例 4 隨堂',
        title: '四塊面積都相等的四邊形',
        body: '左圖用另一組數字示範 BO 和 DO 的關係。課本的題目先在課本上寫完，再選答案。',
        source: srcChoice(138),
        figures: [fig('ex4-practice', '課本 p.138 例 4 隨堂練習')],
        interactive: proof({
          figure: [
            poly([dg.A, dg.B, dg.C, dg.D], fORANGE),
            line(dg.A, dg.C),
            line(dg.B, dg.D),
            ...names({ A: [dg.A, -0.2, 0.45], B: [dg.B, -0.35, -0.4], C: [dg.C, 0.35, -0.4], D: [dg.D, 0.35, 0.4], O: [dg.O, 0, -0.6] }),
          ],
          rows: [
            { t: '示範：△AOB＝△AOD＝6，BO＝4', s: 0, hl: [shade([dg.A, dg.O, dg.B], fBLUE), shade([dg.A, dg.O, dg.D], fTEAL)] },
            { t: '兩個三角形都以 A 為頂點，高相同', s: 1, hl: [line(dg.A, foot(dg.A, dg.B, dg.D), { dash: true, color: VIOLET }), ...right(foot(dg.A, dg.B, dg.D), dg.A, dg.D, { color: VIOLET })] },
            { t: '½×4×h＝6，h＝3', s: 2 },
            { t: S`½×${OL('DO')}×3＝6，${OL('DO')}＝4`, s: 3, hl: [hi(dg.B, dg.O, RED), hi(dg.O, dg.D, RED)] },
            { t: S`${OL('BO')}＝${OL('DO')}：等高、等面積 ⇒ 等底`, s: 4 },
          ],
          captions: ['示範的數字', 'A 到 BD 的距離是兩個三角形共同的高', '由 △AOB 算出高', '由 △AOD 算出 DO', '高相同、面積相同，底也相同'],
        }),
        activity: single(
          'c-ex4-practice-q',
          '課本隨堂：由「△AOB 面積＝△AOD 面積」推得 BO＝DO，直接用的理由是？',
          ['兩個三角形的高相同，面積相等，底就相等', '對頂角相等', '平行四邊形的對角線互相平分', '全等三角形的對應邊相等'],
          0,
          '△AOB、△AOD 的底 BO、DO 在同一直線 BD 上，高都是 A 到 BD 的距離，面積相等所以底相等（等底同高）。同理 AO＝CO。兩對角線互相平分，所以 ABCD 是平行四邊形。「平行四邊形的對角線互相平分」是要證的結果，不能先用。',
        ),
        notes: `課本 p.138 隨堂教用答案：△AOB 面積＝△AOD 面積，BO＝DO（等底同高）…①；△AOD 面積＝△COD 面積，AO＝CO …②；由①②，四邊形 ABCD 為平行四邊形（兩對角線互相平分）。${SOLO}`,
      },
      {
        id: 'c-fold',
        phase: '具體操作',
        eyebrow: '06 / 摺摺看',
        title: '用正方形色紙摺一摺',
        body: '拿一張正方形色紙跟著摺（課本附件 7）。按「下一步」看每一步的摺痕。',
        source: '對應課本 3-1 p.139 例 5 摺紙步驟（IRS 的邊長為自編）',
        figures: [fig('ex5', '課本 p.139 例 5 摺紙步驟')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            poly([fd.A, fd.B, fd.C, fd.D], fORANGE),
            { ...line(fd.P, fd.Q, { dash: true, color: RED }), step: 0, focus: [0, 3] },
            { ...line(fd.B, fd.R, { dash: true, color: RED }), step: 1, focus: [1, 3] },
            { ...poly([fd.B, fd.R, fd.E], 'rgba(255,138,61,.45)'), step: 1, focus: [1, 3] },
            { ...line(fd.B, fd.E, { color: BLUE, width: 3 }), step: 2, focus: [2, 3] },
            { ...line(fd.C, fd.E, { color: BLUE, width: 3 }), step: 2, focus: [2, 3] },
            { ...poly([fd.B, fd.C, fd.E], 'rgba(47,128,237,.18)'), step: 3, focus: [3] },
            fdNames({ E: false, R: false }),
            P.lab(fd.E, 'E', -0.45, 0.15, { step: 1 }),
            P.lab(fd.R, 'R', 0.45, 0, { step: 1 }),
          ],
          top: 9.2,
          x: 14.8,
          gap: 1.9,
          size: 16,
          lines: [{ text: '步驟 1：對摺，摺痕 PQ', step: 0 }, { text: '步驟 2：C 摺到 PQ 上的 E', step: 1 }, { text: '（摺痕是 BR）', step: 1 }, { text: '步驟 3：摺出 BE、CE', step: 2 }, { text: '△BCE 是正三角形？', step: 3 }],
          captions: ['P、Q 是 AD、BC 的中點', 'C 點落在 PQ 上，標記為 E：BE＝BC', '連出 BE、CE', '要證明它真的是正三角形'],
        }),
        // 題幹不寫出 BQ、BE 的長（要學生自己由中點、摺疊推）；解析只寫 QE 的算法，不寫三邊比與角度（那是下一頁例 5 的 IRS）
        activity: num(
          'c-fold-q',
          '用邊長 4 的正方形色紙照步驟摺，在直角 △EBQ 中',
          [['QE＝？（根式寫最簡）', '2√3', 'sqrt(4**2-2**2)']],
          'Q 是 BC 的中點，BQ＝2；C 摺到 E、摺痕通過 B，BE＝BC＝4。QE＝√(4²－2²)＝√12＝2√3。',
          { form: 'simplest-radical' },
        ),
        notes: '課本例 5 可搭配附件 7。這一頁只摺、不量角（量到的角度就是下一頁例 5 的答案）；例 5 的 IRS 公布後，再請學生量 △BCE 的三個角，追問「量出來的角度算證明嗎？」。',
      },
      {
        id: 'c-ex5',
        phase: '工作範例',
        eyebrow: '07 / 例 5',
        title: '例 5：摺出來的三角形',
        body: '摺疊後 BE＝BC。先自己找出直角 △EBQ 的角，再按「下一步」。',
        source: src(139),
        figures: [fig('ex5', '課本 p.139 例 5')],
        interactive: proof({
          figure: [
            poly([fd.A, fd.B, fd.C, fd.D], 'rgba(255,138,61,.14)'),
            line(fd.P, fd.Q, { dash: true, color: '#6b7394' }),
            line(fd.B, fd.E),
            line(fd.C, fd.E),
            ...right(fd.Q, fd.B, fd.E),
            fdNames({ R: false }),
          ],
          rows: [
            { t: S`${OL('BE')}＝${OL('BC')}（摺疊），${OL('BC')}＝2${OL('BQ')}`, s: 0, hl: [hi(fd.B, fd.E, RED), hi(fd.B, fd.C, RED)] },
            { t: S`∴ ${OL('BE')}＝2${OL('BQ')}`, s: 1, hl: [hi(fd.B, fd.Q, BLUE)] },
            { t: S`${OL('BQ')}：${OL('BE')}：${OL('QE')}＝1：2：$\sqrt{3}$`, s: 2, hl: [shade([fd.B, fd.Q, fd.E], fBLUE)] },
            { t: S`△EBQ 是 30°、60°、90°，${AN('EBQ')}＝60°`, s: 3, hl: [ang(fd.Q, fd.B, fd.E, '60°', RED)] },
            { t: S`${AN('EBC')}＝60°，且 ${OL('BE')}＝${OL('BC')}`, s: 4 },
            { t: '∴ △BCE 為正三角形', s: 5, hl: [shade([fd.B, fd.C, fd.E], fORANGE)] },
          ],
          captions: ['摺疊後 BE 就是原來的 BC；Q 是 BC 的中點', '所以 BE 是 BQ 的 2 倍', '畢氏定理：QE＝√(2²－1²)×BQ', '1：√3：2 對應 30°、60°、90°', '頂角 60° 的等腰三角形', '底角也是 60°，三個角都是 60°'],
        }),
        activity: num(
          'c-ex5-q',
          '例 5：直角 △EBQ 中（∠BQE＝90°）',
          [
            ['∠EBQ＝？ 度', '60', '180*acos(Rational(1,2))/pi'],
            ['∠BEQ＝？ 度', '30', '180*asin(Rational(1,2))/pi'],
          ],
          'BE＝BC＝2BQ，BQ：BE＝1：2，QE＝√(2²－1²)BQ＝√3 BQ，三邊比 1：2：√3，所以 △EBQ 是 30°、60°、90° 的直角三角形：∠EBQ＝60°（夾在短股與斜邊之間）、∠BEQ＝30°。頂角 60° 的等腰 △BCE 是正三角形。',
        ),
        notes: `課本 p.139 例 5。頂角 60° 的等腰三角形：兩底角 (180°－60°)÷2＝60°，所以是正三角形。${WORKED}`,
      },
      {
        id: 'c-ex5-practice',
        phase: '隨堂練習',
        eyebrow: '08 / 例 5 隨堂',
        title: '承例 5：摺痕 BR 和 ER 的關係',
        body: '課本 p.139 隨堂：承例 5，BR 是摺痕。先用摺疊找出 △BRE 的角，再看 BR 和 ER 有什麼關係（左圖用邊長 6 示範）。',
        source: srcDemo(139),
        interactive: proof({
          figure: [
            poly([fd.A, fd.B, fd.C, fd.D], 'rgba(255,138,61,.14)'),
            line(fd.P, fd.Q, { dash: true, color: '#6b7394' }),
            line(fd.B, fd.R),
            line(fd.B, fd.E),
            line(fd.E, fd.R),
            ...right(fd.E, fd.B, fd.R),
            ...right(fd.C, fd.B, fd.D),
            fdNames(),
          ],
          rows: [
            { t: S`示範：邊長 6，${OL('BE')}＝${OL('BC')}＝6`, s: 0 },
            { t: S`${AN('EBR')}＝${AN('CBR')}＝60°÷2＝30°`, s: 1, hl: [ang(fd.E, fd.B, fd.R, '', RED), ang(fd.R, fd.B, fd.C, '', RED)] },
            { t: S`${AN('BER')}＝${AN('C')}＝90°（摺疊）`, s: 2, hl: [...right(fd.E, fd.B, fd.R, { color: RED, width: 2.6 })] },
            { t: '△BRE 是 30°、60°、90°', s: 3, hl: [shade([fd.B, fd.R, fd.E], fBLUE)] },
            { t: S`${OL('ER')}＝$2\sqrt{3}$，${OL('BR')}＝$4\sqrt{3}$`, s: 4, hl: [hi(fd.E, fd.R, RED), hi(fd.B, fd.R, BLUE)] },
            { t: S`${OL('BR')}＝2${OL('ER')}`, s: 5 },
          ],
          captions: ['另一組數字：邊長 6', 'BR 是摺痕，把 ∠EBC 平分', '摺過去的角和原來的直角一樣', '三個角 30°、60°、90°', 'ER：BE：BR＝1：√3：2，BE＝6', '斜邊是最短邊的 2 倍'],
        }),
        activity: num(
          'c-ex5-practice-q',
          '承例 5：先由摺疊求 △BRE 的角',
          [
            ['∠EBR＝？ 度', '30', '60/2'],
            ['∠ERB＝？ 度', '60', '180-90-30'],
          ],
          '(1) △BRE≅△BRC，∠EBR＝∠CBR＝60°÷2＝30°。(2) ∠BER＝∠C＝90°，∠ERB＝180°－90°－30°＝60°。△BRE 是 30°、60°、90° 的直角三角形，斜邊 BR 是最短邊 ER 的 2 倍，故 BR＝2ER（這就是課本隨堂要證的結論）。',
        ),
        notes: `課本 p.139 隨堂教用答案：由例 5 可知 ∠EBC＝60°，又 △BRE≅△BRC，∠BER＝∠C＝90°，∠EBR＝∠CBR＝30°，∠ERB＝60°，即 △BRE 為 30°、60°、90° 的直角三角形，故 BR＝2ER。示範數字核算：ER＝6÷√3＝2√3，BR＝4√3。${SOLO}`,
      },
      {
        id: 'c-error',
        phase: '錯誤分析',
        eyebrow: '09 / 找錯誤',
        title: '小安判別的平行四邊形對嗎？',
        body: '小安說：「一雙對邊平行、另一雙對邊相等，就是平行四邊形。」右邊是他對四邊形 PQRS 的判別，判斷對不對。',
        source: '對應課本 3-1 p.138 學習時光機（小安的說法為自編）',
        interactive: proof({
          figure: [
            poly([pt(2.4, 8), pt(0.8, 2.5), pt(7.0, 2.5), pt(8.6, 8)], fORANGE),
            ...names({ P: [pt(2.4, 8), -0.2, 0.45], Q: [pt(0.8, 2.5), -0.35, -0.4], R: [pt(7.0, 2.5), 0.35, -0.4], S: [pt(8.6, 8), 0.3, 0.45] }),
          ],
          rows: [
            { t: S`四邊形 PQRS 中，${PAR('PS', 'QR')}`, s: 0, hl: [hi(pt(2.4, 8), pt(8.6, 8), BLUE), hi(pt(0.8, 2.5), pt(7.0, 2.5), BLUE)] },
            { t: S`而且 ${OL('PQ')}＝${OL('SR')}`, s: 0, hl: [hi(pt(2.4, 8), pt(0.8, 2.5), RED), hi(pt(7.0, 2.5), pt(8.6, 8), RED)] },
            { t: '所以 PQRS 是平行四邊形', s: 0 },
          ],
          captions: ['小安的判別（整份都在這裡）：這樣可以嗎？'],
          top: 9,
          gap: 1.9,
          size: 17,
        }),
        activity: canvas(
          'c-error-q',
          '小安的判別對嗎？① 判斷並說明理由（可以畫一個例子）② 用 PQRS 的邊寫出要怎麼改小安的條件，才一定是平行四邊形；並說明你在 ① 用的例子為什麼就不符合了。',
          rubric(
            [
              crit('judge', '判斷', [[0, '判斷錯誤、只寫判斷，或理由只是換句話說'], [1, '判斷正確，理由方向對但不完整'], [2, '判斷正確，理由清楚，可以畫圖說明']]),
              crit('fix', '改正條件', [[0, '沒有寫、寫錯，或只抄一般的判別性質'], [1, '用這個四邊形的邊寫出正確的條件，沒有說明例子為什麼不符合'], [2, '寫出正確的條件，並說明例子為什麼不符合']]),
            ],
            '不對。等腰梯形就是反例：PS // QR、PQ＝SR，但 PQ 和 SR 不平行，不是平行四邊形（左圖剛好是平行四邊形，但等腰梯形也符合小安的條件）。正確的判別要「同一雙對邊平行且相等」：改成 PS // QR 且 PS＝QR（等腰梯形的 PS、QR 不等長，就被排除），或 PQ // SR 且 PQ＝SR（等腰梯形的 PQ、SR 不平行）。',
            '【判斷】0 分：「不對」（只有判斷）／「對，兩組對邊都有條件」（判斷錯）／「不對，條件不夠」（只是換句話說）。1 分：「不對，PQ 和 SR 可能不平行」（說出缺哪個關係，沒有舉出例子）。2 分：「不對，等腰梯形 PS // QR、PQ＝SR，卻不是平行四邊形」。【改正條件】0 分：「一雙對邊平行且相等」（照抄例 4 的選項，沒有用這個四邊形的邊）／「兩條對角線相等」（錯）。1 分：「改成 PS // QR 且 PS＝QR」。2 分：「改成 PS // QR 且 PS＝QR；等腰梯形的 PS 和 QR 不一樣長，就不符合了」／「改成 PQ // SR 且 PQ＝SR；等腰梯形的 PQ、SR 不平行，就不符合了」。',
          ),
        ),
        notes: `常見錯誤：把「一雙對邊平行且相等」記成兩雙不同的對邊。${ERR}`,
      },
      {
        id: 'c-exit',
        phase: '出場券',
        eyebrow: '10 / 出場券',
        title: '摺出來量過了，為什麼還要證明？',
        body: '用自己的話回答。',
        source: '對應課本 3-1 p.139 例 5（自編出場券）',
        activity: short(
          'c-exit-q',
          '小妍摺完用量角器量 △BCE 的三個角，覺得它是正三角形。① 為什麼還要證明？② 如果改用邊長 26 的正方形色紙照同樣的步驟摺，△BCE 還是正三角形嗎？用邊長 26 算出 BQ、BE 等長度來說明。',
          rubric(
            [
              crit('why', '為什麼要證明', [[0, '沒有說明'], [1, '說明不完整'], [2, '說明清楚，理由合理']]),
              crit('apply', '換一張紙', [[0, '沒有回答、判斷錯誤、只寫判斷、理由只是換句話說，或只照抄例子的結論'], [1, '判斷正確，用新紙的長度推出一個關係'], [2, '判斷正確，用新紙的長度一路推到正三角形']]),
            ],
            '① 量角有誤差，也只代表這一次摺的結果；證明說明只要照步驟摺，一定得到正三角形。② 還是正三角形。邊長 26 時 BQ＝13、BE＝BC＝26，BE 仍是 BQ 的 2 倍，三邊比仍是 1：2：√3，∠EBQ＝60°，頂角 60° 的等腰 △BCE 是正三角形；證明裡沒有用到邊長是多少。',
            '【為什麼要證明】0 分：「因為要證明」（重述題目）。1 分：「量的不準」。2 分：「量角有誤差，也只是這一次摺的；證明說明照步驟摺一定是正三角形」。【換一張紙】0 分：「是」（只有判斷）／「不是，邊長變了」（判斷錯）。0 分：「是，形狀一樣」（只是換句話說）／「是，BE 還是 BQ 的 2 倍」（只照抄例 5 公布的關係，沒有用新紙的長度）。1 分：「是，BQ＝13、BE＝BC＝26，BE 是 BQ 的 2 倍」。2 分：「是，BQ＝13、BE＝26，QE＝√(676－169)＝13√3，BQ：BE＝13：26，所以 ∠EBQ＝60°；等腰 △BCE 的頂角 60°，三個角都是 60°」。',
          ),
        ),
      },
      reflect('c-reflect', '我能用判別性質證明平行四邊形，也能用特殊直角三角形證明正三角形', '自編自評：對應課本 3-1 p.138–139 重點'),
    ],
  );
})();

/* ═════════════════════ 第 4 堂：代數證明（奇數與偶數） ═════════════════════ */
const lessonD = (() => {
  // 例 6 的面積模型：邊長 2k＋1（k＝2，一格 1.6）
  const u = 1.6, k = 2, x0 = 0.8, y0 = 1.2;
  const big = 2 * k * u;
  const sqBlocks = [
    { ...shade([pt(x0, y0 + u), pt(x0 + big, y0 + u), pt(x0 + big, y0 + u + big), pt(x0, y0 + u + big)], fBLUE), focus: [2, 4] },
    { ...shade([pt(x0 + big, y0 + u), pt(x0 + big + u, y0 + u), pt(x0 + big + u, y0 + u + big), pt(x0 + big, y0 + u + big)], fORANGE), focus: [2, 4] },
    { ...shade([pt(x0, y0), pt(x0 + big, y0), pt(x0 + big, y0 + u), pt(x0, y0 + u)], fORANGE), focus: [2, 4] },
    { ...shade([pt(x0 + big, y0), pt(x0 + big + u, y0), pt(x0 + big + u, y0 + u), pt(x0 + big, y0 + u)], 'rgba(229,72,77,.45)'), focus: [2, 3, 4] },
  ];
  const grid = [];
  for (let i = 0; i <= 2 * k + 1; i++) {
    grid.push(line(pt(x0 + i * u, y0), pt(x0 + i * u, y0 + (2 * k + 1) * u), { color: '#b7bdd3', width: 1 }));
    grid.push(line(pt(x0, y0 + i * u), pt(x0 + (2 * k + 1) * u, y0 + i * u), { color: '#b7bdd3', width: 1 }));
  }
  // 偶＋奇：圓點兩個一對
  const dots = (n, x, y, color) => Array.from({ length: n }, (_, i) => dot(pt(x + (i % 2) * 0.7, y - Math.floor(i / 2) * 0.7), { color }));
  return lesson(
    'g9-3-1d',
    4,
    '代數證明：奇數與偶數',
    '從「舉例」到「證明」：用代數式表示任意的偶數、奇數，寫出奇數、偶數相關的代數證明。數線、圓點與面積模型和算式同步呈現，最後找出同學證明中的錯誤。',
    ['能說明舉例和證明的不同', '能用代數式表示任意的偶數與奇數，並判斷式子的奇偶', '能用代數式寫出奇數、偶數相關的證明，並說明每一步的依據'],
    [
      {
        id: 'd-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起乘法公式',
        title: '和的平方公式',
        body: '代數證明要用到八上的乘法公式。先做三題。',
        source: '銜接八上 1-2 乘法公式（IRS 數字為自編）',
        interactive: V.stepsViz([S`$(a+b)^2$`, S`$=a^2+2ab+b^2$`, S`$(2k+1)^2=(2k)^2+2\times2k\times1+1^2$`], ['和的平方公式', '平方＋兩倍乘積＋平方', '把 a 換成 2k、b 換成 1'], { size: 22 }),
        activity: num(
          'd-retrieve-q',
          '直接寫出答案',
          [
            ['$(2\\times5+1)^2$＝？', '121', '(2*5+1)**2'],
            ['$2k+1$，當 $k=-4$ 時的值＝？', '-7', '2*(-4)+1'],
            ['$(2k+1)^2$ 展開後，$k^2$ 項的係數＝？', '4', '4'],
          ],
          '(1) 11²＝121。(2) 2×(－4)＋1＝－7。(3) (2k＋1)²＝4k²＋4k＋1，k² 的係數是 4。',
        ),
        notes: '第 2 題鋪陳：2k＋1 在 k 是負整數時也是奇數。',
      },
      {
        id: 'd-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '1、3、5、7、9 的平方都是奇數，這樣算證明嗎？',
        body: '課本 p.140 的漫畫：小翊舉了 5 個例子，說「奇數的平方一定是奇數」。先猜。',
        source: '對應課本 3-1 p.140 漫畫（選項為自編）',
        figures: [fig('comic-q', '課本 p.140 漫畫（前兩格）')],
        activity: single('d-predict-q', '小翊的說法算是「證明」嗎？', ['算，5 個都對', '不算，這只是舉例', '不算，因為奇數的平方不一定是奇數', '要再多舉 5 個才算'], 1, '奇數有無限多個，舉再多個都只是「舉例」，沒有說明其他奇數也成立。結論本身是對的，等一下用代數證明。'),
        notes: '先公布統計、不公布答案。',
      },
      {
        id: 'd-explore',
        phase: '具體操作',
        eyebrow: '03 / 調調看',
        title: '用 2k、2k＋1、2k－1 表示偶數和奇數',
        body: '拉動整數 k，看三個點在數線上的位置。每一個偶數都是 2 的倍數。',
        source: '對應課本 3-1 p.141 偶數與奇數的表示（可調整的數線為自編）',
        interactive: P.parityExplore(),
        activity: {
          id: 'd-explore-q',
          type: 'manipulate',
          prompt: '調整 k，讓綠點 2k－1＝－7，再按「送出我的操作」。',
          check: 'k==-3',
          record: ['k'],
          explanation: '2k－1＝－7，2k＝－6，k＝－3。k 可以是負整數，所以 2k－1 也能表示負的奇數。',
        },
        notes: '課本 p.141 圖解筆記：整數分成偶數（2k）與奇數（2k＋1 或 2k－1），k 為整數。',
      },
      {
        id: 'd-parity',
        phase: '隨堂練習',
        eyebrow: '04 / 隨堂：奇數還是偶數？',
        title: '已知 a 是整數，這些式子是奇數還是偶數？',
        body: '左圖用另外幾個式子示範怎麼判斷。課本的五個式子先在課本上寫完，再選答案。',
        source: srcDemo(142),
        figures: [fig('parity-practice', '課本 p.142 隨堂練習')],
        interactive: V.stepsViz(
          ['$a$ 是整數，$2a$ 一定是偶數', '$2a+4=2(a+2)$：偶數', '$2a-3=2(a-2)+1$：奇數', '$a+3$：$a=1$ 得 $4$，$a=2$ 得 $5$', '$a+3$：都有可能'],
          ['2 乘任何整數都是偶數', '提出 2，括號裡是整數', '寫成 2×整數＋1', 'a 不知道奇偶，舉兩個例子試試', '一個例子偶、一個例子奇：都有可能'],
          { size: 20 },
        ),
        activity: multiple(
          'd-parity-q',
          '課本隨堂：選出「一定是偶數」的式子（可複選）',
          ['$a+1$', '$a+2$', '$2a+2$', '$2a+1$', '$2(2a-1)$'],
          [2, 4],
          '教用答案：(1) a＋1 都有可能 (2) a＋2 都有可能 (3) 2a＋2＝2(a＋1) 偶數 (4) 2a＋1 奇數 (5) 2(2a－1) 偶數。a 不知道是奇是偶，所以 a＋1、a＋2 都有可能。',
        ),
        notes: `課本 p.142 隨堂教用答案：都有可能、都有可能、偶數、奇數、偶數。${SOLO}`,
      },
      {
        id: 'd-sum',
        phase: '工作範例',
        eyebrow: '05 / 偶數＋奇數',
        title: '證明：一個偶數加一個奇數是奇數',
        body: '左邊用圓點看：偶數是一對一對，奇數多一顆。右邊是代數證明，按「下一步」。',
        source: '對應課本 3-1 p.142 證明與動動腦（圓點圖與 IRS 選項為自編）',
        figures: [fig('brain', '課本 p.142 動動腦')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            ...dots(6, 1.2, 9, BLUE),
            G.lab(1.55, 6.6, '偶數 a', { size: 14, color: '#1d4fa3' }),
            G.lab(3.5, 8.3, '＋', { size: 20 }),
            ...dots(7, 4.6, 9, ORANGE),
            G.lab(4.95, 5.9, '奇數 b', { size: 14, color: '#b4541a' }),
            { ...G.lab(4.2, 3.6, '一對一對排完，還多一顆', { size: 14, color: '#5a3fd6' }), step: 4 },
          ],
          top: 9.8,
          x: 14.6,
          gap: 1.45,
          size: 17,
          lines: [
            { text: '要證：偶數＋奇數＝奇數', step: 0 },
            { text: '設 $a=2m$（$m$ 是整數）', step: 1 },
            { text: '設 $b=2n+1$（$n$ 是整數）', step: 1 },
            { text: '$a+b=2m+(2n+1)$', step: 2 },
            { text: '$=2m+2n+1=2(m+n)+1$', step: 3 },
            { text: '$m+n$ 是整數，$2(m+n)$ 是偶數', step: 4 },
            { text: '故 $a+b$ 是奇數', step: 4 },
          ],
          captions: ['先看圓點，再想怎麼用代數式寫', '用代數式表示任意的偶數、奇數', '相加、去括號', '提出 2', '2 乘整數是偶數，再加 1 是奇數'],
        }),
        activity: single(
          'd-sum-q',
          '動動腦：在這個證明中，可以假設 $a=2m$、$b=2m+1$（$m$ 是整數）嗎？',
          ['不行，這樣 a、b 只能是相鄰的偶數和奇數', '可以，m 是任意整數', '不行，因為 2m＋1 不是奇數', '可以，只要 m 是正整數'],
          0,
          '教用答案：否。a、b 分別是任意的偶數、奇數，彼此沒有關係；用同一個 m，會限制 b 只能是 a 的下一個數（例如 4 和 5），就不是「任意」了。',
        ),
        notes: `課本 p.142：也可以用相同的方法證明「任意兩個偶數的和也是偶數」，可以請學生口頭說明（2m＋2n＝2(m＋n)）。${WORKED}`,
      },
      {
        id: 'd-ex6',
        phase: '工作範例',
        eyebrow: '06 / 例 6',
        title: '奇數的平方還是奇數',
        body: '左圖是邊長 2k＋1 的正方形（k＝2）：藍、橘兩塊都能分成兩半，只多出紅色那一格。按「下一步」。',
        source: '對應課本 3-1 p.143 例 6（面積模型與 IRS 數字為自編）',
        figures: [fig('ex6', '課本 p.143 例 6')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            ...sqBlocks,
            ...grid,
            poly([pt(x0, y0), pt(x0 + big + u, y0), pt(x0 + big + u, y0 + big + u), pt(x0, y0 + big + u)], 'rgba(0,0,0,0)'),
            G.lab(x0 + big / 2, y0 + big + u + 0.5, '$2k$', { size: 15 }),
            G.lab(x0 + big + u / 2, y0 + big + u + 0.5, '$1$', { size: 15 }),
          ],
          top: 9.8,
          x: 14.6,
          gap: 1.45,
          size: 17,
          lines: [
            { text: '設 $a=2k+1$（$k$ 是整數）', step: 0 },
            { text: '$a^2=(2k+1)^2$', step: 1 },
            { text: '$=4k^2+4k+1$', step: 2 },
            { text: '$=2(2k^2+2k)+1$', step: 3 },
            { text: '$2k^2+2k$ 是整數', step: 4 },
            { text: '故 $a^2$ 是奇數', step: 4 },
          ],
          captions: ['任意奇數寫成 2k＋1', '平方', '藍色 4k²、橘色 4k、紅色 1', '藍、橘都是偶數：提出 2', '2×整數＋1 是奇數'],
        }),
        activity: num(
          'd-ex6-q',
          '例 6：$a^2=2(2k^2+2k)+1$。把 $k$ 換成數字檢查',
          [
            ['$k=3$ 時 $a=7$，$a^2=49=2\\times\\square+1$，□＝？', '24', '2*3**2+2*3'],
            ['$k=-2$ 時 $a=-3$，$a^2=9=2\\times\\square+1$，□＝？', '4', '2*(-2)**2+2*(-2)'],
          ],
          '(1) 2×3²＋2×3＝24，2×24＋1＝49。(2) 2×(－2)²＋2×(－2)＝4，2×4＋1＝9。代入只是檢查，證明要靠 2(2k²＋2k)＋1 這個形式對每個整數 k 都成立。',
        ),
        notes: `課本 p.143 例 6。強調「2k²＋2k 是整數」這一句不能省：它說明 2(2k²＋2k) 是偶數。${WORKED}`,
      },
      {
        id: 'd-ex6-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 例 6 隨堂',
        title: '證明：偶數的平方是偶數',
        body: '左圖示範同結構的另一題：偶數的立方。課本的題目在畫布上寫完整證明，或寫在紙上拍照。',
        source: srcDemo(143),
        figures: [fig('ex6-practice', '課本 p.143 例 6 隨堂練習'), fig('square-rule', '課本 p.143 由例 6 及隨堂練習可得')],
        interactive: V.stepsViz(
          ['示範：$a$ 是偶數，證明 $a^3$ 是偶數', '設 $a=2k$（$k$ 是整數）', '$a^3=(2k)^3=8k^3$', '$=2(4k^3)$', '$4k^3$ 是整數，故 $a^3$ 是偶數'],
          ['另一題（自編）', '任意偶數寫成 2k', '展開', '提出 2', '2×整數是偶數'],
          { size: 20 },
        ),
        activity: canvas(
          'd-ex6-practice-q',
          '課本 p.143 隨堂：已知 a 是任意一個偶數，可以設 a＝2k（k 是整數）。接著證明 a² 也是偶數。',
          rubric(
            [
              crit('calc', '計算', [[0, '沒有計算或算錯'], [1, '計算正確，但沒有化成能判斷的形式'], [2, '計算正確，並化成能判斷的形式']]),
              crit('end', '結論', [[0, '沒有結論，或只抄題目要證的結論'], [1, '由算出的式子推出結論，但依據不完整'], [2, '寫出結論，依據完整']]),
            ],
            '∵ a 是偶數，可以假設 a＝2k（其中 k 是整數），∴ a²＝(2k)²＝4k²＝2(2k²)，其中 2k² 是整數，所以 2(2k²) 是偶數，故 a² 是偶數。',
            '【計算】0 分：「a²＝2k²」（算錯）／「2²＝4、4²＝16」（只舉例）。1 分：「a²＝4k²」。2 分：「a²＝4k²＝2(2k²)」／「a²＝2×2k²」。【結論】0 分：「a²＝2(2k²)」（沒有寫結論）／「所以 a² 是偶數」（只抄題目要證的結論）。1 分：「2(2k²) 是 2 的倍數，所以 a² 是偶數」（沒說 2k² 是整數）。2 分：「2k² 是整數，所以 2(2k²) 是偶數，a² 是偶數」。只用數字舉例的作答，兩個向度都是 0 分。假設 a＝2k 已在題目給出，不另外給分。',
          ),
        ),
        notes: `課本 p.143 隨堂教用答案：a＝2k，a²＝(2k)²＝4k²＝2(2k²)，其中 2k² 是整數，所以 a² 是偶數。由例 6 與隨堂：奇數的平方一定是奇數，偶數的平方一定是偶數。${SOLO}`,
      },
      {
        id: 'd-mix',
        phase: '交錯練習',
        eyebrow: '08 / 奇偶的運算',
        title: '這些式子是奇數還是偶數？',
        body: '先在腦中把每個式子寫成 2×整數或 2×整數＋1，再作答。',
        source: '對應課本 3-1 p.145 重點整理 2（IRS 選項為自編）',
        interactive: V.stepsViz(
          ['先用代數式自己算算看', '$(2m+1)(2n+1)=2(2mn+m+n)+1$', '$2m(2n+1)=2(2mn+m)$', '$4m+2n+3=2(2m+n+1)+1$', '$4mn+2=2(2mn+1)$', '$6m+3=2(3m+1)+1$'],
          ['先自己用代數式算算看，公布後再按「下一步」', '奇數×奇數（自我評量第 4 題）：奇數', '偶數×奇數：偶數', '2×整數＋1：奇數', '2×整數：偶數', '2×整數＋1：奇數'],
          { size: 18 },
        ),
        activity: multiple(
          'd-mix-q',
          'm、n 是整數。選出「一定是奇數」的式子（可複選）',
          ['$(2m+1)(2n+1)$', '$2m(2n+1)$', '$4m+2n+3$', '$4mn+2$', '$6m+3$'],
          [0, 2, 4],
          '(2m＋1)(2n＋1)＝2(2mn＋m＋n)＋1、4m＋2n＋3＝2(2m＋n＋1)＋1、6m＋3＝2(3m＋1)＋1，括號裡都是整數，是奇數。2m(2n＋1)＝2(2mn＋m)、4mn＋2＝2(2mn＋1) 是偶數。',
        ),
        notes: '奇×奇的完整證明是課本 p.147 自我評量第 4 題，可以當回家作業。',
      },
      {
        id: 'd-error',
        phase: '錯誤分析',
        eyebrow: '09 / 找錯誤',
        title: '小華證明「兩個奇數的和是偶數」',
        body: '結論是對的，但證明有問題。左邊是小華寫的整份證明。',
        source: '對應課本 3-1 p.142 動動腦（同學的寫法為自編）',
        interactive: (() => {
          const v = V.stepsViz(['設 $a=2k+1$、$b=2k+1$（$k$ 是整數）', '$a+b=(2k+1)+(2k+1)$', '$=4k+2=2(2k+1)$', '$2k+1$ 是整數，故 $a+b$ 是偶數'], ['小華的證明（整份都在這裡）：這份證明可以嗎？'], { size: 20 });
          for (const sh of v.shapes) { sh.step = 0; sh.focus = [0]; }
          return v;
        })(),
        activity: canvas(
          'd-error-q',
          '小華的證明哪裡有問題？① 指出問題並說明 ② 寫出正確的證明。',
          rubric(
            [
              crit('find', '找出問題', FIND_LEVELS),
              crit('fix', '正確的證明', [[0, '沒有寫'], [1, '方向對，但推理不完整'], [2, '假設與推理都完整，得到結論']]),
            ],
            '小華用同一個 k，等於假設 a＝b，只證明了「一個奇數加自己」是偶數，不是任意兩個奇數。正確：設 a＝2m＋1、b＝2n＋1（m、n 是整數），a＋b＝2m＋2n＋2＝2(m＋n＋1)，m＋n＋1 是整數，故 a＋b 是偶數。',
            '【找出問題】0 分：「證明有問題」（題目已說，只重述）／「最後一行結論錯了」（結論是對的）。1 分：「第一行設 a＝2k＋1、b＝2k＋1 有問題」。2 分：「第一行用同一個 k，等於 a＝b，只證到一個奇數加自己」。【正確的證明】0 分：「3＋5＝8 是偶數」（只舉例）。1 分：「設 a＝2m＋1、b＝2n＋1，a＋b＝2m＋2n＋2」（沒有推到結論）。2 分：「設 a＝2m＋1、b＝2n＋1（m、n 是整數），a＋b＝2(m＋n＋1)，m＋n＋1 是整數，所以是偶數」。',
          ),
        ),
        notes: `連結動動腦：兩個「任意」的數要用不同的字母。${ERR}`,
      },
      {
        id: 'd-exit',
        phase: '出場券',
        eyebrow: '10 / 出場券',
        title: '舉例和證明有什麼不同？',
        body: '用今天的例子說明。',
        source: '對應課本 3-1 p.140–143（自編出場券）',
        activity: short(
          'd-exit-q',
          '「舉例」和「證明」有什麼不同？用「三個奇數的和是奇數」說明：先自己舉一組三個奇數並算出和，再說明舉例和證明的不同，最後寫出證明的第一步要怎麼假設。',
          rubric(
            [
              crit('diff', '舉例和證明', [[0, '沒有算出一組正確的例子'], [1, '例子正確，但沒有說明舉例的限制'], [2, '例子正確，並說明舉例只檢查有限組、證明要對任意的數']]),
              crit('set', '第一步的假設', [[0, '沒有寫或寫錯'], [1, '假設的方向對，但說明不完整'], [2, '假設正確，並說明字母代表什麼數']]),
            ],
            '舉例只檢查了幾組數（例如 1＋3＋5、7＋9＋11），奇數有無限多個；證明用代數式表示「任意」的三個奇數，推得每一組都成立。第一步：設 a＝2m＋1、b＝2n＋1、c＝2p＋1（其中 m、n、p 是整數，三個數用不同的字母）。後面的推導留給作業。',
            '【舉例和證明】0 分：「舉例是舉例，證明是證明」（只重述題目的詞）／「舉例只有幾個，證明要全部都對」（沒有自己的例子）。1 分：「7＋9＋11＝27 是奇數」。2 分：「7＋9＋11＝27 只是一組；奇數有無限多個，證明要用代數式表示任意三個奇數」。【第一步的假設】0 分：「設 a＝1、b＝3、c＝5」／「設 a＝2k＋1、b＝2k＋1、c＝2k＋1」（同一個字母）。1 分：「設 a＝2m＋1、b＝2n＋1、c＝2p＋1」（沒說字母是整數）。2 分：「設 a＝2m＋1、b＝2n＋1、c＝2p＋1，m、n、p 是整數」。',
          ),
        ),
      },
      reflect('d-reflect', '我能用代數式表示偶數和奇數，寫出代數證明', '自編自評：對應課本 3-1 p.140–143 重點'),
    ],
  );
})();

/* ═════════════════════ 第 5 堂：代數證明（倍數與大小） ═════════════════════ */
const lessonE = (() => {
  const tri = { C: pt(1, 2), B: pt(8.2, 2), A: pt(1, 7.4) }; // 直角在 C：兩股 a（直的）、b（橫的），斜邊 c
  const sqA = (aLen, bLen, x0, y0, s) => {
    const a = aLen * s, b = bLen * s;
    return {
      big: [pt(x0, y0), pt(x0 + a, y0), pt(x0 + a, y0 + a), pt(x0, y0 + a)],
      small: [pt(x0, y0), pt(x0 + b, y0), pt(x0 + b, y0 + b), pt(x0, y0 + b)],
      a, b,
    };
  };
  const m8 = sqA(5, 3, 0.8, 1.2, 1.6);
  return lesson(
    'g9-3-1e',
    5,
    '代數證明：倍數與大小',
    '用平方差公式證明倍數（例 7 與隨堂）與平方的大小（例 8 與隨堂）；最後完成自我檢核與課本挑錯題。面積模型和算式同步呈現。',
    ['能用平方差公式證明一個式子是某數的倍數', '能用平方差公式證明兩數平方的大小關係，並能用反例檢驗一個說法', '能判斷別人的證明是否正確，並說明理由'],
    [
      {
        id: 'e-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起平方差公式',
        title: '平方差公式',
        body: '大正方形挖掉小正方形，剩下的可以拼成長方形。先做三題。',
        source: '對應課本 3-1 p.144 學習時光機（IRS 數字為自編）',
        interactive: V.diffSquareCut({ a: 5, b: 2 }),
        activity: num(
          'e-retrieve-q',
          '用平方差公式直接寫出答案',
          [
            ['$53^2-47^2$＝？', '600', '53**2-47**2'],
            ['$(k+2)^2-k^2$，當 $k=5$ 時＝？', '24', '(5+2)**2-5**2'],
            ['$x^2-9=(x+3)(x-\\square)$，□＝？', '3', '3'],
          ],
          '(1) (53＋47)(53－47)＝100×6＝600。(2) (7＋5)(7－5)＝12×2＝24。(3) x²－3²＝(x＋3)(x－3)。',
        ),
        notes: '第 2 題鋪陳今天的隨堂：(k＋2)²－k²。',
      },
      {
        id: 'e-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '若 a＞b，則 a² 一定大於 b² 嗎？',
        body: '課本 p.145 自我檢核第 3 題。先猜，今天會用代數證明找到答案。',
        source: '對應課本 3-1 p.145 自我檢核 3（選項為自編）',
        activity: single('e-predict-q', '「若 a＞b，則 a²＞b²」這個說法…', ['一定對', '不一定對', '一定錯', '只有 a、b 是整數時才對'], 1, '不一定對。a＝－1、b＝－2 時 a＞b，但 a²＝1＜b²＝4（教用版的反例）。要加上條件才一定成立：例如「a、b 為正數」（例 8）；更精確地說，a＞b 時只要 a＋b＞0 就成立。加條件等於改寫原來的說法。'),
        notes: '先公布統計、不公布答案，到例 8 再回頭看。',
      },
      {
        id: 'e-ex7',
        phase: '工作範例',
        eyebrow: '03 / 例 7',
        title: '直角三角形：a² 是 (b＋c) 的倍數',
        body: '三邊 a、b、c 都是正整數，c 是斜邊。先想：畢氏定理和平方差公式怎麼接起來？再按「下一步」。',
        source: '對應課本 3-1 p.144 例 7（IRS 的三邊為自編）',
        figures: [fig('ex7', '課本 p.144 例 7')],
        interactive: proof({
          figure: [
            poly([tri.A, tri.C, tri.B], fYELLOW),
            ...right(tri.C, tri.A, tri.B),
            G.lab(0.55, 4.7, '$a$', { size: 17, color: RED }),
            G.lab(4.6, 1.45, '$b$', { size: 17, color: BLUE }),
            G.lab(5.0, 5.3, '$c$', { size: 17, color: VIOLET }),
          ],
          rows: [
            { t: '$a^2+b^2=c^2$（畢氏定理）', s: 0, hl: [hi(tri.A, tri.C, RED), hi(tri.C, tri.B, BLUE), hi(tri.A, tri.B, VIOLET)] },
            { t: '$a^2=c^2-b^2$', s: 1 },
            { t: '$=(c+b)(c-b)$', s: 2 },
            { t: '$c+b$、$c-b$ 都是正整數', s: 3, hl: [hi(tri.A, tri.B, VIOLET), hi(tri.C, tri.B, BLUE)] },
            { t: '故 $a^2$ 是 $(b+c)$ 的倍數', s: 4 },
          ],
          captions: ['直角三角形三邊的關係', '移項', '平方差公式', '斜邊最長，c＞b，c－b 是正整數', 'a²＝(b＋c)×正整數'],
          top: 9.6,
          gap: 1.6,
          size: 17,
        }),
        activity: num(
          'e-ex7-q',
          '用例 7 的結果，把數字代進去檢查',
          [
            ['$a=8$、$b=15$、$c=17$：$a^2$ 是 $(b+c)$ 的幾倍？', '2', '8**2/(15+17)'],
            ['$a=5$、$b=12$、$c=13$：$c-b$＝？', '1', '13-12'],
          ],
          '(1) 64＝(17＋15)(17－15)＝32×2，是 32 的 2 倍。(2) 25＝(13＋12)(13－12)＝25×1，c－b＝1。',
        ),
        notes: `課本 p.144 例 7：證明裡「c＋b、c－b 皆是正整數」不能省，倍數要乘整數。${WORKED}`,
      },
      {
        id: 'e-ex7-practice',
        phase: '隨堂練習',
        eyebrow: '04 / 例 7 隨堂',
        title: '證明 (k＋2)²－k² 是 4 的倍數',
        body: '左圖示範同結構的另一題：(k＋3)²－k² 是 3 的倍數。課本的題目先在課本上寫完，再選答案。',
        source: srcChoice(144),
        figures: [fig('ex7-practice', '課本 p.144 例 7 隨堂練習')],
        interactive: V.stepsViz(
          ['示範：$(k+3)^2-k^2$', '$=(k+3+k)(k+3-k)$', '$=(2k+3)\\times3$', '$=3(2k+3)$', '$2k+3$ 是正整數，故是 3 的倍數'],
          ['另一題（自編），k 是正整數', '平方差公式', '化簡兩個括號', '寫成 3×（ ）', '括號裡是正整數'],
          { size: 21 },
        ),
        activity: single(
          'e-ex7-practice-q',
          '課本隨堂：$(k+2)^2-k^2=(2k+2)\\times2=4(k+1)$。要說明它是 4 的倍數，最後還要寫哪一句？',
          ['$k+1$ 是正整數', '$k$ 是奇數', '$4$ 是偶數', '$k+2$ 比 $k$ 大'],
          0,
          '倍數要寫成 4×整數，所以要說明 k＋1 是（正）整數。教用答案：(k＋2)²－k²＝(k＋2＋k)(k＋2－k)＝(2k＋2)×2＝4(k＋1)，其中 k＋1 是正整數，所以是 4 的倍數。',
        ),
        notes: `課本 p.144 隨堂教用答案見選項解析。${SOLO}`,
      },
      {
        id: 'e-ex8',
        phase: '工作範例',
        eyebrow: '05 / 例 8',
        title: '兩正數平方的大小關係',
        body: '想證 a²＞b²，就看 a²－b² 是不是大於 0。左圖：邊長 a 的正方形挖掉邊長 b 的正方形。',
        source: '對應課本 3-1 p.144 例 8（面積圖為自編）',
        figures: [fig('ex8', '課本 p.144 例 8')],
        interactive: proof({
          figure: [
            poly(m8.big, fBLUE),
            poly(m8.small, 'rgba(255,255,255,.9)'),
            G.lab(0.8 + m8.a / 2, 1.2 + m8.a + 0.5, '$a$', { size: 16 }),
            G.lab(0.8 + m8.b / 2, 0.65, '$b$', { size: 16 }),
          ],
          rows: [
            { t: '$a^2-b^2=(a+b)(a-b)$', s: 0, hl: [shade([pt(0.8, 1.2 + m8.b), pt(0.8 + m8.a, 1.2 + m8.b), pt(0.8 + m8.a, 1.2 + m8.a), pt(0.8, 1.2 + m8.a)], fORANGE), shade([pt(0.8 + m8.b, 1.2), pt(0.8 + m8.a, 1.2), pt(0.8 + m8.a, 1.2 + m8.b), pt(0.8 + m8.b, 1.2 + m8.b)], fORANGE)] },
            { t: '$\\because a>b>0$', s: 1 },
            { t: '$\\therefore a+b>0$，$a-b>0$', s: 2 },
            { t: '$(a+b)(a-b)>0$', s: 3 },
            { t: '即 $a^2-b^2>0$，故 $a^2>b^2$', s: 4 },
          ],
          captions: ['剩下的 L 形面積就是 a²－b²', '已知 a、b 是正數，a＞b', '兩個括號都是正的', '正×正＝正', '差是正的，前面比較大'],
          top: 9.6,
          gap: 1.6,
          size: 17,
        }),
        activity: single(
          'e-ex8-q',
          '例 8：為什麼 $(a+b)(a-b)>0$？',
          ['$a+b>0$ 且 $a-b>0$，正數乘正數是正數', '因為 $a^2>b^2$', '因為 $a$、$b$ 都是整數', '因為 $a^2-b^2$ 是平方差'],
          0,
          'a、b 是正數所以 a＋b＞0；a＞b 所以 a－b＞0；兩個正數相乘是正數。「因為 a²＞b²」是要證明的結論，不能拿來用。',
        ),
        notes: `課本 p.144 例 8 的 Hint：想證 a²＞b²，可利用 a²－b² 是否大於 0；也可以用 a＋b＜0、a－b＜0 判斷（兩負數相乘為正）。回到預測頁：a＝－1、b＝－2 時 a＋b＜0、a－b＞0，乘積是負的。${WORKED}`,
      },
      {
        id: 'e-ex8-practice',
        phase: '隨堂練習',
        eyebrow: '06 / 例 8 隨堂',
        title: '反過來：由 a²＞b² 推回 a、b 的關係',
        body: '左圖示範同結構的另一題。課本 p.144 的隨堂先在課本上寫完，再選答案。',
        source: srcChoice(144),
        interactive: V.stepsViz(
          ['示範：$a$、$b$ 是正數，$a^2<b^2$', '$a^2-b^2=(a+b)(a-b)<0$', '$a+b>0$', '所以 $a-b<0$', '故 $a<b$'],
          ['另一題（自編）', '平方差公式，差是負的', '兩個正數相加是正數', '正數×（ ）＝負數，另一個因數是負的', '得到兩數的大小'],
          { size: 20 },
        ),
        activity: single(
          'e-ex8-practice-q',
          '課本隨堂：a、b 為正數，$a^2>b^2$，所以 $(a+b)(a-b)>0$。下一步要怎麼推，才能知道 $a-b$ 的正負？',
          ['$a+b$ 是正數，乘積是正數，所以另一個因數 $a-b$ 也是正數', '因為 $a>b$，所以 $a-b>0$', '因為 $a^2>b^2$，所以 $a-b<0$', '$a-b$ 的正負無法判斷'],
          0,
          'a、b 為正數，a＋b 是正數；兩數相乘是正數，另一個 a－b 也一定是正數，所以 a＞b。教用答案：a²－b²＝(a＋b)(a－b)，∵a²＞b²，∴(a＋b)(a－b)＞0，又 a＋b＞0，得 a－b＞0，故 a＞b。',
        ),
        notes: SOLO,
      },
      {
        id: 'e-check',
        phase: '交錯練習',
        eyebrow: '07 / 自我檢核',
        title: '課本的自我檢核：哪些說法正確？',
        body: '三個說法各對應一個重點。先在腦中判斷，再把正確的勾起來。',
        source: '對應課本 3-1 p.145 自我檢核 1、2（第 3 題原題在預測頁已討論；截圖只留第 1、2 題，另加一題延伸題）',
        figures: [fig('selfcheck', '課本 p.145 自我檢核第 1、2 題')],
        activity: multiple(
          'e-check-q',
          '選出所有正確的說法',
          ['第 1 題：AB 與 CD 互相平分於 E，已知條件為 AE＝BE、CE＝DE', '第 2 題：k 為正整數，4(k－1) 的值必為奇數', '延伸題：若 a＜b＜0，則 a² 必大於 b²'],
          [0, 2],
          '第 1 題正確：互相平分就是 AE＝BE、CE＝DE。第 2 題錯：4(k－1)＝2×2(k－1) 是偶數。延伸題正確：a＋b＜0、a－b＜0，(a＋b)(a－b)＞0，所以 a²＞b²。',
        ),
        notes: '課本 p.145 自我檢核教用答案：1 是、2 否（4(k－1) 為偶數）、3 否（a＝－1、b＝－2）。第 3 題原題在預測頁已討論並公布，這裡改問 a＜b＜0 的情形（正確）。',
      },
      {
        id: 'e-error',
        phase: '錯誤分析',
        eyebrow: '08 / 挑錯題',
        title: '小翊和小妍，誰說得對？',
        body: '對角線交於 O，OA：OC＝OB：OD＝2：3。判斷兩人的說法並寫出理由。',
        source: '對應課本 3-1 p.147 挑錯題（判斷兩人說法同課本）',
        figures: [fig('find-error', '課本 p.147 挑錯題')],
        interactive: (() => {
          const O = pt(4.6, 5.6);
          // OA＝2、OC＝3，OB＝2.8、OD＝4.2（OA≠OB，否則 △AOD 和 △BOC 剛好全等）
          const A = polar(O, 2 * 1.2, 150), Cc = polar(O, 3 * 1.2, 330), B = polar(O, 2.8 * 1.2, 205), D = polar(O, 4.2 * 1.2, 25);
          return proof({
            figure: [
              poly([A, B, Cc, D], 'rgba(255,255,255,0)'),
              shade([A, O, D], fORANGE),
              shade([B, O, Cc], fORANGE),
              shade([A, O, B], fBLUE),
              shade([Cc, O, D], fBLUE),
              line(A, Cc),
              line(B, D),
              ...names({ A: [A, -0.35, 0.3], B: [B, -0.4, -0.2], C: [Cc, 0.35, -0.3], D: [D, 0.35, 0.3], O: [O, 0, 0.55] }),
            ],
            rows: [
              { t: '小翊：∠AOD＝∠BOC', s: 0, hl: [shade([A, O, D], 'rgba(229,72,77,.3)'), shade([B, O, Cc], 'rgba(229,72,77,.3)')] },
              { t: '$\\overline{OA}:\\overline{OC}=\\overline{OB}:\\overline{OD}=2:3$', s: 0 },
              { t: '∴ △AOD∼△BOC（SAS）', s: 0 },
              { t: '小妍：∠AOB＝∠COD', s: 0, hl: [shade([A, O, B], 'rgba(47,128,237,.35)'), shade([Cc, O, D], 'rgba(47,128,237,.35)')] },
              { t: '∴ △AOB∼△COD（SAS）', s: 0 },
            ],
            captions: ['兩人的說法（整份都在這裡）：誰說得對？'],
            top: 9.4,
            gap: 1.7,
            size: 16,
          });
        })(),
        activity: canvas(
          'e-error-q',
          '四邊形 ABCD 的對角線交於 O，OA：OC＝OB：OD＝2：3。小翊說「∠AOD＝∠BOC、OA：OC＝2：3、OB：OD＝2：3，所以 △AOD∼△BOC（SAS）」；小妍說「∠AOB＝∠COD、OA：OC＝2：3、OB：OD＝2：3，所以 △AOB∼△COD（SAS）」。判斷兩人的論證是否正確，並說明理由（寫出兩邊夾角對應的比）。',
          rubric(
            [
              crit('yi', '小翊', [[0, '沒有判斷、判斷錯誤、只寫判斷，或理由不能支持判斷'], [1, '判斷正確，理由方向對但不完整'], [2, '判斷正確，並用對應的邊和角說明理由']]),
              crit('yan', '小妍', [[0, '沒有判斷、判斷錯誤、只寫判斷，或理由不能支持判斷'], [1, '判斷正確，理由方向對但不完整'], [2, '判斷正確，並用對應的邊和角說明理由']]),
            ],
            '小翊的論證錯誤：依他寫的 △AOD∼△BOC，A↔B、O↔O、D↔C，夾 ∠AOD、∠BOC 的對應邊要比 OA：OB 和 OD：OC。題目只給 OA：OC＝OB：OD＝2：3（也就是 OD：OB＝3：2），推不出 OA：OB＝OD：OC，所以不能用 SAS 相似性質說兩者一定相似（例如取 OA＝2、OC＝3、OB＝4、OD＝6，符合 OA：OC＝OB：OD＝2：3，但 OA：OB＝1：2、OD：OC＝2：1，不相等）。小妍正確：∠AOB＝∠COD（對頂角），OA：OC＝OB：OD＝2：3，夾角的兩邊對應成比例，△AOB∼△COD（SAS 相似性質）。',
            '教用版 p.147：小翊錯誤、小妍正確。【小翊】0 分：「錯誤」（只有判斷）／「正確，兩組都是 2：3」（判斷錯）／「錯誤，OA：OC＝2：3、OD：OB＝3：2，不成比例」（比錯了對應邊，理由不能支持判斷）／「錯誤，OA＝OB＝2、OC＝OD＝3 時會全等」（特例，理由不能支持判斷）。1 分：「錯誤，寫成 △AOD∼△BOC 時 A 對 B、D 對 C，邊要照這個順序比」（方向對，沒有說出要比哪兩個比、為什麼不一定相等）。2 分：「錯誤，依 △AOD∼△BOC 要比 OA：OB 和 OD：OC，題目沒有保證相等」／「錯誤，取 OA＝2、OC＝3、OB＝4、OD＝6 符合題設，但 OA：OB＝1：2、OD：OC＝2：1，不相等」。【小妍】0 分：「正確」（只有判斷）。1 分：「正確，∠AOB＝∠COD 是對頂角」（只說了夾角，沒說兩邊成比例）。2 分：「正確，∠AOB＝∠COD（對頂角），夾角兩邊 OA：OC＝OB：OD＝2：3，SAS 相似」。',
          ),
        ),
        notes: `課本 p.147 挑錯題（每題 5 分）。${ERR}`,
      },
      {
        id: 'e-exit',
        phase: '出場券',
        eyebrow: '09 / 3-1 重點回顧',
        title: '幾何證明、代數證明，各要寫出什麼依據？',
        body: '用自己的話回答，例子自己舉。',
        source: '對應課本 3-1 p.145 重點整理（自編出場券）',
        activity: short(
          'e-exit-q',
          '幾何證明和代數證明，各要寫出什麼依據？各自己舉一個課本例題、隨堂沒有出現過的小例子（寫出一行推理和它的依據）。',
          rubric(
            [
              crit('geo', '幾何證明', [[0, '沒有舉出自己的例子，只說明依據或只抄課本例題也算'], [1, '舉出自己的例子，但沒有寫依據'], [2, '舉出自己的例子，並寫出依據']]),
              crit('alg', '代數證明', [[0, '沒有舉出自己的例子，只說明依據或只抄課本例題也算'], [1, '舉出自己的例子，但沒有寫依據'], [2, '舉出自己的例子，並寫出依據']]),
            ],
            '幾何證明：每一行寫出依據的已知條件或幾何性質（全等、相似性質、平行線截角、平行四邊形判別…），例如兩直線相交，∠1＝∠3（對頂角相等）。代數證明：用代數式表示任意的數（偶數 2k、奇數 2k＋1），用乘法公式、分配律化成需要的形式並說明括號裡是整數，例如 2m＋2n＝2(m＋n)，m＋n 是整數，所以兩個偶數的和是偶數。例子要自己舉，課本例題、隨堂的例子不算。',
            '【幾何證明】0 分：「要寫理由」（只重述題目）。0 分：「例 1 用 AAS 證 BD＝CE」（照抄課本例題，也沒有說明依據）。0 分：「每一行要寫已知或已確認的性質」（只說明依據，沒有自己的例子）。1 分：「兩直線相交，∠1＝∠3」（只有自己的例子，沒寫依據）。2 分：「每一行寫已知或已確認的性質，例如兩直線相交，∠1＝∠3（對頂角相等）」。【代數證明】0 分：「要寫算式」。0 分：「例 6 奇數的平方是奇數」（照抄課本例題，也沒有說明依據）。0 分：「用代數式表示任意的數，並說明括號裡是整數」（只說明依據，沒有自己的例子）。1 分：「8＋12＝20，這一組的和是偶數」（只有自己的例子，沒寫依據）。2 分：「用代數式表示任意的數，並說明括號裡是整數，例如 2m＋2n＝2(m＋n)，m＋n 是整數，所以兩個偶數的和是偶數」。',
          ),
        ),
      },
      reflect('e-reflect', '我能用平方差公式證明倍數與大小，也能判斷別人的證明對不對', '自編自評：對應課本 3-1 p.144–147 重點'),
    ],
  );
})();

const LESSONS = [lessonA, lessonB, lessonC, lessonD, lessonE];

// 只用課本原題：隨堂的數值題本來就只有課本原題（換數字題沒有加），這裡確認題數。
textbookOnly(LESSONS, {
  'b-ex2-practice-q': 2,
  'c-ex5-practice-q': 2,
});

// 手機上圖會縮小、字級不變：逐步算式的分數用 \tfrac（較矮），上下兩行才不會疊在一起。
for (const l of LESSONS)
  for (const s of l.slides) for (const sh of s.interactive?.shapes ?? []) if (sh.type === 'text' && sh.step !== undefined) sh.text = sh.text.replaceAll(S`\dfrac`, S`\tfrac`);

// 預測頁：作答時學生已收到整堂資料（後頁的標題、截圖、操作初值都可能回答預測題），所以不設正解、只看分布；
// 解說移到備註，下一頁操作或講解後由老師說明（第 2 次複審，照 4-2 的做法）
for (const l of LESSONS)
  for (const s of l.slides) {
    if (s.phase !== '預測' || !s.activity) continue;
    const a = s.activity;
    s.notes = `${s.notes || ''}\n解說（不放在學生端，下一頁操作或講解後由老師說明）：${a.explanation}`.trim();
    a.explanation = '先看全班的選擇分布，答案留到接下來的操作或講解再揭曉。';
    delete a.correct;
  }

// 同一堂的 IRS 題目 ID 不可重複
for (const l of LESSONS) {
  const ids = l.slides.map((s) => s.activity?.id).filter(Boolean);
  if (new Set(ids).size !== ids.length) throw new Error(`${l.id} 的 IRS 題目 ID 重複`);
  const sids = l.slides.map((s) => s.id);
  if (new Set(sids).size !== sids.length) throw new Error(`${l.id} 的頁面 ID 重複`);
}

for (const l of LESSONS) {
  const file = join(root, 'content/lessons', `${l.id}.json`);
  await writeFile(file, JSON.stringify(l, null, 2) + '\n');
  console.log(`寫入 ${file}（${l.slides.length} 頁）`);
}
await writeFile(join(root, 'scripts/lessons-src/g9-3-1-checks.json'), JSON.stringify(checks, null, 1) + '\n');
console.log(`待核算 ${checks.length} 筆 → python -X utf8 scripts/lessons-src/g9-3-1-check.py`);
