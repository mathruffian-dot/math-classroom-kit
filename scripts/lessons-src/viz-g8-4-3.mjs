// 八上 4-3 應用問題的可操作視覺化（只給 g8-4-3.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
// 規則：圖形的 show 條件只跟著學生的操作值判斷（例如「面積是不是剛好等於目標」），不把正解寫死在規格裡。
import { C } from './viz.mjs';

/**
 * 全部一開始就看得到的算式鏈（半完成範例、錯誤分析用）：伺服器在公布前會把 step≥1 的圖形拿掉（lockSteps），
 * 所以已完成的步驟、待訂正的那幾行都放在第 0 步，學生端才看得到。只有一個說明（不做逐步揭示）。
 */
export function shownSteps(lines, caption, { size = 22 } = {}) {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, step: 0, focus: [0], text, size: i === 0 ? size + 1 : size, color: /[？?]/.test(text) ? '#5a3fd6' : C.ink })),
    steps: [Array.isArray(caption) ? caption.join('；') : caption],
  };
}

const GREEN = 'rgba(46,160,67,.55)';
const ROAD = 'rgba(196,140,90,.55)';

/**
 * 支付問題：單價 x 元、買 (x−k) 枝，總價＝長方形面積（寬＝單價、高＝枝數）。拖拉單價讓總價剛好等於 total。
 */
export function priceRect({ k, total, max = 15, value = 5 }) {
  return {
    view: { xMin: -4.5, xMax: max + 2, yMin: -3, yMax: max - k + 3.2, aspect: 'equal' },
    params: [{ id: 'x', label: '單價 $x$（元）', min: k + 1, max, step: 1, value }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: 'x', h: `x-${k}`, fill: 'rgba(47,128,237,.22)', color: C.blue, width: 2 },
      { type: 'text', x: 'x/2', y: -1.2, text: '單價 $x={x}$ 元', size: 16, color: C.ink },
      { type: 'text', x: -2.4, y: `(x-${k})/2`, text: `枝數 $x-${k}={x-${k}}$`, size: 15, color: C.ink },
      { type: 'text', x: 'x/2', y: `(x-${k})/2`, text: `總價 $x(x-${k})={x*(x-${k})}$`, size: 17, color: '#5a3fd6' },
      { type: 'text', x: max / 2, y: max - k + 2.2, text: `剛好 ${total} 元！`, size: 18, color: '#16824f', show: `x*(x-${k})==${total}` },
      { type: 'text', x: max / 2, y: max - k + 2.2, text: `比 ${total} 元少，單價再高一點`, size: 16, color: C.orange, show: `x*(x-${k})<${total}` },
      { type: 'text', x: max / 2, y: max - k + 2.2, text: `比 ${total} 元多，單價再低一點`, size: 16, color: C.red, show: `x*(x-${k})>${total}` },
    ],
    readouts: [{ label: `總價 $x(x-${k})$`, expr: `x*(x-${k})` }],
    caption: `數量比單價少 ${k}：總價＝單價×數量＝$x(x-${k})$。`,
  };
}

/**
 * 連續三個整數 x−1、x、x＋1：數線上拖拉中間的 x，看三個數的平方和。
 */
export function consecLine({ min = -12, max = 12, value = 3, target }) {
  const pos = (e) => `1+((${e})-(${min}))*${10 / (max - min)}`;
  const shapes = [{ type: 'segment', points: [[0.6, 1.6], [11.4, 1.6]], color: '#6b7394', width: 1.5 }];
  for (let i = min; i <= max; i++) {
    const px = 1 + ((i - min) * 10) / (max - min);
    shapes.push({ type: 'segment', points: [[px, 1.48], [px, 1.72]], color: '#6b7394', width: 1.2 });
    if (i % 2 === 0) shapes.push({ type: 'text', x: px, y: 1.05, text: String(i).replace('-', '−'), size: 11, color: '#6b7394' });
  }
  shapes.push(
    { type: 'point', x: pos('x-1'), y: 1.6, color: C.blue },
    { type: 'point', x: pos('x'), y: 1.6, color: C.violet },
    { type: 'point', x: pos('x+1'), y: 1.6, color: C.orange },
    { type: 'text', x: 6, y: 5.2, text: '$({x-1})^2+({x})^2+({x+1})^2={3*x*x+2}$', size: 21, color: C.ink },
    { type: 'text', x: 6, y: 4.0, text: `剛好 ${target}！`, size: 18, color: '#16824f', show: `3*x*x+2==${target}` },
    { type: 'text', x: 6, y: 4.0, text: `平方和不是 ${target}，再拖拖看`, size: 16, color: C.orange, show: `3*x*x+2!=${target}` },
    { type: 'text', x: 6, y: 2.6, text: '藍、紫、橘：$x-1$、$x$、$x+1$', size: 15, color: '#6b7394' },
  );
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 6, aspect: 'fill' },
    params: [{ id: 'x', label: '中間的整數 $x$', min, max, step: 1, value }],
    shapes,
    readouts: [{ label: '平方和', expr: '3*x*x+2' }],
    caption: '連續整數相差 1：中間是 $x$，前一個是 $x-1$，後一個是 $x+1$。',
  };
}

