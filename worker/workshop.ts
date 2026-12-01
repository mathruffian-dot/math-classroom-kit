// 數感練功坊（題庫練習，第一階段：選擇題全流程）。說明見 docs/PRACTICE.md。
// - 資料一律存 D1（DB 綁定），不放 Durable Object 的 JSON 快照（8 MiB 上限）；題目圖存 R2 的 <站名>/bank/。
// - 這個模組在 Worker 裡執行（不在課堂的 Durable Object 佇列裡），練功坊的查詢不會讓上課卡住。
//   身分仍由 Durable Object 判斷（共用老師登入、班級座號登入）：whoami() 帶著同一個 cookie 問一次。
// - 答案保密：答案、詳解、逐步引導、易錯提醒在學生交卷前一律不送到學生端（依派卷的公布規則：交卷後或截止後）。
// - 分數 0 是合法值：一律用 `??`／明確判斷 null，不用 `||`。座號一律去前導零、存整數再比對。
import type {
  BankFacets,
  BankFilter,
  BankQuestion,
  BankQType,
  User,
  WorkshopAssignment,
  WorkshopExam,
  WorkshopExamItem,
  WorkshopGrades,
  WorkshopPaperItem,
  WorkshopResultItem,
  WorkshopReveal,
  WorkshopStatus,
  WorkshopStudentItem,
  WorkshopStudentView,
} from '../shared/types';
import type { R2Like } from './photos';
import { checkOrigin } from './security';
import { HttpError, assert, record, str } from './validation';

/* ───────────── D1 介面（只宣告這裡用到的部分；測試用 node:sqlite 實作同樣的介面） ───────────── */
export interface D1Statement {
  bind(...values: unknown[]): D1Statement;
  first<T = Record<string, unknown>>(): Promise<T | null>;
  all<T = Record<string, unknown>>(): Promise<{ results: T[] }>;
  run(): Promise<{ meta: { changes?: number } }>;
}
export interface D1Like {
  prepare(sql: string): D1Statement;
  /** 依序執行、同一個交易：任何一句失敗全部取消。 */
  batch(statements: D1Statement[]): Promise<{ meta: { changes?: number } }[]>;
}
export interface WorkshopEnv {
  DB?: D1Like;
  PHOTOS?: R2Like;
  APP_INSTANCE?: string;
}
/** Durable Object 回答的身分：老師帶自己的班級清單；學生帶自己的班級。 */
export interface WorkshopWho {
  user: User;
  classes?: { id: string; name: string; seats: number }[];
  classroom?: { id: string; name: string; seats: number };
}
export interface WorkshopContext {
  env: WorkshopEnv;
  /** 依 cookie 問 Durable Object 現在是誰；沒登入回 null。 */
  whoami: () => Promise<WorkshopWho | null>;
  now?: () => number;
}

/** 截止後的寬限（網路延遲）：這段時間內送到的暫存與交卷仍算數；過了就由系統收卷。 */
export const WORKSHOP_GRACE_MS = 30_000;
/** 一份考卷最多幾題。 */
export const MAX_EXAM_ITEMS = 60;
const PAGE_MAX = 50;
const CHOICES = ['A', 'B', 'C', 'D'];

function json(value: unknown, status = 200, extra?: Record<string, string>): Response {
  return new Response(JSON.stringify(value), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra },
  });
}
/** 座號：去前導零（「07」→ 7），1–100 的整數。 */
export function parseSeat(value: unknown): number {
  const text = String(value ?? '').trim().replace(/^0+(?=\d)/, '');
  assert(/^\d{1,3}$/.test(text), '座號格式不正確');
  const seat = Number(text);
  assert(seat >= 1 && seat <= 100, '座號格式不正確');
  return seat;
}
const arr = (text: unknown): string[] => {
  try {
    const v = JSON.parse(String(text ?? '[]'));
    return Array.isArray(v) ? v.map(String) : [];
  } catch {
    return [];
  }
};
const shortHash = (h: unknown) => String(h ?? '').slice(0, 12);
function imageUrl(id: string, hash: unknown, kind: 'q' | 'sol', assignmentId?: string) {
  // c=2：第 1 版的圖片回應曾允許快取一天，換一個網址避開舊快取
  const qs = new URLSearchParams({ v: shortHash(hash), c: '2' });
  if (kind === 'sol') qs.set('kind', 'sol');
  if (assignmentId) qs.set('a', assignmentId);
  return `/api/practice/images/${encodeURIComponent(id)}?${qs}`;
}

type Row = Record<string, unknown>;
function questionView(r: Row): BankQuestion {
  return {
    id: String(r.id),
    source: r.source as BankQuestion['source'],
    sourceSet: String(r.source_set),
    sourceNote: String(r.source_note ?? ''),
    year: r.year === null || r.year === undefined ? null : Number(r.year),
    num: Number(r.num),
    book: String(r.book ?? ''),
    chapter: String(r.chapter ?? ''),
    section: String(r.section ?? ''),
    topic: String(r.topic ?? ''),
    perf: arr(r.perf),
    codes: arr(r.codes),
    difficulty: String(r.difficulty ?? ''),
    passRate: r.pass_rate === null || r.pass_rate === undefined ? null : Number(r.pass_rate),
    empiricalDifficulty: String(r.empirical_difficulty ?? ''),
    qtype: r.qtype as BankQType,
    stem: String(r.stem ?? ''),
    options: arr(r.options),
    answer: String(r.answer ?? ''),
    answerRich: String(r.answer_rich ?? ''),
    solution: String(r.solution ?? ''),
    steps: arr(r.steps),
    trap: String(r.trap ?? ''),
    image: imageUrl(String(r.id), r.image_hash, 'q'),
    ...(r.solution_image_key ? { solutionImage: imageUrl(String(r.id), r.solution_image_hash, 'sol') } : {}),
  };
}

