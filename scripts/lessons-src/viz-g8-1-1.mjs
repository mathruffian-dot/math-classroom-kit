// 八上 1-1 乘法公式專用的可操作視覺化（共用樣板在 viz.mjs，這裡只放 1-1 才用到的）。
// 座標是數學座標（y 向上）；運算式語法見 docs/AUTHORING.md。
import { C } from './viz.mjs';

/** 最後一步把所有步驟都點亮（同 viz.mjs 的 litAtEnd）。 */
function litAtEnd(spec) {
  const last = spec.steps.length - 1;
  for (const s of spec.shapes) if (s.step !== undefined && !s.focus) s.focus = s.step === last ? [last] : [s.step, last];
  return spec;
}

/**
 * 分配律的面積（具體操作／圖式連結）：長 a 的長方形，寬 b 上面再加一條 c（a(b＋c)），
 * 打開「減法」時，c 改成從 b 裡面切掉（a(b−c)）。滑桿 a、b、c。
 */
export function distArea({ a = 6, b = 4, c = 2 } = {}) {
  return {
    view: { xMin: -1.8, xMax: 10.5, yMin: -1.4, yMax: 9.4, aspect: 'equal', grid: 1 },
    params: [
      { id: 'a', label: '長 $a$', min: 3, max: 9, step: 1, value: a },
      { id: 'b', label: '寬 $b$', min: 3, max: 6, step: 1, value: b },
      { id: 'c', label: '$c$', min: 1, max: 2, step: 1, value: c },
      { id: 'minus', label: '改成 $a(b-c)$', kind: 'toggle', value: 0 },
    ],
    shapes: [
      // 加法：藍 a×b 在下，橘 a×c 疊在上面
      { type: 'rect', x: 0, y: 0, w: 'a', h: 'b', fill: C.fBlue, color: C.blue, width: 2, show: '!minus' },
      { type: 'rect', x: 0, y: 'b', w: 'a', h: 'c', fill: C.fOrange, color: C.orange, width: 2, show: '!minus' },
      { type: 'text', x: 'a/2', y: 'b/2', text: '$ab={a*b}$', size: 18, color: '#1d4fa3', show: '!minus' },
      { type: 'text', x: 'a/2', y: 'b+c/2', text: '$ac={a*c}$', size: 16, color: '#b4541a', show: '!minus' },
      { type: 'brace', points: [['a', 'b+c'], ['a', 'b']], text: '$c$', show: '!minus' },
      { type: 'brace', points: [['a', 'b'], ['a', 0]], text: '$b$', show: '!minus' },
      { type: 'text', x: 'a/2', y: 'b+c+1.3', text: '$a(b+c)={a*(b+c)}=ab+ac$', size: 18, color: '#5a3fd6', show: '!minus' },
      // 減法：整塊 a×b，上面的 a×c 虛線切掉
      { type: 'rect', x: 0, y: 0, w: 'a', h: 'b-c', fill: C.fBlue, color: C.blue, width: 2, show: 'minus' },
      { type: 'rect', x: 0, y: 'b-c', w: 'a', h: 'c', fill: 'rgba(229,72,77,.10)', color: C.red, width: 1.6, dash: true, show: 'minus' },
      { type: 'text', x: 'a/2', y: '(b-c)/2', text: '$a(b-c)$', size: 18, color: '#1d4fa3', show: 'minus' },
      { type: 'text', x: 'a/2', y: 'b-c/2', text: '切掉 $ac={a*c}$', size: 15, color: C.red, show: 'minus' },
      { type: 'brace', points: [['a', 'b'], ['a', 0]], text: '$b$', show: 'minus' },
      { type: 'brace', points: [[0, 0], [0, 'b-c']], text: '$b-c$', show: 'minus' },
      { type: 'text', x: 'a/2', y: 'b+1.3', text: '$a(b-c)={a*(b-c)}=ab-ac$', size: 18, color: '#5a3fd6', show: 'minus' },
      { type: 'brace', points: [[0, 0], ['a', 0]], text: '$a$' },
    ],
    readouts: [
      { label: '整塊算', expr: 'minus ? a*(b-c) : a*(b+c)' },
      { label: '分開算', expr: 'minus ? a*b-a*c : a*b+a*c' },
    ],
    caption: '整塊算和分開算，面積一定一樣：這就是分配律',
  };
}

/**
 * (a＋b)(c＋d) 的四塊長方形（具體操作）：橫的長 a＋b、直的寬 c＋d，拖拉 a、b、c、d。
 * 甲＝ac、乙＝ad、丙＝bc、丁＝bd（課本 p.10 探索活動的命名）。
 */
