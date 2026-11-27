// 八上第 5 章 統計資料處理的可操作視覺化（只給 g8-5.mjs 用）。
// 座標：view 直接用資料座標（橫軸＝組界的數值、縱軸＝次數或百分比），aspect: 'fill'（畫面 1000×620 px）。
// 統計表畫在折線圖右邊（或上方）；文字位置用 ux、uy（畫面寬的 1/100、高的 1/62）換算，字級是像素。
// 折線一律用 function 圖形（分段線性的運算式），一條折線只佔 1 個圖形（平台上限 80 個圖形）。
// 正解不寫死在圖形條件裡；可拖曳的點只顯示學生自己拖出來的位置，沒有任何會替學生算答案的讀數。
import { C } from './viz.mjs';

const GRIDC = '#d5d9e6';
const TICK = '#4b5478';
export const PINK = '#c2187a';
export const TEAL = '#12a39a';
export const BLUE = '#2f80ed';
export const fmt = (v) => String(Math.round(v * 100) / 100);

/** 有 steps 時：圖形在自己出現的那一步發光，最後一步全部點亮。 */
export function lit(spec) {
  const last = (spec.steps?.length || 1) - 1;
  for (const s of spec.shapes) if (s.step !== undefined && !s.focus) s.focus = s.step === last ? [last] : [s.step, last];
  return spec;
}

/** 畫面單位：ux＝畫面寬的 1/100、uy＝畫面高的 1/62（資料座標）。 */
export const units = (view) => ({ ux: (view.xMax - view.xMin) / 100, uy: (view.yMax - view.yMin) / 62 });

/** 座標軸、縱軸格線與刻度、軸名。xr＝[橫軸起點, 終點]。 */
export function frame(view, { xr, xticks, ymax, ystep, xlabel, ylabel, xbreak = false, size = 14, step, vgrid = false }) {
  const { ux, uy } = units(view);
  const st = step === undefined ? {} : { step };
  const sh = [];
  for (let v = 0; v <= ymax + 1e-9; v += ystep) {
    sh.push({ type: 'segment', points: [[xr[0], v], [xr[1], v]], color: v ? GRIDC : C.ink, width: v ? 0.8 : 1.4, ...st });
    sh.push({ type: 'text', x: xr[0] - 2.6 * ux, y: v, text: fmt(v), size, color: TICK, ...st });
  }
  if (vgrid) for (const v of xticks) if (v !== xr[0]) sh.push({ type: 'segment', points: [[v, 0], [v, ymax]], color: GRIDC, width: 0.8, ...st });
  for (const v of xticks) sh.push({ type: 'text', x: v, y: -2.6 * uy, text: fmt(v), size, color: TICK, ...st });
  sh.push({ type: 'segment', points: [[xr[0], 0], [xr[0], ymax + 1.5 * uy]], color: C.ink, width: 1.4, ...st });
  if (xbreak) sh.push({ type: 'text', x: xr[0] + 1.2 * ux, y: -0.2 * uy, text: '≈', size: size + 2, color: C.ink, ...st });
  sh.push({ type: 'text', x: xr[0] + Math.max(3, ylabel.length * 0.72) * ux, y: ymax + 4 * uy, text: ylabel, size, color: C.ink, ...st });
  sh.push({ type: 'text', x: xr[1], y: -6.4 * uy, text: xlabel, size, color: C.ink, ...st });
  return sh;
}

/** 分段線性折線的運算式：pts＝[[x, y], …]（x 遞增，y 可以是運算式字串，例如拖曳點的 P1y）。 */
export function polyExpr(pts) {
  const seg = (i) => {
    const [xa, ya] = pts[i];
    const [xb, yb] = pts[i + 1];
    return `(${ya})+((${yb})-(${ya}))*(x-(${xa}))/(${xb - xa})`;
  };
  let e = seg(pts.length - 2);
  for (let i = pts.length - 3; i >= 0; i--) e = `x<=${pts[i + 1][0]}?${seg(i)}:${e}`;
  return e;
}

/** 一條折線：線＋點（可加數值標籤）。opts：color、labels、step、show、dash、dots、focus。 */
export function polyline(pts, { color = PINK, labels = true, step, show, dash, size = 14, dots = true, focus } = {}) {
  const st = { ...(step === undefined ? {} : { step }), ...(show ? { show } : {}), ...(focus ? { focus } : {}) };
  const sh = [{ type: 'function', expr: polyExpr(pts), domain: [pts[0][0], pts[pts.length - 1][0]], color, width: 2.2, ...(dash ? { dash: true } : {}), ...st }];
  if (dots) pts.forEach(([x, y]) => sh.push({ type: 'point', x, y, color, ...(labels ? { text: fmt(y), size } : {}), ...st }));
  return sh;
}

/**
 * 統計表（橫的一列一列，像課本）：rows＝[[格, 格, …], …]，第 0 列是表頭。
 * cell 可以是字串或 { text, step, color }；xs＝各欄中心，yTop＝表頭中心，rh＝列高（都是資料座標）。
 */
export function table({ rows, xs, yTop, rh, size = 16, headStep, totalRow = true, left, right }) {
  const sh = [];
  rows.forEach((row, r) =>
    row.forEach((cell, c) => {
      if (cell === '' || cell === undefined || cell === null) return;
      const o = typeof cell === 'object' ? cell : { text: String(cell) };
      const s = o.step ?? (r === 0 ? headStep : undefined);
      sh.push({ type: 'text', x: xs[c], y: yTop - r * rh, text: o.text, size: r === 0 ? size - 1 : size, color: o.color || (r === 0 ? C.violet : C.ink), ...(s === undefined ? {} : { step: s }) });
    }),
  );
  const w = xs.length > 1 ? xs[1] - xs[0] : 10;
  const L = left ?? xs[0] - w / 2;
  const Rr = right ?? xs[xs.length - 1] + w / 2;
  const line = (y, width) => sh.push({ type: 'segment', points: [[L, y], [Rr, y]], color: '#6b7394', width, ...(headStep === undefined ? {} : { step: headStep }) });
  line(yTop + rh / 2, 1.6);
  line(yTop - rh / 2, 1.2);
  if (totalRow) line(yTop - (rows.length - 1.5) * rh, 1.2);
  line(yTop - (rows.length - 0.5) * rh, 1.6);
  return sh;
}

/** 資料：各組次數 → 累積、相對、累積相對（百分比，四捨五入到小數點後第二位）。 */
export const sum = (a) => a.reduce((s, v) => s + v, 0);
export const cumOf = (a) => a.reduce((o, v) => [...o, (o.at(-1) ?? 0) + v], []);
export const relOf = (a) => a.map((v) => Math.round((v * 10000) / sum(a)) / 100);
export const cumrelOf = (a) => cumOf(a).map((v) => Math.round((v * 10000) / sum(a)) / 100);
export const rangesOf = (lo, w, n) => Array.from({ length: n }, (_, i) => [lo + i * w, lo + (i + 1) * w]);
