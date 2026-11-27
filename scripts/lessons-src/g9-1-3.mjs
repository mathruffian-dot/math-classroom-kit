// 九上 1-3 縮放與相似：由 agent 依課本與教用版紅字答案製作的 4 堂課。
// 來源清單：content/sources/g9-1-3-inventory.json（每題頁碼、題目、官方答案、截圖檔）。
// 產生：node scripts/lessons-src/g9-1-3.mjs → content/lessons/g9-1-3a～d.json，再執行 npm run lessons 驗證。
// 分堂（九上沒有備課用書，依課本三個主題自訂）：a 縮放圖形（p.39–46）、b 相似多邊形（p.47–50）、
// c 相似三角形的判別：AAA／AA（p.51–53）、d SAS、SSS 相似性質＋重點整理、自我檢核（p.54–61）。
// 例題、隨堂、錯誤分析：左圖右式逐行（viz-g9-3-1.mjs 的 proof），圖照題目的數字畫；隨堂左圖是另一組數字的示範。
// 具體操作（viz-g9-1-3.mjs）：拖縮放中心、調倍率；調兩個角看三組邊的比；調夾角與兩邊看 SAS。
// 單選題每個選項都寫真假與理由（opt），產生時確認恰有一個為真、而且就是 correct。數值答案的核算在 g9-1-3-check.py。
import { writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as V from './viz.mjs';
import * as P from './viz-g9-3-1.mjs';
import * as X from './viz-g9-1-3.mjs';
import { textbookOnly } from './textbook-only.mjs';

const { G } = V;
const { pt, lerp, meet, poly, shade, line, hi, tick, right, ang, names, dot, proof, VIEW } = P;
const { RED, BLUE, ORANGE, TEAL, VIOLET, INK, fBLUE, fORANGE, fTEAL, fYELLOW, fVIOLET, fPINK } = P;
const { OL, AN, TR } = P;
const S = String.raw;
const SIM = (a, b) => S`$\triangle ${a}\sim\triangle ${b}$`;
const QSIM = (a, b, k = '四邊形') => S`${k} $${a}\sim$ ${k} $${b}$`;
const PAR = (a, b) => S`${OL(a)} // ${OL(b)}`;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const fig = (file, alt) => ({ src: `g9-1-3/${file}.png`, alt });
const src = (p) => `對應課本 1-3 p.${p}（題目同課本）`;
const srcDemo = (p) => `對應課本 1-3 p.${p}（IRS 是課本原題；左圖的示範數字為自編）`;
const srcSelf = (p, what = '數字為自編') => `對應課本 1-3 p.${p}（${what}）`;

/* ───────────── IRS ───────────── */
const checks = [];
const num = (id, prompt, items, explanation, extra = {}) => {
  items.forEach(([p, a, chk], i) => {
    if (!chk) throw new Error(`${id} 第 ${i + 1} 小題沒有驗算式`);
    checks.push({ id: `${id}#${i + 1}`, prompt: p, answer: a, check: chk });
  });
  return { id, type: 'numeric', prompt, items: items.map(([p, a]) => ({ prompt: p, answer: a })), explanation, ...extra };
};
// 單選／複選：options＝[[文字, 真假, 理由]]，確認真的選項就是 correct（單選恰一個）。理由寫進 audit 檔。
const audit = [];
let singleSeq = 0;
// 單選的選項順序依題目 ID 固定打散（學生端照原順序顯示，正解不能都排第一）；複選照課本順序（例如 (A)(B)(C)）。
const choice = (type, id, prompt, options0, explanation) => {
  let options = options0;
  if (type === 'single') {
    const at = singleSeq++ % options0.length; // 正解要落在第 at 個位置
    const c0 = options0.findIndex((o) => o[1]);
    const k = (c0 - at + options0.length) % options0.length;
    options = [...options0.slice(k), ...options0.slice(0, k)];
  }
  const correct = options.map((o, i) => (o[1] ? i : -1)).filter((i) => i >= 0);
  if (!correct.length) throw new Error(`${id} 沒有正確選項`);
  if (type === 'single' && correct.length !== 1) throw new Error(`${id} 單選題要恰有一個正確選項（現在 ${correct.length} 個）`);
  for (const o of options) if (!o[2]) throw new Error(`${id} 選項「${o[0]}」沒寫理由`);
  audit.push({ id, type, prompt, options: options.map(([t, v, why]) => ({ t, v, why })) });
  return { id, type, prompt, options: options.map((o) => o[0]), correct, explanation };
};
const single = (...a) => choice('single', ...a);
const multiple = (...a) => choice('multiple', ...a);
// 預測頁不設正解、只看分布：之後各頁（標題、說明、課本截圖、操作）都會回答它，設正解就等於整堂資料先洩答。
// 每個選項的真假與理由只寫進教師備註（notes 公布前不送學生），課堂上在後面的頁面揭曉。
const POLL_NOTES = {};
const poll = (id, prompt, options, explanation) => {
  if (options.filter((o) => o[1]).length !== 1) throw new Error(`${id} 預測選項的真假要恰一個為真（教師備註用）`);
  POLL_NOTES[id] = `不設正解，只看分布。教師參考：${options.map((o) => `${o[0]}（${o[1] ? '對' : '錯'}：${o[2]}）`).join('；')}。`;
  return { id, type: 'single', prompt, options: options.map((o) => o[0]), explanation };
};
// 教師批改提醒：一律寫成「向度 分數 分（公開等級描述）：作答舉例」，以「；」分隔；描述由規準自動帶入，和學生看到的逐字相同。
const rubric = (criteria, reference, segs) => {
  const graderNotes = segs
    .map(([cid, sc, ex]) => {
      const c = criteria.find((x) => x.id === cid);
      const lv = c?.levels.find((l) => l.score === sc);
      if (!lv) throw new Error(`批改提醒對不到規準：${cid} ${sc}`);
      return `${cid} ${sc} 分（${lv.description}）：${ex}`;
    })
    .join('；');
  for (const c of criteria) if (!segs.some(([cid, sc]) => cid === c.id && sc === c.points)) throw new Error(`${c.id} 沒有滿分的作答舉例`);
  return { criteria, reference, graderNotes: graderNotes + '。' };
};
const FIND = [[0, '沒有指出錯誤，或只說有錯'], [1, '指出第一個出問題的那一行'], [2, '指出第一個出問題的那一行，並說明錯的原因']];
// 規準等級會送到學生端（成功標準）：只寫可觀察的要求，不寫算式、答案或判斷結論。
const crit = (id, label, levels) => {
  for (const [, d] of levels) {
    if (/[0-9xy²√＝=÷＋+−()（）△∠°]/.test(d)) throw new Error(`${id} 的等級描述不可含算式或答案：${d}`);
    if (/不能|不可以|不相似|錯誤的|正確的是|一定|不一定/.test(d)) throw new Error(`${id} 的等級描述不可含判斷結論：${d}`);
  }
  return { id, label, points: Math.max(...levels.map((l) => l[0])), levels: levels.map(([score, description]) => ({ score, description })) };
};
const canvas = (id, prompt, r) => ({ id, type: 'canvas', prompt, canvas: 'grid', allowPhoto: true, aiAllowed: true, rubric: r });
const short = (id, prompt, r) => ({ id, type: 'short', prompt, aiAllowed: true, rubric: r });
const manip = (id, prompt, check, record, explanation) => ({ id, type: 'manipulate', prompt, check, record, explanation });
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
  title: `1-3 縮放與相似（${n}）${sub}`,
  description,
  subject: '數學・九年級 1-3',
  duration: 45,
  objectives,
  slides,
});
const WORKED = '鷹架安排：工作範例先讓學生看圖、自己試算並作答，再按「下一步」一行一行對答案；每一行都問「這一行用到哪一個性質？」。';
const SOLO = '鷹架安排：隨堂先請學生在課本上獨立寫完，再開放 IRS；左圖是另一組數字的示範，寫完再看。';
const ERR = '收件後按「AI 批改」，覆核後發回。挑一兩份典型的寫法投影出來，請全班說出「哪一行、為什麼、怎麼改」。';

/* ═════════════════════ 圖的零件 ═════════════════════ */
const rad = (d) => (d * Math.PI) / 180;
const polar = (a, r, deg) => pt(a[0] + r * Math.cos(rad(deg)), a[1] + r * Math.sin(rad(deg)));
const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const scl = (O, p, r) => pt(O[0] + r * (p[0] - O[0]), O[1] + r * (p[1] - O[1]));
const move = (ps, k, dx, dy, o = ps[0]) => ps.map((p) => pt(o[0] + dx + k * (p[0] - o[0]), o[1] + dy + k * (p[1] - o[1])));
const reg = (n, c, R, rot = 90) => Array.from({ length: n }, (_, i) => polar(c, R, rot + (360 * i) / n));
const lab = (p, n, dx, dy, color = INK) => P.lab(p, n, dx, dy, { color });
const midp = (a, b) => lerp(a, b, 0.5);
/** 邊長標籤：放在邊的中點往外（離 c 遠的一側）偏 d。 */
const side = (a, b, text, c, d = 0.45, color = '#b4541a', size = 15) => {
  const m = midp(a, b);
  let nx = -(b[1] - a[1]), ny = b[0] - a[0];
  const l = Math.hypot(nx, ny);
  nx /= l;
  ny /= l;
  if ((m[0] - c[0]) * nx + (m[1] - c[1]) * ny < 0) (nx = -nx), (ny = -ny);
  return P.lab(m, text, nx * d, ny * d - 0.1, { color, size });
};
const cen = (ps) => pt(ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length);
/** 格線（左半邊示範用）。 */
const grid = (x0, y0, nx, ny, u) => [
  ...Array.from({ length: nx + 1 }, (_, i) => G.seg(pt(x0 + i * u, y0), pt(x0 + i * u, y0 + ny * u), { color: '#d5dbea', width: 1 })),
  ...Array.from({ length: ny + 1 }, (_, j) => G.seg(pt(x0, y0 + j * u), pt(x0 + nx * u, y0 + j * u), { color: '#d5dbea', width: 1 })),
];
/** 由三邊畫三角形：B 在 b0、BC 水平，回傳 {A,B,C}。a＝BC、b＝CA、c＝AB，k 是比例尺。 */
const triSides = (b0, a, b, c, k = 1, flip = false) => {
  const x = (c * c - b * b + a * a) / (2 * a);
  const y = Math.sqrt(c * c - x * x) * (flip ? -1 : 1);
  return { A: pt(b0[0] + k * x, b0[1] + k * y), B: pt(...b0), C: pt(b0[0] + k * a, b0[1]) };
};

