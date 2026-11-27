// 八上 1-3 多項式的乘除：可操作視覺化（只給 g8-1-3.mjs 用）。
// 座標為數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
// 規則：
// - 例題、隨堂示範用逐步揭示（伺服器在公布前只送第 0 步＝題目）；半完成範例、錯誤分析用 static：全部放在第 0 步，公布前就看得到，留「?」。
// - 直式乘法、直式除法的每一列都由係數算出來（不手打），分數用 Fr 精確運算。
// - 操作題的 show 條件只跟著學生的操作值判斷，不把正解寫死在規格裡。
import { C } from './viz.mjs';

const VIOLET_INK = '#5a3fd6';
const GREEN_INK = '#16824f';

/* ───────────── 分數（精確） ───────────── */
const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
export class Fr {
  constructor(n, d = 1) {
    if (d === 0) throw new Error('分母為 0');
    if (d < 0) [n, d] = [-n, -d];
    const g = gcd(Math.abs(n), d) || 1;
    this.n = n / g;
    this.d = d / g;
  }
  static of(v) {
    return v instanceof Fr ? v : new Fr(v, 1);
  }
  add(o) { o = Fr.of(o); return new Fr(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { o = Fr.of(o); return new Fr(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { o = Fr.of(o); return new Fr(this.n * o.n, this.d * o.d); }
  div(o) { o = Fr.of(o); return new Fr(this.n * o.d, this.d * o.n); }
  get zero() { return this.n === 0; }
  get neg() { return this.n < 0; }
  abs() { return new Fr(Math.abs(this.n), this.d); }
  /** 答案字串：-3、7/5 */
  str() { return this.d === 1 ? String(this.n) : `${this.n}/${this.d}`; }
}
const F = (v) => Fr.of(v);

/** 一項的 LaTeX：c x^k；first＝式子第一項（正號不寫）；keep＝係數 0 也寫（補 0）。 */
export function termTex(c, k, { first = false, v = 'x', keep = false } = {}) {
  c = F(c);
  if (c.zero && !keep) return '';
  const sign = c.neg ? '-' : first ? '' : '+';
  const a = c.abs();
  const xs = k === 0 ? '' : k === 1 ? v : `${v}^{${k}}`;
  let coef;
  if (a.d !== 1) coef = String.raw`\frac{${a.n}}{${a.d}}`;
  else coef = a.n === 1 && k > 0 ? '' : String(a.n);
  return `${sign}${coef}${xs}`;
}
/** 多項式（係數由高次到低次）的 LaTeX。pad＝缺項補 0。 */
export function polyTex(cs, { v = 'x', pad = false } = {}) {
  const n = cs.length - 1;
  let out = '';
  cs.forEach((c, i) => {
    const t = termTex(c, n - i, { first: out === '', v, keep: pad && i < n });
    out += t;
  });
  return out || '0';
}

/* ───────────── 共用：靜態算式鏈（半完成範例、錯誤分析） ───────────── */
/** 全部在第 0 步（公布前看得到）；含「?」的那一行用紫色。 */
export function shownLines(lines, caption, { size = 22, x = 6 } = {}) {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x, y: n - i, step: 0, focus: [0], text, size: i === 0 ? size + 1 : size, color: /[？?]/.test(text) ? VIOLET_INK : C.ink })),
    steps: [caption],
  };
}
function litAtEnd(spec) {
  const last = spec.steps.length - 1;
  for (const s of spec.shapes) if (s.step !== undefined && !s.focus) s.focus = s.step === last ? [last] : [s.step, last];
  return spec;
}

