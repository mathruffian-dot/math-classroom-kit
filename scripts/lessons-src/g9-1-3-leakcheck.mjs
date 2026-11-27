// 九上 1-3 洩答自查：用「未公布」的學生視角模擬平台送給學生的資料（同 worker/app.ts 的 sessionView：
// 拿掉 notes、hideKeys、有 steps 又有 IRS 的視覺化只留第 1 步），逐頁列出學生看得到的文字，
// 再檢查每一題數值 IRS 的答案有沒有以「＝答案」「答案°」的形式出現在任何一頁（含同一頁）學生看得到的地方。
// 用法：node scripts/lessons-src/g9-1-3-leakcheck.mjs [輸出逐頁文字的檔案]
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const IDS = ['a', 'b', 'c', 'd'].map((x) => `g9-1-3${x}`);
const clone = (x) => JSON.parse(JSON.stringify(x));

function studentSlide(s) {
  const slide = clone(s);
  delete slide.notes;
  const a = slide.activity;
  if (a) {
    for (const k of ['correct', 'explanation', 'answer', 'check', 'tolerance', 'practice']) delete a[k];
    if (a.items) a.items = a.items.map(({ prompt }) => ({ prompt }));
    if (a.rubric) {
      delete a.rubric.reference;
      delete a.rubric.graderNotes;
    }
  }
  if (slide.interactive?.steps?.length && slide.activity) {
    const it = slide.interactive;
    slide.interactive = { ...it, shapes: it.shapes.filter((x) => (x.step ?? 0) === 0), steps: it.steps.slice(0, 1) };
  }
  return slide;
}

function visibleText(s) {
  const out = [s.eyebrow, s.title, s.body, s.source, ...(s.bullets ?? []), ...(s.figures ?? []).map((f) => `[圖] ${f.alt}`)];
  const a = s.activity;
  if (a) {
    out.push(`[IRS] ${a.prompt}`, ...(a.options ?? []).map((o) => `  · ${o}`), ...(a.items ?? []).map((i) => `  ? ${i.prompt}`));
    for (const c of a.rubric?.criteria ?? []) out.push(`[規準] ${c.label}：${c.levels.map((l) => l.description).join('／')}`);
  }
  const it = s.interactive;
  if (it) {
    out.push(...it.shapes.filter((x) => x.type === 'text' || x.text).map((x) => `[圖文] ${x.text}`), ...(it.steps ?? []).map((t) => `[步驟] ${t}`), `[圖說] ${it.caption ?? ''}`);
    // 可操作頁：起始狀態的讀數不算答案，但列出運算式供人工看
  }
  return out.filter(Boolean).join('\n');
}

const norm = (t) => t.replace(/\$|\\[a-z]+|[{}]/g, '').replace(/＝/g, '=').replace(/\s+/g, '');
let dump = '';
const hits = [];
const sure = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const views = lesson.slides.map((s) => ({ id: s.id, text: visibleText(studentSlide(s)) }));
  dump += `\n════════ ${id} ${lesson.title}\n` + views.map((v) => `── ${v.id}\n${v.text}`).join('\n');
  for (const s of lesson.slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    for (const [k, item] of (a.items ?? [{ answer: a.answer }]).entries()) {
      const ans = String(item.answer).replace('√', 'sqrt');
      const pats = [`=${item.answer}`, `=${item.answer}°`, `${item.answer}°`].map(norm);
      for (const v of views) {
        const t = norm(v.text);
        for (const p of pats) {
          if (p.length < 2) continue;
          const i = t.indexOf(p);
          if (i >= 0 && !/\d/.test(t[i + p.length] ?? '') && !/\d/.test(p[0] === '=' ? '' : t[i - 1] ?? '')) hits.push(`${id} ${s.id}#${k + 1}（答案 ${item.answer}）出現在 ${v.id}：…${t.slice(Math.max(0, i - 20), i + p.length + 10)}…`);
        }
      }
      // 確定洩答：小題所求的量（例如「∠F＝？」的 ∠F）在學生看得到的地方寫成「∠F＝…＝答案」（同一個等式鏈）
      const target = norm(String(item.prompt ?? a.prompt ?? '')).match(/([∠△]?[A-Z]{1,3}′?)=？/)?.[1];
      if (target) {
        const ansN = norm(String(item.answer));
        for (const v of views) {
          const t = norm(v.text);
          for (const chain of t.split(/[，。；、\[\]?（）]/)) {
            const j = chain.indexOf(target + '=');
            if (j < 0 || /[A-Z]/.test(chain[j - 1] ?? '')) continue;
            const rest = chain.slice(j + target.length);
            const vals = rest.split('=').slice(1).map((x) => x.replace(/°$/, ''));
            if (vals.some((x) => x === ansN)) sure.push(`${id} ${s.id}#${k + 1}：所求 ${target} 在 ${v.id} 寫成「${chain}」`);
          }
        }
      }
    }
  }
}
if (process.argv[2]) writeFileSync(process.argv[2], dump);
console.log(sure.length ? sure.join('\n') : '沒有「所求＝…＝答案」的確定洩答');
console.log(`【確定洩答】共 ${sure.length} 筆（必須是 0）`);
console.log(hits.length ? hits.join('\n') : '沒有找到「＝答案」形式的洩答');
console.log(`【公布前】共 ${hits.length} 筆可能洩答（逐筆人工判斷：題目自己給的數字、示範題的不同數字不算）`);

