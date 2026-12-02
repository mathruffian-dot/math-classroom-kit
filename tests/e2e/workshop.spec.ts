// 數感練功坊（第一階段，選擇題）：老師組卷 → 派給 DEMO801 → 學生（獨立的瀏覽器）作答、中途離開再接續 → 交卷 → 看結果與詳解 → 老師看成績、下載 CSV。
// 題庫是 tests/fixtures/practice-bank 的自編假題目（playwright.config.ts 啟動前匯入暫存的本機 D1／R2）。
import { test, expect, type BrowserContext, type Page } from '@playwright/test';

import { expectTeacherHome } from './helpers';
const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const shots = process.env.MCK_SHOT_DIR;
const contexts: BrowserContext[] = [];
const cleanup: (() => Promise<unknown>)[] = [];
test.afterEach(async () => {
  // 清理全部做完，最後再一起回報失敗（不吞掉錯誤）
  const errors: unknown[] = [];
  for (const f of cleanup.splice(0).reverse()) await f().catch((e) => errors.push(e));
  await Promise.all(contexts.splice(0).map((c) => c.close()));
  if (errors.length) throw new Error(`清理失敗：${errors.map(String).join('；')}`);
});
const okDelete = async (r: Promise<{ ok(): boolean; status(): number }>) => {
  const res = await r;
  if (!res.ok() && res.status() !== 404) throw new Error(`刪除失敗 ${res.status()}`);
};

async function teacherLogin(page: Page) {
  await page.goto('/');
  await page.getByLabel('帳號').fill('teacher');
  await page.getByLabel('密碼').fill('11235813');
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expectTeacherHome(page);
}
/**
 * 測試用的班級：自己啟動的測試伺服器上，示範班 DEMO801 沒開個人識別碼就直接用（不改它的設定）；
 * 否則（重用別人的開發伺服器、或示範班開了識別碼）另外建一個測試班，測完刪掉，不動示範班。
 */
async function testClass(page: Page, useDemo = true): Promise<{ id: string; name: string; code: string }> {
  const headers = { Origin: baseURL };
  const demo = (await (await page.request.get('/api/dashboard')).json()).classes.find((c: { code: string }) => c.code === 'DEMO801');
  // 只有在這次測試自己啟動、只有測試題庫的伺服器上才用示範班（重用別人的開發伺服器時，示範班的學生不會看到測試卷）
  const facets = await (await page.request.get('/api/practice/bank/facets')).json();
  const ownServer = facets.total === 7 && facets.sources.some((x: { sets: string[] }) => x.sets.includes('T1'));
  // 只看題庫分不出伺服器是不是這次測試啟動的：預設一律建測試班；確定是自己的測試伺服器時可設 MCK_E2E_USE_DEMO801=1 改派示範班
  if (useDemo && process.env.MCK_E2E_USE_DEMO801 === '1' && ownServer && demo && !demo.requireCode) return demo;
  const r = await page.request.post('/api/classes', { headers, data: { name: `E2E 練功坊 ${Date.now() % 100000}`, seats: 40 } });
  expect(r.ok()).toBeTruthy();
  const cl = (await r.json()).classroom;
  cleanup.push(() => okDelete(page.request.delete(`/api/classes/${cl.id}`, { headers })));
  return cl;
}
async function studentLogin(page: Page, seat: number, code: string) {
  await page.goto('/#/student');
  await page.getByRole('button', { name: '學生' }).click();
  await page.getByLabel('班級代碼').fill(code);
  await page.getByLabel('座號').fill(String(seat));
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
}
/** 整頁不能捲動（iPad、手機的既有規則）。 */
async function noPageScroll(page: Page) {
  const r = await page.evaluate(() => ({ h: document.documentElement.scrollHeight, vh: innerHeight, app: document.querySelector('#app')!.scrollHeight - document.querySelector('#app')!.clientHeight }));
  expect(r.h).toBeLessThanOrEqual(r.vh + 1);
  expect(r.app).toBeLessThanOrEqual(1);
}