/* ───────────── 單項式的面積磚（具體操作） ───────────── */
/** 長 a x、寬 b x 的長方形：每一格是一個 x²。a、b 用滑桿。 */
export function monoTiles({ a = 3, b = 1, aMax = 6, bMax = 3, L = 1.4 }) {
  const shapes = [];
  for (let i = 0; i < aMax; i++)
    for (let j = 0; j < bMax; j++)
      shapes.push({ type: 'rect', x: i * L, y: j * L, w: L, h: L, fill: C.fViolet, color: C.violet, show: `a>${i} && b>${j}` });
  for (let i = 0; i < aMax; i++)
    for (let j = 0; j < bMax; j++) shapes.push({ type: 'text', x: (i + 0.5) * L, y: (j + 0.5) * L, text: '$x^2$', size: 13, color: VIOLET_INK, show: `a>${i} && b>${j}` });
  shapes.push(
    { type: 'brace', points: [[0, `b*${L}`], [`a*${L}`, `b*${L}`]], text: '長 ${a}x$', show: 'a>1' },
    { type: 'brace', points: [[0, `b*${L}`], [`a*${L}`, `b*${L}`]], text: '長 $x$', show: 'a==1' },
    { type: 'brace', points: [[0, 0], [0, `b*${L}`]], text: '寬 ${b}x$', show: 'b>1' },
    { type: 'brace', points: [[0, 0], [0, `b*${L}`]], text: '寬 $x$', show: 'b==1' },
    { type: 'text', x: (aMax * L) / 2, y: -0.75, text: '面積：${a*b}$ 個 $x^2$', size: 17, color: C.ink },
  );
  return {
    view: { xMin: -1.6, xMax: aMax * L + 0.6, yMin: -1.3, yMax: bMax * L + 1.3, aspect: 'equal' },
    params: [
      { id: 'a', label: '長是幾個 $x$', min: 1, max: aMax, step: 1, value: a },
      { id: 'b', label: '寬是幾個 $x$', min: 1, max: bMax, step: 1, value: b },
    ],
    shapes,
    readouts: [{ label: '$x^2$ 正方形的個數', expr: 'a*b' }],
    caption: '每一小格是邊長 x 的正方形（面積 x²）：數一數有幾格',
  };
}

/* ───────────── 面積模型（分配律）：逐格揭示 ───────────── */
/**
 * rows／cols：[{ len, tex }]（畫圖長度、標籤 LaTeX），cells[i][j]：第 i 列第 j 行的乘積 LaTeX。
 * lines：右側的算式鏈（最後一步）。每一格一步，最後合併。static＝全部在第 0 步、cells 可以是 '?'。
 */
export function areaModel({ rows, cols, cells, lines = [], captions, caption, static: still = false, size = 17 }) {
  const W = cols.reduce((s, c) => s + c.len, 0),
    H = rows.reduce((s, r) => s + r.len, 0);
  const fills = [C.fViolet, C.fBlue, C.fOrange, C.fTeal],
    strokes = [C.violet, C.blue, C.orange, C.teal];
  const shapes = [];
  let step = 1;
  let y = H;
  rows.forEach((r, i) => {
    y -= r.len;
    let x0 = 0;
    cols.forEach((c, j) => {
      const k = (i + j) % 4;
      const st = still ? 0 : step;
      shapes.push({ type: 'rect', x: x0, y, w: c.len, h: r.len, fill: fills[k], color: strokes[k], step: st, ...(still ? { focus: [0] } : {}) });
      shapes.push({ type: 'text', x: x0 + c.len / 2, y: y + r.len / 2, text: `$${cells[i][j]}$`, size, color: /\?/.test(cells[i][j]) ? VIOLET_INK : C.ink, step: st, ...(still ? { focus: [0] } : {}) });
      x0 += c.len;
      step++;
    });
  });
  shapes.unshift({ type: 'rect', x: 0, y: 0, w: W, h: H, color: C.ink, width: 2, step: 0, ...(still ? { focus: [0] } : {}) });
  let x0 = 0;
  for (const c of cols) {
    shapes.push({ type: 'text', x: x0 + c.len / 2, y: H + 0.55, text: `$${c.tex}$`, size: 18, color: C.blue, step: 0, focus: still ? [0] : undefined });
    x0 += c.len;
  }
  let y0 = H;
  for (const r of rows) {
    shapes.push({ type: 'text', x: -0.85, y: y0 - r.len / 2, text: `$${r.tex}$`, size: 18, color: C.orange, step: 0, focus: still ? [0] : undefined });
    y0 -= r.len;
  }
  const n = rows.length * cols.length;
  lines.forEach((t, i) =>
    shapes.push({ type: 'text', x: W + 5.4, y: H - 0.4 - i * 1.0, text: t, size: 18, color: /\?/.test(t) ? VIOLET_INK : C.ink, step: still ? 0 : n + 1, ...(still ? { focus: [0] } : {}) }),
  );
  for (const s of shapes) if (s.focus === undefined) delete s.focus;
  const spec = {
    view: { xMin: -1.9, xMax: W + (lines.length ? 10.6 : 1.0), yMin: -0.6, yMax: H + 1.2, aspect: 'fill' },
    shapes,
    steps: still ? [caption || '算算看'] : captions,
    ...(caption && !still ? { caption } : {}),
  };
  if (!still && captions.length !== n + 2) throw new Error(`areaModel：${n} 格需要 ${n + 2} 句說明`);
  return still ? spec : litAtEnd(spec);
}

