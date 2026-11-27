// 九上 3-2 三角形的外心、內心與重心：可拖曳頂點的具體操作頁與例題圖的零件。
// 版面：座標 x 0–20、y 0–11（aspect equal）。B、C 固定在 (1, 1.5)、(9, 1.5)，只拖 A（橘點）：
// 一個點就能拖出銳角、直角、鈍角三角形，運算式也短（引擎單一運算式上限 400 字）。
// 圖形條件（show）一律跟著操作值算（用內積判斷角的種類），不寫死正解的座標。
import { C, G } from './viz.mjs';
import { VIEW, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK } from './viz-g9-3-1.mjs';

const S = String.raw;
export const BX = 1, BY = 1.5, CX = 9, CY = 1.5;
const A = ['Ax', 'Ay'];
const B = [BX, BY];
const Cc = [CX, CY];
const RED = C.red, BLUE = C.blue, ORANGE = C.orange, TEAL = C.teal, VIOLET = C.violet, INK = C.ink;

// ∠A、∠B、∠C 的內積（> 0 銳角、＝ 0 直角、< 0 鈍角）。A 在半格點上，乘積都是精確的二進位小數。
export const dotA = `(${BX}-Ax)*(${CX}-Ax)+(${BY}-Ay)*(${CY}-Ay)`;
export const OBTUSE = `(${dotA}<0)||(Ax<${BX})||(Ax>${CX})`;
export const RIGHT = `(${dotA}==0)||(Ax==${BX})||(Ax==${CX})`;
export const ACUTE = `!(${OBTUSE})&&!(${RIGHT})`;

const handle = (x, y, box = {}) => ({ id: 'A', x, y, snap: 0.5, minX: -0.5, maxX: 10.5, minY: 2.5, maxY: 10, color: '#ff7a45', ...box });
const tri = (fill) => [
  { type: 'polygon', points: [A, B, Cc], fill, color: INK, width: 2.2 },
  G.lab('Ax', 'Ay+0.55', 'A', { size: 17 }),
  G.lab(BX - 0.45, BY - 0.45, 'B', { size: 17 }),
  G.lab(CX + 0.45, CY - 0.45, 'C', { size: 17 }),
];
const kindText = (x, y) => [
  { ...G.lab(x, y, '銳角三角形', { size: 18, color: '#1d4fa3' }), show: ACUTE },
  { ...G.lab(x, y, '直角三角形', { size: 18, color: '#16824f' }), show: RIGHT },
  { ...G.lab(x, y, '鈍角三角形', { size: 18, color: '#b4541a' }), show: OBTUSE },
];

/* ───────────── 外心：三邊的中垂線 ───────────── */
// O 在 BC 的中垂線 x＝5 上；由 OA＝OB 解出 y。
export const OX = (BX + CX) / 2;
export const OY = `((${OX}-Ax)^2+Ay^2-${(OX - BX) ** 2 + BY * BY})/(2*Ay-${2 * BY})`;
export const RO = `hypot(${OX - BX},${OY}-${BY})`;

