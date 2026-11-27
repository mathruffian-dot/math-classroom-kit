// 八上 4-3 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 4-3 的三堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 執行：node scripts/lessons-src/warmups-g8-4-3.mjs → content/warmups/g8-4-3a..c.json，npm run lessons 會插在課程最前面。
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
/** 估一估：數值題＋容許誤差；value 是正確值（核對答案與容許範圍用）。（同 warmups.mjs） */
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
    // 要求取位時不設容差（審核意見 6）：平台按數值判分，只有取位後的值算對
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, ...(tolerance ? { tolerance } : {}), explanation },
    notes: `${tolerance ? `容許誤差 ±${tolerance}：` : '不設容差，'}${accept.join('、')} 算對。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const r200 = Math.sqrt(200); // 正方形面積 200 的邊長
const warmups = {
  // 4-3(1)：先備是 4-1 因式分解法、4-2 配方法與公式解
  'g8-4-3a': wodb({
    body: '四張卡片都和方程式有關。選一張和其他三張不一樣的，想好理由。',
    options: ['$x^2=49$', '$x(x+1)=56$', '$2x+5=19$', '$x^2-5x+6$'],
    reasons: [
      '是唯一沒有一次項的（可以直接開平方）',
      '是唯一左邊寫成兩個連續整數相乘的',
      '是唯一的一元一次方程式（只有一個解）',
      '是唯一沒有等號的（只是一個式子，不是方程式）',
    ],
    source: '暖身（自編）：哪一個不一樣（複習 4-1、4-2 的方程式，預告「兩個解要檢查」）',
  }),
  // 4-3(2)：先備是 4-3(1) 與 2-1 平方根
  'g8-4-3b': estimate({
    title: '估一估：正方形土地的邊長',
    body: '一塊正方形土地的面積是 200 平方公尺。不用計算機，估出邊長，四捨五入到整數位。',
    prompt: '面積 200 平方公尺的正方形，邊長四捨五入到整數位是幾公尺？',
    answer: '14',
    value: 14,
    tolerance: 0,
    steps: ['先找平方最接近 200 的兩個連續整數', '四捨五入：還要判斷比中間的數大還是小'],
    explanation: S`$14^2=196<200<225=15^2$，邊長在 $14$ 和 $15$ 之間；$14.5^2=210.25>200$，邊長比 $14.5$ 小，四捨五入是 $14$ 公尺。（精確值 $\sqrt{200}=10\sqrt2\approx14.14$。）`,
    accept: [14],
    reject: [13, 15, 14.1, 14.2, 14.0005, 13.9995],
    source: '暖身（自編）：估一估（複習 2-1 平方根；今天的路寬題也要算面積）',
  }),
  // 4-3(3)：先備是 4-3(1)(2)、2-2 根式
  'g8-4-3c': wodb({
    body: '四張卡片都是和根號有關的數。選一張和其他三張不一樣的，想好理由。',
    options: ['$\\sqrt{16}$', '$\\sqrt{20}$', '$-\\sqrt{20}$', '$\\dfrac{\\sqrt{20}}{2}$'],
    reasons: [
      '是唯一化簡後是整數的（等於 4）',
      '是唯一比 4 大的（約 4.47）',
      '是唯一的負數',
      '是唯一有分數線的（化簡後等於 √5，約 2.24）',
    ],
    source: '暖身（自編）：哪一個不一樣（複習根式的大小，預告用計算機求近似值）',
  }),
};

// 核對數值理由
assert(14 * 14 === 196 && 15 * 15 === 225 && 14.5 * 14.5 === 210.25 && Math.round(r200) === 14);
assert(Math.sqrt(20) > 4 && Math.sqrt(20) / 2 < 4 && Math.sqrt(16) === 4);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
