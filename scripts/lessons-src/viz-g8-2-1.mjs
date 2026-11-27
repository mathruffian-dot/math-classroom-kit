// 八上 2-1 平方根的意義的可操作視覺化（只給 g8-2-1.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
// 原則（2026-11-26 Codex 審核意見）：圖形的 show 條件一律跟著操作值算（例如「s² 比 2 大還是小」「(3x＋1) 是不是等於 49」），
// 不把題目要的答案（某個 s、某個 x）直接寫成條件；滑桿範圍也避開同頁 IRS 要問的數。
import { C } from './viz.mjs';

const GREEN = '#16824f';
const GRAY = '#9aa3c0';

/** 數線：min～max 對到畫圖座標 x0～x1，回傳圖形與「值 → 畫圖座標」的運算式字串。 */
function numberLine(min, max, x0, x1, y, every = 1, label = (v) => String(v).replace('-', '−'), size = 12) {
  const sc = (x1 - x0) / (max - min);
  const pos = (e) => `${x0}+((${e})-(${min}))*${sc}`;
  const shapes = [{ type: 'segment', points: [[x0 - 0.3, y], [x1 + 0.3, y]], color: '#6b7394', width: 1.5 }];
  const n = Math.round((max - min) / every);
  for (let k = 0; k <= n; k++) {
    const v = +(min + k * every).toFixed(6);
    const px = x0 + (v - min) * sc;
    shapes.push({ type: 'segment', points: [[px, y - 0.12], [px, y + 0.12]], color: '#6b7394', width: 1.3 });
    if (label(v) !== '') shapes.push({ type: 'text', x: px, y: y - 0.5, text: label(v), size, color: '#6b7394' });
  }
  return { shapes, pos };
}

/**
 * a 堂具體操作：拖拉正方形的邊長 s，看面積 s² 和目標面積比大小。
 * 找不到平方剛好是 2 的小數：只會越來越接近（狀態文字由 s*s 和 target 比較產生）。
 */
export function squareExplore({ target = 2, min = 1, max = 2, step = 0.01, value = 1.2 } = {}) {
  const K = 3.2; // 1 單位長畫成 3.2 格
  return {
    view: { xMin: -0.8, xMax: 15.5, yMin: -1.2, yMax: 7.6, aspect: 'equal' },
    params: [{ id: 's', label: '邊長 $s$', min, max, step, value }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: K, h: K, fill: 'rgba(123,97,255,.10)', color: C.violet, width: 1.2, dash: true },
      { type: 'text', x: K / 2, y: K / 2, text: '面積 1', size: 12, color: '#6b7394' },
      { type: 'rect', x: 0, y: 0, w: 2 * K, h: 2 * K, color: C.orange, width: 1.2, dash: true },
      { type: 'text', x: 2 * K - 0.9, y: 2 * K - 0.5, text: '面積 4', size: 12, color: '#b4541a' },
      { type: 'rect', x: 0, y: 0, w: `s*${K}`, h: `s*${K}`, fill: 'rgba(47,128,237,.22)', color: C.blue, width: 2.2 },
      { type: 'brace', points: [[`s*${K}`, 0], [0, 0]], text: '$s={s}$' },
      { type: 'text', x: 11.2, y: 6.4, text: `目標：面積 ${target}`, size: 18, color: C.ink },
      { type: 'text', x: 11.2, y: 5.1, text: '$s^2={s*s}$', size: 20, color: '#1d4fa3' },
      { type: 'text', x: 11.2, y: 3.8, text: `比 ${target} 小，邊長再拉長一點`, size: 15, color: C.orange, show: `s*s<${target}` },
      { type: 'text', x: 11.2, y: 3.8, text: `比 ${target} 大，邊長再縮短一點`, size: 15, color: C.red, show: `s*s>${target}` },
      { type: 'text', x: 11.2, y: 2.6, text: `離 ${target} 只差 {abs(s*s-${target})}`, size: 14, color: '#6b7394' },
      { type: 'text', x: 11.2, y: 1.3, text: '已經很接近了，但還不是剛好', size: 14, color: GREEN, show: `abs(s*s-${target})<0.02` },
    ],
    readouts: [{ label: '面積 $s^2$', expr: 's*s', digits: 4 }],
    caption: `虛線是面積 1 和面積 4 的正方形；拖拉藍色正方形的邊長，看面積能不能剛好是 ${target}。`,
  };
}