/* ───────────── 直式乘法（從常數項開始算） ───────────── */
/**
 * top：被乘式係數（高到低，二次式 3 個、一次式 2 個），bot：乘式（一次式 [d1, d0]）。
 * 依次數分欄：最右是常數項。步驟：0 列式（缺項補 0）、1 常數項乘上去、2 x 項乘上去（往左一格）、3 上下相加。
 * blanks：最後一列要留「?」的次數（半完成範例），static＝全部在第 0 步。
 */
export function vertMult({ top, bot, captions, caption, blanks = [], static: still = false, cx = 6, colW = 1.9, size = 19, pad = true }) {
  const dt = top.length - 1,
    deg = dt + 1;
  const col = (k) => cx + 1.5 * colW - (k - (deg >= 3 ? 0 : -0.5)) * colW + (deg >= 3 ? 0 : 0);
  const at = (k) => cx + (deg / 2 - k) * colW; // 次數 k 的欄位中心
  const [d1, d0] = bot.map(F);
  const T = top.map(F);
  const row0 = T.map((c) => c.mul(d0)); // 常數項 × 被乘式：次數 dt..0
  const row1 = T.map((c) => c.mul(d1)); // x 項 × 被乘式：次數 dt+1..1
  const sum = [];
  for (let k = deg; k >= 0; k--) {
    const a = k <= dt ? row0[dt - k] : F(0),
      b = k >= 1 && k - 1 <= dt ? row1[dt - (k - 1)] : F(0);
    sum.push(a.add(b));
  }
  const shapes = [];
  const S = (st) => (still ? { step: 0, focus: [0] } : { step: st });
  const put = (k, tex, y, st, color = C.ink) => shapes.push({ type: 'text', x: at(k), y, text: `$${tex}$`, size, color, ...S(st) });
  const rowTerms = (cs, hi, y, st, color, { keepAll = false, blank = [] } = {}) => {
    let first = true;
    cs.forEach((c, i) => {
      const k = hi - i;
      if (blank.includes(k)) {
        put(k, '?', y, st, VIOLET_INK);
        first = false;
        return;
      }
      if (c.zero && !(keepAll && pad)) return;
      put(k, termTex(c, k, { first, keep: true }), y, st, color);
      first = false;
    });
  };
  const yTop = 5.4;
  // 欄位標題（次數）
  for (let k = deg; k >= 0; k--) shapes.push({ type: 'text', x: at(k), y: yTop + 1.0, text: k === 0 ? '常數' : k === 1 ? '$x$' : `$x^{${k}}$`, size: 13, color: '#8a93b8', ...S(0) });
  rowTerms(T, dt, yTop, 0, C.ink, { keepAll: true });
  rowTerms([d1, d0], 1, yTop - 1, 0, C.blue, { keepAll: false });
  shapes.push({ type: 'text', x: at(deg) - 0.4, y: yTop - 1, text: '$\\times)$', size, color: C.ink, ...S(0) });
  const xl = at(deg) - 0.9,
    xr = at(0) + 0.9;
  shapes.push({ type: 'segment', points: [[xl, yTop - 1.5], [xr, yTop - 1.5]], color: C.ink, width: 1.6, ...S(0) });
  rowTerms(row0, dt, yTop - 2, 1, C.teal, { keepAll: true });
  rowTerms(row1, dt + 1, yTop - 3, 2, C.orange, { keepAll: true });
  shapes.push({ type: 'segment', points: [[xl, yTop - 3.5], [xr, yTop - 3.5]], color: C.ink, width: 1.6, ...S(3) });
  rowTerms(sum, deg, yTop - 4, 3, VIOLET_INK, { blank: blanks });
  const spec = {
    view: { xMin: 0, xMax: 12, yMin: 0.6, yMax: yTop + 1.6, aspect: 'fill' },
    shapes,
    steps: still ? [caption || '算算看'] : captions,
    ...(caption && !still ? { caption } : {}),
  };
  void col;
  if (!still && captions.length !== 4) throw new Error('vertMult：需要 4 句說明');
  return still ? spec : litAtEnd(spec);
}
/** 直式乘法的乘積係數（高到低）：給核算用。 */
export function multCoeffs(top, bot) {
  const out = Array(top.length + bot.length - 1).fill(0).map(() => F(0));
  top.forEach((a, i) => bot.forEach((b, j) => (out[i + j] = out[i + j].add(F(a).mul(F(b))))));
  return out;
}

