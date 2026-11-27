// 1-1 numeric 作答的判分自查：把正解與「同一個數的其他寫法」丟進平台的 judge（worker/validation.ts），確認判分符合題意。
// 用法：node scripts/lessons-src/g8-1-1.mjs && node scripts/lessons-src/g8-1-1-judgecheck.mjs
// - 每一題的正解判對。
// - 小數與分數互換（2490.01＝249001/100、9999.75＝39999/4）都判對：平台按數值判分，題目寫的形式只是指引。
// - 題目有分數的格：題目要寫明分數的寫法（a/b 或小數）；平台不接受「9999 3/4」這種帶分數寫法（空白被拿掉變 99993/4）。
// - 兩格一組、答案可互換的題（d-think 的 a、b）：題目要寫明條件（令 a＋b＝…、a−b＝…），換序（3、100）、負數都判錯。
// - 第 1 次審核新增：把題目裡寫出的每一個算式（$…$ 以＝分開的每一邊，轉成鍵盤寫法）照抄當作答，必須判錯
//   （平台的 numeric 會把算式當成值：舊題「403^2」照抄就判對）。附舊題的回歸案例。
// - 平台的相對容差 1e−9（9999.750001 會判對）是平台行為，不在教材範圍；現在的答案都不是大數的小數。
import { build } from 'esbuild';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dir = await mkdtemp(join(tmpdir(), 'g811-judge-'));
let judge;
try {
  await build({ entryPoints: [join(root, 'worker/validation.ts')], outfile: join(dir, 'v.mjs'), bundle: true, platform: 'node', format: 'esm', logLevel: 'silent' });
  ({ judge } = await import(pathToFileURL(join(dir, 'v.mjs')).href));
} finally {
  await rm(dir, { recursive: true, force: true });
}
const bad = [];
let tries = 0;
const gcd = (a, b) => (b ? gcd(b, a % b) : a);
/** 同一個數的其他寫法：整數照寫；有限小數 ↔ 分數。 */
function alts(ans) {
  const out = [ans];
  if (ans.includes('/')) {
    const [p, q] = ans.split('/').map(Number);
    let d = q;
    for (const f of [2, 5]) while (d % f === 0) d /= f;
    if (d === 1) out.push(String(p / q));
  } else if (ans.includes('.')) {
    const k = 10 ** ans.split('.')[1].length;
    const p = Math.round(Number(ans) * k),
      g = gcd(Math.abs(p), k);
    out.push(`${p / g}/${k / g}`);
  }
  return out;
}
/**
 * 題目裡寫出來的算式（$…$ 的每一段、以＝分開的每一邊）轉成作答鍵盤打得出來的寫法：
 * \times→*、\div→/、帶分數 100\frac{1}{2}→(100+1/2)、\frac{a}{b}→(a/b)、\left( \right) 去掉、[ ]→( )。含 □、字母的段落不算（不是一個數）。
 */
