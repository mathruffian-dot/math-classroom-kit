// 八上第 5 章 統計資料處理：由 agent 依課本與備課用書紅字答案製作的 4 堂課（備課用書建議授課 5 節，第 5 節留給總測驗與魔王戰）。
// 來源清單：content/sources/g8-5-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g8-5.mjs
//   → content/lessons/g8-5a..d.json
//   → scripts/lessons-src/g8-5-checks.json（每一格數值答案、每一題單選的驗算規格，由 g8-5-check.py 用 SymPy 核算；
//     另含每一頁「學生看得到的資料事實」，給 scripts/quiz-src/g8-5-leakcheck.py 做洩答自查）。
// 判分：numeric 只比數值。百分比一律「只填數字，不寫 %」；不是整數時題目寫明四捨五入到小數點後第二位。
// 畫折線圖的部分（課本隨堂要畫圖）由學生畫在課本上，老師巡視；IRS 只收表格裡的值。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import { BLUE, PINK, TEAL, cumOf, cumrelOf, fmt, frame, lit, polyExpr, polyline, relOf, sum, table, units } from './viz-g8-5.mjs';

const S = String.raw;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g8-5/${file}.png`, alt });
const INK = '#1f2a56';
const RED = '#e5484d';
const PCT = '（百分比只填數字，不寫 %）';

/* ───────────── 資料：每一組資料一個 key，課堂、題庫、作業都用 key 對照（洩答自查、近重複檢查） ───────────── */
// counts：各組次數；lo、w：第一組左端點與組距；graph：只有折線圖讀數的資料（x：各點橫坐標，ys：各條折線的縱坐標）
const D = {
  jia: { counts: [3, 7, 8, 5, 2], lo: 50, w: 10, what: '八年甲班英文成績', unit: '分', src: '課本 p.196–205' },
  yi: { counts: [3, 4, 12, 6, 5], lo: 50, w: 10, what: '八年乙班英文成績', unit: '分', src: '課本 p.196–197' },
  miaoli: { counts: [1, 4, 7, 6, 2], lo: 45, w: 5, what: '妙麗班上同學體重', unit: '公斤', src: '課本 p.198、201、205 隨堂' },
  forest: { counts: [200, 800, 600, 400], lo: 0, w: 2, what: '遊客停留時間', unit: '小時', src: '課本 p.199 例 1' },
  review: { counts: [6, 12, 10, 8, 4], lo: 50, w: 10, what: '數學成績', unit: '分', src: '課本 p.207 重點回顧' },
  wu: { counts: [1, 4, 6, 6, 4, 3, 1], lo: 150, w: 5, what: '八年戊班身高', unit: '公分', src: '備課用書 p.289–293 會考觀測站' },
  // 自編
  aManip: { counts: [1, 5, 8, 5, 1], lo: 0, w: 2, what: '社團同學每週運動時間', unit: '小時', src: '自編' },
  bing: { counts: [1, 3, 8, 5, 3], lo: 50, w: 10, what: '丙班數學成績', unit: '分', src: '自編' },
  ding: { counts: [2, 10, 12, 10, 6], lo: 50, w: 10, what: '丁班數學成績', unit: '分', src: '自編' },
  aFaded: { counts: [4, 9, 17, 13, 7], lo: 60, w: 20, what: '八年級一分鐘跳繩次數', unit: '下', src: '自編' },
  aError: { counts: [2, 5, 8, 4, 1], lo: 150, w: 10, what: '立定跳遠成績', unit: '公分', src: '自編' },
  bManip: { counts: [3, 6, 8, 5, 2], lo: 0, w: 10, what: '上學通勤時間', unit: '分鐘', src: '自編' },
  bFaded: { counts: [2, 7, 10, 8, 3], lo: 4, w: 1, what: '每天睡眠時間', unit: '小時', src: '自編' },
  bError: { counts: [4, 6, 9, 5, 1], lo: 0, w: 2, what: '每週閱讀時間', unit: '小時', src: '自編' },
  cManip: { counts: [4, 6, 12, 5, 3], lo: 0, w: 10, what: '每天練琴時間', unit: '分鐘', src: '自編' },
  bExit: { counts: [7, 12, 14, 18, 11], lo: 10, w: 10, what: '一分鐘仰臥起坐次數', unit: '下', src: '自編' },
  cFaded: { counts: [3, 7, 8, 14, 12, 6], lo: 30, w: 10, what: '八年丙班數學成績', unit: '分', src: '自編' },
  dManip: { counts: [3, 5, 8, 3, 1], lo: 0, w: 1, what: '每週做家事時間', unit: '小時', src: '自編' },
  dFaded: { counts: [5, 9, 16, 12, 8], lo: 30, w: 10, what: '八年級體適能仰臥起坐次數', unit: '下', src: '自編' },
  // 只有折線圖讀數（課本）
  ex2: { graph: { x: [10, 20, 30, 40, 50], ys: { 'A 款': [0, 300, 750, 950, 1000], 'B 款': [0, 100, 400, 800, 1000] } }, what: '好 FUN 遊戲公司 A、B 兩款遊戲玩家年齡', unit: '歲', src: '課本 p.202 例 2' },
  anwen: { graph: { x: [0, 1, 2, 3, 4, 5], ys: { 累積: [0, 10, 40, 70, 100, 150] } }, what: '安文國中八年級學生假日閱讀時間', unit: '小時', src: '課本 p.203 隨堂' },
  tongli: { graph: { x: [20, 30, 40, 50, 60, 70, 80, 90, 100], ys: { 累積: [0, 2, 6, 12, 24, 54, 90, 176, 200] } }, what: '同立國中八年級數學競賽成績', unit: '分', src: '課本 p.211 一題多解' },
  huiwen: { graph: { x: [140, 150, 160, 170, 180, 190], ys: { 累積: [0, 2, 5, 13, 18, 20] } }, what: '惠雯班上同學身高', unit: '公分', src: '課本 p.209 自我評量第 3 題' },
  bmi: { graph: { x: [18, 20, 22, 24, 26, 28, 30, 32], ys: { 男: [0, 4, 18, 38, 54, 76, 94, 100], 女: [0, 12, 28, 52, 70, 88, 96, 100] } }, what: '大豐國中男、女生 BMI', unit: '', src: '課本 p.206 隨堂' },
  mrt: { graph: { x: [0, 10, 20, 30, 40, 50, 60], ys: { '1 月': [0, 24, 36, 48, 62, 88, 100], '2 月': [0, 10, 48, 52, 58, 84, 100] } }, what: '使用悠遊卡搭乘捷運次數', unit: '次', src: '課本 p.209 自我評量第 4 題' },
  // 例 3 的折線圖課本沒有標數值：以下是讀圖的近似值，只用來核算「哪一個年級比較高」（三條線的差距都在 5% 以上）
  yicheng: { graph: { x: [0, 1, 2, 3, 4, 5], ys: { 七年級: [0, 5, 12, 40, 80, 100], 八年級: [0, 5, 25, 67, 88, 100], 九年級: [0, 4, 16, 45, 80, 100] } }, what: '宜誠國中學生每週使用手機時間', unit: '小時', src: '課本 p.206 例 3（讀圖近似值）' },
  cErrorG: { graph: { x: [150, 160, 170, 180, 190, 200], ys: { 累積: [0, 5, 12, 26, 35, 43] } }, what: '八年級立定跳遠成績（累積）', unit: '公分', src: '自編' },
  cExit: { graph: { x: [0, 10, 20, 30, 40, 50], ys: { 累積: [0, 5, 14, 33, 39, 42] } }, what: '每天看影片時間', unit: '分鐘', src: '自編' },
  dError: { graph: { x: [0, 1, 2, 3, 4, 5], ys: { 累積相對: [0, 10, 30, 53, 80, 100] } }, what: '每天做運動時間', unit: '小時', src: '自編' },
  dExit: { graph: { x: [0, 10, 20, 30, 40, 50, 60], ys: { 累積相對: [0, 6, 19, 42, 71, 89, 100] } }, what: '每月閱讀時間', unit: '小時', src: '自編' },
  cManipT: { graph: { x: [0, 10, 20, 30, 40, 50], ys: { 累積: [0, 4, 10, 22, 27, 30] } }, what: '每天練琴時間（目標折線）', unit: '分鐘', src: '自編' },
};
const N = (k) => sum(D[k].counts);
const ranges = (k) => D[k].counts.map((_, i) => [D[k].lo + i * D[k].w, D[k].lo + (i + 1) * D[k].w]);
const grp = (k, i) => `${ranges(k)[i][0]}～${ranges(k)[i][1]}`;

/* ───────────── 答案核算：每一格都帶驗算規格，寫進 checks 檔 ───────────── */
const checks = [];
// 規格（g8-5-check.py 依 kind 重算）：
//   rel／cum／cumrel：資料 key 的第 k 組；below：未達第 k 個組界（前 k 組的和）；above：第 k 個組界以上（含）
//   mid：組中點；pct：c 占 n 的百分比；gread／gdiff／gabove／grange：折線圖讀數（第 i 點、第 i 點減前一點、最後一點減第 i 點、第 j 點減第 i 點）
//   expr：直接算式（SymPy）；single：每個選項的真假運算式（Python），恰好一個為真而且是 correct
const REL = (key, k, digits = 0) => ({ kind: 'rel', key, k, digits });
const CUM = (key, k) => ({ kind: 'cum', key, k });
const CUMREL = (key, k) => ({ kind: 'cumrel', key, k });
const BELOW = (key, k) => ({ kind: 'below', key, k });
const ABOVE = (key, k) => ({ kind: 'above', key, k });
const MID = (a, b) => ({ kind: 'mid', a, b });
const PCTOF = (c, n, key = null) => ({ kind: 'pct', c, n, key });
const GREAD = (key, s, i) => ({ kind: 'gread', key, s, i });
const GDIFF = (key, s, i) => ({ kind: 'gdiff', key, s, i });
const GABOVE = (key, s, i) => ({ kind: 'gabove', key, s, i });
const GRANGE = (key, s, i, j) => ({ kind: 'grange', key, s, i, j });
const EXPR = (expr, key = null) => ({ kind: 'expr', expr, key });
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
/** 單選（有正解）：options＝[[文字, Python 真假運算式], …]，核算恰好一個為真。 */
const single = (id, prompt, options, correct, explanation, key = null) => {
  checks.push({ id, kind: 'single', key, truths: options.map((o) => o[1]), correct });
  return { id, type: 'single', prompt, options: options.map((o) => o[0]), correct: [correct], explanation };
};
/** 預測／投票（不設正解，只看分布）。 */
const poll = (id, prompt, options, explanation) => ({ id, type: 'single', prompt, options, explanation });

/* ───────────── 每一頁學生看得到的「資料事實」（洩答自查用） ───────────── */
// facts[頁 id] = { pre: [...], post: [...] }：pre＝公布前就看得到（題目、圖、表、已完成的步驟），post＝公布後才看得到（全部步驟、解析）。
// 事實寫成「key|種類|第幾組」，種類：freq、rel、cum、cumrel、gread（折線圖第 i 點的讀數）、gdiff（第 i 點減前一點）、gabove（最後一點減第 i 點）。
const facts = {};
const fact = (id, when, key, kind, idx) => {
  facts[id] ??= { pre: [], post: [] };
  for (const i of idx) facts[id][when].push(`${key}|${kind}|${i}`);
};
const all = (key) => D[key].counts.map((_, i) => i);
const allG = (key) => D[key].graph.x.map((_, i) => i);

/* ───────────── 評量規準 ───────────── */
/** graderNotes 可以是 [[向度, 分數, 作答舉例], …]：自動寫成「向度 分數 分（公開等級描述）：作答舉例」（rubriccheck 檢查每一個舉例都對到公開等級）。 */
const rubric = (criteria, reference, graderNotes) => {
  if (Array.isArray(graderNotes)) {
    graderNotes =
      graderNotes
        .map(([id, score, example]) => {
          const c = criteria.find((x) => x.id === id);
          const lv = c?.levels.find((x) => x.score === score);
          if (!lv) throw new Error(`批改提醒的 ${id} ${score} 分對不到公開規準的等級`);
          return `${id} ${score} 分（${lv.description}）：${example}`;
        })
        .join('；') + '。';
  }
  return { criteria, reference, ...(graderNotes ? { graderNotes } : {}) };
};
// 規準等級會送到學生端（成功標準），只寫能力描述；本題的數字與答案放 reference、graderNotes（公布前會遮蔽）。
const crit = (id, label, levels) => {
  for (const [, description] of levels) if (/[0-9％%＝=÷×＋+−]/.test(description)) throw new Error(`${id} 的等級描述不可含數字或算式：${description}`);
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
const canvas = (id, prompt, r) => ({ id, type: 'canvas', prompt, canvas: 'grid', allowPhoto: true, aiAllowed: true, rubric: r });
const reflect = (id, prompt, source, notes) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  visual: 'cards',
  notes: notes ?? '3 分以下的學生，下節課開頭用提取練習再做一次。',
  activity: { id: `${id}-q`, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
const lesson = (id, n, sub, description, objectives, slides) => ({
  schemaVersion: 1,
  id,
  title: `5 統計資料處理（${n}）${sub}`,
  description,
  subject: '數學・八年級 第 5 章',
  duration: 45,
  objectives,
  slides,
});
const WORKED = '鷹架安排：工作範例（學生先在課本上算，再按「下一步」逐列對照）→ 半完成範例只留關鍵的一格 → 隨堂撤除提示，先紙筆獨立完成。';
const SOLO = '鷹架安排：翻到這一頁前，先請學生在課本上獨立完成表格（要畫圖的也畫完）；寫完再開放 IRS，填的數只用來核對。折線圖畫得對不對看課本，請巡視：縱軸單位、折點的橫坐標（組中點或右端點）、起點。';

/* ───────────── 視覺化樣板 ───────────── */
/**
 * 統計表（只有表）：cols＝欄名，rows＝每一列的格（字串或 {text, step, color}），最後一列是合計。
 * steps 給了就逐步揭示（最後一步全部點亮）。view 固定 0–100 × 0–62。
 */
function tableViz({ cols, rows, xs, steps, caption, size = 18, total = true, extra = [] }) {
  const view = { xMin: 0, xMax: 100, yMin: 0, yMax: 62, aspect: 'fill' };
  const n = rows.length + 1;
  const rh = Math.min(7.5, 54 / n);
  const yTop = 31 + ((n - 1) * rh) / 2;
  const shapes = [...table({ rows: [cols, ...rows], xs, yTop, rh, size, totalRow: total, left: 2, right: 98 }), ...extra];
  const spec = { view, shapes, ...(steps ? { steps } : {}), ...(caption ? { caption } : {}) };
  return steps ? lit(spec) : spec;
}
/** 統計表＋折線圖：圖在左（資料座標），表在右。 */
function chartTableView({ xr, ymax, tableW = 0.9 }) {
  const w = xr[1] - xr[0];
  return { xMin: xr[0] - 0.14 * w, xMax: xr[1] + w * (0.18 + tableW), yMin: -0.16 * ymax, yMax: ymax * 1.12, aspect: 'fill' };
}

/* ───────────────────── 第 1 堂：相對次數分配表與折線圖 ───────────────────── */
const A_MIDS = ranges('aManip').map(([a, b]) => (a + b) / 2);
const A_REL = relOf(D.aManip.counts);
const lessonA = lesson(
  'g8-5a',
  1,
  '相對次數分配表與折線圖',
  '兩班人數不同時，用「次數占全體次數的百分比」來比較；完成相對次數分配表，以組中點取折點畫出相對次數分配折線圖，並判讀兩班的折線圖。例題與隨堂皆附課本截圖。',
  ['能說明相對次數的意義，並在人數不同時用相對次數比較', '能完成相對次數分配表（以百分比表示）', '能以組中點取折點，畫出並判讀相對次數分配折線圖'],
  [
    {
      id: 'a-recall',
      phase: '提取練習',
      eyebrow: '先想起七年級',
      title: '百分率、組中點、合計',
      body: '七年級學過次數分配表與折線圖。先複習三件今天會一直用到的事：化成百分率、組中點、合計。',
      source: '對應課本 5 p.193 學習前哨站（七年級次數分配折線圖）；三小題為自編',
      interactive: V.stepsViz(
        [S`示範：$\dfrac{9}{20}\times100\%=45\%$`, S`組中點：$(30+40)\div2=35$`, '合計：各組次數全部加起來'],
        ['化成百分率：分子÷分母×100%', '組中點：組的兩個端點相加除以 2', '合計就是全體次數'],
        { size: 24 },
      ),
      activity: num(
        'a-recall-q',
        '暖身：直接寫出答案（百分率只填數字，不寫 %）',
        [
          [S`$\dfrac{6}{25}\times100\%$ 是百分之多少？`, '24', PCTOF(6, 25)],
          ['身高 140～150 公分這一組的組中點是多少公分？', '145', MID(140, 150)],
          ['次數分配表各組人數是 4、9、12、5，全班共有幾人？', '30', EXPR('4+9+12+5')],
        ],
        S`(1) $\dfrac{6}{25}\times100\%=24\%$。(2) $(140+150)\div2=145$。(3) $4+9+12+5=30$。`,
      ),
      notes: '提取練習約 3 分鐘。第 1 題答 0.24 的同學：題目問「百分之多少」，要再乘以 100。',
    },
    {
      id: 'a-predict',
      phase: '預測',
      eyebrow: '先猜再算',
      title: '兩班不及格都是 3 人',
      body: '王老師想比較甲、乙兩班英文成績不及格的狀況。兩班不及格人數都是 3 人，不及格的比率一樣嗎？先憑感覺選。',
      source: '課本 5-1 p.196（甲、乙兩班次數分配表）；提問為自編',
      figures: [fig('tables-ab', '課本 p.196 甲、乙兩班英文成績的次數分配表')],
      visual: 'cards',
      activity: poll(
        'a-predict-q',
        '兩班不及格人數占全班人數的比率，哪一班比較高？',
        ['甲班比較高', '乙班比較高', '一樣高（都是 3 人）', '無法比較'],
        '這一題不公布正解。下一頁把兩班的不及格人數換成「占全班的百分比」再比一次。',
      ),
      notes: '預測（不設正解，只看分布）：看票數後口頭報各選項的人數，不要按「公布結果」。選「一樣高」的同學只看了人數；請他們注意兩班的合計（全班人數）不一樣。',
    },
    {
      id: 'a-define',
      phase: '圖式連結',
      eyebrow: '相對次數',
      title: '次數 ÷ 全體次數 × 100%',
      body: '把某組次數除以全體次數，得到的比率叫做相對次數，通常寫成百分比。人數不同的兩班，用相對次數比較才公平。',
      source: '課本原題：5-1 p.196（甲、乙兩班不及格率，改為數值填空）',
      figures: [fig('tables-ab', '課本 p.196 甲、乙兩班英文成績的次數分配表')],
      interactive: V.stepsViz(
        [S`相對次數$=\dfrac{\text{該組次數}}{\text{全體次數}}\times100\%$`, S`甲班：$\dfrac{3}{25}\times100\%=12\%$`, S`乙班：$\dfrac{3}{30}\times100\%=10\%$`, '甲班不及格的相對次數比較高'],
        ['相對次數的定義', '甲班不及格（50～60 分）3 人，全班 25 人', '乙班不及格 3 人，全班 30 人', '人數一樣，比率不一樣'],
        { size: 24 },
      ),
      activity: num(
        'a-define-q',
        `兩班不及格人數占全班人數的百分比${PCT}`,
        [
          ['甲班', '12', REL('jia', 0)],
          ['乙班', '10', REL('yi', 0)],
        ],
        S`甲班 $\dfrac{3}{25}\times100\%=12\%$，乙班 $\dfrac{3}{30}\times100\%=10\%$，甲班不及格的相對次數比較高。`,
      ),
      notes: '課本：相對次數＝次數除以全體次數的比率，也可以寫成分數或小數（例如 2/25 或 0.08）；本單元 IRS 一律寫百分比的數字。答 3 的同學只寫了人數。',
    },
    {
      id: 'a-manip',
      phase: '具體操作',
      eyebrow: '拖拉折點',
      title: '把每一組拖到（組中點, 相對次數）',
      body: '右表是社團 20 人的運動時間。先算各組占全體的百分比，再把五個點拖到（組中點, 相對次數）的位置，送出。',
      source: '自編操作，對應課本 5-1 p.197 相對次數分配折線圖的畫法（步驟 2～4）',
      interactive: (() => {
        const ymax = 50;
        const view = chartTableView({ xr: [0, 10], ymax, tableW: 1.1 });
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [0, 10], xticks: [0, 2, 4, 6, 8, 10], ymax, ystep: 5, xlabel: '時間（小時）', ylabel: '相對次數（%）' });
        for (let i = 1; i < 5; i++)
          shapes.push({ type: 'segment', points: [[`P${i}x`, `P${i}y`], [`P${i + 1}x`, `P${i + 1}y`]], color: PINK, width: 2 });
        const circ = ['①', '②', '③', '④', '⑤'];
        for (let i = 1; i <= 5; i++) shapes.push({ type: 'text', x: `P${i}x`, y: `P${i}y+${(3.6 * uy).toFixed(2)}`, text: `${circ[i - 1]}({P${i}x}, {P${i}y})`, size: 13, color: PINK });
        shapes.push(
          ...table({
            rows: [['', '時間（小時）', '次數（人）'], ...D.aManip.counts.map((c, i) => [circ[i], grp('aManip', i), String(c)]), ['', '合計', String(N('aManip'))]],
            xs: [10 + 9 * ux, 10 + 19 * ux, 10 + 34 * ux],
            yTop: ymax - 2 * uy,
            rh: 6 * uy,
            size: 16,
            left: 10 + 6 * ux,
            right: 10 + 41 * ux,
          }),
        );
        return {
          view,
          points: D.aManip.counts.map((c, i) => ({ id: `P${i + 1}`, x: 2 * i, y: c, snap: 1, minX: 0, maxX: 10, minY: 0, maxY: ymax, color: PINK })),
          shapes,
          caption: '①～⑤ 依序是右表的五組。一開始的點是（左端點, 人數），拖到正確的位置；點旁邊顯示目前的坐標。',
        };
      })(),
      activity: {
        id: 'a-manip-q',
        type: 'manipulate',
        prompt: '把五個點分別拖到各組的（組中點, 相對次數），再按「送出我的操作」。',
        check: D.aManip.counts.map((_, i) => `P${i + 1}x==${A_MIDS[i]}&&P${i + 1}y==${A_REL[i]}`).join('&&'),
        record: D.aManip.counts.flatMap((_, i) => [`P${i + 1}x`, `P${i + 1}y`]),
        explanation: S`組中點是 $1、3、5、7、9$；相對次數 $\dfrac{1}{20}=5\%$、$\dfrac{5}{20}=25\%$、$\dfrac{8}{20}=40\%$、$\dfrac{5}{20}=25\%$、$\dfrac{1}{20}=5\%$。五個點是 $(1,5)$、$(3,25)$、$(5,40)$、$(7,25)$、$(9,5)$，由左至右連起來就是相對次數分配折線圖。`,
      },
      notes: '具體操作（CRA）。常見錯誤：點放在組的左端點（0、2、4…）；縱坐標放成人數（1、5、8…）。巡視時請學生說出「這個點代表什麼」。',
    },
    {
      id: 'a-ex1',
      phase: '工作範例',
      eyebrow: '甲班相對次數分配表',
      title: '每一組都除以全班 25 人',
      body: '先在課本上算甲班每一組的相對次數，再按「下一步」逐列對照。最後一列：相對次數的合計是 100%。',
      source: '課本原題：5-1 p.196–197（甲班相對次數分配表，改為數值填空）',
      interactive: (() => {
        const c = D.jia.counts;
        const r = relOf(c);
        return tableViz({
          cols: ['成績（分）', '次數（人）', '算式', '相對次數（%）'],
          xs: [13, 34, 60, 86],
          rows: [
            ...c.map((v, i) => [grp('jia', i), String(v), { text: S`$\frac{${v}}{25}\times100\%$`, step: i + 1 }, { text: String(r[i]), step: i + 1, color: PINK }]),
            ['合計', '25', { text: '', step: 6 }, { text: '100', step: 6, color: PINK }],
          ],
          steps: ['甲班英文成績次數分配表（全班 25 人）', '50～60 分', '60～70 分', '70～80 分', '80～90 分', '90～100 分', '各組相對次數加起來是 100%'],
          size: 18,
        });
      })(),
      activity: num(
        'a-ex1-q',
        `先在課本上算，再填甲班的相對次數${PCT}`,
        [
          ['60～70 分', '28', REL('jia', 1)],
          ['80～90 分', '20', REL('jia', 3)],
        ],
        S`$\dfrac{7}{25}\times100\%=28\%$，$\dfrac{5}{25}\times100\%=20\%$。整張表：$12、28、32、20、8$，合計 $100$。`,
      ),
      notes: '工作範例。課本也提到：相對次數可以寫成分數或小數，例如 90～100 分是 2/25 或 0.08；本單元一律用百分比。',
    },
    {
      id: 'a-ex2',
      phase: '圖式連結',
      eyebrow: '相對次數分配折線圖',
      title: '折點的橫坐標是組中點',
      body: '畫相對次數分配折線圖：橫軸標成績（分）、縱軸標相對次數（%），在（組中點, 相對次數）描點，再由左至右連起來。',
      source: '課本 5-1 p.197（相對次數分配折線圖的畫法步驟 1～4）；提問為自編',
      interactive: (() => {
        const c = D.jia.counts;
        const r = relOf(c);
        const mids = ranges('jia').map(([a, b]) => (a + b) / 2);
        const view = { xMin: 41, xMax: 112, yMin: -6.5, yMax: 45, aspect: 'fill' };
        const { uy } = units(view);
        const shapes = frame(view, { xr: [50, 100], xticks: [50, 60, 70, 80, 90, 100], ymax: 40, ystep: 4, xlabel: '成績（分）', ylabel: '相對次數（%）', xbreak: true });
        mids.forEach((m) => shapes.push({ type: 'text', x: m, y: 1.6 * uy, text: String(m), size: 14, color: BLUE, step: 1 }));
        shapes.push(...polyline(mids.map((m, i) => [m, r[i]]), { step: 2, color: PINK, dots: true }).map((s) => (s.type === 'function' ? { ...s, step: 3 } : s)));
        return lit({
          view,
          shapes,
          steps: ['步驟 1：畫橫軸、縱軸並標示單位（縱軸是 %）', '步驟 2：算出各組的組中點：55、65、75、85、95', '步驟 3：描出（組中點, 相對次數）', '步驟 4：由左至右用線段連起來'],
        });
      })(),
      activity: single(
        'a-ex2-q',
        '畫甲班的相對次數分配折線圖時，70～80 分這一組（相對次數 32%）要描哪一個點？（縱軸以 % 為單位）',
        [
          ['$(75,32)$', 'True'],
          ['$(70,32)$', 'False'],
          ['$(80,32)$', 'False'],
          ['$(75,8)$', 'False'],
        ],
        0,
        S`折點的橫坐標是組中點 $(70+80)\div2=75$，縱坐標是相對次數 $32$，所以是 $(75,32)$：表示成績 70～80 分的人數占全班的 $32\%$。$(75,8)$ 的 8 是人數，不是相對次數。`,
      ),
      notes: '課本：製作相對次數分配折線圖時，以各組的組中點來取折點。選 (70,32) 的同學用了左端點；選 (75,8) 的同學把人數當成縱坐標。',
    },
    {
      id: 'a-compare',
      phase: '圖式連結',
      eyebrow: '兩班的折線圖畫在一起',
      title: '人數不同，看相對次數',
      body: '丙班 20 人、丁班 40 人，兩班的相對次數分配折線圖畫在一起。判讀圖上的資訊，選出正確的敘述。',
      source: '自編兩班資料，對應課本 5-1 p.198（甲、乙兩班相對次數分配折線圖的比較）',
      interactive: (() => {
        const mids = ranges('bing').map(([a, b]) => (a + b) / 2);
        const view = { xMin: 41, xMax: 120, yMin: -6.5, yMax: 50, aspect: 'fill' };
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [50, 100], xticks: [50, 60, 70, 80, 90, 100], ymax: 45, ystep: 5, xlabel: '成績（分）', ylabel: '相對次數（%）', xbreak: true });
        shapes.push(...polyline(mids.map((m, i) => [m, relOf(D.bing.counts)[i]]), { color: PINK }));
        shapes.push(...polyline(mids.map((m, i) => [m, relOf(D.ding.counts)[i]]), { color: TEAL }));
        shapes.push({ type: 'segment', points: [[103, 40], [107, 40]], color: PINK, width: 2.2 }, { type: 'text', x: 113, y: 40, text: '丙班（20 人）', size: 15, color: PINK });
        shapes.push({ type: 'segment', points: [[103, 40 - 5 * uy], [107, 40 - 5 * uy]], color: TEAL, width: 2.2 }, { type: 'text', x: 113, y: 40 - 5 * uy, text: '丁班（40 人）', size: 15, color: TEAL });
        void ux;
        return { view, shapes, caption: '丙、丁兩班數學成績相對次數分配折線圖（自編資料）' };
      })(),
      activity: single(
        'a-compare-q',
        '根據圖，下列哪一個敘述正確？',
        [
          ['70～80 分的人數丁班比較多，但相對次數丙班比較高', `${D.ding.counts[2]}>${D.bing.counts[2]} and ${D.bing.counts[2]}*40>${D.ding.counts[2]}*20`],
          ['70～80 分的相對次數，丁班比丙班高', `${D.ding.counts[2]}*20>${D.bing.counts[2]}*40`],
          ['兩班 50～60 分的人數一樣多', `${D.bing.counts[0]}==${D.ding.counts[0]}`],
          ['80 分以上（含）的相對次數，丙班比丁班高', `(${D.bing.counts[3]}+${D.bing.counts[4]})*40>(${D.ding.counts[3]}+${D.ding.counts[4]})*20`],
        ],
        0,
        S`70～80 分：丙班 $40\%$，是 $20\times40\%=8$ 人；丁班 $30\%$，是 $40\times30\%=12$ 人。人數丁班多，相對次數丙班高。50～60 分兩班都是 $5\%$，但人數是 $1$ 人和 $2$ 人。80 分以上（含）兩班都是 $25\%+15\%=40\%$，一樣高。`,
      ),
      notes: '課本 p.198 用甲、乙兩班比較（70 分以上的各組相對次數乙班大於或等於甲班）；Thinking「乙班優於甲班嗎？」可以口頭討論（備課用書參考答案：同意，70～100 分的相對次數乙班都大於或等於甲班）。這一頁換成自編的兩班，避免直接看到甲班的相對次數。',
    },
    {
      id: 'a-faded',
      phase: '半完成範例',
      eyebrow: '只剩最後一格',
      title: '前四組都算好了',
      body: '八年級 50 人一分鐘跳繩的相對次數分配表，前四組已經算好（附表）。最後一組是多少？',
      source: '自編半完成範例，對應課本 5-1 p.197 相對次數分配表',
      interactive: (() => {
        const c = D.aFaded.counts;
        const r = relOf(c);
        return tableViz({
          cols: ['次數（下）', '人數（人）', '算式', '相對次數（%）'],
          xs: [13, 34, 60, 86],
          rows: [
            ...c.map((v, i) =>
              i < 4 ? [grp('aFaded', i), String(v), S`$\frac{${v}}{50}\times100\%$`, { text: String(r[i]), color: PINK }] : [grp('aFaded', i), String(v), { text: '?', color: RED }, { text: '?', color: RED }],
            ),
            ['合計', '50', '', '100'],
          ],
          caption: '前四組已經寫好；最後一組（紅色）換你。',
        });
      })(),
      activity: one('a-faded-q', `140～160 下這一組的相對次數${PCT}`, '14', REL('aFaded', 4), S`$\dfrac{7}{50}\times100\%=14\%$；也可以用合計檢查：$100-(8+18+34+26)=14$。`),
      notes: '半完成範例（已完成的步驟公布前就看得到）。兩種算法都可以：直接算，或用「相對次數合計是 100%」倒推。',
    },
    {
      id: 'a-practice',
      phase: '隨堂練習',
      eyebrow: 'p.198 隨堂',
      title: '換你算：妙麗班上同學的體重',
      body: '前兩格是課本隨堂，第 3 格換數字。先在課本上完成相對次數分配表並畫折線圖。左圖用另一組數字示範。',
      source: '課本原題：5-1 p.198 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('miaoli-rel', '課本 p.198 隨堂練習：妙麗班上同學體重相對次數分配表')],
      interactive: V.stepsViz(
        [S`示範：全班 $40$ 人，某組 $6$ 人`, S`$\dfrac{6}{40}\times100\%=15\%$`, S`這一組是 $30$～$40$ 分：組中點 $35$`, S`描點 $(35,15)$`],
        ['示範（另一組數字）', '次數÷全體次數×100%', '橫坐標用組中點', '（組中點, 相對次數）'],
        { size: 24 },
      ),
      activity: num(
        'a-practice-q',
        `先在課本上完成表格與折線圖，再填相對次數${PCT}`,
        [
          ['(課本) 55～60 公斤', '35', REL('miaoli', 2)],
          ['(課本) 60～65 公斤', '30', REL('miaoli', 3)],
          ['(換數字) 全班 16 人，某組 12 人，這一組的相對次數', '75', PCTOF(12, 16)],
        ],
        S`(1) $\dfrac{7}{20}\times100\%=35\%$。(2) $\dfrac{6}{20}\times100\%=30\%$。(3) $\dfrac{12}{16}\times100\%=75\%$。妙麗的表：$5、20、35、30、10$，合計 $100$；折點 $(47.5,5)$、$(52.5,20)$、$(57.5,35)$、$(62.5,30)$、$(67.5,10)$。`,
      ),
      notes: '教用版（備課用書 p.290）：5、20、35、30、10。畫圖時組中點是 47.5、52.5…（組距 5），巡視橫坐標有沒有點在 45、50。',
    },
    {
      id: 'a-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '檢查小明的折線圖',
      body: '小明把立定跳遠的相對次數分配表算好了，畫出附圖的折線圖。在畫布圈出錯誤、更正並說明，也可以拍照。',
      source: '自編錯誤分析，對應課本 5-1 p.197 相對次數分配折線圖',
      interactive: (() => {
        const c = D.aError.counts;
        const r = relOf(c);
        const view = chartTableView({ xr: [150, 200], ymax: 45, tableW: 0.95 });
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [150, 200], xticks: [150, 160, 170, 180, 190, 200], ymax: 45, ystep: 5, xlabel: '成績（公分）', ylabel: '相對次數（%）', xbreak: true });
        shapes.push(...polyline(ranges('aError').map(([a], i) => [a, r[i]]), { color: PINK }));
        shapes.push(
          ...table({
            rows: [['成績（公分）', '人數', '相對次數（%）'], ...c.map((v, i) => [grp('aError', i), String(v), String(r[i])]), ['合計', '20', '100']],
            xs: [200 + 14 * ux, 200 + 26 * ux, 200 + 39 * ux],
            yTop: 45 - 2 * uy,
            rh: 6.2 * uy,
            size: 15,
            left: 200 + 6 * ux,
            right: 200 + 47 * ux,
          }),
        );
        shapes.push({ type: 'text', x: 200 + 26.5 * ux, y: 45 - 50 * uy, text: '小明的折線圖哪裡錯了？正確的折點是 ?', size: 15, color: RED });
        return { view, shapes, caption: '小明的表（右）與折線圖（左）。' };
      })(),
      activity: canvas(
        'a-error-q',
        '小明的相對次數分配表是對的，但折線圖畫錯了。① 圈出錯誤 ② 寫出正確的五個折點 ③ 說明錯在哪裡、為什麼要這樣取點',
        rubric(
          [
            crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出畫錯的地方，但沒有說明錯在哪裡'], [2, '指出畫錯的地方，並說明錯在哪裡']]),
            crit('fix', '更正', [[0, '沒有更正，或取點方式仍然錯誤'], [1, '改用正確的取點方式，但有折點寫錯'], [2, '五個折點都正確']]),
            crit('why', '說明理由', [[0, '沒有寫出應該用哪一種點'], [1, '寫出應該用哪一種點，但沒有用折點代表的意義解釋'], [2, '用折點的意義解釋為什麼要這樣取點']]),
          ],
          '錯在折點的橫坐標：小明用了各組的左端點（150、160、170、180、190），相對次數分配折線圖要用組中點。正確折點：(155,10)、(165,25)、(175,40)、(185,20)、(195,5)。理由：一個折點代表「整組」的相對次數，例如 (175,40) 表示 170～180 公分的人數占全體的 40%，用組中點代表這一組；用左端點會讓人以為是「150 公分」這個值。',
          [["find", 2, "圈出橫坐標，指出折點畫在各組的左端點 150、160…"], ["find", 1, "只寫「點的位置不對」"], ["find", 0, "只寫「畫錯了」"], ["fix", 2, "(155,10)、(165,25)、(175,40)、(185,20)、(195,5)"], ["fix", 1, "改用組中點，但有一個折點的縱坐標寫錯"], ["fix", 0, "只寫「要改用正確的點」，沒有寫出折點"], ["why", 2, "說明折點代表整組，例如 (175,40) 是 170～180 公分占 40%，所以用組中點"], ["why", 1, "只寫「折點要用組中點」"], ["why", 0, "只寫出五個折點，沒有寫出要用哪一種點"]],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。另一個常見錯誤是縱軸畫成人數（2、5、8…），可以順便問全班。',
    },
    {
      id: 'a-exit',
      phase: '出場券',
      eyebrow: '自己算一題',
      title: '哪一班 90 分以上的比率高？',
      body: '寫出算式，再說明為什麼不能只比人數。',
      source: '自編出場券（換數字，課堂沒有示範過），對應課本 5-1 p.196',
      visual: 'steps',
      bullets: ['先寫出兩班的算式。', '為什麼不能只比人數？'],
      activity: {
        id: 'a-exit-q',
        type: 'short',
        prompt: '某次段考，A 班 40 人中有 9 人 90 分以上（含），B 班 30 人中有 7 人 90 分以上（含）。哪一班 90 分以上（含）的比率比較高？寫出兩班的算式（化成百分比，四捨五入到小數點後第一位），並說明為什麼不能只比人數。',
        aiAllowed: true,
        rubric: rubric(
          [
            crit('calc', '算出相對次數', [[0, '兩班的百分比都沒有算對'], [1, '只算對其中一班，或兩班都算對但沒有兩班都寫出算式'], [2, '兩班都寫出算式並化成正確的百分比']]),
            crit('judge', '判斷與理由', [[0, '沒有判斷，或判斷錯誤'], [1, '判斷正確，但沒有說明理由'], [2, '判斷正確，並用兩班人數不同說明要比相對次數']]),
          ],
          'A 班：9/40×100%＝22.5%；B 班：7/30×100%≒23.3%。B 班的比率比較高。理由：兩班全班人數不同（40 人、30 人），人數多的班級，同一組的人數自然可能比較多，要看占全班的比率（相對次數）才能公平比較；只比人數會誤以為 A 班（9 人）比較好。',
          [["calc", 2, "9÷40×100%＝22.5%、7÷30×100%≒23.3%"], ["calc", 1, "9÷40×100%＝22.5%，B 班寫成 7%"], ["calc", 1, "只寫 A 班 22.5%、B 班 23.3%，沒有算式"], ["calc", 1, "A 班 9÷40×100%＝22.5%，B 班只寫 23.3%"], ["calc", 0, "只寫「9 人比 7 人多」"], ["judge", 2, "B 班比較高，兩班人數不同，要比占全班的百分比"], ["judge", 1, "只寫「B 班比較高」"], ["judge", 0, "寫「A 班比較高，因為 9 人比較多」"]],
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。這一題是換數字的新題，課堂沒有算過這兩個比率。',
    },
    reflect('a-reflect', '我能算出相對次數、完成相對次數分配表，並以組中點畫出相對次數分配折線圖', '自編自評，對應課本 5-1 p.196–198；課本 p.208 自我評量第 1、2 題的類題在課後檢核與回家作業'),
  ],
);
fact('a-define', 'post', 'jia', 'rel', [0]);
fact('a-define', 'post', 'yi', 'rel', [0]);
fact('a-ex1', 'post', 'jia', 'rel', all('jia'));
fact('a-ex2', 'post', 'jia', 'rel', all('jia'));
fact('a-ex2', 'pre', 'jia', 'rel', [2]); // 題目寫出 70～80 分的相對次數 32%
fact('a-compare', 'pre', 'bing', 'rel', all('bing'));
fact('a-compare', 'pre', 'ding', 'rel', all('ding'));
fact('a-faded', 'pre', 'aFaded', 'rel', [0, 1, 2, 3]);
fact('a-faded', 'post', 'aFaded', 'rel', [4]);
fact('a-manip', 'post', 'aManip', 'rel', all('aManip'));
fact('a-practice', 'post', 'miaoli', 'rel', all('miaoli'));
fact('a-error', 'pre', 'aError', 'rel', all('aError'));
for (const k of ['jia', 'yi']) fact('a-predict', 'pre', k, 'freq', all(k));
for (const k of ['jia', 'yi']) fact('a-define', 'pre', k, 'freq', all(k));

/** 折線圖（只有圖，右邊留 right 倍寬的空間給圖例、說明或表）。series：[[名稱, [[x, y], …], 顏色, 選項]]。 */
function graphViz({ xr, xticks, ymax, ystep, xlabel, ylabel, series, right = 0.3, extra = () => [], steps, caption, legend = true, xbreak, params }) {
  const w = xr[1] - xr[0];
  const view = { xMin: xr[0] - 0.14 * w, xMax: xr[1] + w * right, yMin: -0.17 * ymax, yMax: ymax * 1.12, aspect: 'fill' };
  const { ux, uy } = units(view);
  const shapes = frame(view, { xr, xticks, ymax, ystep, xlabel, ylabel, xbreak: xbreak ?? xr[0] !== 0 });
  series.forEach(([name, pts, color, opt = {}], i) => {
    shapes.push(...polyline(pts, { color, ...opt }));
    if (legend && series.length > 1) {
      const y = ymax - i * 6 * uy;
      shapes.push({ type: 'segment', points: [[xr[1] + 4 * ux, y], [xr[1] + 8 * ux, y]], color, width: 2.2, ...(opt.step !== undefined ? { step: opt.step } : {}) });
      shapes.push({ type: 'text', x: xr[1] + 8.8 * ux + name.length * 0.9 * ux, y, text: name, size: 15, color, ...(opt.step !== undefined ? { step: opt.step } : {}) });
    }
  });
  shapes.push(...extra({ view, ux, uy, cx: xr[1] + (w * right) / 2 + 2 * ux }));
  const spec = { view, ...(params ? { params } : {}), shapes, ...(steps ? { steps } : {}), ...(caption ? { caption } : {}) };
  return steps ? lit(spec) : spec;
}
/** 累積折線圖的折點：起點（第一組左端點, 0），再接（右端點, 累積值）。 */
const cumPts = (key, vals) => [[D[key].lo, 0], ...vals.map((v, i) => [D[key].lo + (i + 1) * D[key].w, v])];
const gPts = (key, s) => D[key].graph.x.map((x, i) => [x, D[key].graph.ys[s][i]]);

/* ───────────────────── 第 2 堂：累積次數分配表與折線圖 ───────────────────── */
const lessonB = lesson(
  'g8-5b',
  2,
  '累積次數分配表與折線圖',
  '把次數分配表的各組次數依序累加，得到累積次數分配表；以各組右端點取折點畫累積次數分配折線圖，並說明折點代表「未達某個值」的人數。例題與隨堂皆附課本截圖。',
  ['能把各組次數依序累加，完成累積次數分配表', '能以各組右端點取折點、以第一組左端點為起點，畫出累積次數分配折線圖', '能說明累積次數的折點代表「未達某個值」的次數，並求出「某個值以上（含）」的次數'],
  [
    {
      id: 'b-recall',
      phase: '提取練習',
      eyebrow: '先想起上一堂',
      title: '相對次數與組中點',
      body: '上一堂學了相對次數分配表與折線圖。先做三題暖身，今天要把「各組」改成「一組一組加上去」。',
      source: '對應課本 5-1 p.196–197（上一堂內容）；三小題為自編',
      interactive: V.stepsViz(
        [S`相對次數$=\dfrac{\text{該組次數}}{\text{全體次數}}\times100\%$`, '各組相對次數的合計是 100%', S`相對次數折線圖的折點：（組中點, 相對次數）`],
        ['上一堂的重點 1', '上一堂的重點 2', '上一堂的重點 3'],
        { size: 24 },
      ),
      activity: num(
        'b-recall-q',
        '暖身：直接寫出答案（百分比只填數字，不寫 %）',
        [
          ['全班 36 人，某組 9 人，這一組的相對次數是百分之多少？', '25', PCTOF(9, 36)],
          ['相對次數分配表前四組依序是 15、30、25、20（%），最後一組是百分之多少？', '10', EXPR('100-15-30-25-20')],
          ['70～80 分這一組的組中點是多少分？', '75', MID(70, 80)],
        ],
        S`(1) $\dfrac{9}{36}\times100\%=25\%$。(2) $100-(15+30+25+20)=10$。(3) $(70+80)\div2=75$。`,
      ),
      notes: '提取練習約 3 分鐘。第 2 題用到「相對次數合計 100%」，等一下累積相對次數（第 4 堂）也會用到。',
    },
    {
      id: 'b-predict',
      phase: '預測',
      eyebrow: '先猜再算',
      title: '停留未滿 4 小時的有幾人？',
      body: '安琪和博士查到森林遊樂區遊客停留時間的次數分配表。停留時間未滿 4 小時的遊客有多少人？先憑感覺選。',
      source: '課本 5-2 p.194–195 章前漫畫、p.199 例 1 的次數分配表；提問為自編',
      figures: [fig('ex1', '課本 p.199 例 1：遊客停留時間的次數分配表')],
      visual: 'cards',
      activity: poll(
        'b-predict-q',
        '停留時間未滿 4 小時的遊客有多少人？',
        ['800 人', '1000 人', '200 人', '次數分配表看不出來'],
        '這一題不公布正解。下一頁用「一組一組加上去」的方法算一次。',
      ),
      notes: '預測（不設正解，只看分布）：看票數後口頭報各選項的人數，不要按「公布結果」。選 800 的同學只看了 2～4 小時這一組；未滿 4 小時包含 0～2 和 2～4 兩組。',
    },
    {
      id: 'b-ex1',
      phase: '工作範例',
      eyebrow: '例 1 累積次數分配表',
      title: '一組一組把次數加上去',
      body: '先在課本上算，再按「下一步」對照：每一組的累積次數＝前一組的累積次數＋這一組的次數。',
      source: '課本原題：5-2 p.199 例 1（改為數值填空）',
      figures: [fig('ex1', '課本 p.199 例 1 題目')],
      interactive: (() => {
        const c = D.forest.counts;
        const cu = cumOf(c);
        return tableViz({
          cols: ['停留時間（小時）', '次數（人）', '算式', '累積次數（人）'],
          xs: [15, 38, 62, 86],
          rows: [
            ...c.map((v, i) => [grp('forest', i), String(v), { text: i === 0 ? '第一組照抄' : `${cu[i - 1]}＋${v}`, step: i + 1 }, { text: String(cu[i]), step: i + 1, color: PINK }]),
            ['合計', String(N('forest')), '', ''],
          ],
          steps: ['遊客停留時間的次數分配表', '0～2：只有第一組，累積 200', '0～4：200＋800', '0～6：1000＋600', '0～8：1600＋400，等於合計 2000'],
        });
      })(),
      activity: num(
        'b-ex1-q',
        '先在課本上算例 1，再填累積次數（人）',
        [
          ['0～4 小時', '1000', CUM('forest', 1)],
          ['0～6 小時', '1600', CUM('forest', 2)],
        ],
        S`$200+800=1000$，$1000+600=1600$，$1600+400=2000$。最後一組的累積次數等於全部的人數 $2000$。`,
      ),
      notes: '工作範例。課本：將資料經排序或分組後依序累加，此時的次數稱為累積次數，製成的表稱為累積次數分配表。檢查：最後一組的累積次數一定等於合計。',
    },
    {
      id: 'b-manip',
      phase: '具體操作',
      eyebrow: '拖拉折點',
      title: '累積次數要點在右端點',
      body: '右表是 24 人的通勤時間。先一組一組累加，再把五個點拖到（右端點, 累積次數），送出。灰色點是起點。',
      source: '自編操作，對應課本 5-2 p.200 累積次數分配折線圖的畫法（步驟 2、3）',
      interactive: (() => {
        const ymax = 25;
        const view = chartTableView({ xr: [0, 50], ymax, tableW: 1.1 });
        const { ux, uy } = units(view);
        const circ = ['①', '②', '③', '④', '⑤'];
        const shapes = frame(view, { xr: [0, 50], xticks: [0, 10, 20, 30, 40, 50], ymax, ystep: 5, xlabel: '時間（分鐘）', ylabel: '累積次數（人）' });
        shapes.push({ type: 'point', x: 0, y: 0, color: '#9aa1b9', text: '起點 (0, 0)', size: 13 });
        shapes.push({ type: 'segment', points: [[0, 0], ['P1x', 'P1y']], color: BLUE, width: 2 });
        for (let i = 1; i < 5; i++) shapes.push({ type: 'segment', points: [[`P${i}x`, `P${i}y`], [`P${i + 1}x`, `P${i + 1}y`]], color: BLUE, width: 2 });
        for (let i = 1; i <= 5; i++) shapes.push({ type: 'text', x: `P${i}x`, y: `P${i}y+${(3.6 * uy).toFixed(2)}`, text: `${circ[i - 1]}({P${i}x}, {P${i}y})`, size: 13, color: BLUE });
        shapes.push(
          ...table({
            rows: [['', '時間（分鐘）', '次數（人）'], ...D.bManip.counts.map((c, i) => [circ[i], grp('bManip', i), String(c)]), ['', '合計', String(N('bManip'))]],
            xs: [50 + 9 * ux, 50 + 19 * ux, 50 + 34 * ux],
            yTop: ymax - 1 * uy,
            rh: 6 * uy,
            size: 16,
            left: 50 + 6 * ux,
            right: 50 + 41 * ux,
          }),
        );
        return {
          view,
          points: D.bManip.counts.map((c, i) => ({ id: `P${i + 1}`, x: 10 * i + 5, y: c, snap: 1, minX: 0, maxX: 50, minY: 0, maxY: ymax, color: BLUE })),
          shapes,
          caption: '①～⑤ 依序是右表的五組。一開始的點是（組中點, 次數），把它們拖到累積次數折線圖的折點。',
        };
      })(),
      activity: {
        id: 'b-manip-q',
        type: 'manipulate',
        prompt: '把五個點分別拖到各組的（右端點, 累積次數），再按「送出我的操作」。',
        check: cumOf(D.bManip.counts).map((v, i) => `P${i + 1}x==${10 * (i + 1)}&&P${i + 1}y==${v}`).join('&&'),
        record: D.bManip.counts.flatMap((_, i) => [`P${i + 1}x`, `P${i + 1}y`]),
        explanation: S`累積次數 $3、3+6=9、9+8=17、17+5=22、22+2=24$；折點在右端點：$(10,3)$、$(20,9)$、$(30,17)$、$(40,22)$、$(50,24)$，從起點 $(0,0)$ 開始連。$(20,9)$ 表示通勤時間未達 20 分鐘的有 9 人。`,
      },
      notes: '具體操作（CRA）。常見錯誤：還放在組中點（5、15…）；縱坐標沒有累加。問學生：為什麼要用右端點？（到 10 分鐘為止，第一組的 3 人都已經算進去了。）',
    },
    {
      id: 'b-ex2',
      phase: '工作範例',
      eyebrow: '甲班累積次數分配表與折線圖',
      title: '（右端點, 累積次數）描點',
      body: '先在課本上完成甲班的累積次數分配表，再按「下一步」對照表和折線圖：起點是 (50, 0)，因為沒有人低於 50 分。',
      source: '課本原題：5-2 p.200（甲班累積次數分配表與折線圖；IRS 依課本「60 分以上（含）有 25−3＝22 人」改為同型問題）',
      interactive: (() => {
        const c = D.jia.counts;
        const cu = cumOf(c);
        const ymax = 28;
        const view = chartTableView({ xr: [50, 100], ymax, tableW: 1.0 });
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [50, 100], xticks: [50, 60, 70, 80, 90, 100], ymax, ystep: 4, xlabel: '成績（分）', ylabel: '累積次數（人）', xbreak: true });
        shapes.push(
          ...table({
            rows: [['成績（分）', '次數', '累積次數'], ...c.map((v, i) => [grp('jia', i), String(v), { text: String(cu[i]), step: i + 1, color: PINK }]), ['合計', '25', '']],
            xs: [100 + 15 * ux, 100 + 27 * ux, 100 + 38 * ux],
            yTop: ymax - 1 * uy,
            rh: 6.2 * uy,
            size: 15,
            left: 100 + 7 * ux,
            right: 100 + 45 * ux,
          }),
        );
        cu.forEach((v, i) => shapes.push({ type: 'point', x: 60 + 10 * i, y: v, color: PINK, text: String(v), size: 14, step: i + 1 }));
        shapes.push({ type: 'point', x: 50, y: 0, color: PINK, text: '0', size: 14, step: 6 });
        shapes.push({ type: 'function', expr: polyExpr(cumPts('jia', cu)), domain: [50, 100], color: PINK, width: 2.2, step: 6 });
        return lit({
          view,
          shapes,
          steps: ['甲班英文成績次數分配表', '60 分：3', '70 分：3＋7', '80 分：10＋8', '90 分：18＋5', '100 分：23＋2', '從起點 (50, 0) 由左至右連起來'],
        });
      })(),
      activity: num(
        'b-ex2-q',
        '先在課本上完成甲班的累積次數分配表，再填人數',
        [
          ['成績未達 80 分的有幾人？', '18', BELOW('jia', 3)],
          ['成績 80 分以上（含）的有幾人？', '7', ABOVE('jia', 3)],
        ],
        S`累積次數 $3、10、18、23、25$。未達 80 分的就是 70～80 分這一組的累積次數 $18$；80 分以上（含）是全班減去未達 80 分：$25-18=7$。`,
      ),
      notes: '工作範例。課本：製作累積次數分配折線圖時，以各組的右端點來取折點，這樣才符合累積的意義；(60,3) 表示成績未達 60 分的有 3 人，(50,0) 表示沒有人低於 50 分。課本例子：60 分以上（含）有 25－3＝22 人。',
    },
    {
      id: 'b-point',
      phase: '圖式連結',
      eyebrow: '折點代表什麼',
      title: '累積次數折線圖上的一個點',
      body: '八年戊班 25 人身高的累積次數分配折線圖。折點的橫坐標是右端點，縱坐標是累積次數。',
      source: '備課用書 p.292–293 會考觀測站（八年戊班身高，搭配課本 p.201 隨堂）；提問為自編',
      interactive: graphViz({
        xr: [150, 185],
        xticks: [150, 155, 160, 165, 170, 175, 180, 185],
        ymax: 25,
        ystep: 5,
        xlabel: '身高（公分）',
        ylabel: '累積次數（人）',
        series: [['戊班', cumPts('wu', cumOf(D.wu.counts)), PINK]],
        right: 0.22,
        caption: '八年戊班身高累積次數分配折線圖',
      }),
      activity: single(
        'b-point-q',
        '圖上的點 (165, 11) 表示什麼？',
        [
          ['身高未達 165 公分的有 11 人', 'sum(C["wu"][:3])==11'],
          ['身高剛好 165 公分的有 11 人', 'False'],
          ['身高 160～165 公分的有 11 人', 'C["wu"][2]==11'],
          ['身高 165 公分以上（含）的有 11 人', 'sum(C["wu"][3:])==11'],
        ],
        0,
        S`累積次數的折點畫在右端點：$(165,11)$ 表示從最矮的一組累加到 160～165 這一組，共 $11$ 人，也就是身高未達 165 公分的有 $11$ 人。160～165 這一組只有 $11-5=6$ 人；165 公分以上（含）有 $25-11=14$ 人；累積次數看不出「剛好 165 公分」的人數。`,
      ),
      notes: '圖式連結：表上的「累積次數」↔ 圖上的「點的高度」。選 160～165 的同學把累積次數當成這一組的次數。',
    },
    {
      id: 'b-faded',
      phase: '半完成範例',
      eyebrow: '只剩一格',
      title: '前面都累加好了',
      body: '30 人每天睡眠時間的累積次數分配表，只剩一格。先想：這一格等於前一格加上什麼？',
      source: '自編半完成範例，對應課本 5-2 p.199 累積次數分配表',
      interactive: (() => {
        const c = D.bFaded.counts;
        const cu = cumOf(c);
        return tableViz({
          cols: ['睡眠時間（小時）', '次數（人）', '算式', '累積次數（人）'],
          xs: [15, 38, 62, 86],
          rows: [
            ...c.map((v, i) => (i === 3 ? [grp('bFaded', i), String(v), { text: `${cu[2]}＋${v}`, color: RED }, { text: '?', color: RED }] : [grp('bFaded', i), String(v), i === 4 ? `?＋${v}` : i ? `${cu[i - 1]}＋${v}` : '第一組照抄', { text: String(cu[i]), color: PINK }])),
            ['合計', String(N('bFaded')), '', ''],
          ],
          caption: '其他格都已經寫好；紅色那一格換你。',
        });
      })(),
      activity: one('b-faded-q', '7～8 小時這一組的累積次數（人）', '27', CUM('bFaded', 3), S`$19+8=27$。檢查：$27+3=30$，最後一組等於合計。`),
      notes: '半完成範例（已完成的步驟公布前就看得到）。也可以從後面倒推：30−3＝27。',
    },
    {
      id: 'b-practice',
      phase: '隨堂練習',
      eyebrow: 'p.201 隨堂',
      title: '換你算：妙麗班上同學的體重',
      body: '前兩格是課本隨堂，第 3 格換數字。先在課本上完成累積次數分配表並畫折線圖。左圖用另一組數字示範。',
      source: '課本原題：5-2 p.201 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('miaoli-cum', '課本 p.201 隨堂練習：妙麗班上同學體重累積次數分配表')],
      interactive: V.stepsViz(
        ['示範：各組次數 $4、6、5、3$', '累積：$4$，$4+6=10$', '$10+5=15$，$15+3=18$', '最後一格 $18$ 就是合計'],
        ['示範（另一組數字）', '第一組照抄，第二組加上去', '一組一組加上去', '檢查：最後一組等於合計'],
        { size: 24 },
      ),
      activity: num(
        'b-practice-q',
        '先在課本上完成表格與折線圖，再填累積次數（人）',
        [
          ['(課本) 55～60 公斤', '12', CUM('miaoli', 2)],
          ['(課本) 60～65 公斤', '18', CUM('miaoli', 3)],
          ['(換數字) 各組次數依序是 2、6、9、4、3，第 3 組的累積次數', '17', EXPR('2+6+9')],
        ],
        S`(1) $1+4+7=12$。(2) $12+6=18$。(3) $2+6+9=17$。妙麗的表：$1、5、12、18、20$；折點 $(50,1)$、$(55,5)$、$(60,12)$、$(65,18)$、$(70,20)$，起點 $(45,0)$。`,
      ),
      notes: '教用版（備課用書 p.293）：1、5、12、18、20。畫圖巡視：起點 (45,0)、折點在右端點。',
    },
    {
      id: 'b-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '檢查小華的累積次數折線圖',
      body: '小華的累積次數分配表是對的，但折線圖畫錯了。在畫布圈出錯誤、更正並說明，也可以拍照。',
      source: '自編錯誤分析，對應課本 5-2 p.200 累積次數分配折線圖',
      interactive: (() => {
        const c = D.bError.counts;
        const cu = cumOf(c);
        const ymax = 25;
        const view = chartTableView({ xr: [0, 10], ymax, tableW: 1.0 });
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [0, 10], xticks: [0, 2, 4, 6, 8, 10], ymax, ystep: 5, xlabel: '時間（小時）', ylabel: '累積次數（人）' });
        shapes.push(...polyline(cu.map((v, i) => [2 * i + 1, v]), { color: BLUE }));
        shapes.push(
          ...table({
            rows: [['時間（小時）', '次數', '累積次數'], ...c.map((v, i) => [grp('bError', i), String(v), String(cu[i])]), ['合計', '25', '']],
            xs: [10 + 14 * ux, 10 + 26 * ux, 10 + 37 * ux],
            yTop: ymax - 1 * uy,
            rh: 6.2 * uy,
            size: 15,
            left: 10 + 6 * ux,
            right: 10 + 44 * ux,
          }),
        );
        shapes.push({ type: 'text', x: 10 + 25 * ux, y: ymax - 47 * uy, text: '小華的折線圖哪裡錯了？正確的畫法是 ?', size: 15, color: RED });
        return { view, shapes, caption: '小華的表（右）與折線圖（左）：每週閱讀時間。' };
      })(),
      activity: canvas(
        'b-error-q',
        '小華的累積次數分配表是對的，但折線圖畫錯了。① 圈出錯誤 ② 寫出正確的起點與五個折點 ③ 說明錯在哪裡、為什麼要這樣取點',
        rubric(
          [
            crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出一個畫錯的地方，但沒有說明錯在哪裡'], [2, '指出畫錯的地方，並說明錯在哪裡']]),
            crit('fix', '更正', [[0, '沒有更正，或取點方式仍然錯誤'], [1, '改用正確的取點方式，但起點或某個折點寫錯'], [2, '起點與五個折點都正確']]),
            crit('why', '說明理由', [[0, '沒有寫出應該用哪一種點'], [1, '寫出應該用哪一種點，但沒有用累積的意義解釋'], [2, '用累積的意義解釋為什麼要這樣取點']]),
          ],
          '錯在折點畫在組中點（1、3、5、7、9），也沒有起點。累積次數折線圖要以各組的右端點取折點，起點是 (0,0)：(0,0)、(2,4)、(4,10)、(6,19)、(8,24)、(10,25)。理由：累積次數 10 是「0～2 和 2～4 兩組加起來」，代表閱讀時間未達 4 小時的有 10 人，要到 4 小時才把第二組全部算進去，所以點在右端點 4；起點 (0,0) 表示沒有人少於 0 小時。',
          [["find", 2, "指出點畫在組中點 1、3、5…，應該在右端點"], ["find", 1, "只寫「點的位置不對」"], ["find", 0, "只寫「畫錯了」"], ["fix", 2, "(0,0)、(2,4)、(4,10)、(6,19)、(8,24)、(10,25)"], ["fix", 1, "改到右端點，但沒有畫起點 (0,0)"], ["fix", 0, "只寫「點要往右移」，沒有寫出折點"], ["why", 2, "說明 (4,10) 表示未達 4 小時有 10 人，要到右端點才把這一組全部算進去"], ["why", 1, "只寫「累積次數要點在右端點」"], ["why", 0, "只寫出六個點，沒有寫出要用哪一種點"]],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。小華的錯有兩個：用組中點、沒有起點；find 看「點畫在組中點」這個錯（指出並說明右端點的理由給 2 分）；沒有起點的錯在 fix 計分（改到右端點但漏了起點 (0,0) 給 fix 1 分）。',
    },
    {
      id: 'b-exit',
      phase: '出場券',
      eyebrow: '自己算一題',
      title: '未達與以上（含）',
      body: '寫出累加的算式，再說明「以上（含）」怎麼從累積次數算出來。',
      source: '自編出場券（換數字，課堂沒有示範過），對應課本 5-2 p.199–200',
      visual: 'steps',
      bullets: ['先寫出累加的算式。', '「以上（含）」怎麼算？'],
      activity: {
        id: 'b-exit-q',
        type: 'short',
        prompt: '某校八年級 62 人一分鐘仰臥起坐的次數分配：10～20 下 7 人、20～30 下 12 人、30～40 下 14 人、40～50 下 18 人、50～60 下 11 人。(1) 未達 40 下的有幾人？(2) 40 下以上（含）的有幾人？寫出算式，並說明 (2) 怎麼用 (1) 的結果算。',
        aiAllowed: true,
        rubric: rubric(
          [
            crit('below', '未達某個值', [[0, '沒有寫出累加的算式，或加了別的組'], [1, '累加的組正確，但算術算錯'], [2, '寫出累加的算式並算對']]),
            crit('above', '以上（含）', [[0, '沒有算或算錯'], [1, '答案正確，但沒有寫出用到第一小題結果的算式'], [2, '答案正確，並寫出用全體人數減去第一小題結果的算式']]),
          ],
          '(1) 7＋12＋14＝33 人（30～40 下這一組的累積次數）。(2) 62－33＝29 人；40 下以上（含）就是全體扣掉未達 40 下的人（也可以 18＋11＝29 驗算）。',
          [["below", 2, "7＋12＋14＝33 人"], ["below", 1, "寫 7＋12＋14，答案寫成 32"], ["below", 0, "只寫「把前面加起來」，沒有算出人數"], ["above", 2, "62−33＝29，全體扣掉未達 40 下的人"], ["above", 1, "只寫 18＋11＝29，沒有用到第一小題的結果"], ["above", 0, "寫成 33 人或 14 人"]],
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。這一題是換數字的新題。',
    },
    reflect('b-reflect', '我能完成累積次數分配表，以右端點畫出累積次數分配折線圖，並說明折點的意義', '自編自評，對應課本 5-2 p.199–201；課本 p.209 自我評量第 3 題在下一堂'),
  ],
);
fact('b-predict', 'pre', 'forest', 'freq', all('forest'));
fact('b-ex1', 'pre', 'forest', 'freq', all('forest'));
fact('b-ex1', 'post', 'forest', 'cum', all('forest'));
fact('b-manip', 'pre', 'bManip', 'freq', all('bManip'));
fact('b-manip', 'post', 'bManip', 'cum', all('bManip'));
fact('b-ex2', 'pre', 'jia', 'freq', all('jia'));
fact('b-ex2', 'post', 'jia', 'cum', all('jia'));
fact('b-point', 'pre', 'wu', 'cum', all('wu'));
fact('b-faded', 'pre', 'bFaded', 'cum', [0, 1, 2, 4]);
fact('b-faded', 'post', 'bFaded', 'cum', [3]);
fact('b-practice', 'pre', 'miaoli', 'freq', all('miaoli'));
fact('b-practice', 'post', 'miaoli', 'cum', all('miaoli'));
fact('b-error', 'pre', 'bError', 'cum', all('bError'));

/* ───────────────────── 第 3 堂：累積次數分配折線圖的判讀 ───────────────────── */
const C_T = D.cManipT.graph.ys['累積'];
const lessonC = lesson(
  'g8-5c',
  3,
  '累積次數分配折線圖的判讀',
  '從累積次數分配折線圖讀出「未達某個值」與「某個值以上（含）」的人數；相鄰兩個折點的累積次數相減就是那一組的次數，折線愈陡，那一組的人數愈多。例題與隨堂皆附課本截圖。',
  ['能從累積次數分配折線圖讀出未達某個值、某個值以上（含）、兩個值之間的次數', '能由累積次數分配折線圖還原各組次數，並找出次數最多的一組', '能比較兩條累積次數分配折線圖'],
  [
    {
      id: 'c-recall',
      phase: '提取練習',
      eyebrow: '先想起上一堂',
      title: '累加、未達、以上（含）',
      body: '上一堂學了累積次數分配表與折線圖。先做三題暖身。',
      source: '對應課本 5-2 p.199–200（上一堂內容）；三小題為自編',
      interactive: V.stepsViz(
        ['累積次數：一組一組把次數加上去', '折點：（右端點, 累積次數）', '以上（含）$=$ 全體 $-$ 未達'],
        ['上一堂的重點 1', '上一堂的重點 2', '上一堂的重點 3'],
        { size: 25 },
      ),
      activity: num(
        'c-recall-q',
        '暖身：直接寫出答案（百分比只填數字，不寫 %）',
        [
          ['各組次數依序是 4、7、9、5，第 3 組的累積次數是多少？', '20', EXPR('4+7+9')],
          ['全班 30 人，成績未達 60 分的有 8 人，60 分以上（含）的有幾人？', '22', EXPR('30-8')],
          ['全班 20 人，某組 5 人，這一組的相對次數是百分之多少？', '25', PCTOF(5, 20)],
        ],
        S`(1) $4+7+9=20$。(2) $30-8=22$。(3) $\dfrac{5}{20}\times100\%=25\%$。`,
      ),
      notes: '提取練習約 3 分鐘。第 2 題是今天判讀「以上（含）」的關鍵。',
    },
    {
      id: 'c-predict',
      phase: '預測',
      eyebrow: '先猜再讀圖',
      title: '哪一組的人數最多？',
      body: '同立國中八年級數學競賽成績的累積次數分配折線圖。不要計算，先憑感覺選：哪一組的人數最多？',
      source: '課本 5-3 p.211 一題多解（同立國中，只用題目與圖）；提問為自編',
      figures: [fig('tongli', '課本 p.211 同立國中八年級數學競賽成績累積次數分配折線圖')],
      visual: 'cards',
      activity: poll('c-predict-q', '哪一組的人數最多？', ['90～100 分（累積次數最大）', '80～90 分', '70～80 分', '只看累積次數看不出來'], '這一題不公布正解。等一下先用「還原次數」的操作，再回來讀這張圖。'),
      notes: '預測（不設正解，只看分布）：看票數後口頭報各選項的人數，不要按「公布結果」。選 90～100 的同學把累積次數當成這一組的次數。',
    },
    {
      id: 'c-manip',
      phase: '具體操作',
      eyebrow: '從累積還原次數',
      title: '拉長條，讓兩條折線重合',
      body: '灰色虛線是目標的累積次數折線圖。拖拉每一組長條的高度（次數），藍色的累積折線會跟著變；兩條線重合時送出。',
      source: '自編操作，對應課本 5-2 p.201（累積折線的陡緩與次數）、5-3 p.202 例 2',
      interactive: (() => {
        const ymax = 30;
        const view = chartTableView({ xr: [0, 50], ymax, tableW: 1.0 });
        const { ux, uy } = units(view);
        const shapes = frame(view, { xr: [0, 50], xticks: [0, 10, 20, 30, 40, 50], ymax, ystep: 5, xlabel: '時間（分鐘）', ylabel: '人數（人）' });
        for (let i = 1; i <= 5; i++) shapes.push({ type: 'rect', x: 10 * (i - 1) + 1.5, y: 0, w: 7, h: `P${i}y`, fill: 'rgba(47,128,237,.18)', color: BLUE, width: 1 });
        shapes.push(...polyline(gPts('cManipT', '累積'), { color: '#9aa1b9', dash: true, labels: true }));
        const run = (i) => Array.from({ length: i }, (_, j) => `P${j + 1}y`).join('+');
        shapes.push({ type: 'function', expr: polyExpr([[0, 0], ...[1, 2, 3, 4, 5].map((i) => [10 * i, run(i)])]), domain: [0, 50], color: BLUE, width: 2.4 });
        shapes.push(
          ...table({
            rows: [['時間（分鐘）', '次數', '累積次數'], ...[1, 2, 3, 4, 5].map((i) => [grp('cManip', i - 1), `{P${i}y}`, `{${run(i)}}`])],
            xs: [50 + 14 * ux, 50 + 26 * ux, 50 + 37 * ux],
            yTop: ymax - 1 * uy,
            rh: 6.4 * uy,
            size: 15,
            totalRow: false,
            left: 50 + 6 * ux,
            right: 50 + 44 * ux,
          }),
        );
        return {
          view,
          points: [1, 2, 3, 4, 5].map((i) => ({ id: `P${i}`, x: 10 * i - 5, y: 1, snap: 1, lock: 'y', minY: 0, maxY: 15, color: BLUE })),
          shapes,
          caption: '長條＝每一組的次數（拖拉頂端的點）；藍線＝把長條一組一組加上去的累積次數；灰色虛線是目標。',
        };
      })(),
      activity: {
        id: 'c-manip-q',
        type: 'manipulate',
        prompt: '拖拉五個長條的高度，讓藍色累積折線和灰色虛線完全重合，再按「送出我的操作」。',
        check: D.cManip.counts.map((v, i) => `P${i + 1}y==${v}`).join('&&'),
        record: ['P1y', 'P2y', 'P3y', 'P4y', 'P5y'],
        explanation: S`各組次數是相鄰兩個折點的累積次數相減：$4-0=4$、$10-4=6$、$22-10=12$、$27-22=5$、$30-27=3$。20～30 分鐘這一段折線最陡，次數 $12$ 最多。`,
      },
      notes: '具體操作（CRA）：次數（長條）↔ 累積折線的「上升高度」。拖完後問：哪一段折線最陡？那一組的長條是不是最高？',
    },
    {
      id: 'c-tongli',
      phase: '圖式連結',
      eyebrow: '一題多解',
      title: '組距相同時，折線愈陡，那一組人數愈多',
      body: '回到同立國中的圖：每一組的人數＝右端點的累積次數－左端點的累積次數。先在課本上算，再按「下一步」對照。',
      source: '課本原題：5-3 p.211 一題多解（改為數值填空）',
      figures: [fig('tongli', '課本 p.211 同立國中八年級數學競賽成績累積次數分配折線圖')],
      interactive: graphViz({
        xr: [20, 100],
        xticks: [20, 30, 40, 50, 60, 70, 80, 90, 100],
        ymax: 225,
        ystep: 25,
        xlabel: '成績（分）',
        ylabel: '累積次數（人）',
        series: [['同立', gPts('tongli', '累積'), PINK]],
        right: 0.8,
        extra: ({ uy, cx }) => [
          { type: 'text', x: cx, y: 200, text: '各組人數＝相鄰兩點相減', size: 15, color: INK, step: 1 },
          { type: 'text', x: cx, y: 200 - 8 * uy, text: '70～80：90－54＝36', size: 15, color: BLUE, step: 2 },
          { type: 'text', x: cx, y: 200 - 16 * uy, text: '80～90：176－90＝86', size: 15, color: PINK, step: 3 },
          { type: 'text', x: cx, y: 200 - 24 * uy, text: '80～90 這一段最陡', size: 15, color: PINK, step: 4 },
        ],
        steps: ['同立國中八年級數學競賽成績累積次數分配折線圖', '每一組的人數：右端點的累積次數減左端點的累積次數', '70～80 分', '80～90 分', '各組組距相同時，折線愈陡，那一組的人數愈多'],
      }),
      activity: num(
        'c-tongli-q',
        '先在課本上算，再填這一組的人數（人）',
        [
          ['80～90 分', '86', GDIFF('tongli', '累積', 7)],
          ['70～80 分', '36', GDIFF('tongli', '累積', 6)],
        ],
        S`$176-90=86$，$90-54=36$。各組人數：$2、4、6、12、30、36、86、24$，80～90 分最多，圖上也是 80～90 這一段最陡（傑克的解法）；妙麗的解法是把每一組都算出來比。`,
      ),
      notes: '課本一題多解：傑克看最陡的一段；妙麗算出每一組的次數。兩種都對。回頭問預測頁選 90～100 的同學：90～100 分只有 200−176＝24 人。',
    },
    {
      id: 'c-ex2',
      phase: '工作範例',
      eyebrow: '例 2 兩款遊戲',
      title: '讀圖：未滿 30 歲、20～30 歲',
      body: '先在課本上算例 2 的 (1)(3)，再按「下一步」對照：讀右端點的高度，相鄰兩點相減就是那一組的人數。',
      source: '課本原題：5-3 p.202 例 2 (1)(3)（改為數值填空）',
      figures: [fig('ex2', '課本 p.202 例 2 題目與折線圖')],
      interactive: graphViz({
        xr: [0, 50],
        xticks: [0, 10, 20, 30, 40, 50],
        ymax: 1000,
        ystep: 100,
        xlabel: '年齡（歲）',
        ylabel: '累積次數（人）',
        series: [
          ['A 款', gPts('ex2', 'A 款'), PINK],
          ['B 款', gPts('ex2', 'B 款'), TEAL],
        ],
        right: 0.8,
        extra: ({ uy, cx }) => [
          { type: 'segment', points: [[30, 0], [30, 1000]], color: '#6b7394', width: 1.4, dash: true, step: 1 },
          { type: 'text', x: cx, y: 760, text: '未滿 30：A 750 人、B 400 人', size: 15, color: INK, step: 1 },
          { type: 'text', x: cx, y: 760 - 9 * uy, text: 'A：750－300＝450（人）', size: 15, color: PINK, step: 2 },
          { type: 'text', x: cx, y: 760 - 17 * uy, text: 'B：400－100＝300（人）', size: 15, color: TEAL, step: 2 },
          { type: 'text', x: cx, y: 760 - 26 * uy, text: '相差 450－300＝150（人）', size: 16, color: INK, step: 3 },
        ],
        steps: ['A、B 兩款遊戲玩家年齡累積次數分配折線圖（各 1000 人）', '(1) 未滿 30 歲：讀橫坐標 30 的點', '(3) 20～30 歲這一組：右端點減左端點', '兩款相差'],
      }),
      activity: num(
        'c-ex2-q',
        '先在課本上算例 2，再填人數（人）',
        [
          ['(1) A 款未滿 30 歲的玩家', '750', GREAD('ex2', 'A 款', 2)],
          ['(1) B 款未滿 30 歲的玩家', '400', GREAD('ex2', 'B 款', 2)],
          ['(3) 20～30 歲這一組，兩款相差多少人', '150', EXPR('(750-300)-(400-100)', 'ex2')],
        ],
        S`(1) 讀 $(30,750)$、$(30,400)$：A 款 $750$ 人、B 款 $400$ 人。(3) A 款 $750-300=450$，B 款 $400-100=300$，相差 $150$ 人。`,
      ),
      notes: '工作範例。(3) 常見錯誤：直接用 750−400＝350（那是未滿 30 歲的差，不是 20～30 歲這一組）。',
    },
    {
      id: 'c-ex2b',
      phase: '工作範例',
      eyebrow: '例 2 (2)',
      title: 'B 款哪一組的玩家最多？',
      body: '例 2 第 (2) 題：只看 B 款。把每一組的人數算出來比；這張圖各組組距相同，也可以比較哪一段折線最陡。',
      source: '課本原題：5-3 p.202 例 2 (2)（改為單選）',
      figures: [fig('ex2', '課本 p.202 例 2 題目與折線圖')],
      interactive: graphViz({
        xr: [0, 50],
        xticks: [0, 10, 20, 30, 40, 50],
        ymax: 1000,
        ystep: 100,
        xlabel: '年齡（歲）',
        ylabel: '累積次數（人）',
        series: [['B 款', gPts('ex2', 'B 款'), TEAL]],
        right: 0.8,
        extra: ({ uy, cx }) =>
          [1, 2, 3, 4].map((i) => {
            const ys = D.ex2.graph.ys['B 款'];
            return { type: 'text', x: cx, y: 900 - (i - 1) * 8 * uy, text: `${10 * i}～${10 * i + 10}：${ys[i]}－${ys[i - 1]}＝${ys[i] - ys[i - 1]}`, size: 15, color: i === 3 ? PINK : INK, step: i };
          }),
        steps: ['B 款遊戲玩家年齡累積次數分配折線圖', '10～20 歲', '20～30 歲', '30～40 歲', '40～50 歲'],
      }),
      activity: single(
        'c-ex2b-q',
        '在 B 款遊戲中，哪一組年齡的玩家人數最多？',
        [
          ['30～40 歲', 'argmaxdiff(G["ex2"]["B 款"])==3'],
          ['40～50 歲', 'argmaxdiff(G["ex2"]["B 款"])==4'],
          ['20～30 歲', 'argmaxdiff(G["ex2"]["B 款"])==2'],
          ['10～20 歲', 'argmaxdiff(G["ex2"]["B 款"])==1'],
        ],
        0,
        S`各組人數：$100-0=100$、$400-100=300$、$800-400=400$、$1000-800=200$，30～40 歲最多；圖上也是 30～40 這一段最陡。40～50 歲累積到 $1000$，但這一組只有 $200$ 人。`,
      ),
      notes: '工作範例。教學眉批：累積次數分配折線圖中，線段的斜率較大者（較陡者），該組的次數較多。',
    },
    {
      id: 'c-faded',
      phase: '半完成範例',
      eyebrow: '只剩最後一步',
      title: '以上（含）＝全部－未達',
      body: '丙班 50 人數學成績的累積次數分配折線圖。拖拉滑桿可以讀「未達某分數」的人數；右邊已經寫好兩步，最後一步換你。',
      source: '自編半完成範例，對應課本 5-3 p.203 隨堂（某個值以上（含））',
      interactive: (() => {
        const cu = cumOf(D.cFaded.counts);
        const pts = cumPts('cFaded', cu);
        const yAt = pts.map(([x, y]) => `t==${x}?${y}:`).join('') + '0';
        return graphViz({
          xr: [30, 90],
          xticks: [30, 40, 50, 60, 70, 80, 90],
          ymax: 50,
          ystep: 5,
          xlabel: '成績（分）',
          ylabel: '累積次數（人）',
          series: [['丙班', pts, PINK]],
          right: 0.8,
          params: [{ id: 't', label: '讀「未達 t 分」', min: 30, max: 90, step: 10, value: 30 }],
          extra: ({ uy, cx }) => [
            { type: 'segment', points: [['t', 0], ['t', yAt]], color: BLUE, width: 1.6, dash: true },
            { type: 'segment', points: [[30, yAt], ['t', yAt]], color: BLUE, width: 1.6, dash: true },
            { type: 'text', x: cx, y: 50, text: '未達 {t} 分：{' + yAt + '} 人', size: 16, color: BLUE },
            { type: 'text', x: cx, y: 50 - 10 * uy, text: '① 全班 50 人', size: 16, color: INK },
            { type: 'text', x: cx, y: 50 - 18 * uy, text: '② 未達 60 分：18 人', size: 16, color: INK },
            { type: 'text', x: cx, y: 50 - 26 * uy, text: '③ 60 分以上（含）：50－18＝?', size: 16, color: RED },
          ],
          caption: '藍色虛線讀出「未達 t 分」的人數；①② 已經寫好，③ 換你。',
        });
      })(),
      activity: one('c-faded-q', '丙班數學成績 60 分以上（含）的有幾人？', '32', ABOVE('cFaded', 3), S`$50-18=32$。也可以從圖上還原 60 分以上各組的人數再相加：$(32-18)+(44-32)+(50-44)=14+12+6=32$，用「全部減未達」比較快。`),
      notes: '半完成範例（已完成的步驟公布前就看得到）。滑桿只讀「未達」，以上（含）要學生自己用全部減。',
    },
    {
      id: 'c-practice',
      phase: '隨堂練習',
      eyebrow: 'p.203 隨堂',
      title: '換你讀圖：安文國中的閱讀時間',
      body: '前兩格是課本隨堂，第 3 格用同一張圖換問題。先在課本上寫算式。左圖用另一組數字示範。',
      source: '課本原題：5-3 p.203 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('anwen', '課本 p.203 隨堂練習：安文國中八年級學生假日閱讀時間累積次數分配折線圖')],
      interactive: V.stepsViz(
        ['示範：折點 (2, 25)、(4, 60)，最後一點 (5, 80)', '未滿 2 小時：讀 (2, 25) → 25 人', '4 小時以上（含）：$80-60=20$ 人', '2～4 小時：$60-25=35$ 人'],
        ['示範（另一組數字）', '未滿：直接讀右端點的高度', '以上（含）：全部減未達', '兩個值之間：兩點相減'],
        { size: 24 },
      ),
      activity: num(
        'c-practice-q',
        '先在課本上寫算式，再填人數（人）',
        [
          ['(課本) 假日閱讀時間未滿 1 小時的學生', '10', GREAD('anwen', '累積', 1)],
          ['(課本) 假日閱讀時間 3 小時以上（含）的學生', '80', GABOVE('anwen', '累積', 3)],
          ['(換問題) 假日閱讀時間 2～4 小時的學生', '60', GRANGE('anwen', '累積', 2, 4)],
        ],
        S`(1) 讀 $(1,10)$：$10$ 人。(2) $150-70=80$ 人。(3) $100-40=60$ 人。`,
      ),
      notes: '教用版（備課用書 p.295）：(1) 10 人 (2) 150−70＝80 人。補給站（新冠病毒累積確診）可以口頭帶過：折線愈陡，那一週增加的人數愈多。',
    },
    {
      id: 'c-self3',
      phase: '交錯練習',
      eyebrow: '自我評量第 3 題',
      title: '由累積次數還原次數分配表',
      body: '課本自我評量第 3 題：從惠雯班上身高的累積次數折線圖，完成次數分配表。先在課本上填完整張表。',
      source: '課本原題：5 p.209 自我評量第 3 題（改為數值填空）；左圖示範為自編',
      figures: [fig('self3', '課本 p.209 自我評量第 3 題')],
      interactive: V.stepsViz(
        ['示範：累積次數 $0、3、7、15$', '第 1 組：$3-0=3$', '第 2 組：$7-3=4$', '第 3 組：$15-7=8$'],
        ['示範（另一組數字）', '每一組＝右端點減左端點', '一組一組相減', '加起來檢查：3＋4＋8＝15'],
        { size: 24 },
      ),
      activity: num(
        'c-self3-q',
        '先在課本上完成次數分配表，再填這一組的次數（人）',
        [
          ['160～170 公分', '8', GDIFF('huiwen', '累積', 3)],
          ['170～180 公分', '5', GDIFF('huiwen', '累積', 4)],
          ['140～150 公分', '2', GDIFF('huiwen', '累積', 1)],
        ],
        S`讀折點：$(150,2)$、$(160,5)$、$(170,13)$、$(180,18)$、$(190,20)$。各組 $2、3、8、5、2$，合計 $20$。`,
      ),
      notes: '教用版（備課用書 p.301）：2、3、8、5、2，合計 20。會考觀測站：「身高 160 公分以上（含）的有 15 人」（20−5）。',
    },
    {
      id: 'c-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '檢查小安的讀圖',
      body: '小安看了立定跳遠的累積次數分配折線圖，說「180 公分以上（含）的有 26 人」。在畫布圈出錯誤、更正並說明。',
      source: '自編錯誤分析，對應課本 5-3 p.203 隨堂',
      interactive: graphViz({
        xr: [150, 200],
        xticks: [150, 160, 170, 180, 190, 200],
        ymax: 45,
        ystep: 5,
        xlabel: '成績（公分）',
        ylabel: '累積次數（人）',
        series: [['八年級', gPts('cErrorG', '累積'), PINK]],
        right: 0.85,
        extra: ({ uy, cx }) => [
          { type: 'text', x: cx, y: 40, text: '小安：讀 (180, 26)', size: 16, color: INK },
          { type: 'text', x: cx, y: 40 - 8 * uy, text: '所以 180 公分以上（含）有 26 人', size: 16, color: INK },
          { type: 'text', x: cx, y: 40 - 18 * uy, text: '正確：180 公分以上（含）有 ? 人', size: 16, color: RED },
        ],
        caption: '八年級 43 人立定跳遠成績累積次數分配折線圖（自編資料）與小安的判讀。',
      }),
      activity: canvas(
        'c-error-q',
        '小安：讀 (180, 26)，所以 180 公分以上（含）有 26 人。① 圈出錯誤 ② 寫出正確的人數與算式 ③ 說明 (180, 26) 的意思',
        rubric(
          [
            crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出錯的地方，但沒有說明錯在哪裡'], [2, '指出錯的地方，並說明錯在哪裡']]),
            crit('fix', '更正', [[0, '沒有更正，或用的方法有誤'], [1, '方法正確，但算術算錯'], [2, '寫出正確的算式與人數']]),
            crit('why', '說明折點的意義', [[0, '沒有說明，或只寫出答案'], [1, '說出這個折點代表的人數範圍，但沒有說明怎麼由它得到答案'], [2, '說明這個折點代表的人數範圍，並說明怎麼由它得到答案']]),
          ],
          '(180,26) 表示成績未達 180 公分的有 26 人，不是 180 公分以上。180 公分以上（含）＝全部－未達 180＝43－26＝17 人（也可以把 180～190、190～200 兩組相加：9＋8＝17）。',
          [["find", 2, "圈出「180 公分以上（含）有 26 人」，說明 26 是未達 180 公分的人數"], ["find", 1, "圈出「180 公分以上（含）有 26 人」這一句，沒有說明錯在哪裡"], ["find", 0, "只寫「26 不對」或「讀錯了」（只重述題目給的數）"], ["fix", 2, "43−26＝17 人"], ["fix", 1, "寫 43−26＝16（方法對、算錯）"], ["fix", 0, "只寫「要用全部減」，沒有算"], ["why", 2, "說明 (180,26) 是未達 180 公分的有 26 人，所以以上（含）要用全部減"], ["why", 1, "寫「26 是未達 180 公分的人數」，沒有說明怎麼得到 180 公分以上（含）的人數"], ["why", 0, "只寫「17 人」"], ["fix", 0, "寫「14 人」（算錯）"]],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。',
    },
    {
      id: 'c-exit',
      phase: '出場券',
      eyebrow: '自己讀一張圖',
      title: '哪一組最多？有幾人？',
      body: '讀附圖回答，並說明你是怎麼從累積次數分配折線圖看出來的。',
      source: '自編出場券（換數字，課堂沒有示範過），對應課本 5-3 p.202 例 2、p.211 一題多解',
      interactive: graphViz({
        xr: [0, 50],
        xticks: [0, 10, 20, 30, 40, 50],
        ymax: 45,
        ystep: 5,
        xlabel: '時間（分鐘）',
        ylabel: '累積次數（人）',
        series: [['看影片', gPts('cExit', '累積'), PINK]],
        right: 0.2,
        caption: '某班 42 人每天看影片時間的累積次數分配折線圖（自編資料）',
      }),
      activity: {
        id: 'c-exit-q',
        type: 'short',
        prompt: '某班 42 人每天看影片時間的累積次數分配折線圖如附圖。哪一組的人數最多？有幾人？寫出算式，並說明你怎麼從圖上看出來。',
        aiAllowed: true,
        rubric: rubric(
          [
            crit('calc', '算出各組人數', [[0, '找錯組別，或把折點的累積次數當成這一組的人數'], [1, '找對組別，但相減算錯、沒有寫出人數，或人數對但沒有寫出相減的算式'], [2, '寫出相減的算式，找對組別並算對人數']]),
            crit('explain', '說明讀圖的方法', [[0, '沒有說明，或只寫出一般的讀圖方法、沒有套用到本題的折點'], [1, '用這一組兩端折點的數值說明，但沒有和其他組比較'], [2, '用這一組兩端折點的數值說明，並和其他組比較']]),
          ],
          '各組人數：5－0＝5、14－5＝9、33－14＝19、39－33＝6、42－39＝3。20～30 分鐘這一組最多，有 19 人；圖上 20～30 這一段折線最陡（上升 19）。',
          [["calc", 2, "33−14＝19，20～30 分鐘最多，有 19 人"], ["calc", 1, "寫「20～30 分鐘最多」，沒有算人數"], ["calc", 1, "寫「20～30 分鐘最多，19 人」，沒有相減的算式"], ["calc", 0, "寫「40～50 分鐘最多，有 42 人」"], ["calc", 0, "只寫「看哪一段最陡」，沒有寫組別"], ["calc", 0, "寫「20～30 分鐘，33 人」（把累積次數當成這一組的人數）"], ["explain", 2, "20～30 這一段從 14 升到 33，上升 19，比其他段都多（組距相同，這段最陡）"], ["explain", 1, "寫「33−14＝19」，沒有和其他組比較"], ["explain", 0, "只寫「看最陡的那一段」或「相鄰兩點相減」"], ["explain", 0, "只寫「看圖知道」"]],
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。這一題是換數字的新圖。',
    },
    reflect('c-reflect', '我能從累積次數分配折線圖讀出未達、以上（含）、兩個值之間的人數，並找出人數最多的一組', '自編自評，對應課本 5-3 p.202–203、p.209 自我評量第 3 題、p.211 一題多解'),
  ],
);
fact('c-predict', 'pre', 'tongli', 'gread', allG('tongli'));
fact('c-tongli', 'pre', 'tongli', 'gread', allG('tongli'));
fact('c-tongli', 'post', 'tongli', 'gdiff', [6, 7]);
fact('c-manip', 'pre', 'cManipT', 'gread', allG('cManipT'));
fact('c-manip', 'post', 'cManip', 'freq', all('cManip'));
fact('c-ex2', 'pre', 'ex2', 'gread', allG('ex2'));
fact('c-ex2', 'post', 'ex2', 'gdiff', [2]);
fact('c-ex2b', 'pre', 'ex2', 'gread', allG('ex2'));
fact('c-ex2b', 'post', 'ex2', 'gdiff', [1, 2, 3, 4]);
fact('c-faded', 'pre', 'cFaded', 'cum', all('cFaded'));
fact('c-faded', 'post', 'cFaded', 'above', [3]);
fact('c-practice', 'pre', 'anwen', 'gread', allG('anwen'));
fact('c-self3', 'pre', 'huiwen', 'gread', allG('huiwen'));
fact('c-self3', 'post', 'huiwen', 'gdiff', [1, 2, 3, 4, 5]);
fact('c-error', 'pre', 'cErrorG', 'gread', allG('cErrorG'));
fact('c-exit', 'pre', 'cExit', 'gread', allG('cExit'));

/* ───────────────────── 第 4 堂：累積相對次數分配表與折線圖 ───────────────────── */
const lessonD = lesson(
  'g8-5d',
  4,
  '累積相對次數分配表與折線圖',
  '把各組相對次數依序累加（或把累積次數除以全體次數），得到累積相對次數分配表；以各組右端點取折點畫累積相對次數分配折線圖，並說明最後一個折點的意義。判讀累積相對次數折線圖，比較不同群體的百分比。例題與隨堂皆附課本截圖。',
  ['能完成累積相對次數分配表，並解釋最後一個折點的意義', '能以各組右端點取折點，畫出累積相對次數分配折線圖', '能從累積相對次數分配折線圖讀出未達、以上（含）的百分比，並比較不同群體'],
  [
    {
      id: 'd-recall',
      phase: '提取練習',
      eyebrow: '先想起前三堂',
      title: '累積、相對、還原',
      body: '今天要把「累積」和「相對」合在一起。先做三題暖身。',
      source: '對應課本 5-1、5-2（前三堂內容）；三小題為自編',
      interactive: V.stepsViz(
        ['累積次數：一組一組加上去', '相對次數：次數÷全體次數×100%', '某一組的次數 $=$ 相鄰兩個累積次數相減'],
        ['第 2 堂', '第 1 堂', '第 3 堂'],
        { size: 25 },
      ),
      activity: num(
        'd-recall-q',
        '暖身：直接寫出答案（百分比只填數字，不寫 %）',
        [
          ['各組次數依序是 2、6、9、3，第 3 組的累積次數是多少？', '17', EXPR('2+6+9')],
          ['全班 30 人，某組 9 人，這一組的相對次數是百分之多少？', '30', PCTOF(9, 30)],
          ['累積次數依序是 4、11、19、25，第 2 組有幾人？', '7', EXPR('11-4')],
        ],
        S`(1) $2+6+9=17$。(2) $\dfrac{9}{30}\times100\%=30\%$。(3) $11-4=7$。`,
      ),
      notes: '提取練習約 3 分鐘。',
    },
    {
      id: 'd-predict',
      phase: '預測',
      eyebrow: '先猜再算',
      title: '未達 60 分的占幾 %？',
      body: '某班 40 人，數學成績未達 60 分的有 10 人。今天要學「累積相對次數」。先憑感覺選，不用計算。',
      source: '自編提問（第 1 次複審後改題：原本猜「最後一點多高」，但本堂各頁的圖都看得到末點），預告課本 5-3 p.204',
      visual: 'cards',
      activity: poll(
        'd-predict-q',
        '這個班未達 60 分的累積相對次數，大約是多少？',
        ['10%', '25%', '40%', '要知道每一組的次數才能算'],
        '這一題不公布正解。下一頁學了累積相對次數的算法，再回來看看哪一個合理。',
      ),
      notes: '預測（不設正解，只看分布）：看票數後口頭報各選項的人數，不要按「公布結果」。做完甲班的表再回來問：累積相對次數＝累積次數÷全體次數，10÷40＝25%。選 10% 的同學把人數當百分比；選「要知道每一組」的同學沒想到未達 60 分的人數已經給了（就是累積次數）。'
    },
    {
      id: 'd-ex1',
      phase: '工作範例',
      eyebrow: '甲班累積相對次數分配表',
      title: '相對次數一組一組加上去',
      body: '甲班的相對次數在第 1 堂算過了。先在課本上把它們依序累加，再按「下一步」對照。',
      source: '課本原題：5-3 p.204（甲班累積相對次數分配表，改為數值填空）',
      interactive: (() => {
        const r = relOf(D.jia.counts);
        const cr = cumrelOf(D.jia.counts);
        return tableViz({
          cols: ['成績（分）', '相對次數（%）', '算式', '累積相對次數（%）'],
          xs: [13, 37, 62, 87],
          rows: [
            ...r.map((v, i) => [grp('jia', i), String(v), { text: i ? `${cr[i - 1]}＋${v}` : '第一組照抄', step: i + 1 }, { text: String(cr[i]), step: i + 1, color: PINK }]),
            ['合計', '100', '', ''],
          ],
          steps: ['甲班英文成績相對次數分配表', '50～60', '60～70', '70～80', '80～90', '90～100：最後一組一定是 100%'],
        });
      })(),
      activity: num(
        'd-ex1-q',
        `先在課本上算，再填甲班的累積相對次數${PCT}`,
        [
          ['70～80 分（未達 80 分）', '72', CUMREL('jia', 2)],
          ['80～90 分（未達 90 分）', '92', CUMREL('jia', 3)],
        ],
        S`$12$、$12+28=40$、$40+32=72$、$72+20=92$、$92+8=100$。$72$ 表示未達 80 分的占全班 $72\%$。`,
      ),
      notes: '工作範例。課本：王老師想知道未達 70 分的同學占全班的比率，就很適合用累積相對次數。回頭看預測頁：未達 60 分的 10 人就是累積次數，累積相對次數＝10÷40×100%＝25%。另外提醒：累加到最後一組就是全部的人，最後一組一定是 100%。',
    },
    {
      id: 'd-manip',
      phase: '具體操作',
      eyebrow: '拖拉折點',
      title: '累積相對次數的折點',
      body: '右表是 20 人做家事的時間。一開始的點是（右端點, 相對次數）。把它們拖到（右端點, 累積相對次數），送出。',
      source: '自編操作，對應課本 5-3 p.204 累積相對次數分配折線圖的畫法（步驟 2、3）',
      interactive: (() => {
        const ymax = 100;
        const view = chartTableView({ xr: [0, 5], ymax, tableW: 1.15 });
        const { ux, uy } = units(view);
        const circ = ['①', '②', '③', '④', '⑤'];
        const shapes = frame(view, { xr: [0, 5], xticks: [0, 1, 2, 3, 4, 5], ymax, ystep: 10, xlabel: '時間（小時）', ylabel: '累積相對次數（%）' });
        shapes.push({ type: 'point', x: 0, y: 0, color: '#9aa1b9', text: '起點', size: 13 });
        shapes.push({ type: 'segment', points: [[0, 0], ['P1x', 'P1y']], color: TEAL, width: 2 });
        for (let i = 1; i < 5; i++) shapes.push({ type: 'segment', points: [[`P${i}x`, `P${i}y`], [`P${i + 1}x`, `P${i + 1}y`]], color: TEAL, width: 2 });
        for (let i = 1; i <= 5; i++) shapes.push({ type: 'text', x: `P${i}x`, y: `P${i}y+${(3.6 * uy).toFixed(2)}`, text: `${circ[i - 1]}({P${i}x}, {P${i}y})`, size: 13, color: TEAL });
        shapes.push(
          ...table({
            rows: [['', '時間（小時）', '次數（人）'], ...D.dManip.counts.map((c, i) => [circ[i], grp('dManip', i), String(c)]), ['', '合計', String(N('dManip'))]],
            xs: [5 + 9 * ux, 5 + 19 * ux, 5 + 34 * ux],
            yTop: ymax - 1 * uy,
            rh: 6 * uy,
            size: 16,
            left: 5 + 6 * ux,
            right: 5 + 41 * ux,
          }),
        );
        const r = relOf(D.dManip.counts);
        return {
          view,
          points: D.dManip.counts.map((_, i) => ({ id: `P${i + 1}`, x: i + 1, y: r[i], snap: 1, minX: 0, maxX: 5, minY: 0, maxY: ymax, color: TEAL })),
          shapes,
          caption: '①～⑤ 依序是右表的五組；點旁邊顯示目前的坐標。最後一點應該在哪裡？',
        };
      })(),
      activity: {
        id: 'd-manip-q',
        type: 'manipulate',
        prompt: '把五個點拖到各組的（右端點, 累積相對次數），再按「送出我的操作」。',
        check: cumrelOf(D.dManip.counts).map((v, i) => `P${i + 1}x==${i + 1}&&P${i + 1}y==${v}`).join('&&'),
        record: D.dManip.counts.flatMap((_, i) => [`P${i + 1}x`, `P${i + 1}y`]),
        explanation: S`相對次數 $15、25、40、15、5$，依序累加：$15、40、80、95、100$。折點 $(1,15)$、$(2,40)$、$(3,80)$、$(4,95)$、$(5,100)$，最後一點一定是 $100\%$。`,
      },
      notes: '具體操作（CRA）。也可以用累積次數÷20：3、8、16、19、20 → 15%、40%、80%、95%、100%。',
    },
    {
      id: 'd-method',
      phase: '圖式連結',
      eyebrow: '兩種算法',
      title: '累積次數 ÷ 全體次數 × 100%',
      body: '累積相對次數也可以用「累積次數÷全體次數×100%」算。這張表已經有累積次數，先在課本上算，再按「下一步」對照。',
      source: '課本 5 p.207 重點回顧的數學成績表（只用次數與累積次數，改為數值填空）',
      interactive: (() => {
        const c = D.review.counts;
        const cu = cumOf(c);
        const cr = cumrelOf(c);
        return tableViz({
          cols: ['成績（分）', '次數（人）', '累積次數（人）', '算式', '累積相對次數（%）'],
          xs: [11, 28, 46, 67, 88],
          rows: [...c.map((v, i) => [grp('review', i), String(v), String(cu[i]), { text: S`$\frac{${cu[i]}}{40}\times100\%$`, step: i + 1 }, { text: String(cr[i]), step: i + 1, color: PINK }]), ['合計', '40', '', '', '']],
          steps: ['數學成績的次數與累積次數（全班 40 人）', '50～60', '60～70', '70～80', '80～90', '90～100：40÷40＝100%'],
          size: 17,
        });
      })(),
      activity: num(
        'd-method-q',
        `用累積次數算累積相對次數${PCT}`,
        [
          ['成績未達 70 分的占全班百分之多少？', '45', CUMREL('review', 1)],
          ['成績未達 80 分的占全班百分之多少？', '70', CUMREL('review', 2)],
        ],
        S`$\dfrac{18}{40}\times100\%=45\%$，$\dfrac{28}{40}\times100\%=70\%$。也可以先算相對次數 $15、30、25、20、10$ 再累加：$15+30=45$、$45+25=70$。`,
      ),
      notes: '圖式連結：兩種算法（相對次數累加、累積次數÷全體）結果一樣。課本 p.207 重點回顧整理了四種表。',
    },
    {
      id: 'd-faded',
      phase: '半完成範例',
      eyebrow: '只剩一格',
      title: '累積相對次數，只剩一格',
      body: '八年級 50 人仰臥起坐的相對次數已經算好，累積相對次數只剩一格。',
      source: '自編半完成範例，對應課本 5-3 p.204 累積相對次數分配表',
      interactive: (() => {
        const c = D.dFaded.counts;
        const r = relOf(c);
        const cr = cumrelOf(c);
        return tableViz({
          cols: ['次數（下）', '人數', '相對次數（%）', '算式', '累積相對次數（%）'],
          xs: [11, 28, 46, 67, 88],
          rows: [
            ...c.map((v, i) => [grp('dFaded', i), String(v), String(r[i]), i === 3 ? { text: `${cr[2]}＋${r[3]}`, color: RED } : i === 4 ? `?＋${r[4]}` : i ? `${cr[i - 1]}＋${r[i]}` : '照抄', i === 3 ? { text: '?', color: RED } : { text: String(cr[i]), color: PINK }]),
            ['合計', '50', '100', '', ''],
          ],
          size: 17,
          caption: '其他格都已經寫好；紅色那一格換你。',
        });
      })(),
      activity: one('d-faded-q', `60～70 下這一組的累積相對次數${PCT}`, '84', CUMREL('dFaded', 3), S`$60+24=84$。檢查：$84+16=100$。`),
      notes: '半完成範例（已完成的步驟公布前就看得到）。也可以從 100 倒推：100−16＝84。',
    },
    {
      id: 'd-practice',
      phase: '隨堂練習',
      eyebrow: 'p.205 隨堂',
      title: '換你算：妙麗班上同學的體重',
      body: '前兩格是課本隨堂，第 3 格換數字。截圖只有次數：先算相對次數，再累加成累積相對次數並畫折線圖。左圖用另一組數字示範。',
      source: '課本原題：5-3 p.205 隨堂練習（改為數值填空）；第 3 小題與左圖示範為自編',
      figures: [fig('miaoli-cumrel', '課本 p.205 隨堂練習：妙麗班上同學體重的次數（只截次數一列）')],
      interactive: V.stepsViz(
        ['示範：相對次數 20、35、30、15', '累積：$20$，$20+35=55$', '$55+30=85$，$85+15=100$', '折點：（右端點, 累積相對次數）'],
        ['示範（另一組數字）', '第一組照抄，再一組一組加上去', '最後一組是 100%', '起點是（第一組左端點, 0）'],
        { size: 24 },
      ),
      activity: num(
        'd-practice-q',
        `先在課本上完成表格與折線圖，再填累積相對次數${PCT}`,
        [
          ['(課本) 50～55 公斤', '25', CUMREL('miaoli', 1)],
          ['(課本) 60～65 公斤', '90', CUMREL('miaoli', 3)],
          ['(換數字) 相對次數依序是 12、18、35、25、10（%），第 3 組的累積相對次數', '65', EXPR('12+18+35')],
        ],
        S`(1) $5+20=25$。(2) $5+20+35+30=90$。(3) $12+18+35=65$。妙麗的表：$5、25、60、90、100$；折點 $(50,5)$、$(55,25)$、$(60,60)$、$(65,90)$、$(70,100)$，起點 $(45,0)$。`,
      ),
      notes: '教用版（備課用書 p.297）：5、25、60、90、100。',
    },
    {
      id: 'd-ex3a',
      phase: '工作範例',
      eyebrow: '例 3 (1)',
      title: '未達 2 小時：看橫坐標 2',
      body: '例 3：三個年級每週使用手機時間的累積相對次數折線圖。未達 2 小時的百分比，就是橫坐標 2 的三個點的高度。',
      source: '課本原題：5-3 p.206 例 3 (1)（改為單選）',
      figures: [fig('ex3', '課本 p.206 例 3 題目與折線圖')],
      interactive: V.stepsViz(
        ['未達 2 小時的百分比', '就是橫坐標 2 的折點高度', '三條折線在 $x=2$ 的高度比一比'],
        ['題目問的是「未達」', '累積相對次數的折點在右端點', '最高的那條線'],
        { size: 25 },
      ),
      activity: single(
        'd-ex3a-q',
        '每週使用手機時間未達 2 個小時的學生，哪一個年級的百分比最高？',
        [
          ['八年級', 'best(G["yicheng"], 2, False)=="八年級"'],
          ['七年級', 'best(G["yicheng"], 2, False)=="七年級"'],
          ['九年級', 'best(G["yicheng"], 2, False)=="九年級"'],
          ['三個年級一樣', 'False'],
        ],
        0,
        '看橫坐標 2：八年級的折點最高，所以未達 2 小時的百分比以八年級最高。',
      ),
      notes: '工作範例。課本圖沒有標數值，比較高低即可。教學眉批：累積相對次數分配折線圖中，線段的斜率較大者（較陡者），該組的次數較多。',
    },
    {
      id: 'd-ex3b',
      phase: '工作範例',
      eyebrow: '例 3 (2)',
      title: '3 小時以上（含）：反過來想',
      body: '3 小時以上（含）的百分比＝100%－未達 3 小時的百分比。未達 3 小時愈低，3 小時以上（含）就愈高。',
      source: '課本原題：5-3 p.206 例 3 (2)（改為單選）',
      figures: [fig('ex3', '課本 p.206 例 3 題目與折線圖')],
      interactive: V.stepsViz(
        ['3 小時以上（含）的百分比', '等於 100% 減去未達 3 小時的百分比', '看橫坐標 3：哪一條最低？'],
        ['題目問的是「以上（含）」', '全部減未達', '最低的那條線，減完最大'],
        { size: 25 },
      ),
      activity: single(
        'd-ex3b-q',
        '每週使用手機 3 個小時以上（含）的學生，哪一個年級的百分比最高？',
        [
          ['七年級', 'best(G["yicheng"], 3, True)=="七年級"'],
          ['八年級', 'best(G["yicheng"], 3, True)=="八年級"'],
          ['九年級', 'best(G["yicheng"], 3, True)=="九年級"'],
          ['三個年級一樣', 'False'],
        ],
        0,
        '看橫坐標 3：七年級的折點最低，未達 3 小時的百分比最低，所以 3 小時以上（含）的百分比以七年級最高。',
      ),
      notes: '工作範例。選八年級的同學直接看了最高的線（那是未達 3 小時最高）。',
    },
    {
      id: 'd-bmi',
      phase: '隨堂練習',
      eyebrow: 'p.206 隨堂',
      title: '換你讀圖：男、女生的 BMI',
      body: '課本隨堂原題。先在課本上寫出四個百分比的算式，再填三格。左圖用另一組數字示範。',
      source: '課本原題：5-3 p.206 隨堂練習（改為數值填空；女生未達 22 的百分比請寫在課本上）；左圖示範為自編',
      figures: [fig('bmi', '課本 p.206 隨堂練習：大豐國中男、女生 BMI 累積相對次數分配折線圖')],
      interactive: V.stepsViz(
        ['示範：折點 (24, 35)，最後一點 100', '未達 24：讀 (24, 35) → 35%', '24 以上（含）：$100-35=65$（%）'],
        ['示範（另一組數字）', '未達：直接讀', '以上（含）：100% 減未達'],
        { size: 25 },
      ),
      activity: num(
        'd-bmi-q',
        `先在課本上寫算式，再填百分比${PCT}`,
        [
          ['(1) 男生 BMI 未達 22', '18', GREAD('bmi', '男', 2)],
          ['(2) 男生 BMI 28 以上（含）', '24', GABOVE('bmi', '男', 5)],
          ['(2) 女生 BMI 28 以上（含）', '12', GABOVE('bmi', '女', 5)],
        ],
        S`(1) 讀 $(22,18)$：男生 $18\%$（女生讀 $(22,28)$：$28\%$）。(2) 男生 $100\%-76\%=24\%$，女生 $100\%-88\%=12\%$。`,
      ),
      notes: '教用版（備課用書 p.298）：(1) 男 18%、女 28% (2) 男 100%−76%＝24%、女 100%−88%＝12%。',
    },
    {
      id: 'd-self4',
      phase: '交錯練習',
      eyebrow: '自我評量第 4 題',
      title: '捷運常客回饋金',
      body: '課本自我評量第 4 題。看清楚「以上（含）」，也看清楚回饋方案從幾次開始。先在課本上寫算式。',
      source: '課本原題：5 p.209 自我評量第 4 題 (1)(2)（改為數值填空；(3) 的類題在課後檢核與回家作業）',
      figures: [fig('self4', '課本 p.209 自我評量第 4 題')],
      interactive: V.stepsViz(
        ['以上（含）就是 100% 減去未達', '回饋金從 10 次開始', '2 月：未達 $10$ 次的拿不到回饋金'],
        ['讀折點、再用 100% 減', '看方案表的第一列', '先讀 2 月在 10 次的折點'],
        { size: 25 },
      ),
      activity: num(
        'd-self4-q',
        `先在課本上寫算式，再填百分比${PCT}`,
        [
          ['(1) 1 月使用悠遊卡搭乘 20 次以上（含）的百分比', '64', GABOVE('mrt', '1 月', 2)],
          ['(2) 2 月獲得回饋金的旅客占 2 月旅客的百分比', '90', GABOVE('mrt', '2 月', 1)],
        ],
        S`(1) $100\%-36\%=64\%$。(2) 搭乘 10 次以上才有回饋金：$100\%-10\%=90\%$。`,
      ),
      notes: '教用版（備課用書 p.301）：(1) 64% (2) 90% (3) (B)。教學眉批：搭乘次數少於 10 次無法拿到回饋金，所以不可將少於 10 次的百分比列入計算。',
    },
    {
      id: 'd-error',
      phase: '錯誤分析',
      eyebrow: '當小老師',
      title: '檢查小美的讀圖',
      body: '小美看了累積相對次數分配折線圖，說「每天運動 3 小時以上（含）的占 53%」。在畫布圈出錯誤、更正並說明。',
      source: '自編錯誤分析，對應課本 5-3 p.206 隨堂',
      interactive: graphViz({
        xr: [0, 5],
        xticks: [0, 1, 2, 3, 4, 5],
        ymax: 100,
        ystep: 10,
        xlabel: '時間（小時）',
        ylabel: '累積相對次數（%）',
        series: [['運動', gPts('dError', '累積相對'), TEAL]],
        right: 0.85,
        extra: ({ uy, cx }) => [
          { type: 'text', x: cx, y: 90, text: '小美：讀 (3, 53)', size: 16, color: INK },
          { type: 'text', x: cx, y: 90 - 8 * uy, text: '所以 3 小時以上（含）占 53%', size: 16, color: INK },
          { type: 'text', x: cx, y: 90 - 18 * uy, text: '正確：3 小時以上（含）占 ?%', size: 16, color: RED },
        ],
        caption: '每天運動時間的累積相對次數分配折線圖（自編資料）與小美的判讀。',
      }),
      activity: canvas(
        'd-error-q',
        '小美：讀 (3, 53)，所以每天運動 3 小時以上（含）的占 53%。① 圈出錯誤 ② 寫出正確的百分比與算式 ③ 說明 (3, 53) 的意思',
        rubric(
          [
            crit('find', '找出錯誤', [[0, '沒有指出錯誤，或只說有錯'], [1, '指出錯的地方，但沒有說明錯在哪裡'], [2, '指出錯的地方，並說明錯在哪裡']]),
            crit('fix', '更正', [[0, '沒有更正，或用的方法有誤'], [1, '方法正確，但算術算錯'], [2, '寫出正確的算式與百分比']]),
            crit('why', '說明折點的意義', [[0, '沒有說明，或只寫出答案'], [1, '說出這個折點代表的範圍，但沒有說明怎麼由它得到答案'], [2, '說明這個折點代表的範圍，並說明怎麼由它得到答案']]),
          ],
          '(3,53) 表示每天運動時間未達 3 小時的占 53%，不是 3 小時以上。3 小時以上（含）＝100%－53%＝47%（也可以把 3～4、4～5 兩組相加：27%＋20%＝47%）。',
          [["find", 2, "圈出「3 小時以上（含）占 53%」，說明 53% 是未達 3 小時的百分比"], ["find", 1, "圈出「3 小時以上（含）占 53%」這一句，沒有說明錯在哪裡"], ["find", 0, "只寫「53% 不對」或「讀錯了」（只重述題目給的數）"], ["fix", 2, "100%−53%＝47%"], ["fix", 1, "寫 100%−53%＝46%（方法對、算錯）"], ["fix", 0, "只寫「要用 100% 減」，沒有算"], ["why", 2, "說明 (3,53) 是未達 3 小時的占 53%，所以以上（含）要用 100% 減"], ["why", 1, "寫「53% 是未達 3 小時的百分比」，沒有說明怎麼得到 3 小時以上（含）的百分比"], ["why", 0, "只寫「47%」"]],
        ),
      ),
      notes: '收件後按「AI 批改」，覆核後發回。',
    },
    {
      id: 'd-exit',
      phase: '出場券',
      eyebrow: '自己讀一張圖',
      title: '未達、以上（含）、哪一組最多',
      body: '讀附圖回答，並說明你是怎麼從累積相對次數分配折線圖看出來的。',
      source: '自編出場券（換數字，課堂沒有示範過），對應課本 5-3 p.205–206',
      interactive: graphViz({
        xr: [0, 60],
        xticks: [0, 10, 20, 30, 40, 50, 60],
        ymax: 100,
        ystep: 10,
        xlabel: '時間（小時）',
        ylabel: '累積相對次數（%）',
        series: [['閱讀', gPts('dExit', '累積相對'), TEAL]],
        right: 0.2,
        caption: '某校八年級每月閱讀時間的累積相對次數分配折線圖（自編資料）',
      }),
      activity: {
        id: 'd-exit-q',
        type: 'short',
        prompt: '附圖是某校八年級每月閱讀時間的累積相對次數分配折線圖。(1) 每月閱讀 30 小時以上（含）的占百分之多少？(2) 哪一組的相對次數最大？是百分之多少？寫出算式，並說明你怎麼從圖上看出來。',
        aiAllowed: true,
        rubric: rubric(
          [
            crit('above', '以上（含）', [[0, '沒有算，或直接讀折點的值'], [1, '方法正確但算錯'], [2, '用全部減去未達、或把以上各組的相對次數相加，並算對']]),
            crit('group', '找出最大的一組', [[0, '找錯組別，或直接把折點的累積相對次數當成這一組的相對次數'], [1, '找對組別，但相減算錯、沒有寫出百分比，或百分比對但沒有寫出相減的算式'], [2, '寫出相減的算式，找對組別並算對']]),
            crit('explain', '說明讀圖的方法', [[0, '沒有說明，或只寫出一般的讀圖方法、沒有套用到本題的折點'], [1, '用這一組兩端折點的數值說明，但沒有和其他組比較'], [2, '用這一組兩端折點的數值說明，並和其他組比較']]),
          ],
          '(1) 讀 (30,42)：未達 30 小時占 42%，30 小時以上（含）占 100%－42%＝58%（也可以還原 30 以上三組 29%、18%、11% 再相加）。(2) 各組相對次數：6、13、23、29、18、11（%），30～40 小時這一組最大，71－42＝29%；圖上 30～40 這一段最陡。',
          [["above", 2, "100%−42%＝58%"], ["above", 2, "29%＋18%＋11%＝58%"], ["above", 0, "寫「42%」"], ["group", 2, "71−42＝29，30～40 小時最大，29%"], ["group", 1, "寫「30～40 小時最大」，沒有算百分比"], ["group", 1, "寫「30～40 小時最多，29%」，沒有相減的算式"], ["group", 0, "寫「50～60 小時最大，100%」"], ["group", 0, "只寫「相鄰兩點相減」，沒有寫組別"], ["group", 0, "寫「30～40 小時，71%」（直接讀折點）"], ["explain", 2, "30～40 這一段從 42 升到 71，上升 29，比其他段都多（組距相同，這段最陡）"], ["explain", 1, "寫「71−42＝29」，沒有和其他組比較"], ["explain", 0, "只寫「看最陡的那一段」或「相鄰兩點相減」"], ["explain", 0, "只寫「看圖知道」"]],
        ),
      },
      notes: '收件後按「AI 批改」，覆核後發回。這一題是換數字的新圖。',
    },
    reflect('d-reflect', '我能完成累積相對次數分配表、畫出折線圖，並從折線圖讀出與比較百分比', '自編自評，對應課本 5-3 p.204–207、p.209 自我評量第 4 題'),
  ],
);
fact('d-ex1', 'pre', 'jia', 'rel', all('jia'));
fact('d-ex1', 'post', 'jia', 'cumrel', all('jia'));
fact('d-manip', 'pre', 'dManip', 'freq', all('dManip'));
fact('d-manip', 'pre', 'dManip', 'rel', all('dManip'));
fact('d-manip', 'post', 'dManip', 'cumrel', all('dManip'));
fact('d-method', 'pre', 'review', 'freq', all('review'));
fact('d-method', 'pre', 'review', 'cum', all('review'));
fact('d-method', 'post', 'review', 'cumrel', all('review'));
fact('d-method', 'post', 'review', 'rel', all('review'));
fact('d-faded', 'pre', 'dFaded', 'rel', all('dFaded'));
fact('d-faded', 'pre', 'dFaded', 'cumrel', [0, 1, 2, 4]);
fact('d-faded', 'post', 'dFaded', 'cumrel', [3]);
fact('d-practice', 'pre', 'miaoli', 'freq', all('miaoli'));
fact('d-practice', 'post', 'miaoli', 'cumrel', all('miaoli'));
fact('d-bmi', 'pre', 'bmi', 'gread', allG('bmi'));
fact('d-self4', 'pre', 'mrt', 'gread', allG('mrt'));
fact('d-error', 'pre', 'dError', 'gread', allG('dError'));
fact('d-exit', 'pre', 'dExit', 'gread', allG('dExit'));

// @@WRITE@@
for (const l of [lessonA, lessonB, lessonC, lessonD]) {
  let k = 0;
  for (const s of l.slides) {
    k++;
    if (s.eyebrow && !s.eyebrow.startsWith('最後')) s.eyebrow = `${String(k).padStart(2, '0')} / ${s.eyebrow}`;
    if (s.phase === '工作範例') s.notes = `${s.notes} ${WORKED}`;
    if (s.phase === '隨堂練習' && s.activity?.type === 'numeric') s.notes = `${s.notes} ${SOLO}`;
  }
  await writeFile(join(root, 'content/lessons', `${l.id}.json`), JSON.stringify(l, null, 2) + '\n');
  console.log(`寫入 ${l.id}（${l.slides.length} 頁）`);
}
await writeFile(join(root, 'scripts/lessons-src/g8-5-checks.json'), JSON.stringify({ data: D, checks, facts }, null, 1) + '\n');
console.log(`待核算 ${checks.length} 筆`);