/* ───────────── 篩選條件 ───────────── */
function optText(value: unknown, name: string, max = 120): string | undefined {
  if (value === undefined || value === null || value === '') return undefined;
  return str(value, name, max).trim() || undefined;
}
export function parseFilter(input: Record<string, unknown>): BankFilter {
  const f: BankFilter = {};
  const set = <K extends keyof BankFilter>(k: K, v: BankFilter[K] | undefined) => {
    if (v !== undefined) f[k] = v;
  };
  set('book', optText(input.book, '冊別', 10));
  set('chapter', optText(input.chapter, '章節'));
  set('code', optText(input.code, '課綱代碼', 20));
  set('source', optText(input.source, '來源', 10));
  set('sourceSet', optText(input.sourceSet, '卷別', 30));
  set('difficulty', optText(input.difficulty, '難度', 4));
  if (input.passBand !== undefined && input.passBand !== null && input.passBand !== '') {
    assert(input.passBand === 'high' || input.passBand === 'mid' || input.passBand === 'low', '全國通過率區間格式不正確');
    f.passBand = input.passBand;
  }
  set('q', optText(input.q, '關鍵字', 60));
  if (input.year !== undefined && input.year !== null && input.year !== '') {
    const y = Number(input.year);
    assert(Number.isInteger(y) && y >= 90 && y <= 200, '年度格式不正確');
    f.year = y;
  }
  if (input.qtype !== undefined && input.qtype !== null && input.qtype !== '') {
    assert(input.qtype === 'choice' || input.qtype === 'essay', '題型格式不正確');
    f.qtype = input.qtype;
  }
  return f;
}
function filterSql(f: BankFilter): { where: string; params: unknown[] } {
  const where = ['active = 1'],
    params: unknown[] = [];
  const eq = (col: string, v: unknown) => {
    if (v === undefined) return;
    where.push(`${col} = ?`);
    params.push(v);
  };
  eq('book', f.book);
  eq('chapter', f.chapter);
  eq('source', f.source);
  eq('source_set', f.sourceSet);
  eq('year', f.year);
  eq('difficulty', f.difficulty);
  eq('qtype', f.qtype);
  if (f.passBand === 'high') where.push('pass_rate >= 0.7');
  else if (f.passBand === 'mid') where.push('pass_rate >= 0.45 AND pass_rate < 0.7');
  else if (f.passBand === 'low') where.push('pass_rate IS NOT NULL AND pass_rate < 0.45');
  if (f.code !== undefined) {
    where.push('(EXISTS (SELECT 1 FROM json_each(bank_questions.codes) WHERE value = ?) OR EXISTS (SELECT 1 FROM json_each(bank_questions.perf) WHERE value = ?))');
    params.push(f.code, f.code);
  }
  if (f.q !== undefined) {
    // instr：關鍵字裡的 % _ 不會被當萬用字元
    where.push("instr(lower(id || ' ' || topic || ' ' || stem || ' ' || solution || ' ' || chapter || ' ' || section), lower(?)) > 0");
    params.push(f.q);
  }
  return { where: where.join(' AND '), params };
}
const ORDER = "ORDER BY CASE source WHEN '會考' THEN 0 WHEN '翰林' THEN 1 WHEN '科資' THEN 2 ELSE 3 END, year DESC, source_set, num";

/* ───────────── 共用查詢 ───────────── */
function db(env: WorkshopEnv): D1Like {
  assert(env.DB, '練功坊還沒設定資料庫（D1 綁定 DB），請見 docs/PRACTICE.md', 503);
  return env.DB;
}
async function examItems(d: D1Like, examId: string): Promise<WorkshopExamItem[]> {
  const { results } = await d.prepare('SELECT position, question_id, points FROM practice_exam_items WHERE exam_id = ? ORDER BY position').bind(examId).all<Row>();
  return results.map((r) => ({ position: Number(r.position), questionId: String(r.question_id), points: Number(r.points) }));
}
async function ownedExam(d: D1Like, id: string, user: User): Promise<Row> {
  const exam = await d.prepare('SELECT * FROM practice_exams WHERE id = ?').bind(id).first<Row>();
  assert(exam && exam.owner_id === user.id, '找不到考卷', 404);
  return exam;
}
async function examView(d: D1Like, exam: Row): Promise<WorkshopExam> {
  const assigned = await d.prepare('SELECT COUNT(*) AS n FROM practice_assignments WHERE exam_id = ?').bind(exam.id).first<Row>();
  return {
    id: String(exam.id),
    title: String(exam.title),
    note: String(exam.note ?? ''),
    createdAt: Number(exam.created_at),
    updatedAt: Number(exam.updated_at),
    items: await examItems(d, String(exam.id)),
    assigned: Number(assigned?.n ?? 0),
  };
}
/** 考卷內容：[{questionId, points}]，題目要在題庫裡、不能重複；第一階段只收選擇題。 */
async function parseItems(d: D1Like, value: unknown): Promise<{ questionId: string; points: number }[]> {
  assert(Array.isArray(value) && value.length >= 1 && value.length <= MAX_EXAM_ITEMS, `考卷要有 1–${MAX_EXAM_ITEMS} 題`);
  const items = value.map((v) => {
    const r = record(v);
    const questionId = str(r.questionId, '題目 ID', 40, 1);
    const points = r.points === undefined ? 1 : Number(r.points);
    assert(Number.isFinite(points) && points >= 0 && points <= 100, '配分要是 0–100 的數字');
    return { questionId, points };
  });
  assert(new Set(items.map((i) => i.questionId)).size === items.length, '同一題不能選兩次');
  const found = new Map<string, Row>();
  // SQLite 一句的參數有上限，分批查
  for (let i = 0; i < items.length; i += 50) {
    const part = items.slice(i, i + 50);
    const { results } = await d.prepare(`SELECT id, qtype, active FROM bank_questions WHERE id IN (${part.map(() => '?').join(',')})`).bind(...part.map((p) => p.questionId)).all<Row>();
    for (const r of results) found.set(String(r.id), r);
  }
  for (const it of items) {
    const q = found.get(it.questionId);
    assert(q && Number(q.active) === 1, `題庫裡沒有這一題：${it.questionId}`);
    assert(q.qtype === 'choice', `非選題（${it.questionId}）第二階段才能出進考卷`);
  }
  return items;
}
function insertItems(d: D1Like, examId: string, items: { questionId: string; points: number }[]): D1Statement[] {
  return items.map((it, i) => d.prepare('INSERT INTO practice_exam_items (exam_id, position, question_id, points) VALUES (?, ?, ?, ?)').bind(examId, i + 1, it.questionId, it.points));
}
function parseTime(value: unknown, name: string): number {
  const t = typeof value === 'string' ? Date.parse(value) : Number(value);
  assert(Number.isFinite(t) && t > Date.UTC(2020, 0, 1) && t < Date.UTC(2100, 0, 1), `${name}格式不正確`);
  return Math.round(t);
}
function parseReveal(value: unknown): WorkshopReveal {
  if (value === undefined) return 'submit';
  assert(value === 'submit' || value === 'due', '公布詳解的時機格式不正確');
  return value;
}
function assignmentView(r: Row, className: string, counts?: { submitted: number; started: number; seats: number }, missing = false): WorkshopAssignment {
  return {
    id: String(r.id),
    examId: String(r.exam_id),
    classId: String(r.class_id),
    className,
    title: String(r.title),
    opensAt: Number(r.opens_at),
    dueAt: Number(r.due_at),
    reveal: r.reveal as WorkshopReveal,
    createdAt: Number(r.created_at),
    questionCount: Number(r.question_count ?? 0),
    ...(counts || {}),
    ...(missing ? { classMissing: true } : {}),
  };
}
const ASSIGNMENT_SELECT = 'SELECT a.*, (SELECT COUNT(*) FROM practice_exam_items i WHERE i.exam_id = a.exam_id) AS question_count FROM practice_assignments a';

/**
 * 收卷批改：全部在同一個 D1 batch（同一個交易）裡用 SQL 完成，不先把暫存讀到 Worker 再算——
 * 這樣「暫存回覆成功」的答案一定會進收卷結果（暫存的 SQL 也在 D1 裡依序執行，要嘛在收卷之前、要嘛被「已交卷」擋掉）。
 * 步驟：1. 交卷時一起帶來的答案寫進暫存（只限還沒交卷）2. 搶占（設 submitted_at 與這次的 submit_token；只搶還沒交的）
 *       3. 依暫存寫逐題結果（凍結當下的正解）4. 從逐題結果算分數。
 * scope：
 * - { attemptId }：學生按交卷（或寬限內時間到）。
 * - { assignmentId }：截止＋寬限後系統收卷，整班一次；搶占時在交易裡重新核對「現在的」截止時間（老師剛延長就不收）。
 * D1 呼叫次數固定（一個 batch），整班收卷不會超過單次請求的子請求上限。
 */
