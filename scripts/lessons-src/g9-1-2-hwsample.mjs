// 1-2 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有互給答案。
// 用法：node scripts/lessons-src/g9-1-2-hwsample.mjs [張數，預設 2000]（需要先跑 npm run lessons，讀 content/homework.generated.json）
// 互給答案的判定交給 scripts/quiz-src/g9-1-2-dupcheck.py --pairs（同一圖形的正反向互推、概念題的文字答案）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const dir = await mkdtemp(join(tmpdir(), 'g912-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['a', 'b', 'c', 'd'].map((x) => `g9-1-2${x}`);
const TRIVIAL = new Set(['0', '1', '2', '3']);
const plain = (t) =>
  t
    .replace(/\\[dt]?frac\{(\d+)\}\{(\d+)\}/g, (_, a, b) => String(+(a / b).toFixed(6)))
    .replace(/\^\{?2\}?|\^\\circ|²/g, ' ')
    .replace(/(\d+)\\sqrt\{(\d+)\}/g, (_, k, m) => String(+(k * Math.sqrt(m)).toFixed(6)))
    .replace(/\\sqrt\{(\d+)\}/g, (_, m) => String(+Math.sqrt(m).toFixed(6)))
    .replace(/\\[a-zA-Z]+|[{}$]/g, ' ');
const nums = (t) => new Set((plain(t).match(/\d+(?:\.\d+)?/g) || []).map((x) => String(+x)).filter((x) => !TRIVIAL.has(x)));
const info = {};
for (const id of LESSONS) {
  const hw = JSON.parse(await readFile(join(root, 'content/homework', `${id}.json`), 'utf8'));
  for (const s of hw.slots)
    s.variants.forEach((v, i) => {
      // 題幹已知數（去掉課本頁碼與題號）
      const stem = v.stem.replace(/（課本[^）]*）|p\.\d+|第 \d 題/g, '');
      info[`${id}:${s.id}#${i}`] = { given: nums(stem), ans: nums(v.answer), stem: v.stem, answer: v.answer };
    });
}
const scopes = [...LESSONS.map((l) => [l]), LESSONS];
let bad = 0,
  total = 0;
const seen = new Set();
for (const scope of scopes)
  for (let i = 0; i < sheets; i++) {
    // 偶數張：沒有作答紀錄；奇數張：個人化作業（隨機 1～4 個題型答錯，同一題型最多抽到 3 個變式）
    const seat = 1 + (i % 30);
    const slotKeys = [...new Set(Object.keys(info).map((k) => k.split('#')[0]))].filter((k) => scope.includes(k.split(':')[0]));
    const records = i % 2 ? Array.from({ length: 1 + (i % 4) }, (_, j) => {
      const slot = slotKeys[(i * 7 + j * 13) % slotKeys.length];
      return { at: j, seat, lessonId: slot.split(':')[0], source: 'quiz', item: slot, slot, correct: false };
    }) : [];
    const items = pickItems(records, seat, scope, new Set());
    total++;
    if (items.length !== 10) {
      console.log(`✗ ${scope.join('+')} 抽到 ${items.length} 題（應為 10 題），先跑 npm run lessons`);
      process.exit(1);
    }
    const ks = items.map((it) => `${it.lessonId}:${it.slot}#${it.variant}`);
    const missing = ks.filter((k) => !(k in info));
    if (missing.length) {
      console.log(`✗ 抽到的題目沒有比對資料：${missing.join('、')}`);
      process.exit(1);
    }
    for (const x of ks) for (const y of ks) if (x !== y) seen.add(`${x}|${y}`);
  }
// 抽到的同卷題對交給 g9-1-2-dupcheck.py --pairs（和 dupcheck 第 5 節同一套互給答案規則）判斷
const tmp = join(tmpdir(), `g912-pairs-${process.pid}.json`);
await writeFile(tmp, JSON.stringify([...seen].map((x) => x.split('|'))));
let out = '';
try {
  out = execFileSync('python', ['-B', '-X', 'utf8', join(root, 'scripts/quiz-src/g9-1-2-dupcheck.py'), '--pairs', tmp], { encoding: 'utf8' });
} catch (e) {
  out = (e.stdout || '') + (e.stderr || '');
  bad = 1;
}
await rm(tmp, { force: true });
console.log(out.trim().split('\n').filter((l) => /實抽/.test(l)).join('\n'));
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張，半數為帶答錯紀錄的個人化作業），出現 ${seen.size} 組同卷題對`);
process.exit(bad ? 1 : 0);