/* ───────────── 對齊同次項（具體操作：直式乘法第二列要往左一格） ───────────── */
export function alignRows({ top, bot, maxShift = 2 }) {
  const dt = top.length - 1;
  const [d1, d0] = bot.map(F);
  const T = top.map(F);
  const row0 = T.map((c) => c.mul(d0));
  const row1 = T.map((c) => c.mul(d1));
  const colW = 1.9,
    at = (k) => 6 + (1.5 - k) * colW;
  const shapes = [];
  for (let k = 3; k >= 0; k--) {
    shapes.push({ type: 'text', x: at(k), y: 6.3, text: k === 0 ? '常數' : k === 1 ? '$x$' : `$x^{${k}}$`, size: 14, color: '#8a93b8' });
    shapes.push({ type: 'segment', points: [[at(k) + colW / 2, 0.8], [at(k) + colW / 2, 6.7]], color: '#e3e7f5', width: 1 });
  }
  const terms = (cs, hi, y, color, shift = '') =>
    cs.forEach((c, i) => {
      const k = hi - i;
      shapes.push({ type: 'text', x: shift ? `${at(k)}-(s-1)*${-colW}` : at(k), y, text: `$${termTex(c, k, { first: i === 0, keep: true })}$`, size: 19, color });
    });
  terms(T, dt, 5.3, C.ink);
  terms([d1, d0], 1, 4.3, C.blue);
  shapes.push({ type: 'text', x: at(3) - 0.4, y: 4.3, text: '$\\times)$', size: 19, color: C.ink });
  shapes.push({ type: 'segment', points: [[at(3) - 0.9, 3.8], [at(0) + 0.9, 3.8]], color: C.ink, width: 1.6 });
  terms(row0, dt, 3.2, C.teal);
  // 第二列：x 項 × 被乘式，學生拖拉 s 決定往左移幾格（s＝0 時和第一列切齊）
  row1.forEach((c, i) => {
    const k = dt - i; // 未移動時放在次數 k 的欄
    shapes.push({ type: 'text', x: `${at(k)}-s*${colW}`, y: 2.2, text: `$${termTex(c, k + 1, { first: i === 0, keep: true })}$`, size: 19, color: C.orange });
  });
  return {
    view: { xMin: 0.4, xMax: 11.6, yMin: 0.8, yMax: 6.9, aspect: 'fill' },
    params: [{ id: 's', label: '第二列往左移幾格', min: 0, max: maxShift, step: 1, value: 0 }],
    shapes,
    caption: '灰色欄位是次數：同一欄的項才能相加',
  };
}

/* ───────────── 直式除法（被除式最高二次、除式一次或單項式） ───────────── */
/**
 * num：被除式係數（高到低，長度 3）；den：除式 [d1, d0]（d0＝0 表示單項式 d1 x）。
 * pad＝被除式寫出 0x（缺項補 0）。steps：0 列式、每次商一步、最後看餘式。
 * hide：{ q: [要留「?」的商式次數], rows: [從第幾次商起的乘積列與差也藏起來], rem: true } → 半完成範例（static）。
 * 回傳 { spec, q（商式係數，高到低）, r（餘式） }。
 */
