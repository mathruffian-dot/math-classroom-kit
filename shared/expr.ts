/**
 * 安全的數學運算式引擎（前後端共用）。
 * 不使用 eval／Function，因此能在嚴格 CSP 與 Worker 中執行；
 * 只支援數字、變數、四則、乘方、比較、邏輯與白名單函數。
 */
type Node =
  | { k: 'num'; v: number; raw?: string }
  | { k: 'var'; name: string }
  | { k: 'un'; op: string; a: Node }
  | { k: 'bin'; op: string; a: Node; b: Node; sym?: 'imp' | 'times' | 'div' }
  | { k: 'paren'; a: Node }
  | { k: 'call'; fn: string; args: Node[] }
  | { k: 'if'; c: Node; a: Node; b: Node };

const FUNCS: Record<string, (...x: number[]) => number> = {
  sqrt: Math.sqrt,
  abs: Math.abs,
  sin: (d) => Math.sin((d * Math.PI) / 180),
  cos: (d) => Math.cos((d * Math.PI) / 180),
  tan: (d) => Math.tan((d * Math.PI) / 180),
  asin: (x) => (Math.asin(x) * 180) / Math.PI,
  acos: (x) => (Math.acos(x) * 180) / Math.PI,
  atan: (x) => (Math.atan(x) * 180) / Math.PI,
  atan2: (y, x) => (Math.atan2(y, x) * 180) / Math.PI,
  round: (x, d = 0) => Math.round(x * 10 ** d) / 10 ** d,
  floor: Math.floor,
  ceil: Math.ceil,
  min: Math.min,
  max: Math.max,
  hypot: Math.hypot,
  log: Math.log10,
  ln: Math.log,
  sign: Math.sign,
  mod: (a, b) => ((a % b) + b) % b,
  gcd: (a, b) => {
    a = Math.abs(Math.round(a));
    b = Math.abs(Math.round(b));
    while (b) [a, b] = [b, a % b];
    return a;
  },
};
const CONSTS: Record<string, number> = { pi: Math.PI, e: Math.E };
const MAX_LENGTH = 400;

export class ExprError extends Error {}

function tokenize(src: string): string[] {
  const out: string[] = [];
  const re =
    /\s*(?:(\d+(?:\.\d*)?|\.\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|&&|\|\||[-+*/^()<>!,?:%÷]))/y;
  let i = 0;
  // ÷ 保留為獨立符號，排版時才能顯示「÷」而不是分數。
  const s = src.replace(/[×＊]/g, '*').replace(/[／]/g, '/').replace(/[－−]/g, '-').replace(/＋/g, '+');
  while (i < s.length) {
    if (/\s/.test(s[i])) {
      i++;
      continue;
    }
    re.lastIndex = i;
    const m = re.exec(s);
    if (!m) throw new ExprError(`無法辨識的符號「${s[i]}」`);
    out.push(m[1] ?? m[2] ?? m[3]);
    i = re.lastIndex;
  }
  return out;
}

