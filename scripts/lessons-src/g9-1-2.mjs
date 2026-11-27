// 九上 1-2 比例線段：由 agent 依課本與教用版紅字答案製作的 4 堂課。
// 來源清單：content/sources/g9-1-2-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-1-2.mjs → content/lessons/g9-1-2a～d.json、g9-1-2-checks.json、g9-1-2-figs.json，
// 再執行 npm run lessons 驗證；python -X utf8 scripts/lessons-src/g9-1-2-check.py 核算數值、g9-1-2-geomcheck.py 核對附圖座標。
// 分堂（九上沒有備課用書，依課本主題自訂）：
//   a 三角形面積與底邊、問題探索、性質①（p.20–24，例 1、例 2）
//   b 性質②、利用截比例線段判斷平行（p.25–28，例 3、判斷平行）
//   c 三角形兩邊中點連線段性質（p.29–30，例 4、過中點作平行線）
//   d 平行線截比例線段性質的應用（p.31–38，截線性質、例 5、例 6 尺規作圖、重點整理、自我檢核、挑錯題）＋單元總測驗、魔王戰
// 例題、隨堂、錯誤分析：左圖右式逐行（viz-g9-3-1.mjs 的 proof）；圖由題目數據建座標（viz-g9-1-2.mjs 的 triSides／place），
// 座標與條件登記在 g9-1-2-figs.json，由 g9-1-2-geomcheck.py 量回去核對。
// 有 IRS 的頁面，公布前學生只看到第 0 步：半完成範例、錯誤分析的已知步驟都放在第 0 步；講解（性質的證明）的截圖放到不會給出該頁答案的頁面。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as P from './viz-g9-3-1.mjs';
import * as X from './viz-g9-1-2.mjs';
import { textbookOnly } from './textbook-only.mjs';

const { G } = V;
const { line, hi, tick, right, ang, names, dot, proof, VIEW } = P;
const { RED, BLUE, ORANGE, TEAL, VIOLET, INK, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK } = P;
const { OL, TR } = P;
const { triSides, lerpP, place } = X;
const S = String.raw;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g9-1-2/${file}.png`, alt });
const src = (p) => `對應課本 1-2 p.${p}（題目同課本）`;
const srcDemo = (p) => `對應課本 1-2 p.${p}（IRS 是課本原題；左圖的示範數字為自編）`;
const srcSelf = (p, what = '數字為自編') => `對應課本 1-2 p.${p}（${what}）`;
const PAR = (a, b) => S`${OL(a)} // ${OL(b)}`;
const RAT = (a, b, c, d) => S`${OL(a)}：${OL(b)}＝${OL(c)}：${OL(d)}`;

/* ───────────── 數值題：每一小題帶驗算式（SymPy），寫進 checks 檔由 g9-1-2-check.py 核算 ───────────── */
const checks = [];
const num = (id, prompt, items, explanation, extra = {}) => {
  items.forEach(([p, a, chk], i) => {
    if (!chk) throw new Error(`${id} 第 ${i + 1} 小題沒有驗算式`);
    checks.push({ id: `${id}#${i + 1}`, prompt: p, answer: a, check: chk });
  });
  return { id, type: 'numeric', prompt, items: items.map(([p, a]) => ({ prompt: p, answer: a })), explanation, ...extra };
};
// 單選、複選：每個選項的真假寫成驗算條件（座標／SymPy），g9-1-2-check.py 逐一判斷，確認正解恰好一個（或複選的集合正確）。
const singles = [];
// 課堂 IRS 依教材順序顯示：正解不可都在同一個位置。產生器把正解寫在第 0 個，這裡依 POS 搬到指定位置（真假條件一起搬）。
const POS = { 'a-key-q': 2, 'a-why-q': 1, 'b-derive-q': 3, 'b-converse-q': 2, 'b-trap-q': 1, 'c-midpoint-q': 3, 'c-mid-converse-q': 2, 'd-transversal-q': 1 };
const moveTo = (arr, k) => (arr ? [...arr.slice(1, k + 1), arr[0], ...arr.slice(k + 1)] : arr);
const single = (id, prompt, options, correct, explanation, truth) => {
  const k = POS[id] ?? correct;
  if (correct === 0 && k !== 0) {
    options = moveTo(options, k);
    truth = moveTo(truth, k);
  }
  if (truth) singles.push({ id, options, correct: [k], truth });
  return { id, type: 'single', prompt, options, correct: [k], explanation };
};
// 預測頁：不設正解、只看全班分布（之後各頁的說明、截圖、操作都會回答它，所以不判對錯；解析在公布後才看得到）。
const poll = (id, prompt, options, explanation) => ({ id, type: 'single', prompt, options, explanation });
const multiple = (id, prompt, options, correct, explanation, truth) => {
  if (truth) singles.push({ id, options, correct, truth, multi: true });
  return { id, type: 'multiple', prompt, options, correct, explanation };
};
const rubric = (criteria, reference, graderNotes) => ({ criteria, reference, ...(graderNotes ? { graderNotes } : {}) });
// 規準等級會送到學生端（成功標準）：只寫可觀察的能力要求，不寫算式、答案或判斷結論。
const crit = (id, label, levels) => {
  for (const [, d] of levels) {
    if (/[0-9xy²√＝=÷＋+−()（）△∠°：]/.test(d)) throw new Error(`${id} 的等級描述不可含算式或答案：${d}`);
    if (/不能|不可以|不平行|平行|中點|一半|錯在|沒有錯/.test(d)) throw new Error(`${id} 的等級描述不可含判斷結論：${d}`);
  }
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
const canvas = (id, prompt, r, kind = 'grid') => ({ id, type: 'canvas', prompt, canvas: kind, allowPhoto: true, aiAllowed: true, rubric: r });
const short = (id, prompt, r) => ({ id, type: 'short', prompt, aiAllowed: true, rubric: r });
const manip = (id, prompt, check, record, explanation) => ({ id, type: 'manipulate', prompt, check, record, explanation });
// 錯誤分析的規準（全單元一致）：find 只說有錯 0、指出第一個錯誤步驟 1、再說明錯因 2；fix 只看更正與計算。
// 批改提醒用【舉例】「作答」→ 向度 分數 的格式，g9-1-2-rubriccheck.py 檢查每個舉例對每個向度恰好給一個存在的分數。
const ERRCRIT = [
  crit('find', '找出錯誤', [[0, '沒有指出哪一步做錯，或只說有錯'], [1, '指出第一個做錯的步驟'], [2, '指出第一個做錯的步驟，並說明為什麼錯']]),
  crit('fix', '更正', [[0, '沒有更正，或只抄題目給的數、照抄錯例的結果'], [1, '只寫出正確結果而沒有更正後的算式，或算式對但結果有誤'], [2, '寫出更正後的算式，並用題目的數值算出正確結果']]),
];
const ex = (...items) => items.map(([what, sc]) => `【舉例】「${what}」→ ${Object.entries(sc).map(([k, v]) => `${k} ${v}`).join('、')}`).join('');
const reflect = (id, prompt, source) => ({
  id,
  phase: '後設認知',
  eyebrow: '最後 / 給自己打分數',
  title: '今天的內容，我掌握了多少？',
  body: '誠實評估，下一節課會從大家最沒把握的地方開始複習。',
  source,
  visual: 'cards',
  notes: '3 分以下的學生，下節課開頭用提取練習再做一次；可以請 4、5 分的同學上台說明「為什麼」。',
  activity: { id: `${id}-q`, type: 'scale', prompt, min: 1, max: 5, minLabel: '還需要再看一次', maxLabel: '可以教別人' },
});
const lesson = (id, n, sub, description, objectives, slides) => ({
  schemaVersion: 1,
  id,
  title: `1-2 比例線段（${n}）${sub}`,
  description,
  subject: '數學・九年級 1-2',
  duration: 45,
  objectives,
  slides,
});
const WORKED = '鷹架安排：工作範例先讓學生看圖、自己試算並作答，再按「下一步」一行一行對答案；每一行都問「這一行用到哪一個性質？」。';
const SOLO = '鷹架安排：隨堂先請學生在課本上獨立寫完，再開放 IRS；左圖是另一組數字的示範，寫完再看。';
const ERR = '收件後按「AI 批改」，覆核後發回。挑一兩份典型的寫法投影出來，請全班說出「哪一行、為什麼、怎麼改」。';

/* ═════════════════════ 圖的零件：由題目數據建座標、登記給 geomcheck ═════════════════════ */
const figs = [];
/** 登記一張圖：pts（放進版面後的座標）、conds（題目給的條件）。條件：['len', P, Q, 長]、['par', P, Q, R, S]、['area', [P, Q, R], 面積]、['mid', M, P, Q]、['ang', 頂點, P, Q, 度]、['on', P, Q, R]（P 在 QR 上）。 */
const reg = (id, pts, conds) => {
  figs.push({ id, pts, conds });
  return pts;
};
/** 旋轉使 B→C 水平、A 在上方（原始單位）。 */
const level = (pts) => {
  const [bx, by] = pts.B, [cx, cy] = pts.C;
  const th = -Math.atan2(cy - by, cx - bx);
  const out = {};
  for (const [n, [x, y]] of Object.entries(pts)) out[n] = [(x - bx) * Math.cos(th) - (y - by) * Math.sin(th), (x - bx) * Math.sin(th) + (y - by) * Math.cos(th)];
  if (out.A[1] < 0) for (const k of Object.keys(out)) out[k] = [out[k][0], -out[k][1]];
  return out;
};
const footP = (p, a, b) => {
  const d = [b[0] - a[0], b[1] - a[1]];
  const t = ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0] * d[0] + d[1] * d[1]);
  return [a[0] + d[0] * t, a[1] + d[1] * t];
};
const meetP = (a, b, c, d) => {
  const den = (a[0] - b[0]) * (c[1] - d[1]) - (a[1] - b[1]) * (c[0] - d[0]);
  const t = ((a[0] - c[0]) * (c[1] - d[1]) - (a[1] - c[1]) * (c[0] - d[0])) / den;
  return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])];
};
const poly = (pts, fill) => P.poly(pts, fill);
/** 點名：自動往遠離中心的方向放。 */
const autoNames = (Pt, list, center) => {
  const c = center ?? [Object.values(Pt).reduce((s, p) => s + p[0], 0) / Object.keys(Pt).length, Object.values(Pt).reduce((s, p) => s + p[1], 0) / Object.keys(Pt).length];
  return names(Object.fromEntries(list.map((n) => {
    const p = Pt[n];
    const d = [p[0] - c[0], p[1] - c[1]];
    const L = Math.hypot(...d) || 1;
    return [n, [p, (d[0] / L) * 0.5, (d[1] / L) * 0.5 - 0.1]];
  })));
};
/** 邊長標籤：放在 PQ 中點、往遠離 away 的一側。 */
const sideLab = (p, q, text, away, color = '#b4541a', off = 0.55) => {
  const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  let n = [-(q[1] - p[1]), q[0] - p[0]];
  const L = Math.hypot(...n);
  n = [n[0] / L, n[1] / L];
  if ((m[0] - away[0]) * n[0] + (m[1] - away[1]) * n[1] < 0) n = [-n[0], -n[1]];
  return G.lab(Math.round((m[0] + n[0] * off) * 100) / 100, Math.round((m[1] + n[1] * off) * 100) / 100, text, { size: 15, color });
};
/** △ABC 中 DE // BC（AD：AB＝t）。sides＝[BC, CA, AB]（原始單位）；回傳放好的座標。 */
const deTri = (id, sides, t, conds = [], box) => {
  const T = triSides(...sides);
  const raw = { ...T, D: lerpP(T.A, T.B, t), E: lerpP(T.A, T.C, t) };
  const { P: Pt } = place(raw, box);
  return reg(id, Pt, [['par', 'D', 'E', 'B', 'C'], ['on', 'D', 'A', 'B'], ['on', 'E', 'A', 'C'], ...conds]);
};
const triBase = (Pt, fill = fYELLOW, extra = []) => [poly([Pt.A, Pt.B, Pt.C], fill), ...autoNames(Pt, ['A', 'B', 'C', ...extra])];
const cen = (Pt) => [(Pt.A[0] + Pt.B[0] + Pt.C[0]) / 3, (Pt.A[1] + Pt.B[1] + Pt.C[1]) / 3];

