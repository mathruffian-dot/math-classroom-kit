// 產生練功坊測試題庫的題目圖（自編的假題目，可以進 git）。重新產生：node tests/fixtures/practice-bank/make-images.mjs
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const dir = path.dirname(fileURLToPath(import.meta.url));
const qs = JSON.parse(readFileSync(path.join(dir, 'data/questions_T1.json'), 'utf8')).concat(JSON.parse(readFileSync(path.join(dir, 'data/questions_900.json'), 'utf8')));
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || undefined });
const page = await browser.newPage({ viewport: { width: 640, height: 220 } });
for (const q of qs) {
  const body = q.type === 'choice' ? `<p>${q.num}. ${q._stem}</p><p>(A) ${q._opts[0]}　(B) ${q._opts[1]}　(C) ${q._opts[2]}　(D) ${q._opts[3]}</p>` : `<p>非選 ${q.num}. ${q._stem}</p>`;
  await page.setContent(`<body style="margin:0;font:24px 'Microsoft JhengHei',sans-serif;padding:24px;background:#fff">${body}<small style="color:#999">測試題 ${q.id}</small></body>`);
  await page.screenshot({ path: path.join(dir, q.img), clip: { x: 0, y: 0, width: 640, height: 220 } });
}
await browser.close();
