// 九上 1-3 縮放與相似的暖身（每堂第一頁）：格式同 scripts/lessons-src/warmups.mjs（不改共用檔，另外輸出）。
// 執行：node scripts/lessons-src/warmups-g9-1-3.mjs → content/warmups/g9-1-3a～d.json，npm run lessons 會插在課程最前面。
// 只用這一堂以前教過的內容。估一估不要求取位，判分容差寫在題目裡（「誤差 x 以內都算對」）。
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
  assert(prompt.includes(`誤差 ${tolerance} 以內`), '題目要寫出判分的容差');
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
  // 1-3(1)：先備是國小的比與放大縮小
  'g9-1-3a': wodb({
    body: '四張卡片都是「比」。選一張和其他三張不一樣的，想好理由。',
    options: ['2：3', '4：6', '6：9', '6：8'],
    reasons: ['是唯一已經化成最簡整數比的', '是唯一兩項相加等於 10 的', '是唯一兩項都是 3 的倍數的', '是唯一比值不等於 2/3 的'],
    source: '暖身（自編）：哪一個不一樣（複習比與比值，預告縮放倍率）',
  }),
  // 1-3(2)：先備是 1-3(1) 縮放
  'g9-1-3b': estimate({
    title: '估一估：影印機縮小',
    body: 'A4 紙的長約 29.7 公分。用影印機縮小成 71%（縮放倍率 0.71），印出來的長度大約幾公分？',
    prompt: '縮小後的長度大約是幾公分？（誤差 1 以內都算對）',
    answer: '21.087',
    value: 29.7 * 0.71,
    tolerance: 1,
    steps: ['29.7 大約是 30', '0.71 大約是 0.7', '30×0.7 是多少？實際值會比它大還是小？'],
    explanation: '線段縮放 0.71 倍，長度變成 0.71 倍：29.7×0.71＝21.087，大約 21 公分。',
    accept: [21, 21.1, 20.5, 22],
    reject: [19.5, 23, 30],
    source: '暖身（自編）：估一估（複習線段縮放 r 倍、長度變 r 倍）',
  }),
  // 1-3(3)：先備是三角形內角和
  'g9-1-3c': wodb({
    body: '四張卡片是四個三角形的三個內角。選一張和其他三張不一樣的，想好理由。',
    options: ['30°、60°、90°', '45°、45°、90°', '60°、60°、60°', '30°、70°、80°'],
    reasons: ['是唯一最大角是最小角 3 倍的', '是唯一的等腰直角三角形', '是唯一三個角都相等的', '是唯一沒有直角、也沒有兩個角相等的'],
    source: '暖身（自編）：哪一個不一樣（複習內角和，預告用角判別相似）',
  }),
  // 1-3(4)：先備是 1-3(3) 相似三角形的對應邊
  'g9-1-3d': estimate({
    title: '估一估：相似三角形的邊',
    body: '△ABC∼△DEF（依對應順序），AB＝3.9、DE＝8.1、BC＝5.2。不用計算機，估 EF。',
    prompt: 'EF 大約是多少？（誤差 0.5 以內都算對）',
    answer: '10.8',
    value: (8.1 * 5.2) / 3.9,
    tolerance: 0.5,
    steps: ['DE 大約是 AB 的幾倍？（8.1÷3.9）', '對應邊的比都一樣', 'EF 大約是 BC 的幾倍？'],
    explanation: '8.1÷3.9 比 2 多一點，EF＝5.2×8.1÷3.9＝10.8。',
    accept: [10.8, 10.5, 11, 11.2],
    reject: [9.9, 12, 10.2],
    source: '暖身（自編）：估一估（複習相似三角形對應邊成比例）',
  }),
};

assert(Math.abs((8.1 * 5.2) / 3.9 - 10.8) < 1e-9);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