/** 外心探索：拖 A，三條中垂線一直交於一點 O，OA＝OB＝OC；看 O 在內部、邊上、外部。diameter：畫以 BC 為直徑的半圓（直角三角形那一堂）。 */
export function circumExplore({ x = 4, y = 7, diameter = false, caption } = {}) {
  const O = [OX, OY];
  const mAB = ['(Ax+1)/2', '(Ay+1.5)/2'], mAC = ['(Ax+9)/2', '(Ay+1.5)/2'];
  return {
    view: VIEW,
    points: [handle(x, y)],
    shapes: [
      ...(diameter ? [{ type: 'circle', x: OX, y: BY, r: (CX - BX) / 2, color: '#9aa3c0', width: 1.4, dash: true }] : []),
      { type: 'circle', x: OX, y: OY, r: RO, color: RED, width: 2 },
      ...tri(fPINK),
      { type: 'line', points: [mAB, ['(Ax+1)/2-(Ay-1.5)', '(Ay+1.5)/2+(Ax-1)']], color: VIOLET, width: 1.6 },
      { type: 'line', points: [mAC, ['(Ax+9)/2-(Ay-1.5)', '(Ay+1.5)/2+(Ax-9)']], color: TEAL, width: 1.6 },
      { type: 'line', points: [[OX, 0], [OX, 1]], color: BLUE, width: 1.6 },
      G.seg(O, A, { color: RED, width: 1.4, dash: true }),
      G.seg(O, B, { color: RED, width: 1.4, dash: true }),
      G.seg(O, Cc, { color: RED, width: 1.4, dash: true }),
      { type: 'point', x: OX, y: OY, color: RED },
      G.lab(OX + 0.45, `${OY}+0.45`, 'O', { size: 17, color: RED }),
      ...kindText(15.2, 10),
      G.lab(15.2, 8.7, S`$\overline{OA}$ ＝ {round(hypot(Ax-${OX},Ay-${OY})*100)/100}`, { size: 16, color: RED }),
      G.lab(15.2, 7.6, S`$\overline{OB}$ ＝ {round(${RO}*100)/100}`, { size: 16, color: RED }),
      G.lab(15.2, 6.5, S`$\overline{OC}$ ＝ {round(${RO}*100)/100}`, { size: 16, color: RED }),
      { ...G.lab(15.2, 4.9, '外心 O 在三角形內部', { size: 17, color: '#1d4fa3' }), show: ACUTE },
      { ...G.lab(15.2, 4.9, '外心 O 在斜邊的中點', { size: 17, color: '#16824f' }), show: RIGHT },
      G.lab(15.2, 3.4, '紫、藍、綠：三邊的中垂線', { size: 14, color: '#6b7394' }),
      G.lab(15.2, 2.5, '紅圓：外接圓', { size: 14, color: '#6b7394' }),
      // 外心跑出圖框時，在圖框邊緣標出方向與座標（鈍角時最需要看到外心在外部）
      { ...G.lab(OX, 0.5, '↓ 外心 O 在圖的下方', { size: 14, color: RED }), show: `(${OY})<0.3` },
      { ...G.lab(OX, 10.6, '↑ 外心 O 在圖的上方', { size: 14, color: RED }), show: `(${OY})>10.7` },
    ],
    readouts: [
      { label: 'OA', expr: `hypot(Ax-${OX},Ay-${OY})`, digits: 2 },
      { label: 'OB', expr: RO, digits: 2 },
      { label: 'OC', expr: RO, digits: 2 },
    ],
    caption: caption ?? '拖橘點 A：觀察三條中垂線的交點 O，以及 O 到三個頂點的距離',
  };
}

/* ───────────── 內心：三內角的角平分線 ───────────── */
const a = CX - BX; // BC＝8
const bLen = `hypot(Ax-${CX},Ay-${CY})`; // CA
const cLen = `hypot(Ax-${BX},Ay-${BY})`; // AB
export const IX = `(${a}*Ax+${bLen}*${BX}+${cLen}*${CX})/(${a}+${bLen}+${cLen})`;
export const IY = `(${a}*Ay+(${bLen}+${cLen})*${BY})/(${a}+${bLen}+${cLen})`;
const RI = `(${IY}-${BY})`;

