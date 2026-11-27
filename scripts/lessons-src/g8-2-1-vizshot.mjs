// 2-1 可操作視覺化逐頁截圖（只讀課程 JSON，輸出 PNG 到指定資料夾）：用 esbuild 打包 src/interactive.ts＋src/styles.css，
// Playwright（msedge）逐頁畫出「最後一步」與操作題的「正解狀態」，人工逐張看（字有沒有重疊、被切掉、顏色對應）。
// 用法：node scripts/lessons-src/g8-2-1-vizshot.mjs <輸出資料夾>
import { build } from 'esbuild';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const out = resolve(process.argv[2] || join(tmpdir(), 'g821-viz'));
await mkdir(out, { recursive: true });
const dir = await mkdtemp(join(tmpdir(), 'g821-vizshot-'));
await writeFile(join(dir, 'entry.ts'), `import { mountInteractive } from ${JSON.stringify(join(root, 'src/interactive.ts').replace(/\\/g, '/'))};\n(window as any).mount = mountInteractive;\n`);
await build({ entryPoints: [join(dir, 'entry.ts')], outfile: join(dir, 'viz.js'), bundle: true, format: 'iife', platform: 'browser', logLevel: 'silent', loader: { '.css': 'text' } });
const js = await readFile(join(dir, 'viz.js'), 'utf8');
const css = (await readFile(join(root, 'src/styles.css'), 'utf8')) + (await readFile(join(root, 'node_modules/katex/dist/katex.min.css'), 'utf8').catch(() => ''));
// 操作題的正解狀態（和 activity.check 一致）
const TARGET = { 'a-explore': { s: 1.41 }, 'b-square': { a: 23 }, 'c-group': { u: 2, v: 1 }, 'd-explore': { t: 2.2 }, 'e-explore': { b: -6 }, 'f-explore': { x: 16 }, 'a-def': { a: 9 }, 'a-compare': { a: 15, b: 3 }, 'e-rule': { a: 0 } };
const browser = await chromium.launch({ channel: 'msedge' });
const page = await browser.newPage({ viewport: { width: 1000, height: 760 } });
let shots = 0;
for (const lid of ['g8-2-1a', 'g8-2-1b', 'g8-2-1c', 'g8-2-1d', 'g8-2-1e', 'g8-2-1f']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  for (const s of les.slides) {
    if (!s.interactive) continue;
    const states = [{}];
    if (s.interactive.steps) states[0] = { step: s.interactive.steps.length - 1 };
    if (TARGET[s.id]) states.push(TARGET[s.id]);
    for (const [k, st] of states.entries()) {
      await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${css} body{background:#fff;padding:12px;width:960px}</style></head><body><div id="host"></div><script>${js}</script></body></html>`);
      await page.evaluate(([spec, saved]) => window.mount(document.getElementById('host'), spec, saved, () => {}), [s.interactive, st]);
      await page.waitForTimeout(150);
      await page.locator('#host').screenshot({ path: join(out, `${lid}-${s.id}-${k}.png`) });
      shots++;
    }
  }
}
await browser.close();
await rm(dir, { recursive: true, force: true });
console.log(`✓ ${shots} 張截圖 → ${out}`);