export function fourBlocks({ a = 4, b = 2, c = 3, d = 2 } = {}) {
  const lab = (x, y, t, col) => ({ type: 'text', x, y, text: t, size: 15, color: col });
  return {
    view: { xMin: -1.8, xMax: 10.6, yMin: -1.6, yMax: 10.2, aspect: 'equal', grid: 1 },
    params: [
      { id: 'a', label: '$a$', min: 1, max: 6, step: 1, value: a },
      { id: 'b', label: '$b$', min: 1, max: 4, step: 1, value: b },
      { id: 'c', label: '$c$', min: 1, max: 5, step: 1, value: c },
      { id: 'd', label: '$d$', min: 1, max: 4, step: 1, value: d },
    ],
    shapes: [
      // 上排（寬 c）：甲 a×c、丙 b×c；下排（寬 d）：乙 a×d、丁 b×d
      { type: 'rect', x: 0, y: 'd', w: 'a', h: 'c', fill: C.fViolet, color: C.violet, width: 2 },
      { type: 'rect', x: 'a', y: 'd', w: 'b', h: 'c', fill: C.fTeal, color: C.teal, width: 2 },
      { type: 'rect', x: 0, y: 0, w: 'a', h: 'd', fill: C.fBlue, color: C.blue, width: 2 },
      { type: 'rect', x: 'a', y: 0, w: 'b', h: 'd', fill: C.fOrange, color: C.orange, width: 2 },
      lab('a/2', 'd+c/2', '甲 $ac={a*c}$', '#5a3fd6'),
      lab('a+b/2', 'd+c/2', '丙 $bc={b*c}$', '#0c7a73'),
      lab('a/2', 'd/2', '乙 $ad={a*d}$', '#1d4fa3'),
      lab('a+b/2', 'd/2', '丁 $bd={b*d}$', '#b4541a'),
      { type: 'brace', points: [[0, 'c+d'], ['a', 'c+d']], text: '$a$' },
      { type: 'brace', points: [['a', 'c+d'], ['a+b', 'c+d']], text: '$b$' },
      { type: 'brace', points: [['a+b', 'c+d'], ['a+b', 'd']], text: '$c$' },
      { type: 'brace', points: [['a+b', 'd'], ['a+b', 0]], text: '$d$' },
      { type: 'text', x: '(a+b)/2', y: -0.9, text: '長 $a+b={a+b}$、寬 $c+d={c+d}$', size: 15, color: C.ink },
    ],
    readouts: [
      { label: '整塊 $(a+b)(c+d)$', expr: '(a+b)*(c+d)' },
      { label: '四塊相加 $ac+ad+bc+bd$', expr: 'a*c+a*d+b*c+b*d' },
    ],
    caption: '四塊長方形拼成一個大長方形：大長方形的面積＝四塊面積的和',
  };
}

/**
 * 有數字的四塊面積模型＋右邊的算式（工作範例的雙重編碼）：圖不照比例（b、d 是小數字也看得到）。
 * labs：{ a, b, c, d } 是四段邊長的標籤；blocks：[ac, ad, bc, bd] 的標籤；lines：右邊的算式（一行一步）。
 * 步驟：0 題目與拆數，1 甲，2 乙，3 丙，4 丁，5 以後是右邊剩下的算式。
 */
export function fourBlockSteps({ labs, blocks, lines, captions, caption, size = 18 }) {
  const A = 4.2,
    B = 1.6,
    Cc = 3.4,
    D = 1.4;
  const blk = (x, y, w, h, fill, color, text, tcol, step) => [
    { type: 'rect', x, y, w, h, fill, color, width: 2, step },
    { type: 'text', x: x + w / 2, y: y + h / 2, text, size: 14, color: tcol, step },
  ];
  const shapes = [
    { type: 'rect', x: 0, y: 0, w: A + B, h: Cc + D, color: C.ink, width: 1.6, step: 0 },
    { type: 'brace', points: [[0, Cc + D], [A, Cc + D]], text: labs.a, step: 0 },
    { type: 'brace', points: [[A, Cc + D], [A + B, Cc + D]], text: labs.b, step: 0 },
    { type: 'brace', points: [[0, D], [0, Cc + D]], text: labs.c, step: 0 },
    { type: 'brace', points: [[0, 0], [0, D]], text: labs.d, step: 0 },
    ...blk(0, D, A, Cc, C.fViolet, C.violet, blocks[0], '#5a3fd6', 1),
    ...blk(0, 0, A, D, C.fBlue, C.blue, blocks[1], '#1d4fa3', 2),
    ...blk(A, D, B, Cc, C.fTeal, C.teal, blocks[2], '#0c7a73', 3),
    ...blk(A, 0, B, D, C.fOrange, C.orange, blocks[3], '#b4541a', 4),
  ];
  const top = Cc + D + 0.2;
  lines.forEach((l, i) => {
    const o = typeof l === 'string' ? { text: l } : l;
    shapes.push({ type: 'text', x: 13.8, y: top - i * 1.05, text: o.text, size: o.size ?? size, color: i === lines.length - 1 ? '#5a3fd6' : C.ink, step: o.step ?? i });
  });
  return litAtEnd({ view: { xMin: -2.8, xMax: 21, yMin: -0.8, yMax: Cc + D + 1.3, aspect: 'fill' }, shapes, steps: captions, ...(caption ? { caption } : {}) });
}

