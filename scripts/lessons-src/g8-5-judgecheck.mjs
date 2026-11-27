// 第 5 章 numeric 作答唯一性自查：把常見的「也說得通」的寫法丟進平台的 judge（worker/validation.ts），確認題幹指定的形式讓答案唯一。
// 用法：node scripts/lessons-src/g8-5.mjs && node scripts/lessons-src/warmups-g8-5.mjs && node scripts/lessons-src/g8-5-judgecheck.mjs
// 每一格：
// - 正解判對；沒有自訂容差（tolerance）。
// - 百分比題（題目或小題寫「百分比只填數字」）：小數寫法（35 → 0.35）、分數寫法（7/20）、帶 % 符號都判錯，所以題幹一定要寫「只填數字，不寫 %」。
// - 取位題（暖身估一估）：沒四捨五入的值（29.73）與差 1 的整數判錯。
// - 人數題：答案必須是正整數。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g85-judge-'));
let judge;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ judge } = await import(pathToFileURL(join(dir, 'v.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const bad = [];
let cells = 0,
  tries = 0;
const PCT = /百分比只填數字|只填數字，不寫 %/;
for (const lid of ['g8-5a', 'g8-5b', 'g8-5c', 'g8-5d']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  const warm = JSON.parse(await readFile(join(root, 'content/warmups', `${lid}.json`), 'utf8')).slides;
  for (const s of [...warm, ...les.slides]) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    const list = a.items ? a.items.map((it, i) => ({ i, prompt: `${a.prompt} ${it.prompt}`, answer: it.answer, tol: it.tolerance })) : [{ i: null, prompt: a.prompt, answer: a.answer, tol: a.tolerance }];
    const base = a.items ? a.items.map((it) => it.answer) : a.answer;
    if (judge(a, base) !== true) bad.push(`${lid}:${s.id} 正解本身判錯`);
    for (const c of list) {
      cells++;
      if (c.tol || a.tolerance) bad.push(`${lid}:${s.id} 設了自訂容差`);
      const v = Number(c.answer);
      const put = (x) => {
        if (c.i === null) return String(x);
        const arr = [...base];
        arr[c.i] = String(x);
        return arr;
      };
      const wrong = [];
      if (PCT.test(c.prompt)) {
        wrong.push(v / 100, `${c.answer}%`);
        const m = (s.activity.explanation || '').match(/\\dfrac\{(\d+)\}\{(\d+)\}/);
        if (m && Number(m[1]) / Number(m[2]) !== v) wrong.push(`${m[1]}/${m[2]}`);
      }
      if (!Number.isInteger(v)) wrong.push(Math.round(v * 10) / 10 === v ? Math.round(v) : Math.round(v * 10) / 10);
      if (s.id === 'warmup') wrong.push(v - 1, v + 1, v - 0.27);
      if (/人|幾人/.test(c.prompt) && !PCT.test(c.prompt) && (!Number.isInteger(v) || v <= 0)) bad.push(`${lid}:${s.id} 人數答案 ${c.answer} 不是正整數`);
      for (const w of wrong) {
        tries++;
        let r;
        try {
          r = judge(a, put(w));
        } catch {
          r = false;
        }
        if (r !== false) bad.push(`${lid}:${s.id}${c.i === null ? '' : `#${c.i + 1}`}：${w} 也判對（正解 ${c.answer}）`);
      }
    }
  }
}
for (const b of bad) console.log('✗', b);
console.log(`${bad.length ? '✗' : '✓'} 第 5 章 numeric 判分：${cells} 格，另外試了 ${tries} 種其他寫法，${bad.length} 筆問題`);
process.exit(bad.length ? 1 : 0);
