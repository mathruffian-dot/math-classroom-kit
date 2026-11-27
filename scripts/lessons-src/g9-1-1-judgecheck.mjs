// 1-1 多格 numeric 的作答唯一性自查：把所有符合題意的作答丟進平台的 judge（worker/validation.ts），確認題幹指定的形式讓答案唯一。
// 用法：node scripts/lessons-src/g9-1-1.mjs && node scripts/lessons-src/g9-1-1-judgecheck.mjs
// 做法：
// - 由 g9-1-1-checks.json 找出「一串連比填三格」的小題組（kind＝ratio、同一組條件、target 三項）。
// - 符合兩個已知比的作答＝正解的 k 倍（k＝2、3、1/2…能得到整數的都試）；換序不符合題目指定的字母順序，另外確認 judge 判錯。
// - 題幹（activity.prompt 或小題）一定要寫「最簡正整數比」（否則 2 倍、−1 倍都符合題意）；正解本身必須是正的最簡整數比。
// - 正解判對；k 倍、換序都判錯。
// - 單格的連比（半完成範例 6:9:□）：其他兩項已給，□ 唯一；確認只有正解判對（k 倍的那一項判錯）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g911-judge-'));
let judge;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ judge } = await import(pathToFileURL(join(dir, 'v.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const checks = JSON.parse(await readFile(join(root, 'scripts/lessons-src/g9-1-1-checks.json'), 'utf8'));
const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
const bad = [];
let groups = 0,
  tries = 0;
for (const lid of ['g9-1-1a', 'g9-1-1b', 'g9-1-1c']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  for (const s of les.slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    const specs = a.items ? a.items.map((_, i) => checks.find((c) => c.id === `${a.id}#${i + 1}`)) : [checks.find((c) => c.id === a.id)];
    const base = a.items ? a.items.map((it) => it.answer) : a.answer;
    if (judge(a, base) !== true) bad.push(`${s.id}：正解本身判錯`);
    // 三格一組的連比
    const key = (c) => (c?.kind === 'ratio' && c.target.length === 3 ? JSON.stringify([c.eqs, c.target]) : null);
    const seen = new Map();
    specs.forEach((c, i) => {
      const k = key(c);
      if (k) seen.set(k, [...(seen.get(k) || []), i]);
    });
    for (const [, idx] of seen) {
      const texts = [a.prompt, ...idx.map((i) => a.items?.[i]?.prompt || '')].join(' ');
      const ans = idx.map((i) => Number(a.items ? a.items[i].answer : a.answer));
      if (idx.length === 3) {
        groups++;
        // 第 2 次複審：全負的最簡整數比（−1 倍）也符合題意，題幹必須明定「正整數」，或 judge 要接受全負的寫法（兩者至少一項成立）
        const neg = a.items ? a.items.map((it) => it.answer) : a.answer;
        idx.forEach((i, j) => (neg[i] = String(-ans[j])));
        const negOk = judge(a, neg) === true;
        if (!/最簡正整數比/.test(texts) && !negOk)
          bad.push(`${s.id}：三格連比沒有明定「最簡正整數比」，全負的 ${ans.map((v) => -v).join(':')} 也符合題意卻被判錯`);
        if (ans.some((v) => v <= 0) || ans.reduce(gcd) !== 1) bad.push(`${s.id}：正解 ${ans.join(':')} 不是正的最簡整數比（−1 倍也是最簡整數比）`);
        const alts = [];
        for (const k of [2, 3, 1 / 2, 1 / 3, ...(negOk ? [] : [-1])]) {
          const v = ans.map((x) => x * k);
          if (v.every(Number.isInteger)) alts.push([`${k} 倍`, v]);
        }
        alts.push(['換序', [ans[1], ans[0], ans[2]]], ['倒過來', [...ans].reverse()]);
        for (const [why, v] of alts) {
          if (why !== '換序' && why !== '倒過來' && v.join() === ans.join()) continue;
          const val = a.items ? a.items.map((it) => it.answer) : a.answer;
          idx.forEach((i, j) => (val[i] = String(v[j])));
          tries++;
          if (judge(a, val) !== false) bad.push(`${s.id}：${why}（${v.join(':')}）被判對`);
        }
      } else {
        // 單格：其他項已在題幹給定（半完成範例），k 倍的那一項必須判錯
        for (const i of idx) {
          for (const k of [2, 3]) {
            const val = a.items ? a.items.map((it) => it.answer) : String(Number(a.answer) * k);
            if (a.items) val[i] = String(Number(a.items[i].answer) * k);
            tries++;
            if (judge(a, val) !== false) bad.push(`${s.id}：單格連比的 ${k} 倍被判對`);
          }
        }
      }
    }
  }
}
// 第 3 次複審：只問連比「某一項／對應的數」的格子（不是三格一組），等值的連比（同乘 2）也符合題意，
// 題幹要指定寫法（最簡正整數比，或「依題目數量直接寫出」），或用 □ 固定其他項。
const termOK = (text) => /最簡正整數比|直接寫出|不約分/.test(text) || /\d\s*:\s*\d[^。]*\square|\square[^。]*\d\s*:\s*\d/.test(text);
for (const lid of ['g9-1-1a', 'g9-1-1b', 'g9-1-1c']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  for (const s of les.slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    for (const it of a.items || [{ prompt: '' }]) {
      const t = `${a.prompt} ${it.prompt}`;
      if (/對應的數|的項/.test(t) && !termOK(t)) bad.push(`${s.id}：問連比的一項，沒有指定寫法（等值的連比也符合題意）：${it.prompt || a.prompt}`);
    }
  }
}
if (termOK('(1) 連比 蘋果汁：鳳梨汁：胡蘿蔔汁 中，鳳梨汁對應的數')) throw new Error('回歸案例（a-juice 舊寫法）沒有被擋下');
// 回歸案例：複審抓到的兩種寫法（沒寫最簡、沒寫正）必須被這支腳本擋下
for (const p of ['$a:b:c=$？（三格依序）', '$a:b:c$ 化成最簡整數比，依序填入三格'])
  if (/最簡正整數比/.test(p)) throw new Error('回歸案例沒有被擋下：' + p);
for (const b of bad) console.log('✗', b);
console.log(`${bad.length ? '✗' : '✓'} 多格 numeric 作答唯一性：${groups} 組三格連比、${tries} 個符合條件或換序的作答丟進平台 judge，${bad.length} 筆問題`);
process.exit(bad.length ? 1 : 0);