async function gradeAttempts(d: D1Like, scope: { attemptId: string; timeUp?: boolean } | { assignmentId: string }, now: number, final?: Record<string, string>): Promise<number> {
  const token = crypto.randomUUID();
  const claim =
    'attemptId' in scope
      ? scope.timeUp
        ? // 學生畫面倒數到 0：只有「現在的」截止時間真的過了才收（老師剛延長就不收）
          d
            .prepare('UPDATE practice_attempts SET submitted_at = ?, submit_token = ?, auto_submitted = 1, updated_at = ? WHERE id = ? AND submitted_at IS NULL AND EXISTS (SELECT 1 FROM practice_assignments a WHERE a.id = practice_attempts.assignment_id AND ? >= a.due_at)')
            .bind(now, token, now, scope.attemptId, now)
        : d.prepare('UPDATE practice_attempts SET submitted_at = ?, submit_token = ?, auto_submitted = 0, updated_at = ? WHERE id = ? AND submitted_at IS NULL').bind(now, token, now, scope.attemptId)
      : d
          .prepare('UPDATE practice_attempts SET submitted_at = ?, submit_token = ?, auto_submitted = 1, updated_at = ? WHERE assignment_id = ? AND submitted_at IS NULL AND EXISTS (SELECT 1 FROM practice_assignments a WHERE a.id = practice_attempts.assignment_id AND ? > a.due_at + ?)')
          .bind(now, token, now, scope.assignmentId, now, WORKSHOP_GRACE_MS);
  // 交卷帶來的答案先寫成暫存（只限還沒交卷）、再搶占：和收卷在同一個交易裡。
  // 同時交兩次：後到的那一批暫存寫入會被「已交卷」擋掉，成績只對應先到的那一次；沒收卷（老師剛延長）時答案照樣留著。
  const statements: D1Statement[] = [];
  if (final && 'attemptId' in scope)
    for (const [k, v] of Object.entries(final)) {
      const position = Number(k);
      statements.push(
        v
          ? d
              .prepare('INSERT INTO practice_drafts (attempt_id, position, answer, updated_at) SELECT ?, ?, ?, ? WHERE EXISTS (SELECT 1 FROM practice_attempts WHERE id = ? AND submitted_at IS NULL) ON CONFLICT (attempt_id, position) DO UPDATE SET answer = excluded.answer, updated_at = excluded.updated_at')
              .bind(scope.attemptId, position, v, now, scope.attemptId)
          : d.prepare('DELETE FROM practice_drafts WHERE attempt_id = ? AND position = ? AND EXISTS (SELECT 1 FROM practice_attempts WHERE id = ? AND submitted_at IS NULL)').bind(scope.attemptId, position, scope.attemptId),
      );
    }
  const claimIndex = statements.length;
  statements.push(claim);
  statements.push(
    d
      .prepare(
        `INSERT INTO practice_results (attempt_id, position, question_id, answer, correct_answer, is_correct, points, earned, status, question_hash)
         SELECT t.id, i.position, i.question_id, COALESCE(dr.answer, ''), q.answer,
           CASE WHEN q.qtype = 'choice' THEN (CASE WHEN dr.answer = q.answer THEN 1 ELSE 0 END) ELSE NULL END,
           i.points,
           CASE WHEN q.qtype = 'choice' THEN (CASE WHEN dr.answer = q.answer THEN i.points ELSE 0 END) ELSE NULL END,
           CASE WHEN q.qtype = 'choice' THEN 'auto' ELSE 'pending' END,
           q.content_hash
         FROM practice_attempts t
         JOIN practice_assignments a ON a.id = t.assignment_id
         JOIN practice_exam_items i ON i.exam_id = a.exam_id
         JOIN bank_questions q ON q.id = i.question_id
         LEFT JOIN practice_drafts dr ON dr.attempt_id = t.id AND dr.position = i.position
         WHERE t.submit_token = ?`,
      )
      .bind(token),
    d
      .prepare(
        `UPDATE practice_attempts SET
           score = (SELECT COALESCE(SUM(earned), 0) FROM practice_results r WHERE r.attempt_id = practice_attempts.id),
           max_score = (SELECT COALESCE(SUM(points), 0) FROM practice_results r WHERE r.attempt_id = practice_attempts.id),
           correct_count = (SELECT COUNT(*) FROM practice_results r WHERE r.attempt_id = practice_attempts.id AND r.is_correct = 1),
           total_count = (SELECT COUNT(*) FROM practice_results r WHERE r.attempt_id = practice_attempts.id)
         WHERE submit_token = ?`,
      )
      .bind(token),
  );
  const out = await d.batch(statements);
  return out[claimIndex]?.meta.changes ?? 0;
}
/** 截止（加寬限）後還沒交的卷由系統收卷（整班一次）。每次有人讀這份派卷時順便做，不需要排程。 */
async function finalizeExpired(d: D1Like, assignment: Row, now: number) {
  if (now <= Number(assignment.due_at) + WORKSHOP_GRACE_MS) return;
  await gradeAttempts(d, { assignmentId: String(assignment.id) }, now);
}

/* ───────────── 入口 ───────────── */
export async function handleWorkshop(request: Request, ctx: WorkshopContext): Promise<Response> {
  try {
    checkOrigin(request);
    const url = new URL(request.url),
      path = url.pathname.replace(/^\/api\/practice/, ''),
      method = request.method,
      now = (ctx.now || Date.now)();
    let body: Record<string, unknown> = {};
    if (!['GET', 'HEAD', 'DELETE'].includes(method)) {
      assert(Number(request.headers.get('Content-Length') || 0) <= 262_144, '資料太大', 413);
      const text = await request.text();
      assert(text.length <= 262_144, '資料太大', 413);
      try {
        body = record(JSON.parse(text || '{}'));
      } catch (e) {
        if (e instanceof HttpError) throw e;
        throw new HttpError(400, 'JSON 格式不正確');
      }
    }
    const who = await ctx.whoami();
    assert(who, '請先登入', 401);
    const d = db(ctx.env);
    const image = path.match(/^\/images\/([\w-]{1,40})$/);
    if (image && method === 'GET') return await serveImage(ctx.env, d, who, image[1], url, now);
    if (path.startsWith('/student')) {
      assert(who.user.role === 'student' && who.classroom, '需要學生身分', 403);
      return await studentRoutes(d, who, path.slice('/student'.length), method, body, now);
    }
    assert(who.user.role === 'teacher', '需要教師權限', 403);
    return await teacherRoutes(d, who, path, method, body, url, now);
  } catch (error) {
    return json({ error: error instanceof HttpError ? error.message : '練功坊暫時無法處理，請稍後重試' }, error instanceof HttpError ? error.status : 503);
  }
}

