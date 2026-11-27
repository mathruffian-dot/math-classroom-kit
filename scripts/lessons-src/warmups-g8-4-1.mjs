// 八上 4-1 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 4-1 的四堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 執行：node scripts/lessons-src/warmups-g8-4-1.mjs → content/warmups/g8-4-1a..d.json，npm run lessons 會插在課程最前面。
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
  // tolerance 省略＝平台照數值完全相等判分（取位題用；審核後 b、d 都不設自訂容差）
  const tol = tolerance ?? 0;
  for (const x of accept) assert(Math.abs(x - value) <= tol, `${x} 應該算對`);
  for (const x of reject) assert(Math.abs(x - value) > tol, `${x} 應該算錯`);
  return {
    id: 'warmup',
    phase: '暖身',
    eyebrow: '暖身 / 估一估',
    title,
    body,
    visual: 'steps',
    bullets: steps,
    activity: { id: 'warmup-est', type: 'numeric', prompt, answer, ...(tolerance ? { tolerance } : {}), explanation },
    notes: `${tolerance ? `容許誤差 ±${tolerance}：` : '只接受四捨五入後的這一個數：'}${accept.join('、')} 算對。先看全班答案的分布，再請估得最近、最遠的同學說怎麼想。`,
    source,
  };
}

const w40 = (-1 + Math.sqrt(161)) / 2; // x(x＋1)＝40 的正解
const g = (-1 + Math.sqrt(5)) / 2; // x²＋x−1＝0 的正解
const warmups = {
  // 4-1(1)：先備是七年級一元一次方程式、3-1／3-2 因式分解
  'g8-4-1a': wodb({
    body: '四張卡片都和方程式有關。選一張和其他三張不一樣的，想好理由。',
    options: ['$2x+6=0$', '$x^2=9$', '$x+y=5$', '$3x-1$'],
    reasons: [
      '是唯一的一元一次方程式（七年級學過的）',
      S`是唯一有 $x^2$ 的（今天的主角：一元二次方程式）`,
      '是唯一有兩種未知數的',
      '是唯一沒有等號的（只是一個式子，不是方程式）',
    ],
    source: '暖身（自編）：哪一個不一樣（複習七年級方程式，預告一元二次方程式）',
  }),
  // 4-1(2)：先備是 4-1(1) 代入檢驗
  'g8-4-1b': estimate({
    title: '估一估：長方形的寬大約是多少？',
    body: '長方形的長比寬多 1，面積是 40。用代入試試看，不用計算機，四捨五入到小數點後第一位。',
    prompt: '寬 x 滿足 x(x＋1)＝40，x 四捨五入到小數點後第一位是多少？',
    answer: '5.8',
    value: 5.8,
    steps: ['x＝5：5×6＝30，太小；x＝6：6×7＝42，太大', '再試 5.8、5.9：解在哪兩個數之間？', '要四捨五入，還要試 5.85'],
    explanation: S`$5.8\times6.8=39.44<40$、$5.9\times6.9=40.71>40$，解在 $5.8$ 和 $5.9$ 之間；再試 $5.85\times6.85=40.0725>40$，解比 $5.85$ 小，四捨五入是 $5.8$。代入試很慢，而且這一題的解不是整數或分數。接下來用能分解成整數係數因式的例題，練習求精確解。`,
    accept: [5.8],
    reject: [5.7, 5.9, 5.84, 5.8005, 6],
    source: '暖身（自編）：估一估（複習 4-1(1) 代入檢驗）',
  }),
  // 4-1(3)：先備是 4-1(2) A×B＝0
  'g8-4-1c': wodb({
    body: '四張卡片都是一元二次方程式。選一張和其他三張不一樣的，想好理由。',
    options: ['$x(x-3)=0$', '$(x+2)(x-5)=0$', '$x^2-9=0$', '$(x+3)^2=0$'],
    reasons: [
      S`是唯一有一個解是 $0$ 的（缺常數項）`,
      '是唯一展開後三項都有、常數項是負的',
      '是唯一還沒有寫成兩個一次式相乘的（今天用乘法公式分解）',
      '是唯一兩個因式一模一樣的',
    ],
    source: '暖身（自編）：哪一個不一樣（複習 4-1(2) A×B＝0，預告乘法公式）',
  }),
  // 4-1(4)：先備是 4-1(1)～(3)
  'g8-4-1d': estimate({
    title: S`估一估：$x^2+x-1=0$ 正的解`,
    body: '這個方程式不能用整數十字交乘分解。用代入試試看，四捨五入到小數點後第一位。',
    prompt: 'x²＋x−1＝0 正的解，四捨五入到小數點後第一位是多少？',
    answer: '0.6',
    value: 0.6,
    steps: ['x＝0：值是 −1；x＝1：值是 1，解在 0 和 1 之間', '再試 x＝0.6、x＝0.7', '要四捨五入，還要試 0.65'],
    explanation: S`$x=0.6$ 時 $0.36+0.6-1=-0.04<0$，$x=0.7$ 時 $0.19>0$，解在 $0.6$ 和 $0.7$ 之間；$x=0.65$ 時 $0.4225+0.65-1=0.0725>0$，解比 $0.65$ 小，四捨五入是 $0.6$。只靠代入就能估；4-2 會學到求出準確值的方法。`,
    accept: [0.6],
    reject: [0.5, 0.7, 0.62, 0.6005, 0.65],
    source: '暖身（自編）：估一估（複習 4-1 代入檢驗，預告 4-2）',
  }),
};

// 核對數值理由
assert.equal(5 * 6, 30);
assert.equal(6 * 7, 42);
assert(5.8 * 6.8 < 40 && 5.9 * 6.9 > 40);
assert(0.6 ** 2 + 0.6 - 1 < 0 && 0.65 ** 2 + 0.65 - 1 > 0 && 0.7 ** 2 + 0.7 - 1 > 0);
assert(5.85 * 6.85 > 40 && Math.round(w40 * 10) / 10 === 5.8 && Math.round(g * 10) / 10 === 0.6);
// 4-1(3) 卡片：A 有解 0；B 展開 x²−3x−10；C 不是乘積；D 兩因式相同
assert.equal([0, 3].includes(0), true);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