/**
 * 十字形道路：長 W、寬 H 的草地，路寬 x。開關「把道路移到邊上」：四塊草地併成一個 (W−x)×(H−x) 的長方形。
 */
export function roadField({ W, H, max = 8, value = 5, target }) {
  const g = (x, y, w, h, show) => ({ type: 'rect', x, y, w, h, fill: GREEN, color: '#2e7d32', width: 1.5, show });
  return {
    view: { xMin: -4, xMax: W + 4, yMin: -4.5, yMax: H + 4, aspect: 'equal' },
    params: [
      { id: 'x', label: '路寬 $x$（公尺）', min: 1, max, step: 1, value },
      { id: 'move', label: '把道路移到邊上', kind: 'toggle', value: 0 },
    ],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: W, h: H, fill: ROAD, color: '#8d5a2b', width: 2 },
      g(0, 0, `(${W}-x)/2`, `(${H}-x)/2`, '!move'),
      g(`(${W}+x)/2`, 0, `(${W}-x)/2`, `(${H}-x)/2`, '!move'),
      g(0, `(${H}+x)/2`, `(${W}-x)/2`, `(${H}-x)/2`, '!move'),
      g(`(${W}+x)/2`, `(${H}+x)/2`, `(${W}-x)/2`, `(${H}-x)/2`, '!move'),
      g(0, 'x', `${W}-x`, `${H}-x`, 'move'),
      { type: 'text', x: W / 2, y: H + 1.6, text: `${W} 公尺`, size: 15, color: C.ink },
      { type: 'text', x: W + 2.3, y: H / 2, text: `${H} 公尺`, size: 15, color: C.ink },
      { type: 'text', x: `(${W}-x)/2`, y: -1.4, text: `{${W}-x} 公尺`, size: 15, color: '#2e7d32', show: 'move' },
      { type: 'text', x: -2.6, y: `x+(${H}-x)/2`, text: `{${H}-x}`, size: 15, color: '#2e7d32', show: 'move' },
      { type: 'text', x: `${W}-x/2`, y: -1.4, text: '{x}', size: 15, color: '#8d5a2b', show: 'move' },
      { type: 'text', x: W / 2, y: -1.4, text: '路寬 {x} 公尺', size: 15, color: '#8d5a2b', show: '!move' },
      { type: 'text', x: W / 2, y: -3.3, text: `草地面積 {${W*H}-${W+H}*x+x*x} 平方公尺`, size: 17, color: '#5a3fd6' },
      { type: 'text', x: W / 2, y: H + 3.1, text: `草地剛好 ${target} 平方公尺！`, size: 16, color: '#16824f', show: `${W*H}-${W+H}*x+x*x==${target}` },
    ],
    readouts: [{ label: '草地面積', expr: `${W*H}-${W+H}*x+x*x` }],
    caption: '按開關把道路移到邊上，看看四塊草地拼成什麼形狀；草地的長、寬各是多少？',
  };
}

/**
 * 路寬問題的解題圖（給 figSteps 用）：道路已移到右邊與下面，花圃（草地）併成左上的長方形。
 * nv 條直的路、nh 條橫的路，xw 是畫圖用的路寬（照比例），標籤用代數式。
 */
export function roadMergeFig({ W, H, nv, nh, xw, wLab, hLab }) {
  const s = [
    { type: 'rect', x: 0, y: 0, w: W, h: H, fill: ROAD, color: '#8d5a2b', width: 2 },
    { type: 'rect', x: 0, y: nh * xw, w: W - nv * xw, h: H - nh * xw, fill: GREEN, color: '#2e7d32', width: 1.5 },
  ];
  for (let i = 1; i < nv; i++) s.push({ type: 'segment', points: [[W - i * xw, 0], [W - i * xw, H]], color: '#8d5a2b', width: 1, dash: true });
  for (let i = 1; i < nh; i++) s.push({ type: 'segment', points: [[0, i * xw], [W, i * xw]], color: '#8d5a2b', width: 1, dash: true });
  s.push(
    { type: 'text', x: W / 2, y: H + 1.3, text: `${W} 公尺`, size: 14, color: C.ink },
    { type: 'text', x: -2.2, y: H / 2, text: `${H} 公尺`, size: 14, color: C.ink },
    { type: 'text', x: (W - nv * xw) / 2, y: nh * xw + (H - nh * xw) / 2 + 0.9, text: wLab, size: 15, color: '#1b5e20' },
    { type: 'text', x: (W - nv * xw) / 2, y: nh * xw + (H - nh * xw) / 2 - 0.9, text: hLab, size: 15, color: '#1b5e20' },
  );
  return s;
}

