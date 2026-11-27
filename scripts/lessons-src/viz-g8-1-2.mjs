// 八上 1-2 多項式的加減：多項式的 LaTeX、橫式／直式逐步解題、代數磚（x²、x、1 瓷磚）的可操作視覺化。
// 多項式一律用「項的陣列」表示：[[係數, 次數], …]，依題目寫的順序（不自動排序），係數是整數。
// 橫式的每一行（去括號、同類項放一起、合併）都由程式從同一組係數產生，不手寫，避免算式和答案對不起來。
import { C } from './viz.mjs';

const S = String.raw;
export const mono = (d, v = 'x') => (d === 0 ? '' : d === 1 ? v : `${v}^${d}`);
/** 一項的 LaTeX：first 為真時正數不寫 ＋。係數 ±1 且不是常數項時省略 1。 */
export function tt(c, d, first = false, v = 'x') {
  const a = Math.abs(c);
  const body = a === 1 && d > 0 ? mono(d, v) : `${a}${mono(d, v)}`;
  return first ? (c < 0 ? '-' : '') + body : (c < 0 ? '-' : '+') + body;
}
/** 多項式（依寫的順序）的 LaTeX。 */
export const pl = (terms, v = 'x') => (terms.length ? terms.map(([c, d], i) => tt(c, d, i === 0, v)).join('') : '0');
/** SymPy 字串（給核算程式）。 */
export const py = (terms) => (terms.length ? terms.map(([c, d]) => `${c >= 0 ? '+' : '-'}${Math.abs(c)}${d ? `*x**${d}` : ''}`).join('') : '0');
/** ops＝[['+', 項], ['-', 項], …]（第一個一律 '+'）：題目 (A)+(B)−(C) 的 LaTeX。 */
export const opsTex = (ops, v = 'x') => ops.map(([s, t], i) => (i === 0 ? '' : s) + `(${pl(t, v)})`).join('');
export const opsPy = (ops) => ops.map(([s, t], i) => (i === 0 && s === '+' ? '' : s) + `(${py(t)})`).join('');
/** 去括號：括號前是 − 的每一項都變號（依寫的順序）。 */
export const open = (ops) => ops.flatMap(([s, t]) => t.map(([c, d]) => [s === '-' ? -c : c, d]));
/** 合併同類項（依次數由高到低），回傳結果的項（係數 0 的項拿掉）。 */
export function combine(terms) {
  const m = new Map();
  for (const [c, d] of terms) m.set(d, (m.get(d) || 0) + c);
  return [...m.entries()].filter(([, c]) => c !== 0).sort((a, b) => b[0] - a[0]).map(([d, c]) => [c, d]);
}
export const result = (ops) => combine(open(ops));
export const coefOf = (terms, d) => terms.filter((t) => t[1] === d).reduce((s, t) => s + t[0], 0);
/** 同類項放在一起（課本寫法）：依次數由高到低分組，一組兩項以上加括號，例如 (x^2+3x^2)+(6x+2x)+(5+4)。 */
export function groupTex(terms, v = 'x') {
  const degs = [...new Set(terms.map((t) => t[1]))].sort((a, b) => b - a);
  return degs
    .map((d, i) => {
      const g = terms.filter((t) => t[1] === d);
      if (g.length > 1) return (i === 0 ? '' : '+') + `(${pl(g, v)})`;
      return tt(g[0][0], d, i === 0, v);
    })
    .join('');
}
/** 橫式的逐行算式（LaTeX，不含 $）：題目、去括號、同類項放一起、合併。 */
export function horizontalLines(ops, v = 'x') {
  const o = open(ops);
  return [opsTex(ops, v), `=${pl(o, v)}`, `=${groupTex(o, v)}`, `=${pl(combine(o), v)}`];
}
/** 降冪排列（係數 0 的項拿掉）。 */
export const desc = (terms) => [...terms].filter((t) => t[0] !== 0).sort((a, b) => b[1] - a[1]);
export const asc = (terms) => [...terms].filter((t) => t[0] !== 0).sort((a, b) => a[1] - b[1]);

