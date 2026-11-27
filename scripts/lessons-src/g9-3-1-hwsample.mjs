// 3-1 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有「互給答案」。
// 比對的是事實，不是題幹字串：每個變式在 scripts/homework-src/g9-3-1.py 的 FACTS 標了
//   cfg（圖形／情境）、ask（這題要學生寫出的值、全等／相似式、性質、結論、第一步假設）、give（題幹或附圖明列的值、結論、性質），
// 產生器把它寫成 scripts/lessons-src/g9-3-1-hwtags.json。同卷兩題 A、B，只要 A.ask ∩ B.give（或反過來）不是空集合，就算互給答案。
// 另外報告「同卷兩個不同題位問同一件事」（A.ask ∩ B.ask），也要是 0。
// 用法：node scripts/lessons-src/g9-3-1-hwsample.mjs [每個範圍的張數，預設 2000]
// 需要先跑 python -B -X utf8 scripts/homework-src/g9-3-1.py 與 npm run lessons（homework.ts 讀 content/homework.generated.json）。
// 由 scripts/quiz-src/g9-3-1-leakcheck.py 呼叫。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const tags = JSON.parse(await readFile(join(root, 'scripts/lessons-src/g9-3-1-hwtags.json'), 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g931-hw-'));
let pickItems, bankQuestions;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems, bankQuestions } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g9-3-1a', 'g9-3-1b', 'g9-3-1c', 'g9-3-1d', 'g9-3-1e'];
// 範圍：每一堂單獨派題，以及整節派題（魔王戰那一課的「整節作業」）
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
const inter = (x, y) => x.filter((t) => y.includes(t));
let leak = 0,
  dup = 0,
  total = 0,
  pairs = 0,
  missing = 0;
const seen = new Set();
const covered = new Set();
for (const scope of scopes)
  for (let i = 0; i < sheets; i++) {
    const items = pickItems([], 1 + (i % 30), scope, new Set());
    total++;
    // 用平台組卷函式取回題目，確認標記和實際題目對得上（題庫改了題號順序時會抓到）
    const qs = bankQuestions(items);
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
    ks.forEach((k, j) => {
      covered.add(k);
      if (!tags[k] || !qs[j].stem || qs[j].stem.startsWith('（這一題已不在題庫裡）')) missing++;
    });
    for (let a = 0; a < ks.length; a++)
      for (let b = a + 1; b < ks.length; b++) {
        pairs++;
        const A = tags[ks[a]],
          B = tags[ks[b]];
        if (!A || !B) continue;
        const g = [...inter(A.ask, B.give), ...inter(B.ask, A.give)];
        const tag = `${ks[a]} + ${ks[b]}`;
        if (g.length && !seen.has('L' + tag)) {
          seen.add('L' + tag);
          leak++;
          console.log(`✗ 同卷互給答案：${tag}（${g.join('、')}）`);
        }
        const sameSlot = ks[a].split('#')[0] === ks[b].split('#')[0];
        // 「pair:」（第一步假設的形式）與「step:」（證明的中間步驟）只用來比對 give，不算「問同一件事」
        const d = inter(A.ask, B.ask).filter((t) => !/^(pair|step):/.test(t));
        if (!sameSlot && d.length && !seen.has('D' + tag)) {
          seen.add('D' + tag);
          dup++;
          console.log(`✗ 同卷兩個題位問同一件事：${tag}（${d.join('、')}）`);
        }
      }
  }
const all = Object.keys(tags).length;
console.log(`${leak || dup || missing ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張，比對 ${pairs} 組同卷題目；抽到 ${covered.size}/${all} 個變式），同卷互給答案 ${leak} 組、不同題位問同一件事 ${dup} 組、標記缺漏 ${missing} 題`);
process.exit(leak || dup || missing ? 1 : 0);
