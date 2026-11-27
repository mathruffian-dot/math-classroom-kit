// 九上 3-1 證明與推理的暖身（每堂第一頁）：格式同 scripts/lessons-src/warmups.mjs（不改共用檔，另外輸出）。
// 執行：node scripts/lessons-src/warmups-g9-3-1.mjs → content/warmups/g9-3-1a～e.json，npm run lessons 會插在課程最前面。
// 只用這一堂以前教過的內容（八年級全等性質、四邊形、畢氏定理、乘法運算）。
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const S = String.raw;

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
function estimate({ title, body, prompt, answer, value, tolerance, steps, explanation, accept, reject, source }) {
  for (const x of accept) assert(Math.abs(x - value) <= tolerance, `${x} 應該算對`);
  for (const x of reject) assert(Math.abs(x - value) > tolerance, `${x} 應該算錯`);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 估一估',
    title,
    body,
    visual: 'steps',
    bullets: steps,
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, tolerance, explanation },
    notes: `容許誤差 ±${tolerance}：${accept.join('、')} 都算對。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const warmups = {
  // 3-1(1)：先備是八年級三角形全等性質
  'g9-3-1a': wodb({
    body: '四張卡片都是八年級學過的三角形全等性質。選一張和其他三張不一樣的，想好理由。',
    options: ['SSS', 'SAS', 'AAS', 'RHS'],
    reasons: ['是唯一完全沒有用到角的', '是唯一「角夾在兩邊中間」的', '是唯一用到兩個角的', '是唯一只能用在直角三角形的'],
    source: '暖身（自編）：哪一個不一樣（複習三角形全等性質）',
  }),
  // 3-1(2)：先備是 3-1(1) 與畢氏定理、正方形
  'g9-3-1b': estimate({
    title: '估一估：正方形的對角線',
    body: '邊長 10 的正方形。不用計算機，用畢氏定理估。誤差 0.5 以內都算對。',
    prompt: '對角線大約多長？（誤差 0.5 以內都算對）',
    answer: '10√2',
    value: 10 * Math.SQRT2,
    tolerance: 0.5,
    steps: ['對角線把正方形分成兩個直角三角形', '用畢氏定理寫出對角線²', '對角線² 介於哪兩個平方數之間？'],
    explanation: S`對角線 $=\sqrt{10^2+10^2}=10\sqrt{2}\approx14.1$。今天的例 2 也有兩個正方形，會用到正方形「四邊相等、四個角都是直角」。`,
    accept: [14.1, 14, 14.5, 13.8],
    reject: [10, 20, 15],
    source: '暖身（自編）：估一估（複習正方形與畢氏定理）',
  }),
  // 3-1(3)：先備是八年級特殊四邊形
  'g9-3-1c': wodb({
    body: '四張卡片都是八年級學過的四邊形。選一張和其他三張不一樣的，想好理由。',
    options: ['正方形', '長方形', '菱形', '箏形'],
    reasons: ['是唯一四邊都相等、四個角也都相等的', '是唯一四個角相等、四邊卻不一定相等的', '是唯一四邊相等、四個角卻不一定相等的', '是唯一不是平行四邊形的（對邊不平行）'],
    source: '暖身（自編）：哪一個不一樣（複習特殊四邊形，銜接判別平行四邊形）',
  }),
  // 3-1(4)：先備是整數的乘法
  'g9-3-1d': estimate({
    title: '估一估：五個奇數的乘積',
    body: '1 × 3 × 5 × 7 × 9 大約是多少？先估，不要直接算到底。誤差 60 以內都算對。',
    prompt: '1 × 3 × 5 × 7 × 9 大約是多少？',
    answer: '945',
    value: 945,
    tolerance: 60,
    steps: ['先算前三個數的乘積', '後兩個數的乘積大約是多少？', '把兩個結果相乘，估一個數'],
    explanation: S`$1\times3\times5\times7\times9=945$。945 是奇數：五個奇數相乘還是奇數。今天要「證明」這類說法，而不是只舉例。`,
    accept: [900, 945, 950, 1000],
    reject: [800, 1100, 500],
    source: '暖身（自編）：估一估（奇數相乘，預告代數證明）',
  }),
  // 3-1(5)：先備是平方數、3-1(4) 奇偶
  'g9-3-1e': wodb({
    body: '四張卡片都是兩位數。選一張和其他三張不一樣的，想好理由。',
    options: ['$36$', '$49$', '$64$', '$75$'],
    reasons: ['是唯一 6 的倍數', '是唯一奇數的平方（7²）', '是唯一也是立方數的（4³）', '是唯一不是平方數的'],
    source: '暖身（自編）：哪一個不一樣（複習平方數與奇偶）',
  }),
};

// 核對：哪一個不一樣的數值理由
const isSq = (n) => Number.isInteger(Math.sqrt(n));
assert.deepEqual([36, 49, 64, 75].filter((n) => n % 6 === 0), [36]);
assert.deepEqual([36, 49, 64, 75].filter((n) => isSq(n) && n % 2 === 1), [49]);
assert.deepEqual([36, 49, 64, 75].filter((n) => Number.isInteger(Math.round(Math.cbrt(n))) && Math.round(Math.cbrt(n)) ** 3 === n), [64]);
assert.deepEqual([36, 49, 64, 75].filter((n) => !isSq(n)), [75]);
assert.equal(1 * 3 * 5 * 7 * 9, 945);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