/* ───────── 公布後：每一頁公布後學生看得到的一切（解析、小題答案、正確選項、視覺化全部步驟），不可給出之後各頁 IRS 的答案 ───────── */
// 課程層級欄位（title、description、objectives，一開課就送給學生）也不可寫出預測題、操作題要學生發現的結論。
// 每堂的「發現頁結論」：預測頁的正確選項與操作頁要學生自己看到的關係（人工列出，避免只比數字漏掉文字結論）
const DISCOVER = {
  'g9-1-3a': ['度數不變', '角度不變', '角不變', '一樣大', '全等', '頂點上', '同位角'],
  'g9-1-3b': ['不一定相似', '一定相似', '只看角', '只看邊', '都相似'],
  'g9-1-3c': ['兩組', 'AA', '一定相似', '第三組角', '內角和'],
  'g9-1-3d': ['夾角', '不一定相似', '一定相似', '第三組邊的比也'],
};
const revealed = (s) => {
  const a = s.activity || {};
  const out = [visibleText(s), a.explanation ?? '', ...(a.items ?? []).map((i) => `${i.prompt}＝${i.answer}`), a.answer ?? '', ...(a.correct ?? []).map((k) => a.options?.[k] ?? '')];
  for (const x of s.interactive?.shapes ?? []) if (x.text) out.push(x.text);
  out.push(...(s.interactive?.steps ?? []));
  return out.join('\n');
};
const answersOf = (s) => {
  const a = s.activity;
  if (!a) return [];
  if (a.type === 'numeric') return (a.items ?? [{ answer: a.answer }]).map((i) => ({ kind: 'num', v: String(i.answer) }));
  if ((a.type === 'single' || a.type === 'multiple') && a.correct?.length && a.options) return a.correct.map((k) => ({ kind: 'text', v: a.options[k] }));
  return [];
};
const found = (text, ans) => {
  const t = norm(text);
  if (ans.kind === 'num') {
    for (const p of [`=${ans.v}`, `=${ans.v}°`].map(norm)) {
      const i = t.indexOf(p);
      if (i >= 0 && !/\d/.test(t[i + p.length] ?? '')) return t.slice(Math.max(0, i - 20), i + p.length + 8);
    }
    return null;
  }
  const v = norm(ans.v);
  return v.length >= 4 && t.includes(v) ? v : null;
};
const after = [];
const top = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const slides = lesson.slides;
  for (let i = 0; i < slides.length; i++) {
    const txt = revealed(slides[i]);
    for (let j = i + 1; j < slides.length; j++)
      for (const ans of answersOf(slides[j])) {
        const hit = found(txt, ans);
        if (hit) after.push(`${id} 公布 ${slides[i].id} 後，給出 ${slides[j].id} 的答案 ${ans.v}：…${hit}…`);
      }
  }
  const head = [lesson.title, lesson.subtitle ?? '', lesson.description, ...(lesson.objectives ?? [])].join('\n');
  for (const s of slides)
    for (const ans of answersOf(s)) {
      const hit = found(head, ans);
      if (hit) top.push(`${id} 課程層級欄位寫出 ${s.id} 的答案 ${ans.v}`);
    }
  for (const w of DISCOVER[id] ?? []) if (head.includes(w)) top.push(`${id} 課程層級欄位寫出發現頁的結論「${w}」`);
}
console.log(after.length ? after.join('\n') : '公布後沒有找到給出後頁答案的內容');
console.log(`【公布後】共 ${after.length} 筆（逐筆人工判斷）`);
console.log(top.length ? top.join('\n') : '課程層級欄位（title、description、objectives）沒有寫出任何 IRS 答案或發現頁結論');
console.log(`【課程層級】共 ${top.length} 筆`);

