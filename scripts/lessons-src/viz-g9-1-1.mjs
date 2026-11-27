// 九上 1-1 連比例的可操作視覺化（只給 g9-1-1.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。正解不寫死在圖形條件裡，條件一律跟著滑桿的值算。
import { C } from './viz.mjs';

const lit = (spec) => {
  const last = spec.steps.length - 1;
  for (const s of spec.shapes) if (s.step !== undefined && !s.focus) s.focus = s.step === last ? [last] : [s.step, last];
  return spec;
};
const PINK = 'rgba(229,72,77,.16)';

/**
 * 課本的連比對齊表（例 1、例 2、例 3 的解法）：
 * pre：表格上方的整行文字 [{ text, step }]；head：三個字母；rows：[{ cells: [三格], step, color? }]；
 * rules：在第幾列（rows 的索引）下面畫橫線；hl：{ col, rows: [列索引…] } 把共同量那一欄塗底。
 * 逐步揭示（steps＝captions），最後一步全部點亮。
 */
export function ratioTable({ pre = [], head, headStep = 0, rows, rules = [], hl, captions, size = 22, caption, cols = [3.2, 6, 8.8] }) {
  const shapes = [];
  const n = pre.length;
  const top = n + rows.length + 1.2;
  pre.forEach((p, i) => shapes.push({ type: 'text', x: 6, y: top - i, text: p.text, size: size - 1, color: C.ink, step: p.step }));
  const y0 = top - n - (n ? 0.3 : 0);
  const sep = [(cols[0] + cols[1]) / 2, (cols[1] + cols[2]) / 2];
  head.forEach((h, i) => shapes.push({ type: 'text', x: cols[i], y: y0, text: `$${h}$`, size, color: C.violet, step: headStep }));
  sep.forEach((sx) => shapes.push({ type: 'text', x: sx, y: y0, text: '：', size, color: C.violet, step: headStep }));
  rows.forEach((row, r) => {
    const yy = y0 - 1 - r;
    if (hl && hl.rows.includes(r)) shapes.push({ type: 'rect', x: cols[hl.col] - 0.7, y: yy - 0.38, w: 1.4, h: 0.76, fill: PINK, color: 'rgba(229,72,77,.4)', width: 1, step: row.step });
    row.cells.forEach((c, i) => {
      if (c === '' || c === undefined) return;
      shapes.push({ type: 'text', x: cols[i], y: yy, text: c, size, color: row.color ?? C.ink, step: row.step });
    });
    // 冒號：這一格有字、而且左邊有字
    for (let i = 1; i < 3; i++)
      if (row.cells[i] && row.cells.slice(0, i).some(Boolean)) shapes.push({ type: 'text', x: i === 1 ? sep[0] : row.cells[1] ? sep[1] : sep[1], y: yy, text: '：', size, color: row.color ?? C.ink, step: row.step });
    if (rules.includes(r)) shapes.push({ type: 'segment', points: [[cols[0] - 1.3, yy - 0.5], [cols[2] + 1.3, yy - 0.5]], color: '#6b7394', width: 1.5, step: row.step });
  });
  return lit({
    view: { xMin: 0, xMax: 12, yMin: y0 - rows.length - 0.8, yMax: top + 0.7, aspect: 'fill' },
    shapes,
    steps: captions,
    ...(caption ? { caption } : {}),
  });
}

/** 一列格子（每格寬 w 的運算式）：從 x0 起畫 n 格，y 為列中心。 */
function blocks(n, w, x0, y, fill, color, extra = {}) {
  const out = [];
  for (let i = 0; i < n; i++) out.push({ type: 'rect', x: `${x0}+${i}*(${w})`, y: y - 0.32, w, h: 0.64, fill, color, width: 1.2, ...extra });
  return out;
}

/**
 * 比例磚（鮮奶的營養成分）：拖拉容量 v（毫升），蛋白質、脂肪、糖各是 3、4、5 格，每格 v/100 公克。
 * 格數不變、每格大小跟著容量變。合計剛好 target 公克時顯示提示（條件跟著滑桿的值算）。
 */
