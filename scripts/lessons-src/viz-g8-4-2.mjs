// 八上 4-2 配方法與公式解的可操作視覺化（只給 g8-4-2.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
// 原則（2026-11-26 Codex 審核意見）：圖形的 show 條件一律跟著操作值算（例如「(x−2)² 是不是等於 25」），
// 不把題目要的答案（某個 x、某個 n）直接寫成條件。
import { C } from './viz.mjs';

const GREEN = '#16824f';
/** x＋h 的 LaTeX（h 是整數或分數字串）。 */
const xh = (h) => (h === 0 ? 'x' : h > 0 ? `x+${h}` : `x-${-h}`);

/** 數線：min～max 對到 x0～x1（畫圖座標），回傳圖形與座標換算函式（運算式字串）。 */
function numberLine(min, max, x0, x1, y, every = 1) {
  const sc = (x1 - x0) / (max - min);
  const pos = (e) => `${x0}+((${e})-(${min}))*${sc}`;
  const shapes = [{ type: 'segment', points: [[x0 - 0.3, y], [x1 + 0.3, y]], color: '#6b7394', width: 1.5 }];
  for (let i = min; i <= max; i += every) {
    const px = x0 + (i - min) * sc;
    shapes.push({ type: 'segment', points: [[px, y - 0.12], [px, y + 0.12]], color: '#6b7394', width: 1.3 });
    shapes.push({ type: 'text', x: px, y: y - 0.5, text: String(i).replace('-', '−'), size: 12, color: '#6b7394' });
  }
  return { shapes, pos };
}

/**
 * 平方根解法的具體操作：正方形的邊長是 x＋h（取絕對值畫），拖拉 x 讓面積等於 k。
 * 面積＝k 時點變綠；邊長是負數時提醒「x＋h 是負的，平方一樣是正的」。
 */
export function squareSide({ h, k, min, max, value }) {
  const side = `abs(x+(${h}))`;
  const val = `(x+(${h}))*(x+(${h}))`;
  const nl = numberLine(min, max, 0.6, 16.4, -1.6, 1);
  return {
    view: { xMin: -0.6, xMax: 17.4, yMin: -2.8, yMax: 10.6, aspect: 'equal' },
    params: [{ id: 'x', label: '$x$', min, max, step: 1, value }],
    shapes: [
      { type: 'rect', x: 0.6, y: 0, w: side, h: side, fill: 'rgba(123,97,255,.22)', color: C.violet, width: 2, show: `${side}>0` },
      { type: 'text', x: `0.6+${side}/2`, y: `${side}+0.6`, text: `邊長 $|${xh(h)}|={${side}}$`, size: 15, color: C.ink, show: `${side}>0` },
      { type: 'text', x: 13, y: 9.3, text: `$(${xh(h)})^2=${k}$`, size: 22, color: C.ink },
      { type: 'text', x: 13, y: 7.8, text: `$${xh(h)}={x+(${h})}$`, size: 19, color: C.blue },
      { type: 'text', x: 13, y: 6.6, text: `$(${xh(h)})^2={${val}}$`, size: 19, color: '#5a3fd6' },
      { type: 'text', x: 13, y: 5.2, text: `剛好 ${k}：$x={x}$ 是解`, size: 17, color: GREEN, show: `${val}==${k}` },
      { type: 'text', x: 13, y: 5.2, text: `比 ${k} 小`, size: 16, color: C.orange, show: `${val}<${k}` },
      { type: 'text', x: 13, y: 5.2, text: `比 ${k} 大`, size: 16, color: C.red, show: `${val}>${k}` },
      { type: 'text', x: 13, y: 4.0, text: `$${xh(h)}$ 是負數，平方還是正的`, size: 14, color: '#6b7394', show: `x+(${h})<0` },
      ...nl.shapes,
      { type: 'point', x: nl.pos('x'), y: -1.6, color: C.violet, show: `${val}!=${k}` },
      { type: 'point', x: nl.pos('x'), y: -1.6, color: GREEN, show: `${val}==${k}` },
    ],
    readouts: [{ label: `$(${xh(h)})^2$`, expr: val }],
    caption: `正方形的邊長是 $|${xh(h)}|$；$${xh(h)}$ 是正數或負數時，平方都等於邊長的平方。`,
  };
}