/* ═════════════════════ 第 1 堂：縮放圖形 ═════════════════════ */
const lessonA = (() => {
  // 線段的縮放（課本 p.40 圖 3）：O(0,0)、A(2,2)、B(5,0)，縮放 2 倍
  const u = 0.78, g0 = pt(0.7, 1.4);
  const gp = (x, y) => pt(g0[0] + x * u, g0[1] + y * u);
  const sO = gp(0, 0), sA = gp(2, 3), sB = gp(5, 0), sA1 = gp(4, 6), sB1 = gp(10, 0);
  // 隨堂示範：O(0,0)、A(6,4)、B(2,−4)，縮放 ½
  const v = 0.66, h0 = pt(1.2, 5.6);
  const hp = (x, y) => pt(h0[0] + x * v, h0[1] + y * v);
  const dO = hp(0, 0), dA = hp(6, 4), dB = hp(2, -4), dA1 = hp(3, 2), dB1 = hp(1, -2);
  // 角的縮放（p.42）：以 O 為中心縮放 3 倍
  const aO = pt(0.7, 5), aC = pt(2.6, 5), aA = pt(1.9, 6.4), aB = pt(2.1, 4.1);
  const [aA1, aC1, aB1] = [aA, aC, aB].map((p) => scl(aO, p, 3));
  // 例 1：O 在外部，縮放 2 倍
  const eT = triSides(pt(1.6, 3.0), 4, 4.5, 3, 0.75); // AB＝3、BC＝4、CA＝4.5（0.75 倍）
  const eO = pt(0.7, 4.6), eA = eT.A, eB = eT.B, eC = eT.C;
  const [eA1, eB1, eC1] = [eA, eB, eC].map((p) => scl(eO, p, 2));
  // 中心在哪裡（表 2）：四邊形縮放 ½，四個面板
  const Q = { A: pt(3.3, 4.4), B: pt(1.2, 3.5), C: pt(0.2, 0.8), D: pt(3.1, 0.8) };
  const centers = [pt(4.4, 3), pt(1.9, 2.2), Q.D, midp(Q.A, Q.D)];
  const tags = ['中心在外部', '中心在內部', '中心在頂點 D 上', '中心在邊 AD 上'];
  const panel = (i) => {
    const off = (p) => pt(p[0] + 0.25 + i * 4.95, p[1] + 3.2);
    const O = off(centers[i]);
    const ps = ['A', 'B', 'C', 'D'].map((k) => off(Q[k]));
    const im = ps.map((p) => scl(O, p, 0.5));
    return [
      { ...G.lab(off(pt(1.9, 0))[0], 9.9, tags[i], { size: 14, color: '#1d4fa3' }), step: i },
      { ...poly(ps, fORANGE), step: i },
      { ...poly(im, 'rgba(120,190,120,.35)', { color: '#16824f' }), step: i },
      ...ps.map((p) => ({ ...G.seg(O, p, { color: '#e08a8a', width: 1, dash: true }), step: i })),
      { ...dot(O, { color: RED }), step: i },
      { ...lab(O, 'O', 0.3, -0.35, RED), step: i },
      ...['A', 'B', 'C', 'D'].map((k, j) => ({ ...lab(ps[j], k, j === 0 ? 0.2 : j === 3 ? 0.3 : -0.3, j === 0 ? 0.35 : -0.3), step: i })),
    ];
  };
  // 例 2：正五邊形邊長 1 → 2.5 倍
  const pen1 = reg(5, pt(1.6, 8.6), 0.62), pen2 = reg(5, pt(5.9, 4.4), 1.55 * 2.5 / 2.5 * 1);
  // 半完成：正八邊形 1.5 → 4 倍
  const oct1 = reg(8, pt(1.6, 8.6), 0.7, 22.5), oct2 = reg(8, pt(5.8, 4.2), 2.8, 22.5);
  // 隨堂示範：正六邊形 3 → 2 倍
  const hex1 = reg(6, pt(1.7, 8.4), 1.0), hex2 = reg(6, pt(5.8, 4.3), 2.0);
  // 錯誤分析：∠B＝40°、AB＝5，縮放 3 倍
  const rB = pt(1.0, 6.6), rC = pt(2.6, 6.6), rA = polar(rB, 2, 40), rO = pt(0.6, 9.6); // AB＝5（0.4 倍）
  const [rA1, rB1, rC1] = [rA, rB, rC].map((p) => scl(rO, p, 3));
  const rays = (O, ps, color = '#e08a8a') => ps.map((p) => G.seg(O, p, { color, width: 1.1, dash: true }));

  return lesson(
    'g9-1-3a',
    1,
    '縮放圖形',
    '從手電筒的影子出發，學會以一點為中心，把線段、角、多邊形縮放 r 倍；拖曳縮放中心、調整倍率，比較縮放前後的邊與角。例 1、例 2 說明縮放圖形和原圖形的關係。',
    ['能以一點為中心，畫出線段與多邊形的縮放圖形', '能說明縮放前後對應線段、對應角的關係', '能求縮放圖形的邊長與內角'],
    [
      {
        id: 'a-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起國小的放大圖',
        title: '放大圖、同位角、多邊形內角和',
        body: '今天會用到三個舊工具：放大圖的長寬、平行線的同位角、多邊形的內角和。',
        source: '對應課本 1-3 p.39 學習時光機（IRS 數字為自編）',
        figures: [fig('review', '課本 p.39 學習時光機：放大圖和縮圖')],
        activity: num(
          'a-retrieve-q',
          '先想起三個舊工具',
          [
            ['長 3.5 公分、寬 2 公分的長方形，畫成 2 倍的放大圖，長變成？ 公分', '7', '3.5*2'],
            ['六邊形的內角和＝？ 度', '720', '(6-2)*180'],
            ['兩平行線被一直線所截，一個同位角是 65°，和它同位的另一個角＝？ 度', '65', '65'],
          ],
          '(1) 放大 2 倍，長寬都變 2 倍：3.5×2＝7。(2) n 邊形內角和＝(n－2)×180°，六邊形是 4×180°＝720°。(3) 兩直線平行，同位角相等，是 65°。',
        ),
        notes: '第 (2) 題是例 2 求正多邊形內角要用的公式；第 (3) 題是「角的縮放」要用的同位角。',
      },
      {
        id: 'a-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '角放大 3 倍，會怎樣？',
        body: '以 O 為中心，把 A、C、B 三點到 O 的距離都變成 3 倍，得到 ∠A′C′B′。先猜：∠A′C′B′ 和 ∠ACB 比起來？',
        source: '對應課本 1-3 p.39、p.42（預測選項為自編）',
        figures: [fig('scale-def', '課本 p.39：以 O 為中心縮放 3 倍的對應點')],
        activity: poll(
          'a-predict-q',
          '∠A′C′B′ 和 ∠ACB 比起來？',
          [
            ['一樣大', true, '縮放後兩邊各自平行於原來的邊，同位角相等，角度不變（課本 p.42）'],
            ['變成 3 倍', false, '縮放的是「到 O 的距離」，不是角的開口；角度不變'],
            ['變成三分之一', false, '角度不變，不會變小'],
            ['要看 O 在哪裡才知道', false, '課本 p.42 的說明對任何位置的 O 都成立，角度一定不變'],
          ],
          '下一頁先拖拖看，再用第 6 頁的說明找出理由。',
        ),
        notes: '先公布統計、不公布答案，保留疑問到下一頁的拖拉操作。很多學生會選「3 倍」：追問「放大鏡底下的直角會變成 270° 嗎？」',
      },
      {
        id: 'a-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '換縮放中心、換倍率',
        body: '拖橘點 O（縮放中心），調倍率 r。綠色是原來的三角形 ABC，橘色是縮放後的三角形 A′B′C′；比較兩個三角形的邊、角，以及 O、A、A′ 的位置。',
        source: '對應課本 1-3 p.43–45（可拖曳的圖為自編）',
        interactive: X.scaleExplore(),
        activity: manip(
          'a-explore-q',
          '拖 O、調 r，讓縮放後的三角形和原來的三角形有一個頂點重合（r 不能是 1），再按「送出我的操作」。',
          `r!=1&&(${X.AT_VERTEX})`,
          ['Ox', 'Oy', 'r'],
          '把縮放中心放在某一個頂點上：這個頂點到中心的距離是 0，縮放後還在原地，兩個三角形就共用這個頂點（課本 p.44 表 1「中心在頂點上」）。',
        ),
        notes: '具體操作（CRA）。追問：O、A、A′ 一定在同一直線上嗎？讀數「A′B′÷AB」和 r 有什麼關係？兩個三角形的角看起來一樣嗎？（留到後面的說明頁回答）',
      },
      {
        id: 'a-segment',
        phase: '圖式連結',
        eyebrow: '04 / 線段的縮放',
        title: '把線段 AB 縮放 2 倍',
        body: '把 A、B 到 O 的距離都放大 2 倍，得到 A′、B′。按「下一步」看 A′B′ 和 AB 的關係。',
        source: '對應課本 1-3 p.40–41 問題探索（IRS 為自編）',
        figures: [fig('seg-explore', '課本 p.40 問題探索：線段的縮放')],
        interactive: proof({
          figure: [
            ...grid(g0[0], g0[1] - 0.78, 11, 8, u),
            line(sO, sB1, { color: '#e08a8a', width: 1.2, dash: true }),
            line(sO, gp(14 / 3, 7), { color: '#e08a8a', width: 1.2, dash: true }),
            line(sA, sB, { width: 2.4 }),
            dot(sO),
            dot(sA),
            dot(sB),
            ...names({ O: [sO, -0.3, -0.35], A: [sA, -0.35, 0.2], B: [sB, 0, -0.4] }),
            { ...line(sA1, sB1, { color: '#b4541a', width: 2.6 }), step: 0 },
            { ...dot(sA1, { color: '#b4541a' }), step: 0 },
            { ...dot(sB1, { color: '#b4541a' }), step: 0 },
            { ...lab(sA1, "A′", -0.35, 0.25, '#b4541a'), step: 0 },
            { ...lab(sB1, "B′", 0.1, -0.4, '#b4541a'), step: 0 },
          ],
          rows: [
            { t: S`${OL("OA'")}＝2${OL('OA')}，${OL("OB'")}＝2${OL('OB')}`, s: 0, hl: [hi(sO, sA1, ORANGE, { width: 3 }), hi(sO, sB1, ORANGE, { width: 3 })] },
            { t: S`${OL('OA')}：${OL("OA'")}＝${OL('OB')}：${OL("OB'")}＝1：2`, s: 1, hl: [hi(sO, sA, BLUE), hi(sO, sB, BLUE)] },
            { t: S`⇒ ${PAR("A'B'", 'AB')}（1-2 截比例線段）`, s: 2, hl: [hi(sA, sB, VIOLET), hi(sA1, sB1, VIOLET)] },
            { t: S`$\overline{A'B'}$ 是 ${OL('AB')} 的幾倍？`, s: 3, color: RED },
          ],
          captions: ['把 OA、OB 都放大成 2 倍，得到 A′、B′', 'O 到兩組點的距離比相同', '由比例線段的性質，A′B′ 和 AB 平行', '再看 A′B′ 的長度：數格子或用比例算'],
          top: 9.6,
          gap: 1.6,
          size: 15,
        }),
        activity: num(
          'a-segment-q',
          '線段的縮放',
          [
            ['上圖中，A′B′ 是 AB 的幾倍？', '2', '2'],
            ['以 O 為中心把 CD 縮放 4 倍得到 C′D′。若 CD＝6，C′D′＝？', '24', '4*6'],
          ],
          '(1) A′B′ // AB，而且 OA：OA′＝1：2，所以 A′B′＝2AB（課本 p.41）。(2) 線段縮放 4 倍，長度變成 4 倍：4×6＝24。',
        ),
        notes: '課本 p.40 問題探索 1 的 (3)、2、3：A′B′ 上每一點都對應 AB 上一點。強調「畫線段的縮放圖形，只要縮放兩個端點再連起來」。',
      },
      {
        id: 'a-seg-practice',
        phase: '隨堂練習',
        eyebrow: '05 / 隨堂練習',
        title: '隨堂：以 O 為中心，把 AB 縮放 ½ 倍',
        body: '先在課本的方格上畫完再作答。左圖是另一組點的示範（A 在 O 右 6 上 4、B 在 O 右 2 下 4）。',
        source: '對應課本 1-3 p.41 隨堂（IRS 改成讀出對應點的位置；左圖的示範數字為自編）',
        figures: [fig('seg-practice', '課本 p.41 隨堂練習：方格上的 O、A、B')],
        interactive: proof({
          figure: [
            ...grid(h0[0] - v, h0[1] - 5 * v, 9, 10, v),
            dot(dO),
            dot(dA),
            dot(dB),
            line(dA, dB, { width: 2.2 }),
            ...names({ O: [dO, -0.35, 0.2], A: [dA, 0.3, 0.25], B: [dB, 0.3, -0.25] }),
          ],
          rows: [
            { t: "A′ 在 OA 的中點：右 3、上 2", s: 0, hl: [line(dO, dA, { color: '#e08a8a', width: 1.2, dash: true }), dot(dA1, { color: '#b4541a' }), lab(dA1, "A′", -0.3, 0.3, '#b4541a')] },
            { t: "B′ 在 OB 的中點：右 1、下 2", s: 1, hl: [line(dO, dB, { color: '#e08a8a', width: 1.2, dash: true }), dot(dB1, { color: '#b4541a' }), lab(dB1, "B′", -0.35, -0.2, '#b4541a')] },
            { t: S`連 $\overline{A'B'}$：$\overline{A'B'}$ // ${OL('AB')}`, s: 2, hl: [hi(dA1, dB1, ORANGE, { width: 3 })] },
            { t: S`$\overline{A'B'}$＝$\frac{1}{2}$${OL('AB')}`, s: 3 },
          ],
          captions: ['縮放 ½ 倍：O 到 A′ 是 O 到 A 的一半', '同樣找 B′', '連起來就是縮放後的線段', '長度是原來的一半'],
          x: 14.9,
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: num(
          'a-seg-practice-q',
          '課本 p.41 隨堂：畫出 A′、B′ 後回答（從 O 數格子）',
          [
            ['A′ 在 O 的右方幾格？', '4', '8/2'],
            ['A′ 在 O 的上方幾格？', '1', '2/2'],
            ['B′ 在 O 的下方幾格？', '2', '4/2'],
          ],
          '課本方格中 A 在 O 右 8、上 2；B 在 O 右 4、下 4。縮放 ½ 倍，到 O 的距離都變一半：A′ 在 O 右 4、上 1，B′ 在 O 右 2、下 2，連起來就是 A′B′。',
        ),
        notes: `課本 p.41 隨堂（教用答案：畫出 A′B′）。數位作答改成讀出 A′、B′ 的位置，三小題都來自課本原題。${SOLO}`,
      },
      {
        id: 'a-angle',
        phase: '圖式連結',
        eyebrow: '06 / 角的縮放',
        title: '∠ACB 縮放 3 倍',
        body: '以 O 為中心把 A、B、C 縮放 3 倍。按「下一步」一行一行看 ∠A′C′B′ 和 ∠ACB 的關係。',
        source: '對應課本 1-3 p.42 問題探索（IRS 為自編）',
        figures: [fig('angle-explore', '課本 p.42 問題探索：角的縮放')],
        interactive: proof({
          figure: [
            ...rays(aO, [aA1, aB1, pt(aC1[0] + 1.2, aC1[1])]),
            line(aC, aA, { width: 2.2 }),
            line(aC, aB, { width: 2.2 }),
            line(aC1, aA1, { color: BLUE, width: 2.2 }),
            line(aC1, aB1, { color: BLUE, width: 2.2 }),
            dot(aO),
            ...names({ O: [aO, -0.35, 0], A: [aA, -0.3, 0.25], B: [aB, -0.25, -0.35], C: [aC, 0.15, 0.35] }),
            ...names({ "A′": [aA1, 0.4, 0.1], "B′": [aB1, 0.35, -0.3], "C′": [aC1, 0.4, 0.35] }, { color: BLUE }),
            ang(aA, aC, aO, '1', ORANGE),
            ang(aO, aC, aB, '2', TEAL),
            ang(aA1, aC1, aO, '3', ORANGE),
            ang(aO, aC1, aB1, '4', TEAL),
          ],
          rows: [
            { t: S`$\overrightarrow{C'A'}$ // $\overrightarrow{CA}$，$\overrightarrow{C'B'}$ // $\overrightarrow{CB}$`, s: 0, hl: [hi(aC, aA, ORANGE), hi(aC1, aA1, ORANGE), hi(aC, aB, TEAL), hi(aC1, aB1, TEAL)] },
            { t: '∠1＝∠3（同位角）', s: 1 },
            { t: '∠2＝∠4（同位角）', s: 2 },
            { t: S`${AN("A'C'B'")}＝∠3＋∠4＝∠1＋∠2＝${AN('ACB')}`, s: 3 },
          ],
          captions: ['射線縮放後和原來的射線平行', '直線 OC′ 截兩平行線', '同樣是同位角', '所以角縮放後度數不變'],
          top: 9.4,
          gap: 1.7,
          size: 15,
        }),
        activity: single(
          'a-angle-q',
          '∠1＝∠3 的理由是什麼？',
          [
            ['CA // C′A′，同位角相等', true, '∠1、∠3 在截線 OC′ 的同一側、同一個位置，是同位角'],
            ['O、C、C′ 共線，對頂角相等', false, '∠1、∠3 的頂點不同（C、C′），不是對頂角'],
            ['CA // C′A′，內錯角相等', false, '∠1、∠3 在截線同側，不是內錯角'],
            ['△OCA 是等腰三角形，兩底角相等', false, 'OC、CA 不一定等長，而且 ∠3 不在 △OCA 裡'],
          ],
          '∠1、∠3 是直線 OC′ 截平行線 CA、C′A′ 所成的同位角，所以相等；∠2、∠4 同理。',
        ),
        notes: '課本 p.42。結論「一個角經過縮放後，角的度數不變」在學生作答後再由老師說出；這裡讓學生說出理由。',
      },
      {
        id: 'a-ex1',
        phase: '工作範例',
        eyebrow: '07 / 例 1 三角形的縮放',
        title: '△A′B′C′ 和 △ABC 的邊與角',
        body: '以 O 為中心把 △ABC 縮放 2 倍。先自己想：三組對應邊、三組對應角各有什麼關係？再算 IRS。',
        source: '對應課本 1-3 p.44 例 1（IRS 的邊長為自編）',
        interactive: proof({
          figure: [
            ...rays(eO, [eA1, eB1, pt(eC1[0] + 0.8, eC1[1] + 0.05)]),
            poly([eA, eB, eC], 'rgba(120,190,120,.3)'),
            poly([eA1, eB1, eC1], fORANGE),
            dot(eO),
            ...names({ O: [eO, -0.1, 0.4], A: [eA, -0.3, 0.3], B: [eB, -0.2, -0.4], C: [eC, 0.3, 0.3] }),
            ...names({ "A′": [eA1, 0.35, 0.25], "B′": [eB1, 0.2, -0.4], "C′": [eC1, 0.45, 0.1] }, { color: '#b4541a' }),
          ],
          rows: [
            { t: '先自己想：邊？角？', s: 0 },
            { t: S`(1) $\overline{A'B'}$＝2${OL('AB')}，$\overline{B'C'}$＝2${OL('BC')}，$\overline{C'A'}$＝2${OL('CA')}`, s: 1, size: 14, hl: [hi(eA, eB, BLUE), hi(eA1, eB1, BLUE)] },
            { t: '⇒ 對應邊成比例（比值 2）', s: 2 },
            { t: '(2) 角縮放後度數不變', s: 3, hl: [ang(eB, eA, eC, '', RED), ang(eB1, eA1, eC1, '', RED)] },
            { t: S`$\angle A'$＝${AN('A')}，$\angle B'$＝${AN('B')}，$\angle C'$＝${AN('C')}`, s: 4 },
          ],
          captions: ['先自己想：三組對應邊、三組對應角各有什麼關係？', '線段縮放 2 倍，長度變 2 倍', '三組對應邊的比都是 2', '角縮放後度數不變', '三組對應角相等'],
          top: 9.4,
          gap: 1.7,
          size: 15,
        }),
        activity: num('a-ex1-q', '例 1：若 AB＝3、BC＝4、CA＝4.5，△A′B′C′ 的周長＝？', [['△A′B′C′ 的周長＝？', '23', '2*(3+4+4.5)']], '三邊都變 2 倍：6＋8＋9＝23，也就是原周長 11.5 的 2 倍。'),
        notes: `課本 p.44 例 1 是說明題（教用答案：A′B′＝2AB…、∠A′＝∠A…）；IRS 加上自編邊長。表 1：中心在外部、內部、頂點、邊上都成立。${WORKED}`,
      },
      {
        id: 'a-center',
        phase: '圖式連結',
        eyebrow: '08 / 中心換位置',
        title: '同一個四邊形，中心放在四個地方',
        body: '把四邊形 ABCD 縮放 ½ 倍，中心分別放在外部、內部、頂點、邊上。按「下一步」比較綠色的四個縮放圖形。',
        source: '對應課本 1-3 p.45 表 2（IRS 為自編）',
        interactive: {
          view: VIEW,
          shapes: [0, 1, 2, 3].flatMap(panel),
          steps: ['中心在四邊形外部', '中心在四邊形內部', '中心在頂點 D 上：D 不動', '中心在邊 AD 上', '四個綠色四邊形放在一起比較'],
          caption: '橘色是原來的四邊形，綠色是縮放 ½ 倍的圖形；紅點是縮放中心',
        },
        activity: single(
          'a-center-q',
          '中心在四個不同位置，得到的四個綠色四邊形有什麼關係？',
          [
            ['全等，只是位置不同', true, '每一個都是對應邊為原來的 ½、對應角相等，所以四個彼此全等（課本 p.45）'],
            ['形狀一樣，大小不同', false, '四個的邊都是原來的 ½，大小一樣'],
            ['中心在內部的最小', false, '倍率都是 ½，邊長都一樣，和中心位置無關'],
            ['中心在頂點上的不是四邊形', false, '中心在頂點上，那個頂點不動，其他頂點照樣縮放，仍是四邊形'],
          ],
          '不論中心在哪裡，縮放 ½ 倍後對應邊都是原來的 ½、對應角都相等，四個縮放圖形全等，只是位置不同。所以討論縮放時常常不特別提中心（課本 p.45）。',
        ),
        notes: '課本 p.45：多邊形縮放後仍是 n 邊形，對應邊成比例、對應角相等。',
      },
      {
        id: 'a-ex2',
        phase: '工作範例',
        eyebrow: '09 / 例 2 正五邊形',
        title: '正五邊形縮放 2.5 倍',
        body: '先自己算：邊長 1 公分的正五邊形縮放 2.5 倍，邊長與一個內角各是多少？再按「下一步」對答案。',
        source: src(46),
        figures: [fig('ex2', '課本 p.46 例 2')],
        interactive: proof({
          figure: [poly(pen1, fYELLOW), poly(pen2, fORANGE), side(pen1[2], pen1[3], '1', pt(1.6, 8.6)), side(pen2[2], pen2[3], '?', pt(5.9, 4.4), 0.5, RED)],
          rows: [
            { t: '對應邊成比例：邊長×2.5', s: 0, hl: [hi(pen2[2], pen2[3], ORANGE)] },
            { t: '邊長＝1×2.5＝2.5（公分）', s: 1 },
            { t: '對應角相等：內角不變', s: 2, hl: [ang(pen2[1], pen2[2], pen2[3], '', RED)] },
            { t: '內角＝180°×(5－2)÷5＝108°', s: 3 },
          ],
          captions: ['縮放圖形和原圖形對應邊成比例', '邊長變成原來的 2.5 倍', '對應角相等', '正五邊形的一個內角'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'a-ex2-q',
          '例 2：縮放 2.5 倍後',
          [
            ['邊長＝？ 公分', '2.5', '1*2.5'],
            ['一個內角＝？ 度', '108', '180*(5-2)/5'],
          ],
          '邊長 1×2.5＝2.5 公分；內角不變，180°×(5－2)÷5＝108°。正五邊形的縮放圖形仍是正五邊形。',
        ),
        notes: `課本 p.46 例 2，教用答案 2.5 公分、108°。${WORKED}`,
      },
      {
        id: 'a-semi',
        phase: '半完成範例',
        eyebrow: '10 / 換你完成最後一步',
        title: '正八邊形縮放 4 倍',
        body: '邊長 1.5 公分的正八邊形縮放 4 倍。前面的步驟已經寫好，完成最後一步：一個內角＝？',
        source: srcSelf(46, '自編半完成範例，接例 2'),
        interactive: proof({
          figure: [poly(oct1, fYELLOW), poly(oct2, fORANGE), side(oct1[3], oct1[4], '1.5', pt(1.6, 8.6), 0.4), side(oct2[3], oct2[4], '6', pt(5.8, 4.2))],
          rows: [
            { t: '邊長＝1.5×4＝6（公分）', s: 0 },
            { t: '縮放後仍是正八邊形', s: 0 },
            { t: '一個內角＝180°×(8－2)÷8＝？', s: 0, color: RED },
            { t: '＝135°', s: 1 },
          ],
          captions: ['已寫好：邊長變 4 倍、仍是正八邊形。換你算最後一步', '答案'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('a-semi-q', '正八邊形縮放 4 倍後，一個內角＝？', [['一個內角＝？ 度', '135', '180*(8-2)/8']], '縮放後內角不變，正八邊形一個內角＝180°×6÷8＝135°。'),
        notes: '半完成範例：只留最後一步。和隨堂的差別：隨堂要自己寫出全部三件事（圖形、邊長、內角）。',
      },
      {
        id: 'a-ex2-practice',
        phase: '隨堂練習',
        eyebrow: '11 / 隨堂練習',
        title: '例 2 隨堂：正十二邊形縮放 6 倍',
        body: '先在課本上寫完再作答。左圖示範另一組數字：邊長 3 公分的正六邊形縮放 2 倍。',
        source: srcDemo(46),
        figures: [fig('ex2-practice', '課本 p.46 例 2 隨堂練習')],
        interactive: proof({
          figure: [poly(hex1, fYELLOW), poly(hex2, fORANGE), side(hex1[3], hex1[4], '3', pt(1.7, 8.4), 0.4), side(hex2[3], hex2[4], '6', pt(5.8, 4.3))],
          rows: [
            { t: '縮放後是什麼圖形？', s: 0 },
            { t: '縮放後仍是正六邊形', s: 1 },
            { t: '邊長＝3×2＝6（公分）', s: 2 },
            { t: '內角＝180°×(6－2)÷6＝120°', s: 3 },
          ],
          captions: ['先自己想：縮放後的邊數、邊長、內角', '正 n 邊形縮放後仍是正 n 邊形', '對應邊成比例', '對應角相等'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'a-ex2-practice-q',
          '課本 p.46 隨堂：邊長 2 公分的正十二邊形縮放 6 倍',
          [
            ['縮放後是正幾邊形？（填邊數）', '12', '12'],
            ['縮放後的邊長＝？ 公分', '12', '2*6'],
            ['一個內角＝？ 度', '150', '180*(12-2)/12'],
          ],
          '(1) 仍是正十二邊形。(2) 邊長 2×6＝12 公分。(3) 內角不變，180°×10÷12＝150°。',
        ),
        notes: `課本 p.46 隨堂，教用答案：正十二邊形、12 公分、150°。${SOLO}`,
      },
      {
        id: 'a-error',
        phase: '錯誤分析',
        eyebrow: '12 / 找錯',
        title: '小明的 ∠B′ 對嗎？',
        body: '△ABC 中 AB＝5、∠B＝40°。以 O 為中心縮放 3 倍得到 △A′B′C′。小明的寫法如右，找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(42, '自編錯誤分析，對應 p.59 自我檢核 1'),
        interactive: proof({
          figure: [
            ...rays(rO, [rA1, rB1, rC1]),
            poly([rA, rB, rC], 'rgba(120,190,120,.3)'),
            poly([rA1, rB1, rC1], fORANGE),
            ang(rC, rB, rA, '40°', RED),
            ang(rC1, rB1, rA1, '?', RED),
            side(rA, rB, '5', rC, 0.35),
            dot(rO),
            ...names({ O: [rO, 0.35, 0.2], A: [rA, 0, 0.35], B: [rB, -0.35, -0.2], C: [rC, 0.3, -0.25] }),
            ...names({ "A′": [rA1, 0.3, 0.3], "B′": [rB1, -0.3, -0.35], "C′": [rC1, 0.35, -0.3] }, { color: '#b4541a' }),
          ],
          rows: [
            { t: '小明：', s: 0 },
            { t: S`① $\overline{A'B'}$＝3×5＝15`, s: 0 },
            { t: S`② $\angle B'$＝3×40°＝120°`, s: 0 },
            { t: S`③ 所以 $\angle B'$ 是鈍角`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小明的三行', '找出開始錯的那一行'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: canvas(
          'a-error-q',
          '小明從哪一行開始錯？寫出更正後的式子、理由，以及 ∠B′ 的度數。',
          rubric(
            [crit('find', '找出錯誤', FIND), crit('fix', '更正', [[0, '沒有更正'], [1, '寫出更正，但沒有寫出度數或度數不對'], [2, '寫出更正並寫出度數']])],
            '第②行錯：角經過縮放後度數不變（射線縮放後平行、同位角相等），∠B′＝∠B＝40°，是銳角；第①行 A′B′＝15 是對的。',
            [
              ['find', 0, '只寫「小明錯了」「答案不對」，或只重述題幹「AB＝5、∠B＝40°」'],
              ['find', 1, '只寫「第②行錯」'],
              ['find', 2, '「第②行錯，角縮放後度數不變」或「相似圖形對應角相等」'],
              ['fix', 0, '沒有寫更正，或只抄小明的錯式「∠B′＝120°」'],
              ['fix', 1, '已改成「∠B′＝∠B」，但沒有求出度數'],
              ['fix', 2, '「∠B′＝∠B＝40°」'],
            ],
          ),
        ),
        notes: `常見迷思：角也跟著放大 r 倍（課本 p.59 自我檢核 1）。${ERR}`,
      },
      {
        id: 'a-exit',
        phase: '出場券',
        eyebrow: '13 / 出場券',
        title: '縮放後，什麼變、什麼不變？',
        body: '回想拖拉、線段與角的說明、例 1、例 2，用自己的話回答。',
        source: '對應課本 1-3 p.45 Key point（自編出場券）',
        activity: short(
          'a-exit-q',
          '四邊形 ABCD 中 AB＝6、BC＝4、∠B＝115°。以 O 為中心把它縮放 1.5 倍，得到四邊形 A′B′C′D′。求 A′B′、B′C′ 和 ∠B′，並用 ∠B 的兩條射線縮放後的方向說明 ∠B′ 的理由。',
          rubric(
            [
              crit('len', '縮放後的邊長', [[0, '沒有算出縮放後的邊長'], [1, '算對其中一個邊長'], [2, '兩個邊長都算對']]),
              crit('ang', '縮放後的角', [[0, '沒有求角，或角度不對'], [1, '角度對了，但理由不完整'], [2, '角度對了，並用角的兩條射線縮放後的方向說明理由']]),
            ],
            'A′B′＝6×1.5＝9，B′C′＝4×1.5＝6（線段縮放 1.5 倍，長度變 1.5 倍）；∠B′＝∠B＝115°：縮放後，∠B 的兩條射線各自和對應的新射線同方向（平行，或在同一直線上），兩組對應射線方向都不變，所以夾角不變。',
            [
              ['len', 0, '只抄題目「AB＝6、BC＝4」'],
              ['len', 1, '只寫「A′B′＝6×1.5＝9」，沒有算 B′C′'],
              ['len', 2, '「A′B′＝6×1.5＝9、B′C′＝4×1.5＝6」'],
              ['ang', 0, '寫「∠B′＝115°×1.5＝172.5°」，或只寫「因為縮放」'],
              ['ang', 1, '只寫「∠B′＝115°」，沒有說明理由'],
              ['ang', 2, '「∠B′＝∠B＝115°，∠B 的兩條射線縮放後各自和對應的新射線同方向，所以夾角不變」'],
            ],
          ),
        ),
      },
      reflect('a-reflect', '我能畫出縮放圖形，並說明縮放前後的邊與角', '自編自評：對應課本 1-3 p.39–46 重點'),
    ],
  );
})();

/* ═════════════════════ 第 2 堂：相似多邊形 ═════════════════════ */
const lessonB = (() => {
  // 定義圖：四邊形 ABCD 與放大 1.6 倍的 EFGH
  const q1 = [pt(1, 3.9), pt(0.5, 1.6), pt(3.1, 1.6), pt(2.6, 4.4)];
  const q2 = move(q1, 1.6, 4.4, 0, q1[1]);
  // 隨堂 1 示範：直角梯形 4、3、5、6 與 1.5 倍
  const t1 = [pt(0.6, 6.4), pt(2.6, 6.4), pt(2.6, 7.9), pt(0.6, 9.4)];
  const t2 = move(t1, 1.5, 3.9, -5.6);
  // 正多邊形（隨堂 2 示範）
  const g1 = reg(6, pt(1.8, 8.2), 1.1), g2 = reg(6, pt(5.8, 4.2), 2.3);
  // 例 3：長方形 3×2 vs 正方形 2×2；菱形 60°/120° vs 正方形
  const k3 = 0.9;
  const rect = [pt(0.6, 6.6), pt(0.6 + 3 * k3, 6.6), pt(0.6 + 3 * k3, 6.6 + 2 * k3), pt(0.6, 6.6 + 2 * k3)];
  const sq1 = [pt(5, 6.6), pt(5 + 2 * k3, 6.6), pt(5 + 2 * k3, 6.6 + 2 * k3), pt(5, 6.6 + 2 * k3)];
  const rc = pt(2.6, 3.3), rh = [polar(rc, 2.1, 180), polar(rc, 1.21, 270), polar(rc, 2.1, 0), polar(rc, 1.21, 90)];
  const sq2 = [pt(5.4, 2.4), pt(5.4 + 2 * k3, 2.4), pt(5.4 + 2 * k3, 2.4 + 2 * k3), pt(5.4, 2.4 + 2 * k3)];
  // 例 3 隨堂示範：AB＝4、AD＝12（0.6 倍）
  const k3d = 0.62, d3 = { A: pt(0.9, 8.4), D: pt(0.9 + 12 * k3d, 8.4), B: pt(0.9, 8.4 - 4 * k3d), C: pt(0.9 + 12 * k3d, 8.4 - 4 * k3d) };
  d3.E = midp(d3.A, d3.B);
  d3.F = midp(d3.D, d3.C);
  // 例 4：∠A＝90°、∠B＝65°、∠C＝50°、AB＝6、BC＝10（0.42 倍），EFGH 是 ⅔ 倍
  const k4 = 0.55, B4 = pt(0.6, 5.2), C4 = pt(0.6 + 10 * k4, 5.2), A4 = polar(B4, 6 * k4, 65);
  const D4 = meet(A4, polar(A4, 1, 65 - 90), C4, polar(C4, 1, 130));
  const e4 = move([A4, B4, C4, D4], 2 / 3, 3.0, -4.0, B4);
  // 半完成：四邊形 ABCD∼四邊形 PQRS，AB＝9、PQ＝6、CD＝12
  const s1 = move([polar([0, 0], 9, 100), [0, 0], [11, 0], polar([11, 0], 12, 95)], 0.3, 1.3, 6.0, [0, 0]); // AB＝9、BC＝11、CD＝12（0.3 倍）
  const s2 = move(s1, 2 / 3, 5.2, -4.4, s1[1]);
  // 例 4 隨堂示範：五邊形，∠B＝100°…（1.5 倍）
  const pB = pt(0.8, 6.8), pA = pt(0.8, 8.4), pC = polar(pB, 1.7, -10); // ∠B＝100°（BA 朝上、BC 朝 −10°）
  const p1 = [pA, pB, pC, polar(pC, 1.1, 60), polar(pA, 1.6, 10)];
  const p2 = move(p1, 1.6, 3.8, -5.4, p1[1]);
  // 錯誤分析：AB＝8、EF＝6、BC＝12
  const w1 = move([polar([0, 0], 8, 75), [0, 0], [12, 0], polar([12, 0], 6, 105)], 0.4, 0.6, 6.0, [0, 0]); // AB＝8、BC＝12（0.4 倍）
  const w2 = move(w1, 0.75, 4.4, -5.0, w1[1]);
  const quadNames = (ps, ns, color = INK, d = 0.4) => {
    const c = cen(ps);
    return ps.map((p, i) => {
      const dx = p[0] - c[0], dy = p[1] - c[1], l = Math.hypot(dx, dy);
      return lab(p, ns[i], (dx / l) * d, (dy / l) * d, color);
    });
  };
  return lesson(
    'g9-1-3b',
    2,
    '相似多邊形',
    '認識相似多邊形的意義與記法「∼」，依對應順序找出對應邊與對應角；例 3 討論長方形、菱形和正方形，例 4 用相似求角度與邊長。',
    ['能說明相似多邊形的意義，並依對應順序寫出對應邊與對應角', '能檢查對應邊與對應角，判斷兩個多邊形是否相似', '能利用相似多邊形求邊長與角度'],
    [
      {
        id: 'b-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起上一堂',
        title: '縮放、比例式、四邊形內角和',
        body: '今天會用到這三件事。先各做一題。',
        source: '對應課本 1-3 p.45、p.50（IRS 數字為自編）',
        activity: num(
          'b-retrieve-q',
          '先想起三件事',
          [
            ['邊長 4 的正方形縮放 3.5 倍，新的邊長＝？', '14', '4*3.5'],
            ['比例式 8：6＝20：x，x＝？', '15', '6*20/8'],
            ['四邊形的三個內角是 80°、100°、70°，第四個內角＝？ 度', '110', '360-80-100-70'],
          ],
          '(1) 4×3.5＝14。(2) 內項乘積＝外項乘積：x＝6×20÷8＝15。(3) 四邊形內角和 360°：360°－80°－100°－70°＝110°。',
        ),
        notes: '第 (2)、(3) 題是例 4 要用的兩個工具。',
      },
      {
        id: 'b-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '四個角都是直角，就一定形狀相同？',
        body: '長方形和正方形的四個內角都是直角。先猜：它們一定相似（形狀相同）嗎？',
        source: '對應課本 1-3 p.49 例 3(1)（預測選項為自編）',
        activity: poll(
          'b-predict-q',
          '長方形和正方形一定相似嗎？',
          [
            ['不一定', true, '長寬不相等的長方形，怎麼縮放都不會變成正方形（課本 p.49 例 3）'],
            ['一定相似', false, '3×2 的長方形和正方形的邊不成比例'],
            ['一定不相似', false, '長寬相等的長方形就是正方形，和正方形相似'],
            ['面積相等時才相似', false, '面積相等也可能長寬不等，例如 4×1 和 2×2'],
          ],
          '後面先動手調調看、學「相似」的定義，再回來看例 3 的圖。',
        ),
        notes: '先公布統計、不公布答案，留到例 3 再講。',
      },
      {
        id: 'b-explore',
        phase: '具體操作',
        eyebrow: '03 / 調調看',
        title: '放大之後再推斜，形狀還一樣嗎？',
        body: '調倍率 k 和「推斜」。看四組對應邊的比（右邊讀數）和兩個四邊形的角。',
        source: '對應課本 1-3 p.47（可操作的圖為自編）',
        interactive: X.polyExplore(),
        activity: manip(
          'b-explore-q',
          '調 k 和推斜，讓橘色四邊形和黃色四邊形形狀完全一樣、但大小不同，再按「送出我的操作」。',
          't==0&&k!=1',
          ['k', 't'],
          '不推斜（推斜＝0）時，四組對應邊的比都等於 k，四個角也和原來一樣；一推斜，邊的比就不一樣、角也變了。形狀一樣要「對應邊成比例」而且「對應角相等」。',
        ),
        notes: '具體操作（CRA）。追問：k＝1 而且不推斜時是什麼關係？（全等）推斜時四組邊的比還相同嗎？',
      },
      {
        id: 'b-def',
        phase: '圖式連結',
        eyebrow: '03 / 相似多邊形的意義',
        title: '對應邊成比例、對應角相等',
        body: '兩個邊數相同的多邊形，對應邊成比例而且對應角相等，就叫做相似，記作「∼」。按「下一步」看對應。',
        source: '對應課本 1-3 p.47（IRS 為自編）',
        interactive: proof({
          figure: [poly(q1, fYELLOW), poly(q2, fORANGE), ...quadNames(q1, ['A', 'B', 'C', 'D']), ...quadNames(q2, ['E', 'F', 'G', 'H'], '#b4541a')],
          rows: [
            { t: '四邊形 ABCD 與四邊形 EFGH', s: 0 },
            { t: S`${OL('AB')}：${OL('EF')}＝${OL('BC')}：${OL('FG')}＝…`, s: 1, hl: [hi(q1[0], q1[1], BLUE), hi(q2[0], q2[1], BLUE), hi(q1[1], q1[2], RED), hi(q2[1], q2[2], RED)] },
            { t: '∠A＝∠E、∠B＝∠F、…', s: 2, hl: [ang(q1[3], q1[0], q1[1], '', BLUE), ang(q2[3], q2[0], q2[1], '', BLUE), ang(q1[0], q1[1], q1[2], '', RED), ang(q2[0], q2[1], q2[2], '', RED)] },
            { t: S`記作 四邊形 $ABCD\sim$ 四邊形 $EFGH$`, s: 3 },
          ],
          captions: ['兩個四邊形，頂點依序對應：A↔E、B↔F、C↔G、D↔H', '對應邊成比例', '對應角相等', '兩件事都成立，才叫相似；寫的時候依對應順序'],
          top: 9.4,
          gap: 1.8,
          size: 15,
        }),
        activity: single(
          'b-def-q',
          '五邊形 ABCDE∼五邊形 PQRST（依對應順序），∠D 的對應角是哪一個？',
          [
            ['∠S', true, '依對應順序 A↔P、B↔Q、C↔R、D↔S、E↔T'],
            ['∠R', false, 'R 對應的是 C'],
            ['∠T', false, 'T 對應的是 E'],
            ['∠Q', false, 'Q 對應的是 B'],
          ],
          '依對應順序：第 4 個字母 D 對應第 4 個字母 S，所以 ∠D＝∠S。',
        ),
        notes: '課本 p.47：「四邊形 ABCD∼四邊形 EFGH」本書一律依對應順序寫。',
      },
      {
        id: 'b-practice1',
        phase: '隨堂練習',
        eyebrow: '04 / 隨堂練習 1',
        title: '隨堂 1：甲、乙兩個五邊形相似嗎？',
        body: '先在課本上寫完再作答（對應角已經相等）。左圖示範另一組：兩個四邊形，算每一組對應邊的比。',
        source: '對應課本 1-3 p.48 隨堂 1（IRS 是課本原題的對應邊比值；左圖的示範數字為自編）',
        figures: [fig('sim-def', '課本 p.47 相似多邊形的意義'), fig('sim-practice1', '課本 p.48 隨堂練習 1')],
        interactive: proof({
          figure: [
            poly(t1, fYELLOW),
            poly(t2, fORANGE),
            side(t1[0], t1[1], '4', cen(t1), 0.35),
            side(t1[1], t1[2], '3', cen(t1), 0.35),
            side(t1[2], t1[3], '5', cen(t1), 0.35),
            side(t1[3], t1[0], '6', cen(t1), 0.35),
            side(t2[0], t2[1], '6', cen(t2), 0.4),
            side(t2[1], t2[2], '4.5', cen(t2), 0.5),
            side(t2[2], t2[3], '7.5', cen(t2), 0.5),
            side(t2[3], t2[0], '9', cen(t2), 0.4),
          ],
          rows: [
            { t: '6÷4＝1.5，4.5÷3＝1.5', s: 0, hl: [hi(t2[0], t2[1], BLUE), hi(t1[0], t1[1], BLUE)] },
            { t: '7.5÷5＝1.5，9÷6＝1.5', s: 1, hl: [hi(t2[2], t2[3], RED), hi(t1[2], t1[3], RED)] },
            { t: '對應邊成比例，對應角相等', s: 2 },
            { t: '⇒ 兩個四邊形相似', s: 3 },
          ],
          captions: ['每一組對應邊都算比值', '四組的比值都一樣', '兩個條件都檢查', '結論'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'b-practice1-q',
          '課本 p.48 隨堂 1：算出對應邊的比值',
          [
            ['AB÷FG＝？', '2', '10/5'],
            ['CD÷HI＝？', '2', '8/4'],
            ['EA÷JF＝？', '2', '4/2'],
          ],
          '10÷5＝6÷3＝8÷4＝5÷2.5＝4÷2＝2，對應邊成比例，又對應角相等，所以甲與乙相似。',
        ),
        notes: '課本 p.48 隨堂 1，教用答案：對應邊比值都是 2、對應角相等，所以相似。IRS 取課本原題的三個比值，結論請學生口頭說。' + SOLO,
      },
      {
        id: 'b-regular',
        phase: '隨堂練習',
        eyebrow: '05 / 隨堂練習 2',
        title: '隨堂 2：兩個正多邊形',
        body: '多邊形丙、丁都是正多邊形，而且邊數相同。先在課本上寫理由，再作答。左圖示範兩個大小不同的正六邊形。',
        source: '對應課本 1-3 p.48 隨堂 2（題目同課本；這題是說理題，改成單選）',
        figures: [fig('sim-practice2', '課本 p.48 隨堂練習 2')],
        interactive: proof({
          figure: [poly(g1, fYELLOW), poly(g2, fORANGE), side(g1[3], g1[4], 'a', pt(1.8, 8.2), 0.35), side(g2[3], g2[4], 'b', pt(5.8, 4.2), 0.4)],
          rows: [
            { t: '兩個正六邊形，邊長 a、b', s: 0 },
            { t: '每一組對應邊的比都是 a：b', s: 1 },
            { t: '每個內角都是 120°', s: 2 },
            { t: '換成正 n 邊形呢？', s: 3, color: RED },
          ],
          captions: ['示範：兩個正六邊形', '正多邊形的邊都一樣長', '正多邊形的角都一樣大', '自己推廣到正 n 邊形'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: single(
          'b-regular-q',
          '丙、丁都是正 n 邊形（邊數相同），它們一定相似嗎？',
          [
            ['一定相似：對應邊成比例，對應角也相等', true, '每邊都是 a：b；每個內角都是 180°×(n－2)÷n'],
            ['不一定：兩個的邊長可能不同', false, '邊長不同只影響大小，比值都相同，仍成比例'],
            ['不一定：兩個的角可能不同', false, '邊數相同的正多邊形，每個內角都一樣'],
            ['一定不相似：兩個不一樣大', false, '相似不要求一樣大'],
          ],
          '邊數相同的兩個正多邊形，對應邊的比都相等，每個內角都是 180°×(n－2)÷n，所以一定相似（課本 p.48）。',
        ),
        notes: '課本 p.48 隨堂 2，教用答案：對應邊成比例且對應角相等，所以相似。由此得「任意兩個正 n 邊形都相似」。',
      },
      {
        id: 'b-ex3',
        phase: '工作範例',
        eyebrow: '06 / 例 3 只看角？只看邊？',
        title: '長方形、菱形和正方形',
        body: '回到預測頁的問題。比較兩個圖形的對應邊與對應角，再回答菱形的問題。',
        source: '對應課本 1-3 p.49 例 3（IRS 為例 3(2)）',
        figures: [fig('ex3', '課本 p.49 例 3')],
        interactive: proof({
          figure: [
            ...[
              poly(rect, fYELLOW),
              poly(sq1, fYELLOW),
              side(rect[0], rect[1], '3', cen(rect), 0.35),
              side(rect[1], rect[2], '2', cen(rect), 0.35),
              side(sq1[0], sq1[1], '2', cen(sq1), 0.35),
              side(sq1[1], sq1[2], '2', cen(sq1), 0.35),
              ...[rect, sq1].flatMap((r) => right(r[0], r[1], r[3])),
            ].flat(3).map((x) => ({ ...x, focus: undefined, step: 1 })),
            ...[
              poly(rh, fTEAL),
              poly(sq2, fTEAL),
              ang(rh[3], rh[0], rh[1], '60°', RED),
              ang(rh[0], rh[1], rh[2], '120°', BLUE),
              ...right(sq2[0], sq2[1], sq2[3]),
            ].flat(3).map((x) => ({ ...x, focus: undefined, step: 3 })),
          ],
          rows: [
            { t: '比較：對應邊？對應角？', s: 0 },
            { t: '(1) 長方形：長 3、寬 2', s: 1, hl: [hi(rect[0], rect[1], ORANGE), hi(rect[1], rect[2], ORANGE)] },
            { t: '對應角都相等，但 3：2 ≠ 2：2', s: 2 },
            { t: '(2) 菱形：四邊等長，有 60° 的角', s: 3, hl: [ang(rh[3], rh[0], rh[1], '', RED)] },
            { t: '四邊都成比例，但角不相等', s: 4 },
          ],
          captions: ['先自己想：兩個圖形相似要檢查哪兩件事？', '長方形和正方形：角都相等', '邊不成比例，縮放後長寬仍不相等', '菱形和正方形：邊都成比例', '角不相等，縮放後角度不變'],
          top: 9.2,
          gap: 1.6,
          size: 15,
        }),
        activity: short(
          'b-ex3-q',
          '例 3(2)：菱形與正方形四個邊都對應成比例，它們是否一定相似？寫出你的判斷，並用邊或角說明理由（可以舉例）。',
          rubric(
            [
              crit('judge', '判斷', [[0, '沒有判斷，或判斷不對'], [1, '判斷對了，但沒有理由'], [2, '判斷對了，並用邊或角說明理由']]),
            ],
            '不一定相似：菱形的四邊和正方形的四邊都成比例，但菱形的角可以不是直角（例如 60°、120°），縮放後角度不變，不會變成直角，對應角不相等。',
            [
              ['judge', 0, '寫「一定相似，因為四邊都成比例」，或只抄題目「四個邊都對應成比例」'],
              ['judge', 1, '只寫「不一定」'],
              ['judge', 2, '「不一定，菱形可以有 60° 的角，正方形是 90°，對應角不相等」'],
            ],
          ),
        ),
        notes: `課本 p.49 例 3，教用答案：(1)(2) 都不一定相似。預測頁公布了 (1) 的結論，所以 (2) 改成短答，要學生自己說理由。${WORKED}`,
      },
      {
        id: 'b-ex3-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 3 隨堂：對半切的長方形',
        body: '長方形 ABCD 中 AB＝6、AD＝10，E、F 是 AB、CD 的中點。先算兩個長方形的「短邊÷長邊」，再判斷是否相似。左圖示範 AB＝4、AD＝12。',
        source: '對應課本 1-3 p.49 隨堂（IRS 是課本原題的邊長比；左圖的示範數字為自編）',
        figures: [fig('ex3-practice', '課本 p.49 例 3 隨堂練習')],
        interactive: proof({
          figure: [
            poly([d3.A, d3.B, d3.C, d3.D], fORANGE),
            line(d3.E, d3.F),
            ...quadNames([d3.A, d3.B, d3.C, d3.D], ['A', 'B', 'C', 'D']),
            lab(d3.E, 'E', -0.35, 0),
            lab(d3.F, 'F', 0.35, 0),
            side(d3.A, d3.D, '12', d3.C, 0.4),
            side(d3.A, d3.B, '4', d3.D, 0.4),
          ],
          rows: [
            { t: S`${OL('AE')}＝2，${OL('AD')}＝12`, s: 0, hl: [hi(d3.A, d3.E, BLUE)] },
            { t: 'ABCD：4÷12＝⅓', s: 1, hl: [hi(d3.A, d3.B, ORANGE), hi(d3.A, d3.D, ORANGE)] },
            { t: 'AEFD：2÷12＝⅙', s: 2 },
            { t: '⅓ ≠ ⅙ ⇒ 不成比例，不相似', s: 3 },
          ],
          captions: ['E 是 AB 的中點', '大長方形：短邊÷長邊', '小長方形：短邊÷長邊', '對應邊不成比例'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'b-ex3-practice-q',
          '課本 p.49 隨堂（AB＝6、AD＝10）',
          [
            ['長方形 ABCD 的 AB÷AD＝？', '3/5', 'Rational(6,10)'],
            ['長方形 AEFD 的 AE÷AD＝？', '3/10', 'Rational(3,10)'],
          ],
          'AE＝3。ABCD 短邊÷長邊＝6÷10＝3/5；AEFD 短邊÷長邊＝3÷10＝3/10。比值不同，對應邊不成比例，兩個長方形不相似（課本另一種對應 6÷10 ≠ 10÷3 也不成比例）。',
        ),
        notes: `課本 p.49 隨堂，教用答案：AE＝3，兩種對應都不成比例，所以不相似。${SOLO}`,
      },
      {
        id: 'b-ex4',
        phase: '工作範例',
        eyebrow: '08 / 例 4 由相似求角與邊',
        title: '四邊形 ABCD∼四邊形 EFGH',
        body: '先自己算：∠A＝90°、∠B＝65°、∠C＝50°；AB＝6、EF＝4、BC＝10。∠F、∠H、FG 各是多少？',
        source: src(50),
        figures: [fig('ex4', '課本 p.50 例 4')],
        interactive: proof({
          figure: [
            poly([A4, B4, C4, D4], fYELLOW),
            poly(e4, fORANGE),
            ...quadNames([A4, B4, C4, D4], ['A', 'B', 'C', 'D']),
            ...quadNames(e4, ['E', 'F', 'G', 'H'], '#b4541a'),
            ang(C4, B4, A4, '65°', RED),
            ang(D4, C4, B4, '50°', BLUE),
            ...right(A4, B4, D4),
            side(A4, B4, '6', C4, 0.4),
            side(B4, C4, '10', A4, 0.4),
            side(e4[0], e4[1], '4', e4[2], 0.4),
          ],
          rows: [
            { t: '已知：∠A、∠B、∠C 與 AB、EF、BC', s: 0 },
            { t: '(1) ∠F＝∠B＝65°', s: 1, hl: [ang(e4[2], e4[1], e4[0], '', RED)] },
            { t: '∠H＝∠D＝360°－90°－65°－50°＝155°', s: 2, size: 14, hl: [ang(e4[2], e4[3], e4[0], '', VIOLET)] },
            { t: S`(2) ${OL('AB')}：${OL('EF')}＝${OL('BC')}：${OL('FG')}`, s: 3, hl: [hi(e4[1], e4[2], BLUE), hi(B4, C4, BLUE)] },
            { t: S`6：4＝10：${OL('FG')}，${OL('FG')}＝$\frac{20}{3}$`, s: 4 },
          ],
          captions: ['先看題目給了哪些角和邊', '∠F 是 ∠B 的對應角', '∠H 是 ∠D 的對應角，用四邊形內角和', '對應邊成比例', '列比例式求 FG'],
          top: 9.4,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'b-ex4-q',
          '例 4',
          [
            ['∠F＝？ 度', '65', '65'],
            ['∠H＝？ 度', '155', '360-90-65-50'],
            ['FG＝？', '20/3', 'Rational(40,6)'],
          ],
          '(1) ∠F＝∠B＝65°；∠H＝∠D＝360°－90°－65°－50°＝155°。(2) AB：EF＝BC：FG，6：4＝10：FG，6FG＝40，FG＝20/3。',
        ),
        notes: `課本 p.50 例 4，教用答案 ∠F＝65°、∠H＝155°、FG＝20/3。${WORKED}`,
      },
      {
        id: 'b-semi',
        phase: '半完成範例',
        eyebrow: '09 / 換你完成最後一步',
        title: '四邊形 ABCD∼四邊形 PQRS',
        body: 'AB＝9、PQ＝6、CD＝12。比例式已經列好，完成最後一步：RS＝？',
        source: srcSelf(50, '自編半完成範例，接例 4'),
        interactive: proof({
          figure: [
            poly(s1, fYELLOW),
            poly(s2, fORANGE),
            ...quadNames(s1, ['A', 'B', 'C', 'D']),
            ...quadNames(s2, ['P', 'Q', 'R', 'S'], '#b4541a'),
            side(s1[0], s1[1], '9', cen(s1), 0.35),
            side(s1[2], s1[3], '12', cen(s1), 0.4),
            side(s2[0], s2[1], '6', cen(s2), 0.35),
            side(s2[2], s2[3], '?', cen(s2), 0.35, RED),
          ],
          rows: [
            { t: S`${OL('AB')}：${OL('PQ')}＝${OL('CD')}：${OL('RS')}`, s: 0 },
            { t: S`9：6＝12：${OL('RS')}`, s: 0 },
            { t: S`${OL('RS')}＝？`, s: 0, color: RED },
            { t: S`9${OL('RS')}＝72，${OL('RS')}＝8`, s: 1 },
          ],
          captions: ['已寫好：依對應順序列出比例式。換你解出 RS', '答案'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('b-semi-q', 'RS＝？', [['RS＝？', '8', 'Rational(6*12,9)']], '9：6＝12：RS，內項乘積＝外項乘積，9RS＝72，RS＝8。'),
        notes: '半完成範例：比例式已列好，只留解比例式。下一頁隨堂要自己找對應。',
      },
      {
        id: 'b-ex4-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '例 4 隨堂：相似的五邊形',
        body: '先在課本上寫完再作答。左圖示範另一組：五邊形 ABCDE∼五邊形 PQRST，∠Q＝100°、AB＝3、ST÷DE＝1.6。',
        source: srcDemo(50),
        figures: [fig('ex4-practice', '課本 p.50 例 4 隨堂練習')],
        interactive: proof({
          figure: [
            poly(p1, fYELLOW),
            poly(p2, fORANGE),
            ...quadNames(p1, ['A', 'B', 'C', 'D', 'E'], INK, 0.35),
            ...quadNames(p2, ['P', 'Q', 'R', 'S', 'T'], '#b4541a'),
            side(p1[0], p1[1], '3', cen(p1), 0.35),
            ang(p2[2], p2[1], p2[0], '100°', RED),
          ],
          rows: [
            { t: '∠B＝∠Q＝100°', s: 0, hl: [ang(p1[2], p1[1], p1[0], '', RED)] },
            { t: S`${OL('PQ')}÷${OL('AB')}＝${OL('ST')}÷${OL('DE')}＝1.6`, s: 1, hl: [hi(p2[0], p2[1], BLUE), hi(p1[0], p1[1], BLUE)] },
            { t: S`${OL('PQ')}＝1.6×3＝4.8`, s: 2 },
          ],
          captions: ['對應角相等', '對應邊的比都相同', '求 PQ'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'b-ex4-practice-q',
          '課本 p.50 隨堂：∠R＝120°、AB＝8.5、ST÷DE＝2',
          [
            ['∠C＝？ 度', '120', '120'],
            ['PQ＝？', '17', '2*8.5'],
          ],
          '(1) ∠C 的對應角是 ∠R，∠C＝120°。(2) PQ÷AB＝ST÷DE＝2，PQ＝2×8.5＝17。',
        ),
        notes: `課本 p.50 隨堂，教用答案 (1) 120° (2) 17。${SOLO}`,
      },
      {
        id: 'b-error',
        phase: '錯誤分析',
        eyebrow: '11 / 找錯',
        title: '小華的 FG 對嗎？',
        body: '四邊形 ABCD∼四邊形 EFGH，AB＝8、EF＝6、BC＝12。小華求 FG 的寫法如右，找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(50, '自編錯誤分析'),
        interactive: proof({
          figure: [
            poly(w1, fYELLOW),
            poly(w2, fORANGE),
            ...quadNames(w1, ['A', 'B', 'C', 'D']),
            ...quadNames(w2, ['E', 'F', 'G', 'H'], '#b4541a'),
            side(w1[0], w1[1], '8', cen(w1), 0.35),
            side(w1[1], w1[2], '12', cen(w1), 0.4),
            side(w2[0], w2[1], '6', cen(w2), 0.35),
            side(w2[1], w2[2], '?', cen(w2), 0.4, RED),
          ],
          rows: [
            { t: '小華：', s: 0 },
            { t: S`① ${OL('AB')}：${OL('EF')}＝${OL('FG')}：${OL('BC')}`, s: 0 },
            { t: S`② 8：6＝${OL('FG')}：12`, s: 0 },
            { t: S`③ 6${OL('FG')}＝96，${OL('FG')}＝16`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小華的三行', '找出開始錯的那一行'],
          top: 9.2,
          gap: 1.7,
          size: 15,
        }),
        activity: canvas(
          'b-error-q',
          '小華從哪一行開始錯？寫出更正後的比例式、理由和 FG。',
          rubric(
            [crit('find', '找出錯誤', FIND), crit('fix', '更正', [[0, '沒有更正'], [1, '寫出更正的比例式，但沒有解出或解錯'], [2, '寫出更正的比例式並解出']])],
            '第①行錯：比例式兩邊的前項要都是 ABCD 的邊（或都是 EFGH 的邊），應為 AB：EF＝BC：FG，8：6＝12：FG，8FG＝72，FG＝9。檢查：EFGH 比較小，FG 應該比 BC 短。',
            [
              ['find', 0, '只寫「小華錯了」，或只重述題幹「AB＝8、EF＝6、BC＝12」'],
              ['find', 1, '只寫「第①行錯」'],
              ['find', 2, '「第①行錯，BC 和 FG 的位置寫反了，對應邊要同一個方向」'],
              ['fix', 0, '沒有寫更正，或只抄小華的比例式'],
              ['fix', 1, '寫出 AB：EF＝BC：FG，但沒有解出 FG'],
              ['fix', 2, '「8：6＝12：FG，FG＝9」，寫成 EF：AB＝FG：BC 也可以'],
            ],
          ),
        ),
        notes: `常見迷思：比例式前後項的對應亂掉。可以請學生用「小的圖形邊應該比較短」驗算。${ERR}`,
      },
      {
        id: 'b-exit',
        phase: '出場券',
        eyebrow: '12 / 出場券',
        title: '這兩個平行四邊形相似嗎？',
        body: '左圖兩個平行四邊形的邊長與一個角已標出。用今天學的判斷方法回答。',
        source: '對應課本 1-3 p.47–49（自編出場券）',
        interactive: (() => {
          const k = 1.4, A = pt(0.8, 2.5), B = polar(A, 3 * k, 0), D = polar(A, 2 * k, 60), C = pt(B[0] + D[0] - A[0], B[1] + D[1] - A[1]);
          const E = pt(7.4, 2.5), F = polar(E, 7.5 * k, 0), H = polar(E, 5 * k, 80), G = pt(F[0] + H[0] - E[0], F[1] + H[1] - E[1]);
          return {
            view: VIEW,
            shapes: [
              poly([A, B, C, D], fYELLOW),
              poly([E, F, G, H], fORANGE),
              ang(B, A, D, '60°', RED),
              ang(F, E, H, '80°', RED),
              side(A, B, '3', D),
              side(A, D, '2', B),
              side(E, F, '7.5', H),
              side(E, H, '5', F),
              ...names({ A: [A, -0.35, -0.2], B: [B, 0.35, -0.2], C: [C, 0.35, 0.2], D: [D, -0.3, 0.3] }),
              ...names({ E: [E, -0.35, -0.2], F: [F, 0.35, -0.2], G: [G, 0.35, 0.2], H: [H, -0.3, 0.3] }, { color: '#b4541a' }),
            ],
            caption: '平行四邊形 ABCD（AB＝3、AD＝2、∠A＝60°）與平行四邊形 EFGH（EF＝7.5、EH＝5、∠E＝80°）',
          };
        })(),
        activity: short(
          'b-exit-q',
          '平行四邊形 ABCD 和平行四邊形 EFGH 相似嗎？寫出判斷，並用圖上的數據檢查「對應邊」和「對應角」兩項條件，指出哪一項成立、哪一項沒有成立。',
          rubric(
            [
              crit('side', '檢查對應邊', [[0, '沒有用圖上的數據檢查對應邊'], [1, '算出對應邊的比，但沒有說是否成比例'], [2, '算出對應邊的比，並說出是否成比例']]),
              crit('judge', '檢查對應角並判斷', [[0, '沒有用角的數據說明，或判斷不對'], [1, '判斷對了，並用角的數據說明']]),
            ],
            '不相似。對應邊：7.5÷3＝2.5、5÷2＝2.5，平行四邊形對邊相等，四組對應邊的比都是 2.5，成比例；對應角：∠A＝60°、∠E＝80°，60°≠80°，不相等。對應角沒有成立，所以不相似。',
            [
              ['side', 0, '只抄題目「對應邊」，沒有用數據'],
              ['side', 1, '只寫「7.5÷3＝2.5」'],
              ['side', 2, '「7.5÷3＝2.5、5÷2＝2.5，對應邊成比例」'],
              ['judge', 0, '寫「相似，因為邊都成比例」，或只寫「不相似」'],
              ['judge', 1, '「60°≠80°，對應角不相等，所以不相似」'],
            ],
          ),
        ),
        notes: '出場券用新圖：定義頁已寫出兩項條件，所以出場券要學生拿數據檢查，不能照抄定義。',
      },
      reflect('b-reflect', '我能判斷兩個多邊形是否相似，並用相似求邊長與角度', '自編自評：對應課本 1-3 p.47–50 重點'),
    ],
  );
})();

/* ═════════════════════ 第 3 堂：AAA（AA）相似性質 ═════════════════════ */
const lessonC = (() => {
  // AAA 說明：△PQR，把 ∠A 疊在 ∠P 上，B、C 在 PQ、PR 上
  const tP = pt(4, 9.6), tQ = pt(0.7, 1.6), tR = pt(8.3, 1.9);
  const tB = lerp(tP, tQ, 0.45), tC = lerp(tP, tR, 0.45);
  // AA 與一組角：正三角形 vs 30°-60°-90°
  const eqA = pt(1.9, 8.8), eqB = pt(0.4, 6.2), eqC = pt(3.4, 6.2);
  // AA 正例：∠A＝70°、∠B＝60°（BC＝3）與放大 1.3 倍的 △PQR
  const g0 = { B: pt(0.4, 4.4), C: pt(3.6, 4.4) };
  const gA = meet(g0.B, polar(g0.B, 1, 60), g0.C, polar(g0.C, 1, 130)), gB = g0.B, gC = g0.C;
  const [gP, gQ, gR] = move([gA, gB, gC], 1.3, 3.9, 0, gB);
  const rtB = pt(5, 6.2), rtC = pt(8.3, 6.2), rtA = polar(rtB, 3.3 * Math.cos(rad(60)), 60);
  // 例 5：AD＝DE＝6、AE＝4、EC＝2（0.75 倍）
  const k5 = 0.75, A5 = pt(5.6, 9.5);
  const angDAE = (Math.acos((36 + 16 - 36) / 48) * 180) / Math.PI;
  const dir5 = 242, B5 = polar(A5, 9 * k5, dir5), C5 = polar(A5, 6 * k5, dir5 + angDAE), D5 = polar(A5, 6 * k5, dir5), E5 = polar(A5, 4 * k5, dir5 + angDAE);
  // 半完成：DE // BC，AD＝3、DB＝2、DE＝6
  const sB = pt(0.6, 2), sC = pt(9.0, 2), sA = polar(sB, 4.2, 62); // AB＝5（0.84 倍）、BC＝10
  const sD = lerp(sA, sB, 0.6), sE = lerp(sA, sC, 0.6);
  // 例 5 隨堂示範：AD＝4、AE＝5、EC＝3（AB＝10、AC＝8）
  const k6 = 0.72, A6 = pt(7.6, 8.8);
  const B6 = polar(A6, 10 * k6, 208), C6 = polar(A6, 8 * k6, 262);
  const D6 = polar(A6, 4 * k6, 208), E6 = polar(A6, 5 * k6, 262);
  // 交錯練習（自我評量 4）：長方形 AB＝6、AD＝8，AE ⊥ BD
  const k7 = 0.85, B7 = pt(0.8, 2.2), C7 = pt(0.8 + 8 * k7, 2.2), A7 = pt(0.8, 2.2 + 6 * k7), D7 = pt(0.8 + 8 * k7, 2.2 + 6 * k7);
  const E7 = pt(0.8 + 4.5 * k7, 2.2), F7 = meet(A7, E7, B7, D7);
  // 錯誤分析：∠B＝∠AED，AD＝4、AE＝6、EC＝4（AB＝15、AC＝10）
  const k8 = 0.5, A8 = pt(7.8, 9.4);
  const B8 = polar(A8, 15 * k8, 205), C8 = polar(A8, 10 * k8, 260);
  const D8 = polar(A8, 4 * k8, 205), E8 = polar(A8, 6 * k8, 260);
  return lesson(
    'g9-1-3c',
    3,
    '相似三角形的判別：角',
    '三角形要相似，一定要把邊和角都檢查完嗎？調整兩個角，觀察三組對應邊的比；說明為什麼「三組對應角相等」的兩個三角形會相似，再用平行線、共用角找出相似三角形求邊長。',
    ['能說明三組對應角相等的兩個三角形為什麼相似', '能用角判斷兩個三角形相似，並依對應順序寫出相似', '能利用相似三角形的對應邊成比例求邊長'],
    [
      {
        id: 'c-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起舊工具',
        title: '截比例線段、內角和、相似多邊形',
        body: '今天的說明會用到 1-2 的平行線截比例線段。先各做一題。',
        source: '對應課本 1-3 p.51（IRS 數字為自編）',
        activity: num(
          'c-retrieve-q',
          '先想起三件事',
          [
            ['△ABC 中 D、E 分別在 AB、AC 上，DE // BC，AD＝2、DB＝11、AE＝4，EC＝？', '22', '11*4/2'],
            ['三角形的兩個內角是 40°、75°，第三個內角＝？ 度', '65', '180-40-75'],
            ['△ABC∼△DEF（依對應順序），AB＝4、DE＝6、BC＝7，EF＝？', '21/2', 'Rational(6*7,4)'],
          ],
          '(1) AD：DB＝AE：EC，2：11＝4：EC，EC＝22。(2) 180°－40°－75°＝65°。(3) AB：DE＝BC：EF，4：6＝7：EF，4EF＝42，EF＝21/2。',
        ),
        notes: '第 (1) 題是 AAA 說明要用的平行線截比例線段（1-2）。',
      },
      {
        id: 'c-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '只知道兩組角相等，夠嗎？',
        body: '△ABC 和 △PQR 中，只知道 ∠A＝∠P、∠B＝∠Q，邊長都不知道。先猜：這兩個三角形一定相似嗎？',
        source: '對應課本 1-3 p.51–52（預測選項為自編）',
        activity: poll(
          'c-predict-q',
          '兩個三角形一定相似嗎？',
          [
            ['一定相似', true, '第三組角也相等（內角和 180°），三組角相等的三角形相似（課本 p.52）'],
            ['不一定，還要知道一組邊成比例', false, '不需要邊的條件'],
            ['不一定，還要知道 ∠C＝∠R', false, '∠C＝180°－∠A－∠B＝∠R，自動成立'],
            ['一定不相似', false, '例如兩個 60°、50°、70° 的三角形就相似'],
          ],
          '下一頁拖拖看：兩組角調成一樣，三組邊的比會怎樣？',
        ),
        notes: '先公布統計、不公布答案，保留疑問到下一頁的拖拉操作。',
      },
      {
        id: 'c-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '調兩個角，看三組邊的比',
        body: '調 △PQR 的 ∠Q、∠R 和 QR 的長，看右邊三個比值。什麼時候三個比值會一樣？',
        source: '對應課本 1-3 p.51–52（可操作的圖為自編）',
        interactive: X.aaExplore(),
        activity: manip(
          'c-explore-q',
          '調 ∠Q、∠R、QR，讓 △PQR 和 △ABC 相似（三個比值都相同），而且大小和 △ABC 不一樣，再按「送出我的操作」。',
          'q==60&&t==50&&s!=4',
          ['q', 't', 's'],
          '∠Q＝∠B＝60°、∠R＝∠C＝50° 時，∠P 自動是 70°，三個比值都等於 QR÷BC：△PQR 和 △ABC 相似，QR 不是 4 就是放大或縮小。',
        ),
        notes: '具體操作（CRA）。追問：只調對一個角時，三個比值一樣嗎？（不一樣）兩個角都對時，換 QR 的長，三個比值還一樣嗎？',
      },
      {
        id: 'c-aaa',
        phase: '圖式連結',
        eyebrow: '04 / 為什麼三組角相等就相似',
        title: '把 ∠A 疊到 ∠P 上',
        body: '∠A＝∠P、∠B＝∠Q、∠C＝∠R。把 △ABC 疊到 △PQR 上，按「下一步」看推理。',
        source: '對應課本 1-3 p.51 說明（IRS 為自編）',
        figures: [fig('aaa', '課本 p.51 AAA 相似性質的說明')],
        interactive: proof({
          figure: [
            poly([tP, tQ, tR], fORANGE),
            poly([tP, tB, tC], fYELLOW),
            ang(tB, tP, tC, '', TEAL),
            ang(tP, tQ, tR, '', RED),
            ang(tQ, tR, tP, '', BLUE),
            ang(tP, tB, tC, '', RED),
            ang(tB, tC, tP, '', BLUE),
            lab(tP, 'A (P)', 0, 0.45),
            ...names({ B: [tB, -0.4, 0], C: [tC, 0.4, 0], Q: [tQ, -0.35, -0.3], R: [tR, 0.35, -0.3] }),
          ],
          rows: [
            { t: '∠A 疊在 ∠P 上，B、C 落在 PQ、PR 上', s: 0, size: 14 },
            { t: S`∠ABC＝∠Q（同位角）⇒ ${PAR('BC', 'QR')}`, s: 1, hl: [hi(tB, tC, VIOLET), hi(tQ, tR, VIOLET)] },
            { t: S`${OL('AB')}：${OL('PQ')}＝${OL('AC')}：${OL('PR')}＝${OL('BC')}：${OL('QR')}`, s: 2, size: 14, hl: [hi(tP, tB, ORANGE), hi(tP, tQ, ORANGE, { width: 2.5 })] },
            { t: S`邊成比例、角相等 ⇒ ${SIM('ABC', 'PQR')}`, s: 3 },
          ],
          captions: ['疊合：∠A 和 ∠P 一樣大', '同位角相等，兩直線平行', '平行線截比例線段（1-2）', '對應邊成比例、對應角相等，所以相似'],
          top: 9.6,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'c-aaa-q',
          '疊合後的比例',
          [['疊合後，若 AB＝4、PQ＝6、AC＝5，PR＝？', '7.5', '6*5/4']],
          'BC // QR，AB：PQ＝AC：PR，4：6＝5：PR，4PR＝30，PR＝7.5。',
        ),
        notes: '課本 p.51 說明：用到 1-2 的「平行線截比例線段」。這叫 AAA 相似性質。',
      },
      {
        id: 'c-aa',
        phase: '圖式連結',
        eyebrow: '05 / 幾組角才夠？',
        title: '三組角、兩組角、一組角',
        body: '知道兩組角相等時，第三組角會怎樣？如果目前只知道一組角相等、其餘角度未知呢？按「下一步」看圖再回答。',
        source: '對應課本 1-3 p.52 說明與動動腦（題目同課本，改成單選）',
        interactive: proof({
          figure: [
            // 正例（第 0～2 步）：∠A＝∠P＝70°、∠B＝∠Q＝60°
            ...[[poly([gA, gB, gC], fYELLOW, { show: 'step<=2' })], [poly([gP, gQ, gR], fORANGE, { show: 'step<=2' })]].flat(),
            ang(gB, gA, gC, '70°', RED, { show: 'step<=2' }),
            ang(gQ, gP, gR, '70°', RED, { show: 'step<=2' }),
            ang(gC, gB, gA, '60°', BLUE, { show: 'step<=2' }),
            ang(gR, gQ, gP, '60°', BLUE, { show: 'step<=2' }),
            ...names({ A: [gA, 0, 0.4], B: [gB, -0.3, -0.3], C: [gC, 0.3, -0.3], P: [gP, 0, 0.4], Q: [gQ, -0.3, -0.3], R: [gR, 0.3, -0.3] }, { show: 'step<=2' }),
            // 反例（第 3 步）：正三角形 DEF 與直角三角形 KLM，只有 ∠E＝∠L＝60°
            poly([eqA, eqB, eqC], fYELLOW, { show: 'step>=3' }),
            poly([rtA, rtB, rtC], fORANGE, { show: 'step>=3' }),
            ang(eqC, eqB, eqA, '60°', RED, { show: 'step>=3' }),
            ang(rtC, rtB, rtA, '60°', RED, { show: 'step>=3' }),
            ...right(rtA, rtB, rtC, { show: 'step>=3' }),
            ...names({ D: [eqA, 0, 0.4], E: [eqB, -0.3, -0.3], F: [eqC, 0.3, -0.3], K: [rtA, 0, 0.4], L: [rtB, -0.3, -0.3], M: [rtC, 0.3, -0.3] }, { show: 'step>=3' }),
          ],
          rows: [
            { t: '∠A＝∠P、∠B＝∠Q', s: 0 },
            { t: '∠C＝180°－∠A－∠B＝∠R', s: 1 },
            { t: '三組角相等 ⇒ 相似（AA）', s: 2 },
            { t: '只知道 ∠E＝∠L＝60°：看左圖', s: 3, color: RED },
          ],
          captions: ['兩組角相等（左圖）', '用內角和推出第三組', '所以 AA 也能判別相似', '左圖換成：只知道一組角相等的兩個三角形'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: single(
          'c-aa-q',
          '動動腦：兩個三角形目前只知道一組對應角相等，其餘角度未知。它們一定相似嗎？',
          [
            ['不一定相似', true, '左圖的正三角形和 30°-60°-90° 三角形都有 60° 的角，但不相似'],
            ['一定相似', false, '左圖就是反例'],
            ['一定不相似', false, '其餘角度未知，也可能剛好都相等，例如兩個正三角形'],
            ['那組角是直角時一定相似', false, '兩個直角三角形的銳角可以不同，例如 30° 和 45°'],
          ],
          '目前只知道一組角相等、其餘角度未知時，另外兩組角可能不同（課本 p.52 動動腦：正三角形和只有一個 60° 角的三角形），所以不一定相似；至少要知道兩組角相等（AA）。如果已知恰好只有一組角相等（另外兩組確定不相等），那就一定不相似。',
        ),
        notes: '課本 p.52 動動腦，教用答案：否（正三角形與 △ADC 只有一組角相等）。Key point：AAA（AA）相似性質。',
      },
      {
        id: 'c-ex5',
        phase: '工作範例',
        eyebrow: '06 / 例 5 平行線',
        title: 'DE // BC，求 BC',
        body: '先自己算：DE // BC，AD＝DE＝6、AE＝4、EC＝2，BC＝？先找出哪兩個三角形相似、為什麼。',
        source: src(53),
        figures: [fig('ex5', '課本 p.53 例 5')],
        interactive: proof({
          figure: [
            poly([A5, B5, C5], fYELLOW),
            line(D5, E5),
            ...names({ A: [A5, 0, 0.4], B: [B5, -0.35, -0.2], C: [C5, 0.35, -0.2], D: [D5, -0.35, 0.1], E: [E5, 0.35, 0.1] }),
            side(A5, D5, '6', C5, 0.35),
            side(D5, E5, '6', A5, 0.35),
            side(A5, E5, '4', B5, 0.35),
            side(E5, C5, '2', B5, 0.35),
          ],
          rows: [
            { t: S`${PAR('DE', 'BC')} ⇒ ∠ADE＝∠ABC，∠AED＝∠ACB`, s: 0, size: 14, hl: [ang(A5, D5, E5, '', RED), ang(A5, B5, C5, '', RED), ang(D5, E5, A5, '', BLUE), ang(B5, C5, A5, '', BLUE)] },
            { t: S`${SIM('ADE', 'ABC')}（AA）`, s: 1 },
            { t: S`${OL('DE')}：${OL('BC')}＝${OL('AE')}：${OL('AC')}`, s: 2, hl: [hi(D5, E5, ORANGE), hi(B5, C5, ORANGE)] },
            { t: S`6：${OL('BC')}＝4：(4＋2)，4${OL('BC')}＝36`, s: 3 },
            { t: S`${OL('BC')}＝9`, s: 4 },
          ],
          captions: ['平行線的同位角相等', 'AA 相似', '對應邊成比例（AC＝AE＋EC）', '列比例式', '答案'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: num('c-ex5-q', '例 5(2)', [['BC＝？', '9', '6*6/4']], '△ADE∼△ABC（AA），DE：BC＝AE：AC，6：BC＝4：6，4BC＝36，BC＝9。'),
        notes: `課本 p.53 例 5，教用答案 (1) 相似（AA）(2) BC＝9。注意 AC＝4＋2，不是 2。${WORKED}`,
      },
      {
        id: 'c-semi',
        phase: '半完成範例',
        eyebrow: '07 / 換你完成最後一步',
        title: 'DE // BC，求 BC',
        body: 'DE // BC，AD＝3、DB＝2、DE＝6。前面的步驟已經寫好，完成最後一步：BC＝？',
        source: srcSelf(53, '自編半完成範例，接例 5'),
        interactive: proof({
          figure: [
            poly([sA, sB, sC], fYELLOW),
            line(sD, sE),
            ...names({ A: [sA, 0, 0.4], B: [sB, -0.35, -0.25], C: [sC, 0.35, -0.25], D: [sD, -0.4, 0.05], E: [sE, 0.35, 0.15] }),
            side(sA, sD, '3', sC, 0.35),
            side(sD, sB, '2', sC, 0.35),
            side(sD, sE, '6', sA, 0.3),
            side(sB, sC, '?', sA, 0.4, RED),
          ],
          rows: [
            { t: S`${SIM('ADE', 'ABC')}（AA）`, s: 0 },
            { t: S`${OL('AD')}：${OL('AB')}＝${OL('DE')}：${OL('BC')}`, s: 0 },
            { t: S`3：(3＋2)＝6：${OL('BC')}`, s: 0 },
            { t: S`${OL('BC')}＝？`, s: 0, color: RED },
            { t: S`3${OL('BC')}＝30，${OL('BC')}＝10`, s: 1 },
          ],
          captions: ['已寫好：相似、比例式、代入。換你解出 BC', '答案'],
          top: 9.2,
          gap: 1.6,
          size: 15,
        }),
        activity: num('c-semi-q', 'BC＝？', [['BC＝？', '10', '6*5/3']], '3：5＝6：BC，3BC＝30，BC＝10。'),
        notes: '半完成範例：只留解比例式。提醒 AB＝AD＋DB。',
      },
      {
        id: 'c-ex5-practice',
        phase: '隨堂練習',
        eyebrow: '08 / 隨堂練習',
        title: '例 5 隨堂：∠B＝∠AED',
        body: '先在課本上寫完再作答。注意 DE 不一定平行 BC。左圖示範另一組：AD＝4、AE＝5、EC＝3。',
        source: srcDemo(53),
        figures: [fig('ex5-practice', '課本 p.53 例 5 隨堂練習')],
        interactive: proof({
          figure: [
            poly([A6, B6, C6], fORANGE),
            line(D6, E6),
            ang(A6, B6, C6, '', RED),
            ang(D6, E6, A6, '', RED),
            ...names({ A: [A6, 0.3, 0.3], B: [B6, -0.35, -0.2], C: [C6, 0.2, -0.4], D: [D6, -0.3, 0.3], E: [E6, 0.4, 0] }),
            side(A6, D6, '4', C6, 0.35),
            side(A6, E6, '5', B6, 0.35),
            side(E6, C6, '3', B6, 0.35),
          ],
          rows: [
            { t: '找出相等的角', s: 0 },
            { t: S`∠A＝∠A，∠B＝∠AED ⇒ ${SIM('ABC', 'AED')}`, s: 1, size: 14 },
            { t: S`${OL('AB')}：${OL('AE')}＝${OL('AC')}：${OL('AD')}`, s: 2, hl: [hi(A6, B6, BLUE), hi(A6, E6, BLUE)] },
            { t: S`${OL('AB')}：5＝8：4，${OL('AB')}＝10`, s: 3 },
            { t: S`${OL('BD')}＝10－4＝6`, s: 4 },
          ],
          captions: ['先自己找：哪兩組角相等？', '共用角＋一組等角：AA', '依對應順序：B↔E、C↔D', '代入（AC＝5＋3）', '求 BD'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'c-ex5-practice-q',
          '課本 p.53 隨堂：AD＝2、AE＝4、EC＝3',
          [
            ['BD＝？', '12', '4*7/2-2'],
            ['（鷹架）AB＝？', '14', '4*7/2'],
          ],
          '△ABC∼△AED（AA），AB：AE＝AC：AD，AB：4＝7：2，2AB＝28，AB＝14；BD＝14－2＝12。',
        ),
        notes: `課本 p.53 隨堂，教用答案 (1) 相似（AA）(2) BD＝12。IRS 把 (2) 拆成先求 AB、再求 BD。${SOLO}`,
      },
      {
        id: 'c-mix',
        phase: '交錯練習',
        eyebrow: '09 / 交錯練習',
        title: '長方形裡的相似三角形',
        body: '長方形 ABCD 中，E 在 BC 上，AE ⊥ BD。AB＝6、AD＝8。先找出 ∠1＝∠3 的理由，再求 BE。',
        source: '對應課本 1-3 p.61 自我評量 4（題目同課本）',
        interactive: proof({
          figure: [
            poly([A7, B7, C7, D7], fYELLOW),
            line(B7, D7),
            line(A7, E7),
            ...right(F7, A7, D7),
            ...right(B7, C7, A7),
            ang(B7, A7, E7, '1', RED),
            ang(E7, A7, D7, '2', TEAL),
            ang(B7, D7, A7, '3', RED),
            ...names({ A: [A7, -0.3, 0.3], B: [B7, -0.3, -0.3], C: [C7, 0.3, -0.3], D: [D7, 0.3, 0.3], E: [E7, 0, -0.4], F: [F7, 0.3, -0.25] }),
            side(A7, B7, '6', C7, 0.35),
            side(A7, D7, '8', B7, 0.35),
          ],
          rows: [
            { t: '∠1＋∠2＝90°，∠2＋∠3＝90°', s: 0 },
            { t: '⇒ ∠1＝∠3', s: 1 },
            { t: S`∠ABE＝∠DAB＝90° ⇒ ${SIM('ABE', 'DAB')}`, s: 2, size: 14 },
            { t: S`${OL('AB')}：${OL('DA')}＝${OL('BE')}：${OL('AB')}，求 ${OL('BE')}`, s: 3 },
          ],
          captions: ['長方形的角是 90°；△AFD 中 ∠2＋∠3＝90°', '同角的餘角相等', '再加一組直角：AA', '依對應順序列比例式'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('c-mix-q', '自我評量 4(2)', [['BE＝？', '9/2', 'Rational(36,8)']], '△ABE∼△DAB（AA），AB：DA＝BE：AB，6：8＝BE：6，8BE＝36，BE＝9/2。'),
        notes: '課本 p.61 自我評量 4，教用答案 (1) 相似（AA）(2) BE＝9/2。重點：同角的餘角相等也是找等角的方法。',
      },
      {
        id: 'c-error',
        phase: '錯誤分析',
        eyebrow: '10 / 找錯',
        title: '小安的 BD 對嗎？',
        body: '△ABC 中 D、E 在 AB、AC 上，∠B＝∠AED，AD＝4、AE＝6、EC＝4。小安的寫法如右，找出錯在哪一行，寫出更正和理由。',
        source: srcSelf(53, '自編錯誤分析'),
        interactive: proof({
          figure: [
            poly([A8, B8, C8], fYELLOW),
            line(D8, E8),
            ang(A8, B8, C8, '', RED),
            ang(D8, E8, A8, '', RED),
            ...names({ A: [A8, 0.3, 0.3], B: [B8, -0.35, -0.2], C: [C8, 0.2, -0.4], D: [D8, -0.3, 0.3], E: [E8, 0.4, 0] }),
            side(A8, D8, '4', C8, 0.35),
            side(A8, E8, '6', B8, 0.35),
            side(E8, C8, '4', B8, 0.35),
          ],
          rows: [
            { t: '小安：', s: 0 },
            { t: S`① ${SIM('ADE', 'ABC')}（AA）`, s: 0 },
            { t: S`② ${OL('AD')}：${OL('AB')}＝${OL('AE')}：${OL('AC')}`, s: 0 },
            { t: S`③ 4：${OL('AB')}＝6：10，${OL('AB')}＝$\frac{20}{3}$`, s: 0 },
            { t: S`④ ${OL('BD')}＝$\frac{20}{3}$－4＝$\frac{8}{3}$`, s: 0 },
            { t: '哪一行開始錯？', s: 1, color: RED },
          ],
          captions: ['小安的四行', '找出開始錯的那一行'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: canvas(
          'c-error-q',
          '小安從哪一行開始錯？寫出更正後的相似、比例式、理由，以及 BD。',
          rubric(
            [crit('find', '找出錯誤', FIND), crit('fix', '更正', [[0, '沒有更正'], [1, '寫出更正的相似式，但比例式或計算沒有完成'], [2, '寫出更正的相似式、比例式，並算出 BD']])],
            '第①行錯：等角是 ∠B＝∠AED，對應頂點是 A↔A、B↔E、C↔D，應寫 △ABC∼△AED（或 △AED∼△ABC）。AB：AE＝AC：AD，AB：6＝10：4，AB＝15，BD＝15－4＝11。小安把 DE 當成平行 BC。',
            [
              ['find', 0, '只寫「小安錯了」，或只重述題幹「∠B＝∠AED」'],
              ['find', 1, '只寫「第①行錯」'],
              ['find', 2, '「第①行錯，B 要對應 E，不是對應 D」'],
              ['fix', 0, '沒有寫更正，或只抄小安的比例式'],
              ['fix', 1, '寫出 △ABC∼△AED，但沒有算出 BD'],
              ['fix', 2, '「△ABC∼△AED，AB：6＝10：4，AB＝15，BD＝11」'],
            ],
          ),
        ),
        notes: `常見迷思：看到 D、E 在兩邊上就當成 DE // BC，對應頂點寫錯。請學生先標出等角，再寫相似。${ERR}`,
      },
      {
        id: 'c-exit',
        phase: '出場券',
        eyebrow: '11 / 出場券',
        title: '用角判斷相似：要幾組？',
        body: '用今天學的方法，自己算出需要的角，再回答。',
        source: '對應課本 1-3 p.52 Key point（自編出場券）',
        activity: short(
          'c-exit-q',
          '(1) △ABC 中 ∠A＝50°、∠B＝75°；△DEF 中 ∠D＝75°、∠F＝55°。這兩個三角形相似嗎？寫出判斷、對應頂點和理由。(2) △PQR 的 ∠P＝40°，△XYZ 的 ∠X＝40°，其餘角度未知。它們一定相似嗎？寫出判斷，並寫出兩個三角形可能的三個內角來說明。',
          rubric(
            [
              crit('two', '第 (1) 題', [[0, '只有結論，或只重述題幹'], [1, '交代至少一個有效的推理步驟'], [2, '算出需要的角，寫出對應頂點，並說明相似的依據']]),
              crit('one', '第 (2) 題', [[0, '判斷不對、沒有用內角說明，或舉出的兩個三角形內角組合相同'], [1, '判斷對了，寫出內角組合不同的兩個三角形，但沒有檢查內角和，或沒有比較兩組內角'], [2, '判斷對了，寫出內角組合不同的兩個三角形，檢查內角和，並比較兩組內角']]),
            ],
            '(1) ∠C＝180°－50°－75°＝55°，所以 ∠B＝∠D＝75°、∠C＝∠F＝55°，兩組對應角相等，AA 相似，△ABC∼△EDF（A↔E、B↔D、C↔F；也可算 ∠E＝180°－75°－55°＝50°＝∠A）。(2) 不一定相似。例如 △PQR 的內角是 40°、60°、80°，△XYZ 的內角是 40°、70°、70°：40°＋60°＋80°＝180°、40°＋70°＋70°＝180°，都是三角形；但 60°、80° 和 70°、70° 不能配成相等的角，所以不相似。',
            [
              ['two', 0, '只寫「相似」，或只抄題目「∠A＝50°、∠B＝75°」'],
              ['two', 1, '只寫「∠C＝180°－50°－75°＝55°」，沒有判斷'],
              ['two', 2, '「∠C＝180°－50°－75°＝55°＝∠F，∠B＝∠D＝75°，AA 相似，△ABC∼△EDF」'],
              ['one', 0, '寫「一定相似，因為都有 40°」，或只寫「不一定相似」，或舉「兩個都是 40°、70°、70°」（這兩個三角形相似，不是例子）'],
              ['one', 1, '「不一定，∠Q＝60°、∠R＝80°，∠Y＝∠Z＝70°」，沒有檢查內角和，也沒有比較兩組內角'],
              ['one', 2, '「不一定，∠Q＝60°、∠R＝80°，∠Y＝∠Z＝70°，40°＋60°＋80°＝180°、40°＋70°＋70°＝180°，60°≠70°，所以不相似」'],
            ],
          ),
        ),
      },
      reflect('c-reflect', '我能用角判斷兩個三角形是否相似，並列比例式求邊長', '自編自評：對應課本 1-3 p.51–53 重點'),
    ],
  );
})();

/* ═════════════════════ 第 4 堂：SAS、SSS 相似性質 ═════════════════════ */
const lessonD = (() => {
  // SAS 說明（疊合）
  const tP = pt(4.2, 9.6), tQ = pt(1, 1.8), tR = pt(7.6, 1.8);
  const tB = lerp(tP, tQ, 0.4), tC = lerp(tP, tR, 0.4);
  // 例 6 剪刀：AB＝BE＝10、CB＝BD＝5、CD＝3 ⇒ ∠ABE ≈ 34.92°
  const phi = (2 * Math.asin(0.3) * 180) / Math.PI, k6 = 0.42, B6 = pt(6.2, 5.6);
  const A6 = polar(B6, 10 * k6, 180 - phi / 2), E6 = polar(B6, 10 * k6, 180 + phi / 2);
  const C6 = polar(B6, 5 * k6, -phi / 2), D6 = polar(B6, 5 * k6, phi / 2);
  // 半完成：∠A 共用，AD＝6、DB＝4、AE＝5、EC＝7、DE＝4
  const angA = (Math.acos(45 / 60) * 180) / Math.PI, ks = 0.62, As = pt(7.8, 9.4);
  const Bs = polar(As, 10 * ks, 200), Cs = polar(As, 12 * ks, 200 + angA), Ds = polar(As, 6 * ks, 200), Es = polar(As, 5 * ks, 200 + angA);
  // 例 6 隨堂示範：AC＝5、BC＝4、AB＝6、CD＝10、CE＝8
  const angC = (Math.acos((25 + 16 - 36) / 40) * 180) / Math.PI, kd = 0.27, Cd = pt(4.4, 6.2);
  const Ad = polar(Cd, 5 * kd, 150), Bd = polar(Cd, 4 * kd, 150 - angC), Ed = polar(Cd, 16 * kd, 330), Dd = polar(Cd, 20 * kd, 330 - angC);
  // SSS 說明：O、△ABC、縮放 2 倍、△PQR（和 △A₁B₁C₁ 全等）
  const sO = pt(0.4, 7.4), sA = pt(2.1, 8.7), sB = pt(1.8, 6.4), sC = pt(2.9, 6.9);
  const [sA1, sB1, sC1] = [sA, sB, sC].map((p) => scl(sO, p, 2));
  const [sP, sQ, sR] = [sA1, sB1, sC1].map((p) => pt(p[0] + 4, p[1] - 4.6));
  // 例 7：AB＝3、BC＝12、CD＝10、AD＝5、BD＝6（0.62 倍）
  const k7 = 0.62, B7 = pt(1.2, 3);
  const C7 = polar(B7, 12 * k7, 0);
  const xD = (36 - 100 + 144) / 24, D7 = pt(B7[0] + xD * k7, B7[1] + Math.sqrt(36 - xD * xD) * k7);
  const dBD = (Math.atan2(D7[1] - B7[1], D7[0] - B7[0]) * 180) / Math.PI;
  const angABD = (Math.acos((9 + 36 - 25) / 36) * 180) / Math.PI;
  const A7 = polar(B7, 3 * k7, dBD + angABD);
  // 例 7 隨堂示範：3、4、6 與 6、8、12、5、6、8
  const T0 = triSides(pt(0.6, 7.0), 6, 4, 3, 0.4), T1 = triSides(pt(4.0, 7.0), 12, 8, 6, 0.4), T2 = triSides(pt(1.6, 2.2), 8, 6, 5, 0.4); // 同一把尺
  // 錯誤分析（挑錯題）：AC＝10、∠A＝80°、∠B＝70°
  const fA = pt(0.6, 2.2), fC = polar(fA, 7.5, 0), fB = meet(fA, polar(fA, 1, 80), fC, polar(fC, 1, 150));
  return lesson(
    'g9-1-3d',
    4,
    'SAS 與 SSS 相似性質',
    '用「邊的比」來判別相似三角形：調整一個角與兩邊，觀察第三組邊的比；說明 SAS、SSS 相似性質，用剪刀、四邊形的例題求邊長與對應角，最後整理三種判別方法與自我檢核。',
    ['能說明 SAS、SSS 相似性質', '能選用 AA、SAS、SSS 判別兩個三角形相似，並寫出對應頂點', '能利用相似三角形求邊長與對應角'],
    [
      {
        id: 'd-retrieve',
        phase: '提取練習',
        eyebrow: '01 / 先想起上一堂',
        title: '比值、相似求邊、平行線',
        body: '今天要比較「邊的比」。先各做一題。',
        source: '對應課本 1-3 p.53–55（IRS 數字為自編）',
        activity: num(
          'd-retrieve-q',
          '先想起三件事',
          [
            ['15：10 的比值＝？', '3/2', 'Rational(15,10)'],
            ['△ABC∼△DEF（依對應順序），AB＝4、DE＝6、BC＝9，EF＝？', '27/2', 'Rational(6*9,4)'],
            ['△ABC 中 DE // BC，D、E 在 AB、AC 上，AD＝4、AB＝10、DE＝6，BC＝？', '15', '6*10/4'],
          ],
          '(1) 15÷10＝3/2。(2) 4：6＝9：EF，4EF＝54，EF＝27/2。(3) △ADE∼△ABC（AA），AD：AB＝DE：BC，4：10＝6：BC，BC＝15。',
        ),
        notes: '第 (3) 題是上一堂的 AA；SAS 的說明也會用到「比例 ⇒ 平行」。',
      },
      {
        id: 'd-predict',
        phase: '預測',
        eyebrow: '02 / 先猜',
        title: '一組角＋兩組邊成比例，就相似？',
        body: '△ABC 與 △DEF 中，∠A＝∠D，AB：DE＝BC：EF。先猜：這兩個三角形一定相似嗎？',
        source: '對應課本 1-3 p.55 動動腦（題目同課本，改成單選）',
        figures: [fig('think-sas', '課本 p.55 動動腦')],
        activity: poll(
          'd-predict-q',
          '兩個三角形一定相似嗎？',
          [
            ['不一定相似', true, '∠A 不是 AB、BC 的夾角（夾角是 ∠B），課本 p.55 有不相似的例子'],
            ['一定相似', false, '同一個 ∠A、同樣的邊長比，可以畫出兩種不同形狀的三角形'],
            ['一定不相似', false, '兩個全等的三角形也滿足這些條件，而且相似'],
            ['只有 AB＝DE 時才相似', false, 'AB＝DE、BC＝EF、∠A＝∠D 時也可能畫出兩個不同的三角形'],
          ],
          '注意 ∠A 夾在 AB 和 AC 之間，不在 AB、BC 之間。下一頁拖拖看：角要在哪裡，第三邊的比才會跟著相同？',
        ),
        notes: '先公布統計，再討論課本 p.55 動動腦的圖（教用答案：不一定）。很多學生會想到 SAS 全等，提醒「角要是兩邊的夾角」。',
      },
      {
        id: 'd-explore',
        phase: '具體操作',
        eyebrow: '03 / 拖拖看',
        title: '調夾角和兩邊，看第三邊的比',
        body: '調 △PQR 的 ∠P、PQ、PR。看右邊三個比值，第三組 QR÷BC 什麼時候和另外兩組一樣？',
        source: '對應課本 1-3 p.54（可操作的圖為自編）',
        interactive: X.sasExplore(),
        activity: manip(
          'd-explore-q',
          '調 ∠P、PQ、PR，讓三個比值都相同，而且 △PQR 和 △ABC 大小不一樣，再按「送出我的操作」。',
          'p==60&&2*u==3*w&&u!=3',
          ['p', 'u', 'w'],
          '∠P＝∠A＝60°，而且 PQ÷AB＝PR÷AC（例如 PQ＝6、PR＝4）時，QR÷BC 也一樣，兩個三角形相似。∠P 換成別的角度，第三個比值就不同。',
        ),
        notes: '具體操作（CRA）。追問：兩個比值一樣、但 ∠P 不是 60° 時，第三個比值一樣嗎？∠P 是 60°、但兩個比值不一樣呢？',
      },
      {
        id: 'd-sas',
        phase: '圖式連結',
        eyebrow: '04 / SAS 相似性質',
        title: '夾角相等、夾邊成比例',
        body: '∠A＝∠P，AB：PQ＝AC：PR。把 △ABC 疊到 △PQR 上，按「下一步」看推理。',
        source: '對應課本 1-3 p.54 說明（IRS 為自編）',
        figures: [fig('sas-key', '課本 p.54 Key point SAS 相似性質')],
        interactive: proof({
          figure: [
            poly([tP, tQ, tR], fORANGE),
            poly([tP, tB, tC], fYELLOW),
            ang(tB, tP, tC, '', TEAL),
            hi(tP, tQ, RED, { width: 3 }),
            hi(tP, tR, BLUE, { width: 3 }),
            lab(tP, 'A (P)', 0, 0.45),
            ...names({ B: [tB, -0.4, 0], C: [tC, 0.4, 0], Q: [tQ, -0.35, -0.3], R: [tR, 0.35, -0.3] }),
          ],
          rows: [
            { t: '∠A 疊在 ∠P 上，B、C 落在 PQ、PR 上', s: 0, size: 14 },
            { t: S`${OL('AB')}：${OL('PQ')}＝${OL('AC')}：${OL('PR')} ⇒ ${PAR('BC', 'QR')}`, s: 1, size: 14, hl: [hi(tB, tC, VIOLET), hi(tQ, tR, VIOLET)] },
            { t: '∠ABC＝∠Q，∠ACB＝∠R（同位角）', s: 2, hl: [ang(tP, tB, tC, '', RED), ang(tP, tQ, tR, '', RED)] },
            { t: S`三組角相等 ⇒ ${SIM('ABC', 'PQR')}`, s: 3 },
          ],
          captions: ['疊合：夾角一樣大', '截出成比例的線段，兩直線平行（1-2）', '平行線的同位角相等', '由 AAA 相似性質，得到相似'],
          top: 9.6,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'd-sas-q',
          'SAS 相似',
          [['∠A＝∠P，AB＝6、AC＝7、PQ＝9。PR＝？ 時，△ABC∼△PQR（SAS）', '21/2', 'Rational(9*7,6)']],
          '夾 ∠A 的兩邊要和夾 ∠P 的兩邊成比例：AB：PQ＝AC：PR，6：9＝7：PR，6PR＝63，PR＝21/2。',
        ),
        notes: '課本 p.54：SAS 相似性質＝一組對應角相等，而且夾這個角的兩組對應邊成比例。',
      },
      {
        id: 'd-ex6',
        phase: '工作範例',
        eyebrow: '05 / 例 6 剪刀',
        title: '對頂角＋夾邊成比例',
        body: '先自己算：AC、ED 交於 B，AB＝BE＝10、CB＝BD＝5、CD＝3，AE＝？先說出哪兩個三角形相似、為什麼。',
        source: src(55),
        figures: [fig('ex6', '課本 p.55 例 6')],
        interactive: proof({
          figure: [
            poly([A6, B6, E6], fYELLOW),
            poly([C6, B6, D6], fORANGE),
            line(A6, E6, { dash: true, color: '#6b7394' }),
            line(C6, D6, { dash: true, color: '#6b7394' }),
            ...names({ A: [A6, -0.35, 0.1], E: [E6, -0.35, -0.1], B: [B6, 0, -0.45], C: [C6, 0.35, -0.15], D: [D6, 0.35, 0.15] }),
            side(A6, B6, '10', E6, 0.35),
            side(B6, E6, '10', A6, 0.35),
            side(B6, C6, '5', D6, 0.3),
            side(B6, D6, '5', C6, 0.3),
            side(C6, D6, '3', B6, 0.3),
          ],
          rows: [
            { t: S`${OL('AB')}：${OL('CB')}＝${OL('BE')}：${OL('BD')}＝2：1`, s: 0, hl: [hi(A6, B6, BLUE), hi(C6, B6, BLUE), hi(B6, E6, RED), hi(B6, D6, RED)] },
            { t: '∠ABE＝∠CBD（對頂角）', s: 1, hl: [ang(A6, B6, E6, '', TEAL), ang(C6, B6, D6, '', TEAL)] },
            { t: S`${SIM('ABE', 'CBD')}（SAS）`, s: 2 },
            { t: S`${OL('AB')}：${OL('CB')}＝${OL('AE')}：${OL('CD')}，10：5＝${OL('AE')}：3`, s: 3, size: 14 },
            { t: S`${OL('AE')}＝6`, s: 4 },
          ],
          captions: ['夾邊成比例', '夾角是對頂角', 'SAS 相似', '對應邊成比例', '答案'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: num('d-ex6-q', '例 6(2)', [['AE＝？', '6', '10*3/5']], '△ABE∼△CBD（SAS），AB：CB＝AE：CD，10：5＝AE：3，5AE＝30，AE＝6。'),
        notes: `課本 p.55 例 6，教用答案 (1) 相似（SAS）(2) AE＝6。${WORKED}`,
      },
      {
        id: 'd-semi',
        phase: '半完成範例',
        eyebrow: '06 / 換你完成最後一步',
        title: '共用角＋夾邊成比例',
        body: 'D、E 在 AB、AC 上，AD＝6、DB＝4、AE＝5、EC＝7、DE＝4。前面的步驟已經寫好，完成最後一步：BC＝？',
        source: srcSelf(55, '自編半完成範例，接例 6'),
        interactive: proof({
          figure: [
            poly([As, Bs, Cs], fYELLOW),
            line(Ds, Es),
            ...names({ A: [As, 0.3, 0.3], B: [Bs, -0.35, -0.2], C: [Cs, 0.35, -0.3], D: [Ds, -0.25, 0.35], E: [Es, 0.4, 0] }),
            side(As, Ds, '6', Cs, 0.35),
            side(Ds, Bs, '4', Cs, 0.35),
            side(As, Es, '5', Bs, 0.35),
            side(Es, Cs, '7', Bs, 0.35),
            side(Ds, Es, '4', As, 0.3),
            side(Bs, Cs, '?', As, 0.4, RED),
          ],
          rows: [
            { t: S`${OL('AB')}：${OL('AE')}＝10：5＝2：1`, s: 0 },
            { t: S`${OL('AC')}：${OL('AD')}＝12：6＝2：1`, s: 0 },
            { t: S`∠A＝∠A ⇒ ${SIM('ABC', 'AED')}（SAS）`, s: 0 },
            { t: S`${OL('BC')}：${OL('ED')}＝2：1，${OL('BC')}＝？`, s: 0, color: RED },
            { t: S`${OL('BC')}＝8`, s: 1 },
          ],
          captions: ['已寫好：兩組夾邊成比例、共用角、SAS。換你算 BC', '答案'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: num('d-semi-q', 'BC＝？', [['BC＝？', '8', '2*4']], '△ABC∼△AED（SAS），BC：ED＝2：1，BC＝2×4＝8。'),
        notes: '半完成範例：對應是 B↔E、C↔D（AB 對 AE、AC 對 AD），不是 DE // BC 的情況。',
      },
      {
        id: 'd-ex6-practice',
        phase: '隨堂練習',
        eyebrow: '07 / 隨堂練習',
        title: '例 6 隨堂：AE、BD 交於 C',
        body: '先在課本上寫完再作答。左圖示範另一組：AC＝5、BC＝4、AB＝6、CD＝20、CE＝16。',
        source: srcDemo(55),
        figures: [fig('ex6-practice', '課本 p.55 例 6 隨堂練習')],
        interactive: proof({
          figure: [
            poly([Ad, Bd, Cd], fYELLOW),
            poly([Dd, Ed, Cd], fORANGE),
            ...names({ A: [Ad, -0.3, 0.25], B: [Bd, 0.35, 0.1], C: [Cd, -0.15, 0.45], D: [Dd, -0.35, -0.1], E: [Ed, 0.35, -0.15] }),
            side(Ad, Cd, '5', Bd, 0.3),
            side(Bd, Cd, '4', Ad, 0.3),
            side(Ad, Bd, '6', Cd, 0.3),
            side(Cd, Dd, '20', Ed, 0.35),
            side(Cd, Ed, '16', Dd, 0.35),
          ],
          rows: [
            { t: S`${OL('AC')}：${OL('DC')}＝${OL('BC')}：${OL('EC')}＝1：4`, s: 0 },
            { t: S`∠ACB＝∠DCE（對頂角）⇒ ${SIM('ABC', 'DEC')}（SAS）`, s: 1, size: 14 },
            { t: S`${OL('AB')}：${OL('DE')}＝1：4，${OL('DE')}＝24`, s: 2 },
          ],
          captions: ['夾邊成比例', '對頂角，SAS', '對應邊成比例'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: num('d-ex6-practice-q', '課本 p.55 隨堂：AB＝7、BC＝3、AC＝5、CD＝10、CE＝6', [['DE＝？', '14', '7*2']], 'AC：DC＝5：10＝1：2，BC：EC＝3：6＝1：2，又 ∠1＝∠2（對頂角），△ABC∼△DEC（SAS），所以 AB：DE＝1：2，DE＝2×7＝14。'),
        notes: `課本 p.55 隨堂，教用答案 (1) 相似（SAS）(2) DE＝14。${SOLO}`,
      },
      {
        id: 'd-sss',
        phase: '圖式連結',
        eyebrow: '08 / SSS 相似性質',
        title: '三組邊成比例',
        body: 'PQ÷AB＝PR÷AC＝QR÷BC＝r。先把 △ABC 縮放 r 倍，再和 △PQR 比。按「下一步」看推理。',
        source: '對應課本 1-3 p.56 說明（IRS 為自編）',
        interactive: proof({
          figure: [
            ...[sA1, sB1, sC1].map((p) => G.seg(sO, p, { color: '#c0c6d8', width: 1, dash: true })),
            poly([sA, sB, sC], fYELLOW),
            poly([sA1, sB1, sC1], 'rgba(120,190,120,.3)'),
            poly([sP, sQ, sR], fORANGE),
            dot(sO),
            ...names({ O: [sO, -0.3, 0], A: [sA, 0, 0.35], B: [sB, -0.3, -0.25], C: [sC, 0.3, -0.2] }),
            ...names({ 'A₁': [sA1, 0.1, 0.4], 'B₁': [sB1, -0.4, -0.2], 'C₁': [sC1, 0.45, -0.1] }, { color: '#16824f' }),
            ...names({ P: [sP, 0, 0.4], Q: [sQ, -0.35, -0.2], R: [sR, 0.35, -0.2] }, { color: '#b4541a' }),
          ],
          rows: [
            { t: S`$\frac{PQ}{AB}=\frac{PR}{AC}=\frac{QR}{BC}=r$`, s: 0 },
            { t: '① △ABC 縮放 r 倍得 △A₁B₁C₁：角不變', s: 1, size: 14 },
            { t: '② 三邊都相等 ⇒ △A₁B₁C₁ ≅ △PQR（SSS 全等）', s: 2, size: 14 },
            { t: S`對應角都相等 ⇒ ${SIM('ABC', 'PQR')}`, s: 3 },
          ],
          captions: ['三組邊的比都相同', '縮放後對應角相等', 'A₁B₁＝r×AB＝PQ，其餘同理', '由 AAA 相似性質'],
          top: 9.6,
          gap: 1.8,
          size: 15,
        }),
        activity: num(
          'd-sss-q',
          'SSS 相似',
          [['△ABC 三邊是 4、5、7。△PQR 和它相似（SSS），最短邊是 10，最長邊＝？', '35/2', 'Rational(7*10,4)']],
          '三組對應邊的比都相同：r＝10÷4＝2.5，最長邊＝7×2.5＝17.5（35/2）。',
        ),
        notes: '課本 p.56 說明（用到縮放與 SSS 全等）。動動腦：只有兩組邊成比例不一定相似（例如正三角形與等腰直角三角形），可口頭討論。',
      },
      {
        id: 'd-ex7',
        phase: '工作範例',
        eyebrow: '09 / 例 7 四邊形裡的兩個三角形',
        title: '△ABD 與 △DBC',
        body: 'AB＝3、BC＝12、CD＝10、AD＝5、BD＝6。先自己檢查三組邊的比，再回答：∠A 和 △DBC 中哪一個角相等？',
        source: '對應課本 1-3 p.57 例 7（題目同課本，(2) 改成單選）',
        figures: [fig('ex7', '課本 p.57 例 7')],
        interactive: proof({
          figure: [
            poly([A7, B7, D7], fYELLOW),
            poly([D7, B7, C7], fORANGE),
            ...names({ A: [A7, -0.35, 0.1], B: [B7, -0.2, -0.4], C: [C7, 0.35, -0.2], D: [D7, 0.1, 0.4] }),
            side(A7, B7, '3', D7, 0.3),
            side(A7, D7, '5', B7, 0.3),
            side(B7, D7, '6', A7, 0.3),
            side(D7, C7, '10', B7, 0.35),
            side(B7, C7, '12', D7, 0.4),
          ],
          rows: [
            { t: S`${OL('AB')}：${OL('DB')}＝3：6＝1：2`, s: 0, hl: [hi(A7, B7, BLUE), hi(D7, B7, BLUE)] },
            { t: S`${OL('AD')}：${OL('DC')}＝5：10＝1：2`, s: 1, hl: [hi(A7, D7, RED), hi(D7, C7, RED)] },
            { t: S`${OL('BD')}：${OL('BC')}＝6：12＝1：2`, s: 2, hl: [hi(B7, D7, TEAL), hi(B7, C7, TEAL)] },
            { t: S`${SIM('ABD', 'DBC')}（SSS），∠A＝∠BDC`, s: 3, hl: [ang(B7, A7, D7, '', VIOLET), ang(B7, D7, C7, '', VIOLET)] },
          ],
          captions: ['最短邊對最短邊', '最長邊對最長邊', '中間對中間', 'SSS 相似，依對應順序找對應角'],
          top: 9.4,
          gap: 1.8,
          size: 15,
        }),
        activity: single(
          'd-ex7-q',
          '例 7(2)：∠A 和 △DBC 中哪一個內角相等？',
          [
            ['∠BDC', true, '△ABD∼△DBC，A↔D、B↔B、D↔C，∠A 對 ∠BDC'],
            ['∠DBC', false, '∠DBC 對應的是 ∠ABD'],
            ['∠BCD', false, '∠BCD 對應的是 ∠ADB'],
            ['三個都不相等', false, '兩個三角形相似，對應角相等，一定有一個相等'],
          ],
          '三組邊的比都是 1：2，△ABD∼△DBC（SSS）。依對應順序 A↔D，∠A＝∠BDC。',
        ),
        notes: `課本 p.57 例 7，教用答案 (1) 相似（SSS）(2) ∠A＝∠BDC。先把兩個三角形的邊由小到大排，就找得到對應。${WORKED}`,
      },
      {
        id: 'd-ex7-practice',
        phase: '隨堂練習',
        eyebrow: '10 / 隨堂練習',
        title: '例 7 隨堂：哪些三角形相似？',
        body: '先在課本上寫完再作答。左圖示範另一組：三邊 3、4、6 的三角形，和 6、8、12、5、6、8 比一比。',
        source: '對應課本 1-3 p.57 隨堂（題目同課本，選出所有答案無法數值化，改成複選；左圖的示範數字為自編）',
        figures: [fig('ex7-practice', '課本 p.57 例 7 隨堂練習'), fig('sss-key', '課本 p.57 Key point SSS 相似性質')],
        interactive: proof({
          figure: [
            poly([T0.A, T0.B, T0.C], fYELLOW),
            poly([T1.A, T1.B, T1.C], fORANGE),
            poly([T2.A, T2.B, T2.C], fTEAL),
            side(T0.B, T0.C, '6', T0.A, 0.3),
            side(T0.C, T0.A, '4', T0.B, 0.3),
            side(T0.A, T0.B, '3', T0.C, 0.3),
            side(T1.B, T1.C, '12', T1.A, 0.35),
            side(T1.C, T1.A, '8', T1.B, 0.3),
            side(T1.A, T1.B, '6', T1.C, 0.3),
            side(T2.B, T2.C, '8', T2.A, 0.3),
            side(T2.C, T2.A, '6', T2.B, 0.3),
            side(T2.A, T2.B, '5', T2.C, 0.3),
          ],
          rows: [
            { t: '邊由小到大排：3：4：6', s: 0 },
            { t: '6：8：12＝3：4：6 ✓', s: 1 },
            { t: '5：6：8 ≠ 3：4：6 ✗', s: 2 },
          ],
          captions: ['先把三邊由小到大排', '每一項都是 2 倍', '5÷3 ≠ 6÷4'],
          top: 9.2,
          gap: 1.8,
          size: 15,
        }),
        activity: multiple(
          'd-ex7-practice-q',
          '課本 p.57 隨堂：哪些三角形和 △ABC（AB＝2、BC＝3、CA＝4）相似？（可複選）',
          [
            ['(A) 4、5、6', false, '2：3：4 ≠ 4：5：6（4÷2 ≠ 5÷3）'],
            ['(B) 4、6、8', true, '2：3：4＝4：6：8'],
            ['(C) 6、9、12', true, '2：3：4＝6：9：12'],
          ],
          '2：3：4＝4：6：8＝6：9：12，所以 (B)、(C) 和 △ABC 相似（SSS）；(A) 4：5：6 不成比例。',
        ),
        notes: `課本 p.57 隨堂，教用答案 (B)、(C)。${SOLO}`,
      },
      {
        id: 'd-mix',
        phase: '交錯練習',
        eyebrow: '11 / 交錯練習',
        title: '三種判別方法，選哪一個？',
        body: '課本 p.60 自我評量 3：六個三角形找出相似的配對，並寫出依據的相似性質。',
        source: '對應課本 1-3 p.60 自我評量 3（題目同課本，改成複選）',
        figures: [fig('sa3', '課本 p.60 自我評量 3')],
        activity: multiple(
          'd-mix-q',
          '下列哪些「配對＋依據」正確？（可複選）',
          [
            ['甲與戊，AA', true, '甲 40°、55°、85°；戊 40°、85°，兩組角相等'],
            ['乙與丁，SAS', true, '乙兩腰 6、6 夾 70°；丁兩腰 5、5，底角 55° ⇒ 頂角 70°，夾角相等、夾邊成比例'],
            ['丙與己，SSS', true, '6：10：12＝3：5：6'],
            ['甲與丁，AA', false, '丁的角是 55°、55°、70°，甲是 40°、55°、85°，只有一組角相等'],
            ['乙與己，SSS', false, '乙只知道兩邊 6、6，己是 3、5、6，不成比例'],
          ],
          '甲∼戊（AAA 或 AA）；乙∼丁（SAS，也可用 AA）；丙∼己（SSS）。',
        ),
        notes: '課本 p.60 自我評量 3，教用答案：(1) 戊，AAA（或 AA）(2) 丁，SAS、AAA（或 AA）(3) 己，SSS。',
      },
      {
        id: 'd-error',
        phase: '錯誤分析',
        eyebrow: '12 / 挑錯題',
        title: '小妍和小翊誰說得對？',
        body: '已知 △ABC 中 AC＝10、∠A＝80°、∠B＝70°，要作一個和 △ABC 相似的 △DEF。兩人的作法如右。',
        source: '對應課本 1-3 p.61 挑錯題（題目同課本）',
        figures: [fig('find-error', '課本 p.61 挑錯題')],
        interactive: proof({
          figure: [
            poly([fA, fB, fC], fYELLOW),
            ang(fC, fA, fB, '80°', RED),
            ang(fA, fB, fC, '70°', BLUE),
            side(fA, fC, '10', fB, 0.4),
            ...names({ A: [fA, -0.35, -0.2], B: [fB, 0, 0.4], C: [fC, 0.35, -0.2] }),
          ],
          rows: [
            { t: '小妍：DF＝5，∠D＝40°，∠E＝35°', s: 0 },
            { t: '「邊和角剛好都是一半，所以相似」', s: 0 },
            { t: '小翊：DF＝5，∠D＝80°，∠F＝30°', s: 0 },
            { t: '「用 AA 相似性質就知道相似」', s: 0 },
            { t: '兩個人的說法，各對不對？', s: 1, color: RED },
          ],
          captions: ['兩個人的作法', '判斷並說明理由'],
          top: 9.4,
          gap: 1.6,
          size: 15,
        }),
        activity: canvas(
          'd-error-q',
          '判斷小妍、小翊的說法是否正確，並分別說明理由。',
          rubric(
            [
              crit('judge', '判斷', [[0, '沒有判斷，或兩人都判斷不對'], [1, '只有一人判斷對'], [2, '兩人都判斷對']]),
              crit('why', '理由', [[0, '沒有理由'], [1, '只說明一人的理由'], [2, '用相似三角形的性質與題目的角度，說明兩人的理由']]),
            ],
            '小妍錯：相似三角形的對應角相等，角度不會變成一半（∠D 應為 80°、∠E 應為 70°）。小翊對：∠C＝180°－80°－70°＝30°，∠D＝∠A＝80°、∠F＝∠C＝30°，AA 相似。',
            [
              ['judge', 0, '寫「小妍正確、小翊錯誤」'],
              ['judge', 1, '只寫「小翊正確」沒有判斷小妍，或寫「兩人都正確」'],
              ['judge', 2, '「小妍錯誤、小翊正確」'],
              ['why', 0, '只抄兩人的作法'],
              ['why', 1, '只寫「角度不會變一半」'],
              ['why', 2, '「相似三角形對應角相等，角不會變一半，∠C＝30°＝∠F、∠D＝∠A，AA 相似」'],
            ],
          ),
        ),
        notes: `課本 p.61 挑錯題，教用答案：小妍錯誤（相似圖形的對應角相等，度數不變），小翊正確。${ERR}`,
      },
      {
        id: 'd-check',
        phase: '出場券',
        eyebrow: '13 / 自我檢核',
        title: '1-3 自我檢核：哪些說法正確？',
        body: '仿課本 p.59 自我檢核，換成具體的數據。每一個說法都先算一算，再選出所有正確的。',
        source: '對應課本 1-3 p.59 自我檢核（改成具體數據的複選，自編）',
        figures: [fig('selfcheck', '課本 p.59 自我檢核')],
        activity: multiple(
          'd-check-q',
          '下列哪些說法正確？（可複選）',
          [
            ['△ABC 中 ∠A＝45°、∠B＝75°，以 O 為中心縮放 2 倍得到 △A′B′C′，則 ∠C′＝60°', true, '∠C＝180°－45°－75°＝60°，縮放後角度不變，∠C′＝60°'],
            ['長方形 ABCD 的長、寬是 6、4，長方形 EFGH 的長、寬是 9、5，兩個長方形相似', false, '4÷6＝2/3，5÷9＝5/9，長寬比不同，對應邊不成比例'],
            ['邊長 6 的正五邊形和邊長 8 的正五邊形相似，相似比（小：大）是 3：4', true, '內角都是 108°，五組邊的比都是 6：8＝3：4'],
            ['△ABC 中 ∠A＝50°、∠B＝60°，△DEF 中 ∠D＝60°、∠E＝80°，兩個三角形相似', false, '∠C＝70°、∠F＝40°，三個內角是 50°、60°、70° 和 60°、80°、40°，只能配成一組等角'],
          ],
          '1 是：∠C＝60°，縮放後 ∠C′＝60°。2 否：4÷6≠5÷9。3 是：角都是 108°，邊的比 6：8＝3：4。4 否：∠C＝70°、∠F＝40°，內角不能一一相等。',
        ),
        notes: '課本 p.59 自我檢核教用答案：1 否 2 否 3 是 4 是。這裡換成具體數據（作答前學生拿得到前面各堂的規則句與截圖，規則題會被直接判定）：1 是 2 否 3 是 4 否。',
      },
      {
        id: 'd-reflect',
        ...reflect('d-reflect', '我能選用 AA、SAS、SSS 判別相似三角形，並求邊長與角', '自編自評：對應課本 1-3 p.54–61 重點'),
      },
    ],
  );
})();

const LESSONS = [lessonA, lessonB, lessonC, lessonD];
// 頁碼（eyebrow 開頭的兩位數）依實際順序重編
for (const l of LESSONS) {
  let n = 0;
  for (const s of l.slides) if (/^\d\d \//.test(s.eyebrow ?? '')) s.eyebrow = s.eyebrow.replace(/^\d\d/, String(++n).padStart(2, '0'));
}
for (const l of LESSONS)
  for (const s of l.slides) if (s.activity && POLL_NOTES[s.activity.id]) s.notes = `${s.notes ?? ''}${POLL_NOTES[s.activity.id]}`;

// 只用課本原題：隨堂的數值題只放課本原題（示範在左圖），這裡確認題數。
textbookOnly(LESSONS, {
  'a-seg-practice-q': 3,
  'a-ex2-practice-q': 3,
  'b-practice1-q': 3,
  'b-ex3-practice-q': 2,
  'b-ex4-practice-q': 2,
  'c-ex5-practice-q': 2,
  'd-ex6-practice-q': 1,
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
await writeFile(join(root, 'scripts/lessons-src/g9-1-3-checks.json'), JSON.stringify(checks, null, 1) + '\n');
await writeFile(join(root, 'scripts/lessons-src/g9-1-3-choices.json'), JSON.stringify(audit, null, 1) + '\n');
console.log(`待核算 ${checks.length} 筆 → python -X utf8 scripts/lessons-src/g9-1-3-check.py；單選／複選 ${audit.length} 題逐選項真假已寫入 g9-1-3-choices.json`);
