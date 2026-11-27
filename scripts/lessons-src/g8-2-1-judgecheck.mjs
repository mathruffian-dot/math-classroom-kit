// 2-1 數值題的判分自查：把各種寫法丟進平台的 judge（worker/validation.ts），確認判分符合題意。
// 用法：node scripts/lessons-src/g8-2-1.mjs && node scripts/lessons-src/warmups-g8-2-1.mjs && node scripts/lessons-src/g8-2-1-judgecheck.mjs
// 檢查：
// 1. 每一題（每一小題）的標準答案本身判對。
// 2. 精確值題（form＝simplest-radical）：
//    - 等值的其他合理寫法判對：分數 ↔ 有限小數（7/5 ↔ 1.4）、√(13) ↔ √13；
//    - 沒有算完的寫法判錯：根號內還是完全平方數（√196、√(9^2)）、分數沒約分（10/12）、根式用小數近似（√13 寫成 3.6056）。
// 3. 近似值題（也設 form）：只有取位正確的一位小數（或整數）判對；多寫位數（2.65、2.6458）、取錯（2.7）判錯；2.60 這種補 0 判對。
// 4. 一題一格只有一個數：沒有「由小到大」「最簡整數比」這類多種正解的問題（2-1 的 IRS 每格都是單一數值）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g821-judge-'));
let judge;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ judge } = await import(pathToFileURL(join(dir, 'v.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const bad = [];
let n = 0;
const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
/** 同一格換一種寫法：其他格照標準答案。 */
function tryOne(a, idx, value) {
  if (!a.items) return judge(a, value);
  return judge(a, a.items.map((it, i) => (i === idx ? value : it.answer)));
}
function variants(ans, exact) {
  const ok = [],
    no = [];
  const neg = ans.startsWith('-') ? '-' : '';
  const body = ans.replace(/^-/, '');
  let m;
  if ((m = /^(\d+)\/(\d+)$/.exec(body))) {
    const [p, q] = [Number(m[1]), Number(m[2])];
    no.push(`${neg}${p * 2}/${q * 2}`); // 沒約分（精確值題判錯；近似值題沒有分數答案）
    const d = p / q;
    if (Number.isFinite(d) && /^\d+(\.\d{1,4})?$/.test(String(d))) ok.push(`${neg}${d}`); // 有限小數
    else no.push(`${neg}${d.toFixed(4)}`); // 循環小數的近似
    no.push(`${neg}√${p * p}/${q}`); // 分子還有根號沒算（√(p²)/q）
  } else if ((m = /^√(\d+)$/.exec(body))) {
    ok.push(`${neg}√(${m[1]})`);
    no.push(`${neg}${Math.sqrt(Number(m[1])).toFixed(4)}`);
  } else if ((m = /^\d+(\.\d+)?$/.exec(body))) {
    const v = Number(body);
    if (exact) {
      if (Number.isInteger(v) && v > 1) no.push(`${neg}√${v * v}`); // 還沒開出來
      if (!Number.isInteger(v)) {
        const k = body.split('.')[1].length,
          den = 10 ** k,
          num = Math.round(v * den),
          g = gcd(num, den);
        ok.push(`${neg}${num / g}/${den / g}`); // 小數 ↔ 約分後的分數
      }
    } else {
      if (!Number.isInteger(v)) {
        ok.push(`${neg}${body}0`); // 2.60
        no.push(`${neg}${(v + 0.05).toFixed(2)}`, `${neg}${(v + 0.1).toFixed(1)}`, `${neg}${(v - 0.1).toFixed(1)}`);
      } else no.push(`${neg}${v + 0.4}`, `${neg}${v + 1}`);
    }
  }
  return { ok, no };
}
// 近似值題（十分逼近、計算機、估一估）：由 checks.json 的規格判斷；這類題也設 form＝simplest-radical，但取位規則照近似值測
const checks = JSON.parse(await readFile(join(root, 'scripts/lessons-src/g8-2-1-checks.json'), 'utf8'));
const APPROX = new Set(checks.filter((c) => ['round1', 'floor1', 'ceil1', 'floorint', 'ceilint'].includes(c.kind)).map((c) => c.id));
// Codex 首輪 #4 的反例：照抄待計算的式子、沒算完、不是小數，都要判錯
const RAW = {
  'd-table-q': [['1.6^2', '1.6×1.6'], ['1.8^2'], ['√2.89', 'sqrt(2.89)']],
  'd-calc-q': [['sqrt(16.81)', '√16.81', '√(16.81)'], ['√230', '15.17'], ['sqrt(841)', '√841']],
  'd-practice-q': [['√4'], ['54/20'], ['26/10', '√7']],
  'd-steps-q': [['1.75^2', '1.75×1.75'], ['√3', '1.73']],
};
for (const lid of ['g8-2-1a', 'g8-2-1b', 'g8-2-1c', 'g8-2-1d', 'g8-2-1e', 'g8-2-1f']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  const warm = JSON.parse(await readFile(join(root, 'content/warmups', `${lid}.json`), 'utf8')).slides;
  for (const s of [...warm, ...les.slides]) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    const answers = a.items ? a.items.map((it) => it.answer) : [a.answer];
    if (judge(a, a.items ? answers : a.answer) !== true) bad.push(`${lid} ${s.id}：標準答案本身判錯`);
    if (a.form !== 'simplest-radical') bad.push(`${lid} ${s.id}：沒有設 form（沒算完的式子會判對）`);
    if (a.tolerance) bad.push(`${lid} ${s.id}：不應自訂容差`);
    answers.forEach((ans, i) => {
      const cid = a.items ? `${a.id}#${i + 1}` : a.id;
      const approx = APPROX.has(cid) || a.id === 'warmup-est' || a.id === 'd-calc-q' && i === 1;
      const { ok, no } = variants(ans, !approx);
      no.push(`${ans}*1`, `(${ans})^1`); // 顯式運算一律判錯
      if (RAW[a.id]?.[i]) no.push(...RAW[a.id][i]);
      for (const v of ok) {
        n++;
        if (tryOne(a, i, v) !== true) bad.push(`${lid} ${s.id} 第 ${i + 1} 格：等值寫法「${v}」被判錯（答案 ${ans}）`);
      }
      for (const v of no) {
        n++;
        if (tryOne(a, i, v) === true) bad.push(`${lid} ${s.id} 第 ${i + 1} 格：「${v}」不該判對（答案 ${ans}${approx ? '，近似值' : '，精確值'}）`);
      }
    });
  }
}
// 平台改用剖析樹判形式（第 2 次複審同期）：帶分數「1 1/16」要讀成 1＋1/16，不能讀成 11/16；近似值題的核心預期再確認一次
const EXPECT = [
  [{ type: 'numeric', answer: '17/16', form: 'simplest-radical' }, '1 1/16', true, '帶分數 1 1/16＝17/16'],
  [{ type: 'numeric', answer: '17/16', form: 'simplest-radical' }, '11/16', false, '11/16 不是 1 1/16'],
  [{ type: 'numeric', answer: '11/16', form: 'simplest-radical' }, '1 1/16', false, '1 1/16 不能讀成 11/16'],
  [{ type: 'numeric', answer: '2.6', form: 'simplest-radical' }, '2.60', true, '近似值補 0'],
  [{ type: 'numeric', answer: '2.6', form: 'simplest-radical' }, '26/10', false, '近似值寫未約分分數'],
  [{ type: 'numeric', answer: '2.56', form: 'simplest-radical' }, '1.6^2', false, '照抄算式'],
  [{ type: 'numeric', answer: '29', form: 'simplest-radical' }, '√841', false, '根號內還是完全平方數'],
];
for (const [a, v, want, why] of EXPECT) {
  n++;
  if (judge(a, v) !== want) bad.push(`平台判分預期：「${v}」應${want ? '判對' : '判錯'}（${why}）`);
}
// 已知限制（平台判分，主 session 處理）：約分後的分數（27/10）等於有限小數時仍判對，題目要求寫小數也無法擋
if (judge({ type: 'numeric', answer: '2.7', form: 'simplest-radical' }, '27/10') === true) console.log('△ 已知限制：近似值題寫成約分後的分數（27/10）仍判對，平台無法要求一定寫小數');
for (const b of bad) console.log('✗', b);
console.log(`${bad.length ? '✗' : '✓'} 判分自查：${n} 種寫法，${bad.length} 筆不符`);
process.exit(bad.length ? 1 : 0);
