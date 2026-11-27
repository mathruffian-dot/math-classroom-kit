// 九上 3-2 三角形的外心、內心與重心的暖身（每堂第一頁）：格式同 scripts/lessons-src/warmups.mjs（不改共用檔，另外輸出）。
// 執行：node scripts/lessons-src/warmups-g9-3-2.mjs → content/warmups/g9-3-2a～f.json，npm run lessons 會插在課程最前面。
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
  // 3-2(1)：先備是八年級的中垂線、角平分線
  'g9-3-2a': wodb({
    body: '四張卡片都是學過的「線」。選一張和其他三張不一樣的，想好理由。',
    options: ['中垂線', '角平分線', '垂線', '平行線'],
    reasons: ['是唯一要「平分線段」的', '是唯一把「角」分成兩半的', '是唯一只要求垂直、不要求平分的', '是唯一和原來那條線不會相交的'],
    source: '暖身（自編）：哪一個不一樣（複習中垂線與角平分線）',
  }),
  // 3-2(2)：先備是 3-2(1) 外心、畢氏定理
  'g9-3-2b': estimate({
    title: '估一估：正方形的外接圓',
    body: '邊長 10 的正方形，四個頂點都在同一個圓上。不用計算機，估這個圓的半徑。',
    prompt: '這個圓的半徑大約是多少？（誤差 0.5 以內都算對）',
    answer: '5√2',
    value: 5 * Math.SQRT2,
    tolerance: 0.5,
    steps: ['圓心在哪裡？（正方形的中心）', '半徑是對角線的幾分之幾？', '對角線＝√(10²＋10²)，介於哪兩個整數之間？'],
    explanation: S`半徑是對角線的一半：$\frac{1}{2}\sqrt{10^2+10^2}=5\sqrt{2}\approx7.07$。`,
    accept: [7, 7.1, 6.8, 7.5],
    reject: [5, 10, 6],
    source: '暖身（自編）：估一估（銜接直角三角形的外接圓）',
  }),
  // 3-2(3)：先備是 3-2(1)(2) 外心
  'g9-3-2c': wodb({
    body: '四張卡片都和三角形有關。選一張和其他三張不一樣的，想好理由。',
    options: ['外心', '中垂線', '外接圓', '角平分線'],
    reasons: ['是唯一一個「點」', '是唯一一條線上每一點都到線段兩端等距的', '是唯一一個「圓」', '是唯一和「角」有關的'],
    source: '暖身（自編）：哪一個不一樣（複習外心，預告內心）',
  }),
  // 3-2(4)：先備是畢氏定理、三角形面積
  'g9-3-2d': estimate({
    title: '估一估：正三角形的面積',
    body: '邊長 6 的正三角形。不用計算機，先估高，再估面積。',
    prompt: '面積大約是多少？（誤差 1 以內都算對）',
    answer: '9√3',
    value: 9 * Math.sqrt(3),
    tolerance: 1,
    steps: ['高把底邊分成兩半，各是 3', '高＝√(6²－3²)＝√27，大約是多少？', '面積＝½×底×高'],
    explanation: S`高 $=\sqrt{27}\approx5.2$，面積 $=\frac{1}{2}\times6\times\sqrt{27}=9\sqrt{3}\approx15.6$。`,
    accept: [15, 15.6, 16, 16.5],
    reject: [18, 12, 14.5],
    source: '暖身（自編）：估一估（複習畢氏定理與三角形面積）',
  }),
  // 3-2(5)：先備是外心、內心
  'g9-3-2e': wodb({
    body: '四張卡片都是這一節學過的。選一張和其他三張不一樣的，想好理由。',
    options: ['外接圓', '內切圓', '中垂線', '角平分線'],
    reasons: ['是唯一通過三角形三個頂點的圓', '是唯一和三角形三邊都相切的圓', '是唯一可能不經過三角形任何頂點的線', '是唯一一定從三角形頂點出發的線'],
    source: '暖身（自編）：哪一個不一樣（複習外心與內心，預告重心）',
  }),
  // 3-2(6)：先備是 3-2(5) 重心 2：1、三角形面積
  'g9-3-2f': estimate({
    title: '估一估：重心到頂點',
    body: 'G 是 △ABC 的重心，中線 AD 的長是 √200（約 14.1）。不用計算機，估 AG 的長。',
    prompt: 'AG 大約是多少？（誤差 0.5 以內都算對）',
    answer: '20√2/3',
    value: (2 / 3) * Math.sqrt(200),
    tolerance: 0.5,
    steps: ['√200 介於哪兩個整數之間？', 'AG 是 AD 的幾分之幾？', '把估出來的 AD 乘上這個分數'],
    explanation: S`$\sqrt{200}\approx14.1$，重心把中線分成 $2:1$，$\overline{AG}=\frac{2}{3}\overline{AD}\approx9.4$。`,
    accept: [9.4, 9.5, 9, 9.8],
    reject: [7, 10, 14],
    source: '暖身（自編）：估一估（複習重心分中線 2：1）',
  }),
};

assert(Math.abs(Math.sqrt(27) * 3 - 9 * Math.sqrt(3)) < 1e-9);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
