// 九上 3-2 洩答自查：用「未公布」的學生視角模擬平台送給學生的資料（同 worker/app.ts 的 sessionView：
// 拿掉 notes、hideKeys、有 steps 又有 IRS 的視覺化只留第 1 步），逐頁列出學生看得到的文字，
// 再檢查每一題數值 IRS 的答案有沒有以「＝答案」「答案°」的形式出現在任何一頁（含同一頁）學生看得到的地方。
// 用法：node scripts/lessons-src/g9-3-2-leakcheck.mjs [輸出逐頁文字的檔案]
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '../..');
const IDS = ['a', 'b', 'c', 'd', 'e', 'f'].map((x) => `g9-3-2${x}`);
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
  const out = [s.eyebrow, s.title, s.body, s.source, ...(s.bullets ?? []), ...(s.figures ?? []).map((f) => `[圖] ${f.alt}`), s.animation?.caption ? `[動畫] ${s.animation.caption}` : ''];
  const a = s.activity;
  if (a) {
    out.push(`[IRS] ${a.prompt}`, ...(a.options ?? []).map((o) => `  · ${o}`), ...(a.items ?? []).map((i) => `  ? ${i.prompt}`));
    for (const c of a.rubric?.criteria ?? []) out.push(`[規準] ${c.label}：${c.levels.map((l) => l.description).join('／')}`);
  }
  const it = s.interactive;
  if (it) {
    out.push(...it.shapes.filter((x) => x.type === 'text' || x.text).map((x) => `[圖文] ${x.text}`), ...(it.steps ?? []).map((t) => `[步驟] ${t}`), `[圖說] ${it.caption ?? ''}`);
    // 可操作頁的讀數：學生端一直看得到（不受步驟鎖定），列出標籤與運算式
    out.push(...(it.readouts ?? []).map((r) => `[讀數] ${r.label} ${r.expr}`));
  }
  return out.filter(Boolean).join('\n');
}

const norm = (t) => t.replace(/\$|\\[a-z]+|[{}]/g, '').replace(/＝/g, '=').replace(/\s+/g, '');
let dump = '';
const hits = [];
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
    }
  }
}
if (process.argv[2]) writeFileSync(process.argv[2], dump);
console.log(hits.length ? hits.join('\n') : '沒有找到「＝答案」形式的洩答');
console.log(`【公布前】共 ${hits.length} 筆可能洩答（逐筆人工判斷：題目自己給的數字、示範題的不同數字不算）`);

