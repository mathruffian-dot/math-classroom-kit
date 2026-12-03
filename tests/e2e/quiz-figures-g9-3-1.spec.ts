// 老師 2026-11-27 上九上 3-1：課後檢核「需要圖的題目沒有圖」。逐堂檢查學生端（獨立 browser context）：
// 題庫裡有附圖的每一題，學生作答卡都要真的顯示圖（img 載入成功、看得到）。也檢查單元總測驗（12 題）。
import { test, expect, type Browser, type BrowserContext, type Page } from '@playwright/test';
import { openAllCourses } from './helpers';
import { mkdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const screenshots = resolve('artifacts/screenshots/g9-3-1-quiz');
const contexts: BrowserContext[] = [];
const cleanup: { context: BrowserContext; id: string }[] = [];

async function surface(browser: Browser, width: number, height: number, touch = false) {
  const context = await browser.newContext({ baseURL, viewport: { width, height }, hasTouch: touch, deviceScaleFactor: 1 });
  contexts.push(context);
  return { context, page: await context.newPage() };
}
test.afterEach(async () => {
  for (const r of cleanup.splice(0)) await r.context.request.delete(`/api/sessions/${r.id}`, { headers: { Origin: baseURL }, data: {} });
  await Promise.all(contexts.splice(0).map((c) => c.close()));
});

type Bank = { slots: { id: string; variants: { stem: string; figure?: string }[] }[] };
const stemsWithFigure = new Set<string>();
const stemsAll = new Set<string>();
test.beforeAll(async () => {
  for (const k of 'abcde') {
    const bank = JSON.parse(await readFile(resolve(`content/quizzes/g9-3-1${k}.json`), 'utf8')) as Bank;
    for (const s of bank.slots) for (const v of s.variants) {
      stemsAll.add(v.stem);
      if (v.figure) stemsWithFigure.add(v.stem);
    }
  }
});

async function teacherStart(browser: Browser, title: string) {
  const t = await surface(browser, 1440, 900);
  await t.page.goto('/');
  await t.page.getByLabel('帳號').fill('teacher');
  await t.page.getByLabel('密碼').fill('11235813');
  await t.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await openAllCourses(t.page);
  const cl = (await (await t.page.request.get('/api/dashboard')).json()).classes.find((c: { code: string }) => c.code === 'DEMO801');
  await t.page.request.patch(`/api/classes/${cl.id}`, { headers: { Origin: baseURL }, data: { requireCode: false } });
  await t.page.getByTestId('lesson-card').filter({ hasText: title }).getByRole('button', { name: '開始上課' }).click();
  await t.page.locator('#start-form select').selectOption('demo-class');
  await t.page.locator('#start-form').getByRole('button', { name: '開始上課' }).click();
  await expect(t.page.getByTestId('session-slide')).toBeVisible();
  const sid = t.page.url().split('/session/')[1];
  cleanup.push({ context: t.context, id: sid });
  return { t, sid };
}

/** 學生逐題作答：每一題題幹若在題庫裡有附圖，作答卡就要顯示那張圖。回傳題數。 */
async function walk(s: Page, tag: string) {
  await expect(s.getByTestId('quiz-card')).toBeVisible();
  const n = await s.locator('.quiz-dot').count();
  let withFig = 0;
  for (let i = 0; i < n; i++) {
    await expect(s.locator('.quiz-dot').nth(i)).toHaveClass(/current/);
    await s.waitForTimeout(500);
    const stem = await s.locator('.quiz-card .quiz-stem').innerText();
    const fig = s.locator('.quiz-card img.quiz-figure');
    const shown = (await fig.count()) > 0;
    // 題幹在畫面上是 KaTeX 排版，比對題庫原文改用「有沒有附圖」的題數與每題的附圖是否載入成功
    if (shown) {
      withFig++;
      await expect(fig).toBeVisible();
      const r = await fig.evaluate((img: HTMLImageElement) => ({ ok: img.complete && img.naturalWidth > 0, w: img.getBoundingClientRect().width, h: img.getBoundingClientRect().height }));
      expect(r.ok, `${tag} 第 ${i + 1} 題附圖載入`).toBe(true);
      expect(r.w, `${tag} 第 ${i + 1} 題附圖寬`).toBeGreaterThan(150);
      expect(r.h, `${tag} 第 ${i + 1} 題附圖高`).toBeGreaterThan(80);
    } else {
      // 沒顯示圖的題目：題幹不能是「如圖…」
      expect(stem, `${tag} 第 ${i + 1} 題沒有圖卻寫如圖`).not.toMatch(/如圖|下圖|圖中/);
    }
    await s.screenshot({ path: resolve(screenshots, `${tag}-${String(i + 1).padStart(2, '0')}.png`) });
    if (i === n - 1) break;
    await expect(async () => {
      await s.getByTestId('quiz-option-0').click();
      await expect(s.locator('.quiz-dot').nth(i)).toHaveClass(/done/, { timeout: 1500 });
    }).toPass({ timeout: 15_000 });
    await expect(async () => {
      await s.getByTestId('conf-sure').click();
      await expect(s.locator('.quiz-dot').nth(i + 1)).toHaveClass(/current/, { timeout: 1500 });
    }).toPass({ timeout: 15_000 });
  }
  return { n, withFig };
}

const LESSONS = [
  { k: 'a', title: '3-1 證明與推理（1）', figs: 10 },
  { k: 'b', title: '3-1 證明與推理（2）', figs: 10 },
  { k: 'c', title: '3-1 證明與推理（3）', figs: 10 },
  { k: 'd', title: '3-1 證明與推理（4）', figs: 0 },
  { k: 'e', title: '3-1 證明與推理（5）', figs: 2 },
];

for (const L of LESSONS)
  test(`g9-3-1${L.k}: every quiz question with a figure shows it on the student iPad`, async ({ browser }) => {
    test.setTimeout(180_000);
    await mkdir(screenshots, { recursive: true });
    const { t, sid } = await teacherStart(browser, L.title);
    const st = await surface(browser, 1180, 820, true);
    await st.page.goto('/#/student');
    await st.page.getByLabel('座號').fill('31');
    await st.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
    await expect(st.page.getByTestId('session-slide')).toBeVisible();
    const slides = (await (await t.page.request.get(`/api/sessions/${sid}`)).json()).lesson.slides;
    await t.page.locator('.slide-dots button').nth(slides.findIndex((x: { quizPage?: boolean }) => x.quizPage)).click();
    await t.page.getByTestId('quiz-class').click();
    const r = await walk(st.page, `g9-3-1${L.k}`);
    expect(r.n).toBe(10);
    expect(r.withFig).toBe(L.figs);

    if (L.k === 'e') {
      // 單元總測驗（最後一堂的單元總測驗頁）：12 題，有附圖的都要顯示
      await t.page.getByTestId('quiz-end').click();
      await t.page.getByRole('button', { name: '關閉' }).first().click();
      await expect(st.page.getByTestId('quiz-card')).toHaveCount(0);
      const u = slides.findIndex((x: { unitQuizPage?: boolean }) => x.unitQuizPage);
      expect(u).toBeGreaterThanOrEqual(0);
      await t.page.locator('.slide-dots button').nth(u).click();
      await expect(t.page.getByTestId('unit-quiz-note')).toBeVisible();
      await t.page.getByTestId('unit-quiz-class').click();
      const ur = await walk(st.page, 'g9-3-1-unit');
      expect(ur.n).toBe(12);
      expect(ur.withFig).toBeGreaterThan(0);
    }
  });

// 幾何證明作答頁（IRS 頁）：3-1（1）（2）找錯誤頁為幾何證明，學生作答時要看得到示意圖（原出場券短答已依規範移除）
for (const X of [
  { title: '3-1 證明與推理（1）', id: 'a-error' },
  { title: '3-1 證明與推理（2）', id: 'b-error' },
])
  test(`geometry activity ${X.id}: the student iPad shows the figure next to the question`, async ({ browser }) => {
    test.setTimeout(120_000);
    await mkdir(screenshots, { recursive: true });
    const { t, sid } = await teacherStart(browser, X.title);
    const st = await surface(browser, 1180, 820, true);
    await st.page.goto('/#/student');
    await st.page.getByLabel('座號').fill('32');
    await st.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
    await expect(st.page.getByTestId('session-slide')).toBeVisible();
    const slides = (await (await t.page.request.get(`/api/sessions/${sid}`)).json()).lesson.slides;
    const i = slides.findIndex((x: { id: string }) => x.id === X.id);
    expect(i).toBeGreaterThan(0);
    await t.page.locator('.slide-dots button').nth(i).click();
    await expect(st.page.locator('.slide-stage .slide-eyebrow')).toContainText('找錯誤');
    // 投影片區畫出示意圖（可操作圖的 SVG），作答區同時看得到題目
    const viz = st.page.locator('.slide-stage .viz-host svg').first();
    await expect(viz).toBeVisible();
    const box = await viz.boundingBox();
    expect(box!.width).toBeGreaterThan(200);
    await expect(st.page.locator('.slide-stage .viz-host')).toContainText('A');
    await expect(st.page.locator('#student-answer')).toBeVisible();
    await st.page.screenshot({ path: resolve(screenshots, `${X.id}.png`) });
  });