/**
 * 上衣與褲子的搭配表（課本 p.9）：上衣分兩類（p 件、q 件），褲子分兩類（r 條、s 條），
 * 每一格是「上衣件數 × 褲子條數」。按「下一步」逐格揭示。
 */
export function outfitGrid({ p, q, r, s, top = ['背心', 'T 恤'], side = ['長褲', '短褲'] }) {
  const W1 = 3 + p * 0.5,
    W2 = 3 + q * 0.5,
    H1 = 1.6 + r * 0.4,
    H2 = 1.6 + s * 0.4,
    X0 = 2.4,
    Y0 = 0;
  const cell = (x, y, w, h, text, fill, color, step) => [
    { type: 'rect', x, y, w, h, fill, color, width: 1.8, step },
    { type: 'text', x: x + w / 2, y: y + h / 2, text, size: 16, color: C.ink, step },
  ];
  const yTop = Y0 + H1 + H2;
  const shapes = [
    { type: 'text', x: X0 + W1 / 2, y: yTop + 0.7, text: `${top[0]} ${p} 件`, size: 15, color: C.ink, step: 0 },
    { type: 'text', x: X0 + W1 + W2 / 2, y: yTop + 0.7, text: `${top[1]} ${q} 件`, size: 15, color: C.ink, step: 0 },
    { type: 'text', x: X0 / 2, y: Y0 + H2 + H1 / 2, text: `${side[0]} ${r} 條`, size: 15, color: C.ink, step: 0 },
    { type: 'text', x: X0 / 2, y: Y0 + H2 / 2, text: `${side[1]} ${s} 條`, size: 15, color: C.ink, step: 0 },
    { type: 'rect', x: X0, y: Y0, w: W1 + W2, h: H1 + H2, color: C.ink, width: 1.4, step: 0 },
    ...cell(X0, Y0 + H2, W1, H1, `$${p}\\times${r}$ 種`, C.fViolet, C.violet, 1),
    ...cell(X0 + W1, Y0 + H2, W2, H1, `$${q}\\times${r}$ 種`, C.fTeal, C.teal, 2),
    ...cell(X0, Y0, W1, H2, `$${p}\\times${s}$ 種`, C.fBlue, C.blue, 3),
    ...cell(X0 + W1, Y0, W2, H2, `$${q}\\times${s}$ 種`, C.fOrange, C.orange, 4),
    {
      type: 'text', x: X0 + (W1 + W2) / 2, y: Y0 - 0.8, size: 16, color: '#5a3fd6', step: 5,
      text: `$(${p}+${q})\\times(${r}+${s})=${p}\\times${r}+${q}\\times${r}+${p}\\times${s}+${q}\\times${s}=${(p + q) * (r + s)}$`,
    },
  ];
  return litAtEnd({
    view: { xMin: -0.4, xMax: X0 + W1 + W2 + 0.6, yMin: Y0 - 1.5, yMax: yTop + 1.3, aspect: 'fill' },
    shapes,
    steps: [
      `上衣分成 ${p}＋${q} 件，褲子分成 ${r}＋${s} 條`,
      `${top[0]}配${side[0]}：${p}×${r} 種`,
      `${top[1]}配${side[0]}：${q}×${r} 種`,
      `${top[0]}配${side[1]}：${p}×${s} 種`,
      `${top[1]}配${side[1]}：${q}×${s} 種`,
      '四格加起來＝上衣件數 × 褲子條數',
    ],
    caption: '每一件上衣都可以配每一條褲子：表格的每一格就是一種「上衣×褲子」',
  });
}

