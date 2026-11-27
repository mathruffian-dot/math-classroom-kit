// 九上 3-1 證明與推理：證明的逐行視覺化樣板與具體操作頁。
// 版面：座標 x 0–20、y 0–11（aspect equal）；左邊 x 0.5–9.5 放圖，右邊一行一行的證明（已知 → 推論 → 理由）。
// proof()：每一行在自己那一步出現、發光；這一行用到的邊、角（hl）同一步才畫上去並發光，之後反暗，最後一步全部點亮。
// 手機上圖會縮小、字級不變，所以每一行盡量短（理由寫簡稱：已知、共用角、SAS…），完整寫法放在課本截圖與教師備註。
import { C, G, figSteps } from './viz.mjs';

const S = String.raw;
export const VIEW = { xMin: 0, xMax: 20, yMin: 0, yMax: 11, aspect: 'equal' };
const r2 = (v) => Math.round(v * 100) / 100;
export const pt = (x, y) => [r2(x), r2(y)];
export const lerp = (a, b, t) => pt(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t);
const unit = (a, b) => {
  const d = [b[0] - a[0], b[1] - a[1]];
  const l = Math.hypot(...d);
  return [d[0] / l, d[1] / l];
};
/** p 到直線 ab 的垂足。 */
export const foot = (p, a, b) => {
  const d = [b[0] - a[0], b[1] - a[1]];
  const t = ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0] * d[0] + d[1] * d[1]);
  return pt(a[0] + d[0] * t, a[1] + d[1] * t);
};
/** 兩直線 ab、cd 的交點。 */
export const meet = (a, b, c, d) => {
  const x1 = a[0], y1 = a[1], x2 = b[0], y2 = b[1], x3 = c[0], y3 = c[1], x4 = d[0], y4 = d[1];
  const den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
  const t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den;
  return pt(x1 + t * (x2 - x1), y1 + t * (y2 - y1));
};
export const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
/** 兩點方向角（度）。 */
export const dirDeg = (a, b) => (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
export const polar = (a, r, deg) => pt(a[0] + r * Math.cos((deg * Math.PI) / 180), a[1] + r * Math.sin((deg * Math.PI) / 180));

// ───────── 數學式（課本樣式） ─────────
export const OL = (s) => S`$\overline{${s}}$`;
export const AN = (s) => S`$\angle ${s}$`;
export const TR = (s) => S`$\triangle ${s}$`;
export const CONG = (a, b) => S`$\triangle ${a}\cong\triangle ${b}$`;
export const SIM = (a, b) => S`$\triangle ${a}\sim\triangle ${b}$`;
export const PAR = (a, b) => S`$\overline{${a}}\;//\;\overline{${b}}$`;

// ───────── 圖的零件 ─────────
export const RED = C.red, BLUE = C.blue, ORANGE = C.orange, TEAL = C.teal, VIOLET = C.violet, INK = C.ink;
export const fBLUE = 'rgba(47,128,237,.22)', fORANGE = 'rgba(255,138,61,.26)', fTEAL = 'rgba(18,163,154,.22)', fYELLOW = 'rgba(255,201,60,.24)', fVIOLET = 'rgba(123,97,255,.2)', fPINK = 'rgba(229,72,77,.16)';
const st = (o) => ({ ...(o.step !== undefined ? { step: o.step } : {}), ...(o.focus ? { focus: o.focus } : {}), ...(o.show ? { show: o.show } : {}) });
/** 多邊形：預設黑框、淡色填色。 */
export const poly = (pts, fill = fYELLOW, o = {}) => G.poly(pts, { fill, color: o.color ?? INK, width: o.width ?? 2, ...st(o) });
/** 只有填色、沒有框線（強調某個三角形用）。 */
export const shade = (pts, fill, o = {}) => G.poly(pts, { fill, color: 'rgba(0,0,0,0)', width: 0.5, ...st(o) });
export const line = (a, b, o = {}) => G.seg(a, b, { color: o.color ?? INK, width: o.width ?? 2, ...(o.dash ? { dash: true } : {}), ...st(o) });
/** 描粗的邊（強調用）。 */
export const hi = (a, b, color = RED, o = {}) => G.seg(a, b, { color, width: o.width ?? 4.5, ...(o.dash ? { dash: true } : {}), ...st(o) });
/** 等長記號：在 ab 的中點畫 n 條短線。 */
export const tick = (a, b, n = 1, o = {}) => {
  const [ux, uy] = unit(a, b);
  const nx = -uy, ny = ux;
  const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const h = o.len ?? 0.3;
  return Array.from({ length: n }, (_, i) => {
    const off = (i - (n - 1) / 2) * 0.2;
    const c = [m[0] + ux * off, m[1] + uy * off];
    return G.seg(pt(c[0] - nx * h, c[1] - ny * h), pt(c[0] + nx * h, c[1] + ny * h), { color: o.color ?? INK, width: o.width ?? 1.8, ...st(o) });
  });
};
/** 直角記號（v 是直角頂點）。 */
export const right = (v, a, b, o = {}) => {
  const s = o.size ?? 0.38;
  const u = unit(v, a), w = unit(v, b);
  const p1 = pt(v[0] + u[0] * s, v[1] + u[1] * s), p3 = pt(v[0] + w[0] * s, v[1] + w[1] * s), p2 = pt(v[0] + (u[0] + w[0]) * s, v[1] + (u[1] + w[1]) * s);
  return [G.seg(p1, p2, { color: o.color ?? INK, width: o.width ?? 1.4, ...st(o) }), G.seg(p3, p2, { color: o.color ?? INK, width: o.width ?? 1.4, ...st(o) })];
};
/** 角（v 是頂點），text 是角上的字（1、2、60°…）。 */
export const ang = (a, v, b, text = '', color = RED, o = {}) => G.angle(a, v, b, text, { color, ...st(o) });
/** 點名：p 往 (dx, dy) 偏移。 */
export const lab = (p, name, dx = 0, dy = 0.45, o = {}) => G.lab(r2(p[0] + dx), r2(p[1] + dy), name, { size: o.size ?? 16, color: o.color ?? INK, ...st(o) });
export const dot = (p, o = {}) => ({ type: 'point', x: p[0], y: p[1], color: o.color ?? INK, ...st(o) });
/** 一次標很多點：{ A: [p, dx, dy] }。 */
export const names = (obj, o = {}) => Object.entries(obj).map(([n, [p, dx, dy]]) => lab(p, n, dx, dy, o));

/**
 * 逐行證明：rows＝[{ t: 這一行的字, s: 第幾步, hl: [這一行用到的邊、角], color }]。
 * figure 是底圖（每一步都清楚顯示）；hl 在第 s 步才畫出來並發光，之後反暗，最後一步全部點亮。
 */
export function proof({ figure, rows, captions, view = VIEW, x = 14.7, top = 10.2, gap = 1.16, size = 16, caption }) {
  const hls = rows.flatMap((r) => [r.hl ?? []].flat(3).map((s) => (s.step === undefined && !s.focus ? { ...s, step: r.s } : s)));
  const steps = new Set(rows.map((r) => r.s));
  if (steps.size !== captions.length || Math.max(...steps) !== captions.length - 1) throw new Error(`proof：${steps.size} 步配 ${captions.length} 句說明`);
  return figSteps({
    view,
    figure: [...figure.flat(3), ...hls],
    lines: rows.map((r) => ({ text: r.t, step: r.s, ...(r.color ? { color: r.color } : {}), ...(r.size ? { size: r.size } : {}) })),
    captions,
    x,
    top,
    gap,
    size,
    ...(caption ? { caption } : {}),
  });
}

/* ───────────── 具體操作頁 ───────────── */

/** 3-1(1)：拖 A，∠A 的平分線交 BC 於 D。只有 AB＝AC（A 在 BC 的中垂線上）時 BD＝CD（課本 p.132 引例）。 */
export function bisectorExplore() {
  const B = [1, 2], Cc = [9, 2];
  const AB = 'hypot(Ax-1,Ay-2)', AC = 'hypot(Ax-9,Ay-2)';
  const Dx = `(1+8*${AB}/(${AB}+${AC}))`;
  const D = [Dx, 2];
  return {
    view: VIEW,
    points: [{ id: 'A', x: 3, y: 8, snap: 0.5, minX: 1.5, maxX: 8.5, minY: 5, maxY: 10, color: '#ff7a45' }],
    shapes: [
      { type: 'polygon', points: [['Ax', 'Ay'], B, Cc], fill: fYELLOW, color: INK, width: 2 },
      G.seg(['Ax', 'Ay'], D, { color: VIOLET, width: 3 }),
      G.angle(B, ['Ax', 'Ay'], D, '', { color: RED }),
      G.angle(D, ['Ax', 'Ay'], Cc, '', { color: RED }),
      G.seg(B, D, { color: BLUE, width: 5 }),
      G.seg(D, Cc, { color: ORANGE, width: 5 }),
      { type: 'point', x: Dx, y: 2, color: VIOLET },
      G.lab('Ax', 'Ay+0.5', 'A', { size: 16 }),
      G.lab(0.6, 1.6, 'B', { size: 16 }),
      G.lab(9.4, 1.6, 'C', { size: 16 }),
      G.lab(Dx, 1.4, 'D', { size: 16, color: VIOLET }),
      G.lab(14.7, 9.4, S`$\overline{AD}$ 平分 $\angle A$`, { size: 18, color: VIOLET }),
      G.lab(14.7, 7.8, S`$\overline{AB}$ ＝ {round(${AB}*10)/10}，$\overline{AC}$ ＝ {round(${AC}*10)/10}`, { size: 16 }),
      G.lab(14.7, 6.4, S`$\overline{BD}$ ＝ {round(${Dx}*100-100)/100}`, { size: 17, color: BLUE }),
      G.lab(14.7, 5.2, S`$\overline{CD}$ ＝ {round(900-${Dx}*100)/100}`, { size: 17, color: '#b4541a' }),
    ],
    readouts: [
      { label: 'AB', expr: AB, digits: 2 },
      { label: 'AC', expr: AC, digits: 2 },
      { label: 'BD', expr: `${Dx}-1`, digits: 2 },
      { label: 'CD', expr: `9-${Dx}`, digits: 2 },
    ],
    caption: '拖橘點 A：紫色線一直平分 ∠A，看四個長度怎麼變',
  };
}

/** 3-1(2)：拖 E 改變小正方形 AEFG 的大小，DE 和 BG 永遠等長（課本 p.136 例 2）。大正方形邊長 4。 */
export function squaresExplore() {
  const A = [4, 9], B = [4, 5], Cc = [8, 5], D = [8, 9];
  const s = '(9-Ey)';
  const E = [4, 'Ey'], F = [`4-${s}`, 'Ey'], Gp = [`4-${s}`, 9];
  return {
    view: VIEW,
    points: [{ id: 'E', x: 4, y: 7.5, snap: 0.5, lock: 'y', minY: 5.5, maxY: 8.5, color: '#ff7a45' }],
    shapes: [
      { type: 'polygon', points: [A, B, Cc, D], fill: fYELLOW, color: INK, width: 2 },
      { type: 'polygon', points: [A, E, F, Gp], fill: fORANGE, color: INK, width: 2 },
      { type: 'polygon', points: [A, D, E], fill: fBLUE, color: 'rgba(0,0,0,0)', width: 0.5 },
      { type: 'polygon', points: [A, B, Gp], fill: fTEAL, color: 'rgba(0,0,0,0)', width: 0.5 },
      G.seg(D, E, { color: BLUE, width: 3.5 }),
      G.seg(B, Gp, { color: TEAL, width: 3.5 }),
      G.lab(4.2, 9.5, 'A', { size: 16 }),
      G.lab(4.35, 4.5, 'B', { size: 16 }),
      G.lab(8.4, 4.6, 'C', { size: 16 }),
      G.lab(8.4, 9.4, 'D', { size: 16 }),
      G.lab(4.45, 'Ey-0.35', 'E', { size: 16 }),
      G.lab(`3.6-${s}`, 'Ey-0.3', 'F', { size: 16 }),
      G.lab(`3.6-${s}`, 9.4, 'G', { size: 16 }),
      G.lab(14.7, 9.2, '大正方形邊長 4', { size: 16 }),
      G.lab(14.7, 7.9, S`小正方形邊長 $\overline{AE}$ ＝ {${s}}`, { size: 16, color: '#b4541a' }),
      G.lab(14.7, 6.3, S`$\overline{DE}$ ＝ {round(sqrt(16+${s}^2)*100)/100}`, { size: 18, color: '#1d4fa3' }),
      G.lab(14.7, 5, S`$\overline{BG}$ ＝ {round(sqrt(16+${s}^2)*100)/100}`, { size: 18, color: '#0f766e' }),
    ],
    readouts: [
      { label: 'DE', expr: `sqrt(16+${s}^2)`, digits: 2 },
      { label: 'BG', expr: `hypot(${s},4)`, digits: 2 },
    ],
    caption: '拖橘點 E（只能上下移動）：小正方形變大變小，看藍色的 DE 和綠色的 BG',
  };
}

/** 3-1(3)：AD // BC（∠1＝∠2），拖 D 左右移動：△ACD 面積＝△ABC 面積時 AD＝BC，四邊形是平行四邊形（課本 p.138 例 4）。 */
export function pgramExplore() {
  const A = [3, 7], B = [1, 2], Cc = [7, 2];
  const D = ['Dx', 7];
  return {
    view: VIEW,
    points: [{ id: 'D', x: 6.5, y: 7, snap: 0.5, lock: 'x', minX: 4, maxX: 11.5, color: '#ff7a45' }],
    shapes: [
      { type: 'polygon', points: [A, B, Cc], fill: fBLUE, color: 'rgba(0,0,0,0)', width: 0.5 },
      { type: 'polygon', points: [A, Cc, D], fill: fORANGE, color: 'rgba(0,0,0,0)', width: 0.5 },
      { type: 'polygon', points: [A, B, Cc, D], fill: 'rgba(0,0,0,0)', color: INK, width: 2 },
      G.seg(A, Cc, { color: INK, width: 1.6 }),
      G.angle(Cc, A, D, '1', { color: RED }),
      G.angle(A, Cc, B, '2', { color: RED }),
      G.seg([3, 7], [3, 2], { color: '#6b7394', width: 1.2, dash: true }),
      G.lab(2.6, 4.5, 'h', { size: 15, color: '#6b7394' }),
      G.lab(2.7, 7.5, 'A', { size: 16 }),
      G.lab(0.6, 1.6, 'B', { size: 16 }),
      G.lab(7.3, 1.6, 'C', { size: 16 }),
      G.lab('Dx+0.3', 7.5, 'D', { size: 16 }),
      G.lab(15.6, 9.6, S`$\overline{BC}$ ＝ 6，$\overline{AD}$ ＝ {Dx-3}`, { size: 17 }),
      G.lab(15.6, 8.2, S`$\triangle ABC$ 面積 ＝ 15`, { size: 17, color: '#1d4fa3' }),
      G.lab(15.6, 6.9, S`$\triangle ACD$ 面積 ＝ {(Dx-3)*5/2}`, { size: 17, color: '#b4541a' }),
    ],
    readouts: [
      { label: '△ABC 面積', expr: '15' },
      { label: '△ACD 面積', expr: '(Dx-3)*5/2', digits: 1 },
    ],
    caption: '∠1＝∠2，所以 AD // BC，兩平行線的距離都是 h＝5。拖橘點 D（只能左右移動），讓兩個三角形面積相等',
  };
}

/** 3-1(4)：調 k，看 2k、2k＋1、2k－1 在數線上的位置（課本 p.141 奇偶數的表示）。 */
export function parityExplore() {
  const X = (e) => `10+(${e})*0.95`;
  const ticks = Array.from({ length: 21 }, (_, i) => i - 10).flatMap((n) => [
    G.seg([r2(10 + n * 0.95), 5.3], [r2(10 + n * 0.95), 5.7], { color: '#8b93b3', width: 1.2 }),
    ...(n % 2 === 0 ? [G.lab(r2(10 + n * 0.95), 4.75, String(n).replace('-', '−'), { size: 13, color: '#6b7394' })] : []),
  ]);
  return {
    view: { xMin: 0, xMax: 20, yMin: 0, yMax: 11, aspect: 'equal' },
    params: [{ id: 'k', label: '整數 $k$', min: -4, max: 4, step: 1, value: 1 }],
    shapes: [
      G.seg([0.3, 5.5], [19.7, 5.5], { color: INK, width: 2 }),
      ...ticks,
      { type: 'point', x: X('2*k'), y: 5.5, color: BLUE },
      { type: 'point', x: X('2*k+1'), y: 5.5, color: ORANGE },
      { type: 'point', x: X('2*k-1'), y: 5.5, color: TEAL },
      G.seg([X('2*k'), 5.5], [X('2*k'), 7.1], { color: BLUE, width: 1.4, dash: true }),
      G.seg([X('2*k+1'), 5.5], [X('2*k+1'), 8.6], { color: ORANGE, width: 1.4, dash: true }),
      G.seg([X('2*k-1'), 5.5], [X('2*k-1'), 3.6], { color: TEAL, width: 1.4, dash: true }),
      G.lab(X('2*k'), 7.6, '$2k={2*k}$', { size: 16, color: '#1d4fa3' }),
      G.lab(X('2*k+1'), 9.1, '$2k+1={2*k+1}$', { size: 16, color: '#b4541a' }),
      G.lab(X('2*k-1'), 3.1, '$2k-1={2*k-1}$', { size: 16, color: '#0f766e' }),
      G.lab(10, 1.4, '偶數＝2 的倍數；奇數＝偶數加 1 或減 1', { size: 16 }),
    ],
    readouts: [
      { label: '2k（偶數）', expr: '2*k' },
      { label: '2k＋1（奇數）', expr: '2*k+1' },
      { label: '2k－1（奇數）', expr: '2*k-1' },
    ],
    caption: '拉動 k（整數）：藍點 2k 永遠是偶數，橘點 2k＋1、綠點 2k－1 永遠是奇數',
  };
}
