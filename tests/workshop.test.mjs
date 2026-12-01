// 數感練功坊後端（worker/workshop.ts）：用 node:sqlite 模擬 D1，跑真的 migrations。
import test from 'node:test';
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { mkdtemp, rm } from 'node:fs/promises';
import { readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { DatabaseSync } from 'node:sqlite';

const dir = await mkdtemp(join(tmpdir(), 'workshop-'));
test.after(() => rm(dir, { recursive: true, force: true }));
await build({ entryPoints: [resolve('worker/workshop.ts')], outdir: dir, bundle: true, platform: 'node', format: 'esm', outExtension: { '.js': '.mjs' }, logLevel: 'silent' });
const { handleWorkshop, gradesCsv, parseSeat, WORKSHOP_GRACE_MS } = await import(pathToFileURL(join(dir, 'workshop.mjs')).href);

/** D1 的最小模擬：prepare/bind/first/all/run、batch（同一個交易）。 */
function d1() {
  const db = new DatabaseSync(':memory:');
  db.exec('PRAGMA foreign_keys = ON');
  for (const f of ['0001_practice.sql', '0002_practice_question_hash.sql', '0003_practice_pass_rate.sql']) db.exec(readFileSync(`migrations/${f}`, 'utf8'));
  const api = { calls: 0, before: null };
  const hit = (sql) => {
    api.calls++;
    const f = api.before;
    if (f) f(sql);
  };
  const stmt = (sql, params = []) => ({
    sql,
    bind: (...v) => stmt(sql, v),
    first: async () => (hit(sql), db.prepare(sql).get(...params) ?? null),
    all: async () => (hit(sql), { results: db.prepare(sql).all(...params) }),
    run: async () => (hit(sql), { meta: { changes: Number(db.prepare(sql).run(...params).changes) } }),
    _exec: () => ({ meta: { changes: Number(db.prepare(sql).run(...params).changes) } }),
  });
  return Object.assign(api, {
    raw: db,
    prepare: (sql) => stmt(sql),
    async batch(list) {
      // 一個 batch 算一次 D1 呼叫；掛鉤看 batch 裡每一句（在交易開始前執行，模擬「交易前」別人剛寫入）
      api.calls++;
      for (const st of list) api.before?.(st.sql);
      db.exec('BEGIN');
      try {
        const out = list.map((s) => s._exec());
        db.exec('COMMIT');
        return out;
      } catch (e) {
        db.exec('ROLLBACK');
        throw e;
      }
    },
  });
}
function seedBank(db) {
  const ins = db.raw.prepare(
    "INSERT INTO bank_questions (id, source, source_set, year, num, book, chapter, topic, perf, codes, difficulty, pass_rate, empirical_difficulty, qtype, stem, options, answer, solution, steps, trap, image_key, image_hash, solution_image_key, solution_image_hash, content_hash, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'h', 0)",
  );
  const q = (id, num, answer, extra = {}) =>
    ins.run(id, extra.source ?? '會考', extra.set ?? '900', extra.year ?? 900, num, extra.book ?? 'B1', extra.chapter ?? '第1章', extra.topic ?? `題目${num}`, JSON.stringify(extra.perf ?? ['n-IV-2']), JSON.stringify(extra.codes ?? ['N-7-3']), extra.difficulty ?? '易', extra.passRate ?? null, extra.empirical ?? '', extra.qtype ?? 'choice', extra.stem ?? `題幹 ${num}`, JSON.stringify(extra.qtype === 'essay' ? [] : ['A', 'B', 'C', 'D']), answer, `詳解${num}`, JSON.stringify(['步驟一']), '易錯', `default/bank/${id}.png`, `hash-${id}`, extra.sol ? `default/bank/${id}_sol.png` : null, extra.sol ? `solhash-${id}` : null);
  q('900-01', 1, 'A', { passRate: 0.78, empirical: '高通過率(≥0.70)' });
  q('900-02', 2, 'C', { sol: true, passRate: 0.56, empirical: '中通過率(0.45-0.69)' });
  q('900-03', 3, 'D', { book: 'B2', chapter: '第2章', codes: ['A-7-5'], perf: ['a-IV-4'], difficulty: '難', passRate: 0.31, empirical: '低通過率(<0.45)', stem: '含 50% 的關鍵字' });
  q('HL1-01', 1, 'B', { source: '翰林', set: 'HL1', year: 110 });
  q('900-N1', 26, '(1) 3', { qtype: 'essay' });
  db.raw.prepare("INSERT INTO bank_codes (code, kind, text) VALUES ('N-7-3', 'content', '學習內容敘述')").run();
}
function fixture() {
  const db = d1();
  seedBank(db);
  const r2 = new Map([
    ['default/bank/900-01.png', 'img1'],
    ['default/bank/900-02.png', 'img2'],
    ['default/bank/900-02_sol.png', 'sol2'],
    ['default/bank/900-03.png', 'img3'],
    ['default/bank/HL1-01.png', 'imgHL'],
  ]);
  const PHOTOS = { async get(k) { return r2.has(k) ? { arrayBuffer: async () => new TextEncoder().encode(r2.get(k)).buffer, httpMetadata: { contentType: 'image/png' } } : null; } };
  let clock = Date.UTC(2026, 10, 26, 0, 0, 0);
  const who = {
    teacher: { user: { id: 't1', role: 'teacher', name: '老師' }, classes: [{ id: 'c801', name: '801', seats: 30 }, { id: 'c802', name: '802', seats: 28 }] },
    other: { user: { id: 't2', role: 'teacher', name: '別的老師' }, classes: [{ id: 'c999', name: '999', seats: 30 }] },
    s7: { user: { id: 's7', role: 'student', name: '7 號', classId: 'c801', seat: 7 }, classroom: { id: 'c801', name: '801', seats: 30 } },
    s8: { user: { id: 's8', role: 'student', name: '8 號', classId: 'c801', seat: 8 }, classroom: { id: 'c801', name: '801', seats: 30 } },
    x1: { user: { id: 'x1', role: 'student', name: '1 號', classId: 'c802', seat: 1 }, classroom: { id: 'c802', name: '802', seats: 28 } },
  };
  return {
    db,
    tick(ms) {
      clock += ms;
    },
    get now() {
      return clock;
    },
    async call(as, path, method = 'GET', body) {
      // 暫存、交卷要帶畫面上那份作答的 ID；測試沒寫時自動帶這位學生目前的作答
      const m = path.match(/^\/student\/([\w-]+)\/(answers|submit)$/);
      if (m && body && body.attemptId === undefined && who[as]?.user.seat) {
        const row = db.raw.prepare('SELECT id FROM practice_attempts WHERE assignment_id = ? AND seat = ?').get(m[1], who[as].user.seat);
        if (row) body = { ...body, attemptId: row.id };
      }
      const headers = { Origin: 'http://localhost' };
      if (method !== 'GET' && method !== 'DELETE') headers['Content-Type'] = 'application/json';
      const res = await handleWorkshop(new Request(`http://localhost/api/practice${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) }), { env: { DB: db, PHOTOS }, whoami: async () => (as ? who[as] : null), now: () => clock });
      const type = res.headers.get('Content-Type') || '';
      return { status: res.status, headers: res.headers, body: type.includes('json') ? await res.json() : await res.text() };
    },
  };
}
async function examAndAssign(f, opts = {}) {
  const exam = await f.call('teacher', '/exams', 'POST', { title: '測試卷', items: [{ questionId: '900-01' }, { questionId: '900-02', points: 2 }, { questionId: '900-03' }] });
  assert.equal(exam.status, 200, JSON.stringify(exam.body));
  const as = await f.call('teacher', '/assignments', 'POST', { examId: exam.body.exam.id, classIds: opts.classIds ?? ['c801'], opensAt: f.now, dueAt: f.now + 3600_000, reveal: opts.reveal ?? 'submit' });
  assert.equal(as.status, 200, JSON.stringify(as.body));
  const list = as.body.assignments;
  return { exam: exam.body.exam, assignment: list.find((a) => a.classId === (opts.classIds ?? ['c801'])[0]), assignments: list };
}

test('座號去前導零', () => {
  assert.equal(parseSeat('07'), 7);
  assert.equal(parseSeat(7), 7);
  assert.equal(parseSeat('0010'), 10);
  assert.throws(() => parseSeat('0'));
  assert.throws(() => parseSeat('abc'));
  assert.throws(() => parseSeat('101'));
});

test('沒登入 401、學生不能用老師的功能、老師不能用學生的功能', async () => {
  const f = fixture();
  assert.equal((await f.call(null, '/bank')).status, 401);
  assert.equal((await f.call('s7', '/bank')).status, 403);
  assert.equal((await f.call('s7', '/exams', 'POST', { title: 'x', items: [{ questionId: '900-01' }] })).status, 403);
  assert.equal((await f.call('teacher', '/student')).status, 403);
  // 寫入要同網站
  const res = await handleWorkshop(new Request('http://localhost/api/practice/exams', { method: 'POST', headers: { Origin: 'http://evil.example', 'Content-Type': 'application/json' }, body: '{}' }), { env: { DB: f.db }, whoami: async () => ({ user: { id: 't1', role: 'teacher' } }) });
  assert.equal(res.status, 403);
});

test('題庫篩選、關鍵字、課綱代碼、隨機抽題（只抽選擇題）', async () => {
  const f = fixture();
  const all = await f.call('teacher', '/bank');
  assert.equal(all.body.total, 5);
  assert.equal(all.body.items[0].source, '會考');
  assert.ok(all.body.items[0].image.startsWith('/api/practice/images/'));
  assert.equal((await f.call('teacher', '/bank?book=B2')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?code=a-IV-4')).body.total, 1, '學習表現代碼');
  assert.equal((await f.call('teacher', '/bank?code=N-7-3')).body.total, 4, '學習內容代碼');
  assert.equal((await f.call('teacher', '/bank?source=翰林')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?year=110')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?qtype=essay')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?passBand=high')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?passBand=mid')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?passBand=low')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?passBand=high')).body.items[0].passRate, 0.78);
  assert.equal((await f.call('teacher', '/bank?passBand=bad')).status, 400);
  assert.equal((await f.call('teacher', '/bank?difficulty=難')).body.total, 1);
  assert.equal((await f.call('teacher', '/bank?q=50%25')).body.total, 1, '% 不是萬用字元');
  assert.equal((await f.call('teacher', '/bank?q=_')).body.total, 0, '_ 不是萬用字元');
  assert.equal((await f.call('teacher', '/bank?size=2&page=2')).body.items.length, 2);
  const facets = (await f.call('teacher', '/bank/facets')).body;
  assert.equal(facets.total, 5);
  assert.deepEqual(facets.sources.map((s) => s.source), ['會考', '翰林']);
  assert.ok(facets.codes.find((c) => c.code === 'N-7-3' && c.text === '學習內容敘述'));
  const r = await f.call('teacher', '/bank/random', 'POST', { filter: { book: 'B1' }, count: 10, exclude: ['900-01'] });
  assert.deepEqual(r.body.ids.sort(), ['900-02', 'HL1-01']);
  assert.equal((await f.call('teacher', '/bank?year=abc')).status, 400);
});

test('組卷：非選題這階段不能出、題目不能重複、派過就不能改題目；別的老師看不到', async () => {
  const f = fixture();
  assert.equal((await f.call('teacher', '/exams', 'POST', { title: '卷', items: [{ questionId: '900-N1' }] })).status, 400);
  assert.equal((await f.call('teacher', '/exams', 'POST', { title: '卷', items: [{ questionId: '900-01' }, { questionId: '900-01' }] })).status, 400);
  assert.equal((await f.call('teacher', '/exams', 'POST', { title: '卷', items: [{ questionId: 'nope' }] })).status, 400);
  const { exam } = await examAndAssign(f);
  assert.equal((await f.call('other', `/exams/${exam.id}`)).status, 404);
  const put = await f.call('teacher', `/exams/${exam.id}`, 'PUT', { title: '改名', items: [{ questionId: '900-01' }] });
  assert.equal(put.status, 409);
  const rename = await f.call('teacher', `/exams/${exam.id}`, 'PUT', { title: '改名' });
  assert.equal(rename.body.exam.title, '改名');
  assert.equal((await f.call('teacher', `/exams/${exam.id}`, 'DELETE')).status, 409);
  const got = await f.call('teacher', `/exams/${exam.id}`);
  assert.equal(got.body.questions.length, 3);
  assert.equal(got.body.questions[1].answer, 'C', '老師看得到答案');
  // 派給不是自己的班
  assert.equal((await f.call('teacher', '/assignments', 'POST', { examId: exam.id, classIds: ['c999'], dueAt: f.now + 1000 })).status, 404);
  assert.equal((await f.call('other', '/assignments', 'POST', { examId: exam.id, classIds: ['c999'], dueAt: f.now + 1000 })).status, 404);
  assert.equal((await f.call('teacher', '/assignments', 'POST', { examId: exam.id, classIds: ['c801'], dueAt: f.now - 1 })).status, 400);
});

test('學生作答：交卷前拿不到答案與詳解；暫存可接續；交卷自動批改；0 分照樣顯示', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f, { classIds: ['c801', 'c802'] });
  const list = await f.call('s7', '/student');
  assert.equal(list.body.assignments.length, 1);
  assert.equal(list.body.assignments[0].status, 'open');
  // 別班的卷：404
  const other = (await f.call('x1', '/student')).body.assignments[0];
  assert.notEqual(other.id, assignment.id);
  assert.equal((await f.call('x1', `/student/${assignment.id}`)).status, 404);
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'A' })).status, 409, '還沒開始');
  const start = await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  assert.equal(start.status, 200);
  assert.equal(start.body.paper.length, 3);
  const text = JSON.stringify(start.body);
  for (const secret of ['correctAnswer', 'solution', 'steps', 'trap', '詳解', '"answer"', 'stem', '題幹']) assert.ok(!text.includes(secret), `交卷前不能有 ${secret}`);
  assert.ok(start.body.paper[0].image.includes(`a=${assignment.id}`));
  // 再按一次開始：同一份
  assert.equal((await f.call('s7', `/student/${assignment.id}/start`, 'POST', {})).body.startedAt, start.body.startedAt);
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'E' })).status, 400);
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 9, answer: 'A' })).status, 400);
  await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'B' });
  const saved = await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 2, answer: 'C' });
  assert.deepEqual(saved.body.answers, { 1: 'B', 2: 'C' });
  // 中途離開再回來
  const back = await f.call('s7', `/student/${assignment.id}`);
  assert.deepEqual(back.body.answers, { 1: 'B', 2: 'C' });
  assert.equal(back.body.result, undefined);
  // 清掉一題
  await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: null });
  // 交卷時把畫面上的答案一起帶來（第 3 題暫存還沒到）
  const sub = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'A', 2: 'C', 3: '' } });
  assert.equal(sub.status, 200);
  assert.equal(sub.body.result.score, 3);
  assert.equal(sub.body.result.maxScore, 4);
  assert.equal(sub.body.result.correct, 2);
  assert.equal(sub.body.result.items[2].answer, '');
  assert.equal(sub.body.result.items[2].isCorrect, false);
  assert.equal(sub.body.result.items[2].correctAnswer, 'D');
  assert.equal(sub.body.result.items[1].solutionImage.includes('kind=sol'), true);
  // 交卷後不能改、再交一次不變
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 3, answer: 'D' })).status, 409);
  const again = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 3: 'D' } });
  assert.equal(again.body.result.score, 3);
  // 全錯：0 分要是 0，不是空的
  await f.call('s8', `/student/${assignment.id}/start`, 'POST', {});
  const zero = await f.call('s8', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'D', 2: 'D', 3: 'A' } });
  assert.equal(zero.body.result.score, 0);
  const l8 = (await f.call('s8', '/student')).body.assignments[0];
  assert.equal(l8.status, 'submitted');
  assert.equal(l8.score, 0);
  // 老師成績
  const g = await f.call('teacher', `/assignments/${assignment.id}/grades`);
  assert.equal(g.status, 200);
  const s7 = g.body.students.find((s) => s.seat === 7);
  assert.equal(s7.score, 3);
  assert.equal(g.body.students.find((s) => s.seat === 8).score, 0);
  assert.equal(g.body.students.length, 30);
  assert.equal(g.body.items[0].correctRate, 0.5);
  assert.deepEqual(g.body.items[0].picks, { A: 1, D: 1 });
  assert.equal(g.body.items[2].correctRate, 0);
  assert.equal(g.body.average, (3 / 4 + 0) / 2);
  const csv = await f.call('teacher', `/assignments/${assignment.id}/grades.csv`);
  assert.equal(csv.status, 200);
  assert.ok(csv.body.replace(/^﻿/, '').startsWith('班級,座號'));
  assert.ok(csv.body.includes('801,8,已交卷'));
  assert.ok(csv.body.includes(',0,4,0%'), '0 分寫成 0');
  assert.ok(csv.body.includes('答對率'));
  // 別的老師看不到成績
  assert.equal((await f.call('other', `/assignments/${assignment.id}/grades`)).status, 404);
  // 重設 08 號（前導零）
  assert.equal((await f.call('teacher', `/assignments/${assignment.id}/attempts/08`, 'DELETE')).status, 200);
  assert.equal((await f.call('s8', '/student')).body.assignments[0].status, 'open');
});

test('同時交卷兩次：只寫一次逐題結果', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  const [a, b] = await Promise.all([
    f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'A' } }),
    f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'B' } }),
  ]);
  assert.equal(a.body.result.score, b.body.result.score);
  const n = f.db.raw.prepare('SELECT COUNT(*) AS n FROM practice_results').get().n;
  assert.equal(n, 3);
});

test('題目圖：學生只看得到自己班已開放卷子的題目；詳解圖等公布', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f, { reveal: 'due' });
  assert.equal((await f.call('teacher', '/images/HL1-01')).status, 200);
  assert.equal((await f.call('s7', `/images/HL1-01?a=${assignment.id}`)).status, 404, '不在卷子裡');
  assert.equal((await f.call('s7', '/images/900-01')).status, 404, '沒帶派卷');
  assert.equal((await f.call('x1', `/images/900-01?a=${assignment.id}`)).status, 404, '別班');
  const img = await f.call('s7', `/images/900-01?a=${assignment.id}`);
  assert.equal(img.status, 200);
  assert.equal(img.headers.get('Cache-Control'), 'private, no-store');
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 403);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  const sub = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'A', 2: 'C', 3: 'D' } });
  // 截止後才公布：交卷後只看到分數，看不到正解與詳解
  assert.equal(sub.body.result.score, 4);
  assert.equal(sub.body.result.revealed, false);
  assert.ok(!JSON.stringify(sub.body).includes('correctAnswer'));
  assert.ok(!JSON.stringify(sub.body).includes('詳解'));
  assert.ok(sub.body.result.items.every((x) => x.isCorrect === null && x.earned === null), '逐題對錯也不能先給');
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 403);
  f.tick(3600_000 + 5_000); // 截止後寬限內：別人還能改答案，還不公布
  assert.equal((await f.call('s7', `/student/${assignment.id}`)).body.result.revealed, false);
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 403);
  f.tick(WORKSHOP_GRACE_MS);
  const after = await f.call('s7', `/student/${assignment.id}`);
  assert.equal(after.body.result.revealed, true);
  assert.equal(after.body.result.items[1].solution, '詳解2');
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 200);
});

test('還沒開放不能作答；截止後系統用暫存收卷；沒作答的人截止後不能開始', async () => {
  const f = fixture();
  const exam = (await f.call('teacher', '/exams', 'POST', { title: '晚開', items: [{ questionId: '900-01' }, { questionId: '900-02' }] })).body.exam;
  const a = (await f.call('teacher', '/assignments', 'POST', { examId: exam.id, classIds: ['c801'], opensAt: f.now + 60_000, dueAt: f.now + 120_000 })).body.assignments[0];
  assert.equal((await f.call('s7', '/student')).body.assignments[0].status, 'upcoming');
  assert.equal((await f.call('s7', `/student/${a.id}/start`, 'POST', {})).status, 403);
  assert.equal((await f.call('s7', `/images/900-01?a=${a.id}`)).status, 404, '還沒開放看不到圖');
  f.tick(60_000);
  await f.call('s7', `/student/${a.id}/start`, 'POST', {});
  await f.call('s7', `/student/${a.id}/answers`, 'PUT', { position: 1, answer: 'A' });
  f.tick(60_000 + 10_000); // 截止後 10 秒（寬限內）：還能交、還能改
  assert.equal((await f.call('s7', `/student/${a.id}/answers`, 'PUT', { position: 2, answer: 'C' })).status, 200);
  assert.equal((await f.call('s8', `/student/${a.id}/start`, 'POST', {})).status, 409, '截止後不能開始');
  f.tick(WORKSHOP_GRACE_MS);
  assert.equal((await f.call('s7', `/student/${a.id}/answers`, 'PUT', { position: 2, answer: 'D' })).status, 409);
  const g = await f.call('teacher', `/assignments/${a.id}/grades`);
  const s7 = g.body.students.find((s) => s.seat === 7);
  assert.equal(s7.status, 'submitted');
  assert.equal(s7.autoSubmitted, true);
  assert.equal(s7.score, 2);
  assert.equal((await f.call('s8', '/student')).body.assignments[0].status, 'closed');
  // 延長截止：沒交的人可以開始
  const patched = await f.call('teacher', `/assignments/${a.id}`, 'PATCH', { dueAt: f.now + 600_000 });
  assert.equal(patched.status, 200);
  assert.equal((await f.call('s8', `/student/${a.id}/start`, 'POST', {})).status, 200);
  // 刪除派卷：作答一起刪
  assert.equal((await f.call('teacher', `/assignments/${a.id}`, 'DELETE')).status, 200);
  assert.equal(f.db.raw.prepare('SELECT COUNT(*) AS n FROM practice_attempts').get().n, 0);
  assert.equal(f.db.raw.prepare('SELECT COUNT(*) AS n FROM practice_results').get().n, 0);
  assert.equal((await f.call('teacher', `/exams/${exam.id}`, 'DELETE')).status, 200);
});

test('班級刪掉的派卷：老師清單標示，學生端沒有', async () => {
  const f = fixture();
  await examAndAssign(f, { classIds: ['c802'] });
  const list = await f.call('teacher', '/assignments');
  assert.equal(list.body.assignments[0].classMissing, undefined);
  const res = await handleWorkshop(new Request('http://localhost/api/practice/assignments', { headers: { Origin: 'http://localhost' } }), { env: { DB: f.db }, whoami: async () => ({ user: { id: 't1', role: 'teacher' }, classes: [] }) });
  const body = await res.json();
  assert.equal(body.assignments[0].classMissing, true);
});

test('CSV 防公式注入', () => {
  const csv = gradesCsv({ assignment: { className: '=cmd', title: 't' }, items: [], students: [{ seat: 1, status: 'none' }], average: null });
  assert.ok(csv.includes("'=cmd"));
});

test('沒有 D1 綁定：503 說明', async () => {
  const res = await handleWorkshop(new Request('http://localhost/api/practice/bank'), { env: {}, whoami: async () => ({ user: { id: 't1', role: 'teacher' }, classes: [] }) });
  assert.equal(res.status, 503);
});

test('暫存回覆成功的答案一定進收卷結果（交卷不帶答案、系統收卷都一樣）', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  await f.call('s8', `/student/${assignment.id}/start`, 'POST', {});
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'A' })).status, 200);
  const sub = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', {});
  assert.equal(sub.body.result.score, 1);
  assert.equal(sub.body.result.items[0].answer, 'A');
  assert.equal((await f.call('s8', `/student/${assignment.id}/answers`, 'PUT', { position: 3, answer: 'D' })).status, 200);
  f.tick(3600_000 + WORKSHOP_GRACE_MS + 1);
  const g = await f.call('teacher', `/assignments/${assignment.id}/grades`);
  const s8 = g.body.students.find((s) => s.seat === 8);
  assert.equal(s8.score, 1);
  assert.equal(s8.answers['3'], 'D');
  assert.equal(s8.autoSubmitted, true);
});

test('整班逾期：第一次開成績的 D1 呼叫次數固定，不隨人數增加', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  const ins = f.db.raw.prepare('INSERT INTO practice_attempts (id, assignment_id, class_id, seat, started_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)');
  const dr = f.db.raw.prepare('INSERT INTO practice_drafts (attempt_id, position, answer, updated_at) VALUES (?, ?, ?, 0)');
  for (let seat = 1; seat <= 30; seat++) {
    ins.run(`t${seat}`, assignment.id, 'c801', seat, f.now, f.now);
    dr.run(`t${seat}`, 1, seat % 2 ? 'A' : 'B');
  }
  f.tick(3600_000 + WORKSHOP_GRACE_MS + 1);
  f.db.calls = 0;
  const g = await f.call('teacher', `/assignments/${assignment.id}/grades`);
  assert.equal(g.status, 200);
  assert.ok(f.db.calls <= 10, `D1 呼叫 ${f.db.calls} 次`);
  assert.equal(g.body.students.filter((s) => s.status === 'submitted').length, 30);
  assert.equal(g.body.items[0].correctRate, 0.5);
  assert.equal(f.db.raw.prepare('SELECT COUNT(*) AS n FROM practice_results').get().n, 90);
});

test('延長截止和系統收卷同時發生：收卷在交易裡看最新的截止時間', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  f.tick(3600_000 + WORKSHOP_GRACE_MS + 1);
  // 老師在系統讀到舊截止時間之後、收卷寫入之前延長
  let done = false;
  f.db.before = (sql) => {
    if (!done && sql.startsWith('UPDATE practice_attempts SET submitted_at')) {
      done = true;
      f.db.raw.prepare('UPDATE practice_assignments SET due_at = ? WHERE id = ?').run(f.now + 600_000, assignment.id);
    }
  };
  const v = await f.call('s7', `/student/${assignment.id}`);
  f.db.before = null;
  assert.ok(done);
  assert.equal(v.body.result, undefined, '延長後不該被收卷');
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'A' })).status, 200);
});

test('改考卷題目和派卷同時發生：題目不會在派出後被換掉', async () => {
  const f = fixture();
  const exam = (await f.call('teacher', '/exams', 'POST', { title: '卷', items: [{ questionId: '900-01' }] })).body.exam;
  let done = false;
  f.db.before = (sql) => {
    if (!done && sql.startsWith('UPDATE practice_exams SET title')) {
      done = true;
      f.db.raw.prepare("INSERT INTO practice_assignments (id, exam_id, owner_id, class_id, title, opens_at, due_at, created_at) VALUES ('x', ?, 't1', 'c801', '卷', 0, 9e15, 0)").run(exam.id);
    }
  };
  const r = await f.call('teacher', `/exams/${exam.id}`, 'PUT', { title: '改', items: [{ questionId: '900-02' }] });
  f.db.before = null;
  assert.equal(r.status, 409);
  const items = f.db.raw.prepare('SELECT question_id FROM practice_exam_items WHERE exam_id = ?').all(exam.id);
  assert.deepEqual(items.map((i) => i.question_id), ['900-01']);
});

test('班級刪掉的派卷：只能刪除', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f, { classIds: ['c802'] });
  const as = (path, method = 'GET', body) =>
    handleWorkshop(new Request(`http://localhost/api/practice${path}`, { method, headers: { Origin: 'http://localhost', ...(body ? { 'Content-Type': 'application/json' } : {}) }, body: body ? JSON.stringify(body) : undefined }), { env: { DB: f.db }, whoami: async () => ({ user: { id: 't1', role: 'teacher' }, classes: [] }) });
  assert.equal((await as(`/assignments/${assignment.id}/grades`)).status, 409);
  assert.equal((await as(`/assignments/${assignment.id}`, 'PATCH', { dueAt: f.now + 9e6 })).status, 409);
  assert.equal((await as(`/assignments/${assignment.id}`, 'DELETE')).status, 200);
});

test('暫存、交卷要帶自己這份作答的 ID；舊畫面（重新作答後）的請求回 409', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  const first = (await f.call('s7', `/student/${assignment.id}/start`, 'POST', {})).body;
  assert.ok(first.attemptId);
  assert.equal((await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { position: 1, answer: 'A', attemptId: 'other' })).status, 409);
  await f.call('teacher', `/assignments/${assignment.id}/attempts/7`, 'DELETE');
  const second = (await f.call('s7', `/student/${assignment.id}/start`, 'POST', {})).body;
  assert.notEqual(second.attemptId, first.attemptId);
  assert.equal((await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { attemptId: first.attemptId })).status, 409);
  assert.equal((await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { attemptId: second.attemptId })).status, 200);
});