/** (a＋b)² 的切割（具體操作）：邊長 a＋b 的正方形，打開「切割線」切成 a²、ab、ab、b² 四塊。 */
export function squareCut({ a = 5, b = 2 } = {}) {
  const t = (x, y, text, color, size = 17) => ({ type: 'text', x, y, text, size, color, show: 'cut' });
  return {
    view: { xMin: -1.8, xMax: 13.2, yMin: -1.4, yMax: 13.2, aspect: 'equal', grid: 1 },
    params: [
      { id: 'a', label: '$a$', min: 1, max: 9, step: 1, value: a },
      { id: 'b', label: '$b$', min: 1, max: 4, step: 1, value: b },
      { id: 'cut', label: '切割線', kind: 'toggle', value: 0 },
    ],
    shapes: [
      { type: 'rect', x: 0, y: 0, w: 'a+b', h: 'a+b', fill: 'rgba(123,97,255,.10)', color: C.ink, width: 2.4, show: '!cut', toggle: 'cut' },
      { type: 'text', x: '(a+b)/2', y: '(a+b)/2', text: '$(a+b)^2={(a+b)^2}$', size: 20, color: C.ink, show: '!cut' },
      { type: 'rect', x: 0, y: 'b', w: 'a', h: 'a', fill: C.fViolet, color: C.violet, show: 'cut', toggle: 'cut' },
      { type: 'rect', x: 'a', y: 'b', w: 'b', h: 'a', fill: C.fBlue, color: C.blue, show: 'cut', toggle: 'cut' },
      { type: 'rect', x: 0, y: 0, w: 'a', h: 'b', fill: C.fBlue, color: C.blue, show: 'cut', toggle: 'cut' },
      { type: 'rect', x: 'a', y: 0, w: 'b', h: 'b', fill: C.fOrange, color: C.orange, show: 'cut', toggle: 'cut' },
      t('a/2', 'b+a/2', '$a^2={a^2}$', '#5a3fd6'),
      t('a+b/2', 'b+a/2', '$ab$', '#1d4fa3', 15),
      t('a/2', 'b/2', '$ab={a*b}$', '#1d4fa3', 15),
      t('a+b/2', 'b/2', '$b^2$', '#b4541a', 15),
      { type: 'brace', points: [[0, 'a+b'], ['a', 'a+b']], text: '$a$' },
      { type: 'brace', points: [['a', 'a+b'], ['a+b', 'a+b']], text: '$b$' },
      { type: 'brace', points: [['a+b', 'a+b'], ['a+b', 'b']], text: '$a$' },
      { type: 'brace', points: [['a+b', 'b'], ['a+b', 0]], text: '$b$' },
    ],
    readouts: [
      { label: '$(a+b)^2$', expr: '(a+b)^2' },
      { label: '$a^2+b^2$', expr: 'a^2+b^2' },
      { label: '兩塊長方形合計', expr: '2*a*b' },
      { label: '$b^2$', expr: 'b^2' },
    ],
    caption: '點圖形或「切割線」開關，把大正方形切開',
  };
}

/**
 * (a−b)² 的剪紙（具體操作，課本 p.14）：邊長 a 的正方形色紙，先剪去右邊 b×a 的長方形，
 * 再剪去下面 b×(a−b) 的長方形，剩下邊長 a−b 的正方形。兩個開關控制剪了沒有。
 */