/** a 堂圖式連結：面積 a 的正方形，邊長記為 √a，(√a)²＝a。a 的範圍避開同頁 IRS 問的數。 */
export function sqrtSquare({ a = 3, min = 1, max = 9 } = {}) {
  const K = 1.6;
  return {
    view: { xMin: -1.6, xMax: 14.6, yMin: -1.6, yMax: 6.4, aspect: 'equal' },
    params: [{ id: 'a', label: '正方形的面積 $a$', min, max, step: 1, value: a }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: `sqrt(a)*${K}`, h: `sqrt(a)*${K}`, fill: 'rgba(47,128,237,.22)', color: C.blue, width: 2.2 },
      { type: 'text', x: `sqrt(a)*${K}/2`, y: `sqrt(a)*${K}/2`, text: '面積 {a}', size: 15, color: '#1d4fa3' },
      { type: 'brace', points: [[0, 0], [0, `sqrt(a)*${K}`]], text: '$\\sqrt{\\,a}$' },
      { type: 'brace', points: [[`sqrt(a)*${K}`, 0], [0, 0]], text: '$\\sqrt{\\,a}$' },
      { type: 'text', x: 10.4, y: 4.6, text: '邊長記為 $\\sqrt{\\,a}$', size: 19, color: C.ink },
      { type: 'text', x: 10.4, y: 3.2, text: '$(\\sqrt{\\,a})^2=a$', size: 21, color: '#5a3fd6' },
      { type: 'text', x: 10.4, y: 1.8, text: '邊長的平方＝面積', size: 15, color: '#6b7394' },
    ],
    readouts: [{ label: '$\\sqrt{a}\\approx$', expr: 'sqrt(a)', digits: 3 }],
    caption: '面積為 a 的正方形，邊長記為 √a；反過來，邊長 √a 的正方形面積是 a。',
  };
}

/** a 堂圖式連結：兩個正方形比大小，面積大的邊長也比較長（a、b 的範圍避開同頁 IRS 問的數）。 */
export function twoSquares({ a = 12, b = 7, max = 15 } = {}) {
  const K = 1.4;
  return {
    view: { xMin: -1.4, xMax: 13.4, yMin: -2.6, yMax: 6.4, aspect: 'equal' },
    params: [
      { id: 'a', label: '左邊的面積 $a$', min: 1, max, step: 1, value: a },
      { id: 'b', label: '右邊的面積 $b$', min: 1, max, step: 1, value: b },
    ],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: `sqrt(a)*${K}`, h: `sqrt(a)*${K}`, fill: 'rgba(47,128,237,.22)', color: C.blue, width: 2 },
      { type: 'text', x: `sqrt(a)*${K}/2`, y: `sqrt(a)*${K}/2`, text: '{a}', size: 15, color: '#1d4fa3' },
      { type: 'brace', points: [[0, 0], [0, `sqrt(a)*${K}`]], text: '$\\sqrt{\\,a}$' },
      { type: 'rect', x: 6.6, y: 0, w: `sqrt(b)*${K}`, h: `sqrt(b)*${K}`, fill: 'rgba(123,97,255,.22)', color: C.violet, width: 2 },
      { type: 'text', x: `6.6+sqrt(b)*${K}/2`, y: `sqrt(b)*${K}/2`, text: '{b}', size: 15, color: '#5a3fd6' },
      { type: 'brace', points: [[6.6, 0], [6.6, `sqrt(b)*${K}`]], text: '$\\sqrt{\\,b}$' },
      { type: 'text', x: 6, y: -1.4, text: '$a>b$，所以 $\\sqrt{\\,a}>\\sqrt{\\,b}$', size: 18, color: GREEN, show: 'a>b' },
      { type: 'text', x: 6, y: -1.4, text: '$a<b$，所以 $\\sqrt{\\,a}<\\sqrt{\\,b}$', size: 18, color: GREEN, show: 'a<b' },
      { type: 'text', x: 6, y: -1.4, text: '$a=b$，兩個正方形一樣大', size: 18, color: '#6b7394', show: 'a==b' },
    ],
    readouts: [
      { label: '$\\sqrt{a}\\approx$', expr: 'sqrt(a)', digits: 3 },
      { label: '$\\sqrt{b}\\approx$', expr: 'sqrt(b)', digits: 3 },
    ],
    caption: '面積較大的正方形，它的邊長比較長：a、b 為正數且 a＞b，則 √a＞√b。',
  };
}