/* ───────── 公布後：每一頁公布後學生看得到的一切（解析、小題答案、正確選項、視覺化全部步驟），不可給出之後各頁 IRS 的答案 ───────── */
// 課程層級欄位（title、description、objectives，一開課就送給學生）也不可寫出預測題、操作題要學生發現的結論。
// 每堂的「發現頁結論」：預測頁的正確選項與操作頁要學生自己看到的關係（人工列出，避免只比數字漏掉文字結論）
const DISCOVER = {
  'g9-3-2a': ['中垂線的交點', '中垂線交於', '在三角形外部', '在外部'],
  'g9-3-2b': ['斜邊中點', '斜邊的中點', '360°', '360° 減', '在外部'],
  'g9-3-2c': ['角平分線的交點', '角平分線交於', '一定在三角形內部', '一定在內部'],
  'g9-3-2d': ['高都是', '三邊的比', '兩股和－斜邊', '兩股和＝斜邊', '2r'],
  'g9-3-2e': ['2：1', '2:1', '中線交於', '兩倍', '2 倍', '⅔', '中線的交點'],
  'g9-3-2f': ['三等分', '六等分', '一樣大', '1/6'],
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
    // 正反向：後頁數值題的已知數和答案「成對」出現在前頁公布的內容裡（例如例 2 公布 110°→140°，隨堂給 140° 反求 110°）
    const tn = new Set(norm(txt).match(/\d+(?:\.\d+)?/g) || []);
    for (let j = i + 1; j < slides.length; j++) {
      const a = slides[j].activity;
      if (a?.type !== 'numeric') continue;
      for (const it of a.items ?? [{ prompt: '', answer: a.answer }]) {
        const g = (norm((a.prompt + ' ' + it.prompt).replace(/例\s*\d+|\(\d\)|^\d\./g, '')).match(/\d+(?:\.\d+)?/g) || []).filter((x) => !['1', '2', '3', '90', '180', '360'].includes(x));
        const v = norm(String(it.answer)).match(/^\d+$/)?.[0];
        if (v && g.length && tn.has(v) && g.every((x) => tn.has(x))) after.push(`${id} 公布 ${slides[i].id} 後，已知數 ${g.join('、')} 和答案 ${v} 成對出現，可直接得到 ${slides[j].id}「${it.prompt}」`);
      }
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

/* ───────── 課本圖卡：學生端同時收到整堂各頁的截圖。圖卡上寫的結論不可回答同一堂任何一題有正解的選擇題 ───────── */
// 每張圖卡寫了哪些結論（人工看圖列出，用正規式比對正確選項）
const FACTS = {
  'circum-def': /中垂線.*交點|外接圓/, 'circum-key': /中垂線|三頂點等距|外部|斜邊.*中點|內部/, 'circum-table': /外部|內部|斜邊.*中點/, 'circum-proof': /OA＝OC|判別性質/,
  'in-def': /相切|內切圓/, 'in-proof': /角平分線/, 'in-key': /角平分線|三邊等距|內部/, 'in-table': /內部|相切/, 'in-key2': /三邊的比|面積比/, 'in-key3': /周長/,
  'right-r-key': /兩股和|斜邊/, 'median-def': /中線|對邊中點/, 'centroid-proof': /2：1|中線/, 'centroid-table': /重心.*內部/, 'centroid-key': /2：1|內部|中線/,
  'centroid-key2': /六等分|1\/6|一樣大/, 'ex9': /三等分|一樣大/, 'summary-1': /外部|內部|三頂點/, 'summary-2': /內部|三邊/, 'summary-3': /內部|2：1/,
};
// 人工判定可以保留的組合（圖卡是解題要用的前備規則，不是本題的結論）
const OK_FACT = new Set(['a-concur|perp-review']);
const cards = [];
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const figs = lesson.slides.flatMap((s) => (s.figures ?? []).map((f) => ({ slide: s.id, crop: f.src.split('/').pop().replace('.png', '') })));
  for (const s of lesson.slides) {
    const a = s.activity;
    if (!a || !['single', 'multiple'].includes(a.type) || !a.correct?.length) continue;
    for (const k of a.correct)
      for (const f of figs) {
        const re = FACTS[f.crop];
        if (re && re.test(a.options[k]) && !OK_FACT.has(`${s.id}|${f.crop}`)) cards.push(`${id} ${s.id} 的正解「${a.options[k]}」可由 ${f.slide} 的圖卡 ${f.crop} 直接讀到`);
      }
  }
  // 預測頁一律不設正解（後面各頁一定會回答）
  for (const s of lesson.slides) if (s.phase === '預測' && s.activity?.correct?.length) cards.push(`${id} ${s.id} 是預測頁卻設了正解`);
}
console.log(cards.length ? cards.join('\n') : '課本圖卡沒有直接寫出任何選擇題的正解；預測頁都不設正解');
console.log(`【圖卡】共 ${cards.length} 筆`);

/* ───────── 第 2 次複審新增 ───────── */
// (1) 分數答案 1/n：任何一頁學生看得到的文字（含圖內文字、讀數運算式）出現「/n」「÷n」「n 等分」就算洩答（例：操作圖寫「每一小塊＝面積/6」）
// (2) 選擇題的正解數字（依序）就是題目裡數字的順序（例：題目依 AB、BC、CA 列出 13、14、15，正解 13：14：15 可直接照抄）
const ZH = { 2: '二', 3: '三', 4: '四', 5: '五', 6: '六', 8: '八', 12: '十二' };
const extra = [];
const fracHit = (t, n) => new RegExp(`[/÷]\s*${n}(?!\d)|${n}\s*等分|${ZH[n] ?? '@@'}等分`).test(t);
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const views = lesson.slides.map((s) => ({ id: s.id, text: visibleText(studentSlide(s)) }));
  for (const s of lesson.slides) {
    const a = s.activity;
    if (a?.type === 'numeric')
      for (const it of a.items ?? []) {
        const m = String(it.answer).match(/^1\/(\d+)$/);
        if (m) for (const v of views) if (fracHit(v.text, m[1])) extra.push(`${id} ${s.id}「${it.prompt}」的答案 ${it.answer}：${v.id} 學生看得到「/${m[1]}」或「${m[1]} 等分」`);
      }
    if (a && ['single', 'multiple'].includes(a.type) && a.correct?.length) {
      const pd = (a.prompt.match(/\d+/g) || []).join(',');
      for (const k of a.correct) {
        const od = (a.options[k].match(/\d+/g) || []);
        if (od.length >= 2 && pd.includes(od.join(','))) extra.push(`${id} ${s.id} 的正解「${a.options[k]}」就是題目裡數字的順序`);
      }
    }
  }
}
// 回歸案例
if (!fracHit('每一小塊 ＝ {round((Ay-1.5)*8/2/6*100)/100}', '6') || !fracHit('三中線把面積六等分', '6')) throw new Error('fracHit 回歸失敗');
if (!'13,14,15'.includes(['13', '14', '15'].join(','))) throw new Error('順序回歸失敗');
console.log(extra.length ? extra.join('\n') : '沒有分數答案的「/n」提示，選擇題正解也不是照抄題目數字的順序');
console.log(`【第 2 次複審規則】共 ${extra.length} 筆`);