/**
 * 直式的圖形：每個運算元依降冪排列、同類項對齊、缺項補 0（補的 0 用紅字），最後一列是結果。
 * 回傳 shapes；rowStep：寫出各列的步驟，sumStep：算出結果列的步驟。
 */
export function verticalShapes(ops, { x0 = 7, x1 = 11.6, top, gap = 1, size = 18, rowStep = 0, sumStep = 1, v = 'x', showSum = true, blank } = {}) {
  const all = ops.flatMap(([, t]) => t);
  const maxD = Math.max(...all.map((t) => t[1]));
  const degs = Array.from({ length: maxD + 1 }, (_, i) => maxD - i);
  const colX = degs.map((_, i) => x0 + ((x1 - x0) * (i + 0.5)) / degs.length);
  const shapes = [];
  ops.forEach(([s, t], r) => {
    const y = top - r * gap;
    degs.forEach((d, i) => {
      const has = t.some((q) => q[1] === d);
      const c = coefOf(t, d);
      shapes.push({ type: 'text', x: colX[i], y, text: `$${tt(c, d, i === 0, v)}$`, size, color: has ? C.ink : C.red, step: rowStep });
    });
    if (r === ops.length - 1) shapes.push({ type: 'text', x: x0 - 0.35, y, text: `$${s === '-' ? '-' : '+'})$`, size, color: C.ink, step: rowStep });
  });
  const lineY = top - (ops.length - 1) * gap - gap * 0.5;
  shapes.push({ type: 'segment', points: [[x0 - 0.6, lineY], [x1, lineY]], color: C.ink, width: 1.6, step: rowStep });
  if (showSum) {
    const res = open(ops);
    degs.forEach((d, i) => {
      const c = coefOf(res, d);
      const text = d === blank ? `$${i === 0 ? '' : '+'}\\square ${mono(d, v)}$` : `$${tt(c, d, i === 0, v)}$`;
      shapes.push({ type: 'text', x: colX[i], y: lineY - gap * 0.55, text, size, color: d === blank ? C.red : '#5a3fd6', step: sumStep });
    });
  }
  return { shapes, bottom: lineY - gap * 0.55, colX, degs };
}

/** 直式的半完成範例：兩列與結果列都已寫好，只有 blank 次的那一格留 □（紅字）；沒有逐步揭示，學生端公布前也看得到。 */
export function fadedVertical(ops, blank, { size = 21, caption = '直式已經對齊、補好 0，結果列紅色的 □ 換你。' } = {}) {
  const v = verticalShapes(ops, { x0: 3.5, x1: 10.5, top: 4.2, gap: 1.2, size, blank });
  for (const s of v.shapes) delete s.step;
  return { view: { xMin: 0, xMax: 12, yMin: 0.6, yMax: 5.2, aspect: 'fill' }, shapes: v.shapes, caption };
}

function litAtEnd(spec) {
  const last = spec.steps.length - 1;
  for (const s of spec.shapes) if (s.step !== undefined && !s.focus) s.focus = s.step === last ? [last] : [s.step, last];
  return spec;
}

/**
 * 例題的兩種解法並排（課本「解一 用橫式運算」「解二 用直式運算」）：
 * 左欄橫式四行（題目、去括號、同類項放一起、合併），右欄直式（對齊、補 0、係數相加減），最後一步全部點亮。
 */