test('畫面倒數到 0 自動送出（timeUp）：老師剛延長就不收，回作答中與新的截止時間', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  f.tick(3600_000);
  f.db.raw.prepare('UPDATE practice_assignments SET due_at = ? WHERE id = ?').run(f.now + 600_000, assignment.id);
  const r = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { timeUp: true, answers: {} });
  assert.equal(r.status, 200);
  assert.equal(r.body.result, undefined);
  assert.equal(r.body.assignment.status, 'started');
  assert.equal(r.body.assignment.dueAt, f.now + 600_000);
  f.tick(600_000);
  const done = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { timeUp: true, answers: {} });
  assert.ok(done.body.result);
  assert.equal(done.body.autoSubmitted, true);
});

test('交卷後題庫修正了這一題：結果頁標示 revised', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'A' } });
  f.db.raw.prepare("UPDATE bank_questions SET content_hash = 'h2', solution = '修正後' WHERE id = '900-01'").run();
  const v = (await f.call('s7', `/student/${assignment.id}`)).body;
  assert.equal(v.result.items[0].revised, true);
  assert.equal(v.result.items[0].correctAnswer, 'A', '正解是交卷時凍結的');
  assert.equal(v.result.items[0].solution, '', '對不上的詳解不給');
  assert.equal(v.result.items[1].solution, '詳解2');
  assert.equal(v.result.items[1].revised, undefined);
});