export function parse(src: string): Node {
  if (typeof src !== 'string' || !src.trim()) throw new ExprError('運算式不可空白');
  if (src.length > MAX_LENGTH) throw new ExprError('運算式過長');
  const t = tokenize(src);
  let p = 0;
  const peek = () => t[p];
  const take = (v?: string) => {
    const x = t[p];
    if (v !== undefined && x !== v) throw new ExprError(`預期「${v}」`);
    p++;
    return x;
  };
  const isNum = (x?: string) => !!x && /^(\d|\.\d)/.test(x);
  const isName = (x?: string) => !!x && /^[A-Za-z_]/.test(x);
  // 運算優先序：三元 < || < && < 比較 < 加減 < 乘除 < 單元 < 乘方
  function ternary(): Node {
    const c = or();
    if (peek() === '?') {
      take('?');
      const a = ternary();
      take(':');
      const b = ternary();
      return { k: 'if', c, a, b };
    }
    return c;
  }
  function or(): Node {
    let a = and();
    while (peek() === '||') a = { k: 'bin', op: take(), a, b: and() };
    return a;
  }
  function and(): Node {
    let a = cmp();
    while (peek() === '&&') a = { k: 'bin', op: take(), a, b: cmp() };
    return a;
  }
  function cmp(): Node {
    let a = add();
    while (['<', '>', '<=', '>=', '==', '!='].includes(peek())) a = { k: 'bin', op: take(), a, b: add() };
    return a;
  }
  function add(): Node {
    let a = mul();
    while (peek() === '+' || peek() === '-') a = { k: 'bin', op: take(), a, b: mul() };
    return a;
  }
  function mul(): Node {
    let a = unary();
    for (;;) {
      const x = peek();
      if (x === '*') {
        take();
        a = { k: 'bin', op: '*', a, b: unary(), sym: 'times' };
      } else if (x === '÷') {
        take();
        a = { k: 'bin', op: '/', a, b: unary(), sym: 'div' };
      } else if (x === '/' || x === '%') a = { k: 'bin', op: take(), a, b: unary() };
      // 隱含乘法：2a、2(a+b)、(a+b)(a-b)
      else if (isNum(x) || isName(x) || x === '(') a = { k: 'bin', op: '*', a, b: power(), sym: 'imp' };
      else return a;
    }
  }
  function unary(): Node {
    if (peek() === '-' || peek() === '+' || peek() === '!') {
      const op = take();
      return { k: 'un', op, a: unary() };
    }
    return power();
  }
  function power(): Node {
    const base = atom();
    if (peek() === '^') {
      take('^');
      return { k: 'bin', op: '^', a: base, b: unary() };
    }
    return base;
  }
  function atom(): Node {
    const x = peek();
    if (x === undefined) throw new ExprError('運算式不完整');
    if (isNum(x)) {
      take();
      return { k: 'num', v: Number(x), raw: x };
    }
    if (x === '(') {
      take('(');
      const e = ternary();
      take(')');
      return { k: 'paren', a: e };
    }
    if (isName(x)) {
      take();
      // 非函數名稱後接括號視為隱含乘法，例如 a(b+c)。
      if (peek() === '(' && Object.hasOwn(FUNCS, x)) {
        take('(');
        const args: Node[] = [];
        if (peek() !== ')') {
          args.push(ternary());
          while (peek() === ',') {
            take(',');
            args.push(ternary());
          }
        }
        take(')');
        return { k: 'call', fn: x, args };
      }
      return { k: 'var', name: x };
    }
    throw new ExprError(`無法解讀「${x}」`);
  }
  const node = ternary();
  if (p !== t.length) throw new ExprError(`多出的符號「${t[p]}」`);
  return node;
}

export type Vars = Record<string, number>;
function run(n: Node, vars: Vars): number {
  switch (n.k) {
    case 'num':
      return n.v;
    case 'var':
      if (Object.hasOwn(vars, n.name)) return vars[n.name];
      if (Object.hasOwn(CONSTS, n.name)) return CONSTS[n.name];
      throw new ExprError(`未知變數 ${n.name}`);
    case 'un': {
      const a = run(n.a, vars);
      return n.op === '-' ? -a : n.op === '!' ? Number(!a) : a;
    }
    case 'if':
      return run(n.c, vars) ? run(n.a, vars) : run(n.b, vars);
    case 'paren':
      return run(n.a, vars);
    case 'call':
      return FUNCS[n.fn](...n.args.map((x) => run(x, vars)));
    case 'bin': {
      if (n.op === '&&') return Number(!!run(n.a, vars) && !!run(n.b, vars));
      if (n.op === '||') return Number(!!run(n.a, vars) || !!run(n.b, vars));
      const a = run(n.a, vars),
        b = run(n.b, vars);
      switch (n.op) {
        case '+':
          return a + b;
        case '-':
          return a - b;
        case '*':
          return a * b;
        case '/':
          return a / b;
        case '%':
          return a % b;
        case '^':
          return a ** b;
        case '<':
          return Number(a < b);
        case '>':
          return Number(a > b);
        case '<=':
          return Number(a <= b + 1e-9);
        case '>=':
          return Number(a >= b - 1e-9);
        case '==':
          return Number(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)));
        case '!=':
          return Number(Math.abs(a - b) > 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)));
      }
    }
  }
  throw new ExprError('運算式結構不正確');
}

