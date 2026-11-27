// 九上 3-2 三角形的外心、內心與重心：由 agent 依課本與教用版紅字答案製作的 6 堂課。
// 來源清單：content/sources/g9-3-2-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-3-2.mjs → content/lessons/g9-3-2a～f.json，再執行 npm run lessons 驗證。
// 分堂（九上沒有備課用書，依內容自訂）：外心 2 堂（a 意義與銳角、b 鈍角／直角／等腰）、內心 2 堂（c 意義與角度、d 面積與半徑）、
// 重心 2 堂（e 意義與 2：1、f 面積等分與應用＋重點整理）。
// 例題、隨堂、錯誤分析：左圖右式逐行呈現，這一行用到的邊、角同一步亮起來（viz-g9-3-1.mjs 的 proof）；圖照題目的數字畫。
// 具體操作：拖曳頂點 A（viz-g9-3-2.mjs），看三中垂線／角平分線／中線交於一點、外心的位置、內切圓、重心 2：1、六等分。
// 隨堂的示範用另一組數字（自編）；錯誤分析只給同學的寫法，結果留「？」。數值答案的核算在 g9-3-2-check.py。
import { readFileSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as P from './viz-g9-3-1.mjs';
import * as X from './viz-g9-3-2.mjs';
import { circ } from './viz-g9-2-1.mjs';
import { textbookOnly } from './textbook-only.mjs';

const { G } = V;
const { pt, lerp, foot, meet, poly, shade, line, hi, tick, right, ang, names, dot, proof, VIEW } = P;
const { RED, BLUE, ORANGE, TEAL, VIOLET, INK, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK } = P;
const { OL, AN, TR } = P;
const S = String.raw;
const ARC = (s) => S`$\overset{\frown}{${s}}$`;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g9-3-2/${file}.png`, alt });
const src = (p) => `對應課本 3-2 p.${p}（題目同課本）`;
const srcDemo = (p) => `對應課本 3-2 p.${p}（IRS 是課本原題；左圖的示範數字為自編）`;
const srcSelf = (p, what = '數字為自編') => `對應課本 3-2 p.${p}（${what}）`;

/* ───────────── 數值題：每一小題帶驗算式（SymPy），寫進 checks 檔由 g9-3-2-check.py 核算 ───────────── */
const checks = [];
const num = (id, prompt, items, explanation, extra = {}) => {
  items.forEach(([p, a, chk], i) => {
    if (!chk) throw new Error(`${id} 第 ${i + 1} 小題沒有驗算式`);
    checks.push({ id: `${id}#${i + 1}`, prompt: p, answer: a, check: chk });
  });
  return { id, type: 'numeric', prompt, items: items.map(([p, a]) => ({ prompt: p, answer: a })), explanation, ...extra };
};
const single = (id, prompt, options, correct, explanation) => ({ id, type: 'single', prompt, options, correct: [correct], explanation });
// 預測頁：後面各頁一定會回答這一題（學生端同時收到整堂各頁），所以不設正解、只看全班的分布
const poll = (id, prompt, options, explanation) => ({ id, type: 'single', prompt, options, explanation });
const multiple = (id, prompt, options, correct, explanation) => ({ id, type: 'multiple', prompt, options, correct, explanation });
const rubric = (criteria, reference, graderNotes) => ({ criteria, reference, ...(graderNotes ? { graderNotes } : {}) });
// 規準等級會送到學生端（成功標準），只寫能力描述；本題的算式與答案放 reference、graderNotes。
const crit = (id, label, levels) => {
  for (const [, d] of levels) if (/[0-9xy²√＝=÷＋+−()（）△∠°]/.test(d)) throw new Error(`${id} 的等級描述不可含算式或答案：${d}`);
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
const canvas = (id, prompt, r) => ({ id, type: 'canvas', prompt, canvas: 'grid', allowPhoto: true, aiAllowed: true, rubric: r });
const short = (id, prompt, r) => ({ id, type: 'short', prompt, aiAllowed: true, rubric: r });
const manip = (id, prompt, check, record, explanation) => ({ id, type: 'manipulate', prompt, check, record, explanation });
const reflect = (id, prompt, source) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  visual: 'cards',
  notes: '3 分以下的學生，下節課開頭用提取練習再做一次；可以請 4、5 分的同學上台說明「為什麼」。',
  activity: { id: `${id}-q`, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
const lesson = (id, n, sub, description, objectives, slides) => ({
  schemaVersion: 1,
  id,
  title: `3-2 三角形的外心、內心與重心（${n}）${sub}`,
  description,
  subject: '數學・九年級 3-2',
  duration: 45,
  objectives,
  slides,
});
const WORKED = '鷹架安排：工作範例先讓學生看圖、自己試算並作答，再按「下一步」一行一行對答案；每一行都問「這一行用到哪一個性質？」。';
const SOLO = '鷹架安排：隨堂先請學生在課本上獨立寫完，再開放 IRS；左圖是另一組數字的示範，寫完再看。';
const ERR = '收件後按「AI 批改」，覆核後發回。挑一兩份典型的寫法投影出來，請全班說出「哪一行、為什麼、怎麼改」。';

/* ═════════════════════ 圖的零件 ═════════════════════ */
const rad = (d) => (d * Math.PI) / 180;
const onC = (O, R, deg) => pt(O[0] + R * Math.cos(rad(deg)), O[1] + R * Math.sin(rad(deg)));
const arcL = (O, R, a0, a1, color = RED, o = {}) => {
  const n = Math.max(6, Math.round(Math.abs(a1 - a0) / 15));
  const ps = Array.from({ length: n + 1 }, (_, i) => onC(O, R, a0 + ((a1 - a0) * i) / n));
  return ps.slice(1).map((q, i) => G.seg(ps[i], q, { color, width: o.width ?? 4.5, ...(o.step !== undefined ? { step: o.step } : {}), ...(o.focus ? { focus: o.focus } : {}) }));
};
const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
/** 三角形的外心（數字座標）。 */
const circumcenter = (A, B, C) => {
  const d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]));
  const s = (p) => p[0] * p[0] + p[1] * p[1];
  return pt((s(A) * (B[1] - C[1]) + s(B) * (C[1] - A[1]) + s(C) * (A[1] - B[1])) / d, (s(A) * (C[0] - B[0]) + s(B) * (A[0] - C[0]) + s(C) * (B[0] - A[0])) / d);
};
/** 三角形的內心與內切圓半徑。 */
const incenter = (A, B, C) => {
  const a = dist(B, C), b = dist(C, A), c = dist(A, B);
  const I = pt((a * A[0] + b * B[0] + c * C[0]) / (a + b + c), (a * A[1] + b * B[1] + c * C[1]) / (a + b + c));
  const area = Math.abs((B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])) / 2;
  return { I, r: (2 * area) / (a + b + c) };
};
const centroid = (A, B, C) => pt((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3);
const mid = (a, b) => lerp(a, b, 0.5);
/** B 在左、C 在右（BC 水平），給 ∠B、∠C 求 A。 */
const triBC = (B, len, angB, angC) => {
  const C = pt(B[0] + len, B[1]);
  const A = meet(B, onC(B, 1, angB), C, onC(C, 1, 180 - angC));
  return { A, B, C };
};
/** 三角形底圖：填色＋點名（off：每個點名的偏移）。 */
const triBase = (T, fill, off = {}) => [
  poly([T.A, T.B, T.C], fill),
  ...names({ A: [T.A, ...(off.A ?? [0, 0.45])], B: [T.B, ...(off.B ?? [-0.42, -0.3])], C: [T.C, ...(off.C ?? [0.42, -0.3])] }),
];
const ptName = (p, n, dx, dy, color = INK) => P.lab(p, n, dx, dy, { color });

/* ═════════════════════ 第 1 堂：外心的意義與性質、銳角三角形 ═════════════════════ */
const lessonA = (() => {
  // 中垂線（提取練習）
  const pA = pt(1.4, 2), pB = pt(8.6, 2), pM = pt(5, 2), pP = pt(5, 7.4);
  // 外心的說明圖（課本 p.148）
  const T0 = { A: pt(1.2, 2.4), B: pt(8.6, 1.4), C: pt(6.4, 9.4) };
  const O0 = circumcenter(T0.A, T0.B, T0.C);
  const perp = (a, b, len = 3.4) => {
    const m = mid(a, b), d = [b[1] - a[1], a[0] - b[0]], l = Math.hypot(...d);
    return [pt(m[0] + (d[0] / l) * len, m[1] + (d[1] / l) * len), pt(m[0] - (d[0] / l) * len, m[1] - (d[1] / l) * len)];
  };
  const [L1, L2] = perp(T0.A, T0.B), [M1, M2] = perp(T0.B, T0.C), [N1, N2] = perp(T0.C, T0.A);
  // 例 1：∠A＝65°（照比例：外接圓上 ∠BOC＝130°）
  const O1 = pt(4.8, 5.4), R1 = 4.2;
  const e1 = { A: onC(O1, R1, 100), B: onC(O1, R1, 205), C: onC(O1, R1, 335) };
  // 半完成：∠A＝70°
  const Os = pt(4.8, 5.2), Rs = 4.2;
  const es = { A: onC(Os, Rs, 95), B: onC(Os, Rs, 200), C: onC(Os, Rs, 340) };
  // 隨堂示範：∠AOC＝110°、∠AOB＝130°、∠BOC＝120°
  const Od = pt(4.8, 5.3), Rd = 4.2;
  const ed = { A: onC(Od, Rd, 90), B: onC(Od, Rd, 220), C: onC(Od, Rd, 340) };
  // 錯誤分析：∠A＝36°
  const Oe = pt(4.8, 5.0), Re = 4.3;
  const ee = { A: onC(Oe, Re, 110), B: onC(Oe, Re, 234), C: onC(Oe, Re, 306) };
  const circFig = (O, R, T, fill = fPINK, extra = []) => [
    circ(O[0], O[1], R, { color: '#c9cfe3', width: 1.6 }),
    ...triBase(T, fill, { A: [0, 0.5], B: [-0.45, -0.25], C: [0.45, -0.25] }),
    line(O, T.B, { color: INK, width: 1.6 }),
    line(O, T.C, { color: INK, width: 1.6 }),
    dot(O),
    ptName(O, 'O', 0, 0.5),
    ...extra,
  ];
  return lesson(
    'g9-3-2a',
    1,
    '外心的意義與性質',
    '從「營火要和三個帳篷等距」出發，找出這個點、說明為什麼它存在，認識外心與外接圓；拖曳頂點觀察外心的位置。例 1 用圓心角、圓周角求 ∠BOC。',
    ['能說明三角形外心的意義與性質（外接圓）', '能判斷不同三角形的外心位置', '能利用圓心角與圓周角的關係，求銳角三角形中與外心有關的角'],
    [
      {
        id: 'a-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起中垂線與圓周角',
        title: '中垂線的性質、圓周角與圓心角',
        body: '今天會用到兩個舊工具：中垂線上的點到線段兩端等距；同弧的圓心角是圓周角的 2 倍。',
        source: '對應課本 3-2 p.148 學習時光機（IRS 數字為自編）',
        figures: [fig('perp-review', '課本 p.148 學習時光機：中垂線的性質與判別性質')],
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            line(pA, pB, { width: 2.2 }),
            line(pt(5, 0.6), pt(5, 9.6), { color: RED, width: 2 }),
            ...right(pM, pB, pP),
            ...tick(pA, pM, 2),
            ...tick(pM, pB, 2),
            ...names({ A: [pA, -0.4, -0.3], B: [pB, 0.4, -0.3], L: [pt(5, 9.6), 0.4, 0] }),
            dot(pP),
            ptName(pP, 'P', 0.45, 0.2),
            { ...line(pP, pA, { color: BLUE, width: 3 }), step: 1 },
            { ...line(pP, pB, { color: BLUE, width: 3 }), step: 1 },
          ],
          lines: [S`L 是 ${OL('AB')} 的中垂線`, S`P 在 L 上 ⇒ ${OL('PA')}＝${OL('PB')}`, S`${OL('PA')}＝${OL('PB')} ⇒ P 在 L 上`],
          captions: ['中垂線：垂直而且平分 AB', '中垂線性質：中垂線上的點到 A、B 等距', '判別性質：到 A、B 等距的點一定在中垂線上'],
          top: 8.6,
          x: 14.6,
          gap: 1.9,
          size: 16,
        }),
        activity: num(
          'a-retrieve-q',
          '先想起兩個舊工具',
          [
            ['P 在 AB 的中垂線上，PA＝7，PB＝？', '7', '7'],
            ['圓 O 中，圓周角 ∠BAC＝35°，同弧所對的圓心角 ∠BOC＝？ 度', '70', '2*35'],
          ],
          '(1) 中垂線上的點到線段兩端等距，PB＝PA＝7。(2) 同弧所對的圓心角是圓周角的 2 倍：∠BOC＝2×35°＝70°。',
        ),
        notes: '中垂線的性質與判別性質是今天說明外心的關鍵；圓周角＝圓心角的一半是 2-2 學過的，例 1 會用到。',
      },
      {
        id: 'a-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '營火要放在哪裡？',
        body: '營火要和 A、B、C 三個帳篷距離相等。先猜：營火的位置要怎麼找？',
        source: '對應課本 3-2 p.148 引例（選項為自編）',
        figures: [fig('campfire', '課本 p.148 露營：營火到三個帳篷等距')],
        activity: poll(
          'a-predict-q',
          '營火的位置要怎麼找？',
          ['作三邊的中垂線，找它們的交點', '作三個內角的角平分線，找交點', '連三邊的中點，取中間的三角形', '三角形裡面任何一點都可以'],
          '先看全班的猜法。下一頁拖拖看，自己驗證。',
        ),
        notes: '先公布統計、不公布答案，保留疑問到下一頁的拖拉操作。',
      },
      {
        id: 'a-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '三條中垂線，交在哪裡？',
        body: '拖橘點 A 改變三角形。看三條中垂線是不是一直交於一點，O 到三頂點的距離，以及 O 在哪裡。',
        source: '對應課本 3-2 p.148–149（可拖曳的三角形為自編）',
        interactive: X.circumExplore({ x: 4, y: 7 }),
        activity: manip(
          'a-explore-q',
          '拖 A，讓外心 O 跑到三角形的外面，再按「送出我的操作」。',
          X.OBTUSE,
          ['Ax', 'Ay'],
          '三角形有一個鈍角時，外心 O 就跑到三角形外面；三個角都是銳角時在內部；剛好有一個直角時，O 在斜邊的中點上。不管怎麼拖，OA＝OB＝OC 都成立。',
        ),
        notes: '具體操作（CRA）。追問：O 跑到外面的時候，三條中垂線還交於一點嗎？OA、OB、OC 還相等嗎？（都是）什麼時候 O 剛好在邊上？（下一堂的直角三角形）',
      },
      {
        id: 'a-concur',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼一定交於一點',
        title: '三條中垂線會交於一點嗎？',
        body: '只用中垂線的性質與判別性質，就能說明三條中垂線交於一點。按「下一步」看推理。',
        source: '對應課本 3-2 p.148 說明（IRS 為自編）',
        interactive: proof({
          figure: [
            ...triBase(T0, fPINK, { A: [-0.45, -0.2], B: [0.45, -0.3], C: [0.2, 0.45] }),
            line(L1, L2, { color: VIOLET, width: 1.6 }),
            line(M1, M2, { color: BLUE, width: 1.6 }),
            { ...line(N1, N2, { color: TEAL, width: 1.6, dash: true }) },
            ...names({ L: [L2, 0.35, -0.2], M: [M1, 0.4, 0.1], N: [N1, -0.4, 0.1] }),
            dot(O0),
            ptName(O0, 'O', -0.4, 0.35),
          ],
          rows: [
            { t: 'L、M 交於 O', s: 0, hl: [hi(L1, L2, VIOLET, { width: 3 }), hi(M1, M2, BLUE, { width: 3 })] },
            { t: S`O 在 L 上 ⇒ ${OL('OA')}＝${OL('OB')}`, s: 1, hl: [hi(O0, T0.A, RED), hi(O0, T0.B, RED)] },
            { t: S`O 在 M 上 ⇒ ${OL('OB')}＝${OL('OC')}`, s: 2, hl: [hi(O0, T0.B, ORANGE), hi(O0, T0.C, ORANGE)] },
            { t: S`所以 ${OL('OA')}＝${OL('OC')}`, s: 3, hl: [hi(O0, T0.A, RED), hi(O0, T0.C, RED)] },
            { t: 'O 在 N 上（判別性質）', s: 4, hl: [hi(N1, N2, TEAL, { width: 3.5 })] },
          ],
          captions: ['先作兩條中垂線 L（AB）、M（BC），交於 O', '中垂線性質：O 到 A、B 等距', '中垂線性質：O 到 B、C 等距', '所以 O 到 A、C 也等距', '中垂線判別性質：O 一定在 AC 的中垂線 N 上，三線交於一點'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: single(
          'a-concur-q',
          '已知 OA＝OB、OB＝OC。為什麼 O 一定在 AC 的中垂線上？',
          ['因為 OA＝OC，到 A、C 等距的點在 AC 的中垂線上', '因為 O 在三角形的裡面', '因為 ∠AOB＝∠BOC', '因為 OA＋OC＝AC'],
          0,
          'OA＝OB、OB＝OC，所以 OA＝OC。由中垂線判別性質，到 A、C 等距的點在 AC 的中垂線上。O 不一定在三角形裡面（鈍角三角形），∠AOB 和 ∠BOC 不一定相等；題目也沒有給 OA＋OC＝AC（只有 ∠ABC 是直角、O 落在 AC 上時才成立），不能拿來當理由（課本 p.148）。',
        ),
        notes: '課本 p.148 說明。強調「判別性質」：OA＝OC 推出 O 在 AC 的中垂線上。這是 3-1 學過的證明寫法。',
      },
      {
        id: 'a-circum',
        phase: '圖式連結',
        eyebrow: '05 / 外心與外接圓',
        title: '外心的位置：內部、斜邊中點、外部',
        body: '以外心 O 為圓心、OA 為半徑畫圓，圓通過三頂點，叫外接圓。按「下一步」比較三種三角形。',
        source: '對應課本 3-2 p.149 外心性質（IRS 為課本 p.168 自我檢核 1 改寫）',
        // 三種三角形的外心表、Key point 會直接回答本頁 IRS（學生端同時收到整堂各頁），改在下一堂 b-retrieve 出現
        figures: [fig('circum-def', '課本 p.149 外接圓與外心')],
        interactive: (() => {
          const tris = [
            { A: pt(3.2, 9.6), B: pt(0.8, 4.4), C: pt(5.6, 4.6) },
            { A: pt(9.6, 9.2), B: pt(7.6, 4.4), C: pt(12.2, 4.4) },
            { A: pt(16.2, 6.6), B: pt(14.4, 4.4), C: pt(19.4, 4.4) },
          ];
          tris[1].A = pt(tris[1].B[0], 9.2); // 直角在 B
          const shapes = tris.flatMap((T, i) => {
            const O = circumcenter(T.A, T.B, T.C);
            const R = dist(O, T.A);
            const f = i === 1 ? [] : [];
            return [
              { ...circ(O[0], O[1], R, { color: RED, width: 1.8 }), step: i, focus: [i, 3] },
              { ...poly([T.A, T.B, T.C], fPINK), focus: [i, 3] },
              { ...dot(O, { color: RED }), step: i, focus: [i, 3] },
              { ...ptName(O, 'O', 0.35, 0.3, RED), step: i, focus: [i, 3] },
              ...(i === 1 ? right(T.B, T.C, T.A).map((s) => ({ ...s, focus: [i, 3] })) : f),
            ];
          });
          return {
            view: { xMin: 0, xMax: 20, yMin: 0, yMax: 11, aspect: 'equal' },
            shapes: [
              ...shapes,
            ],
            steps: ['銳角三角形：外心在內部', '直角三角形：外心在斜邊的中點（斜邊是外接圓的直徑）', '鈍角三角形：外心在外部', '比較三種：外心到三頂點一樣遠，都是外接圓的圓心'],
            caption: '外心 O＝外接圓的圓心',
          };
        })(),
        activity: single(
          'a-circum-q',
          '△ABC 中 ∠A＝100°，它的外心在哪裡？',
          ['三角形的外部', '三角形的內部', '邊 BC 的中點', '頂點 A 上'],
          0,
          '∠A＝100° 是鈍角，鈍角三角形的外心在三角形外部（課本 p.168 自我檢核 1：「外心在內部」的說法是錯的）。',
        ),
        notes: '課本 p.149：找外心只要作兩邊的中垂線；銳角在內部、鈍角在外部、直角在斜邊中點。直角三角形的部分下一堂例 3 再詳細說明。',
      },
      {
        id: 'a-ex1',
        phase: '工作範例',
        eyebrow: '06 / 例 1 銳角三角形',
        title: '外心 O 與 ∠BOC',
        body: '先自己算：銳角 △ABC 的外心是 O，∠A＝65°，∠BOC 是幾度？提示：畫出外接圓。',
        source: src(150),
        figures: [fig('ex1', '課本 p.150 例 1')],
        interactive: proof({
          figure: circFig(O1, R1, e1, fPINK, [ang(e1.B, e1.A, e1.C, '65°', RED)]),
          rows: [
            { t: '以 O 為圓心作外接圓', s: 0, hl: [circ(O1[0], O1[1], R1, { color: RED, width: 2.4 })] },
            { t: S`${AN('BOC')}＝${ARC('BC')}（圓心角）`, s: 1, hl: [...arcL(O1, R1, 205, 335, ORANGE), ang(e1.B, O1, e1.C, '', ORANGE)] },
            { t: S`${AN('A')}＝$\frac{1}{2}$${ARC('BC')}（圓周角）`, s: 2, hl: [...arcL(O1, R1, 205, 335, ORANGE), ang(e1.B, e1.A, e1.C, '', BLUE)] },
            { t: S`${AN('BOC')}＝2${AN('A')}＝2×65°＝130°`, s: 3 },
          ],
          captions: ['O 是外心 ⇒ OA＝OB＝OC，可以畫外接圓', '∠BOC 是圓心角，等於所對的弧 BC 的度數', '∠A 是圓周角，等於弧 BC 的一半', '所以圓心角是圓周角的 2 倍'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('a-ex1-q', '例 1：∠BOC＝？', [['∠BOC＝？ 度', '130', '2*65']], '∠BOC 和 ∠A 對同一段弧 BC：圓心角是圓周角的 2 倍，∠BOC＝2×65°＝130°。'),
        notes: `課本 p.150 例 1，教用答案 130°。${WORKED}`,
      },
      {
        id: 'a-semi',
        phase: '半完成範例',
        eyebrow: '07 / 換你完成最後一步',
        title: '外心與等腰三角形 OBC',
        body: '銳角 △ABC 的外心是 O，∠A＝70°。前面的步驟已經寫好，完成最後一步：∠OBC＝？',
        source: srcSelf(150, '自編半完成範例，接例 1 與隨堂 (2)'),
        interactive: proof({
          figure: circFig(Os, Rs, es, fPINK, [ang(es.B, es.A, es.C, '70°', RED)]),
          rows: [
            { t: S`${AN('BOC')}＝2${AN('A')}＝140°`, s: 0, hl: [ang(es.B, Os, es.C, '', ORANGE)] },
            { t: S`${OL('OB')}＝${OL('OC')}（外心到頂點等距）`, s: 0, hl: [hi(Os, es.B, BLUE), hi(Os, es.C, BLUE)] },
            { t: S`${AN('OBC')}＝${AN('OCB')}（等腰）`, s: 0, hl: [ang(Os, es.B, es.C, '', RED), ang(es.B, es.C, Os, '', RED)] },
            { t: S`${AN('OBC')}＝(180°－140°)÷2＝？`, s: 0, color: RED },
            { t: S`${AN('OBC')}＝20°`, s: 1 },
          ],
          captions: ['已寫好的步驟：圓心角＝2 倍圓周角、OB＝OC、等腰三角形底角相等。換你算最後一步', '答案'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('a-semi-q', '∠OBC＝？', [['∠OBC＝？ 度', '20', '(180-2*70)/2']], '∠BOC＝140°，△OBC 中 OB＝OC，∠OBC＝(180°－140°)÷2＝20°。'),
        notes: '半完成範例：只留最後一步。這個「外心連頂點形成等腰三角形」的想法，隨堂 (2) 會用到。',
      },
      {
        id: 'a-ex1-practice',
        phase: '隨堂練習',
        eyebrow: '08 / 隨堂練習',
        title: '例 1 隨堂：由 ∠AOC 求角',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（∠AOC＝110°、∠ABO＝25°）。',
        source: srcDemo(150),
        figures: [fig('ex1-practice', '課本 p.150 例 1 隨堂練習')],
        interactive: proof({
          figure: circFig(Od, Rd, ed, fBLUE, [line(Od, ed.A, { color: INK, width: 1.6 })]),
          rows: [
            { t: S`(1) ${AN('ABC')}＝$\frac{1}{2}$${AN('AOC')}＝55°`, s: 0, hl: [ang(ed.A, Od, ed.C, '110°', ORANGE), ang(ed.A, ed.B, ed.C, '', BLUE)] },
            { t: S`(2) ${OL('OA')}＝${OL('OB')} ⇒ ${AN('BAO')}＝25°`, s: 1, hl: [hi(Od, ed.A, BLUE), hi(Od, ed.B, BLUE), ang(Od, ed.B, ed.A, '25°', RED)] },
            { t: S`${AN('AOB')}＝180°－25°－25°＝130°`, s: 2, hl: [ang(ed.B, Od, ed.A, '', ORANGE)] },
            { t: S`(3) ${AN('ACB')}＝$\frac{1}{2}$${AN('AOB')}＝65°`, s: 3, hl: [ang(ed.B, ed.C, ed.A, '', BLUE)] },
          ],
          captions: ['∠ABC 和 ∠AOC 對同一段弧 AC', '外心到頂點等距：△OAB 是等腰三角形', '三角形內角和', '∠ACB 和 ∠AOB 對同一段弧 AB'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'a-ex1-practice-q',
          '例 1 隨堂（∠AOC＝100°）',
          [
            ['(1) ∠ABC＝？ 度', '50', '100/2'],
            ['(2) 若 ∠ABO＝30°，∠AOB＝？ 度', '120', '180-2*30'],
            ['(3) 承(2)，∠ACB＝？ 度', '60', '(180-2*30)/2'],
          ],
          '(1) ∠ABC＝½∠AOC＝50°。(2) OA＝OB，∠BAO＝∠ABO＝30°，∠AOB＝180°－30°－30°＝120°。(3) ∠ACB＝½∠AOB＝60°。',
        ),
        notes: `課本 p.150 隨堂，教用答案 (1) 50° (2) 120° (3) 60°。${SOLO}`,
      },
      {
        id: 'a-error',
        phase: '錯誤分析',
        eyebrow: '09 / 找錯',
        title: '小宇的 ∠BOC 對嗎？',
        body: '銳角 △ABC 的外心是 O，∠A＝36°。小宇的寫法如右。找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(150, '自編錯誤分析'),
        interactive: proof({
          figure: circFig(Oe, Re, ee, fPINK, [ang(ee.B, ee.A, ee.C, '36°', RED)]),
          rows: [
            { t: '小宇：', s: 0 },
            { t: S`① ${AN('BOC')} 和 ${AN('A')} 對同一段弧`, s: 0, hl: [...arcL(Oe, Re, 230, 310, ORANGE)] },
            { t: S`② ${AN('BOC')}＝$\frac{1}{2}$${AN('A')}`, s: 0, hl: [ang(ee.B, Oe, ee.C, '', ORANGE)] },
            { t: S`③ ${AN('BOC')}＝$\frac{1}{2}$×36°＝18°`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小宇的三行', '找出開始錯的那一行'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: canvas(
          'a-error-q',
          '小宇從哪一行開始錯？寫出更正後的式子、理由和 ∠BOC 的度數。',
          rubric(
            [
              crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出錯的步驟'], [2, '指出第一個出錯的步驟，並說明出錯的原因']]),
              crit('fix', '更正與理由', [[0, '沒有更正，或更正錯誤'], [1, '寫出正確的更正，但沒有理由'], [2, '寫出正確的關係、理由並算出答案']]),
            ],
            '第②行錯：∠BOC 是圓心角、∠A 是圓周角，對同一段弧 BC 時，圓周角是圓心角的一半，應該是 ∠BOC＝2∠A＝2×36°＝72°。',
            '也可以說明：∠BOC＝弧 BC 的度數，∠A＝½ 弧 BC。',
          ),
        ),
        notes: `常見迷思：把「圓心角是圓周角的 2 倍」記反。${ERR}`,
      },
      {
        id: 'a-exit',
        phase: '出場券',
        eyebrow: '10 / 出場券',
        title: '用自己的話說外心',
        body: '回想拖拉、說明與例 1，用自己的話回答。',
        source: '對應課本 3-2 p.149 Key point（自編出場券）',
        activity: canvas(
          'a-exit-q',
          '在紙上畫一個鈍角三角形，作圖找出它的外心。你作了哪些線？為什麼這樣就夠？外心在三角形的哪裡？',
          rubric(
            [
              crit('def', '作圖與位置', [[0, '沒有作圖或說明'], [1, '作出中垂線找到外心，但沒有說出外心的位置'], [2, '作出中垂線找到外心，並說出外心在三角形的哪裡']]),
              crit('why', '最少作圖數與理由', [[0, '沒有說明'], [1, '理由不完整'], [2, '完整說明理由']]),
            ],
            '外心是三邊中垂線的交點，到三頂點等距離（外接圓的圓心）。兩條中垂線的交點 O 滿足 OA＝OB＝OC，由中垂線判別性質，O 一定在第三條中垂線上，所以作兩條就夠。',
          ),
        ),
      },
      { ...reflect('a-reflect', '我能說明外心的意義，判斷它的位置，並用圓心角求角', '自編自評：對應課本 3-2 p.148–150 重點'), },
    ],
  );
})();

/* ═════════════════════ 第 2 堂：鈍角、直角、等腰三角形的外心 ═════════════════════ */
const lessonB = (() => {
  // 例 2：∠BAC＝110°（劣弧 BAC＝140°，O 在 BC 下方）
  const O2 = pt(4.8, 4.8), R2 = 4;
  const e2 = { A: onC(O2, R2, 68), B: onC(O2, R2, 160), C: onC(O2, R2, 20), D: onC(O2, R2, 270) };
  // 隨堂示範：∠BOC＝100°，A₁ 在優弧、A₂ 在劣弧
  const Od = pt(4.8, 5.4), Rd = 4.2;
  const d2 = { B: onC(Od, Rd, 220), C: onC(Od, Rd, 320), A1: onC(Od, Rd, 105), A2: onC(Od, Rd, 270) };
  // 例 3：AC＝8、BC＝6、∠C＝90°（0.85 倍）
  const e3 = { C: pt(8.4, 2.2), A: pt(1.6, 2.2), B: pt(8.4, 7.3) };
  const O3 = mid(e3.A, e3.B);
  // 例 3 隨堂示範：OC＝BC＝4（1.1 倍）
  const d3 = { B: pt(3.2, 1.2), C: pt(7.6, 1.2), A: pt(7.6, 1.2 + 4 * Math.sqrt(3) * 1.1) };
  const Od3 = mid(d3.A, d3.B);
  // 例 4：AB＝AC＝13、BC＝24（0.29 倍）
  const k4 = 0.29, M4 = pt(4.8, 8.65);
  const e4 = { A: pt(4.8, 8.65 + 5 * k4), B: pt(4.8 - 12 * k4, 8.65), C: pt(4.8 + 12 * k4, 8.65), M: M4, O: pt(4.8, 8.65 - 11.9 * k4) };
  const R4 = 16.9 * k4;
  // 半完成：AB＝AC＝13、BC＝10，r＝169/24（0.68 倍）
  const ks = 0.68, rs = 169 / 24;
  const es = { D: pt(4.8, 1.6), A: pt(4.8, 1.6 + 12 * ks), B: pt(4.8 - 5 * ks, 1.6), C: pt(4.8 + 5 * ks, 1.6), O: pt(4.8, 1.6 + (12 - rs) * ks) };
  // 例 4 隨堂示範：AB＝AC＝10、BC＝16，r＝25/3（0.55 倍）
  const kd = 0.55, rd = 25 / 3;
  const d4 = { A: pt(5, 10.2), D: pt(5, 10.2 - 6 * kd), B: pt(5 - 8 * kd, 10.2 - 6 * kd), C: pt(5 + 8 * kd, 10.2 - 6 * kd), O: pt(5, 10.2 - rd * kd) };
  // 錯誤分析：∠BOC＝136°（鈍角情況 112°，不和已知數同值）
  const Oe = pt(4.8, 5.2), Re = 4.2;
  const ee = { B: onC(Oe, Re, 202), C: onC(Oe, Re, 338), A: onC(Oe, Re, 95), A2: onC(Oe, Re, 270) };
  return lesson(
    'g9-3-2b',
    2,
    '鈍角、直角、等腰三角形的外心',
    '例 2 鈍角三角形、例 3 直角三角形、例 4 等腰三角形的外心：求角、求外接圓半徑與面積，並討論只知道 ∠BOC 時 ∠BAC 有幾種可能。',
    ['能求鈍角三角形中與外心有關的角，並討論 ∠BAC 的不同情況', '能求直角三角形的外接圓半徑與相關長度、面積', '能利用等腰三角形的對稱與畢氏定理，列方程式求外接圓半徑'],
    [
      {
        id: 'b-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起上一堂',
        title: '外心、畢氏定理與一元一次方程式',
        body: '今天的例題會用到這三件事。先各做一題。',
        source: '對應課本 3-2 p.150、p.153（IRS 數字為自編）',
        figures: [fig('circum-key', '課本 p.149 Key point 外心性質')],
        activity: num(
          'b-retrieve-q',
          '先想起三件事',
          [
            ['銳角 △ABC 的外心是 O，∠A＝48°，∠BOC＝？ 度', '96', '2*48'],
            ['直角三角形兩股是 8、15，斜邊＝？', '17', 'sqrt(8**2+15**2)'],
            ['解方程式 x²＝(x－3)²＋9²，x＝？', '15', 'solve(Eq(x**2,(x-3)**2+81),x)[0]'],
          ],
          '(1) ∠BOC＝2∠A＝96°。(2) √(8²＋15²)＝17。(3) 展開 x²＝x²－6x＋9＋81，6x＝90，x＝15。',
        ),
        notes: '第 (3) 題是例 4 會用到的「兩邊的 x² 消掉」，先讓學生熟悉。',
      },
      {
        id: 'b-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '鈍角三角形，還是 2 倍嗎？',
        body: '鈍角 △ABC 中 ∠BAC＝110°，O 是外心。上一堂 ∠BOC＝2∠A，這次還能這樣算嗎？先猜。',
        source: '對應課本 3-2 p.151 例 2（預測選項為自編）',
        figures: [fig('ex2', '課本 p.151 例 2')],
        activity: poll('b-predict-q', '∠BAC 是圓周角。它所對的弧是哪一段？', ['整個圓', '不含 A 的弧 BC', '含 A 的弧 BC', '半圓'], '先看全班的猜法。下一頁用例 2 說明。'),
        notes: '不設正解，只看分布（例 2 頁會回答）。選「含 A 的弧 BC」的同學，追問：圓周角的兩邊夾住的是哪一段弧？A 本身在不在那段弧上？',
      },
      {
        id: 'b-ex2',
        phase: '工作範例',
        eyebrow: '03 / 例 2 鈍角三角形',
        title: '∠BAC 對的是哪一段弧？',
        body: '鈍角三角形的外心在外部。∠BAC 對的是不含 A 的那一段弧 BDC。按「下一步」看。',
        source: src(151),
        interactive: proof({
          figure: [
            circ(O2[0], O2[1], R2, { color: '#c9cfe3', width: 1.6 }),
            ...triBase(e2, fPINK, { A: [0.1, 0.45], B: [-0.45, 0.1], C: [0.45, 0.1] }),
            line(O2, e2.B, { color: INK, width: 1.4, dash: true }),
            line(O2, e2.C, { color: INK, width: 1.4, dash: true }),
            dot(O2),
            ptName(O2, 'O', 0, -0.5),
            dot(e2.D, { color: RED }),
            ptName(e2.D, 'D', 0.4, -0.3, RED),
            ang(e2.B, e2.A, e2.C, '110°', RED),
          ],
          rows: [
            { t: S`${AN('BOC')}＝${ARC('BAC')}（圓心角）`, s: 0, hl: [...arcL(O2, R2, 20, 160, ORANGE), ang(e2.C, O2, e2.B, '', ORANGE)] },
            { t: S`${AN('BAC')}＝$\frac{1}{2}$${ARC('BDC')}（圓周角）`, s: 1, hl: [...arcL(O2, R2, 160, 380, BLUE)] },
            { t: S`${ARC('BDC')}＝2×110°＝220°`, s: 2, hl: [...arcL(O2, R2, 160, 380, BLUE)] },
            { t: S`${AN('BOC')}＝360°－220°＝140°`, s: 3 },
          ],
          captions: ['∠BOC 是圓心角，對的是含 A 的劣弧 BAC', '∠BAC 是圓周角，對的是不含 A 的優弧 BDC', '優弧 BDC 是 ∠BAC 的 2 倍', '整個圓 360°，減掉優弧就是劣弧'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('b-ex2-q', '例 2：∠BAC 所對的優弧 BDC＝？', [['優弧 BDC＝？ 度', '220', '2*110']], '∠BAC 是圓周角，對不含 A 的優弧 BDC：弧 BDC＝2×110°＝220°；再由 ∠BOC 對劣弧 BAC 得 ∠BOC＝360°－220°＝140°。'),
        notes: `課本 p.151 例 2，教用答案 140°。IRS 問中間的優弧度數（220°），因為下一頁隨堂的題目寫著 ∠BOC＝140°。${WORKED}`,
      },
      {
        id: 'b-ex2-practice',
        phase: '隨堂練習',
        eyebrow: '04 / 隨堂練習',
        title: '例 2 隨堂：∠A 可能是銳角，也可能是鈍角',
        body: '三組數字分開看：課本隨堂 ∠BOC＝140°（寫在課本上）；左圖示範 ∠BOC＝100°；IRS 作答用 ∠BOC＝128°。',
        source: srcDemo(151),
        figures: [fig('ex2-practice', '課本 p.151 例 2 隨堂練習')],
        interactive: proof({
          figure: [
            circ(Od[0], Od[1], Rd, { color: '#c9cfe3', width: 1.6 }),
            line(Od, d2.B, { color: INK, width: 1.4 }),
            line(Od, d2.C, { color: INK, width: 1.4 }),
            line(d2.B, d2.C, { color: INK, width: 2 }),
            ang(d2.B, Od, d2.C, '100°', ORANGE),
            dot(Od),
            ptName(Od, 'O', 0, 0.5),
            ...names({ B: [d2.B, -0.45, -0.2], C: [d2.C, 0.45, -0.2] }),
          ],
          rows: [
            { t: S`${AN('BOC')}＝100°`, s: 0 },
            { t: S`A 在優弧上：${AN('A')}＝50°`, s: 1, color: '#1d4fa3', hl: [poly([d2.A1, d2.B, d2.C], fBLUE), ptName(d2.A1, 'A', 0, 0.5, BLUE)] },
            { t: S`A 在劣弧上：${AN('A')}＝130°`, s: 2, color: '#b4541a', hl: [poly([d2.A2, d2.B, d2.C], fORANGE), ptName(d2.A2, 'A', 0, -0.55, ORANGE)] },
          ],
          captions: ['只知道 ∠BOC，不知道 A 在哪一段弧上', 'A 在優弧上（∠A 是銳角）：½×100°', 'A 在劣弧上（∠A 是鈍角）：½×(360°－100°)'],
          top: 9.2,
          gap: 1.9,
          size: 15,
        }),
        activity: num(
          'b-ex2-practice-q',
          '換一組角度：O 是 △ABC 的外心，∠BOC＝128°',
          [
            ['若 ∠BAC 是銳角，∠BAC＝？ 度', '64', '128/2'],
            ['若 ∠BAC 是鈍角，∠BAC＝？ 度', '116', '(360-128)/2'],
          ],
          '銳角：∠BAC＝½∠BOC＝64°。鈍角：∠BAC＝½(360°－128°)＝116°。所以 ∠BAC＝64° 或 116°。',
        ),
        notes: `課本 p.151 隨堂（∠BOC＝140°，教用答案 70° 或 110°）在課本上寫。例 2 公布時已經寫出 110° 和 140° 這一組，所以 IRS 換成 ∠BOC＝128° 獨立作答（分成兩小題）。${SOLO}`,
      },
      {
        id: 'b-explore',
        phase: '具體操作',
        eyebrow: '05 / 拖拖看',
        title: '外心什麼時候剛好落在邊上？',
        body: '拖橘點 A。虛線是以 BC 為直徑的圓。讓外心 O 剛好落在三角形的一邊上，看看這時三角形長什麼樣子。',
        source: '對應課本 3-2 p.149、p.152（可拖曳的三角形為自編）',
        interactive: X.circumExplore({ x: 3, y: 7.5, diameter: true, caption: '拖橘點 A：看外心 O 的位置怎麼跟著三角形的形狀改變' }),
        activity: manip(
          'b-explore-q',
          '拖 A，讓外心 O 剛好落在三角形的一邊上，再按「送出我的操作」。',
          X.RIGHT,
          ['Ax', 'Ay'],
          'O 落在邊上時，那一邊是外接圓的直徑，所對的角是直角（直徑所對的圓周角是直角）。所以直角三角形的外心是斜邊的中點，外接圓半徑是斜邊的一半。',
        ),
        notes: '可以讓 A 落在虛線圓上（∠A＝90°），也可以拖到 B 或 C 的正上方（∠B 或 ∠C＝90°）。',
      },
      {
        id: 'b-ex3',
        phase: '工作範例',
        eyebrow: '06 / 例 3 直角三角形',
        title: '外接圓半徑＝斜邊的一半',
        body: '先自己算：直角 △ABC 中 ∠C＝90°，AC＝8、BC＝6，外接圓半徑是多少？',
        source: src(152),
        figures: [fig('ex3', '課本 p.152 例 3')],
        interactive: proof({
          figure: [
            circ(O3[0], O3[1], dist(O3, e3.A), { color: '#c9cfe3', width: 1.6 }),
            ...triBase(e3, fPINK, { A: [-0.45, -0.2], B: [0.4, 0.3], C: [0.4, -0.35] }),
            ...right(e3.C, e3.A, e3.B),
            P.lab(mid(e3.A, e3.C), '8', 0, -0.5, { size: 15 }),
            P.lab(mid(e3.C, e3.B), '6', 0.4, 0, { size: 15 }),
          ],
          rows: [
            { t: S`${OL('AB')}＝$\sqrt{6^{2}+8^{2}}$＝10`, s: 0, hl: [hi(e3.A, e3.B, BLUE)] },
            { t: '外心 O＝斜邊中點', s: 1, hl: [dot(O3, { color: RED }), ptName(O3, 'O', -0.2, 0.5, RED)] },
            { t: S`${OL('OA')}＝${OL('OB')}＝$\frac{1}{2}$${OL('AB')}＝5`, s: 2, hl: [hi(O3, e3.A, RED), hi(O3, e3.B, RED)] },
          ],
          captions: ['畢氏定理求斜邊', '直角三角形的外心在斜邊的中點', '外接圓半徑＝斜邊的一半'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('b-ex3-q', '例 3：外接圓半徑＝？', [['外接圓半徑＝？', '5', 'sqrt(6**2+8**2)/2']], 'AB＝√(6²＋8²)＝10，直角三角形的外心是斜邊中點，半徑＝½×10＝5。'),
        notes: `課本 p.152 例 3，教用答案 5。由例 3 可知：直角三角形的外接圓半徑等於斜邊的一半。${WORKED}`,
      },
      {
        id: 'b-ex3-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 3 隨堂：OC＝BC',
        body: '先在課本上寫完再作答（答案化成最簡根式）。左圖示範 OC＝BC＝4。',
        source: srcDemo(152),
        figures: [fig('ex3-practice', '課本 p.152 例 3 隨堂練習')],
        interactive: proof({
          figure: [
            ...triBase(d3, fBLUE, { A: [0.4, 0.2], B: [-0.45, -0.2], C: [0.4, -0.35] }),
            ...right(d3.C, d3.B, d3.A),
            line(Od3, d3.C, { color: INK, width: 1.6 }),
            dot(Od3),
            ptName(Od3, 'O', -0.45, 0.2),
          ],
          rows: [
            { t: S`${OL('OA')}＝${OL('OB')}＝${OL('OC')}＝4`, s: 0, hl: [hi(Od3, d3.A, RED), hi(Od3, d3.B, RED), hi(Od3, d3.C, RED)] },
            { t: S`${OL('AB')}＝4＋4＝8`, s: 1, hl: [hi(d3.A, d3.B, BLUE)] },
            { t: S`${OL('AC')}＝$\sqrt{8^{2}-4^{2}}$＝$4\sqrt{3}$`, s: 2, hl: [hi(d3.A, d3.C, ORANGE)] },
            { t: S`面積＝$\frac{1}{2}$×4×$4\sqrt{3}$＝$8\sqrt{3}$`, s: 3, hl: [shade([d3.A, d3.B, d3.C], fORANGE)] },
          ],
          captions: ['O 是外心（斜邊中點），到三頂點等距', '斜邊是半徑的 2 倍', '畢氏定理求另一股', '直角三角形面積＝兩股相乘÷2'],
          top: 9.4,
          gap: 1.8,
          size: 15,
        }),
        activity: num('b-ex3-practice-q', '例 3 隨堂（OC＝BC＝6）', [['△ABC 的面積＝？', '18√3', '6*sqrt(12**2-6**2)/2']], 'OA＝OB＝OC＝6，AB＝12，AC＝√(12²－6²)＝6√3，面積＝½×6×6√3＝18√3。', { form: 'simplest-radical' }),
        notes: `課本 p.152 隨堂，教用答案 18√3。${SOLO}`,
      },
      {
        id: 'b-ex4',
        phase: '工作範例',
        eyebrow: '08 / 例 4 等腰三角形',
        title: '外心在對稱軸上，列方程式',
        body: '鈍角 △ABC 中 AB＝AC＝13、BC＝24，外心是 O。先想：O 在哪一條線上？再按「下一步」。',
        source: src(153),
        figures: [fig('ex4', '課本 p.153 例 4')],
        interactive: proof({
          figure: [
            circ(e4.O[0], e4.O[1], R4, { color: '#c9cfe3', width: 1.6 }),
            ...triBase(e4, fPINK, { A: [0, 0.4], B: [-0.45, 0.1], C: [0.45, 0.1] }),
            line(e4.A, e4.O, { color: INK, width: 1.4, dash: true }),
            line(e4.O, e4.B, { color: INK, width: 1.4, dash: true }),
            line(e4.O, e4.C, { color: INK, width: 1.4, dash: true }),
            dot(e4.O),
            ptName(e4.O, 'O', 0.45, -0.2),
          ],
          rows: [
            { t: S`${OL('OB')}＝${OL('OC')}、${OL('AB')}＝${OL('AC')}：箏形`, s: 0, hl: [hi(e4.O, e4.B, BLUE), hi(e4.O, e4.C, BLUE)] },
            { t: S`${OL('OA')} 垂直平分 ${OL('BC')} 於 M`, s: 1, hl: [...right(e4.M, e4.C, e4.O, { color: RED }), ptName(e4.M, 'M', 0.4, -0.35, RED)] },
            { t: S`${OL('BM')}＝12，${OL('AM')}＝$\sqrt{13^{2}-12^{2}}$＝5`, s: 2, hl: [hi(e4.B, e4.M, ORANGE), hi(e4.A, e4.M, ORANGE)] },
            { t: S`設 ${OL('OB')}＝x，${OL('OM')}＝x－5`, s: 3, hl: [hi(e4.O, e4.B, RED), hi(e4.O, e4.M, RED)] },
            { t: S`$x^{2}=(x-5)^{2}+12^{2}$`, s: 4 },
            { t: S`$10x=169$，$x=\frac{169}{10}$`, s: 5 },
          ],
          captions: ['外心到頂點等距＋兩腰相等，ABOC 是箏形', '箏形的對角線 OA 垂直平分 BC', '底邊一半是 12，畢氏定理求 AM', '半徑設成 x；O 在 A 的另一側，OM＝x－5', '在直角 △OBM 用畢氏定理', '兩邊的 x² 消掉，解一元一次方程式'],
          top: 10.2,
          gap: 1.6,
          size: 15,
        }),
        activity: num('b-ex4-q', '例 4：外接圓半徑＝？', [['外接圓半徑＝？（可寫分數 a/b）', '169/10', 'solve(Eq(x**2,(x-5)**2+12**2),x)[0]']], 'BM＝12，AM＝5。設半徑 x，OM＝x－5，x²＝(x－5)²＋12²，10x＝169，x＝169/10。'),
        notes: `課本 p.153 例 4，教用答案 169/10。學習時光機：箏形的一條對角線垂直平分另一條。${WORKED}`,
      },
      {
        id: 'b-semi',
        phase: '半完成範例',
        eyebrow: '09 / 換你完成',
        title: '銳角的等腰三角形：O 在裡面',
        body: '等腰 △ABC 中 AB＝AC＝13、BC＝10，外心 O 在三角形裡面。前面的步驟寫好了，完成最後一步。',
        source: srcSelf(153, '自編半完成範例'),
        interactive: proof({
          figure: [
            circ(es.O[0], es.O[1], rs * ks, { color: '#c9cfe3', width: 1.6 }),
            ...triBase(es, fPINK, { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] }),
            line(es.A, es.D, { color: INK, width: 1.4, dash: true }),
            line(es.O, es.B, { color: INK, width: 1.4, dash: true }),
            ...right(es.D, es.C, es.A),
            dot(es.O),
            ptName(es.O, 'O', 0.45, 0.1),
            ptName(es.D, 'D', 0, -0.5),
          ],
          rows: [
            { t: S`${OL('BD')}＝5，${OL('AD')}＝$\sqrt{13^{2}-5^{2}}$＝12`, s: 0, hl: [hi(es.B, es.D, ORANGE), hi(es.A, es.D, ORANGE)] },
            { t: S`設 ${OL('OA')}＝${OL('OB')}＝r，${OL('OD')}＝12－r`, s: 0, hl: [hi(es.O, es.B, RED), hi(es.O, es.D, RED)] },
            { t: S`$r^{2}=(12-r)^{2}+5^{2}$`, s: 0 },
            { t: 'r＝？', s: 0, color: RED },
            { t: S`$24r=169$`, s: 1 },
          ],
          captions: ['已寫好的步驟：外心在 AD 上、OD＝AD－r、直角 △OBD 的畢氏定理。展開、消去 r²，換你解', '答案'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('b-semi-q', '外接圓半徑 r＝？', [['r＝？（可寫分數 a/b）', '169/24', 'solve(Eq(r**2,(12-r)**2+5**2),r)[0]']], 'r²＝144－24r＋r²＋25，24r＝169，r＝169/24。'),
        notes: '半完成範例：和例 4 的差別是 O 在三角形裡面，所以 OD＝AD－r（例 4 是 OM＝x－AM）。',
      },
      {
        id: 'b-ex4-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '例 4 隨堂：等腰三角形的外接圓半徑',
        body: '先在課本上寫完再作答。左圖示範 AB＝AC＝10、BC＝16（鈍角，O 在外面）。',
        source: srcDemo(153),
        figures: [fig('ex4-practice', '課本 p.153 例 4 隨堂練習')],
        interactive: proof({
          figure: [
            circ(d4.O[0], d4.O[1], rd * kd, { color: '#c9cfe3', width: 1.6 }),
            ...triBase(d4, fBLUE, { A: [0, 0.4], B: [-0.45, 0.1], C: [0.45, 0.1] }),
            line(d4.A, d4.O, { color: INK, width: 1.4, dash: true }),
            line(d4.O, d4.B, { color: INK, width: 1.4, dash: true }),
            dot(d4.O),
            ptName(d4.O, 'O', 0.45, -0.2),
            ptName(d4.D, 'D', 0.4, 0.3),
          ],
          rows: [
            { t: S`${OL('BD')}＝8，${OL('AD')}＝$\sqrt{10^{2}-8^{2}}$＝6`, s: 0, hl: [hi(d4.B, d4.D, ORANGE), hi(d4.A, d4.D, ORANGE)] },
            { t: S`${OL('OD')}＝r－6`, s: 1, hl: [hi(d4.O, d4.D, RED)] },
            { t: S`$r^{2}=(r-6)^{2}+8^{2}$`, s: 2, hl: [hi(d4.O, d4.B, RED)] },
            { t: S`$12r=100$，$r=\frac{25}{3}$`, s: 3 },
          ],
          captions: ['底邊的一半與高', 'O 在 BC 的另一側（鈍角）', '直角 △OBD 的畢氏定理', '解出半徑'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('b-ex4-practice-q', '例 4 隨堂（AB＝AC＝5、BC＝6）', [['外接圓半徑＝？（可寫分數 a/b）', '25/8', 'solve(Eq(r**2,(4-r)**2+3**2),r)[0]']], 'BD＝3，AD＝4。設半徑 r，OD＝4－r，r²＝(4－r)²＋3²，8r＝25，r＝25/8。'),
        notes: `課本 p.153 隨堂，教用答案 25/8。${SOLO}`,
      },
      {
        id: 'b-error',
        phase: '錯誤分析',
        eyebrow: '11 / 找錯',
        title: '小美的答案完整嗎？',
        body: '題目：△ABC 的外心是 O，∠BOC＝136°，求 ∠BAC。小美的寫法如右。她漏了什麼？',
        source: srcSelf(151, '自編錯誤分析'),
        interactive: proof({
          figure: [
            circ(Oe[0], Oe[1], Re, { color: '#c9cfe3', width: 1.6 }),
            ...triBase({ A: ee.A, B: ee.B, C: ee.C }, fPINK, { A: [0, 0.5], B: [-0.45, -0.2], C: [0.45, -0.2] }),
            line(Oe, ee.B, { color: INK, width: 1.4 }),
            line(Oe, ee.C, { color: INK, width: 1.4 }),
            ang(ee.B, Oe, ee.C, '136°', ORANGE),
            dot(Oe),
            ptName(Oe, 'O', 0, 0.5),
          ],
          rows: [
            { t: '小美：', s: 0 },
            { t: S`${AN('BAC')}＝$\frac{1}{2}$${AN('BOC')}＝68°`, s: 0 },
            { t: '答：68°', s: 0 },
            { t: 'A 可能在藍色弧上嗎？', s: 1, color: RED, hl: [...arcL(Oe, Re, 202, 338, BLUE, { width: 3 })] },
          ],
          captions: ['小美的寫法', '題目沒有給圖：A 還可能在哪裡？'],
          top: 9.2,
          gap: 1.9,
          size: 15,
        }),
        activity: canvas(
          'b-error-q',
          '∠BAC 有哪些可能？小美漏了哪一種情況？畫出那種情況的圖，寫出度數和理由。',
          rubric(
            [
              crit('miss', '找出漏掉的情況', [[0, '沒有指出漏掉的情況，或只說答案不完整'], [1, '指出漏掉的是哪一種情況'], [2, '指出漏掉的情況，並說明為什麼會有這種情況']]),
              crit('fix', '更正與理由', [[0, '沒有更正，或更正錯誤'], [1, '算出正確的度數，但沒有理由或圖'], [2, '畫出圖、寫出對的弧和度數']]),
            ],
            '漏了 ∠BAC 是鈍角的情況（A 在劣弧 BC 上）：這時 ∠BAC 對優弧，∠BAC＝½(360°－136°)＝112°。所以 ∠BAC＝68° 或 112°。',
            '畫出鈍角的情況、寫出 112° 與理由即給滿分（不必重述小美的 68°）。',
          ),
        ),
        notes: `對應例 2 隨堂的提示「須考慮 ∠BAC 是銳角或鈍角」。${ERR}`,
      },
      {
        id: 'b-exit',
        phase: '出場券',
        eyebrow: '12 / 出場券',
        title: '三種三角形的外心',
        body: '用自己的話整理今天的三種情況。',
        source: '對應課本 3-2 p.151–153（自編出場券）',
        activity: short(
          'b-exit-q',
          '直角三角形的外接圓半徑怎麼求？為什麼？已知 ∠BOC 求 ∠BAC 時，為什麼可能有兩個答案？',
          rubric(
            [
              crit('right', '直角三角形', [[0, '沒有說明'], [1, '只寫出方法'], [2, '寫出方法，並能由圖形性質說明理由']]),
              crit('two', '兩個答案', [[0, '沒有說明，或只重述題目'], [1, '指出點 A 可能在哪兩種位置，但沒有說明所對的弧'], [2, '說明 A 在兩種位置時各對哪一段弧，所以有兩種情況']]),
            ],
            '直角三角形的外心在斜邊中點，外接圓半徑＝斜邊÷2（斜邊所對的是直角，斜邊是外接圓的直徑）。只知道 ∠BOC（0°＜∠BOC＜180°）時，A 可能在優弧上（∠A＝½∠BOC，銳角）或劣弧上（∠A＝½(360°－∠BOC)，鈍角），所以有兩個答案。（若 BC 是直徑，兩側都是半圓，∠A 只有 90°。）',
          ),
        ),
      },
      reflect('b-reflect', '我能處理鈍角、直角、等腰三角形的外心問題', '自編自評：對應課本 3-2 p.151–153 重點'),
    ],
  );
})();

/* ═════════════════════ 第 3 堂：內心的意義與性質 ═════════════════════ */
/** 內心圖：三角形、I、到三邊的垂足（P 在 AB、Q 在 BC、R 在 CA）。 */
const inFig = (T) => {
  const { I, r } = incenter(T.A, T.B, T.C);
  return { ...T, I, r, P: foot(I, T.A, T.B), Q: foot(I, T.B, T.C), R: foot(I, T.C, T.A) };
};
const lessonC = (() => {
  const T1 = inFig({ A: pt(1, 1.6), B: pt(8.8, 1.6), C: pt(6.6, 9.4) });
  const bis = (v, a, b) => meet(v, T1.I, a, b); // 角平分線和對邊的交點
  const LA = bis(T1.A, T1.B, T1.C), MB = bis(T1.B, T1.C, T1.A), NC = bis(T1.C, T1.A, T1.B);
  // 鈍角三角形：外心在外、內心在內
  const Tob = (() => { const A = pt(1.5, 4.9), B = pt(9, 4.9); return { A, B, C: meet(A, onC(A, 1, 35), B, onC(B, 1, 155)) }; })();
  const Oob = circumcenter(Tob.A, Tob.B, Tob.C), Iob = incenter(Tob.A, Tob.B, Tob.C);
  // 例 5：∠A＝80°（∠B＝60°、∠C＝40°）
  const e5 = triBC(pt(0.8, 1.8), 8.4, 60, 40);
  const I5 = incenter(e5.A, e5.B, e5.C).I;
  // 半完成：∠A＝50°（∠B＝70°、∠C＝60°）
  const s5 = triBC(pt(1.2, 1.8), 7.4, 70, 60);
  const Is = incenter(s5.A, s5.B, s5.C).I;
  // 隨堂示範：∠A＝70°（∠B＝60°、∠C＝50°）
  const d5 = triBC(pt(0.8, 1.8), 8.4, 60, 50);
  const Id = incenter(d5.A, d5.B, d5.C).I;
  // 挑錯題（課本 p.171）：圓 O 的三條弦，弦心距不同
  const Oc = pt(4.8, 5.5), Rc = 3.9;
  const chords = [
    { n: 150, d: 1.3, name: '甲' },
    { n: 270, d: 3.3, name: '乙' },
    { n: 30, d: 2.3, name: '丙' },
  ].map((c) => {
    const nx = Math.cos(rad(c.n)), ny = Math.sin(rad(c.n));
    const F = pt(Oc[0] + c.d * nx, Oc[1] + c.d * ny);
    const h = Math.sqrt(Rc * Rc - c.d * c.d);
    return { ...c, F, p: pt(F[0] - ny * h, F[1] + nx * h), q: pt(F[0] + ny * h, F[1] - nx * h) };
  });
  const [ch1, ch2, ch3] = chords;
  const Mv = meet(ch1.p, ch1.q, ch2.p, ch2.q), Nv = meet(ch2.p, ch2.q, ch3.p, ch3.q), Pv = meet(ch3.p, ch3.q, ch1.p, ch1.q);
  const In = incenter(Mv, Nv, Pv).I;
  const angTxt = (T, I, a, b, c) => [ang(T.C, T.B, I, '', a), ang(I, T.B, T.A, '', a), ang(T.A, T.C, I, '', b), ang(I, T.C, T.B, '', b)];
  return lesson(
    'g9-3-2c',
    3,
    '內心的意義與性質',
    '從「遊戲場要和三條道路等距」出發，找出這個點、說明為什麼它存在，認識內心與內切圓，並和外心比較；例 5 求 ∠BIC；挑錯題比較「圓心」和「內心」。',
    ['能說明三角形內心的意義與性質（內切圓）', '能分辨外心與內心的意義與位置', '能利用角平分線與三角形內角和，求與內心有關的角'],
    [
      {
        id: 'c-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起角平分線',
        title: '角平分線上的點，到兩邊等距',
        body: '角平分線上的點到角的兩邊等距離；反過來，角內部到兩邊等距的點在角平分線上。再複習內角和。',
        source: '對應課本 3-2 p.154 學習時光機（IRS 數字為自編）',
        figures: [fig('bisector-review', '課本 p.154 學習時光機：角平分線的性質與判別性質')],
        activity: num(
          'c-retrieve-q',
          '先想起兩個舊工具',
          [
            ['P 在 ∠BAC 的角平分線上，P 到 AB 的距離是 4，P 到 AC 的距離＝？', '4', '4'],
            ['△ABC 中 ∠A＝64°，∠ABC＋∠ACB＝？ 度', '116', '180-64'],
            ['承上，½(∠ABC＋∠ACB)＝？ 度', '58', '(180-64)/2'],
          ],
          '(1) 角平分線上的點到兩邊等距，是 4。(2) 內角和 180°，180°－64°＝116°。(3) 116°÷2＝58°。',
        ),
        notes: '「點到直線的距離」是垂直線段的長，提醒學生不是斜著量。',
      },
      {
        id: 'c-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '遊戲場要蓋在哪裡？',
        body: '三角形公園的遊戲場要和三條道路 AB、BC、AC 的距離都相等。先猜：怎麼找這個位置？',
        source: '對應課本 3-2 p.154 引例（選項為自編）',
        figures: [fig('park', '課本 p.154 三角公園的共融式遊戲場')],
        activity: poll(
          'c-predict-q',
          '遊戲場的位置要怎麼找？',
          ['作三個內角的角平分線，找交點', '作三邊的中垂線，找交點（外心）', '連三個頂點和對邊中點，找交點', '找最長邊的中點'],
          '先看全班的猜法。下一頁拖拖看，自己驗證。',
        ),
        notes: '先公布統計、不公布答案。選外心的同學，追問：外心到什麼等距？',
      },
      {
        id: 'c-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '三條角平分線，交在哪裡？',
        body: '拖橘點 A。看三條角平分線是不是一直交於一點 I，I 到三邊的距離，以及 I 會不會跑出三角形。',
        source: '對應課本 3-2 p.154–155（可拖曳的三角形為自編）',
        interactive: X.inExplore({ x: 3.5, y: 7.5 }),
        activity: manip(
          'c-explore-q',
          '把三角形拖成鈍角三角形，看內心 I 跑到哪裡，再按「送出我的操作」。',
          X.OBTUSE,
          ['Ax', 'Ay'],
          '不管銳角、直角還是鈍角三角形，內心 I 都在三角形裡面，而且到三邊一樣遠。會跑到外面的是外心。',
        ),
        notes: '具體操作（CRA）。和上一堂的外心對照：外心可能在外面，內心一定在裡面。',
      },
      {
        id: 'c-concur',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼一定交於一點',
        title: '兩條角平分線的交點，一定在第三條上',
        body: '和外心的說明一樣的想法，只是工具換成角平分線的性質與判別性質。按「下一步」。',
        source: '對應課本 3-2 p.154 說明（IRS 為自編）',
        figures: [fig('in-proof', '課本 p.154 說明：三內角的角平分線交於一點')],
        interactive: proof({
          figure: [
            ...triBase(T1, fYELLOW, { A: [-0.45, -0.2], B: [0.45, -0.25], C: [0.2, 0.45] }),
            line(T1.A, LA, { color: VIOLET, width: 1.6 }),
            line(T1.C, NC, { color: TEAL, width: 1.6 }),
            line(T1.B, MB, { color: BLUE, width: 1.6, dash: true }),
            dot(T1.I),
            ptName(T1.I, 'I', -0.35, 0.4),
          ],
          rows: [
            { t: 'L（∠A）、N（∠C）交於 I', s: 0, hl: [hi(T1.A, LA, VIOLET, { width: 3 }), hi(T1.C, NC, TEAL, { width: 3 })] },
            { t: S`I 在 L 上 ⇒ ${OL('IP')}＝${OL('IR')}`, s: 1, hl: [hi(T1.I, T1.P, RED), hi(T1.I, T1.R, RED), ...right(T1.P, T1.B, T1.I), ...right(T1.R, T1.A, T1.I), ptName(T1.P, 'P', 0, -0.45, RED), ptName(T1.R, 'R', -0.4, 0.2, RED)] },
            { t: S`I 在 N 上 ⇒ ${OL('IQ')}＝${OL('IR')}`, s: 2, hl: [hi(T1.I, T1.Q, ORANGE), hi(T1.I, T1.R, ORANGE), ...right(T1.Q, T1.C, T1.I), ptName(T1.Q, 'Q', 0.4, 0.1, ORANGE)] },
            { t: S`所以 ${OL('IP')}＝${OL('IQ')}`, s: 3, hl: [hi(T1.I, T1.P, RED), hi(T1.I, T1.Q, RED)] },
            { t: 'I 在 ∠B 的平分線上', s: 4, hl: [hi(T1.B, MB, BLUE, { width: 3.5 })] },
          ],
          captions: ['先作 ∠A、∠C 的角平分線，交於 I', '角平分線性質：I 到 AB、AC 等距', '角平分線性質：I 到 BC、AC 等距', '所以 I 到 AB、BC 也等距', '角平分線判別性質：I 在 ∠B 的平分線上，三線交於一點'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: single(
          'c-concur-q',
          '以 I 為圓心、IP 為半徑畫圓，這個圓和三角形的三邊有什麼關係？',
          ['和三邊都相切', '通過三個頂點', '通過三邊的中點', '和每一邊都交於兩點'],
          0,
          'IP＝IQ＝IR 都是 I 到邊的垂直距離，圓和三邊各只碰一點（切點 P、Q、R），這個圓叫內切圓，I 叫內心（課本 p.155）。',
        ),
        notes: '課本 p.154 說明。和外心的說明對照：都是「兩條交點 ⇒ 用判別性質推出在第三條上」。',
      },
      {
        id: 'c-compare',
        phase: '圖式連結',
        eyebrow: '05 / 外心與內心',
        title: '同一個鈍角三角形的外心和內心',
        body: '同一個鈍角三角形，外心和內心各在哪裡？兩個「心」各到什麼等距？按「下一步」比較。',
        source: '對應課本 3-2 p.155 內心性質①（IRS 為課本 p.168 自我檢核 3、4 改寫）',
        // 三種三角形的內心圖卡畫出內切圓和三邊相切，會回答前頁 c-concur，不放
        figures: [fig('in-key', '課本 p.155 Key point 內心性質①')],
        // 圖形就是題目的三角形：AB＝AC＝30、BC＝48（高 18、r＝8、R＝25，外心在 BC 下方 25－18＝7），比例 k
        interactive: (() => {
          const k = 0.16, cx = 5.2, by = 5.72;
          const T = { A: [cx, by + 18 * k], B: [cx - 24 * k, by], C: [cx + 24 * k, by] };
          const O = [cx, by - 7 * k];
          const I = [cx, by + 8 * k];
          return proof({
            figure: [...triBase(T, fYELLOW, { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] })],
            rows: [
              { t: '外心 O：在外部', s: 0, color: '#b4541a', hl: [circ(O[0], O[1], 25 * k, { color: RED, width: 1.8 }), dot(O, { color: RED }), ptName(O, 'O', 0.4, -0.3, RED), line(O, T.A, { color: RED, width: 1.4, dash: true }), line(O, T.B, { color: RED, width: 1.4, dash: true }), line(O, T.C, { color: RED, width: 1.4, dash: true })] },
              { t: '內心 I：在內部', s: 1, color: '#1d4fa3', hl: [circ(I[0], I[1], 8 * k, { color: BLUE, width: 1.8 }), dot(I, { color: BLUE }), ptName(I, 'I', 0.35, 0.35, BLUE)] },
              { t: 'O 到頂點等距；I 到邊等距', s: 2 },
            ],
            captions: ['外心 O＝外接圓的圓心，鈍角三角形在外部', '內心 I＝內切圓的圓心，一定在內部', '兩個「心」要分清楚：等距的對象不同'],
            top: 9.4,
            gap: 1.9,
            size: 15,
          });
        })(),
        activity: num(
          'c-compare-q',
          '△ABC 的三邊是 30、30、48，外心是 O、內心是 I。已知 I 到 AB 的距離是 8，OA＝25',
          [
            ['I 到 BC 的距離＝？', '8', 'incircle_r(30,30,48)'],
            ['OC＝？', '25', 'circum_R(30,30,48)'],
          ],
          '內心到三「邊」等距：I 到 BC 也是 8（內切圓半徑）。外心到三「頂點」等距：OC＝OA＝25（外接圓半徑）。（課本 p.168 自我檢核 3：內心到三頂點等距的說法是錯的。）',
        ),
        notes: '課本 p.155：找內心只要作兩個角的角平分線；內心一定在三角形內部。',
      },
      {
        id: 'c-ex5',
        phase: '工作範例',
        eyebrow: '06 / 例 5',
        title: '內心與 ∠BIC',
        body: '先自己算：I 是 △ABC 的內心，∠A＝80°，∠BIC 是幾度？提示：BI、CI 是角平分線。',
        source: src(156),
        figures: [fig('ex5', '課本 p.156 例 5')],
        interactive: proof({
          figure: [
            ...triBase(e5, fYELLOW, { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] }),
            line(e5.B, I5, { color: INK, width: 1.6 }),
            line(e5.C, I5, { color: INK, width: 1.6 }),
            ang(e5.B, e5.A, e5.C, '80°', RED),
            dot(I5),
            ptName(I5, 'I', 0, 0.45),
          ],
          rows: [
            { t: S`BI、CI 平分 ${AN('ABC')}、${AN('ACB')}`, s: 0, hl: angTxt(e5, I5, BLUE, ORANGE) },
            { t: S`${AN('1')}＋${AN('2')}＝$\frac{1}{2}$(${AN('ABC')}＋${AN('ACB')})`, s: 1, hl: [ang(e5.C, e5.B, I5, '1', BLUE), ang(I5, e5.C, e5.B, '2', ORANGE)] },
            { t: S`＝$\frac{1}{2}$(180°－80°)＝50°`, s: 2 },
            { t: S`${AN('BIC')}＝180°－50°＝130°`, s: 3, hl: [ang(e5.B, I5, e5.C, '', RED)] },
          ],
          captions: ['I 是內心：BI、CI 是角平分線', '∠1、∠2 各是 ∠ABC、∠ACB 的一半', '∠ABC＋∠ACB＝180°－∠A', '△IBC 的內角和'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('c-ex5-q', '例 5：∠BIC＝？', [['∠BIC＝？ 度', '130', '180-(180-80)/2']], '∠1＋∠2＝½(∠ABC＋∠ACB)＝½(180°－80°)＝50°，∠BIC＝180°－50°＝130°。'),
        notes: `課本 p.156 例 5，教用答案 130°。不需要知道 ∠B、∠C 各是多少，只要兩個的和。${WORKED}`,
      },
      {
        id: 'c-semi',
        phase: '半完成範例',
        eyebrow: '07 / 換你完成最後一步',
        title: '∠A＝50° 時的 ∠BIC',
        body: 'I 是 △ABC 的內心，∠A＝50°。前面的步驟寫好了，完成最後一步。',
        source: srcSelf(156, '自編半完成範例'),
        interactive: proof({
          figure: [
            ...triBase(s5, fYELLOW, { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] }),
            line(s5.B, Is, { color: INK, width: 1.6 }),
            line(s5.C, Is, { color: INK, width: 1.6 }),
            ang(s5.B, s5.A, s5.C, '50°', RED),
            dot(Is),
            ptName(Is, 'I', 0, 0.45),
          ],
          rows: [
            { t: S`${AN('ABC')}＋${AN('ACB')}＝130°`, s: 0, hl: [ang(s5.C, s5.B, s5.A, '', BLUE), ang(s5.A, s5.C, s5.B, '', ORANGE)] },
            { t: S`${AN('IBC')}＋${AN('ICB')}＝65°`, s: 0, hl: [ang(s5.C, s5.B, Is, '', BLUE), ang(Is, s5.C, s5.B, '', ORANGE)] },
            { t: S`${AN('BIC')}＝？`, s: 0, color: RED },
            { t: S`${AN('BIC')}＝115°`, s: 1 },
          ],
          captions: ['已寫好的步驟：內角和、角平分線各取一半。用 △IBC 的內角和，換你算', '答案'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('c-semi-q', '∠BIC＝？', [['∠BIC＝？ 度', '115', '180-(180-50)/2']], '∠IBC＋∠ICB＝65°，∠BIC＝180°－65°＝115°。'),
        notes: '半完成範例。可以追問：∠A 變大，∠BIC 變大還是變小？',
      },
      {
        id: 'c-ex5-practice',
        phase: '隨堂練習',
        eyebrow: '08 / 隨堂練習',
        title: '例 5 隨堂：正著算、倒著算',
        body: '先在課本上寫完再作答。左圖示範 ∠A＝70°；倒著算的示範：∠BIC＝110° 時 ∠A＝40°。',
        source: srcDemo(156),
        figures: [fig('ex5-practice', '課本 p.156 例 5 隨堂練習')],
        interactive: proof({
          figure: [
            ...triBase(d5, fBLUE, { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] }),
            line(d5.B, Id, { color: INK, width: 1.6 }),
            line(d5.C, Id, { color: INK, width: 1.6 }),
            ang(d5.B, d5.A, d5.C, '70°', RED),
            dot(Id),
            ptName(Id, 'I', 0, 0.45),
          ],
          rows: [
            { t: S`${AN('BIC')}＝180°－$\frac{1}{2}$(180°－70°)`, s: 0, hl: [ang(d5.B, Id, d5.C, '', RED)] },
            { t: '＝180°－55°＝125°', s: 1 },
            { t: S`倒著算：${AN('BIC')}＝110°`, s: 2 },
            { t: S`${AN('IBC')}＋${AN('ICB')}＝70°`, s: 3 },
            { t: S`${AN('A')}＝180°－2×70°＝40°`, s: 4 },
          ],
          captions: ['正著算：先求兩底角和的一半', '△IBC 的內角和', '倒著算：已知 ∠BIC', '△IBC 的另外兩角和', '兩倍就是 ∠ABC＋∠ACB，再用內角和'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: num(
          'c-ex5-practice-q',
          '例 5 隨堂',
          [
            ['1. ∠A＝100°，∠BIC＝？ 度', '140', '180-(180-100)/2'],
            ['2. ∠BIC＝150°，∠BAC＝？ 度', '120', '180-2*(180-150)'],
          ],
          '1. ∠BIC＝180°－½(180°－100°)＝140°。2. ∠IBC＋∠ICB＝30°，∠ABC＋∠ACB＝60°，∠BAC＝120°。',
        ),
        notes: `課本 p.156 隨堂，教用答案 1. 140° 2. 120°。${SOLO}`,
      },
      {
        id: 'c-error',
        phase: '錯誤分析',
        eyebrow: '09 / 挑錯題',
        title: '舞臺中心要蓋在哪裡？',
        body: '圓形劇場的三條弦 AB、CD、EF 不一樣長。舞臺中心要到三條弦等距。小翊選圓心 O，小妍選 △MNP 的內心 I。誰對？',
        source: '對應課本 3-2 p.171 挑錯題（題目同課本）',
        figures: [fig('find-error', '課本 p.171 挑錯題')],
        interactive: proof({
          figure: [
            circ(Oc[0], Oc[1], Rc, { color: '#9aa3c0', width: 1.4, dash: true }),
            ...chords.map((c) => line(c.p, c.q, { color: INK, width: 2.4 })),
            ...chords.map((c) => P.lab(c.F, c.name, Math.cos(rad(c.n)) * 0.55, Math.sin(rad(c.n)) * 0.55, { size: 15, color: VIOLET })),
          ],
          rows: [
            { t: '小翊：圓心 O', s: 0, hl: [dot(Oc), ptName(Oc, 'O', -0.4, 0.3), ...chords.map((c) => line(Oc, c.F, { color: BLUE, width: 2.2 }))] },
            { t: 'O 到三弦等距嗎？', s: 1, color: RED, hl: chords.map((c) => hi(Oc, c.F, BLUE, { width: 3.5 })) },
            { t: '小妍：△MNP 的內心 I', s: 0, hl: [line(Mv, Nv, { color: ORANGE, width: 1.4, dash: true }), line(Nv, Pv, { color: ORANGE, width: 1.4, dash: true }), line(Pv, Mv, { color: ORANGE, width: 1.4, dash: true }), ...names({ M: [Mv, -0.4, -0.2], N: [Nv, 0.4, -0.2], P: [Pv, 0, 0.45] }), dot(In, { color: RED }), ptName(In, 'I', 0.35, 0.35, RED)] },
            { t: '內心 I 到三邊等距嗎？', s: 2, color: RED, hl: [...[[Mv, Nv], [Nv, Pv], [Pv, Mv]].map(([a, b]) => hi(In, foot(In, a, b), RED, { width: 2.6 }))] },
          ],
          captions: ['小翊：圓心 O；小妍：延長三弦圍成 △MNP，取內心 I', '弦不一樣長，弦心距一樣嗎？', '內心到三邊等距嗎？'],
          top: 9.6,
          gap: 1.9,
          size: 15,
        }),
        activity: canvas(
          'c-error-q',
          '判斷小翊、小妍的說法是否正確，並說明理由。',
          rubric(
            [
              crit('yi', '小翊', [[0, '判斷錯誤，或只寫對錯沒有理由'], [1, '判斷正確，理由不完整'], [2, '判斷正確，並寫出完整的理由']]),
              crit('yan', '小妍', [[0, '判斷錯誤，或只寫對錯沒有理由'], [1, '判斷正確，理由不完整'], [2, '判斷正確，並寫出完整的理由']]),
            ],
            '小翊錯誤：甲面積＞丙面積＞乙面積，所以 AB＞EF＞CD，弦不相等，弦心距也不相等，圓心 O 到 AB、CD、EF 不等距。小妍正確：I 是 △MNP 的內心，內心到三邊（AB、CD、EF 所在的直線）等距離。',
            '教用版 p.171：小翊錯誤、小妍正確。三弦不等長是題目給的：只寫這句、或只說 I 在三角形裡面，都是 0 分。部分分要提出和「等距」有關的理由（弦長和弦心距的關係，或內心到三邊等距）。',
          ),
        ),
        notes: `課本 p.171 挑錯題（每題 5 分）。弦心距是 2-1 學過的：弦愈長，弦心距愈短。${ERR}`,
      },
      {
        id: 'c-exit',
        phase: '出場券',
        eyebrow: '10 / 出場券',
        title: '外心和內心，怎麼分？',
        body: '用自己的話比較兩個「心」。',
        source: '對應課本 3-2 p.149、p.155 Key point（自編出場券）',
        activity: short(
          'c-exit-q',
          '外心和內心各是哪三條線的交點？各到什麼等距？哪一個可能在三角形外面？在什麼樣的三角形會這樣？',
          rubric(
            [
              crit('def', '意義', [[0, '沒有說明'], [1, '只說對其中一個'], [2, '兩個心的交點與等距對象都說對']]),
              crit('pos', '位置', [[0, '沒有說明'], [1, '說法不完整'], [2, '說出哪一個可能在外面，以及什麼時候']]),
            ],
            '外心：三邊中垂線的交點，到三頂點等距（外接圓圓心），鈍角三角形時在外部。內心：三內角平分線的交點，到三邊等距（內切圓圓心），一定在內部。',
          ),
        ),
      },
      reflect('c-reflect', '我能說明內心的意義，並求和內心有關的角', '自編自評：對應課本 3-2 p.154–156 重點'),
    ],
  );
})();

/* ═════════════════════ 第 4 堂：內心與面積、內切圓半徑 ═════════════════════ */
const lessonD = (() => {
  // 13、14、15 的三角形（預測、例 6、半完成）：B(0,0)、C(14,0)、A(5,12) 縮 0.62 倍
  const k6 = 0.62, o6 = pt(0.8, 1.6);
  const t6 = inFig({ A: pt(o6[0] + 5 * k6, o6[1] + 12 * k6), B: o6, C: pt(o6[0] + 14 * k6, o6[1]) });
  const inBase = (T, fill, off) => [...triBase(T, fill, off), line(T.I, T.A, { color: INK, width: 1.4 }), line(T.I, T.B, { color: INK, width: 1.4 }), line(T.I, T.C, { color: INK, width: 1.4 }), dot(T.I), ptName(T.I, 'I', 0.1, 0.45)];
  const OFF = { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] };
  // 例 6 隨堂示範：∠C＝90°，AB＝13、BC＝12、AC＝5（0.7 倍）
  const d6 = inFig({ B: pt(0.8, 2), C: pt(9.2, 2), A: pt(9.2, 5.5) });
  // 例 7 證明圖
  const t7 = inFig({ A: pt(3, 8.6), B: pt(0.8, 1.8), C: pt(9.2, 1.8) });
  // 例 7 隨堂示範：AB＝AC＝13、BC＝10（0.6 倍）
  const d7 = inFig({ A: pt(4.8, 1.8 + 12 * 0.6), B: pt(4.8 - 3, 1.8), C: pt(4.8 + 3, 1.8) });
  const H7 = pt(4.8, 1.8);
  // 例 8：∠C＝90°，AC＝8、BC＝6（0.9 倍）
  const t8 = inFig({ C: pt(9, 1.6), A: pt(9 - 7.2, 1.6), B: pt(9, 1.6 + 5.4) });
  const P8 = foot(t8.I, t8.A, t8.C), Q8 = foot(t8.I, t8.B, t8.C), R8 = foot(t8.I, t8.A, t8.B);
  // 例 8 隨堂示範：∠B＝90°，AB＝8、BC＝15、AC＝17（0.5 倍）
  const d8 = inFig({ B: pt(9, 2), C: pt(1.5, 2), A: pt(9, 6) });
  // 錯誤分析：兩股 9、12
  const te = inFig({ C: pt(9, 1.6), A: pt(9 - 7.2, 1.6), B: pt(9, 1.6 + 5.4) });
  const rCircle = (T, color = RED) => circ(T.I[0], T.I[1], T.r, { color, width: 1.8 });
  return lesson(
    'g9-3-2d',
    4,
    '內心與面積、內切圓半徑',
    '連接內心和三頂點，用內切圓半徑 r 算面積：例 6 三塊的面積比、例 7 面積與周長的關係、例 8 直角三角形的內切圓半徑。',
    ['能說明並利用內心分成的三塊三角形的面積關係', '能利用面積、周長與內切圓半徑的關係求面積或半徑', '能利用切線段性質求直角三角形的內切圓半徑'],
    [
      {
        id: 'd-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起',
        title: '內心、三角形面積與畢氏定理',
        body: '今天的例題會用到這三件事。先各做一題。',
        source: '對應課本 3-2 p.156–157（IRS 數字為自編）',
        figures: [fig('in-key', '課本 p.155 Key point 內心性質①')],
        activity: num(
          'd-retrieve-q',
          '先想起三件事',
          [
            ['I 是 △ABC 的內心，∠A＝64°，∠BIC＝？ 度', '122', '180-(180-64)/2'],
            ['三角形的底是 14、高是 3，面積＝？', '21', '14*3/2'],
            ['直角三角形斜邊 25、一股 7，另一股＝？', '24', 'sqrt(25**2-7**2)'],
          ],
          '(1) ∠BIC＝180°－½(180°－64°)＝122°。(2) ½×14×3＝21。(3) √(25²－7²)＝24。',
        ),
      },
      {
        id: 'd-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '內心把三角形切成三塊，哪塊最大？',
        body: '△ABC 中 AB＝13、BC＝14、CA＝15，I 是內心。連接 IA、IB、IC，切成三塊。先猜哪一塊面積最大。',
        source: '對應課本 3-2 p.157 例 6（數字與選項為自編）',
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            ...inBase(t6, fYELLOW, OFF),
            P.lab(mid(t6.A, t6.B), '13', -0.5, 0.1, { size: 15 }),
            P.lab(mid(t6.B, t6.C), '14', 0, -0.5, { size: 15 }),
            P.lab(mid(t6.C, t6.A), '15', 0.5, 0.2, { size: 15 }),
          ],
          lines: ['三塊：△AIB、△BIC、△CIA'],
          captions: ['先猜，下一頁揭曉'],
          top: 6,
          size: 16,
        }),
        activity: poll('d-predict-q', '哪一塊面積最大？', ['△CIA', '△AIB', '△BIC', '三塊一樣大'], '先看全班的猜法。下一頁用例 6 說明。'),
        notes: '先公布統計、不公布答案。選「一樣大」的同學可能把內心和重心搞混（重心才是三等分，第 6 堂）。',
      },
      {
        id: 'd-ex6',
        phase: '工作範例',
        eyebrow: '03 / 例 6 面積比',
        title: '三塊的高都是 r',
        body: '例 6 是證明題：說明三塊面積的比等於三邊的比。按「下一步」看推理，再回答預測頁的三角形。',
        source: '對應課本 3-2 p.157 例 6（課本是證明題；IRS 用預測頁的三角形，數字為自編）',
        figures: [fig('ex6', '課本 p.157 例 6'), fig('in-key2', '課本 p.157 Key point 內心性質②')],
        interactive: proof({
          figure: [...inBase(t6, fYELLOW, OFF)],
          rows: [
            { t: '設內切圓半徑 r', s: 0, hl: [rCircle(t6), hi(t6.I, t6.P, RED, { width: 2.6 }), hi(t6.I, t6.Q, RED, { width: 2.6 }), hi(t6.I, t6.R, RED, { width: 2.6 })] },
            { t: S`${TR('AIB')}＝$\frac{1}{2}$×${OL('AB')}×r`, s: 1, hl: [shade([t6.A, t6.I, t6.B], fBLUE), hi(t6.I, t6.P, RED, { width: 2.6 })] },
            { t: S`${TR('BIC')}＝$\frac{1}{2}$×${OL('BC')}×r`, s: 2, hl: [shade([t6.B, t6.I, t6.C], fORANGE), hi(t6.I, t6.Q, RED, { width: 2.6 })] },
            { t: S`${TR('CIA')}＝$\frac{1}{2}$×${OL('CA')}×r`, s: 3, hl: [shade([t6.C, t6.I, t6.A], fTEAL), hi(t6.I, t6.R, RED, { width: 2.6 })] },
            { t: S`面積比＝${OL('AB')}：${OL('BC')}：${OL('CA')}`, s: 4 },
          ],
          captions: ['內心到三邊的距離都是內切圓半徑 r', '△AIB：底 AB、高 r', '△BIC：底 BC、高 r', '△CIA：底 CA、高 r', '高都一樣，面積的比就是底的比'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: single('d-ex6-q', '預測頁的三角形（AB＝13、BC＝14、CA＝15）：△BIC：△CIA：△AIB＝？', ['14：15：13', '13：14：15', '1：1：1', '15：13：14'], 0, '三塊的高都是 r，面積比＝底的比：△BIC：△CIA：△AIB＝BC：CA：AB＝14：15：13。（問的順序和例題的 AB：BC：CA 不同，要先對好每一塊的底。）'),
        notes: `課本 p.157 例 6（證明題）。Key point 內心性質②。${WORKED}`,
      },
      {
        id: 'd-ex6-practice',
        phase: '隨堂練習',
        eyebrow: '04 / 隨堂練習',
        title: '例 6 隨堂：△ABI 的面積',
        body: '先在課本上寫完再作答。左圖示範 ∠C＝90°、AB＝13、BC＝12。',
        source: srcDemo(157),
        figures: [fig('ex6-practice', '課本 p.157 例 6 隨堂練習'), fig('in-key2', '課本 p.157 Key point 內心性質②')],
        interactive: proof({
          figure: [...inBase(d6, fBLUE, { A: [0.4, 0.2], B: [-0.45, -0.2], C: [0.4, -0.35] }), ...right(d6.C, d6.B, d6.A)],
          rows: [
            { t: S`${OL('AC')}＝$\sqrt{13^{2}-12^{2}}$＝5`, s: 0, hl: [hi(d6.A, d6.C, ORANGE)] },
            { t: S`${TR('ABC')}＝$\frac{1}{2}$×5×12＝30`, s: 1, hl: [shade([d6.A, d6.B, d6.C], fORANGE)] },
            { t: S`${TR('ABI')}＝$\frac{13}{13+12+{5}}$×30＝13`, s: 2, hl: [shade([d6.A, d6.B, d6.I], fBLUE)] },
          ],
          captions: ['畢氏定理求第三邊', '直角三角形的面積', '△ABI 占全部的 AB÷周長'],
          top: 9.2,
          gap: 2,
          size: 15,
        }),
        activity: num('d-ex6-practice-q', '例 6 隨堂（∠C＝90°，AB＝10、BC＝8）', [['△ABI 的面積＝？', '10', '10*24/(10+8+6)']], 'AC＝√(10²－8²)＝6，△ABC＝½×6×8＝24，△ABI＝10/(10＋8＋6)×24＝10。'),
        notes: `課本 p.157 隨堂，教用答案 10。${SOLO}`,
      },
      {
        id: 'd-ex7',
        phase: '工作範例',
        eyebrow: '05 / 例 7 面積＝½rs',
        title: '三塊加起來就是整個三角形',
        body: '例 7 是證明題：把三塊的面積加起來。按「下一步」看推理，再算一題。',
        source: '對應課本 3-2 p.158 例 7（課本是證明題；IRS 數字為自編）',
        figures: [fig('ex7', '課本 p.158 例 7'), fig('in-key3', '課本 p.158 Key point 內心性質③')],
        interactive: proof({
          figure: [...inBase(t7, fYELLOW, OFF), rCircle(t7)],
          rows: [
            { t: S`${TR('ABC')}＝三塊相加`, s: 0, hl: [shade([t7.A, t7.I, t7.B], fBLUE), shade([t7.B, t7.I, t7.C], fORANGE), shade([t7.C, t7.I, t7.A], fTEAL)] },
            { t: S`＝$\frac{1}{2}$${OL('AB')}r＋$\frac{1}{2}$${OL('BC')}r＋$\frac{1}{2}$${OL('CA')}r`, s: 1, hl: [hi(t7.I, t7.P, RED, { width: 2.6 }), hi(t7.I, t7.Q, RED, { width: 2.6 }), hi(t7.I, t7.R, RED, { width: 2.6 })] },
            { t: S`＝$\frac{1}{2}$r(${OL('AB')}＋${OL('BC')}＋${OL('CA')})`, s: 2 },
            { t: S`＝$\frac{1}{2}$rs（s 是周長）`, s: 3, hl: [hi(t7.A, t7.B, VIOLET, { width: 3 }), hi(t7.B, t7.C, VIOLET, { width: 3 }), hi(t7.C, t7.A, VIOLET, { width: 3 })] },
          ],
          captions: ['連接 IA、IB、IC，切成三塊', '每一塊的高都是 r', '提出公因數 ½r', '括號裡是周長 s'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('d-ex7-q', '用例 7 的結果算一題', [['三邊 8、15、17 的三角形，周長 40、內切圓半徑 3，面積＝？', '60', 'Rational(1,2)*incircle_r(8,15,17)*40']], '面積＝½×r×s＝½×3×40＝60（也可以用兩股 8、15 驗算：½×8×15＝60）。'),
        notes: `課本 p.158 例 7（證明題）。Key point 內心性質③：面積＝½rs。${WORKED}`,
      },
      {
        id: 'd-semi',
        phase: '半完成範例',
        eyebrow: '06 / 換你完成',
        title: '已知面積和周長，求 r',
        body: '△ABC 中 AB＝13、BC＝14、CA＝15，面積是 84。前面的步驟寫好了，完成最後一步。',
        source: srcSelf(158, '自編半完成範例'),
        interactive: proof({
          figure: [...inBase(t6, fYELLOW, OFF), rCircle(t6)],
          rows: [
            { t: 's＝13＋14＋15＝42', s: 0, hl: [hi(t6.A, t6.B, VIOLET, { width: 3 }), hi(t6.B, t6.C, VIOLET, { width: 3 }), hi(t6.C, t6.A, VIOLET, { width: 3 })] },
            { t: S`84＝$\frac{1}{2}$×r×42`, s: 0 },
            { t: 'r＝？', s: 0, color: RED },
            { t: '84＝21r', s: 1, hl: [hi(t6.I, t6.Q, RED, { width: 3 })] },
          ],
          captions: ['已寫好的步驟：周長、代入面積＝½rs。換你解', '答案'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('d-semi-q', '內切圓半徑 r＝？', [['r＝？', '4', 'solve(Eq(84,Rational(1,2)*r*42),r)[0]']], '84＝21r，r＝4。'),
        notes: '半完成範例：把面積＝½rs 倒過來用。面積 84 是題目給的（不必自己算）。',
      },
      {
        id: 'd-ex7-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 7 隨堂：等腰三角形的內切圓半徑',
        body: '先在課本上寫完再作答。左圖示範 AB＝AC＝13、BC＝10。',
        source: srcDemo(158),
        figures: [fig('ex7-practice', '課本 p.158 例 7 隨堂練習'), fig('in-key3', '課本 p.158 Key point 內心性質③')],
        interactive: proof({
          figure: [...triBase(d7, fBLUE, OFF), rCircle(d7), line(d7.A, H7, { color: INK, width: 1.4, dash: true }), ...right(H7, d7.C, d7.A), ptName(H7, 'H', 0, -0.5)],
          rows: [
            { t: S`${OL('AH')}＝$\sqrt{13^{2}-5^{2}}$＝12`, s: 0, hl: [hi(d7.A, H7, ORANGE)] },
            { t: '面積＝½×10×12＝60', s: 1, hl: [shade([d7.A, d7.B, d7.C], fORANGE)] },
            { t: '周長＝13＋13＋10＝36', s: 2, hl: [hi(d7.A, d7.B, VIOLET, { width: 3 }), hi(d7.B, d7.C, VIOLET, { width: 3 }), hi(d7.C, d7.A, VIOLET, { width: 3 })] },
            { t: S`60＝$\frac{1}{2}$×r×36，r＝$\frac{10}{3}$`, s: 3, hl: [rCircle(d7, RED)] },
          ],
          captions: ['等腰三角形底邊上的高平分底邊', '先求面積', '再求周長', '面積＝½rs'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('d-ex7-practice-q', '例 7 隨堂（AB＝AC＝10、BC＝12）', [['內切圓半徑＝？', '3', '2*(12*8/2)/32']], 'BH＝6，AH＝8，面積＝48，周長＝32，48＝½×r×32，r＝3。'),
        notes: `課本 p.158 隨堂，教用答案 3。${SOLO}`,
      },
      {
        id: 'd-explore',
        phase: '具體操作',
        eyebrow: '08 / 調調看',
        title: '直角三角形：兩股和比斜邊多多少？',
        body: '調整兩股 a、b。同色的切線段一樣長。看「兩股和－斜邊」和內切圓半徑 r 有什麼關係。',
        source: '對應課本 3-2 p.159 例 8（可調整的直角三角形為自編）',
        interactive: X.rightInExplore({ a0: 5, b0: 9 }),
        activity: manip(
          'd-explore-q',
          '調整兩股，讓內切圓半徑 r 剛好是 2，再按「送出我的操作」。',
          'abs(a+b-hypot(a,b)-4)<0.001',
          ['a', 'b'],
          '兩股和－斜邊＝2r。r＝2 時，兩股和比斜邊多 4，例如兩股 6、8（斜邊 10）或 5、12（斜邊 13）。',
        ),
        notes: '具體操作：讓學生先看出「兩股和－斜邊」永遠是 r 的 2 倍，再看例 8 的證明。範圍內的解：(6,8)、(8,6)、(5,12)、(12,5)。',
      },
      {
        id: 'd-ex8',
        phase: '工作範例',
        eyebrow: '09 / 例 8 直角三角形',
        title: '為什麼兩股和＝斜邊＋2r？',
        body: '例 8 是證明題：用正方形 PIQC 和圓的切線段性質。按「下一步」看推理。',
        source: '對應課本 3-2 p.159 例 8（課本是證明題；IRS 選項為自編）',
        figures: [fig('ex8', '課本 p.159 例 8'), fig('right-r-key', '課本 p.159 Key point 直角三角形內切圓的半徑')],
        interactive: proof({
          figure: [
            ...triBase(t8, fYELLOW, { A: [-0.45, -0.25], B: [0.4, 0.3], C: [0.4, -0.35] }),
            ...right(t8.C, t8.A, t8.B),
            rCircle(t8),
            dot(t8.I),
            ptName(t8.I, 'I', -0.35, 0.3),
            ...names({ P: [P8, 0, -0.45], Q: [Q8, 0.4, 0], R: [R8, -0.3, 0.35] }),
          ],
          rows: [
            { t: 'PIQC 是邊長 r 的正方形', s: 0, hl: [shade([P8, t8.I, Q8, t8.C], fVIOLET), hi(t8.I, P8, VIOLET, { width: 3 }), hi(t8.I, Q8, VIOLET, { width: 3 })] },
            { t: S`${OL('CP')}＝${OL('CQ')}＝r`, s: 1, hl: [hi(t8.C, P8, VIOLET, { width: 4 }), hi(t8.C, Q8, VIOLET, { width: 4 })] },
            { t: S`${OL('AP')}＝${OL('AR')}、${OL('BQ')}＝${OL('BR')}`, s: 2, hl: [hi(t8.A, P8, BLUE), hi(t8.A, R8, BLUE), hi(t8.B, Q8, '#16824f'), hi(t8.B, R8, '#16824f')] },
            { t: S`${OL('AC')}＋${OL('BC')}＝${OL('AR')}＋r＋${OL('BR')}＋r`, s: 3 },
            { t: S`＝${OL('AB')}＋2r`, s: 4 },
          ],
          captions: ['三個直角，第四個角也是 90°，又 IP＝IQ＝r', '正方形的兩邊', '圓外一點到圓的兩條切線段等長', '把兩股拆成四段，換成相等的段', 'AR＋BR 就是斜邊 AB'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: single(
          'd-ex8-q',
          '第三行「AP＝AR」的理由是什麼？',
          ['圓外一點到圓的兩條切線段等長', '角平分線上的點到兩邊等距', '外心到三頂點等距', '正方形的四邊等長'],
          0,
          'AP、AR 是從圓外一點 A 到內切圓的兩條切線段，所以等長（課本 p.159 學習時光機：圓的切線段性質）。',
        ),
        notes: `課本 p.159 例 8（證明題）。結論：r＝(兩股和－斜邊)÷2。${WORKED}`,
      },
      {
        id: 'd-ex8-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '例 8 隨堂：直角三角形的內切圓半徑',
        body: '先在課本上寫完再作答。左圖示範 ∠B＝90°、AB＝8、AC＝17。',
        source: srcDemo(159),
        figures: [fig('ex8-practice', '課本 p.159 例 8 隨堂練習')],
        interactive: proof({
          figure: [...triBase(d8, fBLUE, { A: [0.4, 0.2], B: [0.4, -0.35], C: [-0.45, -0.25] }), ...right(d8.B, d8.C, d8.A), rCircle(d8), dot(d8.I), ptName(d8.I, 'I', -0.35, 0.3)],
          rows: [
            { t: S`${OL('BC')}＝$\sqrt{17^{2}-8^{2}}$＝15`, s: 0, hl: [hi(d8.B, d8.C, ORANGE)] },
            { t: S`r＝$\frac{8+15-{17}}{2}$＝3`, s: 1, hl: [hi(d8.I, foot(d8.I, d8.B, d8.C), RED, { width: 3 })] },
          ],
          captions: ['畢氏定理求另一股', '兩股和減斜邊，再除以 2'],
          top: 8.8,
          gap: 2.2,
          size: 15,
        }),
        activity: num('d-ex8-practice-q', '例 8 隨堂（∠B＝90°，AB＝10、AC＝26）', [['內切圓半徑＝？', '4', '(10+sqrt(26**2-10**2)-26)/2']], 'BC＝√(26²－10²)＝24，r＝(10＋24－26)÷2＝4。'),
        notes: `課本 p.159 隨堂，教用答案 4。也可以用面積＝½rs：120＝½×r×60。${SOLO}`,
      },
      {
        id: 'd-error',
        phase: '錯誤分析',
        eyebrow: '11 / 找錯',
        title: '小安的內切圓半徑對嗎？',
        body: '直角三角形兩股是 9、12。小安的寫法如右。找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(159, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(te, fPINK, { A: [-0.45, -0.25], B: [0.4, 0.3], C: [0.4, -0.35] }), ...right(te.C, te.A, te.B), rCircle(te), P.lab(mid(te.A, te.C), '12', 0, -0.5, { size: 15 }), P.lab(mid(te.C, te.B), '9', 0.45, 0, { size: 15 })],
          rows: [
            { t: '小安：', s: 0 },
            { t: '① 斜邊＝√(9²＋12²)＝15', s: 0 },
            { t: '② r＝兩股和－斜邊', s: 0 },
            { t: '③ r＝9＋12－15＝6', s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小安的三行', '找出開始錯的那一行'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: canvas(
          'd-error-q',
          '小安從哪一行開始錯？寫出更正後的式子、理由和內切圓半徑。',
          rubric(
            [
              crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出錯的步驟'], [2, '指出第一個出錯的步驟，並說明出錯的原因']]),
              crit('fix', '更正與理由', [[0, '沒有更正，或更正錯誤'], [1, '寫出正確的更正，但沒有理由'], [2, '寫出正確的關係、理由並算出答案']]),
            ],
            '第②行錯：兩股和＝斜邊＋2r，所以兩股和－斜邊＝2r，r＝(9＋12－15)÷2＝3。小安算出的 6 是 2r（直徑）。',
            '也可以用面積驗算：½×9×12＝54＝½×r×36，r＝3。',
          ),
        ),
        notes: `常見迷思：忘了除以 2。可以請學生用面積＝½rs 驗算。${ERR}`,
      },
      {
        id: 'd-exit',
        phase: '出場券',
        eyebrow: '12 / 出場券',
        title: '內切圓半徑的三種用法',
        body: '用自己的話整理今天的三個性質。',
        source: '對應課本 3-2 p.157–159 Key point（自編出場券）',
        activity: short(
          'd-exit-q',
          '為什麼連接內心和三頂點分成的三塊，面積的比等於三邊的比？知道三角形的面積和周長，怎麼求內切圓半徑？',
          rubric(
            [
              crit('ratio', '面積比', [[0, '沒有說明'], [1, '理由不完整'], [2, '完整說明理由']]),
              crit('r', '求半徑', [[0, '沒有說明'], [1, '方法不完整'], [2, '寫出面積、半徑、周長的關係並說明怎麼解']]),
            ],
            '三塊三角形分別以 AB、BC、CA 為底，高都是內心到邊的距離＝內切圓半徑 r，所以面積比＝底的比。面積＝½×r×周長，所以 r＝2×面積÷周長。',
          ),
        ),
      },
      reflect('d-reflect', '我能用內切圓半徑求面積、面積比和半徑', '自編自評：對應課本 3-2 p.157–159 重點'),
    ],
  );
})();

/* ═════════════════════ 第 5 堂：重心的意義與性質 ═════════════════════ */
/** 重心圖：三中線（D 在 BC、E 在 CA、F 在 AB）與重心 G。 */
const cenFig = (T) => ({ ...T, D: mid(T.B, T.C), E: mid(T.C, T.A), F: mid(T.A, T.B), G: centroid(T.A, T.B, T.C) });
const medians = (T, o = {}) => [
  line(T.A, T.D, { color: o.c1 ?? INK, width: 1.6 }),
  line(T.B, T.E, { color: o.c2 ?? INK, width: 1.6 }),
  line(T.C, T.F, { color: o.c3 ?? INK, width: 1.6 }),
  dot(T.G),
  ptName(T.G, 'G', o.gx ?? 0.4, o.gy ?? 0.35),
];
const lessonE = (() => {
  const T0 = cenFig({ A: pt(1.6, 8.8), B: pt(0.8, 1.6), C: pt(9, 1.6) });
  // 隨堂示範：由三中線 AD＝24、BE＝15、CF＝21 建三角形（邊長＝⅔√(2m₁²＋2m₂²－m₃²)），比例 0.36
  const Tm = (() => {
    const [ma, mb, mc] = [24, 15, 21], k = 0.36;
    const a = (2 / 3) * Math.sqrt(2 * mb * mb + 2 * mc * mc - ma * ma), b = (2 / 3) * Math.sqrt(2 * ma * ma + 2 * mc * mc - mb * mb), c = (2 / 3) * Math.sqrt(2 * ma * ma + 2 * mb * mb - mc * mc);
    const x = (c * c - b * b + a * a) / (2 * a);
    return cenFig({ A: pt(0.8 + x * k, 1.6 + Math.sqrt(c * c - x * x) * k), B: pt(0.8, 1.6), C: pt(0.8 + a * k, 1.6) });
  })();
  const T4 = cenFig({ A: pt(1, 1.6), B: pt(8.8, 1.6), C: pt(6.8, 9.4) });
  // 外心、內心、重心比較用的鈍角三角形
  const Tob = (() => { const A = pt(1.5, 4.9), B = pt(9, 4.9); return { A, B, C: meet(A, onC(A, 1, 35), B, onC(B, 1, 155)) }; })();
  const Oob = circumcenter(Tob.A, Tob.B, Tob.C), Iob = incenter(Tob.A, Tob.B, Tob.C).I, Gob = centroid(Tob.A, Tob.B, Tob.C);
  const Te = cenFig({ A: pt(3.4, 9.2), B: pt(0.8, 1.6), C: pt(9.2, 1.6) });
  const OFF = { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] };
  const DEF = (T) => names({ D: [T.D, 0, -0.5], E: [T.E, 0.45, 0.15], F: [T.F, -0.45, 0.15] });
  return lesson(
    'g9-3-2e',
    5,
    '重心的意義與性質',
    '物體的重心是平衡的位置。用懸吊法找三角形紙板的平衡點，認識中線與重心，再用「兩邊中點連線段」與 AA 相似說明重心在中線上的位置。',
    ['能說出三角形中線與重心的意義，知道重心是平衡點', '能說明重心的意義，以及重心在中線上的位置', '能利用重心在中線上的比例求中線上的長度'],
    [
      {
        id: 'e-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起中點連線與相似',
        title: '兩邊中點連線段、相似三角形',
        body: '今天說明重心時會用到：兩邊中點的連線平行第三邊、長度是一半；相似三角形的對應邊成比例。',
        source: '對應課本 3-2 p.162 學習時光機（IRS 數字為自編）',
        figures: [fig('midpoint-review', '課本 p.162 學習時光機：三角形兩邊中點連線段性質')],
        activity: num(
          'e-retrieve-q',
          '先想起兩個舊工具',
          [
            ['M、N 是 AB、AC 的中點，BC＝26，MN＝？', '13', '26/2'],
            ['△DEG∼△ABG，DE：AB＝1：2，DG＝11，AG＝？', '22', '2*11'],
          ],
          '(1) MN＝½BC＝13。(2) DG：AG＝DE：AB＝1：2，AG＝2×11＝22。',
        ),
      },
      {
        id: 'e-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '筆尖頂在哪裡，紙板才不會掉？',
        body: '小妍用一枝筆頂住筆記本就能平衡。一張均勻的三角形厚紙板，先猜：筆尖要頂在哪一點？',
        source: '對應課本 3-2 p.160 物體的重心（選項為自編）',
        figures: [fig('notebook', '課本 p.160 用筆頂住筆記本'), fig('hang', '課本 p.160 懸吊找重心')],
        activity: poll(
          'e-predict-q',
          '筆尖要頂在哪一點？',
          ['三個頂點和對邊中點連線的交點', '三邊中垂線的交點（外心）', '三內角平分線的交點（內心）', '最長邊的中點'],
          '先看全班的猜法。下一頁拖拖看，自己驗證。',
        ),
        notes: '先公布統計、不公布答案。有附件 9 的話，可以讓學生實際懸吊（課本 p.161 問題探索）。',
      },
      {
        id: 'e-explore',
        phase: '具體操作',
        eyebrow: '03 / 拉拉看',
        title: '三條中線交在 AD 的哪裡？',
        body: '紅點 P 在中線 AD 上（AD 分成 12 格）。拉 k，讓 P 落在三條中線的交點上；再拖 A 換一個三角形試試。',
        source: '對應課本 3-2 p.161 問題探索（可操作的三角形為自編）',
        figures: [fig('explore-steps', '課本 p.161 問題探索：懸吊三次')],
        interactive: X.centroidExplore({ x: 4, y: 8, k0: 4 }),
        activity: manip(
          'e-explore-q',
          '拉 k，讓紅點 P 落在三條中線的交點上，再按「送出我的操作」。',
          'k==8',
          ['k', 'Ax', 'Ay'],
          'P 在第 8 格：AP：PD＝8：4＝2：1。換成別的三角形也是第 8 格，三條中線交點到頂點的距離是到對邊中點的 2 倍。',
        ),
        notes: '具體操作（CRA）：對照課本問題探索 (1)～(4) 的答案都是「是」。追問：拖 A 之後要重新調 k 嗎？（不用，永遠是第 8 格）',
      },
      {
        id: 'e-median',
        phase: '圖式連結',
        eyebrow: '04 / 中線與重心',
        title: '中線：頂點連到對邊中點',
        body: '三角形任一頂點和對邊中點的連線段叫中線。三中線交於一點 G，叫重心；G 到頂點是到對邊中點的 2 倍。',
        source: '對應課本 3-2 p.162（IRS 數字為自編）',
        figures: [fig('median-def', '課本 p.162 中線與重心')],
        interactive: proof({
          figure: [...triBase(T0, 'rgba(22,130,79,.14)', OFF), ...tick(T0.B, T0.D), ...tick(T0.D, T0.C), ...tick(T0.C, T0.E, 2), ...tick(T0.E, T0.A, 2), ...tick(T0.A, T0.F, 3), ...tick(T0.F, T0.B, 3), ...DEF(T0)],
          rows: [
            { t: S`${OL('AD')}、${OL('BE')}、${OL('CF')}：三中線`, s: 0, hl: medians(T0, { c1: VIOLET, c2: BLUE, c3: TEAL }) },
            { t: '交於一點 G：重心', s: 1, hl: [dot(T0.G, { color: RED })] },
            { t: S`${OL('AG')}＝2${OL('GD')}`, s: 2, hl: [hi(T0.A, T0.G, RED), hi(T0.G, T0.D, BLUE)] },
          ],
          captions: ['D、E、F 是三邊的中點（等長記號）', '三中線交於一點，就是重心', '紅色是藍色的 2 倍：AG：GD＝2：1'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num(
          'e-median-q',
          'G 是 △ABC 的重心，中線 AD＝15',
          [
            ['AG＝？', '10', 'Rational(2,3)*15'],
            ['GD＝？', '5', 'Rational(1,3)*15'],
          ],
          'AG：GD＝2：1，AD 分成 3 份，每份 5：AG＝10、GD＝5。',
        ),
        notes: '課本 p.162：「從問題探索可以得到」的兩個結論。下一頁說明為什麼對任意三角形都成立。',
      },
      {
        id: 'e-proof',
        phase: '圖式連結',
        eyebrow: '05 / 為什麼是 2：1',
        title: '中點連線＋相似，說明 2：1',
        body: '兩條中線 AD、BE 交於 G。連接 DE，用兩邊中點連線段的性質與 AA 相似。按「下一步」。',
        source: '對應課本 3-2 p.162 說明（IRS 數字為自編）',
        figures: [fig('centroid-proof', '課本 p.162 說明：三中線交於一點')],
        interactive: proof({
          figure: [
            ...triBase(T4, 'rgba(22,130,79,.14)', { A: [-0.45, -0.2], B: [0.45, -0.25], C: [0.2, 0.45] }),
            line(T4.A, T4.D, { color: INK, width: 1.6 }),
            line(T4.B, T4.E, { color: INK, width: 1.6 }),
            dot(T4.G),
            ptName(T4.G, 'G', 0.1, -0.5),
            ...names({ D: [T4.D, 0.45, 0], E: [T4.E, -0.45, 0.1] }),
          ],
          rows: [
            { t: S`${OL('DE')} // ${OL('AB')}，${OL('DE')}：${OL('AB')}＝1：2`, s: 0, hl: [hi(T4.D, T4.E, ORANGE), hi(T4.A, T4.B, ORANGE)] },
            { t: '內錯角：∠1＝∠2、∠3＝∠4', s: 1, hl: [ang(T4.D, T4.E, T4.G, '1', RED), ang(T4.E, T4.B, T4.A, '2', RED), ang(T4.G, T4.D, T4.E, '3', BLUE), ang(T4.B, T4.A, T4.G, '4', BLUE)] },
            { t: S`${TR('DEG')}∼${TR('ABG')}（AA）`, s: 2, hl: [shade([T4.D, T4.E, T4.G], fORANGE), shade([T4.A, T4.B, T4.G], fBLUE)] },
            { t: S`${OL('DG')}：${OL('AG')}＝1：2，${OL('AG')}＝$\frac{2}{3}$${OL('AD')}`, s: 3, hl: [hi(T4.A, T4.G, RED), hi(T4.G, T4.D, BLUE)] },
            { t: S`${OL('CF')} 也交 ${OL('AD')} 於 $\frac{2}{3}$ 處：同一點`, s: 4, hl: [line(T4.C, T4.F, { color: TEAL, width: 2.4 })] },
          ],
          captions: ['D、E 是兩邊中點：DE 平行 AB 且是它的一半', 'DE // AB，內錯角相等', '兩組角相等，AA 相似', '對應邊成比例：DG 是 AG 的一半', '換成中線 CF，交點也在 AD 的 ⅔ 處，所以三中線交於一點'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: num('e-proof-q', '用這個結論算一題', [['中線 AD＝21，重心 G，DG＝？', '7', 'Rational(1,3)*21']], 'DG：AG＝1：2，DG＝⅓AD＝7。'),
        notes: '課本 p.162 說明。強調第 5 行：交點都在 AD 的 ⅔ 處，所以是同一點。',
      },
      {
        id: 'e-compare',
        phase: '圖式連結',
        eyebrow: '06 / 三個心',
        title: '外心、內心、重心的位置',
        body: '同一個鈍角三角形的外心、內心、重心，各在哪裡？按「下一步」一個一個看。',
        source: '對應課本 3-2 p.163 重心性質①（IRS 為課本 p.168 自我檢核 4 改寫）',
        figures: [fig('centroid-table', '課本 p.163 三種三角形的重心'), fig('centroid-key', '課本 p.163 Key point 重心性質①')],
        interactive: proof({
          figure: [...triBase(Tob, 'rgba(22,130,79,.12)', { A: [-0.45, -0.25], B: [0.45, -0.25], C: [0, 0.45] })],
          rows: [
            { t: '∠C＝120°', s: 0 },
            { t: '外心 O（中垂線）', s: 1, color: '#b4541a', hl: [dot(Oob, { color: RED }), ptName(Oob, 'O', 0.4, -0.3, RED)] },
            { t: '內心 I（角平分線）', s: 2, color: '#1d4fa3', hl: [dot(Iob, { color: BLUE }), ptName(Iob, 'I', -0.3, 0.4, BLUE)] },
            { t: '重心 G（中線）', s: 3, color: '#16824f', hl: [dot(Gob, { color: '#16824f' }), ptName(Gob, 'G', 0.35, 0.35, '#16824f')] },
          ],
          captions: ['∠C 是鈍角：三個「心」各在哪裡？', '鈍角三角形的外心在外部', '內心一定在內部', '重心一定在內部'],
          top: 9.2,
          gap: 2,
          size: 15,
        }),
        activity: single('e-compare-q', '∠C＝120° 的 △ABC，三個「心」哪些在三角形外部？', ['只有外心', '外心和重心', '只有內心', '三個都在內部'], 0, '鈍角三角形的外心在外部；內心、重心一定在內部（課本 p.168 自我檢核 4）。'),
        notes: '課本 p.163：找重心只要作兩條中線；重心一定在內部。',
      },
      {
        id: 'e-ex',
        phase: '工作範例',
        eyebrow: '07 / 工作範例',
        title: '由 AG 求 GD 和中線長',
        body: '先自己算：G 是 △ABC 的重心，AG＝56。GD、AD 各是多少？',
        source: srcSelf(163, '自編工作範例，對應重心性質①'),
        interactive: proof({
          figure: [...triBase(Te, 'rgba(22,130,79,.14)', OFF), line(Te.A, Te.D, { color: INK, width: 1.6 }), dot(Te.G), ptName(Te.G, 'G', 0.4, 0.2), ...names({ D: [Te.D, 0, -0.5] }), P.lab(mid(Te.A, Te.G), '56', 0.45, 0.1, { size: 15, color: RED })],
          rows: [
            { t: S`${OL('AG')}：${OL('GD')}＝2：1`, s: 0, hl: [hi(Te.A, Te.G, RED), hi(Te.G, Te.D, BLUE)] },
            { t: S`${OL('GD')}＝$\frac{1}{2}$${OL('AG')}＝28`, s: 1, hl: [hi(Te.G, Te.D, BLUE)] },
            { t: S`${OL('AD')}＝56＋28＝84`, s: 2, hl: [hi(Te.A, Te.D, VIOLET, { width: 3 })] },
          ],
          captions: ['重心把中線分成 2：1', 'GD 是 AG 的一半', '中線＝兩段相加'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num(
          'e-ex-q',
          'G 是重心，AG＝56',
          [
            ['GD＝？', '28', '56/2'],
            ['AD＝？', '84', '56+56/2'],
          ],
          'AG：GD＝2：1，GD＝28，AD＝84（也可以用 AG＝⅔AD）。',
        ),
        notes: WORKED,
      },
      {
        id: 'e-semi',
        phase: '半完成範例',
        eyebrow: '08 / 換你完成',
        title: '由 CG 求 GF 和中線 CF',
        body: 'G 是重心，CG＝34。步驟寫好了，把兩個「？」算出來。',
        source: srcSelf(163, '自編半完成範例'),
        interactive: proof({
          figure: [...triBase(Te, 'rgba(22,130,79,.14)', OFF), line(Te.C, Te.F, { color: INK, width: 1.6 }), dot(Te.G), ptName(Te.G, 'G', 0.1, 0.45), ...names({ F: [Te.F, -0.45, 0.1] })],
          rows: [
            { t: S`${OL('CG')}：${OL('GF')}＝2：1`, s: 0, hl: [hi(Te.C, Te.G, RED), hi(Te.G, Te.F, BLUE)] },
            { t: S`${OL('GF')}＝$\frac{1}{2}$×34＝？`, s: 0, color: RED },
            { t: S`${OL('CF')}＝34＋${OL('GF')}＝？`, s: 0, color: RED },
            { t: S`${OL('GF')}＝17，${OL('CF')}＝51`, s: 1 },
          ],
          captions: ['已寫好的步驟：把兩個「？」算出來', '答案'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'e-semi-q',
          'G 是重心，CG＝34',
          [
            ['GF＝？', '17', '34/2'],
            ['CF＝？', '51', '34+34/2'],
          ],
          'GF＝½CG＝17，CF＝CG＋GF＝51。',
        ),
        notes: '半完成範例：已完成的步驟在公布前就看得到，只留兩個「？」。',
      },
      {
        id: 'e-practice',
        phase: '隨堂練習',
        eyebrow: '09 / 隨堂練習',
        title: '隨堂：三段加起來',
        body: '先在課本上寫完再作答。左圖示範 AD＝24、BE＝15、CF＝21。',
        source: srcDemo(163),
        figures: [fig('centroid-practice', '課本 p.163 隨堂練習')],
        interactive: proof({
          figure: [...triBase(Tm, fBLUE, OFF), ...medians(Tm), ...DEF(Tm)],
          rows: [
            { t: S`${OL('AG')}＋${OL('BG')}＋${OL('CG')}`, s: 0, hl: [hi(Tm.A, Tm.G, RED), hi(Tm.B, Tm.G, RED), hi(Tm.C, Tm.G, RED)] },
            { t: S`＝$\frac{2}{3}$(${OL('AD')}＋${OL('BE')}＋${OL('CF')})`, s: 1 },
            { t: S`＝$\frac{2}{3}$×(24＋15＋21)＝40`, s: 2 },
          ],
          captions: ['三段都是從頂點到重心', '每一段都是所在中線的 ⅔', '提出 ⅔ 再相加'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('e-practice-q', '隨堂（AD＝18、BE＝12、CF＝15）', [['AG＋BG＋CG＝？', '30', 'Rational(2,3)*(18+12+15)']], 'AG＋BG＋CG＝⅔(18＋12＋15)＝⅔×45＝30。'),
        notes: `課本 p.163 隨堂，教用答案 30。${SOLO}`,
      },
      {
        id: 'e-error',
        phase: '錯誤分析',
        eyebrow: '10 / 找錯',
        title: '小翔的 AG 對嗎？',
        body: 'G 是 △ABC 的重心，中線 AD＝18。小翔的寫法如右。找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(163, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(Te, 'rgba(22,130,79,.14)', OFF), line(Te.A, Te.D, { color: INK, width: 1.6 }), dot(Te.G), ptName(Te.G, 'G', 0.4, 0.2), ...names({ D: [Te.D, 0, -0.5] })],
          rows: [
            { t: '小翔：', s: 0 },
            { t: S`① G 在中線 ${OL('AD')} 上`, s: 0 },
            { t: S`② G 是 ${OL('AD')} 的中點`, s: 0 },
            { t: S`③ ${OL('AG')}＝$\frac{1}{2}$×18＝9`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小翔的三行', '找出開始錯的那一行'],
          top: 9.4,
          gap: 1.7,
          size: 15,
        }),
        activity: canvas(
          'e-error-q',
          '小翔從哪一行開始錯？寫出更正後的式子、理由和 AG 的長。',
          rubric(
            [
              crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出錯的步驟'], [2, '指出第一個出錯的步驟，並說明出錯的原因']]),
              crit('fix', '更正與理由', [[0, '沒有更正，或更正錯誤'], [1, '寫出正確的更正，但沒有理由'], [2, '寫出重心分中線的比、理由並算出答案']]),
            ],
            '第②行錯：重心不是中線的中點，AG：GD＝2：1，AG＝⅔AD＝⅔×18＝12。',
            '寫 AG＝2GD、GD＝6 再得 AG＝12 也給滿分。',
          ),
        ),
        notes: `常見迷思：以為重心在中線的正中間（或把 2：1 記成 1：2）。${ERR}`,
      },
      {
        id: 'e-exit',
        phase: '出場券',
        eyebrow: '11 / 出場券',
        title: '三個心，一張表',
        body: '用自己的話整理外心、內心、重心。',
        source: '對應課本 3-2 p.149、155、163 Key point（自編出場券）',
        activity: short(
          'e-exit-q',
          '外心、內心、重心各是哪三條線的交點？各有什麼性質（等距或比例）？哪些一定在三角形內部？',
          rubric(
            [
              crit('def', '交點', [[0, '沒有說明'], [1, '說對一到兩個'], [2, '三個心的交點都說對']]),
              crit('prop', '性質與位置', [[0, '沒有說明'], [1, '說對部分'], [2, '三個心的性質與位置都說對']]),
            ],
            '外心：三邊中垂線的交點，到三頂點等距，可能在外部。內心：三內角平分線的交點，到三邊等距，一定在內部。重心：三中線的交點，把中線分成 2：1（頂點那段是 2），一定在內部。',
          ),
        ),
      },
      reflect('e-reflect', '我能說明重心的意義，並用 2：1 求中線上的長度', '自編自評：對應課本 3-2 p.160–163 重點'),
    ],
  );
})();

/* ═════════════════════ 第 6 堂：重心與面積、應用 ═════════════════════ */
const lessonF = (() => {
  const T0 = cenFig({ A: pt(2.4, 9), B: pt(0.8, 1.6), C: pt(9.2, 1.6) });
  const OFF = { A: [0, 0.45], B: [-0.45, -0.25], C: [0.45, -0.25] };
  const DEF = (T) => names({ D: [T.D, 0, -0.5], E: [T.E, 0.45, 0.15], F: [T.F, -0.45, 0.15] });
  // 例 9 證明圖：A 左、B 右、C 上
  const T9 = cenFig({ A: pt(1, 1.8), B: pt(9, 1.8), C: pt(6, 9.4) });
  // 例 10：∠B＝90°，AB＝8、BC＝6（0.9 倍）；D 是 BC 中點、E 是 AB 中點
  const T10 = cenFig({ A: pt(1.6, 1.8), B: pt(8.8, 1.8), C: pt(8.8, 7.2) });
  // 例 10 隨堂示範：AB＝AC＝13、BC＝10（0.6 倍）
  const d10 = cenFig({ A: pt(4.8, 1.8 + 12 * 0.6), B: pt(1.8, 1.8), C: pt(7.8, 1.8) });
  // 例 11：平行四邊形
  const pg = (() => {
    const A = pt(2.6, 7), B = pt(0.8, 2.2), C = pt(7, 2.2), D = pt(8.8, 7);
    const O = mid(A, C), E = mid(B, C);
    return { A, B, C, D, O, E, G: meet(A, E, B, D) };
  })();
  // 例 11 隨堂示範：E 是 CD 中點
  const pd = (() => {
    const A = pt(2.6, 7), B = pt(0.8, 2.2), C = pt(7, 2.2), D = pt(8.8, 7);
    const O = mid(A, C), E = mid(C, D);
    return { A, B, C, D, O, E, G: meet(A, E, B, D) };
  })();
  // 例 12：∠B＝90°，AC＝24（取 AB＝12，0.35 倍）
  const T12 = cenFig({ B: pt(9, 1.8), C: pt(9 - Math.sqrt(24 * 24 - 144) * 0.35, 1.8), A: pt(9, 1.8 + 12 * 0.35) });
  const pgBase = (q, fill) => [
    poly([q.A, q.B, q.C, q.D], fill),
    line(q.A, q.C, { color: INK, width: 1.4 }),
    line(q.B, q.D, { color: INK, width: 1.4 }),
    line(q.A, q.E, { color: INK, width: 1.6 }),
    ...names({ A: [q.A, -0.3, 0.4], B: [q.B, -0.4, -0.3], C: [q.C, 0.3, -0.35], D: [q.D, 0.4, 0.3] }),
    dot(q.O),
    dot(q.G),
  ];
  return lesson(
    'g9-3-2f',
    6,
    '重心與面積、應用',
    '重心和面積：連接重心與頂點、畫出三中線後各塊面積的關係（例 9），應用到直角三角形、等腰三角形與平行四邊形（例 10～12）。最後用重點整理與自我檢核複習整個 3-2。',
    ['能說明重心分割三角形後各塊面積的關係', '能在直角三角形、等腰三角形與平行四邊形中找出重心，求長度與面積', '能整合外心、內心、重心的性質判斷敘述的對錯'],
    [
      {
        id: 'f-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起',
        title: '重心 2：1、等底同高',
        body: '今天會用到上一堂的 2：1，和「底相等、高相同的三角形面積相等」。',
        source: '對應課本 3-2 p.163–164（IRS 數字為自編）',
        activity: num(
          'f-retrieve-q',
          '先想起兩件事',
          [
            ['G 是重心，中線 BE＝27，BG＝？', '18', 'Rational(2,3)*27'],
            ['D 在 BC 上且 BD＝CD，△ABD 面積 15，△ACD 面積＝？', '15', '15'],
          ],
          '(1) BG＝⅔×27＝18。(2) △ABD、△ACD 的底 BD＝CD、高都是 A 到 BC 的距離，面積相等，是 15。',
        ),
      },
      {
        id: 'f-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '重心連三頂點，哪一塊最大？',
        body: 'G 是重心，連接 GA、GB、GC，三角形被分成三塊。這個三角形三邊都不一樣長。先猜哪一塊最大。',
        source: '對應課本 3-2 p.164 例 9（選項為自編）',
        interactive: V.figSteps({
          view: VIEW,
          figure: [...triBase(T0, 'rgba(22,130,79,.14)', OFF), line(T0.G, T0.A, { width: 1.6 }), line(T0.G, T0.B, { width: 1.6 }), line(T0.G, T0.C, { width: 1.6 }), dot(T0.G), ptName(T0.G, 'G', 0.4, 0.3)],
          lines: ['三塊：△ABG、△BCG、△ACG'],
          captions: ['先猜，下一頁說明'],
          top: 6,
          size: 16,
        }),
        // 預測頁不設正解（只看全班的猜法）：公布後不會給出例 9 IRS 的答案
        activity: { id: 'f-predict-q', type: 'single', prompt: '哪一塊面積最大？', options: ['三塊一樣大', '對著最長邊的那一塊', '對著最短邊的那一塊', '要看三角形的形狀才知道'], explanation: '先看全班的猜法。下一頁用「等底同高」自己找出答案。' },
        notes: '只公布統計（本題不設正解）。答案是三塊一樣大，下一頁例 9 說明；和上一堂的內心面積比（三邊的比）對照。',
      },
      {
        id: 'f-ex9',
        phase: '工作範例',
        eyebrow: '03 / 例 9 面積三等分',
        title: '等底同高，相減',
        body: '例 9 是證明題：延長 CG 交 AB 於 F（CF 是中線）。按「下一步」看推理，再算一題。',
        source: '對應課本 3-2 p.164 例 9（課本是證明題；IRS 數字為自編）',
        figures: [fig('ex9', '課本 p.164 例 9')],
        interactive: proof({
          figure: [
            ...triBase(T9, 'rgba(22,130,79,.14)', { A: [-0.45, -0.2], B: [0.45, -0.25], C: [0, 0.45] }),
            line(T9.G, T9.A, { width: 1.6 }),
            line(T9.G, T9.B, { width: 1.6 }),
            line(T9.C, T9.F, { width: 1.4, dash: true }),
            dot(T9.G),
            ptName(T9.G, 'G', 0.4, 0.25),
            ptName(T9.F, 'F', 0, -0.5),
          ],
          rows: [
            { t: S`${OL('AF')}＝${OL('BF')}（CF 是中線）`, s: 0, hl: [...tick(T9.A, T9.F, 1, { color: RED }), ...tick(T9.F, T9.B, 1, { color: RED })] },
            { t: S`${TR('ACF')}＝${TR('BCF')}（等底同高）①`, s: 1, hl: [shade([T9.A, T9.C, T9.F], fBLUE), shade([T9.B, T9.C, T9.F], fORANGE)] },
            { t: S`${TR('AGF')}＝${TR('BGF')} ②`, s: 2, hl: [shade([T9.A, T9.G, T9.F], fVIOLET), shade([T9.B, T9.G, T9.F], fVIOLET)] },
            { t: S`①－②：${TR('ACG')}＝${TR('BCG')}`, s: 3, hl: [shade([T9.A, T9.C, T9.G], fBLUE), shade([T9.B, T9.C, T9.G], fORANGE)] },
            { t: S`同理 ${TR('BCG')}＝${TR('ABG')}`, s: 4 },
          ],
          captions: ['F 是 AB 的中點', '大的兩塊：底 AF＝BF、高相同', '小的兩塊：也是等底同高', '大減小，剩下的兩塊面積相等', '換一條中線，三塊都相等'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: num('f-ex9-q', '用例 9 的結果算一題', [['△ABC 面積 36，G 是重心，△ABG 面積＝？', '12', '36/3']], '重心和三頂點的連線把面積三等分：△ABG＝⅓×36＝12。'),
        notes: `課本 p.164 例 9（證明題）。${WORKED}`,
      },
      {
        id: 'f-ex9-practice',
        phase: '隨堂練習',
        eyebrow: '04 / 隨堂練習',
        title: '例 9 隨堂：△GBD 占幾分之幾？',
        body: '課本是證明題，這裡改成填答。左圖示範另一小塊 △GCE。',
        source: '對應課本 3-2 p.164 隨堂（課本是證明題，這裡改成填數值；左圖示範為自編）',
        figures: [fig('ex9-practice-fig', '課本 p.164 例 9 隨堂附圖')],
        interactive: proof({
          figure: [...triBase(T0, fBLUE, OFF), ...medians(T0), ...DEF(T0)],
          rows: [
            { t: S`${TR('GCA')}＝$\frac{1}{3}$${TR('ABC')}`, s: 0, hl: [shade([T0.G, T0.C, T0.A], fORANGE)] },
            { t: S`${OL('CE')}＝${OL('EA')}：${TR('GCE')}＝$\frac{1}{2}$${TR('GCA')}`, s: 1, hl: [shade([T0.G, T0.C, T0.E], fTEAL)] },
            { t: S`${TR('GCE')}＝$\frac{1}{6}$${TR('ABC')}`, s: 2 },
          ],
          captions: ['例 9：三等分', '等底同高，再分一半', '所以三中線把面積六等分'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('f-ex9-practice-q', '例 9 隨堂（G 是重心）', [['△GBD 面積是 △ABC 面積的幾分之幾？（填分數或等值算式都可以）', '1/6', 'Rational(1,3)*Rational(1,2)']], '△GBC＝⅓△ABC，BD＝½BC，△GBD＝½△GBC＝⅙△ABC。'),
        notes: `課本 p.164 隨堂（證明題），教用說明：△GBC＝⅓△ABC，又 BD＝½BC，△GBD＝⅙△ABC。${SOLO}`,
      },
      {
        id: 'f-explore',
        phase: '具體操作',
        eyebrow: '05 / 拖拖看',
        title: '三中線把三角形切成六塊',
        body: '拖橘點 A。三中線把三角形切成六塊，看每一塊的面積。讓每一小塊的面積剛好是 4。',
        source: '對應課本 3-2 p.164 重心性質②（可拖曳的三角形為自編）',
        interactive: X.sixExplore({ x: 3.5, y: 6.5 }),
        activity: manip(
          'f-explore-q',
          '拖 A，讓每一小塊的面積剛好是 4，再按「送出我的操作」。',
          `abs((Ay-${X.BY})*${X.CX - X.BX}/2/6-4)<0.001`,
          ['Ax', 'Ay'],
          '每一小塊是全部的 1/6，所以 △ABC 要是 24：底 BC 長 8，高要是 6。A 左右移動，面積不變，六塊還是一樣大。',
        ),
        notes: '具體操作：A 只要高度對了，左右怎麼拖都可以，追問為什麼（底和高沒變）。',
      },
      {
        id: 'f-ex10',
        phase: '工作範例',
        eyebrow: '06 / 例 10',
        title: '直角三角形中的重心與面積',
        body: '先自己算：直角 △ABC 中 ∠B＝90°，G 是中線 AD、CE 的交點，AB＝8、AC＝10。△ACG 的面積是多少？',
        source: src(165),
        figures: [fig('ex10', '課本 p.165 例 10')],
        interactive: proof({
          figure: [
            ...triBase(T10, 'rgba(22,130,79,.14)', { A: [-0.45, -0.25], B: [0.4, -0.35], C: [0.4, 0.3] }),
            ...right(T10.B, T10.A, T10.C),
            line(T10.A, T10.D, { width: 1.6 }),
            line(T10.C, T10.F, { width: 1.6 }),
            dot(T10.G),
            ptName(T10.G, 'G', 0.1, 0.45),
            ...names({ D: [T10.D, 0.45, 0], E: [T10.F, 0, -0.5] }),
          ],
          rows: [
            { t: S`${OL('BC')}＝$\sqrt{10^{2}-8^{2}}$＝6`, s: 0, hl: [hi(T10.B, T10.C, ORANGE)] },
            { t: S`${TR('ABC')}＝$\frac{1}{2}$×6×8＝24`, s: 1, hl: [shade([T10.A, T10.B, T10.C], fORANGE)] },
            { t: 'G 是兩中線的交點：重心', s: 2, hl: [dot(T10.G, { color: RED })] },
            { t: S`${TR('ACG')}＝$\frac{1}{3}$×24＝8`, s: 3, hl: [shade([T10.A, T10.C, T10.G], fBLUE)] },
          ],
          captions: ['畢氏定理求另一股', '直角三角形的面積', '兩條中線的交點就是重心', '重心和頂點的連線把面積三等分'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('f-ex10-q', '例 10：△ACG 面積＝？', [['△ACG 面積＝？', '8', '(sqrt(10**2-8**2)*8/2)/3']], 'BC＝6，△ABC＝24，G 是重心，△ACG＝⅓×24＝8。'),
        notes: `課本 p.165 例 10，教用答案 8。${WORKED}`,
      },
      {
        id: 'f-ex10-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 10 隨堂：△AGE 的面積',
        body: '先在課本上寫完再作答。左圖示範 AB＝AC＝13、BC＝10。',
        source: srcDemo(165),
        figures: [fig('ex10-practice', '課本 p.165 例 10 隨堂練習')],
        interactive: proof({
          figure: [...triBase(d10, fBLUE, OFF), line(d10.A, d10.D, { width: 1.6 }), line(d10.B, d10.E, { width: 1.6 }), ...right(d10.D, d10.C, d10.A), dot(d10.G), ptName(d10.G, 'G', -0.4, 0.3), ...names({ D: [d10.D, 0, -0.5], E: [d10.E, 0.45, 0.1] })],
          rows: [
            { t: S`${OL('AD')}＝$\sqrt{13^{2}-5^{2}}$＝12`, s: 0, hl: [hi(d10.A, d10.D, ORANGE)] },
            { t: S`${TR('ABC')}＝$\frac{1}{2}$×10×12＝60`, s: 1, hl: [shade([d10.A, d10.B, d10.C], fORANGE)] },
            { t: S`${TR('AGE')}＝$\frac{1}{6}$×60＝10`, s: 2, hl: [shade([d10.A, d10.G, d10.E], fBLUE)] },
          ],
          captions: ['等腰三角形底邊上的中線也是高', '先求整個面積', '三中線把面積六等分，△AGE 是其中一塊'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('f-ex10-practice-q', '例 10 隨堂（AB＝AC＝5、BC＝6）', [['△AGE 面積＝？', '2', '(6*4/2)/6']], 'BD＝3，AD⊥BC，由畢氏定理 AD 長 4，△ABC＝12，△AGE＝⅙×12＝2。'),
        notes: `課本 p.165 隨堂，教用答案 2。${SOLO}`,
      },
      {
        id: 'f-ex11',
        phase: '半完成範例',
        eyebrow: '08 / 例 11 平行四邊形',
        title: '平行四邊形裡找重心',
        body: '例 11：平行四邊形 ABCD 的對角線交於 O，E 是 BC 中點，AE、BD 交於 G，OG＝5。前面的步驟寫好了，完成兩個「？」。',
        source: '對應課本 3-2 p.166 例 11（題目同課本，改成半完成範例）',
        figures: [fig('ex11', '課本 p.166 例 11')],
        interactive: proof({
          figure: [...pgBase(pg, 'rgba(22,130,79,.14)'), ptName(pg.O, 'O', 0.1, 0.45), ptName(pg.G, 'G', -0.35, 0.4), ptName(pg.E, 'E', 0, -0.5)],
          rows: [
            { t: S`O 是 ${OL('AC')} 中點、E 是 ${OL('BC')} 中點`, s: 0, hl: [shade([pg.A, pg.B, pg.C], fBLUE)] },
            { t: S`G 是 ${TR('ABC')} 的重心`, s: 0 },
            { t: S`${OL('BG')}＝2${OL('OG')}＝10，${OL('BO')}＝15`, s: 0, hl: [hi(pg.B, pg.G, RED), hi(pg.G, pg.O, BLUE)] },
            { t: S`(1) ${OL('BD')}＝2${OL('BO')}＝？`, s: 0, color: RED },
            { t: S`(2) ${TR('AGO')} 占 ${TR('ABC')} 的幾分之幾？再換成平行四邊形`, s: 0, color: RED, hl: [shade([pg.A, pg.G, pg.O], fORANGE)] },
            { t: S`BD 是 30；$\frac{1}{6}\times\frac{1}{2}=\frac{1}{12}$`, s: 1 },
          ],
          captions: ['已寫好的步驟（平行四邊形的對角線互相平分）：把兩個「？」算出來', '答案'],
          top: 10.2,
          gap: 1.6,
          size: 15,
        }),
        activity: num(
          'f-ex11-q',
          '例 11（OG＝5）',
          [
            ['(1) BD＝？', '30', '2*(2*5+5)'],
            ['(2) △AGO 面積是平行四邊形 ABCD 面積的幾分之幾？（填分數或等值算式都可以）', '1/12', 'Rational(1,6)*Rational(1,2)'],
          ],
          '(1) BG＝10，BO＝15，BD＝30。(2) △AGO＝⅙△ABC，△ABC＝½ 平行四邊形，所以是 1/12。',
        ),
        notes: '課本 p.166 例 11，教用答案 (1) 30 (2) 1/12。半完成範例：已完成的步驟在公布前就看得到。',
      },
      {
        id: 'f-ex11-practice',
        phase: '隨堂練習',
        eyebrow: '09 / 隨堂練習',
        title: '例 11 隨堂：由 △GDE 求平行四邊形',
        body: '先在課本上寫完再作答。左圖示範 E 是 CD 中點、△GDE＝7。',
        source: srcDemo(166),
        figures: [fig('ex11-practice', '課本 p.166 例 11 隨堂練習')],
        interactive: proof({
          figure: [...pgBase(pd, fBLUE), ptName(pd.O, 'O', 0, -0.5), ptName(pd.G, 'G', 0, 0.45), ptName(pd.E, 'E', 0.45, 0)],
          rows: [
            { t: S`G 是 ${TR('ACD')} 的重心`, s: 0, hl: [shade([pd.A, pd.C, pd.D], fORANGE)] },
            { t: S`${TR('ACD')}＝6×7＝42`, s: 1, hl: [shade([pd.G, pd.D, pd.E], fBLUE)] },
            { t: '平行四邊形＝2×42＝84', s: 2 },
          ],
          captions: ['O 是 AC 中點、E 是 CD 中點：DO、AE 是 △ACD 的中線', '△GDE 是六等分的一塊', '對角線把平行四邊形分成兩個全等三角形'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('f-ex11-practice-q', '例 11 隨堂（△GDE＝3）', [['平行四邊形 ABCD 的面積＝？', '36', '2*6*3']], 'G 是 △ACD 的重心，△ACD＝6×3＝18，平行四邊形＝2×18＝36。'),
        notes: `課本 p.166 隨堂，教用答案 36。${SOLO}`,
      },
      {
        id: 'f-ex12',
        phase: '工作範例',
        eyebrow: '10 / 例 12',
        title: '直角三角形：重心＋外心',
        body: '先自己算：G 是直角 △ABC（∠B＝90°）的重心，由 B 經 G 延長，交 AC 於 E，AC＝24。EG 是多少？提示：E 也是外心。',
        source: src(167),
        figures: [fig('ex12', '課本 p.167 例 12')],
        interactive: proof({
          figure: [
            ...triBase(T12, 'rgba(22,130,79,.14)', { A: [0.35, 0.3], B: [0.4, -0.35], C: [-0.45, -0.25] }),
            ...right(T12.B, T12.C, T12.A),
            line(T12.A, T12.D, { width: 1.6 }),
            line(T12.B, T12.E, { width: 1.6 }),
            dot(T12.G),
            ptName(T12.G, 'G', 0.15, 0.45),
            ...names({ D: [T12.D, 0, -0.5], E: [T12.E, -0.2, 0.45] }),
          ],
          rows: [
            { t: S`E 是 ${OL('AC')} 中點，${OL('EG')}＝$\frac{1}{3}$${OL('EB')}`, s: 0, hl: [hi(T12.E, T12.G, RED), hi(T12.G, T12.B, BLUE)] },
            { t: '斜邊中點 E 是外心', s: 1, hl: [circ(T12.E[0], T12.E[1], dist(T12.E, T12.A), { color: RED, width: 1.6 })] },
            { t: S`${OL('EB')}＝${OL('EA')}＝$\frac{1}{2}$×24＝12`, s: 2, hl: [hi(T12.E, T12.B, ORANGE), hi(T12.E, T12.A, ORANGE)] },
            { t: S`${OL('EG')}＝$\frac{1}{3}$×12＝4`, s: 3 },
          ],
          captions: ['BE 是中線，G 把它分成 2：1', '直角三角形斜邊的中點是外心', '外心到三頂點等距', '重心性質'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('f-ex12-q', '例 12：EG＝？', [['EG＝？', '4', '24/2/3']], 'E 是斜邊 AC 的中點（外心），EB＝½AC＝12，EG＝⅓EB＝4。'),
        notes: `課本 p.167 例 12，教用答案 4。外心（S-9-8）與重心（S-9-10）綜合。${WORKED}`,
      },
      {
        id: 'f-ex12-practice',
        phase: '隨堂練習',
        eyebrow: '11 / 隨堂練習',
        title: '例 12 隨堂：倒過來求斜邊',
        body: '三組數字分開看：課本隨堂 EG＝5（寫在課本上）；左圖示範 EG＝3；IRS 作答用 EG＝16。',
        source: srcDemo(167),
        figures: [fig('ex12-practice', '課本 p.167 例 12 隨堂練習')],
        interactive: proof({
          figure: [
            ...triBase(T12, fBLUE, { A: [0.35, 0.3], B: [0.4, -0.35], C: [-0.45, -0.25] }),
            ...right(T12.B, T12.C, T12.A),
            line(T12.B, T12.E, { width: 1.6 }),
            dot(T12.G),
            ptName(T12.G, 'G', 0.15, 0.45),
            ...names({ E: [T12.E, -0.2, 0.45] }),
          ],
          rows: [
            { t: S`${OL('EB')}＝3${OL('EG')}＝9`, s: 0, hl: [hi(T12.E, T12.B, ORANGE)] },
            { t: S`E 是外心：${OL('EA')}＝${OL('EC')}＝${OL('EB')}`, s: 1 },
            { t: S`${OL('AC')}＝2×9＝18`, s: 2, hl: [hi(T12.A, T12.C, RED)] },
          ],
          captions: ['EG 是中線 EB 的 ⅓', '斜邊中點到三頂點等距', '斜邊是 EB 的 2 倍'],
          top: 9,
          gap: 2,
          size: 15,
        }),
        activity: num('f-ex12-practice-q', '換一組數字：直角 △ABC（∠B＝90°）的重心 G，由 B 經 G 延長交 AC 於 E，EG＝16', [['AC＝？', '96', '2*3*16']], 'EB＝3EG＝48，E 是外心，AC＝2EB＝96。'),
        notes: `課本 p.167 隨堂（EG＝5，教用答案 30）在課本上寫。例 11 公布時已寫出 OG＝5、BD＝30（同樣是 ×6），所以 IRS 換成 EG＝16。${SOLO}`,
      },
      {
        id: 'f-error',
        phase: '錯誤分析',
        eyebrow: '12 / 找錯',
        title: '小晴的面積對嗎？',
        body: 'G 是 △ABC 的重心，中線 BE 交 AC 於 E，△AGE 的面積是 5。小晴的寫法如右。找出錯在哪一行並更正。',
        source: srcSelf(164, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(T0, fPINK, OFF), ...medians(T0), ...DEF(T0), shade([T0.A, T0.G, T0.E], fORANGE)],
          rows: [
            { t: '小晴：', s: 0 },
            { t: S`① G 是重心`, s: 0 },
            { t: S`② ${TR('AGE')}＝$\frac{1}{3}$${TR('ABC')}`, s: 0 },
            { t: S`③ ${TR('ABC')}＝3×5＝15`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小晴的三行', '找出開始錯的那一行'],
          top: 9.4,
          gap: 1.7,
          size: 15,
        }),
        activity: canvas(
          'f-error-q',
          '小晴從哪一行開始錯？寫出更正後的式子、理由和 △ABC 的面積。',
          rubric(
            [
              crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出錯的步驟'], [2, '指出第一個出錯的步驟，並說明出錯的原因']]),
              crit('fix', '更正與理由', [[0, '沒有更正，或更正錯誤'], [1, '寫出正確的更正，但沒有理由'], [2, '寫出正確的面積關係、理由並算出答案']]),
            ],
            '第②行錯：△AGE 是三中線分成的六塊之一，△AGE＝⅙△ABC（三等分的是 △ABG、△BCG、△ACG）。△ABC＝6×5＝30。',
            '寫「△AGE＝½△AGC＝½×⅓△ABC」也給滿分。',
          ),
        ),
        notes: `常見迷思：三等分和六等分搞混。${ERR}`,
      },
      {
        id: 'f-check',
        phase: '出場券',
        eyebrow: '13 / 自我檢核',
        title: '3-2 自我檢核：哪些說法正確？',
        body: '課本 p.168 自我檢核的五個說法（課本第 2 項是 6、8、10，半徑 5；IRS 改用 9、12、15）。選出所有正確的。',
        source: '對應課本 3-2 p.168 自我檢核（題目同課本，改成複選）',
        figures: [fig('selfcheck', '課本 p.168 自我檢核')],
        activity: multiple(
          'f-check-q',
          '下列哪些說法正確？（可複選）',
          ['△ABC 中 ∠A＝100°，則外心在 △ABC 內部', 'AB＝9、BC＝12、AC＝15，則 △ABC 的外接圓半徑為 7.5', '三角形的內心到三頂點等距離', '不論是何種三角形，內心、重心一定在三角形內部', 'G 是 △ABC 的重心，則 AG＝BG＝CG'],
          [1, 3],
          '「∠A＝100° 外心在內部」錯：鈍角三角形的外心在外部。「外接圓半徑為 7.5」對：9²＋12²＝15²，直角三角形外接圓半徑＝斜邊的一半＝7.5。「內心到三頂點等距」錯：內心到三邊等距。「內心、重心一定在內部」對。「AG＝BG＝CG」錯：正三角形時才相等。',
        ),
        notes: '課本 p.168 自我檢核教用答案（課本順序）：1 否 2 是 3 否 4 是 5 否。學生端選項會洗牌，解析用敘述開頭對應，不用題號。',
      },
      {
        id: 'f-reflect',
        ...reflect('f-reflect', '我能分辨三個心的性質，並用重心求長度與面積', '自編自評：對應課本 3-2 p.164–168 重點'),
      },
    ],
  );
})();

const LESSONS = [lessonA, lessonB, lessonC, lessonD, lessonE, lessonF];
// 教師批改提醒：依 g9-3-2-rubrics.json 的給分舉例補上（g9-3-2-rubriccheck.py 檢查公開等級、舉例、批改提醒一致）
{
  const SAMPLES = JSON.parse(readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'g9-3-2-rubrics.json'), 'utf8'));
  for (const l of LESSONS) for (const s of l.slides) {
    const a = s.activity;
    if (!a?.rubric || !SAMPLES[a.id]) continue;
    const label = Object.fromEntries(a.rubric.criteria.map((c) => [c.id, c.label]));
    const ex = SAMPLES[a.id].map((x) => `${label[x.crit]}：「${x.answer}」${x.score} 分${x.why ? `（${x.why}）` : ''}`).join('；');
    a.rubric.graderNotes = `${a.rubric.graderNotes ? a.rubric.graderNotes + ' ' : ''}給分舉例：${ex}。`;
  }
}

// 只用課本原題：隨堂的數值題只放課本原題（換數字題的示範在左圖），這裡確認題數。
textbookOnly(LESSONS, {
  'a-ex1-practice-q': 3,
  'b-ex2-practice-q': 2,
  'c-ex5-practice-q': 2,
});

// 有正解的單選／複選：學生端照原順序顯示，正解不可都在第一項。用題目 ID 決定的固定位移（穩定、可重製），正解索引跟著換。
for (const l of LESSONS)
  for (const s of l.slides) {
    const a = s.activity;
    if (!a || !['single', 'multiple'].includes(a.type) || !a.correct?.length) continue;
    const n = a.options.length;
    const k = [...a.id].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 9973, 7) % n;
    const at = (i) => (i + k) % n; // 原第 i 項 → 新位置
    const opts = Array(n);
    a.options.forEach((o, i) => (opts[at(i)] = o));
    a.options = opts;
    a.correct = a.correct.map(at).sort((x, y) => x - y);
  }
{
  const firsts = LESSONS.flatMap((l) => l.slides).filter((s) => s.activity?.type === 'single' && s.activity.correct?.length).map((s) => s.activity.correct[0]);
  if (new Set(firsts).size < 3) throw new Error(`單選正解位置太集中：${firsts}`);
}

// 手機上圖會縮小、字級不變：逐步算式的分數用 \tfrac（較矮）。
for (const l of LESSONS)
  for (const s of l.slides) for (const sh of s.interactive?.shapes ?? []) if (sh.type === 'text' && sh.step !== undefined) sh.text = sh.text.replaceAll(S`\frac`, S`\tfrac`).replaceAll(S`\dfrac`, S`\tfrac`).replaceAll(S`\ttfrac`, S`\tfrac`);

for (const l of LESSONS) {
  const ids = l.slides.map((s) => s.activity?.id).filter(Boolean);
  if (new Set(ids).size !== ids.length) throw new Error(`${l.id} 的 IRS 題目 ID 重複`);
  const sids = l.slides.map((s) => s.id);
  if (new Set(sids).size !== sids.length) throw new Error(`${l.id} 的頁面 ID 重複`);
  // 運算式長度上限（shared/expr.ts MAX_LENGTH 400）
  for (const s of l.slides) {
    const it = s.interactive;
    if (!it) continue;
    const exprs = [...(it.readouts ?? []).map((r) => r.expr), ...it.shapes.flatMap((sh) => [sh.x, sh.y, sh.r, sh.show, ...(sh.points ?? []).flat()]), s.activity?.check].filter((e) => typeof e === 'string');
    for (const e of exprs) if (e.length > 400) throw new Error(`${s.id} 的運算式太長（${e.length}）：${e.slice(0, 80)}…`);
  }
}

for (const l of LESSONS) {
  const file = join(root, 'content/lessons', `${l.id}.json`);
  await writeFile(file, JSON.stringify(l, null, 2) + '\n');
  console.log(`寫入 ${file}（${l.slides.length} 頁）`);
}
await writeFile(join(root, 'scripts/lessons-src/g9-3-2-checks.json'), JSON.stringify(checks, null, 1) + '\n');
console.log(`待核算 ${checks.length} 筆 → python -X utf8 scripts/lessons-src/g9-3-2-check.py`);