test('倒數交卷時老師剛好延長（交易前才延長）：不收卷、回新的截止時間，帶來的答案存成暫存，下次交卷照算', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  f.tick(3600_000);
  let done = false;
  f.db.before = (sql) => {
    if (!done && sql.startsWith('UPDATE practice_attempts SET submitted_at')) {
      done = true;
      f.db.raw.prepare('UPDATE practice_assignments SET due_at = ? WHERE id = ?').run(f.now + 600_000, assignment.id);
    }
  };
  const r = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { timeUp: true, answers: { 1: 'A' } });
  f.db.before = null;
  assert.ok(done);
  assert.equal(r.body.result, undefined);
  assert.equal(r.body.assignment.dueAt, f.now + 600_000, '回應是新的截止時間');
  assert.equal(r.body.answers['1'], 'A', '帶來的答案存成暫存');
  const sub = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: {} });
  assert.equal(sub.body.result.score, 1);
});

test('交卷途中老師重設、學生又重開一份：舊的請求回 409，不會被當成延長', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  const first = (await f.call('s7', `/student/${assignment.id}/start`, 'POST', {})).body;
  let done = false;
  f.db.before = (sql) => {
    if (!done && sql.startsWith('UPDATE practice_attempts SET submitted_at')) {
      done = true;
      f.db.raw.prepare('DELETE FROM practice_attempts WHERE id = ?').run(first.attemptId);
      f.db.raw.prepare('INSERT INTO practice_attempts (id, assignment_id, class_id, seat, started_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)').run('new', assignment.id, 'c801', 7, f.now, f.now);
    }
  };
  const r = await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { attemptId: first.attemptId, answers: {} });
  f.db.before = null;
  assert.equal(r.status, 409);
  assert.equal(f.db.raw.prepare("SELECT submitted_at FROM practice_attempts WHERE id = 'new'").get().submitted_at, null, '新的一份沒有被交掉');
});

