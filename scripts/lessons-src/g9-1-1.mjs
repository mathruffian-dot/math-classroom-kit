// 九上 1-1 連比例：由 agent 依九上課本（學用）與教用版紅字答案製作的 3 堂課。
// 九上沒有備課用書，分堂依課本兩個主題與例題自訂（見 docs/REVIEW-2026-11-26-g9-1-1.md）：
//   (1) p.6–10 連比、運算性質、例 1、例 2；(2) p.11–13 例 3、連比例式、猜猜我是誰、例 4、動動腦；(3) p.14–19 例 5、例 6、例 7、自我評量。
// 來源清單：content/sources/g9-1-1-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-1-1.mjs
//   → content/lessons/g9-1-1a..c.json、scripts/lessons-src/g9-1-1-checks.json（每一格數值答案的驗算規格，由 g9-1-1-check.py 用 SymPy 核算）。
// 判分：numeric 只比數值。連比的答案一律「化成最簡整數比後依序填三格」；完整過程寫在課本上（notes 提醒老師巡視紙筆）。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as G from './viz-g9-1-1.mjs';

const S = String.raw;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g9-1-1/${file}.png`, alt });
const srcDemo = (p, what = '隨堂練習') => `課本原題：1-1 p.${p} ${what}（改為數值填空）；左圖示範的數字為自編`;

/* ───────────── 答案核算：每一格都帶驗算規格，寫進 checks 檔 ───────────── */
const checks = [];
// 比的關係寫成等於 0 的式子：u:v＝a:b → b·u−a·v；p·u＝q·v → p·u−q·v
const rel = (u, v, a, b) => `(${b})*${u}-(${a})*${v}`;
const eqp = (p, u, q, v) => `(${p})*${u}-(${q})*${v}`;
// RAT：由 eqs 解出 x、y、z 的連比，target（例如 ['2*x','3*y','4*z']）化成最簡整數比，取第 pos 項
const RAT = (eqs, target, pos) => ({ kind: 'ratio', eqs, target, pos });
// NUM：解 eqs（未知數 vars），求 expr 的值；沒有 eqs 時直接計算 expr
const NUM = (expr, eqs = [], vars = []) => ({ kind: 'num', expr, eqs, vars });
const items = (id, list) =>
  list.map(([prompt, answer, spec], i) => {
    if (!spec) throw new Error(`${id} 第 ${i + 1} 小題沒有驗算規格`);
    checks.push({ id: `${id}#${i + 1}`, answer, ...spec });
    return { prompt, answer };
  });
const num = (id, prompt, list, explanation) => ({ id, type: 'numeric', prompt, items: items(id, list), explanation });
const one = (id, prompt, answer, spec, explanation) => {
  checks.push({ id, answer, ...spec });
  return { id, type: 'numeric', prompt, answer, explanation };
};
/** 連比的三格：labels＝三格的名稱，ans＝最簡整數比，eqs／target 給核算。 */
const tri = (labels, ans, eqs, target = ['x', 'y', 'z'], tag = '') =>
  labels.map((lab, i) => [`${tag}${lab}`, String(ans[i]), RAT(eqs, target, i)]);
const rubric = (criteria, reference, graderNotes) => ({ criteria, reference, ...(graderNotes ? { graderNotes } : {}) });
// 規準的給分舉例：[向度, 分數, 作答舉例, 判斷結論是否正確（沒有判斷的寫 null）]。graderNotes 由舉例產生（給分一致），另寫進 checks 檔給 g9-1-1-rubriccheck.py。
const rubricSamples = {};
const rub = (aid, criteria, reference, samples, extra = '') => {
  rubricSamples[aid] = samples.map(([crit, score, answer, ok]) => ({ crit, score, answer, ok }));
  const notes = criteria
    .map((c) => `${c.label}（${c.id}）：` + samples.filter((x) => x[0] === c.id).map(([, sc, ans]) => `「${ans}」${sc} 分`).join('；'))
    .join('。');
  return rubric(criteria, reference, `${notes}。只重述題幹已告知的事實、只抄題目或提示的原字、只抄前面頁面已公布的算式，都給 0 分。${extra}`);
};
// 錯誤分析共用向度（老師規定：只說有錯 0、指出第一個錯步 1、再說明錯因 2）
const FIND = () => crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出錯的步驟'], [2, '指出第一個出錯的步驟，並說明出錯的原因']]);
const FIX = () => crit('fix', '更正', [[0, '沒有更正或更正錯誤'], [1, '從出錯的步驟起重寫，但後面的計算有誤'], [2, '從出錯的步驟起重寫，結果正確']]);
const CHECK = () => crit('check', '驗算', [[0, '沒有驗算'], [1, '只檢查結果的形式或大小是否合理，沒有代回題目給的條件'], [2, '把更正後的結果代回題目給的條件驗算']]);
// 規準等級會送到學生端（成功標準），只寫能力描述，不寫算式、答案或判斷結論；本題的算式與答案放 reference、graderNotes（公布前會遮蔽）。
const crit = (id, label, levels) => {
  for (const [, description] of levels)
    if (/[0-9xyzr²√＝=÷＋+−()（）:：]|不能|不可以|正確答案/.test(description)) throw new Error(`${id} 的等級描述不可含算式、答案或判斷結論：${description}`);
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
const canvas = (id, prompt, r) => ({ id, type: 'canvas', prompt, canvas: 'grid', allowPhoto: true, aiAllowed: true, rubric: r });
const reflect = (id, prompt, source, figures, notes) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  ...(figures ? { figures } : {}),
  visual: 'cards',
  notes: notes ?? '3 分以下的學生，下節課開頭用提取練習再做一次。',
  activity: { id: `${id}-q`, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
/** 半完成範例：已完成的步驟全部直接顯示（不用逐步揭示，學生端公布前也看得到），最後一行（留空）紅字。 */
const faded = (lines, size = 23) => {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, text, size: i === 0 ? size + 1 : size, color: i === n - 1 ? '#e5484d' : '#1f2a56' })),
    caption: '前面的步驟都已經寫好，最後一格（紅字）換你。',
  };
};
/** 錯誤分析：同學的每一行都直接顯示（公布前看得到），最後一行留「?」。 */
const errorLines = (lines, size = 21) => {
  const n = lines.length;
  return {
    view: { xMin: 0, xMax: 12, yMin: 0.2, yMax: n + 0.9, aspect: 'fill' },
    shapes: lines.map((text, i) => ({ type: 'text', x: 6, y: n - i, text, size: i === 0 ? size + 1 : size, color: i === n - 1 ? '#e5484d' : '#1f2a56' })),
    caption: '找出第一個出錯的步驟，在畫布上圈起來並改正。',
  };
};
const WORKED = '鷹架安排：工作範例（學生先在課本上試算，再按「下一步」逐行對照）→ 半完成範例只留關鍵的一格 → 隨堂撤除提示，先紙筆獨立完成。';
const SOLO = '鷹架安排：翻到這一頁前，先請學生在課本上獨立寫完整過程；寫完再開放 IRS，填的數只用來核對。答對不等於過程完整，請巡視或抽查紙筆（對齊表的共同量有沒有圈出來、兩個比是不是整個比同乘）。';
const lesson = (id, n, sub, description, objectives, slides) => ({
  schemaVersion: 1,
  id,
  title: `1-1 連比例（${n}）${sub}`,
  description,
  subject: '數學・九年級 1-1',
  duration: 45,
  objectives,
  slides,
});
const ASKR = '先在課本上寫過程，再把答案化成最簡正整數比，依序填入三格';

