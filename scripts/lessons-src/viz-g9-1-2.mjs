// 九上 1-2 比例線段：具體操作頁（拖曳平行線、頂點）與例題圖的座標工具。
// 版面：座標 x 0–20、y 0–11（aspect equal）；左邊 x 0.5–9.5 放圖，右邊放讀數與逐行算式。
// 圖形條件一律跟著操作值算，不寫死正解；manipulate 的 check 只在伺服器（學生收不到）。
import { C, G } from './viz.mjs';
import { VIEW, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET } from './viz-g9-3-1.mjs';

const S = String.raw;
const RED = C.red, BLUE = C.blue, ORANGE = C.orange, TEAL = C.teal, VIOLET = C.violet, INK = C.ink;
const r2 = (v) => Math.round(v * 100) / 100;

/* ───────────── 例題圖：由題目數據建座標，再整體縮放放進框 ───────────── */
/** 三邊 BC＝a、CA＝b、AB＝c → B(0,0)、C(a,0)、A 在上方（先確認三角形存在）。 */
export function triSides(a, b, c) {
  if (!(a + b > c && b + c > a && c + a > b)) throw new Error(`三邊 ${a}、${b}、${c} 不能成三角形`);
  const x = (c * c - b * b + a * a) / (2 * a);
  return { A: [x, Math.sqrt(c * c - x * x)], B: [0, 0], C: [a, 0] };
}
export const lerpP = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
export const distP = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]);
/** 把一組點（原始單位）等比例縮放、平移放進框 [x0, y0, x1, y1]；回傳新的點與縮放倍率 k。 */
export function place(pts, box = [0.7, 0.9, 9.3, 10]) {
  const all = Object.values(pts);
  const xs = all.map((p) => p[0]), ys = all.map((p) => p[1]);
  const [x0, y0, x1, y1] = box;
  const w = Math.max(...xs) - Math.min(...xs) || 1, h = Math.max(...ys) - Math.min(...ys) || 1;
  const k = Math.min((x1 - x0) / w, (y1 - y0) / h);
  const ox = x0 + ((x1 - x0) - k * w) / 2 - k * Math.min(...xs);
  const oy = y0 + ((y1 - y0) - k * h) / 2 - k * Math.min(...ys);
  const out = {};
  for (const [n, p] of Object.entries(pts)) out[n] = [r2(ox + k * p[0]), r2(oy + k * p[1])];
  return { P: out, k };
}

/* ───────────── 具體操作 1：同高三角形的面積比（1-2(1)） ───────────── */
// B(1,2)、C(10,2)；A 只能左右移動（高固定 6.5）、D 在 BC 上左右移動。
export function areaExplore() {
  const H = 6.5, BY = 2;
  const A = ['Ax', BY + H], D = ['Dx', BY];
  return {
    view: VIEW,
    points: [
      { id: 'A', x: 4, y: BY + H, snap: 0.5, lock: 'x', minX: 0.5, maxX: 10.5, color: '#ff7a45' },
      { id: 'D', x: 7, y: BY, snap: 0.5, lock: 'x', minX: 1.5, maxX: 9.5, color: '#2f80ed' },
    ],
    shapes: [
      G.seg([0.2, BY], [10.8, BY], { color: '#c3c8da', width: 1.2, dash: true }),
      { type: 'polygon', points: [A, [1, BY], D], fill: fBLUE, color: INK, width: 2 },
      { type: 'polygon', points: [A, D, [10, BY]], fill: fORANGE, color: INK, width: 2 },
      G.seg(A, ['Ax', BY], { color: VIOLET, width: 1.6, dash: true }),
      G.lab('Ax+0.45', BY + H / 2, 'h', { size: 16, color: VIOLET }),
      G.lab('Ax', BY + H + 0.5, 'A', { size: 17 }),
      G.lab(0.6, BY - 0.45, 'B', { size: 17 }),
      G.lab(10.4, BY - 0.45, 'C', { size: 17 }),
      G.lab('Dx', BY - 0.55, 'D', { size: 17, color: '#1d4fa3' }),
      G.lab(15, 9.8, '兩個三角形的高都是 h ＝ 6.5', { size: 15, color: '#5a3fd6' }),
      G.lab(15, 8.4, S`$\overline{BD}$ ＝ {Dx-1}，$\overline{DC}$ ＝ {10-Dx}`, { size: 16 }),
      G.lab(15, 7, S`$\triangle ABD$ 面積 ＝ {(Dx-1)*${H}/2}`, { size: 16, color: '#1d4fa3' }),
      G.lab(15, 5.8, S`$\triangle ADC$ 面積 ＝ {(10-Dx)*${H}/2}`, { size: 16, color: '#b4541a' }),
      G.lab(15, 4.2, S`面積的比值 ＝ {round((Dx-1)/(10-Dx)*100)/100}`, { size: 16 }),
      G.lab(15, 3, S`$\overline{BD}\div\overline{DC}$ ＝ {round((Dx-1)/(10-Dx)*100)/100}`, { size: 16 }),
    ],
    readouts: [
      { label: '△ABD 面積', expr: `(Dx-1)*${H}/2`, digits: 2 },
      { label: '△ADC 面積', expr: `(10-Dx)*${H}/2`, digits: 2 },
      { label: 'BD ÷ DC', expr: '(Dx-1)/(10-Dx)', digits: 2 },
    ],
    caption: '拖橘點 A（只能左右移動）和藍點 D（在 BC 上移動），比較兩塊面積和兩段底邊',
  };
}