/* ═════════════════════ 第 1 堂：三角形面積與底邊、平行線截比例線段性質① ═════════════════════ */
const lessonA = (() => {
  // 例 1：AD＝3、DB＝5（AB＝8；AC、BC 取 6.5、7）；CE ⊥ AB
  const e1raw = (() => {
    const T = triSides(7, 6.5, 8);
    return { ...T, D: lerpP(T.A, T.B, 3 / 8), E: footP(T.C, T.A, T.B) };
  })();
  const e1 = reg('a-ex1', place(e1raw).P, [['len', 'A', 'D', 3], ['len', 'D', 'B', 5], ['on', 'D', 'A', 'B']]);
  // 半完成：AD＝2、DB＝7、△ABC 面積 36（C 到 AB 的距離 8）
  const sRaw = level({ A: [0, 0], B: [9, 0], C: [2.4, 8], D: [2, 0] });
  const se = reg('a-semi', place(sRaw).P, [['len', 'A', 'D', 2], ['len', 'D', 'B', 7], ['area', ['A', 'B', 'C'], 36]]);
  // 隨堂示範：梯形 AD＝4、BC＝10，M 是 BC 中點
  const tp = reg('a-ex1-practice', place({ A: [2.2, 5], D: [6.2, 5], B: [0, 0], C: [10, 0], M: [5, 0] }).P, [['len', 'A', 'D', 4], ['len', 'B', 'C', 10], ['mid', 'M', 'B', 'C'], ['par', 'A', 'D', 'B', 'C']]);
  // 例 2：AD＝6、DB＝9、AE＝4、EC＝6（AB＝15、AC＝10、BC 取 13）
  const e2 = deTri('a-ex2', [13, 10, 15], 6 / 15, [['len', 'A', 'D', 6], ['len', 'D', 'B', 9], ['len', 'A', 'E', 4], ['len', 'E', 'C', 6]]);
  // 隨堂示範：AB＝9、AC＝15、AD＝3（AE＝5、EC＝10）
  const d2 = deTri('a-ex2-practice', [12, 15, 9], 3 / 9, [['len', 'A', 'B', 9], ['len', 'A', 'C', 15], ['len', 'A', 'D', 3], ['len', 'A', 'E', 5], ['len', 'E', 'C', 10]]);
  // 錯誤分析：AD＝10、DB＝25、AE＝12（EC 實為 30）
  const er = deTri('a-error', [38, 42, 35], 10 / 35, [['len', 'A', 'D', 10], ['len', 'D', 'B', 25], ['len', 'A', 'E', 12], ['len', 'E', 'C', 30]]);
  // 兩種情況的說明圖（❶ AD // BC，同底 BC）：座標登記給選項真假判斷
  reg('a-key', { A: [1, 5.8], D: [3.6, 5.8], B: [0.4, 1.4], C: [5, 1.4] }, [['par', 'A', 'D', 'B', 'C']]);
  // 問題探索：一般位置（AD：DB＝a：b）
  const pe = deTri('a-why', [9, 7.5, 9.6], 0.42);
  return lesson(
    'g9-1-2a',
    1,
    '面積與底邊、平行線截比例線段',
    '先操作「同高的兩個三角形」比較面積與底邊；再拖曳和底邊平行的直線，觀察它把三角形兩邊截成的線段，用面積說明其中的關係。例 1、例 2 與隨堂。',
    ['能說明同高三角形的面積與底邊之間的關係，並求面積比', '能用面積說明平行線截比例線段性質', '能寫出 DE // BC 時正確的比例式並求線段長'],
    [
      {
        id: 'a-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起舊工具',
        title: '比例式、三角形面積、平行線間的距離',
        body: '今天會用到三個舊工具：解比例式、三角形面積＝底×高÷2、兩平行線間的距離處處相等。',
        source: '對應課本 1-2 p.20 學習時光機（IRS 數字為自編）',
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            line([0.6, 8], [9.4, 8], { width: 2 }),
            line([0.6, 2.5], [9.4, 2.5], { width: 2 }),
            ...names({ L: [[9.4, 8], 0.45, 0], M: [[9.4, 2.5], 0.5, 0] }),
            line([2.5, 8], [2.5, 2.5], { color: RED, width: 2.4 }),
            line([7, 8], [7, 2.5], { color: BLUE, width: 2.4 }),
            ...right([2.5, 2.5], [3.5, 2.5], [2.5, 3.5]),
            ...right([7, 2.5], [8, 2.5], [7, 3.5]),
          ],
          lines: [S`$L\,/\!/\,M$ ⇒ 兩條垂直線段一樣長`],
          captions: ['平行線間的距離處處相等'],
          top: 8.6,
          x: 14.6,
          size: 16,
        }),
        activity: num(
          'a-retrieve-q',
          '先想起三個舊工具',
          [
            ['解比例式 5：8＝10：x，x＝？', '16', 'solve(Eq(5*x,8*10),x)[0]'],
            ['三角形的底是 8、高是 5，面積＝？', '20', '8*5/2'],
            ['L // M，兩線的距離是 6。A 在 L 上、B、C 在 M 上，BC＝7，△ABC 的面積＝？', '21', '7*6/2'],
          ],
          '(1) 內項乘積＝外項乘積：5x＝80，x＝16。(2) 8×5÷2＝20。(3) A 到 BC 的距離就是兩平行線的距離 6，面積＝7×6÷2＝21。',
        ),
        notes: '第 (3) 題鋪陳「平行線間同底的三角形面積相等」：不管 A 在 L 上哪裡，高都是 6。',
      },
      {
        id: 'a-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '兩個三角形，面積比是多少？',
        body: 'D 在 BC 上，BD＝4、DC＝12，連 AD 把 △ABC 分成兩塊。先猜：△ABD 面積：△ADC 面積是多少？',
        source: '對應課本 1-2 p.20（預測數字為自編）',
        activity: poll('a-predict-q', '△ABD 面積：△ADC 面積＝？', ['1：3', '1：4', '3：1', '要知道高才能比'], '兩個三角形的高都是 A 到 BC 的距離，面積比只看底：4：12＝1：3。下一頁拖拖看。'),
        notes: '預測頁不設正解（只看分布），保留疑問到下一頁的拖拉操作。選 1：4 的學生是把 DC 換成 BC；選「要知道高」的學生還沒想到兩個三角形的高相同。',
      },
      {
        id: 'a-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '同一個高的兩個三角形',
        body: '拖藍點 D 改變兩段底邊，拖橘點 A 左右移動（高不變）。看兩塊面積和兩段底邊。',
        source: '對應課本 1-2 p.20（可拖曳的圖為自編）',
        interactive: X.areaExplore(),
        activity: manip('a-explore-q', '拖 D，讓 △ABD 面積：△ADC 面積＝1：2，再按「送出我的操作」。', 'abs(2*(Dx-1)-(10-Dx))<0.01', ['Ax', 'Dx'], 'BD：DC 也要是 1：2，D 在 BC 的三等分點（BD＝3）。固定 D、左右移動 A 時，高和兩段底都不變，兩塊面積各自不變；固定 A、移動 D，兩塊面積才隨底的長短改變，而面積比一直等於 BD：DC。'),
        notes: '具體操作（CRA）。追問：D 不動、A 往右移，兩塊面積變了嗎？（都不變，因為高不變、底不變）D 移動時，面積比跟誰一樣？',
      },
      {
        id: 'a-key',
        phase: '圖式連結',
        eyebrow: '04 / 兩種情況',
        title: '兩種情況：比較底和高',
        body: '先作答；公布後按「下一步」看兩種情況，比較兩個三角形的底和高。',
        source: '對應課本 1-2 p.20 說明（IRS 為自編）',
        interactive: V.figSteps({
          view: VIEW,
          figure: [
            poly([[1, 5.8], [0.4, 1.4], [5, 1.4]], fYELLOW),
            poly([[3.6, 5.8], [0.4, 1.4], [5, 1.4]], 'rgba(47,128,237,.15)'),
            line([1, 5.8], [3.6, 5.8], { width: 2 }),
            ...names({ A: [[1, 5.8], -0.1, 0.45], D: [[3.6, 5.8], 0.1, 0.45], B: [[0.4, 1.4], -0.35, -0.35], C: [[5, 1.4], 0.35, -0.35] }),
            { ...line([1, 5.8], [1, 1.4], { color: RED, width: 1.6, dash: true }), step: 0 },
            { ...line([3.6, 5.8], [3.6, 1.4], { color: BLUE, width: 1.6, dash: true }), step: 0 },
            { ...poly([[7.4, 9.6], [5.6, 6.2], [6.6, 6.2]], 'rgba(255,138,61,.3)'), step: 2 },
            { ...poly([[7.4, 9.6], [6.6, 6.2], [9.6, 6.2]], 'rgba(47,128,237,.2)'), step: 2 },
            { ...line([7.4, 9.6], [7.4, 6.2], { color: RED, width: 1.6, dash: true }), step: 2 },
            ...names({ B: [[5.6, 6.2], -0.3, -0.35], D: [[6.6, 6.2], 0, -0.45], C: [[9.6, 6.2], 0.3, -0.35] }).map((x) => ({ ...x, step: 2 })),
          ],
          lines: [S`❶ $\triangle ABC$、$\triangle DBC$`, S`同底、高相等 ⇒ 面積相等`, S`❷ $\triangle ABD$、$\triangle ADC$`, S`同高 ⇒ 面積比＝底的比`],
          captions: ['❶ 兩個三角形的底和高，哪些一樣？', '底相等、高相等：面積相等', '❷ 高相等、底不相等', 'Key point：高相等時，面積比＝對應底邊的比'],
          top: 9.4,
          x: 14.8,
          gap: 1.9,
          size: 15,
        }),
        activity: single('a-key-q', '左圖 ❶ 中 AD // BC。若 △ABC 面積是 20，△DBC 面積是多少？', ['20', '10', '40', '要知道 AD 的長才能算'], 0, '△ABC、△DBC 同底 BC，AD // BC 使兩個高相等，所以面積相等＝20。高相等時，面積比＝對應底邊的比（課本 p.20 Key point）。', [
          'eqarea(G,"ABC","DBC")',
          'abs(area_of(G,"DBC")*2-area_of(G,"ABC"))<0.05',
          'abs(area_of(G,"DBC")-2*area_of(G,"ABC"))<0.05',
          'False',
        ]),
        notes: '課本 p.20。重點是「高相等」：同一個頂點、底在同一直線上，或頂點在和底平行的直線上，高都相等。',
      },
      {
        id: 'a-ex1',
        phase: '工作範例',
        eyebrow: '05 / 例 1 面積與底邊',
        title: '同高的三角形，面積比＝底的比',
        body: '先自己算：D 在 AB 上，AD＝3、DB＝5。兩題都輸入比值（前項÷後項，分數或等值小數均可）。',
        source: src(21),
        figures: [fig('ex1', '課本 p.21 例 1')],
        interactive: proof({
          figure: [
            ...triBase(e1, fORANGE, ['D']),
            line(e1.D, e1.C, { width: 1.8 }),
            line(e1.C, e1.E, { color: VIOLET, width: 1.4, dash: true }),
            ...right(e1.E, e1.A, e1.C),
            ...names({ E: [e1.E, -0.4, 0.1] }, { color: VIOLET }),
            sideLab(e1.A, e1.D, '3', e1.C),
            sideLab(e1.D, e1.B, '5', e1.C),
          ],
          rows: [
            { t: S`${OL('CE')} 是三個三角形共同的高`, s: 0, hl: [hi(e1.C, e1.E, VIOLET, { width: 3 })] },
            { t: S`(1) $\triangle ADC$：$\triangle DBC$＝${OL('AD')}：${OL('DB')}`, s: 1, hl: [hi(e1.A, e1.D, BLUE), hi(e1.D, e1.B, ORANGE)] },
            { t: '＝3：5', s: 2 },
            { t: S`(2) $\triangle DBC$：$\triangle ABC$＝${OL('DB')}：${OL('AB')}`, s: 3, hl: [hi(e1.D, e1.B, ORANGE), hi(e1.A, e1.B, RED, { width: 2.5 })] },
            { t: '＝5：(3＋5)＝5：8', s: 4 },
          ],
          captions: ['過 C 作 AB 的高 CE', '高相同，面積比＝底的比', '代入 AD＝3、DB＝5', '△DBC 的底是 DB，△ABC 的底是 AB', 'AB＝AD＋DB'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: num(
          'a-ex1-q',
          '例 1（請輸入比值：分數或等值小數均可）',
          [
            ['(1) △ADC 面積：△DBC 面積的比值＝？', '3/5', 'Rational(3,5)'],
            ['(2) △DBC 面積：△ABC 面積的比值＝？', '5/8', 'Rational(5,5+3)'],
          ],
          '(1) 同高 CE，面積比＝AD：DB＝3：5。(2) 面積比＝DB：AB＝5：(3＋5)＝5：8。比值可以寫成約分前的分數，平台依數值判分。',
        ),
        notes: `課本 p.21 例 1，教用答案 (1) 3：5 (2) 5：8。${WORKED}`,
      },
      {
        id: 'a-semi',
        phase: '半完成範例',
        eyebrow: '06 / 換你完成最後一步',
        title: '由面積比求面積',
        body: 'D 在 AB 上，AD＝2、DB＝7，△ABC 面積是 36。前面的步驟寫好了，完成最後一步：△ADC 面積＝？',
        source: srcSelf(21, '自編半完成範例，接例 1'),
        interactive: proof({
          figure: [...triBase(se, fYELLOW, ['D']), line(se.D, se.C, { width: 1.8 }), sideLab(se.A, se.D, '2', se.C), sideLab(se.D, se.B, '7', se.C)],
          rows: [
            { t: S`$\triangle ADC$、$\triangle ABC$ 同高（$C$ 到 ${OL('AB')}）`, s: 0 },
            { t: S`$\triangle ADC$：$\triangle ABC$＝${OL('AD')}：${OL('AB')}＝2：9`, s: 0, hl: [hi(se.A, se.D, BLUE)] },
            { t: S`$\triangle ADC$＝36×$\frac{2}{9}$＝？`, s: 0, color: RED },
            { t: S`$\triangle ADC$＝8`, s: 1 },
          ],
          captions: ['已寫好的步驟：同高、面積比＝底的比。換你算最後一步', '答案'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('a-semi-q', '△ADC 面積＝？', [['△ADC 面積＝？', '8', '36*Rational(2,9)']], '△ADC：△ABC＝2：9，△ADC＝36×2/9＝8。'),
        notes: '半完成範例：前三步在公布前就看得到（第 0 步），只留最後的計算。',
      },
      {
        id: 'a-ex1-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 1 隨堂：梯形被分成三塊',
        body: '先在課本上寫完再作答（寫成比值）。左圖是另一組數字的示範（AD＝4、BC＝10）。',
        source: srcDemo(21),
        figures: [fig('ex1-practice', '課本 p.21 例 1 隨堂練習')],
        interactive: proof({
          figure: [
            poly([tp.A, tp.B, tp.C, tp.D], fPINK),
            line(tp.A, tp.M, { width: 1.8 }),
            line(tp.D, tp.M, { width: 1.8 }),
            ...tick(tp.B, tp.M),
            ...tick(tp.M, tp.C),
            ...autoNames(tp, ['A', 'B', 'C', 'D', 'M']),
            sideLab(tp.A, tp.D, '4', tp.M),
            sideLab(tp.B, tp.C, '10', tp.A),
          ],
          rows: [
            { t: S`${OL('BM')}＝${OL('MC')}＝5`, s: 0, hl: [hi(tp.B, tp.M, ORANGE), hi(tp.M, tp.C, ORANGE)] },
            { t: '三個三角形的高都是梯形的高', s: 1 },
            { t: S`面積比＝${OL('BM')}：${OL('AD')}：${OL('MC')}`, s: 2, hl: [hi(tp.A, tp.D, BLUE)] },
            { t: '＝5：4：5', s: 3 },
          ],
          captions: ['M 是中點', 'AD // BC，三個三角形同高', '面積比＝底的比', '示範的結果'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num(
          'a-ex1-practice-q',
          '例 1 隨堂（AD＝7、BC＝12，寫成比值）',
          [
            ['(1) △ABM 面積：△AMD 面積的比值＝？', '6/7', 'Rational(12,2)/7'],
            ['(2) △AMD 面積：△DMC 面積的比值＝？', '7/6', '7/Rational(12,2)'],
          ],
          '(1) BM＝MC＝6，三個三角形同高，△ABM：△AMD＝BM：AD＝6：7。(2) △AMD：△DMC＝AD：MC＝7：6。合起來是 6：7：6。',
        ),
        notes: `課本 p.21 隨堂，教用答案 6：7：6（拆成兩個比值作答）。${SOLO}`,
      },
      {
        id: 'a-slide',
        phase: '具體操作',
        eyebrow: '08 / 拖曳平行線',
        title: '和底邊平行的直線，把兩邊截成什麼？',
        body: '上下拖綠點移動和 BC 平行的直線，交 AB、AC 於 D、E；左右拖橘點換一個三角形。比較兩邊被截成的比。',
        source: '對應課本 1-2 p.22 平行線截比例線段（可拖曳的圖為自編）',
        interactive: X.parallelExplore({ mode: 'sides' }),
        activity: manip('a-slide-q', '拖綠點，讓 AD：DB＝1：3，再看 AE：EC 是多少，然後按「送出我的操作」。', `abs(${X.T_PAR}-0.25)<0.01`, ['Ax', 'Py'], 'AD：DB＝1：3 時，AE：EC 也是 1：3。換一個三角形（拖橘點）也一樣。'),
        notes: '具體操作：讓學生看到「不管平行線在哪裡、三角形長什麼樣子，兩邊的比都一樣」。下一頁用面積說明為什麼。',
      },
      {
        id: 'a-why',
        phase: '圖式連結',
        eyebrow: '09 / 為什麼會一樣',
        title: '用面積說明（問題探索）',
        body: 'DE // BC、AD：DB＝a：b。課本用三個三角形的面積說明 AE：EC 也是 a：b。先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.22 問題探索（IRS 為自編）',
        figures: [fig('explore-q', '課本 p.22 問題探索：題目與圖 1'), fig('explore-123', '課本 p.22 問題探索 (1)～(3) 與圖 2～4')],
        interactive: proof({
          figure: [...triBase(pe, fYELLOW, ['D', 'E']), line(pe.D, pe.E, { width: 2 })],
          rows: [
            { t: S`連 ${OL('BE')}：$\triangle ADE$：$\triangle BDE$＝$a$：$b$`, s: 0, hl: [P.shade([pe.A, pe.D, pe.E], 'rgba(47,128,237,.35)'), P.shade([pe.B, pe.D, pe.E], 'rgba(18,163,154,.3)'), line(pe.B, pe.E, { color: TEAL, width: 2 })] },
            { t: S`連 ${OL('CD')}：$\triangle ADE$：$\triangle CDE$＝${OL('AE')}：${OL('EC')}`, s: 1, hl: [P.shade([pe.C, pe.D, pe.E], 'rgba(229,72,77,.25)'), line(pe.C, pe.D, { color: RED, width: 2 })] },
            { t: S`${PAR('DE', 'BC')} ⇒ $\triangle BDE$＝$\triangle CDE$`, s: 2, hl: [P.shade([pe.B, pe.D, pe.E], 'rgba(18,163,154,.3)'), P.shade([pe.C, pe.D, pe.E], 'rgba(229,72,77,.25)')] },
            { t: S`所以 ${OL('AE')}：${OL('EC')}＝$a$：$b$`, s: 3 },
          ],
          captions: ['(1) 同高：以 AD、DB 為底', '(2) 同高：以 AE、EC 為底', '(3) 同底 DE，DE // BC 使高相等', '(4) 兩個面積比的後項相等，所以兩個比相等'],
          top: 9.4,
          gap: 1.7,
          size: 14,
        }),
        activity: single('a-why-q', '第 (3) 步為什麼 △BDE 和 △CDE 的面積相等？', [S`同底 $\overline{DE}$，而且 ${PAR('DE', 'BC')}，$B$、$C$ 到 $\overline{DE}$ 的距離相等`, S`$\overline{BD}＝\overline{CE}$`, '兩個三角形全等', S`$D$、$E$ 是兩邊的中點`], 0, '平行線間的距離處處相等：B、C 都在和 DE 平行的 BC 上，所以兩個三角形的高相等，又同底 DE，面積相等。', [
          'eqarea(G,"BDE","CDE")',
          'eqlen(G,"B","D","C","E")',
          'False',
          'mid(G,"D","A","B") and mid(G,"E","A","C")',
        ]),
        notes: '課本 p.22 問題探索，可搭配書末 [3] 的證明。真假以一般位置的座標判斷（check.py 的 G＝a-why 的座標）。',
      },
      {
        id: 'a-ex2',
        phase: '工作範例',
        eyebrow: '10 / 例 2 性質①',
        title: '平行線截比例線段性質①',
        body: '先自己算：DE // BC，AD＝6、DB＝9、AE＝4，EC 是多少？',
        source: src(24),
        figures: [fig('ex2', '課本 p.24 例 2'), fig('prop1-key', '課本 p.23 Key point 平行線截比例線段性質①')],
        interactive: proof({
          figure: [...triBase(e2, fORANGE, ['D', 'E']), line(e2.D, e2.E, { width: 2 }), sideLab(e2.A, e2.D, '6', e2.C), sideLab(e2.D, e2.B, '9', e2.C), sideLab(e2.A, e2.E, '4', e2.B), sideLab(e2.E, e2.C, '?', e2.B, RED)],
          rows: [
            { t: S`${PAR('DE', 'BC')}`, s: 0, hl: [hi(e2.D, e2.E, TEAL, { width: 3 })] },
            { t: RAT('AD', 'DB', 'AE', 'EC'), s: 1, hl: [hi(e2.A, e2.D, BLUE), hi(e2.D, e2.B, ORANGE), hi(e2.A, e2.E, BLUE), hi(e2.E, e2.C, ORANGE)] },
            { t: S`6：9＝4：${OL('EC')}`, s: 2 },
            { t: S`6${OL('EC')}＝36`, s: 3 },
            { t: S`${OL('EC')}＝6`, s: 4 },
          ],
          captions: ['已知平行', '平行線截比例線段性質①', '代入', '內項乘積＝外項乘積', '答案'],
          top: 9.4,
          gap: 1.55,
          size: 15,
        }),
        activity: num('a-ex2-q', '例 2：EC 的長', [['EC＝？', '6', 'solve(Eq(6*x,9*4),x)[0]']], 'AD：DB＝AE：EC，6：9＝4：EC，6EC＝36，EC＝6。'),
        notes: `課本 p.24 例 2，教用答案 6。課本 p.23 的三種比例式（截圖）在這一頁一起整理。${WORKED}`,
      },
      {
        id: 'a-ex2-practice',
        phase: '隨堂練習',
        eyebrow: '11 / 隨堂練習',
        title: '例 2 隨堂：用全長列比例式',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AB＝9、AC＝15、AD＝3）。',
        source: srcDemo(24),
        figures: [fig('ex2-practice', '課本 p.24 例 2 隨堂練習')],
        interactive: proof({
          figure: [...triBase(d2, fYELLOW, ['D', 'E']), line(d2.D, d2.E, { width: 2 }), sideLab(d2.A, d2.D, '3', d2.C)],
          rows: [
            { t: RAT('AD', 'AB', 'AE', 'AC'), s: 0, hl: [hi(d2.A, d2.D, BLUE), hi(d2.A, d2.E, BLUE)] },
            { t: S`3：9＝${OL('AE')}：15`, s: 1 },
            { t: S`${OL('AE')}＝5`, s: 2 },
            { t: S`${OL('EC')}＝15－5＝10`, s: 3, hl: [hi(d2.E, d2.C, ORANGE)] },
          ],
          captions: ['已知 AB、AC 的全長，用「部分：全長」', '代入示範的數字', '解比例式', 'EC＝AC－AE'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num(
          'a-ex2-practice-q',
          '例 2 隨堂（AB＝12、AC＝18、AD＝6）',
          [
            ['(1) AE＝？', '9', '18*Rational(6,12)'],
            ['(2) EC＝？', '9', '18-18*Rational(6,12)'],
          ],
          '(1) AD：AB＝AE：AC，6：12＝AE：18，AE＝9。(2) EC＝18－9＝9。',
        ),
        notes: `課本 p.24 隨堂，教用答案 AE＝9、EC＝9。${SOLO}`,
      },
      {
        id: 'a-error',
        phase: '錯誤分析',
        eyebrow: '12 / 找錯',
        title: '小宇的 EC 對嗎？',
        body: 'DE // BC，AD＝10、DB＝25、AE＝12，求 EC。小宇的寫法如右。找出第一個做錯的那一行，寫出更正和理由。',
        source: srcSelf(24, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(er, fYELLOW, ['D', 'E']), line(er.D, er.E, { width: 2 }), sideLab(er.A, er.D, '10', er.C), sideLab(er.D, er.B, '25', er.C), sideLab(er.A, er.E, '12', er.B)],
          rows: [
            { t: '小宇：', s: 0 },
            { t: S`① ${RAT('AD', 'DB', 'AE', 'EC')}`, s: 0 },
            { t: S`② 10：25＝12：${OL('EC')}`, s: 0 },
            { t: S`③ 25${OL('EC')}＝120`, s: 0 },
            { t: S`④ ${OL('EC')}＝$\frac{24}{5}$`, s: 0 },
            { t: '哪一行開始錯？ ？', s: 0, color: RED },
          ],
          captions: ['小宇的寫法：找出開始錯的那一行'],
          top: 9.6,
          gap: 1.5,
          size: 15,
        }),
        activity: canvas(
          'a-error-q',
          '小宇從哪一行開始錯？寫出更正後的式子、理由和 EC 的長。',
          rubric(
            ERRCRIT,
            '第③行錯：比例式「內項乘積＝外項乘積」，10：25＝12：EC 應該是 10×EC＝25×12，10EC＝300，EC＝30。（小宇把 25 和 EC 相乘、10 和 12 相乘，乘錯了項。）',
            '驗算：10：25＝12：30 兩邊比值都是 2/5。也可以看圖檢查：EC 應該比 AE 長。' +
              ex(['只寫「小宇錯了」', { find: 0, fix: 0 }], ['只寫 EC＝30，沒有指出哪一步', { find: 0, fix: 1 }], ['第③步錯，10×EC＝25×12＝300，EC＝30', { find: 1, fix: 2 }], ['第③步錯，因為交叉相乘要外項乘外項、內項乘內項；10×EC＝25×12＝300，EC＝30', { find: 2, fix: 2 }], ['第③步錯，要寫 10×EC＝25×12＝300，EC＝3', { find: 1, fix: 1 }]),
          ),
        ),
        notes: `常見迷思：比例式交叉相乘時搭錯項。${ERR}`,
      },
      {
        id: 'a-exit',
        phase: '出場券',
        eyebrow: '13 / 出場券',
        title: '用自己的話說',
        body: '回想拖拉、問題探索與例 2，用自己的話回答：圖在紙上畫，短答欄填你的數字、算式和推理。',
        source: '對應課本 1-2 p.20–23 Key point（自編出場券）',
        activity: short(
          'a-exit-q',
          '在紙上畫一個 △ABC 和 DE // BC，自訂 AD、DB、AE 的長（不要用課本或今天的數字），算出 EC；再用你的數字寫出 △ADE、△BDE、△CDE 之間的面積比，說明為什麼可以這樣算。',
          rubric(
            [
              crit('calc', '自訂數字求線段', [[0, '沒有自訂數字，或只抄課本的例子'], [1, '有自訂數字，但沒有寫比例式、比例式對應錯或計算錯'], [2, '自訂數字、寫出對應正確的比例式並算出結果']]),
              crit('why', '用面積說明', [[0, '沒有說明，或只寫出性質的名稱'], [1, '用自己的數字寫出其中一組面積比'], [2, '用自己的數字寫出兩組面積比，並說明哪兩個三角形面積相等、為什麼']]),
            ],
            '例：AD＝4、DB＝7、AE＝8，4：7＝8：EC，EC＝14。△ADE：△BDE＝4：7、△ADE：△CDE＝8：14＝4：7，△BDE＝△CDE（同底 DE、DE // BC 使高相等），所以 AD：DB＝AE：EC。',
            '用到 6、9、4（例 2）或 12、18、6（隨堂）等今天出現過的數字，calc 給 0。' +
              ex(['只寫「AD：DB＝AE：EC」', { calc: 0, why: 0 }], ['AD＝4、DB＝7、AE＝8，EC＝14', { calc: 1, why: 0 }], ['AD＝4、DB＝7、AE＝8，4：7＝8：EC，EC＝14；△ADE：△BDE＝4：7，△ADE：△CDE＝8：14，△BDE＝△CDE 因為同底 DE、高相等', { calc: 2, why: 2 }], ['AD＝4、DB＝7、AE＝8，4：11＝8：EC，EC＝22；△ADE：△BDE＝4：7', { calc: 1, why: 1 }]),
          ),
        ),
      },
      reflect('a-reflect', '我能用「同高」求面積比，並寫出平行線截比例線段的比例式', '自編自評：對應課本 1-2 p.20–24 重點'),
    ],
  );
})();

/* ═════════════════════ 第 2 堂：性質②、利用截比例線段判斷平行 ═════════════════════ */
const lessonB = (() => {
  // 提取：DE // BC，AD＝2、DB＝6、AE＝3（EC＝9）
  // 例 3：DE＝3、DB＝4、BC＝5 → AD＝6（AB＝10、AC 取 9）
  const e3 = deTri('b-ex3', [5, 9, 10], 0.6, [['len', 'D', 'E', 3], ['len', 'D', 'B', 4], ['len', 'B', 'C', 5], ['len', 'A', 'D', 6]]);
  // 半完成：DE＝6、DB＝5、BC＝8 → AD＝15（AB＝20、AC 取 16）
  const sm = deTri('b-semi', [12, 14, 20], 0.75, [['len', 'D', 'E', 9], ['len', 'D', 'B', 5], ['len', 'B', 'C', 12], ['len', 'A', 'D', 15]]);
  // 隨堂示範：D、E 三等分 AB，BC＝18 → DF＝6、EG＝12（AB 取 16、AC 取 10）
  const tr = (() => {
    const T = triSides(18, 10, 16);
    const raw = { ...T, D: lerpP(T.A, T.B, 1 / 3), E: lerpP(T.A, T.B, 2 / 3), F: lerpP(T.A, T.C, 1 / 3), G: lerpP(T.A, T.C, 2 / 3) };
    return reg('b-ex3-practice', place(raw).P, [['len', 'B', 'C', 18], ['len', 'D', 'F', 6], ['len', 'E', 'G', 12], ['par', 'D', 'F', 'B', 'C'], ['par', 'E', 'G', 'B', 'C'], ['len', 'A', 'D', 16 / 3], ['len', 'D', 'E', 16 / 3]]);
  })();
  // 隨堂示範：AE＝5、EC＝10、AD＝7、DB＝14、∠C＝55° → ∠AED＝55°
  const cv = (() => {
    const r = (d) => (d * Math.PI) / 180;
    const Cc = [0, 0], A = [-15 * Math.cos(r(55)), 15 * Math.sin(r(55))];
    const B = [A[0] - Math.sqrt(441 - A[1] * A[1]), 0];
    const raw = { A, B, C: Cc, D: lerpP(A, B, 7 / 21), E: lerpP(A, Cc, 5 / 15) };
    return reg('b-converse-practice', place(raw).P, [['len', 'A', 'E', 5], ['len', 'E', 'C', 10], ['len', 'A', 'D', 7], ['len', 'D', 'B', 14], ['ang', 'C', 'A', 'B', 55], ['ang', 'E', 'A', 'D', 55]]);
  })();
  // 錯誤分析：AD＝5、DB＝10、BC＝18（DE 實為 6）
  const er = deTri('b-error', [18, 13, 15], 1 / 3, [['len', 'A', 'D', 5], ['len', 'D', 'B', 10], ['len', 'B', 'C', 18], ['len', 'D', 'E', 6]]);
  // 性質② 說明圖：一般位置；F 在 BC 上，DF // AC
  const pd = (() => {
    const T = triSides(9, 8, 9.4);
    const t = 0.4;
    const raw = { ...T, D: lerpP(T.A, T.B, t), E: lerpP(T.A, T.C, t), F: lerpP(T.B, T.C, 1 - t) };
    return reg('b-derive', place(raw).P, [['par', 'D', 'E', 'B', 'C'], ['par', 'D', 'F', 'A', 'C']]);
  })();
  // 判斷平行說明：AD：DB＝AE：EC（一般位置），F、G 是 B、C 到直線 DE 的垂足
  const cvp = deTri('b-converse', [9, 8.2, 9.6], 0.45);
  return lesson(
    'g9-1-2b',
    2,
    '性質②與判斷平行',
    '拖曳平行線，比較 DE 和 BC 的長；作輔助線說明新的比例式（例 3 與隨堂）。再反過來想：哪些比例條件能判斷兩線段平行？',
    ['能說明並使用平行線截比例線段性質②求線段長', '能利用截比例線段判斷兩線段平行，並用平行求角', '能說明哪一種比例條件不能用來判斷平行'],
    [
      {
        id: 'b-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起上一堂',
        title: '平行線截比例線段性質①',
        body: '上一堂的三種比例式，先各用一次。',
        source: '對應課本 1-2 p.23（IRS 數字為自編）',
        figures: [fig('prop1-key', '課本 p.23 Key point 平行線截比例線段性質①')],
        activity: num(
          'b-retrieve-q',
          'DE // BC，先想起性質①',
          [
            ['AD＝3、DB＝7、AE＝9，EC＝？', '21', '9*Rational(7,3)'],
            ['AD＝5、AB＝12、AC＝18，AE＝？', '15/2', '18*Rational(5,12)'],
          ],
          '(1) AD：DB＝AE：EC，3：7＝9：EC，EC＝21。(2) AD：AB＝AE：AC，5：12＝AE：18，AE＝15/2。',
        ),
        notes: '提醒：同一邊的線段對應同一邊的線段；部分對部分、部分對全長。',
      },
      {
        id: 'b-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '平行線段 DE 有多長？',
        body: 'DE // BC，AD：AB＝1：3。先猜：DE：BC 會是多少？',
        source: '對應課本 1-2 p.25（預測數字為自編）',
        figures: [fig('prop2-q', '課本 p.25 問題：DE：BC 為何？')],
        activity: poll('b-predict-q', 'DE：BC＝？', ['1：3', '1：2', '1：4', '要知道 AE 才能判斷'], 'DE：BC＝AD：AB＝1：3。下一頁拖拖看，再用平行四邊形說明為什麼。'),
        notes: '預測頁不設正解（只看分布）。選 1：2 的學生是用 AD：DB 來比 DE：BC，這是本節最常見的錯誤。',
      },
      {
        id: 'b-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: 'DE：BC 跟哪一個比一樣？',
        body: '上下拖綠點移動平行線。比較 DE÷BC、AD÷AB、AD÷DB 三個比值。',
        source: '對應課本 1-2 p.25（可拖曳的圖為自編）',
        interactive: X.parallelExplore({ mode: 'lens', P: 6 }),
        activity: manip('b-explore-q', '拖綠點，讓 DE：BC＝3：4，看 AD：AB、AD：DB 各是多少，再按「送出我的操作」。', `abs(${X.T_PAR}-0.75)<0.01`, ['Ax', 'Py'], 'DE：BC＝3：4 時，AD：AB 也是 3：4；AD：DB 是 3：1，和 DE：BC 不一樣。'),
        notes: '具體操作：讓學生自己看到 DE：BC 對的是「部分：全長」AD：AB，不是 AD：DB。',
      },
      {
        id: 'b-derive',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼',
        title: '作平行線，搬到同一條邊上',
        body: 'DE 不在 AB、AC 上，課本作一條平行線把 DE 搬到 BC 上。先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.25 說明（IRS 為自編）',
        interactive: proof({
          figure: [...triBase(pd, fYELLOW, ['D', 'E']), line(pd.D, pd.E, { width: 2 })],
          rows: [
            { t: S`作 ${PAR('DF', 'AC')}，交 ${OL('BC')} 於 $F$`, s: 0, hl: [line(pd.D, pd.F, { color: RED, width: 2, dash: true }), ...autoNames(pd, ['F'])] },
            { t: S`$DFCE$ 是平行四邊形 ⇒ ${OL('DE')}＝${OL('FC')}`, s: 1, hl: [P.shade([pd.D, pd.F, pd.C, pd.E], 'rgba(18,163,154,.25)'), hi(pd.D, pd.E, TEAL), hi(pd.F, pd.C, TEAL)] },
            { t: S`$\triangle ABC$ 中 ${PAR('DF', 'AC')} ⇒ ${OL('CF')}：${OL('CB')}＝${OL('AD')}：${OL('AB')}`, s: 2, hl: [hi(pd.A, pd.D, BLUE), hi(pd.C, pd.F, BLUE)] },
            { t: S`所以 ${OL('DE')}：${OL('BC')}＝${OL('AD')}：${OL('AB')}`, s: 3 },
          ],
          captions: ['作輔助線', '兩組對邊分別平行', '性質①（把 B 看成頂點、DF // AC）', '平行線截比例線段性質②'],
          top: 9.4,
          gap: 1.7,
          size: 14,
        }),
        activity: single('b-derive-q', '第二步為什麼 DE＝FC？', [S`$DFCE$ 的兩組對邊分別平行，是平行四邊形`, S`$F$ 是 $\overline{BC}$ 的中點`, S`$\overline{DF}＝\overline{AC}$`, S`$\overline{DE}$ 和 $\overline{FC}$ 都和 $\overline{BC}$ 在同一直線上`], 0, 'DE // FC（在 BC 上）、DF // EC（在 AC 上），DFCE 是平行四邊形，對邊相等。', [
          'par(G,"D","E","F","C") and par(G,"D","F","E","C")',
          'mid(G,"F","B","C")',
          'eqlen(G,"D","F","A","C")',
          'False',
        ]),
        notes: '課本 p.25 說明。重點是「搬」：DE 不在三角形的邊上，用平行四邊形搬到 BC 上，再用性質①。',
      },
      {
        id: 'b-ex3',
        phase: '工作範例',
        eyebrow: '05 / 例 3 性質②',
        title: '設 AD＝x 列方程式',
        body: '先自己算：DE // BC，DE＝3、DB＝4、BC＝5，AD 是多少？',
        source: src(26),
        figures: [fig('ex3', '課本 p.26 例 3')],
        interactive: proof({
          figure: [...triBase(e3, fVIOLET, ['D', 'E']), line(e3.D, e3.E, { width: 2 }), sideLab(e3.D, e3.E, '3', e3.B, '#b4541a', 0.4), sideLab(e3.D, e3.B, '4', e3.C), sideLab(e3.B, e3.C, '5', e3.A), sideLab(e3.A, e3.D, 'x', e3.C, RED)],
          rows: [
            { t: S`設 ${OL('AD')}＝$x$`, s: 0 },
            { t: S`${PAR('DE', 'BC')} ⇒ ${OL('AD')}：${OL('AB')}＝${OL('DE')}：${OL('BC')}`, s: 1, hl: [hi(e3.A, e3.D, BLUE), hi(e3.A, e3.B, BLUE, { width: 2.5 }), hi(e3.D, e3.E, ORANGE), hi(e3.B, e3.C, ORANGE)] },
            { t: S`$x：(x＋4)$＝3：5`, s: 2 },
            { t: S`$3x＋12＝5x$`, s: 3 },
            { t: S`$x＝6$`, s: 4 },
          ],
          captions: ['設未知數', '性質②：AB＝x＋4', '代入', '內項乘積＝外項乘積', '答案'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: num('b-ex3-q', '例 3：AD 的長', [['AD＝？', '6', 'solve(Eq(5*x,3*(x+4)),x)[0]']], '設 AD＝x，x：(x＋4)＝3：5，3x＋12＝5x，x＝6。'),
        notes: `課本 p.26 例 3，教用答案 6。${WORKED}`,
      },
      {
        id: 'b-semi',
        phase: '半完成範例',
        eyebrow: '06 / 換你完成最後一步',
        title: '同樣的方法，換一組數',
        body: 'DE // BC，DE＝9、DB＝5、BC＝12。前面的步驟寫好了，完成最後一步：AD＝？',
        source: srcSelf(26, '自編半完成範例，接例 3'),
        interactive: proof({
          figure: [...triBase(sm, fYELLOW, ['D', 'E']), line(sm.D, sm.E, { width: 2 }), sideLab(sm.D, sm.E, '9', sm.B, '#b4541a', 0.4), sideLab(sm.D, sm.B, '5', sm.C), sideLab(sm.B, sm.C, '12', sm.A), sideLab(sm.A, sm.D, 'x', sm.C, RED)],
          rows: [
            { t: S`設 ${OL('AD')}＝$x$，${OL('AD')}：${OL('AB')}＝${OL('DE')}：${OL('BC')}`, s: 0 },
            { t: S`$x：(x＋5)$＝9：12`, s: 0 },
            { t: S`$12x＝9x＋45$`, s: 0 },
            { t: S`$x＝$？`, s: 0, color: RED },
            { t: S`$x＝15$`, s: 1 },
          ],
          captions: ['已寫好的步驟：設未知數、列比例式、交叉相乘。換你算最後一步', '答案'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('b-semi-q', 'AD＝？', [['AD＝？', '15', 'solve(Eq(12*x,9*(x+5)),x)[0]']], '12x＝9x＋45，3x＝45，x＝15。'),
        notes: '半完成範例：只留最後的移項。',
      },
      {
        id: 'b-ex3-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 3 隨堂：三等分點的平行線',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（BC＝18）。',
        source: srcDemo(26),
        figures: [fig('ex3-practice', '課本 p.26 例 3 隨堂練習')],
        interactive: proof({
          figure: [
            ...triBase(tr, fORANGE, ['D', 'E', 'F', 'G']),
            line(tr.D, tr.F, { width: 2 }),
            line(tr.E, tr.G, { width: 2 }),
            ...tick(tr.A, tr.D),
            ...tick(tr.D, tr.E),
            ...tick(tr.E, tr.B),
            sideLab(tr.B, tr.C, '18', tr.A),
          ],
          rows: [
            { t: S`${OL('AD')}：${OL('AE')}：${OL('AB')}＝1：2：3`, s: 0 },
            { t: S`${OL('DF')}：${OL('BC')}＝${OL('AD')}：${OL('AB')}＝1：3`, s: 1, hl: [hi(tr.D, tr.F, BLUE), hi(tr.B, tr.C, ORANGE)] },
            { t: S`${OL('DF')}＝6`, s: 2 },
            { t: S`${OL('EG')}：${OL('BC')}＝2：3，${OL('EG')}＝12`, s: 3, hl: [hi(tr.E, tr.G, BLUE)] },
          ],
          captions: ['三等分', '性質②', '示範的結果', '同樣的方法'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num(
          'b-ex3-practice-q',
          '例 3 隨堂（BC＝12）',
          [
            ['(1) DF＝？', '4', '12*Rational(1,3)'],
            ['(2) EG＝？', '8', '12*Rational(2,3)'],
          ],
          '(1) DF：BC＝AD：AB＝1：3，DF＝4。(2) EG：BC＝AE：AB＝2：3，EG＝8。',
        ),
        notes: `課本 p.26 隨堂，教用答案 DF＝4、EG＝8。${SOLO}`,
      },
      {
        id: 'b-converse-explore',
        phase: '具體操作',
        eyebrow: '08 / 反過來想',
        title: '什麼時候 DE 會平行 BC？',
        body: '這次 D 固定、E 可以移動。調 E 的位置，看 AE：EC 和 AD：DB 的關係，什麼時候 DE 平行 BC。',
        source: '對應課本 1-2 p.27（可調整的圖為自編）',
        interactive: X.converseExplore(),
        activity: manip('b-converse-explore-q', '調 E，讓 DE 平行 BC，再按「送出我的操作」。', 'k*6==4*(10-k)', ['k'], 'AE：EC＝4：6＝AD：DB 時，兩側的分段比相等，DE 和 BC 平行。'),
        notes: '具體操作：截比例線段 ⇒ 平行（逆敘述）。畫面上的「平行／不平行」由斜率即時判斷。',
      },
      {
        id: 'b-converse',
        phase: '圖式連結',
        eyebrow: '09 / 為什麼',
        title: '比例相等，就會平行',
        body: 'AD：DB＝AE：EC。課本用面積說明 DE // BC。先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.27 說明（IRS 為自編）',
        interactive: proof({
          figure: [...triBase(cvp, fYELLOW, ['D', 'E']), line(cvp.D, cvp.E, { width: 2 }), line(cvp.B, cvp.E, { width: 1.4 }), line(cvp.C, cvp.D, { width: 1.4 })],
          rows: [
            { t: S`$\triangle ADE$：$\triangle BDE$＝${OL('AD')}：${OL('DB')}`, s: 0 },
            { t: S`$\triangle ADE$：$\triangle CDE$＝${OL('AE')}：${OL('EC')}`, s: 1 },
            { t: S`兩個比相等 ⇒ $\triangle BDE$＝$\triangle CDE$`, s: 2, hl: [P.shade([cvp.B, cvp.D, cvp.E], 'rgba(18,163,154,.3)'), P.shade([cvp.C, cvp.D, cvp.E], 'rgba(229,72,77,.25)')] },
            { t: S`同底 ${OL('DE')} ⇒ 高相等 ⇒ ${PAR('DE', 'BC')}`, s: 3 },
          ],
          captions: ['同高', '同高', '面積比的前項相同、比值相同，後項也相同', '兩個高相等，四邊形 BCGF 是平行四邊形（課本圖 7）'],
          top: 9.4,
          gap: 1.7,
          size: 14,
        }),
        activity: single('b-converse-q', '第三步為什麼 △BDE 和 △CDE 的面積相等？', [S`兩個面積比相等，而且前項都是 $\triangle ADE$`, S`$\overline{BD}＝\overline{CE}$`, S`已經知道 ${PAR('DE', 'BC')}`, '兩個三角形全等'], 0, '△ADE：△BDE＝△ADE：△CDE，前項是同一個三角形，所以後項相等。（「已經知道平行」是要證明的結論，不能拿來用。）', [
          'eqarea(G,"BDE","CDE")',
          'eqlen(G,"B","D","C","E")',
          'False',
          'False',
        ]),
        notes: '課本 p.27 說明。第三個選項是循環論證（用結論證結論），可以停下來討論。真假以 b-converse 的座標判斷（選項 3 是推理上不能用）。',
      },
      {
        id: 'b-converse-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '先判斷平行，再求角',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AE＝5、EC＝10、AD＝7、DB＝14、∠C＝55°）。',
        source: srcDemo(27),
        figures: [fig('converse-practice', '課本 p.27 隨堂練習')],
        interactive: proof({
          figure: [...triBase(cv, fTEAL, ['D', 'E']), line(cv.D, cv.E, { width: 2 }), ang(cv.A, cv.C, cv.B, '55°', RED), sideLab(cv.A, cv.E, '5', cv.B), sideLab(cv.E, cv.C, '10', cv.B), sideLab(cv.A, cv.D, '7', cv.C), sideLab(cv.D, cv.B, '14', cv.C)],
          rows: [
            { t: S`${OL('AE')}：${OL('EC')}＝5：10＝1：2`, s: 0 },
            { t: S`${OL('AD')}：${OL('DB')}＝7：14＝1：2`, s: 1 },
            { t: S`比例相等 ⇒ ${PAR('DE', 'BC')}`, s: 2, hl: [hi(cv.D, cv.E, TEAL)] },
            { t: S`$\angle AED＝\angle C＝55^\circ$（同位角）`, s: 3, hl: [ang(cv.A, cv.E, cv.D, '', BLUE)] },
          ],
          captions: ['先算兩個比', '同一個比', '利用截比例線段判斷平行', '平行線的同位角相等'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('b-converse-practice-q', '隨堂（AE＝2、AD＝EC＝4、DB＝8、∠B＝30°）', [['∠ADE＝？ 度', '30', '30']], 'AE：EC＝2：4＝1：2，AD：DB＝4：8＝1：2，所以 DE // BC，∠ADE＝∠B＝30°（同位角）。'),
        notes: `課本 p.27 隨堂，教用答案 30°。${SOLO}`,
      },
      {
        id: 'b-trap',
        phase: '交錯練習',
        eyebrow: '11 / 注意',
        title: '哪一個條件不能判斷平行？',
        body: 'D 在 AB 上，E 要取在 AC 上。四個比例條件中，有一個不能保證 DE // BC。想一想：用圓規畫畫看。',
        source: '對應課本 1-2 p.28（選項為課本 Key point 與「注意喔」改寫）',
        activity: single('b-trap-q', '哪一個條件「不能」保證 DE // BC？', [RAT('DE', 'BC', 'AD', 'AB'), RAT('AD', 'DB', 'AE', 'EC'), RAT('AD', 'AB', 'AE', 'AC'), RAT('DB', 'AB', 'EC', 'AC')], 0, '以 D 為圓心、所求長為半徑畫弧，可能交 AC 於兩點 E、E′，其中一點的連線不平行 BC（課本 p.28 注意喔）。其他三個比例式都能判斷平行。', [
          'not trap_ok("len")',
          'not trap_ok("ratio1")',
          'not trap_ok("ratio2")',
          'not trap_ok("ratio3")',
        ]),
        notes: '課本 p.28。真假由 check.py 在座標上解出每個條件下 E 的所有可能位置，看是否都平行判斷。公布後再投影課本 p.28 的 E′ 圖（在最後一頁的截圖）。',
      },
      {
        id: 'b-error',
        phase: '錯誤分析',
        eyebrow: '12 / 找錯',
        title: '小安的 DE 對嗎？',
        body: 'DE // BC，AD＝5、DB＝10、BC＝18，求 DE。小安的寫法如右。找出第一個做錯的那一行，寫出更正和理由。',
        source: srcSelf(26, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(er, fYELLOW, ['D', 'E']), line(er.D, er.E, { width: 2 }), sideLab(er.A, er.D, '5', er.C), sideLab(er.D, er.B, '10', er.C), sideLab(er.B, er.C, '18', er.A)],
          rows: [
            { t: '小安：', s: 0 },
            { t: S`① ${OL('DE')}：${OL('BC')}＝${OL('AD')}：${OL('DB')}`, s: 0 },
            { t: S`② ${OL('DE')}：18＝5：10`, s: 0 },
            { t: S`③ ${OL('DE')}＝9`, s: 0 },
            { t: '哪一行開始錯？ ？', s: 0, color: RED },
          ],
          captions: ['小安的寫法：找出開始錯的那一行'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: canvas(
          'b-error-q',
          '小安從哪一行開始錯？寫出更正後的式子、理由和 DE 的長。',
          rubric(
            ERRCRIT,
            '第①行錯：性質② 是 DE：BC＝AD：AB（部分：全長），不是 AD：DB。AB＝5＋10＝15，DE：18＝5：15，DE＝6。',
            '也可以用比值 DE＝18×5/15＝6。' +
              ex(['只寫「答案不對」', { find: 0, fix: 0 }], ['只寫 DE＝6', { find: 0, fix: 1 }], ['第①步錯，DE：18＝5：15，DE＝6', { find: 1, fix: 2 }], ['第①步錯，因為 DE：BC 是部分對全長，另一邊也要用 AD：AB，用 DB 當分母會變成部分對剩下的部分；DE：18＝5：15，DE＝6', { find: 2, fix: 2 }], ['第①步錯，因為 DE：BC 是部分對全長，另一邊也要用 AD：AB，不是 AD：DB；DE：18＝5：15，DE＝5', { find: 2, fix: 1 }]),
          ),
        ),
        notes: `常見迷思：把性質② 寫成 DE：BC＝AD：DB（就是預測頁選 1：2 的想法）。${ERR}`,
      },
      {
        id: 'b-exit',
        phase: '出場券',
        eyebrow: '13 / 出場券',
        title: '用自己的話說',
        body: '回想拖拉、例 3 與判斷平行，用自己的話回答。',
        source: '對應課本 1-2 p.25–28 Key point（自編出場券）',
        activity: short(
          'b-exit-q',
          '自訂 AD、DB、BC 的長（不要用課本或今天的數字），在 DE // BC 時求 DE；再自訂一組 AD、DB、AE、EC 的長，判斷 DE 和 BC 的位置關係並寫出理由。',
          rubric(
            [
              crit('prop2', '自訂數字求平行線段', [[0, '沒有自訂數字，或只抄課本的例子'], [1, '有自訂數字，但沒有寫比例式、比例式對應錯或計算錯'], [2, '自訂數字、寫出對應正確的比例式並算出結果']]),
              crit('conv', '判斷位置關係', [[0, '沒有判斷，或只寫結論沒有理由'], [1, '作出判斷，但理由的比例式對應不完整'], [2, '作出判斷，並用自己的數值寫出兩個比來說明']]),
            ],
            '例：AD＝1、DB＝4、BC＝10，DE：10＝1：5，DE＝2。另一組 AD＝2、DB＝6、AE＝3、EC＝9：2：6＝3：9，所以 DE // BC（若兩個比不相等則不平行，也正確）。',
            '判斷的結論只要和學生自己的數字一致就算對。' +
              ex(['只寫「DE：BC＝AD：AB」', { prop2: 0, conv: 0 }], ['AD＝1、DB＝4、BC＝10，DE＝2', { prop2: 1, conv: 0 }], ['AD＝1、DB＝4、BC＝10，DE：10＝1：5，DE＝2', { prop2: 2, conv: 0 }], ['AD＝1、DB＝4、BC＝10，DE：10＝1：4，DE＝2.5', { prop2: 1, conv: 0 }], ['AD＝2、DB＝6、AE＝3、EC＝9，平行，因為 2：6＝3：9', { prop2: 0, conv: 2 }], ['AD＝2、DB＝6、AE＝3、EC＝9，平行', { prop2: 0, conv: 0 }]),
          ),
        ),
      },
      {
        ...reflect('b-reflect', '我能用性質②求線段長，並判斷兩線段是否平行', '自編自評：對應課本 1-2 p.25–28 重點'),
      },
    ],
  );
})();

/* ═════════════════════ 第 3 堂：三角形兩邊中點連線段性質 ═════════════════════ */
const lessonC = (() => {
  const midTri = (id, sides, conds = []) => {
    const T = triSides(...sides);
    const raw = { ...T, D: lerpP(T.A, T.B, 0.5), E: lerpP(T.A, T.C, 0.5) };
    return reg(id, place(raw).P, [['mid', 'D', 'A', 'B'], ['mid', 'E', 'A', 'C'], ...conds]);
  };
  // 例 4：AD＝DE＝4（AB＝8、BC＝8、AC 取 7）
  const e4 = midTri('c-ex4', [8, 7, 8], [['len', 'A', 'D', 4], ['len', 'D', 'E', 4]]);
  // 半完成：AB＝14、AC＝10、BC＝12
  const sm = midTri('c-semi', [12, 10, 14], [['len', 'A', 'B', 14], ['len', 'A', 'C', 10], ['len', 'B', 'C', 12]]);
  // 例 4 隨堂示範：AB＝10、BC＝6（AC 取 8）
  const dm = midTri('c-ex4-practice', [6, 8, 10], [['len', 'A', 'B', 10], ['len', 'B', 'C', 6]]);
  // 過中點作平行線 隨堂示範：AC＝13、BC＝12、AD＝DB＝2.5（∠B＝90°）
  const mp = midTri('c-mid-practice', [12, 13, 5], [['len', 'A', 'C', 13], ['len', 'B', 'C', 12], ['len', 'A', 'D', 2.5], ['len', 'D', 'B', 2.5], ['par', 'D', 'E', 'B', 'C']]);
  // 說明圖：一般位置
  const gm = midTri('c-midpoint', [9, 7.6, 9.2]);
  const gc = midTri('c-mid-converse', [9, 9.8, 8]);
  // 錯誤分析：AB＝14、AC＝12、BC＝19
  const er = midTri('c-error', [19, 12, 14], [['len', 'A', 'B', 14], ['len', 'A', 'C', 12], ['len', 'B', 'C', 19]]);
  const midMarks = (Q) => [...tick(Q.A, Q.D), ...tick(Q.D, Q.B), ...tick(Q.A, Q.E, 2), ...tick(Q.E, Q.C, 2)];
  return lesson(
    'g9-1-2c',
    3,
    '三角形兩邊中點連線段',
    '當截點剛好是兩邊的中點時，比例線段性質會變成什麼？拖曳頂點觀察兩邊中點的連線，完成例 4 與隨堂；再看過一邊中點作平行線會通過哪裡。',
    ['能說明三角形兩邊中點連線段的性質並求長度', '能說明過三角形一邊中點且平行另一邊的直線會通過哪一點', '能利用中點連線段性質求周長與線段長'],
    [
      {
        id: 'c-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起上兩堂',
        title: '性質①、性質②',
        body: '今天的性質是前兩堂的特例。先各用一次。',
        source: '對應課本 1-2 p.23、p.25（IRS 數字為自編）',
        figures: [fig('summary-2', '課本 p.34 重點整理：平行線截比例線段性質')],
        activity: num(
          'c-retrieve-q',
          'DE // BC，先想起性質①②',
          [
            ['AD：AB＝3：5、BC＝35，DE＝？', '21', '35*Rational(3,5)'],
            ['AD＝4、DB＝8、AE＝11，EC＝？', '22', '11*Rational(8,4)'],
          ],
          '(1) DE：BC＝AD：AB＝3：5，DE＝21。(2) AD：DB＝AE：EC，4：8＝11：EC，EC＝22。',
        ),
        notes: '兩題都是性質①②；今天的中點是它們的特例。',
      },
      {
        id: 'c-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '兩邊中點連起來',
        body: 'D、E 分別是 AB、AC 的中點，BC＝10。先猜：DE 的長是多少？',
        source: '對應課本 1-2 p.29（預測數字為自編）',
        activity: poll('c-predict-q', 'DE＝？', ['5', '10', '20', '要知道 AB、AC 才能算'], 'D、E 是中點，AD：AB＝1：2；先確認 DE // BC，再用性質②：DE＝½BC＝5。下一頁拖拖看。'),
        notes: '預測頁不設正解（只看分布）。',
      },
      {
        id: 'c-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '兩邊中點的連線',
        body: '拖橘點 A 到任何地方、左右拖藍點 C。觀察 DE 的位置與長度，和 BC 比一比。',
        source: '對應課本 1-2 p.29（可拖曳的圖為自編）',
        interactive: X.midExplore(),
        activity: manip('c-explore-q', '拖藍點 C，讓 DE＝4.5，看 BC 是多少，再按「送出我的操作」。', 'abs(Cx-10)<0.01', ['Ax', 'Ay', 'Cx'], 'DE＝4.5 時 BC＝9：不管 A 拖到哪裡，DE 都和 BC 一樣是水平的，長度是 BC 的一半。'),
        notes: '具體操作：A 隨便拖，DE 的長度都不變，只跟 BC 有關。',
      },
      {
        id: 'c-midpoint',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼',
        title: '中點連線段：先平行，再算長度',
        body: '用上兩堂的性質說明中點連線段的位置和長度。先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.29 說明（IRS 為自編）',
        interactive: proof({
          figure: [...triBase(gm, fORANGE, ['D', 'E']), line(gm.D, gm.E, { width: 2 }), ...midMarks(gm)],
          rows: [
            { t: S`$D$、$E$ 是 ${OL('AB')}、${OL('AC')} 的中點`, s: 0 },
            { t: S`${OL('AD')}：${OL('DB')}＝${OL('AE')}：${OL('EC')}＝1：1 ⇒ ${PAR('DE', 'BC')}`, s: 1, hl: [hi(gm.A, gm.D, BLUE), hi(gm.D, gm.B, BLUE), hi(gm.A, gm.E, ORANGE), hi(gm.E, gm.C, ORANGE), hi(gm.D, gm.E, TEAL)] },
            { t: S`性質② ⇒ ${OL('DE')}：${OL('BC')}＝${OL('AD')}：${OL('AB')}＝1：2`, s: 2 },
            { t: S`${OL('DE')}＝$\frac{1}{2}$${OL('BC')}`, s: 3 },
          ],
          captions: ['D、E 是中點', '利用截比例線段判斷平行', '平行之後才能用性質②', '三角形兩邊中點連線段性質'],
          top: 9.4,
          gap: 1.7,
          size: 15,
        }),
        activity: single('c-midpoint-q', '已知 D、E 是中點，為什麼可以說 DE // BC？', [S`${OL('AD')}：${OL('DB')}＝${OL('AE')}：${OL('EC')}，由截比例線段判斷平行`, S`${OL('DE')}＝$\frac{1}{2}$${OL('BC')}`, S`$\triangle ADE$ 是等腰三角形`, S`$D$、$E$ 到 ${OL('BC')} 的距離不同`], 0, 'D、E 是中點，AD：DB＝AE：EC＝1：1，利用截比例線段判斷 DE // BC（課本 p.28）。DE＝½BC 是之後才得到的結果，不能拿來證明平行。', [
          'mid(G,"D","A","B") and mid(G,"E","A","C")',
          'False',
          'eqlen(G,"A","D","A","E")',
          'not par(G,"D","E","B","C")',
        ]),
        notes: '課本 p.29 說明。強調順序：先由比例判斷平行，再用性質②求長度。選項 2 是用結論證明，真假欄記為不能用。',
      },
      {
        id: 'c-ex4',
        phase: '工作範例',
        eyebrow: '05 / 例 4 中點連線段',
        title: '由 AD、DE 求 AB＋BC',
        body: '先自己算：D、E 是 AB、AC 的中點，AD＝DE＝4，AB＋BC 是多少？',
        source: src(29),
        figures: [fig('ex4', '課本 p.29 例 4')],
        interactive: proof({
          figure: [...triBase(e4, fYELLOW, ['D', 'E']), line(e4.D, e4.E, { width: 2 }), ...midMarks(e4), sideLab(e4.A, e4.D, '4', e4.C), sideLab(e4.D, e4.E, '4', e4.B, '#b4541a', 0.4)],
          rows: [
            { t: S`$D$、$E$ 是中點`, s: 0 },
            { t: S`${OL('AB')}＝2${OL('AD')}＝2×4＝8`, s: 1, hl: [hi(e4.A, e4.B, BLUE)] },
            { t: S`${OL('BC')}＝2${OL('DE')}＝2×4＝8`, s: 2, hl: [hi(e4.B, e4.C, ORANGE)] },
            { t: S`${OL('AB')}＋${OL('BC')}＝16`, s: 3 },
          ],
          captions: ['已知', '中點：AB 是 AD 的 2 倍', '中點連線段：BC 是 DE 的 2 倍', '答案'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('c-ex4-q', '例 4：AB＋BC', [['AB＋BC＝？', '16', '2*4+2*4']], 'AB＝2AD＝8，BC＝2DE＝8，AB＋BC＝16。'),
        notes: `課本 p.29 例 4，教用答案 16。${WORKED}`,
      },
      {
        id: 'c-semi',
        phase: '半完成範例',
        eyebrow: '06 / 換你完成最後一步',
        title: '中點連成的小三角形周長',
        body: 'D、E 是 AB、AC 的中點，AB＝14、AC＝10、BC＝12。前面的步驟寫好了，完成最後一步：△ADE 的周長＝？',
        source: srcSelf(29, '自編半完成範例，接例 4'),
        interactive: proof({
          figure: [...triBase(sm, fORANGE, ['D', 'E']), line(sm.D, sm.E, { width: 2 }), ...midMarks(sm), sideLab(sm.B, sm.C, '12', sm.A)],
          rows: [
            { t: S`${OL('AD')}＝$\frac{1}{2}$×14＝7`, s: 0 },
            { t: S`${OL('AE')}＝$\frac{1}{2}$×10＝5`, s: 0 },
            { t: S`${OL('DE')}＝$\frac{1}{2}$×12＝6`, s: 0 },
            { t: '周長＝？', s: 0, color: RED },
            { t: '周長＝18', s: 1 },
          ],
          captions: ['已寫好的步驟：三邊都是原來的一半。換你算周長', '答案'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('c-semi-q', '△ADE 的周長＝？', [['△ADE 的周長＝？', '18', '7+5+6']], '7＋5＋6＝18，是 △ABC 周長 36 的一半。'),
        notes: '半完成範例：只留相加。追問：小三角形的周長和大三角形有什麼關係？',
      },
      {
        id: 'c-ex4-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 4 隨堂',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AB＝10、BC＝6）。',
        source: srcDemo(29),
        figures: [fig('ex4-practice', '課本 p.29 例 4 隨堂練習')],
        interactive: proof({
          figure: [...triBase(dm, fVIOLET, ['D', 'E']), line(dm.D, dm.E, { width: 2 }), ...midMarks(dm), sideLab(dm.B, dm.C, '6', dm.A)],
          rows: [
            { t: S`${OL('AD')}＝$\frac{1}{2}$×10＝5`, s: 0 },
            { t: S`${OL('DE')}＝$\frac{1}{2}$×6＝3`, s: 1 },
            { t: S`${OL('AD')}－${OL('DE')}＝2`, s: 2 },
          ],
          captions: ['中點', '中點連線段', '示範的結果'],
          top: 9,
          gap: 1.8,
          size: 15,
        }),
        activity: num('c-ex4-practice-q', '例 4 隨堂（AB＝6、BC＝4）', [['AD－DE＝？', '1', '6/2-4/2']], 'AD＝½×6＝3，DE＝½×4＝2，AD－DE＝1。'),
        notes: `課本 p.29 隨堂，教用答案 1。${SOLO}`,
      },
      {
        id: 'c-mid-converse',
        phase: '圖式連結',
        eyebrow: '08 / 反過來',
        title: '過一邊中點作平行線',
        body: 'D 是 AB 的中點，過 D 作 BC 的平行線交 AC 於 E。E 會落在哪裡？先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.30 說明（IRS 為自編）',
        interactive: proof({
          figure: [...triBase(gc, fORANGE, ['D', 'E']), line(gc.D, gc.E, { color: RED, width: 2, dash: true }), ...tick(gc.A, gc.D), ...tick(gc.D, gc.B)],
          rows: [
            { t: S`$D$ 是中點，${PAR('DE', 'BC')}`, s: 0 },
            { t: S`性質① ⇒ ${OL('AE')}：${OL('EC')}＝${OL('AD')}：${OL('DB')}`, s: 1, hl: [hi(gc.A, gc.E, ORANGE), hi(gc.E, gc.C, ORANGE)] },
            { t: S`＝1：1`, s: 2, hl: [...tick(gc.A, gc.E, 2), ...tick(gc.E, gc.C, 2)] },
          ],
          captions: ['已知', '平行線截比例線段性質①', 'E 的位置'],
          top: 9,
          gap: 1.8,
          size: 15,
        }),
        activity: single('c-mid-converse-q', 'AE：EC＝？', ['1：1', '1：2', '2：1', '要知道 BC 才能判斷'], 0, 'AE：EC＝AD：DB＝1：1，E 是 AC 的中點：過三角形一邊中點且平行另一邊的直線，會通過第三邊的中點（課本 p.30）。', [
          'eqlen(G,"A","E","E","C")',
          'abs(dist(G,"A","E")-dist(G,"E","C")/2)<1e-6',
          'abs(dist(G,"A","E")-2*dist(G,"E","C"))<1e-6',
          'False',
        ]),
        notes: '課本 p.30 說明。說明的截圖放在下一頁（隨堂），避免這一頁的截圖直接給出答案。',
      },
      {
        id: 'c-mid-practice',
        phase: '隨堂練習',
        eyebrow: '09 / 隨堂練習',
        title: '過中點的平行線',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AC＝13、BC＝12、AD＝DB＝2.5）。',
        source: srcDemo(30),
        figures: [fig('mid-practice', '課本 p.30 隨堂練習')],
        interactive: proof({
          figure: [...triBase(mp, fTEAL, ['D', 'E']), line(mp.D, mp.E, { width: 2 }), ...right(mp.B, mp.A, mp.C), sideLab(mp.A, mp.C, '13', mp.B), sideLab(mp.B, mp.C, '12', mp.A), ...tick(mp.A, mp.D), ...tick(mp.D, mp.B)],
          rows: [
            { t: S`${OL('AD')}＝${OL('DB')}＝2.5、${PAR('DE', 'BC')}`, s: 0 },
            { t: S`⇒ $E$ 是 ${OL('AC')} 的中點`, s: 1 },
            { t: S`${OL('AE')}＝$\frac{1}{2}$×13＝6.5`, s: 2, hl: [hi(mp.A, mp.E, ORANGE)] },
            { t: S`${OL('DE')}＝$\frac{1}{2}$×12＝6`, s: 3, hl: [hi(mp.D, mp.E, BLUE)] },
          ],
          captions: ['示範的已知條件', '過中點的平行線通過第三邊的中點', '中點', '中點連線段'],
          top: 9,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'c-mid-practice-q',
          '隨堂（AC＝17、BC＝15、AD＝DB＝4）',
          [
            ['(1) AE＝？', '17/2', 'Rational(17,2)'],
            ['(2) DE＝？', '15/2', 'Rational(15,2)'],
          ],
          '(1) D 是中點、DE // BC，E 是 AC 的中點，AE＝17/2。(2) DE＝½BC＝15/2。',
        ),
        notes: `課本 p.30 隨堂，教用答案 AE＝17/2、DE＝15/2（可以寫 8.5、7.5）。${SOLO}`,
      },
      {
        id: 'c-error',
        phase: '錯誤分析',
        eyebrow: '10 / 找錯',
        title: '小晴的周長對嗎？',
        body: 'D、E 是 AB、AC 的中點，AB＝14、AC＝12、BC＝19，求 △ADE 的周長。小晴的寫法如右。找出第一個做錯的那一行，寫出更正和理由。',
        source: srcSelf(29, '自編錯誤分析'),
        interactive: proof({
          figure: [...triBase(er, fYELLOW, ['D', 'E']), line(er.D, er.E, { width: 2 }), ...midMarks(er), sideLab(er.B, er.C, '19', er.A)],
          rows: [
            { t: '小晴：', s: 0 },
            { t: S`① ${OL('AD')}＝7、${OL('AE')}＝6`, s: 0 },
            { t: S`② ${OL('DE')}＝2${OL('BC')}＝38`, s: 0 },
            { t: S`③ 周長＝7＋6＋38＝51`, s: 0 },
            { t: '哪一行開始錯？ ？', s: 0, color: RED },
          ],
          captions: ['小晴的寫法：找出開始錯的那一行'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: canvas(
          'c-error-q',
          '小晴從哪一行開始錯？寫出更正後的式子、理由和周長。',
          rubric(
            ERRCRIT,
            '第②行錯：兩邊中點的連線段是第三邊的一半，DE＝½BC＝9.5（小晴寫成 2 倍）。周長＝7＋6＋9.5＝22.5。',
            '也可以說明「△ADE 的周長是 △ABC 周長的一半」：(14＋12＋19)÷2＝22.5。可以請學生看圖檢查：DE 比 BC 短，不可能是 38。' +
              ex(['只寫「周長算錯」', { find: 0, fix: 0 }], ['只寫周長＝22.5', { find: 0, fix: 1 }], ['第②步錯，DE＝½×19＝9.5，周長＝7＋6＋9.5＝22.5', { find: 1, fix: 2 }], ['第②步錯，中點連線段是第三邊的一半不是 2 倍；DE＝½×19＝9.5，周長＝7＋6＋9.5＝22.5', { find: 2, fix: 2 }], ['第②步錯，中點連線段是第三邊的一半，不是 2 倍；DE＝½×19＝9.5，周長＝7＋6＋9.5＝23', { find: 2, fix: 1 }]),
          ),
        ),
        notes: `常見迷思：把 DE＝½BC 記反（課本 p.35 自我檢核 3）。${ERR}`,
      },
      {
        id: 'c-exit',
        phase: '出場券',
        eyebrow: '11 / 出場券',
        title: '用自己的話說',
        body: '回想拖拉與兩個說明，用自己的話回答。',
        source: '對應課本 1-2 p.30 Key point（自編出場券）',
        activity: short(
          'c-exit-q',
          '自訂 △ABC 的三邊長（不要用課本或今天的數字），D、E 是 AB、AC 的中點：求 DE 和 △ADE 的周長，並寫出每一步用到的性質。',
          rubric(
            [
              crit('calc', '自訂數字計算', [[0, '沒有自訂數字，或只抄課本的例子'], [1, '有自訂數字，但其中一個長度算錯'], [2, '自訂數字，算對連線段長與小三角形周長']]),
              crit('order', '用到的性質', [[0, '沒有寫性質，或只抄性質的公式、沒有用在自己的數字上'], [1, '把性質用在自己的數字上算出連線段長，但沒有交代周長怎麼由各邊得到'], [2, '寫出求連線段長用的性質，直接引用課本的性質或自己由比例推出都可以，並交代周長怎麼由各邊得到']]),
            ],
            '例：AB＝8、AC＝6、BC＝10：由中點連線段性質 DE＝½BC＝5；AD＝½AB＝4、AE＝½AC＝3，周長＝4＋3＋5＝12。（也可以先由 AD：DB＝AE：EC＝1：1 判斷 DE // BC，再由性質② DE：BC＝AD：AB＝1：2 求 DE。）',
            '三邊要能成三角形；不能成三角形的數字 calc 最多 1。題目沒有要求證明平行：直接引用中點連線段性質求 DE，order 可以給 2。' +
              ex(['只寫「DE＝½BC」', { calc: 0, order: 0 }], ['AB＝8、AC＝6、BC＝10，DE＝5，周長＝12', { calc: 2, order: 0 }], ['AB＝8、AC＝6、BC＝10，DE＝5，周長＝24', { calc: 1, order: 0 }], ['AB＝8、AC＝6、BC＝10，比例 1：1 所以平行，再用性質② DE＝5，AD、AE 是兩邊的一半，周長＝4＋3＋5＝12', { calc: 2, order: 2 }], ['AB＝8、AC＝6、BC＝10，由中點連線段性質 DE＝½×10＝5，AD＝4、AE＝3 是兩邊的一半，周長＝4＋3＋5＝12', { calc: 2, order: 2 }], ['AB＝8、AC＝6、BC＝10，中點連線段性質 DE＝5，周長＝12', { calc: 2, order: 1 }]),
          ),
        ),
      },
      reflect('c-reflect', '我能用兩邊中點連線段性質求長度與周長', '自編自評：對應課本 1-2 p.29–30 重點'),
    ],
  );
})();

/* ═════════════════════ 第 4 堂：平行線截比例線段性質的應用 ═════════════════════ */
const lessonD = (() => {
  // 三平行線截兩直線（水平的 L1、L2、L3）：AB、BC 在 M1 上、DE、EF 在 M2 上；長度照比例（兩條截線的斜度由長度決定）
  const transFig = (id, ab, bc, de, ef, box = [0.6, 1.2, 9.4, 10]) => {
    const g1 = 0.85 * Math.min(ab, de);
    const g2 = (g1 * bc) / ab;
    const s1 = Math.sqrt(ab * ab - g1 * g1) / g1, s2 = Math.sqrt(de * de - g1 * g1) / g1;
    const y1 = g1 + g2, y2 = g2;
    const ext = 0.12 * (y1 + 2);
    const dx0 = Math.max(0.45 * (ab + bc + de + ef) * 0.35, 0.6 * y1);
    const raw = {
      A: [0, y1], B: [-s1 * g1, y2], C: [-s1 * y1, 0], D: [dx0, y1], E: [dx0 + s2 * g1, y2], F: [dx0 + s2 * y1, 0],
      L1a: [-s1 * y1 - 1.2, y1], L1b: [dx0 + s2 * y1 + 1.2, y1], L3a: [-s1 * y1 - 1.2, 0], L3b: [dx0 + s2 * y1 + 1.2, 0], L2a: [-s1 * y1 - 1.2, y2], L2b: [dx0 + s2 * y1 + 1.2, y2],
      M1t: [s1 * ext, y1 + ext], M2t: [dx0 - s2 * ext, y1 + ext],
    };
    return reg(id, place(raw, box).P, [['len', 'A', 'B', ab], ['len', 'B', 'C', bc], ['len', 'D', 'E', de], ['len', 'E', 'F', ef], ['par', 'A', 'D', 'B', 'E'], ['par', 'B', 'E', 'C', 'F'], ['on', 'B', 'A', 'C'], ['on', 'E', 'D', 'F']]);
  };
  const transBase = (Q) => [
    line(Q.L1a, Q.L1b, { width: 1.8 }),
    line(Q.L2a, Q.L2b, { width: 1.8 }),
    line(Q.L3a, Q.L3b, { width: 1.8 }),
    line(Q.M1t, Q.C, { width: 1.8 }),
    line(Q.M2t, Q.F, { width: 1.8 }),
    G.lab(Q.L1b[0] + 0.45, Q.L1b[1], '$L_1$', { size: 14 }),
    G.lab(Q.L2b[0] + 0.45, Q.L2b[1], '$L_2$', { size: 14 }),
    G.lab(Q.L3b[0] + 0.45, Q.L3b[1], '$L_3$', { size: 14 }),
    G.lab(Q.C[0] - 0.2, Q.C[1] - 0.75, '$M_1$', { size: 14 }),
    G.lab(Q.F[0] + 0.2, Q.F[1] - 0.75, '$M_2$', { size: 14 }),
    ...names({ A: [Q.A, -0.45, 0.35], B: [Q.B, -0.45, 0.35], C: [Q.C, -0.45, 0.35], D: [Q.D, 0.45, 0.35], E: [Q.E, 0.45, 0.35], F: [Q.F, 0.45, 0.35] }),
  ];
  // 說明圖：一般位置；過 A 作 M3 // M2 交 L2、L3 於 G、H
  const tg = (() => {
    const Q = transFig('d-transversal', 3, 4.5, 4, 6);
    const G2 = [Q.A[0] + (Q.E[0] - Q.D[0]), Q.E[1]], H = [Q.A[0] + (Q.F[0] - Q.D[0]), Q.F[1]];
    return { ...Q, G: G2, H };
  })();
  // 隨堂示範：AB＝x＋2、BC＝2x＋1、DE＝4、EF＝6 → x＝4（AB＝6、BC＝9）
  const tp = transFig('d-transversal-practice', 6, 9, 4, 6);
  // 梯形：AD // EF // BC，B(0,0)、C(BC,0)
  const trapFig = (id, ad, bc, m, n, h, lean = 0.45, extra = {}) => {
    const Ax = lean * (bc - ad);
    const raw = { A: [Ax, h], B: [0, 0], C: [bc, 0], D: [Ax + ad, h] };
    raw.E = lerpP(raw.A, raw.B, m / (m + n));
    raw.F = lerpP(raw.D, raw.C, m / (m + n));
    Object.assign(raw, extra(raw) ?? {});
    const ef = ad + ((bc - ad) * m) / (m + n);
    return { raw, conds: [['len', 'A', 'D', ad], ['len', 'B', 'C', bc], ['len', 'E', 'F', ef], ['par', 'A', 'D', 'B', 'C'], ['par', 'E', 'F', 'B', 'C'], ['ratio', 'A', 'E', 'E', 'B', m / n]] };
  };
  const mkTrap = (id, ad, bc, m, n, h, extra = () => ({}), box) => {
    const { raw, conds } = trapFig(id, ad, bc, m, n, h, 0.45, extra);
    return reg(id, place(raw, box).P, conds);
  };
  // 例 5：AD＝6、BC＝12、AE：EB＝1：2 → EF＝8；連 AC 交 EF 於 G
  const e5 = mkTrap('d-ex5', 6, 12, 1, 2, 6, (r) => ({ G: meetP(r.A, r.C, r.E, r.F) }));
  // 半完成：AD＝24、BC＝27、AE：EB＝1：2 → GF＝16、EF＝25
  const sm = mkTrap('d-semi', 24, 27, 1, 2, 14, (r) => ({ G: meetP(r.A, r.C, r.E, r.F) }));
  // 例 5 隨堂示範：AD＝5、BC＝13、AE：EB＝1：3、AB // DN → EF＝7
  const dp = mkTrap('d-ex5-practice', 5, 13, 1, 3, 8, (r) => {
    const N = [r.D[0] - r.A[0], 0];
    return { N, M: lerpP(r.D, N, 1 / 4) };
  });
  // 例 6 作圖：AC：CB＝1：2；L 上 AD：DE＝1：2
  const ex6 = (() => {
    const r = (d) => (d * Math.PI) / 180;
    const u = 2.3;
    const onL = (k) => [k * u * Math.cos(r(34)), k * u * Math.sin(r(34))];
    const raw = { A: [0, 0], B: [9, 0], D: onL(1), E: onL(3), L: onL(3.7), C: [3, 0], U1: onL(1), U2: onL(2) };
    return reg('d-ex6', place(raw, [0.6, 1.5, 9.4, 9.5]).P, [['par', 'D', 'C', 'E', 'B'], ['len', 'A', 'C', 3], ['len', 'C', 'B', 6], ['ratio', 'A', 'D', 'D', 'E', 0.5]]);
  })();
  // 挑錯題（課本 p.38）：AB＝2、BC＝3、AD＝3、BE＝4 → CF＝5.5
  const fe = (() => {
    const g1 = 1.6, g2 = 2.4;
    const s = Math.sqrt(4 - g1 * g1) / g1;
    const A = [0, g1 + g2], B = [s * g1, g2], C2 = [s * (g1 + g2), 0];
    const raw = { A, B, C: C2, D: [A[0] + 3, A[1]], E: [B[0] + 4, B[1]], F: [C2[0] + 5.5, 0] };
    return reg('d-error', place(raw).P, [['len', 'A', 'B', 2], ['len', 'B', 'C', 3], ['len', 'A', 'D', 3], ['len', 'B', 'E', 4], ['len', 'C', 'F', 5.5], ['on', 'E', 'D', 'F'], ['par', 'A', 'D', 'C', 'F']]);
  })();
  return lesson(
    'g9-1-2d',
    4,
    '平行線截比例線段的應用',
    '三條平行線截兩條直線時，截出的線段有什麼關係？拖曳平行線與截線觀察，再用到梯形中的平行線（例 5）與尺規作圖把線段按比例分割（例 6），最後整理全節、挑錯。',
    ['能說明三平行線截兩直線所得線段的關係並求長度', '能在梯形中作輔助線，求和底平行的線段長', '能用尺規作圖把線段按比例分割，並說明理由'],
    [
      {
        id: 'd-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起前三堂',
        title: '性質②與比例式',
        body: '今天會在梯形裡用到性質②，也會解含 x 的比例式。先各做一題。',
        source: '對應課本 1-2 p.25（IRS 數字為自編）',
        figures: [fig('summary-2', '課本 p.34 重點整理：平行線截比例線段性質')],
        activity: num(
          'd-retrieve-q',
          '先想起兩件事',
          [
            ['DE // BC，AD：DB＝4：1、BC＝35，DE＝？', '28', '35*Rational(4,5)'],
            ['解比例式 (x＋6)：2x＝3：5，x＝？', '30', 'solve(Eq(5*(x+6),3*2*x),x)[0]'],
          ],
          '(1) DE：BC＝AD：AB＝4：5，DE＝28。(2) 5(x＋6)＝6x，5x＋30＝6x，x＝30。',
        ),
      },
      {
        id: 'd-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '三條平行線截兩條直線',
        body: 'L1 // L2 // L3 分別交 M1 於 A、B、C，交 M2 於 D、E、F。AB＝2、BC＝11、DE＝4，先猜 EF。',
        source: '對應課本 1-2 p.31（預測數字為自編）',
        activity: poll('d-predict-q', 'EF＝？', ['22', '13', '8/11', '15'], 'AB：BC＝DE：EF，2：11＝4：EF，EF＝22。下一頁拖拖看，再說明為什麼。'),
        notes: '預測頁不設正解（只看分布）。選 13 的學生是用「加 9」的差而不是比；選 8/11 的學生把比例倒過來；選 15 的學生把 DE 和 BC 相加。',
      },
      {
        id: 'd-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '移動中間那條平行線',
        body: '上下拖綠點移動 L2，左右拖橘點 D 改變截線 M2 的斜度。比較 AB÷BC 和 DE÷EF。',
        source: '對應課本 1-2 p.31（可拖曳的圖為自編）',
        interactive: X.transExplore(),
        activity: manip('d-explore-q', '拖綠點，讓 AB：BC＝2：3，再看 DE：EF，然後按「送出我的操作」。', 'abs((9.5-Ly)*3-(Ly-2)*2)<0.01', ['Ly', 'Dx'], 'L2 在 y＝6.5 時 AB：BC＝2：3，DE：EF 也是 2：3；拖橘點改變 M2，比值還是一樣。'),
        notes: '具體操作：截線的斜度不同，截出的線段長不同，但比一樣。',
      },
      {
        id: 'd-transversal',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼',
        title: '作平行線，變成三角形',
        body: '課本過 A 作一條和 M2 平行的直線，把問題變成三角形裡的性質①。先作答，公布後按「下一步」看推理。',
        source: '對應課本 1-2 p.31 說明（IRS 為自編）',
        interactive: proof({
          figure: [...transBase(tg)],
          rows: [
            { t: S`過 $A$ 作 $M_3$ // $M_2$，交 $L_2$、$L_3$ 於 $G$、$H$`, s: 0, hl: [line(tg.A, tg.H, { color: RED, width: 2, dash: true }), ...names({ G: [tg.G, 0.35, 0.35], H: [tg.H, 0.35, -0.4] }, { color: RED })] },
            { t: S`$AGED$、$GHFE$ 是平行四邊形`, s: 1, hl: [P.shade([tg.A, tg.G, tg.E, tg.D], 'rgba(18,163,154,.25)'), P.shade([tg.G, tg.H, tg.F, tg.E], 'rgba(255,138,61,.22)')] },
            { t: S`${OL('AG')}＝${OL('DE')}、${OL('GH')}＝${OL('EF')}`, s: 2 },
            { t: S`$\triangle ACH$ 中 ${OL('BG')} // ${OL('CH')} ⇒ ${OL('AB')}：${OL('BC')}＝${OL('AG')}：${OL('GH')}`, s: 3, hl: [hi(tg.A, tg.B, BLUE), hi(tg.B, tg.C, ORANGE)] },
            { t: S`所以 ${OL('AB')}：${OL('BC')}＝${OL('DE')}：${OL('EF')}`, s: 4 },
          ],
          captions: ['作輔助線', '兩組對邊分別平行', '平行四邊形對邊相等', '性質①', '三平行線截兩直線'],
          top: 9.6,
          gap: 1.6,
          size: 13,
        }),
        activity: single('d-transversal-q', '第三步為什麼 AG＝DE？', [S`$AGED$ 兩組對邊分別平行，是平行四邊形`, S`$AG$、$DE$ 都在 $L_1$、$L_2$ 之間`, S`$M_1$ // $M_2$`, S`$\triangle ABG$ 和 $\triangle DEF$ 全等`], 0, 'AD // GE（L1 // L2）、AG // DE（M3 // M2），AGED 是平行四邊形，對邊 AG＝DE。只說「都在兩條平行線之間」不夠：AB 也在兩條平行線之間，但 AB ≠ DE。', [
          'par(G,"A","D","G","E") and par(G,"A","G","D","E")',
          'False',
          'par(G,"A","C","D","F")',
          'False',
        ]),
        notes: '課本 p.31 說明。選項 2 的真假：同樣在兩平行線之間的 AB 和 DE 不相等，所以這個理由不成立。',
      },
      {
        id: 'd-transversal-practice',
        phase: '隨堂練習',
        eyebrow: '05 / 隨堂練習',
        title: '截線性質：列方程式',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AB＝x＋2、BC＝2x＋1、DE＝4、EF＝6）。',
        source: srcDemo(31),
        figures: [fig('transversal-practice', '課本 p.31 隨堂練習')],
        interactive: proof({
          figure: [...transBase(tp), sideLab(tp.A, tp.B, 'x+2', tp.E, '#b4541a', 0.7), sideLab(tp.B, tp.C, '2x+1', tp.E, '#b4541a', 0.8), sideLab(tp.D, tp.E, '4', tp.B), sideLab(tp.E, tp.F, '6', tp.B)],
          rows: [
            { t: RAT('AB', 'BC', 'DE', 'EF'), s: 0 },
            { t: S`$(x＋2)：(2x＋1)$＝4：6＝2：3`, s: 1 },
            { t: S`$3x＋6＝4x＋2$`, s: 2 },
            { t: S`$x＝4$`, s: 3 },
          ],
          captions: ['三平行線截兩直線', '代入示範的式子', '內項乘積＝外項乘積', '示範的結果'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num('d-transversal-practice-q', '隨堂（AB＝x＋1、BC＝3x－1、DE＝5、EF＝10）', [['x＝？', '3', 'solve(Eq(10*(x+1),5*(3*x-1)),x)[0]']], '(x＋1)：(3x－1)＝5：10＝1：2，3x－1＝2(x＋1)，x＝3。'),
        notes: `課本 p.31 隨堂，教用答案 x＝3。${SOLO}`,
      },
      {
        id: 'd-ex5',
        phase: '工作範例',
        eyebrow: '06 / 例 5 梯形',
        title: '連對角線，分成兩個三角形',
        body: '先自己算：AD // EF // BC，AE：EB＝1：2，AD＝6、BC＝12，EF 是多少？',
        source: src(32),
        figures: [fig('ex5', '課本 p.32 例 5')],
        interactive: proof({
          figure: [poly([e5.A, e5.B, e5.C, e5.D], fORANGE), line(e5.E, e5.F, { width: 2 }), ...autoNames(e5, ['A', 'B', 'C', 'D', 'E', 'F']), sideLab(e5.A, e5.D, '6', e5.B), sideLab(e5.B, e5.C, '12', e5.A)],
          rows: [
            { t: S`${OL('AE')}：${OL('EB')}＝${OL('DF')}：${OL('FC')}＝1：2`, s: 0 },
            { t: S`連 ${OL('AC')} 交 ${OL('EF')} 於 $G$`, s: 1, hl: [line(e5.A, e5.C, { color: RED, width: 2 }), ...names({ G: [e5.G, 0.1, -0.5] }, { color: RED })] },
            { t: S`$\triangle ABC$：${OL('EG')}：12＝1：3，${OL('EG')}＝4`, s: 2, hl: [hi(e5.E, e5.G, BLUE), hi(e5.B, e5.C, BLUE, { width: 2.5 })] },
            { t: S`$\triangle CAD$：${OL('GF')}：6＝2：3，${OL('GF')}＝4`, s: 3, hl: [hi(e5.G, e5.F, ORANGE), hi(e5.A, e5.D, ORANGE, { width: 2.5 })] },
            { t: S`${OL('EF')}＝4＋4＝8`, s: 4 },
          ],
          captions: ['三平行線截兩直線', '作輔助線：把梯形切成兩個三角形', '性質②（頂點 A）', '性質②（頂點 C，CF：CD＝2：3）', '答案'],
          top: 9.6,
          gap: 1.6,
          size: 14,
        }),
        activity: num('d-ex5-q', '例 5：EF 的長', [['EF＝？', '8', '12*Rational(1,3)+6*Rational(2,3)']], 'EG＝12×1/3＝4，GF＝6×2/3＝4，EF＝8。'),
        notes: `課本 p.32 例 5，教用答案 8。${WORKED}`,
      },
      {
        id: 'd-semi',
        phase: '半完成範例',
        eyebrow: '07 / 換你完成最後一步',
        title: '同樣的方法，換一組數',
        body: 'AD // EF // BC，AE：EB＝1：2，AD＝24、BC＝27。前面的步驟寫好了，完成最後兩格：GF、EF＝？',
        source: srcSelf(32, '自編半完成範例，接例 5'),
        interactive: proof({
          figure: [poly([sm.A, sm.B, sm.C, sm.D], fYELLOW), line(sm.E, sm.F, { width: 2 }), line(sm.A, sm.C, { color: RED, width: 1.6 }), ...autoNames(sm, ['A', 'B', 'C', 'D', 'E', 'F']), ...names({ G: [sm.G, 0.1, -0.5] }, { color: RED }), sideLab(sm.A, sm.D, '24', sm.B), sideLab(sm.B, sm.C, '27', sm.A)],
          rows: [
            { t: S`連 ${OL('AC')} 交 ${OL('EF')} 於 $G$`, s: 0 },
            { t: S`$\triangle ABC$：${OL('EG')}＝27×$\frac{1}{3}$＝9`, s: 0 },
            { t: S`$\triangle CAD$：${OL('GF')}＝24×$\frac{2}{3}$＝？`, s: 0, color: RED },
            { t: S`${OL('EF')}＝${OL('EG')}＋${OL('GF')}＝？`, s: 0, color: RED },
            { t: S`${OL('GF')}＝16，${OL('EF')}＝25`, s: 1 },
          ],
          captions: ['已寫好的步驟：輔助線與 EG。換你算 GF 和 EF', '答案'],
          top: 9.4,
          gap: 1.7,
          size: 14,
        }),
        activity: num('d-semi-q', '完成最後兩格', [['GF＝？', '16', '24*Rational(2,3)'], ['EF＝？', '25', '27*Rational(1,3)+24*Rational(2,3)']], '(1) GF＝24×2/3＝16。(2) EF＝9＋16＝25。'),
        notes: '半完成範例：留下 △CAD 那一半（CF：CD＝2：3 是最容易對錯的地方）。',
      },
      {
        id: 'd-ex5-practice',
        phase: '隨堂練習',
        eyebrow: '08 / 隨堂練習',
        title: '例 5 隨堂：作腰的平行線',
        body: '先在課本上寫完再作答。左圖是另一組數字的示範（AE：EB＝1：3、AD＝5、BC＝13）。',
        source: srcDemo(32),
        figures: [fig('ex5-practice', '課本 p.32 例 5 隨堂練習')],
        interactive: proof({
          figure: [poly([dp.A, dp.B, dp.C, dp.D], fTEAL), line(dp.E, dp.F, { width: 2 }), line(dp.D, dp.N, { width: 1.8 }), ...autoNames(dp, ['A', 'B', 'C', 'D', 'E', 'F', 'N']), ...names({ M: [dp.M, 0.35, 0.4] }), sideLab(dp.A, dp.D, '5', dp.B), sideLab(dp.B, dp.C, '13', dp.A)],
          rows: [
            { t: S`$AEMD$、$EBNM$ 是平行四邊形`, s: 0 },
            { t: S`${OL('EM')}＝${OL('BN')}＝5，${OL('NC')}＝8`, s: 1, hl: [hi(dp.E, dp.M, BLUE), hi(dp.N, dp.C, ORANGE)] },
            { t: S`$\triangle DNC$：${OL('MF')}：8＝1：4，${OL('MF')}＝2`, s: 2, hl: [hi(dp.M, dp.F, ORANGE)] },
            { t: S`${OL('EF')}＝5＋2＝7`, s: 3 },
          ],
          captions: ['AB // DN、AD // EF // BC', '平行四邊形對邊相等', '性質②（DF：DC＝AE：AB＝1：4）', '示範的結果'],
          top: 9.4,
          gap: 1.7,
          size: 14,
        }),
        activity: num('d-ex5-practice-q', '例 5 隨堂（AE：EB＝3：5、AD＝6、BC＝10）', [['EF＝？', '15/2', '6+(10-6)*Rational(3,8)']], 'EM＝BN＝6，NC＝4；MF：NC＝DF：DC＝3：8，MF＝1.5；EF＝6＋1.5＝7.5。'),
        notes: `課本 p.32 隨堂，教用答案 7.5。${SOLO}`,
      },
      {
        id: 'd-ex6',
        phase: '工作範例',
        eyebrow: '09 / 例 6 尺規作圖',
        title: '把線段按比例分割',
        body: '課本用尺規在 AB 上找 C，使 AC：CB＝1：2。先看本頁的課本作法截圖，再回答下面的問題；公布後按「下一步」逐步對照。',
        source: '對應課本 1-2 p.33 例 6（IRS 為自編：用作圖結果算長度）',
        figures: [fig('ex6', '課本 p.33 例 6'), fig('ex6-steps', '課本 p.33 例 6 作法')],
        interactive: proof({
          figure: [line(ex6.A, ex6.B, { width: 2.2 }), ...names({ A: [ex6.A, -0.4, -0.3], B: [ex6.B, 0.4, -0.3] })],
          rows: [
            { t: S`① 過 $A$ 另作直線 $L$`, s: 0, hl: [line(ex6.A, ex6.L, { width: 1.8 }), ...names({ L: [ex6.L, 0.35, 0.2] })] },
            { t: S`② 在 $L$ 上取 ${OL('AD')}：${OL('DE')}＝1：2`, s: 1, hl: [dot(ex6.D), dot(ex6.E), ...tick(ex6.A, ex6.U1), ...tick(ex6.U1, ex6.U2), ...tick(ex6.U2, ex6.E), ...names({ D: [ex6.D, -0.3, 0.45], E: [ex6.E, -0.3, 0.45] })] },
            { t: S`③ 連 ${OL('BE')}`, s: 2, hl: [line(ex6.B, ex6.E, { color: BLUE, width: 2 })] },
            { t: S`④ 過 $D$ 作 ${OL('BE')} 的平行線交 ${OL('AB')} 於 $C$`, s: 3, hl: [line(ex6.D, ex6.C, { color: RED, width: 2, dash: true }), dot(ex6.C, { color: RED }), ...names({ C: [ex6.C, 0, -0.5] }, { color: RED })] },
            { t: S`${OL('AC')}：${OL('CB')}＝${OL('AD')}：${OL('DE')}＝1：2`, s: 4 },
          ],
          captions: ['作法 1', '作法 2：用圓規量三段等長，D 在第一段', '作法 3', '作法 4：平行線的作圖（作同位角相等）', '作圖概念：△ABE 中 CD // BE，性質①'],
          top: 9.6,
          gap: 1.6,
          size: 14,
        }),
        activity: num('d-ex6-q', '照這個作法，若 AB＝42', [['AC＝？', '14', '42*Rational(1,3)']], 'AC：CB＝AD：DE＝1：2，AC 是 AB 的 1/3：42×1/3＝14。'),
        notes: `課本 p.33 例 6（尺規作圖，課本沒有數值答案）；IRS 改成用作圖原理算一題（source 註明）。可以播放課本 QR code 的尺規影片。${WORKED}`,
      },
      {
        id: 'd-ex6-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '例 6 隨堂：尺規作圖',
        body: '在紙上用尺規作圖，拍照上傳。作圖題沒有數值答案，所以用畫布作答（規準在下方）。',
        source: '對應課本 1-2 p.33 隨堂（題目同課本；作圖題無法數值化，改用畫布＋拍照）',
        figures: [fig('ex6-practice', '課本 p.33 例 6 隨堂練習')],
        activity: canvas(
          'd-ex6-practice-q',
          '已知 AB，利用尺規作圖在 AB 上找到一點 D，使得 AD：DB＝2：3。保留作圖痕跡，寫出作法，並說明為什麼所得的點符合 2：3。',
          rubric(
            [
              crit('steps', '作圖步驟', [[0, '沒有作圖'], [1, '有作圖但缺少步驟、比例取錯，或沒有用尺規'], [2, '用尺規完成四個步驟，等長的段數正確']]),
              crit('trace', '作圖痕跡與說明', [[0, '沒有痕跡，也沒有能推出題目要的比的理由'], [1, '只完成其中一項，有痕跡但沒有說明理由或理由推不出題目要的比，或理由正確但沒有保留圓規痕跡'], [2, '保留圓規痕跡，並用性質說明找到的點符合題目要的比']]),
            ],
            '① 過 A 另作直線 L；② 在 L 上依序取 E、F，使 AE：EF＝2：3（用圓規量 5 段等長，E 在第 2 段）；③ 連 BF；④ 過 E 作 BF 的平行線交 AB 於 D，D 即為所求。理由：△ABF 中 DE // BF，AD：DB＝AE：EF＝2：3。',
            '點名可以不同（課本解答用 E、F）。可接受的取法：AE：EF＝2：3，或 AE：AF＝2：5。取 AE：EF＝2：5 作出的是 AD：DB＝2：5，不符合。平行線用「作同位角相等」或其他正確方法都給分。' +
              ex(['只畫一條線段 AB，沒有其他作圖', { steps: 0, trace: 0 }], ['在 L 上取 AE：EF＝2：3，連 BF，過 E 作平行線，有圓規痕跡但沒寫理由', { steps: 2, trace: 1 }], ['在 L 上用圓規取 AE：EF＝2：5，保留圓規痕跡，其餘步驟完整，寫「AD：DB＝AE：EF」', { steps: 1, trace: 1 }], ['在 L 上用直尺量出 AE：EF＝2：5，沒有圓規痕跡，寫「AD：DB＝AE：EF」', { steps: 1, trace: 0 }], ['在 L 上取 AE：AF＝2：5，保留圓規痕跡，連 BF、過 E 作平行線，寫出 AD：AB＝AE：AF＝2：5 所以 AD：DB＝2：3', { steps: 2, trace: 2 }], ['四步完整，寫出 △ABF 中 DE // BF 所以 AD：DB＝AE：EF＝2：3，但等長段是用直尺量的、沒有圓規痕跡', { steps: 1, trace: 1 }], ['四步完整、保留圓規痕跡，寫出 △ABF 中 DE // BF 所以 AD：DB＝AE：EF＝2：3', { steps: 2, trace: 2 }]),
          ),
          'blank',
        ),
        notes: '課本 p.33 隨堂（作圖），教用解答見課本紅字作法。作圖題無法數值化，改用畫布拍照（審核檔已說明）。',
      },
      {
        id: 'd-check',
        phase: '交錯練習',
        eyebrow: '11 / 自我檢核',
        title: '1-2 自我檢核：哪些說法正確？',
        body: '課本 p.35 自我檢核的四個說法。選出所有正確的。',
        source: '對應課本 1-2 p.35 自我檢核（題目同課本，改成複選）',
        figures: [fig('selfcheck', '課本 p.35 自我檢核')],
        activity: multiple(
          'd-check-q',
          '下列哪些說法正確？（可複選）',
          ['D、E 在 AB、AC 上，DE：BC＝AD：AB 時，DE // BC', 'D、E 是 AB、AC 的中點，則 BC＝½DE', 'AD // BC，則 △ABD 面積：△ABC 面積＝AD：BC', 'L1 // L2 // L3，AB＝1、BC＝2、DE＝2，則 EF＝3'],
          [2],
          '「AD // BC 時 △ABD：△ABC＝AD：BC」正確：△ABD 以 AD 為底、△ABC 以 BC 為底，兩個高都是平行線 AD、BC 間的距離。「DE：BC＝AD：AB 時 DE // BC」錯：DE 與 BC 不一定平行。「BC＝½DE」錯：DE＝½BC。「EF＝3」錯：1：2＝2：EF，EF＝4。',
          ['selfcheck(2)', 'selfcheck(3)', 'selfcheck(1)', 'selfcheck(4)'],
        ),
        notes: '課本 p.35 自我檢核教用答案：1 是 2 否 3 否 4 否（這裡選項順序是課本的 2、3、1、4）。',
      },
      {
        id: 'd-error',
        phase: '錯誤分析',
        eyebrow: '12 / 挑錯題',
        title: '小妍的 CF 對嗎？',
        body: '課本 p.38 挑錯題：L1 // L2 // L3，AB＝2、BC＝AD＝3、BE＝4，求 CF。小妍的寫法如右。找出第一個做錯的那一行，寫出正確的解法。',
        source: '對應課本 1-2 p.38 挑錯題（題目同課本）',
        figures: [fig('find-error', '課本 p.38 挑錯題')],
        interactive: proof({
          figure: [
            line(fe.A, fe.D, { width: 1.8 }),
            line(fe.B, fe.E, { width: 1.8 }),
            line(fe.C, fe.F, { width: 1.8 }),
            line(fe.A, fe.C, { width: 1.8 }),
            line(fe.D, fe.F, { width: 1.8 }),
            ...names({ A: [fe.A, -0.4, 0.3], B: [fe.B, -0.4, 0.3], C: [fe.C, -0.4, -0.3], D: [fe.D, 0.4, 0.3], E: [fe.E, 0.4, 0.3], F: [fe.F, 0.4, -0.3] }),
            sideLab(fe.A, fe.B, '2', fe.E),
            sideLab(fe.B, fe.C, '3', fe.E),
            sideLab(fe.A, fe.D, '3', fe.B),
            sideLab(fe.B, fe.E, '4', fe.C),
          ],
          rows: [
            { t: '小妍：', s: 0 },
            { t: S`① $L_1$ // $L_2$ // $L_3$`, s: 0 },
            { t: S`② ${OL('AB')}：${OL('AC')}＝${OL('BE')}：${OL('CF')}`, s: 0 },
            { t: S`③ ${OL('AB')}：${OL('AC')}＝2：5`, s: 0 },
            { t: S`④ ${OL('BE')}：${OL('CF')}＝2：5＝4：10`, s: 0 },
            { t: S`⑤ ${OL('CF')}＝10`, s: 0 },
            { t: '哪一行開始錯？ ？', s: 0, color: RED },
          ],
          captions: ['小妍的寫法：找出開始錯的那一行'],
          top: 10,
          gap: 1.35,
          size: 14,
        }),
        activity: canvas(
          'd-error-q',
          '小妍從哪一行開始錯？寫出正確的解法與 CF 的長。',
          rubric(
            ERRCRIT,
            '第②行錯：BE、CF 是平行線上的線段，不是截線上的線段，不能用 AB：AC＝BE：CF。正確作法：過 A 作 M3 // M2 交 L2、L3 於 G、H，AGED、GHFE 是平行四邊形，AD＝GE＝HF＝3，BG＝4－3＝1；△ACH 中 BG // CH，AB：AC＝BG：CH，2：5＝1：CH，CH＝2.5；CF＝2.5＋3＝5.5。',
            '課本 p.38 教用答案 CF＝5.5。也可以作 D 到 M1 的平行線等其他正確輔助線。' +
              ex(['只寫「小妍錯了」', { find: 0, fix: 0 }], ['只寫 CF＝5.5', { find: 0, fix: 1 }], ['第②步錯，作 M3 後 BG＝1，2：5＝1：CH，CH＝2.5，CF＝2.5＋3＝5.5', { find: 1, fix: 2 }], ['第②步錯，BE、CF 在平行線上不在截線上，不能這樣列比例；作 M3 後 BG＝1，2：5＝1：CH，CH＝2.5，CF＝2.5＋3＝5.5', { find: 2, fix: 2 }], ['第②步錯，BE、CF 不在截線上；BG＝1，2：5＝1：CH，CH＝2.5，CF＝2.5', { find: 2, fix: 1 }]),
          ),
        ),
        notes: `課本 p.38 挑錯題。常見迷思：把平行線上的線段當成截線上的線段來列比例。${ERR}`,
      },
      {
        id: 'd-exit',
        phase: '出場券',
        eyebrow: '13 / 出場券',
        title: '用自己的話說',
        body: '回想今天的截線性質、例 5 與作圖，用自己的話回答。',
        source: '對應課本 1-2 p.31–33（自編出場券）',
        activity: short(
          'd-exit-q',
          '自訂一個梯形 ABCD（AD // BC）的上底、下底，E 在 AB 上，自訂 AE：EB（不要用課本或今天的數字）；過 E 作底邊的平行線交 CD 於 F，求 EF。寫出你作的輔助線、它分出的圖形（例如兩個三角形，或一個平行四邊形和一個三角形），以及每一段用到的性質。',
          rubric(
            [
              crit('calc', '自訂數字求線段', [[0, '沒有自訂數字，或只抄課本的例子'], [1, '有自訂數字，但缺少分段計算或其中一段算錯'], [2, '自訂數字，寫出兩段的算式並算對合計']]),
              crit('aux', '輔助線與性質', [[0, '沒有輔助線，或只寫出輔助線的名稱'], [1, '寫出輔助線與它分出的圖形，但沒有寫各段用到的性質'], [2, '寫出輔助線，並說明各段在哪一個圖形裡用了哪一個性質']]),
            ],
            '例：AD＝4、BC＝10、AE：EB＝1：1：連 AC 交 EF 於 G，△ABC 中 EG＝10×1/2＝5，△CAD 中 GF＝4×1/2＝2，EF＝7。另一種作法：作 DN // AB 交 EF 於 M、交 BC 於 N，ABND 是平行四邊形，EM＝AD＝4、NC＝10－4＝6；△DNC 中 MF：NC＝DF：DC＝1：2，MF＝3，EF＝4＋3＝7。',
            '兩段的比例要用到不同的頂點：EG 用 AE：AB，GF 用 CF：CD。作 DN // AB 的作法（平行四邊形＋三角形）同樣給滿分。' +
              ex(['只寫「連 AC」', { calc: 0, aux: 0 }], ['AD＝4、BC＝10、1：1，EF＝7', { calc: 1, aux: 0 }], ['AD＝4、BC＝10、1：1，連 AC 分成 △ABC、△CAD，EG＝10×½＝5、GF＝4×½＝2，EF＝5＋2＝7，兩個三角形各用性質②', { calc: 2, aux: 2 }], ['AD＝4、BC＝10、1：1，作 DN // AB，ABND 是平行四邊形所以 EM＝AD＝4，△DNC 中用性質② MF＝6×½＝3，EF＝4＋3＝7', { calc: 2, aux: 2 }], ['AD＝4、BC＝10、1：2，連 AC 分成 △ABC、△CAD，EG＝10×⅓、GF＝4×⅓，EF＝14/3', { calc: 1, aux: 1 }]),
          ),
        ),
      },
      {
        ...reflect('d-reflect', '我能用平行線截比例線段性質解梯形、截線與作圖的問題', '自編自評：對應課本 1-2 p.31–38 重點'),
      },
    ],
  );
})();

const LESSONS = [lessonA, lessonB, lessonC, lessonD];

// 只用課本原題：隨堂的數值題只放課本原題（換數字的示範在左圖），這裡確認題數。
textbookOnly(LESSONS, {
  'a-ex1-practice-q': 2,
  'a-ex2-practice-q': 2,
  'b-ex3-practice-q': 2,
  'c-mid-practice-q': 2,
});

// 手機上圖會縮小、字級不變：逐步算式的分數用 \tfrac（較矮）。
for (const l of LESSONS)
  for (const s of l.slides) for (const sh of s.interactive?.shapes ?? []) if (sh.type === 'text' && sh.step !== undefined) sh.text = sh.text.replaceAll(S`\frac`, S`\tfrac`).replaceAll(S`\dfrac`, S`\tfrac`).replaceAll(S`\ttfrac`, S`\tfrac`);

for (const l of LESSONS) {
  const ids = l.slides.map((s) => s.activity?.id).filter(Boolean);
  if (new Set(ids).size !== ids.length) throw new Error(`${l.id} 的 IRS 題目 ID 重複`);
  const sids = l.slides.map((s) => s.id);
  if (new Set(sids).size !== sids.length) throw new Error(`${l.id} 的頁面 ID 重複`);
  for (const s of l.slides) {
    const it = s.interactive;
    if (!it) continue;
    const exprs = [...(it.readouts ?? []).map((r) => r.expr), ...it.shapes.flatMap((sh) => [sh.x, sh.y, sh.r, sh.show, ...(sh.points ?? []).flat()]), s.activity?.check].filter((e) => typeof e === 'string');
    for (const e of exprs) if (e.length > 400) throw new Error(`${s.id} 的運算式太長（${e.length}）：${e.slice(0, 80)}…`);
  }
}

for (const l of LESSONS) {
  const file = join(root, 'content/lessons', `${l.id}.json`);
  await writeFile(file, JSON.stringify(l, null, 2) + '\n');
  console.log(`寫入 ${file}（${l.slides.length} 頁）`);
}
await writeFile(join(root, 'scripts/lessons-src/g9-1-2-checks.json'), JSON.stringify({ numeric: checks, choice: singles }, null, 1) + '\n');
await writeFile(join(root, 'scripts/lessons-src/g9-1-2-figs.json'), JSON.stringify(figs, null, 1) + '\n');
console.log(`待核算 數值 ${checks.length} 筆、選擇 ${singles.length} 題、附圖 ${figs.length} 張 → python -X utf8 scripts/lessons-src/g9-1-2-check.py`);
