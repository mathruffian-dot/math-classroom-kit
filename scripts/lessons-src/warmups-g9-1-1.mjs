// 九上 1-1 的暖身例行活動（每堂課第一頁）：格式照 scripts/lessons-src/warmups.mjs（那支是共用檔，不改；這裡另外輸出 1-1 的三堂）。
// 「哪一個不一樣？」與「估一估」輪流；只用這一堂以前教過的內容。
// 執行：node scripts/lessons-src/warmups-g9-1-1.mjs → content/warmups/g9-1-1a..c.json，npm run lessons 會插在課程最前面。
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
/** 估一估：數值題（取位題不設容差，平台照數值完全相等判分）。 */
function estimate({ title, body, prompt, answer, value, steps, explanation, accept, reject, source }) {
  for (const v of accept) assert(Math.abs(v - value) < 1e-9, `${v} 應該算對`);
  for (const v of reject) assert(Math.abs(v - value) > 1e-9, `${v} 應該算錯`);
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

const xz = 5 / 13; // x:y＝5:8、y:z＝8:13 → x:z＝5:13
const warmups = {
  // 1-1(1)：先備是七年級的比與比例式
  'g9-1-1a': wodb({
    body: '四張卡片都和「比」有關。選一張和其他三張不一樣的，想好理由。',
    options: ['$2:3$', '$4:6$', '$3:2$', S`$\dfrac{2}{3}$`],
    reasons: [
      '是唯一「前項比後項小」而且已經是最簡整數比的比',
      '是唯一還沒有化成最簡整數比的',
      '是唯一比值大於 1 的（另外三個的值都是 2/3）',
      '是唯一用「一個數」（比值）寫的，不是用「：」寫的比',
    ],
    source: '暖身（自編）：哪一個不一樣（複習七年級的比、比值與最簡整數比）',
  }),
  // 1-1(2)：先備是 1-1(1) 由兩個比求連比
  'g9-1-1b': estimate({
    title: '估一估：x 大約是 z 的幾倍？',
    body: '已知 x:y＝5:8，y:z＝8:13。不用計算機，估計 x÷z 的值，四捨五入到小數點後第一位。',
    prompt: 'x÷z 四捨五入到小數點後第一位是多少？',
    answer: '0.4',
    value: 0.4,
    steps: ['y 都對應 8，可以直接合併成連比', '取出 x:z，x÷z 就是比值', '算到小數第二位，再判斷第一位要不要進位'],
    explanation: S`$x:y:z=5:8:13$，$x\div z=\dfrac{5}{13}=0.384\cdots$，四捨五入到小數點後第一位是 $0.4$。`,
    accept: [0.4],
    reject: [0.38, 0.3, 0.5, 0.385],
    source: '暖身（自編）：估一估（複習 1-1(1) 由兩個比求連比）',
  }),
  // 1-1(3)：先備是 1-1(1)、(2)
  'g9-1-1c': wodb({
    body: '四張卡片都是 x、y、z 的關係（x、y、z 都不為 0）。選一張和其他三張不一樣的，想好理由。',
    options: ['$x:y:z=2:3:4$', '$4x=3y=6z$', S`$\dfrac{x}{2}=\dfrac{y}{3}=\dfrac{z}{4}$`, '$x:y=2:3$'],
    reasons: [
      '是唯一直接寫成連比例式的',
      S`是唯一和 $x:y:z=2:3:4$ 矛盾的（$4x=3y=6z$ 表示 $x:y:z=3:4:2$）`,
      '是唯一寫成分數的（它和 A 的意思一樣）',
      '是唯一資訊不足的（和 2:3:4 不矛盾，但只知道 x:y，決定不了 z）',
    ],
    source: '暖身（自編）：哪一個不一樣（複習 1-1(2) 連比例式與由等式求比）',
  }),
};

// 核對數值理由
assert.equal(Math.round(xz * 10) / 10, 0.4);
assert(xz < 0.4 && xz > 0.35);
// 1-1(3) 卡片 B：4x＝3y＝6z 時 x:y:z＝3:4:2（x＝3r、y＝4r、z＝2r 代入都是 12r）
assert.equal(4 * 3, 3 * 4);
assert.equal(3 * 4, 6 * 2);

await mkdir(join(root, 'content/warmups'), { recursive: true });
for (const [id, slide] of Object.entries(warmups)) {
  await writeFile(join(root, 'content/warmups', `${id}.json`), JSON.stringify({ slides: [slide] }, null, 2) + '\n');
  console.log(`✓ content/warmups/${id}.json（${slide.eyebrow}）`);
}