/* ───────────── 具體操作 2：拖曳平行線（1-2(1)(2)） ───────────── */
// B(1,1.5)、C(10,1.5)；A 在 y＝9.5 上左右移動；左邊的綠點上下拖，帶動平行 BC 的直線（y＝Py），交 AB、AC 於 D、E。
const AY = 9.5, BY2 = 1.5, HH = AY - BY2;
export const T_PAR = `(${AY}-Py)/${HH}`; // AD：AB
export function parallelExplore({ mode = 'sides', A = 3.5, P = 5.5 } = {}) {
  const t = T_PAR, u = `(Py-${BY2})/${HH}`;
  const D = [`1+(Ax-1)*${u}`, 'Py'], E = [`10+(Ax-10)*${u}`, 'Py'];
  const AB = `hypot(Ax-1,${HH})`, AC = `hypot(Ax-10,${HH})`;
  const fmt = (e) => `{round((${e})*100)/100}`;
  const common = [
    { type: 'polygon', points: [['Ax', AY], [1, BY2], [10, BY2]], fill: fYELLOW, color: INK, width: 2.2 },
    G.seg([0.2, 'Py'], [10.8, 'Py'], { color: TEAL, width: 1.2, dash: true }),
    G.seg(D, E, { color: TEAL, width: 3.2 }),
    G.lab('Ax', AY + 0.5, 'A', { size: 17 }),
    G.lab(0.6, BY2 - 0.45, 'B', { size: 17 }),
    G.lab(10.4, BY2 - 0.45, 'C', { size: 17 }),
    G.lab(`1+(Ax-1)*${u}-0.5`, 'Py+0.3', 'D', { size: 17, color: '#0f766e' }),
    G.lab(`10+(Ax-10)*${u}+0.5`, 'Py+0.3', 'E', { size: 17, color: '#0f766e' }),
  ];
  const sides = [
    G.seg(['Ax', AY], D, { color: BLUE, width: 4.5 }),
    G.seg(D, [1, BY2], { color: ORANGE, width: 4.5 }),
    G.seg(['Ax', AY], E, { color: BLUE, width: 4.5 }),
    G.seg(E, [10, BY2], { color: ORANGE, width: 4.5 }),
    G.lab(15, 9.8, S`$\overline{DE}\,/\!/\,\overline{BC}$（綠線一直平行底邊）`, { size: 15, color: '#0f766e' }),
    G.lab(15, 8.5, S`$\overline{AD}$ ＝ ${fmt(`${AB}*${t}`)}，$\overline{DB}$ ＝ ${fmt(`${AB}*${u}`)}`, { size: 15 }),
    G.lab(15, 7.4, S`$\overline{AE}$ ＝ ${fmt(`${AC}*${t}`)}，$\overline{EC}$ ＝ ${fmt(`${AC}*${u}`)}`, { size: 15 }),
    G.lab(15, 5.9, S`$\overline{AD}\div\overline{DB}$ ＝ ${fmt(`(${AB}*${t})/(${AB}*${u})`)}`, { size: 17, color: '#1d4fa3' }),
    G.lab(15, 4.7, S`$\overline{AE}\div\overline{EC}$ ＝ ${fmt(`(${AC}*${t})/(${AC}*${u})`)}`, { size: 17, color: '#1d4fa3' }),
  ];
  const lens = [
    G.seg(['Ax', AY], D, { color: BLUE, width: 4.5 }),
    G.seg(D, [1, BY2], { color: ORANGE, width: 4.5 }),
    G.lab(15, 9.8, S`$\overline{DE}\,/\!/\,\overline{BC}$，$\overline{BC}$ ＝ 9`, { size: 15, color: '#0f766e' }),
    G.lab(15, 8.5, S`$\overline{DE}$ ＝ ${fmt(`9*${t}`)}`, { size: 16, color: '#0f766e' }),
    G.lab(15, 7.2, S`$\overline{DE}\div\overline{BC}$ ＝ ${fmt(t)}`, { size: 17, color: '#0f766e' }),
    G.lab(15, 5.8, S`$\overline{AD}\div\overline{AB}$ ＝ ${fmt(`(${AB}*${t})/${AB}`)}`, { size: 17, color: '#1d4fa3' }),
    G.lab(15, 4.4, S`$\overline{AD}\div\overline{DB}$ ＝ ${fmt(`(${AB}*${t})/(${AB}*${u})`)}`, { size: 17, color: '#b4541a' }),
  ];
  return {
    view: VIEW,
    points: [
      { id: 'A', x: A, y: AY, snap: 0.5, lock: 'x', minX: 2, maxX: 9, color: '#ff7a45' },
      { id: 'P', x: 0.3, y: P, snap: 0.5, lock: 'y', minY: 2.5, maxY: 8.5, color: '#12a39a' },
    ],
    shapes: [...common, ...(mode === 'sides' ? sides : lens)],
    readouts:
      mode === 'sides'
        ? [
            { label: 'AD ÷ DB', expr: `(${AB}*${t})/(${AB}*${u})`, digits: 2 },
            { label: 'AE ÷ EC', expr: `(${AC}*${t})/(${AC}*${u})`, digits: 2 },
          ]
        : [
            { label: 'DE ÷ BC', expr: t, digits: 2 },
            { label: 'AD ÷ AB', expr: t, digits: 2 },
            { label: 'AD ÷ DB', expr: `(${t})/(${u})`, digits: 2 },
          ],
    caption: mode === 'sides' ? '上下拖綠點移動平行線，左右拖橘點 A 換一個三角形，比較兩邊被截成的比' : '上下拖綠點移動平行線，比較 DE÷BC、AD÷AB、AD÷DB 三個比值',
  };
}

