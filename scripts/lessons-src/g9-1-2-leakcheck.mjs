// 九上 1-2 洩答自查：用「未公布」的學生視角模擬平台送給學生的資料（同 worker/app.ts 的 sessionView：
// 拿掉 notes、hideKeys、有 steps 又有 IRS 的視覺化只留第 0 步），逐頁（含暖身）列出學生看得到的文字，再檢查：
// 【公布前】每一題數值 IRS 的答案有沒有以「＝答案」的形式出現在任何一頁學生看得到的地方（含課本截圖裡印的字，CROP_TEXT 人工看圖登記）；
//           單選的正確選項文字有沒有出現在別頁；半完成範例、錯誤分析在第 0 步就看得到已完成的步驟、最後一行留「？」；成功標準不含數字與結論。
// 【公布後】第 i 頁公布後看得到的一切（解析、小題答案、正確選項、全部步驟、規準參考解答）不可給出第 j＞i 頁 IRS 的答案（數值或正確選項文字）。
// 【課程層級】title、description、objectives 不可寫出任何 IRS 答案或發現頁的結論。
// 【截圖】（Codex 複審）平台的圖片沒有公布條件：課堂回應列出整堂每一頁的圖，圖片路由也不擋，所以
//         ① 任何一頁的截圖都算「公布前看得到」，ANSWER_HINTS 要比對整堂的截圖文字，不只本頁之前；
//         ①′（第 2 次複審）課堂回應也列出整堂每一頁的第 0 步（含後頁的步驟文字、圖文、圖說），所以 ANSWER_HINTS 比對整堂每一頁的公布前畫面；
//         ② public/lesson-assets/g9-1-2/ 裡每個檔都必須被某一堂課引用（沒引用的檔部署時照樣上傳，學生用網址拿得到）；
//         ③ 有逐步推理又有 IRS 的頁，公布前學生端只有第 0 步，內文提到「下一步」時必須寫明「公布後」。
// 用法：node scripts/lessons-src/g9-1-2-leakcheck.mjs [輸出逐頁文字的檔案]
import { readFileSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const IDS = ['a', 'b', 'c', 'd'].map((x) => `g9-1-2${x}`);
const clone = (x) => JSON.parse(JSON.stringify(x));
// 課本截圖裡印出的結論、算式（人工看圖登記；只有題目的截圖不列）
const CROP_TEXT = {
  'area-cases': '△ABC 面積＝△DBC 面積 △ABD 與△ADC 的面積比＝對應底邊的比 ＝BD：CD',
  'area-key': '若兩個三角形的高相等，則這兩個三角形的面積比＝對應底邊的比',
  'prop1-derive': 'AD：AB＝AE：AC DB：AB＝EC：AC AD：DB＝AE：EC＝a：b',
  'prop1-key': 'AD：DB＝AE：EC AD：AB＝AE：AC DB：AB＝EC：AC',
  'prop2-proof': '四邊形 DFCE 是平行四邊形 DE＝FC CF：CB＝AD：AB DE：BC＝AD：AB＝a：b',
  'prop2-key': 'DE：BC＝AD：AB',
  'converse-proof': '△BDE 面積＝△CDE 面積 BF＝CG 四邊形 BCGF 為平行四邊形 DE // BC',
  'parallel-key': 'AD：DB＝AE：EC AD：AB＝AE：AC DB：AB＝EC：AC 則 DE // BC',
  trap: '[反例] DE′：BC＝AD：AB，但 DE′ 與 BC 不平行',
  'midpoint-proof': 'AD：DB＝AE：EC＝1：1 DE 與 BC 平行 DE：BC＝AD：AB＝1：2 DE＝½BC',
  'mid-converse': 'AE：EC＝AD：DB＝1：1 E 也是 AC 的中點',
  'mid-key': '三角形兩邊中點的連線段平行於第三邊，且長度為第三邊長度的一半 過三角形一邊中點且平行另一邊的直線，會通過第三邊的中點',
  'transversal-proof': 'AG＝DE GH＝EF AB：BC＝AG：GH AB：BC＝DE：EF 平行四邊形',
  'transversal-note': '若 L1 // L2 // L3，則 a：b＝c：d',
  'ex6-steps': 'AD：DE＝1：2 過 D 點作 BE 的平行線 C 點即為所求',
  'ex6-concept': 'AC：CB＝AD：DE AC：CB＝1：2',
  'summary-1': '面積比＝BD：CD', 'summary-2': 'AD：DB＝AE：EC DE：BC＝AD：AB', 'summary-3': '則 DE // BC [反例] DE′：BC＝AD：AB 但 DE′ 與 BC 不一定平行', 'summary-4': 'DE // BC DE＝½BC',
  'find-error': 'AB：AC＝BE：CF 2：5＝4：10 CF＝10',
};
// 每堂「發現頁」的結論（預測頁正解、操作頁要學生自己看到的關係），課程層級欄位不可寫出
const DISCOVER = {
  'g9-1-2a': ['底邊的比', '底的比', 'AE：EC＝a：b', '比例相同', '一樣的比', '1：3'],
  'g9-1-2b': ['DE：BC＝AD：AB', 'AD：AB', '部分：全長', '1：3', '平行四邊形'],
  'g9-1-2c': ['一半', '½', '平行於第三邊', '平行第三邊', '中點連線段平行'],
  'g9-1-2d': ['AB：BC＝DE：EF', 'DE：EF', '連對角線', '連 AC'],
};
// 計分單選的答案線索（人工登記正解的關鍵敘述）：這一題公布前，前面各頁與本頁公布前畫面（含截圖文字、圖上第 0 步）都不可出現
// （Codex 首輪：前一頁截圖列出 b-trap 要找的反例；c-midpoint 第 0 步就印出正確選項的比例式）
const ANSWER_HINTS = {
  // 「~」開頭＝泛稱的線索，只比對本題之前與本頁（後頁另一個圖形問「為什麼面積相等」是課程本身，不等於本題的結論）
  'a-key-q': ['~面積相等', '同底、高相等', '△ABC 面積＝△DBC 面積'],
  'a-why-q': ['△BDE＝△CDE', '△BDE 面積＝△CDE 面積'],
  'b-derive-q': ['DFCE 是平行四邊形', 'DE＝FC'],
  'b-converse-q': ['△BDE 面積＝△CDE 面積', '△BDE＝△CDE'],
  'b-trap-q': ['[反例]', '不一定平行', '則 DE // BC'],
  'c-midpoint-q': ['AD：DB＝AE：EC＝1：1', '截比例線段 ⇒'],
  'c-mid-converse-q': ['E 也是 AC 的中點', 'E 是 AC 的中點', '通過第三邊的中點', 'AE：EC＝AD：DB'],
  'd-check-q': ['[反例]'],
  'd-transversal-q': ['AG＝DE', 'AGED、GHFE 是平行四邊形', 'AGED 與四邊形'],
};
const fileOf = (dir, id) => join(root, 'content', dir, `${id}.json`);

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
  const out = [s.eyebrow, s.title, s.body, s.source, ...(s.bullets ?? []), ...(s.figures ?? []).map((f) => `[圖] ${f.alt} ${CROP_TEXT[f.src.split('/').pop().replace('.png', '')] ?? ''}`)];
  const a = s.activity;
  if (a) {
    out.push(`[IRS] ${a.prompt}`, ...(a.options ?? []).map((o) => `  · ${o}`), ...(a.items ?? []).map((i) => `  ? ${i.prompt}`));
    for (const c of a.rubric?.criteria ?? []) out.push(`[規準] ${c.label}：${c.levels.map((l) => l.description).join('／')}`);
  }
  const it = s.interactive;
  if (it) out.push(...it.shapes.filter((x) => x.type === 'text' || x.text).map((x) => `[圖文] ${x.text}`), ...(it.steps ?? []).map((t) => `[步驟] ${t}`), `[圖說] ${it.caption ?? ''}`);
  return out.filter(Boolean).join('\n');
}
const norm = (t) =>
  t
    .replace(/\\[dt]?frac\{(\d+)\}\{(\d+)\}/g, '$1/$2')
    .replace(/\$|\\[a-z]+|[{}]/g, '')
    .replace(/＝/g, '=')
    .replace(/[′']/g, '')
    .replace(/\s+/g, '');
const numAnswers = (s) => {
  const a = s.activity;
  if (a?.type !== 'numeric') return [];
  return (a.items ?? [{ answer: a.answer }]).map((i) => String(i.answer));
};
const pats = (ans) => [`=${ans}`, `=${ans}°`].map(norm);
const hitNum = (text, ans) => {
  const t = norm(text);
  for (const p of pats(ans)) {
    if (p.length < 2) continue;
    let i = t.indexOf(p);
    while (i >= 0) {
      if (!/[\d./：:a-zA-Z]/.test(t[i + p.length] ?? '')) return t.slice(Math.max(0, i - 24), i + p.length + 6);
      i = t.indexOf(p, i + 1);
    }
  }
  return null;
};
const answersOf = (s) => {
  const a = s.activity;
  if (!a) return [];
  if (a.type === 'numeric') return numAnswers(s).map((v) => ({ kind: 'num', v }));
  if ((a.type === 'single' || a.type === 'multiple') && a.correct?.length && a.options) return a.correct.map((k) => ({ kind: 'text', v: a.options[k] }));
  return [];
};
const found = (text, ans) => {
  if (ans.kind === 'num') return hitNum(text, ans.v);
  const v = norm(ans.v);
  return v.length >= 4 && norm(text).includes(v) ? v : null;
};
function revealed(s) {
  const a = s.activity || {};
  const out = [visibleText(s), a.explanation ?? '', ...(a.items ?? []).map((i) => `${i.prompt}＝${i.answer}`), a.answer ?? '', ...(a.correct ?? []).map((k) => a.options?.[k] ?? ''), a.rubric?.reference ?? ''];
  for (const x of s.interactive?.shapes ?? []) if (x.text) out.push(x.text);
  out.push(...(s.interactive?.steps ?? []));
  return out.join('\n');
}

// 截圖文字只取「[圖]」行：圖片不受公布條件限制，整堂任何一頁的圖都算公布前看得到
const figLines = (views) => views.flatMap((v) => v.text.split('\n').filter((l) => l.startsWith('[圖]')).map((l) => ({ id: v.id, l })));
function hintHits(slides, views, s) {
  const out = [];
  const a = s.activity;
  const hints = ANSWER_HINTS[a?.id] ?? [];
  if (!hints.length) return out;
  const idx = slides.indexOf(s);
  // 本頁之前：整頁公布前畫面；本頁：扣掉題目與選項；後頁：平台一樣送出第 0 步，所以也是整頁公布前畫面
  const seen = views.map((v, k) => ({ id: k > idx ? `${v.id}（後頁第 0 步）` : v.id, text: v.id === s.id ? v.text.split('\n').filter((l) => !l.startsWith('  · ') && !l.startsWith('[IRS]')).join('\n') : v.text }));
  seen.forEach((v, k) => {
    for (const h0 of hints) {
      if (h0.startsWith('~') && k > idx) continue;
      const h = h0.replace(/^~/, '');
      if (norm(v.text).includes(norm(h))) out.push(`${a.id} 公布前，${v.id} 已經出現答案線索「${h}」`);
    }
  });
  return out;
}
// 有逐步推理（steps）又有 IRS 的頁：內文叫學生按「下一步」，一定要寫「公布後」
const nextStepBad = (s) => !!(s.activity && s.interactive?.steps?.length > 1 && /按「下一步」/.test(s.body ?? '') && !/公布後[^。]*按「下一步」/.test(s.body ?? ''));
// 截圖資料夾：每個檔都要被引用、每個引用都要存在
function assetIssues(files, refs) {
  const out = [];
  for (const f of files) if (!refs.has(f)) out.push(`lesson-assets/g9-1-2/${f} 沒有任何一頁引用（部署照樣上傳，學生用網址拿得到），請刪除並移除 boxes.json 對應項`);
  for (const r of refs) if (!files.includes(r)) out.push(`課程引用的 ${r} 不在 lesson-assets/g9-1-2/`);
  return out;
}
// 回歸案例（複審抓到的三型）
{
  const mk = (id, body, figs, act, steps) => ({ id, body, figures: figs.map((n) => ({ src: `g9-1-2/${n}.png`, alt: n })), activity: act, interactive: steps ? { shapes: [], steps } : undefined });
  const q = mk('a-key', '看兩種情況。', [], { id: 'a-key-q', type: 'single', prompt: 'x', options: ['a', 'b'], correct: [0] });
  const later = mk('a-ex1', '', ['area-cases'], null);
  const ss = [q, later];
  const vv = ss.map((s) => ({ id: s.id, text: visibleText(studentSlide(s)) }));
  if (!hintHits(ss, vv, q).length) throw new Error('回歸失敗：後頁截圖（area-cases）的答案線索沒抓到');
  if (hintHits([q], [vv[0]], q).length) throw new Error('回歸失敗：沒有截圖時誤報');
  // 第 2 次複審：後頁示範的第 0 步寫出「E 是 AC 的中點」，c-mid-converse 公布前就讀得到
  const cq = mk('c-mid-converse', '', [], { id: 'c-mid-converse-q', type: 'single', prompt: 'AE：EC＝？', options: ['1：2', '1：1'], correct: [1] });
  const cl = { id: 'c-mid-practice', body: '', interactive: { shapes: [{ type: 'text', text: '⇒ $E$ 是 $\\overline{AC}$ 的中點', step: 0 }, { type: 'text', text: 'x', step: 1 }], steps: ['0', '1'] }, activity: { id: 'z', prompt: 'p' } };
  const cs = [cq, cl];
  const cv = cs.map((x) => ({ id: x.id, text: visibleText(studentSlide(x)) }));
  if (!hintHits(cs, cv, cq).length) throw new Error('回歸失敗：後頁第 0 步的答案線索沒抓到');
  cl.interactive.shapes[0].step = 1;
  const cv2 = cs.map((x) => ({ id: x.id, text: visibleText(studentSlide(x)) }));
  if (hintHits(cs, cv2, cq).length) throw new Error('回歸失敗：移到揭示步驟後仍誤報');
  if (!nextStepBad(mk('x', '課本用面積說明。按「下一步」看推理。', [], { id: 'q' }, ['0', '1']))) throw new Error('回歸失敗：IRS 頁叫學生直接按「下一步」沒抓到');
  if (nextStepBad(mk('x', '先回答下面的問題；公布後按「下一步」看推理。', [], { id: 'q' }, ['0', '1']))) throw new Error('回歸失敗：已寫「公布後」仍誤報');
  if (assetIssues(['a.png', 'b.png'], new Set(['a.png'])).length !== 1) throw new Error('回歸失敗：沒被引用的截圖沒抓到');
  if (assetIssues(['a.png'], new Set(['a.png', 'c.png'])).length !== 1) throw new Error('回歸失敗：引用不存在的截圖沒抓到');
}

let dump = '';
const refs = new Set();
const before = [];
const hard = [];
const after = [];
const top = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(fileOf('lessons', id), 'utf8'));
  const warm = existsSync(fileOf('warmups', id)) ? JSON.parse(readFileSync(fileOf('warmups', id), 'utf8')).slides : [];
  const slides = [...warm, ...lesson.slides];
  const views = slides.map((s) => ({ id: s.id, text: visibleText(studentSlide(s)) }));
  dump += `\n════════ ${id} ${lesson.title}\n` + views.map((v) => `── ${v.id}\n${v.text}`).join('\n');
  // 公布前：數值答案、單選正確選項
  for (const s of slides) {
    for (const ans of answersOf(s)) {
      for (const v of views) {
        // 本頁也要比對（公布前第 0 步、截圖、內文不能直接印出正確選項），但扣掉選項清單本身
        const text = v.id === s.id ? v.text.split('\n').filter((l) => !l.startsWith('  · ')).join('\n') : v.text;
        const hit = found(text, ans);
        if (hit) before.push(`${id} ${s.id}（答案 ${ans.v}）出現在 ${v.id}：…${hit}…`);
      }
    }
    const a = s.activity;
    // 答案線索：本頁之前（含本頁公布前畫面）與整堂任何一頁的截圖都不可出現
    for (const m of hintHits(slides, views, s)) hard.push(`${id} ${m}`);
    if (nextStepBad(s)) hard.push(`${id} ${s.id}：公布前學生端只有第 0 步，內文要寫「公布後按「下一步」」`);
    for (const f of s.figures ?? []) refs.add(f.src.split('/').pop());
    // 半完成範例、錯誤分析：第 0 步看得到全部已寫好的行，最後一行留「？」
    if (/-semi$|-error$/.test(s.id) && s.interactive) {
      const vis = studentSlide(s).interactive.shapes.filter((x) => x.type === 'text');
      const all = s.interactive.shapes.filter((x) => x.type === 'text');
      const shown = vis.map((x) => x.text).join(' ');
      if (!/[?？]/.test(shown)) hard.push(`${id} ${s.id}：公布前看不到留空的「？」`);
      if (all.length - vis.length > 1) hard.push(`${id} ${s.id}：公布前有 ${all.length - vis.length} 行看不到（只能藏答案那一行）`);
    }
    for (const c of a?.rubric?.criteria ?? []) for (const l of c.levels) if (/[0-9＝=√]/.test(l.description)) hard.push(`${id} ${s.id} 成功標準含數字或算式：${l.description}`);
  }
  // 公布後：第 i 頁看得到的一切，不可給出第 j > i 頁的答案
  for (let i = 0; i < slides.length; i++) {
    const txt = revealed(slides[i]);
    for (let j = i + 1; j < slides.length; j++)
      for (const ans of answersOf(slides[j])) {
        const hit = found(txt, ans);
        if (hit) after.push(`${id} 公布 ${slides[i].id} 後，給出 ${slides[j].id} 的答案 ${ans.v}：…${hit}…`);
      }
  }
  const head = [lesson.title, lesson.subtitle ?? '', lesson.description, ...(lesson.objectives ?? [])].join('\n');
  for (const s of slides) for (const ans of answersOf(s)) if (found(head, ans)) top.push(`${id} 課程層級欄位寫出 ${s.id} 的答案 ${ans.v}`);
  for (const w of DISCOVER[id] ?? []) if (head.includes(w)) top.push(`${id} 課程層級欄位寫出發現頁的結論「${w}」`);
}
const assetDir = join(root, 'public/lesson-assets/g9-1-2');
for (const m of assetIssues(existsSync(assetDir) ? readdirSync(assetDir) : [], refs)) hard.push(m);
if (process.argv[2]) writeFileSync(process.argv[2], dump);
console.log(before.length ? before.join('\n') : '公布前：沒有找到「＝答案」或正確選項文字出現在別頁');
console.log(`【公布前】${before.length} 筆待人工判斷（題目自己給的數字、示範題的不同數字不算）`);
console.log(hard.length ? hard.join('\n') : '半完成範例／錯誤分析的公布前顯示、成功標準：都符合');
console.log(after.length ? after.join('\n') : '公布後沒有給出後頁答案');
console.log(`【公布後】${after.length} 筆（逐筆人工判斷）`);
console.log(top.length ? top.join('\n') : '課程層級欄位（title、description、objectives）沒有寫出 IRS 答案或發現頁結論');
console.log(`【課程層級】${top.length} 筆`);
process.exit(hard.length || top.length ? 1 : 0);