/**
 * x²＋mx 的配方（課本附件 8）：1 個 x²、m 個 x 長條平分到右邊與下面，角落要補幾個 1？
 * 參數 m（偶數）與 n（補的 1 的個數）；角落的小正方形依序補上，補滿 (m/2)² 個才是大正方形。
 * rhs：給方程式 x²＋mx＝rhs 時，旁邊同步顯示「兩邊同加 n」。
 */
export function tiles({ m = 6, n = 0, mMax = 10, nMax = 30, L = 4, rhs = null, fixedM = false } = {}) {
  const half = fixedM ? m / 2 : mMax / 2;
  const s = fixedM ? String(m / 2) : 'm/2';
  const M = fixedM ? String(m) : '{m}',
    S2 = fixedM ? String(m / 2) : '{m/2}';
  const shapes = [
    { type: 'rect', x: 0, y: s, w: L, h: L, fill: 'rgba(123,97,255,.26)', color: C.violet, width: 2 },
    { type: 'text', x: L / 2, y: `${s}+${L / 2}`, text: '$x^2$', size: 20, color: '#5a3fd6' },
  ];
  for (let i = 0; i < half; i++) {
    shapes.push({ type: 'rect', x: L + i, y: s, w: 1, h: L, fill: C.fBlue, color: C.blue, show: `${s}>${i}` });
    shapes.push({ type: 'text', x: L + i + 0.5, y: `${s}+${L / 2}`, text: '$x$', size: 14, color: '#1d4fa3', show: `${s}>${i}` });
    shapes.push({ type: 'rect', x: 0, y: `${s}-1-${i}`, w: L, h: 1, fill: C.fBlue, color: C.blue, show: `${s}>${i}` });
    shapes.push({ type: 'text', x: L / 2, y: `${s}-0.5-${i}`, text: '$x$', size: 14, color: '#1d4fa3', show: `${s}>${i}` });
  }
  // 角落：第 r 列、第 c 行的小正方形是第 r·(m/2)＋c＋1 個
  for (let r = 0; r < half; r++)
    for (let c = 0; c < half; c++)
      shapes.push({
        type: 'rect', x: L + c, y: `${s}-1-${r}`, w: 1, h: 1, fill: C.fTeal, color: C.teal,
        show: `${s}>${r} && ${s}>${c} && n>${r}*${s}+${c}`,
      });
  // 角落的缺口（虛線框）
  shapes.push(
    { type: 'segment', points: [[L, 0], [`${L}+${s}`, 0]], color: '#9aa3c0', width: 1.4, dash: true },
    { type: 'segment', points: [[`${L}+${s}`, 0], [`${L}+${s}`, s]], color: '#9aa3c0', width: 1.4, dash: true },
  );
  const top = L + half + 1.3;
  shapes.push(
    { type: 'text', x: (L + half) / 2 + 2, y: top + 1.1, text: `$x^2+${M}x+{n}$`, size: 20, color: C.ink },
    { type: 'text', x: (L + half) / 2 + 2, y: top, text: `拼成邊長 $x+${S2}$ 的大正方形！`, size: 16, color: GREEN, show: `n==${s}*${s}` },
    { type: 'text', x: (L + half) / 2 + 2, y: top, text: '角落還有空格', size: 15, color: C.orange, show: `n<${s}*${s}` },
    { type: 'text', x: (L + half) / 2 + 2, y: top, text: '小正方形太多了，放不進角落', size: 15, color: C.red, show: `n>${s}*${s}` },
  );
  if (rhs !== null) {
    shapes.push(
      { type: 'text', x: L + half + 3.6, y: 4.2, text: '兩邊同加 $n={n}$：', size: 15, color: '#6b7394' },
      { type: 'text', x: L + half + 3.6, y: 3.1, text: `$x^2+${M}x+{n}=${rhs}+{n}$`, size: 17, color: C.ink },
      { type: 'text', x: L + half + 3.6, y: 1.8, text: `$(x+${S2})^2=${rhs}+{n}$`, size: 19, color: GREEN, show: `n==${s}*${s}` },
    );
  }
  const params = [];
  if (!fixedM) params.push({ id: 'm', label: '$x$ 長條的個數 $m$', min: 2, max: mMax, step: 2, value: m });
  params.push({ id: 'n', label: '補上的小正方形 $1$ 的個數', min: 0, max: nMax, step: 1, value: n });
  return {
    view: { xMin: -1, xMax: rhs !== null ? L + half + 7.6 : L + half + 4.2, yMin: -0.8, yMax: top + 2, aspect: 'equal' },
    params,
    shapes,
    caption: 'x 長條平分成兩半，一半放右邊、一半放下面；角落要補幾個小正方形？',
  };
}

