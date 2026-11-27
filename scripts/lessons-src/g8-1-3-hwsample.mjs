// 1-3 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有兩題共用同一個題目鍵（多項式、除法、求 A）。
// 由 scripts/quiz-src/g8-1-3-leakcheck.py 呼叫：node scripts/lessons-src/g8-1-3-hwsample.mjs <張數> <題幹方程式表.json>
// 方程式表由 leakcheck 用 SymPy 產生（「課程:題位#變式」→ 正規化後的方程式字串）。需要先跑 npm run lessons（讀 content/homework.generated.json）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const keys = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g813-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g8-1-3a', 'g8-1-3b', 'g8-1-3c', 'g8-1-3d', 'g8-1-3e', 'g8-1-3f'];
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
    // 題庫沒建置（homework.generated.json 舊了）或鍵名改了，就不能宣稱 0 組：空卷、題數不足、缺比對資料都直接報錯
    if (items.length !== 10) {
      console.log(`✗ ${scope.join('+')} 抽到 ${items.length} 題（應為 10 題），先跑 npm run lessons`);
      process.exit(1);
    }
    const missing = ks.filter((k) => !(k in keys));
    if (missing.length) {
      console.log(`✗ 抽到的題目沒有比對資料：${missing.join('、')}`);
      process.exit(1);
    }
    for (let a = 0; a < ks.length; a++)
      for (let b = a + 1; b < ks.length; b++) {
        const A = keys[ks[a]],
          B = keys[ks[b]];
        // 互給：題目鍵相同，或一題的答案（含一次式）出現在另一題的題目裡（答案和答案剛好相同不算）
        const common = [...A.q.filter((e) => B.q.includes(e)), ...A.s.filter((e) => B.t.includes(e)), ...B.s.filter((e) => A.t.includes(e))];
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