/* ───────────── 具體操作 3：截比例線段判斷平行（1-2(2)） ───────────── */
// A(4,9.5)、B(1,1.5)、C(10,1.5)；AB 切成 10 份，D 固定在 AD：DB＝4：6；E 在 AC 上，滑桿 e＝AE 占 AC 的幾成（1～9）。
export function converseExplore() {
  const A = [4, 9.5], B = [1, 1.5], Cc = [10, 1.5];
  const D = lerpP(A, B, 0.4).map(r2);
  const E = ['4+6*k/10', '9.5-8*k/10'];
  const ticksAC = Array.from({ length: 9 }, (_, i) => {
    const p = lerpP(A, Cc, (i + 1) / 10).map(r2);
    return G.seg([p[0] - 0.2, p[1] - 0.15], [p[0] + 0.2, p[1] + 0.15], { color: '#8b93b3', width: 1.2 });
  });
  const ticksAB = Array.from({ length: 9 }, (_, i) => {
    const p = lerpP(A, B, (i + 1) / 10).map(r2);
    return G.seg([p[0] - 0.2, p[1] + 0.07], [p[0] + 0.2, p[1] - 0.07], { color: '#8b93b3', width: 1.2 });
  });
  return {
    view: VIEW,
    params: [{ id: 'k', label: 'E 的位置（AE 占 AC 的幾成）', min: 1, max: 9, step: 1, value: 7 }],
    shapes: [
      { type: 'polygon', points: [A, B, Cc], fill: fYELLOW, color: INK, width: 2.2 },
      ...ticksAB,
      ...ticksAC,
      G.seg(D, E, { color: VIOLET, width: 3.2 }),
      { type: 'point', x: D[0], y: D[1], color: INK },
      { type: 'point', x: E[0], y: E[1], color: VIOLET },
      G.lab(A[0], A[1] + 0.5, 'A', { size: 17 }),
      G.lab(0.6, 1.05, 'B', { size: 17 }),
      G.lab(10.4, 1.05, 'C', { size: 17 }),
      G.lab(D[0] - 0.5, D[1] + 0.2, 'D', { size: 17 }),
      G.lab('4+6*k/10+0.5', '9.5-8*k/10+0.2', 'E', { size: 17, color: '#5a3fd6' }),
      G.lab(15, 9.6, S`$\overline{AD}：\overline{DB}$ ＝ 4：6`, { size: 17 }),
      G.lab(15, 8.3, S`$\overline{AE}：\overline{EC}$ ＝ {k}：{10-k}`, { size: 17, color: '#5a3fd6' }),
      { ...G.lab(15, 6.6, S`$\overline{DE}$ 平行 $\overline{BC}$`, { size: 18, color: '#16824f' }), show: `abs((9.5-8*k/10)-${D[1]})<0.001` },
      { ...G.lab(15, 6.6, S`$\overline{DE}$ 不平行 $\overline{BC}$`, { size: 18, color: '#b4541a' }), show: `abs((9.5-8*k/10)-${D[1]})>=0.001` },
      G.lab(15, 5.2, S`$\overline{AD}÷\overline{DB}$ ＝ {round(4/6*100)/100}，$\overline{AE}÷\overline{EC}$ ＝ {round(k/(10-k)*100)/100}`, { size: 15 }),
    ],
    readouts: [{ label: 'AE：EC', expr: 'k/(10-k)', digits: 2 }],
    caption: '刻度把 AB、AC 各切成 10 等分。D 固定，調 E 的位置，比較兩邊的分段比，看什麼時候 DE 會平行 BC',
  };
}