/**
 * (x＋h)²＝k：拖拉 k，數線上看解。k＞0 兩個解、k＝0 一個解（重根）、k＜0 沒有數的平方是負的（無解）。
 */
export function kViz({ h, min, max, kMin = -6, kMax = 9, value = 4, every = 1 }) {
  const nl = numberLine(min, max, 0.8, 11.2, 1.4, every);
  const c = -h;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.4, yMax: 7, aspect: 'fill' },
    params: [{ id: 'k', label: '右邊的數 $k$', min: kMin, max: kMax, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 6.3, text: `$(${xh(h)})^2={k}$`, size: 22, color: C.ink },
      { type: 'text', x: 6, y: 5.0, text: `$${xh(h)}=\\pm\\sqrt{k}$，$x=${c}\\pm\\sqrt{k}$`, size: 19, color: C.blue, show: 'k>0' },
      { type: 'text', x: 6, y: 3.9, text: '兩個不同的解', size: 17, color: GREEN, show: 'k>0' },
      { type: 'text', x: 6, y: 5.0, text: `$${xh(h)}=0$，$x=${c}$`, size: 19, color: C.blue, show: 'k==0' },
      { type: 'text', x: 6, y: 3.9, text: '只有一個解（重根）', size: 17, color: C.orange, show: 'k==0' },
      { type: 'text', x: 6, y: 5.0, text: '任何數的平方都不會是負數', size: 17, color: C.red, show: 'k<0' },
      { type: 'text', x: 6, y: 3.9, text: '沒有數能讓等號成立：無解', size: 17, color: C.red, show: 'k<0' },
      ...nl.shapes,
      { type: 'point', x: nl.pos(`${c}+sqrt(k)`), y: 1.4, color: GREEN, show: `k>0 && ${c}+sqrt(k)<=${max}` },
      { type: 'point', x: nl.pos(`${c}-sqrt(k)`), y: 1.4, color: GREEN, show: `k>0 && ${c}-sqrt(k)>=${min}` },
      { type: 'point', x: nl.pos(String(c)), y: 1.4, color: C.orange, show: 'k==0' },
    ],
    readouts: [{ label: '解的個數', expr: 'k>0 ? 2 : (k==0 ? 1 : 0)' }],
    caption: '左邊是一個數的平方。拖拉 k，觀察數線上的解有幾個。',
  };
}

/**
 * 判別式：x²＋bx＋c＝0，拖拉 c，看 b²−4ac 與解的個數（a＝1）。
 */
export function discViz({ b, cMin = -6, cMax = 10, value = 0, min, max }) {
  const D = `(${b * b}-4*c)`;
  const nl = numberLine(min, max, 0.8, 11.2, 1.3, 1);
  const bt = b === 0 ? '' : b > 0 ? `+${b === 1 ? '' : b}x` : `-${b === -1 ? '' : -b}x`;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.3, yMax: 7.2, aspect: 'fill' },
    params: [{ id: 'c', label: '常數項 $c$', min: cMin, max: cMax, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 6.5, text: `$x^2${bt}+({c})=0$`, size: 21, color: C.ink },
      { type: 'text', x: 6, y: 5.4, text: `$b^2-4ac=(${b})^2-4\\times1\\times({c})={${D}}$`, size: 18, color: '#5a3fd6' },
      { type: 'text', x: 6, y: 4.2, text: '判別式＞0：相異兩根', size: 17, color: GREEN, show: `${D}>0` },
      { type: 'text', x: 6, y: 4.2, text: '判別式＝0：重根', size: 17, color: C.orange, show: `${D}==0` },
      { type: 'text', x: 6, y: 4.2, text: '判別式＜0：無解', size: 17, color: C.red, show: `${D}<0` },
      ...nl.shapes,
      { type: 'point', x: nl.pos(`(${-b}+sqrt(${D}))/2`), y: 1.3, color: GREEN, show: `${D}>0 && (${-b}+sqrt(${D}))/2<=${max}` },
      { type: 'point', x: nl.pos(`(${-b}-sqrt(${D}))/2`), y: 1.3, color: GREEN, show: `${D}>0 && (${-b}-sqrt(${D}))/2>=${min}` },
      { type: 'point', x: nl.pos(`${-b}/2`), y: 1.3, color: C.orange, show: `${D}==0` },
    ],
    readouts: [{ label: '$b^2-4ac$', expr: D }],
    caption: '拖拉 c，觀察 b²−4ac 的值和數線上解的個數。',
  };
}