const cache = new Map<string, Node>();
export function compile(src: string): Node {
  let node = cache.get(src);
  if (!node) {
    node = parse(src);
    if (cache.size > 2000) cache.clear();
    cache.set(src, node);
  }
  return node;
}
export function evaluate(src: string | number, vars: Vars = {}): number {
  if (typeof src === 'number') return src;
  return run(compile(src), vars);
}
/** 取值失敗時回傳 NaN，供繪圖使用。 */
export function tryEval(src: string | number | undefined, vars: Vars, fallback = NaN): number {
  if (src === undefined) return fallback;
  try {
    const v = evaluate(src, vars);
    return Number.isFinite(v) ? v : fallback;
  } catch {
    return fallback;
  }
}
/** 回傳運算式使用的變數名稱，用於驗證教材。 */
export function variablesOf(src: string): string[] {
  const out = new Set<string>();
  const walk = (n: Node) => {
    if (n.k === 'var' && !Object.hasOwn(CONSTS, n.name)) out.add(n.name);
    if (n.k === 'un') walk(n.a);
    if (n.k === 'bin') {
      walk(n.a);
      walk(n.b);
    }
    if (n.k === 'call') n.args.forEach(walk);
    if (n.k === 'if') [n.c, n.a, n.b].forEach(walk);
    if (n.k === 'paren') walk(n.a);
  };
  walk(compile(src));
  return [...out];
}
/**
 * 解析學生輸入的數值答案：接受整數、小數、分數、帶負號、括號與 √／sqrt。
 * 例如 "3/4"、"-2.5"、"1681"、"2√3"、"(-3)^2"。
 */
/** 全形字（中文輸入法的 （）＋－／２ 等）轉半形、各種減號統一、去空白。不動括號，顯示用也安全。 */
export function normalizeChars(input: string): string {
  return (
    String(input ?? '')
      // 先換掉上標：NFKC 會把 ²、⁴ 變成普通的 2、4（2⁴ 會被讀成 24）
      .replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]+/g, (m) => '^' + [...m].map((c) => '⁰¹²³⁴⁵⁶⁷⁸⁹'.indexOf(c)).join(''))
      .normalize('NFKC') // 全形數字、全形空白、不換行空格、／ 都先統一
      // 帶分數「1 1/16」：去空白前直接換成假分數 17/16，免得被接成 11/16
      .replace(/(^|[^\d.])(\d+)\s+\(?(\d+)\)?\s*\/\s*\(?(\d+)\)?(?![\d.])/g, (_, pre, a, b, c) =>
        // 不是真分數的「2 5/4」「6 0/13」當成 2＋5/4，不會被接成 25/4
        Number(b) > 0 && Number(b) < Number(c) ? `${pre}${BigInt(a) * BigInt(c) + BigInt(b)}/${c}` : `${pre}(${a}+${b}/${c})`,
      )
      .replace(/[－−–—]/g, '-')
      // 其他「數字 空白 數字」不可默默接成一個數（1 7 不是 17）：留下無法剖析的記號
      .replace(/(\d)\s+(?=\d)/g, '$1#')
      .replace(/\s+/g, '')
  );
}
/**
 * 判斷學生答案用：再拿掉包住單一數或單一根式的多餘括號，例如 √(6)→√6、(4√5)/(15)→4√5/15，
 * 讓作答鍵盤產生的括號不會被誤判成「沒化簡」。只拿掉不會改變值的括號：
 * 前後緊接數字（2(3)、(√3)2）、函式呼叫 sqrt(12)、相乘 (2)(3) 都保留；
 * 係數乘根號 (3√5) 在 ÷ 後面或 ^ 前後也保留（4/(3√5) ≠ 4/3√5）；負數的括號也保留。
 */
