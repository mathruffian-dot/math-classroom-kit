// 九上 1-3 縮放與相似：具體操作頁（可拖曳縮放中心、調倍率；調角度看相似；調夾角與兩邊看 SAS）。
// 版面：座標 x 0–20、y 0–11（aspect equal）。圖形條件一律跟著操作值算，不把正解寫在學生收到的圖形條件裡
// （任務的判定式只放在 activity.check，公布前不送學生）。引擎沒有反三角函數，所以讀數只顯示長度與比值。
import { C, G } from './viz.mjs';
import { VIEW, fBLUE, fORANGE, fYELLOW } from './viz-g9-3-1.mjs';

const S = String.raw;
const RED = C.red, BLUE = C.blue, ORANGE = C.orange, TEAL = C.teal, VIOLET = C.violet, INK = C.ink;
const r2 = (v) => Math.round(v * 100) / 100;

/* ───────────── 1-3(1) 縮放：拖 O、調倍率 r ───────────── */
// 原三角形固定：A(9, 6.5)、B(7, 4)、C(11, 4)。
export const SA = [9, 6.5], SB = [7, 4], SC = [11, 4];
/** 縮放中心在頂點上（任務：讓兩個三角形有一個頂點重合），判定式給 activity.check 用。 */
export const AT_VERTEX = [SA, SB, SC].map(([x, y]) => `(Ox==${x}&&Oy==${y})`).join('||');
export function scaleExplore() {
  const img = ([x, y]) => [`Ox+r*(${x}-Ox)`, `Oy+r*(${y}-Oy)`];
  const [A1, B1, C1] = [SA, SB, SC].map(img);
  const len = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]); // 完整精度，只在顯示時捨入
  const ab = len(SA, SB), bc = len(SB, SC), ca = len(SC, SA);
  return {
    view: VIEW,
    params: [{ id: 'r', label: '縮放倍率 $r$', min: 0.5, max: 2, step: 0.5, value: 2 }],
    points: [{ id: 'O', x: 6, y: 3, snap: 0.5, minX: 4, maxX: 14, minY: 2, maxY: 7, color: '#ff7a45' }],
    shapes: [
      ...[[SA, A1], [SB, B1], [SC, C1]].flatMap(([p, q]) => [G.seg(['Ox', 'Oy'], q, { color: '#e08a8a', width: 1.2, dash: true }), G.seg(['Ox', 'Oy'], p, { color: '#e08a8a', width: 1.2, dash: true })]),
      { type: 'polygon', points: [SA, SB, SC], fill: 'rgba(120,190,120,.3)', color: INK, width: 2 },
      { type: 'polygon', points: [A1, B1, C1], fill: fORANGE, color: '#b4541a', width: 2.2 },
      G.angle(SB, SA, SC, '', { color: RED }),
      G.angle(B1, A1, C1, '', { color: RED }),
      G.angle(SC, SB, SA, '', { color: BLUE }),
      G.angle(C1, B1, A1, '', { color: BLUE }),
      G.lab(SA[0], SA[1] + 0.5, 'A', { size: 16 }),
      G.lab(SB[0] - 0.45, SB[1] - 0.3, 'B', { size: 16 }),
      G.lab(SC[0] + 0.45, SC[1] - 0.3, 'C', { size: 16 }),
      G.lab(A1[0], `${A1[1]}+0.5`, "A′", { size: 16, color: '#b4541a' }),
      G.lab(`${B1[0]}-0.5`, `${B1[1]}-0.3`, "B′", { size: 16, color: '#b4541a' }),
      G.lab(`${C1[0]}+0.5`, `${C1[1]}-0.3`, "C′", { size: 16, color: '#b4541a' }),
      { type: 'point', x: 'Ox', y: 'Oy', color: '#ff7a45' },
      G.lab('Ox-0.45', 'Oy-0.35', 'O', { size: 16, color: '#b4541a' }),
      // OA′ ÷ OA：O 和 A 重合時分子、分母都是 0，不能相除
      { ...G.lab(16.5, 0.6, `OA′ ÷ OA ＝ {round(hypot(${A1[0]}-Ox,${A1[1]}-Oy)/hypot(${SA[0]}-Ox,${SA[1]}-Oy)*100)/100}`, { size: 15, color: '#6b7394' }), show: `hypot(${SA[0]}-Ox,${SA[1]}-Oy)>0` },
      { ...G.lab(16.5, 0.6, 'O 在 A 上：OA＝0，OA′ ÷ OA 不能算', { size: 15, color: '#6b7394' }), show: `hypot(${SA[0]}-Ox,${SA[1]}-Oy)==0` },
    ],
    readouts: [
      { label: "A′B′ ÷ AB", expr: `hypot(${A1[0]}-(${B1[0]}),${A1[1]}-(${B1[1]}))/${ab}`, digits: 2 },
      { label: "B′C′ ÷ BC", expr: `hypot(${B1[0]}-(${C1[0]}),${B1[1]}-(${C1[1]}))/${bc}`, digits: 2 },
      { label: "C′A′ ÷ CA", expr: `hypot(${C1[0]}-(${A1[0]}),${C1[1]}-(${A1[1]}))/${ca}`, digits: 2 },
    ],
    caption: '拖橘點 O（縮放中心）、調倍率 r：看橘色三角形的三邊、三個角和綠色三角形比起來怎麼樣',
  };
}

