// 2-1 可操作圖的「整個滑桿範圍」：用平台的 template()（src/interactive.ts）實跑文字代入，
// 列出每一頁、每一種滑桿取值時學生看得到的全部文字（顯示中的文字圖形＋即時讀數＋滑桿數值），印成 JSON。
// 用法：node scripts/lessons-src/g8-2-1-sliderstates.mjs > states.json（g8-2-1-leakcheck.py 會自己呼叫）
// Codex 第 2 次複審 #5：e-rule 的滑桿拉到 22 會顯示 −√22，正好是檢核題的答案；之前的自查只看預設值。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g821-slider-'));
let template, tryEval, fmt;
try {
  const entry = join(dir, 'entry.ts');
  await writeFile(entry, `export { template, fmt } from ${JSON.stringify(join(root, 'src/interactive.ts').replace(/\\/g, '/'))};\nexport { tryEval } from ${JSON.stringify(join(root, 'shared/expr.ts').replace(/\\/g, '/'))};\n`);
  await build({ entryPoints: [entry], outfile: join(dir, 'i.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent', loader: { '.css': 'empty' } });
  ({ template, tryEval, fmt } = await import(pathToFileURL(join(dir, 'i.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}

const MAX = 5000; // 單頁最多列舉的狀態數（2-1 最多 15×15＝225）
const out = [];
for (const c of 'abcdef') {
  const lid = `g8-2-1${c}`;
  const les = JSON.parse(await readFile(join(root, `content/lessons/${lid}.json`), 'utf8'));
  for (const s of les.slides) {
    const it = s.interactive;
    if (!it?.params?.length) continue;
    // 每個參數的全部取值（依 min、max、step）
    const ranges = it.params.map((p) => {
      const step = p.step || 1;
      const n = Math.round((p.max - p.min) / step);
      return Array.from({ length: n + 1 }, (_, i) => +(p.min + i * step).toFixed(6));
    });
    let combos = [{}];
    it.params.forEach((p, i) => {
      combos = combos.flatMap((v) => ranges[i].map((x) => ({ ...v, [p.id]: x })));
    });
    if (combos.length > MAX) {
      console.error(`${lid} ${s.id}：狀態 ${combos.length} 個，超過 ${MAX}`);
      process.exit(2);
    }
    const lastStep = it.steps?.length ? it.steps.length - 1 : undefined;
    for (const vars of combos) {
      if (lastStep !== undefined) vars.step = lastStep;
      const texts = it.shapes
        .filter((sh) => typeof sh.text === 'string' && (sh.show === undefined || !!tryEval(sh.show, vars, 0)))
        .map((sh) => template(sh.text, vars));
      const params = it.params.map((p) => `$${p.id}=${fmt(vars[p.id])}$`);
      const readouts = (it.readouts || []).map((r) => `${r.label} ${fmt(tryEval(r.expr, vars), r.digits)}`);
      out.push({ lid, sid: s.id, vars, text: [...params, ...texts, ...readouts].join('\n') });
    }
  }
}
process.stdout.write(JSON.stringify(out));