/* ───────── 截圖：一開課整堂的 figures 都送給學生（不依頁面公布狀態鎖定），部署時資料夾裡的每個檔都會上傳 ───────── */
// 1. 資料夾裡的每個截圖都必須被課程引用（沒引用的截圖學生仍可用網址拿到，要刪掉）。
// 2. 寫出結論的課本截圖（Key point、重點整理、說明文字）不可出現在含有它所回答題目的那一堂（不論前頁後頁）。
//    CONCLUSION_CROPS：截圖 → 它直接回答的 IRS（複審抓到的：出場券、中心位置、自我檢核、動動腦措辭）。
// 第 3 次複審：截圖讀取只要求登入、不看是哪一堂，所以改成「整個單元」比對（c 堂的截圖會回答 d 堂的題目）。
const CONCLUSION_CROPS = {
  'table1': ['a-explore-q'],
  'table2': ['a-explore-q'], // 第 4 次複審：表 2 左下「中心在頂點上、O＝D＝D′」 // 第 3 次複審：表 1 左下「中心在頂點上、O＝B＝B′」就是操作題的成功做法
  'ex1': ['a-predict-q', 'a-exit-q'], // 第 2 次複審：例 1 題目印了「對應邊成比例」「對應角相等」
  'sss': ['d-check-q'], // 第 2 次複審：SSS 說明寫出「縮放後對應角相等」「依 AAA 相似」
  'sas': ['d-check-q'],
  'scale-key': ['a-exit-q', 'a-center-q'],
  'seg-key': ['a-segment-q', 'a-exit-q'],
  'sim-key': ['b-exit-q'],
  'aa-text': ['c-exit-q'],
  'aa-key': ['c-exit-q'],
  'think-aa': ['c-aa-q', 'c-exit-q'],
  'summary-1': ['d-check-q'],
  'summary-2': ['d-check-q'],
  'summary-3': ['d-check-q'],
};
const used = new Set();
const cropHits = (lessons, map) => {
  const acts = new Map(lessons.flatMap((l) => l.slides.filter((s) => s.activity?.id).map((s) => [s.activity.id, l.id])));
  const out = [];
  for (const l of lessons)
    for (const s of l.slides)
      for (const f of s.figures ?? []) {
        const name = f.src.split('/').pop().replace(/\.png$/, '');
        used.add(f.src.split('/').pop());
        for (const q of map[name] ?? []) if (acts.has(q)) out.push(`${l.id} ${s.id}：截圖 ${name} 登入就讀得到，會回答 ${acts.get(q)} 的 ${q}`);
      }
  return out;
};
const allLessons = IDS.map((id) => JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8')));
const crops = cropHits(allLessons, CONCLUSION_CROPS);
// 回歸（第 3 次複審）：c 堂的 aaa 截圖回答 d 堂舊自我檢核第 4 項（跨堂）
if (!cropHits([{ id: 'c', slides: [{ id: 'c-aaa', figures: [{ src: '/x/aaa.png' }] }] }, { id: 'd', slides: [{ id: 'd-check', activity: { id: 'd-check-q' } }] }], { aaa: ['d-check-q'] }).length) throw new Error('回歸：跨堂截圖洩答沒抓到');
used.delete('aaa.png');
for (const l of allLessons) for (const s of l.slides) for (const f of s.figures ?? []) used.add(f.src.split('/').pop());
const dirFiles = readdirSync(join(root, 'public/lesson-assets/g9-1-3'));
for (const f of dirFiles) if (!used.has(f)) crops.push(`public/lesson-assets/g9-1-3/${f} 沒有被任何頁引用（部署後學生可用網址取得，要刪掉）`);
// 回歸案例：複審第 1 項（自評頁的 scale-key 仍在 a 堂）
if (!CONCLUSION_CROPS['scale-key'].includes('a-exit-q')) throw new Error('回歸案例遺失');
console.log(crops.length ? crops.join('\n') : `截圖 ${dirFiles.length} 張都被引用，沒有寫出同堂答案的結論截圖`);
console.log(`【截圖】共 ${crops.length} 筆（必須是 0）`);

/* ───────── 判斷型短答：同頁學生看得到的文字（頁標、說明、題目、第一步圖說）不可先說出判斷 ───────── */
// 複審第 2 項：b-ex3 頁面寫「兩個反例」就等於告訴學生「不一定相似」。
const JUDGE_HINTS = { 'b-exit': ['不相似', '角不相等'], 'b-ex3': ['反例', '不一定'], 'c-exit': ['不一定', '一組不夠', '兩組就夠'], 'd-error': ['小妍錯', '小翊對', '小翊正確'] };
const hint = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  for (const s of lesson.slides) {
    const words = JUDGE_HINTS[s.id];
    if (!words) continue;
    const t = [s.title, s.body, s.eyebrow, s.activity?.prompt, s.interactive?.steps?.[0]].join(' ');
    for (const w of words) if (t.includes(w)) hint.push(`${id} ${s.id}：作答前就看得到「${w}」`);
  }
}
if (!['兩個反例'].some((t) => JUDGE_HINTS['b-ex3'].some((w) => t.includes(w)))) throw new Error('回歸案例遺失');
console.log(hint.length ? hint.join('\n') : '判斷型短答的同頁文字沒有先說出判斷');
console.log(`【判斷提示】共 ${hint.length} 筆（必須是 0）`);

