// 八上 4-1 因式分解法解一元二次方程式的可操作視覺化（只給 g8-4-1.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
import { C } from './viz.mjs';

/** 一次式 ax＋b 的 LaTeX。 */
export const lin = (a, b, v = 'x') => {
  const head = a === 1 ? v : a === -1 ? `-${v}` : `${a}${v}`;
  return b === 0 ? head : `${head}${b > 0 ? '+' : '-'}${Math.abs(b)}`;
};
/** 運算式字串 a*x＋b（給滑桿用）。 */
const js = (a, b) => `(${a}*x+(${b}))`;

/**
 * 長方形菜園：寬 x、長 x＋k，拖拉 x 讓面積剛好等於 area（例：x(x＋5)＝84）。
 * 只有整數 x，畫成真實比例（aspect equal）。
 */
export function rectArea({ k, area, max = 12, value = 3 }) {
  const W = max + k;
  return {
    view: { xMin: -4.2, xMax: W + 1.5, yMin: -2.4, yMax: max + 2.6, aspect: 'equal' },
    params: [{ id: 'x', label: '寬 $x$（公尺）', min: 1, max, step: 1, value }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: `x+${k}`, h: 'x', fill: 'rgba(18,163,154,.22)', color: C.teal, width: 2 },
      { type: 'text', x: `(x+${k})/2`, y: -1.1, text: `長 $x+${k}={x+${k}}$`, size: 17, color: C.ink },
      { type: 'text', x: -2.2, y: 'x/2', text: '寬 $x={x}$', size: 17, color: C.ink },
      { type: 'text', x: `(x+${k})/2`, y: 'x+1', text: `面積 $x(x+${k})={x*(x+${k})}$`, size: 18, color: '#5a3fd6' },
      { type: 'text', x: W / 2, y: max + 1.6, text: `剛好 ${area} 平方公尺！`, size: 18, color: '#16824f', show: `x*(x+${k})==${area}` },
      { type: 'text', x: W / 2, y: max + 1.6, text: `面積比 ${area} 小，寬再大一點`, size: 16, color: C.orange, show: `x*(x+${k})<${area}` },
      { type: 'text', x: W / 2, y: max + 1.6, text: `面積比 ${area} 大，寬再小一點`, size: 16, color: C.red, show: `x*(x+${k})>${area}` },
    ],
    readouts: [{ label: `面積 $x(x+${k})$`, expr: `x*(x+${k})` }],
    caption: `長比寬多 ${k} 公尺，面積要是 ${area} 平方公尺：寬 $x$ 要滿足 $x(x+${k})=${area}$。`,
  };
}

/** 數線上 x 的位置（min～max 對到 1～11）。 */
const pos = (min, max, e) => `1+((${e})-(${min}))*${10 / (max - min)}`;
function line(min, max, y) {
  const s = [{ type: 'segment', points: [[0.7, y], [11.3, y]], color: '#6b7394', width: 1.5 }];
  for (let i = min; i <= max; i++) {
    const px = 1 + ((i - min) * 10) / (max - min);
    s.push({ type: 'segment', points: [[px, y - 0.12], [px, y + 0.12]], color: '#6b7394', width: 1.3 });
    s.push({ type: 'text', x: px, y: y - 0.5, text: String(i).replace('-', '−'), size: 12, color: '#6b7394' });
  }
  return s;
}

/**
 * 代入檢驗：拖拉 x，算出 ax²＋bx＋c 的值；等於 0 就是解（數線上把找到的解點亮）。
 */
export function plugViz({ a = 1, b, c, min = -3, max = 5, value = 0, caption }) {
  const val = `(${a}*x*x+(${b})*x+(${c}))`;
  const term = (k, body, first) => (k === 0 ? '' : `${k < 0 ? '-' : first ? '' : '+'}${Math.abs(k) === 1 ? '' : `${Math.abs(k)}\\times `}${body}`);
  // 負數代入加括號：x≥0、x<0 各一行
  const sub = (p) => `$${term(a, `${p}^2`, true)}${term(b, p)}${c ? (c > 0 ? `+${c}` : `-${-c}`) : ''}={${val}}$`;
  const shapes = [
    { type: 'text', x: 6, y: 6.3, text: `方程式：$${quad(a, b, c)}=0$`, size: 20, color: C.ink },
    { type: 'text', x: 6, y: 4.9, text: sub('{x}'), size: 21, color: C.ink, show: 'x>=0' },
    { type: 'text', x: 6, y: 4.9, text: sub('({x})'), size: 21, color: C.ink, show: 'x<0' },
    { type: 'text', x: 6, y: 3.7, text: `等號成立：$x={x}$ 是解`, size: 18, color: '#16824f', show: `${val}==0` },
    { type: 'text', x: 6, y: 3.7, text: `值不是 0：$x={x}$ 不是解`, size: 17, color: C.red, show: `${val}!=0` },
    ...line(min, max, 1.6),
    // 跟著滑桿的點：值是 0 變綠色（不在規格裡預先列出各個解，學生端資料才不會帶答案）
    { type: 'point', x: pos(min, max, 'x'), y: 1.6, color: C.violet, show: `${val}!=0` },
    { type: 'point', x: pos(min, max, 'x'), y: 1.6, color: '#16824f', show: `${val}==0` },
  ];
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 7, aspect: 'fill' },
    params: [{ id: 'x', label: '代入的 $x$', min, max, step: 1, value }],
    shapes,
    readouts: [{ label: `左式 $${quad(a, b, c)}$ 的值`, expr: val }],
    caption: caption ?? '把 x 換成數字算左式：值是 0（等號成立）才是解。',
  };
}