export function longDiv({ num, den, pad = false, captions, caption, hide = null, static: still = false, after = [], size = 18 }) {
  const [d1, d0] = den.map(F);
  let cur = num.map(F); // 次數 2,1,0
  const quotient = [F(0), F(0)]; // 次數 1, 0
  const work = []; // 每次商：{ k（商的次數）, q, prod: {deg: c}, diff: [[deg, c]...] }
  for (let deg = 2; deg >= 1; deg--) {
    const lead = cur[2 - deg];
    if (lead.zero) continue;
    const q = lead.div(d1);
    const k = deg - 1;
    quotient[1 - k] = q;
    const prod = { [deg]: q.mul(d1) };
    if (!d0.zero) prod[deg - 1] = q.mul(d0);
    const next = cur.slice();
    for (const [dg, c] of Object.entries(prod)) next[2 - dg] = next[2 - dg].sub(c);
    cur = next;
    // 差：寫出次數 < deg 的每一項（textbook：把剩下的項一起寫下來）；0 的常數不寫，除非全部是 0
    const diff = [];
    for (let dg = deg - 1; dg >= 0; dg--) if (!cur[2 - dg].zero) diff.push([dg, cur[2 - dg]]);
    if (!diff.length) diff.push([0, F(0)]);
    work.push({ k, q, prod, diff });
  }
  const rem = cur[2];
  const colW = 2.0,
    at = (dg) => 6.4 + (1 - dg) * colW;
  const S = (st) => (still ? { step: 0, focus: [0] } : { step: st });
  const shapes = [];
  const H = 1 + work.length * 2;
  const yQ = H + 1.2,
    yN = H;
  const dtex = d0.zero ? termTex(d1, 1, { first: true }) : polyTex([d1, d0]);
  shapes.push({ type: 'text', x: at(2) - 2.0, y: yN, text: `$${dtex}$`, size, color: C.blue, ...S(0) });
  shapes.push({ type: 'text', x: at(2) - 0.95, y: yN, text: '$\\Big)$', size: size + 2, color: C.ink, ...S(0) });
  shapes.push({ type: 'segment', points: [[at(2) - 0.8, yN + 0.55], [at(0) + 0.9, yN + 0.55]], color: C.ink, width: 1.8, ...S(0) });
  // 被除式
  let first = true;
  num.map(F).forEach((c, i) => {
    const dg = 2 - i;
    if (c.zero && !(pad && dg === 1)) return;
    shapes.push({ type: 'text', x: at(dg), y: yN, text: `$${termTex(c, dg, { first, keep: true })}$`, size, color: pad && c.zero ? C.red : C.ink, ...S(0) });
    first = false;
  });
  const hideQ = hide?.q || [],
    hideFrom = hide?.rows ?? 99;
  let y = yN;
  work.forEach((w, i) => {
    const st = i + 1;
    const qHidden = hideQ.includes(w.k);
    // 商（寫在被除式同次項的上方：商 k 次放在 (k+1) 次的欄）
    shapes.push({ type: 'text', x: at(w.k + 1), y: yQ, text: qHidden ? '$?$' : `$${termTex(w.q, w.k, { first: i === 0 })}$`, size, color: qHidden ? VIOLET_INK : VIOLET_INK, ...S(st) });
    if (i >= hideFrom) return;
    y -= 1;
    let f2 = true;
    for (const dg of Object.keys(w.prod).map(Number).sort((a, b) => b - a)) {
      shapes.push({ type: 'text', x: at(dg), y, text: `$${termTex(w.prod[dg], dg, { first: f2, keep: true })}$`, size, color: C.teal, ...S(st) });
      f2 = false;
    }
    shapes.push({ type: 'segment', points: [[at(Math.max(...Object.keys(w.prod).map(Number))) - 0.9, y - 0.5], [at(0) + 0.9, y - 0.5]], color: C.ink, width: 1.5, ...S(st) });
    y -= 1;
    const last = i === work.length - 1;
    let f3 = true;
    for (const [dg, c] of w.diff) {
      const isRem = last && dg === 0;
      const remHidden = isRem && hide?.rem;
      shapes.push({ type: 'text', x: at(dg), y, text: remHidden ? '$?$' : `$${termTex(c, dg, { first: f3, keep: true })}$`, size: isRem ? size + 1 : size, color: remHidden ? VIOLET_INK : isRem ? (c.zero ? GREEN_INK : C.red) : C.ink, ...S(st) });
      f3 = false;
    }
  });
  if (hide && hideFrom < work.length) {
    y -= 1;
    shapes.push({ type: 'text', x: at(0), y, text: '$?$', size: size + 1, color: VIOLET_INK, ...S(0) });
    y -= 1;
  }
  const qTex = polyTex(quotient);
  after.forEach((t, i) => shapes.push({ type: 'text', x: 6.2, y: y - 1.0 - i * 0.85, text: t, size: 17, color: VIOLET_INK, ...S(work.length + 1) }));
  const yMin = y - 0.8 - (after.length ? after.length * 0.85 + 0.4 : 0);
  const spec = {
    view: { xMin: 0.6, xMax: 11.6, yMin, yMax: yQ + 0.8, aspect: 'fill' },
    shapes,
    steps: still ? [caption || '算算看'] : captions,
    ...(caption && !still ? { caption } : {}),
  };
  if (!still && captions.length !== work.length + (after.length ? 2 : 1)) throw new Error(`longDiv：${work.length} 次商，說明要 ${work.length + (after.length ? 2 : 1)} 句（含列式${after.length ? '與結論' : ''}）`);
  return { spec: still ? spec : litAtEnd(spec), q: quotient, r: rem, qTex, rTex: termTex(rem, 0, { first: true, keep: true }), work };
}

