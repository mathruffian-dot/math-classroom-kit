// 2-1 KaTeX 自查：課程、暖身、課後檢核、魔王戰、回家作業裡每一段 $…$ 都用 KaTeX（throwOnError）排一次，抓出排不出來的 LaTeX。
// 用法：node scripts/lessons-src/g8-2-1-texcheck.mjs
import katex from 'katex';
import { readFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const files = [];
for (const c of 'abcdef') files.push(`content/lessons/g8-2-1${c}.json`, `content/warmups/g8-2-1${c}.json`, `content/quizzes/g8-2-1${c}.json`, `content/homework/g8-2-1${c}.json`);
files.push('content/raids/g8-2-1f.json');
let n = 0;
const bad = [];
const walk = (v, where) => {
  if (typeof v === 'string') {
    for (const m of v.matchAll(/\$([^$]+)\$/g)) {
      n++;
      try {
        katex.renderToString(m[1], { throwOnError: true });
      } catch (e) {
        bad.push(`${where}：${m[1].slice(0, 60)}（${e.message.split('\n')[0].slice(0, 80)}）`);
      }
    }
  } else if (Array.isArray(v)) v.forEach((x, i) => walk(x, `${where}[${i}]`));
  else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) if (k !== 'figure') walk(x, `${where}.${k}`);
};
for (const f of files) walk(JSON.parse(await readFile(join(root, f), 'utf8')), f);
for (const b of bad) console.log('✗', b);
console.log(`${bad.length ? '✗' : '✓'} KaTeX 自查：${n} 段數學式，${bad.length} 段排不出來`);
process.exit(bad.length ? 1 : 0);
