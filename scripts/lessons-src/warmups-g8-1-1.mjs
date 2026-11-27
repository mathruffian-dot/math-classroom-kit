// 八上 1-1 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 1-1 的四堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 執行：node scripts/lessons-src/warmups-g8-1-1.mjs → content/warmups/g8-1-1a..d.json，npm run lessons 會插在課程最前面。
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
/** 估一估：數值題；value 是正確值。取位題不設自訂容差（平台照數值完全相等判分）。（同 warmups.mjs） */
function estimate({ title, body, prompt, answer, value, steps, explanation, accept, reject, source }) {
  for (const x of accept) assert(Math.abs(x - value) <= 1e-9, `${x} 應該算對`);
  for (const x of reject) assert(Math.abs(x - value) > 1e-9, `${x} 應該算錯`);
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
  // 1-1(1)：先備是七年級分配律
  'g8-1-1a': wodb({
    body: '四張卡片都是算式。選一張和其他三張不一樣的，想好理由。',
    options: [S`$4\times25$`, S`$4\times(20+5)$`, S`$4\times20+4\times5$`, S`$4\times20+5$`],
    reasons: ['是唯一沒有加號的（只有一個乘法）', '是唯一有括號的', '是唯一有兩個乘法的（分配律拆開以後的樣子）', S`是唯一值不是 $100$ 的（$80+5=85$）`],
    source: '暖身（自編）：哪一個不一樣（複習七年級分配律）',
  }),
  // 1-1(2)：先備是 1-1(1) 分配律
  'g8-1-1b': estimate({
    title: S`估一估：$(10.3)^2$ 大約是多少？`,
    body: '不用計算機，想一想 10.3×10.3 比 100 多多少，四捨五入到整數。',
    prompt: '(10.3)² 四捨五入到整數是多少？',
    answer: '106',
    value: 106,
    steps: ['10²＝100，11²＝121：答案在 100 和 121 之間', '把 10.3×10.3 寫成 (10＋0.3)(10＋0.3)，用上一堂的分配律', '四項裡哪一項很小？'],
    explanation: S`$(10+0.3)(10+0.3)=100+3+3+0.09=106.09$，四捨五入是 $106$。中間有兩個 $3$（$10\times0.3$ 和 $0.3\times10$），今天的和的平方公式就是在說這件事。`,
    accept: [106],
    reject: [100, 103, 109, 106.09, 121],
    source: '暖身（自編）：估一估（複習 1-1(1) 分配律，預告和的平方）',
  }),
  // 1-1(3)：先備是 1-1(2) 和的平方
  'g8-1-1c': wodb({
    body: '四張卡片都是算式。選一張和其他三張不一樣的，想好理由。',
    options: [S`$(20+3)^2$`, S`$20^2+3^2$`, S`$20^2+2\times20\times3+3^2$`, S`$23\times23$`],
    reasons: ['是唯一有括號的（和的平方的寫法）', S`是唯一值不一樣的（$400+9=409$，其他三張都是 $529$）`, '是唯一有三項相加的', '是唯一沒有平方符號的'],
    source: '暖身（自編）：哪一個不一樣（複習 1-1(2) 和的平方）',
  }),
  // 1-1(4)：先備是 1-1(1)～(3)
  'g8-1-1d': estimate({
    title: S`估一估：$(9.9)^2$ 大約是多少？`,
    body: '不用計算機，想一想 9.9×9.9 比 100 少多少，四捨五入到整數。',
    prompt: '(9.9)² 四捨五入到整數是多少？',
    answer: '98',
    value: 98,
    steps: ['9.9 比 10 少一點點：答案比 100 小', '把 9.9 寫成 10－0.1，用差的平方公式', '最後一項很小，會影響四捨五入嗎？'],
    explanation: S`$(10-0.1)^2=100-2+0.01=98.01$，四捨五入是 $98$。今天要學第三個乘法公式。`,
    accept: [98],
    reject: [99, 100, 97, 98.01, 99.8],
    source: '暖身（自編）：估一估（複習 1-1(3) 差的平方）',
  }),
};

// 核對數值理由
assert.equal(4 * 25, 100);
assert.equal(4 * (20 + 5), 100);
assert.equal(4 * 20 + 4 * 5, 100);
assert.equal(4 * 20 + 5, 85);
assert(Math.abs(10.3 * 10.3 - 106.09) < 1e-9 && Math.round(10.3 * 10.3) === 106);
assert.equal((20 + 3) ** 2, 529);
assert.equal(20 ** 2 + 2 * 20 * 3 + 3 ** 2, 529);
assert.equal(23 * 23, 529);
assert.equal(20 ** 2 + 3 ** 2, 409);
assert(Math.abs(9.9 * 9.9 - 98.01) < 1e-9 && Math.round(9.9 * 9.9) === 98);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
