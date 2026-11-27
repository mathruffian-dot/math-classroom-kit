// 1-1 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有兩題互給答案。
// 由 scripts/quiz-src/g9-1-1-leakcheck.py 呼叫：node scripts/lessons-src/g9-1-1-hwsample.mjs <張數> <事實表.json>
// 事實表由 leakcheck 產生（「課程:題位#變式」→ { given：題幹明列的比與連比, answer：答案的連比 }）。需要先跑 npm run lessons（讀 content/homework.generated.json）。
// 互給答案：一題的答案連比是另一題題幹明列的連比，或兩題題幹的條件（兩個以上的比）完全相同。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const keys = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g911-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g9-1-1a', 'g9-1-1b', 'g9-1-1c'];
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
let bad = 0,
  total = 0;
const seen = new Set();
const P = (k) => k.filter((s) => s.startsWith('P'));
for (const scope of scopes)
  for (let i = 0; i < sheets; i++) {
    const items = pickItems([], 1 + (i % 30), scope, new Set());
    total++;
    if (items.length !== 10) {
      console.log(`✗ ${scope.join('+')} 抽到 ${items.length} 題（應為 10 題），先跑 npm run lessons`);
      process.exit(1);
    }
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
    const missing = ks.filter((k) => !(k in keys));
    if (missing.length) {
      console.log(`✗ 抽到的題目沒有比對資料：${missing.join('、')}`);
      process.exit(1);
    }
    for (let a = 0; a < ks.length; a++)
      for (let b = 0; b < ks.length; b++) {
        if (a === b) continue;
        const A = keys[ks[a]],
          B = keys[ks[b]];
        const give = A.answer.filter((t) => B.given.includes(t));
        const same = b > a && P(A.given).length >= 2 && P(A.given).join() === P(B.given).join();
        const tag = `${ks[a]} → ${ks[b]}`;
        if ((give.length || same) && !seen.has(tag)) {
          seen.add(tag);
          bad++;
          console.log(`✗ 同卷互給答案：${tag}（${give[0] || '條件相同'}）`);
        }
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
