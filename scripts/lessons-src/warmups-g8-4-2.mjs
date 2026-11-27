// 八上 4-2 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 4-2 的六堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 估一估要求「四捨五入到小數點後第一位」，所以不設容差（tolerance），只有正確的一位小數算對（2026-11-26 審核意見）。
// 執行：node scripts/lessons-src/warmups-g8-4-2.mjs → content/warmups/g8-4-2a..f.json，npm run lessons 會插在課程最前面。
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
/** 估一估（取位題）：value 是精確值，answer 是四捨五入到小數第一位；不設容差。 */
function estimate({ title, body, prompt, value, steps, explanation, source }) {
  const answer = (Math.round(value * 10) / 10).toFixed(1);
  // 精確值離進位邊界要夠遠，避免估算時兩種取位都說得通
  assert(Math.abs(value * 10 - Math.floor(value * 10) - 0.5) > 0.05, `${value} 太靠近進位邊界`);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 估一估',
    title,
    body,
    visual: 'steps',
    bullets: steps,
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, explanation },
    notes: `四捨五入到小數點後第一位，只有 ${answer.replace('-', '−')} 算對（不設容差）。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const r17 = Math.sqrt(17);
const d1 = -2 + Math.sqrt(3);
const f1 = (5 + Math.sqrt(17)) / 4;
const warmups = {
  // 4-2(1)：先備是 4-1
  'g8-4-2a': wodb({
    body: '四張卡片都是一元二次方程式。選一張和其他三張不一樣的，想好理由。',
    options: ['$x^2-9=0$', '$x(x-9)=0$', '$x^2=10x-9$', '$(x+3)^2=0$'],
    reasons: ['是唯一兩個解互為相反數的（3 和 −3）', '是唯一已經寫成兩個因式相乘的', '是唯一右邊不是 0、要先移項的', '是唯一只有一個解的（重根）'],
    source: '暖身（自編）：哪一個不一樣（複習 4-1 因式分解法）',
  }),
  // 4-2(2)：先備是 4-2(1)
  'g8-4-2b': estimate({
    title: '估一估：x²＝17 正的解',
    body: '用上一堂的平方根解法求 x²＝17 正的解。不用計算機，四捨五入到小數點後第一位。',
    prompt: 'x²＝17 正的解，四捨五入到小數點後第一位是多少？',
    value: r17,
    steps: ['4 的平方比 17 小、5 的平方比 17 大：解在 4 和 5 之間', '再試 4.0、4.3 的平方，把範圍縮小到一位小數', '要四捨五入，還要試兩個一位小數中間的數'],
    explanation: S`$4.1^2=16.81<17$、$4.2^2=17.64>17$，解在 $4.1$ 和 $4.2$ 之間；$4.15^2=17.2225>17$，解比 $4.15$ 小，四捨五入是 $4.1$。`,
    source: '暖身（自編）：估一估（複習 4-2(1) 平方根解法）',
  }),
  // 4-2(3)：先備是 4-2(1)(2)
  'g8-4-2c': wodb({
    body: '四張卡片都是式子。選一張和其他三張不一樣的，想好理由。',
    options: ['$x^2+6x+9$', '$x^2-6x+9$', '$x^2+9$', '$x^2+6x$'],
    reasons: ['是唯一配成「和的平方」(x＋3)² 的', '是唯一一次項係數是負的', '是唯一沒有一次項的（不是完全平方式）', '是唯一沒有常數項的（還要再配）'],
    source: '暖身（自編）：哪一個不一樣（複習 4-2(2) 完全平方式）',
  }),
  // 4-2(4)：先備是 4-2(1)～(3)
  'g8-4-2d': estimate({
    title: S`估一估：$-2+\sqrt{3}$ 大約是多少？`,
    body: '上一堂 x²＋4x＋1＝0 的較大解是 −2＋√3。不用計算機，四捨五入到小數點後第一位。',
    prompt: '−2＋√3 四捨五入到小數點後第一位是多少？',
    value: d1,
    steps: ['√3 在 1.7 和 1.8 之間（1.7²＝2.89、1.8²＝3.24）', '再試 1.75²：√3 比 1.75 大還是小？', '−2 加上去，注意負數的四捨五入'],
    explanation: S`$1.75^2=3.0625>3$，所以 $1.7<\sqrt{3}<1.75$，$-2+\sqrt{3}$ 在 $-0.3$ 和 $-0.25$ 之間，四捨五入是 $-0.3$。`,
    source: '暖身（自編）：估一估（複習 4-2(3) 配方法的解）',
  }),
  // 4-2(5)：先備是 4-2(1)～(4)
  'g8-4-2e': wodb({
    body: '四張卡片都是配方後的方程式。選一張和其他三張不一樣的，想好理由。',
    options: ['$(x-1)^2=4$', '$(x-1)^2=0$', '$(x-1)^2=-4$', '$(x-1)^2=5$'],
    reasons: ['是唯一兩個解都是整數的（3 和 −1）', '是唯一只有一個解的（重根）', '是唯一無解的', '是唯一解是無理數的'],
    source: '暖身（自編）：哪一個不一樣（複習 4-2(4) 重根與無解）',
  }),
  // 4-2(6)：先備是 4-2(1)～(5)
  'g8-4-2f': estimate({
    title: '估一估：公式解算出來大約多少？',
    body: '上一堂自我評量 2x²－5x＋1＝0 的較大解是 (5＋√17)/4。不用計算機，四捨五入到小數點後第一位。',
    prompt: '(5＋√17)/4 四捨五入到小數點後第一位是多少？',
    value: f1,
    steps: ['√17 在 4.1 和 4.2 之間（4.1²＝16.81、4.2²＝17.64）', '5＋√17 在 9.1 和 9.2 之間', '再除以 4'],
    explanation: S`$4.1<\sqrt{17}<4.2$，$9.1<5+\sqrt{17}<9.2$，除以 $4$：在 $2.275$ 和 $2.3$ 之間，四捨五入是 $2.3$。`,
    source: '暖身（自編）：估一估（複習 4-2(5) 公式解）',
  }),
};

assert(4.1 ** 2 < 17 && 4.2 ** 2 > 17 && 4.15 ** 2 > 17);
assert(1.75 ** 2 > 3 && 1.7 ** 2 < 3);
assert(4.1 ** 2 < 17 && 4.2 ** 2 > 17 && 9.1 / 4 >= 2.25);
assert.equal(warmups['g8-4-2b'].activity.answer, '4.1');
assert.equal(warmups['g8-4-2d'].activity.answer, '-0.3');
assert.equal(warmups['g8-4-2f'].activity.answer, '2.3');

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
