// 1-2 可操作視覺化的預覽圖：用平台的 src/interactive.ts（mountInteractive）實際畫出每一頁的視覺化，
// 依序截「第 0 步（學生端公布前看到的樣子）」與「最後一步（全部點亮）」，檢查文字有沒有重疊、超出。
// 用法：node scripts/lessons-src/g8-1-2-vizpreview.mjs <輸出資料夾> [寬度 px，預設 640]
// 需要 Playwright 與 Edge（PW_CHANNEL，預設 msedge）。只讀課程 JSON，不寫入專案。
import { build } from 'esbuild';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const out = resolve(process.argv[2] || 'g812-viz');
const width = Number(process.argv[3] || 640);
await mkdir(out, { recursive: true });
const js = await build({
  stdin: { contents: `import { mountInteractive } from './src/interactive.ts'; window.mountInteractive = mountInteractive;`, resolveDir: root, loader: 'ts' },
  bundle: true,
  write: false,
  format: 'iife',
  platform: 'browser',
  loader: { '.css': 'empty' },
  logLevel: 'silent',
});
const css = (await readFile(join(root, 'src/styles.css'), 'utf8')) + (await readFile(join(root, 'node_modules/katex/dist/katex.min.css'), 'utf8')).replace(/url\(fonts\//g, `url(${pathToFileURL(join(root, 'node_modules/katex/dist/fonts')).href}/`);
const html = `<!doctype html><meta charset="utf-8"><style>${css} body{background:#fff;margin:0;padding:12px} #host{width:${width}px}</style><div id="host"></div><script>${js.outputFiles[0].text}</script>`;
const page0 = join(out, 'viz.html');
await writeFile(page0, html);
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'msedge' });
const page = await browser.newPage({ viewport: { width: width + 40, height: 900 } });
await page.goto(pathToFileURL(page0).href);
let n = 0;
for (const id of ['g8-1-2a', 'g8-1-2b', 'g8-1-2c', 'g8-1-2d']) {
  const lesson = JSON.parse(await readFile(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  for (const s of lesson.slides) {
    if (!s.interactive) continue;
    const last = (s.interactive.steps?.length || 1) - 1;
    const want = s.interactive.steps?.length ? [0, last] : [null];
    // 操作題另外截一張「操作完成」的樣子（把 check 裡的 a==3 這類值填進滑桿），看滑桿拉滿時圖形有沒有重疊
    const filled = s.activity?.type === 'manipulate' ? Object.fromEntries([...s.activity.check.matchAll(/(\w+)==(-?\d+(?:\.\d+)?)/g)].map((m) => [m[1], Number(m[2])])) : null;
    if (filled && Object.keys(filled).length) {
      await page.evaluate(([spec, vars]) => window.mountInteractive(document.getElementById('host'), spec, vars, () => {}), [s.interactive, filled]);
      await page.waitForTimeout(80);
      await (await page.$('#host')).screenshot({ path: join(out, `${id}-${s.id}-done.png`) });
      n++;
    }
    for (const st of want) {
      await page.evaluate(
        ([spec, step]) => {
          const host = document.getElementById('host');
          window.mountInteractive(host, spec, step === null ? undefined : { step }, () => {});
        },
        [s.interactive, st],
      );
      await page.waitForTimeout(80);
      const el = await page.$('#host');
      await el.screenshot({ path: join(out, `${id}-${s.id}${st === null ? '' : `-s${st}`}.png`) });
      n++;
    }
  }
}
await browser.close();
console.log(`✓ ${n} 張預覽 → ${out}`);