export function normalizeInput(input: string): string {
  let s = normalizeChars(input);
  // 一次只拿掉一組，每次都用「目前的字串」判斷前後字元：(2)(3) 不能變成 23。
  for (let guard = 0; guard < 40; guard++) {
    let changed = false;
    for (const m of s.matchAll(/\(([\d.]*√?[\d.]+)\)/g)) {
      const atom = m[1],
        before = s[m.index! - 1] ?? '',
        after = s[m.index! + m[0].length] ?? '',
        product = /^[\d.]+√/.test(atom); // 3√5 是「3 × √5」，不是單一個數
      const keep =
        /[\d.(^]/.test(after) ||
        /[A-Za-z)]/.test(before) || // sqrt(12) 是函式呼叫；(2)(3) 是相乘
        (before === '√' && atom.startsWith('√')) || // √(√4)
        (/[\d.]/.test(before) && !atom.startsWith('√')) ||
        (product && /[/÷^]/.test(before));
      if (keep) continue;
      s = s.slice(0, m.index) + atom + s.slice(m.index! + m[0].length);
      changed = true;
      break;
    }
    if (!changed) break;
  }
  return s;
}
export function parseNumberAnswer(input: string): number {
  const s = normalizeInput(input)
    .trim()
    .replace(/，/g, ',')
    .replace(/\s+/g, '')
    // √(n) 或 √n；括號要成對才吃掉，避免 (√5+√3)/2 的右括號被誤吞。
    .replace(/√\(([\d.]+)\)|√([\d.]+)/g, (_, a, b) => `sqrt(${a ?? b})`)
    .replace(/√\(/g, 'sqrt(');
  if (!s || s.length > 60 || /[A-Za-z_]/.test(s.replace(/sqrt/g, '')))
    throw new ExprError('請輸入數字、分數或算式');
  const v = evaluate(s);
  if (!Number.isFinite(v)) throw new ExprError('答案不是有限的數');
  return v;
}
export function sameNumber(a: number, b: number, tolerance = 0): boolean {
  const tol = Math.max(tolerance, 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)));
  return Math.abs(a - b) <= tol;
}

/** 把學生輸入的根號寫法統一成 √n。 */
function normalizeRadicals(input: string): string {
  return normalizeInput(input)
    .replace(/÷/g, '/')
    .replace(/[－−]/g, '-')
    .replace(/sqrt\(\s*(\d+)\s*\)/gi, '√$1')
    .replace(/√\((\d+)\)/g, '√$1');
}
const squareFree = (n: number) => {
  for (let k = 2; k * k <= n; k++) if (n % (k * k) === 0) return false;
  return true;
};
/**
 * 檢查答案是否為最簡根式：根號內是大於 1 的無平方因數整數、分母沒有根號、
 * 同類方根已合併、有理數部分最多一項。例如 2√3、3+2√2、√6/3 合格；√12、1/√2、√2+√2 不合格。
 */
export function isSimplestRadical(input: string): boolean {
  try {
    return simplestShape(parse(radicalSource(input)));
  } catch {
    return false;
  }
}

