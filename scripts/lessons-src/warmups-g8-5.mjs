// 八上第 5 章 統計資料處理的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出第 5 章的四堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容，數值不和本堂任何 IRS 的資料相同。
// 執行：node scripts/lessons-src/warmups-g8-5.mjs → content/warmups/g8-5a..d.json，npm run lessons 會插在課程最前面。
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
/** 估一估：數值題（取位題不設自訂容差，平台照數值完全相等判分）；value 是正確值（核對答案用）。 */
function estimate({ title, body, prompt, answer, value, steps, explanation, accept, reject, source }) {
  for (const x of accept) assert(x === Number(answer), `${x} 應該算對`);
  for (const x of reject) assert(x !== Number(answer), `${x} 應該算錯`);
  assert.equal(Math.round(value), Number(answer));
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

const warmups = {
  // 第 1 堂：先備是七年級的百分率與統計圖表
  'g8-5a': wodb({
    body: '四張卡片都和「比率」有關。選一張和其他三張不一樣的，想好理由。',
    options: [S`$\dfrac{3}{5}$`, '$60\\%$', '$0.06$', S`$\dfrac{6}{10}$`],
    reasons: ['是唯一的最簡分數', '是唯一用百分率寫的', S`是唯一的值不一樣的（$0.06=6\%$，其他三張都是 $60\%$）`, '是唯一還能約分的分數'],
    source: '暖身（自編）：哪一個不一樣（複習七年級分數、小數、百分率的互換）',
  }),
  // 第 2 堂：先備是第 1 堂相對次數
  'g8-5b': estimate({
    title: '估一估：大約占百分之幾？',
    body: '某班 37 人中有 11 人戴眼鏡。不用計算機，估估看戴眼鏡的占全班百分之幾，四捨五入到整數。',
    prompt: '11 人占 37 人的百分之多少？四捨五入到整數（只填數字，不寫 %）。',
    answer: '30',
    value: (11 / 37) * 100,
    steps: ['37 接近 40：11÷40 大約是 27.5%', '分母比 40 小，百分比會比 27.5% 大', '再算 11÷37 的商到小數點後第三位'],
    explanation: S`$\dfrac{11}{37}\times100\%\approx29.73\%$，四捨五入是 $30$。先用好算的分母估，再判斷大一點還是小一點。`,
    accept: [30],
    reject: [29, 31, 29.7, 27.5],
    source: '暖身（自編）：估一估（複習第 1 堂相對次數）',
  }),
  // 第 3 堂：先備是第 2 堂累積次數
  'g8-5c': wodb({
    body: '四張卡片都是「各組的累積次數」（依序寫出）。選一張和其他三張不一樣的，想好理由。',
    options: ['0、4、9、15', '2、5、5、9', '3、7、6、10', '5、10、15、20'],
    reasons: ['是唯一第一組沒有人的（第一個累積次數是 0）', '是唯一中間有一組沒有人的（累積次數沒有增加，折線會是水平的）', '是唯一不可能是累積次數的（累積次數不會變小）', '是唯一每一組人數都一樣的（折線是一直線）'],
    source: '暖身（自編）：哪一個不一樣（複習第 2 堂累積次數，預告由累積還原次數）',
  }),
  // 第 4 堂：先備是第 1～3 堂
  'g8-5d': estimate({
    title: '估一估：未達的大約占百分之幾？',
    body: '全校 60 人，累積次數折線圖上讀到「未達 40 分的有 23 人」。估估看占全校百分之幾，四捨五入到整數。',
    prompt: '23 人占 60 人的百分之多少？四捨五入到整數（只填數字，不寫 %）。',
    answer: '38',
    value: (23 / 60) * 100,
    steps: ['24 人是 60 人的 40%', '23 人比 24 人少 1 人，1 人大約是 1.7%', '40−1.7 大約是多少？'],
    explanation: S`$\dfrac{23}{60}\times100\%\approx38.33\%$，四捨五入是 $38$。這就是今天要學的「累積相對次數」：累積次數÷全體次數×100%。`,
    accept: [38],
    reject: [37, 39, 38.3, 40],
    source: '暖身（自編）：估一估（複習相對次數與累積次數，預告累積相對次數）',
  }),
};

// 核對數值理由
assert.equal(3 / 5, 0.6);
assert.equal(6 / 10, 0.6);
assert(Math.abs((11 / 37) * 100 - 29.73) < 0.01 && Math.abs((23 / 60) * 100 - 38.33) < 0.01 && (24 / 60) * 100 === 40);
// 第 3 堂卡片：A 第一個是 0；B 有相鄰兩個相同；C 有變小；D 每組都加 5
const diff = (a) => a.slice(1).map((v, i) => v - a[i]);
assert.deepEqual(diff([2, 5, 5, 9]).includes(0), true);
assert(diff([3, 7, 6, 10]).some((d) => d < 0));
assert(diff([5, 10, 15, 20]).every((d) => d === 5));

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
