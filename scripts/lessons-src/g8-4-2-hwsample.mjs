// 4-2 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有兩題共用同一個方程式、或一題題幹給出另一題所求的根／數值。
// 由 scripts/quiz-src/g8-4-2-dupcheck.py 呼叫：node scripts/lessons-src/g8-4-2-hwsample.mjs <張數> <題幹方程式表.json>
// 方程式表由 leakcheck 用 SymPy 產生（「課程:題位#變式」→ 正規化後的方程式字串）。需要先跑 npm run lessons（讀 content/homework.generated.json）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const keys = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g842-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g8-4-2a', 'g8-4-2b', 'g8-4-2c', 'g8-4-2d', 'g8-4-2e', 'g8-4-2f'];
// 範圍：每一堂單獨派題，以及整節派題（魔王戰那一課的「整節作業」）
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
let bad = 0,
  total = 0;
const seen = new Set();
for (const scope of scopes)
  for (let i = 0; i < sheets; i++) {
    const items = pickItems([], 1 + (i % 30), scope, new Set());
    total++;
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
    for (let a = 0; a < ks.length; a++)
      for (let b = a + 1; b < ks.length; b++) {
        // g＝題幹給出的（方程式、明列的根、特定數值），a＝這一題要求的（方程式、答案的數值）：一題的 g 碰到另一題的 a 就是互給答案
        const ka = keys[ks[a]] || { g: [], a: [] },
          kb = keys[ks[b]] || { g: [], a: [] };
        const common = [...ka.g.filter((e) => kb.a.includes(e)), ...kb.g.filter((e) => ka.a.includes(e))];
        const tag = `${ks[a]} + ${ks[b]}`;
        if (common.length && !seen.has(tag)) {
          seen.add(tag);
          bad++;
          console.log(`✗ 同卷互給答案：${tag}（${common[0]}）`);
        }
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