/* ───────────── 題目圖 ───────────── */
async function serveImage(env: WorkshopEnv, d: D1Like, who: WorkshopWho, id: string, url: URL, now: number): Promise<Response> {
  const sol = url.searchParams.get('kind') === 'sol';
  const q = await d.prepare('SELECT id, image_key, solution_image_key FROM bank_questions WHERE id = ?').bind(id).first<Row>();
  assert(q, '找不到題目圖', 404);
  if (who.user.role !== 'teacher') {
    // 學生：只看得到派給自己班、已開放的卷子裡的題目；詳解圖要等公布
    const aid = url.searchParams.get('a') || '';
    const a = await d
      .prepare('SELECT a.* FROM practice_assignments a WHERE a.id = ? AND a.class_id = ? AND a.opens_at <= ? AND EXISTS (SELECT 1 FROM practice_exam_items i WHERE i.exam_id = a.exam_id AND i.question_id = ?)')
      .bind(aid, who.classroom!.id, now, id)
      .first<Row>();
    assert(a, '找不到題目圖', 404);
    if (sol) {
      const at = await d.prepare('SELECT submitted_at FROM practice_attempts WHERE assignment_id = ? AND seat = ?').bind(aid, who.user.seat).first<Row>();
      assert(at && at.submitted_at !== null && revealed(a, now), '詳解還沒公布', 403);
      // 交卷之後題庫改過這一題（或沒有記錄）：結果頁收起了詳解，圖片也不給
      const same = await d
        .prepare('SELECT 1 AS ok FROM practice_results r JOIN practice_attempts t ON t.id = r.attempt_id JOIN bank_questions q ON q.id = r.question_id WHERE t.assignment_id = ? AND t.seat = ? AND r.question_id = ? AND r.question_hash = q.content_hash')
        .bind(aid, who.user.seat, id)
        .first<Row>();
      assert(same, '這一題交卷後修正過，詳解請問老師', 403);
    }
  }
  const key = sol ? q.solution_image_key : q.image_key;
  assert(key && env.PHOTOS, '找不到題目圖', 404);
  const obj = await env.PHOTOS.get(String(key));
  assert(obj, '找不到題目圖（請重新匯入題庫圖片）', 404);
  return new Response(await obj.arrayBuffer(), {
    headers: {
      'Content-Type': obj.httpMetadata?.contentType || 'image/png',
      // 不快取：共用 iPad 換人登入後，舊的圖不會不經權限檢查直接從快取拿到（詳解圖尤其要緊）
      'Cache-Control': 'private, no-store',
    },
  });
}
/** 公布正解與詳解：交卷後就公布，或截止「加寬限」後（和最後能改答案的時間同一個邊界，寬限內還在作答的同學看不到）。 */
function revealed(a: Row, now: number) {
  return a.reveal === 'submit' || now > Number(a.due_at) + WORKSHOP_GRACE_MS;
}

