import './styles.css';
import { api, download, escape as esc, NETWORK_ERROR, serverTime, syncClock } from './api';
import { practiceStatus, practiceTotal, type PracticeStatus } from '../shared/practice';
import { betSummary, botScore, decide, matchOver, quizDeadline, quizLocked, quizOver } from '../shared/quiz';
import { makeBack, makeCheck, makeText } from '../shared/make';
import { playCorrect, unlockSound } from './sound';
import { HandPad } from './handpad';
import { clearDanmakuLayer, syncDanmaku } from './danmaku';
import { icon } from './icons';
import { Whiteboard, type Tool } from './board';
import { mountInteractive, fmt, type InteractiveController } from './interactive';
import {
  emptySketch,
  openSketch,
  renderSketch,
  sketchHasContent,
  mountRedpen,
  downloadRedpen,
  compressPhoto,
  type SketchState,
} from './sketch';
import type {
  PkLobby,
  PkMatch,
  QuizScore,
  QuizView,
  ViewQuizRun,
  AppConfig,
  AiSettings,
  StorageUsageInfo,
  User,
  Dashboard,
  DashboardLite,
  Lesson,
  LessonSummary,
  RaidGameSummary,
  Slide,
  SessionView,
  Activity,
  Answer,
  Grade,
  CanvasAnswer,
  Classroom,
  Stroke,
  TextMark,
} from '../shared/types';
import { parseNumberAnswer, type Vars } from '../shared/expr';
import { md, plain, answerHtml, tex } from './math';
import { initRaidUi, liveState, raidMapHtml, raidBoardHtml, raidCardHtml, raidCardKey, raidLocal, raidMiniHtml, raidPanelHtml, raidPhase, raidBusy, patchHtml, updateRaidBoard, wireArt } from './raid-ui';
import { initRaidAct, raidAct, raidRevisionOf } from './raid-act';
import { RAID_SKIP_COOLDOWN_MS } from '../shared/raid';
import { duelBlanks, duelBoardHtml, duelCardHtml, duelCardKey, duelLocal, duelPanelHtml, duelPhase, duelPutTile, initDuelUi, updateDuelBoard } from './duel-ui';
import { DUEL_TEAM_NAME, type DuelTok } from '../shared/duel';
import QRCode from 'qrcode';
import { crossGameCardHtml, focusOptionHtml, renderCrossBoard } from './cross-board';
import { crossDuelGameCardHtml, renderCrossDuel } from './cross-duel';
import { crossAct, crossBoardHtml, crossCardHtml, crossEnsureScope, crossCardKey, crossFocusChanged, crossFocusValue, crossLiveGameCardHtml, crossLocal, crossPanelHtml, crossPanelKey, fetchNext, initCrossLive, maybeSettle, mergeCrossPush, resetCrossLocal, updateCrossBoard, updateCrossCard } from './cross-live';
import { crossFocusById, isCrossFocus, type CrossFocusId } from '../shared/game-focus';
import { homeworkAction, initHomeworkUi, leaveStudentSheet, openPlan, renderHomeworkDetail, renderHomeworkList, renderLearning, renderStudentSheet, studentHomeworkHtml } from './homework';
import { initWorkshopUi, leaveStudentWorkshop, leaveWorkshop, workshopRouteChanged, renderStudentWorkshop, renderWorkshop, resetWorkshop, studentWorkshopHtml, workshopAction } from './workshop';
import './workshop.css';

const app = document.querySelector<HTMLDivElement>('#app')!;
const BRAND = '數感課堂';
let config: AppConfig = { mode: 'demo', aiConfigured: false, version: '0.2.0' };
let user: User | null = null,
  dashboard: DashboardLite | null = null,
  dashboardAt = 0,
  dashboardDigest = '',
  dashboardEpoch = 0,
  dashboardOwner = '',
  dashboardSeq = 0,
  dashboardCommittedSeq = 0,
  dashboardInflight: { seq: number; epoch: number; owner: string; promise: Promise<DashboardLite> } | null = null,
  view: SessionView | null = null;
/** 同頁面重複呼叫 loadDashboard 時的短時快取窗口；切換路由則採先畫快取再背景強制更新（SWR）。 */
const DASHBOARD_TTL_MS = 3_000;
function invalidateDashboard(clearCache = false) {
  dashboardEpoch++;
  dashboardAt = 0;
  dashboardDigest = '';
  dashboardInflight = null;
  if (clearCache) {
    dashboard = null;
    dashboardOwner = '';
    dashboardCommittedSeq = ++dashboardSeq;
  }
}
function liteDigest(d: DashboardLite): string {
  return JSON.stringify([
    d.lessons.map((l) => [l.id, l.title, l.description, l.subject, l.duration, l.phases, l.slideCount, l.vizCount, l.activityCount]),
    d.classes.map((c) => [c.id, c.name, c.code, c.seats, c.requireCode]),
    d.sessions.map((s) => [s.id, s.lessonId, s.classId, s.title, s.className, s.createdAt, s.ended, s.slideIndex]),
    d.catalog || [],
    d.raids?.map((r) => [r.lessonId, r.title, r.section || '']) || [],
  ]);
}
let board: Whiteboard | null = null,
  poll: ReturnType<typeof setTimeout> | undefined;
let currentTool: Tool = 'cursor',
  color = '#e5484d',
  draft: unknown = [],
  editing = false,
  studentSlide = 0,
  studentTab: 'slide' | 'answer' = 'slide',
  drawFilter: 'all' | 'unanswered' | 'correct' | 'incorrect' = 'all';
let pollBusy = false,
  routeVersion = 0,
  /** 遊戲區魔王戰：每按一次「開始魔王戰」加 1；只有最後一次的計畫能跳確認框、能送出（兩張卡的回應交錯時不會開錯班）。 */
  raidPick = 0,
  formBusy = false;
let currentRoute = '',
  modalReturnFocus: HTMLElement | null = null;
let viz: InteractiveController | null = null;
let lastNumericInput: HTMLInputElement | null = null;
document.addEventListener('focusin', (e) => {
  const el = e.target as HTMLElement;
  if (el instanceof HTMLInputElement && el.classList.contains('numeric-input')) {
    lastNumericInput = el;
    if (!el.disabled) openKeypad(el);
  } else if (!el.closest('#keypad')) closeKeypad();
});
// 點在鍵盤與答案框以外的地方：收起鍵盤
document.addEventListener('pointerdown', (e) => {
  const el = e.target as Element;
  if (!el.closest('#keypad') && !el.closest('.numeric-input')) closeKeypad();
}, true);
// 點答案框一定打開鍵盤：iPad 上滑動面板或按 ✕ 收起鍵盤時，答案框可能還保有焦點，再點一次不會觸發 focusin
document.addEventListener('click', (e) => {
  const el = e.target;
  if (!(el instanceof HTMLInputElement) || !el.classList.contains('numeric-input') || el.disabled) return;
  if (keypadFor !== el || document.querySelector<HTMLElement>('#keypad')?.hidden) openKeypad(el);
});
addEventListener('resize', () => placeKeypad());
window.visualViewport?.addEventListener('resize', () => placeKeypad());
document.addEventListener('scroll', () => placeKeypad(), true);
const vizState = new Map<string, Vars>();
const sketches = new Map<string, SketchState>();
const sketchPreview = new Map<string, string>();
let touchTap: {
  el: HTMLElement;
  x: number;
  y: number;
  pointerId: number;
  handled: boolean;
  fallback: boolean;
  at: number;
} | null = null;
const pendingPrefix = 'mathkit.pending.';
const prefMemory = new Map<string, unknown>();
const prefs = {
  get<T>(key: string, fallback: T): T {
    if (prefMemory.has(key)) return prefMemory.get(key) as T;
    try {
      const v = localStorage.getItem(`mathkit.pref.${key}`);
      return v === null ? fallback : (JSON.parse(v) as T);
    } catch {
      return fallback;
    }
  },
  set(key: string, value: unknown) {
    try {
      localStorage.setItem(`mathkit.pref.${key}`, JSON.stringify(value));
      prefMemory.delete(key);
    } catch {
      prefMemory.set(key, value); // 寫不進 localStorage（隱私模式、配額滿）：這一頁還是照選的顯示
    }
  },
};
const TYPE_LABEL: Record<Activity['type'], string> = {
  single: '單選',
  multiple: '多選',
  scale: '自評量尺',
  short: '短答',
  numeric: '數值填答',
  canvas: '手寫／拍照',
  manipulate: '操作題',
  make: '湊數挑戰',
};
const btn = (label: string, action: string, style = 'primary', glyph = '', attrs = '') =>
  `<button class="btn ${style}" data-action="${action}" ${attrs}>${glyph ? icon(glyph) : ''}<span>${label}</span></button>`;
const tag = (label: string, cls = '') => `<span class="tag ${cls}">${label}</span>`;
function toast(message: string, error = false) {
  const el = document.querySelector<HTMLElement>('#toast')!;
  el.textContent = message;
  el.className = `visible${error ? ' error' : ''}`;
  clearTimeout((toast as unknown as { t?: number }).t);
  (toast as unknown as { t?: number }).t = window.setTimeout(() => (el.className = ''), 4400);
}
/** 目前作用中的 AI 分析對話框序號：關閉視窗、切頁或發起新分析時遞增，讓晚到的回應直接作廢。 */
let aiModalToken = 0;
function modal(title: string, body: string, size: '' | 'wide' | 'full' = '') {
  aiModalToken++;
  modalReturnFocus = document.activeElement as HTMLElement;
  document.querySelector('#modal-root')!.innerHTML =
    `<div class="modal-backdrop"><section class="modal ${size}" role="dialog" aria-modal="true" aria-labelledby="modal-title"><header><h2 id="modal-title">${title}</h2>${btn('關閉', 'close-modal', 'icon-btn', 'close', 'aria-label="關閉對話框"')}</header><div class="modal-body">${body}</div></section></div>`;
  document.querySelector<HTMLElement>('.modal input, .modal textarea, .modal select, .modal button')?.focus();
}
/** 若目前開著單題 AI 分析視窗且已切換到不同題目（本機翻頁或另一教師分頁推送），立即關閉並作廢在途請求。 */
function closeStaleSingleAiModal() {
  const cur = document.querySelector<HTMLElement>('#modal-root .modal[data-ai-task="response-summary"]');
  if (!cur) return;
  const nowAct = view?.lesson.slides[view.session.slideIndex]?.activity?.id || '';
  if ((cur.dataset.aiActivity || '') !== nowAct) closeModal();
}
let renderStale = false;
function closeModal() {
  aiModalToken++;
  document.querySelector('#modal-root')!.innerHTML = '';
  modalReturnFocus?.focus();
  if (renderStale) {
    renderStale = false;
    if (view && (user?.role === 'teacher' ? /^\/(session|screen)\//.test(currentRoute) : user?.role === 'student' && app.classList.contains('student-room'))) renderSession();
  }
}
function navigate(path: string) {
  if (location.hash === `#${path}`) void renderRoute();
  else location.hash = path;
}
function brand(small = false) {
  return `<a class="brand ${small ? 'small' : ''}" href="#/dashboard"><span class="brand-mark">${icon('sigma')}</span><span class="brand-name">${BRAND}<small>MATH CLASSROOM KIT</small></span></a>`;
}
function modeBadge() {
  const label =
    config.mode === 'demo' ? '本機示範' : config.mode === 'cloudflare' ? 'Cloudflare 私人課堂' : 'Supabase 私人課堂';
  return `<span class="mode-badge ${config.mode}"><i></i>${label}</span>`;
}

/* ───────────── 教師工作空間 ───────────── */
const NAV: [string, string, string][] = [
  ['dashboard', 'grid', '課程'],
  ['generate', 'wand', 'AI 草稿'],
  ['classes', 'users', '班級'],
  ['records', 'chart', '紀錄'],
  ['learning', 'target', '學習'],
  ['homework', 'pen', '作業'],
  ['workshop', 'bolt', '練功坊'],
  ['games', 'dice', '遊戲區'],
  ['settings', 'settings', '設定'],
];
function shell(active: string, title: string, body: string, actions = '') {
  app.className = 'workspace';
  app.innerHTML = `<aside class="sidebar">${brand()}<nav>${NAV.map(([id, glyph, label]) => `<a href="#/${id}" class="nav-item ${active === id ? 'active' : ''}" ${active === id ? 'aria-current="page"' : ''}>${icon(glyph)}<span>${label}</span></a>`).join('')}</nav><div class="sidebar-user"><span class="avatar">師</span><span class="sidebar-user-name"><strong>${esc(user?.name || '')}</strong><small>教師</small></span><button class="icon-btn" data-action="logout" aria-label="登出" title="登出">${icon('logout')}</button></div></aside><main class="workspace-main"><header class="workspace-top"><h1>${title}</h1><div class="top-actions">${actions}${modeBadge()}</div></header><div class="workspace-content">${body}</div></main>`;
}
function landing(role = 'teacher') {
  app.className = 'landing';
  const demo = config.mode === 'demo';
  const teacherFields = `<label>帳號<input name="account" autocomplete="username" required value="${demo ? esc(config.teacherHint || '') : ''}" placeholder="${config.mode === 'supabase' ? 'teacher@example.edu' : '你的 Cloudflare 帳號信箱'}"></label><label>密碼<input name="password" type="password" autocomplete="current-password" required ${demo ? 'value="11235813"' : ''}></label>`;
  const studentFields = `<label>班級代碼<input name="classCode" autocomplete="off" value="${demo ? 'DEMO801' : ''}" required placeholder="由老師提供"></label><div class="field-row"><label>座號<input name="seat" type="number" inputmode="numeric" min="1" max="100" value="1" required></label><label>識別碼<input name="code" autocomplete="off" autocapitalize="characters" value="" placeholder="老師有要求才填"></label></div>`;
  app.innerHTML = `<section class="landing-art" aria-hidden="true"><div class="landing-brand">${brand()}</div><div class="hero-graph"><svg viewBox="0 0 400 300"><defs><pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#ffffff1c"/></pattern></defs><rect width="400" height="300" fill="url(#g)"/><rect x="60" y="70" width="150" height="150" fill="#7b61ff55" stroke="#b9a9ff" stroke-width="2"/><rect x="210" y="70" width="60" height="150" fill="#2f80ed55" stroke="#8fc0ff" stroke-width="2"/><rect x="60" y="220" width="150" height="60" fill="#2f80ed55" stroke="#8fc0ff" stroke-width="2"/><rect x="210" y="220" width="60" height="60" fill="#ff8a3d66" stroke="#ffc08f" stroke-width="2"/><text x="135" y="152" fill="#fff" font-size="26" text-anchor="middle">a²</text><text x="240" y="152" fill="#fff" font-size="20" text-anchor="middle">ab</text><text x="135" y="256" fill="#fff" font-size="20" text-anchor="middle">ab</text><text x="240" y="256" fill="#fff" font-size="20" text-anchor="middle">b²</text><circle cx="270" cy="70" r="9" fill="#ffc93c"/></svg></div><h1>看得見的數學，<br><span>摸得到的思考。</span></h1><p>拖拉滑桿、切開圖形、逐頁提問；學生手寫或拍照作答，依評量規準即時批改與紅筆回饋。</p><ul class="hero-points"><li>${icon('sliders')}可操作視覺化</li><li>${icon('chart')}每頁 IRS</li><li>${icon('stamp')}規準批改</li></ul></section><section class="login-card"><h2>進入課堂</h2><div class="segmented" role="group" aria-label="登入身分"><button class="${role === 'teacher' ? 'selected' : ''}" data-action="login-tab" data-role="teacher" aria-pressed="${role === 'teacher'}">${icon('book')}教師</button><button class="${role === 'student' ? 'selected' : ''}" data-action="login-tab" data-role="student" aria-pressed="${role === 'student'}">${icon('users')}學生</button></div><form id="login-form" data-role="${role}">${role === 'teacher' ? teacherFields : studentFields}<button type="submit" class="btn primary full">${icon('arrow')}<span>登入</span></button><p id="login-error" class="form-error" role="alert"></p></form><p class="login-foot">${icon('shield')}${demo ? (role === 'teacher' ? `示範帳號 ${esc(config.teacherHint || 'teacher')}・預設密碼 11235813` : '示範班 DEMO801・座號 1–40（老師開啟識別碼時：DEMO01–DEMO40）') : role === 'teacher' ? '首次登入使用部署時設定的帳號與預設密碼，登入後請立即修改。' : '班級代碼、座號由老師提供；老師開啟驗證時才需要識別碼。'}</p></section>`;
}
/** still：回應回來時還算數才寫入；若期間已登出、切換教師、快取失效或已有更新請求提交則作廢並回傳 null。 */
async function loadDashboard(still?: () => boolean, force = false): Promise<DashboardLite | null> {
  const owner = user?.id || '';
  if (!force && dashboard && dashboardOwner === owner && Date.now() - dashboardAt < DASHBOARD_TTL_MS) return dashboard;
  const reqEpoch = dashboardEpoch;
  let reqSeq: number;
  let promise: Promise<DashboardLite>;
  if (!force && dashboardInflight && dashboardInflight.epoch === reqEpoch && dashboardInflight.owner === owner) {
    reqSeq = dashboardInflight.seq;
    promise = dashboardInflight.promise;
  } else {
    reqSeq = ++dashboardSeq;
    const entry = {
      seq: reqSeq,
      epoch: reqEpoch,
      owner,
      promise: api<DashboardLite>('/dashboard?lite=1').finally(() => {
        if (dashboardInflight === entry) dashboardInflight = null;
      }),
    };
    dashboardInflight = entry;
    promise = entry.promise;
  }
  const d = await promise;
  if (owner !== (user?.id || '') || reqEpoch !== dashboardEpoch || reqSeq < dashboardCommittedSeq || (still && !still()))
    return null;
  dashboard = d;
  dashboardOwner = owner;
  dashboardAt = Date.now();
  dashboardCommittedSeq = reqSeq;
  dashboardDigest = liteDigest(d);
  return d;
}
function lessonThumb(l: LessonSummary | Lesson) {
  const isFull = 'slides' in l;
  const phases = isFull ? l.slides.map((s) => s.phase).filter(Boolean) : l.phases;
  const slideCount = isFull ? l.slides.length : l.slideCount;
  const vizCount = isFull ? l.slides.filter((s) => s.interactive).length : l.vizCount;
  const actCount = isFull ? l.slides.filter((s) => s.activity).length : l.activityCount;
  return `<div class="course-thumb"><span>${esc(l.subject || '數學')}</span><strong>${slideCount}<small>頁</small></strong><em>${vizCount} 個可操作圖・${actCount} 題 IRS</em>${phases.length ? `<div class="phase-strip">${phases
    .slice(0, 10)
    .map((p) => `<i title="${esc(p)}"></i>`)
    .join('')}</div>` : ''}</div>`;
}
/* ───── 我的課程：先選年級、再選單元，再列出該單元課程 ───── */
interface CourseInfo {
  grade: string; // '7'、'8'、'9'、'other'
  unit: string; // 單元鍵，例如 '8:3-1'；沒有單元的是 'other'
  unitName: string; // 「3-1 證明與推理」
  order: number[];
}
const COURSE_GRADE_NAME: Record<string, string> = { '7': '七年級', '8': '八年級', '9': '九年級', other: '其他課程' };
const COURSE_GRADE_NOTE: Record<string, string> = {
  '7': '115 學年度七上基礎課綱單元與隨堂教材',
  '8': '115 學年度八上乘法公式、根式、畢氏定理、因式分解與統計',
  '9': '115 學年度九上連比例、相似形、圓、三心與推理證明',
  other: '自建課程、匯入課程與範例教材',
};
/** 年級看課程 ID（g7／g8／g9 開頭的專案教材）；單元看課程名稱開頭的編號（「3-1 證明與推理（2）…」、「5 統計資料處理（1）…」）。自建課程放「其他」。 */
function courseInfo(l: LessonSummary, catalog: string[] | undefined): CourseInfo {
  const g = /^g([789])-/.exec(l.id)?.[1];
  if (!g || !catalog?.includes(l.id)) return { grade: 'other', unit: 'other', unitName: '其他課程', order: [999, 0] };
  // 編號後面要接空白或括號才算單元編號（「3D 幾何」不是第 3 章）
  const m = /^\s*(\d+)(?:-(\d+))?(?=[\s（(]|$)\s*([^（(\s][^（(]*)?/.exec(l.title);
  if (!m) return { grade: g, unit: `${g}:other`, unitName: '其他', order: [999, 0] };
  const code = m[2] ? `${m[1]}-${m[2]}` : m[1];
  const name = (m[3] || '').trim();
  return { grade: g, unit: `${g}:${code}`, unitName: `${code} ${name}`.trim(), order: [Number(m[1]), Number(m[2] || 0)] };
}
let courseSearch = '';
function courseGrade() {
  return prefs.get<string>('courseGrade', 'root');
}
function courseUnit() {
  return prefs.get<string>('courseUnit', 'all');
}
function courseCard(l: LessonSummary, d: NonNullable<typeof dashboard>) {
  return `<article class="course-card" data-testid="lesson-card">${lessonThumb(l)}<div class="course-details">${d.catalog?.includes(l.id) ? tag(`${icon('book')}專案教材`, 'green') : ''}<h3>${md(l.title)}</h3><p>${md(l.description)}</p><div class="course-meta">${icon('clock')}${l.duration} 分鐘</div><div class="course-actions">${btn('開始上課', 'start', 'primary', 'play', `data-id="${esc(l.id)}"`)}${btn('編輯', 'edit', 'secondary', 'pen', `data-id="${esc(l.id)}"`)}</div></div></article>`;
}
/** 目前有效的年級與單元：從這份課程清單算一次（記住的年級、單元不在清單裡就退回類別總覽）。 */
function courseSelection(d: NonNullable<typeof dashboard>) {
  const infos = d.lessons.map((l) => ({ l, x: courseInfo(l, d.catalog) }));
  const grades = ['7', '8', '9', 'other'].filter((g) => infos.some(({ x }) => x.grade === g));
  const saved = courseGrade();
  const grade = saved === 'root' || saved === 'all' || grades.includes(saved) ? saved : 'root';
  const units = new Map<string, { name: string; order: number[]; n: number }>();
  for (const { x } of infos) if (x.grade === grade) units.set(x.unit, { name: x.unitName, order: x.order, n: (units.get(x.unit)?.n || 0) + 1 });
  const unit = grade !== 'root' && grade !== 'all' && grade !== 'other' && units.has(courseUnit()) ? courseUnit() : 'all';
  return { infos, grades, grade, units, unit };
}
/** 搜尋比對用的文字：去掉排版記號、全形轉半形、不分大小寫。 */
const searchText = (t: string) => plain(t).normalize('NFKC').replace(/\^/g, '').toLowerCase();
/** 搜尋列（固定不重繪，避免打字失去焦點）。 */
function courseFilterHtml() {
  const searching = !!courseSearch.trim();
  return `<section class="course-filter" data-testid="course-filter"><label class="course-search">${icon('eye')}<input type="search" id="course-search" value="${esc(courseSearch)}" placeholder="跨年級快速搜尋課程名稱或說明" aria-label="搜尋課程" data-testid="course-search"></label><p class="muted small-text course-search-note" id="course-search-note" ${searching ? '' : 'hidden'}>搜尋全部年級的課程（先不套用類別／單元階層）</p></section>`;
}
/** 課程內容階層視圖：搜尋模式 → 年級類別總覽 → 單元卡片 → 該單元課程卡片。 */
function courseListHtml(d: NonNullable<typeof dashboard>) {
  const q = searchText(courseSearch.trim());
  const { infos, grades, grade, units, unit } = courseSelection(d);
  const gradeRank = (g: string) => (g === 'other' ? 99 : Number(g));
  const sortRows = (rows: typeof infos) =>
    rows.sort((a, b) => gradeRank(a.x.grade) - gradeRank(b.x.grade) || a.x.order[0] - b.x.order[0] || a.x.order[1] - b.x.order[1] || (a.x.grade === 'other' ? 0 : a.l.id.localeCompare(b.l.id)));

  // 1. 搜尋模式：跨年級直接顯示符合的課程卡
  if (q) {
    const rows = sortRows(infos.filter(({ l }) => searchText(`${l.title} ${l.description}`).includes(q)));
    const empty = `<p class="empty-state" data-testid="course-empty">找不到「${esc(courseSearch.trim())}」的課程。</p>`;
    const groups: { key: string; title: string; items: LessonSummary[] }[] = [];
    for (const { l, x } of rows) {
      const key = `${x.grade}|${x.unit}`;
      if (groups[groups.length - 1]?.key !== key) groups.push({ key, title: x.grade === 'other' ? '其他課程（自建、匯入、範例）' : `${COURSE_GRADE_NAME[x.grade]} ${x.unitName}`, items: [] });
      groups[groups.length - 1].items.push(l);
    }
    return groups.map((g) => `<section class="course-unit"><h2 class="course-unit-title">${esc(g.title)}<small>${g.items.length} 堂</small></h2><div class="course-grid">${g.items.map((l) => courseCard(l, d)).join('')}</div></section>`).join('') || empty;
  }

  // 2. 第一層：課程類別卡片（七年級／八年級／九年級／其他課程）
  if (grade === 'root') {
    const cards = grades.map((g) => {
      const rows = infos.filter(({ x }) => x.grade === g);
      const uCount = new Set(rows.map(({ x }) => x.unit)).size;
      const badge = g === 'other' ? `${rows.length} 堂` : `${uCount} 個單元・${rows.length} 堂`;
      const mark = g === 'other' ? '自建' : `${g}年級`;
      return `<button type="button" class="category-card" data-action="course-grade" data-grade="${esc(g)}" data-testid="course-grade-${esc(g)}"><div class="category-badge">${esc(mark)}</div><div class="category-body"><strong>${esc(COURSE_GRADE_NAME[g])}</strong><span>${esc(COURSE_GRADE_NOTE[g] || '')}</span><small>${esc(badge)} ›</small></div></button>`;
    });
    return `<div class="drill-bar"><span class="drill-crumb"><strong>選擇課程類別</strong></span>${btn(`檢視全部課程（${d.lessons.length} 堂）`, 'course-grade', 'quiet', 'grid', 'data-grade="all" data-testid="course-grade-all"')}</div><div class="category-grid">${cards.join('')}</div><div class="course-grid" style="margin-top:20px"><div class="new-course-card">${icon('book')}<strong>新教材請由 agent 在專案裡製作</strong><span>在 content/lessons/ 新增 JSON（見 docs/AUTHORING.md），執行 npm run lessons 驗證後啟動或部署，就會出現在這裡並標示「專案教材」。</span>${btn('AI 快速草稿（實驗）', 'go-generate', 'quiet', 'wand')}</div></div>`;
  }

  // 3. 第二層（特定年級，尚未選單元）：列出該年級的所有單元卡片
  if (grade !== 'all' && grade !== 'other' && unit === 'all') {
    const sortedUnits = [...units.entries()].sort((a, b) => a[1].order[0] - b[1].order[0] || a[1].order[1] - b[1].order[1]);
    const unitCards = sortedUnits.map(([k, u]) => {
      const code = k.split(':')[1] || '';
      return `<button type="button" class="category-card unit-card" data-action="course-unit" data-unit="${esc(k)}" data-testid="course-unit-${esc(k.replace(':', '-'))}"><div class="category-badge">${esc(code)}</div><div class="category-body"><strong>${esc(u.name)}</strong><span>點擊檢視本單元課堂投影片與練習</span><small>${u.n} 堂課 ›</small></div></button>`;
    });
    return `<div class="drill-bar">${btn('返回課程類別', 'course-grade', 'quiet', 'back', 'data-grade="root" data-testid="course-back-root"')}<span class="drill-crumb">我的課程 / <strong>${esc(COURSE_GRADE_NAME[grade])}</strong>（${sortedUnits.length} 個單元）</span></div><div class="category-grid">${unitCards.join('')}</div>`;
  }

  // 4. 第三層（特定單元、其他課程、或全部檢視）：只渲染對應課程卡
  const rows = sortRows(infos.filter(({ x }) => (grade === 'all' || (x.grade === grade && (unit === 'all' || x.unit === unit)))));
  const groups: { key: string; title: string; items: LessonSummary[] }[] = [];
  for (const { l, x } of rows) {
    const key = `${x.grade}|${x.unit}`;
    if (groups[groups.length - 1]?.key !== key) groups.push({ key, title: x.grade === 'other' ? '其他課程（自建、匯入、範例）' : `${COURSE_GRADE_NAME[x.grade]} ${x.unitName}`, items: [] });
    groups[groups.length - 1].items.push(l);
  }
  const backBtn =
    grade === 'all' || grade === 'other'
      ? btn('返回課程類別', 'course-grade', 'quiet', 'back', 'data-grade="root" data-testid="course-back-root"')
      : btn(`返回 ${COURSE_GRADE_NAME[grade]} 單元`, 'course-unit', 'quiet', 'back', 'data-unit="all" data-testid="course-back-grade"');
  const crumb =
    grade === 'all'
      ? `我的課程 / <strong>全部課程（${rows.length} 堂）</strong>`
      : grade === 'other'
      ? `我的課程 / <strong>其他課程（${rows.length} 堂）</strong>`
      : `我的課程 / ${esc(COURSE_GRADE_NAME[grade])} / <strong>${esc(units.get(unit)?.name || '')}</strong>`;
  return `<div class="drill-bar">${backBtn}<span class="drill-crumb">${crumb}</span></div>${groups.map((g) => `<section class="course-unit"><h2 class="course-unit-title">${esc(g.title)}<small>${g.items.length} 堂</small></h2><div class="course-grid">${g.items.map((l) => courseCard(l, d)).join('')}</div></section>`).join('')}`;
}
function renderCourseList() {
  const host = document.querySelector('#course-list');
  if (host && dashboard) host.innerHTML = courseListHtml(dashboard);
  const note = document.querySelector<HTMLElement>('#course-search-note');
  if (note) note.hidden = !courseSearch.trim();
}
function activeSessionsHtml(d: DashboardLite) {
  const active = d.sessions.filter((s) => !s.ended);
  return active.length
    ? `<section class="active-sessions"><span class="live-dot"></span><strong>進行中的課堂</strong>${active.slice(0, 3).map((s) => btn(`${esc(s.className)}・${esc(s.title)}`, 'resume', 'secondary', 'play', `data-id="${esc(s.id)}"`)).join('')}</section>`
    : '';
}
function renderActiveSessions() {
  const host = document.querySelector('#active-sessions');
  if (host && dashboard) host.innerHTML = activeSessionsHtml(dashboard);
}
function renderDashboard() {
  const d = dashboard!;
  const body = `<div id="active-sessions">${activeSessionsHtml(d)}</div>${courseFilterHtml()}<div id="course-list">${courseListHtml(d)}</div>`;
  shell(
    'dashboard',
    '我的課程',
    body,
    `${btn('匯入 JSON', 'import', 'secondary', 'upload', 'data-testid="import-lesson"')}${btn('新增課程', 'new-lesson', 'primary', 'plus')}`,
  );
}
type RaidGame = RaidGameSummary;
const GRADE_NAME: Record<string, string> = { '7': '七年級', '8': '八年級', '9': '九年級' };
/** 「八年級 2-2」：年級從課程 ID（g8-…）來，單元編號從課程名稱開頭來。 */
function unitLabel(lessonId: string, lessonTitle: string) {
  const grade = GRADE_NAME[/^g(\d)/.exec(lessonId)?.[1] || ''] || '';
  const unit = /^(\d+-\d+)/.exec(lessonTitle)?.[1] || '';
  return `${grade} ${unit}`.trim();
}
const RAID_DIFFICULTY_NAME: Record<string, string> = { easy: '簡單', normal: '普通', hard: '困難' };
function raidGameCardHtml(g: RaidGame) {
  const classes = dashboard?.classes || [];
  const unit = unitLabel(g.lessonId, g.section || g.lessonTitle);
  const label = `${unit} ${g.title}`;
  // 預設選上次開魔王戰的班級
  const last = prefs.get('raidClass', '');
  const options = classes.map((c) => `<option value="${esc(c.id)}" ${c.id === last ? 'selected' : ''}>${esc(c.name)}</option>`).join('');
  const diff = prefs.get('raidDifficulty', 'normal'),
    secs = prefs.get('raidSeconds', 300);
  const controls = classes.length
    ? `<div class="raid-game-form"><label>班級<select data-raid-class aria-label="${esc(label)}：班級">${options}</select></label><label>難度<select data-raid-difficulty aria-label="${esc(label)}：難度">${['easy', 'normal', 'hard'].map((d) => `<option value="${d}" ${d === diff ? 'selected' : ''}>${RAID_DIFFICULTY_NAME[d]}</option>`).join('')}</select></label><label>時間<select data-raid-seconds aria-label="${esc(label)}：時間">${[300, 360, 420, 480, 540, 600].map((x) => `<option value="${x}" ${x === secs ? 'selected' : ''}>${x / 60} 分鐘</option>`).join('')}</select></label></div>${btn('開始魔王戰', 'game-raid', 'primary', 'play', `data-lesson="${esc(g.lessonId)}" data-unit="${esc(label)}" data-testid="game-raid-start" aria-label="${esc(label)}：開始魔王戰"`)}`
    : '<p class="muted small-text">先到「班級」建立班級。</p>';
  return `<article class="course-card raid-game-card" data-testid="game-raid-${esc(g.lessonId.replace(/[a-z]$/, ''))}"><div class="course-thumb raid-game-thumb"><span>${esc(unit)}</span><strong>魔王<small>戰</small></strong><em>全班合作・整節題目</em></div><div class="course-details"><h3>${esc(g.title)}</h3><p>整節每個重點的題目都在裡面。按下就開戰：全班用 iPad 一起答題攻擊魔王，學生用平常的班級代碼＋座號登入。</p>${controls}</div></article>`;
}
let gameCategory: 'root' | 'raid' | 'cross' = 'root';
let gameRaidGrade = 'all';
function gamesStageHtml(raids: RaidGame[]) {
  if (gameCategory === 'raid') {
    const grades = ['7', '8', '9'].filter((g) => raids.some((r) => new RegExp(`^g${g}-`).test(r.lessonId)));
    const activeGrade = gameRaidGrade !== 'all' && grades.includes(gameRaidGrade) ? gameRaidGrade : 'all';
    const shown = activeGrade === 'all' ? raids : raids.filter((r) => new RegExp(`^g${activeGrade}-`).test(r.lessonId));
    const chips =
      grades.length > 1
        ? `<div class="course-grades" role="group" aria-label="魔王戰年級篩選">${[`<button type="button" class="chip ${activeGrade === 'all' ? 'selected' : ''}" data-action="game-raid-grade" data-grade="all">全部（${raids.length}）</button>`, ...grades.map((g) => `<button type="button" class="chip ${activeGrade === g ? 'selected' : ''}" data-action="game-raid-grade" data-grade="${esc(g)}">${esc(GRADE_NAME[g])}</button>`)].join('')}</div>`
        : '';
    return `<div class="drill-bar">${btn('返回遊戲類別', 'game-cat', 'quiet', 'back', 'data-cat="root" data-testid="game-back-root"')}<span class="drill-crumb">遊戲區 / <strong>魔王戰</strong>（選單元）</span></div>${chips}<section class="game-unit" data-testid="game-raids"><div class="games-grid">${shown.map(raidGameCardHtml).join('') || '<p class="empty-state">這個年級還沒有魔王戰題庫。</p>'}</div></section>`;
  }
  if (gameCategory === 'cross') {
    return `<div class="drill-bar">${btn('返回遊戲類別', 'game-cat', 'quiet', 'back', 'data-cat="root" data-testid="game-back-root"')}<span class="drill-crumb">遊戲區 / <strong>十字交乘對戰</strong>（八年級 3-2）</span></div><section class="game-unit" data-testid="game-unit-g8-3-2"><div class="games-grid">${crossGameCardHtml()}${crossLiveGameCardHtml(dashboard?.sessions || [])}${crossDuelGameCardHtml()}</div></section>`;
  }
  return `<div class="drill-bar"><span class="drill-crumb"><strong>選擇遊戲類別</strong></span></div><div class="category-grid"><button type="button" class="category-card" data-action="game-cat" data-cat="raid" data-testid="game-category-raid"><div class="category-badge">魔王戰</div><div class="category-body"><strong>魔王戰：全班合作打怪</strong><span>整節重點題庫隨機抽題，全班 iPad 同時答題攻防</span><small>共 ${raids.length} 個單元可選 ›</small></div></button><button type="button" class="category-card" data-action="game-cat" data-cat="cross" data-testid="game-category-cross"><div class="category-badge">對戰</div><div class="category-body"><strong>十字交乘對戰（八上 3-2）</strong><span>大板教學工具、全班限時搶答、雙人大屏對戰</span><small>3 種互動玩法 ›</small></div></button></div>`;
}
function renderGamesStage(preserve = false) {
  const host = document.querySelector('#games-stage');
  if (!host || !dashboard) return;
  const kept = new Map<string, { c?: string; d?: string; s?: string }>();
  let crossState: { session?: string; focus?: string; escalate?: boolean; team?: boolean; duelTime?: string } | null = null;
  if (preserve) {
    for (const card of host.querySelectorAll<HTMLElement>('.raid-game-card[data-testid]')) {
      kept.set(card.dataset.testid || '', {
        c: card.querySelector<HTMLSelectElement>('[data-raid-class]')?.value,
        d: card.querySelector<HTMLSelectElement>('[data-raid-difficulty]')?.value,
        s: card.querySelector<HTMLSelectElement>('[data-raid-seconds]')?.value,
      });
    }
    if (gameCategory === 'cross') {
      crossState = {
        session: host.querySelector<HTMLSelectElement>('#xl-game-session')?.value,
        focus: host.querySelector<HTMLInputElement>('input[data-xl-focus="xl-game-focus"]:checked')?.value,
        escalate: host.querySelector<HTMLInputElement>('#xl-game-focus-escalate')?.checked,
        team: host.querySelector<HTMLInputElement>('#xl-game-team')?.checked,
        duelTime: host.querySelector<HTMLInputElement>('input[name="xd-card-time"]:checked')?.value,
      };
    }
  }
  host.innerHTML = gamesStageHtml(dashboard.raids || []);
  if (kept.size) {
    for (const card of host.querySelectorAll<HTMLElement>('.raid-game-card[data-testid]')) {
      const k = kept.get(card.dataset.testid || '');
      if (!k) continue;
      const setOpt = (sel: string, val?: string) => {
        const el = card.querySelector<HTMLSelectElement>(sel);
        if (el && val && [...el.options].some((o) => o.value === val)) el.value = val;
      };
      setOpt('[data-raid-class]', k.c);
      setOpt('[data-raid-difficulty]', k.d);
      setOpt('[data-raid-seconds]', k.s);
    }
  }
  if (crossState) {
    const sess = host.querySelector<HTMLSelectElement>('#xl-game-session');
    if (sess && crossState.session && [...sess.options].some((o) => o.value === crossState!.session)) sess.value = crossState.session;
    if (crossState.focus) {
      const fEl = host.querySelector<HTMLInputElement>(`input[data-xl-focus="xl-game-focus"][value="${CSS.escape(crossState.focus)}"]`);
      if (fEl) {
        fEl.checked = true;
        crossFocusChanged(fEl);
      }
    }
    const escEl = host.querySelector<HTMLInputElement>('#xl-game-focus-escalate');
    if (escEl && !escEl.disabled && crossState.escalate !== undefined) escEl.checked = crossState.escalate;
    const teamEl = host.querySelector<HTMLInputElement>('#xl-game-team');
    if (teamEl && crossState.team !== undefined) teamEl.checked = crossState.team;
    if (crossState.duelTime) {
      const dt = host.querySelector<HTMLInputElement>(`input[name="xd-card-time"][value="${CSS.escape(crossState.duelTime)}"]`);
      if (dt) {
        dt.checked = true;
        dt.dispatchEvent(new Event('change', { bubbles: true }));
      }
    }
  }
}
/** 遊戲區：先選遊戲類別，再選單元或玩法（優先複用 dashboard?lite=1 附帶的 raids，零額外等待）。 */
async function renderGames(still?: () => boolean) {
  const version = routeVersion;
  let raids = dashboard?.raids;
  if (!raids) {
    raids = (await api<{ raids: RaidGame[] }>('/games')).raids;
    if (dashboard) dashboard.raids = raids;
  }
  if (version !== routeVersion || (still && !still())) return;
  shell(
    'games',
    '遊戲區',
    `<p class="page-description">先挑選遊戲類別，再選單元或玩法。魔王戰選好班級就開戰，學生用平常的班級代碼＋座號登入；十字交乘大板與雙人對戰在老師畫面直接操作。</p><div id="games-stage">${gamesStageHtml(raids)}</div>`,
  );
}
function renderClasses() {
  shell(
    'classes',
    '班級與學生',
    `<p class="page-description">學生以班級代碼、座號登入，不需要姓名；每個班級可另外開啟「個人識別碼」驗證。</p><div class="class-grid">${dashboard!.classes.map((c) => `<article class="class-card"><h2>${esc(c.name)}</h2><p>${c.seats} 位學生</p><code class="class-code">${esc(c.code)}</code><label class="switch"><input type="checkbox" data-require-code="${esc(c.id)}" ${c.requireCode ? 'checked' : ''} data-testid="toggle-require-code"><span></span>學生登入需要個人識別碼</label><p class="muted small-text">${c.requireCode ? (config.mode === 'demo' && c.code === 'DEMO801' ? '示範識別碼：DEMO01–DEMO40' : '個人識別碼只在建立時提供一次，請妥善保存。') : '目前停用（測試用）：知道班級代碼的人都能用任一座號登入。正式上課前請開啟。'}</p><div class="actions">${btn('學生入口', 'join-code', 'secondary', 'users', `data-code="${esc(c.code)}"`)}${btn('重發識別碼', 'reset-code', 'quiet', 'shield', `data-id="${esc(c.id)}" data-seats="${c.seats}"`)}${btn('刪除班級', 'delete-class', 'quiet danger', 'trash', `data-id="${esc(c.id)}" data-testid="delete-class"`)}</div></article>`).join('') || '<p class="empty-state">還沒有班級。</p>'}</div>`,
    btn('建立班級', 'new-class', 'primary', 'plus'),
  );
}
function renderRecords() {
  const rows = dashboard!.sessions;
  shell(
    'records',
    '課堂紀錄',
    `<section class="panel"><div class="table-wrap"><table><thead><tr><th>課程與班級</th><th>時間</th><th>狀態</th><th>操作</th></tr></thead><tbody>${rows.map((s) => `<tr><td><strong>${esc(s.title)}</strong><small>${esc(s.className)}</small></td><td>${new Date(s.createdAt).toLocaleString('zh-TW', { timeZone: 'Asia/Taipei', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}</td><td>${tag(s.ended ? '已結束' : '進行中', s.ended ? '' : 'green')}</td><td><div class="actions">${btn('開啟', 'resume', 'quiet', 'eye', `data-id="${s.id}"`)}${btn('CSV', 'export-session', 'quiet', 'download', `data-id="${s.id}"`)}${btn('派發作業', 'hw-plan-row', 'quiet', 'pen', `data-class="${esc(s.classId)}" data-lesson="${esc(s.lessonId)}"`)}${btn('刪除', 'delete-session', 'quiet danger', 'trash', `data-id="${s.id}"`)}</div></td></tr>`).join('') || '<tr><td colspan="4" class="empty-state">還沒有課堂紀錄。</td></tr>'}</tbody></table></div></section><p class="muted small-text">備份含每一次送出的作答、批改分數、「原題再做一次」與彈幕紀錄；不含作答照片與任何金鑰，<strong>也不含回家作業</strong>（派發、作業卷、照片、批改結果與作業的學習紀錄）。CSV 每一次送出一列（attempt＝第幾次）。</p>`,
    `${btn('還原備份', 'restore', 'secondary', 'upload')}${btn('下載備份', 'backup', 'primary', 'download')}`,
  );
}
function bytesText(n: number): string {
  return n >= 1024 ** 3 ? `${(n / 1024 ** 3).toFixed(2)} GB` : `${(n / 1024 ** 2).toFixed(1)} MB`;
}
function meter(used: number, limit: number): string {
  const pct = Math.min(100, (used / limit) * 100);
  return `<div class="usage-meter ${pct >= 80 ? 'warn' : ''}"><span style="width:${Math.max(pct, 0.5).toFixed(1)}%"></span></div>`;
}
/** 免費額度：儲存 5 GB、每天寫入 10 萬列；超過 80% 變色提醒。 */
function usagePanel(u: StorageUsageInfo | null): string {
  if (!u?.available)
    return `<section class="panel settings-panel"><h2>${icon('screen')}儲存空間</h2><p class="muted">這個部署模式沒有用量資料。</p></section>`;
  // photoBytes 只算存在 Durable Object 的照片（改用 R2 之前的舊照片）；R2 另外列，不算在 5 GB 裡
  const inR2 = u.photoStorage === 'r2';
  const total = u.dataBytes + u.photoBytes;
  return `<section class="panel settings-panel" id="usage-panel"><h2>${icon('screen')}儲存空間（Cloudflare 免費額度）</h2><dl class="setting-list"><div><dt>課堂資料</dt><dd>${bytesText(u.dataBytes)}・${u.sessions} 堂（封存 ${u.archived}）</dd></div><div><dt>作答照片${inR2 ? '（新照片存在 R2）' : ''}</dt><dd>${u.photos} 張・Durable Object 約 ${bytesText(u.photoBytes)}${u.r2Bytes ? `・R2 ${bytesText(u.r2Bytes)}（免費 10 GB）` : ''}${u.homeworkPhotoBytes ? `（含回家作業照片 ${bytesText(u.homeworkPhotoBytes)}）` : ''}</dd></div></dl><p class="usage-label">合計 ${bytesText(total)} / 5 GB</p>${meter(total, u.limits.storageBytes)}<p class="usage-label">今天寫入約 ${u.rowsToday.toLocaleString()} / ${u.limits.rowsPerDay.toLocaleString()} 列</p>${meter(u.rowsToday, u.limits.rowsPerDay)}<p class="muted small-text">結束超過 1 小時的課堂會自動封存，只在打開時讀取。照片最占空間：清除舊照片後，辨識稿、分數與圈記號都還在（備份本來就不含照片）。</p><div class="actions"><label class="inline-field">清除<select id="prune-days">${[30, 60, 90, 180].map((d) => `<option value="${d}" ${d === 90 ? 'selected' : ''}>${d} 天前</option>`).join('')}</select>的照片</label>${btn('清除', 'prune-photos', 'quiet danger', 'trash')}</div></section>`;
}
async function renderSettings() {
  let ai: AiSettings | null = null,
    usage: StorageUsageInfo | null = null;
  try {
    [ai, usage] = await Promise.all([
      api<AiSettings>('/settings/ai'),
      api<StorageUsageInfo>('/settings/usage').catch(() => null),
    ]);
  } catch {}
  const providers: [string, string][] = [
    ['openai', 'OpenAI（預設 gpt-6-luna）'],
    ['gemini', 'Google Gemini'],
    ['anthropic', 'Anthropic Claude'],
    ['custom', '其他 OpenAI 相容 API'],
  ];
  const votes = prefs.get<number>('votes', 1),
    concurrency = prefs.get<number>('concurrency', 10);
  shell(
    'settings',
    '設定',
    `<div class="settings-grid"><section class="panel settings-panel"><h2>${icon('key')}AI 批改與轉課程</h2><p class="muted">API key 只存在伺服器端（Cloudflare Durable Object），不會傳到學生裝置、不進備份。</p><form id="ai-form"><label>供應商<select name="provider">${providers.map(([v, n]) => `<option value="${v}" ${ai?.provider === v ? 'selected' : ''}>${n}</option>`).join('')}</select></label><label>API 網址<input name="baseUrl" value="${esc(ai?.baseUrl || '')}" required></label><label>模型名稱<input name="model" value="${esc(ai?.model || '')}" required placeholder="需支援讀圖（vision）"></label><label>API key<input name="apiKey" type="password" autocomplete="off" placeholder="${ai?.keyHint ? `已設定 ${esc(ai.keyHint)}，留空則不變更` : '貼上你的 API key'}"></label><label>每日呼叫上限<input name="dailyLimit" type="number" min="1" max="5000" value="${ai?.dailyLimit || 200}"></label><p class="setting-status">${ai?.configured ? tag(`已啟用・${ai.source === 'env' ? '部署環境變數' : '教師設定'}・今日已用 ${ai.usedToday} 次`, 'green') : tag('尚未設定：批改與轉課程會使用模擬結果', 'warn')}</p><div class="actions"><button type="submit" class="btn primary">${icon('save')}<span>儲存 AI 設定</span></button>${ai?.configured ? btn('測試 AI 連線', 'test-ai', 'secondary', 'spark', 'data-testid="test-ai"') : ''}${ai?.source === 'teacher' ? btn('移除金鑰', 'clear-ai', 'quiet danger', 'trash') : ''}</div><p id="ai-test-result" class="small-text" role="status"></p>${ai?.lastError ? `<p class="setting-error" data-testid="ai-last-error">${icon('x')}最近一次 AI 失敗（${new Date(ai.lastError.at).toLocaleString('zh-TW', { timeZone: 'Asia/Taipei', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}）：${esc(ai.lastError.message)}</p>` : ''}</form></section><section class="panel settings-panel"><h2>${icon('stamp')}批改節奏</h2><label>同時批改份數<select id="pref-concurrency">${[2, 4, 6, 8, 10, 16].map((n) => `<option ${n === concurrency ? 'selected' : ''}>${n}</option>`).join('')}</select></label><label>每份投票次數<select id="pref-votes"><option value="1" ${votes === 1 ? 'selected' : ''}>1 次（最快）</option><option value="3" ${votes === 3 ? 'selected' : ''}>3 次取共識（較準、費用 ×3）</option></select></label><p class="muted small-text">快速批改（拍照作答依辨識稿、只送文字）每份約 3–8 秒，一班 32 份同時 10 份約半分鐘；看圖＋紅筆的完整批改每份約 15–40 秒。實際速度視模型與供應商速率限制。信心低於 0.7 或多次投票不一致的作答會標示「需覆核」。</p></section><section class="panel settings-panel"><h2>${icon('shield')}教師密碼</h2>${config.mode === 'supabase' ? '<p>Supabase 模式請在 Supabase Auth 修改密碼。</p>' : `<form id="password-form"><label>目前密碼<input name="current" type="password" autocomplete="current-password" required></label><label>新密碼（至少 8 字元）<input name="next" type="password" autocomplete="new-password" minlength="8" required></label><button type="submit" class="btn primary">${icon('save')}<span>修改密碼</span></button></form>`}</section><section class="panel settings-panel"><h2>${icon('screen')}部署資訊</h2><dl class="setting-list"><div><dt>模式</dt><dd>${modeBadge()}</dd></div><div><dt>教師帳號</dt><dd>${esc(user?.name || '')}</dd></div><div><dt>課堂同步</dt><dd>即時連線（WebSocket），中斷時自動改用輪詢備援</dd></div><div><dt>版本</dt><dd>${esc(config.version)}</dd></div></dl></section>${usagePanel(usage)}</div>`,
  );
}
const NEW_LESSON = (): Lesson => ({
  schemaVersion: 1,
  id: `lesson-${crypto.randomUUID().slice(0, 8)}`,
  title: '我的新課程',
  description: '在這裡寫下課程簡介。',
  subject: '數學',
  duration: 45,
  objectives: ['填入學習目標'],
  slides: [
    {
      id: 'explore',
      phase: '具體操作',
      eyebrow: '01 / 動手做',
      title: '拖拉滑桿，觀察變化',
      body: '填入本頁重點（建議 60 字內）。',
      interactive: {
        view: { xMin: -1, xMax: 11, yMin: -1, yMax: 11, grid: 1, aspect: 'equal' },
        params: [{ id: 'a', label: '邊長 a', min: 1, max: 10, step: 1, value: 4 }],
        shapes: [
          { type: 'rect', x: 0, y: 0, w: 'a', h: 'a', fill: 'rgba(123,97,255,.25)', color: '#7b61ff' },
          { type: 'text', x: 'a/2', y: 'a/2', text: '面積 {a^2}' },
        ],
        readouts: [{ label: '面積 a²', expr: 'a^2' }],
      },
      activity: {
        id: 'explore-q',
        type: 'numeric',
        prompt: '邊長 7 的正方形面積是多少？',
        answer: '49',
      },
    },
  ],
});
function editLesson(lesson: Lesson) {
  shell(
    'dashboard',
    '編輯教材',
    `${dashboard?.catalog?.includes(lesson.id) ? `<div class="soft-notice">${icon('book')}<p><strong>這是專案教材</strong>（content/lessons）。在這裡修改只存在網站；專案檔案更新並部署後會被覆蓋。要長期保留請 agent 改專案檔，或匯出後改 ID 另存。</p></div>` : ''}<div class="editor-grid"><section class="panel editor-main"><div class="editor-head"><label>課程名稱<input id="lesson-title" value="${esc(lesson.title)}" maxlength="200"></label></div><textarea id="lesson-json" class="code-editor" spellcheck="false" aria-label="課程內容 JSON">${esc(JSON.stringify(lesson, null, 2))}</textarea><p class="muted small-text">格式見 docs/AUTHORING.md。保留 schemaVersion 與穩定 ID；畫布題必須附 rubric。</p></section><section class="panel editor-preview"><div class="editor-preview-bar"><select id="preview-slide" aria-label="預覽頁面">${lesson.slides.map((s, i) => `<option value="${i}">${i + 1}. ${esc(plain(s.title))}</option>`).join('')}</select>${btn('更新預覽', 'preview-lesson', 'secondary', 'eye')}</div><div id="preview-stage" class="preview-stage"></div></section></div>`,
    `${btn('返回', 'dashboard', 'quiet', 'back')}${btn('AI 檢查', 'review-lesson', 'secondary', 'spark', `data-id="${esc(lesson.id)}"`)}${btn('匯出', 'export-lesson', 'secondary', 'download', `data-id="${esc(lesson.id)}"`)}${btn('儲存', 'save-lesson', 'primary', 'save', 'data-testid="save-lesson"')}`,
  );
  previewSlide(lesson, 0);
}
let previewViz: InteractiveController | null = null;
function previewSlide(lesson: Lesson, index: number) {
  const host = document.querySelector<HTMLElement>('#preview-stage');
  if (!host) return;
  previewViz?.destroy();
  previewViz = null;
  const slide = lesson.slides[index];
  if (!slide) return;
  host.innerHTML = `<article class="slide-stage preview">${slideMarkup(slide, index, lesson.slides.length)}</article>${slide.activity ? `<div class="preview-activity">${tag(TYPE_LABEL[slide.activity.type])}<strong>${md(slide.activity.prompt)}</strong>${slide.activity.items ? `<ol>${slide.activity.items.map((it) => `<li>${md(it.prompt)} ＝ ${answerHtml(it.answer)}</li>`).join('')}</ol>` : ''}${slide.activity.rubric ? `<ul>${slide.activity.rubric.criteria.map((c) => `<li>${md(c.label)}（${c.points} 分）</li>`).join('')}</ul>` : ''}</div>` : '<p class="form-error">這一頁沒有 IRS 提問。</p>'}`;
  const v = host.querySelector<HTMLElement>('.viz-host');
  if (v && slide.interactive) previewViz = mountInteractive(v, slide.interactive, undefined, () => {});
}
function renderGenerate() {
  shell(
    'generate',
    'AI 快速草稿（實驗）',
    `<div class="soft-notice">${icon('book')}<p><strong>正式教材請由 agent 在專案裡製作與修改</strong>（content/lessons/*.json，可對照課本原頁並執行 npm run lessons 驗證）。這裡只產生快速草稿，存在網站上，不會回寫到專案。</p></div><div class="generate-grid"><section class="panel"><form id="generate-form"><div class="field-row"><label>年級與單元<input name="topic" required placeholder="例如：八上 1-1 乘法公式・和的平方"></label><label>課本頁碼<input name="pages" placeholder="例如：p.12–13"></label><label>時間（分鐘）<input name="duration" type="number" min="10" max="180" value="45"></label></div><label>教材文字（可貼課本、備課用書或自己的教案）<textarea name="text" rows="8" placeholder="貼上本節重點、例題、隨堂練習…"></textarea></label><label>課本頁面照片（最多 4 張）<input name="images" type="file" accept="image/*" multiple></label><label>給 AI 的期待（選填）<input name="wishes" placeholder="例如：多用拖曳點、加一題拍照作答的錯誤分析"></label><button type="submit" class="btn primary full">${icon('wand')}<span>轉成課程草稿</span></button></form></section><section class="panel generate-help"><h2>轉換時遵循的認知科學流程</h2><ol class="phase-list"><li><b>提取練習</b>先想起舊知識</li><li><b>預測</b>先猜再驗證，誘發迷思</li><li><b>具體操作</b>拖拉滑桿、切開圖形（CRA）</li><li><b>圖式連結</b>同色對應圖與式（雙重編碼）</li><li><b>工作範例</b>逐步揭示完整解法</li><li><b>半完成範例</b>只留關鍵步驟（褪除）</li><li><b>錯誤分析</b>手寫／拍照＋評量規準</li><li><b>交錯練習・出場券・自評</b></li></ol><p class="muted small-text">每頁都會配一題對應該頁的 IRS；手寫與短答題附評量規準與參考解答。產出是草稿，請核對教材後再上課。</p><div id="generate-result"></div></section></div>`,
  );
}

/* ───────────── 課堂 ───────────── */
function visual(slide: Slide) {
  const a = slide.activity;
  // 湊數挑戰：大大的目標數與數字卡
  if (a?.type === 'make')
    return `<div class="visual make-visual" data-testid="make-visual"><div class="make-goal"><small>目標</small><b>${md(a.target || '')}</b></div><div class="make-deck">${(a.cards || []).map((c) => `<div class="make-card big">${md(c)}</div>`).join('')}</div><p class="make-rule">每張卡用一次・＋ − × ÷ 和括號都可以用</p></div>`;
  // 有選擇題時，左邊的卡片就是右邊的選項（同樣的 A、B、C…），不會兩邊不一樣
  if (a && (a.type === 'single' || a.type === 'multiple') && a.options?.length && slide.visual !== 'steps' && slide.visual !== 'bars')
    return `<div class="visual cards">${a.options.map((o, i) => `<div class="idea-card tone-${i % 4}"><span>${String.fromCharCode(65 + i)}</span><strong>${md(o)}</strong></div>`).join('')}</div>`;
  // 自評量表：和學生的按鈕一樣是 1–5 級，兩端寫出說明
  if (a?.type === 'scale') {
    const min = a.min ?? 1,
      max = a.max ?? 5;
    return `<div class="visual scale-strip">${Array.from({ length: max - min + 1 }, (_, i) => i + min).map((n) => `<div class="scale-card"><strong>${n}</strong>${n === min && a.minLabel ? `<small>${esc(a.minLabel)}</small>` : n === max && a.maxLabel ? `<small>${esc(a.maxLabel)}</small>` : ''}</div>`).join('')}</div>`;
  }
  const items = slide.bullets?.length ? slide.bullets : [];
  if (slide.visual === 'steps')
    return `<div class="visual steps">${items.map((x, i) => `<div class="step-card"><span>${i + 1}</span><strong>${md(x)}</strong></div>`).join('')}</div>`;
  if (slide.visual === 'bars')
    return `<div class="visual bars">${items.map((x, i) => `<div class="bar-row"><span>${md(x)}</span><i style="width:${30 + i * 15}%"></i></div>`).join('')}</div>`;
  return `<div class="visual cards">${items.map((x, i) => `<div class="idea-card tone-${i % 4}"><span>${String.fromCharCode(65 + i)}</span><strong>${md(x)}</strong></div>`).join('')}</div>`;
}
// 動畫卡：放在課本截圖那一排，點一下用大視窗播放（靜音動畫，老師邊播邊講）
function animationHtml(slide: Slide) {
  const a = slide.animation;
  if (!a) return '';
  const len = a.seconds ? `<span class="anim-len">${Math.round(a.seconds)} 秒</span>` : '';
  if (a.locked || !a.src)
    return `<figure class="anim-card locked" data-testid="animation-locked"><div class="anim-thumb" title="老師公布結果後可以看動畫"><span class="anim-lock">${icon('clock')}<span>公布後可看</span></span></div><figcaption>${md(a.caption)}</figcaption></figure>`;
  const poster = a.poster ? `<img src="${esc(assetUrl(a.poster))}" alt="" loading="lazy">` : '';
  return `<figure class="anim-card"><button type="button" class="anim-thumb" data-action="play-animation" data-src="${esc(a.src)}" data-poster="${esc(a.poster || '')}" data-caption="${esc(a.caption)}" aria-label="播放動畫：${esc(a.caption)}" data-testid="play-animation">${poster}<span class="anim-play">${icon('play')}</span>${len}</button><figcaption>${md(a.caption)}</figcaption></figure>`;
}
// 授課畫面裡放大課本截圖：疊在投影片區內、白板畫布之下，畫筆、雷射、聚光、翻頁、IRS 都照常可用。
// 放大時的筆跡另存在「頁ID--fig序號」，縮小後不會蓋到原本的版面。
// 動畫也一樣在投影片區內播放（index = -1），暫停後可以直接在畫面上畫，筆跡存在「頁ID--anim」。
let figZoom: { slideId: string; index: number } | null = null;
const boardKey = (slideId: string) =>
  figZoom?.slideId === slideId ? `${slideId}--${figZoom.index < 0 ? 'anim' : `fig${figZoom.index}`}` : slideId;
function figureFocusHtml(slide: Slide) {
  const close = (label: string) =>
    btn('縮小', 'close-figure', 'secondary fig-focus-close', 'close', `data-testid="close-figure" title="${label}（Esc）"`);
  if (figZoom?.index === -1) {
    const a = slide.animation;
    if (!a?.src) return '';
    const poster = a.poster ? ` poster="${esc(assetUrl(a.poster))}"` : '';
    return `<div class="fig-focus anim-focus" data-testid="animation-focus"><figure><video class="anim-player" src="${esc(assetUrl(a.src))}"${poster} controls playsinline preload="auto" data-testid="animation-player"></video><figcaption>🎬 ${md(a.caption)}</figcaption></figure></div>${close('關閉動畫')}`;
  }
  const f = figZoom && slide.figures?.[figZoom.index];
  if (!f) return '';
  return `<div class="fig-focus" data-testid="figure-focus"><figure><img src="${esc(assetUrl(f.src))}" alt="${esc(f.alt)}"><figcaption>${esc(f.alt)}</figcaption></figure></div>${close('縮小課本截圖')}`;
}
// YouTube 影片只給老師（投影播放）；學生 iPad 不顯示，避免全班一起出聲
const slideVideos = (slide: Slide) => (user?.role === 'teacher' ? slide.videos || [] : []);
function videosHtml(slide: Slide) {
  return slideVideos(slide)
    .map(
      (v) =>
        `<figure class="anim-card yt-card"><button type="button" class="anim-thumb yt-thumb" data-action="play-youtube" data-yt="${esc(v.youtube)}" data-title="${esc(v.title)}" data-start="${v.start || 0}" ${v.vertical ? 'data-vertical="1"' : ''} aria-label="播放影片：${esc(v.title)}" data-testid="play-youtube"><img src="https://i.ytimg.com/vi/${esc(v.youtube)}/hqdefault.jpg" alt="" loading="lazy" referrerpolicy="no-referrer"><span class="anim-play">${icon('play')}</span></button><figcaption>${esc(v.title)}</figcaption></figure>`,
    )
    .join('');
}
function figuresHtml(slide: Slide) {
  if (!slide.figures?.length && !slide.animation && !slideVideos(slide).length) return '';
  return `<div class="textbook-figs">${animationHtml(slide)}${videosHtml(slide)}${(slide.figures || [])
    .map(
      (f, i) =>
        `<figure class="textbook-fig"><button type="button" data-action="zoom-figure" data-index="${i}" data-src="${esc(f.src)}" data-alt="${esc(f.alt)}" aria-label="放大課本截圖：${esc(f.alt)}"><img src="${esc(assetUrl(f.src))}" alt="${esc(f.alt)}"></button>${f.caption ? `<figcaption>${md(f.caption)}</figcaption>` : ''}</figure>`,
    )
    .join('')}</div>`;
}
/**
 * 課本截圖、動畫的網址加上「這個登入＋這堂課」的代號：共用 iPad 換人、換課堂時網址不同，
 * 瀏覽器不會沿用上一位已載入的圖（也避開舊版 max-age 一天的快取）；伺服器只看路徑。
 */
let assetEpoch = Math.random().toString(36).slice(2);
function assetUrl(src: string) {
  // assetEpoch 每次登入、登出都換：同一帳號重新登入也不沿用上一次已載入的圖
  const key = `${assetEpoch}|${user?.id ?? ''}|${view?.session.id ?? ''}`;
  let h = 0;
  for (let i = 0; i < key.length; i++) h = (Math.imul(h, 31) + key.charCodeAt(i)) | 0;
  return `/api/assets/lessons/${src}?k=${(h >>> 0).toString(36)}`;
}
function newAssetEpoch() {
  assetEpoch = Math.random().toString(36).slice(2);
  preloaded.clear();
}
/** 學生看得到的最後一頁：這堂課老師翻到過的最大頁碼（後端同一規則，後面的頁只送佔位）。 */
const reachedOf = (s: SessionView['session']) => Math.max(s.slideIndex, s.maxSlide ?? s.slideIndex);
function slideMarkup(slide: Slide, index: number, total: number) {
  if (slide.pending)
    return `<div class="slide-head"><p class="slide-eyebrow"><span>${index + 1} / ${total}</span></p><h1>老師還沒翻到這一頁</h1></div>`;
  const figs = !!(slide.figures?.length || slide.animation || slideVideos(slide).length);
  // 標了 visual 的選擇／自評題：卡片由選項產生（不需要 bullets）
  const optionCards = !!slide.visual && ['single', 'multiple', 'scale'].includes(slide.activity?.type || '');
  const hasVisual = slide.interactive || slide.customHtml || slide.bullets?.length || optionCards || figs || slide.activity?.type === 'make' || !!slide.crossPage;
  const full = slide.fullSlide ? ' full-slide' : '';
  return `<div class="slide-head${full}"><p class="slide-eyebrow">${slide.phase ? `<span class="phase-chip">${esc(slide.phase)}</span>` : ''}<span>${esc(slide.eyebrow || `${index + 1} / ${total}`)}</span></p><h1>${md(slide.title)}</h1>${slide.body ? `<p class="slide-body">${md(slide.body)}</p>` : ''}</div>${hasVisual ? `<div class="slide-visual ${figs ? 'with-figure' : ''} ${figs && !slide.interactive && !slide.customHtml ? 'figure-only' : ''}${full}">${figuresHtml(slide)}${slide.customHtml ? '<iframe id="custom-activity" class="custom-activity" title="自訂互動教材" sandbox="allow-scripts" referrerpolicy="no-referrer"></iframe>' : slide.interactive ? '<div class="viz-host"></div>' : figs ? '' : slide.crossPage ? crossPageHtml(slide.crossPage.focus) : visual(slide)}</div>` : ''}${slide.source ? `<p class="slide-source">${icon('book')}${esc(slide.source)}</p>` : ''}`;
}
/** 十字交乘對戰頁的投影片：這一頁練的重點（名稱＋例子）與玩法。 */
function crossPageHtml(focus: NonNullable<Slide['crossPage']>['focus']) {
  return `<div class="cross-page" data-testid="cross-page"><div class="fx-option selected">${focusOptionHtml(crossFocusById(focus))}</div><ol class="cross-page-steps"><li>每個人在 iPad 上各自一題，數字都不一樣。</li><li>把數字卡放進十字圖，交叉相乘的和要等於一次項係數。</li><li>答對加分、連對加更多；答錯要等幾秒才能再試。</li></ol></div>`;
}
function latestBySeat(v: SessionView, activityId: string): Answer[] {
  const map = new Map<number, Answer>();
  for (const a of v.answers) if (a.activityId === activityId) map.set(a.seat, a);
  return [...map.values()].sort((a, b) => a.seat - b.seat);
}
/** 從備份還原、原照片不在、也沒有文字與辨識稿的作答（AI 沒東西可批）。 */
function lostOnly(value: Answer['value']): boolean {
  const v = value as CanvasAnswer | null;
  return !!v && typeof v === 'object' && !Array.isArray(v) && !!v.imageLost && !v.imageId && !v.text && !v.work;
}
/** 拍照交的作答（畫布題或可拍照的數值題）。 */
function isPhotoValue(value: Answer['value']): boolean {
  return !!value && typeof value === 'object' && !Array.isArray(value) && ('imageId' in value || 'imageLost' in value);
}
/** 要 AI 批改的作答：畫布／短答全部；可拍照的數值題只有拍照交的（直接送答案的由系統判對錯）。 */
function workAnswers(v: SessionView, a: Activity): Answer[] {
  const list = latestBySeat(v, a.id);
  return a.type === 'numeric' ? list.filter((x) => isPhotoValue(x.value)) : list;
}
function gradeFor(answerId: string): Grade | undefined {
  return view?.grades.find((g) => g.answerId === answerId);
}
function answerText(value: Answer['value'], a?: Activity): string {
  // 單選題存的是選項序號（0 起算），顯示成字母
  if (a?.type === 'single' && typeof value === 'number') return String.fromCharCode(65 + value);
  if (a?.type === 'make' && typeof value === 'string') return makeText(value, a.cards || []);
  if (typeof value === 'string' || typeof value === 'number') return String(value);
  if (Array.isArray(value))
    return value
      .map((x) => (typeof x === 'number' ? String.fromCharCode(65 + x) : x))
      .join(typeof value[0] === 'number' ? '、' : '｜');
  if ('vars' in value) return Object.entries(value.vars).map(([k, n]) => `${k}=${fmt(n)}`).join('，');
  return (value as CanvasAnswer).text || '';
}
/** 送出的答案用課本樣式顯示：算式排版、選項字母、操作數值。 */
function answerDisplay(value: Answer['value'], a?: Activity): string {
  if (a?.type === 'make' && typeof value === 'string') return md(makeText(value, a.cards || []));
  if (typeof value === 'string') return answerHtml(value);
  if (Array.isArray(value) && typeof value[0] === 'string')
    return (value as string[]).map((x, i) => `(${i + 1}) ${answerHtml(x)}`).join('　');
  return esc(answerText(value, a));
}
/** 輸入框下方的即時預覽：讓學生確認系統讀到的算式。 */
function previewHtml(value: string): string {
  if (!value.trim()) return '';
  const html = answerHtml(value);
  return html === esc(value) ? '<span class="muted">還看不懂這個算式</span>' : `<span class="muted">系統讀到：</span>${html}`;
}
/** 全班目標：這一題全班答對率達到 80% 就慶祝（分母＝上線人數與已作答人數取大）。 */
const CLASS_GOAL = 80;
function classGoal(v: SessionView) {
  const a = v.lesson.slides[v.session.slideIndex]?.activity;
  const { correct, submitted, online } = v.aggregate;
  if (!a || correct === undefined || !submitted) return null;
  if (!v.session.activityOpen && !v.session.resultsVisible) return null;
  const n = Math.max(submitted, online || 0);
  const pct = Math.round((correct / n) * 100);
  return { key: `${v.session.id}:${a.id}`, correct, n, pct, hit: pct >= CLASS_GOAL };
}
function classGoalHtml(v: SessionView) {
  const g = classGoal(v);
  if (!g) return '';
  return `<div class="class-goal ${g.hit ? 'hit' : ''}" data-testid="class-goal"><span class="cg-label">${g.hit ? '🎉 全班達標！' : '🎯 全班目標'}</span><div class="cg-track"><i style="width:${Math.min(100, g.pct)}%"></i><b style="left:${CLASS_GOAL}%" title="目標 ${CLASS_GOAL}%"></b></div><span class="cg-num">${g.correct}／${g.n} 人答對・<strong>${g.pct}%</strong><small>目標 ${CLASS_GOAL}%</small></span></div>`;
}
/** 第一次達標時放彩帶（每一題一次）。 */
const goalCelebrated = new Set<string>();
function celebrateGoal(v: SessionView) {
  const g = classGoal(v);
  if (!g?.hit || goalCelebrated.has(g.key)) return;
  goalCelebrated.add(g.key);
  if (user?.role === 'student' && !v.session.resultsVisible) return;
  const layer = document.createElement('div');
  layer.className = 'confetti-layer';
  layer.setAttribute('aria-hidden', 'true');
  const colors = ['#f59f00', '#7b2ff7', '#12b886', '#fa5252', '#228be6', '#ffd43b'];
  layer.innerHTML = Array.from({ length: 60 }, (_, i) => `<i style="left:${(i * 37) % 100}%;background:${colors[i % colors.length]};animation-delay:${((i * 53) % 900) / 1000}s;--x:${((i * 29) % 60) - 30}px;--r:${(i * 47) % 360}deg"></i>`).join('');
  document.body.append(layer);
  setTimeout(() => layer.remove(), 3200);
}
function aggregateHtml(v: SessionView) {
  const a = v.lesson.slides[v.session.slideIndex]?.activity;
  if (!a) return '';
  const teacher = user?.role === 'teacher';
  if (!v.session.resultsVisible && !teacher) return `<p class="muted">結果由老師決定何時公布。</p>`;
  if (!teacher) return `${classGoalHtml(v)}${aggregateBody(v, a, teacher)}`;
  return aggregateBody(v, a, teacher);
}
function aggregateBody(v: SessionView, a: Activity, teacher: boolean) {
  const total = v.aggregate.submitted;
  const correctLine =
    v.aggregate.correct !== undefined
      ? `<div class="correct-rate"><strong>${v.aggregate.correct}</strong><span>/ ${total} 答對</span><i style="--p:${total ? Math.round((v.aggregate.correct / total) * 100) : 0}%"></i></div>`
      : '';
  const bars = (rows: { label: string; value: number; ok?: boolean; html?: string }[]) =>
    `<div class="result-bars">${rows
      .map((r) => {
        const percent = total ? Math.round((r.value / total) * 100) : 0;
        return `<div class="result-row ${r.ok ? 'ok' : ''}"><div><span>${r.ok ? icon('check') : ''}${r.html ?? esc(r.label)}</span><strong>${r.value}<small> ${percent}%</small></strong></div><div class="bar-track"><span style="width:${percent}%"></span></div></div>`;
      })
      .join('')}</div>`;
  const reveal = teacher || v.session.resultsVisible;
  let body = '';
  if (a.type === 'single' || a.type === 'multiple')
    body = bars(a.options!.map((o, i) => ({ label: o, html: `${String.fromCharCode(65 + i)}. ${md(o)}`, value: v.aggregate.counts[String(i)] || 0, ok: reveal && a.correct?.includes(i) })));
  else if (a.type === 'scale')
    body = bars(Array.from({ length: (a.max || 5) - (a.min || 1) + 1 }, (_, i) => ({ label: String(i + (a.min || 1)), value: v.aggregate.counts[String(i + (a.min || 1))] || 0 })));
  else if (a.type === 'numeric' && a.items)
    body = `${correctLine}<p class="mini-label">各小題答對人數</p>${bars(a.items.map((it, i) => ({ label: it.prompt, html: `(${i + 1}) ${md(it.prompt)}`, value: v.aggregate.counts[`item${i}`] || 0, ok: true })))}`;
  else if (a.type === 'numeric') {
    const rows = Object.entries(v.aggregate.counts)
      .sort((x, y) => y[1] - x[1])
      .slice(0, 6)
      .map(([label, value]) => ({ label: label.replace(/^-/, '−'), html: label.includes('未化簡') ? `${answerHtml(label.replace('（未化簡）', ''))}（未化簡）` : answerHtml(label), value, ok: a.answer !== undefined && !label.includes('未化簡') && Math.abs(Number(label) - evalSafe(a.answer)) <= Math.max(a.tolerance ?? 0, 1e-6) }));
    body = `${correctLine}${rows.length ? `<p class="mini-label">最多人的答案</p>${bars(rows)}` : ''}`;
  } else if (a.type === 'make') {
    const ways = Object.entries(v.aggregate.counts).filter(([expr]) => makeCheck(expr, a.cards || [], a.target || '0').ok);
    const rows = ways
      .sort((x, y) => y[1] - x[1])
      .slice(0, 6)
      .map(([expr, value]) => ({ label: expr, html: md(makeText(expr, a.cards || [])), value, ok: true }));
    body = `${correctLine}${rows.length ? `<p class="mini-label">全班的湊法（${ways.length} 種寫法）</p>${bars(rows)}` : ''}`;
  } else if (a.type === 'manipulate')
    body = `${correctLine}${bars([{ label: '達成條件', value: v.aggregate.counts.correct || 0, ok: true }, { label: '尚未達成', value: v.aggregate.counts.incorrect || 0 }])}`;
  else if (a.type === 'short' || a.type === 'canvas')
    body = `<div class="response-total">${total}<span>份作答已收到</span></div>`;
  const explanation = v.session.resultsVisible && a.explanation ? `<p class="explanation">${icon('spark')}<span>${md(a.explanation)}</span></p>` : '';
  return `${body}${explanation}`;
}
function evalSafe(src: string) {
  try {
    return parseNumberAnswer(src);
  } catch {
    return NaN;
  }
}
function currentStudentAnswer(a: Activity) {
  const mine = view?.answers.filter((x) => x.userId === user?.id && x.activityId === a.id) || [];
  return mine[mine.length - 1];
}
function canvasValuePreview(value: Answer['value']) {
  const v = value as CanvasAnswer;
  return `${v.imageId ? `<img class="answer-thumb" src="/api/images/${esc(v.imageId)}" alt="我送出的作答">` : ''}${v.work ? `<div class="work-lines small">${workHtml(v.work)}</div>` : ''}${v.text ? `<p class="answer-note">${md(v.text)}</p>` : ''}`;
}
/* ───────────── 拍照作答：照片 → AI 辨識稿 → 學生確認（可修改）→ 送出 ───────────── */
/** 一行計算過程：以 = 分段，每段能解析成算式就用課本樣式顯示，其他照原文字。[圖：…] 是圖的描述。 */
/** 一段算式：以 = 分段，每段能解析就排成課本樣式（分數、根號、次方），不能解析的照原文字。 */
function mathRunHtml(run: string) {
  return run
    .split(/[=＝]/)
    .map((part) => (part.trim() ? answerHtml(part.trim()) : ''))
    .join(' <span class="work-eq">=</span> ');
}
/** 中文和算式混在一起的一段文字：中文照常顯示，夾在中間的算式片段排版。 */
const CJK_RUN = /([　-〿一-鿿，。：；！？「」、…]+)/;
function mixedHtml(text: string) {
  return text
    .split(CJK_RUN)
    .map((part, i) => {
      if (i % 2) return esc(part);
      // 英文單字（API、key…）照原文；sin、cos、tan 和單一字母的變數才當算式排版
      const words = (part.match(/[A-Za-z]{2,}/g) || []).filter((w) => !/^(sin|cos|tan)$/i.test(w));
      if (!/[0-9A-Za-z√]/.test(part) || words.length) return esc(part);
      return `${/^\s/.test(part) ? ' ' : ''}${mathRunHtml(part)}${/\s$/.test(part) ? ' ' : ''}`;
    })
    .join('');
}
function workLineHtml(line: string, marks: TextMark[] = []) {
  const t = line.trim();
  if (/^\[.*\]$/.test(t)) return `<span class="work-figure">${esc(t)}</span>`;
  const err = marks.filter((m) => m.kind === 'error');
  const note = (m: TextMark) => (m.note ? `<span class="mark-note">${mixedHtml(m.note)}</span>` : '');
  let html = '';
  // 有 quote 的錯誤：只圈那一段（取第一個有對到原文的）
  const hit = err.find((m) => m.quote && t.includes(m.quote));
  if (hit) {
    const at = t.indexOf(hit.quote!);
    html = `${mixedHtml(t.slice(0, at))}<span class="mark-circle" data-testid="mark-circle">${mixedHtml(hit.quote!)}</span>${mixedHtml(t.slice(at + hit.quote!.length))}${note(hit)}`;
    for (const m of err) if (m !== hit) html += note(m);
  } else if (err.length) html = `<span class="mark-circle line" data-testid="mark-circle">${mixedHtml(t)}</span>${err.map(note).join('')}`;
  else html = mixedHtml(t);
  if (marks.some((m) => m.kind === 'ok') && !err.length) html += '<span class="mark-ok" aria-label="正確">✓</span>';
  return html;
}
/** 辨識稿（學生確認過的文字）：每行排版；有批改批註時把錯的地方圈起來、對的打勾、漏掉的步驟補一行提示。 */
function workHtml(work: string, marks: TextMark[] = []) {
  return work
    .split('\n')
    .filter((l) => l.trim())
    .map((l, i) => {
      const mine = marks.filter((m) => m.line === i + 1);
      const missing = mine.filter((m) => m.kind === 'missing').map((m) => `<p class="mark-missing">⌃ 少了：${mixedHtml(m.note || '一個步驟')}</p>`).join('');
      return `<p class="${mine.some((m) => m.kind === 'error') ? 'has-error' : ''}">${workLineHtml(l, mine)}</p>${missing}`;
    })
    .join('');
}
let photoDraft: {
  activityId: string;
  imageId: string;
  preview: string;
  status: 'reading' | 'ready' | 'error';
  work: string;
  ocr: string;
  message?: string;
} | null = null;
async function photoWork(a: Activity, file: File) {
  if (!view) return;
  if (a.type !== 'canvas' && !a.photoWork) return startSketch(a, file);
  const p = await compressPhoto(file);
  const draft = { activityId: a.id, imageId: '', preview: p.dataUrl, status: 'reading' as const, work: '', ocr: '' };
  photoDraft = draft;
  renderPhotoReview(a);
  try {
    draft.imageId = (await api<{ imageId: string }>(`/sessions/${view.session.id}/images`, 'POST', { dataUrl: p.dataUrl })).imageId;
    renderPhotoReview(a);
    const mock = (window as unknown as { __mckWorkMock?: string }).__mckWorkMock;
    const r = await api<{ work: string }>(`/sessions/${view.session.id}/ocr-work`, 'POST', {
      imageId: draft.imageId,
      activityId: a.id,
      ...(mock !== undefined ? { mockText: mock } : {}),
    });
    if (photoDraft !== draft) return; // 已經重拍或取消
    Object.assign(draft, { work: r.work, ocr: r.work, status: 'ready' });
  } catch (e) {
    if (photoDraft !== draft) return;
    Object.assign(draft, { status: 'error', message: (e as Error).message });
  }
  renderPhotoReview(a);
}
function renderPhotoReview(a: Activity) {
  const host = document.querySelector('#student-answer');
  if (host) host.innerHTML = answerForm(a);
}
function photoReviewHtml(a: Activity) {
  const d = photoDraft!;
  const reading = d.status === 'reading';
  const note =
    d.status === 'reading'
      ? `<p class="work-status">${icon('spark')}AI 正在辨識你的計算過程…（約 5–15 秒）</p>`
      : d.status === 'error'
        ? `<p class="work-status warn">${esc(d.message || '辨識失敗')}　可以自己打字補上，或直接送出照片。</p>`
        : `<p class="work-status ok">${icon('check')}請核對：AI 讀到的和你寫的一樣嗎？讀錯的地方直接修改，再按送出。</p>`;
  return `<section class="photo-review" data-testid="photo-review"><div class="photo-review-grid"><figure><img src="${d.preview}" alt="我拍的作答"></figure><div class="work-edit"><label for="work-text">辨識稿（一行一個步驟）</label><textarea id="work-text" rows="6" ${reading ? 'disabled' : ''} placeholder="${reading ? '辨識中…' : '一行寫一個步驟'}">${esc(d.work)}</textarea><div class="work-lines" id="work-preview" aria-live="polite">${workHtml(d.work)}</div></div></div>${note}<div class="tool-row"><label class="btn secondary">${icon('camera')}<span>重拍</span><input type="file" accept="image/*" capture="environment" data-action-input="quick-photo"></label>${btn('送出照片與辨識稿', 'submit-photo-work', 'primary', 'check', `data-testid="submit-photo-work" ${reading || !d.imageId ? 'disabled' : ''}`)}${btn('取消', 'cancel-photo-work', 'quiet', 'x')}</div>${criteriaHint(a)}</section>`;
}
/** 可拍照的數值題：另一種交法，拍課本上的計算過程（AI 讀答案並依會考標準給分）。 */
function photoOption(a: Activity, locked: boolean) {
  if (!a.photoWork || !view?.session.photoOpen) return ''; // 老師按「派發拍照題」才出現
  const which = a.items && a.photoWork.items && a.photoWork.items.length < a.items.length ? `第 ${a.photoWork.items.map((i) => `(${i + 1})`).join('')} 題` : '這題';
  return `<div class="photo-alt" data-testid="photo-alt"><span class="or-line">或</span><label class="btn secondary full photo-quick ${locked ? 'disabled' : ''}">${icon('camera')}<span>拍照交計算過程（AI 批改）</span><input type="file" accept="image/*" capture="environment" data-action-input="quick-photo" data-testid="photo-alt-input" ${locked ? 'disabled' : ''}></label><p class="muted small-text">把課本上${which}的計算過程拍下來，AI 讀出答案並依會考標準給 0–3 分。</p></div>`;
}
function answerForm(a: Activity) {
  const answered = currentStudentAnswer(a),
    over = timeUp(),
    open = view!.session.activityOpen && !view!.session.ended && !over,
    locked = (answered && !editing) || !open;
  const dis = locked ? 'disabled' : '';
  let fields = '';
  if (a.type === 'single' || a.type === 'multiple') {
    const chosen = (i: number) => draft === i || (Array.isArray(draft) && draft.includes(i));
    fields = `<div class="answer-options">${a.options!.map((o, i) => `<button class="answer-option ${chosen(i) ? 'chosen' : ''}" data-testid="poll-option-${i}" data-action="choose" data-index="${i}" aria-pressed="${chosen(i)}" ${dis}><span class="option-letter">${String.fromCharCode(65 + i)}</span><span>${md(o)}</span></button>`).join('')}</div>${a.type === 'multiple' ? '<p class="muted small-text">可以選多個。</p>' : ''}`;
  }
  if (a.type === 'scale')
    fields = `<div class="scale-options">${Array.from({ length: (a.max || 5) - (a.min || 1) + 1 }, (_, i) => i + (a.min || 1)).map((n) => `<button class="scale-option ${draft === n ? 'chosen' : ''}" data-action="scale" data-value="${n}" aria-pressed="${draft === n}" ${dis}>${n}</button>`).join('')}</div><div class="scale-labels"><span>${esc(a.minLabel)}</span><span>${esc(a.maxLabel)}</span></div>`;
  if (a.type === 'short')
    fields = `<label class="sr-only" for="short-answer">你的回答</label><textarea id="short-answer" maxlength="1000" placeholder="我認為……，因為……" ${dis}>${typeof draft === 'string' ? esc(draft) : ''}</textarea>${a.rubric ? criteriaHint(a) : ''}`;
  if (a.type === 'numeric' && a.items) {
    const values = Array.isArray(draft) ? (draft as string[]) : [];
    fields = `<ol class="numeric-items">${a.items.map((it, i) => `<li><label for="numeric-item-${i}">${md(it.prompt)}</label><div class="numeric-field"><input id="numeric-item-${i}" data-item="${i}" class="numeric-input" inputmode="${numericInputMode()}" autocomplete="off" placeholder="答案" value="${esc(values[i] ?? '')}" ${dis}>${a.unit ? `<span>${esc(a.unit)}</span>` : ''}</div><div class="tex-preview" data-preview="numeric-item-${i}" aria-live="polite">${previewHtml(values[i] ?? '')}</div></li>`).join('')}</ol>${a.form === 'simplest-radical' ? '<p class="muted small-text">答案請化成最簡根式：根號內不含平方因數、分母沒有根號、分數已約分。</p>' : ''}${photoOption(a, !!locked)}`;
  } else if (a.type === 'numeric')
    fields = `<div class="numeric-field"><input id="numeric-answer" class="numeric-input" inputmode="${numericInputMode()}" autocomplete="off" placeholder="輸入數字、分數或算式" value="${typeof draft === 'string' ? esc(draft) : ''}" ${dis} aria-label="數值答案">${a.unit ? `<span>${esc(a.unit)}</span>` : ''}</div><div class="tex-preview" data-preview="numeric-answer" aria-live="polite">${previewHtml(typeof draft === 'string' ? draft : '')}</div>${photoOption(a, !!locked)}`;
  if (a.type === 'make') fields = makeFormHtml(a, typeof draft === 'string' ? draft : '', !!locked);
  if (a.type === 'manipulate') {
    const vars = viz?.vars() || vizState.get(view!.lesson.slides[view!.session.slideIndex].id) || {};
    const keys = a.record?.length ? a.record : Object.keys(vars).filter((k) => k !== 'step');
    fields = `<div class="manip-state">${icon('sliders')}<span>先在左邊的圖上操作，再送出目前的狀態。</span><code id="manip-vars">${keys.map((k) => `${esc(k)} = ${fmt(vars[k])}`).join('　')}</code></div>`;
  }
  if ((a.type === 'canvas' || a.photoWork) && photoDraft?.activityId === a.id && (!answered || editing) && open)
    return `<div class="activity-prompt"><span class="tag">${TYPE_LABEL[a.type]}</span>${view!.session.activityDeadline ? `<span class="time-chip">剩 ${countdown(view!.session.activityDeadline)}</span>` : ''}<h2>${md(a.prompt)}</h2></div>${photoReviewHtml(a)}`;
  if (a.type === 'canvas') {
    const sk = sketches.get(a.id);
    const preview = sketchPreview.get(a.id);
    fields = `${criteriaHint(a)}<button type="button" class="canvas-launch ${preview ? 'has-preview' : ''}" data-action="open-sketch" data-testid="open-sketch" ${dis}>${preview ? `<img src="${preview}" alt="畫布預覽">` : `<span>${icon('pen')}<strong>開啟畫布作答</strong><small>手寫、作圖${a.allowPhoto !== false ? '，或寫在紙上拍照' : ''}</small></span>`}</button>${sk?.text ? `<p class="answer-note">${esc(sk.text)}</p>` : ''}${a.allowPhoto !== false ? `<label class="btn secondary full photo-quick ${locked ? 'disabled' : ''}">${icon('camera')}<span>直接拍照作答</span><input type="file" accept="image/*" capture="environment" data-action-input="quick-photo" ${dis}></label>` : ''}`;
  }
  const saved = answered
    ? `<div class="saved-answer">${icon('check')}<div><strong>已送出</strong>${a.type === 'canvas' || isPhotoValue(answered.value) ? canvasValuePreview(answered.value) : `<span>${answerDisplay(answered.value, a)}</span>`}</div>${open && !editing ? `<button class="text-button" data-action="edit-answer">修改</button>` : ''}</div>`
    : '';
  const submit = (!answered || editing) ? btn(over ? '時間到' : open ? (a.type === 'manipulate' ? '送出我的操作' : '送出答案') : '等待老師開放', 'submit-answer', 'primary full', 'check', `data-testid="submit-answer" ${!open ? 'disabled' : ''}`) : '';
  const keys = a.type === 'numeric' && (!answered || editing); // 作答鍵盤浮在答案框下方（#keypad），這裡只留送出鈕
  const deadline = view!.session.activityOpen && view!.session.activityDeadline;
  const timer = over ? '<span class="time-chip up" data-testid="student-time-up">時間到，作答已鎖定</span>' : deadline ? `<span class="time-chip">剩 ${countdown(deadline)}</span>` : '';
  return `<div class="activity-prompt"><span class="tag">${TYPE_LABEL[a.type]}</span>${timer}<h2>${md(a.prompt)}</h2></div>${saved}${(!answered || editing) ? fields : ''}<div class="answer-dock ${keys ? 'with-keys' : ''}"><div class="submit-area">${submit}<p id="answer-status" role="status" class="muted small-text">${answered && !editing ? '' : open ? '' : '可以先操作與思考。'}</p></div></div>`;
}
/** 湊數挑戰的作答區：點數字卡與運算符號組成算式，即時算出目前的值。 */
const MAKE_OPS: [string, string, string][] = [
  ['+', '＋', 'plus'],
  ['-', '−', 'minus'],
  ['*', '×', 'times'],
  ['/', '÷', 'div'],
  ['(', '(', 'open'],
  [')', ')', 'close'],
];
function makeFormHtml(a: Activity, expr: string, locked: boolean) {
  const cards = a.cards || [];
  const r = makeCheck(expr, cards, a.target || '0');
  const value = r.value !== undefined && Number.isFinite(r.value) ? `≈ ${+r.value.toFixed(3)}` : '';
  const status = !expr
    ? '點數字卡和運算符號，組成算式。'
    : r.ok
      ? '✓ 湊到了！按「送出答案」'
      : r.error && r.error !== '每張卡片都要用到'
        ? r.error
        : !r.complete
          ? '算式還沒完成'
          : r.error
            ? `${value}，${r.error}`
            : `${value}，還不是目標數`;
  const dis = locked ? 'disabled' : '';
  return `<div class="make-board" data-testid="make-board"><div class="make-goal small"><small>目標</small><b>${md(a.target || '')}</b></div><div class="make-expr ${r.ok ? 'ok' : ''}" data-testid="make-expr">${expr ? md(makeText(expr, cards)) : '<span class="muted">（還沒有算式）</span>'}</div><p class="make-status ${r.ok ? 'ok' : ''}" data-testid="make-status" role="status">${status}</p><div class="make-cards">${cards.map((c, i) => `<button type="button" class="make-card" data-action="make-key" data-key="[${i}]" data-testid="make-card-${i}" ${r.used[i] || locked ? 'disabled' : ''}>${md(c)}</button>`).join('')}</div><div class="make-ops">${MAKE_OPS.map(([k, label, id]) => `<button type="button" class="make-op" data-action="make-key" data-key="${k}" data-testid="make-op-${id}" ${dis}>${label}</button>`).join('')}<button type="button" class="make-op" data-action="make-back" data-testid="make-back" aria-label="刪掉最後一個" ${dis}>⌫</button><button type="button" class="make-op wide" data-action="make-clear" data-testid="make-clear" ${dis}>清除</button></div></div>`;
}
// 作答鍵盤：數字＋運算＋√／分數／括號，觸控裝置不跳出系統鍵盤（不用切換）。
// √ 會插入 √( )、游標在括號裡；打完數字按 ＋ − ÷ 或 √ 會自動跳出根號。
const MATH_KEYS: [string, string, string][] = [
  ['7', '7', 'num'], ['8', '8', 'num'], ['9', '9', 'num'], ['√', '√', 'op'], ['⌫', 'back', 'op'],
  ['4', '4', 'num'], ['5', '5', 'num'], ['6', '6', 'num'], ['分數', 'frac', 'op'], ['( )', 'paren', 'op'],
  ['1', '1', 'num'], ['2', '2', 'num'], ['3', '3', 'num'], ['＋', '+', 'op'], ['−', '-', 'op'],
  ['0', '0', 'num'], ['.', '.', 'num'], ['◀', 'left', 'move'], ['▶', 'right', 'move'], ['清空', 'clear', 'op'],
];
const KEY_LABEL: Record<string, string> = { back: '刪除', frac: '分數', paren: '括號', left: '游標左移', right: '游標右移', clear: '清空這一格' };
// 舊版鍵盤有「⌨ 切換系統鍵盤」，切換後一直記在這台裝置上：學生誤按後每一格都跳注音鍵盤、蓋住作答鍵盤。清掉舊紀錄。
try {
  localStorage.removeItem('mck-syskb');
} catch {
  /* 無痕模式 */
}
/** 觸控裝置不跳系統鍵盤（用作答鍵盤）；有滑鼠的電腦照常可以打字。 */
function numericInputMode() {
  return matchMedia('(pointer: coarse)').matches ? 'none' : 'text';
}
function mathKeys(dis: string) {
  return `<div class="math-keys" aria-label="作答鍵盤">${MATH_KEYS.map(([label, key, kind]) => `<button type="button" class="key-${kind}" data-action="math-key" data-key="${key}" ${KEY_LABEL[key] ? `aria-label="${KEY_LABEL[key]}"` : ''} ${dis}>${label}</button>`).join('')}</div><p class="muted small-text key-hint">√ 會自動加括號；按 ▶ 跳出括號、從分子到分母。</p>`;
}
/**
 * 浮動作答鍵盤：點答案框時出現在答案框正下方（題目有好幾格時放在最後一格下面，不會蓋住任何一格），
 * 下方放不下就放在上方；不用再捲到面板底部找鍵盤。標題列有「下一格」「送出」「收起」。
 */
function keypadHtml() {
  const mode = keypadMode();
  const tab = (m: 'keys' | 'hand', label: string) => `<button type="button" data-action="keypad-mode" data-mode="${m}" data-testid="keypad-mode-${m}" aria-pressed="${mode === m}">${label}</button>`;
  return `<div class="keypad" id="keypad" data-testid="keypad" data-mode="${mode}" hidden><div class="keypad-head"><div class="keypad-mode" role="group" aria-label="輸入方式">${tab('keys', '鍵盤')}${tab('hand', '手寫')}</div><span class="keypad-timer" id="keypad-timer" data-testid="keypad-timer"></span>${btn('下一格', 'keypad-next', 'quiet', 'next', 'data-testid="keypad-next"')}${btn('送出', 'keypad-submit', 'primary', 'check', 'data-testid="keypad-submit"')}${btn('', 'keypad-close', 'icon-btn', 'x', 'aria-label="收起鍵盤"')}</div><div class="keypad-keys">${mathKeys('')}</div><div class="keypad-hand"><canvas class="hand-pad" data-testid="hand-pad" aria-label="手寫答案區"></canvas><div class="hand-bar"><span id="hand-status" class="muted small-text" aria-live="polite">${HAND_HINT}</span>${btn('清除', 'hand-clear', 'quiet', 'erase', 'data-testid="hand-clear"')}${btn('辨識', 'hand-read', 'secondary', 'spark', 'data-testid="hand-read"')}</div></div></div>`;
}
let keypadFor: HTMLInputElement | null = null;
/** 重畫後放回鍵盤時：只擺位置，不捲動面板。 */
let keypadQuiet = false;
/* 手寫模式：寫完停筆約 1 秒自動辨識，結果填進答案框（下方「系統讀到」可再確認），不對就清除重寫或改用鍵盤 */
const HAND_HINT = '用手指或 Apple Pencil 寫一個答案，停筆後自動辨識';
let hand: HandPad | null = null,
  handBusy = false;
function keypadMode(): 'keys' | 'hand' {
  return prefs.get<string>('keypadMode', 'keys') === 'hand' ? 'hand' : 'keys';
}
function handStatus(html: string, cls = '') {
  const el = document.querySelector<HTMLElement>('#hand-status');
  if (!el) return;
  el.className = `small-text ${cls || 'muted'}`;
  el.innerHTML = html;
}
function mountHandPad() {
  hand?.destroy();
  hand = null;
  const canvas = document.querySelector<HTMLCanvasElement>('#keypad .hand-pad');
  if (canvas) hand = new HandPad(canvas, () => void recognizeHand());
}
async function recognizeHand() {
  const input = keypadFor;
  if (!hand || hand.empty || !input || !view) return;
  if (handBusy) return;
  handBusy = true;
  const version = hand.version;
  handStatus('辨識中…');
  try {
    const r = await api<{ text: string; ok: boolean; message?: string }>(`/sessions/${view.session.id}/ocr`, 'POST', {
      dataUrl: hand.toDataUrl(),
      ...((window as unknown as { __mckOcrMock?: string }).__mckOcrMock !== undefined ? { mockText: (window as unknown as { __mckOcrMock?: string }).__mckOcrMock } : {}),
    });
    if (keypadFor !== input) return; // 已經換到別格
    if (r.ok) {
      input.value = r.text;
      input.dispatchEvent(new Event('input', { bubbles: true }));
      handStatus(`讀到 ${answerHtml(r.text)}　對了按「送出」，不對就「清除」重寫`, 'hand-ok');
    } else handStatus(esc(r.message || '看不清楚，請再寫一次'), 'hand-warn');
  } catch (e) {
    handStatus(esc((e as Error).message), 'hand-warn');
  } finally {
    handBusy = false;
  }
  // 辨識期間又多寫了筆畫：再辨識一次
  if (hand && hand.version !== version && keypadFor === input) void recognizeHand();
}
function keypadInputs() {
  return [...document.querySelectorAll<HTMLInputElement>('#student-answer .numeric-input:not([disabled])')];
}
function openKeypad(input: HTMLInputElement) {
  const kp = document.querySelector<HTMLElement>('#keypad');
  if (!kp || user?.role !== 'student') return;
  if (keypadFor !== input && hand) {
    hand.clear(); // 換格就清空手寫板
    handStatus(HAND_HINT);
  }
  keypadFor = input;
  kp.hidden = false;
  kp.querySelector<HTMLElement>('[data-action="keypad-next"]')!.hidden = keypadInputs().length < 2;
  // 鍵盤標題列也顯示倒數：題目捲出畫面時，學生仍看得到剩下多少時間
  const s = view?.session,
    mine = myPractice();
  const deadline = mine?.st.status === 'working' ? mine.st.deadline : s?.activityOpen && s.activityDeadline ? s.activityDeadline : 0;
  const timer = kp.querySelector('#keypad-timer');
  if (timer) timer.innerHTML = deadline ? `剩 ${countdown(deadline)}` : '';
  placeKeypad(!keypadQuiet);
  hand?.fit();
}
let keypadPadded: HTMLElement | null = null;
function closeKeypad() {
  const kp = document.querySelector<HTMLElement>('#keypad');
  if (kp) kp.hidden = true;
  // 答案框也放開焦點：下次點它才會再觸發 focusin（和上面的 click 一起，兩條路都能叫出鍵盤）
  if (keypadFor && document.activeElement === keypadFor) keypadFor.blur();
  keypadFor = null;
  // 暫時加的底部空白稍後才拿掉：按下「送出」時（pointerdown 先收鍵盤）版面不能立刻跳動，否則點擊會落空
  const padded = keypadPadded;
  keypadPadded = null;
  if (padded)
    setTimeout(() => {
      if (keypadPadded !== padded) padded.style.paddingBottom = '';
    }, 700);
}
/**
 * 擺放順序：① 整組答案框的正下方（放得下時，每一格都看得到）；② 作答面板左邊、投影片上方（橫向 iPad／電腦）；
 * ③ 這一格（含「系統讀到」預覽）的正下方，必要時把面板往上捲（手機、直向 iPad 題目較長時；用「下一格」換格）。
 * scroll 只在打開或換格時才捲，學生自己捲動面板時鍵盤只跟著答案框移動。
 */
function placeKeypad(scroll = false) {
  const kp = document.querySelector<HTMLElement>('#keypad');
  const input = keypadFor;
  if (!kp || kp.hidden || !input) return;
  if (!input.isConnected) return closeKeypad();
  // 系統鍵盤跳出來時，看得到的高度比視窗小：用 visual viewport 的底邊
  const vv = window.visualViewport;
  const innerHeight = vv ? Math.min(window.innerHeight, vv.offsetTop + vv.height) : window.innerHeight;
  const gap = 6,
    margin = 8;
  let r = input.getBoundingClientRect();
  const w = Math.min(innerWidth - margin * 2, Math.max(r.width, 380), 460);
  kp.style.width = `${w}px`;
  const h = kp.offsetHeight;
  // 「送出」列：內容短時緊接在答案框下面（inline），內容長時黏在面板底部（sticky）。黏在底部時鍵盤不蓋住它。
  const dockEl = input.closest('#student-answer')?.querySelector('.answer-dock');
  const scroller = input.closest('.panel-scroll') as HTMLElement | null;
  let dock = dockEl?.getBoundingClientRect();
  const box = (scroller || input.closest('.panel-col'))?.getBoundingClientRect();
  const stuck = !!dock && !!box && dock.bottom >= box.bottom - 20;
  // 「送出」緊接在答案框下面、但下面放不下鍵盤：把面板往上捲（必要時暫時加底部空白），答案框仍要看得到
  if (scroll && dock && box && scroller && !stuck && dock.bottom + gap + h > innerHeight - margin) {
    const need = dock.bottom + gap + h - (innerHeight - margin);
    if (r.top - need >= box.top) {
      scroller.style.paddingBottom = `${h + 24}px`;
      keypadPadded = scroller;
      scroller.scrollTop += need;
      r = input.getBoundingClientRect();
      dock = dockEl!.getBoundingClientRect();
    }
  }
  const floor = dock && stuck && dock.top - h - margin > margin ? Math.min(innerHeight, dock.top) : innerHeight;
  const maxTop = floor - h - margin;
  const preview = document.querySelector(`[data-preview="${input.id}"]`);
  const group = input.closest('.numeric-items');
  const panel = input.closest('.panel-col')?.getBoundingClientRect();
  let top: number, left: number;
  const groupBottom = group ? group.getBoundingClientRect().bottom + gap : 0;
  if (dock && !stuck && r.top >= 0 && dock.bottom + gap + h <= innerHeight - margin) {
    // 答案框和「送出」都看得到，鍵盤接在「送出」下面
    top = dock.bottom + gap;
    left = r.right - w;
  } else if (groupBottom && groupBottom <= maxTop && r.top >= 0) {
    top = groupBottom;
    left = r.right - w;
  } else if (panel && panel.left >= w + margin * 2 && panel.top < r.top) {
    top = Math.min(Math.max(margin, r.top - 40), maxTop);
    left = panel.left - w - gap;
  } else {
    const anchor = () => ((preview?.getBoundingClientRect().bottom ?? 0) || r.bottom) + gap;
    if (scroll && scroller && anchor() > maxTop) {
      // 面板內容太短捲不上去：暫時在底部加空白（收起鍵盤時拿掉），讓答案框能捲到鍵盤上方
      scroller.style.paddingBottom = `${h + 24}px`;
      keypadPadded = scroller;
      scroller.scrollTop += anchor() - maxTop;
      r = input.getBoundingClientRect();
    }
    // 還是放不下就放在這一格上方
    top = anchor() <= maxTop ? anchor() : r.top - h - gap >= margin ? r.top - h - gap : maxTop;
    left = r.right - w;
  }
  kp.style.top = `${Math.round(Math.max(margin, top))}px`;
  kp.style.left = `${Math.round(Math.min(Math.max(margin, left), innerWidth - w - margin))}px`;
}
/** 游標在 √(數字|) 裡、括號剛好在右邊：回傳要跳出的位置。 */
function radicalExit(v: string, at: number) {
  return /√\(\d+$/.test(v.slice(0, at)) && v[at] === ')' ? at + 1 : at;
}
function keyInput(input: HTMLInputElement, key: string) {
  let v = input.value,
    s = input.selectionStart ?? v.length,
    e = input.selectionEnd ?? v.length;
  const sel = v.slice(s, e);
  const put = (text: string, caret = text.length) => {
    v = v.slice(0, s) + text + v.slice(e);
    s = e = s + caret;
  };
  const exit = () => {
    if (s === e) s = e = radicalExit(v, s);
  };
  if (key === 'clear') {
    v = '';
    s = e = 0;
  } else if (key === 'back') {
    if (s !== e) put('', 0);
    else if (s > 0) {
      // 空的 √( ) 或 ( )：一次刪掉整組
      const empty = v[s - 1] === '(' && v[s] === ')';
      const from = empty && v[s - 2] === '√' ? s - 2 : s - 1;
      v = v.slice(0, from) + v.slice(empty ? s + 1 : s);
      s = e = from;
    }
  } else if (key === 'left') s = e = Math.max(0, s - 1);
  else if (key === 'right') s = e = v.startsWith(')/(', e) ? e + 3 : Math.min(v.length, e + 1);
  else if (key === '√') {
    exit();
    if (sel) put(`√(${sel})`);
    else put('√()', 2);
  } else if (key === 'frac') {
    exit();
    if (sel) put(`(${sel})/()`, sel.length + 4);
    else if (s > 0 && /[\d)]/.test(v[s - 1])) put('/()', 2); // 前面已有分子，例如 4√5 → 4√5/( )
    else put('()/()', 1);
  } else if (key === 'paren') put(sel ? `(${sel})` : '()', sel ? sel.length + 2 : 1);
  else {
    if ('+-'.includes(key)) exit();
    put(key);
  }
  input.value = v;
  input.setSelectionRange(s, e);
  input.dispatchEvent(new Event('input', { bubbles: true }));
  input.focus();
}
function criteriaHint(a: Activity) {
  if (!a.rubric) return '';
  return `<details class="criteria-hint"><summary>${icon('target')}成功標準（老師會依這些給分）</summary><ul>${a.rubric.criteria.map((c) => `<li><strong>${md(c.label)}</strong>（${c.points} 分）：${md(c.levels.find((l) => l.score === c.points)?.description || '')}</li>`).join('')}</ul></details>`;
}
function feedbackHtml(a: Activity) {
  const mine = currentStudentAnswer(a);
  if (!mine) return '';
  const g = gradeFor(mine.id);
  if (!g) return '';
  const rubric = a.rubric;
  if (g.depth === 'verdict')
    return `<section class="feedback-card ${g.correct ? 'right' : 'wrong'}" data-testid="student-feedback"><header><span>${icon('stamp')}老師的回饋</span><strong class="verdict-mark">${g.correct ? '✓ 正確' : '✗ 再檢查'}</strong></header>${(mine.value as CanvasAnswer).imageId ? `<div class="redpen-host" data-image="${esc((mine.value as CanvasAnswer).imageId!)}"></div>` : ''}${g.feedback ? `<p class="feedback-text">${md(g.feedback)}</p>` : ''}${g.transcript ? `<details><summary>AI 讀到的手寫內容（讀錯請告訴老師）</summary><pre>${esc(g.transcript)}</pre></details>` : ''}</section>`;
  const work = (mine.value as CanvasAnswer).work;
  // 快速批改：在自己確認過的辨識稿上看到圈出的錯處（不在照片上畫）
  if (g.basis === 'text' && work)
    return `<section class="feedback-card" data-testid="student-feedback"><header><span>${icon('stamp')}老師的回饋</span><strong>${g.total}<small>/ ${g.max}</small></strong></header><div class="work-lines marked" data-testid="feedback-marks">${workHtml(work, g.marks)}</div>${g.feedback ? `<p class="feedback-text">${md(g.feedback)}</p>` : ''}</section>`;
  return `<section class="feedback-card" data-testid="student-feedback"><header><span>${icon('stamp')}老師的回饋</span><strong>${g.total}<small>/ ${g.max}</small></strong></header>${(mine.value as CanvasAnswer).imageId ? `<div class="redpen-host" data-image="${esc((mine.value as CanvasAnswer).imageId!)}"></div>` : ''}<ul class="criteria-scores">${g.scores.map((s) => `<li><span>${md(rubric?.criteria.find((c) => c.id === s.criterionId)?.label || s.criterionId)}</span><b>${s.score}/${rubric?.criteria.find((c) => c.id === s.criterionId)?.points ?? ''}</b>${s.comment ? `<small>${md(s.comment)}</small>` : ''}</li>`).join('')}</ul>${g.feedback ? `<p class="feedback-text">${md(g.feedback)}</p>` : ''}${g.transcript ? `<details><summary>AI 讀到的手寫內容（讀錯請告訴老師）</summary><pre>${esc(g.transcript)}</pre></details>` : ''}</section>`;
}
function screenMode() {
  return currentRoute.startsWith('/screen/');
}
function needsPanelFocus() {
  return user?.role === 'student' && studentTab === 'answer';
}
/** 學生端整頁重畫（老師加時、開彈幕、時間到…）時保留的狀態：面板捲動位置、正在輸入的答案框與游標、鍵盤。 */
const KEEP_SCROLL = ['.panel-col .panel-scroll', '.panel-col', '#slide-stage', '.stage-col'];
/** 測驗卡兩個捲動區的位置（題目區、作答區），記著是哪一題；同一題重畫後放回去。 */
const QUIZ_SCROLL = ['.quiz-q-body', '.quiz-q-answers'];
function saveQuizScroll() {
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!card?.dataset.quizQ) return null;
  return { q: card.dataset.quizQ, tops: QUIZ_SCROLL.map((sel) => card.querySelector<HTMLElement>(sel)?.scrollTop ?? 0) };
}
function restoreQuizScroll(k: ReturnType<typeof saveQuizScroll>) {
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!k || !card || card.dataset.quizQ !== k.q) return;
  QUIZ_SCROLL.forEach((sel, i) => {
    const el = card.querySelector<HTMLElement>(sel);
    if (el && k.tops[i]) el.scrollTop = k.tops[i];
  });
}
let keepKey = '',
  rerenderedAt = 0;
function keepStudentUi(key: string) {
  const same = key === keepKey;
  keepKey = key;
  if (!same) return null;
  const active = document.activeElement;
  const input = keypadFor?.isConnected ? keypadFor : active instanceof HTMLInputElement && active.classList.contains('numeric-input') ? active : null;
  return {
    scroll: KEEP_SCROLL.map((sel) => document.querySelector<HTMLElement>(sel)?.scrollTop ?? 0),
    // 為了擺鍵盤暫時加在面板底部的空白也要留著，否則捲動位置會被截掉
    pad: keypadPadded?.isConnected ? keypadPadded.style.paddingBottom : '',
    page: window.scrollY,
    input: input?.id || '',
    keypad: !!input && !!keypadFor && !document.querySelector<HTMLElement>('#keypad')?.hidden,
    caret: [input?.selectionStart ?? null, input?.selectionEnd ?? null] as const,
    buttons: buttonTops(),
  };
}
/** 作答區每個按鈕的位置：重畫前後比一比，有跳動才暫時擋點擊。 */
function buttonTops() {
  return [...document.querySelectorAll<HTMLElement>('#student-answer [data-action]')].map((b) => Math.round(b.getBoundingClientRect().top));
}
function restoreStudentUi(k: NonNullable<ReturnType<typeof keepStudentUi>>) {
  const scroller = document.querySelector<HTMLElement>('.panel-col .panel-scroll');
  if (k.pad && scroller && k.keypad) {
    scroller.style.paddingBottom = k.pad;
    keypadPadded = scroller;
  }
  KEEP_SCROLL.forEach((sel, i) => {
    const el = document.querySelector<HTMLElement>(sel);
    if (el && k.scroll[i]) el.scrollTop = k.scroll[i];
  });
  if (k.page) window.scrollTo(0, k.page);
  const now = buttonTops();
  if (k.buttons.length && (now.length !== k.buttons.length || now.some((y, i) => Math.abs(y - k.buttons[i]) > 6))) rerenderedAt = Date.now();
  const input = k.input ? document.getElementById(k.input) : null;
  if (!(input instanceof HTMLInputElement) || input.disabled || !k.keypad) return;
  // 鍵盤放回原處就好，不要再捲動面板
  keypadQuiet = true;
  try {
    input.focus({ preventScroll: true });
    if (k.caret[0] !== null) input.setSelectionRange(k.caret[0], k.caret[1] ?? k.caret[0]);
    if (keypadFor !== input || document.querySelector<HTMLElement>('#keypad')?.hidden) openKeypad(input);
  } finally {
    keypadQuiet = false;
  }
}
/** 重畫後這段時間內點到的選項不算（畫面剛跳動，可能點錯）。 */
const SETTLE_MS = 450;
const SETTLE_ACTIONS = new Set(['choose', 'scale', 'quiz-choose', 'quiz-conf', 'make-key', 'raid-answer', 'raid-pick', 'duel-rule', 'duel-tile']);
function renderSession() {
  if (!view || !user) return;
  // 拆掉白板前：收尾還沒抬筆的一筆，把還沒存的筆跡同步交給存檔佇列（新白板讀得到）
  board?.commit();
  void board?.flush();
  board?.destroy();
  board = null;
  viz?.destroy();
  viz = null;
  const teacher = user.role === 'teacher',
    s = view.session,
    screen = screenMode();
  const reached = reachedOf(s);
  // 學生自主瀏覽：只能停在已翻到的頁（換了課堂、舊的頁碼超出範圍時回到老師目前的頁）
  // 同步翻頁時記住老師目前的頁：老師切成自主瀏覽時，學生從這一頁開始翻（不會跳回剛進課堂時的頁）
  if (!teacher && (s.followTeacher || studentSlide > reached || view.lesson.slides[studentSlide]?.pending)) studentSlide = s.slideIndex;
  const index = teacher || s.followTeacher ? s.slideIndex : studentSlide;
  const slide = view.lesson.slides[index] || view.lesson.slides[0];
  const a = !teacher && index !== s.slideIndex ? undefined : slide.activity;
  const own = a ? currentStudentAnswer(a) : undefined;
  if (own && !editing && a?.type !== 'canvas' && a?.type !== 'manipulate') draft = own.value;
  const total = view.lesson.slides.length;
  const hadQuizFocus = !teacher && app.classList.contains('quiz-focus');
  app.className = `classroom ${teacher ? 'teacher-room' : 'student-room'} ${hadQuizFocus ? 'quiz-focus' : ''} ${screen ? 'big-screen' : ''} ${needsPanelFocus() ? 'show-panel' : ''} ${!teacher && a && s.activityOpen && (!own || editing) ? 'answering' : ''} ${!teacher && view.cross && s.cross ? 'xl-on' : ''} ${teacher && livePending()?.sessionId === s.id ? 'slide-syncing' : ''}`;
  const panel = teacher ? teacherPanel(a, screen) : studentPanel(a, index);
  // 重畫時（例如按「公布結果」）保留動畫的播放位置
  const oldVideo = document.querySelector<HTMLVideoElement>('.anim-focus video');
  const resume = oldVideo
    ? { t: oldVideo.currentTime, paused: oldVideo.paused, muted: oldVideo.muted, volume: oldVideo.volume }
    : null;
  // 同一頁、同一題重畫：記下捲動位置與正在輸入的格子，畫完放回去
  const keep = teacher ? null : keepStudentUi(`${s.id}:${index}:${a?.id ?? ''}:${studentTab}:${editing}`);
  const quizKeep = teacher ? null : saveQuizScroll();
  app.innerHTML = `<header class="room-bar"><div class="room-identity">${teacher ? btn('返回', 'dashboard', 'icon-btn', 'back', 'aria-label="返回課程"') : `<span class="brand-mark small">${icon('sigma')}</span>`}<div><strong>${esc(teacher ? s.title : `${s.className}・${user.seat} 號`)}</strong><small>${teacher ? esc(s.className) : esc(view.lesson.title)}</small></div></div><div class="room-progress" aria-label="第 ${index + 1} 頁，共 ${total} 頁"><span>${index + 1}</span>/<span>${total}</span></div><div class="room-actions"><span id="sync-status" class="sync-status"><i></i>已連線</span>${teacher ? `${btn(screen ? '一般' : '大屏', 'screen', 'quiet', 'screen', 'title="切換大屏授課"')}` : ''}${btn('', 'fullscreen', 'icon-btn', 'expand', 'aria-label="全螢幕" title="全螢幕"')}${!teacher && s.danmakuOpen && !s.ended ? btn('彈幕', 'danmaku-bar', `quiet danmaku-btn ${danmakuBar ? 'selected' : ''}`, 'spark', 'data-testid="danmaku-open"') : ''}${teacher ? '' : btn('', 'logout', 'icon-btn', 'logout', 'aria-label="登出" title="登出"')}</div></header><div class="room-main"><main class="stage-col"><article class="slide-stage" data-testid="session-slide" id="slide-stage">${slideMarkup(slide, index, total)}<div id="quiz-board-host">${teacher ? quizBoardHtml() : ''}</div><div id="raid-board-host">${showRaidBoard() ? raidBoardHtml(view.raid!, s.lessonId) : showRaidMap() ? raidMapHtml(view.raidMap!, s.lessonId) : ''}</div><div id="class-goal-host">${teacher ? classGoalHtml(view) : ''}</div><div id="duel-board-host">${showDuelBoard() ? duelBoardHtml(view.duel!) : ''}</div><div id="cross-live-host">${teacher && view.cross && s.cross ? crossBoardHtml() : ''}</div></article><nav class="slide-nav" aria-label="翻頁與白板工具">${btn('', 'prev-slide', 'icon-btn nav-btn', 'prev', `aria-label="上一頁" ${index === 0 || (!teacher && s.followTeacher) ? 'disabled' : ''}`)}${teacher ? toolbar() : ''}<div class="slide-dots">${view.lesson.slides.map((sl, i) => `<button class="${i === index ? 'active' : ''} ${sl.activity ? 'has-q' : ''} ${i === s.slideIndex && !teacher ? 'live' : ''} ${sl.pending ? 'pending' : ''}" data-action="go-slide" data-index="${i}" aria-label="第 ${i + 1} 頁${sl.phase ? `・${esc(sl.phase)}` : ''}${sl.pending ? '（老師還沒翻到）' : ''}" title="${esc(sl.pending ? '老師還沒翻到' : sl.phase || sl.title)}" ${!teacher && (s.followTeacher || i > reached) ? 'disabled' : ''}><span></span></button>`).join('')}</div>${btn('', 'next-slide', 'icon-btn nav-btn primary', 'next', `aria-label="下一頁" data-testid="next-slide" ${index === total - 1 || (!teacher && (s.followTeacher || index >= reached)) ? 'disabled' : ''}`)}</nav></main><aside class="panel-col" aria-label="${teacher ? '課堂互動' : '作答區'}">${panel}</aside></div>${teacher ? '' : `<nav class="phone-tabs" aria-label="切換"><button class="${studentTab === 'slide' ? 'selected' : ''}" data-action="student-tab" data-tab="slide">${icon('book')}教材</button><button class="${studentTab === 'answer' ? 'selected' : ''}" data-action="student-tab" data-tab="answer">${icon('pen')}作答${a && s.activityOpen && (!own || editing) ? '<i class="badge-dot"></i>' : ''}</button></nav>`}<div id="buzz-root"></div><div id="danmaku-root">${teacher ? '' : danmakuStudentHtml()}</div>${teacher ? '' : keypadHtml()}`;
  const stage = document.querySelector<HTMLElement>('#slide-stage')!;
  renderBuzzLayer();
  if (!teacher) mountHandPad();
  applyQuizFocus();
  // 先放回測驗卡的捲動，再比對按鈕位置（否則捲動還沒放回就判定按鈕跳動、擋掉第一下點擊）
  restoreQuizScroll(quizKeep);
  if (keep) restoreStudentUi(keep);
  if (teacher) syncDanmaku(view.danmaku, s.danmakuClearedAt, serverTime());
  if (
    figZoom &&
    (figZoom.slideId !== slide.id || (figZoom.index < 0 ? !slide.animation?.src : !slide.figures?.[figZoom.index]))
  )
    figZoom = null;
  if (figZoom) stage.insertAdjacentHTML('beforeend', figureFocusHtml(slide));
  const mapHost = document.querySelector<HTMLElement>('#raid-board-host');
  if (mapHost) wireArt(mapHost);
  // 頁數多、頁碼點要捲動時：把目前這一頁的點捲到中間
  const dots = document.querySelector<HTMLElement>('.slide-dots');
  const dot = dots?.querySelector<HTMLElement>('.active');
  if (dots && dot && dots.scrollWidth > dots.clientWidth) dots.scrollLeft += dot.getBoundingClientRect().left - dots.getBoundingClientRect().left - (dots.clientWidth - dot.offsetWidth) / 2;
  const duelHost = document.querySelector<HTMLElement>('#duel-board-host');
  if (duelHost && showDuelBoard()) updateDuelBoard(duelHost, view.duel!, serverTime());
  if (view.cross && s.cross) refreshCross();
  celebrateGoal(view);
  const video = stage.querySelector<HTMLVideoElement>('.anim-focus video');
  if (video && resume) {
    video.muted = resume.muted;
    video.volume = resume.volume;
    video.autoplay = !resume.paused;
    video.addEventListener('loadedmetadata', () => (video.currentTime = resume.t), { once: true });
  } else if (video) {
    // 剛點開：先有聲播放（有旁白的短片）；瀏覽器擋下有聲自動播放時改成靜音播放
    video.play().catch(() => {
      video.muted = true;
      return video.play().catch(() => {});
    });
  }
  const vizHost = stage.querySelector<HTMLElement>('.viz-host');
  if (vizHost && slide.interactive)
    viz = mountInteractive(vizHost, slide.interactive, vizState.get(slide.id), (vars) => {
      vizState.set(slide.id, vars);
      const out = document.querySelector('#manip-vars');
      if (out && a?.type === 'manipulate') {
        const keys = a.record?.length ? a.record : Object.keys(vars).filter((k) => k !== 'step');
        out.textContent = keys.map((k) => `${k} = ${fmt(vars[k])}`).join('　');
      }
    });
  const inkKey = boardKey(slide.id);
  board = new Whiteboard(
    stage,
    view.whiteboard[inkKey] || [],
    async (strokes) => {
      // 不等存完：送進同一頁共用的存檔佇列（換頁不用等，筆跡也不會因為舊頁白板被拆掉而遺失）
      saveInk(s.id, inkKey, strokes);
    },
    (m) => toast(m, true),
  );
  if (teacher) {
    board.color = color;
    board.setTool(currentTool);
  } else board.setTool('cursor');
  const frame = document.querySelector<HTMLIFrameElement>('#custom-activity');
  if (frame && slide.customHtml)
    frame.src = `/api/sessions/${encodeURIComponent(s.id)}/slides/${encodeURIComponent(slide.id)}/html`;
  mountRedpens();
  if (teacher) markSlideSyncing();
  preloadNeighbors(index);
}
/** 預載前後各一頁的課本截圖（只有 figures；動畫、影片不預載），換頁時圖已經在快取裡。 */
const preloaded = new Map<string, HTMLImageElement>();
function preloadNeighbors(index: number) {
  const slides = view?.lesson.slides || [];
  // 學生端：還沒翻到的頁是佔位（沒有 figures，伺服器也會回 403），只預載已翻到的頁
  for (const i of [index + 1, index - 1].filter((k) => slides[k] && !slides[k].pending))
    for (const f of slides[i]?.figures || []) {
      const src = assetUrl(f.src);
      if (preloaded.has(src) || /(^|\/)anim-|\.mp4$/i.test(f.src)) continue;
      const img = new Image();
      img.decoding = 'async';
      img.onerror = () => preloaded.delete(src); // 抓失敗（例如短暫斷線）下次經過再試
      img.src = src;
      preloaded.set(src, img);
      if (preloaded.size > 60) preloaded.delete(preloaded.keys().next().value!);
    }
}
function mountRedpens() {
  document.querySelectorAll<HTMLElement>('.redpen-host[data-image]').forEach((host) => {
    const answer = view?.answers.find((x) => (x.value as CanvasAnswer)?.imageId === host.dataset.image);
    mountRedpen(host, `/api/images/${host.dataset.image}`, answer ? gradeFor(answer.id) || null : null);
  });
}
function studentPanel(a: Activity | undefined, index: number) {
  const s = view!.session;
  if (s.ended) return `<div class="quiet-moment"><h2>課堂已結束</h2><p>你的作答已保存。</p></div>`;
  if (myPractice()) return `<div class="panel-scroll"><div id="student-answer">${practiceCard()}</div><div id="class-events">${eventsHtml()}</div></div>`;
  if (view!.cross && s.cross) return `<div class="panel-scroll"><div id="student-answer" data-xl-key="${esc(crossCardKey(view!.cross, serverTime()))}">${crossCardHtml(view!.cross, serverTime())}</div></div>`;
  if (view!.duel && s.duel) return `<div class="panel-scroll"><div id="student-answer" data-duel-key="${esc(duelCardKey(view!.duel, serverTime()))}">${duelCardHtml(view!.duel, serverTime())}</div></div>`;
  if (view!.raid && s.raid) return `<div class="panel-scroll raid-scroll"><div id="student-answer" data-raid-key="${esc(raidCardKey(view!.raid, serverTime()))}">${raidCardHtml(view!.raid, serverTime())}</div></div>`;
  if (view!.quiz && s.quiz) {
    const html = quizCard();
    return `<div class="panel-scroll"><div id="student-answer" data-quiz-key="${esc(quizCardKey(html))}" data-quiz-q="${esc(quizQuestionKey())}">${html}</div><div id="class-events">${eventsHtml()}</div></div>`;
  }
  if (s.pkLobby?.buzz && !pkTakenSeats(s.pkLobby).has(user!.seat!)) return `<div class="panel-scroll"><div id="student-answer">${pkBuzzCard()}</div></div>`;
  if (index !== s.slideIndex)
    return `<div class="quiet-moment"><h2>自主瀏覽中</h2><p>作答只開放在老師目前的頁面。</p>${btn('回到目前頁面', 'go-slide', 'primary', 'arrow', `data-index="${s.slideIndex}"`)}</div>`;
  if (!a && view!.lesson.slides[index]?.crossPage) return `<div class="quiet-moment" data-testid="cross-wait">${icon('grid')}<h2>等老師開始十字交乘對戰</h2><p>開始後這裡會出現你的題目。</p></div><div id="class-events">${eventsHtml()}</div>`;
  if (!a) return `<div class="quiet-moment">${icon('sigma')}<h2>先看、先想</h2><p>這一頁沒有題目，跟著老師操作圖形。</p></div><div id="class-events">${eventsHtml()}</div>`;
  const released = feedbackHtml(a);
  return `<div class="panel-scroll"><div id="student-answer">${answerForm(a)}</div>${s.resultsVisible ? `<details class="student-results" open><summary>全班結果</summary><div id="aggregate">${aggregateHtml(view!)}</div>${ownVerdict(a)}</details>` : ''}<div id="student-feedback">${released}</div><div id="class-events">${eventsHtml()}</div></div>`;
}
function ownVerdict(a: Activity) {
  const mine = currentStudentAnswer(a);
  if (!mine || mine.correct === undefined) return '';
  const items = mine.itemsCorrect?.length
    ? `<span class="item-verdicts">${mine.itemsCorrect.map((ok, i) => `<b class="${ok ? 'ok' : 'no'}">(${i + 1}) ${ok ? '✓' : '✗'}</b>`).join('')}</span>`
    : '';
  return `<p class="verdict ${mine.correct ? 'ok' : 'no'}">${icon(mine.correct ? 'check' : 'x')}<span>${mine.correct ? '你答對了！' : '這次沒對，看看解析再想一次。'}${mine.note ? `<small>${md(mine.note)}</small>` : ''}</span>${items}</p>`;
}
function teacherPanel(a: Activity | undefined, screen: boolean) {
  const s = view!.session;
  const gradable = a && a.rubric && (a.type === 'canvas' || a.type === 'short' || (a.type === 'numeric' && !!a.photoWork));
  const activity = a
    ? `<section class="teacher-activity"><div class="activity-top">${tag(TYPE_LABEL[a.type])}<span id="answer-count" class="count-pill">${view!.aggregate.submitted} / ${view!.aggregate.total}</span></div><h2>${md(a.prompt)}</h2><div class="activity-actions" id="activity-actions">${activityActions(a)}</div><div id="aggregate">${aggregateHtml(view!)}</div><div id="practice-board">${practiceBoard(a)}</div>${screen ? '' : `<div id="responses">${responsesHtml(a)}</div>`}${!screen && a.aiAllowed && ['short', 'numeric', 'canvas', 'single', 'multiple'].includes(a.type) ? btn('AI 整理本題迷思', 'summarize', 'quiet full', 'spark') : ''}</section>`
    : `<div class="quiet-moment">${icon('sigma')}<h2>這一頁沒有題目</h2><p>可以用畫筆在圖上標示，或抽籤請同學說明。</p></div>`;
  // 課後檢核・PK 戰在最後另外一頁；測驗或配對進行中時，其他頁也留著控制區（才能結束）
  const onQuizPage = !!view!.lesson.slides[s.slideIndex]?.quizPage || !!view!.lesson.slides[s.slideIndex]?.unitQuizPage;
  const quizSection = onQuizPage || s.quiz || s.pkLobby ? `<section class="quiz-tools" id="quiz-panel">${quizPanel()}</section>` : '';
  // 魔王戰在一節最後一堂的最後一頁；進行中時其他頁也留著控制區
  const onRaidPage = !!view!.lesson.slides[s.slideIndex]?.raidPage;
  const raidSection = onRaidPage || s.raid ? `<section class="quiz-tools raid-tools" id="raid-panel">${raidPanel()}</section>` : '';
  // 步驟格鬥在課後檢核頁前面那一頁；進行中時其他頁也留著控制區
  const onDuelPage = !!view!.lesson.slides[s.slideIndex]?.duelPage;
  const duelSection = onDuelPage || s.duel ? `<section class="quiz-tools duel-tools" id="duel-panel">${duelPanel()}</section>` : '';
  // 十字交乘對戰：只在八上 3-2 的十字交乘對戰頁（或遊戲區開的場次）出現；進行中一直留著控制區。
  // 老師 2026-11-27：右方工具列不放十字交乘對戰（每一課都看得到，太擠）
  const onCrossPage = !!view!.lesson.slides[s.slideIndex]?.crossPage;
  const crossSection = s.cross || onCrossPage ? `<section class="quiz-tools xl-tools" id="cross-panel" data-testid="xl-panel">${crossPanel()}</section>` : '';
  // 間隔複習：課堂一開始（第一頁）先做上一課全班錯最多的題型
  const sp = view!.spaced;
  const spacedSection =
    s.slideIndex === 0 && sp && !s.quiz && !s.pkLobby && !s.raid && !s.ended
      ? `<section class="quiz-tools spaced-tools" data-testid="spaced-panel"><header><strong>${icon('target')}間隔複習（約 3 分鐘）</strong></header><p class="muted small-text">上一課〈${esc(sp.title)}〉全班錯最多的 ${sp.topics.length} 個題型：${sp.topics.map(esc).join('、')}。每題換數字，答完馬上看到對錯與解析。</p>${btn('派間隔複習', 'quiz-spaced', 'primary', 'target', 'data-testid="quiz-spaced"')}</section>`
      : '';
  return `<div class="panel-scroll">${spacedSection}${crossSection}${duelSection}${raidSection}${quizSection}${onQuizPage || onRaidPage || onDuelPage || onCrossPage ? '' : activity}<section class="seat-map" id="seat-map" data-testid="seat-map">${seatMapInner()}</section>${gradable && !screen ? gradingBar(a!) : ''}<section class="class-tools">${screen && a ? drawFilterBar() : ''}<div class="tool-row">${btn(drawLabel(a), 'draw', 'secondary', 'dice', 'data-testid="draw-seat"')}${btn('搶答', 'buzz-open', 'secondary', 'bolt', 'data-testid="buzz-open"')}</div><div id="danmaku-tools">${danmakuTools()}</div><div id="class-events">${eventsHtml()}</div></section>${screen ? '' : `<section class="room-options">${btn(s.followTeacher ? '同步翻頁中' : '學生自主瀏覽', 'toggle-follow', 'quiet', s.followTeacher ? 'screen' : 'book', s.ended ? 'disabled' : '')}${btn('學生加入', 'join-info', 'quiet', 'users')}${btn('AI 整理全班迷思', 'summarize-session', 'quiet', 'spark', 'data-testid="summarize-session"')}${btn('派發作業', 'hw-plan-session', 'quiet', 'pen', 'data-testid="hw-plan-open"')}${btn('結束課堂', 'end-session', 'quiet danger', 'logout', s.ended ? 'disabled' : '')}</section>${view!.lesson.slides[s.slideIndex]?.notes ? `<details class="teacher-notes"><summary>教師備註（學生看不到）</summary><p>${esc(view!.lesson.slides[s.slideIndex].notes)}</p></details>` : ''}`}</div>`;
}
/* ───────────── 作答限時與補救練習 ───────────── */
const TIME_LIMITS: [number, string][] = [
  [30, '30 秒'],
  [60, '1 分鐘'],
  [90, '1 分 30 秒'],
  [120, '2 分鐘'],
  [180, '3 分鐘'],
  [300, '5 分鐘'],
  [0, '不限時'],
];
function clockText(ms: number) {
  const t = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
}
/** 倒數計時的文字；每半秒由 tickClocks() 更新。 */
function countdown(deadline: number, cls = '') {
  return `<span class="countdown ${cls}" data-deadline="${deadline}" role="timer">${clockText(deadline - serverTime())}</span>`;
}
/** 開放作答的時間到了（有限時、而且過了截止時間）。 */
function timeUp() {
  const d = view?.session.activityDeadline;
  return !!view?.session.activityOpen && !!d && serverTime() >= d;
}
function activityActions(a: Activity) {
  const s = view!.session,
    dis = s.ended ? 'disabled' : '';
  // 可拍照的數值題：老師按了才派發拍照交計算過程
  const photo = a.photoWork
    ? btn(s.photoOpen ? '收回拍照題' : '派發拍照題', 'photo-toggle', s.photoOpen ? 'primary' : 'secondary', 'camera', `data-testid="photo-toggle" aria-pressed="${!!s.photoOpen}" ${dis}`)
    : '';
  const results = `${btn(s.resultsVisible ? '隱藏結果' : '公布結果', 'toggle-results', 'secondary', 'chart')}${photo}`;
  if (!s.activityOpen) {
    const limit = prefs.get('activitySeconds', 60);
    const picker = `<label class="time-limit">${icon('clock')}<select id="activity-seconds" aria-label="作答限時" ${dis}>${TIME_LIMITS.map(([v, l]) => `<option value="${v}" ${v === limit ? 'selected' : ''}>${l}</option>`).join('')}</select></label>`;
    return `${btn('開放作答', 'toggle-activity', 'primary', 'play', s.ended ? 'disabled' : 'data-testid="toggle-activity"')}${results}${picker}`;
  }
  const stop = btn('結束作答', 'toggle-activity', 'secondary', 'x', 'data-testid="toggle-activity"');
  if (!s.activityDeadline) return `${stop}${results}<span class="time-state">不限時</span>`;
  if (!timeUp()) return `${stop}${results}<span class="time-state">剩 ${countdown(s.activityDeadline)}</span>`;
  return `${stop}${results}<div class="time-up" data-testid="time-up"><strong>${icon('clock')}時間到，作答已鎖定</strong>${btn('＋30 秒', 'extend-time', 'quiet', '', 'data-seconds="30"')}${btn('＋1 分鐘', 'extend-time', 'quiet', '', 'data-seconds="60" data-testid="extend-60"')}</div>`;
}
function wrongSeats(a: Activity) {
  return latestBySeat(view!, a.id).filter((x) => x.correct === false).map((x) => x.seat);
}
/** 老師端：派補救練習的按鈕，或練習進行中每位同學的狀態。 */
function practiceBoard(a: Activity) {
  const v = view!,
    s = v.session,
    p = v.practice;
  if (p && s.practice?.activityId === a.id) {
    const now = serverTime();
    const rows = p.entries
      .map((e) => ({ e, st: practiceStatus(p.run, e, now) }))
      .sort((x, y) => x.e.seat - y.e.seat);
    const n = (k: PracticeStatus['status']) => rows.filter((r) => r.st.status === k).length;
    const chips = rows
      .map(({ e, st }) => {
        const total = practiceTotal(p.run, e);
        const label = p.run.retry
          ? st.status === 'passed' ? '✓ 原題全對' : st.status === 'help' ? '⚠ 個別指導' : `第 ${st.round + 1}/${total} 題 ${countdown(st.deadline)}`
          : st.status === 'passed' ? `✓ 第 ${st.round + 1} 輪過` : st.status === 'help' ? '⚠ 個別指導' : `第 ${st.round + 1} 輪 ${countdown(st.deadline)}`;
        return `<span class="practice-chip ${st.status}" data-testid="practice-seat-${e.seat}"><b>${e.seat}</b><small>${label}</small></span>`;
      })
      .join('');
    return `<section class="practice-board" data-testid="practice-board"><header><strong>${icon('target')}${p.run.retry ? '原題再做一次' : '補救練習中'}</strong><span>${p.run.retry ? `每題 ${p.run.seconds} 秒・重做自己答錯的小題` : `每輪 ${p.run.seconds} 秒・最多 ${p.run.rounds} 輪`}</span></header><p class="practice-counts"><b class="working">練習中 ${n('working')}</b><b class="passed">通過 ${n('passed')}</b><b class="help">需個別指導 ${n('help')}</b></p><div class="practice-chips">${chips}</div>${btn('結束練習', 'practice-end', 'quiet', 'x', 'data-testid="practice-end"')}</section>`;
  }
  if (a.type !== 'numeric' || s.activityOpen || s.ended || !v.aggregate.submitted) return '';
  const wrong = wrongSeats(a).length,
    unanswered = (v.roster || []).filter((x) => x.online && !x.answered).length;
  return `<section class="practice-start"><button class="btn primary full" data-action="practice-start" data-testid="practice-start" ${wrong || (unanswered && practiceWithUnanswered) ? '' : 'disabled'}>${icon('target')}<span>原題再派一次給答錯的同學（${wrong} 人）</span></button><label class="check-line"><input type="checkbox" id="practice-unanswered" ${practiceWithUnanswered ? 'checked' : ''}> 也派給上線但未作答的同學（${unanswered} 人）</label><p class="muted small-text">不另外出題：每人只重做自己答錯的小題，每題限時 1 分鐘；還是錯的會標「個別指導」。</p></section>`;
}
let practiceWithUnanswered = false;
/** 學生端：補救練習卡（取代原本的作答區）。 */
let practiceDraft = { key: '', value: '' };
function myPractice() {
  const p = view?.practice;
  if (!p || !p.entries.length || user?.role !== 'student') return null;
  return { p, st: practiceStatus(p.run, p.entries[0], serverTime()) };
}
function practiceCard() {
  const mine = myPractice()!;
  const { p, st } = mine;
  const reveal = (r: number) => p.reveals.find((x) => x.round === r);
  const retry = !!p.run.retry,
    total = practiceTotal(p.run, p.entries[0]),
    unit = retry ? '題' : '輪';
  const past = st.rounds
    .filter((r) => r.outcome && (retry || r.outcome !== 'correct'))
    .map((r) => {
      const rv = reveal(r.round);
      if (r.outcome === 'correct') return `<li class="practice-past ok"><b>第 ${r.round + 1} ${unit} ✓ 答對</b>${r.value ? `<span>你寫：${answerHtml(r.value)}</span>` : ''}</li>`;
      return `<li class="practice-past"><b>第 ${r.round + 1} ${unit} ${r.outcome === 'timeout' ? '⏱ 時間到' : '✗ 答錯'}</b>${r.value ? `<span>你寫：${answerHtml(r.value)}</span>` : ''}${rv ? `<span>答案：${answerHtml(rv.answer)}${rv.explanation ? `　${md(rv.explanation)}` : ''}</span>` : '<span class="muted">答案稍後顯示</span>'}</li>`;
    })
    .join('');
  const head = `<div class="activity-prompt"><span class="tag">${retry ? '原題再做一次' : '補救練習'}</span><h2>第 ${st.round + 1} / ${total} ${unit}${st.status === 'working' ? `　${countdown(st.deadline, 'big')}` : ''}</h2></div>`;
  let body = '';
  if (st.status === 'working') {
    const key = `${p.run.startedAt}:${st.round}`;
    if (practiceDraft.key !== key) practiceDraft = { key, value: '' };
    body = `<p class="practice-prompt">${md(p.prompts[st.round] || '')}</p><div class="numeric-field"><input id="practice-answer" class="numeric-input" inputmode="${numericInputMode()}" autocomplete="off" placeholder="答案" value="${esc(practiceDraft.value)}" aria-label="練習答案"></div><div class="tex-preview" data-preview="practice-answer" aria-live="polite">${previewHtml(practiceDraft.value)}</div><div class="answer-dock with-keys"><div class="submit-area">${btn('送出答案', 'submit-practice', 'primary full', 'check', `data-round="${st.round}" data-testid="submit-practice"`)}</div></div>`;
  } else if (st.status === 'passed')
    body = `<p class="verdict ok" data-testid="practice-passed">${icon('check')}<span>${retry ? '原題全部答對了！' : `答對了！第 ${st.round + 1} 輪過關。`}</span></p>`;
  else body = `<p class="verdict no" data-testid="practice-help">${icon('x')}<span>${retry ? '還有題目沒答對' : `${p.run.rounds} 輪都還沒過`}，老師等一下會來和你一起看。</span></p>`;
  return `<section class="practice-card" data-testid="practice-card">${head}${past ? `<ol class="practice-history">${past}</ol>` : ''}${body}</section>`;
}

/* ───────────── 課後形成性評量＋PK 戰＋錯題練習 ───────────── */
/** 老師：大螢幕戰況／結果（課後檢核頁的投影片區）。 */
let quizBoardOpen = true;
/** 學生：全班測驗目前看第幾題。 */
let quizIndex = 0;
/** 學生：PK、錯題練習上一題的對錯（錯題練習附解析）。 */
let quizFlash = '';
/**
 * 學生：剛點的選項（先顯示再同步），也是「作答送出中」的鎖（避免重複點、點到還沒換掉的舊題目）。
 * 送出前就標成「已選」並鎖住選項；只代表「我選了這個」，不猜對錯、不動比分。
 * 範圍是「畫面＋課堂＋這一場＋題位」：推送重畫時照樣顯示；回應回來（成功或失敗）才拿掉。
 * 換畫面、換課堂、換一場就不算（新的一場不被舊的請求鎖住，舊請求晚到也不會解開或清掉新的）。
 */
let quizPending: { route: number; session: string; run: string; slot: number; choice: number } | null = null;
const quizPendingFor = (q: QuizView) =>
  quizPending && quizPending.route === routeVersion && quizPending.session === view?.session.id && quizPending.run === q.run.id ? quizPending : null;
const EMPTY_SCORE: QuizScore = { answered: 0, correct: 0, timeMs: null, finished: false };
const quizClassSeconds = () => prefs.get<number>('quizSeconds', 600);
const pkSeconds = () => prefs.get<number>('pkSeconds', 180);
const seatName = (n: number) => (n === 0 ? '電腦' : `${n} 號`);
const secText = (ms: number | null) => (ms === null ? '' : `${(ms / 1000).toFixed(1)} 秒`);
const MODE_NAME = { class: '全班測驗', pk: 'PK 戰', review: '錯題練習', spaced: '間隔複習' } as const;
/** 狀態列用的名稱：單元總測驗另外標示，免得和單堂的課後檢核搞混。 */
const modeName = (run: Pick<ViewQuizRun, 'mode' | 'unit'>) => (run.unit ? (run.mode === 'pk' ? '單元總測驗 PK 戰' : '單元總測驗') : MODE_NAME[run.mode]);
/** 老師面板／大螢幕現在是不是單元總測驗：配對中、進行中看那一次，否則看老師目前的頁面。 */
function unitScope(): boolean {
  const s = view!.session;
  if (s.pkLobby) return !!s.pkLobby.unit;
  if (s.quiz) return !!s.quiz.unit;
  return !!view!.lesson.slides[s.slideIndex]?.unitQuizPage;
}
/** 和上一次全班測驗比（答對率差幾個百分點）。 */
function growth(right: number, total: number, prev: { correct: number; total: number } | undefined) {
  if (!prev || !prev.total || !total) return null;
  return Math.round((right / total - prev.correct / prev.total) * 100);
}
function quizScoreOf(q: QuizView, seat: number): QuizScore {
  if (seat === 0 && q.bot) return botScore(q.bot, q.run, serverTime());
  return q.scores[String(seat)] || { ...EMPTY_SCORE, timeMs: quizOver(q.run, serverTime()) ? q.run.seconds * 1000 : null };
}
function matchState(q: QuizView, m: PkMatch) {
  const a = quizScoreOf(q, m.a),
    b = quizScoreOf(q, m.b);
  const over = matchOver(q.run, a, b, serverTime());
  return { a, b, over, result: over ? decide(a, b) : null };
}
function selectHtml(id: string, list: [number, string][], value: number) {
  return `<select id="${id}">${list.map(([v, l]) => `<option value="${v}" ${v === value ? 'selected' : ''}>${l}</option>`).join('')}</select>`;
}
/** 錯題紀錄的摘要與「派錯題練習」：每個人只做自己錯的題型，換數字。 */
function reviewButton() {
  const rec = view?.quizRecord;
  const people = rec ? Object.keys(rec.wrong).length : 0;
  return people
    ? `<div class="tool-row">${btn(`派錯題練習（${people} 人）`, 'quiz-review', 'primary', 'target', 'data-testid="quiz-review"')}</div><p class="muted small-text">每個人只做自己錯的題型，換成沒看過的那一題（同類型換數字），答完馬上看到對錯與解析。</p>`
    : '';
}
/** 老師面板：派全班測驗、PK 配對、錯題練習、進行中狀態。 */
function quizPanel(): string {
  const v = view!,
    s = v.session,
    q = v.quiz;
  const unit = unitScope();
  if (!(unit ? v.lesson.unitQuiz : v.lesson.quiz) && !q && !s.pkLobby) return '';
  const head = `<header><strong>${icon('target')}${q?.run.mode === 'spaced' && s.quiz ? '間隔複習（上一課）' : unit ? esc(v.lesson.unitQuiz?.title || '單元總測驗') : '課後檢核・PK 戰'}</strong></header>`;
  if (s.pkLobby) return head + pkLobbyHtml(s.pkLobby);
  if (q && s.quiz) return head + (q.run.mode === 'pk' ? pkRunPanel(q) : classRunPanel(q));
  if (unit)
    return `${head}<p class="muted small-text" data-testid="unit-quiz-note">從整個單元（${v.lesson.unitQuiz!.lessons.length} 堂）的課後檢核題庫抽 12 題四選一（整個單元不到 12 題時全部出），各堂平均出題，每題再從換數字的題目抽 1 題。全班同一份；重新派題或 PK 都會重新抽。</p><div class="tool-row">${btn('派單元總測驗（全班）', 'quiz-class', 'primary', 'check', 'data-testid="unit-quiz-class"')}<label class="time-limit">${icon('clock')}${selectHtml('quiz-seconds', [[300, '5 分鐘'], [600, '10 分鐘'], [900, '15 分鐘']], quizClassSeconds())}</label></div><div class="tool-row">${btn('單元總測驗 PK：開始配對', 'pk-lobby', 'secondary', 'bolt', 'data-testid="unit-pk-lobby"')}</div>`;
  return `${head}<p class="muted small-text">10 題四選一，每題從 3 題換數字的題目抽 1 題。全班同一份；重新派題或 PK 都會重新抽。</p><div class="tool-row">${btn('派全班測驗', 'quiz-class', 'primary', 'check', 'data-testid="quiz-class"')}<label class="time-limit">${icon('clock')}${selectHtml('quiz-seconds', [[300, '5 分鐘'], [600, '10 分鐘'], [900, '15 分鐘']], quizClassSeconds())}</label></div><div class="tool-row">${btn('PK 戰：開始配對', 'pk-lobby', 'secondary', 'bolt', 'data-testid="pk-lobby"')}</div>${reviewButton()}`;
}
function pkLobbyHtml(l: PkLobby) {
  const pairs = l.pairs
    .map(([a, b], i) => `<span class="pk-pair" data-testid="pk-pair"><b>${seatName(a)}</b><i>vs</i><b>${seatName(b)}</b>${btn('', 'pk-remove', 'icon-btn', 'x', `data-index="${i}" aria-label="移除這一組"`)}</span>`)
    .join('');
  const waiting = l.waiting !== null ? `<span class="pk-pair waiting" data-testid="pk-waiting"><b>${l.waiting} 號</b><i>vs</i><b>？</b></span>` : '';
  return `<div class="pk-pairs">${pairs}${waiting}${pairs || waiting ? '' : '<p class="muted small-text">還沒有組別。</p>'}</div><div class="tool-row">${btn('全班隨機配對', 'pk-random', 'secondary', 'users', 'data-testid="pk-random"')}${btn('同程度配對', 'pk-level', 'secondary', 'target', 'data-testid="pk-level"')}</div><div class="tool-row">${btn('抽籤', 'pk-draw', 'secondary', 'dice', 'data-testid="pk-draw"')}${btn(l.buzz ? '關閉搶答' : '開放搶答上場', 'pk-buzz', l.buzz ? 'primary' : 'secondary', 'bolt', `data-testid="pk-buzz" aria-pressed="${l.buzz}"`)}${l.waiting !== null ? btn('配電腦', 'pk-bot', 'quiet', 'sigma', 'data-testid="pk-bot"') : ''}</div><p class="muted small-text">同程度配對：依最近一次測驗或 PK 的答對率，程度相近的兩人一組。也可以直接點座位表的號碼：第一下選人，第二下配成一組。抽籤、搶答可以混搭（抽一位＋搶答當對手）。單數時多出來的一位和電腦對戰。</p><div class="tool-row"><label class="time-limit">${icon('clock')}${selectHtml('pk-seconds', [[60, '1 分鐘'], [120, '2 分鐘'], [180, '3 分鐘'], [300, '5 分鐘']], pkSeconds())}</label>${btn(`開始對戰（${l.pairs.length} 組）`, 'pk-start', 'primary', 'play', `data-testid="pk-start" ${l.pairs.length ? '' : 'disabled'}`)}</div>${btn('取消', 'quiz-close', 'quiet', 'x')}`;
}
/** 全班測驗與錯題練習的進行狀態（錯題練習每人題數不同）。 */
function classRunPanel(q: QuizView) {
  const over = quizOver(q.run, serverTime()),
    review = q.run.mode === 'review';
  const scores = Object.entries(q.scores).filter(([seat]) => seat !== '0');
  const assigned = review ? Object.keys(q.run.personal || {}).length : (view!.roster || []).filter((r) => r.online).length;
  const done = scores.filter(([, x]) => x.finished).length;
  const total = (seat: string) => (review ? q.run.personal?.[seat]?.slots.length ?? 0 : q.questions.length);
  const list = scores
    .sort((x, y) => Number(x[0]) - Number(y[0]))
    .map(([seat, x]) => {
      const g = over ? growth(x.correct, total(seat), q.prev?.[seat]) : null;
      const trend = g === null ? '' : g > 0 ? `<i class="trend up">↑${g}%</i>` : g < 0 ? `<i class="trend down">↓${-g}%</i>` : '';
      return `<span class="seat-chip ${x.finished ? 'ok' : ''}"><b class="chip-seat">${seat}</b><small>${x.correct}/${total(seat)}${x.finished ? (review ? '' : `・${secText(x.timeMs)}`) : `・作答 ${x.answered}`}${trend}</small></span>`;
    })
    .join('');
  return `<p class="quiz-status" data-testid="quiz-status">${modeName(q.run)}${over ? '已結束' : `・剩 ${countdown(quizDeadline(q.run))}`}・${review ? '做完' : '已交卷'} ${done}／${review ? '派給' : '上線'} ${assigned}</p><div class="tool-row">${btn(quizBoardOpen ? '收起大螢幕' : '大螢幕顯示', 'quiz-board', 'secondary', 'screen', 'data-testid="quiz-board-toggle"')}${over ? (q.run.mode === 'spaced' ? '' : btn(q.run.unit ? '重新派一份單元總測驗' : '重新派一份全班測驗', 'quiz-class', 'secondary', 'dice')) : btn(`結束${modeName(q.run)}`, 'quiz-end', 'secondary', 'x', 'data-testid="quiz-end"')}</div>${over && q.run.mode !== 'spaced' && !q.run.unit ? reviewButton() : ''}<details class="answer-list"><summary>個別成績（${scores.length} 人）</summary><div class="seat-chips">${list || '<p class="muted">還沒有人作答。</p>'}</div></details>${btn('關閉', 'quiz-close', 'quiet', 'x')}`;
}
function pkRunPanel(q: QuizView) {
  const now = serverTime(),
    ms = q.run.matches || [];
  const allOver = ms.every((m) => matchState(q, m).over);
  const status = q.run.startedAt > now ? '倒數準備中' : allOver ? '全部比完' : `剩 ${countdown(quizDeadline(q.run))}`;
  return `<p class="quiz-status" data-testid="quiz-status">${modeName(q.run)}・${ms.length} 組・${status}</p><div class="tool-row">${btn(quizBoardOpen ? '收起戰況' : '大螢幕戰況', 'quiz-board', 'secondary', 'screen', 'data-testid="quiz-board-toggle"')}${allOver ? '' : btn('結束對戰', 'quiz-end', 'secondary', 'x', 'data-testid="quiz-end"')}</div>${allOver ? `<div class="tool-row">${btn('同組再戰（重新抽題）', 'pk-again', 'primary', 'dice', 'data-testid="pk-again"')}${btn('重新配對', 'pk-lobby', 'secondary', 'users')}</div>${q.run.unit ? '' : reviewButton()}` : ''}${btn('關閉', 'quiz-close', 'quiet', 'x')}`;
}
/** 每題 ✓／✗ 一排小格（大螢幕；不含答案）。 */
function strip(row: (boolean | null)[] | undefined, n: number) {
  return `<div class="q-strip">${Array.from({ length: n }, (_, i) => {
    const ok = row?.[i];
    return `<i class="${ok === true ? 'ok' : ok === false ? 'no' : ''}" title="第 ${i + 1} 題">${ok === true ? '✓' : ok === false ? '✗' : i + 1}</i>`;
  }).join('')}</div>`;
}
/** 錯題紀錄（每一題錯的人）與 PK 戰績：比完、測驗結束、或課後檢核頁閒置時顯示。 */
function recordHtml() {
  const rec = view?.quizRecord;
  if (!rec) return '';
  const bySlot = rec.topics.map((topic, q) => ({ topic, q, seats: Object.entries(rec.wrong).filter(([, list]) => list.includes(q)).map(([seat]) => Number(seat)).sort((a, b) => a - b) }));
  const rows = bySlot
    .map(({ topic, q, seats }) => `<div class="wrong-row"><span>${q + 1}. ${esc(topic)}</span><b class="${seats.length ? 'warn' : 'ok'}">${seats.length ? `${seats.length} 人` : '全對'}</b><small>${seats.map((n) => `${n}`).join('、')}</small></div>`)
    .join('');
  const standings = Object.entries(rec.standings)
    .sort((a, b) => b[1].win - a[1].win || a[1].lose - b[1].lose || Number(a[0]) - Number(b[0]))
    .map(([seat, s]) => `<span class="standing"><b>${seat} 號</b>${s.win} 勝 ${s.lose} 負${s.draw ? ` ${s.draw} 平` : ''}</span>`)
    .join('');
  return `<section class="quiz-record" data-testid="quiz-record"><h3>${icon('target')}錯題紀錄（這堂課最近一次的結果；之後答對就拿掉）</h3><div class="wrong-rows">${rows}</div>${standings ? `<h3>${icon('bolt')}本堂 PK 戰績</h3><div class="standings">${standings}</div>` : ''}</section>`;
}
/** 課後檢核頁的投影片區：配對中的組別、PK 對戰卡、全班測驗每題答對率、錯題練習進度、錯題紀錄。 */
function quizBoardHtml(): string {
  if (user?.role !== 'teacher' || !view) return '';
  const page = view.lesson.slides[view.session.slideIndex];
  if (!page?.quizPage && !page?.unitQuizPage && view.session.quiz?.mode !== 'spaced') return '';
  // 單元總測驗不列單堂的錯題紀錄（題位對不上）
  const record = () => (view!.session.quiz?.unit ? '' : recordHtml());
  const lobby = view.session.pkLobby;
  if (lobby) {
    const pairs = lobby.pairs.map(([a, b]) => `<div class="pk-card lobby"><div class="pk-side"><strong>${seatName(a)}</strong></div><div class="pk-vs">VS</div><div class="pk-side"><strong>${seatName(b)}</strong></div></div>`).join('');
    const waiting = lobby.waiting !== null ? `<div class="pk-card lobby waiting"><div class="pk-side"><strong>${lobby.waiting} 號</strong></div><div class="pk-vs">VS</div><div class="pk-side"><strong>？</strong></div></div>` : '';
    return `<div class="quiz-board" data-testid="quiz-board"><header><strong>${icon('bolt')}${lobby.unit ? '單元總測驗 PK 戰' : 'PK 戰'}・配對中</strong><small>${lobby.buzz ? '搶答開放中！最先按的同學上場' : `${lobby.pairs.length} 組`}</small></header><div class="pk-grid">${pairs}${waiting || (pairs ? '' : '<p class="muted">老師配對中…</p>')}</div></div>`;
  }
  const q = view.quiz;
  if (!q || !view.session.quiz) return view.quizRecord && !page?.unitQuizPage ? `<div class="quiz-board" data-testid="quiz-board"><header><strong>${icon('target')}課後檢核・PK 戰</strong><small>${view.quizRecord.runs} 次測驗／對戰</small></header>${recordHtml()}</div>` : '';
  if (!quizBoardOpen) return '';
  const now = serverTime(),
    n = q.questions.length,
    over = quizOver(q.run, now),
    close = btn('', 'quiz-board', 'icon-btn', 'x', 'aria-label="收起"');
  if (q.run.mode === 'pk') {
    const before = q.run.startedAt > now;
    const clock = before ? `<span class="pk-count" data-pk-start="${q.run.startedAt}">${Math.ceil((q.run.startedAt - now) / 1000)}</span>` : over ? '<span class="pk-clock">時間到</span>' : `<span class="pk-clock">${countdown(quizDeadline(q.run))}</span>`;
    const side = (seat: number, sc: QuizScore, mark: string) => {
      const row = seat === 0 && q.bot ? q.bot.times.map((t, i) => (t <= now - q.run.startedAt ? q.bot!.correct[i] : null)) : q.detail?.[String(seat)];
      return `<div class="pk-side ${mark}"><strong>${seatName(seat)}</strong><b class="pk-score">${sc.correct}</b><small>答對</small><div class="pk-bar"><i style="width:${(sc.answered / n) * 100}%"></i></div><small>${sc.answered}／${n} 題${sc.finished && sc.timeMs !== null ? `・${secText(sc.timeMs)}` : ''}</small>${strip(row, n)}${mark === 'win' ? '<em class="pk-crown">勝</em>' : ''}</div>`;
    };
    const matches = q.run.matches || [];
    const cards = matches
      .map((m) => {
        const st = matchState(q, m);
        const mark = (who: 'a' | 'b') => (st.result === who ? 'win' : st.result && st.result !== 'draw' ? 'lose' : '');
        return `<div class="pk-card ${st.over ? 'over' : ''}" data-testid="pk-card">${side(m.a, st.a, mark('a'))}<div class="pk-vs">${st.result === 'draw' ? '平手' : 'VS'}</div>${side(m.b, st.b, mark('b'))}</div>`;
      })
      .join('');
    const allOver = matches.every((m) => matchState(q, m).over);
    return `<div class="quiz-board" data-testid="quiz-board"><header><strong>${icon('bolt')}${modeName(q.run)}</strong><small>${q.run.unit ? `${n} 題・` : ''}答對題數多的贏；一樣多比用時</small>${clock}${close}</header><div class="pk-grid">${cards}</div>${allOver ? record() : ''}</div>`;
  }
  if (q.run.mode === 'review') {
    const rows = Object.entries(q.run.personal || {})
      .sort((a, b) => Number(a[0]) - Number(b[0]))
      .map(([seat, own]) => {
        const sc = q.scores[seat] || EMPTY_SCORE;
        const row = q.detail?.[seat];
        return `<div class="review-row"><b>${seat} 號</b><span>${own.slots.map((slot) => `<i class="${row?.[slot] === true ? 'ok' : row?.[slot] === false ? 'no' : ''}" title="${esc(q.questions[slot]?.topic || '')}">${slot + 1}</i>`).join('')}</span><small>${sc.correct}／${own.slots.length}${sc.finished ? ' 完成' : ''}</small></div>`;
      })
      .join('');
    return `<div class="quiz-board" data-testid="quiz-board"><header><strong>${icon('target')}錯題練習（換數字）</strong><small>每個人只做自己錯的題型</small>${over ? '<span class="pk-clock">已結束</span>' : `<span class="pk-clock">${countdown(quizDeadline(q.run))}</span>`}${close}</header><div class="review-rows">${rows}</div>${over ? recordHtml() : ''}</div>`;
  }
  const rows = q.questions
    .map((x, i) => {
      const counts = q.picks?.[i] || [],
        total = counts.reduce((s, c) => s + c, 0),
        right = x.answer !== undefined ? counts[x.answer] || 0 : 0;
      const wrong = counts.map((c, k) => [c, k] as const).filter(([, k]) => k !== x.answer).sort((p, r) => r[0] - p[0])[0];
      const pct = total ? Math.round((right / total) * 100) : 0;
      const row = `<div class="qb-row"><span>${i + 1}. ${esc(x.topic)}</span><div class="bar-track"><span style="width:${pct}%"></span></div><b>${total ? `${pct}%` : '—'}</b>${over && wrong && wrong[0] ? `<small>最多人錯選 ${String.fromCharCode(65 + wrong[1])}（${wrong[0]} 人）</small>` : '<small></small>'}</div>`;
      // 結束後點一下題目，大螢幕展開題目、附圖、選項與解析（檢討用）
      if (!over) return row;
      const opts = x.options.map((o, k) => `<li class="${k === x.answer ? 'ok' : ''}">${String.fromCharCode(65 + k)}. ${md(o)}<small>${counts[k] || 0} 人</small></li>`).join('');
      return `<details class="qb-detail" data-testid="qb-detail"><summary>${row}</summary><div class="qb-question"><div class="quiz-stem">${md(x.stem)}</div>${quizFigure(x.figure)}<ol class="qb-options">${opts}</ol>${x.explanation ? `<p class="muted">${md(x.explanation)}</p>` : ''}</div></details>`;
    })
    .join('');
  const scores = Object.values(q.scores);
  const avg = scores.length ? (scores.reduce((s, x) => s + x.correct, 0) / scores.length).toFixed(1) : '—';
  // 結束後：比上次進步幾人、信心下注平均（全班測驗）
  const up = over ? Object.entries(q.scores).filter(([seat, x]) => (growth(x.correct, n, q.prev?.[seat]) ?? 0) > 0).length : 0;
  const bets = Object.values(q.bets || {});
  const extra = `${up ? `・比上次進步 ${up} 人` : ''}${bets.length ? `・信心下注平均 ${(bets.reduce((s, x) => s + x, 0) / bets.length).toFixed(1)} 分` : ''}`;
  return `<div class="quiz-board" data-testid="quiz-board"><header><strong>${icon('target')}${esc(q.title)}</strong><small>${scores.length} 人作答・平均答對 ${avg} 題${extra}</small>${over ? '<span class="pk-clock">已結束</span>' : `<span class="pk-clock">${countdown(quizDeadline(q.run))}</span>`}${close}</header><div class="qb-rows">${rows}</div>${over && q.run.mode !== 'spaced' ? record() : ''}</div>`;
}
/** 學生：搶答上場 PK。 */
function pkBuzzCard() {
  return `<section class="quiz-card pk-buzz-card"><h2>${icon('bolt')}PK 戰搶答上場</h2><p class="muted">最先按的同學上場對戰。</p><button type="button" class="buzz-big" data-action="pk-buzz-in" data-testid="pk-buzz-in">${icon('bolt')}<span>搶答上場</span></button></section>`;
}
function pkTakenSeats(l: PkLobby) {
  const out = new Set<number>(l.pairs.flat());
  if (l.waiting !== null) out.add(l.waiting);
  return out;
}
/** 幾何題附圖：SVG 以圖片顯示（不會執行任何程式）。 */
function quizFigure(svg: string | undefined, cls = '') {
  if (!svg) return '';
  // 先依 viewBox 預留圖的長寬比，圖載入前後版面不跳
  const root = /^\s*<svg\b[^>]*>/i.exec(svg)?.[0] || '';
  const attr = (name: string) => new RegExp(`\\s${name}\\s*=\\s*(["'])([^"']*)\\1`, 'i').exec(root)?.[2];
  const vb = attr('viewBox')?.trim().split(/[\s,]+/).map(Number);
  const [w, h] = vb?.length === 4 ? [vb[2], vb[3]] : [Number(attr('width')), Number(attr('height'))];
  const ok = Number.isFinite(w) && Number.isFinite(h) && w > 0 && h > 0;
  const size = ok ? ` width="${Math.max(1, Math.round(w))}" height="${Math.max(1, Math.round(h))}" style="aspect-ratio:${w} / ${h}"` : '';
  return `<img class="quiz-figure ${cls}" alt="題目附圖"${size} decoding="sync" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}">`;
}
/** 學生端課後檢核、單元總測驗的「全畫面作答」：預設開啟，老師簡報縮到左側窄欄、右側作答區放大。 */
function quizFocusOn() {
  return prefs.get('quizFocus', true);
}
function quizFocusToggle() {
  const on = quizFocusOn();
  return btn(on ? '顯示簡報' : '全畫面作答', 'quiz-focus', 'quiet quiz-focus-btn', on ? 'screen' : 'expand', `data-testid="quiz-focus-toggle" aria-pressed="${on}" title="${on ? '把老師的簡報放大回來' : '作答區放大，老師的簡報縮到左側'}"`);
}
/** 題目讀到哪裡：題目區頂端往下捲了多少（全畫面時看題目區自己的捲動，一般版面看整個面板）。 */
function quizReadOffset() {
  const body = document.querySelector<HTMLElement>('#student-answer .quiz-q-body');
  const panel = document.querySelector<HTMLElement>('.panel-col .panel-scroll');
  if (!body || !panel) return 0;
  return body.scrollTop + Math.max(0, panel.getBoundingClientRect().top - body.getBoundingClientRect().top);
}
function quizSetReadOffset(offset: number) {
  const body = document.querySelector<HTMLElement>('#student-answer .quiz-q-body');
  const panel = document.querySelector<HTMLElement>('.panel-col .panel-scroll');
  if (!body || !panel || offset <= 0) return;
  if (body.scrollHeight > body.clientHeight + 1) body.scrollTop = offset;
  else panel.scrollTop += body.getBoundingClientRect().top - panel.getBoundingClientRect().top + offset;
}
/** 依目前的作答卡切換全畫面作答（只在學生端、正在作答題目時）。 */
function applyQuizFocus() {
  if (user?.role !== 'student') return;
  const app = document.querySelector('.classroom');
  if (!app) return;
  const on = quizFocusOn() && !!document.querySelector('#student-answer [data-quiz-answering]');
  app.classList.toggle('quiz-focus', on);
}
/* ───────────── 魔王戰 ───────────── */
initRaidUi({ esc, md, btn, icon, figure: (svg) => quizFigure(svg), serverTime, route: () => routeVersion });
// 魔王戰學生的操作（src/raid-act.ts）：回應晚到時以較新的狀態為準
initRaidAct({ api, view: () => view, route: () => routeVersion, refresh: () => refreshRaid(), resync: () => void refreshSession(), toast: (m) => toast(m), playCorrect });
initHomeworkUi({ toast, modal, closeModal, navigate, shell, classes: () => dashboard?.classes || [] });
initWorkshopUi({ toast, modal, closeModal, navigate, shell, classes: () => dashboard?.classes || [], brand: () => brand(), userId: () => user?.id || '' });
initDuelUi({ esc, btn, icon, serverTime });
/* ───────────── 根式步驟格鬥 ───────────── */
/** 學生作答回應的 revision：比它舊的推送不蓋掉本機的題目。 */
let duelRevision = 0,
  duelPanelKey = '',
  duelResultFetch = 0;
function showDuelBoard() {
  const v = view;
  if (!v?.duel || !v.session.duel) return false;
  return user?.role === 'student' || !!v.lesson.slides[v.session.slideIndex]?.duelPage;
}
function duelPanel() {
  const v = view!;
  return duelPanelHtml(v.duel && v.session.duel ? v.duel : undefined, prefs.get('duelSeconds', 480), v.lesson.slides.some((x) => x.duelPage));
}
function renderDuelCard() {
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!card || !view?.duel || !view.session.duel) return;
  const now = serverTime();
  card.dataset.duelKey = duelCardKey(view.duel, now);
  card.innerHTML = duelCardHtml(view.duel, now);
}
function refreshDuel() {
  const v = view;
  if (!v) return;
  const now = serverTime();
  // 時間到或分出勝負：向伺服器拿結算
  if (v.duel && v.session.duel && !v.duel.results && duelPhase(v.duel, now) === 'over' && Date.now() - duelResultFetch > 2000) {
    duelResultFetch = Date.now();
    void refreshSession();
  }
  const host = document.querySelector<HTMLElement>('#duel-board-host');
  if (host) {
    if (showDuelBoard()) {
      if (!host.querySelector('[data-testid="duel-board"]')) host.innerHTML = duelBoardHtml(v.duel!);
      updateDuelBoard(host, v.duel!, now);
    } else if (host.innerHTML) host.innerHTML = '';
  }
  if (user?.role === 'teacher') {
    const panel = document.querySelector<HTMLElement>('#duel-panel');
    if (panel && !panel.contains(document.activeElement)) {
      const d = v.duel && v.session.duel ? v.duel : undefined;
      const key = d ? `${d.run.id}:${duelPhase(d, now)}:${d.size.red}:${d.size.blue}:${!!d.results}:${(d.weak || []).map((w) => `${w.ok}/${w.n}`).join()}` : 'none';
      if (key !== duelPanelKey) {
        duelPanelKey = key;
        panel.innerHTML = duelPanel();
      }
    }
    return;
  }
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!card || !v.duel || !v.session.duel || duelLocal.sending) return;
  if (card.dataset.duelKey !== duelCardKey(v.duel, now)) return renderDuelCard();
  // 同一小步：只更新血量與時間（不重畫，正在點的數字卡不會跳）
  card.querySelectorAll<HTMLElement>('.dl-mini .dl-bar').forEach((bar) => {
    const team = bar.classList.contains('red') ? 'red' : 'blue';
    const hp = Math.max(0, Math.round(v.duel!.state.hp[team] * 10) / 10);
    bar.querySelector('i')!.setAttribute('style', `width:${hp}%`);
    bar.querySelector('span')!.textContent = `${DUEL_TEAM_NAME[team]} ${hp}`;
  });
  const c = card.querySelector('.dl-clock.small');
  if (c) {
    const left = Math.max(0, Math.ceil((v.duel.run.startedAt + v.duel.run.seconds * 1000 - now) / 1000));
    c.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`;
  }
}
setInterval(() => {
  if (view?.duel && view.session.duel) refreshDuel();
}, 250);
/* ───────────── 十字交乘・全班連線對戰 ───────────── */
initCrossLive({ esc, btn, icon, tex, serverTime, api: (path, method, body) => api(path, method, body), view: () => view, route: () => routeVersion, toast: (m, e) => toast(m, e), resync: () => void refreshSession(), playCorrect });
let crossPanelKeyNow = '';
/** 十字交乘對戰頁上老師改選、還沒開戰的重點（課堂 ID:頁面 ID → 重點）。 */
const crossPageFocus = new Map<string, CrossFocusId>();
function crossPanel() {
  const v = view!;
  // 十字交乘對戰頁：重點預設為這一頁指定的（老師可以在面板裡改）
  const slide = v.lesson.slides[v.session.slideIndex];
  const page = slide?.crossPage;
  const focus = page && !v.session.cross ? crossPageFocus.get(`${v.session.id}:${slide.id}`) ?? page.focus : prefs.get('xlFocus', 'a1');
  return crossPanelHtml(v.cross && v.session.cross ? v.cross : undefined, { focus: isCrossFocus(focus) ? focus : 'a1', seconds: prefs.get('xlSeconds', 0), team: prefs.get('xlTeam', false), escalate: prefs.get('xlEscalate', false), margin: prefs.get('xlMargin', 300) });
}
function renderCrossCard() {
  const card = document.querySelector<HTMLElement>('#student-answer[data-xl-key]');
  const cv = view?.cross && view.session.cross ? view.cross : undefined;
  if (!card || !cv) return;
  const now = serverTime();
  card.dataset.xlKey = crossCardKey(cv, now);
  card.innerHTML = crossCardHtml(cv, now);
  updateCrossCard(card, cv, now);
}
/** 推送、計時：老師更新大螢幕與控制區；學生只在換題／送出／暫停／結束時重畫作答卡，其他只更新分數、名次、拔河、時間。 */
function refreshCross() {
  const v = view;
  if (!v || !user) return;
  const now = serverTime();
  const cv = v.cross && v.session.cross ? v.cross : undefined;
  // 時間到了但還沒收到結束：請伺服器結算（alarm 是主要的結算；這是保險）
  maybeSettle(v, user.role === 'teacher');
  if (user.role === 'teacher') {
    const host = document.querySelector<HTMLElement>('#cross-live-host');
    if (host) {
      if (cv) {
        if (!host.querySelector('[data-testid="xl-board"]')) host.innerHTML = crossBoardHtml();
        updateCrossBoard(host.firstElementChild as HTMLElement, cv, now);
      } else if (host.innerHTML) host.innerHTML = '';
    }
    const panel = document.querySelector<HTMLElement>('#cross-panel');
    if (panel && !panel.contains(document.activeElement)) {
      const key = crossPanelKey(cv, now);
      if (key !== crossPanelKeyNow) {
        crossPanelKeyNow = key;
        panel.innerHTML = crossPanel();
      }
    }
    return;
  }
  const card = document.querySelector<HTMLElement>('#student-answer[data-xl-key]');
  if (!card || !cv) return;
  if (card.dataset.xlKey !== crossCardKey(cv, now)) renderCrossCard();
  else updateCrossCard(card, cv, now);
  // 還沒有題目：自動拿一題
  if (card.querySelector('[data-mode="wait"]') && !crossLocal.fetching) void fetchNext(true).then(renderCrossCard);
}
setInterval(() => {
  if (view?.cross && view.session.cross) refreshCross();
}, 500);
/** 老師的對戰控制與遊戲活動頁的「開始對戰」；其他交給 src/cross-live.ts。 */
async function crossAction(act: string, el: HTMLElement): Promise<boolean> {
  const val = <T extends HTMLElement>(id: string) => document.querySelector<T>(`#${id}`);
  switch (act) {
    case 'xl-game-start': {
      const id = val<HTMLSelectElement>('xl-game-session')?.value;
      if (!id) return true;
      await api(`/sessions/${id}/control`, 'POST', { action: 'cross-start', ...crossFocusValue('xl-game-focus'), team: !!val<HTMLInputElement>('xl-game-team')?.checked, seconds: 0 });
      navigate(`/session/${id}`);
      return true;
    }
    case 'xl-start': {
      const { focus, escalate } = crossFocusValue('xl-focus'),
        seconds = Number(val<HTMLSelectElement>('xl-seconds')?.value || 0),
        margin = Number(val<HTMLSelectElement>('xl-margin')?.value || 300),
        team = !!val<HTMLInputElement>('xl-team')?.checked;
      prefs.set('xlFocus', focus);
      prefs.set('xlSeconds', seconds);
      prefs.set('xlMargin', margin);
      prefs.set('xlTeam', team);
      prefs.set('xlEscalate', escalate);
      await control('cross-start', { focus, escalate, seconds, margin, team });
      return true;
    }
    case 'xl-pause':
    case 'xl-resume':
      await control('cross-pause', { value: act === 'xl-pause' });
      return true;
    case 'xl-team':
      await control('cross-team', { value: el.dataset.value === '1' });
      return true;
    case 'xl-end':
    case 'xl-reset':
    case 'xl-close':
      await control(act.replace('xl-', 'cross-'));
      return true;
  }
  return crossAct(act, el, renderCrossCard);
}
/** 學生：拿題目、選規則、選格子、放數字卡、出招。 */
async function duelAct(act: string, el: HTMLElement) {
  const v = view?.duel;
  if (!v || !view) return;
  const p = v.mine?.problem;
  if (act === 'duel-blank') {
    duelLocal.active = Number(el.dataset.i);
    return renderDuelCard();
  }
  if (act === 'duel-tile') {
    if (!p?.line) return;
    duelPutTile(duelBlanks(p.line as DuelTok[]), el.dataset.v || '');
    return renderDuelCard();
  }
  if (act === 'duel-back') {
    duelLocal.vals[duelLocal.active] = undefined;
    return renderDuelCard();
  }
  if (duelLocal.sending) return;
  const path = `/sessions/${view.session.id}/duel`;
  duelLocal.sending = true;
  try {
    type R = { team: 'red' | 'blue'; problem?: NonNullable<NonNullable<typeof v.mine>['problem']>; ok?: boolean; phase?: 'rule' | 'fill'; final?: boolean; solved?: number; revision: number };
    let r: R;
    if (act === 'duel-next') r = await api<R>(path, 'POST', { runId: v.run.id, op: 'next' });
    else if (act === 'duel-rule') r = await api<R>(path, 'POST', { runId: v.run.id, op: 'answer', phase: 'rule', choice: Number(el.dataset.choice) });
    else {
      if (!p?.line) return;
      const n = duelBlanks(p.line as DuelTok[]);
      r = await api<R>(path, 'POST', { runId: v.run.id, op: 'answer', phase: 'fill', values: Array.from({ length: n }, (_, i) => duelLocal.vals[i]) });
    }
    duelRevision = Math.max(duelRevision, r.revision);
    // 等回應時畫面可能已經換成較舊的推送：結果寫進「現在的」畫面
    const cur = view?.duel?.run.id === v.run.id ? view.duel : v;
    cur.mine = { ...(cur.mine || {}), team: r.team, ...(r.problem ? { problem: r.problem } : {}) };
    if (!r.problem) delete cur.mine.problem;
    if (r.ok !== undefined) {
      duelLocal.flashOk = r.ok;
      duelLocal.flash = r.ok
        ? r.final
          ? `💥 最後一擊！完成第 ${r.solved} 題，下一題來了`
          : r.phase === 'rule'
            ? '✓ 規則選對了，出招！接著填出下一行'
            : '✓ 算式正確，出招！'
        : r.phase === 'rule'
          ? '✗ 這一步不是用這個規則（扣自己隊伍一點血）'
          : '✗ 算式不對，改一改再出招（扣自己隊伍一點血）';
      if (r.ok) playCorrect();
    } else duelLocal.flash = '';
  } finally {
    duelLocal.sending = false;
    renderDuelCard();
  }
}
/**
 * 學生自己在捲動（手指在螢幕上、剛滑過、慣性還在跑、滾輪）：新題目到的時候不把作答卡拉回最上面。
 * 2026-11-06 老師手機錄影：按了應用題、網路慢，學生一邊往下滑，題目一到就被拉回最上面，像在跟學生搶捲動。
 * 只看真的捲動（手指移動超過 8px、滾輪），點一下按鈕不算。
 */
const userScroll = { at: 0, touching: false, moved: false, x: 0, y: 0 };
document.addEventListener('touchstart', (e) => {
  userScroll.touching = true;
  userScroll.moved = false;
  userScroll.x = e.touches[0]?.clientX ?? 0;
  userScroll.y = e.touches[0]?.clientY ?? 0;
}, { capture: true, passive: true });
document.addEventListener('touchmove', (e) => {
  const t = e.touches[0];
  if (!t || Math.hypot(t.clientX - userScroll.x, t.clientY - userScroll.y) <= 8) return;
  userScroll.moved = true;
  userScroll.at = Date.now();
}, { capture: true, passive: true });
const touchOff = () => (userScroll.touching = false);
document.addEventListener('touchend', touchOff, { capture: true, passive: true });
document.addEventListener('touchcancel', touchOff, { capture: true, passive: true });
document.addEventListener('wheel', () => (userScroll.at = Date.now()), { capture: true, passive: true });
// 慣性捲動：放開手指後還在捲，就算還在滑（app 自己只在新題目時寫一次 scrollTop，不會延長這段時間）
document.addEventListener('scroll', (e) => {
  if ((e.target as Element).classList?.contains('raid-scroll') && Date.now() - userScroll.at < 400) userScroll.at = Date.now();
}, { capture: true, passive: true });
function userScrolling() {
  return (userScroll.touching && userScroll.moved) || Date.now() - userScroll.at < 800;
}
/** 戰場：老師在魔王戰那一頁時投影；學生在戰鬥期間，平板左側（手機的「教材」分頁）一直顯示。 */
function showRaidBoard() {
  const v = view;
  if (!v?.raid || !v.session.raid) return false;
  return user?.role === 'student' || !!v.lesson.slides[v.session.slideIndex]?.raidPage;
}
/** 冒險地圖：老師在魔王戰那一頁、還沒開戰（或已經關閉）時顯示。 */
function showRaidMap() {
  const v = view;
  return user?.role === 'teacher' && !!v?.raidMap && !v.session.raid && !!v.lesson.slides[v.session.slideIndex]?.raidPage;
}
function raidPanel() {
  const v = view!;
  return raidPanelHtml(v.raid && v.session.raid ? v.raid : undefined, { difficulty: prefs.get('raidDifficulty', 'normal'), seconds: prefs.get('raidSeconds', 300) }, !!v.lesson.slides.some((x) => x.raidPage));
}
let raidPanelKey = '';
/** 推送進來、或每 0.25 秒：更新戰場、控制區與學生作答卡。 */
let raidResultFetch = 0;
function refreshRaid() {
  const v = view;
  if (!v || !user) return;
  const now = serverTime();
  // 時間到、或魔王打倒英雄時沒有人作答，伺服器不會推送：本機算出已經結束就去拿結算（每 2 秒最多一次）
  if (v.raid && !v.raid.results && raidPhase(v.raid, liveState(v.raid, now), now) === 'over' && Date.now() - raidResultFetch > 2000) {
    raidResultFetch = Date.now();
    setTimeout(() => void refreshSession(), 600);
  }
  const host = document.querySelector<HTMLElement>('#raid-board-host');
  {
    if (host) {
      if (showRaidBoard()) {
        if (!host.querySelector('[data-testid="raid-board"]')) {
          host.innerHTML = raidBoardHtml(v.raid!, v.session.lessonId);
          wireArt(host);
        }
        if (!host.dataset.wired) {
          host.dataset.wired = '1';
          wireArt(host);
        }
        updateRaidBoard(host, v.raid!, now);
      } else if (showRaidMap()) {
        if (!host.querySelector('[data-testid="raid-map"]')) {
          host.innerHTML = raidMapHtml(v.raidMap!, v.session.lessonId);
          wireArt(host);
        }
      } else if (host.innerHTML) host.innerHTML = '';
    }
  }
  if (user.role === 'teacher') {
    const panel = document.querySelector<HTMLElement>('#raid-panel');
    if (panel && !panel.contains(document.activeElement)) {
      const s = v.raid ? liveState(v.raid, now) : undefined;
      const key = v.raid && s ? `${v.raid.run.id}:${raidPhase(v.raid, s, now)}:${Object.keys(v.raid.roles || {}).length}:${!!v.raid.results}` : 'none';
      if (key !== raidPanelKey) {
        raidPanelKey = key;
        panel.innerHTML = raidPanel();
      }
    }
    return;
  }
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!card || !v.raid || !v.session.raid) return;
  const key = raidCardKey(v.raid, now);
  if (!card.dataset.wired) {
    card.dataset.wired = '1';
    wireArt(card);
  }
  // 只改有變的節點（patchHtml）：題目沒變就不動題目的 DOM，iPad 上的觸控捲動不會被打斷、捲動位置不會被重設
  // 戰況區（#raid-mini）的高度固定（src/raid.css），不需要、也不可以補償 scrollTop：iPad 上寫 scrollTop 會打斷正在進行的慣性捲動（第三輪）
  const scroller = card.closest<HTMLElement>('.raid-scroll');
  const mini = card.querySelector<HTMLElement>('#raid-mini');
  if (card.dataset.raidKey !== key) {
    const newQuestion = (card.dataset.raidKey || '').split('|')[4] !== key.split('|')[4];
    card.dataset.raidKey = key;
    patchHtml(card, raidCardHtml(v.raid, now));
    wireArt(card);
    // 新題目從題幹開頭看起（每題最多一次）；學生正在自己捲動就不拉回去
    if (newQuestion && scroller && scroller.scrollTop && !userScrolling()) scroller.scrollTop = 0;
  } else {
    if (mini) patchHtml(mini, raidMiniHtml(v.raid, now));
    card.querySelectorAll<HTMLElement>('[data-lock-until]').forEach((el) => {
      const t = String(Math.max(0, Math.ceil((Number(el.dataset.lockUntil) - now) / 1000)));
      if (el.textContent !== t) el.textContent = t;
    });
    // 分析題答錯的 20 秒鎖定倒數（選招按鈕與結果卡）
    card.querySelectorAll<HTMLElement>('[data-analysis-until]').forEach((el) => {
      const t = String(Math.max(0, Math.ceil((Number(el.dataset.analysisUntil) - now) / 1000)));
      if (el.textContent !== t) el.textContent = t;
    });
    // 換一題的冷卻：按鈕節點被沿用時，點擊後的 finally 會把 disabled 拿掉，這裡每次依冷卻時間補回（Codex 複審）
    const sk = card.querySelector<HTMLButtonElement>('[data-action="raid-skip"]');
    if (sk) {
      const skipAt = v.raid.mine?.skipAt;
      const dis = (!!skipAt && now - skipAt < RAID_SKIP_COOLDOWN_MS) || raidBusy(v.raid);
      if (sk.disabled !== dis) sk.disabled = dis;
    }
  }
}
setInterval(() => {
  if (view?.raid && view.session.raid) refreshRaid();
}, 250);
/** 學生的測驗卡：全班測驗可以前後翻、改答案再交卷；PK 與錯題練習選了就鎖定、馬上知道對錯。 */
function quizCard(): string {
  const q = view!.quiz!,
    me = user!.seat!,
    now = serverTime(),
    n = q.questions.length,
    over = quizOver(q.run, now);
  const mine: NonNullable<QuizView['mine']> = q.mine || { answers: Array(n).fill(null), correct: Array(n).fill(null) };
  const letter = (k: number) => String.fromCharCode(65 + k);
  const review = () =>
    `<ol class="quiz-review">${q.questions
      .map((x, i) => {
        const pick = mine.answers[i],
          ok = mine.correct[i];
        return `<li class="${ok === true ? 'ok' : ok === false ? 'no' : ''}"><div>${md(x.stem)}</div>${quizFigure(x.figure, 'small')}<small>你選 ${pick === null ? '—' : `${letter(pick)}. ${md(x.options[pick])}`}${x.answer !== undefined ? `　正解 ${letter(x.answer)}. ${md(x.options[x.answer])}` : ''}</small>${x.explanation ? `<small class="muted">${md(x.explanation)}</small>` : ''}</li>`;
      })
      .join('')}</ol>`;
  // 送出中：剛點的那一個標成已選（中性，不是對錯），整排鎖住；回應回來之前推送重畫也一樣
  const pending = quizPendingFor(q);
  const options = (i: number, chosen: number | null) => {
    if (pending && pending.slot === q.questions[i].slot) chosen = pending.choice;
    return `<div class="quiz-options">${q.questions[i].options.map((o, k) => `<button class="answer-option ${chosen === k ? 'chosen' : ''}" data-action="quiz-choose" data-q="${i}" data-choice="${k}" data-testid="quiz-option-${k}"${pending ? ' disabled data-pending="1"' : ''}><span class="option-letter">${letter(k)}</span><span>${md(o)}</span></button>`).join('')}</div>`;
  };
  // PK、錯題練習、間隔複習：一題一題做，選了就鎖定
  if (q.run.mode !== 'class') {
    const pk = q.run.mode === 'pk';
    const m = pk ? q.run.matches?.find((x) => x.a === me || x.b === me) : undefined;
    const opp = m ? (m.a === me ? m.b : m.a) : null;
    const pkName = q.run.unit ? '單元總測驗 PK' : 'PK 戰';
    const title = pk
      ? m ? `${pkName}：你 vs ${seatName(opp!)}` : `${pkName}：跟著做（不影響勝負）`
      : q.run.mode === 'spaced' ? `間隔複習：上一課${q.run.from ? `〈${esc(q.run.from)}〉` : ''}` : '錯題練習（換數字）';
    const glyph = icon(pk ? 'bolt' : 'target');
    if (!n) return `<section class="quiz-card" data-testid="quiz-card"><h2>${glyph}${title}</h2><p class="quiz-summary">你沒有錯題，太棒了！</p></section>`;
    if (q.run.startedAt > now)
      return `<section class="quiz-card" data-testid="quiz-card"><h2>${glyph}${title}</h2><p class="pk-countdown" data-pk-start="${q.run.startedAt}">${Math.ceil((q.run.startedAt - now) / 1000)}</p><p class="muted">準備開始…</p></section>`;
    const progress = m ? `<p class="pk-progress" id="pk-progress">${pkProgressText(q, me, opp!)}</p>` : '';
    const next = mine.answers.findIndex((x) => x === null);
    if (next < 0 || over || mine.done !== undefined) {
      let result = '';
      if (m) {
        const st = matchState(q, m);
        const r = st.result === 'draw' ? '平手' : st.result ? ((st.result === 'a') === (m.a === me) ? '你贏了！' : '這次輸了，再接再厲') : '';
        result = st.over ? `<p class="pk-result" data-testid="pk-result">${r}</p>` : `<p class="muted">答完了，等${seatName(opp!)}…</p>`;
      }
      // PK 觀眾：作答鎖定前伺服器不給對錯與正解
      if (pk && !m && q.questions.every((x) => x.answer === undefined))
        return `<section class="quiz-card" data-testid="quiz-card"><h2>${glyph}${title}</h2><p class="quiz-summary" data-testid="quiz-summary">答完了，PK 結束後公布答案與解析。</p></section>`;
      const right = mine.correct.filter((x) => x === true).length;
      return `<section class="quiz-card" data-testid="quiz-card"><h2>${glyph}${title}</h2>${progress}${result}<p class="quiz-summary" data-testid="quiz-summary">答對 ${right}／${n} 題${pk && quizScoreOf(q, me).timeMs !== null ? `，用時 ${secText(quizScoreOf(q, me).timeMs)}` : ''}</p>${review()}</section>`;
    }
    return `<section class="quiz-card" data-testid="quiz-card" data-quiz-answering><div class="quiz-q-head"><h2>${glyph}${title}　${countdown(quizDeadline(q.run))}${quizFocusToggle()}</h2>${progress}<p class="mini-label">第 ${next + 1}／${n} 題・${esc(q.questions[next].topic)}</p></div><div class="quiz-q-body" data-testid="quiz-q-body">${quizFlash ? `<div class="quiz-flash">${quizFlash}</div>` : ''}<div class="quiz-stem">${md(q.questions[next].stem)}</div>${quizFigure(q.questions[next].figure)}</div><div class="quiz-q-answers">${options(next, null)}</div></section>`;
  }
  // 全班測驗
  if (mine.done !== undefined || over) {
    if (!over) return `<section class="quiz-card" data-testid="quiz-card"><h2>${icon('target')}${esc(q.title)}</h2><p class="quiz-summary">已交卷，老師結束測驗後就能看到答案與解析。</p></section>`;
    // 截止後的寬限期：伺服器還沒公布正解
    if (q.questions.every((x) => x.answer === undefined)) return `<section class="quiz-card" data-testid="quiz-card"><h2>${icon('target')}${esc(q.title)}</h2><p class="quiz-summary">時間到，正在收卷，馬上就能看到答案與解析。</p></section>`;
    const right = mine.correct.filter((x) => x === true).length;
    const prev = q.prev?.[String(me)];
    const g = growth(right, n, prev);
    const grow =
      g === null || !prev
        ? ''
        : `<p class="growth-line ${g > 0 ? 'up' : g < 0 ? 'down' : ''}" data-testid="growth-line">${g > 0 ? `📈 比上次進步 ${g} 個百分點！` : g < 0 ? '比上次少一點，用錯題練習補回來。' : '和上次一樣穩定。'}<small>上次 ${prev.correct}／${prev.total} 題 → 這次 ${right}／${n} 題</small></p>`;
    const bet = betSummary(mine.correct, mine.conf);
    const betHtml = `<div class="bet-summary" data-testid="bet-summary"><b>信心下注 ${bet.points} 分</b><small>有把握：${bet.sure.right}／${bet.sure.total} 題答對・不太確定：${bet.unsure.right}／${bet.unsure.total} 題答對</small>${bet.tip ? `<p>${bet.tip}</p>` : ''}</div>`;
    return `<section class="quiz-card" data-testid="quiz-card"><h2>${icon('target')}${esc(q.title)}</h2><p class="quiz-summary" data-testid="quiz-summary">答對 ${right}／${n} 題</p>${grow}${betHtml}${review()}</section>`;
  }
  quizIndex = Math.min(Math.max(0, quizIndex), n - 1);
  const dots = q.questions.map((_, i) => `<button class="quiz-dot ${mine.answers[i] !== null ? 'done' : ''} ${i === quizIndex ? 'current' : ''}" data-action="quiz-go" data-q="${i}" aria-label="第 ${i + 1} 題">${i + 1}</button>`).join('');
  const left = mine.answers.filter((x) => x === null).length;
  // 信心下注：選完答案再選把握程度（有把握對 +3 錯 −2；不太確定對 +1 錯 0）
  const c = mine.conf?.[quizIndex] ?? null;
  const ask = mine.answers[quizIndex] !== null && c === null;
  const conf = `<div class="conf-row ${ask ? 'ask' : ''}" data-testid="conf-row"><span>${ask ? '選一下：這題你有多少把握？' : '這題你有多少把握？'}</span><button type="button" class="conf-btn ${c === 1 ? 'selected' : ''}" data-action="quiz-conf" data-q="${quizIndex}" data-conf="1" data-testid="conf-sure">有把握<small>對 +3／錯 −2</small></button><button type="button" class="conf-btn ${c === 0 ? 'selected' : ''}" data-action="quiz-conf" data-q="${quizIndex}" data-conf="0" data-testid="conf-unsure">不太確定<small>對 +1／錯 0</small></button></div>`;
  return `<section class="quiz-card" data-testid="quiz-card" data-quiz-answering><div class="quiz-q-head"><h2>${icon('target')}${esc(q.title)}　${countdown(quizDeadline(q.run))}${quizFocusToggle()}</h2><div class="quiz-dots">${dots}</div><p class="mini-label">第 ${quizIndex + 1}／${n} 題・${esc(q.questions[quizIndex].topic)}</p></div><div class="quiz-q-body" data-testid="quiz-q-body"><div class="quiz-stem">${md(q.questions[quizIndex].stem)}</div>${quizFigure(q.questions[quizIndex].figure)}</div><div class="quiz-q-answers">${options(quizIndex, mine.answers[quizIndex])}${conf}<div class="tool-row">${btn('上一題', 'quiz-go', 'quiet', 'prev', `data-q="${quizIndex - 1}" ${quizIndex ? '' : 'disabled'}`)}${btn('下一題', 'quiz-go', 'quiet', 'next', `data-q="${quizIndex + 1}" ${quizIndex < n - 1 ? '' : 'disabled'}`)}</div>${btn(left ? `交卷（還有 ${left} 題沒作答）` : '交卷', 'quiz-submit', 'primary full', 'check', 'data-testid="quiz-submit"')}</div></section>`;
}
function pkProgressText(q: QuizView, me: number, opp: number) {
  const a = quizScoreOf(q, me),
    b = quizScoreOf(q, opp);
  return `你 ${a.correct}✓（${a.answered} 題）｜${seatName(opp)} ${b.correct}✓（${b.answered} 題）`;
}
/** 測驗狀態變了（開始倒數結束、時間到、新的作答）：重畫面板與大螢幕。 */
function refreshQuiz() {
  refreshQuizCard();
  applyQuizFocus();
}
function refreshQuizCard() {
  if (!view) return;
  if (user?.role === 'teacher') {
    const panel = document.querySelector('#quiz-panel');
    if (panel && !panel.contains(document.activeElement)) panel.innerHTML = quizPanel();
    const host = document.querySelector('#quiz-board-host');
    if (host) host.innerHTML = quizBoardHtml();
    return;
  }
  const card = document.querySelector<HTMLElement>('#student-answer');
  if (!card || !view.quiz || !card.querySelector('[data-testid="quiz-card"]')) return;
  const html = quizCard(),
    key = quizCardKey(html),
    q = quizQuestionKey();
  // 只有比分（同學作答）或倒數變了：只改進度文字，不重畫題幹、附圖、選項（重畫時附圖高度先歸零，面板會往上跳）
  if (card.dataset.quizKey === key) {
    const prog = card.querySelector('#pk-progress'),
      next = /<p class="pk-progress" id="pk-progress">([^<]*)<\/p>/.exec(html)?.[1];
    if (prog && next !== undefined && prog.innerHTML !== next) prog.innerHTML = next;
    syncQuizOptions(card, html);
    return;
  }
  const newQuestion = card.dataset.quizQ !== q;
  // 同一題（選了答案、把握）：題目區與作答區的捲動位置留著，不要跳回頂端
  const kept = newQuestion ? null : saveQuizScroll();
  card.innerHTML = html;
  card.dataset.quizKey = key;
  card.dataset.quizQ = q;
  restoreQuizScroll(kept);
  // PK、錯題練習換到下一題：從題幹開頭看起一次（只在題目換了的時候）
  const scroller = card.closest<HTMLElement>('.panel-scroll');
  if (newQuestion && view.quiz.run.mode !== 'class' && scroller?.scrollTop) scroller.scrollTop = 0;
}
/**
 * 測驗卡的內容指紋：拿掉進度文字（PK 比分）、倒數秒數、選項的已選／送出中標記，其他一樣就不用重畫。
 * 選項標記由 syncQuizOptions 原地更新（點選項不重畫題幹與附圖，面板不跳）。
 */
function quizCardKey(html: string) {
  return html
    .replace(/(<p class="pk-progress" id="pk-progress">)[^<]*/, '$1')
    .replace(/(role="timer">)[^<]*/g, '$1')
    .replace(/class="answer-option (?:chosen)?"/g, 'class="answer-option"')
    .replace(/ disabled data-pending="1"/g, '');
}
/** 只把選項的已選、送出中鎖定改成 html 裡的樣子（不換節點）。 */
function syncQuizOptions(card: HTMLElement, html: string) {
  const tpl = document.createElement('template');
  tpl.innerHTML = html;
  const want = tpl.content.querySelectorAll<HTMLButtonElement>('[data-action="quiz-choose"]');
  const have = card.querySelectorAll<HTMLButtonElement>('[data-action="quiz-choose"]');
  if (want.length !== have.length) return;
  have.forEach((b, i) => {
    const w = want[i];
    b.classList.toggle('chosen', w.classList.contains('chosen'));
    if (b.disabled !== w.disabled) b.disabled = w.disabled;
    if (w.dataset.pending) b.dataset.pending = '1';
    else delete b.dataset.pending;
  });
}
/** 學生現在看的是哪一題（換題時才把面板捲回頂端）。 */
function quizQuestionKey() {
  const q = view?.quiz;
  if (!q) return '';
  const i = q.run.mode === 'class' ? quizIndex : (q.mine?.answers ?? q.questions.map(() => null)).findIndex((x) => x === null);
  return `${q.run.id}:${i}`;
}
/* ───────────── 彈幕 ───────────── */
/** 老師端：開關、清除、紀錄（紀錄看得到座號，畫面上匿名的不顯示）。 */
function danmakuTools() {
  const v = view!,
    s = v.session;
  const toggle = btn(s.danmakuOpen ? '關閉彈幕' : '開啟彈幕', 'danmaku-toggle', s.danmakuOpen ? 'primary' : 'secondary', 'spark', `data-testid="danmaku-toggle" aria-pressed="${!!s.danmakuOpen}" ${s.ended ? 'disabled' : ''}`);
  const list = (v.danmaku || []).slice(-12).reverse();
  const log = list.length
    ? `<details class="danmaku-log"><summary>彈幕紀錄（${v.danmaku!.length}）・只有老師看得到座號</summary><ol>${list.map((d) => `<li><b>${d.seat} 號</b>${d.anon ? '<small>匿名</small>' : ''}<span>${esc(d.text)}</span></li>`).join('')}</ol></details>`
    : '';
  return `<div class="tool-row">${toggle}${s.danmakuOpen || list.length ? btn('清除彈幕', 'danmaku-clear', 'quiet', 'trash') : ''}</div>${log}`;
}
let danmakuBar = false,
  danmakuDraft = '',
  danmakuAnon = true;
/** 學生端：按上方的「彈幕」後出現的輸入列（在畫面上方，iPad 鍵盤不會擋住）。 */
function danmakuStudentHtml() {
  const s = view?.session;
  if (!s?.danmakuOpen || s.ended) {
    danmakuBar = false; // 關閉後下次開放時，先收起輸入列
    danmakuDraft = '';
    return '';
  }
  if (!danmakuBar) return '';
  // 平常不限則數；作答開放中只有答對的同學能送，這一題每人 3 則
  const q = view?.danmakuQuota;
  const locked = !!q?.limited && (!q.eligible || q.left <= 0);
  const status = !q?.limited ? '' : !q.eligible ? '作答中：答對這一題才能送' : q.left > 0 ? `答對了！這題還能送 ${q.left} 則` : '這題的 3 則用完了';
  return `<form class="danmaku-bar" id="danmaku-form" data-testid="danmaku-bar"><input id="danmaku-text" maxlength="30" autocomplete="off" placeholder="${locked ? status : '說點什麼…（30 字內）'}" value="${esc(danmakuDraft)}" aria-label="彈幕文字" ${locked ? 'disabled' : ''}><label class="check-line"><input type="checkbox" id="danmaku-anon" ${danmakuAnon ? 'checked' : ''}> 匿名</label>${status ? `<small class="danmaku-left" data-testid="danmaku-left">${status}</small>` : ''}${btn('送出', 'danmaku-send', 'primary', 'arrow', `data-testid="danmaku-send" ${locked ? 'disabled' : ''}`)}${btn('', 'danmaku-bar', 'icon-btn', 'x', 'aria-label="收起彈幕"')}</form>`;
}
/** 學生端：老師公布結果、自己答對時播一次答對音效。 */
const sounded = new Set<string>();
function cheerIfCorrect(v: SessionView, silent = false) {
  if (user?.role !== 'student' || !v.session.resultsVisible) return;
  const a = v.lesson.slides[v.session.slideIndex]?.activity;
  const mine = a ? v.answers.filter((x) => x.userId === user!.id && x.activityId === a.id).pop() : undefined;
  if (!mine || mine.correct !== true || sounded.has(mine.id)) return;
  sounded.add(mine.id);
  if (!silent) playCorrect();
}
let clockKey = '';
/** 每半秒：更新倒數文字；狀態跨過界線（時間到、換下一輪）時重畫相關區塊。 */
function tickClocks() {
  if (!view || !user) return;
  const now = serverTime();
  document.querySelectorAll<HTMLElement>('[data-deadline]').forEach((el) => {
    el.textContent = clockText(Number(el.dataset.deadline) - now);
    el.classList.toggle('urgent', Number(el.dataset.deadline) - now < 10_000);
  });
  document.querySelectorAll<HTMLElement>('[data-pk-start]').forEach((el) => {
    el.textContent = String(Math.max(0, Math.ceil((Number(el.dataset.pkStart) - now) / 1000)));
  });
  const qz = view.quiz;
  const quizPhase = qz && view.session.quiz ? (qz.run.startedAt > now ? 'pre' : quizOver(qz.run, now) ? 'over' : 'on') : '';
  // 時間到不會有推送：學生手上的畫面若是作答鎖定前拿的，寬限過後向伺服器拿正解
  if (qz && quizPhase === 'over' && user.role === 'student' && quizLocked(qz.run, now) && !quizLocked(qz.run, view.serverNow ?? 0) && Date.now() - quizRevealFetch > 2000) {
    quizRevealFetch = Date.now();
    void refreshSession();
  }
  if (qz && qz.run.mode === 'pk' && quizPhase === 'on') {
    // 電腦對手的進度由各裝置依時間表自己算
    if (user.role === 'teacher' && qz.bot) {
      const host = document.querySelector('#quiz-board-host');
      if (host) host.innerHTML = quizBoardHtml();
    }
    const prog = document.querySelector('#pk-progress');
    const m = qz.run.matches?.find((x) => x.a === user!.seat || x.b === user!.seat);
    if (prog && m) prog.textContent = pkProgressText(qz, user.seat!, m.a === user.seat ? m.b : m.a);
  }
  const mine = myPractice();
  const p = view.practice;
  const teacherStates = user.role === 'teacher' && p ? p.entries.map((e) => { const st = practiceStatus(p.run, e, now); return `${st.status}${st.round}`; }).join() : '';
  const key = `${timeUp()}|${mine ? `${mine.st.status}${mine.st.round}` : ''}|${teacherStates}|${quizPhase}`;
  if (key === clockKey) return;
  const first = !clockKey;
  clockKey = key;
  if (first) return;
  if (quizPhase) refreshQuiz();
  if (user.role === 'teacher') {
    const a = view.lesson.slides[view.session.slideIndex]?.activity;
    const actions = document.querySelector('#activity-actions');
    if (a && actions && !actions.contains(document.activeElement)) actions.innerHTML = activityActions(a);
    const board = document.querySelector('#practice-board');
    if (a && board) board.innerHTML = practiceBoard(a);
    return;
  }
  if (document.querySelector('.sketch-overlay') || document.querySelector('.modal')) return;
  renderSession();
  // 這一輪逾時：寬限過後向伺服器拿這一輪的答案
  if (mine) setTimeout(() => void refreshSession(), 3200);
}
let quizRevealFetch = 0;
setInterval(tickClocks, 500);
unlockSound();
/** 學生改過 AI 的辨識結果（老師批改時要留意照片和文字是否一致）。 */
function workEdited(v: CanvasAnswer) {
  return !!v.work && !!v.ocr && v.work.replace(/\s+/g, '') !== v.ocr.replace(/\s+/g, '');
}
/* ───────────── 投影講解：全班的作答（照片＋辨識稿＋分數），點一份放大 ───────────── */
let wallAnon = false;
function wallScore(id: string) {
  const g = gradeFor(id);
  if (!g) return '<em class="st">未批改</em>';
  return g.depth === 'verdict' ? `<em class="st ${g.correct ? 'right' : 'wrong'}">${g.correct ? '✓ 對' : '✗ 錯'}</em>` : `<em class="st graded">${g.total}/${g.max}</em>`;
}
function workWallHtml(a: Activity, focusId?: string) {
  const list = workAnswers(view!, a);
  const who = (seat: number, i: number) => (wallAnon ? `第 ${i + 1} 份` : `${seat} 號`);
  const head = `<div class="wall-head"><span>${list.length} 份作答</span><label class="check-line"><input type="checkbox" id="wall-anon" ${wallAnon ? 'checked' : ''}> 投影時隱藏座號</label></div>`;
  if (focusId) {
    const i = list.findIndex((x) => x.id === focusId);
    const x = list[i];
    if (x) {
      const v = x.value as CanvasAnswer;
      const g = gradeFor(x.id);
      return `${head}<div class="wall-focus" data-testid="wall-focus"><figure>${v.imageId ? `<img src="/api/images/${esc(v.imageId)}" alt="${who(x.seat, i)}的作答">` : ''}</figure><div class="wall-focus-text"><h3>${who(x.seat, i)} ${wallScore(x.id)}</h3>${v.work ? `<div class="work-lines big">${workHtml(v.work, g?.marks)}</div>` : v.text ? `<p>${md(v.text)}</p>` : '<p class="muted">（沒有辨識稿）</p>'}${g?.feedback ? `<p class="wall-feedback">${md(g.feedback)}</p>` : ''}</div></div><div class="tool-row wall-nav">${btn('上一份', 'wall-focus', 'quiet', 'prev', `data-id="${esc(list[i - 1]?.id || '')}" ${i > 0 ? '' : 'disabled'}`)}${btn('回到全班', 'wall-back', 'secondary', 'grid')}${btn('下一份', 'wall-focus', 'quiet', 'next', `data-id="${esc(list[i + 1]?.id || '')}" ${i < list.length - 1 ? '' : 'disabled'}`)}</div>`;
    }
  }
  const cards = list
    .map((x, i) => {
      const v = x.value as CanvasAnswer;
      return `<button class="wall-card" data-action="wall-focus" data-id="${esc(x.id)}" data-testid="wall-card"><header><b>${who(x.seat, i)}</b>${wallScore(x.id)}</header>${v.imageId ? `<img src="/api/images/${esc(v.imageId)}" alt="" loading="lazy">` : ''}${v.work ? `<div class="work-lines small clamp">${workHtml(v.work, gradeFor(x.id)?.marks)}</div>` : ''}</button>`;
    })
    .join('');
  return `${head}<div class="wall-grid">${cards || '<p class="muted">還沒有作答。</p>'}</div>`;
}
let wallFocus: string | undefined;
function showWall(a: Activity, focusId?: string) {
  wallFocus = focusId;
  const body = document.querySelector('.modal.full .modal-body');
  if (body && document.querySelector('[data-wall]')) body.innerHTML = workWallHtml(a, focusId);
  else {
    modal(`投影講解：${md(a.prompt)}`, workWallHtml(a, focusId), 'full');
    document.querySelector('.modal')?.setAttribute('data-wall', '');
  }
}
function responsesHtml(a: Activity) {
  const r = filteredResponses(a);
  // 投影講解是老師要投影時才按，放在收起的清單外面
  const wall = r.wall ? `<div class="tool-row">${btn('投影講解：全班作答', 'work-wall', 'secondary', 'screen', 'data-testid="work-wall"')}</div>` : '';
  return `${drawFilterBar()}${wall}<details class="answer-list" ${answerListOpen ? 'open' : ''} data-testid="answer-list"><summary>${r.summary}</summary>${r.body}</details>`;
}
/** 個別作答預設收起（老師的畫面常常投影出去，答案不能被還沒作答的同學看到）；老師打開後保持打開。 */
let answerListOpen = false;
/** 依「全部／未作答／答對／答錯」列出個別作答。 */
function filteredResponses(a: Activity): { summary: string; body: string; wall: boolean } {
  const pick = filterSeats(),
    label = pick ? `${FILTER_LABEL[drawFilter]} ` : '';
  if (drawFilter === 'unanswered') {
    const seats = [...(pick || [])].sort((x, y) => x - y);
    const roster = new Map((view!.roster || []).map((r) => [r.seat, r]));
    return {
      summary: `個別作答（未作答 ${seats.length} 人）`,
      wall: false,
      body: seats.length
        ? `<div class="seat-chips" data-testid="unanswered-list">${seats.map((n) => `<span class="seat-chip ${roster.get(n)?.online ? '' : 'off'}"><b class="chip-seat">${n}</b><small>${roster.get(n)?.online ? '上線・還沒交' : '未上線'}</small></span>`).join('')}</div>`
        : '<p class="muted">全班都交了。</p>',
    };
  }
  const all = latestBySeat(view!, a.id);
  const answers = all.filter((x) => !pick || pick.has(x.seat));
  const empty = pick ? `<p class="muted">目前沒有${FILTER_LABEL[drawFilter]}的同學${a.rubric ? '（或還沒批改）' : ''}。</p>` : '<p class="muted">等待第一份作答。</p>';
  if (a.type === 'canvas' || (a.type === 'short' && a.rubric))
    return { summary: `個別作答（${label}${answers.length} 份）`, wall: a.type === 'canvas' && all.length > 0, body: answers.length ? submissionGrid(a, answers) : empty };
  if (a.type === 'short')
    return {
      summary: `個別作答（${answers.length} 人）`,
      wall: false,
      body: answers.length ? `<div class="short-responses">${answers.map((x) => `<div><span class="seat-tag">${x.seat}</span><p>${esc(x.value)}</p></div>`).join('')}</div>` : empty,
    };
  // 可拍照的數值題：直接送答案的看小卡，拍照交的另外列成批改格（照片＋辨識稿＋分數）
  const photos = a.type === 'numeric' && a.photoWork ? workAnswers(view!, a).filter((x) => !pick || pick.has(x.seat)) : [];
  const grid = photos.length ? `<p class="mini-label">拍照交計算過程（${photos.length} 份）</p>${submissionGrid(a, photos)}` : '';
  // 每一位同學的作答（選擇、量表、數值、操作），對錯用顏色與 ✓／✗ 標出
  const tries = (seat: number) => view!.answers.filter((x) => x.activityId === a.id && x.seat === seat).length;
  const right = answers.filter((x) => x.correct).length,
    wrong = answers.filter((x) => x.correct === false).length;
  return {
    summary: `個別作答（${label}${answers.length} 人${!pick && (right || wrong) ? `・✓ ${right}・✗ ${wrong}` : ''}）`,
    wall: photos.length > 0,
    body: answers.length
      ? `<div class="seat-chips">${answers.map((x) => `<span class="seat-chip ${x.correct ? 'ok' : x.note ? 'warn' : x.correct === undefined ? '' : 'no'}" title="${esc(answerText(x.value, a))}${x.note ? `（${esc(x.note)}）` : ''}"><b class="chip-seat">${x.seat}${x.correct === undefined ? '' : x.correct ? ' ✓' : ' ✗'}${tries(x.seat) > 1 ? `<small>改 ${tries(x.seat) - 1} 次</small>` : ''}</b>${chipAnswer(x, a)}</span>`).join('')}</div>${grid}`
      : empty,
  };
}
function submissionGrid(a: Activity, answers: Answer[]) {
  return `<div class="submission-grid" data-testid="submission-grid">${answers
      .map((x) => {
        const g = gradeFor(x.id);
        const v = x.value as CanvasAnswer;
        const state = grading.inFlight.has(x.id) ? '<em class="st busy">批改中</em>' : g ? `<em class="st ${g.released ? 'released' : g.needsReview ? 'review' : 'graded'} ${g.depth === 'verdict' ? (g.correct ? 'right' : 'wrong') : ''}">${g.depth === 'verdict' ? (g.correct ? '✓ 對' : '✗ 錯') : `${g.total}/${g.max}`}${g.needsReview ? ' ⚠' : ''}</em>` : '<em class="st">未批改</em>';
        return `<button class="submission" data-action="open-grade" data-id="${esc(x.id)}"><span class="seat">${x.seat}</span>${typeof x.value === 'string' ? `<span class="excerpt">${esc(x.value.slice(0, 60))}</span>` : v.imageId ? `<img src="/api/images/${esc(v.imageId)}" alt="${x.seat} 號作答" loading="lazy">` : `<span class="excerpt">${esc(v.text || '')}</span>`}${v.work ? `<span class="excerpt work">${esc(v.work.split('\n').slice(-2).join('　'))}</span>` : ''}${workEdited(v) ? '<em class="st edited">改過辨識</em>' : ''}${state}</button>`;
      })
      .join('') || '<p class="muted">等待第一份作答。</p>'}</div>`;
}
/** 個別作答小卡：多小題逐題排成 (1) (2) (3)、各自標 ✓／✗，算式照課本樣式顯示（不用「｜」分隔，免得看成絕對值）。 */
function chipAnswer(x: Answer, a?: Activity) {
  // 選擇題：選了哪幾個（A、B…）
  if (a && (a.type === 'single' || a.type === 'multiple')) {
    const picked = (Array.isArray(x.value) ? x.value : [x.value]) as number[];
    return `<span class="chip-items"><span class="chip-item">${picked.map((i) => String.fromCharCode(65 + i)).join('、')}</span></span>`;
  }
  if (a?.type === 'scale') return `<span class="chip-items"><span class="chip-item">${esc(String(x.value))}</span></span>`;
  if (Array.isArray(x.value) && typeof x.value[0] === 'string')
    return `<span class="chip-items">${(x.value as string[]).map((v, i) => {
      const ok = x.itemsCorrect?.[i];
      return `<span class="chip-item ${ok === undefined ? '' : ok ? 'ok' : 'no'}"><b>${ok === undefined ? '' : ok ? '✓' : '✗'}(${i + 1})</b>${answerHtml(v)}</span>`;
    }).join('')}</span>${x.note ? '<small class="chip-note">未化簡</small>' : ''}`;
  if (typeof x.value === 'string') return `<span class="chip-items"><span class="chip-item">${answerHtml(x.value)}</span></span>${x.note ? '<small class="chip-note">未化簡</small>' : ''}`;
  if (isPhotoValue(x.value)) {
    const g = gradeFor(x.id);
    const items = x.itemsCorrect?.map((ok, i) => (ok ? `<b>✓(${i + 1})</b>` : '')).join('') || '';
    return `<span class="chip-items"><span class="chip-item">📷${g ? ` ${g.total}/${g.max}` : ' 批改中'}</span>${items ? `<span class="chip-item ok">${items}</span>` : ''}</span>`;
  }
  return `<small>${esc(answerText(x.value, a)).slice(0, 14)}</small>`;
}
function gradingBar(a: Activity) {
  const answers = workAnswers(view!, a);
  const ungraded = answers.filter((x) => needsGrading(x.id) && !grading.inFlight.has(x.id) && !lostOnly(x.value)).length;
  const redpen = prefs.get('redpen', false);
  const right = answers.filter((x) => gradeFor(x.id)?.correct ?? (gradeFor(x.id) ? gradeFor(x.id)!.total === gradeFor(x.id)!.max : false)).length;
  const graded = answers.filter((x) => gradeFor(x.id));
  const released = graded.filter((x) => gradeFor(x.id)!.released).length;
  const review = graded.filter((x) => gradeFor(x.id)!.needsReview).length;
  const auto = prefs.get('autoGrade', true);
  return `<section class="grading-bar" id="grading-bar"><div class="grading-status"><strong>${icon('stamp')}${redpen ? '第 2 層：紅筆批改' : '第 1 層：判斷對錯'}</strong><span>${graded.length}/${answers.length} 已批改${graded.length ? `・答對 ${right}` : ''}${review ? `・<b class="warn">${review} 需覆核</b>` : ''}${released ? `・${released} 已發回` : ''}</span>${grading.total ? `<span class="grading-progress"><i style="width:${Math.round((grading.done / grading.total) * 100)}%"></i></span>` : ''}</div><div class="tool-row">${btn(`${fastGrade() && answers.some((x) => hasWork(x.id)) ? 'AI 快速批改' : redpen ? 'AI 紅筆批改' : 'AI 判斷對錯'}${ungraded ? `（${ungraded}）` : ''}`, 'grade-all', 'primary', 'wand', `${ungraded ? '' : 'disabled'} data-testid="grade-all"`)}${btn(released && released === graded.length ? '收回批改' : '發回批改', 'release-grades', 'secondary', 'arrow', graded.length ? '' : 'disabled')}</div><label class="switch"><input type="checkbox" data-pref="redpen" ${redpen ? 'checked' : ''} data-testid="toggle-redpen"><span></span>第 2 層：依規準給分＋紅筆批註</label><label class="switch"><input type="checkbox" data-pref="autoGrade" ${auto ? 'checked' : ''}><span></span>收件後自動 AI 批改</label><label class="switch"><input type="checkbox" data-pref="fastGrade" ${fastGrade() ? 'checked' : ''} data-testid="toggle-fast"><span></span>快速批改：拍照作答依學生確認的辨識稿給分（不看圖、不畫紅筆）</label>${config.aiConfigured ? '' : '<p class="muted small-text">尚未設定 API key：會產生「模擬批改」供試用流程。</p>'}</section>`;
}
function toolbar() {
  return `<div class="teaching-toolbar" role="toolbar" aria-label="白板工具">${[
    ['cursor', 'cursor', '操作'],
    ['pen', 'pen', '畫筆'],
    ['erase', 'erase', '橡皮擦'],
    ['laser', 'laser', '雷射'],
    ['spot', 'spot', '聚光'],
  ]
    .map(([tool, glyph, label]) =>
      btn(label, 'tool', `tool-button ${currentTool === tool ? 'selected' : ''}`, glyph, `data-tool="${tool}" data-testid="tool-${tool === 'spot' ? 'spotlight' : tool}" aria-pressed="${currentTool === tool}" title="${label}"`),
    )
    .join('')}<label class="color-picker" title="畫筆顏色"><input type="color" id="pen-color" value="${color}" aria-label="畫筆顏色"></label>${btn('復原', 'undo', 'tool-button', 'undo', 'title="復原"')}${btn('清空', 'clear-board', 'tool-button', 'trash', 'title="清空筆跡"')}</div>`;
}
const FILTER_LABEL = { all: '', unanswered: '未作答', correct: '答對', incorrect: '答錯' };
/** 搶答層：開放搶答時，學生畫面正中間出現大顆圓形按鈕；有人搶到時，全班畫面正中間顯示座號。 */
let buzzPressed = '';
let buzzDismissed = '';
/** 按過的是「哪一堂課的第幾輪」搶答（每次開放 rounds.buzz 加一）：推送合併、跳過中間的重設畫面時，下一輪照樣可以按。 */
const buzzRoundKey = (s: { id: string; rounds?: { buzz?: number } }) => `${s.id}:${s.rounds?.buzz ?? 0}`;
function buzzLayerHtml() {
  const s = view?.session;
  if (s && !s.buzzOpen && !s.buzzWinner) buzzPressed = ''; // 老師重設後，下一輪可以再按
  if (!s || !user || s.ended || (!s.buzzOpen && !s.buzzWinner)) return '';
  const key = `${s.id}:${s.buzzWinner?.at || 'open'}`;
  if (s.buzzWinner) {
    if (buzzDismissed === key) return '';
    const mine = user.role === 'student' && s.buzzWinner.seat === user.seat;
    return `<div class="buzz-layer result ${mine ? 'mine' : ''}" data-testid="buzz-result"><div class="buzz-card"><span>${icon('bolt')}${mine ? '你搶到了！' : '搶答成功'}</span><strong>${s.buzzWinner.seat}<small> 號</small></strong><div class="buzz-actions">${user.role === 'teacher' ? btn('重設搶答', 'buzz-reset', 'secondary', 'undo') : ''}${btn(user.role === 'teacher' ? '關閉' : '知道了', 'buzz-dismiss', 'quiet', user.role === 'teacher' ? 'x' : 'check', `data-key="${key}"`)}</div></div></div>`;
  }
  if (user.role === 'teacher')
    return `<div class="buzz-layer waiting teacher"><div class="buzz-card"><span class="pulse">${icon('bolt')}搶答開放中…</span>${btn('取消', 'buzz-reset', 'quiet', 'x')}</div></div>`;
  const pressed = buzzPressed === buzzRoundKey(s);
  return `<div class="buzz-layer waiting" data-testid="buzz-layer"><button type="button" class="buzz-big" data-action="buzz" data-testid="buzz-button" ${pressed ? 'disabled' : ''} aria-label="搶答">${icon('bolt')}<span>${pressed ? '已按下' : '搶答'}</span></button><p>${pressed ? '等老師公布誰最快…' : '想回答就按！'}</p></div>`;
}
function renderBuzzLayer() {
  const host = document.querySelector('#buzz-root');
  if (host) host.innerHTML = buzzLayerHtml();
}
/** 老師端座位表：每個座號是否已作答（這一頁的題目）、是否上線；未上線的不列入抽籤。 */
/** 抽籤範圍選了「未作答／答對／答錯」時符合的座號（和伺服器抽籤的規則一樣）；「全部」回傳 null。 */
/** 換到另一頁（另一題）時，範圍回到「全部」。 */
let drawFilterSlide = -1;
function syncDrawFilter() {
  const i = view?.session.slideIndex ?? -1;
  if (i !== drawFilterSlide) {
    drawFilterSlide = i;
    drawFilter = 'all';
  }
}
function filterSeats(filter?: typeof drawFilter): Set<number> | null {
  syncDrawFilter();
  filter ??= drawFilter;
  const a = view?.lesson.slides[view.session.slideIndex]?.activity;
  if (!view || filter === 'all' || !a) return null;
  if (filter === 'unanswered') return new Set((view.roster || []).filter((x) => !x.answered).map((x) => x.seat));
  const want = filter === 'correct';
  return new Set(
    latestBySeat(view, a.id)
      .filter((x) => {
        const g = gradeFor(x.id);
        const verdict = x.correct !== undefined ? x.correct : g ? (g.depth === 'verdict' ? g.correct : g.total === g.max) : undefined;
        return verdict === want;
      })
      .map((x) => x.seat),
  );
}
const DRAW_FILTERS = [
  ['all', '全部'],
  ['unanswered', '未作答'],
  ['correct', '答對'],
  ['incorrect', '答錯'],
] as const;
/** 看作答狀況＋抽籤範圍：選一個，下面的個別作答只列這些同學，抽籤也只從這些同學抽。 */
function drawFilterBar() {
  syncDrawFilter();
  return `<div class="draw-filter" role="group" aria-label="看作答狀況與抽籤範圍" data-testid="draw-filter">${DRAW_FILTERS.map(([k, l]) => {
    const n = k === 'all' ? (view?.roster || []).length : filterSeats(k)?.size ?? 0;
    return `<button class="${drawFilter === k ? 'selected' : ''}" data-action="draw-filter" data-filter="${k}" aria-pressed="${drawFilter === k}">${l}<small>${n}</small></button>`;
  }).join('')}</div>`;
}
function drawLabel(a: Activity | undefined) {
  syncDrawFilter();
  return `抽籤${a && drawFilter !== 'all' ? `（${FILTER_LABEL[drawFilter]}）` : ''}`;
}
function seatMapInner() {
  const r = view?.roster;
  if (!r?.length) return '';
  const a = view!.lesson.slides[view!.session.slideIndex]?.activity;
  const on = r.filter((x) => x.online).length,
    done = r.filter((x) => x.answered).length;
  const waiting = r.filter((x) => x.online && !x.answered).map((x) => x.seat);
  const head = a
    ? `<strong>已作答 <b class="ok">${done}</b>・未作答 <b class="warn">${r.length - done}</b></strong><small>上線 ${on} / ${r.length}</small>`
    : `<strong>上線 <b class="ok">${on}</b> / ${r.length}</strong><small>這一頁沒有題目</small>`;
  const pick = filterSeats();
  const seats = r
    .map((x) => {
      const state = a && x.answered ? 'done' : x.online ? 'on' : 'off';
      const label = `${x.seat} 號：${a ? (x.answered ? '已作答' : '未作答') : ''}${a ? '・' : ''}${x.online ? '上線' : '未上線'}`;
      const mark = pick ? (pick.has(x.seat) ? ' pick' : ' faded') : '';
      // PK 配對中：點號碼選人（第一下選人、第二下配成一組）
      const lobby = user?.role === 'teacher' ? view!.session.pkLobby : null;
      if (lobby) {
        const inPair = lobby.pairs.some(([p, r]) => p === x.seat || r === x.seat),
          waiting = lobby.waiting === x.seat;
        return `<button type="button" class="seat ${state} pk-seat ${inPair ? 'paired' : ''} ${waiting ? 'waiting' : ''}" data-action="pk-pick" data-seat="${x.seat}" title="${label}" aria-label="${label}" ${inPair ? 'disabled' : ''}>${x.seat}</button>`;
      }
      return `<span class="seat ${state}${mark}" title="${label}" aria-label="${label}">${x.seat}</span>`;
    })
    .join('');
  // 選了抽籤範圍：符合的座號框起來，其他變淡，老師一眼看到會抽到誰
  const scope = pick ? `<p class="seat-scope" data-testid="seat-scope">${FILTER_LABEL[drawFilter]} ${pick.size} 人${pick.size ? `：${[...pick].sort((x, y) => x - y).join('、')} 號` : ''}（抽籤只抽上線的）</p>` : '';
  const legend = `<p class="seat-legend">${a ? '<i class="done"></i>已作答' : ''}<i class="on"></i>${a ? '上線未作答' : '上線'}<i class="off"></i>未上線（不抽籤）</p>`;
  const list = a && view!.session.activityOpen && waiting.length ? `<p class="seat-waiting">還沒交：${waiting.join('、')} 號</p>` : '';
  return `<div class="seat-head">${head}</div><div class="seat-grid">${seats}</div>${scope}${list}${legend}`;
}
function eventsHtml() {
  if (!view) return '';
  const s = view.session;
  return `${s.drawnSeat ? `<div class="draw-result">${icon('dice')}<div><small>抽中${s.drawFilter && s.drawFilter !== 'all' ? `（${FILTER_LABEL[s.drawFilter]}）` : ''}</small><strong>${s.drawnSeat}<span> 號</span></strong></div></div>` : ''}${s.buzzOpen || s.buzzWinner ? `<div class="buzz-panel">${s.buzzWinner ? `<span>${icon('bolt')}搶答成功</span><strong>${s.buzzWinner.seat}<small> 號</small></strong>` : `<span class="pulse">${icon('bolt')}搶答開放中</span>`}${user?.role === 'teacher' ? btn('重設', 'buzz-reset', 'quiet', 'undo') : ''}</div>` : ''}`;
}

/* ───────────── 批改佇列（教師端並行） ───────────── */
const grading = {
  failed: 0,
  lastError: '',
  queue: [] as { sessionId: string; answerId: string; depth: 'verdict' | 'full' | 'fast' }[],
  inFlight: new Set<string>(),
  running: 0,
  done: 0,
  total: 0,
};
/** 第 2 層（紅筆批改）預設關閉，只做第 1 層「判斷對錯」。 */
const gradeDepth = (): 'verdict' | 'full' => (prefs.get('redpen', false) ? 'full' : 'verdict');
function needsGrading(answerId: string) {
  const g = gradeFor(answerId);
  if (!g) return true;
  // 開啟第 2 層時，只有 AI 判過對錯的作答要補紅筆；教師已親自判定的不覆蓋。
  return gradeDepth() === 'full' && g.depth === 'verdict' && g.mode !== 'teacher';
}
/** 快速批改（預設開啟）：拍照作答有學生確認過的辨識稿時，只依文字給分，不看圖、不畫紅筆。 */
const fastGrade = () => prefs.get('fastGrade', true);
function hasWork(answerId: string) {
  const v = view?.answers.find((x) => x.id === answerId)?.value as CanvasAnswer | undefined;
  return !!v?.work;
}
/** depth 省略：有辨識稿而且開啟快速批改就用 'fast'，否則依第 1／2 層設定；老師指定的層級（例如紅筆重改）照指定。 */
function enqueueGrades(answerIds: string[], depth?: 'verdict' | 'full' | 'fast') {
  if (!view) return;
  for (const answerId of answerIds) {
    if (grading.inFlight.has(answerId) || grading.queue.some((q) => q.answerId === answerId)) continue;
    // 還原後沒有照片、文字、辨識稿：AI 沒東西可批，留給老師直接批改
    const val = view.answers.find((x) => x.id === answerId)?.value;
    if (val !== undefined && lostOnly(val)) {
      if (answerIds.length === 1) toast('這份作答的原照片沒有隨備份還原，也沒有文字或辨識稿：請直接判對錯或給分', true);
      continue;
    }
    const d = depth ?? (fastGrade() && hasWork(answerId) ? 'fast' : gradeDepth());
    grading.queue.push({ sessionId: view.session.id, answerId, depth: d });
    grading.total++;
  }
  pumpGrades();
  refreshPanelParts();
}
function pumpGrades() {
  const limit = prefs.get('concurrency', 10);
  while (grading.running < limit && grading.queue.length) {
    const job = grading.queue.shift()!;
    grading.running++;
    grading.inFlight.add(job.answerId);
    void api<{ grade?: Grade; pending?: boolean }>('/ai', 'POST', {
      task: 'grade',
      sessionId: job.sessionId,
      answerId: job.answerId,
      votes: prefs.get('votes', 1),
      depth: job.depth,
    })
      .then((r) => {
        if (r.grade && view?.session.id === job.sessionId) {
          view.grades = view.grades.filter((g) => g.answerId !== job.answerId).concat(r.grade);
        }
      })
      .catch((e) => {
        grading.failed++;
        grading.lastError = (e as Error).message;
        toast(`批改失敗：${grading.lastError}`, true);
      })
      .finally(() => {
        grading.running--;
        grading.inFlight.delete(job.answerId);
        grading.done++;
        if (!grading.queue.length && !grading.running) {
          if (grading.total)
            toast(
              grading.failed
                ? `批改結束：${grading.done - grading.failed} 份完成、${grading.failed} 份失敗（${grading.lastError}）`
                : `批改完成 ${grading.done} 份，請覆核後再發回。`,
              !!grading.failed,
            );
          grading.done = grading.total = grading.failed = 0;
        }
        refreshPanelParts();
        pumpGrades();
      });
  }
}
function autoGradeCheck() {
  if (!view || user?.role !== 'teacher' || screenMode() || !prefs.get('autoGrade', true)) return;
  const a = view.lesson.slides[view.session.slideIndex]?.activity;
  if (!a?.rubric) return;
  const ids = workAnswers(view, a)
    // 還原後沒有照片、也沒有文字與辨識稿的作答：留給老師直接批改
    .filter((x) => needsGrading(x.id) && !lostOnly(x.value))
    .map((x) => x.id);
  if (ids.length) enqueueGrades(ids);
}
function refreshPanelParts() {
  if (!view || user?.role !== 'teacher') return;
  const a = view.lesson.slides[view.session.slideIndex]?.activity;
  if (!a) return;
  const responses = document.querySelector('#responses');
  if (responses && !screenMode()) responses.innerHTML = responsesHtml(a);
  const bar = document.querySelector('#grading-bar');
  if (bar && a.rubric) bar.outerHTML = gradingBar(a);
  const board = document.querySelector('#practice-board');
  if (board) board.innerHTML = practiceBoard(a);
  // 投影講解開著：新的作答與批改即時更新
  const wall = document.querySelector('.modal[data-wall] .modal-body');
  if (wall) wall.innerHTML = workWallHtml(a, wallFocus);
  markSlideSyncing();
}
function openGrade(answerId: string) {
  if (!view) return;
  const answer = view.answers.find((x) => x.id === answerId);
  const a = view.lesson.slides.find((s) => s.activity?.id === answer?.activityId)?.activity;
  if (!answer || !a?.rubric) return;
  const g = gradeFor(answerId);
  const v = answer.value as CanvasAnswer;
  const text = typeof answer.value === 'string' ? answer.value : v.text;
  const list = workAnswers(view, a);
  const pos = list.findIndex((x) => x.id === answerId);
  modal(
    `${answer.seat} 號作答`,
    `<div class="grade-layout"><div class="grade-work">${v.imageId ? `<div class="redpen-host big" data-image="${esc(v.imageId)}"></div>` : ''}${v.imageLost ? '<p class="muted small-text" data-testid="image-lost">原照片未隨備份還原。</p>' : ''}${v.work ? `<section class="work-confirmed"><h3>學生確認的辨識稿${workEdited(v) ? '<em class="st edited">學生改過</em>' : ''}</h3><div class="work-lines">${workHtml(v.work, g?.marks)}</div>${workEdited(v) ? `<details><summary>AI 原始辨識</summary><pre>${esc(v.ocr!)}</pre></details>` : ''}</section>` : ''}${text ? `<blockquote class="student-text">${md(text)}</blockquote>` : ''}${g?.transcript && !v.work ? `<details><summary>AI 轉寫的手寫內容</summary><pre>${esc(g.transcript)}</pre></details>` : ''}${g?.basis === 'text' ? `<p class="muted small-text">依辨識稿給分（沒有看圖、沒有紅筆）。${v.imageId ? '需要時按「AI 紅筆批改」看圖重改。' : ''}</p>` : ''}</div><form id="grade-form" class="grade-form" data-answer="${esc(answerId)}">${g ? `<p class="grade-meta">${tag(g.depth === 'verdict' ? '第 1 層・對錯' : '第 2 層・紅筆')}${tag(g.mode === 'live' ? 'AI 初評' : g.mode === 'mock' ? '模擬批改' : '教師批改', g.mode === 'teacher' ? 'green' : '')}${g.confidence !== undefined ? tag(`信心 ${g.confidence}`, g.needsReview ? 'warn' : '') : ''}${g.votes && g.votes.length > 1 ? tag(`投票 ${g.votes.join('、')}`) : ''}${g.released ? tag('已發回', 'green') : ''}</p>` : '<p class="muted">尚未批改。</p>'}<section class="layer1"><h3>第 1 層：判斷對錯</h3>${g?.depth === 'verdict' ? `<p class="verdict ${g.correct ? 'ok' : 'no'}">${icon(g.correct ? 'check' : 'x')}<span>${g.correct ? '判定：正確' : '判定：不正確'}</span></p>` : ''}<label>給學生的一句話<textarea name="feedback" rows="2" maxlength="600">${esc(g?.feedback || '')}</textarea></label><div class="grade-actions"><button type="submit" class="btn primary" name="mode" value="right" data-testid="judge-right">${icon('check')}<span>判對</span></button><button type="submit" class="btn secondary" name="mode" value="wrong" data-testid="judge-wrong">${icon('x')}<span>判錯</span></button>${btn('AI 判斷', 'regrade', 'quiet', 'wand', `data-id="${esc(answerId)}" data-depth="verdict"`)}</div></section><details class="layer2" ${g?.depth === 'full' || prefs.get('redpen', false) ? 'open' : ''}><summary>第 2 層：依規準給分＋紅筆批註</summary>${a.rubric.criteria
      .map((c) => {
        const s = g?.scores.find((x) => x.criterionId === c.id);
        return `<fieldset class="criterion"><legend>${md(c.label)}<small>${c.points} 分</small></legend>${c.levels
          .slice()
          .sort((x, y) => y.score - x.score)
          .map((l) => `<label class="level"><input type="radio" name="c-${esc(c.id)}" value="${l.score}" ${s?.score === l.score ? 'checked' : ''}><b>${l.score}</b><span>${md(l.description)}</span></label>`)
          .join('')}<input name="m-${esc(c.id)}" placeholder="評語（選填）" value="${esc(s?.comment || '')}"></fieldset>`;
      })
      .join('')}<div class="grade-actions">${btn('AI 紅筆批改', 'regrade', 'secondary', 'wand', `data-id="${esc(answerId)}" data-depth="full"`)}${v.imageId && g?.depth === 'full' ? btn('紅筆圖', 'download-redpen', 'quiet', 'download', `data-id="${esc(answerId)}"`) : ''}<button type="submit" class="btn secondary" name="mode" value="save">${icon('save')}<span>儲存分數</span></button><button type="submit" class="btn primary" name="mode" value="release">${icon('arrow')}<span>儲存並發回</span></button></div></details>${a.rubric.reference ? `<details><summary>參考解答</summary><p>${md(a.rubric.reference)}</p></details>` : ''}<div class="grade-nav">${btn('上一位', 'open-grade', 'quiet', 'prev', `data-id="${esc(list[pos - 1]?.id || '')}" ${pos > 0 ? '' : 'disabled'}`)}${btn('下一位', 'open-grade', 'quiet', 'next', `data-id="${esc(list[pos + 1]?.id || '')}" ${pos < list.length - 1 ? '' : 'disabled'}`)}</div></form></div>`,
    'full',
  );
  mountRedpens();
}

/* ───────────── 同步 ───────────── */
function viewSignature(v: SessionView) {
  const s = v.session;
  // 學生端：自己被派到（或結束）補救練習也要整個重畫
  const mine = user?.role === 'student' ? (v.practice?.entries.length ?? 0) : '';
  return [s.id, s.slideIndex, reachedOf(s), s.activityOpen, s.resultsVisible, s.followTeacher, s.ended, s.activityDeadline ?? '', s.practice?.startedAt ?? '', s.danmakuOpen ?? false, s.photoOpen ?? false, `${s.quiz?.id ?? ''}/${s.quiz?.endedAt ?? ''}`, `${s.raid?.id ?? ''}/${s.raid?.endedAt ?? ''}`, `${s.duel?.id ?? ''}/${s.duel?.endedAt ?? ''}`, `${s.cross?.id ?? ''}/${s.cross?.endedAt ?? ''}/${s.cross?.pausedAt ?? ''}/${s.cross?.team ?? ''}`, s.pkLobby ? JSON.stringify(s.pkLobby) : '', `${v.danmakuQuota?.limited ?? ''}/${v.danmakuQuota?.eligible ?? ''}`, mine].join(':');
}
function gradesSignature(v: SessionView) {
  return v.grades.map((g) => `${g.answerId}:${g.total}:${g.released}:${g.gradedAt}`).sort().join('|');
}
function pollDelay() {
  if (document.hidden) return 10000;
  const s = view?.session;
  if (!s) return 4000;
  return s.activityOpen || s.buzzOpen || grading.running ? 2000 : 5000;
}
/**
 * 備援輪詢：只在即時連線（WebSocket）中斷時才真的發出請求。
 * 老師端另外每 30 秒更新一次：學生 iPad 闔上時連線不一定會關，上線名單要靠這次更新變灰。
 */
let lastRosterRefresh = 0;
function schedulePoll(fn: () => Promise<void>) {
  clearTimeout(poll);
  // 這一輪輪詢屬於哪一次換頁：換過頁就不再執行、不再重排（在途的回來也一樣）
  const version = routeVersion;
  const tick = async () => {
    if (version !== routeVersion) return;
    // 開放作答時每 6 秒補一次（即時連線若無聲斷掉，作答名單也不會落後太久）
    const every = view?.session.activityOpen ? 6000 : 30000;
    const roster = user?.role === 'teacher' && !!view && Date.now() - lastRosterRefresh > every;
    if (!liveOpen || roster) {
      lastRosterRefresh = Date.now();
      await fn().catch(() => {});
    }
    if (version !== routeVersion) return;
    poll = setTimeout(tick, pollDelay());
  };
  poll = setTimeout(tick, pollDelay());
}

/* ───────────── 即時連線：伺服器有變化才推送，取代每 2 秒輪詢 ───────────── */
let live: WebSocket | null = null,
  liveKey = '',
  liveOpen = false,
  liveRetry = 0,
  liveTimer: ReturnType<typeof setTimeout> | undefined,
  liveHeartbeat: ReturnType<typeof setInterval> | undefined,
  liveHeard = 0;
function disconnectLive() {
  clearTimeout(liveTimer);
  clearInterval(liveHeartbeat);
  liveOpen = false;
  liveKey = '';
  if (live) {
    const ws = live;
    live = null;
    ws.onclose = null;
    ws.close(1000);
  }
}
function connectLive() {
  if (!user || typeof WebSocket === 'undefined') return;
  const key = user.role === 'student' ? 'student' : view?.session.id;
  if (!key) return;
  if (live && liveKey === key && live.readyState <= WebSocket.OPEN) return;
  disconnectLive();
  liveKey = key;
  const url = new URL('/api/live', location.href);
  url.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
  url.hash = '';
  url.search = '';
  if (user.role === 'teacher') url.searchParams.set('sessionId', key);
  const ws = new WebSocket(url);
  live = ws;
  ws.onopen = () => {
    liveRetry = 0;
    liveOpen = true;
    updateSync(true);
    // 心跳由伺服器自動回覆，不會喚醒 Durable Object；只用來讓手機網路保持連線。
    // 兩次心跳都沒有回音（連線無聲斷掉）就主動重連。
    liveHeard = Date.now();
    liveHeartbeat = setInterval(() => {
      if (ws.readyState !== WebSocket.OPEN) return;
      if (Date.now() - liveHeard > 100000) return ws.close();
      ws.send('ping');
    }, 45000);
  };
  ws.onmessage = (e) => {
    liveHeard = Date.now();
    if (e.data === 'pong' || typeof e.data !== 'string') return;
    try {
      const msg = JSON.parse(e.data) as { type: string; view: SessionView | { session: null } };
      if (msg.type === 'view') {
        syncClock(msg.view);
        void applyView(msg.view, currentRoute);
      }
    } catch {}
  };
  ws.onclose = () => {
    clearInterval(liveHeartbeat);
    if (live !== ws) return;
    live = null;
    liveOpen = false;
    updateSync(false);
    // 斷線期間改用輪詢備援，並以 1、2、4…最多 30 秒的間隔重連。
    const wanted = liveKey;
    liveTimer = setTimeout(
      () => {
        if (liveKey === wanted) {
          liveKey = '';
          connectLive();
        }
      },
      Math.min(30000, 1000 * 2 ** liveRetry++),
    );
  };
}
async function refreshSession() {
  if (pollBusy || !user || !view) return;
  pollBusy = true;
  const route = currentRoute;
  try {
    const next = await api<SessionView | { session: null }>(
      user.role === 'student' ? '/student/session' : `/sessions/${view.session.id}`,
    );
    await applyView(next, route);
  } catch (e) {
    if ((e as { status?: number }).status === 401) {
      clearTimeout(poll);
      disconnectLive();
      user = null;
      newAssetEpoch();
      clearStudentHomework();
      view = null;
      board?.destroy();
      board = null;
      toast('登入已到期，請重新登入。', true);
      landing(currentRoute.startsWith('/student') ? 'student' : 'teacher');
    } else updateSync(false);
  } finally {
    pollBusy = false;
  }
}
/**
 * 套用伺服器送來的最新畫面（輪詢或即時推送共用）。依到達順序一次套用一份，
 * 而且同一堂課不會用舊版（revision 較小）蓋掉新版：避免全班同時交卷時，
 * 先到的舊畫面在等待中被後套用，老師端停在「未作答」。
 */
let applyChain: Promise<void> = Promise.resolve();
function applyView(next: SessionView | { session: null }, route: string): Promise<void> {
  const run = applyChain.then(() => applyViewNow(next, route));
  applyChain = run.catch(() => {});
  return run;
}
async function applyViewNow(next: SessionView | { session: null }, route: string) {
  if (!user || route !== currentRoute) return;
  // 學生在練功坊作答：課堂畫面不蓋過去（進練功坊時已關掉即時連線，這裡再擋一次晚到的推送）
  if (user.role === 'student' && currentRoute.startsWith('/workshop')) return;
  {
    if (!next.session) {
      if (user.role === 'student') {
        view = null;
        studentWaiting();
      }
      return;
    }
    const n = next as SessionView;
    if (view && n.session.id === view.session.id && n.session.revision < view.session.revision) return;
    syncPendingSlide(n);
    keepLocalInk(n);
    if (!view) {
      // 學生在等待畫面時，老師開始上課：直接進入課堂。
      view = n;
      studentSlide = n.session.slideIndex;
      draft = [];
      if (n.session.activityOpen) studentTab = 'answer';
      cheerIfCorrect(n, true); // 重新整理時不重播
      renderSession();
      updateSync(true);
      return;
    }
    const busy = document.querySelector('.sketch-overlay') || document.querySelector('.modal');
    if (viewSignature(n) !== viewSignature(view)) {
      await board?.flush();
      // 等白板存檔期間換了頁（例如學生點進練功坊）：不畫課堂
      if (route !== currentRoute || (user?.role === 'student' && currentRoute.startsWith('/workshop'))) return;
      // 等待期間老師可能又換了頁、或換頁已經送完：重新對一次
      syncPendingSlide(n);
      keepLocalInk(n);
      const changedSlide = n.session.slideIndex !== view.session.slideIndex;
      const changed = n.session.slideIndex !== view.session.slideIndex;
      // 輪詢可能跳過中間狀態（換頁＋開放作答發生在同一個間隔內），換頁時也視為新開放。
      const opened = n.session.activityOpen && (!view.session.activityOpen || changed);
      const newQuiz = !!n.session.quiz && n.session.quiz.id !== view.session.quiz?.id;
      const newRaid = !!n.session.raid && n.session.raid.id !== view.session.raid?.id;
      const prevDuel = view.session.duel?.id;
      if (newRaid && user.role === 'student') {
        studentTab = 'answer';
        raidLocal.flash = '';
      }
      if (!!n.session.duel && n.session.duel.id !== view.session.duel?.id && user.role === 'student') {
        studentTab = 'answer';
        duelLocal.flash = '';
      }
      // 十字交乘對戰開始（或重新開始）：直接到作答區，清掉上一場的本機狀態
      if (!!n.session.cross && n.session.cross.id !== view.session.cross?.id && user.role === 'student') {
        studentTab = 'answer';
        resetCrossLocal();
      }
      mergeCrossPush(n, view);
      // 學生：換了課堂、同步翻頁中、或剛從同步切成自主瀏覽，都從老師目前的頁開始（開著畫布或對話框沒重畫時也一樣）
      if (user.role === 'student' && (n.session.id !== view.session.id || n.session.followTeacher || view.session.followTeacher)) studentSlide = n.session.slideIndex;
      view = n;
      if (changedSlide) closeStaleSingleAiModal();
      const stillBusy = !!(document.querySelector('.sketch-overlay') || document.querySelector('.modal'));
      if (changedSlide) {
        draft = [];
        editing = false;
        if (user.role === 'student') studentTab = 'slide';
      }
      if (opened && user.role === 'student') studentTab = 'answer';
      // 魔王戰、步驟格鬥開始：直接到作答區（和換頁同時到也一樣）
      if ((newRaid || (!!n.session.duel && n.session.duel.id !== prevDuel)) && user.role === 'student') studentTab = 'answer';
      // 新的一次測驗／PK／錯題練習：清掉上一次的提示，從第 1 題開始
      if (newQuiz && user.role === 'student') {
        studentTab = 'answer';
        quizIndex = 0;
        quizFlash = '';
      }
      if (user.role === 'student' && n.practice?.entries.length && !view.practice?.entries.length) studentTab = 'answer';
      if (!stillBusy) renderSession();
      else renderStale = true; // 關掉對話框、畫布後補畫（學生：老師換頁了，畫面和可翻範圍要跟上）
    } else {
      const gradesChanged = gradesSignature(n) !== gradesSignature(view);
      const answersChanged = n.answers.length !== view.answers.length;
      const practiceChanged = JSON.stringify(n.practice ?? null) !== JSON.stringify(view.practice ?? null);
      const quizChanged = JSON.stringify(n.quiz ?? null) !== JSON.stringify(view.quiz ?? null);
      // 魔王戰：學生端的題目、鎖住時間以本機為準（作答回應比推送新）
      if (n.raid && view.raid && n.raid.run.id === view.raid.run.id && user.role === 'student' && n.session.revision <= raidRevisionOf(n.raid.run.id)) n.raid.mine = view.raid.mine;
      // 步驟格鬥：學生端的題目以本機為準（作答回應比推送新）
      if (n.duel && view.duel && n.duel.run.id === view.duel.run.id && user.role === 'student' && n.session.revision <= duelRevision) n.duel.mine = view.duel.mine;
      // 十字交乘對戰：比作答回應舊的推送，學生端的題目、分數以本機為準
      if (user.role === 'student') mergeCrossPush(n, view);
      view = n;
      if (quizChanged && !busy) refreshQuiz();
      if (n.raid && !busy) refreshRaid();
      if (n.duel && !busy) refreshDuel();
      if ((n.cross || document.querySelector('#cross-live-host')?.innerHTML) && !busy) refreshCross();
      if (practiceChanged) {
        const a = n.lesson.slides[n.session.slideIndex]?.activity;
        const board = document.querySelector('#practice-board');
        if (user.role === 'teacher' && a && board) board.innerHTML = practiceBoard(a);
        if (user.role === 'student' && !busy) renderSession();
      }
      const count = document.querySelector('#answer-count');
      if (count) count.textContent = `${n.aggregate.submitted} / ${n.aggregate.total}`;
      const agg = document.querySelector('#aggregate');
      if (agg) agg.innerHTML = aggregateHtml(n);
      const goal = document.querySelector('#class-goal-host');
      if (goal && user.role === 'teacher') goal.innerHTML = classGoalHtml(n);
      celebrateGoal(n);
      const events = document.querySelector('#class-events');
      if (events) events.innerHTML = eventsHtml();
      const seatMap = document.querySelector('#seat-map');
      if (seatMap) seatMap.innerHTML = seatMapInner();
      if (user.role === 'teacher') {
        const tools = document.querySelector('#danmaku-tools');
        if (tools && !tools.contains(document.activeElement)) {
          const open = tools.querySelector('details')?.open; // 重畫時保留紀錄的展開狀態
          tools.innerHTML = danmakuTools();
          if (open) tools.querySelector('details')?.setAttribute('open', '');
        }
        syncDanmaku(n.danmaku, n.session.danmakuClearedAt, serverTime());
      }
      renderBuzzLayer();
      if (user.role === 'teacher' && (gradesChanged || answersChanged)) refreshPanelParts();
      if (user.role === 'student' && gradesChanged) {
        const a = n.lesson.slides[n.session.slideIndex]?.activity;
        const fb = document.querySelector('#student-feedback');
        if (fb && a) {
          fb.innerHTML = feedbackHtml(a);
          mountRedpens();
          if (fb.innerHTML) toast('老師發回了你的批改回饋');
        }
      }
      const idx = user.role === 'teacher' || n.session.followTeacher ? n.session.slideIndex : studentSlide;
      const sid = n.lesson.slides[idx]?.id;
      board?.setRemote((sid && n.whiteboard[boardKey(sid)]) || []);
      if (user.role === 'teacher') markSlideSyncing();
    }
    if (view) cheerIfCorrect(view);
    autoGradeCheck();
    await retryPending();
    updateSync(true);
  }
}
function updateSync(online: boolean) {
  const el = document.querySelector<HTMLElement>('#sync-status');
  if (el) {
    el.className = `sync-status ${online ? (liveOpen ? 'live' : '') : 'offline'}`;
    el.title = liveOpen ? '即時連線：有變化才更新' : online ? '輪詢備援中' : '連線中斷';
    el.innerHTML = `<i></i>${online ? (liveOpen ? '即時連線' : '已連線') : '重新連線中'}`;
  }
}
/** 等待室的作業清單快取（連結含 QR 憑證）：以登入身分為鍵，登入、登出都清掉，換人時不沿用。 */
let homeworkHtml = { who: '', at: 0, html: '' };
const homeworkOwner = () => (user?.role === 'student' ? `${user.id}:${user.classId}:${user.seat}` : '');
function clearStudentHomework() {
  homeworkHtml = { who: '', at: 0, html: '' };
  workshopListHtml = { who: '', at: 0, html: '' };
  // 練功坊：學生作答狀態、老師端的題庫／成績／組卷籃都清掉（共用 iPad 換人）
  resetWorkshop();
  // 打開中的作業頁（QR code 連結）也一起作廢：計時器、在途請求、畫面上的照片網址
  leaveStudentSheet();
}
/** 等待室下方的回家作業清單（同一位同學一分鐘內不重抓）。 */
async function showStudentHomework() {
  const who = homeworkOwner();
  if (!who) return;
  if (homeworkHtml.who !== who || Date.now() - homeworkHtml.at > 60_000) {
    const html = await studentHomeworkHtml();
    // 等回覆期間換了帳號：這份清單不是現在這位同學的，丟掉
    if (homeworkOwner() !== who) return;
    homeworkHtml = { who, at: Date.now(), html };
  }
  const main = document.querySelector('.waiting-room main');
  if (main && homeworkHtml.who === who && homeworkHtml.html && !main.querySelector('.hw-mine')) main.insertAdjacentHTML('beforeend', homeworkHtml.html);
}
/** 等待室下方的練功坊清單（回家作業下面；同一位同學 30 秒內不重抓）。 */
let workshopListHtml = { who: '', at: 0, html: '' };
async function showStudentWorkshop() {
  const who = homeworkOwner();
  if (!who) return;
  if (workshopListHtml.who !== who || Date.now() - workshopListHtml.at > 30_000) {
    const html = await studentWorkshopHtml();
    if (homeworkOwner() !== who) return;
    workshopListHtml = { who, at: Date.now(), html };
  }
  const main = document.querySelector('.waiting-room main');
  if (!main || workshopListHtml.who !== who || !workshopListHtml.html || main.querySelector('.ws-mine')) return;
  // 在回家作業清單之後才呼叫，所以排在它下面
  main.insertAdjacentHTML('beforeend', workshopListHtml.html);
}
function studentWaiting() {
  app.className = 'waiting-room';
  app.innerHTML = `<header>${brand()}${btn('登出', 'logout', 'quiet', 'logout')}</header><main><div class="waiting-graph" aria-hidden="true"><i></i><i></i><i></i><i></i></div><h1>你已入座，<br>等老師開始上課。</h1><p>${esc(user?.name)}・畫面會自動更新。</p></main>`;
  // 先作業、後練功坊（練功坊在回家作業下方）
  void showStudentHomework().finally(() => void showStudentWorkshop());
}
async function loadStudent() {
  const route = currentRoute;
  const result = await api<SessionView | { session: null }>('/student/session');
  // 等回覆期間學生點進了練功坊（或換頁）：不畫課堂、不重連
  if (route !== currentRoute || currentRoute.startsWith('/workshop/')) return;
  if (result.session) {
    view = result as SessionView;
    studentSlide = view.session.slideIndex;
    draft = [];
    // 十字交乘：先依這一次的路由／課堂／場次重設本機狀態，舊路由的「判定中」或判定不會先畫出來
    crossEnsureScope(view);
    renderSession();
  } else studentWaiting();
  connectLive();
  schedulePoll(async () => {
    if (view) await refreshSession();
    else {
      // 用「發出請求時」的路由：等回覆期間換了頁（例如點進練功坊），applyView 就不會畫
      const route = currentRoute,
        version = routeVersion;
      const next = await api<SessionView | { session: null }>('/student/session');
      // 等回覆期間換過頁（即使又回到同一頁）：這份舊回覆不套用
      if (version !== routeVersion) return;
      await applyView(next, route);
    }
  });
}
async function renderRoute() {
  const version = ++routeVersion;
  // 遊戲區開魔王戰確認框與 AI 分析視窗不跟著換頁（避免舊頁面狀態或晚到回應留在新頁面）
  if (document.querySelector('#modal-root [data-testid="game-raid-confirm"], #modal-root [data-ai-token]')) closeModal();
  currentRoute = location.hash.slice(1) || '/dashboard';
  clearTimeout(poll);
  // 離開作業頁（QR code 連結）：停掉輪詢、中止在途請求，晚到的回覆不會畫回來
  if (!currentRoute.startsWith('/hw/')) leaveStudentSheet();
  // 練功坊：每次換頁就先作廢老師端在途的回覆；離開練功坊再停掉學生作答的倒數
  workshopRouteChanged();
  if (!currentRoute.startsWith('/workshop')) leaveWorkshop();
  else if (!currentRoute.startsWith('/workshop/')) leaveStudentWorkshop();
  // 離開課堂畫面就關閉即時連線；同一堂課切換一般／大屏則沿用。
  const sessionId = /^\/(?:session|screen)\/([\w-]+)/.exec(currentRoute)?.[1];
  if (!(user?.role === 'student' || (sessionId && sessionId === liveKey))) disconnectLive();
  if (!sessionId) clearDanmakuLayer();
  const leaving = user?.role === 'teacher' && view && view.session.id !== sessionId ? view.session.id : '';
  // 只拆這一次離開時的白板與視覺化：等存檔期間老師可能又切回課堂（新的路由工作會建立新的白板）
  const oldBoard = board,
    oldViz = viz,
    oldPreview = previewViz;
  oldBoard?.commit();
  oldBoard?.setTool('cursor'); // 等存檔期間舊白板不再接受書寫（拆掉時才不會漏掉新的一筆）
  await oldBoard?.flush().catch((e) => toast(e.message, true));
  // 老師離開這一堂課（不是切一般／大屏）：等這一堂的白板筆跡真的存到再換畫面，免得接著關掉分頁就遺失
  if (leaving && !(await inkSettled(10_000, leaving))) toast('有白板筆跡還沒存到伺服器，請先不要關掉這個分頁；網路恢復後回到課堂再畫一筆就會重新存檔。', true);
  // 等待期間又換了路由：交給新的路由工作，這裡什麼都不動
  if (version !== routeVersion) return;
  oldBoard?.destroy();
  if (board === oldBoard) board = null;
  oldViz?.destroy();
  if (viz === oldViz) viz = null;
  oldPreview?.destroy();
  if (previewViz === oldPreview) previewViz = null;
  if (currentRoute.startsWith('/hw/')) {
    // 學生掃作業卷 QR code：不用登入
    disconnectLive();
    await renderStudentSheet(app, currentRoute).catch((e) => {
      app.className = 'hw-student';
      app.innerHTML = `<main class="hw-main"><section class="panel"><h2>打不開這份作業</h2><p>${esc((e as Error).message)}</p></section></main>`;
    });
    return;
  }
  if (!user) {
    landing(currentRoute.startsWith('/student') ? 'student' : 'teacher');
    return;
  }
  try {
    if (user.role === 'student') {
      // 練功坊作答：關掉課堂的即時連線與輪詢（課堂推送不蓋過作答畫面）
      if (currentRoute.startsWith('/workshop/')) {
        disconnectLive();
        await renderStudentWorkshop(app, currentRoute);
        return;
      }
      leaveStudentWorkshop();
      // 從練功坊回來：清單重抓（狀態、分數可能剛變）
      workshopListHtml.at = 0;
      await loadStudent();
      return;
    }
    if (currentRoute.startsWith('/session/') || currentRoute.startsWith('/screen/')) {
      let loaded = await api<SessionView>(`/sessions/${currentRoute.split('/')[2]}`);
      if (version !== routeVersion) return;
      // 讀取期間已經收到這一堂更新的畫面（推送、換頁回應）：用比較新的那一份
      const known = slideServers.get(loaded.session.id);
      if (known && known.rev > loaded.session.revision) loaded = known.view;
      // 一般／大屏切換、重新進入：還在送的換頁與還沒存好的白板筆跡要接著用
      syncPendingSlide(loaded);
      keepLocalInk(loaded);
      view = loaded;
      renderSession();
      connectLive();
      schedulePoll(refreshSession);
      return;
    }
    view = null;
    if (currentRoute.startsWith('/games/cross-duel')) {
      // 十字交乘雙人大屏對戰：純前端
      renderCrossDuel(app, currentRoute);
      return;
    }
    if (currentRoute.startsWith('/games/cross')) {
      // 十字交乘大板：純前端，不必讀課程資料
      renderCrossBoard(app, currentRoute);
      return;
    }
    const drawCurrentRoute = async () => {
      if (currentRoute === '/games') await renderGames();
      else if (currentRoute === '/classes') renderClasses();
      else if (currentRoute === '/records') renderRecords();
      else if (currentRoute === '/learning') await renderLearning();
      else if (currentRoute === '/homework') await renderHomeworkList();
      else if (currentRoute === '/workshop' || currentRoute.startsWith('/workshop/')) await renderWorkshop(currentRoute);
      else if (currentRoute.startsWith('/homework/')) await renderHomeworkDetail(currentRoute.split('/')[2]);
      else if (currentRoute === '/settings') await renderSettings();
      else if (currentRoute === '/generate') renderGenerate();
      else if (currentRoute.startsWith('/lesson/')) {
        const lid = currentRoute.split('/')[2];
        try {
          const { lesson } = await api<{ lesson: Lesson }>(`/lessons/${lid}`);
          if (version !== routeVersion) return;
          editLesson(lesson);
        } catch (err) {
          if (version !== routeVersion) return;
          toast((err as Error).message, true);
          return navigate('/dashboard');
        }
      } else renderDashboard();
    };

    const hadCache = !!dashboard && dashboardOwner === (user?.id || '');
    const prevDigest = dashboardDigest;
    if (hadCache) {
      await drawCurrentRoute();
      if (!currentRoute.startsWith('/lesson/')) {
        void loadDashboard(() => version === routeVersion, true)
          .then(async (fresh) => {
            if (!fresh || version !== routeVersion || dashboardDigest === prevDigest) return;
            if (currentRoute === '/games') renderGamesStage(true);
            else if (currentRoute === '/dashboard' || currentRoute === '/') {
              renderActiveSessions();
              renderCourseList();
            } else if (['/classes', '/records'].includes(currentRoute)) await drawCurrentRoute();
          })
          .catch(() => {});
      }
      return;
    }

    const loaded =
      (await loadDashboard(() => version === routeVersion)) ||
      (version === routeVersion && user?.role === 'teacher' ? await loadDashboard(() => version === routeVersion, true) : null);
    if (!loaded || version !== routeVersion) return;
    await drawCurrentRoute();
  } catch (e) {
    toast((e as Error).message, true);
    if (!app.innerHTML) app.innerHTML = '<p>讀取失敗，請重新整理。</p>';
  }
}

/* ───────────── 學生作答 ───────────── */
async function buildValue(a: Activity): Promise<unknown> {
  if (a.type === 'manipulate') {
    const vars = viz?.vars() || {};
    const keys = a.record?.length ? a.record : Object.keys(vars).filter((k) => k !== 'step');
    return { vars: Object.fromEntries(keys.filter((k) => k in vars).map((k) => [k, vars[k]])) };
  }
  if (a.type === 'canvas') {
    const sk = sketches.get(a.id);
    if (!sketchHasContent(sk)) throw new Error('請先在畫布上作答或拍照。');
    let imageId: string | undefined;
    if (sk!.strokes.length || sk!.photo) {
      const status = document.querySelector('#answer-status');
      if (status) status.textContent = '正在上傳作答圖片…';
      const dataUrl = await renderSketch(sk!, a.canvas);
      imageId = (await api<{ imageId: string }>(`/sessions/${view!.session.id}/images`, 'POST', { dataUrl })).imageId;
    }
    return { ...(sk!.text.trim() ? { text: sk!.text.trim() } : {}), ...(imageId ? { imageId } : {}), source: sk!.photo ? 'photo' : 'draw' };
  }
  if (a.type === 'numeric' && a.items) {
    const values = a.items.map((_, i) => (Array.isArray(draft) ? String((draft as string[])[i] ?? '') : '').replace(/−/g, '-').trim());
    if (values.some((v) => !v)) throw new Error(`請完成全部 ${a.items.length} 小題。`);
    return values;
  }
  if (a.type === 'numeric' && typeof draft === 'string') return draft.replace(/−/g, '-');
  if (a.type === 'make') {
    const r = makeCheck(typeof draft === 'string' ? draft : '', a.cards || [], a.target || '0');
    if (!r.complete || r.error) throw new Error(r.error || '算式還沒完成：每張卡都要用到。');
  }
  return draft;
}
async function submitAnswer(value?: unknown) {
  if (!view || user?.role !== 'student') return;
  const a = view.lesson.slides[view.session.slideIndex].activity;
  if (!a) return;
  if (!view.session.activityOpen || view.session.ended) {
    toast('請等待老師開放作答。', true);
    return;
  }
  if (timeUp()) {
    toast('時間到，作答已鎖定。', true);
    return renderSession();
  }
  if (value === undefined) value = await buildValue(a);
  if ((Array.isArray(value) && !value.length) || (typeof value === 'string' && !value.trim())) {
    toast('先作答，再送出。', true);
    return;
  }
  const key = `${pendingPrefix}${user.id}.${view.session.id}.${a.id}`;
  const payload = { submissionId: crypto.randomUUID(), activityId: a.id, value };
  try {
    localStorage.setItem(key, JSON.stringify({ sessionId: view.session.id, ...payload }));
  } catch {}
  const status = document.querySelector('#answer-status');
  if (status) status.textContent = '正在儲存…';
  try {
    await api(`/sessions/${view.session.id}/answers`, 'POST', payload);
    localStorage.removeItem(key);
    editing = false;
    view = await api(`/sessions/${view.session.id}`);
    renderSession();
    toast('已送出');
  } catch (e) {
    const code = (e as { status?: number }).status;
    if (code && code < 500) {
      localStorage.removeItem(key);
      toast((e as Error).message, true);
    } else {
      if (status) status.textContent = '待送出：恢復連線後會自動重試。';
      toast('答案已暫存，等待連線。');
    }
  }
}
async function retryPending() {
  if (user?.role !== 'student') return;
  for (const key of Object.keys(localStorage).filter((k) => k.startsWith(`${pendingPrefix}${user!.id}.`))) {
    try {
      const p = JSON.parse(localStorage.getItem(key)!);
      await api(`/sessions/${p.sessionId}/answers`, 'POST', p);
      localStorage.removeItem(key);
      toast('暫存的答案已送達');
      if (view?.session.id === p.sessionId) {
        view = await api(`/sessions/${p.sessionId}`);
        renderSession();
      }
    } catch (e) {
      const status = (e as { status?: number }).status;
      if (status && status < 500) {
        localStorage.removeItem(key);
        toast('暫存答案未被接受：' + (e as Error).message, true);
      }
    }
  }
}
async function startSketch(a: Activity, photo?: File) {
  let state = sketches.get(a.id) || emptySketch();
  if (photo) {
    const p = await compressPhoto(photo);
    state = { ...state, photo: p.dataUrl, width: p.width, height: p.height, strokes: [] };
  }
  const result = await openSketch({
    title: TYPE_LABEL[a.type],
    prompt: a.prompt,
    kind: a.canvas,
    allowPhoto: a.allowPhoto !== false,
    state,
    criteria: a.rubric?.criteria.map((c) => c.label),
  });
  if (result) {
    sketches.set(a.id, result);
    if (sketchHasContent(result) && (result.strokes.length || result.photo))
      sketchPreview.set(a.id, await renderSketch(result, a.canvas));
    else sketchPreview.delete(a.id);
  }
  // 畫布開著時老師換了頁：關掉後用最新的畫面重畫（草稿留在 sketches）
  if (renderStale && !document.querySelector('.modal')) {
    renderStale = false;
    if (view) return renderSession();
  }
  if (!result) return;
  const host = document.querySelector('#student-answer');
  if (host) host.innerHTML = answerForm(a);
}

/* ───────────── AI ───────────── */
async function analyze(
  task: 'lesson-review' | 'response-summary' | 'session-summary',
  lessonId?: string,
  extra?: { statsOnly?: boolean; confirmedTexts?: string[]; confirmToken?: string; skipPreview?: boolean },
) {
  const rv = routeVersion,
    owner = user?.id || '',
    sid = view?.session.id || '',
    actId = task === 'response-summary' ? view?.lesson.slides[view.session.slideIndex]?.activity?.id || '' : '';
  const reuse = extra && document.querySelector<HTMLElement>('#modal-root .modal[data-ai-token]');
  let token: number;
  if (reuse) {
    token = ++aiModalToken;
    reuse.dataset.aiToken = String(token);
    reuse.dataset.aiTask = task;
    reuse.dataset.aiActivity = actId;
    const b = reuse.querySelector<HTMLElement>('.modal-body');
    if (b) b.innerHTML = `<div class="ai-loading">${icon('spark')}正在分析…</div>`;
  } else {
    modal('AI 教學助手', `<div class="ai-loading">${icon('spark')}正在分析…</div>`);
    token = aiModalToken;
    const dlg = document.querySelector<HTMLElement>('#modal-root .modal');
    if (dlg) {
      dlg.dataset.aiToken = String(token);
      dlg.dataset.aiTask = task;
      dlg.dataset.aiActivity = actId;
    }
  }
  const stillValid = () => {
    if (token !== aiModalToken || rv !== routeVersion || owner !== (user?.id || '')) return false;
    if (task !== 'lesson-review' && (view?.session.id || '') !== sid) return false;
    if (task === 'response-summary' && (view?.lesson.slides[view.session.slideIndex]?.activity?.id || '') !== actId) return false;
    return !!document.querySelector(`#modal-root .modal[data-ai-token="${token}"]`);
  };
  const patchAiModal = (title: string, bodyHtml: string, wide = false) => {
    const cur = document.querySelector<HTMLElement>(`#modal-root .modal[data-ai-token="${token}"]`);
    if (!cur) return;
    cur.classList.toggle('wide', wide);
    const h = cur.querySelector<HTMLElement>('#modal-title');
    if (h) h.textContent = title;
    const b = cur.querySelector<HTMLElement>('.modal-body');
    if (b) b.innerHTML = bodyHtml;
  };
  try {
    const payload: Record<string, unknown> = {
      task,
      lessonId,
      sessionId: sid || undefined,
      ...(task === 'response-summary' ? { activityId: actId || undefined } : {}),
      ...(task === 'session-summary' && !extra?.skipPreview && !extra?.confirmedTexts ? { preview: true } : {}),
      ...(extra?.statsOnly ? { statsOnly: true } : {}),
      ...(extra?.confirmedTexts ? { confirmedTexts: extra.confirmedTexts, confirmToken: extra.confirmToken } : {}),
    };
    const result = await api<{ mode: string; text?: string; preview?: string[]; confirmToken?: string; truncated?: boolean }>('/ai', 'POST', payload);
    if (!stillValid()) return;
    if (result.mode === 'confirm' && Array.isArray(result.preview)) {
      const joined = result.preview.join('\n');
      const confirmToken = result.confirmToken || '';
      patchAiModal(
        'AI 送出前個資確認',
        `<p>${esc(result.text || '請先確認以下文字已無學生姓名或個資後再送交 AI。')}</p><textarea id="ai-confirm-texts" rows="10" style="width:100%;font-family:inherit;line-height:1.5">${esc(joined)}</textarea><div class="form-actions" style="margin-top:12px"><button type="button" class="btn secondary" id="ai-send-stats">僅用匿名統計分析</button><button type="button" class="btn primary" id="ai-send-confirmed">確認已去個資，送交 AI 分析</button></div>`,
        true,
      );
      document.querySelector('#ai-send-stats')?.addEventListener('click', () => {
        void analyze(task, lessonId, { statsOnly: true, skipPreview: true });
      });
      document.querySelector('#ai-send-confirmed')?.addEventListener('click', () => {
        const raw = (document.querySelector<HTMLTextAreaElement>('#ai-confirm-texts')?.value || '')
          .split(/\r?\n/)
          .map((x) => x.trim())
          .filter(Boolean);
        void analyze(task, lessonId, { confirmedTexts: raw, confirmToken, skipPreview: true });
      });
      return;
    }
    patchAiModal(
      'AI 教學助手',
      `${tag(result.mode === 'mock' ? '模擬分析・未呼叫 AI' : 'AI 分析草稿')}${result.truncated ? ` ${tag('資料已依上限截斷', 'warn')}` : ''}<div class="ai-output">${esc(result.text || '')}</div><p class="muted small-text">請以教材與學生原始作答為依據，覆核後再採用。</p>`,
      true,
    );
  } catch (e) {
    if (!stillValid()) return;
    patchAiModal('AI 暫時無法使用', `<p>${esc((e as Error).message)}</p><p class="muted">其他課堂功能不受影響。</p>`);
  }
}
async function chooseFile(handler: (data: any) => Promise<void>, maxBytes = 1_048_000) {
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = '.json,application/json';
  input.addEventListener('change', async () => {
    const file = input.files?.[0];
    if (!file) return;
    try {
      if (file.size > maxBytes) throw new Error(`檔案超過 ${Math.ceil(maxBytes / 1048576)} MB 限制。`);
      await handler(JSON.parse(await file.text()));
    } catch (e) {
      toast((e as Error).message, true);
    }
  });
  input.click();
}
async function showJoinInfo(code: string, still?: () => boolean) {
  const rv = routeVersion,
    owner = user?.id || '';
  const url = new URL(location.href);
  url.hash = '/student';
  url.search = '';
  url.searchParams.set('class', code);
  const qr = await QRCode.toDataURL(url.href, { width: 260, margin: 2, errorCorrectionLevel: 'M', color: { dark: '#1f2a56ff', light: '#ffffffff' } });
  if (rv !== routeVersion || owner !== (user?.id || '') || (still && !still())) return;
  modal(
    '學生加入課堂',
    `<div class="join-qr"><img src="${qr}" width="260" height="260" alt="學生入口 QR Code" data-testid="join-qr"></div><label>班級代碼<code class="class-code">${esc(code)}</code></label><label>學生入口<input readonly value="${esc(url.href)}" aria-label="學生入口連結"></label>${btn('複製連結', 'copy-student', 'primary full', 'arrow', `data-code="${esc(code)}"`)}<p class="muted small-text">${['127.0.0.1', 'localhost'].includes(location.hostname) ? '目前是本機網址，其他裝置連不到；部署後的 QR Code 才能讓學生掃描。' : '個人識別碼請個別發給學生，不要投影完整名冊。'}</p>`,
  );
}

/* ───────────── 事件 ───────────── */
async function action(el: HTMLElement) {
  const act = el.dataset.action,
    id = el.dataset.id;
  if (/^(hw|learn)-/.test(act || '') && (await homeworkAction(el))) return;
  if (act?.startsWith('ws-') && (await workshopAction(el))) return;
  if (act?.startsWith('xl-') && (await crossAction(act, el))) return;
  switch (act) {
    case 'game-raid': {
      // 遊戲區的魔王戰：選班級（難度、時間）→ 伺服器一次完成開課、翻到魔王戰頁、開戰
      // 已經離開遊戲區（新頁面還在載入、舊卡片還在畫面上）：不動作
      if (currentRoute !== '/games') return;
      const card = el.closest('article');
      const pick = (sel: string) => card?.querySelector<HTMLSelectElement>(sel)?.value;
      const classId = pick('[data-raid-class]');
      if (!classId) return toast('請先選班級', true);
      const opts = {
        lessonId: el.dataset.lesson!,
        classId,
        difficulty: pick('[data-raid-difficulty]') || 'normal',
        seconds: Number(pick('[data-raid-seconds]') || 300),
        pick: ++raidPick,
        className: dashboard?.classes.find((c) => c.id === classId)?.name || '',
        unit: el.dataset.unit || '',
      };
      prefs.set('raidDifficulty', opts.difficulty);
      prefs.set('raidSeconds', opts.seconds);
      prefs.set('raidClass', classId);
      const rv = routeVersion;
      let plan: RaidGamePlan;
      try {
        plan = (await api<{ plan: RaidGamePlan }>('/games/raid', 'POST', { ...raidBody(opts), dryRun: true })).plan;
      } catch (e) {
        return raidGameError(e, rv, opts);
      }
      return confirmRaidGame(opts, plan, rv);
    }
    case 'game-raid-ok': {
      closeModal();
      const { token, ...opts } = JSON.parse(el.dataset.opts!) as RaidGameOpts & { token: string };
      return startRaidGame(opts, token, Number(el.dataset.rv));
    }
    case 'hw-plan-session':
      if (view) await openPlan(view.session.classId, view.session.lessonId);
      return;
    case 'hw-plan-row':
      await openPlan(el.dataset.class!, el.dataset.lesson!);
      return;
    case 'close-modal':
      return closeModal();
    case 'login-tab':
      return landing(el.dataset.role);
    case 'logout':
      // 老師：白板筆跡要真的存到伺服器才登出（登出後重試會被拒絕）
      if (user?.role === 'teacher') {
        await board?.flush();
        // 已經按下的換頁先送完（登出後就送不出去了）
        while (slideSending) await slideSending;
        if (el.dataset.force) {
          inkQueue.clear();
          closeModal();
        } else if (!(await inkSettled(10_000)))
          return modal(
            '白板筆跡還沒存到伺服器',
            `<p>有白板筆跡還沒存到伺服器（網路不穩，或課堂已經刪除）。現在登出，這些筆跡會遺失。</p><p>建議先確認網路，回到課堂再畫一筆讓它重新存檔。</p>${btn('仍要登出', 'logout', 'danger-fill', 'logout', 'data-force="1"')}`,
          );
      }
      // 先作廢作業頁與作業清單：登出請求還在等回覆時，晚到的作業回覆也不會畫出來
      clearStudentHomework();
      disconnectLive();
      await board?.flush();
      await api('/logout', 'POST', {});
      for (const key of Object.keys(localStorage).filter((k) => k.startsWith(pendingPrefix))) localStorage.removeItem(key);
      user = null;
      invalidateDashboard(true);
      clearStudentHomework();
      view = null;
      newAssetEpoch();
      sketches.clear();
      sketchPreview.clear();
      return navigate('/dashboard');
    case 'dashboard':
      return navigate('/dashboard');
    case 'course-grade': {
      const g = el.dataset.grade || 'root';
      prefs.set('courseGrade', g);
      prefs.set('courseUnit', 'all');
      courseSearch = '';
      const searchEl = document.querySelector<HTMLInputElement>('#course-search');
      if (searchEl) searchEl.value = '';
      renderCourseList();
      return;
    }
    case 'course-unit': {
      prefs.set('courseUnit', el.dataset.unit || 'all');
      courseSearch = '';
      const searchEl = document.querySelector<HTMLInputElement>('#course-search');
      if (searchEl) searchEl.value = '';
      renderCourseList();
      return;
    }
    case 'game-cat': {
      const cat = el.dataset.cat;
      gameCategory = cat === 'raid' || cat === 'cross' ? cat : 'root';
      if (gameCategory !== 'raid') {
        raidPick++;
        if (document.querySelector('#modal-root [data-testid="game-raid-confirm"]')) closeModal();
      }
      renderGamesStage();
      return;
    }
    case 'game-raid-grade':
      gameRaidGrade = el.dataset.grade || 'all';
      renderGamesStage();
      return;
    case 'go-generate':
      return navigate('/generate');
    case 'edit':
      return navigate(`/lesson/${id}`);
    case 'new-lesson': {
      const l = NEW_LESSON();
      await api(`/lessons/${l.id}`, 'PUT', { lesson: l });
      invalidateDashboard();
      return navigate(`/lesson/${l.id}`);
    }
    case 'preview-lesson': {
      try {
        const l = JSON.parse(document.querySelector<HTMLTextAreaElement>('#lesson-json')!.value) as Lesson;
        const select = document.querySelector<HTMLSelectElement>('#preview-slide')!;
        const i = Math.min(Number(select.value) || 0, l.slides.length - 1);
        select.innerHTML = l.slides.map((s, k) => `<option value="${k}" ${k === i ? 'selected' : ''}>${k + 1}. ${esc(plain(s.title))}</option>`).join('');
        previewSlide(l, i);
      } catch (e) {
        toast(`JSON 格式錯誤：${(e as Error).message}`, true);
      }
      return;
    }
    case 'save-lesson': {
      const l = JSON.parse(document.querySelector<HTMLTextAreaElement>('#lesson-json')!.value);
      l.title = document.querySelector<HTMLInputElement>('#lesson-title')!.value;
      const saved = await api<{ lesson: Lesson }>(`/lessons/${l.id}`, 'PUT', { lesson: l });
      invalidateDashboard();
      toast('教材已儲存');
      await loadDashboard(undefined, true);
      if (!currentRoute.endsWith(saved.lesson.id)) return navigate(`/lesson/${saved.lesson.id}`);
      return editLesson(saved.lesson);
    }
    case 'import':
      return chooseFile(async (lesson) => {
        if (!lesson.slides) throw new Error('這不是課程 JSON。');
        lesson.id = `lesson-${crypto.randomUUID().slice(0, 8)}`;
        await api(`/lessons/${lesson.id}`, 'PUT', { lesson });
        invalidateDashboard();
        toast('已匯入為新的課程');
        navigate('/dashboard');
      });
    case 'export-lesson': {
      if (!id) return;
      const { lesson } = await api<{ lesson: Lesson }>(`/lessons/${id}`);
      download(`${lesson.id}.json`, JSON.stringify(lesson, null, 2));
      return;
    }
    case 'review-lesson':
      return analyze('lesson-review', id);
    case 'start':
      if (!dashboard!.classes.length)
        return modal('先建立班級', `<p>建立班級並發下個人識別碼後，就可以開始上課。</p>${btn('建立班級', 'new-class', 'primary', 'users')}`);
      return modal(
        '開始上課',
        `<form id="start-form" data-lesson="${esc(id)}"><label>授課班級<select name="classId">${dashboard!.classes.map((c) => `<option value="${esc(c.id)}">${esc(c.name)}・${esc(c.code)}</option>`).join('')}</select></label><button class="btn primary full" type="submit">${icon('play')}<span>開始上課</span></button></form>`,
      );
    case 'resume':
      return navigate(`/session/${id}`);
    case 'new-class':
      return modal(
        '建立班級',
        `<form id="class-form"><label>班級名稱<input name="name" required maxlength="60" placeholder="例如：809"></label><label>學生人數<input name="seats" type="number" min="1" max="60" value="30" required></label><p class="muted small-text">建立後會下載各座號的隨機識別碼，請個別發給學生。</p><button type="submit" class="btn primary full">建立班級</button></form>`,
      );
    case 'reset-code':
      return modal(
        '重發個人識別碼',
        `<p>舊識別碼與該座號目前的登入會失效。</p><label>座號<input id="reset-seat" type="number" min="1" max="${el.dataset.seats}" value="1" inputmode="numeric"></label>${btn('確認重發', 'confirm-reset', 'primary', 'shield', `data-id="${id}"`)}`,
      );
    case 'confirm-reset': {
      const seat = Number(document.querySelector<HTMLInputElement>('#reset-seat')!.value);
      const result = await api(`/classes/${id}/credentials`, 'POST', { seat });
      return modal('新的識別碼', `<p>${seat} 號的新識別碼只顯示這一次：</p><code class="class-code">${esc(result.credential.code)}</code>`);
    }
    case 'delete-class': {
      const c = dashboard?.classes.find((x) => x.id === id);
      if (!c) return;
      const n = dashboard!.sessions.filter((s) => s.classId === id).length;
      return modal(
        `刪除「${esc(c.name)}」？`,
        `<p>${n ? `這個班級有 <strong>${n} 堂課堂紀錄</strong>，作答、批改、作答照片和學習紀錄會一起刪除，無法復原。請先到「課堂紀錄」下載備份。` : '班級、學生登入與學習紀錄會刪除，無法復原。'}</p><p>請輸入班級代碼 <strong>${esc(c.code)}</strong> 確認刪除。</p><label>班級代碼<input id="delete-class-code" autocomplete="off" spellcheck="false" data-testid="delete-class-code"></label>${btn('確認刪除', 'confirm-delete-class', 'danger-fill', 'trash', `data-id="${esc(id!)}" data-code="${esc(c.code)}" data-records="${n}"`)}`,
      );
    }
    case 'confirm-delete-class': {
      const typed = document.querySelector<HTMLInputElement>('#delete-class-code')!.value.trim().toUpperCase();
      if (typed !== el.dataset.code!.toUpperCase()) return toast('班級代碼不正確', true);
      await api(`/classes/${id}`, 'DELETE', Number(el.dataset.records) ? { withRecords: true } : undefined);
      invalidateDashboard();
      closeModal();
      await loadDashboard(undefined, true);
      await renderRoute();
      return toast('班級已刪除');
    }
    case 'join-code':
      return showJoinInfo(el.dataset.code!);
    case 'copy-student': {
      const url = new URL(location.href);
      url.hash = '/student';
      url.search = '';
      url.searchParams.set('class', el.dataset.code!);
      try {
        await navigator.clipboard.writeText(url.href);
        toast('學生入口已複製');
      } catch {
        toast('無法存取剪貼簿，請手動複製連結。', true);
      }
      return;
    }
    case 'backup': {
      while (slideSending) await slideSending; // 已經按下的換頁先送完，備份才是老師看到的頁
      const notes: string[] = [];
      if (!(await inkSettled(10_000))) notes.push('有白板筆跡還沒存到伺服器，這份備份不含那些筆跡。');
      for (const f of slideFailures.values())
        notes.push(`有一堂課最後的換頁（第 ${f.wanted + 1} 頁）沒有送到伺服器，備份裡是${f.confirmed === null ? '伺服器上的頁' : `第 ${f.confirmed + 1} 頁`}。`);
      const b = await api('/backup');
      download('classroom-backup.json', JSON.stringify(b, null, 2));
      if (notes.length) return toast(`備份已下載，但：${notes.join('')}`, true);
      return toast('備份已下載（含課堂作答與分數，不含回家作業與照片），請妥善保存。');
    }
    case 'restore':
      return modal('還原備份', `<p>匯入會與現有資料合併；建議先下載目前的備份。</p>${btn('選擇備份 JSON', 'restore-file', 'primary', 'upload')}`);
    case 'restore-file':
      return chooseFile(async (backup) => {
        await api('/restore', 'POST', { backup });
        invalidateDashboard();
        forgetSession(); // 還原會沿用課堂 ID、revision 重新計算：之前記下的畫面都不能再用
        closeModal();
        toast('備份已匯入');
        await loadDashboard(undefined, true);
        await renderRoute();
      }, 9 * 1024 * 1024);
    case 'export-session': {
      const r = await fetch(`/api/sessions/${id}/export?format=csv`);
      if (!r.ok) throw new Error('無法匯出資料');
      download(`classroom-${id}.csv`, await r.text(), 'text/csv;charset=utf-8');
      return;
    }
    case 'delete-session':
      return modal('刪除這次課堂？', `<p>作答、批改與作答照片都會刪除。請先確認已備份。</p>${btn('確認刪除', 'confirm-delete', 'danger-fill', 'trash', `data-id="${id}"`)}`);
    case 'confirm-delete':
      await api(`/sessions/${id}`, 'DELETE');
      invalidateDashboard();
      dropInk(id!);
      forgetSession(id!);
      closeModal();
      await loadDashboard(undefined, true);
      await renderRoute();
      return toast('課堂紀錄已刪除');
    case 'play-youtube': {
      // 對話框在 #app 外面，課堂畫面重畫時影片不會中斷
      const yt = el.dataset.yt!,
        start = Number(el.dataset.start) || 0,
        vertical = !!el.dataset.vertical;
      const src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(yt)}?autoplay=1&rel=0&playsinline=1${start ? `&start=${start}` : ''}`;
      const watch = vertical ? `https://www.youtube.com/shorts/${encodeURIComponent(yt)}` : `https://youtu.be/${encodeURIComponent(yt)}${start ? `?t=${start}` : ''}`;
      return modal(
        `🎬 ${esc(el.dataset.title || '影片')}`,
        `<div class="yt-frame ${vertical ? 'vertical' : ''}"><iframe src="${src}" title="${esc(el.dataset.title || 'YouTube 影片')}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" data-testid="youtube-player"></iframe></div><p class="muted small-text">播不出來（學校網路擋 YouTube）時，<a href="${watch}" target="_blank" rel="noopener noreferrer">改在 YouTube 開啟</a>。</p>`,
        vertical ? '' : 'wide',
      );
    }
    case 'play-animation': {
      // 授課中：在投影片區內播放，工具照常可用
      if (view && document.querySelector('#slide-stage')) {
        const t = user?.role === 'teacher' || view.session.followTeacher ? view.session.slideIndex : studentSlide;
        const sl = view.lesson.slides[t];
        if (sl?.animation?.src) {
          await board?.flush().catch((e) => toast(e.message, true));
          figZoom = { slideId: sl.id, index: -1 };
          return renderSession();
        }
      }
      const poster = el.dataset.poster ? ` poster="${esc(assetUrl(el.dataset.poster))}"` : '';
      return modal(
        `🎬 ${esc(el.dataset.caption || '動畫')}`,
        `<video class="anim-player" src="${esc(assetUrl(el.dataset.src!))}"${poster} controls autoplay muted playsinline preload="auto" data-testid="animation-player"></video>`,
        'wide',
      );
    }
    case 'close-figure':
      await board?.flush().catch((e) => toast(e.message, true));
      figZoom = null;
      return renderSession();
    case 'zoom-figure':
      // 授課中：在投影片區內放大，工具照常可用；課程編輯預覽：沿用對話框
      if (view && document.querySelector('#slide-stage') && el.dataset.index) {
        const t = user?.role === 'teacher' || view.session.followTeacher ? view.session.slideIndex : studentSlide;
        const sl = view.lesson.slides[t];
        if (sl) {
          await board?.flush().catch((e) => toast(e.message, true));
          figZoom = { slideId: sl.id, index: Number(el.dataset.index) };
          return renderSession();
        }
      }
      return modal(
        '課本截圖',
        `<img class="figure-zoom" src="${esc(assetUrl(el.dataset.src!))}" alt="${esc(el.dataset.alt || '')}">`,
        'wide',
      );
    case 'prune-photos': {
      const days = Number((document.querySelector('#prune-days') as HTMLSelectElement | null)?.value || 90);
      return modal(
        `清除 ${days} 天前的作答照片？`,
        `<p>照片刪除後無法復原（備份也不含照片）。課堂紀錄裡的辨識稿、批改分數與圈記號都會保留。</p>${btn('確認清除', 'confirm-prune', 'danger-fill', 'trash', `data-days="${days}"`)}`,
      );
    }
    case 'confirm-prune': {
      const r = await api<{ removed: number }>('/settings/prune-photos', 'POST', { days: Number(el.dataset.days) });
      closeModal();
      toast(`已清除 ${r.removed} 張照片`);
      return renderSettings();
    }
    case 'test-ai': {
      const out = document.querySelector('#ai-test-result');
      if (out) out.textContent = '測試中…（約 2–10 秒）';
      const r = await api<{ ok: boolean; ms: number; model: string; reply?: string; error?: string }>('/settings/ai/test', 'POST', {});
      if (out) {
        out.className = `small-text ${r.ok ? 'ok-text' : 'warn-text'}`;
        out.textContent = r.ok ? `✓ 連線正常：${r.model} 回覆「${r.reply}」，耗時 ${(r.ms / 1000).toFixed(1)} 秒` : `✗ 連線失敗：${r.error}`;
      }
      return;
    }
    case 'clear-ai':
      await api('/settings/ai', 'DELETE');
      config.aiConfigured = false;
      toast('已移除 API key');
      return renderSettings();
  }
  if (!view) return;
  const s = view.session,
    a = view.lesson.slides[s.slideIndex]?.activity;
  switch (act) {
    case 'screen':
      await board?.flush();
      return navigate(`/${screenMode() ? 'session' : 'screen'}/${s.id}`);
    case 'fullscreen':
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
      } catch {
        toast('這個瀏覽器不支援全螢幕，可用「加入主畫面」開啟。');
      }
      return;
    case 'student-tab':
      studentTab = el.dataset.tab as 'slide' | 'answer';
      app.classList.toggle('show-panel', studentTab === 'answer');
      document.querySelectorAll('.phone-tabs button').forEach((b) => b.classList.toggle('selected', (b as HTMLElement).dataset.tab === studentTab));
      return;
    case 'tool':
      currentTool = el.dataset.tool as Tool;
      board?.setTool(currentTool);
      document.querySelectorAll('[data-action="tool"]').forEach((b) => {
        b.classList.toggle('selected', (b as HTMLElement).dataset.tool === currentTool);
        b.setAttribute('aria-pressed', String((b as HTMLElement).dataset.tool === currentTool));
      });
      return;
    case 'undo':
      return board?.undo();
    case 'clear-board':
      return modal('清空這頁的筆跡？', `<p>只清空目前這一頁，仍可按「復原」。</p>${btn('清空', 'confirm-clear', 'danger-fill', 'trash')}`);
    case 'confirm-clear':
      board?.clear();
      return closeModal();
    case 'prev-slide':
    case 'next-slide':
    case 'go-slide': {
      const current = user!.role === 'teacher' || s.followTeacher ? s.slideIndex : studentSlide;
      const index = act === 'go-slide' ? Number(el.dataset.index) : current + (act === 'next-slide' ? 1 : -1);
      if (index < 0 || index >= view.lesson.slides.length) return;
      if (user!.role === 'teacher') return teacherMoveSlide(index);
      if (!s.followTeacher && index <= reachedOf(s) && !view.lesson.slides[index]?.pending) {
        studentSlide = index;
        draft = [];
        renderSession();
      }
      return;
    }
    case 'toggle-activity':
      return control('activity', s.activityOpen ? { value: false } : { value: true, seconds: prefs.get('activitySeconds', 60) });
    case 'extend-time':
      await control('extend', { seconds: Number(el.dataset.seconds) });
      return toast(`已延長 ${Number(el.dataset.seconds) >= 60 ? `${Number(el.dataset.seconds) / 60} 分鐘` : `${el.dataset.seconds} 秒`}`);
    case 'practice-start': {
      await control('practice-start', { includeUnanswered: practiceWithUnanswered });
      return toast(`已把原題再派給 ${view.practice?.entries.length ?? 0} 位同學`);
    }
    case 'practice-end':
      return control('practice-end');
    case 'raid-start': {
      const difficulty = (document.querySelector<HTMLSelectElement>('#raid-difficulty')?.value || prefs.get('raidDifficulty', 'normal')) as string;
      const seconds = Number(document.querySelector<HTMLSelectElement>('#raid-seconds')?.value || prefs.get('raidSeconds', 300));
      prefs.set('raidDifficulty', difficulty);
      prefs.set('raidSeconds', seconds);
      return control('raid-start', { difficulty, seconds });
    }
    case 'raid-end':
    case 'raid-close':
      return control(act);
    case 'duel-start': {
      const seconds = Number(document.querySelector<HTMLSelectElement>('#duel-seconds')?.value || prefs.get('duelSeconds', 480));
      prefs.set('duelSeconds', seconds);
      return control('duel-start', { seconds });
    }
    case 'duel-end':
    case 'duel-close':
      return control(act);
    case 'duel-next':
    case 'duel-rule':
    case 'duel-blank':
    case 'duel-tile':
    case 'duel-back':
    case 'duel-submit':
      return duelAct(act, el);
    case 'raid-role':
    case 'raid-goal':
    case 'raid-draw':
    case 'raid-skip':
    case 'raid-answer':
      return raidAct(act, el);
    case 'raid-pick': {
      // 分析題「判斷＋理由」：先選兩段，再按送出（只改本機的選擇，不送伺服器）
      const q = view?.raid?.mine?.question;
      if (!q || raidBusy(view!.raid!)) return;
      if (raidLocal.pick.q !== q.id) raidLocal.pick = { q: q.id };
      raidLocal.pick[el.dataset.part === 'r' ? 'r' : 'a'] = Number(el.dataset.choice);
      return refreshRaid();
    }
    case 'quiz-class':
      quizBoardOpen = true;
      return control('quiz-class', { seconds: quizClassSeconds(), ...(unitScope() ? { unit: true } : {}) });
    case 'quiz-review':
      quizBoardOpen = true;
      return control('quiz-review', { seconds: 600 });
    case 'quiz-spaced':
      quizBoardOpen = true;
      return control('quiz-spaced', { seconds: 180 });
    case 'pk-lobby':
      return control('pk-lobby', unitScope() ? { unit: true } : {});
    case 'quiz-end':
    case 'quiz-close':
    case 'pk-random':
    case 'pk-level':
    case 'pk-draw':
    case 'pk-bot':
      return control(act);
    case 'pk-buzz':
      return control('pk-buzz', { value: !s.pkLobby?.buzz });
    case 'pk-remove':
      return control('pk-remove', { index: Number(el.dataset.index) });
    case 'pk-pick':
      return control('pk-pick', { seat: Number(el.dataset.seat) });
    case 'pk-start':
    case 'pk-again':
      quizBoardOpen = true;
      return control(act, { seconds: pkSeconds() });
    case 'quiz-board':
      quizBoardOpen = !quizBoardOpen;
      return refreshQuiz();
    case 'pk-buzz-in': {
      const r = await api<{ paired: boolean }>(`/sessions/${s.id}/pk-buzz`, 'POST', {});
      toast(r.paired ? '搶到了！準備上場 PK' : '搶到了！等待對手');
      return refreshSession();
    }
    case 'quiz-go':
      quizIndex = Number(el.dataset.q);
      return refreshQuiz();
    case 'quiz-focus': {
      const offset = quizReadOffset();
      prefs.set('quizFocus', !quizFocusOn());
      const card = document.querySelector<HTMLElement>('#student-answer');
      if (card) delete card.dataset.quizKey; // 按鈕文字換了：整張重畫
      refreshQuiz();
      quizSetReadOffset(offset);
      return;
    }
    case 'quiz-choose': {
      const q = view.quiz;
      if (!q || quizPendingFor(q)) return;
      const i = Number(el.dataset.q),
        choice = Number(el.dataset.choice);
      const n = q.questions.length;
      q.mine ||= { answers: Array(n).fill(null), correct: Array(n).fill(null) };
      if (q.run.mode !== 'class' && q.mine.answers[i] !== null) return; // 已經答過（畫面還沒換）
      if (!q.questions[i]) return;
      // 先顯示再同步：送出前就把點的選項標成已選、整排鎖住（只是「我選了這個」，對錯等伺服器）
      const pend = (quizPending = { route: routeVersion, session: s.id, run: q.run.id, slot: q.questions[i].slot, choice });
      refreshQuiz();
      document.querySelectorAll<HTMLButtonElement>('[data-action="quiz-choose"]').forEach((b) => (b.disabled = true));
      try {
        // 送題位（錯題練習每人的題目不同；全班測驗與 PK 題位就是第幾題）
        const r = await api<{ correct?: boolean; answer?: number; explanation?: string; revision: number }>(`/sessions/${s.id}/quiz`, 'POST', { runId: q.run.id, q: q.questions[i].slot, choice });
        if (quizPending === pend) quizPending = null;
        // 已經換畫面、換課堂、換場（例如老師開了新的測驗）：這個回應不套用到別的畫面
        if (pend.route !== routeVersion || view?.session.id !== s.id || (view.quiz && view.quiz.run.id !== q.run.id)) return;
        // 回應晚到、畫面已經是更新的正式狀態（例如另一個分頁改選了別的、推送先到）：以那個為準，不蓋回這次的選擇
        const stale = r.revision < view.session.revision;
        // 比這次作答更舊的畫面（送出前就在路上的推送或輪詢）一律丟掉
        view.session.revision = Math.max(view.session.revision, r.revision);
        // 等回應時畫面可能已經換成較舊的推送：結果寫進「現在的」畫面
        const cur = view.quiz ?? q;
        const k = cur.questions.findIndex((x) => x.slot === q.questions[i].slot);
        if (k < 0) return;
        cur.mine ||= { answers: cur.questions.map(() => null), correct: cur.questions.map(() => null) };
        // 較新的正式狀態裡這題已經不是這次的選擇：這個回應過時了，什麼都不改（不跳題、不顯示對錯）
        if (stale && cur.mine.answers[k] !== choice) return;
        // 推送先到、帶來的就是同一個作答：照樣算成功（跳題、顯示對錯），只是不重寫已確認的資料
        if (!stale) cur.mine.answers[k] = choice;
        if (q.run.mode !== 'class') {
          if (!stale) {
            cur.mine.correct[k] = r.correct ?? null;
            if (cur.mine.answers.every((x) => x !== null)) cur.mine.done ??= 0;
            if (r.answer !== undefined) Object.assign(cur.questions[k], { answer: r.answer, ...(r.explanation ? { explanation: r.explanation } : {}) });
          }
          if (r.correct) playCorrect();
          const x = cur.questions[k];
          // 錯題練習附上正解與解析，看懂再做下一題；PK 只說對錯（節奏快）
          // PK 觀眾：伺服器只收下作答，對錯等 PK 結束才公布
          quizFlash =
            r.correct === undefined
              ? '已作答，PK 結束後公布答案'
              : q.run.mode !== 'pk' && x.answer !== undefined
              ? `<b>${r.correct ? '✓ 答對了！' : '✗ 答錯了'}</b> 正解 ${String.fromCharCode(65 + x.answer)}. ${md(x.options[x.answer])}${x.explanation ? `<small>${md(x.explanation)}</small>` : ''}`
              : r.correct ? '✓ 上一題答對！' : '✗ 上一題答錯了';
        } else if (i === quizIndex && quizIndex < n - 1 && (cur.mine.conf?.[k] ?? q.mine?.conf?.[i] ?? null) !== null) quizIndex++; // 把握程度還在路上時，推送換掉的畫面沒有它：看點選時的畫面
      } catch (e) {
        // 逾時時伺服器可能其實收到了：重新拿一次正式狀態（已收的作答不會被退回），錯誤訊息照舊由點擊處理顯示
        void refreshSession();
        throw e;
      } finally {
        // 失敗、逾時：拿掉剛才的已選，回到伺服器確認過的選擇（推送若已經帶來確認的作答就照推送），可以再點一次
        if (quizPending === pend) quizPending = null;
        refreshQuiz();
        // 只有比分變（同一題重選、送出失敗）不會重畫：自己把選項解鎖（重畫出來的選項本來就可點；PK 答過的由上面的檢查擋）
        // 現在畫面上有別的請求在送（例如新的一場）：舊請求不解開它的鎖
        if (!(view?.quiz && quizPendingFor(view.quiz))) document.querySelectorAll<HTMLButtonElement>('[data-action="quiz-choose"]').forEach((b) => (b.disabled = false));
      }
      return;
    }
    case 'quiz-conf': {
      const q = view.quiz;
      if (!q) return;
      const i = Number(el.dataset.q),
        conf = Number(el.dataset.conf),
        n = q.questions.length;
      const setConf = (v: QuizView) => {
        v.mine ||= { answers: Array(n).fill(null), correct: Array(n).fill(null) };
        (v.mine.conf ||= Array(n).fill(null))[i] = conf;
      };
      setConf(q);
      // 答案已經選好：選完把握就跳下一題
      if (i === quizIndex && quizIndex < n - 1 && q.mine!.answers[i] !== null) quizIndex++;
      refreshQuiz();
      const r = await api<{ revision: number }>(`/sessions/${s.id}/quiz`, 'POST', { runId: q.run.id, q: q.questions[i].slot, conf });
      view!.session.revision = Math.max(view!.session.revision, r.revision);
      if (view?.quiz && view.quiz !== q && view.quiz.run.id === q.run.id) setConf(view.quiz);
      return refreshQuiz();
    }
    case 'quiz-submit': {
      const q = view.quiz;
      if (!q) return;
      const left = (q.mine?.answers || q.questions.map(() => null)).filter((x) => x === null).length;
      if (left) return modal('確定交卷？', `<p>還有 ${left} 題沒作答，交卷後就不能再改。</p>${btn('確定交卷', 'quiz-submit-confirm', 'primary', 'check', `data-testid="quiz-submit-confirm" data-session="${esc(s.id)}" data-run="${esc(q.run.id)}"`)}`);
      await api(`/sessions/${s.id}/quiz`, 'POST', { runId: q.run.id, submit: true });
      return refreshSession();
    }
    case 'quiz-submit-confirm': {
      closeModal();
      const q = view.quiz;
      if (!q) return;
      // 確認框開著時換了測驗（或課堂）：舊的確認不能交掉新的那一份
      if (el.dataset.session !== view.session.id || el.dataset.run !== q.run.id) return toast('測驗已經換了，請重新確認', true);
      await api(`/sessions/${s.id}/quiz`, 'POST', { runId: q.run.id, submit: true });
      return refreshSession();
    }
    case 'photo-toggle':
      await control('photo', { value: !s.photoOpen });
      return toast(view.session.photoOpen ? '已派發拍照題：學生可以拍課本上的計算過程' : '已收回拍照題');
    case 'danmaku-toggle':
      await control('danmaku', { value: !s.danmakuOpen });
      return toast(view.session.danmakuOpen ? '彈幕已開啟：學生可以送出彈幕' : '彈幕已關閉');
    case 'danmaku-clear':
      return control('danmaku-clear');
    case 'danmaku-bar': {
      danmakuBar = !danmakuBar;
      const root = document.querySelector('#danmaku-root');
      if (root) root.innerHTML = danmakuStudentHtml();
      document.querySelector('.danmaku-btn')?.classList.toggle('selected', danmakuBar);
      if (danmakuBar) document.querySelector<HTMLInputElement>('#danmaku-text')?.focus();
      return;
    }
    case 'danmaku-send': {
      const text = danmakuDraft.trim();
      if (!text) return toast('先輸入文字。', true);
      const r = await api<{ left?: number }>(`/sessions/${s.id}/danmaku`, 'POST', { text, anon: danmakuAnon });
      if (r.left !== undefined && view.danmakuQuota) view.danmakuQuota.left = r.left;
      danmakuDraft = '';
      const root = document.querySelector('#danmaku-root');
      if (root) root.innerHTML = danmakuStudentHtml();
      document.querySelector<HTMLInputElement>('#danmaku-text:not([disabled])')?.focus();
      return toast(r.left === undefined ? '彈幕已送出' : r.left ? `彈幕已送出（這題還能送 ${r.left} 則）` : '彈幕已送出（這題的 3 則用完了）');
    }
    case 'submit-practice': {
      const value = practiceDraft.value.replace(/−/g, '-').trim();
      if (!value) return toast('先作答，再送出。', true);
      const r = await api<{ correct: boolean }>(`/sessions/${s.id}/practice`, 'POST', { round: Number(el.dataset.round), value });
      practiceDraft = { key: '', value: '' };
      if (r.correct) playCorrect();
      view = await api(`/sessions/${s.id}`);
      renderSession();
      return toast(r.correct ? '答對了！' : '這題沒對，看一下答案，換下一題。', !r.correct);
    }
    case 'toggle-results':
      return control('results', { value: !s.resultsVisible });
    case 'toggle-follow':
      return control('mode', { value: !s.followTeacher });
    case 'draw-filter': {
      syncDrawFilter();
      drawFilter = el.dataset.filter as typeof drawFilter;
      answerListOpen = true; // 老師選了範圍，就是要看這些同學的作答
      // 個別作答、座位表、抽籤鈕馬上換成這個範圍
      refreshPanelParts();
      const map = document.querySelector('#seat-map');
      if (map) map.innerHTML = seatMapInner();
      // 大屏模式的範圍列在抽籤鈕上方（不在 #responses 裡），選取狀態另外同步
      document.querySelectorAll('.class-tools [data-action="draw-filter"]').forEach((b) => {
        b.classList.toggle('selected', (b as HTMLElement).dataset.filter === drawFilter);
        b.setAttribute('aria-pressed', String((b as HTMLElement).dataset.filter === drawFilter));
      });
      const drawBtn = document.querySelector('[data-testid="draw-seat"] span');
      if (drawBtn) drawBtn.textContent = drawLabel(a);
      return;
    }
    case 'draw':
      await control('draw', { filter: a ? drawFilter : 'all' });
      return toast(`請 ${view.session.drawnSeat} 號同學分享`);
    case 'buzz-open':
      return control('buzz-open');
    case 'buzz-reset':
      return control('buzz-reset');
    case 'buzz':
      buzzPressed = buzzRoundKey(s);
      renderBuzzLayer();
      await api(`/sessions/${s.id}/buzz`, 'POST', { submissionId: crypto.randomUUID(), round: s.rounds?.buzz ?? 0 }).catch((e) => {
        if ((e as { status?: number }).status !== 409) throw e;
      });
      return refreshSession();
    case 'buzz-dismiss':
      buzzDismissed = el.dataset.key || '';
      return renderBuzzLayer();
    case 'choose':
      if (!a) return;
      {
        const n = Number(el.dataset.index);
        draft = a.type === 'single' ? n : Array.isArray(draft) ? (draft.includes(n) ? draft.filter((x) => x !== n) : [...draft, n]) : [n];
      }
      document.querySelector('#student-answer')!.innerHTML = answerForm(a);
      return;
    case 'scale':
      if (!a) return;
      draft = Number(el.dataset.value);
      document.querySelector('#student-answer')!.innerHTML = answerForm(a);
      return;
    case 'make-key':
    case 'make-back':
    case 'make-clear': {
      if (!a || a.type !== 'make') return;
      const cur = typeof draft === 'string' ? draft : '';
      draft = act === 'make-clear' ? '' : act === 'make-back' ? makeBack(cur) : `${cur}${el.dataset.key || ''}`;
      document.querySelector('#student-answer')!.innerHTML = answerForm(a);
      return;
    }
    case 'work-wall':
      if (a) showWall(a);
      return;
    case 'wall-focus':
      if (a && el.dataset.id) showWall(a, el.dataset.id);
      return;
    case 'wall-back':
      if (a) showWall(a);
      return;
    case 'submit-photo-work': {
      const d = photoDraft;
      if (!d?.imageId) return;
      await submitAnswer({ imageId: d.imageId, source: 'photo', ...(d.work.trim() ? { work: d.work.trim() } : {}), ...(d.ocr.trim() ? { ocr: d.ocr.trim() } : {}) });
      const act = view?.lesson.slides[view.session.slideIndex].activity;
      if (act && currentStudentAnswer(act)) {
        photoDraft = null;
        renderSession();
      }
      return;
    }
    case 'cancel-photo-work': {
      photoDraft = null;
      const act = view.lesson.slides[view.session.slideIndex]?.activity;
      if (act) renderPhotoReview(act);
      return;
    }
    case 'keypad-close':
      return closeKeypad();
    case 'keypad-mode': {
      const mode = el.dataset.mode === 'hand' ? 'hand' : 'keys';
      prefs.set('keypadMode', mode);
      const kp = document.querySelector<HTMLElement>('#keypad');
      if (kp) kp.dataset.mode = mode;
      document.querySelectorAll('[data-action="keypad-mode"]').forEach((b) => b.setAttribute('aria-pressed', String((b as HTMLElement).dataset.mode === mode)));
      placeKeypad(true);
      hand?.fit();
      keypadFor?.focus();
      return;
    }
    case 'hand-clear':
      hand?.clear();
      handStatus(HAND_HINT);
      return;
    case 'hand-read':
      return recognizeHand();
    case 'keypad-next': {
      const inputs = keypadInputs();
      const next = inputs[(inputs.indexOf(keypadFor!) + 1) % inputs.length];
      next?.focus();
      next?.setSelectionRange(next.value.length, next.value.length);
      return;
    }
    case 'keypad-submit':
      closeKeypad();
      return document.querySelector<HTMLElement>('[data-testid="submit-answer"]:not([disabled]), [data-testid="submit-practice"]')?.click();
    case 'math-key': {
      const input =
        lastNumericInput && document.body.contains(lastNumericInput)
          ? lastNumericInput
          : document.querySelector<HTMLInputElement>('.numeric-input');
      if (!input) return;
      keyInput(input, el.dataset.key!);
      return;
    }
    case 'edit-answer':
      editing = true;
      if (a) {
        const own = currentStudentAnswer(a);
        if (own && a.type !== 'canvas' && a.type !== 'manipulate') draft = own.value;
        document.querySelector('#student-answer')!.innerHTML = answerForm(a);
        app.classList.toggle('answering', !!view.session.activityOpen);
      }
      return;
    case 'open-sketch':
      if (a) await startSketch(a);
      return;
    case 'submit-answer':
      return submitAnswer();
    case 'summarize':
      return analyze('response-summary');
    case 'summarize-session':
      return analyze('session-summary');
    case 'grade-all':
      if (!a) return;
      enqueueGrades(workAnswers(view, a).filter((x) => needsGrading(x.id)).map((x) => x.id));
      return;
    case 'regrade':
      closeModal();
      enqueueGrades([id!], (el.dataset.depth as 'verdict' | 'full') || gradeDepth());
      toast(el.dataset.depth === 'full' ? '已加入紅筆批改佇列' : '已加入批改佇列');
      return;
    case 'release-grades': {
      if (!a) return;
      const graded = workAnswers(view, a).map((x) => gradeFor(x.id)).filter(Boolean) as Grade[];
      const all = graded.length && graded.every((g) => g.released);
      await control('release-grades', { activityId: a.id, value: !all });
      return toast(all ? '已收回批改' : `已發回 ${graded.length} 份批改`);
    }
    case 'open-grade':
      if (id) openGrade(id);
      return;
    case 'download-redpen': {
      const answer = view.answers.find((x) => x.id === id);
      const g = id ? gradeFor(id) : undefined;
      const imageId = (answer?.value as CanvasAnswer)?.imageId;
      if (answer && g && imageId) await downloadRedpen(`/api/images/${imageId}`, g, `${answer.seat}號-${answer.activityId}-紅筆.png`);
      return;
    }
    case 'end-session':
      return modal('結束這堂課？', `<p>學生將停止作答，作答與批改都會保留。</p>${btn('結束並保存', 'confirm-end', 'primary', 'check')}`);
    case 'confirm-end':
      closeModal();
      await control('end');
      invalidateDashboard();
      return toast('課堂已結束');
    case 'join-info': {
      const rv = routeVersion,
        owner = user?.id || '',
        sid = s.id;
      const stillHere = () => rv === routeVersion && owner === (user?.id || '') && view?.session.id === sid;
      const c =
        (dashboardOwner === owner ? dashboard?.classes.find((c) => c.id === s.classId) : undefined) ||
        (await loadDashboard(stillHere))?.classes.find((c) => c.id === s.classId);
      if (c && stillHere()) await showJoinInfo(c.code, stillHere);
      return;
    }
  }
}
/** pick：第幾次按「開始魔王戰」（raidPick）；className、unit：確認框寫出要開哪一班、哪個單元。 */
type RaidGameOpts = { lessonId: string; classId: string; difficulty: string; seconds: number; pick: number; className: string; unit: string };
const raidBody = (o: RaidGameOpts) => ({ lessonId: o.lessonId, classId: o.classId, difficulty: o.difficulty, seconds: o.seconds });
/** 這次的計畫還算數：還在遊戲區且停在魔王戰分類、沒換過頁、而且是最後一次按的那張卡。 */
const raidCurrent = (opts: RaidGameOpts, rv: number) => rv === routeVersion && currentRoute === '/games' && gameCategory === 'raid' && opts.pick === raidPick;
const raidTarget = (opts: RaidGameOpts) => `<p class="muted">班級：${esc(opts.className)}　單元：${esc(opts.unit)}</p>`;
type RaidGamePlan = { mode: 'enter' | 'start' | 'replace' | 'new'; sessionId: string | null; title?: string; busy: string[]; token: string };
/**
 * 照伺服器算的計畫決定要不要確認：
 * - enter：這一課的魔王戰正在打，直接進去（不改任何東西）。
 * - new，或同一課沒有任何活動：直接開戰。
 * - 其他（取代別的課、會收起進行中的活動）：寫出會發生什麼，老師確認後才送出。
 */
function confirmRaidGame(opts: RaidGameOpts, plan: RaidGamePlan, rv: number): void | Promise<void> {
  if (!raidCurrent(opts, rv)) return;
  if (plan.mode === 'enter') return navigate(`/session/${plan.sessionId}`);
  if (plan.mode === 'new' || (plan.mode === 'start' && !plan.busy.length)) return startRaidGame(opts, plan.token, rv);
  const busy = plan.busy.length ? `正在進行：${plan.busy.map(esc).join('、')}。` : '';
  const text =
    plan.mode === 'replace'
      ? `這個班級正在上〈${esc(plan.title || '')}〉。${busy}開始魔王戰會結束那一堂課（作答與批改都會保存）。`
      : `這個班級正在上〈${esc(plan.title || '')}〉。${busy}開始魔王戰會收起這些活動（作答都會保存）。`;
  modal('開始魔王戰？', `${raidTarget(opts)}<p>${text}</p>${btn(plan.mode === 'replace' ? '結束那堂課，開始魔王戰' : '收起活動，開始魔王戰', 'game-raid-ok', 'primary', 'play', `data-opts="${esc(JSON.stringify({ ...opts, token: plan.token }))}" data-rv="${rv}" data-testid="game-raid-confirm"`)}`);
}
/** 帶著確認過的 token 開戰；伺服器狀態變了就回 409 與新計畫，再照新計畫問一次。 */
async function startRaidGame(opts: RaidGameOpts, token: string, rv: number): Promise<void> {
  // 老師已經離開遊戲區、或後來又按了別張卡（舊的確認框還開著）：不送出
  if (!raidCurrent(opts, rv)) return closeModal();
  try {
    const r = await api<{ sessionId: string }>('/games/raid', 'POST', { ...raidBody(opts), token });
    invalidateDashboard();
    if (raidCurrent(opts, rv)) navigate(`/session/${r.sessionId}`);
  } catch (e) {
    const err = e as { status?: number; message: string; data?: { plan?: RaidGamePlan } };
    // 回應晚到、老師已經按了別張卡或離開遊戲區：不導頁、不提示、不重載（那邊的畫面不動）
    if (!raidCurrent(opts, rv)) return;
    if (err.status === 409 && err.data?.plan) {
      toast(err.message, true);
      const plan = err.data.plan;
      // 計畫變了：沒有任何東西會被收起時才直接執行，其他一律再確認
      if (plan.mode === 'enter') return navigate(`/session/${plan.sessionId}`);
      return modal('這個班級的狀態變了', `${raidTarget(opts)}<p>${plan.mode === 'new' ? '現在沒有進行中的課。' : `現在正在上〈${esc(plan.title || '')}〉。${plan.busy.length ? `正在進行：${plan.busy.map(esc).join('、')}。` : ''}`}${plan.mode === 'replace' ? '開始魔王戰會結束那一堂課（作答與批改都會保存）。' : plan.busy.length ? '開始魔王戰會收起這些活動（作答都會保存）。' : ''}</p>${btn('開始魔王戰', 'game-raid-ok', 'primary', 'play', `data-opts="${esc(JSON.stringify({ ...opts, token: plan.token }))}" data-rv="${rv}" data-testid="game-raid-confirm"`)}`);
    }
    return raidGameError(e, rv, opts);
  }
}
/** 教材或班級不能用了（刪除、沒有題庫或魔王戰頁）：提示並重新列出遊戲卡；老師已經離開遊戲區就不動畫面。 */
async function raidGameError(e: unknown, rv: number, opts?: RaidGameOpts): Promise<void> {
  const err = e as { status?: number; message: string };
  if (rv !== routeVersion || (opts && !raidCurrent(opts, rv))) return;
  if (err.status !== 409 && err.status !== 404) throw e;
  toast(err.message, true);
  invalidateDashboard();
  const loaded = await loadDashboard(() => rv === routeVersion && currentRoute === '/games' && (!opts || raidCurrent(opts, rv)), true);
  if (loaded && rv === routeVersion && currentRoute === '/games' && (!opts || raidCurrent(opts, rv)))
    await renderGames(opts ? () => raidCurrent(opts, rv) : undefined);
}
/*
 * 老師換頁：先在本機換頁（樂觀更新），換頁請求在背景送出，老師不用等兩次來回。
 * - 連點多下：每下都從本機已經換好的頁往前算；同一時間只送一個請求，送完若老師又換了頁就再送最新的那一頁，
 *   直到沒有待送的換頁才結束。
 * - 伺服器的畫面另外依課堂記在 slideServers（每堂 revision 最大的一份），樂觀的頁只用來顯示；
 *   等待中來的推送／輪詢／其他指令回應照常套用，只是畫面保留待確認的頁。
 * - 換頁送完（成功、失敗或逾時：api 的 30 秒）：回到伺服器最新確認的狀態；失敗時顯示網路錯誤。
 * - 待確認的換頁綁定當時的路由（routeVersion），離開課堂後的回應不會把課堂畫面畫回來。
 */
type SlideFields = Pick<SessionView['session'], 'slideIndex' | 'activityOpen' | 'photoOpen' | 'activityDeadline' | 'practice' | 'resultsVisible' | 'buzzOpen' | 'buzzWinner'>;
const SLIDE_KEYS: (keyof SlideFields)[] = ['slideIndex', 'activityOpen', 'photoOpen', 'activityDeadline', 'practice', 'resultsVisible', 'buzzOpen', 'buzzWinner'];
const pickSlideFields = (s: SessionView['session']) => Object.fromEntries(SLIDE_KEYS.map((k) => [k, s[k]])) as SlideFields;
/** 本機鏡像 worker/app.ts 的 moveSlide：換頁會關閉作答、拍照、限時、補救練習、公布結果、搶答。 */
function mirrorMoveSlide(s: SessionView['session'], index: number) {
  Object.assign(s, { slideIndex: index, activityOpen: false, photoOpen: false, activityDeadline: null, practice: null, resultsVisible: false, buzzOpen: false, buzzWinner: null } satisfies SlideFields);
}
let slideSeq = 0;
type SlidePending = { sessionId: string; index: number; seq: number };
/** 每一堂課各自的待送換頁（離開課堂、進別堂課時，這一堂最後一次點的頁照樣送出）。 */
const slidePendings = new Map<string, SlidePending>();
/** 目前所在的課堂（一般或大屏畫面都算同一堂）；不在課堂畫面時是空字串。 */
const roomId = () => /^\/(?:session|screen)\/([\w-]+)/.exec(currentRoute)?.[1] ?? '';
let slideSending: Promise<void> | null = null;
/** 伺服器最新（revision 最大）的一份畫面與它原本的換頁欄位。 */
const slideServers = new Map<string, { rev: number; fields: SlideFields; view: SessionView }>();
/** 每堂課的版本：刪除課堂後加 1，刪除前送出的換頁請求回來時整份丟掉。 */
const slideEpochs = new Map<string, number>();
/** 每堂課最後一次換頁失敗（老師想去的頁與伺服器確認的頁）；那一堂之後換頁成功就清掉。下載備份時提醒。 */
const slideFailures = new Map<string, { wanted: number; confirmed: number | null }>();
/** 每一份伺服器畫面原本的換頁欄位（覆蓋成待確認的頁之前）。 */
const rawSlide = new WeakMap<object, SlideFields>();
const livePending = () => slidePendings.get(roomId()) ?? null;
/** 課堂刪除後：這一堂記下的畫面、待送換頁都作廢，刪除前送出的回應也不再記；還原備份（不給 id）：只清記下的畫面。 */
function forgetSession(id?: string) {
  if (!id) return slideServers.clear(); // 還原備份：只清記下的畫面（匯入不會蓋掉現有課堂，進行中的換頁照送）
  slideServers.delete(id);
  slidePendings.delete(id);
  slideFailures.delete(id);
  slideEpochs.set(id, (slideEpochs.get(id) ?? 0) + 1);
}
function recordServer(n: SessionView) {
  let raw = rawSlide.get(n.session);
  if (!raw) {
    raw = pickSlideFields(n.session);
    rawSlide.set(n.session, raw);
    const cur = slideServers.get(n.session.id);
    if (!cur || n.session.revision >= cur.rev) slideServers.set(n.session.id, { rev: n.session.revision, fields: raw, view: n });
  }
  return raw;
}
/** 伺服器畫面進來時（推送、輪詢、指令回應）：有待確認的換頁就保留那一頁，沒有就用伺服器原本的值。 */
function syncPendingSlide(n: SessionView) {
  const raw = recordServer(n);
  const p = livePending();
  if (p && p.sessionId === n.session.id && raw.slideIndex !== p.index) mirrorMoveSlide(n.session, p.index);
  else Object.assign(n.session, raw);
}
/** 換頁送出中：作答數、統計、座位表、作答清單、補救練習還是上一頁的資料，標成同步中、不能操作（滑鼠、鍵盤都不行）。 */
function markSlideSyncing() {
  const on = !!view && livePending()?.sessionId === view.session.id;
  app.classList.toggle('slide-syncing', on);
  for (const el of document.querySelectorAll<HTMLElement>('#aggregate, #seat-map, #responses, #practice-board, #grading-bar, .draw-filter')) el.inert = on;
  const count = document.querySelector<HTMLElement>('#answer-count');
  if (count && on) count.textContent = '同步中…';
}
/** 換頁確認後：依這一頁的正式資料重畫作答統計、座位表、作答清單、補救練習。 */
function refreshSlideData() {
  markSlideSyncing();
  if (!view || user?.role !== 'teacher') return;
  const count = document.querySelector('#answer-count');
  if (count) count.textContent = `${view.aggregate.submitted} / ${view.aggregate.total}`;
  const agg = document.querySelector('#aggregate');
  if (agg) agg.innerHTML = aggregateHtml(view);
  const seatMap = document.querySelector('#seat-map');
  if (seatMap) seatMap.innerHTML = seatMapInner();
  const filter = document.querySelector('.draw-filter');
  if (filter) filter.outerHTML = drawFilterBar();
  refreshPanelParts();
}
/** 換頁送完：畫面回到伺服器最新確認的狀態（有更新的完整畫面就整份套用，否則還原換頁欄位），再重畫這一頁的作答資料。 */
function finishSlideSync() {
  if (!view || user?.role !== 'teacher') return markSlideSyncing();
  const srv = slideServers.get(view.session.id) ?? null;
  if (srv && srv.view !== view && srv.rev > view.session.revision) {
    const route = currentRoute;
    void applyView(srv.view, route).then(() => {
      if (route === currentRoute && !livePending()) refreshSlideData();
    });
    return; // 對話框開著時 applyViewNow 會記下關掉後補畫
  }
  const f = srv?.fields ?? rawSlide.get(view.session);
  const s = view.session;
  if (f && !SLIDE_KEYS.every((k) => JSON.stringify(s[k] ?? null) === JSON.stringify(f[k] ?? null))) {
    const movedBack = f.slideIndex !== s.slideIndex;
    if (movedBack) {
      draft = [];
      editing = false;
    }
    Object.assign(s, f);
    if (movedBack) closeStaleSingleAiModal();
    if (document.querySelector('.modal')) renderStale = true;
    else return renderSession();
  }
  refreshSlideData();
}
function teacherMoveSlide(index: number) {
  if (!view) return;
  const s = view.session;
  recordServer(view);
  let p = slidePendings.get(s.id);
  if (!p) slidePendings.set(s.id, (p = { sessionId: s.id, index, seq: 0 }));
  p.index = index;
  p.seq = ++slideSeq;
  mirrorMoveSlide(s, index);
  closeStaleSingleAiModal();
  draft = [];
  editing = false;
  renderSession(); // 會先把舊頁白板的待存筆跡交給存檔佇列
  slideSending ??= sendSlides().finally(() => (slideSending = null));
}
async function sendSlides() {
  for (;;) {
    const p = slidePendings.values().next().value as SlidePending | undefined;
    if (!p) return;
    const { seq, index, sessionId } = p;
    const epoch = slideEpochs.get(sessionId) ?? 0;
    // 還在這一堂課的畫面（一般、大屏都算）、課堂沒有被刪掉，才套用、記下回應或退回
    const valid = () => (slideEpochs.get(sessionId) ?? 0) === epoch;
    const mine = () => valid() && roomId() === sessionId && view?.session.id === sessionId;
    try {
      const next = await api<SessionView>(`/sessions/${sessionId}/control`, 'POST', { action: 'slide', index });
      // 回應本文讀壞了（例如傳到一半斷線）：當成失敗處理，不要先清掉待送的換頁
      if (next?.session?.id !== sessionId || typeof next.session.revision !== 'number') throw new Error(NETWORK_ERROR);
      if (slidePendings.get(sessionId) !== p || p.seq !== seq) {
        // 等待期間老師又換了頁：這一份不套用（記下來，之後換頁失敗時可以整份套用），再送最新那一頁
        if (next.session.id === sessionId && valid()) recordServer(next);
        continue;
      }
      slidePendings.delete(sessionId);
      slideFailures.delete(sessionId);
      // 不論還在不在這一堂的畫面都記下來：重新進入時的初次 GET 比它舊就用它
      if (next.session.id === sessionId && valid()) recordServer(next);
      if (mine()) {
        await applyView(next, currentRoute);
        if (mine() && !livePending()) finishSlideSync();
      }
    } catch (e) {
      if (slidePendings.get(sessionId) !== p || p.seq !== seq) continue;
      slidePendings.delete(sessionId);
      if (!valid()) continue;
      slideFailures.set(sessionId, { wanted: index, confirmed: slideServers.get(sessionId)?.fields.slideIndex ?? null });
      if (mine()) finishSlideSync();
      // 已經離開這一堂也要說：老師最後點的頁沒有送到
      toast(mine() ? (e as Error).message : `換頁沒有送到伺服器（第 ${index + 1} 頁）：${(e as Error).message}`, true);
    }
  }
}
/** 老師剛送出的白板筆跡：同一頁共用一個存檔佇列（不論是哪一個白板物件送的），一次只送一個、送最新的；失敗自動重試。 */
type InkEntry = { sessionId: string; key: string; strokes: Stroke[]; writeId: string; seq: number; savedSeq: number; savedRev: number; sending: boolean; done: number; fails: number; dead: boolean };
const inkQueue = new Map<string, InkEntry>();
function saveInk(sessionId: string, key: string, strokes: Stroke[]) {
  const id = `${sessionId}|${key}`;
  let e = inkQueue.get(id);
  if (!e) inkQueue.set(id, (e = { sessionId, key, strokes, writeId: '', seq: 0, savedSeq: 0, savedRev: 0, sending: false, done: 0, fails: 0, dead: false }));
  e.strokes = strokes;
  e.writeId = crypto.randomUUID(); // 每一份筆跡一個 ID：重送同一份時伺服器不會再覆寫
  e.seq++;
  e.fails = 0;
  e.dead = false;
  if (view?.session.id === sessionId) view.whiteboard[key] = strokes;
  if (!e.sending) void pumpInk(e);
}
async function pumpInk(e: InkEntry) {
  const id = `${e.sessionId}|${e.key}`;
  e.sending = true;
  try {
    // 每次送之前確認這一份還在佇列裡（老師選了「仍要登出」捨棄、課堂刪除之後不再送）
    while (e.savedSeq !== e.seq && inkQueue.get(id) === e) {
      const seq = e.seq;
      try {
        const r = await api<{ revision?: number }>(`/sessions/${e.sessionId}/whiteboard`, 'PUT', { slideId: e.key, strokes: e.strokes, writeId: e.writeId });
        e.savedSeq = seq;
        e.savedRev = typeof r?.revision === 'number' ? r.revision : 0;
        e.done = Date.now();
        e.fails = 0;
      } catch (err) {
        const status = (err as { status?: number }).status ?? 0;
        // 4xx（課堂刪了、登入到期、頁面不存在）重試也沒用；網路問題、伺服器錯誤最多重試 8 次。
        // 停止重試時仍保留最新的筆跡（畫面上照樣看得到），老師再畫一筆就會再送
        if (inkQueue.get(id) !== e) return;
        // 失敗的是舊的一份、已經有更新的一份：直接送新的
        if (e.seq !== seq && status >= 400 && status < 500 && status !== 429) continue;
        if ((status >= 400 && status < 500 && status !== 429) || e.fails >= 8) {
          toast(`白板筆跡沒有存到：${(err as Error).message}`, true);
          // 停止自動重試，但保留筆跡（畫面照樣看得到；再畫一筆就會再送；登出、備份、自動更新都會提醒）
          e.dead = true;
          return;
        }
        if (e.fails++ === 0) toast(`白板筆跡還沒存到，會自動重試：${(err as Error).message}`, true);
        await new Promise((r) => setTimeout(r, Math.min(30_000, 2000 * 2 ** (e.fails - 1))));
      }
    }
  } finally {
    e.sending = false;
  }
}
const inkUnsaved = (sessionId?: string) => [...inkQueue.values()].some((e) => e.savedSeq !== e.seq && (!sessionId || e.sessionId === sessionId));
/** 等白板存檔佇列送完（最多 ms 毫秒；給 sessionId 只看那一堂）；回傳是不是都存到了（放棄重試的也算沒存到）。 */
async function inkSettled(ms: number, sessionId?: string) {
  const until = Date.now() + ms;
  while ([...inkQueue.values()].some((e) => e.sending && (!sessionId || e.sessionId === sessionId)) && Date.now() < until) await new Promise((r) => setTimeout(r, 100));
  return !inkUnsaved(sessionId);
}
function dropInk(sessionId: string) {
  for (const [id, e] of inkQueue) if (e.sessionId === sessionId) inkQueue.delete(id);
}
/**
 * 伺服器畫面還沒帶到剛送出的筆跡時保留本機的（換回這一頁不會看到筆跡消失）。
 * 存好之後，revision 不小於存檔回應的畫面一定已經包含這次的筆跡（或更新的），就以伺服器為準。
 */
function keepLocalInk(n: SessionView) {
  for (const [id, e] of inkQueue) {
    const saved = e.savedSeq === e.seq && !e.sending;
    const current = saved && (e.savedRev ? n.session.revision >= e.savedRev : JSON.stringify(n.whiteboard[e.key] || []) === JSON.stringify(e.strokes) || Date.now() - e.done > 10_000);
    if (e.sessionId !== n.session.id) {
      if (saved) inkQueue.delete(id);
    } else if (current) inkQueue.delete(id);
    else n.whiteboard[e.key] = e.strokes;
  }
}
/** 依目前這一頁的指令（伺服器用課堂目前的頁）：送出時帶 expectSlide，伺服器的頁不同就不執行。 */
const PAGE_ACTIONS = new Set(['activity', 'extend', 'results', 'photo', 'practice-start', 'practice-end', 'buzz-open', 'buzz-reset']);
/** 抽籤：依作答狀況（未作答／答對／答錯）才看目前這一題；「全部」是整班。 */
const pageAction = (name: string, extra: Record<string, unknown>) => PAGE_ACTIONS.has(name) || (name === 'draw' && !!extra.filter && extra.filter !== 'all');
/**
 * 老師的課堂指令。按下當時就固定是哪一堂課；有這一堂課的換頁還在送，就等它送完再送。
 * 依頁的指令另外要停在按下時的那一頁（沒有又換頁、沒有失敗退回）才送，並帶 expectSlide 給伺服器核對；
 * 不送時丟出錯誤（不會接著顯示成功訊息）。其他指令（結束課堂、彈幕等）照常送出。
 */
async function control(actionName: string, extra: Record<string, unknown> = {}) {
  if (!view) return;
  const sessionId = view.session.id,
    page = pageAction(actionName, extra),
    expectSlide = view.session.slideIndex;
  const p = livePending();
  const want = p && p.sessionId === sessionId ? { seq: p.seq, index: p.index } : null;
  if (want && slideSending) await slideSending;
  if (roomId() !== sessionId || view?.session.id !== sessionId) throw new Error('畫面已經切換，這個指令沒有送出。');
  if (page && want && (slideSeq !== want.seq || view.session.slideIndex !== want.index || livePending()))
    throw new Error('換頁沒有完成，這個指令沒有送出。請確認目前的頁面後再按一次。');
  await board?.flush();
  // 結束課堂：這一堂的白板筆跡要真的存到伺服器才結束（老師結束後可能直接關掉分頁）
  if (actionName === 'end' && !(await inkSettled(15_000, sessionId))) throw new Error('白板筆跡還沒存到伺服器，課堂沒有結束。請確認網路後再按一次。');
  const next = await api<SessionView>(`/sessions/${sessionId}/control`, 'POST', { action: actionName, ...extra, ...(page ? { expectSlide } : {}) });
  if (roomId() !== sessionId || view?.session.id !== sessionId) return;
  // 比目前畫面舊的回應不套用（目前畫面的 revision 比較大，一定已經包含這個指令的結果）
  if (next.session.revision >= view.session.revision) {
    syncPendingSlide(next);
    keepLocalInk(next);
    view = next;
  } else recordServer(next);
  renderSession();
}
document.addEventListener('click', (e) => {
  const el = (e.target as Element).closest<HTMLElement>('[data-action]');
  if (!el || el.hasAttribute('disabled')) return;
  if (user?.role === 'student' && SETTLE_ACTIONS.has(el.dataset.action || '') && Date.now() - rerenderedAt < SETTLE_MS) {
    toast('畫面剛更新，請確認後再點一次');
    return;
  }
  if (touchTap?.el === el) {
    if (e.isTrusted && e.detail !== 0 && touchTap.fallback && Date.now() - touchTap.at < 650) return;
    touchTap.handled = true;
  }
  const button = el as HTMLButtonElement;
  button.disabled = true;
  void action(el)
    .catch((err) => toast(err.message, true))
    .finally(() => (button.disabled = false));
});
// 有些觸控瀏覽器在畫布捕捉後會吞掉第一個相容 click；以短暫的 pointerup 補送一次。
document.addEventListener('pointerdown', (e) => {
  touchTap = null;
  if (e.pointerType === 'mouse') return;
  const el = (e.target as Element).closest<HTMLElement>('.classroom button[data-action]');
  touchTap = el && !el.hasAttribute('disabled') ? { el, x: e.clientX, y: e.clientY, pointerId: e.pointerId, handled: false, fallback: false, at: Date.now() } : null;
});
document.addEventListener('pointercancel', () => {
  touchTap = null;
});
document.addEventListener('pointerup', (e) => {
  const tap = touchTap;
  if (!tap || e.pointerId !== tap.pointerId) return;
  if (Date.now() - tap.at > 800 || (e.target as Element).closest('.classroom button[data-action]') !== tap.el || Math.hypot(e.clientX - tap.x, e.clientY - tap.y) > 12) {
    touchTap = null;
    return;
  }
  setTimeout(() => {
    if (touchTap === tap && !tap.handled && tap.el.isConnected && !tap.el.hasAttribute('disabled')) {
      tap.fallback = true;
      tap.el.click();
    }
  }, 40);
});
// 實體鍵盤也一樣：在 √(數字|) 裡打 ＋ − ／ ×，先跳出根號再輸入。
document.addEventListener('beforeinput', (e) => {
  const el = e.target as HTMLInputElement;
  if (!(el instanceof HTMLInputElement) || !el.classList.contains('numeric-input') || e.inputType !== 'insertText') return;
  if (!e.data || !/^[+\-−－＋/／*×÷]$/.test(e.data) || el.selectionStart !== el.selectionEnd) return;
  const at = el.selectionStart ?? el.value.length,
    out = radicalExit(el.value, at);
  if (out === at) return;
  e.preventDefault();
  el.setRangeText(e.data, out, out, 'end');
  el.dispatchEvent(new Event('input', { bubbles: true }));
});
document.addEventListener('input', (e) => {
  if ((e.target as HTMLElement).id === 'course-search') {
    courseSearch = (e.target as HTMLInputElement).value;
    renderCourseList();
    return;
  }
  const el = e.target as HTMLInputElement;
  if (el.id === 'short-answer' || el.id === 'numeric-answer') draft = el.value;
  if (el.id === 'practice-answer') practiceDraft.value = el.value;
  if (el.id === 'work-text' && photoDraft) {
    photoDraft.work = el.value;
    const pv = document.querySelector('#work-preview');
    if (pv) pv.innerHTML = workHtml(el.value);
  }
  if (el.id === 'danmaku-text') danmakuDraft = el.value;
  if (el.id === 'danmaku-anon') danmakuAnon = el.checked;
  const preview = document.querySelector<HTMLElement>(`[data-preview="${el.id}"]`);
  if (preview) preview.innerHTML = previewHtml(el.value);
  if (el.dataset.item !== undefined) {
    const values = Array.isArray(draft) ? [...(draft as string[])] : [];
    values[Number(el.dataset.item)] = el.value;
    draft = values;
  }
  if (el.id === 'pen-color') {
    color = el.value;
    if (board) board.color = color;
  }
});
document.addEventListener('change', async (e) => {
  const el = e.target as HTMLInputElement | HTMLSelectElement;
  if (el instanceof HTMLInputElement && el.dataset.pref) {
    prefs.set(el.dataset.pref, el.checked);
    refreshPanelParts();
    if (el.checked) autoGradeCheck();
  }
  if (el instanceof HTMLInputElement && el.dataset.requireCode) {
    try {
      const result = await api<{ classroom: Classroom }>(`/classes/${el.dataset.requireCode}`, 'PATCH', { requireCode: el.checked });
      const c = dashboard?.classes.find((x) => x.id === result.classroom.id);
      if (c) c.requireCode = result.classroom.requireCode;
      invalidateDashboard();
      toast(el.checked ? '已開啟：學生要輸入個人識別碼，原本的登入需重新登入。' : '已停用：學生只要班級代碼＋座號就能登入。');
      renderClasses();
    } catch (err) {
      el.checked = !el.checked;
      toast((err as Error).message, true);
    }
  }
  if (el.id === 'activity-seconds') prefs.set('activitySeconds', Number(el.value));
  if (el.id === 'wall-anon' && el instanceof HTMLInputElement && view) {
    wallAnon = el.checked;
    const a = view.lesson.slides[view.session.slideIndex]?.activity;
    if (a) showWall(a, wallFocus);
  }
  if (el.id === 'practice-unanswered' && el instanceof HTMLInputElement) {
    practiceWithUnanswered = el.checked;
    const a = view?.lesson.slides[view.session.slideIndex]?.activity,
      board = document.querySelector('#practice-board');
    if (a && board) board.innerHTML = practiceBoard(a);
  }
  if (el.id === 'pref-concurrency') prefs.set('concurrency', Number(el.value));
  if (el.id === 'pref-votes') prefs.set('votes', Number(el.value));
  if (el.id === 'quiz-seconds') prefs.set('quizSeconds', Number(el.value));
  if (el.id === 'pk-seconds') prefs.set('pkSeconds', Number(el.value));
  if (el.id === 'preview-slide') document.querySelector<HTMLElement>('[data-action="preview-lesson"]')?.click();
  if (el instanceof HTMLInputElement && el.dataset.actionInput === 'quick-photo' && el.files?.[0] && view) {
    const a = view.lesson.slides[view.session.slideIndex]?.activity;
    if (a) await photoWork(a, el.files[0]).catch((err) => toast(err.message, true));
    el.value = '';
  }
});
// 記住個別作答清單開或關（畫面更新時照舊）；toggle 不會冒泡，用捕捉階段聽
document.addEventListener(
  'toggle',
  (e) => {
    const d = e.target;
    if (d instanceof HTMLDetailsElement && d.dataset.testid === 'answer-list') answerListOpen = d.open;
  },
  true,
);
document.addEventListener('submit', (e) => {
  const form = e.target as HTMLFormElement;
  // 彈幕輸入列：按 Enter 會觸發「送出」按鈕的 click（已處理），這裡只擋住表單的預設送出
  if (form.id === 'danmaku-form') return e.preventDefault();
  if (!['login-form', 'start-form', 'class-form', 'ai-form', 'password-form', 'grade-form', 'generate-form', 'change-password-form'].includes(form.id)) return;
  e.preventDefault();
  if (formBusy) return;
  formBusy = true;
  const data = new FormData(form),
    submitter = (e as SubmitEvent).submitter as HTMLButtonElement | null,
    submit = submitter || form.querySelector<HTMLButtonElement>('[type="submit"]')!;
  submit.disabled = true;
  void (async () => {
    if (form.id === 'login-form') {
      const result = await api('/login', 'POST', {
        role: form.dataset.role,
        account: data.get('account'),
        password: data.get('password'),
        classCode: data.get('classCode'),
        seat: Number(data.get('seat')),
        code: data.get('code'),
      });
      user = result.user;
      invalidateDashboard(true);
      newAssetEpoch();
      clearStudentHomework();
      if (new URLSearchParams(location.search).get('class')) history.replaceState(null, '', location.pathname + location.hash);
      navigate(user!.role === 'teacher' ? '/dashboard' : '/student');
      if (result.mustChange && config.mode !== 'demo')
        setTimeout(
          () =>
            modal(
              '請修改預設密碼',
              `<p>你正在使用預設密碼。網站公開後任何人都可能猜到，請立即修改。</p><form id="change-password-form"><input type="hidden" name="current" value=""><label>新密碼（至少 8 字元）<input name="next" type="password" autocomplete="new-password" minlength="8" required></label><button type="submit" class="btn primary full">${icon('shield')}<span>修改密碼</span></button></form>`,
            ),
          300,
        );
    }
    if (form.id === 'change-password-form') {
      await api('/teacher/password', 'POST', { current: '11235813', next: data.get('next') });
      closeModal();
      toast('密碼已修改');
    }
    if (form.id === 'password-form') {
      await api('/teacher/password', 'POST', { current: data.get('current'), next: data.get('next') });
      form.reset();
      toast('密碼已修改，其他裝置的教師登入已登出');
    }
    if (form.id === 'ai-form') {
      await api('/settings/ai', 'PUT', {
        provider: data.get('provider'),
        baseUrl: data.get('baseUrl'),
        model: data.get('model'),
        apiKey: data.get('apiKey'),
        dailyLimit: Number(data.get('dailyLimit')),
      });
      config = await api<AppConfig>('/config');
      toast('AI 設定已儲存');
      await renderSettings();
    }
    if (form.id === 'start-form') {
      const result = await api('/sessions', 'POST', { lessonId: form.dataset.lesson, classId: data.get('classId') });
      invalidateDashboard();
      closeModal();
      navigate(`/session/${result.session.id}`);
    }
    if (form.id === 'class-form') {
      const result = await api('/classes', 'POST', { name: data.get('name'), seats: Number(data.get('seats')) });
      invalidateDashboard();
      closeModal();
      download(`${result.classroom.code}-識別碼.json`, JSON.stringify(result, null, 2));
      toast('班級已建立，識別碼檔案已下載。');
      await loadDashboard(undefined, true);
      await renderRoute();
    }
    if (form.id === 'grade-form' && view) {
      const answerId = form.dataset.answer!;
      const answer = view.answers.find((x) => x.id === answerId)!;
      const a = view.lesson.slides.find((s) => s.activity?.id === answer.activityId)!.activity!;
      if (submitter?.value === 'right' || submitter?.value === 'wrong') {
        const r = await api<{ grade: Grade }>(`/sessions/${view.session.id}/grades/${answerId}`, 'PUT', {
          verdict: submitter.value === 'right',
          feedback: data.get('feedback'),
        });
        view.grades = view.grades.filter((g) => g.answerId !== answerId).concat(r.grade);
        toast(submitter.value === 'right' ? `${answer.seat} 號：判對` : `${answer.seat} 號：判錯`);
        const list = workAnswers(view, a);
        const next = list[list.findIndex((x) => x.id === answerId) + 1];
        if (next) openGrade(next.id);
        else closeModal();
        refreshPanelParts();
        return;
      }
      const scores = a.rubric!.criteria.map((c) => {
        const v = data.get(`c-${c.id}`);
        if (v === null) throw new Error(`請為「${c.label}」選擇等級`);
        return { criterionId: c.id, score: Number(v), comment: String(data.get(`m-${c.id}`) || '') };
      });
      const r = await api<{ grade: Grade }>(`/sessions/${view.session.id}/grades/${answerId}`, 'PUT', {
        scores,
        feedback: data.get('feedback'),
        released: submitter?.value === 'release' ? true : undefined,
      });
      view.grades = view.grades.filter((g) => g.answerId !== answerId).concat(r.grade);
      toast(submitter?.value === 'release' ? '已儲存並發回' : '已儲存');
      const list = workAnswers(view, a);
      const next = list[list.findIndex((x) => x.id === answerId) + 1];
      if (next) openGrade(next.id);
      else closeModal();
      refreshPanelParts();
    }
    if (form.id === 'generate-form') {
      const files = Array.from((form.querySelector('[name="images"]') as HTMLInputElement).files || []).slice(0, 4);
      const images = await Promise.all(files.map(async (f) => (await compressPhoto(f)).dataUrl));
      const out = document.querySelector('#generate-result')!;
      out.innerHTML = `<div class="ai-loading">${icon('wand')}AI 正在設計課程（約 30–90 秒）…</div>`;
      const r = await api<{ mode: string; lesson?: Lesson; text?: string; error?: string }>('/ai', 'POST', {
        task: 'lesson-generate',
        topic: data.get('topic'),
        pages: data.get('pages'),
        duration: Number(data.get('duration')),
        text: data.get('text'),
        wishes: data.get('wishes'),
        images,
      });
      if (r.lesson) {
        await api(`/lessons/${r.lesson.id}`, 'PUT', { lesson: r.lesson });
        invalidateDashboard();
        toast(r.mode === 'mock' ? '已建立模擬骨架（尚未設定 API key）' : '課程草稿已建立，請核對後再上課');
        navigate(`/lesson/${r.lesson.id}`);
      } else
        out.innerHTML = `<p class="form-error">${esc(r.error || '轉換失敗')}</p><textarea class="code-editor" readonly>${esc(r.text || '')}</textarea>`;
    }
  })()
    .catch((err) => {
      const error = form.querySelector('#login-error');
      if (error) error.textContent = err.message;
      else toast(err.message, true);
      const out = form.id === 'generate-form' ? document.querySelector('#generate-result') : null;
      if (out) out.innerHTML = `<p class="form-error">${esc(err.message)}</p>`;
    })
    .finally(() => {
      formBusy = false;
      submit.disabled = false;
    });
});
document.addEventListener('change', (e) => {
  // 十字交乘對戰的重點選項：標出選中的、混合時停用「自動進到下一個重點」
  const xlInput = e.target as HTMLInputElement;
  if (xlInput.dataset?.xlFocus === 'xl-focus' && view && isCrossFocus(xlInput.value)) {
    const sl = view.lesson.slides[view.session.slideIndex];
    if (sl?.crossPage) crossPageFocus.set(`${view.session.id}:${sl.id}`, xlInput.value);
  }
  if (crossFocusChanged(xlInput)) return;
  const el = e.target as HTMLSelectElement;
  if (el.name !== 'provider' || el.form?.id !== 'ai-form') return;
  const presets: Record<string, [string, string]> = {
    gemini: ['https://generativelanguage.googleapis.com/v1beta/openai', 'gemini-2.5-flash'],
    openai: ['https://api.openai.com/v1', 'gpt-6-luna'],
    anthropic: ['https://api.anthropic.com/v1', 'claude-sonnet-5-5'],
  };
  const p = presets[el.value];
  if (!p) return;
  el.form.querySelector<HTMLInputElement>('[name="baseUrl"]')!.value = p[0];
  el.form.querySelector<HTMLInputElement>('[name="model"]')!.value = p[1];
});
window.addEventListener('hashchange', () => void renderRoute());
window.addEventListener('online', () => {
  void refreshSession();
  void retryPending();
});
/**
 * 新版本上線後，已經開著的頁面還在跑舊程式：回到前景時、以及每 3 分鐘檢查一次，
 * 有新版就自動重新載入（學生正在輸入答案時先不重載，避免答案不見）。
 */
let pendingReload = false;
async function checkNewVersion() {
  try {
    const mine = document.querySelector<HTMLScriptElement>('script[type="module"][src*="/assets/"]')?.getAttribute('src');
    if (!mine) return; // 開發模式
    const html = await (await fetch('/', { cache: 'no-store' })).text();
    const live = html.match(/\/assets\/index-[\w-]+\.js/)?.[0];
    if (live && !mine.endsWith(live)) pendingReload = true;
  } catch {
    /* 離線時下次再試 */
  }
  const typing = !!document.querySelector('.numeric-input:focus, textarea:focus') || !!document.querySelector('.sketch-overlay');
  if (pendingReload && !typing && !unsavedWork() && !document.hidden) location.reload();
}
/** 學生手上有還沒送出的東西：重新載入會不見，先不要自動更新。 */
// 老師關掉分頁、重新整理時：還有白板筆跡沒存到、或換頁還沒送出，請瀏覽器先問一下
window.addEventListener('beforeunload', (e) => {
  if (user?.role !== 'teacher' || (!inkUnsaved() && !slidePendings.size)) return;
  e.preventDefault();
  e.returnValue = '';
});
function unsavedWork() {
  if (user?.role === 'teacher' && (inkUnsaved() || slidePendings.size > 0)) return true;
  if (user?.role !== 'student' || !view) return !!document.querySelector('.modal');
  const a = view.lesson.slides[view.session.slideIndex]?.activity;
  const typed = Array.isArray(draft) ? (draft as unknown[]).some((x) => x !== undefined && x !== '') : draft !== undefined && draft !== '';
  return (
    !!photoDraft ||
    myPractice()?.st.status === 'working' ||
    !!danmakuDraft.trim() ||
    !!(hand && !hand.empty) ||
    (!!a && view.session.activityOpen && !currentStudentAnswer(a) && typed)
  );
}
setInterval(() => void checkNewVersion(), 180_000);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) void checkNewVersion();
  if (document.hidden || !view) return;
  if (liveOpen) return;
  void refreshSession();
  connectLive();
});
window.addEventListener('message', (e) => {
  const frame = document.querySelector<HTMLIFrameElement>('#custom-activity');
  if (!frame || e.source !== frame.contentWindow || !view || !e.data || typeof e.data !== 'object') return;
  const a = view.lesson.slides[view.session.slideIndex]?.activity;
  if (!a) return;
  if (e.data.type === 'math-classroom:ready' || e.data.type === 'health-classroom:ready')
    frame.contentWindow?.postMessage(
      {
        type: 'math-classroom:state',
        activityId: a.id,
        open: view.session.activityOpen && (user?.role === 'teacher' || view.session.followTeacher || studentSlide === view.session.slideIndex),
        role: user?.role,
      },
      '*',
    );
  if (
    (e.data.type === 'math-classroom:submit' || e.data.type === 'health-classroom:submit') &&
    user?.role === 'student' &&
    e.data.activityId === a.id &&
    view.session.activityOpen &&
    (view.session.followTeacher || studentSlide === view.session.slideIndex)
  )
    void submitAnswer(e.data.value).catch((err) => toast(err.message, true));
});
document.addEventListener('keydown', (e) => {
  const dialog = document.querySelector<HTMLElement>('.modal');
  if (dialog) {
    if (e.key === 'Escape') closeModal();
    if (e.key === 'Tab') {
      const items = Array.from(dialog.querySelectorAll<HTMLElement>('button,input,select,textarea,[tabindex="0"]')).filter((x) => !(x as HTMLButtonElement).disabled);
      const first = items[0],
        last = items.at(-1);
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last?.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first?.focus();
      }
    }
    return;
  }
  if ((e.target as HTMLElement).matches('input,textarea,select,[data-point]') || !view) return;
  if (e.key === 'Escape' && figZoom) {
    document.querySelector<HTMLElement>('[data-action="close-figure"]')?.click();
    return;
  }
  if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
    const next = document.querySelector<HTMLElement>(`[data-action="${e.key === 'ArrowRight' ? 'next-slide' : 'prev-slide'}"]`);
    if (next && !next.hasAttribute('disabled')) {
      e.preventDefault();
      next.click();
    }
  }
});
async function boot() {
  try {
    config = await api<AppConfig>('/config');
    user = (await api<{ user: User | null }>('/me')).user;
    await renderRoute();
    const classCode = new URLSearchParams(location.search).get('class');
    if (!user && classCode) {
      landing('student');
      const input = document.querySelector<HTMLInputElement>('[name="classCode"]');
      if (input) input.value = classCode;
    }
  } catch (e) {
    app.className = 'boot-error';
    app.innerHTML = `${brand()}<h1>課堂服務尚未就緒。</h1><p>${esc((e as Error).message)}</p><p>請依 README 啟動本機服務，或檢查部署設定。</p><button class="btn primary" id="reload-btn">重新連線</button>`;
    document.querySelector('#reload-btn')?.addEventListener('click', () => location.reload());
  }
}
void boot();