test('練功坊：老師組卷派卷、學生作答接續交卷看詳解、老師看成績', async ({ browser }) => {
  test.setTimeout(120_000);
  const headers = { Origin: baseURL };
  const teacher = await browser.newContext({ baseURL, viewport: { width: 1440, height: 900 }, acceptDownloads: true });
  contexts.push(teacher);
  const tp = await teacher.newPage();
  await teacherLogin(tp);
  const cl = await testClass(tp);

  // 1. 題庫：預設只列選擇題；看詳解；勾 3 題、存成考卷
  await tp.goto('/#/workshop');
  await expect(tp.getByTestId('ws-total')).toHaveText('共 6 題');
  await tp.getByTestId('ws-filter-book').selectOption('B2');
  await expect(tp.getByTestId('ws-total')).toHaveText('共 1 題');
  await tp.getByTestId('ws-filter-book').selectOption('');
  await expect(tp.getByTestId('ws-total')).toHaveText('共 6 題');
  await tp.getByTestId('ws-q').first().locator('.ws-thumb').click();
  await expect(tp.getByTestId('ws-detail-answer')).toHaveText('(A)');
  await tp.getByRole('button', { name: '關閉對話框' }).click();
  for (let i = 0; i < 3; i++) await tp.getByTestId('ws-add').first().click();
  await expect(tp.getByTestId('ws-cart-item')).toHaveCount(3);
  const title = `E2E 練功卷 ${Date.now() % 100000}`;
  await tp.getByTestId('ws-title').fill(title);
  if (shots) await tp.screenshot({ path: `${shots}/workshop-bank.png` });
  const saved0 = tp.waitForResponse((r) => r.url().endsWith('/api/practice/exams') && r.request().method() === 'POST');
  await tp.getByTestId('ws-save').click();
  const examId = (await (await saved0).json()).exam.id;
  // 先登記清理（後面的步驟失敗也會刪）
  cleanup.push(() => okDelete(tp.request.delete(`/api/practice/exams/${examId}`, { headers })));
  const examRow = tp.getByTestId('ws-exam-row').filter({ hasText: title });
  await expect(examRow).toHaveCount(1);

  // 2. 派給 DEMO801
  await examRow.getByTestId('ws-assign').click();
  const form = tp.getByTestId('ws-assign-form');
  await form.getByLabel(cl.name, { exact: false }).check();
  const assigned = tp.waitForResponse((r) => r.url().endsWith('/api/practice/assignments') && r.request().method() === 'POST');
  await tp.getByTestId('ws-assign-go').click();
  const assignmentId = (await (await assigned).json()).assignments[0].id;
  cleanup.push(() => okDelete(tp.request.delete(`/api/practice/assignments/${assignmentId}`, { headers })));
  const asRow = tp.getByTestId('ws-assignment-row').filter({ hasText: title });
  await expect(asRow).toHaveCount(1);

  // 3. 學生（獨立 context，iPad 直向）：等待室看到練功坊
  const student = await browser.newContext({ baseURL, viewport: { width: 820, height: 1180 }, hasTouch: true });
  contexts.push(student);
  const sp = await student.newPage();
  sp.on('dialog', (d) => void d.accept());
  await studentLogin(sp, 33, cl.code);
  await expect(sp.getByTestId('ws-mine')).toBeVisible();
  const mineItem = sp.getByTestId('ws-mine-item').filter({ hasText: title });
  await expect(mineItem).toHaveCount(1);
  await mineItem.click();
  await expect(sp.getByTestId('ws-intro')).toBeVisible();
  // 交卷前的回應不能有答案、詳解
  const started = sp.waitForResponse((r) => r.url().includes(`/api/practice/student/${assignmentId}/start`));
  await sp.getByTestId('ws-start').click();
  const startBody = await (await started).text();
  for (const secret of ['correctAnswer', 'solution', 'trap', '測試詳解']) expect(startBody).not.toContain(secret);
  await expect(sp.getByTestId('ws-qnum')).toHaveText('第 1 題');
  await expect(sp.getByTestId('ws-qimg')).toBeVisible();
  expect(await sp.getByTestId('ws-qimg').evaluate((img: HTMLImageElement) => img.naturalWidth)).toBeGreaterThan(0);
  await noPageScroll(sp);
  if (shots) await sp.screenshot({ path: `${shots}/workshop-take-ipad.png` });
  const saved = () => sp.waitForResponse((r) => r.url().includes('/answers') && r.request().method() === 'PUT');
  let w = saved();
  await sp.getByTestId('ws-choice-A').click();
  await w;
  await sp.getByTestId('ws-next').click();
  w = saved();
  await sp.getByTestId('ws-choice-D').click();
  await w;
  // 中途離開再回來：接續到第 3 題、前兩題的答案還在
  await sp.getByRole('button', { name: '先離開（答案已自動存）' }).click();
  await expect(sp.getByTestId('ws-mine')).toBeVisible();
  await expect(sp.getByTestId('ws-mine').locator('li').filter({ hasText: title })).toContainText('作答中');
  await mineItem.click();
  // 已經開始過：直接回到作答畫面，停在第一題還沒作答的
  await expect(sp.getByTestId('ws-qnum')).toHaveText('第 3 題');
  await expect(sp.locator('.ws-dot.done')).toHaveCount(2);
  await sp.getByTestId('ws-choice-B').click();
  await sp.getByTestId('ws-submit').click();
  await expect(sp.getByTestId('ws-result')).toBeVisible();
  await expect(sp.getByTestId('ws-result-score')).toHaveText('2 / 3 分');
  await expect(sp.getByTestId('ws-correct')).toHaveText('(A)');
  await expect(sp.getByTestId('ws-solution')).toContainText('測試詳解');
  await sp.locator('.ws-dot').nth(1).click();
  await expect(sp.getByTestId('ws-your')).toHaveText('(D)');
  await expect(sp.getByTestId('ws-correct')).toHaveText('(C)');
  await noPageScroll(sp);
  if (shots) await sp.screenshot({ path: `${shots}/workshop-result-ipad.png` });
  // 手機也不捲整頁
  await sp.setViewportSize({ width: 375, height: 667 });
  await noPageScroll(sp);
  if (shots) await sp.screenshot({ path: `${shots}/workshop-result-phone.png` });

  // 4. 老師看成績、逐題答對率、下載 CSV
  await tp.goto('/#/workshop/assign');
  await asRow.getByTestId('ws-grades').click();
  const row = tp.locator('[data-testid="ws-grade-row"][data-seat="33"]');
  await expect(row.getByTestId('ws-score')).toHaveText('2 / 3');
  await expect(row.locator('.ws-cell.no')).toHaveText('D');
  await expect(tp.getByTestId('ws-average')).toHaveText('67%');
  if (shots) await tp.screenshot({ path: `${shots}/workshop-grades.png` });
  const download = tp.waitForEvent('download');
  await tp.getByTestId('ws-csv').click();
  const file = await download;
  const csv = await (await file.createReadStream()).toArray().then((b) => Buffer.concat(b).toString('utf8'));
  expect(csv).toContain('33,已交卷');
  expect(file.suggestedFilename()).toContain('E2E');
});