/** b 堂具體操作：拖拉邊長 a，面積 a² 的正方形；找出面積剛好是 target 的那一個。 */
export function perfectSquare({ target = 529, value = 10, max = 30 } = {}) {
  const K = 0.2;
  return {
    view: { xMin: -1.2, xMax: 15.6, yMin: -1.6, yMax: 6.8, aspect: 'equal' },
    params: [{ id: 'a', label: '邊長 $a$', min: 1, max, step: 1, value }],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: `a*${K}`, h: `a*${K}`, fill: 'rgba(47,128,237,.22)', color: C.blue, width: 2 },
      { type: 'brace', points: [[`a*${K}`, 0], [0, 0]], text: '$a={a}$' },
      { type: 'text', x: 11.6, y: 5.8, text: `目標：面積 ${target}`, size: 18, color: C.ink },
      { type: 'text', x: 11.6, y: 4.6, text: '面積 $a^2={a*a}$', size: 19, color: '#1d4fa3' },
      { type: 'text', x: 11.6, y: 3.3, text: `比 ${target} 小`, size: 16, color: C.orange, show: `a*a<${target}` },
      { type: 'text', x: 11.6, y: 3.3, text: `比 ${target} 大`, size: 16, color: C.red, show: `a*a>${target}` },
      { type: 'text', x: 11.6, y: 3.3, text: `剛好 ${target}！`, size: 17, color: GREEN, show: `a*a==${target}` },
      { type: 'text', x: 11.6, y: 2.0, text: `$\\sqrt{${target}}=\\sqrt{{a}^2}={a}$`, size: 19, color: GREEN, show: `a*a==${target}` },
    ],
    readouts: [{ label: '面積 $a^2$', expr: 'a*a' }],
    caption: '邊長 a 的正方形面積是 a²；反過來，面積 a² 的正方形邊長是 √(a²)，也就是 a。',
  };
}

/**
 * c 堂具體操作：把 N＝p₁^e₁ × p₂^e₂ 的質因數分成一模一樣的兩組（每組放幾個 p₁、幾個 p₂）。
 * 每個質因數卡片依序分給第 1 組、第 2 組，剩下的變灰；剛好分完時顯示「N＝(一組)²」。
 */
export function factorGroups({ p1 = 3, e1 = 4, p2 = 5, e2 = 2 } = {}) {
  const N = p1 ** e1 * p2 ** e2;
  const shapes = [];
  const cards = [...Array(e1).fill(['u', p1]), ...Array(e2).fill(['v', p2])];
  let iu = 0,
    iv = 0;
  cards.forEach(([v, p], i) => {
    const k = v === 'u' ? iu++ : iv++;
    const x = 1 + i * 1.7;
    const inA = `${v}>${k}`,
      inB = `2*${v}>${k} && ${v}<=${k}`,
      rest = `2*${v}<=${k}`;
    shapes.push({ type: 'circle', x, y: 5.2, r: 0.62, fill: C.fViolet, color: C.violet, width: 2, show: inA });
    shapes.push({ type: 'circle', x, y: 5.2, r: 0.62, fill: C.fBlue, color: C.blue, width: 2, show: inB });
    shapes.push({ type: 'circle', x, y: 5.2, r: 0.62, fill: 'rgba(154,163,192,.18)', color: GRAY, width: 1.4, show: rest });
    shapes.push({ type: 'text', x, y: 5.2, text: String(p), size: 18, color: C.ink });
  });
  const W = 1 + (cards.length - 1) * 1.7 + 1;
  shapes.push(
    { type: 'text', x: W / 2, y: 6.6, text: `$${N}=${p1}^${e1}\\times${p2}^${e2}$`, size: 19, color: C.ink },
    { type: 'text', x: W / 2, y: 3.6, text: '紫色＝第 1 組，藍色＝第 2 組（兩組放法一樣），灰色＝還沒分', size: 13, color: '#6b7394' },
    { type: 'text', x: W / 2, y: 2.5, text: `每一組：$${p1}^{u}\\times${p2}^{v}={${p1}^u*${p2}^v}$`, size: 18, color: '#5a3fd6' },
    { type: 'text', x: W / 2, y: 1.3, text: `兩組相乘：${'{'}(${p1}^u*${p2}^v)^2${'}'}`, size: 17, color: C.ink },
    { type: 'text', x: W / 2, y: 0.2, text: `剛好分完：$${N}=({${p1}^u*${p2}^v})^2$`, size: 18, color: GREEN, show: `2*u==${e1} && 2*v==${e2}` },
    { type: 'text', x: W / 2, y: 0.2, text: '卡片不夠分', size: 16, color: C.red, show: `2*u>${e1} || 2*v>${e2}` },
    { type: 'text', x: W / 2, y: 0.2, text: '還有灰色的卡片沒分', size: 16, color: C.orange, show: `2*u<=${e1} && 2*v<=${e2} && (2*u<${e1} || 2*v<${e2})` },
  );
  return {
    view: { xMin: 0, xMax: W, yMin: -0.6, yMax: 7.4, aspect: 'fill' },
    params: [
      { id: 'u', label: `每組放幾個 ${p1}`, min: 0, max: e1, step: 1, value: 0 },
      { id: 'v', label: `每組放幾個 ${p2}`, min: 0, max: e2, step: 1, value: 0 },
    ],
    shapes,
    caption: `把 ${N} 的質因數平分成一模一樣的兩組：${N} 就是「一組」的平方。`,
  };
}