export function milkBlocks({ target = 48, max = 500, value = 100, k = [3, 4, 5], names = ['蛋白質', '脂肪', '糖'] }) {
  const s = 0.8;
  const w = `v/100*${s}`;
  const fills = [C.fViolet, C.fBlue, C.fOrange];
  const cols = [C.violet, C.blue, C.orange];
  const shapes = [];
  const sum = k.reduce((a, b) => a + b, 0);
  k.forEach((n, i) => {
    const yy = 3.2 - i * 1.15;
    shapes.push({ type: 'text', x: -2.4, y: yy, text: names[i], size: 16, color: cols[i] });
    shapes.push(...blocks(n, w, 0, yy, fills[i], cols[i]));
    shapes.push({ type: 'text', x: `${n}*${w}+2.6`, y: yy, text: `{${n}*v/100} 公克`, size: 15, color: cols[i] });
  });
  shapes.push({ type: 'text', x: 9, y: 4.6, text: `{v} 毫升：重量比 {3*v/100}:{4*v/100}:{5*v/100}`, size: 17, color: C.ink });
  shapes.push({ type: 'text', x: 9, y: -0.4, text: `合計 {${sum}*v/100} 公克`, size: 16, color: '#5a3fd6' });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `剛好 ${target} 公克！`, size: 16, color: '#16824f', show: `${sum}*v/100==${target}` });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `比 ${target} 公克少`, size: 15, color: C.orange, show: `${sum}*v/100<${target}` });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `比 ${target} 公克多`, size: 15, color: C.red, show: `${sum}*v/100>${target}` });
  return {
    view: { xMin: -4.2, xMax: 23, yMin: -1.8, yMax: 5.2, aspect: 'fill' },
    params: [{ id: 'v', label: '鮮奶容量（毫升）', min: 50, max, step: 50, value }],
    shapes,
    readouts: [{ label: '每一格（公克）', expr: 'v/100', digits: 1 }],
    caption: '每 100 毫升含蛋白質 3、脂肪 4、糖 5 公克。拖拉容量，觀察每一格的大小與格數。',
  };
}

/**
 * 共同量對齊：p:q＝a:b（第一列，乘以 m）、p:s＝c:d（第二列，乘以 n），拖拉 m、n 讓兩列的共同量一樣。
 * col1：共同量在哪一欄（0＝x、1＝y、2＝z），兩列另一個量所在的欄 o1、o2。
 */
export function alignPlay({ a, b, c, d, col = 0, o1 = 1, o2 = 2, max = 8, head = ['x', 'y', 'z'] }) {
  const X = [3.2, 6, 8.8];
  const u = 0.32;
  const shapes = [];
  head.forEach((h, i) => shapes.push({ type: 'text', x: X[i], y: 6.2, text: `$${h}$`, size: 22, color: C.violet }));
  // 第一列
  shapes.push({ type: 'text', x: X[col], y: 5.1, text: '{' + `${a}*m` + '}', size: 22, color: C.blue });
  shapes.push({ type: 'text', x: X[o1], y: 5.1, text: '{' + `${b}*m` + '}', size: 22, color: C.blue });
  shapes.push({ type: 'text', x: 0.9, y: 5.1, text: `×{m}`, size: 17, color: C.blue });
  // 第二列
  shapes.push({ type: 'text', x: X[col], y: 4.1, text: '{' + `${c}*n` + '}', size: 22, color: C.orange });
  shapes.push({ type: 'text', x: X[o2], y: 4.1, text: '{' + `${d}*n` + '}', size: 22, color: C.orange });
  shapes.push({ type: 'text', x: 0.9, y: 4.1, text: `×{n}`, size: 17, color: C.orange });
  shapes.push({ type: 'rect', x: X[col] - 0.75, y: 3.6, w: 1.5, h: 2, fill: 'rgba(22,130,79,.14)', color: '#16824f', width: 1.5, show: `${a}*m==${c}*n` });
  // 共同量的長條：上一條 a·m 格、下一條 c·n 格
  shapes.push({ type: 'rect', x: 0.6, y: 2.2, w: `${a}*m*${u}`, h: 0.5, fill: C.fBlue, color: C.blue, width: 1.2 });
  shapes.push({ type: 'rect', x: 0.6, y: 1.4, w: `${c}*n*${u}`, h: 0.5, fill: C.fOrange, color: C.orange, width: 1.2 });
  shapes.push({ type: 'text', x: 0.3, y: 2.45, text: `$${head[col]}$`, size: 15, color: C.blue });
  shapes.push({ type: 'text', x: 0.3, y: 1.65, text: `$${head[col]}$`, size: 15, color: C.orange });
  shapes.push({ type: 'text', x: 6, y: 0.6, text: `兩列的 $${head[col]}$ 一樣了，而且數字最小：可以寫成一個連比`, size: 16, color: '#16824f', show: `${a}*m==${c}*n && gcd(m,n)==1` });
  shapes.push({ type: 'text', x: 6, y: 0.6, text: `已經對齊成 {${a}*m}，還能再縮小嗎？`, size: 16, color: C.orange, show: `${a}*m==${c}*n && gcd(m,n)>1` });
  shapes.push({ type: 'text', x: 6, y: 0.6, text: `兩列的 $${head[col]}$ 還不一樣`, size: 16, color: C.red, show: `${a}*m!=${c}*n` });
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.1, yMax: 6.8, aspect: 'fill' },
    params: [
      { id: 'm', label: '第一個比乘以 m', min: 1, max, step: 1, value: 1 },
      { id: 'n', label: '第二個比乘以 n', min: 1, max, step: 1, value: 1 },
    ],
    shapes,
    caption: `第一列是 $${head[0]}:${head[o1]}=${a}:${b}$ 的前後項同乘以 $m$，第二列是 $${head[col]}:${head[o2]}=${c}:${d}$ 同乘以 $n$。`,
  };
}