export function twoWays(ops, { size = 18, sub = false } = {}) {
  const h = horizontalLines(ops);
  // 上半部橫式四行、下半部直式（投影片的圖寬約 400 px 時，左右並排會擠在一起，所以上下排）
  const shapes = h.map((t, i) => ({ type: 'text', x: 6.6, y: 9.4 - i * 1.05, text: `$${t}$`, size: i === 0 ? size + 1 : size, color: i === 3 ? '#5a3fd6' : C.ink, step: i }));
  const steps = ['題目', sub ? '去括號：括號前是 −，括號內每一項都變號' : '去括號', '同類項放在一起', '合併同類項：橫式的答案'];
  shapes.push({ type: 'text', x: 0.75, y: 9.4, text: '解一', size: 14, color: C.blue, step: 0 });
  shapes.push({ type: 'text', x: 0.75, y: 8.75, text: '橫式', size: 14, color: C.blue, step: 0 });
  shapes.push({ type: 'segment', points: [[0.2, 5.25], [11.8, 5.25]], color: '#c9d0ea', width: 1.2, dash: true, step: 4 });
  shapes.push({ type: 'text', x: 0.75, y: 4.5, text: '解二', size: 14, color: C.blue, step: 4 });
  shapes.push({ type: 'text', x: 0.75, y: 3.85, text: '直式', size: 14, color: C.blue, step: 4 });
  const v = verticalShapes(ops, { x0: 3, x1: 10, top: 4.5, gap: 1.05, size, rowStep: 4, sumStep: 5 });
  shapes.push(...v.shapes);
  steps.push('直式：依降冪排列，同類項對齊，缺項補 0（紅字）', sub ? '同類項的係數相減' : '同類項的係數相加', '兩種算法的答案相同');
  shapes.push({ type: 'text', x: 11.1, y: v.bottom, text: '相同', size: 14, color: '#16824f', step: 6 });
  return litAtEnd({ view: { xMin: 0, xMax: 12, yMin: v.bottom - 0.6, yMax: 10, aspect: 'fill' }, shapes, steps });
}

/** 只用直式（課本自我評量第 3 題的樣式）：先寫好兩列，再算結果列。 */
export function verticalOnly(ops, { size = 20, caption } = {}) {
  const v = verticalShapes(ops, { x0: 3.5, x1: 10.5, top: 4.2, gap: 1.2, size, rowStep: 0, sumStep: 1 });
  return litAtEnd({ view: { xMin: 0, xMax: 12, yMin: 0.6, yMax: 5.2, aspect: 'fill' }, shapes: v.shapes, steps: ['降冪排列、同類項對齊、缺項補 0', '同類項的係數相加（減）'], ...(caption ? { caption } : {}) });
}

/** 一般的逐行算式（不含 $ 的 LaTeX 或中文），每行一步；最後一步全部點亮。 */
export function chain(lines, captions, { size = 21, x = 6 } = {}) {
  const n = lines.length;
  return litAtEnd({
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x, y: n - i, text, size: i === 0 ? size + 1 : size, color: i === n - 1 ? '#5a3fd6' : C.ink, step: i })),
    steps: captions,
  });
}

/**
 * 錯誤分析：同學的作答全部在第 0 步就顯示（學生端公布前也看得到待訂正的那一行），
 * 第 1 步才出現「自己改正」的留空行。
 */
export function errorWork(lines, fixLine, { size = 20, caption = '圈出第一個錯誤的步驟，再從那一步改正。' } = {}) {
  const n = lines.length + 1;
  const shapes = lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, text, size, color: C.ink, step: 0, focus: [0, 1] }));
  shapes.push({ type: 'text', x: 6, y: 1, text: fixLine, size, color: C.red, step: 1, focus: [1] });
  return { view: { xMin: 0, xMax: 12, yMin: 0.3, yMax: n + 0.8, aspect: 'fill' }, shapes, steps: ['同學的作答（每一行都看得到）', '自己改正：從第一個錯誤的那一行重算'], caption };
}

/** 半完成範例：已完成的步驟全部直接顯示（沒有逐步揭示，學生端公布前也看得到），最後一行（留空）紅字。 */
export function faded(lines, { size = 20, caption = '前面的步驟都已經寫好，紅字的空格換你。' } = {}) {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, text, size: i === 0 ? size + 1 : size, color: i === n - 1 ? C.red : C.ink })),
    caption,
  };
}