/** ax²＋bx＋c 的 LaTeX。 */
export function quad(a, b, c) {
  const t = [a === 1 ? 'x^2' : a === -1 ? '-x^2' : `${a}x^2`];
  if (b) t.push(`${b < 0 ? '-' : '+'}${Math.abs(b) === 1 ? '' : Math.abs(b)}x`);
  if (c) t.push(c < 0 ? `-${-c}` : `+${c}`);
  return t.join('');
}

/**
 * 相乘的機器：A＝ax＋b、B＝cx＋d，拖拉 x 看 A、B 與 A×B 的值；A×B＝0 時，看是哪一個因式等於 0。
 */
export function productViz({ A, B, min = -5, max = 6, value = 2, caption }) {
  const [a, b] = A,
    [c, d] = B,
    ea = js(a, b),
    eb = js(c, d);
  const shapes = [
    { type: 'text', x: 6, y: 6.4, text: `$(${lin(a, b)})(${lin(c, d)})=\\ ?$`, size: 21, color: C.ink },
    { type: 'text', x: 3.3, y: 5.1, text: `$A=${lin(a, b)}={${ea}}$`, size: 19, color: C.blue },
    { type: 'text', x: 8.7, y: 5.1, text: `$B=${lin(c, d)}={${eb}}$`, size: 19, color: C.violet },
    { type: 'text', x: 6, y: 3.95, text: `$A\\times B={${ea}*${eb}}$`, size: 21, color: C.ink },
    { type: 'rect', x: 1.2, y: 4.55, w: 4.2, h: 1.1, color: '#16824f', width: 2.5, show: `${ea}==0` },
    { type: 'rect', x: 6.6, y: 4.55, w: 4.2, h: 1.1, color: '#16824f', width: 2.5, show: `${eb}==0` },
    { type: 'text', x: 6, y: 2.95, text: 'A×B＝0：看看哪一個框亮了', size: 17, color: '#16824f', show: `${ea}*${eb}==0` },
    { type: 'text', x: 6, y: 2.95, text: '乘積不是 0：再換一個 x 試試', size: 16, color: C.orange, show: `${ea}*${eb}!=0` },
    ...line(min, max, 1.5),
    { type: 'point', x: pos(min, max, 'x'), y: 1.5, color: C.violet, show: `${ea}*${eb}!=0` },
    { type: 'point', x: pos(min, max, 'x'), y: 1.5, color: '#16824f', show: `${ea}*${eb}==0` },
  ];
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 7, aspect: 'fill' },
    params: [{ id: 'x', label: '$x$', min, max, step: 1, value }],
    shapes,
    readouts: [{ label: '$A\\times B$', expr: `${ea}*${eb}` }],
    caption: caption ?? '藍框、紫框亮起來＝那一個因式等於 0。',
  };
}

/**
 * 等號兩邊同乘 k：a、b、c 是分數係數 [分子, 分母]，拖拉 k 看三個係數；三個都是整數時亮綠字。
 * 判斷式只用 mod（不預先寫出答案 k）。
 */
export function scaleViz({ a, b, c, max = 24, value = 1 }) {
  // 係數一律用精確的分數顯示（分子 p·k、分母 q，不約分；全是整數時另一行寫整數），不出現近似的小數
  const frac = ([p, q], lead) => {
    const sign = p < 0 ? '-' : lead ? '' : '+';
    return `${sign}\\dfrac{${Math.abs(p)}}{${q}}`;
  };
  const kfrac = ([p, q], lead) => {
    const sign = p < 0 ? '-' : lead ? '' : '+';
    return `${sign}\\dfrac{{${Math.abs(p)}*k}}{${q}}`;
  };
  const co = ([p, q]) => `(${Math.abs(p)}*k/${q})`;
  const sg = ([p], lead) => (p < 0 ? '-' : lead ? '' : '+');
  const ok = [a, b, c].map(([p, q]) => `mod(${Math.abs(p)}*k,${q})==0`).join(' && ');
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 7, aspect: 'fill' },
    params: [{ id: 'k', label: '兩邊同乘 $k$', min: 1, max, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 6.1, text: `原方程式：$${frac(a, true)}x^2${frac(b)}x${frac(c)}=0$`, size: 21, color: C.ink },
      { type: 'text', x: 6, y: 4.7, text: '左右兩邊同乘 $k={k}$：', size: 18, color: '#6b7394' },
      { type: 'text', x: 6, y: 3.5, text: `$${kfrac(a, true)}x^2${kfrac(b)}x${kfrac(c)}=0\\times{k}$`, size: 21, color: C.ink },
      { type: 'text', x: 6, y: 2.2, text: `$=${sg(a, true)}{${co(a)}}x^2${sg(b)}{${co(b)}}x${sg(c)}{${co(c)}}=0$`, size: 21, color: '#16824f', show: ok },
      { type: 'text', x: 6, y: 1.1, text: '三個係數都是整數了！', size: 18, color: '#16824f', show: ok },
      { type: 'text', x: 6, y: 1.1, text: '還有係數不是整數（分子不是分母的倍數）', size: 16, color: C.orange, show: `!(${ok})` },
    ],
    caption: '等號左右兩邊同乘同一個不是 0 的數，每一項都要乘。',
  };
}