/** 等式的天平長條：上面 p 段 x、下面 q 段 y（px 與 qy），拖拉 x、y 讓兩條一樣長。 */
export function eqBars({ p, q, max = 9 }) {
  const u = 0.55;
  const shapes = [];
  for (let i = 0; i < p; i++) shapes.push({ type: 'rect', x: `0.8+${i}*x*${u}`, y: 3.3, w: `x*${u}`, h: 0.7, fill: C.fBlue, color: C.blue, width: 1.3 });
  for (let i = 0; i < q; i++) shapes.push({ type: 'rect', x: `0.8+${i}*y*${u}`, y: 1.9, w: `y*${u}`, h: 0.7, fill: C.fOrange, color: C.orange, width: 1.3 });
  shapes.push({ type: 'text', x: 0.3, y: 3.65, text: `${p}x`, size: 15, color: C.blue });
  shapes.push({ type: 'text', x: 0.3, y: 2.25, text: `${q}y`, size: 15, color: C.orange });
  shapes.push({ type: 'text', x: 9, y: 5, text: `$${p}x={${p}*x}$，$${q}y={${q}*y}$`, size: 18, color: C.ink });
  shapes.push({ type: 'text', x: 9, y: 0.9, text: '一樣長！此時 $x:y={x}:{y}$', size: 17, color: '#16824f', show: `${p}*x==${q}*y` });
  shapes.push({ type: 'text', x: 9, y: 0.9, text: '還不一樣長', size: 16, color: C.red, show: `${p}*x!=${q}*y` });
  return {
    view: { xMin: -0.4, xMax: 18, yMin: 0.3, yMax: 5.6, aspect: 'fill' },
    params: [
      { id: 'x', label: '$x$', min: 1, max, step: 1, value: 1 },
      { id: 'y', label: '$y$', min: 1, max, step: 1, value: 1 },
    ],
    shapes,
    caption: `上面是 ${p} 段一樣長的 $x$，下面是 ${q} 段一樣長的 $y$。`,
  };
}