export function paperCut({ a = 7, b = 2 } = {}) {
  return {
    view: { xMin: -1.8, xMax: 11.4, yMin: -1.6, yMax: 10.4, aspect: 'equal', grid: 1 },
    params: [
      { id: 'a', label: '色紙邊長 $a$', min: 4, max: 9, step: 1, value: a },
      { id: 'b', label: '剪去的寬 $b$', min: 1, max: 3, step: 1, value: b },
      { id: 'cut1', label: '剪去右邊的長方形', kind: 'toggle', value: 0 },
      { id: 'cut2', label: '再剪去下面的長方形', kind: 'toggle', value: 0 },
    ],
    shapes: [
      // 剩下的正方形（左上）
      { type: 'rect', x: 0, y: 'b', w: 'a-b', h: 'a-b', fill: C.fViolet, color: C.violet, width: 2 },
      { type: 'text', x: '(a-b)/2', y: 'b+(a-b)/2', text: '$(a-b)^2={(a-b)^2}$', size: 16, color: '#5a3fd6', show: 'cut1 && cut2' },
      // 右邊 b×a：還沒剪是淺藍，剪了往右移開
      { type: 'rect', x: 'cut1 ? a-b+0.8 : a-b', y: 0, w: 'b', h: 'a', fill: C.fBlue, color: C.blue, width: 2 },
      { type: 'text', x: 'cut1 ? a-b/2+0.8 : a-b/2', y: 'a/2', text: '$ab$', size: 15, color: '#1d4fa3', show: 'cut1' },
      // 下面 b×(a−b)：剪了往下移開
      { type: 'rect', x: 0, y: 'cut2 ? -0.8 : 0', w: 'a-b', h: 'b', fill: C.fOrange, color: C.orange, width: 2 },
      { type: 'text', x: '(a-b)/2', y: 'cut2 ? b/2-0.8 : b/2', text: '$b(a-b)$', size: 14, color: '#b4541a', show: 'cut2' },
      { type: 'brace', points: [[0, 'a'], ['a-b', 'a']], text: '$a-b$' },
      { type: 'brace', points: [[0, 'b'], [0, 'a']], text: '$a-b$' },
    ],
    readouts: [
      { label: '色紙 $a^2$', expr: 'a^2' },
      { label: '第一次剪去 $ab$', expr: 'a*b' },
      { label: '第二次剪去 $b(a-b)$', expr: 'b*(a-b)' },
      { label: '剩下 $(a-b)^2$', expr: '(a-b)^2' },
    ],
    caption: '色紙 $a^2$ 剪去 $ab$，再剪去 $b(a-b)$，剩下邊長 $a-b$ 的正方形',
  };
}

/**
 * 靜態的算式（全部都看得到，不逐步揭示）：錯誤分析頁要讓學生在公布前就看到同學的每一行，
 * 半完成範例要看到已完成的步驟。color：最後一行的顏色。
 */
export function shownLines(lines, { size = 20, caption, last = C.red } = {}) {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, text, size: i === 0 ? size + 1 : size, color: i === n - 1 ? last : C.ink })),
    ...(caption ? { caption } : {}),
  };
}

/**
 * 共用樣板（viz.mjs 的 binomialSteps、diffSquareSteps）右邊的算式離圖太近、長算式會壓到圖：
 * 把 x 等於 atX 的文字往右移 dx，視窗右邊加寬 dx＋1，上面加高 top（brace 的標籤不被切掉）；可換掉圖說。不改共用檔。
 */
export function roomRight(spec, atX, dx, { top = 0, caption, maxSize } = {}) {
  for (const s of spec.shapes)
    if (s.type === 'text' && Math.abs(s.x - atX) < 1e-9) {
      s.x = atX + dx;
      if (maxSize && s.size > maxSize) s.size = maxSize;
    }
  spec.view = { ...spec.view, xMax: spec.view.xMax + dx + 1, yMax: spec.view.yMax + top };
  if (caption) spec.caption = caption;
  return spec;
}

/** 正方形剪去兩個角的等腰直角三角形（課本 p.18 例 5），圖＋算式逐步揭示。s：邊長、t：腰長（畫圖用長度另給）。 */
export function cornerCutSteps({ sLab, tLab, lines, captions, caption }) {
  const S = 6,
    T = 1.6;
  const shapes = [
    { type: 'polygon', points: [[T, 0], [S, 0], [S, S - T], [S - T, S], [0, S], [0, T]], fill: 'rgba(214,169,214,.45)', color: '#8e4f8e', width: 2, step: 0 },
    { type: 'polygon', points: [[0, 0], [T, 0], [0, T]], fill: 'rgba(255,255,255,0)', color: '#8e4f8e', width: 1.2, dash: true, step: 0 },
    { type: 'polygon', points: [[S, S], [S - T, S], [S, S - T]], fill: 'rgba(255,255,255,0)', color: '#8e4f8e', width: 1.2, dash: true, step: 0 },
    { type: 'brace', points: [[0, S], [S, S]], text: sLab, step: 0 },
    { type: 'text', x: T / 2 - 0.05, y: -0.45, text: tLab, size: 14, color: C.ink, step: 0 },
    { type: 'text', x: -0.5, y: T / 2, text: tLab, size: 14, color: C.ink, step: 0 },
    // 兩個三角形拼成邊長 t 的小正方形（第 1 步：右上角的三角形搬到左下角）
    { type: 'polygon', points: [[0, 0], [T, 0], [T, T]], fill: 'rgba(229,72,77,.18)', color: C.red, width: 1.6, step: 1 },
    { type: 'polygon', points: [[0, 0], [T, T], [0, T]], fill: 'rgba(229,72,77,.10)', color: C.red, width: 1.6, step: 1 },
    { type: 'text', x: T + 1.2, y: T + 0.3, text: '拼成小正方形', size: 13, color: C.red, step: 1 },
  ];
  lines.forEach((t, i) => shapes.push({ type: 'text', x: 13.4, y: S - 0.4 - i * 1.55, text: t, size: 17, color: i === lines.length - 1 ? '#5a3fd6' : C.ink, step: i + 1 }));
  return litAtEnd({ view: { xMin: -1.6, xMax: 19.4, yMin: -1.2, yMax: S + 1.7, aspect: 'equal' }, shapes, steps: captions, ...(caption ? { caption } : {}) });
}