test('同時交兩份不同的送件：成績只對應其中一份，不會合併', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  const [a, b] = await Promise.all([
    f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 1: 'A' } }),
    f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: { 2: 'C' } }),
  ]);
  assert.equal(a.body.result.score, b.body.result.score);
  assert.ok([1, 2].includes(a.body.result.score), `得分 ${a.body.result.score}（1 或 2，不能是 3）`);
  const drafts = f.db.raw.prepare('SELECT COUNT(*) AS n FROM practice_drafts').get().n;
  assert.equal(drafts, 1, '後到的那一份沒有寫進暫存');
});

test('暫存途中老師重設、又重開一份：舊的暫存請求回 409', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  const first = (await f.call('s7', `/student/${assignment.id}/start`, 'POST', {})).body;
  let done = false;
  f.db.before = (sql) => {
    if (!done && sql.startsWith('INSERT INTO practice_drafts')) {
      done = true;
      f.db.raw.prepare('DELETE FROM practice_attempts WHERE id = ?').run(first.attemptId);
      f.db.raw.prepare('INSERT INTO practice_attempts (id, assignment_id, class_id, seat, started_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)').run('new', assignment.id, 'c801', 7, f.now, f.now);
    }
  };
  const r = await f.call('s7', `/student/${assignment.id}/answers`, 'PUT', { attemptId: first.attemptId, position: 1, answer: 'A' });
  f.db.before = null;
  assert.equal(r.status, 409);
});

test('交卷後題庫改過的題目：詳解圖也不給', async () => {
  const f = fixture();
  const { assignment } = await examAndAssign(f);
  await f.call('s7', `/student/${assignment.id}/start`, 'POST', {});
  await f.call('s7', `/student/${assignment.id}/submit`, 'POST', { answers: {} });
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 200);
  f.db.raw.prepare("UPDATE bank_questions SET content_hash = 'h2' WHERE id = '900-02'").run();
  assert.equal((await f.call('s7', `/images/900-02?a=${assignment.id}&kind=sol`)).status, 403);
});
