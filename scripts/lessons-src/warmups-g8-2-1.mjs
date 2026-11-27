// 八上 2-1 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 2-1 的六堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 估一估要求取位（四捨五入到整數或小數點後第一位），所以不設容差（tolerance），只有正確取位的數算對；
// 設 form＝simplest-radical，√25、5.2^2 這種沒算完的寫法判錯。
// 執行：node scripts/lessons-src/warmups-g8-2-1.mjs → content/warmups/g8-2-1a..f.json，npm run lessons 會插在課程最前面。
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
/** 估一估（取位題）：value 是精確值，digits 是取到小數點後第幾位（0＝整數）；不設容差。 */
function estimate({ title, body, prompt, value, digits, steps, explanation, source }) {
  const k = 10 ** digits;
  const answer = (Math.round(value * k) / k).toFixed(digits);
  // 精確值離進位邊界要夠遠（至少取位單位的 2%），避免估算時兩種取位都說得通
  assert(Math.abs(value * k - Math.floor(value * k) - 0.5) > 0.02, `${value} 太靠近進位邊界`);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 估一估',
    title,
    body,
    visual: 'steps',
    bullets: steps,
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, form: 'simplest-radical', explanation },
    notes: `${digits ? '四捨五入到小數點後第一位' : '四捨五入到整數'}，只有 ${answer} 算對（不設容差）。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const warmups = {
  // 2-1(1)：先備是七上指數記法
  'g8-2-1a': wodb({
    body: '四張卡片都和「平方」有關。選一張和其他三張不一樣的，想好理由。',
    options: ['$3^2$', '$2^3$', '$(-3)^2$', '$9$'],
    reasons: ['是唯一底數是正數、又寫成平方的', '是唯一值不是 9 的（2³＝8），也是唯一的三次方', '是唯一底數是負數的', '是唯一沒有寫成次方的'],
    source: '暖身（自編）：哪一個不一樣（複習七上 1-4 指數記法）',
  }),
  // 2-1(2)：先備是 2-1(1)（夾在兩個連續整數之間、面積大的邊長比較長）
  'g8-2-1b': estimate({
    title: '估一估：√27 最接近哪個整數？',
    body: '面積 27 的正方形，邊長 √27 最接近哪個整數？不用計算機，四捨五入到整數。',
    prompt: '√27 四捨五入到整數是多少？',
    value: Math.sqrt(27),
    digits: 0,
    steps: ['先找兩個連續整數，它們的平方把 27 夾在中間', '兩個整數的中點是幾？算算它的平方', '中點的平方比 27 大還是小？'],
    explanation: S`$5^2=25<27<36=6^2$，$5<\sqrt{27}<6$；中點 $5.5^2=30.25>27$，所以 $\sqrt{27}<5.5$，四捨五入是 $5$。`,
    source: '暖身（自編）：估一估（複習 2-1(1) 根號的大小）',
  }),
  // 2-1(3)：先備是 2-1(1)(2)
  'g8-2-1c': wodb({
    body: '四張卡片都有根號。選一張和其他三張不一樣的，想好理由。',
    options: ['$\\sqrt{49}$', '$\\sqrt{(-7)^2}$', '$(\\sqrt{7})^2$', '$\\sqrt{7}$'],
    reasons: ['是唯一根號內直接寫出一個完全平方數的', '是唯一出現負數的', '是唯一平方寫在根號外面的', '是唯一值不是整數的'],
    source: '暖身（自編）：哪一個不一樣（複習 2-1(1)(2)）',
  }),
  // 2-1(4)：先備是 2-1(1)～(3)
  'g8-2-1d': estimate({
    title: '估一估：√85 最接近哪個整數？',
    body: '上一堂學了完全平方數。不用計算機，√85 四捨五入到整數是多少？',
    prompt: '√85 四捨五入到整數是多少？',
    value: Math.sqrt(85),
    digits: 0,
    steps: ['85 夾在哪兩個完全平方數之間？', '兩個整數的中點是幾？算算它的平方', '中點的平方比 85 大還是小？'],
    explanation: S`$9^2=81<85<100=10^2$，$9<\sqrt{85}<10$；中點 $9.5^2=90.25>85$，所以 $\sqrt{85}<9.5$，四捨五入是 $9$。`,
    source: '暖身（自編）：估一估（複習 2-1(1)(2)）',
  }),
  // 2-1(5)：先備是 2-1(1)～(4)（十分逼近法）
  'g8-2-1e': estimate({
    title: '估一估：√30 到小數點後第一位',
    body: '用上一堂的十分逼近法估 √30。不用計算機，四捨五入到小數點後第一位。',
    prompt: '√30 四捨五入到小數點後第一位是多少？',
    value: Math.sqrt(30),
    digits: 1,
    steps: ['5²＝25、6²＝36：√30 在 5 和 6 之間', '再試 5.4、5.5 的平方，縮小到兩個一位小數之間', '最後和中點的平方比'],
    explanation: S`$5.4^2=29.16<30<30.25=5.5^2$；中點 $5.45^2=29.7025<30$，所以 $\sqrt{30}>5.45$，四捨五入是 $5.5$。`,
    source: '暖身（自編）：估一估（複習 2-1(4) 十分逼近法）',
  }),
  // 2-1(6)：先備是 2-1(1)～(5)
  'g8-2-1f': wodb({
    body: '四張卡片說的都是數。選一張和其他三張不一樣的，想好理由。',
    options: ['$5$ 的平方根', '$\\sqrt{25}$', '$25$ 的平方根', '$5$ 的負平方根'],
    reasons: ['是唯一兩個數都不是整數的（±√5）', '是唯一只有一個正數的（5）', '是唯一兩個數都是整數的（±5）', '是唯一只有一個負數的（−√5）'],
    source: '暖身（自編）：哪一個不一樣（複習 2-1(5) 平方根的意義）',
  }),
};

assert(25 < 27 && 27 < 36 && 5.5 ** 2 > 27);
assert(81 < 85 && 85 < 100 && 9.5 ** 2 > 85);
assert(5.4 ** 2 < 30 && 5.5 ** 2 > 30 && 5.45 ** 2 < 30);
assert.equal(warmups['g8-2-1b'].activity.answer, '5');
assert.equal(warmups['g8-2-1d'].activity.answer, '9');
assert.equal(warmups['g8-2-1e'].activity.answer, '5.5');

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