/* ───────────── 老師 ───────────── */
async function teacherRoutes(d: D1Like, who: WorkshopWho, path: string, method: string, body: Record<string, unknown>, url: URL, now: number): Promise<Response> {
  const user = who.user;
  const classes = new Map((who.classes || []).map((c) => [c.id, c]));
  if (path === '/bank/facets' && method === 'GET') return json(await facets(d));
  if (path === '/bank' && method === 'GET') {
    const f = parseFilter(Object.fromEntries(url.searchParams));
    const page = Math.max(1, Math.min(1000, Number(url.searchParams.get('page')) || 1)),
      size = Math.max(1, Math.min(PAGE_MAX, Number(url.searchParams.get('size')) || 20));
    const { where, params } = filterSql(f);
    const total = await d.prepare(`SELECT COUNT(*) AS n FROM bank_questions WHERE ${where}`).bind(...params).first<Row>();
    const { results } = await d.prepare(`SELECT * FROM bank_questions WHERE ${where} ${ORDER} LIMIT ? OFFSET ?`).bind(...params, size, (page - 1) * size).all<Row>();
    return json({ total: Number(total?.n ?? 0), page, size, items: results.map(questionView) });
  }
  if (path === '/bank/lookup' && method === 'POST') {
    assert(Array.isArray(body.ids) && body.ids.length <= MAX_EXAM_ITEMS, `一次最多查 ${MAX_EXAM_ITEMS} 題`);
    const ids = body.ids.map((v) => str(v, '題目 ID', 40, 1));
    const found = new Map<string, BankQuestion>();
    for (let i = 0; i < ids.length; i += 50) {
      const part = ids.slice(i, i + 50);
      if (!part.length) continue;
      const { results } = await d.prepare(`SELECT * FROM bank_questions WHERE id IN (${part.map(() => '?').join(',')})`).bind(...part).all<Row>();
      for (const r of results) found.set(String(r.id), questionView(r));
    }
    return json({ items: ids.map((id) => found.get(id)).filter(Boolean) });
  }
  if (path === '/bank/random' && method === 'POST') {
    const f = { ...parseFilter(record(body.filter ?? {})), qtype: 'choice' as const };
    const count = Number(body.count);
    assert(Number.isInteger(count) && count >= 1 && count <= MAX_EXAM_ITEMS, `抽題數要是 1–${MAX_EXAM_ITEMS}`);
    const exclude = Array.isArray(body.exclude) ? body.exclude.slice(0, MAX_EXAM_ITEMS).map((v) => str(v, '題目 ID', 40, 1)) : [];
    const { where, params } = filterSql(f);
    const ex = exclude.length ? ` AND id NOT IN (${exclude.map(() => '?').join(',')})` : '';
    const { results } = await d.prepare(`SELECT id FROM bank_questions WHERE ${where}${ex} ORDER BY random() LIMIT ?`).bind(...params, ...exclude, count).all<Row>();
    return json({ ids: results.map((r) => String(r.id)) });
  }

  /* 考卷 */
  if (path === '/exams' && method === 'GET') {
    const { results } = await d
      .prepare('SELECT e.*, (SELECT COUNT(*) FROM practice_exam_items i WHERE i.exam_id = e.id) AS n, (SELECT COUNT(*) FROM practice_assignments a WHERE a.exam_id = e.id) AS assigned FROM practice_exams e WHERE e.owner_id = ? ORDER BY e.updated_at DESC')
      .bind(user.id)
      .all<Row>();
    return json({ exams: results.map((e) => ({ id: e.id, title: e.title, note: e.note, createdAt: Number(e.created_at), updatedAt: Number(e.updated_at), questionCount: Number(e.n), assigned: Number(e.assigned) })) });
  }
  if (path === '/exams' && method === 'POST') {
    const title = str(body.title, '考卷名稱', 60, 1).trim();
    assert(title, '請輸入考卷名稱');
    const note = body.note === undefined ? '' : str(body.note, '備註', 500);
    const items = await parseItems(d, body.items);
    const id = crypto.randomUUID();
    await d.batch([d.prepare('INSERT INTO practice_exams (id, owner_id, title, note, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)').bind(id, user.id, title, note, now, now), ...insertItems(d, id, items)]);
    return json({ exam: await examView(d, await ownedExam(d, id, user)) });
  }
  const examMatch = path.match(/^\/exams\/([\w-]{1,60})$/);
  if (examMatch) {
    const exam = await ownedExam(d, examMatch[1], user);
    if (method === 'GET') {
      const view = await examView(d, exam);
      const { results } = await d.prepare('SELECT q.* FROM practice_exam_items i JOIN bank_questions q ON q.id = i.question_id WHERE i.exam_id = ? ORDER BY i.position').bind(exam.id).all<Row>();
      return json({ exam: view, questions: results.map(questionView) });
    }
    if (method === 'PUT') {
      const view = await examView(d, exam);
      const title = str(body.title, '考卷名稱', 60, 1).trim();
      assert(title, '請輸入考卷名稱');
      const note = body.note === undefined ? String(exam.note ?? '') : str(body.note, '備註', 500);
      if (body.items === undefined) {
        await d.prepare('UPDATE practice_exams SET title = ?, note = ?, updated_at = ? WHERE id = ?').bind(title, note, now, exam.id).run();
      } else {
        // 派出去之後題目就固定（學生作答中不會換題）；要改請另存新卷
        assert(view.assigned === 0, '這份考卷已經派出去了，不能改題目；請另存新卷', 409);
        const items = await parseItems(d, body.items);
        // 「還沒派出」在寫入的同一個交易裡再核對一次：檢查之後別的分頁剛好派出去，這裡就整批不動
        const unassigned = 'NOT EXISTS (SELECT 1 FROM practice_assignments WHERE exam_id = ?)';
        const out = await d.batch([
          d.prepare(`UPDATE practice_exams SET title = ?, note = ?, updated_at = ? WHERE id = ? AND ${unassigned}`).bind(title, note, now, exam.id, exam.id),
          d.prepare(`DELETE FROM practice_exam_items WHERE exam_id = ? AND ${unassigned}`).bind(exam.id, exam.id),
          ...items.map((it, i) => d.prepare(`INSERT INTO practice_exam_items (exam_id, position, question_id, points) SELECT ?, ?, ?, ? WHERE ${unassigned}`).bind(exam.id, i + 1, it.questionId, it.points, exam.id)),
        ]);
        assert((out[0]?.meta.changes ?? 0) > 0, '這份考卷剛剛派出去了，不能改題目；請另存新卷', 409);
      }
      return json({ exam: await examView(d, await ownedExam(d, String(exam.id), user)) });
    }
    if (method === 'DELETE') {
      const view = await examView(d, exam);
      assert(view.assigned === 0, '這份考卷還有派卷紀錄，先刪除派卷再刪考卷', 409);
      await d.batch([d.prepare('DELETE FROM practice_exam_items WHERE exam_id = ?').bind(exam.id), d.prepare('DELETE FROM practice_exams WHERE id = ?').bind(exam.id)]);
      return json({ ok: true });
    }
  }

  /* 派卷 */
  if (path === '/assignments' && method === 'GET') {
    const { results } = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.owner_id = ? ORDER BY a.created_at DESC`).bind(user.id).all<Row>();
    const counts = await d
      .prepare('SELECT t.assignment_id, SUM(CASE WHEN t.submitted_at IS NOT NULL THEN 1 ELSE 0 END) AS submitted, SUM(CASE WHEN t.submitted_at IS NULL THEN 1 ELSE 0 END) AS started FROM practice_attempts t JOIN practice_assignments a ON a.id = t.assignment_id WHERE a.owner_id = ? GROUP BY t.assignment_id')
      .bind(user.id)
      .all<Row>();
    const byId = new Map(counts.results.map((c) => [String(c.assignment_id), c]));
    return json({
      serverNow: now,
      assignments: results.map((a) => {
        const cl = classes.get(String(a.class_id)),
          c = byId.get(String(a.id));
        return assignmentView(a, cl?.name ?? '（班級已刪除）', { submitted: Number(c?.submitted ?? 0), started: Number(c?.started ?? 0), seats: cl?.seats ?? 0 }, !cl);
      }),
    });
  }
  if (path === '/assignments' && method === 'POST') {
    const exam = await ownedExam(d, str(body.examId, '考卷 ID', 60, 1), user);
    const view = await examView(d, exam);
    assert(view.items.length, '這份考卷沒有題目');
    assert(Array.isArray(body.classIds) && body.classIds.length >= 1 && body.classIds.length <= 20, '請選擇要派給哪些班級');
    const classIds = [...new Set(body.classIds.map((v) => str(v, '班級 ID', 60, 1)))];
    for (const id of classIds) assert(classes.has(id), '找不到班級', 404);
    const opensAt = body.opensAt === undefined ? now : parseTime(body.opensAt, '開放時間'),
      dueAt = parseTime(body.dueAt, '截止時間');
    assert(dueAt > opensAt, '截止時間要晚於開放時間');
    assert(dueAt > now, '截止時間已經過了');
    assert(dueAt - opensAt <= 120 * 86400_000, '開放期間最長 120 天');
    const reveal = parseReveal(body.reveal);
    const ids = classIds.map(() => crypto.randomUUID());
    await d.batch(classIds.map((cid, i) => d.prepare('INSERT INTO practice_assignments (id, exam_id, owner_id, class_id, title, opens_at, due_at, reveal, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)').bind(ids[i], exam.id, user.id, cid, exam.title, opensAt, dueAt, reveal, now)));
    const { results } = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id IN (${ids.map(() => '?').join(',')})`).bind(...ids).all<Row>();
    return json({ assignments: results.map((a) => assignmentView(a, classes.get(String(a.class_id))?.name ?? '')) });
  }
  const asMatch = path.match(/^\/assignments\/([\w-]{1,60})(\/grades(?:\.csv)?|\/attempts\/(\d{1,3}))?$/);
  if (asMatch) {
    const a = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id = ?`).bind(asMatch[1]).first<Row>();
    assert(a && a.owner_id === user.id, '找不到派卷', 404);
    const cl = classes.get(String(a.class_id));
    // 班級已經刪掉：只能刪除這筆派卷
    assert(cl || (!asMatch[2] && method === 'DELETE'), '這個班級已經刪除，只能刪除這筆派卷', 409);
    if (!asMatch[2] && method === 'PATCH') {
      const opensAt = body.opensAt === undefined ? Number(a.opens_at) : parseTime(body.opensAt, '開放時間'),
        dueAt = body.dueAt === undefined ? Number(a.due_at) : parseTime(body.dueAt, '截止時間'),
        reveal = body.reveal === undefined ? (a.reveal as WorkshopReveal) : parseReveal(body.reveal);
      assert(dueAt > opensAt, '截止時間要晚於開放時間');
      assert(dueAt - opensAt <= 120 * 86400_000, '開放期間最長 120 天');
      // 已經收卷（截止過）再延長：已交的卷不會重開，只有還沒交的人可以繼續
      await d.prepare('UPDATE practice_assignments SET opens_at = ?, due_at = ?, reveal = ? WHERE id = ?').bind(opensAt, dueAt, reveal, a.id).run();
      const next = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id = ?`).bind(a.id).first<Row>();
      return json({ assignment: assignmentView(next!, cl?.name ?? '（班級已刪除）', undefined, !cl) });
    }
    if (!asMatch[2] && method === 'DELETE') {
      // 作答、暫存、逐題結果跟著刪（ON DELETE CASCADE；D1 預設開啟外鍵）。逐表刪，不依賴外鍵設定。
      await d.batch([
        d.prepare('DELETE FROM practice_results WHERE attempt_id IN (SELECT id FROM practice_attempts WHERE assignment_id = ?)').bind(a.id),
        d.prepare('DELETE FROM practice_drafts WHERE attempt_id IN (SELECT id FROM practice_attempts WHERE assignment_id = ?)').bind(a.id),
        d.prepare('DELETE FROM practice_attempts WHERE assignment_id = ?').bind(a.id),
        d.prepare('DELETE FROM practice_assignments WHERE id = ?').bind(a.id),
      ]);
      return json({ ok: true });
    }
    if (asMatch[3] && method === 'DELETE') {
      // 讓這位同學重新作答（例如網路出問題交白卷）：刪掉他這份作答
      const seat = parseSeat(asMatch[3]);
      const at = await d.prepare('SELECT id FROM practice_attempts WHERE assignment_id = ? AND seat = ?').bind(a.id, seat).first<Row>();
      assert(at, '這位同學還沒有作答', 404);
      await d.batch([
        d.prepare('DELETE FROM practice_results WHERE attempt_id = ?').bind(at.id),
        d.prepare('DELETE FROM practice_drafts WHERE attempt_id = ?').bind(at.id),
        d.prepare('DELETE FROM practice_attempts WHERE id = ?').bind(at.id),
      ]);
      return json({ ok: true });
    }
    if (asMatch[2]?.startsWith('/grades') && method === 'GET') {
      await finalizeExpired(d, a, now);
      const grades = await gradesView(d, a, cl, now);
      if (asMatch[2] === '/grades.csv') {
        const csv = gradesCsv(grades);
        return new Response(`﻿${csv}`, {
          headers: {
            'Content-Type': 'text/csv; charset=utf-8',
            'Content-Disposition': `attachment; filename="practice-${a.id}.csv"; filename*=UTF-8''${encodeURIComponent(`${grades.assignment.className}_${grades.assignment.title}.csv`)}`,
            'Cache-Control': 'no-store',
          },
        });
      }
      return json(grades);
    }
  }
  throw new HttpError(404, '找不到這個功能');
}

