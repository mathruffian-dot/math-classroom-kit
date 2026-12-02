// 課後檢核「全畫面作答」（老師 2026-11-27 上 9-3-1 的回饋）：學生作答時老師簡報縮到左側窄欄、右側作答區放大；
// 作答卡高度固定，題幹＋附圖在自己的區塊內捲動，換題、附圖載入、選答案時選項的位置不跳。
// 用 9-3-1b（每題都有幾何附圖）實測：筆電、iPad 橫向、iPad 直向、手機（手機維持原本的單欄捲動）。
// 學生端各用獨立的 browser context。
import { test, expect, type Browser, type BrowserContext, type Page } from '@playwright/test';
import { openAllCourses } from './helpers';
import { mkdir } from 'node:fs/promises';
import { resolve } from 'node:path';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const screenshots = resolve('artifacts/screenshots');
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

async function startQuiz(browser: Browser) {
  const teacher = await surface(browser, 1440, 900);
  await teacher.page.goto('/');
  await teacher.page.getByLabel('帳號').fill('teacher');
  await teacher.page.getByLabel('密碼').fill('11235813');
  await teacher.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await openAllCourses(teacher.page);
  const cl = (await (await teacher.page.request.get('/api/dashboard')).json()).classes.find((c: { code: string }) => c.code === 'DEMO801');
  await teacher.page.request.patch(`/api/classes/${cl.id}`, { headers: { Origin: baseURL }, data: { requireCode: false } });
  await teacher.page.getByTestId('lesson-card').filter({ hasText: '3-1 證明與推理（2）' }).getByRole('button', { name: '開始上課' }).click();
  await teacher.page.locator('#start-form select').selectOption('demo-class');
  await teacher.page.locator('#start-form').getByRole('button', { name: '開始上課' }).click();
  await expect(teacher.page.getByTestId('session-slide')).toBeVisible();
  const sid = teacher.page.url().split('/session/')[1];
  cleanup.push({ context: teacher.context, id: sid });
  const slides = (await (await teacher.page.request.get(`/api/sessions/${sid}`)).json()).lesson.slides;
  await teacher.page.locator('.slide-dots button').nth(slides.findIndex((x: { quizPage?: boolean }) => x.quizPage)).click();
  return teacher;
}

async function student(browser: Browser, seat: number, width: number, height: number, touch: boolean) {
  const s = await surface(browser, width, height, touch);
  await s.page.goto('/#/student');
  await s.page.getByLabel('座號').fill(String(seat));
  await s.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expect(s.page.getByTestId('session-slide')).toBeVisible();
  return s.page;
}

const box = (p: Page, sel: string) => p.locator(sel).first().evaluate((el) => {
  const r = el.getBoundingClientRect();
  return { x: r.x, y: r.y, w: r.width, h: r.height, bottom: r.bottom, right: r.right };
});

const SIZES = [
  { name: 'laptop', w: 1366, h: 768, touch: false, seat: 31 },
  { name: 'ipad-landscape', w: 1180, h: 820, touch: true, seat: 32 },
  { name: 'ipad-portrait', w: 820, h: 1180, touch: true, seat: 33 },
];