/* ───────────── 具體操作 4：兩邊中點連線（1-2(3)） ───────────── */
export function midExplore() {
  const A = ['Ax', 'Ay'], B = [1, 1.5], Cc = ['Cx', 1.5];
  const D = ['(Ax+1)/2', '(Ay+1.5)/2'], E = ['(Ax+Cx)/2', '(Ay+1.5)/2'];
  return {
    view: VIEW,
    points: [
      { id: 'A', x: 4, y: 8.5, snap: 0.5, minX: 0, maxX: 10.5, minY: 4, maxY: 10, color: '#ff7a45' },
      { id: 'C', x: 8, y: 1.5, snap: 0.5, lock: 'x', minX: 5, maxX: 10.5, color: '#2f80ed' },
    ],
    shapes: [
      { type: 'polygon', points: [A, B, Cc], fill: fORANGE, color: INK, width: 2.2 },
      G.seg(D, E, { color: VIOLET, width: 3.4 }),
      G.seg(B, Cc, { color: BLUE, width: 3.4 }),
      { type: 'point', x: D[0], y: D[1], color: VIOLET },
      { type: 'point', x: E[0], y: E[1], color: VIOLET },
      G.lab('Ax', 'Ay+0.5', 'A', { size: 17 }),
      G.lab(0.6, 1.05, 'B', { size: 17 }),
      G.lab('Cx+0.4', 1.05, 'C', { size: 17 }),
      G.lab('(Ax+1)/2-0.55', '(Ay+1.5)/2', 'D', { size: 17, color: '#5a3fd6' }),
      G.lab('(Ax+Cx)/2+0.55', '(Ay+1.5)/2', 'E', { size: 17, color: '#5a3fd6' }),
      G.lab(15, 9.6, 'D、E 是兩邊的中點', { size: 16 }),
      G.lab(15, 8.2, S`$\overline{BC}$ ＝ {Cx-1}`, { size: 17, color: '#1d4fa3' }),
      G.lab(15, 7, S`$\overline{DE}$ ＝ {round((Cx-1)/2*100)/100}`, { size: 17, color: '#5a3fd6' }),
      G.lab(15, 5.6, S`$\overline{AD}$ ＝ {round(hypot(Ax-1,Ay-1.5)/2*100)/100}，$\overline{AE}$ ＝ {round(hypot(Ax-Cx,Ay-1.5)/2*100)/100}`, { size: 15 }),
    ],
    readouts: [
      { label: 'BC', expr: 'Cx-1', digits: 2 },
      { label: 'DE', expr: 'hypot((Cx-1)/2,0)', digits: 2 },
    ],
    caption: '拖橘點 A 到任何地方、左右拖藍點 C 改變底邊，觀察兩邊中點的連線 DE',
  };
}