test('練功坊：手機作答畫面不用捲動；學生不能用老師的 API、沒登入不能讀', async ({ browser }) => {
  const headers = { Origin: baseURL };
  const teacher = await browser.newContext({ baseURL });
  contexts.push(teacher);
  const tp = await teacher.newPage();
  await teacherLogin(tp);
  const cl = await testClass(tp, false);
  const exam = (await (await tp.request.post('/api/practice/exams', { headers, data: { title: '手機卷', items: [{ questionId: 'T1-02' }, { questionId: 'T1-03' }] } })).json()).exam;
  cleanup.push(() => okDelete(tp.request.delete(`/api/practice/exams/${exam.id}`, { headers })));
  const res = await tp.request.post('/api/practice/assignments', { headers, data: { examId: exam.id, classIds: [cl.id], dueAt: Date.now() + 3600_000 } });
  const a = (await res.json()).assignments[0];
  cleanup.push(() => okDelete(tp.request.delete(`/api/practice/assignments/${a.id}`, { headers })));
  // 老師端 API 不能被學生用
  const student = await browser.newContext({ baseURL, viewport: { width: 375, height: 667 }, hasTouch: true, isMobile: true });
  contexts.push(student);
  const sp = await student.newPage();
  await studentLogin(sp, 34, cl.code);
  await expect(sp.getByTestId('ws-mine')).toBeVisible();
  expect((await sp.request.get('/api/practice/bank')).status()).toBe(403);
  expect((await sp.request.get(`/api/practice/assignments/${a.id}/grades`)).status()).toBe(403);
  await sp.getByTestId('ws-mine-item').filter({ hasText: '手機卷' }).click();
  await sp.getByTestId('ws-start').click();
  await expect(sp.getByTestId('ws-qimg')).toBeVisible();
  await noPageScroll(sp);
  if (shots) await sp.screenshot({ path: `${shots}/workshop-take-phone.png` });
  // 沒登入：401
  const anon = await browser.newContext({ baseURL });
  contexts.push(anon);
  expect((await anon.request.get(`/api/practice/student/${a.id}`)).status()).toBe(401);
  expect((await anon.request.get('/api/practice/images/T1-02')).status()).toBe(401);
});
