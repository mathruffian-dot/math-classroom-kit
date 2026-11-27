// 九上 1-2 比例線段的暖身（每堂第一頁）：格式同 scripts/lessons-src/warmups.mjs（不改共用檔，另外輸出）。
// 執行：node scripts/lessons-src/warmups-g9-1-2.mjs → content/warmups/g9-1-2a～d.json，npm run lessons 會插在課程最前面。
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
  // 1-2(1)：先備是 1-1 比與比例式
  'g9-1-2a': wodb({
    body: '四張卡片都是比。選一張和其他三張不一樣的，想好理由。',
    options: ['2：4', '3：6', '5：10', '2：5'],
    reasons: ['是唯一兩項都是偶數的', '是唯一兩項都是 3 的倍數的', '是唯一後項是兩位數的', '是唯一比值不是二分之一的'],
    source: '暖身（自編）：哪一個不一樣（複習 1-1 比與比值）',
  }),
  // 1-2(2)：先備是 1-2(1) 性質①
  'g9-1-2b': estimate({
    title: '估一估：平行線截出的線段',
    body: 'DE // BC，AD＝7、DB＝5、AE＝9。不用計算機，估 EC 的長。',
    prompt: 'EC 大約是多少？（誤差 0.5 以內都算對）',
    answer: '45/7',
    value: 45 / 7,
    tolerance: 0.5,
    steps: ['DE // BC 時，AD：DB 和 AE：EC 有什麼關係？', 'EC 比 AE 長還是短？為什麼？', '5÷7 大約是多少？'],
    explanation: S`$\overline{AD}：\overline{DB}=\overline{AE}：\overline{EC}$，$\overline{EC}=9\times\frac{5}{7}=\frac{45}{7}\approx6.4$。`,
    accept: [6.2, 6.4, 6.5, 6.8],
    reject: [5.5, 7, 12.6],
    source: '暖身（自編）：估一估（複習平行線截比例線段性質①）',
  }),
  // 1-2(3)：先備是 1-2(1)(2)
  'g9-1-2c': wodb({
    body: '四張卡片都是 △ABC 中（D、E 在 AB、AC 上）的比例式。選一張和其他三張不一樣的，想好理由。',
    options: ['AD：DB＝AE：EC', 'AD：AB＝AE：AC', 'DE：BC＝AD：AB', 'AD：AB＝DE：EC'],
    reasons: ['是唯一沒有用到任何一邊全長的', '是唯一用到 AC 全長的', '是唯一用到 DE、BC 而且 DE // BC 時一定成立的', '是唯一在 DE // BC 時也不一定成立的'],
    source: '暖身（自編）：哪一個不一樣（複習性質①②）',
  }),
  // 1-2(4)：先備是 1-2(3) 中點連線段
  'g9-1-2d': estimate({
    title: '估一估：中點連成的三角形',
    body: 'D、E 是 AB、AC 的中點，AB＝9.4、AC＝12.2、BC＝15.8。不用計算機，估 △ADE 的周長。',
    prompt: '△ADE 的周長大約是多少？（誤差 1 以內都算對）',
    answer: '18.7',
    value: 18.7,
    tolerance: 1,
    steps: ['AD、AE 各是 AB、AC 的幾分之幾？', 'DE 和 BC 有什麼關係？', '三邊加起來，和 △ABC 的周長比一比'],
    explanation: S`三邊都是原來的一半：$\frac{1}{2}(9.4+12.2+15.8)=18.7$。`,
    accept: [18, 18.7, 19, 19.5],
    reject: [17, 37.4, 20],
    source: '暖身（自編）：估一估（複習三角形兩邊中點連線段性質）',
  }),
};

assert(Math.abs(9 * 5 / 7 - 45 / 7) < 1e-12);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