/* ───────────────────── 第 1 堂：連比與由兩個比求連比 ───────────────────── */
const lessonA = lesson(
  'g9-1-1a',
  1,
  '連比與由兩個比求連比',
  '從鮮奶盒上的營養標示認識連比與連比的運算性質，再學習把兩個比合併成三個量的連比。例題與隨堂皆附課本截圖。',
  ['能說出連比的意義，並由連比讀出任兩個量的比', '能用連比的運算性質把連比化成最簡整數比', '能由兩個比求出三個量的連比'],
  [
    {
      id: 'a-recall',
      phase: '提取練習',
      eyebrow: '先想起七年級',
      title: '比例式與最簡整數比',
      body: '先複習七年級的比例式與最簡整數比，今天三個量的比也會用到。',
      source: '課本 1-1 p.5 Are You Ready? 比例式第 (1) 題；第 2、3 小題為自編',
      interactive: V.stepsViz(
        [S`示範：$2:5=x:15$`, S`外項乘積＝內項乘積：$5x=2\times15$`, S`$5x=30$，$x=6$`],
        ['學習前哨站：比例式 a:b＝c:d', '外項 2、15；內項 5、x', '解一元一次方程式'],
        { size: 24 },
      ),
      activity: num(
        'a-recall-q',
        '暖身：直接寫出答案（分數寫成 a/b）',
        [
          [S`$3:7=x:28$，$x=$？`, '12', NUM('x', [eqp(3, 28, 7, 'x')], ['x'])],
          [S`$14:35=2:\square$，□＝？`, '5', NUM('x', [eqp(14, 'x', 35, 2)], ['x'])],
          [S`$\dfrac{2}{3}:\dfrac{1}{2}=4:\square$，□＝？`, '3', NUM('x', [S`(2/3)*x-(1/2)*4`], ['x'])],
        ],
        S`(1) $7x=3\times28=84$，$x=12$。(2) 前項 $14\div7=2$，後項也除以 $7$：$35\div7=5$。(3) 前後項同乘以 $6$：$\dfrac{2}{3}:\dfrac{1}{2}=4:3$。`,
      ),
      notes: '提取練習約 3 分鐘。教用版 p.5：(1) x＝12。第 3 題答 1/3 或 2 的同學：比的前後項要同乘以分母的公倍數 6。這兩個性質（外項乘積＝內項乘積、同乘同除）今天都會用到。',
    },
    {
      id: 'a-predict',
      phase: '預測',
      eyebrow: '先猜再動手',
      title: '每種都多加 1 杯，杯數的比會變嗎？',
      body: '一壺果汁用同樣大小的杯子，裝了蘋果汁 1 杯、柳橙汁 2 杯、水 4 杯。如果三種都再多加 1 杯，三種杯數的比和原來一樣嗎？先憑感覺選。',
      source: '自編預測（情境仿課本 1-1 p.7 隨堂的蔬果汁），預告 p.8 連比的運算性質',
      visual: 'cards',
      activity: {
        id: 'a-predict-q',
        type: 'single',
        prompt: '三種都再多加 1 杯後，杯數的比和原來一樣嗎？',
        options: ['不一樣', '一樣：每一種都加一樣多', '一樣：杯數變多，比也跟著變大', '要看杯子的大小'],
        correct: [0],
        explanation: S`原來 $1:2:4$，加 1 杯後是 $2:3:5$。$1\to2$ 是乘以 $2$，$2\to3$ 卻不是乘以 $2$，三項不是同乘同一個數，由 $1:2:4$ 變成 $2:3:5$，所以比改變了。三項要同乘或同除一個不為 $0$ 的數，比才不變。`,
      },
      notes: '這一題的答案（加一樣多，比會變）在後面各頁都沒有寫出來；看票數後再公布。選「一樣：每一種都加一樣多」的同學：把「差」和「比」混在一起。接著用比例磚看「同乘」為什麼比不變。',
    },
    {
      id: 'a-milk',
      phase: '具體操作',
      eyebrow: '比例磚',
      title: '拖拉容量：三種成分合計 48 公克',
      body: '每一格代表同樣多的公克數。拖拉鮮奶容量，讓蛋白質、脂肪、糖合計剛好 48 公克，再送出。',
      source: '自編操作，對應課本 1-1 p.7–8（鮮奶的營養成分與連比的運算性質）',
      interactive: G.milkBlocks({ target: 48 }),
      activity: {
        id: 'a-milk-q',
        type: 'manipulate',
        prompt: '拖拉鮮奶容量，讓三種成分合計剛好 48 公克，再按「送出我的操作」。',
        check: 'v==400',
        record: ['v'],
        explanation: S`$400$ 毫升：每一格 $4$ 公克，$12+16+20=48$ 公克。不管容量多少，三種成分都是 $3$、$4$、$5$ 格，重量比都等於 $3:4:5$。`,
      },
      notes: '具體操作（CRA）。操作後問：「12:16:20 和 3:4:5 有什麼關係？」引出連比的運算性質（同乘同除一個不為 0 的數）。接著回上一頁公布預測。',
    },
    {
      id: 'a-props',
      phase: '圖式連結',
      eyebrow: '連比的運算性質',
      title: '連比與連比的運算性質',
      body: '像 3:4:5 這樣表示三個（或以上）的數連續的比，叫做連比。100、300、50 毫升的鮮奶，重量的連比都一樣；按「下一步」看顏色對應。',
      source: '課本 1-1 p.7（連比的意義）、p.8（營養成分表與 Key point 連比的運算性質）；IRS 為自編',
      figures: [fig('def', '課本 p.7 連比的意義（蛋白質、脂肪、糖的重量比）'), fig('props', '課本 p.8 營養成分表與連比的運算性質')],
      interactive: V.stepsViz(
        [
          S`$3:4:5$`,
          S`$=(3\times\textcolor{#e5484d}{3}):(4\times\textcolor{#e5484d}{3}):(5\times\textcolor{#e5484d}{3})=9:12:15$`,
          S`$=(3\div\textcolor{#16824f}{2}):(4\div\textcolor{#16824f}{2}):(5\div\textcolor{#16824f}{2})=1.5:2:2.5$`,
          S`$a:b:c=(a\times m):(b\times m):(c\times m)\ (m\neq0)$`,
        ],
        ['100 毫升的重量比', '300 毫升：三項同乘以 3', '50 毫升：三項同除以 2', '連比的運算性質（同除也一樣）'],
        { size: 21 },
      ),
      activity: num(
        'a-props-q',
        '用連比的運算性質，填出 □',
        [
          [S`$2:5:6=\square:10:12$`, '4', NUM('x', [eqp(2, 10, 5, 'x')], ['x'])],
          [S`$12:8:20=3:\square:5$`, '2', NUM('x', [eqp(12, 'x', 8, 3)], ['x'])],
        ],
        S`(1) $5\to10$ 是乘以 $2$，$2\times2=4$。(2) $12\to3$ 是除以 $4$，$8\div4=2$。三項一定要同乘（同除）同一個數。`,
      ),
      notes: '強調「同一個數」「三項都要」。第 1 題答 7 的同學：把「加 5」當成規律（5→10 加 5），這是比的常見迷思。',
    },
    {
      id: 'a-juice',
      phase: '隨堂練習',
      eyebrow: 'p.7 隨堂',
      title: '連比：三個量連續的比',
      body: '由連比可以讀出任兩個量的比。課本隨堂原題；左圖用另一組數字示範。',
      source: srcDemo(7),
      figures: [fig('juice', '課本 p.7 隨堂練習（蔬果汁）')],
      interactive: V.stepsViz(
        [S`示範：綠茶 $2$ 杯、紅茶 $1$ 杯、牛奶 $4$ 杯`, S`連比 綠茶：紅茶：牛奶$=2:1:4$`, S`綠茶：牛奶$=2:4$`, S`紅茶：牛奶$=1:4$`],
        ['示範（另一組數字）', '依題目的順序寫出三個數', '取出綠茶和牛奶對應的數', '取出紅茶和牛奶對應的數'],
        { size: 23 },
      ),
      activity: num(
        'a-juice-q',
        '課本 p.7 隨堂：用同樣大小的杯子裝了 3 杯蘋果汁、2 杯鳳梨汁、5 杯胡蘿蔔汁。先在課本上寫出 (1)(2)(3)，再填數字（分數寫成 a/b）',
        [
          ['(1) 依杯數直接寫出連比 蘋果汁：鳳梨汁：胡蘿蔔汁（不約分、不擴分），鳳梨汁對應的數', '2', NUM('2')],
          ['(2) 蘋果汁與胡蘿蔔汁杯數的比，比值（前項÷後項）是多少？', '3/5', NUM('3/5')],
          ['(3) 鳳梨汁與胡蘿蔔汁杯數的比，比值是多少？', '2/5', NUM('2/5')],
        ],
        S`(1) $3:2:5$，鳳梨汁對應 $2$。(2) $3:5$，比值 $\dfrac{3}{5}$。(3) $2:5$，比值 $\dfrac{2}{5}$。`,
      ),
      notes: '教用版：(1) 3:2:5 (2) 3:5 (3) 2:5。IRS 用比值核對（比不能直接輸入）；請學生在課本上寫出比的形式。第 (2) 題答 3/2 的同學：比的順序寫反了。',
    },
    {
      id: 'a-props-practice',
      phase: '隨堂練習',
      eyebrow: 'p.8 隨堂',
      title: '換你算：□、△ 是多少？',
      body: '第 1、2 格是課本隨堂，第 3 格換數字。先找出三項同除以幾，左圖用另一組數字示範。',
      source: '課本原題：1-1 p.8 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('props-practice', '課本 p.8 隨堂練習')],
      interactive: V.stepsViz(
        [S`示範：$14:21:35=\square:\triangle:5$`, S`$35\to5$：三項同除以 $7$`, S`$=2:3:5$`, '□＝2、△＝3'],
        ['示範（另一組數字）', '從有數字的那一項看出同除以幾', '三項都除以 7', '對照位置'],
        { size: 23 },
      ),
      activity: num(
        'a-props-practice-q',
        '先在課本上寫過程，再填數字',
        [
          [S`(課本) $15:20:25=\square:\triangle:5$，□＝？`, '3', NUM('x', [eqp(15, 5, 25, 'x')], ['x'])],
          [S`(課本) $15:20:25=\square:\triangle:5$，△＝？`, '4', NUM('x', [eqp(20, 5, 25, 'x')], ['x'])],
          [S`(換數字) $18:24:42=3:\square:7$，□＝？`, '4', NUM('x', [eqp(18, 'x', 24, 3)], ['x'])],
        ],
        S`(1)(2) $25\to5$ 是除以 $5$：$15:20:25=3:4:5$，□＝$3$、△＝$4$。(3) $18\to3$ 是除以 $6$：$24\div6=4$。`,
      ),
      notes: '教用版：將連比 15:20:25 同除以 5，可得 3:4:5，□＝3、△＝4。',
    },
    {
      id: 'a-ex1',
      phase: '工作範例',
      eyebrow: '例 1 由兩個比求連比①',
      title: '共同的量對應的數相同',
      body: '先自己算，再按「下一步」對照：兩個比都有 b，而且 b 對應的數一樣，就可以直接併成連比。',
      source: '課本原題：1-1 p.9 例 1（改為數值填空）',
      figures: [fig('ex1', '課本 p.9 例 1 題目')],
      interactive: G.ratioTable({
        head: ['a', 'b', 'c'],
        rows: [
          { cells: ['2', '3', ''], step: 1 },
          { cells: ['', '3', '4'], step: 2 },
          { cells: ['2', '3', '4'], step: 3, color: '#5a3fd6' },
        ],
        rules: [1],
        hl: { col: 1, rows: [0, 1] },
        captions: ['例 1：a:b＝2:3，b:c＝3:4，求 a:b:c', '寫出 a:b＝2:3', '寫出 b:c＝3:4：兩個比的 b 都是 3', '直接併成連比：a:b:c＝2:3:4'],
      }),
      activity: num('a-ex1-q', S`先自己算例 1：$a:b=2:3$，$b:c=3:4$，$a:b:c$ 化成最簡正整數比，依序填入三格`, tri(['$a$ 的項', '$b$ 的項', '$c$ 的項'], [2, 3, 4], [rel('a', 'b', 2, 3), rel('b', 'c', 3, 4)], ['a', 'b', 'c']), S`兩個比的 $b$ 都對應 $3$，直接併成 $a:b:c=2:3:4$。`),
      notes: '工作範例。課本的表格寫法：把相同的字母對齊在同一欄，共同量那一欄塗色。',
    },
    {
      id: 'a-ex1-practice',
      phase: '隨堂練習',
      eyebrow: 'p.9 隨堂',
      title: '換你算：共同的量是 z',
      body: '課本隨堂原題。先畫出 x、y、z 的對齊表，找出兩個比共同的字母。左圖用另一組數字示範。',
      source: srcDemo(9),
      figures: [fig('ex1-practice', '課本 p.9 隨堂練習')],
      interactive: G.ratioTable({
        head: ['x', 'y', 'z'],
        rows: [
          { cells: ['5', '', '3'], step: 1 },
          { cells: ['', '4', '3'], step: 2 },
          { cells: ['5', '4', '3'], step: 3, color: '#5a3fd6' },
        ],
        rules: [1],
        hl: { col: 2, rows: [0, 1] },
        captions: ['示範：x:z＝5:3，y:z＝4:3', '寫出 x:z＝5:3（y 的位置空著）', '寫出 y:z＝4:3：z 都是 3', '併成 x:y:z＝5:4:3'],
      }),
      activity: num('a-ex1-practice-q', `課本 p.9 隨堂：$x:z=3:2$，$y:z=7:2$，求 $x:y:z$。${ASKR}`, tri(['(課本) $x$ 的項', '$y$ 的項', '$z$ 的項'], [3, 7, 2], [rel('x', 'z', 3, 2), rel('y', 'z', 7, 2)]), S`$z$ 都對應 $2$，直接併成 $x:y:z=3:7:2$。`),
      notes: '教用版：x:y:z＝3:7:2。常見錯誤：照題目順序寫成 3:2:7（把 z 放到中間）。課本原題要填滿三格，所以這一頁沒有換數字的小題（換數字題在課後檢核）。',
    },
    {
      id: 'a-align',
      phase: '具體操作',
      eyebrow: '共同量對齊',
      title: '兩個比的 x 不一樣，怎麼辦？',
      body: '已知 x:y＝3:5、x:z＝4:7。拖拉兩個倍數，讓兩列的 x 對到同一個數，而且數字盡量小，再送出。',
      source: '自編操作，對應課本 1-1 p.10 例 2（相同文字符號所對應的數不同）',
      interactive: G.alignPlay({ a: 3, b: 5, c: 4, d: 7, col: 0, o1: 1, o2: 2 }),
      activity: {
        id: 'a-align-q',
        type: 'manipulate',
        prompt: '拖拉 m、n，讓兩列的 x 一樣，而且數字盡量小，再按「送出我的操作」。',
        check: '3*m==4*n && gcd(m,n)==1',
        record: ['m', 'n'],
        explanation: S`$m=4$、$n=3$：兩列的 $x$ 都是 $12$（$3$ 和 $4$ 的最小公倍數），$x:y:z=12:20:21$。$m=8$、$n=6$ 也對齊，但數字不是最小。`,
      },
      notes: '具體操作（CRA）。送出 m＝8、n＝6 的同學：也對齊了，但化成最小公倍數比較好算。追問：為什麼兩個比可以各自乘不同的數？（每一個比自己的前後項同乘，比不變。）',
    },
    {
      id: 'a-ex2',
      phase: '工作範例',
      eyebrow: '例 2 由兩個比求連比②',
      title: '共同的量化成公倍數',
      body: '先自己算，再按「下一步」對照：x 在兩個比裡對應的數不同，要先讓它們一樣。',
      source: '課本原題：1-1 p.10 例 2（改為數值填空）',
      figures: [fig('ex2', '課本 p.10 例 2 題目')],
      interactive: G.ratioTable({
        head: ['x', 'y', 'z'],
        rows: [
          { cells: ['4', '5', ''], step: 1 },
          { cells: ['6', '', '7'], step: 1 },
          { cells: [S`$(4\times3)$`, S`$(5\times3)$`, ''], step: 2, color: '#2f80ed' },
          { cells: [S`$(6\times2)$`, '', S`$(7\times2)$`], step: 2, color: '#e5484d' },
          { cells: ['12', '15', '14'], step: 3, color: '#5a3fd6' },
        ],
        rules: [1, 3],
        hl: { col: 0, rows: [0, 1] },
        captions: ['例 2：x:y＝4:5，x:z＝6:7', 'x 對應 4 和 6，不一樣', '化成公倍數 12：第一個比×3，第二個比×2', '併成連比：x:y:z＝12:15:14'],
        size: 20,
      }),
      activity: num('a-ex2-q', S`先自己算例 2：$x:y=4:5$，$x:z=6:7$，$x:y:z$ 化成最簡正整數比，依序填入三格`, tri(['$x$ 的項', '$y$ 的項', '$z$ 的項'], [12, 15, 14], [rel('x', 'y', 4, 5), rel('x', 'z', 6, 7)]), S`$x$ 化成 $4$ 和 $6$ 的公倍數 $12$：$x:y=12:15$，$x:z=12:14$，所以 $x:y:z=12:15:14$。`),
      notes: '工作範例。常見錯誤：只把 x 改成 12，y、z 沒有跟著乘（12:5:7）。',
    },
    {
      id: 'a-ex2-faded',
      phase: '半完成範例',
      eyebrow: '只剩最後一格',
      title: '對齊後，z 是多少？',
      body: 'x:y＝2:3，x:z＝3:5。前面的步驟已經寫好，最後一格換你。',
      source: '自編半完成範例，對應課本 1-1 p.10 例 2',
      interactive: faded([S`$x:y=2:3$，$x:z=3:5$`, S`$x$ 化成 $2$ 和 $3$ 的公倍數 $6$`, S`$x:y=(2\times3):(3\times3)=6:9$`, S`$x:y:z=6:9:\ ?$`]),
      activity: one('a-ex2-faded-q', S`$x:y=2:3$，$x:z=3:5$，$x:y:z=6:9:\square$，□＝？`, '10', RAT([rel('x', 'y', 2, 3), rel('x', 'z', 3, 5)], ['x', 'y', 'z'], 2), S`$x:z=(3\times2):(5\times2)=6:10$，所以 $x:y:z=6:9:10$。`),
      notes: '半完成範例（fading）。答 5 的同學：x:z 的後項沒有跟著乘以 2。',
    },
    {
      id: 'a-ex2-practice',
      phase: '隨堂練習',
      eyebrow: 'p.10 隨堂',
      title: '換你算：共同的量是 y',
      body: '課本隨堂原題。共同的字母是 y，先化成公倍數。左圖用另一組數字示範。',
      source: srcDemo(10),
      figures: [fig('ex2-practice', '課本 p.10 隨堂練習')],
      interactive: G.ratioTable({
        head: ['x', 'y', 'z'],
        rows: [
          { cells: ['2', '5', ''], step: 1 },
          { cells: ['', '3', '4'], step: 1 },
          { cells: [S`$(2\times3)$`, S`$(5\times3)$`, ''], step: 2, color: '#2f80ed' },
          { cells: ['', S`$(3\times5)$`, S`$(4\times5)$`], step: 2, color: '#e5484d' },
          { cells: ['6', '15', '20'], step: 3, color: '#5a3fd6' },
        ],
        rules: [1, 3],
        hl: { col: 1, rows: [0, 1] },
        captions: ['示範：x:y＝2:5，y:z＝3:4', 'y 對應 5 和 3', '化成公倍數 15', '併成 x:y:z＝6:15:20'],
        size: 20,
      }),
      activity: num('a-ex2-practice-q', `課本 p.10 隨堂：$x:y=3:4$，$y:z=2:7$，求 $x:y:z$。${ASKR}`, tri(['(課本) $x$ 的項', '$y$ 的項', '$z$ 的項'], [3, 4, 14], [rel('x', 'y', 3, 4), rel('y', 'z', 2, 7)]), S`$y$ 對應 $4$ 和 $2$，化成公倍數 $4$：$x:y=3:4$，$y:z=(2\times2):(7\times2)=4:14$，所以 $x:y:z=3:4:14$。`),
      notes: '教用版：x:y:z＝3:4:14。常見錯誤：只把 y 改成 4、z 沒有跟著乘（3:4:7）；y 化成 8（不是最小公倍數）得 6:8:28，要再化成最簡整數比。',
    },
    {
      id: 'a-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '小明合併的連比',
      body: '小明把 x:y＝3:4、y:z＝6:5 合併成連比。在畫布圈出第一個錯誤、更正並說明，也可以拍照。',
      source: '自編錯誤分析，對應課本 1-1 p.10 例 2 與隨堂',
      interactive: errorLines([
        S`小明：$x:y=3:4$，$y:z=6:5$`,
        S`$y$ 化成 $4$ 和 $6$ 的公倍數 $12$`,
        S`$x:y=3:12$，$y:z=12:10$`,
        S`$x:y:z=3:12:10$`,
        S`更正：$x:y:z=\ ?$`,
      ]),
      activity: canvas(
        'a-error-q',
        '小明：x:y＝3:4，y:z＝6:5；y 化成 12，x:y＝3:12，y:z＝12:10，所以 x:y:z＝3:12:10。① 圈出第一個出錯的步驟並說明原因 ② 從出錯的步驟起重寫 ③ 把結果代回題目的兩個比驗算',

        rub(
          'a-error-q',
          [FIND(), FIX(), CHECK()],
          '第一個錯誤是「x:y＝3:12」：x:y＝3:4 化成 y＝12 時，只把後項乘以 3，前項 3 沒有跟著乘，應該是 x:y＝(3×3):(4×3)＝9:12。y:z＝(6×2):(5×2)＝12:10 正確。所以 x:y:z＝9:12:10。驗算：9:12＝3:4、12:10＝6:5。',
          [
            ['find', 0, '小明算錯了', null],
            ['find', 1, '圈出 x:y＝3:12 這一行', null],
            ['find', 2, '圈出 x:y＝3:12，3:4 的前項 3 也要乘以 3，比才不會變', null],
            ['fix', 0, 'x:y:z＝3:12:10', null],
            ['fix', 1, 'x:y＝9:12，所以 x:y:z＝9:12:5', null],
            ['fix', 2, 'x:y 要整個乘以 3 得 9:12，x:y:z＝9:12:10', null],
            ['check', 0, '答案是 9:12:10', null],
            ['check', 1, '9、12、10 的最大公因數是 1，所以已經是最簡整數比', null],
            ['check', 2, '9:12＝3:4，12:10＝6:5，和題目的兩個比相同', null],
          ],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。這是最常見的錯誤：只改共同量那一項。',
    },
    {
      id: 'a-exit',
      phase: '出場券',
      eyebrow: '用自己的話說',
      title: '兩個比怎麼合併成連比？',
      body: '用一兩句話說明兩種情形的做法，各舉一個自己的例子，並選一例驗算。',
      source: '自編出場券，對應課本 1-1 p.9–10',
      visual: 'steps',
      bullets: ['兩個比共同的是哪一個量？', '共同量對應的數一樣時怎麼做？不一樣時呢？', '怎麼檢查合併的結果？'],
      activity: {
        id: 'a-exit-q',
        type: 'short',
        prompt: '已知 x:y 和 y:z，要怎麼求出 x:y:z？請說明兩種情形（y 對應的數相同、不相同）的做法，各舉一個自己的例子，並選其中一例說明怎麼驗算。',
        aiAllowed: true,
        rubric: rub(
          'a-exit-q',
          [
            crit('steps', '說明做法', [[0, '沒有說明，或只抄題目、提示或前面頁面的句子'], [1, '用自己的例子說清楚其中一種情形的做法'], [2, '兩種情形都說清楚，各舉一個自己的例子']]),
            crit('check', '檢查方法', [[0, '沒有說明，或只說要檢查'], [1, '指出要和題目哪兩個比比對，但沒有完成比對'], [2, '用自己的例子完成比對驗算']]),
          ],
          '相同時直接併成連比，例：x:y＝1:3、y:z＝3:2，y 都是 3，x:y:z＝1:3:2。不相同時，把共同量對應的兩個數化成公倍數，兩個比各自整個同乘一個數（比不變），再併成連比並化成最簡整數比，例：x:y＝5:2、y:z＝3:7，y 化成 6，x:y＝15:6、y:z＝6:14，x:y:z＝15:6:14。驗算：從 15:6:14 取出 15:6＝5:2、6:14＝3:7，和題目的兩個比相同。',
          [
            ['steps', 0, '先看共同的量對應的數一樣不一樣', null],
            ['steps', 0, 'x 化成公倍數 12：第一個比×3，第二個比×2', null],
            ['steps', 1, '例如 x:y＝5:2、y:z＝3:7，y 化成 6，兩個比各乘 3 和 2，得 15:6:14', null],
            ['steps', 2, 'x:y＝1:3、y:z＝3:2 時 y 一樣直接併成 1:3:2；x:y＝5:2、y:z＝3:7 時 y 化成 6，各乘 3 和 2，得 15:6:14', null],
            ['check', 0, '要記得檢查', null],
            ['check', 0, '算完要代回去看看對不對', null],
            ['check', 1, '要從連比取出 x:y 和 y:z，跟題目的兩個比比較', null],
            ['check', 2, '從 15:6:14 取出 15:6＝5:2、6:14＝3:7，和題目的比相同', null],
          ],
          '例子不能是課本例題、隨堂或這一堂投影片上用過的數字。',
        ),
      },
    },
    reflect('a-reflect', '我能說出連比的意義、用運算性質化簡連比，並由兩個比求連比', '自編自評，對應課本 1-1 p.6–10'),
  ],
);

/* ───────────────────── 第 2 堂：由兩數關係求連比、連比例式 ───────────────────── */
const lessonB = lesson(
  'g9-1-1b',
  2,
  '由兩數關係求連比、連比例式',
  '由兩數之間的等式寫出比，再合併成連比；認識連比例式的寫法與運算性質，並由連比例式求未知數。例題與隨堂皆附課本截圖。',
  ['能由兩數的等式關係寫出兩數的比，並求出三個量的連比', '能說出連比例式的意義與運算性質', '能由連比例式求出未知數'],
  [
    {
      id: 'b-recall',
      phase: '提取練習',
      eyebrow: '先想起上一堂',
      title: '比例式與合併兩個比',
      body: '先複習比例式「外項乘積＝內項乘積」，以及上一堂合併兩個比的方法。',
      source: '課本 1-1 p.11 學習時光機（比例式）；三小題為自編',
      interactive: V.stepsViz([S`示範：$x:y=4:9$`, S`外項乘積＝內項乘積：$9x=4y$`], ['比例式的外項是 x、9，內項是 y、4', '寫成等式'], { size: 25 }),
      activity: num(
        'b-recall-q',
        '暖身：直接寫出 □ 裡的數字',
        [
          [S`若 $x:y=7:3$，則 $3x=\square y$`, '7', NUM('3*x/y', [rel('x', 'y', 7, 3)], ['x'])],
          [S`$x:y=2:5$，$y:z=5:3$，$x:y:z=2:5:\square$`, '3', RAT([rel('x', 'y', 2, 5), rel('y', 'z', 5, 3)], ['x', 'y', 'z'], 2)],
          [S`$x:y=4:5$，$y:z=2:3$，$x:y:z=8:10:\square$`, '15', RAT([rel('x', 'y', 4, 5), rel('y', 'z', 2, 3)], ['x', 'y', 'z'], 2)],
        ],
        S`(1) 外項乘積＝內項乘積：$x\times3=y\times7$，$3x=7y$。(2) $y$ 都是 $5$，直接併成 $2:5:3$。(3) $y$ 化成 $10$：$y:z=(2\times5):(3\times5)=10:15$。`,
      ),
      notes: '提取練習約 3 分鐘。第 1 題答 2 的同學：把比的數照抄到係數上，這正是今天例 3 要釐清的地方。',
    },
    {
      id: 'b-predict',
      phase: '預測',
      eyebrow: '先猜再動手',
      title: '3x＝5y，x:y 是多少？',
      body: '已知 3x＝5y（x、y 都不為 0）。先不要算，憑感覺選一個，下一頁用長條拉拉看。',
      source: '自編預測，預告課本 1-1 p.11 例 3',
      visual: 'cards',
      activity: {
        id: 'b-predict-q',
        type: 'single',
        prompt: '已知 3x＝5y，x:y 是多少？',
        options: ['$5:3$', '$3:5$', '$1:1$', '條件不夠，無法判斷'],
        correct: [0],
        explanation: S`$x=5$、$y=3$ 時 $3x=15=5y$，所以 $x:y=5:3$。外項乘積＝內項乘積：$x:y=5:3$ 寫成 $3x=5y$。`,
      },
      notes: '下一頁用長條驗證（操作：看票數後口頭報各選項的人數，不要按「公布結果」，翻到下一頁操作完再回來公布）。多數學生會直覺選 3:5（照抄係數）。',
    },
    {
      id: 'b-bars',
      phase: '具體操作',
      eyebrow: '拉長條',
      title: '3 段 x 和 2 段 y 一樣長',
      body: '拖拉 x、y，讓上面 3 段 x 和下面 2 段 y 一樣長（3x＝2y），再送出。觀察這時 x 和 y 誰大。',
      source: '自編操作，對應課本 1-1 p.11 例 3',
      interactive: G.eqBars({ p: 3, q: 2 }),
      activity: {
        id: 'b-bars-q',
        type: 'manipulate',
        prompt: '拖拉 x、y，讓 3x＝2y（兩條一樣長），再按「送出我的操作」。',
        check: '3*x==2*y',
        record: ['x', 'y'],
        explanation: S`例如 $x=2$、$y=3$ 或 $x=4$、$y=6$：$x:y=2:3$。係數大的那一個數反而比較小：$3x=2y$ 時 $x:y=2:3$（係數交叉）。`,
      },
      notes: '具體操作（CRA）。全班送出的組合可能不同（2,3）（4,6）（6,9），比都是 2:3。操作完回上一頁公布預測。',
    },
    {
      id: 'b-ex3',
      phase: '工作範例',
      eyebrow: '例 3 由兩數關係求連比',
      title: '先寫出兩個比，再合併',
      body: '先自己算，再按「下一步」對照：由 2x＝3y、4y＝5z 各寫出一個比，y 對應的數不同，化成公倍數。',
      source: '課本原題：1-1 p.11 例 3（改為數值填空）',
      figures: [fig('ex3', '課本 p.11 例 3 題目')],
      interactive: G.ratioTable({
        pre: [
          { text: S`例 3：$2x=3y$，$4y=5z$，求 $x:y:z$`, step: 0 },
          { text: S`由 $2x=3y$，得 $x:y=3:2$`, step: 1 },
          { text: S`由 $4y=5z$，得 $y:z=5:4$`, step: 2 },
        ],
        head: ['x', 'y', 'z'],
        headStep: 3,
        rows: [
          { cells: ['3', '2', ''], step: 3 },
          { cells: ['', '5', '4'], step: 3 },
          { cells: [S`$(3\times5)$`, S`$(2\times5)$`, ''], step: 4, color: '#2f80ed' },
          { cells: ['', S`$(5\times2)$`, S`$(4\times2)$`], step: 4, color: '#e5484d' },
          { cells: ['15', '10', '8'], step: 5, color: '#5a3fd6' },
        ],
        rules: [1, 3],
        hl: { col: 1, rows: [0, 1] },
        captions: ['例 3：2x＝3y、4y＝5z，求 x:y:z', '(1) 外項乘積＝內項乘積', '(2) 同樣寫出 y:z', '(3) 寫成對齊表：y 對應 2 和 5', 'y 化成公倍數 10', 'x:y:z＝15:10:8'],
        size: 19,
      }),
      activity: num('b-ex3-q', S`先自己算例 3 (3)：$x$、$y$、$z$ 都不為 $0$，$2x=3y$、$4y=5z$，$x:y:z$ 化成最簡正整數比，依序填入三格`, tri(['$x$ 的項', '$y$ 的項', '$z$ 的項'], [15, 10, 8], [eqp(2, 'x', 3, 'y'), eqp(4, 'y', 5, 'z')]), S`(1) $x:y=3:2$ (2) $y:z=5:4$ (3) $y$ 化成 $10$：$x:y=15:10$，$y:z=10:8$，所以 $x:y:z=15:10:8$。課本 Hint 也可以用 $x=\dfrac{3}{2}y$、$z=\dfrac{4}{5}y$ 代入。`),
      notes: '工作範例。課本 Hint 的另解：x＝(3/2)y、z＝(4/5)y，x:y:z＝3/2:1:4/5＝15:10:8，可讓程度好的學生比較。',
    },
    {
      id: 'b-ex3-faded',
      phase: '半完成範例',
      eyebrow: '只剩最後一格',
      title: '合併後，z 是多少？',
      body: '5x＝2y、3y＝4z（x、y、z 都不為 0）。前面的步驟已經寫好，最後一格換你。',
      source: '自編半完成範例，對應課本 1-1 p.11 例 3',
      interactive: faded([S`$5x=2y$，$3y=4z$`, S`$x:y=2:5$，$y:z=4:3$`, S`$y$ 化成 $5$ 和 $4$ 的公倍數 $20$`, S`$x:y:z=8:20:\ ?$`]),
      activity: one('b-ex3-faded-q', S`$x$、$y$、$z$ 都不為 $0$，$5x=2y$，$3y=4z$，$x:y:z=8:20:\square$，□＝？`, '15', RAT([eqp(5, 'x', 2, 'y'), eqp(3, 'y', 4, 'z')], ['x', 'y', 'z'], 2), S`$y:z=(4\times5):(3\times5)=20:15$，所以 $x:y:z=8:20:15$。`),
      notes: '半完成範例（fading）。答 3 的同學：y:z 的後項沒有跟著乘以 5。',
    },
    {
      id: 'b-ex3-practice',
      phase: '隨堂練習',
      eyebrow: 'p.11 隨堂',
      title: '換你算：由兩個等式求連比',
      body: '課本隨堂原題。先由兩個等式各寫出一個比，再合併。左圖用另一組數字示範。',
      source: srcDemo(11),
      figures: [fig('ex3-practice', '課本 p.11 隨堂練習')],
      interactive: G.ratioTable({
        pre: [
          { text: S`示範：$4x=3z$，$2y=5z$，求 $x:y:z$`, step: 0 },
          { text: S`由 $4x=3z$，得 $x:z=3:4$`, step: 1 },
          { text: S`由 $2y=5z$，得 $y:z=5:2$`, step: 2 },
        ],
        head: ['x', 'y', 'z'],
        headStep: 3,
        rows: [
          { cells: ['3', '', '4'], step: 3 },
          { cells: ['', '5', '2'], step: 3 },
          { cells: ['3', '', '4'], step: 4, color: '#2f80ed' },
          { cells: ['', S`$(5\times2)$`, S`$(2\times2)$`], step: 4, color: '#e5484d' },
          { cells: ['3', '10', '4'], step: 5, color: '#5a3fd6' },
        ],
        rules: [1, 3],
        hl: { col: 2, rows: [0, 1] },
        captions: ['示範（另一組數字）', '外項乘積＝內項乘積', '同樣寫出 y:z', '寫成對齊表：z 對應 4 和 2', 'z 化成公倍數 4', 'x:y:z＝3:10:4'],
        size: 19,
      }),
      activity: num('b-ex3-practice-q', `課本 p.11 隨堂：$x$、$y$、$z$ 都不為 $0$，$9x=2z$，$6y=5z$，求 $x:y:z$。${ASKR}`, tri(['(課本) $x$ 的項', '$y$ 的項', '$z$ 的項'], [4, 15, 18], [eqp(9, 'x', 2, 'z'), eqp(6, 'y', 5, 'z')]), S`由 $9x=2z$ 得 $x:z=2:9$，由 $6y=5z$ 得 $y:z=5:6$；$z$ 化成 $18$：$x:z=4:18$，$y:z=15:18$，所以 $x:y:z=4:15:18$。`),
      notes: '教用版：x:z＝2:9，y:z＝5:6，x:y:z＝4:15:18。常見錯誤：x:z 寫成 9:2（照抄係數）。',
    },
    {
      id: 'b-def',
      phase: '圖式連結',
      eyebrow: '連比例式',
      title: 'x:y:z＝3:4:5 這樣的式子',
      body: '鮮奶喝掉一部分，含蛋白質 x、脂肪 y、糖 z 公克，x:y:z＝3:4:5 叫做連比例式。按「下一步」看它可以怎麼改寫。',
      source: '課本 1-1 p.12（連比例式的意義與 Key point 運算性質）；IRS 為自編',
      figures: [fig('def2', '課本 p.12 連比例式的運算性質')],
      interactive: V.stepsViz(
        [S`$x:y:z=3:4:5$`, S`$\dfrac{x}{3}=\dfrac{y}{4}=\dfrac{z}{5}$`, S`設 $\dfrac{x}{3}=\dfrac{y}{4}=\dfrac{z}{5}=r\ (r\neq0)$`, S`$x=3r$，$y=4r$，$z=5r$`],
        ['連比例式', '由 x:y＝3:4 得 x/3＝y/4，再接上 z', '三個分數都等於同一個 r', '每一個量都可以用 r 表示'],
        { size: 23 },
      ),
      activity: num(
        'b-def-q',
        S`$x:y:z=3:4:5$，設 $x=3r$、$y=4r$、$z=5r$`,
        [
          [S`若 $x=12$，$r=$？`, '4', NUM('r', ['3*r-12'], ['r'])],
          [S`若 $x=12$，$z=$？`, '20', NUM('5*r', ['3*r-12'], ['r'])],
          [S`換一個條件：若 $x+y=21$，$r=$？`, '3', NUM('r', ['3*r+4*r-21'], ['r'])],
        ],
        S`$3r=12$，$r=4$，$z=5r=20$。若 $x+y=21$：$3r+4r=7r=21$，$r=3$（兩個量的和也能用 r 列出一元一次方程式）。`,
      ),
      notes: '連比例式與上一堂的「連比」：連比是三個數的比；連比例式是 x:y:z＝a:b:c 這種含未知數的等式。強調 r≠0，以及 x、y、z 只知道比，不知道真正的值。',
    },
    {
      id: 'b-game',
      phase: '交錯練習',
      eyebrow: '數學好好玩',
      title: '猜猜我是誰',
      body: '若 x:y:z＝2:3:4，下面六張課本卡片的式子哪些一定正確？全部選起來，用「卡片上的字母」（不是作答按鈕的編號）拼出一種動物。',
      source: '課本原題：1-1 p.12 數學好好玩「猜猜我是誰」（改為複選）',
      figures: [fig('game', '課本 p.12 數學好好玩 猜猜我是誰')],
      activity: {
        id: 'b-game-q',
        type: 'multiple',
        prompt: '若 x:y:z＝2:3:4，哪些卡片的式子正確？（可以複選；拼字用卡片上的字母）',
        options: ['課本卡片 A：$x:2=y:3$', S`課本卡片 B：$\dfrac{x}{2}=\dfrac{y}{3}=\dfrac{z}{4}$`, '課本卡片 C：$2z=3y$', S`課本卡片 E：可設 $x=2r$、$y=3r$、$z=4r$（$r\neq0$）`, '課本卡片 R：$x:z=1:2$', '課本卡片 T：$2x=3y=4z$'],
        correct: [0, 1, 3, 4],
        explanation: S`設 $x=2r$、$y=3r$、$z=4r$ 代入檢查：A、B、E 成立；R：$x:z=2:4=1:2$ 成立；C：$2z=8r$、$3y=9r$ 不相等；T：$4r$、$9r$、$16r$ 不相等。正確的是 B、E、A、R，拼成 BEAR（熊）。`,
      },
      notes: '教用版答案 BEAR（熊）。全班統計看 C、T 選的人數：選 T 的同學把連比的數照抄成係數，下一頁動動腦再釐清。',
    },
    {
      id: 'b-ex4',
      phase: '工作範例',
      eyebrow: '例 4 連比例式的運算',
      title: '3:x:y＝2:3:5，求 x、y',
      body: '先自己算，再按「下一步」對照：從連比例式取出對應的兩項，寫成比例式。',
      source: '課本原題：1-1 p.13 例 4（改為數值填空）',
      figures: [fig('ex4', '課本 p.13 例 4 題目')],
      interactive: V.stepsViz(
        [S`$3:x:y=2:3:5$`, S`$3:x=2:3$，$3:y=2:5$`, S`$2x=9$，$2y=15$`, S`$x=\dfrac{9}{2}$，$y=\dfrac{15}{2}$`],
        ['例 4', '取出對應的兩項（第 1、2 項；第 1、3 項）', '外項乘積＝內項乘積', '解出 x、y'],
        { size: 24 },
      ),
      activity: num(
        'b-ex4-q',
        '先自己算例 4：3:x:y＝2:3:5，求 x、y（分數寫成 a/b）',
        [
          ['$x=$？', '9/2', NUM('x', [eqp(3, 3, 2, 'x')], ['x'])],
          ['$y=$？', '15/2', NUM('y', [eqp(3, 5, 2, 'y')], ['y'])],
        ],
        S`$3:x=2:3$，$2x=9$，$x=\dfrac{9}{2}$；$3:y=2:5$，$2y=15$，$y=\dfrac{15}{2}$。課本 Hint：$\dfrac{3}{2}=\dfrac{x}{3}=\dfrac{y}{5}$。`,
      ),
      notes: '工作範例。課本 Hint 用連比例式的運算性質 3/2＝x/3＝y/5。',
    },
    {
      id: 'b-ex4-practice',
      phase: '隨堂練習',
      eyebrow: 'p.13 隨堂',
      title: '換你算：已知一個量，求另一個量',
      body: '第 1、2 格是課本隨堂，第 3 格換數字。先在課本上寫比例式，左圖用另一組數字示範。',
      source: '課本原題：1-1 p.13 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('ex4-practice', '課本 p.13 隨堂練習')],
      interactive: V.stepsViz(
        [S`示範：$x:y:z=2:5:4$，若 $y=10$，$x=$？`, S`$x:10=2:5$`, S`$5x=20$`, S`$x=4$`],
        ['示範（另一組數字）', '取出 x:y 寫成比例式', '外項乘積＝內項乘積', '解出 x'],
        { size: 23 },
      ),
      activity: num(
        'b-ex4-practice-q',
        S`$x:y:z=1:2:4$（第 3 格另給連比）。先寫比例式，再填答案（分數寫成 a/b）`,
        [
          [S`(課本 1) 若 $z=6$，$x=$？`, '3/2', NUM('x', [eqp(4, 'x', 1, 6)], ['x'])],
          [S`(課本 2) 若 $z=14$，$y=$？`, '7', NUM('y', [eqp(4, 'y', 2, 14)], ['y'])],
          [S`(換數字) $x:y:z=2:3:6$，若 $y=9$，$z=$？`, '18', NUM('z', [eqp(3, 'z', 6, 9)], ['z'])],
        ],
        S`(1) $x:6=1:4$，$4x=6$，$x=\dfrac{3}{2}$。(2) $y:14=2:4$，$4y=28$，$y=7$。(3) $z:9=6:3$，$3z=54$，$z=18$。`,
      ),
      notes: '教用版：(1) x:6＝1:4，4x＝6，x＝3/2 (2) y:14＝2:4，4y＝28，y＝7。',
    },
    {
      id: 'b-think',
      phase: '圖式連結',
      eyebrow: '動動腦',
      title: '設 r 代入，比一比三個式子',
      body: '課本動動腦：x:y:z＝2:3:5，那麼能不能得到 5x＝3y＝2z？先設 x＝2r、y＝3r、z＝5r 代入算算看，再下判斷。',
      source: '課本原題：1-1 p.13 動動腦（改為代入計算的數值填空）',
      figures: [fig('think', '課本 p.13 動動腦')],
      interactive: V.stepsViz(
        [S`$x:y:z=2:3:5$`, S`設 $x=2r$、$y=3r$、$z=5r$（$r\neq0$）`, S`$5x=\square r$，$3y=\triangle r$，$2z=\bigcirc r$`, S`$5x=10r$，$3y=9r$，$2z=10r$`, S`$10r\neq9r$：三個式子不會都相等`],
        ['動動腦', '連比例式的運算性質', '代入三個式子，比較 □、△、○', '代入的結果', '下結論'],
        { size: 23 },
      ),
      activity: num(
        'b-think-q',
        'x:y:z＝2:3:5，設 x＝2r、y＝3r、z＝5r 代入，填出 □、△、○，再判斷能不能得到 5x＝3y＝2z',
        [
          [S`$5x=\square r$，□＝？`, '10', NUM('5*x/r', ['x-2*r'], ['x'])],
          [S`$3y=\triangle r$，△＝？`, '9', NUM('3*y/r', ['y-3*r'], ['y'])],
          [S`$2z=\bigcirc r$，○＝？`, '10', NUM('2*z/r', ['z-5*r'], ['z'])],
        ],
        S`$5x=10r$、$3y=9r$、$2z=10r$，$10r\neq9r$，所以不能得到 $5x=3y=2z$。也可以看 $x:y=2:3$，而 $5x=3y$ 會得到 $x:y=3:5$，兩者不同。`,
      ),
      notes: '教用版：不可以。由 x:y:z＝2:3:5 可知 x:y＝2:3，而由 5x＝3y 可知 x:y＝3:5，2:3≠3:5。公布後請學生說出結論與理由。',
    },
    {
      id: 'b-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '小華由三個相等的式子求連比',
      body: '小華由 3x＝4y＝6z 寫出連比。在畫布圈出錯誤、更正並說明，也可以拍照。',
      source: '自編錯誤分析，對應課本 1-1 p.11 例 3、p.19 自我評量挑錯題',
      interactive: errorLines([S`小華：$x$、$y$、$z$ 都不為 $0$，$3x=4y=6z$`, S`係數依序寫成比：$x:y:z=3:4:6$`, S`更正：$x:y:z=\ ?$`]),
      activity: canvas(
        'b-error-q',
        '小華：3x＝4y＝6z（x、y、z 都不為 0），所以 x:y:z＝3:4:6。① 圈出第一個出錯的步驟並說明原因 ② 從出錯的步驟起重寫 ③ 設 r 代回三個式子驗算',
        rub(
          'b-error-q',
          [FIND(), FIX(), CHECK()],
          '第一個錯誤是「x:y:z＝3:4:6」：把係數照抄成比。由 3x＝4y 得 x:y＝4:3；由 4y＝6z 得 y:z＝6:4＝3:2；y 都是 3，合併得 x:y:z＝4:3:2。驗算：設 x＝4r、y＝3r、z＝2r，3x＝12r、4y＝12r、6z＝12r，三者相等；小華的 3:4:6 代入得 9r、16r、36r，不相等。',
          [
            ['find', 0, '小華錯了', true],
            ['find', 1, '圈出 x:y:z＝3:4:6', true],
            ['find', 2, '圈出 x:y:z＝3:4:6，係數不能照抄成比，3x＝4y 時 x:y 是 4:3', true],
            ['fix', 0, 'x:y:z＝6:4:3', null],
            ['fix', 1, 'x:y＝4:3，y:z＝6:4，x:y:z＝4:3:4', null],
            ['fix', 2, 'x:y＝4:3，y:z＝3:2，x:y:z＝4:3:2', null],
            ['check', 0, '答案是 4:3:2', null],
            ['check', 1, '4:3:2 已經是最簡整數比', null],
            ['check', 2, '設 x＝4r、y＝3r、z＝2r，3x＝12r、4y＝12r、6z＝12r，三個都相等', null],
          ],
          'fix 也接受先寫 x＝k/3、y＝k/4、z＝k/6 再化成最簡整數比的方法。',
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。和課本 p.19 挑錯題同型（小美的說法）。',
    },
    {
      id: 'b-exit',
      phase: '出場券',
      eyebrow: '用自己的話說',
      title: '由 ax＝by 怎麼寫出 x:y？',
      body: '用一兩句話說明，並舉一個例子驗算。',
      source: '自編出場券，對應課本 1-1 p.11–13',
      visual: 'steps',
      bullets: ['等式和比例式有什麼關係？', '係數和比的數字怎麼對應？', '怎麼驗算？'],
      activity: {
        id: 'b-exit-q',
        type: 'short',
        prompt: '已知 ax＝by（a、b、x、y 都不為 0），x:y 怎麼寫？請說明理由，並舉一個例子驗算。',
        aiAllowed: true,
        rubric: rub(
          'b-exit-q',
          [
            crit('rule', '寫法與理由', [[0, '沒有寫出，或只抄題目、提示或前面頁面的句子'], [1, '寫出寫法，但沒有說明理由'], [2, '寫出寫法，並用比例式的性質說明理由']]),
            crit('check', '舉例驗算', [[0, '沒有舉例，或例子是這一堂用過的數字'], [1, '舉了自己的例子，但沒有驗算'], [2, '舉自己的例子，並代回等式驗算']]),
          ],
          'x:y＝b:a。理由：x:y＝b:a 的外項乘積 ax 等於內項乘積 by，就是題目的等式。例：5x＝7y，x:y＝7:5，取 x＝7、y＝5，5×7＝7×5。',
          [
            ['rule', 0, '係數交叉', null],
            ['rule', 1, 'x:y＝b:a', null],
            ['rule', 2, 'x:y＝b:a，因為這個比例式的外項乘積 ax 等於內項乘積 by', null],
            ['check', 0, '3x＝2y，x:y＝2:3', null],
            ['check', 1, '5x＝7y，x:y＝7:5', null],
            ['check', 2, '5x＝7y，x:y＝7:5；取 x＝7、y＝5，5×7＝35＝7×5', null],
          ],
        ),
      },
    },
    reflect('b-reflect', '我能由兩數的關係求連比，並用連比例式求未知數', '自編自評，對應課本 1-1 p.11–13'),
  ],
);

/* ───────────────────── 第 3 堂：連比例式的運算與應用 ───────────────────── */
const lessonC = lesson(
  'g9-1-1c',
  3,
  '連比例式的運算與應用',
  '練習課本例 5、例 6、例 7：由已知的連比求其他式子的比，以及按比例分配、兩段重疊的長度問題；最後做單元總測驗與魔王戰。例題與隨堂皆附課本截圖。',
  ['能由已知的連比求出其他式子的連比或比', '能用連比例式解按比例分配的應用問題', '能解兩段重疊的長度問題'],
  [
    {
      id: 'c-recall',
      phase: '提取練習',
      eyebrow: '先想起前兩堂',
      title: '連比與連比例式',
      body: '先複習：連比的化簡、合併兩個比、連比例式設 r。',
      source: '課本 1-1 p.8–12 重點；三小題為自編',
      interactive: V.stepsViz([S`示範：$x:y:z=1:3:5$`, S`設 $x=r$、$y=3r$、$z=5r$`, S`$x+y+z=9r$`], ['連比例式', '運算性質', '把三個量加起來'], { size: 25 }),
      activity: num(
        'c-recall-q',
        '暖身：直接寫出 □ 裡的數字',
        [
          [S`$x:y:z=2:3:4$，設 $x=2r$、$y=3r$、$z=4r$，$x+y+z=\square r$`, '9', NUM('(x+y+z)/r', ['x-2*r', 'y-3*r', 'z-4*r'], ['x', 'y', 'z'])],
          [S`$x:y=3:2$，$y:z=4:7$，$x:y:z=6:4:\square$`, '7', RAT([rel('x', 'y', 3, 2), rel('y', 'z', 4, 7)], ['x', 'y', 'z'], 2)],
          [S`$12:18:30$ 化成最簡整數比 $2:3:\square$`, '5', NUM('x', [eqp(12, 'x', 30, 2)], ['x'])],
        ],
        S`(1) $2r+3r+4r=9r$。(2) $x:y$ 同乘以 $2$：$6:4$，$y$ 都是 $4$，併成 $6:4:7$。(3) 三項同除以 $6$。`,
      ),
      notes: '提取練習約 3 分鐘。第 1 題就是今天例 5、例 6 的核心：把每一個量都用同一個 r 表示。',
    },
    {
      id: 'c-predict',
      phase: '預測',
      eyebrow: '先猜再動手',
      title: '比可以直接相減嗎？',
      body: '已知 x:y:z＝5:4:6。小安直接寫 (x−y):(y−z):(z−x)＝(5−4):(4−6):(6−5)。先憑感覺判斷，等一下例 5 會用設 r 的方法驗證。',
      source: '自編預測，預告課本 1-1 p.14 例 5 (2)',
      visual: 'cards',
      activity: {
        id: 'c-predict-q',
        type: 'single',
        prompt: '小安的寫法可以嗎？',
        options: ['可以', '不可以：比只能乘除，不能加減', '不可以：要先知道 x、y、z 的值', '不可以：比裡面不能有負數'],
        correct: [0],
        explanation: S`設 $x=5r$、$y=4r$、$z=6r$：$(5r-4r):(4r-6r):(6r-5r)=r:(-2r):r=1:(-2):1$，和小安直接相減的結果一樣，因為每一項都是同一個 $r$ 的倍數。`,
      },
      notes: '下一頁例 5 用設 r 的方法驗證（操作：看票數後口頭報各選項的人數，不要按「公布結果」；例 5 講完再回來公布）。',
    },
    {
      id: 'c-ex5',
      phase: '工作範例',
      eyebrow: '例 5 連比例式的運算',
      title: '先合併連比，再設 r',
      body: '先自己算 (1)，再按「下一步」對照：先合併成 x:y:z，再設 r 代入要求的式子。',
      source: '課本原題：1-1 p.14 例 5（(1) 改為數值填空；(2) 在逐步講解中示範）',
      figures: [fig('ex5', '課本 p.14 例 5 題目')],
      interactive: V.stepsViz(
        [
          S`$x:y=5:4$，$y:z=6:7$`,
          S`$y$ 化成 $12$：$x:y:z=15:12:14$`,
          S`設 $x=15r$、$y=12r$、$z=14r\ (r\neq0)$`,
          S`(1) $2x:3y:4z=30r:36r:56r=15:18:28$`,
          S`(2) $(x-y):(y-z):(z-x)=3r:(-2r):(-r)$`,
          S`$=3:(-2):(-1)$`,
        ],
        ['例 5', '先求連比（上一堂的方法）', '連比例式的運算性質', '代入、約掉 r 與公因數 2', '代入每一項', '約掉 r'],
        { size: 21 },
      ),
      activity: num('c-ex5-q', `先自己算例 5 (1)：$x:y=5:4$，$y:z=6:7$，求 $2x:3y:4z$。${ASKR}`, tri(['$2x$ 的項', '$3y$ 的項', '$4z$ 的項'], [15, 18, 28], [rel('x', 'y', 5, 4), rel('y', 'z', 6, 7)], ['2*x', '3*y', '4*z']), S`$x:y:z=15:12:14$，設 $x=15r$、$y=12r$、$z=14r$：$2x:3y:4z=30r:36r:56r=15:18:28$。(2) $(x-y):(y-z):(z-x)=3:(-2):(-1)$。`),
      notes: '工作範例。(2) 的負數在比裡要加括號。公布後回到預測頁公布：(x−y)…的確可以直接用 15、12、14 相減，因為每一項都是 r 的倍數。',
    },
    {
      id: 'c-ex5-faded',
      phase: '半完成範例',
      eyebrow: '只剩最後一格',
      title: '代入後，最後一項是多少？',
      body: 'x:y＝3:4，y:z＝2:5，求 (x＋y):(y＋z):(z＋x)。前面的步驟已經寫好，最後一格換你。',
      source: '自編半完成範例，對應課本 1-1 p.14 例 5',
      interactive: faded([
        S`$x:y=3:4$，$y:z=2:5$`,
        S`$x:y:z=3:4:10$`,
        S`設 $x=3r$、$y=4r$、$z=10r$`,
        S`$(x+y):(y+z):(z+x)=7r:14r:\ ?$`,
      ]),
      activity: one('c-ex5-faded-q', S`$x:y=3:4$，$y:z=2:5$，設 $x=3r$、$y=4r$、$z=10r$，$(x+y):(y+z):(z+x)$ 的最後一項 $z+x=\square r$，□＝？`, '13', NUM('(z+x)/r', ['x-3*r', 'y-4*r', 'z-10*r'], ['x', 'y', 'z']), S`$z+x=10r+3r=13r$，所以 $(x+y):(y+z):(z+x)=7:14:13$。`),
      notes: '半完成範例（fading）。7、14、13 沒有共同的公因數，已經是最簡整數比。',
    },
    {
      id: 'c-ex5-practice',
      phase: '隨堂練習',
      eyebrow: 'p.14 隨堂 (1)',
      title: '換你算：x:2y:4z',
      body: '課本隨堂 (1)。先合併成 x:y:z，再設 r 代入。左圖用另一組數字示範。',
      source: srcDemo(14, '隨堂練習 (1)'),
      figures: [fig('ex5-practice', '課本 p.14 隨堂練習')],
      interactive: V.stepsViz(
        [S`示範：$x:y:z=3:2:5$，求 $x:3y:2z$`, S`設 $x=3r$、$y=2r$、$z=5r$`, S`$x:3y:2z=3r:6r:10r$`, S`$=3:6:10$`],
        ['示範（另一組數字）', '連比例式的運算性質', '代入每一項', '約掉 r'],
        { size: 23 },
      ),
      activity: num('c-ex5-practice-q', `課本 p.14 隨堂 (1)：$x:y=2:3$，$y:z=4:3$，求 $x:2y:4z$。${ASKR}`, tri(['(課本) $x$ 的項', '$2y$ 的項', '$4z$ 的項'], [2, 6, 9], [rel('x', 'y', 2, 3), rel('y', 'z', 4, 3)], ['x', '2*y', '4*z']), S`$y$ 化成 $12$：$x:y:z=8:12:9$；設 $x=8r$、$y=12r$、$z=9r$：$x:2y:4z=8r:24r:36r=2:6:9$。`),
      notes: '教用版：x:y:z＝8:12:9，x:2y:4z＝8r:24r:36r＝2:6:9。常見錯誤：最後沒有約掉公因數 4。',
    },
    {
      id: 'c-ex5-practice2',
      phase: '隨堂練習',
      eyebrow: 'p.14 隨堂 (2)',
      title: '換你算：(x＋y):(y＋z):(z＋x)',
      body: '課本隨堂 (2)，用同一組 x:y＝2:3、y:z＝4:3。左圖用另一組數字示範。',
      source: srcDemo(14, '隨堂練習 (2)'),
      figures: [fig('ex5-practice', '課本 p.14 隨堂練習')],
      interactive: V.stepsViz(
        [S`示範：$x:y:z=1:2:3$，求 $(x+y):(y+z):(z+x)$`, S`設 $x=r$、$y=2r$、$z=3r$`, S`$=3r:5r:4r$`, S`$=3:5:4$`],
        ['示範（另一組數字）', '連比例式的運算性質', '代入每一項', '約掉 r'],
        { size: 22 },
      ),
      activity: num('c-ex5-practice2-q', `課本 p.14 隨堂 (2)：$x:y=2:3$，$y:z=4:3$，求 $(x+y):(y+z):(z+x)$。${ASKR}`, tri(['(課本) $x+y$ 的項', '$y+z$ 的項', '$z+x$ 的項'], [20, 21, 17], [rel('x', 'y', 2, 3), rel('y', 'z', 4, 3)], ['x+y', 'y+z', 'z+x']), S`$x=8r$、$y=12r$、$z=9r$：$(8r+12r):(12r+9r):(9r+8r)=20r:21r:17r=20:21:17$。`),
      notes: '教用版：(x＋y):(y＋z):(z＋x)＝20r:21r:17r＝20:21:17。',
    },
    {
      id: 'c-share',
      phase: '具體操作',
      eyebrow: '比例磚',
      title: '按 4:3:5 分飲料',
      body: '600 毫升的飲料按 4:3:5 分成三杯。拖拉每一份的量 r，讓三杯合計剛好 600 毫升，再送出。',
      source: '自編操作，對應課本 1-1 p.15 例 6（按比例分配）',
      interactive: G.shareBlocks({ k: [4, 3, 5], names: ['甲杯', '乙杯', '丙杯'], total: 600, unit: '毫升', max: 100, step: 10, value: 10 }),
      activity: {
        id: 'c-share-q',
        type: 'manipulate',
        prompt: '拖拉每一份的量 r，讓三杯合計剛好 600 毫升，再按「送出我的操作」。',
        check: 'r==50',
        record: ['r'],
        explanation: S`一共 $4+3+5=12$ 份，$12r=600$，$r=50$：甲杯 $200$、乙杯 $150$、丙杯 $250$ 毫升。`,
      },
      notes: '具體操作（CRA）。操作後問：「不拖拉，怎麼一下子算出 r？」引出例 6 的解 1（設 9r、6r、8r）。',
    },
    {
      id: 'c-ex6',
      phase: '工作範例',
      eyebrow: '例 6 連比例式的應用問題',
      title: '三人付錢的比是 9:6:8',
      body: '先自己算，再按「下一步」對照兩種解法：設 9r、6r、8r；或看每人占總金額的幾分之幾。',
      source: '課本原題：1-1 p.15 例 6（改為數值填空）',
      figures: [fig('ex6', '課本 p.15 例 6 題目')],
      interactive: V.stepsViz(
        [
          S`解 1：設三人付 $9r$、$6r$、$8r$ 元 $(r>0)$`,
          S`$9r+6r+8r=690$，$23r=690$，$r=30$`,
          S`小翊 $270$ 元，小靖 $180$ 元，小妍 $240$ 元`,
          S`解 2：小翊占 $\dfrac{9}{9+6+8}=\dfrac{9}{23}$，$690\times\dfrac{9}{23}=270$`,
        ],
        ['連比例式的運算性質', '三人合計 690 元', '各乘以 r＝30', '另一種想法：部分占全部的幾分之幾'],
        { size: 21 },
      ),
      activity: num(
        'c-ex6-q',
        S`先自己算例 6：三人共付 $690$ 元，小翊、小靖、小妍所付金額的比是 $9:6:8$，三人各付多少元？`,
        [
          ['小翊（元）', '270', NUM('9*r', ['9*r+6*r+8*r-690'], ['r'])],
          ['小靖（元）', '180', NUM('6*r', ['9*r+6*r+8*r-690'], ['r'])],
          ['小妍（元）', '240', NUM('8*r', ['9*r+6*r+8*r-690'], ['r'])],
        ],
        S`$23r=690$，$r=30$：小翊 $9\times30=270$、小靖 $6\times30=180$、小妍 $8\times30=240$ 元。`,
      ),
      notes: '工作範例。兩種解法都要會；解 2 對後面例 7 很有用。驗算：270＋180＋240＝690。',
    },
    {
      id: 'c-ex6-practice',
      phase: '隨堂練習',
      eyebrow: 'p.15 隨堂',
      title: '換你算：5 杯拿鐵',
      body: '課本隨堂原題：一杯 360 毫升，濃縮咖啡、熱鮮奶、奶泡的容量比 1:4:1，做 5 杯。左圖用另一組數字示範。',
      source: srcDemo(15),
      figures: [fig('ex6-practice', '課本 p.15 隨堂練習')],
      interactive: V.stepsViz(
        [S`示範：$2$ 杯果汁共 $500$ 毫升，蘋果:柳橙:水＝$2:2:1$`, S`設 $2r$、$2r$、$r$，$5r=500$`, S`$r=100$`, '蘋果 200、柳橙 200、水 100 毫升'],
        ['示範（另一組數字）', '先算總量，再設 r', '解出 r', '各乘以 r'],
        { size: 22 },
      ),
      activity: num(
        'c-ex6-practice-q',
        '課本 p.15 隨堂：一杯中杯拿鐵 360 毫升，濃縮咖啡、熱鮮奶、奶泡的容量比是 1:4:1。5 杯各需要多少毫升？',
        [
          ['(課本) 濃縮咖啡（毫升）', '300', NUM('r', ['r+4*r+r-360*5'], ['r'])],
          ['熱鮮奶（毫升）', '1200', NUM('4*r', ['r+4*r+r-360*5'], ['r'])],
          ['奶泡（毫升）', '300', NUM('r', ['r+4*r+r-360*5'], ['r'])],
        ],
        S`總量 $360\times5=1800$ 毫升。設 $r$、$4r$、$r$：$6r=1800$，$r=300$。濃縮咖啡 $300$、熱鮮奶 $1200$、奶泡 $300$ 毫升。`,
      ),
      notes: '教用版：r＋4r＋r＝360×5，6r＝1800，r＝300；濃縮咖啡 300、熱鮮奶 1200、奶泡 300 毫升。常見錯誤：忘了乘以 5 杯（50、200、50）。',
    },
    {
      id: 'c-ex7',
      phase: '工作範例',
      eyebrow: '例 7 連比例式的應用問題',
      title: '竹竿和掃把綁在一起',
      body: '先自己算，再按「下一步」對照：重疊的部分 BC 是兩個比共同的量，先合併成 AB:BC:CD。',
      source: '課本原題：1-1 p.16 例 7（改為數值填空）',
      figures: [fig('ex7', '課本 p.16 例 7 題目')],
      interactive: G.overlapSteps({
        parts: [5, 2, 4],
        names: ['竹竿', '掃把'],
        total: 220,
        r1: 'AB:BC＝5:2',
        r2: 'BC:CD＝1:2',
        lines: [S`$\overline{AB}:\overline{BC}:\overline{CD}=5:2:4$`, S`竹竿 $=220\times\dfrac{5+2}{5+2+4}=140$`, S`掃把 $=220\times\dfrac{2+4}{5+2+4}=120$`],
        captions: ['例 7：竹竿 AC、掃把 BD，重疊 BC，全長 AD＝220 公分', 'BC 化成 2：AB:BC:CD＝5:2:4', '竹竿是 AB＋BC，占 7 份', '掃把是 BC＋CD，占 6 份'],
        size: 20,
      }),
      activity: num(
        'c-ex7-q',
        S`先自己算例 7：竹竿 $\overline{AC}$ 和掃把 $\overline{BD}$ 綁成全長 $220$ 公分，重疊 $\overline{BC}$，$\overline{AB}:\overline{BC}=5:2$，$\overline{BC}:\overline{CD}=1:2$。竹竿和掃把各長多少公分？`,
        [
          ['竹竿（公分）', '140', NUM('220*(5+2)/(5+2+2*2)')],
          ['掃把（公分）', '120', NUM('220*(2+2*2)/(5+2+2*2)')],
        ],
        S`$\overline{AB}:\overline{BC}:\overline{CD}=5:2:4$，竹竿 $=220\times\dfrac{7}{11}=140$，掃把 $=220\times\dfrac{6}{11}=120$（公分）。驗算：$140+120-40=220$（重疊的 $\overline{BC}=40$）。`,
      ),
      notes: '工作範例。常見錯誤：竹竿只算 AB（100）；或把兩個比直接相加 5＋2＋1＋2。驗算時提醒：竹竿＋掃把－重疊＝全長。',
    },
    {
      id: 'c-ex7-practice',
      phase: '隨堂練習',
      eyebrow: 'p.16 隨堂',
      title: '換你算：踩高蹺',
      body: '第 1 格是課本隨堂，第 2 格換數字。先合併 AB:BC:CD，想清楚身高是哪一段。左圖用另一組數字示範。',
      source: '課本原題：1-1 p.16 隨堂練習（改為數值填空）；第 2 小題與左圖示範為自編',
      figures: [fig('ex7-practice', '課本 p.16 隨堂練習（踩高蹺）')],
      interactive: V.stepsViz(
        [S`示範：全長 $150$，$\overline{AB}:\overline{BC}=3:1$，$\overline{BC}:\overline{CD}=1:1$`, S`$\overline{AB}:\overline{BC}:\overline{CD}=3:1:1$`, S`$\overline{AC}=150\times\dfrac{3+1}{5}$`, S`$=120$`],
        ['示範（另一組數字）', 'BC 都是 1，直接合併', 'AC＝AB＋BC 占 4 份', '算出長度'],
        { size: 22 },
      ),
      activity: num(
        'c-ex7-practice-q',
        '先在課本上寫過程，再填答案（公分）',
        [
          [S`(課本) 踩在高蹺上時頭頂 $A$ 到高蹺底 $D$ 高 $200$，身高 $\overline{AB}:\overline{BC}=2:1$，高蹺 $\overline{BC}:\overline{CD}=1:1$，原來的身高 $\overline{AC}$？`, '150', NUM('200*(2+1)/(2+1+1)')],
          [S`(換數字) 同樣的踩高蹺，$\overline{AD}=180$，身高 $\overline{AB}:\overline{BC}=5:1$，高蹺 $\overline{BC}:\overline{CD}=1:2$，原來的身高 $\overline{AC}$？`, '135', NUM('180*(5+1)/(5+1+2)')],
        ],
        S`(1) $2:1:1$，身高 $\overline{AC}=200\times\dfrac{3}{4}=150$。(2) $5:1:2$，身高 $\overline{AC}=180\times\dfrac{6}{8}=135$（公分）。`,
      ),
      notes: '教用版：小妍的身高＝200×(2＋1)/(2＋1＋1)＝150 公分。身高是 AC（頭頂到腳底），高蹺是 BD。',
    },
    {
      id: 'c-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '小明算的竹竿長',
      body: '竹竿 AC 和木棍 BD 綁在一起，全長 AD＝160 公分，AB:BC＝4:1，BC:CD＝1:3。小明算竹竿長。在畫布圈出錯誤、更正並說明。',
      source: '自編錯誤分析，對應課本 1-1 p.16 例 7',
      interactive: errorLines([
        S`$\overline{AB}:\overline{BC}=4:1$，$\overline{BC}:\overline{CD}=1:3$`,
        S`$\overline{AB}:\overline{BC}:\overline{CD}=4:1:3$`,
        S`小明：竹竿長 $=160\times\dfrac{4}{4+1+3}=80$`,
        S`更正：竹竿長 $=\ ?$`,
      ]),
      activity: canvas(
        'c-error-q',
        '竹竿 AC 和木棍 BD 綁在一起（重疊 BC），全長 AD＝160 公分，AB:BC＝4:1，BC:CD＝1:3。小明：AB:BC:CD＝4:1:3，竹竿長＝160×4/(4＋1＋3)＝80。① 圈出第一個出錯的步驟並說明原因 ② 從出錯的步驟起重寫 ③ 用全長驗算',
        rub(
          'c-error-q',
          [FIND(), FIX(), CHECK()],
          '第一個錯誤是「竹竿長＝160×4/8」：竹竿是 AC＝AB＋BC，占 4＋1＝5 份，不是只有 AB 的 4 份。竹竿長＝160×5/8＝100 公分。驗算：木棍 BD＝160×4/8＝80，重疊 BC＝20，100＋80－20＝160。',
          [
            ['find', 0, '小明算錯了', null],
            ['find', 1, '圈出 160×4/8 這一行', null],
            ['find', 2, '圈出 160×4/8，竹竿是 AB 加 BC，重疊的 BC 也是竹竿的一部分', null],
            ['fix', 0, '竹竿長＝80', null],
            ['fix', 1, '竹竿占 5 份，160×5/8＝120', null],
            ['fix', 2, '竹竿占 5 份，160×5/8＝100', null],
            ['check', 0, '竹竿長 100 公分', null],
            ['check', 1, '竹竿 100 公分比全長 160 公分短，大小合理', null],
            ['check', 2, '木棍 BD＝80，重疊 BC＝20，100＋80－20＝160，等於全長', null],
          ],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。和例 7 常見錯誤相同：只看 AB 忘了重疊的部分也屬於竹竿。',
    },
    {
      id: 'c-exit',
      phase: '出場券',
      eyebrow: '用自己的話說',
      title: '按比例分配有哪兩種算法？',
      body: '用一兩句話說明兩種方法，並舉一個例子。',
      source: '自編出場券，對應課本 1-1 p.15 例 6',
      visual: 'steps',
      bullets: ['設 r 的方法怎麼做？', '「占全部的幾分之幾」的方法怎麼做？', '怎麼驗算？'],
      activity: {
        id: 'c-exit-q',
        type: 'short',
        prompt: '總量 T 要按 a:b:c 分成三份，第一份是多少？請寫出兩種方法，並舉一個例子驗算。',
        aiAllowed: true,
        rubric: rub(
          'c-exit-q',
          [
            crit('two', '兩種方法', [[0, '沒有說明，或只抄題目、提示或前面頁面的算式'], [1, '用自己的話或算式說清楚其中一種方法'], [2, '兩種方法都說清楚']]),
            crit('check', '舉例驗算', [[0, '沒有舉例或沒有驗算，或例子是這一堂用過的數字'], [1, '舉自己的例子，只核對合計或只核對比'], [2, '舉自己的例子，三份的比與合計都核對']]),
          ],
          '方法 1：設三份是 ar、br、cr，(a＋b＋c)r＝T，r＝T/(a＋b＋c)，第一份＝ar。方法 2：第一份占全部的 a/(a＋b＋c)，第一份＝T×a/(a＋b＋c)。例：100 按 1:2:2 分，5r＝100，r＝20，三份是 20、40、40；或 100×1/5＝20。驗算：20:40:40＝1:2:2，而且 20＋40＋40＝100，等於總量（只驗合計分不出 20、40、40 和 30、30、40）。',
          [
            ['two', 0, '9r＋6r＋8r＝690，r＝30', null],
            ['two', 1, '設三份是 ar、br、cr，加起來等於 T，求出 r 再乘 a', null],
            ['two', 2, '設 ar、br、cr，(a＋b＋c)r＝T 求 r 再乘 a；或直接算 T×a/(a＋b＋c)', null],
            ['check', 0, '690 元按 9:6:8 分，小翊 270 元', null],
            ['check', 0, '100 按 1:2:2 分，第一份 20', null],
            ['check', 1, '100 按 1:2:2 分，20、40、40，加起來 100', null],
            ['check', 2, '100 按 1:2:2 分，20、40、40，20:40:40＝1:2:2，20＋40＋40＝100', null],
          ],
        ),
      },
    },
    reflect('c-reflect', '我能用連比例式求新的連比，並解按比例分配與重疊長度的應用問題', '自編自評，對應課本 1-1 p.14–19；附圖為課本 p.17 自我檢核', [fig('selfcheck', '課本 p.17 自我檢核')], '3 分以下的學生，下節課開頭用提取練習再做一次。課本 p.17 自我檢核四題（判斷是否正確）的類題在第 2 堂課後檢核與單元總測驗。'),
  ],
);

// 眉標的頁序「NN / 」依實際順序重編（暖身在建置時插在最前面，這裡從 01 起編）
for (const l of [lessonA, lessonB, lessonC]) {
  let k = 0;
  for (const s of l.slides) {
    k++;
    if (s.eyebrow && !s.eyebrow.startsWith('最後')) s.eyebrow = `${String(k).padStart(2, '0')} / ${s.eyebrow.replace(/^\d+ \/ /, '')}`;
  }
}
for (const l of [lessonA, lessonB, lessonC])
  for (const s of l.slides) {
    if (s.phase === '工作範例') s.notes = `${s.notes} ${WORKED}`;
    if (s.phase === '隨堂練習' && s.activity?.type === 'numeric') s.notes = `${s.notes} ${SOLO}`;
  }

for (const l of [lessonA, lessonB, lessonC]) {
  const file = join(root, 'content/lessons', `${l.id}.json`);
  await writeFile(file, JSON.stringify(l, null, 2) + '\n');
  console.log(`寫入 ${file}（${l.slides.length} 頁）`);
}
await writeFile(join(root, 'scripts/lessons-src/g9-1-1-checks.json'), JSON.stringify(checks, null, 1) + '\n');
await writeFile(join(root, 'scripts/lessons-src/g9-1-1-rubrics.json'), JSON.stringify(rubricSamples, null, 1) + '\n');
console.log(`待核算 ${checks.length} 筆 → python -X utf8 scripts/lessons-src/g9-1-1-check.py`);
