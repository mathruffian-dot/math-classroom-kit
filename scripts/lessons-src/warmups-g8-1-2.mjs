// 八上 1-2 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 1-2 的四堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容（七年級式子的運算、1-1 乘法公式、1-2 前幾堂）。
// 執行：node scripts/lessons-src/warmups-g8-1-2.mjs → content/warmups/g8-1-2a..d.json，npm run lessons 會插在課程最前面。
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const S = String.raw;

/** 哪一個不一樣：選項＝四張卡片（單選、沒有正解），解析寫出每一張的理由。（同 warmups.mjs） */
function wodb({ options, reasons, body, source }) {
  assert.equal(options.length, 4);
  assert.equal(reasons.length, 4);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 哪一個不一樣？',
    title: '哪一個不一樣？',
    body: body || '選一張和其他三張不一樣的卡片，想好理由。每一張都可能是答案！',
    visual: 'cards',
    activity: {
      id: 'warmup-wodb',
      type: 'single',
      prompt: '你選哪一張？準備說出你的理由。',
      options,
      explanation: `每一張都可以是答案：${reasons.map((r, i) => `${String.fromCharCode(65 + i)} ${r}`).join('；')}。`,
    },
    notes: `沒有標準答案。公布結果後，每個選項各抽一位同學說理由；最少人選的那一張先講。\n${reasons.map((r, i) => `${String.fromCharCode(65 + i)}：${r}`).join('\n')}`,
    source,
  };
}
/** 估一估：數值題（取位題不設自訂容差，平台照數值完全相等判分）；value 是正確值（核對答案與取位用）。（同 warmups.mjs） */
function estimate({ title, body, prompt, answer, value, steps, explanation, accept, reject, source }) {
  assert.equal(String(Math.round(value)), answer, '四捨五入到整數後要等於答案');
  for (const x of accept) assert.equal(x, Number(answer), `${x} 應該算對`);
  for (const x of reject) assert.notEqual(x, Number(answer), `${x} 應該算錯`);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 估一估',
    title,
    body,
    visual: 'steps',
    bullets: steps,
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, explanation },
    notes: `只接受四捨五入後的這一個數：${accept.join('、')} 算對。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const vb = 9.9 ** 2 + 2 * 9.9 + 1; // 1-2(2) 暖身：x＝9.9 時 x²＋2x＋1
const vd = 2 * 2.1 ** 2 + 2 * 2.1; // 1-2(4) 暖身：x＝2.1 時 (x²＋3x)＋(x²−x)＝2x²＋2x
const warmups = {
  // 1-2(1)：先備是七年級式子的運算
  'g8-1-2a': wodb({
    body: '四張卡片都是七年級學過的式子。選一張和其他三張不一樣的，想好理由。',
    options: ['$2x+3$', '$2x$', S`$x\cdot x$`, '$2+3$'],
    reasons: [
      '是唯一同時有含 x 的部分和一個數相加的',
      '是唯一「一個數乘以 x」的（係數是 2）',
      S`是唯一 $x$ 乘以 $x$ 的（可以寫成 $x^2$，像邊長 $x$ 的正方形面積）`,
      '是唯一沒有 x、可以直接算出值的',
    ],
    source: '暖身（自編）：哪一個不一樣（複習七年級式子，預告多項式）',
  }),
  // 1-2(2)：先備是 1-1 乘法公式、1-2(1) 多項式
  'g8-1-2b': estimate({
    title: '估一估：瓷磚的總面積',
    body: '1 塊 x² 磚、2 塊 x 磚、1 塊 1 磚，總面積是 x²＋2x＋1。當 x＝9.9 時，總面積大約是多少？',
    prompt: 'x＝9.9 時，x²＋2x＋1 的值四捨五入到整數是多少？',
    answer: '119',
    value: vb,
    steps: ['x 接近 10：100＋20＋1＝121', 'x 比 10 小一點，答案比 121 小一點', '更準：x²＋2x＋1＝(x＋1)²，算 10.9²'],
    explanation: S`$x^2+2x+1=(x+1)^2$，$x=9.9$ 時是 $10.9^2=118.81$，四捨五入是 $119$。用 1-1 的和的平方公式比一項一項代入快。`,
    accept: [119],
    reject: [118, 120, 121, 100],
    source: '暖身（自編）：估一估（複習 1-1 和的平方公式與 1-2(1) 瓷磚面積）',
  }),
  // 1-2(3)：先備是 1-2(1)(2) 係數、次數、同類項
  'g8-1-2c': wodb({
    body: '四張卡片都是 x 的多項式。選一張和其他三張不一樣的，想好理由。',
    options: ['$2x^2$', '$-3x^2$', '$2x$', '$x^2+1$'],
    reasons: [
      '是唯一係數是正數的二次單項式',
      '是唯一係數是負數的',
      S`是唯一一次的（和另外三張的 $x^2$ 項都不是同類項）`,
      '是唯一有兩項的（不是單項式）',
    ],
    source: '暖身（自編）：哪一個不一樣（複習 1-2(1)(2) 係數、次數、同類項）',
  }),
  // 1-2(4)：先備是 1-2(3) 多項式的加法
  'g8-1-2d': estimate({
    title: '估一估：先合併再代入',
    body: '先把兩個多項式相加，再代入 x＝2.1。不用計算機，四捨五入到整數。',
    prompt: 'x＝2.1 時，(x²＋3x)＋(x²−x) 的值四捨五入到整數是多少？',
    answer: '13',
    value: vd,
    steps: ['先相加：同類項合併成 2x²＋2x', 'x 接近 2：2×4＋4＝12', 'x 比 2 大一點：再算 2×2.1²＋2×2.1'],
    explanation: S`$(x^2+3x)+(x^2-x)=2x^2+2x$；$x=2.1$ 時是 $2\times4.41+4.2=8.82+4.2=13.02$，四捨五入是 $13$。先合併同類項，代入只要算一次。`,
    accept: [13],
    reject: [12, 14, 15],
    source: '暖身（自編）：估一估（複習 1-2(3) 多項式的加法）',
  }),
};

// 核對數值理由
assert(Math.abs(vb - 118.81) < 1e-9 && Math.abs(10.9 ** 2 - vb) < 1e-9);
assert(Math.abs(vd - 13.02) < 1e-9);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