/* ───────────── 代數磚：x²（紫）、x（藍）、1（綠） ───────────── */
const X = 2.4; // x 的畫圖長度（課本的 x 磚比 1 長很多）
function tileRow({ count, kind, x0, y0, max, gapX = 0.25 }) {
  // kind：'x2' 邊長 X 的正方形；'x' 寬 1、高 X 的長條；'1' 邊長 1 的小正方形
  const w = kind === 'x2' ? X : 1,
    h = kind === '1' ? 1 : X,
    fill = kind === 'x2' ? C.fViolet : kind === 'x' ? C.fBlue : C.fTeal,
    color = kind === 'x2' ? C.violet : kind === 'x' ? C.blue : C.teal,
    lab = kind === 'x2' ? '$x^2$' : kind === 'x' ? '$x$' : '$1$';
  const out = [];
  for (let i = 0; i < max; i++) {
    const show = typeof count === 'string' ? `${count}>${i}` : undefined;
    if (typeof count === 'number' && i >= count) break;
    const x = x0 + i * (w + gapX);
    out.push({ type: 'rect', x, y: y0, w, h, fill, color, width: 1.6, ...(show ? { show } : {}) });
    out.push({ type: 'text', x: x + w / 2, y: y0 + h / 2, text: lab, size: kind === 'x2' ? 16 : 13, color: '#3a3f66', ...(show ? { show } : {}) });
  }
  return out;
}

/**
 * 具體操作：用滑桿決定 x²、x、1 三種瓷磚的塊數，右邊即時寫出面積的多項式。
 * 操作題用：學生依題目拼出指定的面積（check 由課程頁設定，正解不寫進圖形條件）。
 */
export function tilesBuild({ a = 1, b = 1, c = 1, maxA = 3, maxB = 6, maxC = 6, caption } = {}) {
  const shapes = [
    { type: 'text', x: 1.3, y: 9.4, text: '$x^2$ 磚', size: 15, color: C.violet },
    ...tileRow({ count: 'a', kind: 'x2', x0: 3, y0: 8.1, max: maxA }),
    { type: 'text', x: 1.3, y: 6.5, text: '$x$ 磚', size: 15, color: C.blue },
    ...tileRow({ count: 'b', kind: 'x', x0: 3, y0: 5.3, max: maxB }),
    { type: 'text', x: 1.3, y: 3.6, text: '$1$ 磚', size: 15, color: C.teal },
    ...tileRow({ count: 'c', kind: '1', x0: 3, y0: 3.1, max: maxC }),
    { type: 'text', x: 7.6, y: 1.4, text: '總面積 $={a}\\cdot x^2+{b}\\cdot x+{c}$', size: 20, color: '#5a3fd6' },
  ];
  return {
    view: { xMin: 0, xMax: 15.2, yMin: 0.4, yMax: 11, aspect: 'equal' },
    params: [
      { id: 'a', label: '$x^2$ 磚（紫）幾塊', min: 0, max: maxA, step: 1, value: a },
      { id: 'b', label: '$x$ 磚（藍）幾塊', min: 0, max: maxB, step: 1, value: b },
      { id: 'c', label: '$1$ 磚（綠）幾塊', min: 0, max: maxC, step: 1, value: c },
    ],
    shapes,
    caption: caption ?? '大正方形邊長 x（面積 x²），長條長 x、寬 1（面積 x），小正方形邊長 1（面積 1）',
  };
}

/**
 * 具體操作：甲、乙兩區的瓷磚（固定）合到一起，學生用滑桿數出「兩區合起來」各種瓷磚幾塊。
 * left、right＝[x² 塊數, x 塊數, 1 塊數]。
 */