/**
 * 收費問題：降價 x 元，售價 P−x、數量 N＋m·x；收入＝長方形面積（寬＝售價、高＝數量，等比例縮小）。
 * 虛線是成本線：售價低於成本時變紅。
 */
export function feeRect({ P, N, m, cost, target, max, value = 0, sx, sy, unit = '個' }) {
  const w = `(${P}-x)*${sx}`,
    h = `(${N}+${m}*x)*${sy}`;
  const top = (N + m * max) * sy;
  return {
    view: { xMin: -3.5, xMax: P * sx + 2, yMin: -3.2, yMax: top + 3, aspect: 'fill' },
    params: [{ id: 'x', label: '降價 $x$（元）', min: 0, max, step: 1, value }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w, h, fill: 'rgba(255,138,61,.28)', color: C.orange, width: 2, show: `${P}-x>=${cost}` },
      { type: 'rect', x: 0, y: 0, w, h, fill: 'rgba(229,72,77,.22)', color: C.red, width: 2, show: `${P}-x<${cost}` },
      { type: 'segment', points: [[cost * sx, 0], [cost * sx, top + 0.6]], color: C.red, width: 1.5, dash: true },
      { type: 'text', x: cost * sx, y: top + 1.2, text: `成本 ${cost} 元`, size: 13, color: C.red },
      { type: 'text', x: `(${P}-x)*${sx}/2`, y: -1.1, text: `售價 $${P}-x={${P}-x}$ 元`, size: 15, color: C.ink },
      { type: 'text', x: -1.8, y: `(${N}+${m}*x)*${sy}/2`, text: `$${N}+${m}x={${N}+${m}*x}$ ${unit}`, size: 14, color: C.ink },
      { type: 'text', x: P * sx / 2, y: -2.5, text: `收入 $(${P}-x)(${N}+${m}x)={(${P}-x)*(${N}+${m}*x)}$ 元`, size: 16, color: '#5a3fd6' },
      { type: 'text', x: P * sx / 2, y: top + 2.3, text: `收入剛好 ${target} 元，售價不低於成本！`, size: 15, color: '#16824f', show: `(${P}-x)*(${N}+${m}*x)==${target} && ${P}-x>=${cost}` },
      { type: 'text', x: P * sx / 2, y: top + 2.3, text: '收入對了，可是售價低於成本：不合', size: 15, color: C.red, show: `(${P}-x)*(${N}+${m}*x)==${target} && ${P}-x<${cost}` },
    ],
    readouts: [{ label: '收入（元）', expr: `(${P}-x)*(${N}+${m}*x)` }],
    caption: `每降價 1 元多賣 ${m} ${unit}：收入＝售價×數量。長方形越寬售價越高、越高賣得越多。`,
  };
}

/**
 * 黃金分割：長 total 的線段分成長段 x、短段 total−x，比較「全長：長段」與「長段：短段」。
 */
export function goldenBar({ total, min, max, value, tol = 0.03 }) {
  const k = 10 / total;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0, yMax: 6, aspect: 'fill' },
    params: [{ id: 'x', label: '長段 $x$（公分）', min, max, step: 1, value }],
    shapes: [
      { type: 'segment', points: [[1, 3], [`1+x*${k}`, 3]], color: C.blue, width: 9 },
      { type: 'segment', points: [[`1+x*${k}`, 3], [11, 3]], color: C.orange, width: 9 },
      { type: 'text', x: `1+x*${k}/2`, y: 3.8, text: '長段 $x={x}$', size: 15, color: C.blue },
      { type: 'text', x: `(12+x*${k})/2`, y: 2.2, text: `短段 $${total}-x={${total}-x}$`, size: 15, color: C.orange },
      { type: 'text', x: 6, y: 5.2, text: `全長 ${total}`, size: 15, color: C.ink },
      { type: 'text', x: 6, y: 1.1, text: '兩個比值幾乎相等了！', size: 16, color: '#16824f', show: `abs(${total}/x-x/(${total}-x))<${tol}` },
      { type: 'text', x: 6, y: 1.1, text: '兩個比值還差很多', size: 15, color: C.orange, show: `abs(${total}/x-x/(${total}-x))>=${tol}` },
    ],
    readouts: [
      { label: `全長÷長段 $${total}\\div x$`, expr: `${total}/x`, digits: 3 },
      { label: '長段÷短段', expr: `x/(${total}-x)`, digits: 3 },
    ],
    caption: '黃金比例：全長：長段＝長段：短段。只能取整數時，找兩個比值最接近的。',
  };
}
