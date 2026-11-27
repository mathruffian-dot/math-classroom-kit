// 八上 1-3 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 1-3 的六堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容（七上、1-1、1-2 與 1-3 前面各堂）。
// 估一估要求「四捨五入到小數點後第一位」，所以不設容差（tolerance），只有正確的一位小數算對。
// 執行：node scripts/lessons-src/warmups-g8-1-3.mjs → content/warmups/g8-1-3a..f.json，npm run lessons 會插在課程最前面。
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
    notes: `四捨五入到小數點後第一位，只有 ${answer.replace('-', '−')} 這個值算對（不設容差）；平台按數值判分，寫成 ${answer.replace('-', '−')} 的其他等值寫法（例如去掉小數點後的 0、分數）也算對，要評「取到小數第一位的寫法」請看紙本。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const warmups = {
  // 1-3(1)：先備是七上式子的運算、1-2 多項式
  'g8-1-3a': wodb({
    body: '四張卡片都是多項式。選一張和其他三張不一樣的，想好理由。',
    options: ['$3x^2$', '$x^3$', '$3x+2$', '$2x^2-x$'],
    reasons: ['是唯一的二次單項式', '是唯一的三次式', '是唯一的一次式', '是唯一有負係數的'],
    source: '暖身（自編）：哪一個不一樣（複習 1-2 多項式的次數、項與係數）',
  }),
  // 1-3(2)：先備是 1-1 乘法公式、1-3(1)
  'g8-1-3b': estimate({
    title: '估一估：長 3.1、寬 2.9 的長方形',
    body: '長方形長 3.1 公分、寬 2.9 公分。不用計算機，用 1-1 學過的公式想一想，面積四捨五入到小數點後第一位。',
    prompt: '面積 3.1×2.9 四捨五入到小數點後第一位是多少？',
    value: 3.1 * 2.9,
    steps: ['3.1 是 3＋0.1，2.9 是 3−0.1', '(a＋b)(a−b)＝a²−b²', '要從 3² 減掉多少？'],
    explanation: S`$3.1\times2.9=(3+0.1)(3-0.1)=9-0.01=8.99$，四捨五入到小數第一位是 $9.0$。`,
    source: '暖身（自編）：估一估（複習 1-1 平方差公式）',
  }),
  // 1-3(3)：先備是 1-3(1)(2)
  'g8-1-3c': wodb({
    body: '四張卡片都是兩個式子相乘。選一張和其他三張不一樣的，想好理由（可以先乘開）。',
    options: ['$(x+1)(x+2)$', '$(x+1)^2$', '$(x-1)(x+1)$', '$x(x+3)$'],
    reasons: ['是唯一乘開後常數項是 2 的', '是唯一的完全平方（同一個式子自乘）', '是唯一乘開後沒有 x 項的', '是唯一乘開後沒有常數項的'],
    source: '暖身（自編）：哪一個不一樣（複習 1-3(1)(2) 多項式的乘法）',
  }),
  // 1-3(4)：先備是 1-3(1)～(3)
  'g8-1-3d': estimate({
    title: '估一估：已知面積和寬，長是多少？',
    body: '長方形面積 21 平方公分、寬 3.2 公分。不用計算機，長四捨五入到小數點後第一位是多少？',
    prompt: '長 21÷3.2 四捨五入到小數點後第一位是多少？',
    value: 21 / 3.2,
    steps: ['面積＝長×寬，所以長＝面積÷寬（乘除互逆）', '3.2×6＝19.2、3.2×7＝22.4：長在 6 和 7 之間', '要四捨五入到一位，想想要拿哪一個數來比，才分得出進位或捨去'],
    explanation: S`$3.2\times6.55=20.96<21$、$3.2\times6.6=21.12>21$，長在 $6.55$ 和 $6.6$ 之間（$21\div3.2=6.5625$），四捨五入是 $6.6$。`,
    source: '暖身（自編）：估一估（複習 1-3(3) 乘除互逆）',
  }),
  // 1-3(5)：先備是 1-3(1)～(4)
  'g8-1-3e': wodb({
    body: '四張卡片都是除法。選一張和其他三張不一樣的，想好理由（可以先用直式算）。',
    options: ['$(6x^2)\\div(2x)$', '$(6x^2+1)\\div(2x)$', '$(6x^2)\\div(4x)$', '$(6x^2+2x)\\div(2x)$'],
    reasons: ['是唯一被除式、除式都是單項式而且商的係數是整數的', '是唯一有餘式（不是整除）的', '是唯一商式的係數是分數的', '是唯一商式有兩項的'],
    source: '暖身（自編）：哪一個不一樣（複習 1-3(3)(4) 乘除互逆與直式除法）',
  }),
  // 1-3(6)：先備是 1-3(1)～(5)
  'g8-1-3f': estimate({
    title: '估一估：x＝2.2 時的乘積',
    body: '當 x＝2.2 時，(x＋1)(x＋3) 的值是多少？不用計算機，四捨五入到小數點後第一位。',
    prompt: 'x＝2.2 時 (x＋1)(x＋3) 的值，四捨五入到小數點後第一位是多少？',
    value: 3.2 * 5.2,
    steps: ['先代入：x＋1＝3.2、x＋3＝5.2', '3.2×5.2 可以看成 (4.2−1)(4.2＋1)', '或先乘開 x²＋4x＋3 再代入'],
    explanation: S`$3.2\times5.2=(4.2-1)(4.2+1)=4.2^2-1=17.64-1=16.64$，四捨五入是 $16.6$。也可以先乘開：$x^2+4x+3=4.84+8.8+3=16.64$。`,
    source: '暖身（自編）：估一估（複習 1-1 平方差公式、1-3(1) 一次式相乘）',
  }),
};

// 卡片理由與估算答案的核對
assert.equal(warmups['g8-1-3b'].activity.answer, '9.0');
assert.equal(warmups['g8-1-3d'].activity.answer, '6.6');
assert.equal(warmups['g8-1-3f'].activity.answer, '16.6');
assert(Math.abs(3.2 * 6.55 - 20.96) < 1e-9 && 3.2 * 6.6 > 21);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