/**
 * d 堂具體操作：十分逼近。拖拉一位小數 t（區間 [t, t＋0.1]），看 t² 和 (t＋0.1)² 有沒有把 n 夾在中間。
 */
export function tenths({ n = 5, lo = 2, value = 2.5 } = {}) {
  const nl = numberLine(lo, lo + 1, 0.8, 11.2, 1.2, 0.1, (v) => v.toFixed(1), 11);
  const L = (e) => nl.pos(e);
  return {
    view: { xMin: 0, xMax: 12, yMin: -0.2, yMax: 7.2, aspect: 'fill' },
    params: [{ id: 't', label: '一位小數 $t$', min: lo, max: lo + 0.9, step: 0.1, value }],
    shapes: [
      ...nl.shapes,
      { type: 'segment', points: [[L('t'), 1.2], [L('t+0.1'), 1.2]], color: C.blue, width: 6 },
      { type: 'text', x: 6, y: 6.5, text: `把 $${n}$ 夾在兩個平方數之間`, size: 18, color: C.ink },
      { type: 'text', x: 3.2, y: 5.2, text: '$t^2={t*t}$', size: 18, color: '#1d4fa3' },
      { type: 'text', x: 8.8, y: 5.2, text: '$(t+0.1)^2={(t+0.1)*(t+0.1)}$', size: 18, color: '#5a3fd6' },
      { type: 'text', x: 6, y: 3.9, text: `$t^2<${n}<(t+0.1)^2$：夾住了！$\\sqrt{${n}}$ 在 $t$ 和 $t+0.1$ 之間`, size: 16, color: GREEN, show: `t*t<${n} && (t+0.1)*(t+0.1)>${n}` },
      { type: 'text', x: 6, y: 3.9, text: `兩個平方都比 $${n}$ 小，往右找`, size: 15, color: C.orange, show: `(t+0.1)*(t+0.1)<=${n}` },
      { type: 'text', x: 6, y: 3.9, text: `兩個平方都比 $${n}$ 大，往左找`, size: 15, color: C.red, show: `t*t>=${n}` },
      { type: 'text', x: 6, y: 2.6, text: '藍色線段：$t$ 到 $t+0.1$', size: 13, color: '#6b7394' },
    ],
    readouts: [
      { label: '$t^2$', expr: 't*t', digits: 2 },
      { label: '$(t+0.1)^2$', expr: '(t+0.1)*(t+0.1)', digits: 2 },
    ],
    caption: `把 ${lo} 到 ${lo + 1} 分成十等分，每一段兩端的平方都算一算，找出夾住 ${n} 的那一段。`,
  };
}

/** e 堂具體操作：在數線上拖拉 b，找出 b² 等於 target 的數（正、負都可能）。 */
export function rootLine({ target = 36, min = -8, max = 8, value = 2 } = {}) {
  const nl = numberLine(min, max, 0.6, 11.4, 1.4, 1);
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: 6.6, aspect: 'fill' },
    params: [{ id: 'b', label: '$b$', min, max, step: 1, value }],
    shapes: [
      ...nl.shapes,
      { type: 'point', x: nl.pos('b'), y: 1.4, color: C.violet, show: `b*b!=${target}` },
      { type: 'point', x: nl.pos('b'), y: 1.4, color: GREEN, show: `b*b==${target}` },
      { type: 'text', x: 6, y: 5.8, text: `目標：$b^2=${target}$`, size: 19, color: C.ink },
      { type: 'text', x: 6, y: 4.6, text: '$b^2=({b})^2={b*b}$', size: 19, color: '#1d4fa3' },
      { type: 'text', x: 6, y: 3.4, text: `剛好 ${target}：$b={b}$ 的平方是 ${target}`, size: 16, color: GREEN, show: `b*b==${target}` },
      { type: 'text', x: 6, y: 3.4, text: `比 ${target} 小`, size: 15, color: C.orange, show: `b*b<${target}` },
      { type: 'text', x: 6, y: 3.4, text: `比 ${target} 大`, size: 15, color: C.red, show: `b*b>${target}` },
      { type: 'text', x: 6, y: 2.5, text: '負數的平方也是正數', size: 13, color: '#6b7394', show: 'b<0' },
    ],
    readouts: [{ label: '$b^2$', expr: 'b*b' }],
    caption: `拖拉 b，看哪些數的平方等於 ${target}：正數、負數都試試看。`,
  };
}

