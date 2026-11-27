// 1-3 回家作業：用平台的抽題函式（worker/homework.ts 的 pickItems）實際抽卷，檢查同一張卷有沒有互給答案。
// 用法：node scripts/lessons-src/g9-1-3-hwsample.mjs [張數，預設 2000]（需要先跑 npm run lessons，讀 content/homework.generated.json）
// 互給答案的判定見下方 gives()：同一圖形的正反向互推（含中線長度、面積、角度）與定義題的文字答案。
// 0、1、2、3、90、180、360 這類到處都有的數不算。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const sheets = Number(process.argv[2] || 2000);
const dir = await mkdtemp(join(tmpdir(), 'g913-hw-'));
let pickItems;
try {
  await build({ entryPoints: [join(root, 'worker/homework.ts')], outfile: join(dir, 'hw.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ pickItems } = await import(pathToFileURL(join(dir, 'hw.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const LESSONS = ['a', 'b', 'c', 'd'].map((x) => `g9-1-3${x}`);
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
// 互給答案（和 g9-1-3-dupcheck.py 第 6 節同一套規則，題型家族讀 scripts/quiz-src/g9-1-3-families.json）：
// 同一題型家族（同一種圖形關係，含正向、反向互推）的 A、B 兩題，B 所求的答案明列在 A 的題幹裡，而且
// B 是「單一參數就決定整個圖形」的題位（例如 AD、AG、GD 互推；∠A 與 ∠BIC 互推；小塊與全形面積互推），
// 或 B 的已知數全部出現在 A 的題幹或答案裡（同一個圖形）；文字答案（定義題）出現在 A 的題幹裡也算。
const FAM = JSON.parse(await readFile(join(root, 'scripts/quiz-src/g9-1-3-families.json'), 'utf8'));
for (const [k, v] of Object.entries(info)) {
  const [lid, rest] = k.split(':');
  const sid = rest.split('#')[0];
  const x = lid.slice(-1);
  v.fam = FAM.family[x][sid];
  v.one = FAM.one[x].includes(sid);
  const a = v.answer.replace(/\$|\s/g, '');
  v.text = /\d/.test(a) || a.length < 4 ? '' : a;
}
// 跨題型家族也要抓：B 的答案裡的相似式（△XYZ∼△UVW）、對應角等式、相似性質名稱，若明列在 A 的題幹裡（LaTeX 正規化後比對），就是互給。
const normTex = (t) =>
  t.replace(/\^\{?\\prime\}?/g, '′').replace(/\\overline\{([^}]*)\}/g, '$1').replace(/\\triangle\s*/g, '△').replace(/\\sim/g, '∼').replace(/\\angle\s*/g, '∠').replace(/\^\{?\\prime\}?/g, '′').replace(/[\s${}]/g, '').replace(/＝/g, '=');
const keyTokens = (ans) => {
  const t = normTex(ans);
  return [...t.matchAll(/△[A-Z]{3}∼△[A-Z]{3}|∠[A-Z]=∠[A-Z]|SAS|SSS|(?<![A-Z])AA(?![A-Z′^])/g)].map((m) => m[0]);
};
const RULES = [[/(兩組對應角相等|對應角都相等|兩組角相等).{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])/, 'AA'], [/夾.{0,12}成比例.{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])/, 'SAS'], [/三組對應邊成比例.{0,10}(就|則|必定|一定)[^嗎？]{0,4}相似(?![嗎？])/, 'SSS']];
const EXAMPLE_CONDS = [/四組對應邊都成比例/, /四組對應角都相等/, /兩組對應邊成比例/, /一組對應角相等/];
const IMPLIED = [
  [/長方形[^。]*\d[^。]*長方形[^。]*\d/, /(四組|多邊形)對應角(都)?相等|兩個長方形一定相似/, /不是長方形/],
  [/菱形[^。]*正方形|正方形[^。]*菱形/, /四組對應邊(都)?成比例/, /不是菱形/],
];
const sameTri = (x, y) => x === y || x.split('∼').reverse().join('∼') === y;
const gives = (A, B) => {
  const st = normTex(A.stem);
  for (const k of keyTokens(B.answer ?? '')) {
    if (k.startsWith('△') && [...st.matchAll(/△[A-Z]{3}∼△[A-Z]{3}/g)].some((m) => sameTri(m[0], k))) return true;
    if (!k.startsWith('△') && new RegExp(`(?<![A-Z])${k}(?![A-Z′^])`).test(st)) return true;
  }
  // 題幹直接寫出判別規則（例如「兩組對應角相等就一定相似」），就提供了要寫依據的題目的答案（複審第 4 項）
  for (const [re, tok] of RULES) if (re.test(st) && keyTokens(B.answer ?? '').includes(tok)) return true;
  // 第 2 次複審：B 要「舉例」說明某個條件不夠，A 的題幹就給了一組具體圖形（有數據）滿足同一個條件 ⇒ A 給了 B 的例子
  if (/舉.{0,3}例|例子/.test(B.stem ?? '')) for (const c of EXAMPLE_CONDS) if (c.test(B.stem) && c.test(A.stem) && (A.stem.match(/\d+/g) ?? []).length >= 2 && A.stem !== B.stem) return true;
  // 第 3 次複審：A 的圖形「本身」就滿足條件（兩個長方形 ⇒ 四組對應角相等；菱形和正方形 ⇒ 四組對應邊成比例），
  // B 要舉例或判斷這個條件夠不夠（答案是不一定／不正確），A 就給了現成反例；B 明寫排除這種圖形（不是長方形…）才不算
  for (const [ra, cond, excl] of IMPLIED)
    if (ra.test(A.stem) && A.stem !== B.stem && cond.test(B.stem) && !excl.test(B.stem) && (/舉.{0,3}例|例子/.test(B.stem) || /不一定|不正確|不對/.test(B.answer ?? ''))) return true;
  if (A.fam !== B.fam) return false;
  if (B.text) return A.stem.replace(/\s/g, '').includes(B.text);
  if (!B.ans.size || ![...B.ans].every((x) => A.given.has(x))) return false;
  return B.one || [...B.given].every((x) => A.given.has(x) || A.ans.has(x));
};
if (!gives({ fam: 'x', stem: '說明 $\\triangle ADE\\sim\\triangle ABC$ 的理由', given: new Set(), ans: new Set() }, { fam: 'y', answer: '$\\triangle ADE\\sim\\triangle ABC$，比例式', ans: new Set(), given: new Set(), text: '' }))
  throw new Error('gives() 沒抓到題幹寫出相似式');
if (!gives({ fam: 'x', stem: '是多少時，△ABC∼△DEF（SAS）？', given: new Set(), ans: new Set() }, { fam: 'y', answer: 'SAS 相似性質', ans: new Set(), given: new Set(), text: '' }))
  throw new Error('gives() 沒抓到題幹寫出相似性質名稱');
if (!gives({ fam: 'x', stem: '說明為什麼兩個三角形只要有兩組對應角相等，就一定相似。', given: new Set(), ans: new Set() }, { fam: 'y', answer: '相似（AA），$\triangle ABC\sim\triangle DFE$', ans: new Set(), given: new Set(), text: '' }))
  throw new Error('gives() 沒抓到題幹寫出判別規則（複審第 4 項）');
if (!gives({ fam: 'b-def', stem: '兩邊長 $4$、$6$ 的平行四邊形（有一個角是 $70^\\circ$）和長 $6$、寬 $4$ 的長方形，四組對應邊都成比例。它們一定相似嗎？', given: new Set(), ans: new Set() }, { fam: 'b-def', stem: '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應邊都成比例，它們一定相似嗎？舉例說明。', answer: '不一定相似', ans: new Set(), given: new Set(), text: '' }))
  throw new Error('gives() 沒抓到同卷提供反例（第 2 次複審）');
{
  const q72 = { fam: 'b-rect', stem: '長方形 $ABCD$ 的長、寬是 $9$、$4$，長方形 $EFGH$ 的長、寬是 $12$、$5$。判斷兩個長方形是否相似，並說明理由。', given: new Set(), ans: new Set() };
  const old81 = { fam: 'b-only', stem: '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應角都相等，它們一定相似嗎？舉例說明。', answer: '不一定相似', ans: new Set(), given: new Set(), text: '' };
  const old84 = { fam: 'b-only', stem: '「若兩個多邊形對應角相等，則兩個多邊形就一定相似」這個說法正確嗎？說明理由。', answer: '不正確', ans: new Set(), given: new Set(), text: '' };
  const new81 = { ...old81, stem: '四邊形 $ABCD$ 和四邊形 $EFGH$ 都不是長方形，而且四組對應角都相等。它們一定相似嗎？舉一個例子說明。' };
  const rh = { fam: 'b-only', stem: '菱形 $ABCD$ 和正方形 $EFGH$ 一定相似嗎？說明理由。', given: new Set(), ans: new Set() };
  const old82 = { ...old81, stem: '四邊形 $ABCD$ 和四邊形 $EFGH$ 的四組對應邊都成比例，它們一定相似嗎？舉例說明。' };
  const oldq11 = { ...old84, stem: '「兩個正方形一定相似」「兩個長方形一定相似」這兩句話各對不對？說明理由。', answer: '第一句對；第二句不對' };
  if (!gives(q72, old81) || !gives(q72, old84) || gives(q72, new81) || !gives(rh, old82) || !gives(q72, oldq11)) throw new Error('gives() 沒抓到圖形本身就是反例（第 3 次複審 q7-2／q8-1）');
}
// 回歸案例（Codex 首輪實抽到的兩類）：AD＝33 求 AG 與 AG＝22 求 AD（單一參數正反向）、定義題答案寫在另一題題幹
if (!gives({ fam: 'e-med', given: new Set(['33']), ans: new Set(['22']), stem: '' }, { fam: 'e-med', one: true, given: new Set(['22']), ans: new Set(['33']), text: '' }))
  throw new Error('gives() 沒抓到正反向互推');
if (!gives({ fam: 'a-def', given: new Set(), ans: new Set(), stem: '營火在三邊中垂線的交點' }, { fam: 'a-def', text: '三邊中垂線的交點', ans: new Set(), given: new Set() }))
  throw new Error('gives() 沒抓到定義題文字答案');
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
        if (a === b || !gives(info[a], info[b])) continue;
        const tag = `${a} → ${b}`;
        if (seen.has(tag)) continue;
        seen.add(tag);
        bad++;
        console.log(`✗ 同卷互給答案：${tag}\n   A：${info[a].stem.slice(0, 70)}\n   B：${info[b].stem.slice(0, 70)}（答案在 A 的題幹裡）`);
      }
  }
console.log(`${bad ? '✗' : '✓'} 平台 pickItems 實際抽 ${total} 張卷（每堂各 ${sheets} 張＋整節 ${sheets} 張，半數為帶答錯紀錄的個人化作業），同卷互給答案 ${bad} 組`);
process.exit(bad ? 1 : 0);