export function tilesMerge({ left, right, caption } = {}) {
  const block = (cnt, x0, y0, name) => [
    { type: 'text', x: x0 + 1.6, y: y0 + 3.4, text: name, size: 15, color: C.blue },
    ...tileRow({ count: cnt[0], kind: 'x2', x0, y0, max: cnt[0] }),
    ...tileRow({ count: cnt[1], kind: 'x', x0: x0 + cnt[0] * (X + 0.25), y0, max: cnt[1], gapX: 0.15 }),
    ...tileRow({ count: cnt[2], kind: '1', x0: x0 + cnt[0] * (X + 0.25) + cnt[1] * 1.15, y0, max: cnt[2], gapX: 0.15 }),
  ];
  const shapes = [
    ...block(left, 0.4, 8.2, '甲區'),
    ...block(right, 12.4, 8.2, '乙區'),
    { type: 'segment', points: [[0, 7.4], [24, 7.4]], color: '#c9d0ea', width: 1.2, dash: true },
    { type: 'text', x: 5.6, y: 6.8, text: '兩區合起來（拖拉滑桿）', size: 15, color: '#5a3fd6' },
    ...tileRow({ count: 'a', kind: 'x2', x0: 0.4, y0: 3.6, max: 5 }),
    ...tileRow({ count: 'b', kind: 'x', x0: 0.4, y0: 0.6, max: 9, gapX: 0.15 }),
    ...tileRow({ count: 'c', kind: '1', x0: 12.4, y0: 1.2, max: 6, gapX: 0.15 }),
    { type: 'text', x: 12, y: -0.8, text: '總面積 $={a}\\cdot x^2+{b}\\cdot x+{c}$', size: 18, color: '#5a3fd6' },
  ];
  return {
    view: { xMin: -0.4, xMax: 24.4, yMin: -1.8, yMax: 12.2, aspect: 'equal' },
    params: [
      { id: 'a', label: '合起來 $x^2$ 磚幾塊', min: 0, max: 5, step: 1, value: 0 },
      { id: 'b', label: '合起來 $x$ 磚幾塊', min: 0, max: 9, step: 1, value: 0 },
      { id: 'c', label: '合起來 $1$ 磚幾塊', min: 0, max: 6, step: 1, value: 0 },
    ],
    shapes,
    caption: caption ?? '同一種瓷磚（同類項）才能數在一起：x² 磚和 x 磚不能合成一種',
  };
}

/** 多項式的「項」與係數：把 ax²＋bx＋c 拆成相加的形式，三種顏色對應三項（逐步揭示）。 */
export function termsSplit(terms, { size = 22 } = {}) {
  const col = { 2: C.violet, 1: C.blue, 0: C.teal, 3: C.orange };
  const name = { 3: '$x^3$ 項', 2: '$x^2$ 項', 1: '$x$ 項', 0: '常數項' };
  const n = terms.length;
  const xs = terms.map((_, i) => 3 + (8.6 * (i + 0.5)) / n);
  const shapes = [
    { type: 'text', x: 6, y: 5.2, text: `$${pl(terms)}$`, size: size + 2, color: C.ink, step: 0 },
    { type: 'text', x: 2.2, y: 3.4, text: '$=$', size, color: C.ink, step: 1 },
    ...terms.map(([c, d], i) => ({ type: 'text', x: xs[i], y: 3.4, text: `$${i ? '+\\,' : ''}${c < 0 ? `(${tt(c, d, true)})` : tt(c, d, true)}$`, size, color: col[d] ?? C.ink, step: 1 })),
    ...terms.map(([, d], i) => ({ type: 'text', x: xs[i], y: 4.3, text: name[d], size: 15, color: col[d] ?? C.ink, step: 1 })),
    ...terms.map(([c, d], i) => ({ type: 'text', x: xs[i], y: 2.3, text: d === 0 ? `常數項 $${c}$` : `係數 $${c}$`, size: 16, color: col[d] ?? C.ink, step: 2 })),
  ];
  return litAtEnd({ view: { xMin: 0, xMax: 12, yMin: 1.6, yMax: 6, aspect: 'fill' }, shapes, steps: ['原來的多項式', '用加號隔開的每一部分是「項」（減號看成加上負數）', '每一項的數字部分（連同正負號）是係數'] });
}

export { S };