/* ───────────── 最簡根式的形式（依剖析樹判斷，不靠字串比對） ───────────── */
// 合格的樣子：一串「項」相加減，或整個（多項）÷ 正整數。每一項是
//   整數、有限小數、約分的分數 n/d、√r、k√r、k√r/d、(n/d)√r、小數係數·√r
// r 是 >1、無平方因數的整數；同類方根已合併、有理數項最多一項、沒有 0 項；
// 不接受顯式乘號、次方、比較、條件運算、分母有根號、根號內有分數或小數、係數寫在根號後面。
type Term = { neg: boolean; num: bigint; den: bigint; dec: boolean; rad: bigint };
const unparen2 = (n: Node): Node => (n.k === 'paren' ? unparen2(n.a) : n);
function intLit(n: Node): bigint | null {
  let x = unparen2(n);
  if (x.k === 'un' && x.op === '+') x = unparen2(x.a); // 鍵盤可能產生 /(+2)
  if (x.k !== 'num') return null;
  const raw = x.raw ?? String(x.v);
  return /^\d+$/.test(raw) ? BigInt(raw) : null;
}
function shapeTerm(n: Node): Term | null {
  switch (n.k) {
    case 'paren':
      return shapeTerm(n.a);
    case 'un': {
      if (n.op !== '-' && n.op !== '+') return null;
      if (unparen2(n.a).k === 'un') return null; // -(-2)：還有待消去的符號
      const t = shapeTerm(n.a);
      return t && { ...t, neg: n.op === '-' ? !t.neg : t.neg };
    }
    case 'num': {
      const raw = n.raw ?? String(n.v);
      if (/^\d+$/.test(raw)) return { neg: false, num: BigInt(raw), den: 1n, dec: false, rad: 1n };
      if (/^\d*\.\d+$/.test(raw)) {
        const [i, f] = raw.split('.');
        const q = rat(BigInt((i || '0') + f), 10n ** BigInt(f.length));
        return { neg: false, num: q[0], den: q[1], dec: true, rad: 1n };
      }
      return null; // 2. 這種殘缺小數、科學記號
    }
    case 'call': {
      if (n.fn !== 'sqrt' || n.args.length !== 1) return null;
      const r = intLit(n.args[0]);
      if (r === null || r < 2n || r > ROOT_LIMIT) return null;
      const [k] = splitRoot(r);
      if (k !== 1n) return null; // √12、√4
      return { neg: false, num: 1n, den: 1n, dec: false, rad: r };
    }
    case 'bin': {
      if (n.op === '/') {
        const d = intLit(n.b);
        if (d === null || d < 2n) return null; // 分母只能是 ≥2 的整數字面值
        const a = shapeTerm(n.a);
        if (!a || a.den !== 1n || a.dec) return null; // 3√3/2/3、0.5/2
        if (a.num === 0n || igcd(a.num, d) !== 1n) return null; // 2√3/4、(−4)/6、0/1
        return { ...a, den: d };
      }
      if (n.op === '*' && n.sym !== 'times') {
        // 係數 × √r（係數在前）
        const a = shapeTerm(n.a),
          b = shapeTerm(n.b);
        if (!a || !b) return null;
        if (a.rad !== 1n || b.rad === 1n) return null; // 兩個都是數、兩個都是根式、根號寫在係數前
        if (b.num !== 1n || b.den !== 1n || b.neg) return null; // 右邊只能是 √r：(1/3)√3(3/2)
        if (unparen2(n.b).k !== 'call') return null; // 2(1√3)：右邊還有係數
        return { neg: a.neg, num: a.num, den: a.den, dec: a.dec, rad: b.rad };
      }
      return null;
    }
    default:
      return null;
  }
}
function shapeSum(n: Node, neg: boolean, out: Term[], first = true): boolean {
  // 和式裡用括號包住的子和式：(√2+(√3+1))/2、(√2+((√3+1)))/2；減去括號（√2−(√3+1)）還要去括號，不算最簡
  if (n.k === 'paren') {
    const inner = unparen2(n);
    if (inner.k === 'bin' && (inner.op === '+' || inner.op === '-')) return !neg && shapeSum(inner, neg, out, first);
  }
  if (n.k === 'bin' && (n.op === '+' || n.op === '-')) {
    return shapeSum(n.a, neg, out, first) && shapeSum(n.b, n.op === '-' ? !neg : neg, out, false);
  }
  const t = shapeTerm(n);
  if (!t) return false;
  // 第二項以後不可自帶正負號：4−(−√3)、(−5−(−√13))/6 還要把減負改成加
  if (!first && t.neg) return false;
  out.push({ ...t, neg: neg ? !t.neg : t.neg });
  return true;
}
function termsOk(ts: Term[]): boolean {
  if (ts.some((t) => t.num === 0n)) return false; // 0√3、√3＋0、√3＋.0
  const rads = ts.map((t) => t.rad);
  if (new Set(rads).size !== rads.length) return false; // 同類方根、有理數項最多一項
  return true;
}
function simplestShape(root: Node): boolean {
  // 單一項（含帶分數 (1+1/16)）直接判斷
  const single = shapeTerm(root);
  if (single) return single.num !== 0n || single.rad === 1n;
  let n = unparen2(root);
  let neg = false;
  if (n.k === 'un' && (n.op === '-' || n.op === '+')) {
    if (n.op === '-') neg = true;
    n = unparen2(n.a);
    if (n.k === 'un') return false; // -(-2)
  }
  // 整個答案是 0：0、+0、0.0
  const z = shapeTerm(n);
  if (z && z.num === 0n && z.rad === 1n) return true;
  // (多項)÷ 正整數：(1+√5)/2、−(5−√13)/6
  if (n.k === 'bin' && n.op === '/') {
    let inner = unparen2(n.a);
    while (inner.k === 'un' && (inner.op === '-' || inner.op === '+')) inner = unparen2(inner.a);
    if (inner.k === 'bin' && (inner.op === '+' || inner.op === '-')) {
      const d = intLit(n.b);
      if (d === null || d < 2n) return false;
      const ts: Term[] = [];
      if (!shapeSum(inner, false, ts) || !termsOk(ts)) return false;
      if (ts.some((t) => t.den !== 1n || t.dec)) return false; // 分子裡不能再有分數或小數
      return ts.reduce((g, t) => igcd(g, t.num), d) === 1n;
    }
  }
  const ts: Term[] = [];
  return shapeSum(n, neg, ts) && termsOk(ts);
}