/** 兩個正方形套在一起的邊框（課本 p.18 隨堂）：大正方形邊長 A、小正方形邊長 a（標籤），圖＋算式逐步揭示。 */
export function frameSteps({ bigLab, smallLab, lines, captions, caption }) {
  const S = 6,
    s = 4.6,
    o = (S - s) / 2;
  const shapes = [
    { type: 'rect', x: 0, y: 0, w: S, h: S, fill: 'rgba(47,128,237,.35)', color: C.blue, width: 2, step: 0 },
    { type: 'rect', x: o, y: o, w: s, h: s, fill: '#ffffff', color: C.ink, width: 1.6, step: 0 },
    { type: 'brace', points: [[0, S], [S, S]], text: bigLab, step: 0 },
    // 小正方形的邊長標在白色畫作裡面（標在外面會和大正方形的標籤擠在一起）
    { type: 'segment', points: [[o + 0.15, S / 2 + 0.2], [o + s - 0.15, S / 2 + 0.2]], color: '#6b7394', width: 1.2, step: 0 },
    { type: 'text', x: S / 2, y: S / 2 + 0.75, text: smallLab, size: 15, color: C.ink, step: 0 },
    { type: 'text', x: S / 2, y: S / 2 - 1, text: '畫作', size: 15, color: C.ink, step: 0 },
  ];
  lines.forEach((t, i) => shapes.push({ type: 'text', x: 12.6, y: S - 0.4 - i * 1.6, text: t, size: 17, color: i === lines.length - 1 ? '#5a3fd6' : C.ink, step: i + 1 }));
  return litAtEnd({ view: { xMin: -1.2, xMax: 18.4, yMin: -0.8, yMax: S + 1.6, aspect: 'equal' }, shapes, steps: captions, ...(caption ? { caption } : {}) });
}

/** 正方形與長方形比面積（課本 p.17 例 4）：左邊兩個圖，右邊算式逐步揭示。 */
export function compareRectSteps({ sq, w, h, lines, captions, caption }) {
  const k = 4.2 / Math.max(sq, w, h);
  const S = sq * k,
    W = w * k,
    H = h * k;
  const shapes = [
    { type: 'rect', x: 0, y: 0, w: S, h: S, fill: C.fViolet, color: C.violet, width: 2, step: 0 },
    { type: 'text', x: S / 2, y: S / 2, text: '甲', size: 16, color: C.ink, step: 0 },
    { type: 'brace', points: [[0, S], [S, S]], text: `$${sq}$`, step: 0 },
    { type: 'brace', points: [[0, 0], [0, S]], text: `$${sq}$`, step: 0 },
    { type: 'rect', x: S + 1.6, y: 0, w: W, h: H, fill: C.fOrange, color: C.orange, width: 2, step: 0 },
    { type: 'text', x: S + 1.6 + W / 2, y: H / 2, text: '乙', size: 16, color: C.ink, step: 0 },
    { type: 'brace', points: [[S + 1.6, H], [S + 1.6 + W, H]], text: `$${w}$`, step: 0 },
    { type: 'brace', points: [[S + 1.6, 0], [S + 1.6, H]], text: `$${h}$`, step: 0 },
  ];
  lines.forEach((t, i) => shapes.push({ type: 'text', x: 15.4, y: 4.9 - i * 1.9, text: t, size: 15, color: i === lines.length - 1 ? '#5a3fd6' : C.ink, step: i + 1 }));
  return litAtEnd({ view: { xMin: -2.4, xMax: 20.6, yMin: 4.9 - (lines.length - 1) * 1.9 - 0.8, yMax: 6.5, aspect: 'equal' }, shapes, steps: captions, ...(caption ? { caption } : {}) });
}