/* ───────────── 缺一角的長方形（周長與面積） ───────────── */
/**
 * 大長方形 W×H（畫圖長度），右上角挖掉 w×h。labels：bottom、left、notchV（缺口的直邊）、notchH（缺口的橫邊）、
 * right（右下直邊）、top（左上橫邊），沒給的不標。steps：0 題目、1 周長（四段平移成大長方形）、2 面積（大減小）。
 */
export function lShape({ W, H, w, h, labels, fill = C.fViolet, stroke = C.violet, captions, lines = [], caption }) {
  const P = [[0, 0], [W, 0], [W, H - h], [W - w, H - h], [W - w, H], [0, H]];
  const shapes = [
    { type: 'polygon', points: P, fill, color: stroke, width: 2, step: 0, focus: [0, 1, 2] },
  ];
  const lab = (x, y, t) => (t ? shapes.push({ type: 'text', x, y, text: `$${t}$`, size: 16, color: C.ink, step: 0, focus: [0, 1, 2] }) : null);
  lab(W / 2, -0.6, labels.bottom);
  lab(-1.1, H / 2, labels.left);
  // 缺口的直邊標在缺口（空白處）中間，和左邊、下面的外側標籤分開（手機上才不會擠在一起）
  lab(w >= 2.4 ? W - w / 2 : W - w + 1.0, H - h / 2, labels.notchV);
  lab(W - w / 2, H - h - 0.55, labels.notchH);
  lab(W + 1.1, (H - h) / 2, labels.right);
  lab((W - w) / 2, H + 0.55, labels.top);
  // 第 1 步：周長＝把缺口的兩段推出去，變成大長方形的周長
  shapes.push({ type: 'polygon', points: [[0, 0], [W, 0], [W, H], [0, H]], color: C.orange, width: 2.4, dash: true, step: 1 });
  // 第 2 步：面積＝大長方形 − 缺口
  shapes.push({ type: 'rect', x: W - w, y: H - h, w, h, fill: 'rgba(229,72,77,.18)', color: C.red, dash: true, step: 2 });
  const gap = Math.max(1.05, (H + 0.4) / Math.max(lines.length, 1));
  lines.forEach(([t, st], i) => shapes.push({ type: 'text', x: W + 7.4, y: H - 0.3 - i * gap, text: t, size: 15, color: C.ink, step: st }));
  const spec = {
    view: { xMin: -3.2, xMax: W + 14.4, yMin: -1.3, yMax: H + 1.2, aspect: 'fill' },
    shapes,
    steps: captions,
    ...(caption ? { caption } : {}),
  };
  if (captions.length !== 3) throw new Error('lShape：需要 3 句說明');
  return litAtEnd(spec);
}