/* ───────────── 具體操作 5：三平行線截兩直線（1-2(4)） ───────────── */
// L1：y＝9.5、L3：y＝2；L2 由左邊綠點上下拖（y＝Ly）。M1 過 A(2.5,9.5)、C(4.5,2)；M2 過 D(Dx,9.5)（可左右拖）、F(9.5,2)。
export function transExplore() {
  const y1 = 9.5, y3 = 2, gap = y1 - y3;
  const u = `(${y1}-Ly)/${gap}`;
  const B = [`2.5+2*${u}`, 'Ly'], E = [`Dx+(9.5-Dx)*${u}`, 'Ly'];
  const M1 = `hypot(2,${gap})`, M2 = `hypot(9.5-Dx,${gap})`;
  const fmt = (e) => `{round((${e})*100)/100}`;
  return {
    view: VIEW,
    points: [
      { id: 'L', x: 0.3, y: 5, snap: 0.5, lock: 'y', minY: 3, maxY: 8.5, color: '#12a39a' },
      { id: 'D', x: 6.5, y: y1, snap: 0.5, lock: 'x', minX: 5.5, maxX: 11, color: '#ff7a45' },
    ],
    shapes: [
      G.seg([0.2, y1], [12, y1], { color: INK, width: 1.8 }),
      G.seg([0.2, 'Ly'], [12, 'Ly'], { color: TEAL, width: 1.8 }),
      G.seg([0.2, y3], [12, y3], { color: INK, width: 1.8 }),
      G.lab(12.5, y1, '$L_1$', { size: 15 }),
      G.lab(12.5, 'Ly', '$L_2$', { size: 15, color: '#0f766e' }),
      G.lab(12.5, y3, '$L_3$', { size: 15 }),
      G.seg([2.5, y1], B, { color: BLUE, width: 4.5 }),
      G.seg(B, [4.5, y3], { color: ORANGE, width: 4.5 }),
      G.seg(['Dx', y1], E, { color: BLUE, width: 4.5 }),
      G.seg(E, [9.5, y3], { color: ORANGE, width: 4.5 }),
      G.lab(2.1, y1 + 0.45, 'A', { size: 16 }),
      G.lab(`2.5+2*${u}-0.5`, 'Ly+0.35', 'B', { size: 16 }),
      G.lab(4.1, y3 - 0.45, 'C', { size: 16 }),
      G.lab('Dx', y1 + 0.5, 'D', { size: 16 }),
      G.lab(`Dx+(9.5-Dx)*${u}+0.5`, 'Ly+0.35', 'E', { size: 16 }),
      G.lab(9.9, y3 - 0.45, 'F', { size: 16 }),
      G.lab(4.9, 0.9, '$M_1$', { size: 14 }),
      G.lab(9.9, 0.9, '$M_2$', { size: 14 }),
      G.lab(16.3, 9.4, S`$\overline{AB}\div\overline{BC}$ ＝ ${fmt(`(${M1}*${u})/(${M1}*(1-${u}))`)}`, { size: 16, color: '#1d4fa3' }),
      G.lab(16.3, 8, S`$\overline{DE}\div\overline{EF}$ ＝ ${fmt(`(${M2}*${u})/(${M2}*(1-${u}))`)}`, { size: 16, color: '#1d4fa3' }),
      G.lab(16.3, 6.4, S`$\overline{AB}$ ＝ ${fmt(`${M1}*${u}`)}，$\overline{BC}$ ＝ ${fmt(`${M1}*(1-${u})`)}`, { size: 14 }),
      G.lab(16.3, 5.3, S`$\overline{DE}$ ＝ ${fmt(`${M2}*${u}`)}，$\overline{EF}$ ＝ ${fmt(`${M2}*(1-${u})`)}`, { size: 14 }),
    ],
    readouts: [
      { label: 'AB ÷ BC', expr: `(${M1}*${u})/(${M1}*(1-${u}))`, digits: 2 },
      { label: 'DE ÷ EF', expr: `(${M2}*${u})/(${M2}*(1-${u}))`, digits: 2 },
    ],
    caption: '上下拖綠點移動中間的平行線 L₂，左右拖橘點 D 改變截線 M₂ 的斜度',
  };
}