/** 按比例分配（比例磚）：三列各 k[i] 格、每格 r，合計剛好 total 時顯示提示。 */
export function shareBlocks({ k, names, total, unit, max = 100, step = 10, value = 10, s = 0.035 }) {
  const fills = [C.fViolet, C.fBlue, C.fOrange];
  const cols = [C.violet, C.blue, C.orange];
  const shapes = [];
  const sum = k.reduce((a, b) => a + b, 0);
  k.forEach((n, i) => {
    const yy = 3.2 - i * 1.15;
    shapes.push({ type: 'text', x: -1.8, y: yy, text: names[i], size: 16, color: cols[i] });
    shapes.push(...blocks(n, `r*${s}`, 0, yy, fills[i], cols[i]));
    shapes.push({ type: 'text', x: `${n}*r*${s}+2.4`, y: yy, text: `{${n}*r} ${unit}`, size: 15, color: cols[i] });
  });
  shapes.push({ type: 'text', x: 9, y: 4.6, text: `每一份 $r={r}$ ${unit}`, size: 17, color: C.ink });
  shapes.push({ type: 'text', x: 9, y: -0.4, text: `合計 {${sum}*r} ${unit}`, size: 16, color: '#5a3fd6' });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `剛好 ${total} ${unit}！`, size: 16, color: '#16824f', show: `${sum}*r==${total}` });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `比 ${total} ${unit}少`, size: 15, color: C.orange, show: `${sum}*r<${total}` });
  shapes.push({ type: 'text', x: 9, y: -1.2, text: `比 ${total} ${unit}多`, size: 15, color: C.red, show: `${sum}*r>${total}` });
  return {
    view: { xMin: -3.6, xMax: 23, yMin: -1.8, yMax: 5.2, aspect: 'fill' },
    params: [{ id: 'r', label: `每一份 $r$（${unit}）`, min: step, max, step, value }],
    shapes,
    caption: `三杯的量是 ${k.join(':')}：分別是 ${k.map((n) => `${n === 1 ? '' : n}r`).join('、')}。`,
  };
}

/**
 * 重疊的兩段（例 7 的想法圖）：上面 AC、下面 BD，重疊 BC，AB:BC:CD＝parts（照比例畫）。
 * lines：圖下方逐步出現的算式（從 step 1 起），captions 的數量＝lines 數＋1。
 */
export function overlapSteps({ parts, names = ['', ''], total, lines, captions, labels = ['A', 'B', 'C', 'D'], size = 20, r1, r2 }) {
  const W = 10;
  const s = W / parts.reduce((a, b) => a + b, 0);
  const X = [1, 1 + parts[0] * s, 1 + (parts[0] + parts[1]) * s, 1 + W];
  const top = lines.length + 4.2;
  const shapes = [
    { type: 'rect', x: X[0], y: top - 0.3, w: X[2] - X[0], h: 0.45, fill: 'rgba(47,125,74,.25)', color: '#2f7d4a', width: 1.5, step: 0, focus: [0] },
    { type: 'rect', x: X[1], y: top - 1.0, w: X[3] - X[1], h: 0.45, fill: 'rgba(160,97,43,.25)', color: '#a0612b', width: 1.5, step: 0, focus: [0] },
  ];
  if (names[0]) shapes.push({ type: 'text', x: (X[0] + X[2]) / 2, y: top + 0.5, text: names[0], size: 14, color: '#2f7d4a', step: 0, focus: [0] });
  if (names[1]) shapes.push({ type: 'text', x: (X[1] + X[3]) / 2, y: top - 1.45, text: names[1], size: 14, color: '#a0612b', step: 0, focus: [0] });
  X.forEach((xx, i) => {
    shapes.push({ type: 'segment', points: [[xx, top + 0.25], [xx, top - 1.9]], color: '#8a90a8', width: 1, dash: true, step: 0, focus: [0] });
    shapes.push({ type: 'text', x: xx, y: top - 2.25, text: `$${labels[i]}$`, size: 16, color: C.ink, step: 0, focus: [0] });
  });
  shapes.push({ type: 'text', x: (X[0] + X[3]) / 2, y: top - 2.9, text: `全長 ${total} 公分`, size: 15, color: C.ink, step: 0, focus: [0] });
  if (r1) shapes.push({ type: 'text', x: (X[0] + X[2]) / 2, y: top + 0.5 + (names[0] ? 0.55 : 0), text: r1, size: 15, color: '#2f7d4a', step: 1 });
  if (r2) shapes.push({ type: 'text', x: (X[1] + X[3]) / 2, y: top - 1.45 - (names[1] ? 0.55 : 0), text: r2, size: 15, color: '#a0612b', step: 1 });
  lines.forEach((t, i) => shapes.push({ type: 'text', x: 6, y: lines.length - i, text: t, size, color: i === lines.length - 1 ? '#5a3fd6' : C.ink, step: i + 1 }));
  const all = captions.map((_, i) => i);
  for (const sh of shapes) if (sh.focus && sh.focus.length === 1 && sh.focus[0] === 0) sh.focus = all;
  return lit({ view: { xMin: 0, xMax: 12, yMin: 0.3, yMax: top + 1.4, aspect: 'fill' }, shapes, steps: captions });
}