/* ───────────── 乘除互逆的面積（具體操作）：一邊固定，拉另一邊讓面積等於目標 ───────────── */
export function inverseRect({ side, target, max = 6, value = 1, L = 1.2 }) {
  const shapes = [];
  for (let i = 0; i < max; i++)
    for (let j = 0; j < side; j++) {
      shapes.push({ type: 'rect', x: i * L, y: j * L, w: L, h: L, fill: C.fBlue, color: C.blue, show: `k>${i}` });
      shapes.push({ type: 'text', x: (i + 0.5) * L, y: (j + 0.5) * L, text: '$x^2$', size: 12, color: '#1d4fa3', show: `k>${i}` });
    }
  shapes.push(
    { type: 'brace', points: [[0, 0], [0, side * L]], text: `$${side}x$` },
    { type: 'brace', points: [[0, side * L], [`k*${L}`, side * L]], text: '${k}x$', show: 'k>1' },
    { type: 'brace', points: [[0, side * L], [`k*${L}`, side * L]], text: '$x$', show: 'k==1' },
    { type: 'text', x: (max * L) / 2, y: -0.75, text: `面積：\${${side}*k}$ 個 $x^2$`, size: 17, color: C.ink },
    { type: 'text', x: (max * L) / 2, y: side * L + 1.25, text: `目標面積 $${target}x^2$`, size: 16, color: VIOLET_INK },
  );
  return {
    view: { xMin: -1.6, xMax: max * L + 0.6, yMin: -1.3, yMax: side * L + 1.8, aspect: 'equal' },
    params: [{ id: 'k', label: '另一邊是幾個 $x$', min: 1, max, step: 1, value }],
    shapes,
    readouts: [{ label: '面積（幾個 $x^2$）', expr: `${side}*k` }],
    caption: '已知一邊和面積，另一邊就是「面積 ÷ 一邊」',
  };
}

/* ───────────── 代數磚除法（具體操作）：寬固定 x＋b，拉長 x＋k，拼出被除式 ───────────── */
export function tilesDivide({ b, want, max = 6, value = 1, xLen = 3 }) {
  // want：[x² 張數, x 張數, 1 張數]
  const shapes = [
    { type: 'rect', x: 0, y: b, w: xLen, h: xLen, fill: C.fViolet, color: C.violet, width: 2 },
    { type: 'text', x: xLen / 2, y: b + xLen / 2, text: '$x^2$', size: 18, color: VIOLET_INK },
  ];
  for (let i = 0; i < max; i++) {
    shapes.push({ type: 'rect', x: xLen + i, y: b, w: 1, h: xLen, fill: C.fBlue, color: C.blue, show: `k>${i}` });
    shapes.push({ type: 'text', x: xLen + i + 0.5, y: b + xLen / 2, text: '$x$', size: 14, color: '#1d4fa3', show: `k>${i}` });
    for (let j = 0; j < b; j++) shapes.push({ type: 'rect', x: xLen + i, y: j, w: 1, h: 1, fill: C.fOrange, color: C.orange, show: `k>${i}` });
  }
  for (let j = 0; j < b; j++) {
    shapes.push({ type: 'rect', x: 0, y: j, w: xLen, h: 1, fill: C.fBlue, color: C.blue });
    shapes.push({ type: 'text', x: xLen / 2, y: j + 0.5, text: '$x$', size: 14, color: '#1d4fa3' });
  }
  shapes.push(
    { type: 'brace', points: [[0, 0], [0, b + xLen]], text: `寬 $x+${b}$` },
    { type: 'brace', points: [[0, b + xLen], [`${xLen}+k`, b + xLen]], text: '長 $x+{k}$' },
    { type: 'text', x: (xLen + max) / 2, y: -0.8, text: `目標：$x^2$ 磚 ${want[0]} 張、$x$ 磚 ${want[1]} 張、$1$ 磚 ${want[2]} 張`, size: 15, color: VIOLET_INK },
  );
  return {
    view: { xMin: -2.6, xMax: xLen + max + 0.8, yMin: -1.5, yMax: b + xLen + 1.4, aspect: 'equal' },
    params: [{ id: 'k', label: '長 $x+k$ 的 $k$', min: 1, max, step: 1, value }],
    shapes,
    readouts: [
      { label: '$x$ 磚（藍）幾張', expr: `${b}+k` },
      { label: '$1$ 磚（橘）幾張', expr: `${b}*k` },
    ],
    caption: '寬已經是除式：長拉到多少，磚才剛好用完？長就是商式',
  };
}

