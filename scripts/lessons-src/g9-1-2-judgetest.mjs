// 1-2 數值題判分自查：把每一小題「所有符合題意的作答」（答案本身、未約分的等值分數、小數）丟進平台的判分函式
// （worker/validation.ts 的 judgeOriginal，和學生作答同一套），確認都判對；再把常見錯答（倒過來的比值、差 1、只算一半）
// 丟進去確認都判錯——答案唯一，而且「比值」題的前後項順序由題幹指定（前項÷後項）。暖身估一估另外測容差的邊界。
// 用法：node scripts/lessons-src/g9-1-2-judgetest.mjs
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g912-judge-'));
let judgeOriginal;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ judgeOriginal } = await import(pathToFileURL(join(dir, 'v.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const gcd = (a, b) => (b ? gcd(b, a % b) : a);
const parse = (s) => {
  const m = String(s).match(/^(-?\d+)\/(\d+)$/);
  if (m) return [+m[1], +m[2]];
  if (/^-?\d+$/.test(s)) return [+s, 1];
  const d = String(s).match(/^(-?\d+)\.(\d+)$/);
  if (d) {
    const q = 10 ** d[2].length;
    const p = Math.round(+s * q);
    const g = gcd(Math.abs(p), q);
    return [p / g, q / g];
  }
  return null;
};
let ok = 0;
const bad = [];
const expect = (cond, msg) => (cond ? ok++ : bad.push(msg));
for (const id of ['a', 'b', 'c', 'd'].map((x) => `g9-1-2${x}`)) {
  const lesson = JSON.parse(await readFile(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const w = join(root, 'content/warmups', `${id}.json`);
  const slides = [...(existsSync(w) ? JSON.parse(await readFile(w, 'utf8')).slides : []), ...lesson.slides];
  for (const s of slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    const items = a.items ?? [{ prompt: a.prompt, answer: a.answer, tolerance: a.tolerance }];
    items.forEach((it, k) => {
      const where = `${id} ${s.id}#${k + 1}（${it.prompt}＝${it.answer}）`;
      const pq = parse(it.answer);
      if (!pq) {
        expect(judgeOriginal(a, k, it.answer), `${where}：答案本身判錯`);
        return;
      }
      const [p, q] = pq;
      const v = p / q;
      const right = [it.answer, `${2 * p}/${2 * q}`, `${3 * p}/${3 * q}`];
      if (Number.isInteger(v)) right.push(String(v));
      else if (/^\d+(\.\d{1,4})?$/.test(String(v))) right.push(String(v));
      const tol = it.tolerance ?? a.tolerance ?? 0;
      for (const r of right) expect(judgeOriginal(a, k, r), `${where}：等值作答「${r}」被判錯`);
      const wrong = [String(v + 1), String(v / 2 === v ? v + 2 : v / 2)];
      if (/比值/.test(a.prompt + it.prompt) && p !== q) wrong.push(`${q}/${p}`); // 前後項倒過來
      for (const x of wrong) if (Math.abs(+eval(x) - v) > tol) expect(!judgeOriginal(a, k, x), `${where}：錯答「${x}」被判對`);
      if (tol) {
        expect(judgeOriginal(a, k, String(+(v + tol * 0.9).toFixed(4))), `${where}：容差內被判錯`);
        expect(!judgeOriginal(a, k, String(+(v + tol * 1.2).toFixed(4))), `${where}：容差外被判對`);
      }
    });
  }
}
console.log(bad.length ? bad.join('\n') : `✓ 數值題判分：${ok} 項全部符合（等值作答判對、錯答與倒過來的比值判錯、容差邊界）`);
process.exit(bad.length ? 1 : 0);