test('quiz focus: the slide shrinks to the left, the answer area grows, and options do not move between questions', async ({ browser }) => {
  test.setTimeout(180_000);
  await mkdir(screenshots, { recursive: true });
  const teacher = await startQuiz(browser);
  const pages: Page[] = [];
  for (const z of SIZES) pages.push(await student(browser, z.seat, z.w, z.h, z.touch));

  await teacher.page.getByTestId('quiz-class').click();

  for (const [k, z] of SIZES.entries()) {
    const s = pages[k];
    await expect(s.getByTestId('quiz-card')).toBeVisible();
    // 預設就是全畫面作答
    await expect(s.locator('.classroom')).toHaveClass(/quiz-focus/);
    const stage = await box(s, '.stage-col'),
      panel = await box(s, '.panel-col');
    expect(stage.x).toBeLessThan(panel.x); // 簡報在左
    expect(panel.w).toBeGreaterThan(stage.w * 1.8); // 作答區明顯比較寬
    expect(panel.bottom).toBeLessThanOrEqual(z.h + 1);
    // 附圖預留長寬比（有 width／height），而且畫出來、不超出作答區
    const fig = s.locator('.quiz-card img.quiz-figure');
    await expect(fig).toBeVisible();
    expect(await fig.getAttribute('width')).toBeTruthy();
    const f = await fig.evaluate((img: HTMLImageElement) => ({ ok: img.complete && img.naturalWidth > 0, right: img.getBoundingClientRect().right }));
    expect(f.ok).toBe(true);
    expect(f.right).toBeLessThanOrEqual(panel.right + 1);
    await s.screenshot({ path: resolve(screenshots, `quiz-focus-${z.name}.png`) });

    // 換題：選項、交卷鈕的位置固定（題幹長短、附圖大小不同也一樣）；作答卡不超出作答區
    const tops: number[] = [];
    const submits: number[] = [];
    for (let i = 0; i < 5; i++) {
      await expect(s.locator('.quiz-dot').nth(i)).toHaveClass(/current/);
      await expect(s.locator('.quiz-card img.quiz-figure')).toBeVisible();
      await s.waitForTimeout(600); // 換題後的重畫結束再量位置
      const sub = await box(s, '[data-testid="quiz-submit"]');
      submits.push(Math.round(sub.y));
      expect(sub.bottom).toBeLessThanOrEqual(panel.bottom + 1);
      tops.push(Math.round((await box(s, '[data-testid="quiz-option-0"]')).y));
      // 畫面剛重畫的短暫時間內點選項會被擋（請再點一次），所以點到真的選上為止
      await expect(async () => {
        await s.getByTestId('quiz-option-0').click();
        await expect(s.locator('.quiz-dot').nth(i)).toHaveClass(/done/, { timeout: 1500 });
      }).toPass({ timeout: 15_000 });
      await expect(async () => {
        await s.getByTestId('conf-sure').click();
        await expect(s.locator('.quiz-dot').nth(i + 1)).toHaveClass(/current/, { timeout: 1500 });
      }).toPass({ timeout: 15_000 });
    }
    // 選項、交卷鈕的位置每一題都一樣（題幹長短、附圖大小不影響）
    expect(Math.max(...submits) - Math.min(...submits)).toBeLessThanOrEqual(2);
    if (z.name !== 'ipad-portrait') expect(Math.max(...tops) - Math.min(...tops)).toBeLessThanOrEqual(2);
    // 題目區自己捲動，整個作答面板不用捲（內容放得下）
    const outer = await s.locator('.panel-col .panel-scroll').evaluate((el) => el.scrollHeight - el.clientHeight);
    expect(outer).toBeLessThanOrEqual(1);
  }

  // 可以切回一般版面（偏好記在這台裝置），再切回全畫面
  const s = pages[0];
  const press = async (testId: string, want: boolean) =>
    expect(async () => {
      await s.getByTestId(testId).click();
      if (want) await expect(s.locator('.classroom')).toHaveClass(/quiz-focus/, { timeout: 1500 });
      else await expect(s.locator('.classroom')).not.toHaveClass(/quiz-focus/, { timeout: 1500 });
    }).toPass({ timeout: 15_000 });
  await press('quiz-focus-toggle', false);
  const stage = await box(s, '.stage-col'),
    panel = await box(s, '.panel-col');
  expect(stage.w).toBeGreaterThan(panel.w);
  await press('quiz-focus-toggle', true);

  // 交卷後（看結果）不是作答中：回到一般版面
  await s.getByTestId('quiz-submit').click();
  await s.getByRole('button', { name: '確定交卷' }).click();
  await expect(s.locator('.classroom')).not.toHaveClass(/quiz-focus/);
});

test('quiz focus on the phone: one column as before, figure keeps its reserved size', async ({ browser }) => {
  test.setTimeout(120_000);
  await mkdir(screenshots, { recursive: true });
  const teacher = await startQuiz(browser);
  const s = await student(browser, 34, 390, 844, true);
  await teacher.page.getByTestId('quiz-class').click();
  const tab = s.locator('.phone-tabs [data-tab="answer"]');
  if (await tab.isVisible()) await tab.click();
  await expect(s.getByTestId('quiz-card')).toBeVisible();
  await expect(s.getByTestId('quiz-focus-toggle')).toBeHidden();
  const fig = s.locator('.quiz-card img.quiz-figure');
  await expect(fig).toBeVisible();
  expect(await fig.getAttribute('width')).toBeTruthy();
  const r = await fig.evaluate((img: HTMLImageElement) => ({ ok: img.complete && img.naturalWidth > 0, right: img.getBoundingClientRect().right, w: window.innerWidth }));
  expect(r.ok).toBe(true);
  expect(r.right).toBeLessThanOrEqual(r.w);
  await s.screenshot({ path: resolve(screenshots, 'quiz-focus-phone.png') });
});

