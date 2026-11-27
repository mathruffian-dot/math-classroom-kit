// 4-3 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有互給答案。
// 仿 g8-4-1-hwsample.mjs（不改 4-1 的檔）。由 scripts/quiz-src/g8-4-3-dupcheck.py 呼叫：
//   node scripts/lessons-src/g8-4-3-hwsample.mjs <張數> <題目資料.json>
// 題目資料由 dupcheck 用 SymPy 產生：「課程:題位#變式（0 起算）」→ { eq: [這一題背後的方程式（整理後）], give: [題幹寫出的數], ans: [所求答案的數] }。
// 規則（同一張卷任兩題 A、B，含同一題型的不同變式）：
//   R1 A、B 背後是同一個方程式（一題的過程就是另一題的解）。
//   R2 A 的題幹寫出的數（≥10 或小數）＝B 要求的答案，而且 A、B 的題幹另外還共用至少 2 個「≥10 或小數」的數
//      （同一類情境，題幹的數字可以直接當答案；「每降價 1 元」這類小數字到處都有，不算同類）。
//   參考：只有數字相同、情境不同的（R2 不成立）另外計數，不算錯。
// 需要先跑 npm run lessons（讀 content/homework.generated.json）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const info = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g843-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g8-4-3a', 'g8-4-3b', 'g8-4-3c'];
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
const distinct = (v) => Math.abs(Number(v)) >= 10 || !Number.isInteger(Number(v));
let bad = 0,
  total = 0,
  weak = 0,
  pairs = 0;
const seen = new Set();
const seenWeak = new Set();
// 抽卷情境：沒有作答紀錄（隨機）＋每個題型各當一次「弱項」（同一座號在該題型答錯 3 次：平台會從這個題型抽到 3 個變式）
// （審核意見 5：只用空紀錄抽不到同題型的 3 個變式同卷）
const runs = [];
for (const scope of scopes) {
  runs.push([scope, []]);
  for (const lessonId of scope)
    for (let q = 1; q <= 10; q++) {
      const slot = `${lessonId}:q${q}`;
      runs.push([scope, Array.from({ length: 3 }, (_, k) => ({ at: k, seat: 1, lessonId, source: 'quiz', item: `q${q}`, slot, correct: false }))]);
    }
}
for (const [scope, records] of runs)
  for (let i = 0; i < sheets; i++) {
    const items = pickItems(records, records.length ? 1 : 1 + (i % 30), scope, new Set());
    total++;
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
    for (const k of ks) if (!info[k]) throw new Error(`沒有 ${k} 的題目資料`);
    for (let a = 0; a < ks.length; a++)
      for (let b = 0; b < ks.length; b++) {
        if (a === b) continue;
        pairs++;
        const A = info[ks[a]],
          B = info[ks[b]];
        const tag = `${ks[a]} → ${ks[b]}`;
        if (a < b) {
          const common = A.eq.filter((e) => B.eq.includes(e));
          if (common.length && !seen.has('R1' + tag)) {
            seen.add('R1' + tag);
            bad++;
            console.log(`✗ R1 同卷共用方程式：${tag}（${common[0]}＝0）`);
          }
        }
        const given = A.give.filter((v) => B.ans.includes(v) && distinct(v));
        if (!given.length) continue;
        const shared = A.give.filter((v) => B.give.includes(v) && distinct(v) && !given.includes(v)).length;
        if (shared >= 2) {
          if (!seen.has('R2' + tag)) {
            seen.add('R2' + tag);
            bad++;
            console.log(`✗ R2 ${ks[a]} 的題幹寫出 ${given[0]}，是同類題 ${ks[b]} 的答案`);
          }
        } else if (!seenWeak.has(tag)) {
          seenWeak.add(tag);
          if (process.env.VERBOSE && weak < 8) console.log(`  參考：${ks[a]} 的題幹寫出 ${given[0]}，${ks[b]} 的答案也是 ${given[0]}（情境不同）`);
          weak++;
        }
      }
  }
console.log(
  `${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂、整節各一種範圍；每個範圍：無紀錄 ${sheets} 張＋每個題型當弱項各 ${sheets} 張，比對 ${pairs} 組題目），同卷互給答案 ${bad} 組；只是數字相同、情境不同的 ${weak} 組（參考）`,
);
process.exit(bad ? 1 : 0);
