// 數感練功坊（前端）：老師的「練功坊後台」（題庫篩選、組卷、列印、派卷、成績）與學生的作答、看結果。
// 資料都經過 /api/practice/*（Worker＋D1）；答案、詳解只在交卷後依公布規則從伺服器拿到。說明見 docs/PRACTICE.md。
import type {
  BankFacets,
  BankFilter,
  BankQuestion,
  Classroom,
  WorkshopAssignment,
  WorkshopExam,
  WorkshopGrades,
  WorkshopStudentItem,
  WorkshopStudentView,
} from '../shared/types';
import { ApiError, api, escape as esc, serverTime } from './api';
import { icon } from './icons';
import { md } from './math';

interface Helpers {
  toast(message: string, error?: boolean): void;
  modal(title: string, body: string, size?: '' | 'wide' | 'full'): void;
  closeModal(): void;
  navigate(path: string): void;
  shell(active: string, title: string, body: string, actions?: string): void;
  classes(): Classroom[];
  brand(): string;
  /** 目前登入的老師 ID（組卷籃依老師分開存）。 */
  userId(): string;
}
let H: Helpers;
export function initWorkshopUi(h: Helpers) {
  H = h;
}
const btn = (label: string, action: string, style = 'primary', glyph = '', attrs = '') =>
  `<button type="button" class="btn ${style}" data-action="${action}" ${attrs}>${glyph ? icon(glyph) : ''}<span>${label}</span></button>`;
const tag = (label: string, cls = '') => `<span class="tag ${cls}">${label}</span>`;
const pct = (v: number | null | undefined) => (v === null || v === undefined ? '—' : `${Math.round(v * 100)}%`);
const dateTime = (ms: number) => new Date(ms).toLocaleString('zh-TW', { timeZone: 'Asia/Taipei', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false });
/** 分數：0 是合法值（不用 ||）。小數只留到一位。 */
const scoreText = (n: number | undefined | null) => (n === undefined || n === null ? '—' : String(Math.round(n * 10) / 10));
const text = (s: string) => `<span class="ws-text">${md(s)}</span>`;
/** <input type="datetime-local"> 的值（本機時間）。 */
function localInput(ms: number) {
  const d = new Date(ms - new Date(ms).getTimezoneOffset() * 60_000);
  return d.toISOString().slice(0, 16);
}
const QTYPE_LABEL = { choice: '選擇', essay: '非選' } as const;

/* ═════════════ 老師：練功坊後台 ═════════════ */
let facets: BankFacets | null = null;
let bank: { filter: BankFilter; page: number; total: number; items: BankQuestion[] } = { filter: { qtype: 'choice' }, page: 1, total: 0, items: [] };
const PAGE = 20;
/** 組卷籃（存在瀏覽器裡，換頁不會不見）。examId：正在編輯的考卷（還沒派過才能存回）。 */
interface Cart {
  title: string;
  points: number;
  ids: string[];
  examId?: string;
}
const cartKey = () => `mck-ws-cart:${H.userId()}`;
let cart: Cart = { title: '', points: 1, ids: [] };
let cartOwner = '';
const known = new Map<string, BankQuestion>();
/** 登出、換人：清掉老師端記憶體裡的題庫（含答案、詳解）、成績與組卷籃（共用 iPad 換人時不會看到上一位的資料）。 */
export function resetWorkshop() {
  renderSeq++;
  facets = null;
  bank = { filter: { qtype: 'choice' }, page: 1, total: 0, items: [] };
  known.clear();
  grades = null;
  cart = { title: '', points: 1, ids: [] };
  cartOwner = '';
  leaveStudentWorkshop();
  // 登出：這台裝置上沒存到的答案也清掉（共用 iPad，下一位看不到）
  clearPendingAnswers();
}
function ensureCart() {
  if (cartOwner === H.userId()) return;
  cartOwner = H.userId();
  cart = loadCart();
}
function loadCart(): Cart {
  try {
    const c = JSON.parse(localStorage.getItem(cartKey()) || 'null');
    if (c && Array.isArray(c.ids)) return { title: String(c.title || ''), points: Number(c.points) >= 0 ? Number(c.points) : 1, ids: c.ids.map(String).slice(0, 60), examId: c.examId ? String(c.examId) : undefined };
  } catch {}
  return { title: '', points: 1, ids: [] };
}
function saveCart() {
  if (cartOwner) localStorage.setItem(cartKey(), JSON.stringify(cart));
}
function tabs(active: string) {
  const t = (id: string, label: string) => `<a href="#/workshop${id ? `/${id}` : ''}" class="ws-tab ${active === id ? 'selected' : ''}" ${active === id ? 'aria-current="page"' : ''}>${label}</a>`;
  return `<nav class="ws-tabs" aria-label="練功坊">${t('', '題庫組卷')}${t('exams', '考卷')}${t('assign', '派卷與成績')}</nav>`;
}
/**
 * 每次畫老師頁面（或登出、換人）都換號；等回覆期間號碼變了，這份回覆不寫快取、不畫。
 * 每個畫面函式在開始時記下自己的號碼（seq），回覆回來再比。
 */
let renderSeq = 0;
let seq = 0;
const begin = () => (seq = ++renderSeq);
const alive = (mine: number) => mine === renderSeq;
export async function renderWorkshop(route: string) {
  begin();
  ensureCart();
  const parts = route.split('/'); // ['', 'workshop', sub, id, mode]
  const sub = parts[2] || '';
  if (sub === 'exams') return renderExams();
  if (sub === 'assign') return renderAssignments();
  if (sub === 'grades' && parts[3]) return renderGrades(parts[3]);
  if (sub === 'print' && parts[3]) return renderPrint(parts[3], parts[4] === 'key');
  return renderBank();
}