function copies(text) {
  const out = [];
  for (const m of String(text).matchAll(/\$([^$]+)\$/g))
    for (const part of m[1].split('=')) {
      let t = part
        .replace(/\\left|\\right/g, '')
        .replace(/(\d+)\\d?frac\{(\d+)\}\{(\d+)\}/g, '($1+$2/$3)')
        .replace(/\\d?frac\{(\d+)\}\{(\d+)\}/g, '($1/$2)')
        .replace(/\\times/g, '*')
        .replace(/\\div/g, '/')
        .replace(/\[/g, '(')
        .replace(/\]/g, ')')
        .replace(/\s+/g, '');
      if (!t || /\\|[a-zA-Z□?]/.test(t)) {
        // 第 1 次複審：「=10000+500+400+?」這種一整段不能算，但裡面的每一項（例如上一行的 4×5）仍可以照抄
        for (const term of topTerms(part)) out.push(term);
        continue;
      }
      out.push(t, ...topTerms(part));
    }
  // 第 1 次複審：$…$ 外面的純文字數（作答格式示例「例如 1/4 或 0.25」）也可以直接照打
  for (const m of String(text).replace(/\$[^$]*\$/g, ' ').matchAll(/(?<![\d.])\d+(?:\.\d+)?(?:\/\d+)?(?![\d.])/g)) out.push(m[0]);
  return [...new Set(out)];
}
/** 一段算式在最外層以 ＋、− 分開的每一項（括號裡的不分），轉成鍵盤寫法；含 □、?、字母的項不要。 */
function topTerms(part) {
  const t = part
    .replace(/\\left|\\right/g, '')
    .replace(/(\d+)\\d?frac\{(\d+)\}\{(\d+)\}/g, '($1+$2/$3)')
    .replace(/\\d?frac\{(\d+)\}\{(\d+)\}/g, '($1/$2)')
    .replace(/\\times/g, '*')
    .replace(/\\div/g, '/')
    .replace(/\s+/g, '');
  const terms = [];
  let depth = 0,
    cur = '';
  for (const ch of t) {
    if (ch === '(') depth++;
    if (ch === ')') depth--;
    if ((ch === '+' || ch === '-') && depth === 0 && cur) {
      terms.push(cur);
      cur = '';
      continue;
    }
    cur += ch;
  }
  if (cur) terms.push(cur);
  return terms.filter((x) => x && !/\\|[a-zA-Z□?]/.test(x));
}
/** 學生公布前看得到的同頁文字：題目、小題、內文、視覺化第 0 步（有逐步揭示又有 IRS 時，其他步驟公布前看不到）。 */
function pageTexts(s) {
  const a = s.activity || {};
  const it = s.interactive || {};
  const locked = it.steps?.length && a;
  const shapes = (it.shapes || []).filter((sh) => sh.type === 'text' && (!locked || (sh.step ?? 0) === 0));
  return [s.title || '', s.body || '', ...shapes.map((sh) => sh.text)].join(' ');
}
let copyTries = 0;
for (const lid of ['g8-1-1a', 'g8-1-1b', 'g8-1-1c', 'g8-1-1d']) {
  const les = JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8'));
  for (const s of les.slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    // 第 1 次審核：把題目原式照抄當作答，必須判錯（平台的 numeric 會把算式當成值）
    {
      const base = a.items ? a.items.map((it) => it.answer) : a.answer;
      const n = a.items ? a.items.length : 1;
      for (let i = 0; i < n; i++) {
        const own = (a.items ? `${a.prompt} ${a.items[i].prompt}` : a.prompt) + ' ' + pageTexts(s);
        // 第 1 次複審：「可以寫成 (□)²」的格，負數也讓等式成立，題目要寫明 □ 填正數
        const ip = a.items ? a.items[i].prompt : a.prompt;
        if (/\(\\square\)\^2/.test(ip) && !/正數/.test(ip)) bad.push(`${s.id} 第 ${i + 1} 格：(□)² 沒有寫明 □ 填正數（負數也成立）`);
        for (const c of copies(own)) {
          const val = a.items ? [...base] : c;
          if (a.items) val[i] = c;
          copyTries++;
          let ok;
          try {
            ok = judge(a, val);
          } catch {
            ok = false;
          }
          if (ok) bad.push(`${s.id} 第 ${i + 1} 格：照抄題目的「${c}」就判對`);
        }
      }
    }
    const base = a.items ? a.items.map((it) => it.answer) : a.answer;
    tries++;
    if (judge(a, base) !== true) bad.push(`${s.id}：正解本身判錯`);
    const n = a.items ? a.items.length : 1;
    for (let i = 0; i < n; i++) {
      const ans = a.items ? a.items[i].answer : a.answer;
      for (const v of alts(ans)) {
        const val = a.items ? [...base] : v;
        if (a.items) val[i] = v;
        tries++;
        if (judge(a, val) !== true) bad.push(`${s.id} 第 ${i + 1} 格：${v}（＝${ans}）應該判對`);
      }
      const ansText = a.items ? a.items[i].prompt : a.prompt;
      if (/frac/.test(ansText) && !/小數或假分數|a\/b 或小數/.test(a.prompt)) bad.push(`${s.id}：帶分數題沒有寫分數的寫法（a/b 或小數）`);
    }
  }
  if (lid === 'g8-1-1d') {
    const s = les.slides.find((x) => x.id === 'd-think');
    const a = s.activity;
    if (!/正數|令 \$a\+b=/.test(a.prompt)) bad.push('d-think：沒有寫 a、b 的條件（正數或令 a＋b、a−b）');
    for (const v of [['3', '100'], ['-100', '-3'], ['100', '-3'], ['-100', '3']]) {
      tries++;
      if (judge(a, v) !== false) bad.push(`d-think：${v.join('、')} 不該判對`);
    }
  }
}
// 操作題不能跳過操作（第 1 次審核：b-explore 沒打開切割線、c-explore 兩刀都沒剪也判對）
{
  const act = async (lid, sid) => JSON.parse(await readFile(join(root, 'content/lessons', `${lid}.json`), 'utf8')).slides.find((x) => x.id === sid).activity;
  const cases = [
    ['g8-1-1b', 'b-explore', { a: 7, b: 3, cut: 1 }, true],
    ['g8-1-1b', 'b-explore', { a: 7, b: 3, cut: 0 }, false],
    ['g8-1-1c', 'c-explore', { a: 6, b: 2, cut1: 1, cut2: 1 }, true],
    ['g8-1-1c', 'c-explore', { a: 6, b: 2, cut1: 0, cut2: 0 }, false],
    ['g8-1-1c', 'c-explore', { a: 6, b: 2, cut1: 1, cut2: 0 }, false],
    ['g8-1-1d', 'd-explore', { a: 6, b: 2, t: 0 }, false],
    ['g8-1-1d', 'd-explore', { a: 6, b: 2, t: 1 }, true],
  ];
  for (const [lid, sid, vars, want] of cases) {
    tries++;
    if (judge(await act(lid, sid), { vars }) !== want) bad.push(`${sid}：${JSON.stringify(vars)} 應該${want ? '判對' : '判錯'}`);
  }
}
// 回歸案例（第 1 次審核的反例）：舊寫法照抄就判對，檢查器要抓得到
{
  const old = { id: 'x', type: 'numeric', prompt: '先自己算例 2(1)：$403^2$', answer: '162409' };
  const hit = copies(old.prompt).some((c) => judge(old, c) === true);
  if (!hit) bad.push('回歸：舊的 b-ex2「403^2」照抄判對，檢查器沒有抓到');
  const oldItems = { id: 'y', type: 'numeric', prompt: '先算', items: [{ prompt: '(課本) $100\\frac{1}{2}\\times99\\frac{1}{2}$', answer: '39999/4' }] };
  if (!copies(oldItems.items[0].prompt).some((c) => judge(oldItems, [c]) === true)) bad.push('回歸：舊的 d-practice 帶分數照抄判對，檢查器沒有抓到');
  // 第 1 次複審的反例
  const oldFaded = { id: 'f', type: 'numeric', prompt: '最後一行的「?」是多少？', answer: '20' };
  const oldFadedPage = { title: '', body: '', interactive: { shapes: [{ type: 'text', text: '$=100\\times100+100\\times5+4\\times100+4\\times5$' }, { type: 'text', text: '$=10000+500+400+\\ ?$' }] } };
  if (!copies(`${oldFaded.prompt} ${pageTexts(oldFadedPage)}`).some((c) => judge(oldFaded, c) === true)) bad.push('回歸：舊的 a-faded 照抄圖中的 4×5 判對，檢查器沒有抓到');
  const oldHint = { id: 'h', type: 'numeric', prompt: '再填相差多少（分數寫成 a/b 或小數，例如 1/4 或 0.25）', items: [{ prompt: 'x', answer: '1/4' }] };
  if (!copies(oldHint.prompt).some((c) => judge(oldHint, [c]) === true)) bad.push('回歸：舊的 d-practice 格式示例就是正解，檢查器沒有抓到');
  if (!(/\(\\square\)\^2/.test('$297^2+2\\times297\\times3+3^2$ 可以寫成 $(\\square)^2$，□ 是多少？') && !/正數/.test('□ 是多少？'))) bad.push('回歸：(□)² 沒寫正數的規則失效');
}
for (const b of bad) console.log('✗', b);
console.log(`${bad.length ? '✗' : '✓'} 1-1 numeric 判分自查：${tries} 次 judge＋照抄題目原式 ${copyTries} 次，${bad.length} 筆`);
process.exit(bad.length ? 1 : 0);