test('quiz focus: scroll position kept on the same question, works without localStorage, short screens still reach submit; no cross battle in the toolbar', async ({ browser }) => {
  test.setTimeout(150_000);
  const teacher = await startQuiz(browser);
  // 右方工具列沒有十字交乘對戰（老師 2026-11-27）
  await expect(teacher.page.getByTestId('xl-panel-open')).toHaveCount(0);
  await expect(teacher.page.locator('.class-tools')).not.toContainText('十字交乘對戰');

  // 學生 A：比較矮的 iPad 橫向，localStorage 寫入一律失敗
  const a = await surface(browser, 1180, 620, true);
  await a.context.addInitScript(() => {
    Storage.prototype.setItem = () => {
      throw new Error('QuotaExceededError');
    };
  });
  await a.page.goto('/#/student');
  await a.page.getByLabel('座號').fill('35');
  await a.page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expect(a.page.getByTestId('session-slide')).toBeVisible();
  // 學生 B：橫向手機（矮）
  const b = await student(browser, 36, 844, 390, true);

  await teacher.page.getByTestId('quiz-class').click();
  const s = a.page;
  await expect(s.getByTestId('quiz-card')).toBeVisible();
  await expect(s.locator('.classroom')).toHaveClass(/quiz-focus/);
  // 題目區捲到底，選答案（同一題）：捲動位置不變
  const body = s.getByTestId('quiz-q-body');
  await expect(s.locator('.quiz-card img.quiz-figure')).toBeVisible();
  const can = await body.evaluate((el) => el.scrollHeight - el.clientHeight);
  expect(can, '620 高的 iPad：題目區要能捲動').toBeGreaterThan(20);
  // 用滑鼠滾輪捲到題目區底部，再點一次選項（等重畫穩定後，一次就要點到）
  await body.hover();
  await s.mouse.wheel(0, 2000);
  await expect.poll(() => body.evaluate((el) => el.scrollTop)).toBeGreaterThan(can - 3);
  const before = await body.evaluate((el) => el.scrollTop);
  await s.waitForTimeout(600);
  await s.getByTestId('quiz-option-1').click();
  await expect(s.locator('.answer-option.chosen')).toHaveCount(1);
  await expect(s.locator('.quiz-dot').first()).toHaveClass(/done/);
  expect(Math.abs((await s.getByTestId('quiz-q-body').evaluate((el) => el.scrollTop)) - before)).toBeLessThanOrEqual(2);
  // 切到一般版面再切回全畫面：題目讀到的位置跟著過去
  await s.waitForTimeout(600);
  await s.getByTestId('quiz-focus-toggle').click();
  await expect(s.locator('.classroom')).not.toHaveClass(/quiz-focus/);
  await s.waitForTimeout(600);
  await s.getByTestId('quiz-focus-toggle').click();
  await expect(s.locator('.classroom')).toHaveClass(/quiz-focus/);
  expect(await s.getByTestId('quiz-q-body').evaluate((el) => el.scrollTop)).toBeGreaterThan(before - 40);
  // localStorage 寫不進去：切換鈕照樣有效（這一頁記在記憶體）
  await s.waitForTimeout(600);
  await expect(async () => {
    await s.getByTestId('quiz-focus-toggle').click();
    await expect(s.locator('.classroom')).not.toHaveClass(/quiz-focus/, { timeout: 1500 });
  }).toPass({ timeout: 15_000 });
  await s.waitForTimeout(600);
  await expect(async () => {
    await s.getByTestId('quiz-focus-toggle').click();
    await expect(s.locator('.classroom')).toHaveClass(/quiz-focus/, { timeout: 1500 });
  }).toPass({ timeout: 15_000 });

  // 橫向手機：畫面矮，整張作答卡一起捲；交卷鈕捲得到、點得到
  const p = b;
  await expect(p.getByTestId('quiz-card')).toBeVisible();
  // 用滾輪往下捲（不是程式捲），交卷鈕要捲得到、點得到
  await p.locator('.panel-col').hover();
  for (let i = 0; i < 6; i++) await p.mouse.wheel(0, 400);
  const submit = p.getByTestId('quiz-submit');
  await expect(submit).toBeInViewport();
  await p.screenshot({ path: resolve(screenshots, 'quiz-focus-phone-landscape.png') });
  await p.waitForTimeout(600);
  await submit.click();
  await expect(p.getByRole('button', { name: '確定交卷' })).toBeVisible();
});