/* ───── 題庫組卷 ───── */
async function loadFacets() {
  const mine = renderSeq;
  if (facets) return facets;
  const f = await api<BankFacets>('/practice/bank/facets');
  if (alive(mine)) facets = f;
  return f;
}
function filterQuery(f: BankFilter) {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(f)) if (v !== undefined && v !== '') qs.set(k, String(v));
  return qs;
}
async function loadBank() {
  const qs = filterQuery(bank.filter);
  qs.set('page', String(bank.page));
  qs.set('size', String(PAGE));
  const mine = renderSeq;
  const r = await api<{ total: number; items: BankQuestion[] }>(`/practice/bank?${qs}`);
  if (!alive(mine)) return;
  bank.total = r.total;
  bank.items = r.items;
  for (const q of r.items) known.set(q.id, q);
}
async function ensureKnown(ids: string[]) {
  const missing = ids.filter((id) => !known.has(id));
  if (!missing.length) return;
  const mine = renderSeq;
  const r = await api<{ items: BankQuestion[] }>('/practice/bank/lookup', 'POST', { ids: missing });
  if (!alive(mine)) return;
  for (const q of r.items) known.set(q.id, q);
}
function selectHtml(name: string, label: string, options: [string, string][], value: unknown, all = '全部') {
  return `<label>${label}<select name="${name}" data-testid="ws-filter-${name}"><option value="">${all}</option>${options.map(([v, t]) => `<option value="${esc(v)}" ${String(value ?? '') === v ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;
}
function filtersHtml(fc: BankFacets) {
  const f = bank.filter;
  const chapters = fc.books.filter((b) => !f.book || b.book === f.book).flatMap((b) => b.chapters);
  const sets = fc.sources.filter((s) => !f.source || s.source === f.source).flatMap((s) => s.sets);
  return `<form class="ws-filters" id="ws-filter" data-testid="ws-filters">
${selectHtml('source', '來源', fc.sources.map((s) => [s.source, s.source]), f.source)}
${selectHtml('sourceSet', '卷別', sets.map((s) => [s, s]), f.sourceSet)}
${selectHtml('year', '年度', fc.years.map((y) => [String(y), `${y} 年`]), f.year)}
${selectHtml('book', '冊別', fc.books.map((b) => [b.book, b.book.replace(/^B/, '第 ') + (b.book.startsWith('B') ? ' 冊' : '')]), f.book)}
${selectHtml('chapter', '章節', [...new Set(chapters)].map((c) => [c, c]), f.chapter)}
${selectHtml('code', '課綱代碼', fc.codes.map((c) => [c.code, `${c.code} ${c.text.slice(0, 24)}${c.text.length > 24 ? '…' : ''}`]), f.code)}
${selectHtml('difficulty', '難度', fc.difficulties.map((d) => [d, d]), f.difficulty)}
${selectHtml('passBand', '全國通過率', [['high', '高通過率（≥70%）'], ['mid', '中通過率（45–69%）'], ['low', '低通過率（<45%）']], f.passBand)}
${selectHtml('qtype', '題型', [['choice', '選擇題'], ['essay', '非選題（第二階段才能出卷）']], f.qtype)}
<label class="ws-kw">關鍵字<input name="q" type="search" value="${esc(f.q || '')}" placeholder="題號、主題、題幹、詳解" data-testid="ws-filter-q"></label>
<div class="actions">${btn('搜尋', 'ws-search', 'primary', 'eye', 'data-testid="ws-search"')}${btn('清除條件', 'ws-clear', 'quiet', 'erase')}</div>
</form>`;
}
function qMeta(q: BankQuestion) {
  const rateTag = q.passRate !== null && q.passRate !== undefined ? tag(`通過率 ${Math.round(q.passRate * 100)}%`) : '';
  return `${tag(esc(q.source))}${tag(esc(q.sourceSet))}${q.book ? tag(esc(q.book)) : ''}${q.difficulty ? tag(esc(q.difficulty), q.difficulty === '難' ? 'red' : q.difficulty === '中' ? 'amber' : 'green') : ''}${rateTag}${q.qtype === 'essay' ? tag('非選', 'warn') : ''}`;
}
function qCard(q: BankQuestion) {
  const inCart = cart.ids.includes(q.id);
  return `<article class="ws-q ${inCart ? 'picked' : ''}" data-testid="ws-q" data-id="${esc(q.id)}"><button type="button" class="ws-thumb" data-action="ws-detail" data-id="${esc(q.id)}" aria-label="看 ${esc(q.id)} 的題目與詳解"><img loading="lazy" alt="${esc(q.id)} 題目圖" src="${esc(q.image)}"></button><div class="ws-q-body"><strong>${esc(q.id)}</strong><div class="ws-tags">${qMeta(q)}</div><p>${esc(q.chapter)}${q.section ? `・${esc(q.section)}` : ''}</p><p class="muted small-text">${esc(q.topic)}・${esc([...q.codes, ...q.perf].join(' '))}</p></div><div class="ws-q-act">${q.qtype === 'choice' ? (inCart ? btn('移出', 'ws-cart-remove', 'secondary', 'x', `data-id="${esc(q.id)}"`) : btn('選入', 'ws-cart-add', 'primary', 'plus', `data-id="${esc(q.id)}" data-testid="ws-add"`)) : '<span class="muted small-text">第二階段</span>'}</div></article>`;
}
function cartHtml() {
  const rows = cart.ids
    .map((id, i) => {
      const q = known.get(id);
      return `<li data-testid="ws-cart-item"><span class="ws-n">${i + 1}</span><span class="ws-cart-id"><strong>${esc(id)}</strong><small>${esc(q?.topic || '')}</small></span><span class="ws-cart-btns">${btn('', 'ws-cart-up', 'icon-btn', 'prev', `data-id="${esc(id)}" aria-label="往前" ${i === 0 ? 'disabled' : ''}`)}${btn('', 'ws-cart-down', 'icon-btn', 'next', `data-id="${esc(id)}" aria-label="往後" ${i === cart.ids.length - 1 ? 'disabled' : ''}`)}${btn('', 'ws-cart-remove', 'icon-btn', 'x', `data-id="${esc(id)}" aria-label="移出"`)}</span></li>`;
    })
    .join('');
  const editing = cart.examId ? `<p class="muted small-text">正在編輯已存的考卷。${btn('改成新的一份', 'ws-cart-detach', 'quiet', 'plus')}</p>` : '';
  return `<h2>${icon('book')}組卷（${cart.ids.length} 題）</h2>${editing}<label>考卷名稱<input id="ws-title" maxlength="60" value="${esc(cart.title)}" placeholder="例如：九上 1-1 練習" data-testid="ws-title"></label><label class="inline-field">每題配分<input id="ws-points" type="number" min="0" max="100" step="0.5" value="${cart.points}"></label><ol class="ws-cart-list">${rows || '<li class="muted">從左邊勾選題目，或用下面的隨機抽題。</li>'}</ol><div class="ws-random"><label class="inline-field">依目前條件隨機抽<input id="ws-random-n" type="number" min="1" max="60" value="5" data-testid="ws-random-n">題</label>${btn('抽題', 'ws-random', 'secondary', 'dice', 'data-testid="ws-random"')}</div><div class="actions">${btn(cart.examId ? '存回考卷' : '存成考卷', 'ws-save', 'primary', 'save', `data-testid="ws-save" ${cart.ids.length ? '' : 'disabled'}`)}${cart.examId ? btn('另存新卷', 'ws-save-new', 'secondary', 'save') : ''}${btn('清空', 'ws-cart-clear', 'quiet danger', 'trash', cart.ids.length ? '' : 'disabled')}</div>`;
}
function bankListHtml() {
  const pages = Math.max(1, Math.ceil(bank.total / PAGE));
  return `<header class="ws-list-head"><strong data-testid="ws-total">共 ${bank.total} 題</strong><span class="ws-pager">${btn('', 'ws-page', 'icon-btn', 'prev', `data-page="${bank.page - 1}" aria-label="上一頁" ${bank.page <= 1 ? 'disabled' : ''}`)}<span>${bank.page} / ${pages}</span>${btn('', 'ws-page', 'icon-btn', 'next', `data-page="${bank.page + 1}" aria-label="下一頁" ${bank.page >= pages ? 'disabled' : ''}`)}</span></header><div class="ws-q-list">${bank.items.map(qCard).join('') || '<p class="empty-state">沒有符合條件的題目。</p>'}</div>`;
}
async function renderBank() {
  const mine = seq;
  let fc: BankFacets;
  try {
    fc = await loadFacets();
    await Promise.all([loadBank(), ensureKnown(cart.ids)]);
    if (!alive(mine)) return;
  } catch (e) {
    if (!alive(mine)) return;
    return H.shell('workshop', '練功坊後台', `${tabs('')}<section class="panel"><h2>練功坊還不能用</h2><p>${esc((e as Error).message)}</p></section>`);
  }
  H.shell(
    'workshop',
    '練功坊後台',
    `${tabs('')}<div class="ws-layout"><section class="panel ws-filter-panel">${filtersHtml(fc)}<p class="muted small-text">題庫共 ${fc.total} 題。題目正本在專案的 809 題庫 JSON，網站只篩選、組卷，不改題目內容。</p></section><section class="panel ws-results" id="ws-results">${bankListHtml()}</section><aside class="panel ws-cart" id="ws-cart" data-testid="ws-cart">${cartHtml()}</aside></div>`,
  );
  bindBank();
}
function bindBank() {
  const form = document.querySelector<HTMLFormElement>('#ws-filter');
  form?.addEventListener('change', (e) => {
    const t = e.target as HTMLElement;
    if (t.tagName === 'SELECT') void applyFilter(t.getAttribute('name'));
  });
  form?.addEventListener('submit', (e) => {
    e.preventDefault();
    void applyFilter('q');
  });
  document.querySelector<HTMLInputElement>('#ws-title')?.addEventListener('input', (e) => {
    cart.title = (e.target as HTMLInputElement).value;
    saveCart();
  });
  document.querySelector<HTMLInputElement>('#ws-points')?.addEventListener('change', (e) => {
    const v = Number((e.target as HTMLInputElement).value);
    cart.points = Number.isFinite(v) && v >= 0 && v <= 100 ? v : 1;
    saveCart();
  });
}
function readFilter(): BankFilter {
  const form = document.querySelector<HTMLFormElement>('#ws-filter');
  if (!form) return bank.filter;
  const data = new FormData(form);
  const f: BankFilter = {};
  for (const [k, v] of data) {
    const s = String(v).trim();
    if (!s) continue;
    if (k === 'year') f.year = Number(s);
    else (f as Record<string, string>)[k] = s;
  }
  return f;
}
async function applyFilter(changed: string | null) {
  const f = readFilter();
  // 換冊別：章節清掉；換來源：卷別清掉
  if (changed === 'book') delete f.chapter;
  if (changed === 'source') delete f.sourceSet;
  bank.filter = f;
  bank.page = 1;
  await refreshBank(changed === 'book' || changed === 'source');
}
async function refreshBank(filters = false) {
  try {
    await loadBank();
  } catch (e) {
    return H.toast((e as Error).message, true);
  }
  const list = document.querySelector('#ws-results');
  if (list) list.innerHTML = bankListHtml();
  if (filters && facets) {
    const panel = document.querySelector('.ws-filter-panel form');
    if (panel) {
      panel.outerHTML = filtersHtml(facets);
      bindBank();
    }
  }
}
function refreshCart() {
  const el = document.querySelector('#ws-cart');
  if (el) el.innerHTML = cartHtml();
  document.querySelector<HTMLInputElement>('#ws-title')?.addEventListener('input', (e) => {
    cart.title = (e.target as HTMLInputElement).value;
    saveCart();
  });
  document.querySelector<HTMLInputElement>('#ws-points')?.addEventListener('change', (e) => {
    const v = Number((e.target as HTMLInputElement).value);
    cart.points = Number.isFinite(v) && v >= 0 && v <= 100 ? v : 1;
    saveCart();
  });
  const list = document.querySelector('#ws-results');
  if (list) list.innerHTML = bankListHtml();
}
function detailHtml(q: BankQuestion) {
  return `<div class="ws-detail" data-testid="ws-detail"><div class="ws-tags">${qMeta(q)}${tag(esc(QTYPE_LABEL[q.qtype]))}</div><p class="muted">${esc(q.sourceNote || '')}</p><img class="ws-full" alt="${esc(q.id)} 題目圖" src="${esc(q.image)}"><dl class="ws-dl"><dt>答案</dt><dd data-testid="ws-detail-answer">${q.qtype === 'choice' ? `(${esc(q.answer)})` : text(q.answerRich || q.answer)}</dd><dt>章節</dt><dd>${esc(q.book)} ${esc(q.chapter)} ${esc(q.section)}</dd><dt>課綱</dt><dd>${esc([...q.perf, ...q.codes].join('、'))}</dd><dt>詳解</dt><dd>${text(q.solution)}</dd>${q.steps.length ? `<dt>逐步引導</dt><dd><ol>${q.steps.map((s) => `<li>${text(s)}</li>`).join('')}</ol></dd>` : ''}${q.trap ? `<dt>易錯提醒</dt><dd>${text(q.trap)}</dd>` : ''}</dl>${q.solutionImage ? `<img class="ws-full" alt="詳解圖" src="${esc(q.solutionImage)}">` : ''}</div>`;
}

/* ───── 考卷 ───── */
interface ExamRow {
  id: string;
  title: string;
  note: string;
  createdAt: number;
  updatedAt: number;
  questionCount: number;
  assigned: number;
}
async function renderExams() {
  const mine = seq;
  const { exams } = await api<{ exams: ExamRow[] }>('/practice/exams');
  if (!alive(mine)) return;
  const rows = exams
    .map(
      (e) =>
        `<tr data-testid="ws-exam-row"><td><strong>${esc(e.title)}</strong>${e.note ? `<small>${esc(e.note)}</small>` : ''}</td><td>${e.questionCount} 題</td><td>${e.assigned ? `派出 ${e.assigned} 次` : '還沒派'}</td><td>${dateTime(e.updatedAt)}</td><td><div class="actions">${btn('派卷', 'ws-assign', 'primary', 'users', `data-id="${esc(e.id)}" data-title="${esc(e.title)}" data-testid="ws-assign"`)}${btn('題目卷', 'ws-print', 'quiet', 'download', `data-id="${esc(e.id)}"`)}${btn('解答卷', 'ws-print-key', 'quiet', 'download', `data-id="${esc(e.id)}"`)}${btn(e.assigned ? '複製成新卷' : '編輯', 'ws-edit', 'quiet', 'pen', `data-id="${esc(e.id)}" data-copy="${e.assigned ? '1' : ''}"`)}${e.assigned ? '' : btn('刪除', 'ws-exam-delete', 'quiet danger', 'trash', `data-id="${esc(e.id)}"`)}</div></td></tr>`,
    )
    .join('');
  H.shell('workshop', '練功坊後台', `${tabs('exams')}<section class="panel"><div class="table-wrap"><table data-testid="ws-exams"><thead><tr><th>考卷</th><th>題數</th><th>派卷</th><th>更新</th><th>操作</th></tr></thead><tbody>${rows || '<tr><td colspan="5" class="empty-state">還沒有考卷。到「題庫組卷」選題後存成考卷。</td></tr>'}</tbody></table></div></section><p class="muted small-text">派出去的考卷不能再改題目（學生作答中不會換題）；要改請按「複製成新卷」。</p>`);
}
function assignModal(examId: string, title: string) {
  const classes = H.classes();
  const now = Date.now();
  const due = new Date(now + 7 * 86400_000);
  due.setHours(22, 0, 0, 0);
  H.modal(
    `派卷：${esc(title)}`,
    `<form id="ws-assign-form" class="ws-assign" data-testid="ws-assign-form" data-exam="${esc(examId)}"><fieldset><legend>派給哪些班</legend>${classes.map((c) => `<label class="ws-check"><input type="checkbox" name="classId" value="${esc(c.id)}">${esc(c.name)}（${c.seats} 人）</label>`).join('') || '<p class="muted">先到「班級」建立班級。</p>'}</fieldset><div class="field-row"><label>開放時間<input type="datetime-local" name="opensAt" value="${localInput(now)}" required></label><label>截止時間<input type="datetime-local" name="dueAt" value="${localInput(due.getTime())}" required data-testid="ws-due"></label></div><label>詳解什麼時候給學生看<select name="reveal"><option value="submit">交卷後馬上看（對錯＋詳解）</option><option value="due">截止後才看（交卷後先只看分數）</option></select></label><div class="actions">${btn('派出去', 'ws-assign-go', 'primary', 'check', 'data-testid="ws-assign-go"')}</div><p class="muted small-text">學生登入後在等待室的「練功坊」看到這份卷，可以中途離開再回來接續；截止時還沒交的卷，系統用已作答的部分自動收卷。</p></form>`,
  );
}

/* ───── 派卷與成績 ───── */
async function renderAssignments() {
  const mine = seq;
  const { assignments, serverNow } = await api<{ assignments: WorkshopAssignment[]; serverNow: number }>('/practice/assignments');
  if (!alive(mine)) return;
  const state = (a: WorkshopAssignment) => (a.classMissing ? tag('班級已刪除', 'red') : serverNow < a.opensAt ? tag('未開放') : serverNow < a.dueAt ? tag('進行中', 'green') : tag('已截止', 'amber'));
  const rows = assignments
    .map(
      (a) =>
        `<tr data-testid="ws-assignment-row"><td><strong>${esc(a.title)}</strong><small>${esc(a.className)}・${a.questionCount} 題</small></td><td>${dateTime(a.opensAt)}</td><td>${dateTime(a.dueAt)}</td><td>${state(a)}</td><td>${a.submitted ?? 0} / ${a.seats ?? 0}${a.started ? `<small>作答中 ${a.started}</small>` : ''}</td><td><div class="actions">${a.classMissing ? '' : btn('成績', 'ws-grades', 'primary', 'chart', `data-id="${esc(a.id)}" data-testid="ws-grades"`)}${a.classMissing ? '' : btn('改時間', 'ws-extend', 'quiet', 'clock', `data-id="${esc(a.id)}" data-opens="${a.opensAt}" data-due="${a.dueAt}" data-reveal="${a.reveal}"`)}${btn('刪除', 'ws-as-delete', 'quiet danger', 'trash', `data-id="${esc(a.id)}" data-title="${esc(`${a.className} ${a.title}`)}"`)}</div></td></tr>`,
    )
    .join('');
  H.shell('workshop', '練功坊後台', `${tabs('assign')}<section class="panel"><div class="table-wrap"><table data-testid="ws-assignments"><thead><tr><th>考卷與班級</th><th>開放</th><th>截止</th><th>狀態</th><th>已交卷</th><th>操作</th></tr></thead><tbody>${rows || '<tr><td colspan="6" class="empty-state">還沒有派卷。到「考卷」按「派卷」。</td></tr>'}</tbody></table></div></section>`);
}
let grades: WorkshopGrades | null = null;
async function renderGrades(id: string) {
  const mine = seq;
  const g = await api<WorkshopGrades>(`/practice/assignments/${encodeURIComponent(id)}/grades`);
  if (!alive(mine)) return;
  grades = g;
  const head = g.items.map((i) => `<th title="${esc(i.questionId)} ${esc(i.topic)}">${i.position}<small>(${esc(i.answer)})</small></th>`).join('');
  const rateRow = g.items.map((i) => `<td class="ws-rate" style="--r:${i.correctRate ?? 0}">${pct(i.correctRate)}</td>`).join('');
  const rows = g.students
    .map((s) => {
      const status = s.status === 'submitted' ? tag(s.autoSubmitted ? '系統收卷' : '已交卷', 'green') : s.status === 'started' ? tag('作答中', 'amber') : tag('未作答');
      const cells = g.items
        .map((i) => {
          if (s.status !== 'submitted') return '<td></td>';
          const ans = s.answers?.[String(i.position)] || '';
          const m = s.marks?.[String(i.position)];
          return `<td class="ws-cell ${m === true ? 'ok' : m === false ? 'no' : ''}">${esc(ans || '—')}</td>`;
        })
        .join('');
      return `<tr data-testid="ws-grade-row" data-seat="${s.seat}"><th>${s.seat}</th><td>${status}</td><td data-testid="ws-score">${s.status === 'submitted' ? `${scoreText(s.score)} / ${scoreText(s.maxScore)}` : '—'}</td><td>${s.submittedAt ? dateTime(s.submittedAt) : ''}</td>${cells}<td>${s.status !== 'none' ? btn('重新作答', 'ws-reset', 'quiet', 'undo', `data-seat="${s.seat}"`) : ''}</td></tr>`;
    })
    .join('');
  const picks = g.items
    .map((i) => `<li><strong>${i.position}.</strong> ${esc(i.questionId)}・答案 (${esc(i.answer)})・答對率 ${pct(i.correctRate)}<span class="ws-picks">${['A', 'B', 'C', 'D'].map((o) => `<i class="${o === i.answer ? 'ok' : ''}">${o} ${i.picks[o] ?? 0}</i>`).join('')}</span></li>`)
    .join('');
  const a = g.assignment;
  H.shell(
    'workshop',
    `${esc(a.className)}・${esc(a.title)}`,
    `${tabs('assign')}<p class="muted">開放 ${dateTime(a.opensAt)}・截止 ${dateTime(a.dueAt)}・已交卷 ${a.submitted ?? 0} / ${a.seats ?? 0}・平均答對 <strong data-testid="ws-average">${pct(g.average)}</strong></p><section class="panel"><div class="table-wrap ws-grade-wrap"><table class="ws-grades" data-testid="ws-grades-table"><thead><tr><th>座號</th><th>狀態</th><th>得分</th><th>交卷</th>${head}<th></th></tr></thead><tbody>${rows}<tr class="ws-rate-row"><th colspan="4">答對率</th>${rateRow}<td></td></tr></tbody></table></div></section><section class="panel"><h2>逐題選項分布</h2><ul class="ws-pick-list">${picks}</ul></section>`,
    `${btn('返回', 'ws-back-assign', 'secondary', 'back')}${btn('重新整理', 'ws-grades', 'quiet', 'undo', `data-id="${esc(a.id)}"`)}${btn('下載 CSV', 'ws-csv', 'primary', 'download', `data-id="${esc(a.id)}" data-testid="ws-csv"`)}`,
  );
}

/* ───── 列印 ───── */
async function renderPrint(examId: string, key: boolean) {
  const mine = seq;
  const r = await api<{ exam: WorkshopExam; questions: BankQuestion[] }>(`/practice/exams/${encodeURIComponent(examId)}`);
  if (!alive(mine)) return;
  const app = document.querySelector<HTMLElement>('#app')!;
  app.className = 'ws-print-page';
  const total = r.exam.items.reduce((n, i) => n + i.points, 0);
  const body = r.questions
    .map((q, i) => {
      const item = r.exam.items[i];
      const head = `<div class="ws-print-num">${i + 1}.<small>（${scoreText(item?.points)} 分）</small></div>`;
      if (!key) return `<section class="ws-print-q">${head}<img alt="第 ${i + 1} 題" src="${esc(q.image)}"></section>`;
      return `<section class="ws-print-q key">${head}<div><p><strong>答案 (${esc(q.answer)})</strong>　<small>${esc(q.id)}・${esc(q.chapter)}</small></p><p>${text(q.solution)}</p>${q.trap ? `<p class="muted">易錯：${text(q.trap)}</p>` : ''}${q.solutionImage ? `<img alt="詳解圖" src="${esc(q.solutionImage)}">` : ''}</div></section>`;
    })
    .join('');
  app.innerHTML = `<div class="ws-print-bar no-print">${btn('返回', 'ws-print-back', 'secondary', 'back')}${btn('列印', 'ws-print-go', 'primary', 'download', 'data-testid="ws-print-go"')}<span class="muted">${key ? '解答卷（老師用）' : '題目卷'}・${r.questions.length} 題・滿分 ${scoreText(total)}</span></div><article class="ws-print-sheet" data-testid="ws-print-sheet"><header><h1>${esc(r.exam.title)}${key ? '（解答）' : ''}</h1>${key ? '' : '<p>班級＿＿＿＿　座號＿＿＿＿　得分＿＿＿＿</p>'}</header>${key ? `<p class="ws-key-line">${r.questions.map((q, i) => `${i + 1}.(${esc(q.answer)})`).join('　')}</p>` : ''}${body}</article>`;
}

/* ───── 老師的按鈕 ───── */
export async function workshopAction(el: HTMLElement): Promise<boolean> {
  const act = el.dataset.action || '',
    id = el.dataset.id || '';
  // 按下時的畫面號碼與登入身分：等回覆期間換了頁、登出或換人，回覆就不寫組卷籃、不換頁、不下載
  const mine = renderSeq,
    uid = H.userId();
  const ok = () => mine === renderSeq && uid === H.userId();
  switch (act) {
    case 'ws-search':
      await applyFilter('q');
      return true;
    case 'ws-clear':
      bank.filter = { qtype: 'choice' };
      bank.page = 1;
      await refreshBank(true);
      return true;
    case 'ws-page':
      bank.page = Math.max(1, Number(el.dataset.page) || 1);
      await refreshBank();
      return true;
    case 'ws-detail': {
      await ensureKnown([id]);
      const q = known.get(id);
      if (q && ok()) H.modal(esc(q.id), detailHtml(q), 'wide');
      return true;
    }
    case 'ws-cart-add':
      if (cart.ids.length >= 60) H.toast('一份考卷最多 60 題', true);
      else if (!cart.ids.includes(id)) cart.ids.push(id);
      saveCart();
      refreshCart();
      return true;
    case 'ws-cart-remove':
      cart.ids = cart.ids.filter((x) => x !== id);
      saveCart();
      refreshCart();
      return true;
    case 'ws-cart-up':
    case 'ws-cart-down': {
      const i = cart.ids.indexOf(id),
        j = act === 'ws-cart-up' ? i - 1 : i + 1;
      if (i >= 0 && j >= 0 && j < cart.ids.length) [cart.ids[i], cart.ids[j]] = [cart.ids[j], cart.ids[i]];
      saveCart();
      refreshCart();
      return true;
    }
    case 'ws-cart-clear':
      if (!confirm('清空組卷籃？')) return true;
      cart = { title: '', points: 1, ids: [] };
      saveCart();
      refreshCart();
      return true;
    case 'ws-cart-detach':
      delete cart.examId;
      saveCart();
      refreshCart();
      return true;
    case 'ws-random': {
      const n = Number(document.querySelector<HTMLInputElement>('#ws-random-n')?.value || 5);
      const room = 60 - cart.ids.length;
      if (room <= 0) return (H.toast('一份考卷最多 60 題', true), true);
      const r = await api<{ ids: string[] }>('/practice/bank/random', 'POST', { filter: { ...readFilter(), qtype: undefined }, count: Math.max(1, Math.min(room, n)), exclude: cart.ids });
      if (!ok()) return true;
      if (!r.ids.length) H.toast('目前條件下沒有可以再抽的選擇題', true);
      await ensureKnown(r.ids);
      if (!ok()) return true;
      cart.ids.push(...r.ids);
      saveCart();
      refreshCart();
      if (r.ids.length) H.toast(`抽到 ${r.ids.length} 題`);
      return true;
    }
    case 'ws-save':
    case 'ws-save-new': {
      const title = (document.querySelector<HTMLInputElement>('#ws-title')?.value || cart.title).trim();
      if (!title) return (H.toast('請輸入考卷名稱', true), true);
      cart.title = title;
      const items = cart.ids.map((questionId) => ({ questionId, points: cart.points }));
      const r =
        act === 'ws-save' && cart.examId
          ? await api<{ exam: WorkshopExam }>(`/practice/exams/${encodeURIComponent(cart.examId)}`, 'PUT', { title, items })
          : await api<{ exam: WorkshopExam }>('/practice/exams', 'POST', { title, items });
      if (!ok()) return true;
      cart = { title: '', points: cart.points, ids: [] };
      saveCart();
      H.toast(`已存成考卷「${r.exam.title}」（${r.exam.items.length} 題）`);
      H.navigate('/workshop/exams');
      return true;
    }
    case 'ws-edit': {
      const r = await api<{ exam: WorkshopExam; questions: BankQuestion[] }>(`/practice/exams/${encodeURIComponent(id)}`);
      if (!ok()) return true;
      for (const q of r.questions) known.set(q.id, q);
      const copy = el.dataset.copy === '1';
      cart = { title: copy ? `${r.exam.title}（複製）`.slice(0, 60) : r.exam.title, points: r.exam.items[0]?.points ?? 1, ids: r.exam.items.map((i) => i.questionId), ...(copy ? {} : { examId: r.exam.id }) };
      saveCart();
      H.navigate('/workshop');
      return true;
    }
    case 'ws-exam-delete':
      if (!confirm('刪除這份考卷？')) return true;
      await api(`/practice/exams/${encodeURIComponent(id)}`, 'DELETE');
      if (!ok()) return true;
      if (cart.examId === id) delete cart.examId;
      saveCart();
      await renderExams();
      return true;
    case 'ws-print':
    case 'ws-print-key':
      H.navigate(`/workshop/print/${id}${act === 'ws-print-key' ? '/key' : ''}`);
      return true;
    case 'ws-print-back':
      H.navigate('/workshop/exams');
      return true;
    case 'ws-print-go':
      await waitImages(document.querySelector('.ws-print-sheet'));
      if (!ok()) return true;
      window.print();
      return true;
    case 'ws-assign':
      assignModal(id, el.dataset.title || '');
      return true;
    case 'ws-assign-go': {
      const form = el.closest('form') as HTMLFormElement;
      const data = new FormData(form);
      const classIds = data.getAll('classId').map(String);
      if (!classIds.length) return (H.toast('請勾選班級', true), true);
      const opensAt = new Date(String(data.get('opensAt'))).getTime(),
        dueAt = new Date(String(data.get('dueAt'))).getTime();
      if (!Number.isFinite(opensAt) || !Number.isFinite(dueAt)) return (H.toast('請填開放與截止時間', true), true);
      const r = await api<{ assignments: WorkshopAssignment[] }>('/practice/assignments', 'POST', { examId: form.dataset.exam, classIds, opensAt, dueAt, reveal: data.get('reveal') });
      if (!ok()) return true;
      H.closeModal();
      H.toast(`已派給 ${r.assignments.map((a) => a.className).join('、')}`);
      H.navigate('/workshop/assign');
      return true;
    }
    case 'ws-extend': {
      H.modal(
        '改開放／截止時間',
        `<form class="ws-assign" data-id="${esc(id)}"><div class="field-row"><label>開放時間<input type="datetime-local" name="opensAt" value="${localInput(Number(el.dataset.opens))}"></label><label>截止時間<input type="datetime-local" name="dueAt" value="${localInput(Number(el.dataset.due))}"></label></div><label>詳解什麼時候給學生看<select name="reveal"><option value="submit" ${el.dataset.reveal === 'submit' ? 'selected' : ''}>交卷後馬上看</option><option value="due" ${el.dataset.reveal === 'due' ? 'selected' : ''}>截止後才看</option></select></label><div class="actions">${btn('儲存', 'ws-extend-go', 'primary', 'check')}</div><p class="muted small-text">延長截止：還沒交的同學可以繼續；已經交卷（含系統收卷）的不會重開，要讓某位同學重寫請到成績頁按「重新作答」。</p></form>`,
      );
      return true;
    }
    case 'ws-extend-go': {
      const form = el.closest('form') as HTMLFormElement;
      const data = new FormData(form);
      await api(`/practice/assignments/${encodeURIComponent(form.dataset.id!)}`, 'PATCH', { opensAt: new Date(String(data.get('opensAt'))).getTime(), dueAt: new Date(String(data.get('dueAt'))).getTime(), reveal: data.get('reveal') });
      if (!ok()) return true;
      H.closeModal();
      await renderAssignments();
      return true;
    }
    case 'ws-as-delete':
      if (!confirm(`刪除「${el.dataset.title}」的派卷？學生的作答與成績會一起刪除，不能復原。`)) return true;
      await api(`/practice/assignments/${encodeURIComponent(id)}`, 'DELETE');
      if (!ok()) return true;
      await renderAssignments();
      return true;
    case 'ws-grades':
      if (location.hash === `#/workshop/grades/${id}`) await renderGrades(id);
      else H.navigate(`/workshop/grades/${id}`);
      return true;
    case 'ws-back-assign':
      H.navigate('/workshop/assign');
      return true;
    case 'ws-reset': {
      const seat = el.dataset.seat;
      if (!grades || !confirm(`讓 ${seat} 號重新作答？他這次的答案與成績會刪除。`)) return true;
      const aid = grades.assignment.id;
      await api(`/practice/assignments/${encodeURIComponent(aid)}/attempts/${seat}`, 'DELETE');
      if (!ok()) return true;
      await renderGrades(aid);
      return true;
    }
    case 'ws-csv': {
      const res = await fetch(`/api/practice/assignments/${encodeURIComponent(id)}/grades.csv`, { credentials: 'same-origin' });
      if (!res.ok) throw new Error(((await res.json().catch(() => ({}))) as { error?: string }).error || '下載失敗');
      const blob = await res.blob();
      if (!ok()) return true;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      const g = grades?.assignment;
      a.download = `${(g ? `${g.className}_${g.title}` : '練功坊成績').replace(/[\\/:*?"<>|\s]+/g, '_')}.csv`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
      return true;
    }
  }
  return studentAction(el);
}
function waitImages(root: Element | null) {
  const imgs = [...(root?.querySelectorAll('img') || [])];
  return Promise.all(imgs.map((img) => (img.complete ? null : new Promise((r) => ((img.onload = r), (img.onerror = r))))));
}

/* ═════════════ 學生 ═════════════ */
const STUDENT_STATUS: Record<WorkshopStudentItem['status'], [string, string]> = {
  upcoming: ['還沒開放', ''],
  open: ['可以作答', 'green'],
  started: ['作答中', 'amber'],
  submitted: ['已交卷', 'green'],
  closed: ['已截止', ''],
};
/** 等待室下方的練功坊清單。 */
export async function studentWorkshopHtml(): Promise<string> {
  const r = await api<{ assignments: WorkshopStudentItem[] }>('/practice/student').catch(() => ({ assignments: [] as WorkshopStudentItem[] }));
  // 已截止又沒作答的卷只留最近 3 份，清單才不會太長
  const list = r.assignments.filter((a, i) => a.status !== 'closed' || i < 3).slice(0, 8);
  if (!list.length) return '';
  return `<section class="panel ws-mine" data-testid="ws-mine"><h2>${icon('bolt')}練功坊</h2><ul>${list
    .map((a) => {
      const [label, cls] = STUDENT_STATUS[a.status];
      const badge = a.status === 'submitted' && a.score !== undefined ? `${scoreText(a.score)}/${scoreText(a.maxScore)}` : label;
      return `<li><a href="#/workshop/${esc(a.id)}" data-testid="ws-mine-item"><strong>${esc(a.title)}</strong><small>${a.questionCount} 題・截止 ${dateTime(a.dueAt)}</small></a>${tag(badge, cls)}</li>`;
    })
    .join('')}</ul></section>`;
}

interface Take {
  id: string;
  view: WorkshopStudentView;
  index: number;
  answers: Record<string, string>;
  /** 還沒存到伺服器的題號（交卷時一起送）。 */
  dirty: Set<string>;
  timer?: ReturnType<typeof setInterval>;
  submitting?: boolean;
  /** 時間到自動交卷失敗後，下一次重試的時間（不要每秒重送）。 */
  retryAt?: number;
}
let take: Take | null = null;
let takeToken = 0;
/** 暫存一個接一個送（同一題連點時，舊的請求不會比新的晚到、蓋掉新答案）。 */
let saveChain: Promise<void> = Promise.resolve();
/** 換頁（練功坊裡換子頁也一樣）：老師端在途的回覆作廢。在讀其他資料之前就呼叫，沒有空窗。 */
export function workshopRouteChanged() {
  renderSeq++;
}
/** 離開練功坊（換到別的頁）：老師端在途的回覆作廢，學生作答也停掉。 */
export function leaveWorkshop() {
  renderSeq++;
  leaveStudentWorkshop();
}
/**
 * 沒存到伺服器的答案（網路不穩）先記在這台裝置，離開（含瀏覽器返回、換頁）再回來時補送。
 * 依登入身分與這份作答的 ID 分開；登出時全部清掉（共用 iPad）。
 */
const PENDING_PREFIX = 'mck-ws-pending:';
/** 一題一筆：`<前綴><登入者>:<作答 ID>:<題號>` → 答案（空字串＝取消）。點選時立刻寫、伺服器確認存好同一個值才刪；別的分頁不會整筆蓋掉。 */
const pendingKey = (uid: string, attemptId: string, pos: string) => `${PENDING_PREFIX}${uid}:${attemptId}:${pos}`;
function setPending(uid: string, attemptId: string | undefined, pos: string, value: string) {
  if (!attemptId || !uid || H.userId() !== uid) return;
  try {
    localStorage.setItem(pendingKey(uid, attemptId, pos), value);
  } catch {}
}
function confirmPending(uid: string, attemptId: string | undefined, pos: string, value: string) {
  if (!attemptId || !uid || H.userId() !== uid) return;
  const k = pendingKey(uid, attemptId, pos);
  if (localStorage.getItem(k) === value) localStorage.removeItem(k);
}
function loadPending(attemptId: string): Record<string, string> {
  const prefix = pendingKey(H.userId(), attemptId, '');
  const out: Record<string, string> = {};
  for (const k of Object.keys(localStorage)) if (k.startsWith(prefix)) out[k.slice(prefix.length)] = localStorage.getItem(k) ?? '';
  return out;
}
function dropPending(attemptId: string) {
  const prefix = pendingKey(H.userId(), attemptId, '');
  for (const k of Object.keys(localStorage)) if (k.startsWith(prefix)) localStorage.removeItem(k);
}
/** 交卷請求（在途的）：重進作答頁要等它回來再讀，舊的交卷不會在重進之後才到、蓋掉新答案。 */
let submitChain: Promise<unknown> = Promise.resolve();
export function clearPendingAnswers() {
  for (const k of Object.keys(localStorage)) if (k.startsWith(PENDING_PREFIX)) localStorage.removeItem(k);
}
export function leaveStudentWorkshop() {
  if (take?.timer) clearInterval(take.timer);
  take = null;
  takeToken++;
}
export async function renderStudentWorkshop(app: HTMLElement, route: string) {
  leaveStudentWorkshop();
  const token = takeToken;
  const id = route.split('/')[2] || '';
  app.className = 'ws-student';
  app.innerHTML = `<main class="ws-student-main"><p class="muted">讀取中…</p></main>`;
  let view: WorkshopStudentView;
  // 上一次離開時還在排隊的暫存先送完，再讀：重新進來看到的就是伺服器上最新的答案
  await saveChain;
  await submitChain.catch(() => {});
  if (token !== takeToken) return;
  try {
    view = await api<WorkshopStudentView>(`/practice/student/${encodeURIComponent(id)}`);
  } catch (e) {
    if (token !== takeToken) return;
    app.innerHTML = `<main class="ws-student-main"><section class="panel"><h2>打不開這份卷</h2><p>${esc((e as Error).message)}</p>${btn('回到等待室', 'ws-home', 'primary', 'back')}</section></main>`;
    return;
  }
  if (token !== takeToken) return;
  // 接續作答：跳到第一題還沒作答的
  const first = view.result ? 0 : view.paper.findIndex((p) => !view.answers[String(p.position)]);
  take = { id, view, index: Math.max(0, first), answers: { ...view.answers }, dirty: new Set() };
  // 上次沒存到的答案：補回畫面、重新排隊暫存
  if (view.attemptId && !view.result && view.startedAt) {
    const pending = loadPending(view.attemptId);
    for (const [k, v] of Object.entries(pending)) {
      if (!view.paper.some((p) => String(p.position) === k)) continue;
      if (v) take.answers[k] = v;
      else delete take.answers[k];
      take.dirty.add(k);
      queueSave(take, k);
    }
  } else if (view.attemptId) dropPending(view.attemptId);
  drawStudent();
}
function drawStudent() {
  const t = take!;
  const v = t.view;
  const app = document.querySelector<HTMLElement>('#app')!;
  app.className = 'ws-student';
  if (v.result) return drawResult();
  if (!v.startedAt) {
    const a = v.assignment;
    const can = a.status === 'open';
    app.innerHTML = `<header class="ws-bar">${btn('', 'ws-home', 'icon-btn', 'back', 'aria-label="回到等待室"')}<strong>${esc(a.title)}</strong><span></span></header><main class="ws-student-main"><section class="panel ws-intro" data-testid="ws-intro"><h1>${esc(a.title)}</h1><p>${a.questionCount} 題選擇題・截止 ${dateTime(a.dueAt)}</p><ul class="muted"><li>點選項就會自動存，可以中途離開再回來接續。</li><li>全部寫完按「交卷」，交卷後不能再改。</li><li>截止時還沒交，系統會用你已經作答的部分自動收卷。</li></ul>${can ? btn('開始作答', 'ws-start', 'primary full', 'play', 'data-testid="ws-start"') : `<p>${STUDENT_STATUS[a.status][0]}</p>`}</section></main>`;
    return;
  }
  drawQuestion();
  if (!t.timer) t.timer = setInterval(tick, 1000);
  tick();
}
function remaining() {
  return take ? take.view.assignment.dueAt - serverTime() : 0;
}
function tick() {
  const t = take;
  if (!t || t.view.result) return;
  const el = document.querySelector('#ws-timer');
  const ms = remaining();
  if (el) {
    const s = Math.max(0, Math.floor(ms / 1000));
    const h = Math.floor(s / 3600),
      m = Math.floor((s % 3600) / 60),
      sec = s % 60;
    el.textContent = s >= 86400 ? `截止 ${dateTime(t.view.assignment.dueAt)}` : `剩 ${h ? `${h}:` : ''}${String(m).padStart(h ? 2 : 1, '0')}:${String(sec).padStart(2, '0')}`;
    el.classList.toggle('warn', s < 300);
  }
  // 時間到：自動交卷（伺服器在截止後的寬限內照收）
  if (ms <= 0 && !t.submitting && Date.now() >= (t.retryAt ?? 0)) void submit(true);
}
function drawQuestion() {
  const t = take!;
  const v = t.view;
  const item = v.paper[t.index];
  const app = document.querySelector<HTMLElement>('#app')!;
  const answered = v.paper.filter((p) => t.answers[String(p.position)]).length;
  const dots = v.paper
    .map((p, i) => `<button type="button" class="ws-dot ${t.answers[String(p.position)] ? 'done' : ''} ${i === t.index ? 'current' : ''}" data-action="ws-go" data-index="${i}" aria-label="第 ${p.position} 題${t.answers[String(p.position)] ? '（已作答）' : ''}">${p.position}</button>`)
    .join('');
  const mine = t.answers[String(item.position)] || '';
  const choices = item.options
    .map((o) => `<button type="button" class="ws-choice ${mine === o ? 'selected' : ''}" data-action="ws-pick" data-option="${esc(o)}" aria-pressed="${mine === o}" data-testid="ws-choice-${esc(o)}" ${t.submitting ? 'disabled' : ''}>${esc(o)}</button>`)
    .join('');
  app.innerHTML = `<header class="ws-bar">${btn('', 'ws-home', 'icon-btn', 'back', 'aria-label="先離開（答案已自動存）"')}<strong>${esc(v.assignment.title)}</strong><span id="ws-timer" class="ws-timer" aria-live="off"></span></header><main class="ws-take" data-testid="ws-take"><div class="ws-qhead"><strong data-testid="ws-qnum">第 ${item.position} 題</strong><small>${scoreText(item.points)} 分・已作答 ${answered} / ${v.paper.length}</small><span id="ws-save" class="muted small-text" aria-live="polite">${t.submitting ? '交卷中…' : t.dirty.size ? '有答案還沒存到，交卷時會一起送出' : ''}</span></div><div class="ws-img"><img alt="第 ${item.position} 題題目" src="${esc(item.image)}" data-testid="ws-qimg"></div><div class="ws-choices" role="group" aria-label="選項">${choices}</div><nav class="ws-nav">${btn('上一題', 'ws-prev', 'secondary', 'prev', `aria-label="上一題" ${t.index === 0 ? 'disabled' : ''}`)}<div class="ws-dots">${dots}</div>${t.index < v.paper.length - 1 ? btn('下一題', 'ws-next', 'secondary', 'next', 'aria-label="下一題" data-testid="ws-next"') : btn('交卷', 'ws-submit', 'primary', 'check', 'aria-label="交卷" data-testid="ws-submit"')}</nav></main>`;
  tick();
}
async function pick(option: string) {
  const t = take!;
  // 交卷送出中不能改（送出的那一份和畫面要一致；沒收卷時會解鎖）
  if (t.submitting) return;
  const item = t.view.paper[t.index];
  const key = String(item.position);
  const value = t.answers[key] === option ? '' : option; // 再點一次同一個＝取消
  if (value) t.answers[key] = value;
  else delete t.answers[key];
  t.dirty.add(key);
  // 先記在這台裝置（重新整理、網路斷掉都不會丟），伺服器確認後才刪
  setPending(H.userId(), t.view.attemptId, key, value);
  drawQuestion();
  queueSave(t, key);
  await saveChain;
}
/**
 * 暫存排隊：一個接一個送，送的是「輪到時」畫面上的答案（同一題連點只看最後一次）。
 * 離開作答頁（返回、換頁）後排隊中的照樣送完；但登入的人換了就不送（共用 iPad），
 * 而且請求帶這份作答的 ID，伺服器也會擋掉不是這一份的。
 */
function queueSave(t: Take, key: string) {
  const uid = H.userId(),
    attemptId = t.view.attemptId;
  const job = saveChain.then(async () => {
    if (H.userId() !== uid || !t.dirty.has(key) || t.view.result) return;
    const value = t.answers[key] ?? '';
    try {
      const r = await api<{ answers: Record<string, string> }>(`/practice/student/${encodeURIComponent(t.id)}/answers`, 'PUT', { position: Number(key), answer: value || null, attemptId });
      // 伺服器存的就是畫面上的（這題沒被後來的點選改掉）才算存好
      if ((r.answers[key] ?? '') === (t.answers[key] ?? '')) t.dirty.delete(key);
      // 這台裝置記的是這次送的值才刪（之後又點了別的就留著）；登入的人換了不動
      confirmPending(uid, attemptId, key, r.answers[key] ?? '');
    } catch (e) {
      if (take !== t) return;
      if (e instanceof ApiError && e.status === 409) {
        // 已交卷、截止或作答被重設：重新讀一次
        H.toast(e.message, true);
        return void renderStudentWorkshop(document.querySelector('#app')!, `/workshop/${t.id}`);
      }
    }
    const s = document.querySelector('#ws-save');
    if (s && take === t) s.textContent = t.dirty.size ? '有答案還沒存到，交卷時會一起送出' : '已自動儲存';
  });
  saveChain = job.catch(() => {});
}
async function submit(timeUp = false) {
  const t = take!;
  if (t.submitting) return;
  if (!timeUp) {
    const blank = t.view.paper.filter((p) => !t.answers[String(p.position)]).length;
    if (!confirm(blank ? `還有 ${blank} 題沒作答，確定交卷？交卷後不能再改。` : '確定交卷？交卷後不能再改。')) return;
  }
  t.submitting = true;
  if (!t.view.result) drawQuestion();
  const token = takeToken,
    uid = H.userId();
  try {
    await saveChain;
    // 等暫存期間離開了、換人了：不交
    if (token !== takeToken || take !== t || H.userId() !== uid) return;
    // 只送這一頁改過、還沒存到的題目；其他題以伺服器的暫存為準（別的分頁存好的答案不會被這頁的空白蓋掉）
    const answers = Object.fromEntries([...t.dirty].map((k) => [k, t.answers[k] ?? '']));
    const request = api<WorkshopStudentView>(`/practice/student/${encodeURIComponent(t.id)}/submit`, 'POST', { answers, attemptId: t.view.attemptId, ...(timeUp ? { timeUp: true } : {}) });
    // 離開又重進：重進會等這個請求回來才讀
    submitChain = request.catch(() => {});
    const view = await request;
    // 這次送去的答案伺服器都收到了（存成暫存或已經收卷）：裝置上記的同值就刪
    for (const [k, v] of Object.entries(answers)) confirmPending(uid, t.view.attemptId, k, v);
    if (view.result && t.view.attemptId) dropPending(t.view.attemptId);
    if (token !== takeToken || take !== t) return;
    if (!view.result) {
      // 時間到但老師剛延長：伺服器沒收卷（送去的答案已存成暫存），照新的截止時間繼續作答。
      // 伺服器的暫存為準；送出後又改過的題目（還和伺服器不同）保留本機的，並重新排隊暫存
      t.view.assignment = view.assignment;
      const merged: Record<string, string> = { ...view.answers };
      for (const k of t.dirty) {
        if ((view.answers[k] ?? '') === (t.answers[k] ?? '')) {
          t.dirty.delete(k);
          continue;
        }
        if (t.answers[k]) merged[k] = t.answers[k];
        else delete merged[k];
      }
      t.answers = merged;
      for (const k of t.dirty) queueSave(t, k);
      t.submitting = false;
      H.toast(`老師延長了截止時間：${dateTime(view.assignment.dueAt)}`);
      return void drawQuestion();
    }
    if (t.timer) clearInterval(t.timer);
    t.timer = undefined;
    t.view = view;
    t.index = 0;
    t.dirty.clear();
    if (timeUp) H.toast('時間到，已經自動交卷');
    drawStudent();
  } catch (e) {
    t.submitting = false;
    t.retryAt = Date.now() + 10_000;
    if (token !== takeToken) return;
    if (take === t && !t.view.result) drawQuestion();
    if (e instanceof ApiError && e.status === 409) return void renderStudentWorkshop(document.querySelector('#app')!, `/workshop/${t.id}`);
    H.toast((e as Error).message, true);
  }
}
function drawResult() {
  const t = take!;
  const r = t.view.result!;
  const app = document.querySelector<HTMLElement>('#app')!;
  const it = r.items[t.index];
  const dots = r.items
    .map((x, i) => `<button type="button" class="ws-dot ${x.isCorrect === true ? 'ok' : x.isCorrect === false ? 'no' : ''} ${i === t.index ? 'current' : ''}" data-action="ws-go" data-index="${i}" aria-label="第 ${x.position} 題${x.isCorrect ? '答對' : x.isCorrect === false ? '答錯' : ''}">${x.position}</button>`)
    .join('');
  const img = t.view.paper.find((p) => p.position === it.position)?.image || '';
  const verdict = !r.revealed ? '' : it.isCorrect === true ? `<span class="ws-verdict ok">${icon('check')}答對</span>` : it.isCorrect === false ? `<span class="ws-verdict no">${icon('x')}答錯</span>` : '<span class="ws-verdict">待老師批改</span>';
  const detail = r.revealed
    ? `<dl class="ws-dl"><dt>你的答案</dt><dd data-testid="ws-your">${it.answer ? `(${esc(it.answer)})` : '沒作答'}</dd><dt>正確答案</dt><dd data-testid="ws-correct">(${esc(it.correctAnswer || '')})</dd>${it.revised ? '<dt>注意</dt><dd class="muted" data-testid="ws-revised">你交卷之後，老師修正過這一題；正確答案與得分以交卷時為準，修正前的詳解已經收起來，有問題請問老師。</dd>' : ''}${it.solution ? `<dt>詳解</dt><dd data-testid="ws-solution">${text(it.solution)}</dd>` : ''}${it.steps?.length ? `<dt>逐步引導</dt><dd><ol>${it.steps.map((s) => `<li>${text(s)}</li>`).join('')}</ol></dd>` : ''}${it.trap ? `<dt>易錯提醒</dt><dd>${text(it.trap)}</dd>` : ''}</dl>${it.solutionImage ? `<img class="ws-full" alt="詳解圖" src="${esc(it.solutionImage)}">` : ''}`
    : `<dl class="ws-dl"><dt>你的答案</dt><dd>${it.answer ? `(${esc(it.answer)})` : '沒作答'}</dd></dl><p class="muted" data-testid="ws-not-revealed">正確答案與詳解在截止（${dateTime(t.view.assignment.dueAt)}）後公布。</p>`;
  app.innerHTML = `<header class="ws-bar">${btn('', 'ws-home', 'icon-btn', 'back', 'aria-label="回到等待室"')}<strong>${esc(t.view.assignment.title)}</strong><span class="ws-score" data-testid="ws-result-score">${scoreText(r.score)} / ${scoreText(r.maxScore)} 分</span></header><main class="ws-result" data-testid="ws-result"><p class="ws-sum">答對 ${r.correct} / ${r.total} 題${t.view.autoSubmitted ? '・截止時系統自動收卷' : ''}</p><div class="ws-dots ws-result-dots">${dots}</div><section class="ws-result-body"><div class="ws-qhead"><strong>第 ${it.position} 題</strong>${verdict}</div><div class="ws-result-scroll"><img class="ws-full" alt="第 ${it.position} 題題目" src="${esc(img)}">${detail}</div></section><nav class="ws-nav">${btn('上一題', 'ws-prev', 'secondary', 'prev', `aria-label="上一題" ${t.index === 0 ? 'disabled' : ''}`)}${btn('下一題', 'ws-next', 'secondary', 'next', `aria-label="下一題" ${t.index >= r.items.length - 1 ? 'disabled' : ''}`)}</nav></main>`;
}
async function studentAction(el: HTMLElement): Promise<boolean> {
  const act = el.dataset.action || '';
  switch (act) {
    case 'ws-home': {
      const t = take;
      if (t && !t.view.result && t.view.startedAt) {
        const token = takeToken;
        await saveChain;
        // 等暫存期間已經換頁或重新整理了：這個舊按鈕不再動作
        if (take !== t || token !== takeToken) return true;
        if (t.dirty.size && !confirm(`還有 ${t.dirty.size} 題的答案還沒存到伺服器（網路不穩），已經記在這台裝置，回來時會再送一次。確定離開？`)) return true;
      }
      leaveStudentWorkshop();
      H.navigate('/');
      return true;
    }
    case 'ws-start': {
      const t = take!;
      const view = await api<WorkshopStudentView>(`/practice/student/${encodeURIComponent(t.id)}/start`, 'POST', {});
      if (take !== t) return true;
      t.view = view;
      t.answers = { ...view.answers };
      // 接續：跳到第一題沒作答的
      const first = view.paper.findIndex((p) => !t.answers[String(p.position)]);
      t.index = first >= 0 ? first : 0;
      drawStudent();
      return true;
    }
    case 'ws-pick':
      await pick(el.dataset.option || '');
      return true;
    case 'ws-go':
    case 'ws-prev':
    case 'ws-next': {
      const t = take;
      if (!t) return true;
      const n = t.view.result ? t.view.result.items.length : t.view.paper.length;
      t.index = act === 'ws-go' ? Number(el.dataset.index) : t.index + (act === 'ws-next' ? 1 : -1);
      t.index = Math.max(0, Math.min(n - 1, t.index));
      if (t.view.result) drawResult();
      else drawQuestion();
      return true;
    }
    case 'ws-submit':
      await submit();
      return true;
  }
  return false;
}
/** 學生打開過作答畫面（進行中）時要接續的那一題：回來時從伺服器重讀，不用本機。 */
export function workshopRoute(route: string) {
  return /^\/workshop\/[\w-]+$/.test(route);
}