/* ───────────── 1-3(3) 角：調 ∠Q、∠R 與 QR ───────────── */
// △ABC 固定：BC＝4、∠B＝60°、∠C＝50°（∠A＝70°）。△PQR：Q(8, 1.5)，QR＝s，∠Q＝q，∠R＝t。
const sin = (d) => Math.sin((d * Math.PI) / 180), cos = (d) => Math.cos((d * Math.PI) / 180);
export const ABC_AA = (() => {
  const B = [1, 1.5], Cc = [5, 1.5];
  const d = (4 * sin(50)) / sin(110);
  return { A: [r2(1 + d * cos(60)), r2(1.5 + d * sin(60))], B, C: Cc, AB: d, AC: (4 * sin(60)) / sin(110), BC: 4 };
})();
export function aaExplore() {
  const { A, B, C: Cc, AB, AC } = ABC_AA;
  const PQ = 's*sin(t)/sin(q+t)', PR = 's*sin(q)/sin(q+t)';
  const P = [`8+${PQ}*cos(q)`, `1.5+${PQ}*sin(q)`];
  return {
    view: VIEW,
    params: [
      { id: 'q', label: '$\\angle Q$', min: 35, max: 70, step: 5, value: 45, unit: '°' },
      { id: 't', label: '$\\angle R$', min: 35, max: 70, step: 5, value: 65, unit: '°' },
      { id: 's', label: '$\\overline{QR}$', min: 2, max: 7, step: 0.5, value: 6 },
    ],
    shapes: [
      { type: 'polygon', points: [A, B, Cc], fill: fBLUE, color: INK, width: 2 },
      G.angle(Cc, B, A, '60°', { color: BLUE }),
      G.angle(A, Cc, B, '50°', { color: TEAL }),
      G.angle(B, A, Cc, '70°', { color: RED }),
      G.lab(A[0], A[1] + 0.5, 'A', { size: 16 }),
      G.lab(B[0] - 0.4, B[1] - 0.35, 'B', { size: 16 }),
      G.lab(Cc[0] + 0.4, Cc[1] - 0.35, 'C', { size: 16 }),
      { type: 'polygon', points: [P, [8, 1.5], ['8+s', 1.5]], fill: fORANGE, color: '#b4541a', width: 2.2 },
      G.angle(['8+s', 1.5], [8, 1.5], P, '{q}°', { color: BLUE }),
      G.angle(P, ['8+s', 1.5], [8, 1.5], '{t}°', { color: TEAL }),
      G.angle([8, 1.5], P, ['8+s', 1.5], '{180-q-t}°', { color: RED }),
      G.lab(P[0], `${P[1]}+0.5`, 'P', { size: 16, color: '#b4541a' }),
      G.lab(7.6, 1.15, 'Q', { size: 16, color: '#b4541a' }),
      G.lab('8.4+s', 1.15, 'R', { size: 16, color: '#b4541a' }),
    ],
    readouts: [
      { label: 'PQ ÷ AB', expr: `${PQ}/${AB}`, digits: 3 },
      { label: 'PR ÷ AC', expr: `${PR}/${AC}`, digits: 3 },
      { label: 'QR ÷ BC', expr: 's/4', digits: 3 },
    ],
    caption: '調 ∠Q、∠R 和 QR 的長：看三組對應邊的比（PQ÷AB、PR÷AC、QR÷BC）什麼時候會一樣',
  };
}