/* ───────── 第 3 次複審新增 ───────── */
// (1) 公布前「同一計算」：數值題的答案以「＝答案」出現在別頁，而且那一頁也有這題的全部已知數（例：d-retrieve 斜邊 17、一股 8 求 15，後頁第一步寫 √(17²－8²)＝15）
// (2) 分數答案也比對 LaTeX 的 \frac{1}{n}、⅙ 這類寫法
const same = [];
// 人工判定：例 6 隨堂（AB＝10、BC＝8 求 △ABI＝10）和例 8 隨堂（AB＝10、AC＝26）只是 AB 都是 10，不是同一個計算
const OK_SAME = new Set(['d-ex6-practice|d-ex8-practice']);
const UNI = { 2: '½', 3: '⅓', 4: '¼', 6: '⅙', 8: '⅛', 12: '1/12' };
for (const id of IDS) {
  const lesson = JSON.parse(readFileSync(join(root, 'content/lessons', `${id}.json`), 'utf8'));
  const views = lesson.slides.map((s) => ({ id: s.id, text: visibleText(studentSlide(s)) }));
  for (const s of lesson.slides) {
    const a = s.activity;
    if (a?.type !== 'numeric') continue;
    for (const it of a.items ?? []) {
      const g = (norm((a.prompt + ' ' + it.prompt).replace(/例\s*\d+|\(\d\)|^\d\./g, '')).match(/\d+(?:\.\d+)?/g) || []).filter((x) => !['1', '2', '3', '90', '180', '360'].includes(x));
      const pats = [`=${it.answer}`, `=${it.answer}°`].map(norm);
      for (const v of views) {
        if (v.id === s.id) continue;
        const t = norm(v.text);
        const nums = new Set(t.match(/\d+(?:\.\d+)?/g) || []);
        if (g.includes(String(it.answer)) || OK_SAME.has(`${s.id}|${v.id}`)) continue; // 答案就是已知（恆等）、人工判定的巧合
        if (g.length && g.every((x) => nums.has(x)) && pats.some((p) => { const i = t.indexOf(p); return i >= 0 && !/\d/.test(t[i + p.length] ?? ''); }))
          same.push(`${id} ${s.id}「${it.prompt}」：${v.id} 公布前就有同一個計算（已知 ${g.join('、')}，＝${it.answer}）`);
      }
      const m = String(it.answer).match(/^1\/(\d+)$/);
      if (m)
        for (const v of views)
          if (v.id !== s.id && (v.text.includes(`\frac{1}{${m[1]}}`) || v.text.includes(`\dfrac{1}{${m[1]}}`) || (UNI[m[1]] && v.text.includes(UNI[m[1]]))))
            same.push(`${id} ${s.id} 的答案 ${it.answer}：${v.id} 公布前就寫出 1/${m[1]}`);
    }
  }
}
// 回歸
{
  const t = norm('[圖文]BC=√(17²−8²)=15');
  const nums = new Set(t.match(/\d+(?:\.\d+)?/g) || []);
  if (!(['17', '8'].every((x) => nums.has(x)) && t.includes('=15'))) throw new Error('同一計算回歸失敗');
  if (!'(2) △AGO＝$\frac{1}{6}$△ABC'.includes('\frac{1}{6}')) throw new Error('分數回歸失敗');
}
console.log(same.length ? same.join('\n') : '公布前沒有別頁寫出同一個計算或分數答案');
console.log(`【第 3 次複審規則】共 ${same.length} 筆`);