/* ───────────── 商的係數是分數（具體操作）：3x × □ ＝ 目標 ───────────── */
export function fracCoef({ d = 3, targetN = 2, min = -6, max = 6, value = 1, L = 1.6 }) {
  // □＝n/d；把 d 段 (n/d)x 接起來，長度是 n 個 x
  const shapes = [];
  for (let i = 0; i < d; i++) {
    shapes.push({ type: 'rect', x: `${i}*abs(n)/${d}*${L}`, y: 2.2, w: `abs(n)/${d}*${L}`, h: 0.8, fill: C.fViolet, color: C.violet, show: 'n!=0' });
  }
  shapes.push(
    { type: 'text', x: 4.5, y: 3.45, text: `${d} 段，每段 □x，□＝{n}/${d}`, size: 15, color: VIOLET_INK, show: 'n!=0' },
    { type: 'rect', x: 0, y: 0.4, w: targetN * L, h: 0.8, fill: C.fOrange, color: C.orange },
    { type: 'text', x: (targetN * L) / 2, y: -0.25, text: `目標 $${targetN}x$`, size: 15, color: '#b4541a' },
    { type: 'text', x: 5.5, y: 5.0, text: `$${d}x\\times\\square$ 是 {n} 個 $x$`, size: 20, color: C.ink },
  );
  return {
    view: { xMin: -0.6, xMax: 11, yMin: -1, yMax: 5.8, aspect: 'fill' },
    params: [{ id: 'n', label: `□＝n/${d} 的 n`, min, max, step: 1, value }],
    shapes,
    readouts: [{ label: `${d}x × □ 是幾個 x`, expr: 'n' }],
    caption: `把 ${d} 段一樣長的接起來，和目標一樣長`,
  };
}

/* ───────────── 被除式＝除式×商式＋餘式（具體操作）：調 r，讓兩邊對每個 x 都相等 ───────────── */
export function identityCheck({ lhs, lhsTex, rhsTex, rhsExpr, xMin = -3, xMax = 3, rMin = -9, rMax = 9 }) {
  return {
    view: { xMin: 0, xMax: 12, yMin: 0, yMax: 6, aspect: 'fill' },
    params: [
      { id: 'x', label: '$x$ 的值', min: xMin, max: xMax, step: 1, value: 1 },
      { id: 'r', label: '餘式 $r$', min: rMin, max: rMax, step: 1, value: 0 },
    ],
    shapes: [
      { type: 'text', x: 6, y: 5.0, text: `左邊 $${lhsTex}={${lhs}}$`, size: 20, color: C.blue },
      { type: 'text', x: 6, y: 3.6, text: `右邊 $${rhsTex}={${rhsExpr}}$`, size: 20, color: C.orange },
      { type: 'text', x: 6, y: 2.0, text: '兩邊相等', size: 20, color: GREEN_INK, show: `(${lhs})==(${rhsExpr})` },
      { type: 'text', x: 6, y: 2.0, text: '兩邊不相等', size: 20, color: C.red, show: `(${lhs})!=(${rhsExpr})` },
    ],
    caption: '換幾個不同的 x 試試：r 要讓每一個 x 都相等',
  };
}