/** e 堂圖式連結：正數 a 的兩個平方根 ±√a 在數線上對稱（互為相反數）；a＝0 時只有 0。 */
export function pmRoots({ a = 4, max = 25 } = {}) {
  const nl = numberLine(-5, 5, 0.6, 11.4, 1.6, 1);
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.4, yMax: 6.6, aspect: 'fill' },
    params: [{ id: 'a', label: '$a$', min: 0, max, step: 1, value: a }],
    shapes: [
      ...nl.shapes,
      { type: 'point', x: nl.pos('sqrt(a)'), y: 1.6, color: C.blue },
      { type: 'point', x: nl.pos('-sqrt(a)'), y: 1.6, color: C.violet },
      { type: 'text', x: nl.pos('sqrt(a)'), y: 2.4, text: '$\\sqrt{\\,a}$', size: 15, color: '#1d4fa3', show: 'a>0' },
      { type: 'text', x: nl.pos('-sqrt(a)'), y: 2.4, text: '$-\\sqrt{\\,a}$', size: 15, color: '#5a3fd6', show: 'a>0' },
      { type: 'text', x: 6, y: 5.6, text: '$a={a}$ 的平方根：$\\pm\\sqrt{\\,a}$', size: 19, color: C.ink, show: 'a>0' },
      { type: 'text', x: 6, y: 5.6, text: '$0$ 的平方根只有 $0$', size: 19, color: GREEN, show: 'a==0' },
      { type: 'text', x: 6, y: 4.4, text: '兩個平方根在 0 的兩側，離 0 一樣遠（互為相反數）', size: 14, color: '#6b7394', show: 'a>0' },
    ],
    readouts: [
      { label: '$\\sqrt{a}\\approx$', expr: 'sqrt(a)', digits: 3 },
      { label: '$-\\sqrt{a}\\approx$', expr: '-sqrt(a)', digits: 3 },
    ],
    caption: '正數 a 有兩個平方根 √a 和 −√a，互為相反數；0 的平方根只有 0。',
  };
}

/** f 堂具體操作：拖拉 x，讓 p·x＋q 等於 root²（root 是 p·x＋q 的平方根）。 */
export function linearSquare({ p = 3, q = 1, root = -7, min = 0, max = 20, value = 5 } = {}) {
  const lin = `${p}x${q < 0 ? '-' : '+'}${Math.abs(q)}`;
  const val = `${p}*x+(${q})`;
  const sq = root * root;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: 6.6, aspect: 'fill' },
    params: [{ id: 'x', label: '$x$', min, max, step: 1, value }],
    shapes: [
      { type: 'text', x: 6, y: 5.8, text: `$${String(root).replace('-', '-')}$ 是 $${lin}$ 的${root < 0 ? '負' : '正'}平方根`, size: 19, color: C.ink },
      { type: 'text', x: 6, y: 4.6, text: `$${lin}={${val}}$`, size: 20, color: '#1d4fa3' },
      { type: 'text', x: 6, y: 3.5, text: `$(${root})^2=${sq}$`, size: 18, color: '#5a3fd6' },
      { type: 'text', x: 6, y: 2.3, text: `相等！$${root}$ 的平方就是 $${lin}$`, size: 17, color: GREEN, show: `${val}==${sq}` },
      { type: 'text', x: 6, y: 2.3, text: `$${lin}$ 比 ${sq} 小`, size: 15, color: C.orange, show: `${val}<${sq}` },
      { type: 'text', x: 6, y: 2.3, text: `$${lin}$ 比 ${sq} 大`, size: 15, color: C.red, show: `${val}>${sq}` },
      { type: 'rect', x: 1, y: 0.7, w: `10*(${val})/${2 * sq}`, h: 0.5, fill: C.fBlue, color: C.blue },
      { type: 'segment', points: [[6, 0.5], [6, 1.4]], color: C.violet, width: 2 },
      { type: 'text', x: 6, y: 1.7, text: `${sq}`, size: 12, color: '#5a3fd6' },
    ],
    readouts: [{ label: `$${lin}$`, expr: val }],
    caption: `b 是 a 的平方根，就是 b²＝a：所以 ${lin} 要等於 (${root})²。`,
  };
}