/** 內心探索：拖 A，三條角平分線一直交於一點 I，I 到三邊等距（內切圓），而且 I 一定在內部。 */
export function inExplore({ x = 3.5, y = 7.5, caption } = {}) {
  const I = [IX, IY];
  // 角平分線和對邊的交點（分對邊成兩鄰邊的比）
  const D = [`${BX}+${a}*${cLen}/(${cLen}+${bLen})`, BY];
  const E = [`Ax+(${CX}-Ax)*${cLen}/(${cLen}+${a})`, `Ay+(${CY}-Ay)*${cLen}/(${cLen}+${a})`];
  const F = [`Ax+(${BX}-Ax)*${bLen}/(${bLen}+${a})`, `Ay+(${BY}-Ay)*${bLen}/(${bLen}+${a})`];
  // 切點：由切線段長（半周長 − 對邊）
  const P = [`${BX}+(${a}+${cLen}-${bLen})/2`, BY];
  const tAB = `((${a}+${cLen}-${bLen})/2)/${cLen}`;
  const Q = [`${BX}+(Ax-${BX})*${tAB}`, `${BY}+(Ay-${BY})*${tAB}`];
  const tAC = `((${a}+${bLen}-${cLen})/2)/${bLen}`;
  const R = [`${CX}+(Ax-${CX})*${tAC}`, `${CY}+(Ay-${CY})*${tAC}`];
  return {
    view: VIEW,
    points: [handle(x, y)],
    shapes: [
      ...tri(fYELLOW),
      // 不畫內切圓：下一頁 c-concur 問的就是「以 I 為圓心的圓和三邊的關係」
      G.seg(A, D, { color: VIOLET, width: 1.6 }),
      G.seg(B, E, { color: BLUE, width: 1.6 }),
      G.seg(Cc, F, { color: TEAL, width: 1.6 }),
      G.seg(I, P, { color: RED, width: 1.6, dash: true }),
      G.seg(I, Q, { color: RED, width: 1.6, dash: true }),
      G.seg(I, R, { color: RED, width: 1.6, dash: true }),
      { type: 'point', x: IX, y: IY, color: RED },
      G.lab(`${IX}+0.4`, `${IY}+0.45`, 'I', { size: 17, color: RED }),
      ...kindText(15.2, 10),
      G.lab(15.2, 8.7, S`I 到 $\overline{BC}$ ＝ {round(${RI}*100)/100}`, { size: 16, color: RED }),
      G.lab(15.2, 7.6, S`I 到 $\overline{AB}$ ＝ {round(${RI}*100)/100}`, { size: 16, color: RED }),
      G.lab(15.2, 6.5, S`I 到 $\overline{AC}$ ＝ {round(${RI}*100)/100}`, { size: 16, color: RED }),
      G.lab(15.2, 3.4, '紫、藍、綠：三內角的角平分線', { size: 14, color: '#6b7394' }),
    ],
    readouts: [
      { label: 'I 到 BC', expr: RI, digits: 2 },
      { label: 'I 到 AB', expr: `abs((Ay-${BY})*(${IX}-${BX})-(Ax-${BX})*(${IY}-${BY}))/${cLen}`, digits: 2 },
      { label: 'I 到 AC', expr: `abs((Ay-${CY})*(${IX}-${CX})-(Ax-${CX})*(${IY}-${CY}))/${bLen}`, digits: 2 },
    ],
    caption: caption ?? '拖橘點 A：看三條角平分線的交點 I，以及 I 到三邊的距離怎麼變',
  };
}