/* ───────────── 1-3(4) SAS：調 ∠P 與夾 ∠P 的兩邊 ───────────── */
// △ABC 固定：A(1, 1.5)、AB＝3（水平）、AC＝2、∠A＝60°。△PQR：P(7.5, 1.5)，PQ＝u（水平），PR＝w，∠P＝p。
export const ABC_SAS = { A: [1, 1.5], B: [4, 1.5], C: [2, r2(1.5 + 2 * sin(60))], BC: Math.sqrt(7) };
export function sasExplore() {
  const { A, B, C: Cc } = ABC_SAS;
  const R = ['7.5+w*cos(p)', '1.5+w*sin(p)'];
  return {
    view: VIEW,
    params: [
      { id: 'p', label: '$\\angle P$', min: 30, max: 120, step: 5, value: 80, unit: '°' },
      { id: 'u', label: '$\\overline{PQ}$', min: 1.5, max: 9, step: 0.5, value: 6 },
      { id: 'w', label: '$\\overline{PR}$', min: 1, max: 7, step: 0.5, value: 3 },
    ],
    shapes: [
      { type: 'polygon', points: [A, B, Cc], fill: fYELLOW, color: INK, width: 2 },
      G.angle(B, A, Cc, '60°', { color: RED }),
      G.seg(A, B, { color: BLUE, width: 3.5 }),
      G.seg(A, Cc, { color: TEAL, width: 3.5 }),
      G.lab(2.5, 1.0, '3', { size: 15, color: BLUE }),
      G.lab(1.1, 2.6, '2', { size: 15, color: TEAL }),
      G.lab(A[0] - 0.4, A[1] - 0.35, 'A', { size: 16 }),
      G.lab(B[0] + 0.4, B[1] - 0.35, 'B', { size: 16 }),
      G.lab(Cc[0], Cc[1] + 0.5, 'C', { size: 16 }),
      { type: 'polygon', points: [[7.5, 1.5], ['7.5+u', 1.5], R], fill: fORANGE, color: '#b4541a', width: 2 },
      G.angle(['7.5+u', 1.5], [7.5, 1.5], R, '{p}°', { color: RED }),
      G.seg([7.5, 1.5], ['7.5+u', 1.5], { color: BLUE, width: 3.5 }),
      G.seg([7.5, 1.5], R, { color: TEAL, width: 3.5 }),
      G.lab(7.1, 1.15, 'P', { size: 16, color: '#b4541a' }),
      G.lab('7.9+u', 1.15, 'Q', { size: 16, color: '#b4541a' }),
      G.lab(R[0], `${R[1]}+0.5`, 'R', { size: 16, color: '#b4541a' }),
    ],
    readouts: [
      { label: 'PQ ÷ AB', expr: 'u/3', digits: 3 },
      { label: 'PR ÷ AC', expr: 'w/2', digits: 3 },
      { label: 'QR ÷ BC', expr: `sqrt(u^2+w^2-2*u*w*cos(p))/${Math.sqrt(7)}`, digits: 3 },
    ],
    caption: '調 ∠P、PQ、PR：看第三組邊的比 QR÷BC，什麼時候和另外兩組一樣',
  };
}

/* ───────────── 1-3(2) 相似多邊形：調倍率與「傾斜」 ───────────── */
// 四邊形 ABCD 固定；EFGH＝把 ABCD 以 B 為基準放大 k 倍，再水平推斜 t（t≠0 時角度改變）。
export const QA = [[1, 4], [0.5, 1.5], [3.5, 1.5], [3, 4.5]];
export function polyExplore() {
  const img = ([x, y]) => [`6+k*(${x}-0.5)+t*k*(${y}-1.5)`, `1.5+k*(${y}-1.5)`];
  const Q2 = QA.map(img);
  const L0 = QA.map((p, i) => Math.hypot(QA[(i + 1) % 4][0] - p[0], QA[(i + 1) % 4][1] - p[1]));
  const d = (i) => `hypot((${Q2[(i + 1) % 4][0]})-(${Q2[i][0]}),(${Q2[(i + 1) % 4][1]})-(${Q2[i][1]}))`;
  const names = ['AB', 'BC', 'CD', 'DA'], names2 = ['EF', 'FG', 'GH', 'HE'];
  return {
    view: VIEW,
    params: [
      { id: 'k', label: '放大倍率 $k$', min: 0.5, max: 2, step: 0.5, value: 1.5 },
      { id: 't', label: '推斜', min: -0.4, max: 0.4, step: 0.2, value: 0.4 },
    ],
    shapes: [
      { type: 'polygon', points: QA, fill: fYELLOW, color: INK, width: 2 },
      { type: 'polygon', points: Q2, fill: fORANGE, color: '#b4541a', width: 2.2 },
      ...['A', 'B', 'C', 'D'].map((n, i) => G.lab(QA[i][0] + [-0.35, -0.35, 0.35, 0.35][i], QA[i][1] + [0.3, -0.35, -0.35, 0.3][i], n, { size: 16 })),
      ...['E', 'F', 'G', 'H'].map((n, i) => G.lab(`${Q2[i][0]}+${[-0.35, -0.35, 0.35, 0.35][i]}`, `${Q2[i][1]}+${[0.3, -0.35, -0.35, 0.3][i]}`, n, { size: 16, color: '#b4541a' })),
    ],
    readouts: names.map((n, i) => ({ label: `${names2[i]} ÷ ${n}`, expr: `${d(i)}/${L0[i]}`, digits: 3 })),
    caption: '調倍率 k 和「推斜」：看四組對應邊的比，以及橘色四邊形的角和黃色的比起來怎麼樣',
  };
}
