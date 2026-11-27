// 1-1 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有兩題互給答案。
// 由 scripts/quiz-src/g8-1-1-leakcheck.py 呼叫：node scripts/lessons-src/g8-1-1-hwsample.mjs <張數> <比對資料.json>
// 比對資料由 leakcheck 產生（「課程:題位#變式」→ 鍵）：sig:主算式的數字結構、num:題幹裡的數、ans:有辨識度的答案。
// 同卷衝突：兩題的 sig 相同（同一個算式），或一題的 ans 等於另一題題幹裡的 num（一題的答案寫在另一題的題目裡）。
// 需要先跑 npm run lessons（讀 content/homework.generated.json）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const keys = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g811-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g8-1-1a', 'g8-1-1b', 'g8-1-1c', 'g8-1-1d'];
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
const conflict = (a, b) => {
  const A = keys[a],
    B = keys[b];
  const sig = A.find((k) => k.startsWith('sig:') && B.includes(k));
  if (sig) return sig;
  for (const [x, y] of [[A, B], [B, A]])
    for (const k of x.filter((k) => k.startsWith('ans:'))) if (y.includes(`num:${k.slice(4)}`)) return k;
  return null;
};
let bad = 0,
  total = 0;
const seen = new Set();
for (const scope of scopes)
  for (let i = 0; i < sheets; i++) {
    const items = pickItems([], 1 + (i % 30), scope, new Set());
    total++;
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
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
        const c = conflict(ks[a], ks[b]);
        const tag = `${ks[a]} + ${ks[b]}`;
        if (c && !seen.has(tag)) {
          seen.add(tag);
          bad++;
          console.log(`✗ 同卷互給答案：${tag}（${c}）`);
        }
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