/* ───────── 預測頁最嚴：之後各頁學生一開課就看得到的文字（頁標、說明、題目、選項、第 0 步、圖說、截圖說明、課程簡介）不可回答預測題 ───────── */
// 第 2 次複審：c 出場券題目寫「只要兩組對應角相等就相似」、自評寫「用兩組等角判斷相似」。
const PREDICT_ANSWERS = {
  'g9-1-3a': [/角.{0,4}(度數)?不變|對應角相等|一樣大/],
  'g9-1-3b': [/不一定相似/],
  // 第 3 次複審：c 隨堂第 0 步「∠A＝∠A，∠B＝∠AED ⇒ 相似」、圖說「共用角＋一組等角：AA」
  'g9-1-3c': [/兩組(對應)?角(相等)?(就|就夠|即可)|只要兩組|用兩組等角/, /等角[：:]\s*AA/, /∠[^，,⇒\s]{1,6}[＝=]∠[^，,⇒\s]{1,6}[，,]\s*∠[^，,⇒\s]{1,6}[＝=]∠[^，,⇒\s]{1,6}\s*⇒/],
  'g9-1-3d': [/不一定相似|一定要是夾角/],
};
const pre = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const head = [lesson.title, lesson.description, ...(lesson.objectives ?? [])].join(' ');
  for (const re of PREDICT_ANSWERS[id]) if (re.test(head)) pre.push(`${id} 課程簡介：${head.match(re)[0]}`);
  for (const s of lesson.slides) {
    if (s.phase === '預測') continue;
    const v = visibleText(studentSlide(s));
    for (const re of PREDICT_ANSWERS[id]) if (re.test(v)) pre.push(`${id} ${s.id}：作答前看得到「${v.match(re)[0]}」`);
  }
}
if (!PREDICT_ANSWERS['g9-1-3c'][0].test('為什麼兩個三角形只要兩組對應角相等就相似？')) throw new Error('回歸案例遺失');
if (!PREDICT_ANSWERS['g9-1-3c'][1].test('[步驟] 共用角＋一組等角：AA') || !PREDICT_ANSWERS['g9-1-3c'][2].test('[圖文] ∠A＝∠A，∠B＝∠AED ⇒ $\\triangle ABC\\sim\\triangle AED$')) throw new Error('回歸：c 隨堂第 0 步洩答沒抓到');
// 第 5 次複審：任何一頁作答前看得到的文字（含第 0 步）不可直接寫出某一格的答案（a-ex1 第 0 步 A′B′＝2AB 回答 a-segment 第 1 格；
// a-ex2-practice 第 0 步「正 n 邊形縮放後仍是正 n 邊形」回答同頁第 1 格）
const CELL_ANSWERS = { 'g9-1-3a': [[/A′B′＝2AB/, 'a-segment 第 1 格'], [/仍是正(n|十二)邊形/, 'a-ex2-practice 第 1 格（題目是正十二邊形；a-semi 半完成例的正八邊形是示範，不算）']] };
const cellNorm = (t) => t.replace(/\$|\\overline|[{}\s]/g, '').replace(/\^\\prime|'/g, '′').replace(/=/g, '＝');
const cellHits = (id, slides) => slides.flatMap((s) => (CELL_ANSWERS[id] ?? []).filter(([re]) => re.test(cellNorm(visibleText(studentSlide(s))))).map(([re, w]) => `${id} ${s.id}：作答前看得到「${cellNorm(visibleText(studentSlide(s))).match(re)[0]}」（回答 ${w}）`));
for (const id of IDS) pre.push(...cellHits(id, JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8')).slides));
if (!cellHits('g9-1-3a', [{ id: 'x', title: '', interactive: { shapes: [{ type: 'text', text: "(1) $\\overline{A'B'}$＝2$\\overline{AB}$", step: 0 }] } }, { id: 'y', interactive: { shapes: [], steps: ['正 n 邊形縮放後仍是正 n 邊形'] } }]).length === 2) throw new Error('回歸：第 0 步給答沒抓到');
console.log(pre.length ? pre.join('\n') : '之後各頁沒有回答預測題的文字');
console.log(`【預測頁】共 ${pre.length} 筆（必須是 0）`);