/** 分數係數 [分子, 分母] 的 LaTeX。 */
const fr = ([p, q], lead) => {
  const sign = p < 0 ? '-' : lead ? '' : '+';
  return q === 1 ? `${sign}${Math.abs(p)}` : `${sign}\\dfrac{${Math.abs(p)}}{${q}}`;
};

/**
 * 等號兩邊同乘 k（k 可以是負數）：看三個係數；都是整數而且 x² 的係數是正的時亮綠字。判斷只用 mod 與正負。
 */
export function scaleSigned({ a, b, c, kMin = -6, kMax = 6, value = 1 }) {
  const co = ([p, q]) => `(${p}*k/${q})`;
  const intOk = [a, b, c].map(([p, q]) => `mod(abs(${p}*k),${q})==0`).join(' && ');
  const ok = `${intOk} && ${co(a)}>0`;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 7, aspect: 'fill' },
    params: [{ id: 'k', label: '兩邊同乘 $k$', min: kMin, max: kMax, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 6.1, text: `原方程式：$${fr(a, true)}x^2${fr(b)}x${fr(c)}=0$`, size: 20, color: C.ink },
      { type: 'text', x: 6, y: 4.7, text: '同乘 $k={k}$：', size: 17, color: '#6b7394' },
      { type: 'text', x: 6, y: 3.6, text: `$({${co(a)}})x^2+({${co(b)}})x+({${co(c)}})=0$`, size: 20, color: C.ink, show: 'k!=0' },
      { type: 'text', x: 6, y: 3.6, text: '乘以 0 會變成 0＝0，不可以', size: 17, color: C.red, show: 'k==0' },
      { type: 'text', x: 6, y: 2.3, text: '右邊：$0$ 乘以任何數還是 $0$，解不會改變', size: 15, color: '#6b7394', show: 'k!=0' },
      { type: 'text', x: 6, y: 1.1, text: '三個係數都是整數，而且 $x^2$ 的係數是正的！', size: 17, color: GREEN, show: `k!=0 && ${ok}` },
      { type: 'text', x: 6, y: 1.1, text: '還有係數不是整數，或 $x^2$ 的係數是負的', size: 15, color: C.orange, show: `k!=0 && !(${ok})` },
    ],
    readouts: [
      { label: '$a$', expr: co(a), digits: 3 },
      { label: '$b$', expr: co(b), digits: 3 },
      { label: '$c$', expr: co(c), digits: 3 },
    ],
    caption: '等量公理：兩邊同乘一個不是 0 的數，每一項都要乘，解不變。',
  };
}

/**
 * 同除以 d：把 x² 的係數變成 1（例 7 的第一步）。a、b、c 是整數。
 */
export function divideViz({ a, b, c, max = 6, value = 1 }) {
  const co = (v) => `(${v}/d)`;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.5, yMax: 7, aspect: 'fill' },
    params: [{ id: 'd', label: '兩邊同除以 $d$', min: 1, max, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 6.1, text: `原方程式：$${a}x^2${b < 0 ? '' : '+'}${b}x${c < 0 ? '' : '+'}${c}=0$`, size: 20, color: C.ink },
      { type: 'text', x: 6, y: 4.7, text: '同除以 $d={d}$：', size: 17, color: '#6b7394' },
      { type: 'text', x: 6, y: 3.6, text: `$\\dfrac{${a}}{{d}}x^2${b < 0 ? '-' : '+'}\\dfrac{${Math.abs(b)}}{{d}}x${c < 0 ? '-' : '+'}\\dfrac{${Math.abs(c)}}{{d}}=0$`, size: 20, color: C.ink },
      { type: 'text', x: 6, y: 2.2, text: '$x^2$ 的係數是 $1$ 了，可以開始配方！', size: 17, color: GREEN, show: `${co(a)}==1` },
      { type: 'text', x: 6, y: 2.2, text: '$x^2$ 的係數還不是 $1$', size: 16, color: C.orange, show: `${co(a)}!=1` },
    ],
    readouts: [
      { label: '$x^2$ 的係數', expr: co(a), digits: 3 },
      { label: '$x$ 的係數', expr: co(b), digits: 3 },
      { label: '常數項', expr: co(c), digits: 3 },
    ],
    caption: '每一項都要除（常數項也是）；右邊的 0 除以任何不是 0 的數還是 0。',
  };
}