async function facets(d: D1Like): Promise<BankFacets> {
  const total = await d.prepare('SELECT COUNT(*) AS n FROM bank_questions WHERE active = 1').first<Row>();
  const { results: bc } = await d.prepare("SELECT DISTINCT book, chapter FROM bank_questions WHERE active = 1 AND book <> '' ORDER BY book, chapter").all<Row>();
  const books = new Map<string, string[]>();
  for (const r of bc) {
    const list = books.get(String(r.book)) || [];
    if (r.chapter) list.push(String(r.chapter));
    books.set(String(r.book), list);
  }
  const { results: ss } = await d.prepare('SELECT source, source_set, MAX(year) AS y FROM bank_questions WHERE active = 1 GROUP BY source, source_set ORDER BY source, y DESC, source_set').all<Row>();
  const sources = new Map<string, string[]>();
  for (const r of ss) {
    const list = sources.get(String(r.source)) || [];
    list.push(String(r.source_set));
    sources.set(String(r.source), list);
  }
  const order = ['會考', '翰林', '科資', '自編'];
  const { results: ys } = await d.prepare('SELECT DISTINCT year FROM bank_questions WHERE active = 1 AND year IS NOT NULL ORDER BY year DESC').all<Row>();
  const { results: cs } = await d
    .prepare('SELECT c.value AS code, COALESCE(b.text, \'\') AS text FROM (SELECT DISTINCT value FROM bank_questions, json_each(bank_questions.codes) WHERE active = 1 UNION SELECT DISTINCT value FROM bank_questions, json_each(bank_questions.perf) WHERE active = 1) c LEFT JOIN bank_codes b ON b.code = c.value ORDER BY c.value')
    .all<Row>();
  const { results: ds } = await d.prepare("SELECT DISTINCT difficulty FROM bank_questions WHERE active = 1 AND difficulty <> ''").all<Row>();
  const dOrder = ['易', '中', '難'];
  return {
    total: Number(total?.n ?? 0),
    books: [...books].map(([book, chapters]) => ({ book, chapters })),
    sources: [...sources].sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0])).map(([source, sets]) => ({ source, sets })),
    years: ys.map((r) => Number(r.year)),
    codes: cs.map((r) => ({ code: String(r.code), text: String(r.text) })),
    difficulties: ds.map((r) => String(r.difficulty)).sort((a, b) => dOrder.indexOf(a) - dOrder.indexOf(b)),
  };
}

async function gradesView(d: D1Like, a: Row, cl: { name: string; seats: number } | undefined, now: number): Promise<WorkshopGrades> {
  const { results: items } = await d
    .prepare('SELECT i.position, i.question_id, i.points, q.answer, q.topic FROM practice_exam_items i JOIN bank_questions q ON q.id = i.question_id WHERE i.exam_id = ? ORDER BY i.position')
    .bind(a.exam_id)
    .all<Row>();
  const { results: attempts } = await d.prepare('SELECT * FROM practice_attempts WHERE assignment_id = ? ORDER BY seat').bind(a.id).all<Row>();
  const { results: res } = await d
    .prepare('SELECT r.* FROM practice_results r JOIN practice_attempts t ON t.id = r.attempt_id WHERE t.assignment_id = ?')
    .bind(a.id)
    .all<Row>();
  const byAttempt = new Map<string, Row[]>();
  for (const r of res) {
    const list = byAttempt.get(String(r.attempt_id)) || [];
    list.push(r);
    byAttempt.set(String(r.attempt_id), list);
  }
  const seats = Math.max(cl?.seats ?? 0, ...attempts.map((t) => Number(t.seat)));
  const bySeat = new Map(attempts.map((t) => [Number(t.seat), t]));
  const students: WorkshopGrades['students'] = [];
  for (let seat = 1; seat <= seats; seat++) {
    const t = bySeat.get(seat);
    if (!t) {
      students.push({ seat, status: 'none' });
      continue;
    }
    if (t.submitted_at === null) {
      students.push({ seat, status: 'started', startedAt: Number(t.started_at) });
      continue;
    }
    const answers: Record<string, string> = {},
      marks: Record<string, boolean | null> = {};
    for (const r of byAttempt.get(String(t.id)) || []) {
      answers[String(r.position)] = String(r.answer);
      marks[String(r.position)] = r.is_correct === null ? null : Number(r.is_correct) === 1;
    }
    students.push({
      seat,
      status: 'submitted',
      startedAt: Number(t.started_at),
      submittedAt: Number(t.submitted_at),
      autoSubmitted: Number(t.auto_submitted) === 1,
      score: Number(t.score ?? 0),
      maxScore: Number(t.max_score ?? 0),
      correct: Number(t.correct_count ?? 0),
      answers,
      marks,
    });
  }
  const done = students.filter((s) => s.status === 'submitted');
  // 正解以交卷時凍結的為準（題庫之後修答案，舊的成績照舊解讀）；同一題前後不同時列出全部，例如 B/C
  const frozen = new Map<string, Set<string>>();
  for (const r of res) {
    const set = frozen.get(String(r.position)) || new Set<string>();
    set.add(String(r.correct_answer));
    frozen.set(String(r.position), set);
  }
  const itemView = items.map((it) => {
    const position = String(it.position);
    let answered = 0,
      right = 0,
      graded = 0;
    const picks: Record<string, number> = {};
    for (const s of done) {
      const ans = s.answers?.[position] ?? '';
      if (ans) {
        answered++;
        picks[ans] = (picks[ans] ?? 0) + 1;
      }
      const m = s.marks?.[position];
      if (m !== null && m !== undefined) {
        graded++;
        if (m) right++;
      }
    }
    return { position: Number(it.position), questionId: String(it.question_id), points: Number(it.points), answer: frozen.has(position) ? [...frozen.get(position)!].join('/') : String(it.answer), topic: String(it.topic ?? ''), correctRate: graded ? right / graded : null, answered, picks };
  });
  const avg = done.length ? done.reduce((n, s) => n + (s.maxScore ? (s.score ?? 0) / s.maxScore : 0), 0) / done.length : null;
  return {
    assignment: assignmentView(a, cl?.name ?? '（班級已刪除）', { submitted: done.length, started: students.filter((s) => s.status === 'started').length, seats: cl?.seats ?? 0 }, !cl),
    items: itemView,
    students,
    average: avg,
  };
}
const csvCell = (v: unknown) => {
  let s = String(v ?? '');
  // 試算表公式注入：= + - @ 開頭的加一個單引號
  if (/^[=+\-@\t\r]/.test(s)) s = `'${s}`;
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};
const STATUS_TEXT = { none: '未作答', started: '作答中', submitted: '已交卷' } as const;
function taipei(ms: number | undefined) {
  if (ms === undefined) return '';
  return new Date(ms).toLocaleString('zh-TW', { timeZone: 'Asia/Taipei', hour12: false });
}
export function gradesCsv(g: WorkshopGrades): string {
  const head = ['班級', '座號', '狀態', '開始時間', '交卷時間', '系統收卷', '答對題數', '題數', '得分', '滿分', '百分比', ...g.items.map((i) => `第${i.position}題（${i.answer}）`)];
  const rows = g.students.map((s) => [
    g.assignment.className,
    s.seat,
    STATUS_TEXT[s.status],
    taipei(s.startedAt),
    taipei(s.submittedAt),
    s.autoSubmitted ? '是' : '',
    s.status === 'submitted' ? (s.correct ?? 0) : '',
    g.items.length,
    s.status === 'submitted' ? (s.score ?? 0) : '',
    s.status === 'submitted' ? (s.maxScore ?? 0) : '',
    s.status === 'submitted' && s.maxScore ? `${Math.round(((s.score ?? 0) / s.maxScore) * 100)}%` : '',
    ...g.items.map((i) => {
      if (s.status !== 'submitted') return '';
      const ans = s.answers?.[String(i.position)] ?? '';
      const m = s.marks?.[String(i.position)];
      return `${ans || '未答'}${m === true ? ' ✓' : m === false ? ' ✗' : ''}`;
    }),
  ]);
  const rate = ['', '答對率', '', '', '', '', '', '', '', '', '', ...g.items.map((i) => (i.correctRate === null ? '' : `${Math.round(i.correctRate * 100)}%`))];
  return [head, ...rows, rate].map((r) => r.map(csvCell).join(',')).join('\r\n');
}

