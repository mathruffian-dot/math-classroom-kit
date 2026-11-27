// 3-2 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有互給答案。
// 用法：node scripts/lessons-src/g9-3-2-hwsample.mjs [張數，預設 2000]（需要先跑 npm run lessons，讀 content/homework.generated.json）
// 互給答案的判定見下方 gives()：同一圖形的正反向互推（含中線長度、面積、角度）與定義題的文字答案。
// 0、1、2、3、90、180、360 這類到處都有的數不算。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const dir = await mkdtemp(join(tmpdir(), 'g932-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['a', 'b', 'c', 'd', 'e', 'f'].map((x) => `g9-3-2${x}`);
const TRIVIAL = new Set(['0', '1', '2', '3', '90', '180', '360']);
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
// 互給答案（和 g9-3-2-dupcheck.py 第 6 節同一套規則，題型家族讀 scripts/quiz-src/g9-3-2-families.json）：
// 同一題型家族（同一種圖形關係，含正向、反向互推）的 A、B 兩題，B 所求的答案明列在 A 的題幹裡，而且
// B 是「單一參數就決定整個圖形」的題位（例如 AD、AG、GD 互推；∠A 與 ∠BIC 互推；小塊與全形面積互推），
// 或 B 的已知數全部出現在 A 的題幹或答案裡（同一個圖形）；文字答案（定義題）出現在 A 的題幹裡也算。
const FAM = JSON.parse(await readFile(join(root, 'scripts/quiz-src/g9-3-2-families.json'), 'utf8'));
for (const [k, v] of Object.entries(info)) {
  const [lid, rest] = k.split(':');
  const sid = rest.split('#')[0];
  const x = lid.slice(-1);
  v.fam = new Set(FAM.family[x][sid]);
  v.one = FAM.one[x].includes(sid);
  const a = v.answer.replace(/\$|\s/g, '');
  v.text = /\d/.test(a) || a.length < 4 ? '' : a;
}
const gives = (A, B) => {
  if (![...A.fam].some((f) => B.fam.has(f))) return false;
  if (B.text) return A.stem.replace(/\s/g, '').includes(B.text);
  if (!B.ans.size || ![...B.ans].every((x) => A.given.has(x))) return false;
  return B.one || [...B.given].every((x) => A.given.has(x) || A.ans.has(x));
};
// 回歸案例（Codex 首輪實抽到的兩類）：AD＝33 求 AG 與 AG＝22 求 AD（單一參數正反向）、定義題答案寫在另一題題幹
if (!gives({ fam: new Set(['e-med']), given: new Set(['33']), ans: new Set(['22']), stem: '' }, { fam: new Set(['e-med']), one: true, given: new Set(['22']), ans: new Set(['33']), text: '' }))
  throw new Error('gives() 沒抓到正反向互推');
if (!gives({ fam: new Set(['a-def']), given: new Set(), ans: new Set(), stem: '營火在三邊中垂線的交點' }, { fam: new Set(['a-def']), text: '三邊中垂線的交點', ans: new Set(), given: new Set() }))
  throw new Error('gives() 沒抓到定義題文字答案');
// dupcheck 窮舉找出的互斥題組（含跨家族正反向、重複計算、同一概念；由座標重解的「條件決定的量」判斷）
const CONFLICT = new Set(JSON.parse(await readFile(join(root, 'scripts/quiz-src/g9-3-2-conflicts.json'), 'utf8')).filter((c) => c.kind === '作業').map((c) => `${c.a}|${c.b}`));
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
    for (const a of ks)
      for (const b of ks) {
        if (a === b || !(gives(info[a], info[b]) || CONFLICT.has(`${a}|${b}`))) continue;
        const tag = `${a} → ${b}`;
        if (seen.has(tag)) continue;
        seen.add(tag);
        bad++;
        console.log(`✗ 同卷互給答案：${tag}\n   A：${info[a].stem.slice(0, 70)}\n   B：${info[b].stem.slice(0, 70)}（答案在 A 的題幹裡）`);
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張，半數為帶答錯紀錄的個人化作業），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