/* ───────────── 直角三角形的內切圓：兩股和－斜邊＝2r ───────────── */
/** 兩股 a（鉛直 CB）、b（水平 CA）用滑桿調整；切線段同色：CP＝CQ＝r、AP＝AR、BQ＝BR。 */
export function rightInExplore({ a0 = 5, b0 = 9 } = {}) {
  const k = 0.68, cx = 9.5, cy = 1.5;
  const Ah = [`${cx}-${k}*b`, cy], Bv = [cx, `${cy}+${k}*a`], Cr = [cx, cy];
  const c = 'hypot(a,b)';
  const r = `((a+b-${c})/2)`;
  const I = [`${cx}-${k}*${r}`, `${cy}+${k}*${r}`];
  const P = [`${cx}-${k}*${r}`, cy]; // CA 上
  const Q = [cx, `${cy}+${k}*${r}`]; // CB 上
  const t = `(b-${r})/${c}`; // AR＝AP＝b－r
  const Rt = [`${cx}-${k}*b+${k}*b*${t}`, `${cy}+${k}*a*${t}`];
  return {
    view: VIEW,
    params: [
      { id: 'a', label: S`股 $\overline{BC}=a$`, min: 3, max: 12, step: 1, value: a0 },
      { id: 'b', label: S`股 $\overline{AC}=b$`, min: 3, max: 12, step: 1, value: b0 },
    ],
    shapes: [
      { type: 'polygon', points: [Ah, Bv, Cr], fill: fYELLOW, color: INK, width: 2.2 },
      { type: 'polygon', points: [P, I, Q, Cr], fill: fVIOLET, color: 'rgba(0,0,0,0)', width: 0.5 },
      { type: 'circle', x: I[0], y: I[1], r: `${k}*${r}`, color: RED, width: 2 },
      G.seg(Ah, P, { color: BLUE, width: 5 }),
      G.seg(Ah, Rt, { color: BLUE, width: 5 }),
      G.seg(Bv, Q, { color: '#16824f', width: 5 }),
      G.seg(Bv, Rt, { color: '#16824f', width: 5 }),
      G.seg(I, P, { color: VIOLET, width: 1.6, dash: true }),
      G.seg(I, Q, { color: VIOLET, width: 1.6, dash: true }),
      G.seg(P, Cr, { color: VIOLET, width: 4 }),
      G.seg(Q, Cr, { color: VIOLET, width: 4 }),
      { type: 'point', x: I[0], y: I[1], color: RED },
      G.lab(`${I[0]}-0.4`, `${I[1]}+0.1`, 'I', { size: 16, color: RED }),
      G.lab(`${cx}-${k}*b-0.45`, cy - 0.35, 'A', { size: 17 }),
      G.lab(cx + 0.45, `${cy}+${k}*a+0.2`, 'B', { size: 17 }),
      G.lab(cx + 0.45, cy - 0.35, 'C', { size: 17 }),
      G.lab(15.6, 10, S`斜邊 $\overline{AB}$ ＝ {round(${c}*100)/100}`, { size: 16 }),
      G.lab(15.6, 8.8, S`兩股和 $a+b$ ＝ {a+b}`, { size: 16 }),
      G.lab(15.6, 7.6, S`兩股和 − 斜邊 ＝ {round((a+b-${c})*100)/100}`, { size: 16, color: VIOLET }),
      G.lab(15.6, 6.3, S`內切圓半徑 $r$ ＝ {round(${r}*100)/100}`, { size: 18, color: RED }),
      G.lab(15.6, 4.6, '藍：A 出發的兩條切線段', { size: 14, color: '#1d4fa3' }),
      G.lab(15.6, 3.7, '綠：B 出發的兩條切線段', { size: 14, color: '#16824f' }),
      G.lab(15.6, 2.8, '紫：C 角落的四邊形 PIQC', { size: 14, color: VIOLET }),
    ],
    readouts: [
      { label: '斜邊 c', expr: c, digits: 2 },
      { label: 'a＋b－c', expr: `a+b-${c}`, digits: 2 },
      { label: 'r', expr: r, digits: 2 },
    ],
    caption: '調整兩股，比較「兩股和－斜邊」和內切圓半徑 r',
  };
}

/* ───────────── 重心：三中線 ───────────── */
export const GX = `(Ax+${BX + CX})/3`;
export const GY = `(Ay+${BY + CY})/3`;
const Dm = [(BX + CX) / 2, BY];
const Em = ['(Ax+9)/2', '(Ay+1.5)/2'];
const Fm = ['(Ax+1)/2', '(Ay+1.5)/2'];

/** 重心探索：P 在中線 AD 上（AD 分成 12 等分，P 在第 k 格）；拉到三中線的交點，看 AP：PD。A 也可以拖。 */
export function centroidExplore({ x = 4, y = 8, k0 = 4 } = {}) {
  const Px = `Ax+(${Dm[0]}-Ax)*k/12`, Py = `Ay+(${Dm[1]}-Ay)*k/12`;
  const onG = `hypot((${Px})-(${GX}),(${Py})-(${GY}))<0.01`;
  return {
    view: VIEW,
    points: [handle(x, y)],
    params: [{ id: 'k', label: 'AP 走了幾格 k', min: 0, max: 12, step: 1, value: k0 }],
    shapes: [
      ...tri('rgba(22,130,79,.14)'),
      G.seg(A, Dm, { color: VIOLET, width: 2 }),
      G.seg(B, Em, { color: BLUE, width: 1.6 }),
      G.seg(Cc, Fm, { color: TEAL, width: 1.6 }),
      { type: 'point', x: Dm[0], y: Dm[1], color: INK },
      { type: 'point', x: Em[0], y: Em[1], color: INK },
      { type: 'point', x: Fm[0], y: Fm[1], color: INK },
      G.lab(Dm[0], BY - 0.5, 'D', { size: 16 }),
      G.lab(`${Em[0]}+0.45`, `${Em[1]}+0.2`, 'E', { size: 16 }),
      G.lab(`${Fm[0]}-0.45`, `${Fm[1]}+0.2`, 'F', { size: 16 }),
      { type: 'point', x: Px, y: Py, color: RED },
      G.lab(`${Px}+0.45`, `${Py}`, 'P', { size: 17, color: RED }),
      G.lab(15.2, 10, S`$\overline{AP}:\overline{PD}$ ＝ {k} : {12-k}`, { size: 18, color: RED }),
      { ...G.lab(15.2, 8.6, 'P 就是三中線的交點！', { size: 18, color: '#16824f' }), show: onG },
      { ...G.lab(15.2, 8.6, 'P 還不在三中線的交點', { size: 16, color: '#6b7394' }), show: `!(${onG})` },
      G.lab(15.2, 6.9, S`$\overline{BE}$、$\overline{CF}$ 的交點到 B：{round(hypot((${GX})-1,(${GY})-1.5)*100)/100}`, { size: 14, color: '#1d4fa3' }),
      G.lab(15.2, 6.0, S`$\overline{BE}$ 的長：{round(hypot((${Em[0]})-1,(${Em[1]})-1.5)*100)/100}`, { size: 14, color: '#1d4fa3' }),
      G.lab(15.2, 4.4, 'D、E、F 是三邊的中點', { size: 14, color: '#6b7394' }),
      G.lab(15.2, 3.5, '紫、藍、綠：三條中線', { size: 14, color: '#6b7394' }),
    ],
    readouts: [
      { label: 'AP', expr: `hypot((${Px})-Ax,(${Py})-Ay)`, digits: 2 },
      { label: 'PD', expr: `hypot((${Px})-${Dm[0]},(${Py})-${Dm[1]})`, digits: 2 },
    ],
    caption: '拉動 k 讓紅點 P 沿著中線 AD 走；拖橘點 A 換一個三角形，交點的位置在 AD 的第幾格會變嗎？',
  };
}

