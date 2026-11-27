// 九上 1-3 數值題與操作題的判分自查：用平台的判分函式（worker/validation.ts 的 judgeNumeric、judge）實測。
// 用法：node scripts/lessons-src/g9-1-3-judgecheck.mjs（讀 content/lessons/g9-1-3a～d.json）
// 1. 每一小題的標準答案、等值寫法（分數 ⇄ 小數）都判對；同一頁別的小題答案（換序）判錯，確認多格作答的答案唯一。
// 2. 每一小題只問一個量（題幹不可同時問兩個、不可要求寫比），作答形式不靠格式區分對錯。
// 3. 操作題：列出所有符合任務的操作（窮舉滑桿與格點）都判對、不符合的都判錯，而且至少有一組符合（任務做得到）。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g913-judge-'));
let V, E;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  V = await import(pathToFileURL(join(dir, 'v.mjs')).href);
  await build({ entryPoints: [join(root, 'shared/expr.ts')], outfile: join(dir, 'e.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  E = await import(pathToFileURL(join(dir, 'e.mjs')).href);
} finally {
  await rm(dir, { recursive: true, force: true });
}
const bad = [];
let n = 0;
const dec = (a) => {
  const m = String(a).match(/^(-?\d+)\/(\d+)$/);
  if (!m) return null;
  let q = +m[2];
  for (const f of [2, 5]) while (q % f === 0) q /= f;
  return q === 1 ? String(+(m[1] / m[2]).toFixed(6)) : null; // 只測有限小數（循環小數不算等值寫法）
};
for (const x of 'abcd') {
  const lesson = JSON.parse(await readFile(join(root, 'content/lessons', `g9-1-3${x}.json`), 'utf8'));
  for (const s of lesson.slides) {
    const a = s.activity;
    if (!a) continue;
    if (a.type === 'numeric' && a.items) {
      const answers = a.items.map((it) => it.answer);
      a.items.forEach((it, i) => {
        if (/？.*？|的比$|寫成比|分別是多少/.test(it.prompt)) bad.push(`${s.id}#${i + 1}：一格問了兩個量或要寫比「${it.prompt}」`);
        const fill = (v) => answers.map((ans, j) => (j === i ? v : ans));
        const tries = [it.answer, dec(it.answer)].filter(Boolean);
        for (const v of tries) {
          n++;
          const r = V.judgeNumeric(a, fill(v));
          if (!r?.itemsCorrect?.[i]) bad.push(`${s.id}#${i + 1}：「${v}」應判對`);
        }
        for (const [j, other] of answers.entries()) {
          if (j === i || other === it.answer || (dec(other) ?? other) === (dec(it.answer) ?? it.answer)) continue;
          n++;
          if (V.judgeNumeric(a, fill(other))?.itemsCorrect?.[i]) bad.push(`${s.id}#${i + 1}：換成第 ${j + 1} 小題的答案「${other}」卻判對（答案不唯一）`);
        }
      });
    }
    if (a.type === 'manipulate') {
      const P = Object.fromEntries((s.interactive.params ?? []).map((p) => [p.id, p]));
      const pts = s.interactive.points ?? [];
      const ranges = [];
      for (const p of Object.values(P)) {
        const vals = [];
        for (let v = p.min; v <= p.max + 1e-9; v += p.step) vals.push(+v.toFixed(4));
        ranges.push([p.id, vals]);
      }
      for (const p of pts) {
        for (const ax of ['x', 'y']) {
          const lo = p[`min${ax.toUpperCase()}`], hi = p[`max${ax.toUpperCase()}`];
          const vals = [];
          for (let v = lo; v <= hi + 1e-9; v += p.snap) vals.push(+v.toFixed(4));
          ranges.push([`${p.id}${ax}`, vals]);
        }
      }
      let good = 0, total = 0;
      // 學生看到的讀數（照 src/interactive.ts 的 fmt：toFixed(digits) 再去掉多餘的 0）
      const shown = (v) => (s.interactive.readouts ?? []).map((r) => String(Number(E.tryEval(r.expr, v).toFixed(r.digits ?? 4))));
      const texts = (v) => s.interactive.shapes.filter((x) => x.type === 'text' && (!x.show || E.tryEval(x.show, v)));
      const expect = {
        'a-explore': (v) => v.r !== 1 && [[9, 6.5], [7, 4], [11, 4]].some(([px, py]) => v.Ox === px && v.Oy === py),
        'c-explore': (v) => v.q === 60 && v.t === 50 && v.s !== 4,
        'd-explore': (v) => v.p === 60 && Math.abs(v.u / 3 - v.w / 2) < 1e-9 && v.u !== 3,
        'b-explore': (v) => v.t === 0 && v.k !== 1,
      }[s.id];
      const rec = (k, v) => {
        if (k === ranges.length) {
          total++;
          const ok = V.judge(a, { vars: v });
          const want = expect(v);
          if (ok !== want) bad.push(`${s.id}：${JSON.stringify(v)} 判 ${ok}，應為 ${want}`);
          if (ok) good++;
          // 完成任務時，比值讀數要全部一樣（不可出現 0.63、0.62 這種顯示上的矛盾）
          const ro = shown(v);
          if (ok && new Set(ro).size !== 1) bad.push(`${s.id}：${JSON.stringify(v)} 完成任務，但讀數顯示 ${ro.join('、')}`);
          if (ro.some((x) => x === 'NaN' || x === 'Infinity')) bad.push(`${s.id}：${JSON.stringify(v)} 讀數出現 ${ro.join('、')}`);
          for (const t of texts(v)) if (/NaN|Infinity/.test(String(t.text).replace(/\{([^}]*)\}/g, (_, e) => String(E.tryEval(e, v))))) bad.push(`${s.id}：${JSON.stringify(v)} 圖上文字出現 NaN`);
          return;
        }
        for (const val of ranges[k][1]) rec(k + 1, { ...v, [ranges[k][0]]: val });
      };
      rec(0, {});
      n += total;
      if (!good) bad.push(`${s.id}：沒有任何操作能完成任務`);
      console.log(`${s.id}：窮舉 ${total} 種操作，${good} 種完成任務，判分和題意一致`);
    }
  }
}
console.log(bad.length ? bad.join('\n') : `✓ ${n} 次平台判分測試全部和題意一致：多格數值題答案唯一、等值寫法判對；操作題窮舉一致`);
process.exit(bad.length ? 1 : 0);