/* ───────────── 精確根式運算（最簡根式判分用） ───────────── */
// 一個值寫成 Σ q·√r（r 是無平方因數的正整數，r＝1 表示有理數項），q 是約分後的分數 [分子, 分母]（BigInt，不會溢位）。
type Rat = [bigint, bigint];
type Surd = Map<bigint, Rat>;
const ROOT_LIMIT = 10n ** 8n; // 根號內超過 10⁸ 就不做精確判定，也不是最簡根式（國中題目遠小於此；避免試除太久）
class Unsupported extends Error {}
const babs = (a: bigint) => (a < 0n ? -a : a);
const igcd = (a: bigint, b: bigint): bigint => {
  a = babs(a);
  b = babs(b);
  while (b) [a, b] = [b, a % b];
  return a;
};
const RAT_LIMIT = 10n ** 60n; // 分子分母超過這個大小就不做精確判定（擋住 ((1.01^12)^12)^12 這類構造）
function rat(n: bigint, d = 1n): Rat {
  if (d === 0n) throw new Unsupported();
  if (n > RAT_LIMIT || -n > RAT_LIMIT || d > RAT_LIMIT || -d > RAT_LIMIT) throw new Unsupported();
  if (d < 0n) (n = -n), (d = -d);
  const g = igcd(n, d) || 1n;
  return [n / g, d / g];
}
const radd = (a: Rat, b: Rat) => rat(a[0] * b[1] + b[0] * a[1], a[1] * b[1]);
const rmul = (a: Rat, b: Rat) => rat(a[0] * b[0], a[1] * b[1]);
/** √n（n 為正整數）＝ k√t。 */
function splitRoot(n: bigint): [bigint, bigint] {
  if (n > ROOT_LIMIT) throw new Unsupported();
  let k = 1n,
    t = n;
  for (let f = 2n; f * f <= t; f++) while (t % (f * f) === 0n) (t /= f * f), (k *= f);
  return [k, t];
}
function surdAdd(a: Surd, b: Surd, sign = 1n): Surd {
  const out: Surd = new Map(a);
  for (const [r, q] of b) {
    const v = radd(out.get(r) ?? [0n, 1n], [sign * q[0], q[1]]);
    if (v[0] === 0n) out.delete(r);
    else out.set(r, v);
  }
  return out;
}
function surdMul(a: Surd, b: Surd): Surd {
  let out: Surd = new Map();
  for (const [r, p] of a)
    for (const [s2, q] of b) {
      // r、s 都已是無平方因數：√(r·s) ＝ g·√((r/g)(s/g))，g＝gcd(r, s)，不必再試除
      const g = igcd(r, s2);
      const k = g,
        t = (r / g) * (s2 / g);
      out = surdAdd(out, new Map([[t, rmul(rmul(p, q), [k, 1n])]]));
    }
  return out;
}
const rational = (x: Surd) => [...x.keys()].every((r) => r === 1n);
const onlyRat = (x: Surd): Rat => x.get(1n) ?? [0n, 1n];
/** 有限小數的字面值轉成精確分數：0.5 → 1/2、1.732050808 → 1732050808/10⁹。 */
function decimalRat(v: number, raw?: string): Rat {
  const m = /^(-?)(\d*)(?:\.(\d+))?$/.exec(raw ?? String(v));
  if (!m) throw new Unsupported(); // 1e-7 這類科學記號不做精確判定
  const frac = m[3] ?? '';
  if (!m[2] && !frac) throw new Unsupported();
  return rat(BigInt((m[1] ? '-' : '') + (m[2] || '0') + frac), 10n ** BigInt(frac.length));
}
type Walk = { decimal: boolean };
/** 轉成精確根式；寫法無法精確處理（分母有多項根式、負數開根等）丟 Unsupported。 */
function toSurd(n: Node, w: Walk): Surd {
  switch (n.k) {
    case 'num': {
      // 用字面原文建立有理數：Number 會把 9007199254740993、1.0000000000000001 捨入。
      if ((n.raw ?? String(n.v)).includes('.')) w.decimal = true;
      const q = decimalRat(n.v, n.raw);
      return q[0] === 0n ? new Map() : new Map([[1n, q]]);
    }
    case 'paren':
      return toSurd(n.a, w);
    case 'un': {
      const a = toSurd(n.a, w);
      if (n.op === '-') return surdAdd(new Map(), a, -1n);
      if (n.op === '+') return a;
      throw new Unsupported();
    }
    case 'call': {
      if (n.fn !== 'sqrt' || n.args.length !== 1) throw new Unsupported();
      const a = toSurd(n.args[0], w);
      if (!rational(a)) throw new Unsupported();
      const q = onlyRat(a);
      if (q[0] < 0n) throw new Unsupported();
      if (q[0] === 0n) return new Map();
      const [k, t] = splitRoot(q[0] * q[1]);
      return new Map([[t, rat(k, q[1])]]);
    }
    case 'bin': {
      const a = toSurd(n.a, w),
        b = toSurd(n.b, w);
      if (n.op === '+') return surdAdd(a, b);
      if (n.op === '-') return surdAdd(a, b, -1n);
      if (n.op === '*') return surdMul(a, b);
      if (n.op === '/') {
        if (b.size !== 1) throw new Unsupported();
        const [[r, q]] = [...b];
        // x ÷ (q√r) ＝ x × √r ÷ (q·r)
        return surdMul(a, new Map([[r, rat(q[1], q[0] * r)]]));
      }
      if (n.op === '^') {
        if (!rational(b)) throw new Unsupported();
        const e = onlyRat(b);
        if (e[1] !== 1n || e[0] < 0n || e[0] > 12n) throw new Unsupported();
        if (e[0] === 0n && a.size === 0) throw new Unsupported(); // 0⁰ 不定義
        let out: Surd = new Map([[1n, [1n, 1n]]]);
        for (let i = 0n; i < e[0]; i++) out = surdMul(out, a);
        return out;
      }
      throw new Unsupported();
    }
    default:
      throw new Unsupported();
  }
}
/** 根號的括號裡（依括號配對找到範圍）還有根號：√(2√3)、√((2)√3)。 */
function nestedRoot(src: string): boolean {
  const re = /√\(|sqrt\(/gi;
  let m: RegExpExecArray | null;
  while ((m = re.exec(src))) {
    let depth = 1,
      i = m.index + m[0].length;
    const start = i;
    for (; i < src.length && depth; i++) depth += src[i] === '(' ? 1 : src[i] === ')' ? -1 : 0;
    if (/√|sqrt/i.test(src.slice(start, i - 1))) return true;
  }
  return false;
}
/** parseNumberAnswer 用的同一種改寫：√n、√(…) 換成 sqrt(…)。 */
function radicalSource(input: string): string {
  // 巢狀根號（√(2√3)）不做精確判定：正規化會拿掉外層括號、改變意義
  if (nestedRoot(normalizeChars(input))) throw new Unsupported();
  return normalizeInput(input)
    .trim()
    .replace(/，/g, ',')
    .replace(/÷/g, '/')
    .replace(/√\(([\d.]+)\)|√([\d.]+)/g, (_, a, b) => `sqrt(${a ?? b})`)
    .replace(/√\(/g, 'sqrt(');
}
const coeffGcd = (x: Surd, start: bigint) => [...x.values()].reduce((g, q) => igcd(g, q[0]), start);
const intCoeffs = (x: Surd) => [...x.values()].every((q) => q[1] === 1n);
/**
 * 最簡根式題的精確比對：回傳 'exact'（兩者精確相等）、'approx'（不相等，且學生寫了小數而正確答案含根號）、
 * 'differ'（精確但不相等）、'unknown'（寫法無法精確處理，交給數值比對）。
 */
/** 教材驗證用：最簡根式的標準答案必須能精確比較。 */
export function isExactRadical(answer: string): boolean {
  try {
    toSurd(parse(radicalSource(answer)), { decimal: false });
    return true;
  } catch {
    return false;
  }
}
export function compareRadical(
  given: string,
  answer: string,
): 'exact' | 'differ' | 'approx' | 'unsupported' | 'unknown' {
  let want: Surd, got: Surd;
  const gw: Walk = { decimal: false };
  try {
    want = toSurd(parse(radicalSource(answer)), { decimal: false });
  } catch {
    return 'unknown';
  }
  try {
    got = toSurd(parse(radicalSource(given)), gw);
  } catch {
    // 正確答案含根號、學生的寫法卻無法精確化成根式（%、超大數、分母有多項根式…）：不靠數值容差給分。
    return rational(want) ? 'unknown' : 'unsupported';
  }
  if (surdAdd(got, want, -1n).size === 0) return 'exact';
  return gw.decimal && !rational(want) ? 'approx' : 'differ';
}

/* ───────────── 轉成 LaTeX（讓學生輸入的算式以課本樣式顯示） ───────────── */
const PREC: Record<string, number> = { '+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '^': 4 };
function prec(n: Node): number {
  if (n.k === 'bin') return PREC[n.op] ?? 0;
  if (n.k === 'un') return 3;
  if (n.k === 'if') return 0;
  return 5;
}
function texNumber(v: number): string {
  return String(+v.toFixed(10));
}
const unparen = (n: Node): Node => (n.k === 'paren' ? unparen(n.a) : n);
export function nodeToTex(n: Node): string {
  const wrap = (x: Node, min: number) => (prec(x) < min ? `\\left(${nodeToTex(x)}\\right)` : nodeToTex(x));
  switch (n.k) {
    case 'num':
      return texNumber(n.v);
    case 'var':
      return n.name === 'pi' ? '\\pi' : n.name;
    case 'paren':
      return `\\left(${nodeToTex(n.a)}\\right)`;
    case 'un':
      return n.op === '-' ? `-${wrap(n.a, 2)}` : wrap(n.a, 3);
    case 'call':
      if (n.fn === 'sqrt') return `\\sqrt{${nodeToTex(unparen(n.args[0]))}}`;
      if (n.fn === 'abs') return `\\left|${nodeToTex(unparen(n.args[0]))}\\right|`;
      return `\\operatorname{${n.fn}}\\left(${n.args.map(nodeToTex).join(',')}\\right)`;
    case 'if':
      return nodeToTex(n.a);
    case 'bin': {
      if (n.op === '/' && n.sym === 'div') return `${wrap(n.a, 2)}\\div ${wrap(n.b, 3)}`;
      if (n.op === '/') return `\\frac{${nodeToTex(unparen(n.a))}}{${nodeToTex(unparen(n.b))}}`;
      if (n.op === '^') return `${wrap(n.a, 5)}^{${nodeToTex(unparen(n.b))}}`;
      if (n.op === '+') return `${nodeToTex(n.a)}+${nodeToTex(n.b)}`;
      if (n.op === '-') return `${nodeToTex(n.a)}-${wrap(n.b, 2)}`;
      if (n.op === '*') {
        const left = wrap(n.a, 2),
          right = wrap(n.b, 3);
        if (n.sym === 'times') return `${left}\\times ${right}`;
        // 隱含乘法照原樣並排：2√3、3x、(a+b)(a−b)。
        return n.b.k === 'num' ? `${left}\\cdot ${right}` : `${left}${right}`;
      }
      return `${nodeToTex(n.a)}${n.op}${nodeToTex(n.b)}`;
    }
  }
}
/** 學生輸入的答案（如 4√6/3+√2）轉 LaTeX；無法解析時回傳 null。 */
export function answerToTex(input: string): string | null {
  try {
    const s = normalizeChars(input)
      .replace(/[－−]/g, '-')
      .replace(/[×＊]/g, '*')
      .replace(/[／]/g, '/')
      .replace(/＋/g, '+')
      .replace(/²/g, '^2')
      .replace(/³/g, '^3')
      // 前面加空格，避免 a√b 被讀成變數「asqrt」。
      .replace(/√\(([\d.]+)\)|√([\d.]+|[A-Za-z])/g, (_, a, b) => ` sqrt(${a ?? b})`)
      .replace(/√\(/g, ' sqrt(');
    if (!s || s.length > 120) return null;
    return nodeToTex(parse(s));
  } catch {
    return null;
  }
}
