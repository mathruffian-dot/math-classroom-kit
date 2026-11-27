// 2-1 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有兩題共用同一個關鍵（根號內的數、平方的底數、「r 是 一次式 的平方根」）。
// 由 scripts/quiz-src/g8-2-1-dupcheck.py 呼叫：node scripts/lessons-src/g8-2-1-hwsample.mjs <張數> <題幹方程式表.json>
// 關鍵表由 dupcheck 用 SymPy 產生（「課程:題位#變式」→ 關鍵字串的陣列）。需要先跑 npm run lessons（讀 content/homework.generated.json）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const keys = JSON.parse(await readFile(process.argv[3], 'utf8'));
const dir = await mkdtemp(join(tmpdir(), 'g821-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['g8-2-1a', 'g8-2-1b', 'g8-2-1c', 'g8-2-1d', 'g8-2-1e', 'g8-2-1f'];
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
        // 共同關鍵；十進位縮放（rs／rsF）要至少一方寫出等式（rsF）才算（g8-2-1-tex.py 的 linked()）
        const kb = keys[ks[b]] || [];
        const ka = keys[ks[a]] || [];
        const scale = (e) => e.replace(/^rsF?:/, '');
        const common = ka.filter((e) =>
          /^rsF?:/.test(e)
            ? kb.some((f) => /^rsF?:/.test(f) && scale(f) === scale(e) && (e.startsWith('rsF:') || f.startsWith('rsF:')))
            : kb.includes(e));
        const tag = `${ks[a]} + ${ks[b]}`;
        if (common.length && !seen.has(tag)) {
          seen.add(tag);
          bad++;
          console.log(`✗ 同卷互給答案：${tag}（共同關鍵 ${common[0]}）`);
        }
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