/* ───────────── 學生 ───────────── */
function studentStatus(a: Row, t: Row | null, now: number): WorkshopStatus {
  if (t && t.submitted_at !== null && t.submitted_at !== undefined) return 'submitted';
  if (now < Number(a.opens_at)) return 'upcoming';
  // 已開始但還沒收卷（例如老師剛延長、收卷沒成立）：照樣是作答中
  if (t) return 'started';
  if (now > Number(a.due_at) + WORKSHOP_GRACE_MS) return 'closed';
  return now >= Number(a.due_at) ? 'closed' : 'open';
}
function studentItem(a: Row, t: Row | null, now: number): WorkshopStudentItem {
  const status = studentStatus(a, t, now);
  const done = t && t.submitted_at !== null && t.submitted_at !== undefined;
  return {
    id: String(a.id),
    title: String(a.title),
    opensAt: Number(a.opens_at),
    dueAt: Number(a.due_at),
    questionCount: Number(a.question_count ?? 0),
    status,
    ...(done ? { score: Number(t.score ?? 0), maxScore: Number(t.max_score ?? 0), correct: Number(t.correct_count ?? 0), total: Number(t.total_count ?? 0) } : {}),
  };
}
async function studentRoutes(d: D1Like, who: WorkshopWho, path: string, method: string, body: Record<string, unknown>, now: number): Promise<Response> {
  const classId = who.classroom!.id,
    seat = parseSeat(who.user.seat);
  if (path === '' && method === 'GET') {
    const { results } = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.class_id = ? ORDER BY a.due_at DESC`).bind(classId).all<Row>();
    const { results: mine } = await d.prepare('SELECT * FROM practice_attempts WHERE class_id = ? AND seat = ?').bind(classId, seat).all<Row>();
    const byA = new Map(mine.map((t) => [String(t.assignment_id), t]));
    // 截止後還沒交的卷：先收卷，清單上的分數才對
    for (const a of results) {
      const t = byA.get(String(a.id));
      if (t && t.submitted_at === null && now > Number(a.due_at) + WORKSHOP_GRACE_MS) {
        await finalizeExpired(d, a, now);
        byA.set(String(a.id), (await d.prepare('SELECT * FROM practice_attempts WHERE id = ?').bind(t.id).first<Row>())!);
      }
    }
    return json({ serverNow: now, assignments: results.map((a) => studentItem(a, byA.get(String(a.id)) ?? null, now)) });
  }
  const m = path.match(/^\/([\w-]{1,60})(\/start|\/answers|\/submit)?$/);
  assert(m, '找不到這個功能', 404);
  const found = await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id = ? AND a.class_id = ?`).bind(m[1], classId).first<Row>();
  // 不是自己班的卷：和不存在一樣回 404（不透露別班有什麼卷）
  assert(found, '找不到這份卷', 404);
  let a: Row = found;
  assert(now >= Number(a.opens_at), '這份卷還沒開放', 403);
  const attempt = () => d.prepare('SELECT * FROM practice_attempts WHERE assignment_id = ? AND seat = ?').bind(found.id, seat).first<Row>();
  let t = await attempt();
  if (t && t.submitted_at === null && now > Number(a.due_at) + WORKSHOP_GRACE_MS) {
    await finalizeExpired(d, a, now);
    t = await attempt();
    // 收卷前老師可能剛延長：用最新的派卷組回應
    a = (await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id = ? AND a.class_id = ?`).bind(m[1], classId).first<Row>()) ?? a;
  }
  /** 暫存與交卷要帶畫面上那份作答的 ID：共用裝置換人、或舊畫面的請求，不會寫進別人的（或新的一份）作答。 */
  const sameAttempt = (row: Row) => assert(String(body.attemptId ?? '') === String(row.id), '這份作答已經不是畫面上的那一份，請重新整理', 409);
  const action = m[2] || '';
  if (action === '' && method === 'GET') return json(await studentView(d, a, t, now));
  if (action === '/start' && method === 'POST') {
    if (!t) {
      assert(now < Number(a.due_at), '這份卷已經截止', 409);
      // 同時按兩次「開始」：UNIQUE(assignment_id, seat) 擋掉第二次，回同一份
      await d
        .prepare('INSERT INTO practice_attempts (id, assignment_id, class_id, seat, started_at, updated_at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (assignment_id, seat) DO NOTHING')
        .bind(crypto.randomUUID(), a.id, classId, seat, now, now)
        .run();
      t = await attempt();
    }
    return json(await studentView(d, a, t, now));
  }
  if (action === '/answers' && method === 'PUT') {
    assert(t, '請先開始作答', 409);
    sameAttempt(t);
    assert(t.submitted_at === null, '已經交卷了，不能再改答案', 409);
    assert(now <= Number(a.due_at) + WORKSHOP_GRACE_MS, '已經截止，不能再改答案', 409);
    const position = Number(body.position);
    const item = await d
      .prepare('SELECT i.position, q.options, q.qtype FROM practice_exam_items i JOIN bank_questions q ON q.id = i.question_id WHERE i.exam_id = ? AND i.position = ?')
      .bind(a.exam_id, Number.isInteger(position) ? position : -1)
      .first<Row>();
    assert(item, '題號不正確');
    const answer = body.answer === null || body.answer === '' ? '' : str(body.answer, '答案', 4, 1);
    if (answer) assert(item.qtype === 'choice' && (arr(item.options).length ? arr(item.options) : CHOICES).includes(answer), '答案格式不正確');
    // 交卷之後才到的暫存不寫入（同一句 SQL 檢查還沒交卷）
    const r = answer
      ? await d
          .prepare('INSERT INTO practice_drafts (attempt_id, position, answer, updated_at) SELECT ?, ?, ?, ? WHERE EXISTS (SELECT 1 FROM practice_attempts WHERE id = ? AND submitted_at IS NULL) ON CONFLICT (attempt_id, position) DO UPDATE SET answer = excluded.answer, updated_at = excluded.updated_at')
          .bind(t.id, position, answer, now, t.id)
          .run()
      : await d.prepare('DELETE FROM practice_drafts WHERE attempt_id = ? AND position = ? AND EXISTS (SELECT 1 FROM practice_attempts WHERE id = ? AND submitted_at IS NULL)').bind(t.id, position, t.id).run();
    if (!answer || (r.meta.changes ?? 0) > 0) await d.prepare('UPDATE practice_attempts SET updated_at = ? WHERE id = ? AND submitted_at IS NULL').bind(now, t.id).run();
    const latest = await attempt();
    // 這段期間老師重設、又重開了一份：這個請求是舊的那一份
    assert(latest && String(latest.id) === String(t.id), '這份作答已經被老師重設，請重新整理', 409);
    assert(latest.submitted_at === null, '已經交卷了，不能再改答案', 409);
    return json({ ok: true, answers: await draftAnswers(d, String(t.id)) });
  }
  if (action === '/submit' && method === 'POST') {
    assert(t, '請先開始作答', 409);
    sameAttempt(t);
    if (t.submitted_at === null) {
      // 交卷時把畫面上的答案一起帶來（最後一題的暫存可能還在路上）；截止寬限後就不收
      let final: Record<string, string> | undefined;
      if (body.answers !== undefined && now <= Number(a.due_at) + WORKSHOP_GRACE_MS) {
        const given = record(body.answers);
        const { results: items } = await d.prepare('SELECT i.position, q.options, q.qtype FROM practice_exam_items i JOIN bank_questions q ON q.id = i.question_id WHERE i.exam_id = ?').bind(a.exam_id).all<Row>();
        const byPos = new Map(items.map((i) => [String(i.position), i]));
        final = {};
        for (const [k, v] of Object.entries(given)) {
          const it = byPos.get(k);
          assert(it, '題號不正確');
          if (v === '' || v === null) {
            final[k] = '';
            continue;
          }
          const ans = str(v, '答案', 4, 1);
          assert(it.qtype === 'choice' && (arr(it.options).length ? arr(it.options) : CHOICES).includes(ans), '答案格式不正確');
          final[k] = ans;
        }
      }
      const original = String(t.id);
      // 帶來的答案與收卷在同一個交易（見 gradeAttempts）。timeUp：學生畫面倒數到 0 自動送出，
      // 伺服器在交易裡核對最新的截止時間（老師延長了就不收、答案留成暫存，回作答中）
      await gradeAttempts(d, { attemptId: original, timeUp: body.timeUp === true }, now, final);
      t = await attempt();
      // 這段期間老師重設、學生又重開了一份：這個請求是舊的那一份，回 409 讓畫面重新讀
      assert(t && String(t.id) === original, '這份作答已經被老師重設，請重新整理', 409);
      // 用最新的派卷組回應（老師可能剛延長）
      a = (await d.prepare(`${ASSIGNMENT_SELECT} WHERE a.id = ?`).bind(found.id).first<Row>()) ?? a;
    }
    return json(await studentView(d, a, t, now));
  }
  throw new HttpError(404, '找不到這個功能');
}
async function draftAnswers(d: D1Like, attemptId: string): Promise<Record<string, string>> {
  const { results } = await d.prepare('SELECT position, answer FROM practice_drafts WHERE attempt_id = ? ORDER BY position').bind(attemptId).all<Row>();
  return Object.fromEntries(results.map((r) => [String(r.position), String(r.answer)]));
}
/**
 * 學生畫面。白名單：題目只給題號、題型、選項代號、配分、圖片網址；
 * 答案、詳解、逐步引導、易錯提醒只在交卷後、依公布規則才放進 result。
 */
async function studentView(d: D1Like, a: Row, t: Row | null, now: number): Promise<WorkshopStudentView> {
  const base = studentItem(a, t, now);
  const view: WorkshopStudentView = { assignment: { ...base, reveal: a.reveal as WorkshopReveal }, serverNow: now, paper: [], answers: {} };
  if (!t) return view;
  const { results: items } = await d
    .prepare('SELECT i.position, i.question_id, i.points, q.qtype, q.options, q.image_hash FROM practice_exam_items i JOIN bank_questions q ON q.id = i.question_id WHERE i.exam_id = ? ORDER BY i.position')
    .bind(a.exam_id)
    .all<Row>();
  view.paper = items.map(
    (it): WorkshopPaperItem => ({
      position: Number(it.position),
      questionId: String(it.question_id),
      qtype: it.qtype as BankQType,
      options: arr(it.options).length ? arr(it.options) : CHOICES,
      points: Number(it.points),
      image: imageUrl(String(it.question_id), it.image_hash, 'q', String(a.id)),
    }),
  );
  view.attemptId = String(t.id);
  view.startedAt = Number(t.started_at);
  if (t.submitted_at === null) {
    view.answers = await draftAnswers(d, String(t.id));
    return view;
  }
  view.submittedAt = Number(t.submitted_at);
  view.autoSubmitted = Number(t.auto_submitted) === 1;
  const open = revealed(a, now);
  const { results } = await d
    .prepare('SELECT r.*, q.solution, q.steps, q.trap, q.topic, q.solution_image_key, q.solution_image_hash, q.content_hash FROM practice_results r JOIN bank_questions q ON q.id = r.question_id WHERE r.attempt_id = ? ORDER BY r.position')
    .bind(t.id)
    .all<Row>();
  view.answers = Object.fromEntries(results.map((r) => [String(r.position), String(r.answer)]));
  view.result = {
    score: Number(t.score ?? 0),
    maxScore: Number(t.max_score ?? 0),
    correct: Number(t.correct_count ?? 0),
    total: Number(t.total_count ?? 0),
    revealed: open,
    items: results.map((r): WorkshopResultItem => {
      // 還沒公布：只給自己的答案（逐題對錯也會洩漏正解，不給）
      const item: WorkshopResultItem = {
        position: Number(r.position),
        questionId: String(r.question_id),
        answer: String(r.answer),
        isCorrect: null,
        points: Number(r.points),
        earned: null,
        status: r.status as WorkshopResultItem['status'],
      };
      if (open) {
        item.isCorrect = r.is_correct === null ? null : Number(r.is_correct) === 1;
        item.earned = r.earned === null ? null : Number(r.earned);
        item.correctAnswer = String(r.correct_answer);
        item.solution = String(r.solution ?? '');
        item.steps = arr(r.steps);
        item.trap = String(r.trap ?? '');
        item.topic = String(r.topic ?? '');
        // 交卷後題庫修正過這一題（或沒有記錄、無法核對）：正解與得分照交卷時的，但不放可能對不上的詳解
        if (!r.question_hash || r.question_hash !== r.content_hash) {
          item.revised = true;
          item.solution = '';
          item.steps = [];
          item.trap = '';
        } else if (r.solution_image_key) item.solutionImage = imageUrl(String(r.question_id), r.solution_image_hash, 'sol', String(a.id));
      }
      return item;
    }),
  };
  return view;
}