/** 重心把面積六等分：拖 A，六小塊（三中線切出）各自的面積一直相等。 */
export function sixExplore({ x = 3.5, y = 7.5 } = {}) {
  const Gp = [GX, GY];
  const cols = ['rgba(229,72,77,.28)', 'rgba(255,138,61,.28)', 'rgba(255,201,60,.32)', 'rgba(18,163,154,.26)', 'rgba(47,128,237,.26)', 'rgba(123,97,255,.26)'];
  const pieces = [[A, Fm], [Fm, B], [B, Dm], [Dm, Cc], [Cc, Em], [Em, A]];
  const area = `(Ay-${BY})*${CX - BX}/2`;
  return {
    view: VIEW,
    points: [handle(x, y, { minY: 3 })],
    shapes: [
      ...pieces.map(([p, q], i) => ({ type: 'polygon', points: [p, q, Gp], fill: cols[i], color: 'rgba(0,0,0,0)', width: 0.5 })),
      ...tri('rgba(0,0,0,0)'),
      G.seg(A, Dm, { color: INK, width: 1.4 }),
      G.seg(B, Em, { color: INK, width: 1.4 }),
      G.seg(Cc, Fm, { color: INK, width: 1.4 }),
      { type: 'point', x: GX, y: GY, color: RED },
      G.lab(`${GX}+0.45`, `${GY}+0.35`, 'G', { size: 17, color: RED }),
      G.lab(Dm[0], BY - 0.5, 'D', { size: 16 }),
      G.lab(`${Em[0]}+0.45`, `${Em[1]}+0.2`, 'E', { size: 16 }),
      G.lab(`${Fm[0]}-0.45`, `${Fm[1]}+0.2`, 'F', { size: 16 }),
      // 不顯示全形面積、「÷6」「÷3」與「面積都一樣」：學生端在例 9 隨堂作答前就收得到這一頁（隨堂問的就是 1/6）
    ],
    readouts: [
      { label: '△GBD', expr: `(${GY}-${BY})*${(CX - BX) / 2}/2`, digits: 2 },
      { label: '△GAF', expr: `abs((${Fm[0]}-Ax)*(${GY}-Ay)-(${Fm[1]}-Ay)*(${GX}-Ax))/2`, digits: 2 },
      { label: '△GCE', expr: `abs((${Em[0]}-${CX})*(${GY}-${CY})-(${Em[1]}-${CY})*(${GX}-${CX}))/2`, digits: 2 },
    ],
    caption: '拖橘點 A：三中線把三角形切成六塊，看每一塊的面積怎麼變',
  };
}

export { fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK };
