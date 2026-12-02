// 學生端只收到老師已翻到的頁（2026-11-26）：0..maxSlide 是真的內容，後面的頁是佔位（頁數、進度點不變）。
// 課本截圖也一樣：還沒翻到的頁用到的圖回 403，學生端也不預載。
// 測：翻頁後才收到內容、學生重新整理／中途加入、老師往回翻（不收回）、自主翻頁模式只能在已翻到的範圍內翻。
// 學生端一律用獨立的 browser context。
import { test, expect, type Browser, type BrowserContext, type Page } from '@playwright/test';

import { expectTeacherHome } from './helpers';
const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const headers = { Origin: baseURL };
const contexts: BrowserContext[] = [];
const cleanup: { page: Page; id: string }[] = [];
type Slide = { id: string; title: string; pending?: boolean; figures?: { src: string }[]; animation?: unknown };

test.afterEach(async () => {
  for (const s of cleanup.splice(0)) await s.page.request.delete(`/api/sessions/${s.id}`, { headers, data: {} }).catch(() => undefined);
  await Promise.all(contexts.splice(0).map((c) => c.close()));
});

async function surface(browser: Browser) {
  const context = await browser.newContext({ baseURL, viewport: { width: 1440, height: 900 } });
  contexts.push(context);
  return context.newPage();
}
const progress = (page: Page) => page.locator('.room-progress span').first();

/** 老師登入、用 2-2(1) 開一堂課；回傳老師看到的整份頁面（頁碼、截圖從課堂資料讀，不寫死）。 */
async function teacherRoom(browser: Browser) {
  const page = await surface(browser);
  await page.goto('/');
  await page.getByLabel('帳號').fill('teacher');
  await page.getByLabel('密碼').fill('11235813');
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expectTeacherHome(page);
  // 這一班可能還有別的測試留下的課：學生進的是最新開的那一堂
  const cl = (await (await page.request.get('/api/dashboard')).json()).classes.find((c: { code: string }) => c.code === 'DEMO801');
  const res = await page.request.post('/api/sessions', { headers, data: { lessonId: 'g8-2-2a', classId: cl.id } });
  expect(res.ok(), await res.text()).toBeTruthy();
  const id = (await res.json()).session.id as string;
  cleanup.push({ page, id });
  await page.goto(`/#/session/${id}`);
  await expect(page.getByTestId('session-slide')).toBeVisible();
  const slides = (await (await page.request.get(`/api/sessions/${id}`)).json()).lesson.slides as Slide[];
  const server = async () => (await (await page.request.get(`/api/sessions/${id}`)).json()).session as { slideIndex: number; maxSlide?: number };
  /** 老師點進度點換到第 n 頁（0 起算），等伺服器確認。 */
  const go = async (n: number) => {
    await page.locator('.slide-dots button').nth(n).click();
    await expect(progress(page)).toHaveText(String(n + 1));
    await expect.poll(async () => (await server()).slideIndex).toBe(n);
  };
  // 第一張截圖的頁 f（>1，前面至少有一頁沒截圖以外的頁可以翻），以及 f 之後另一張不同截圖的頁 g
  const f = slides.findIndex((s, i) => i >= 2 && s.figures?.length);
  const own = (i: number) => slides[i].figures!.filter((x) => !slides.slice(0, i).some((s) => s.figures?.some((y) => y.src === x.src)));
  const g = slides.findIndex((s, i) => i > f && s.figures?.length && own(i).length);
  expect(f, 'lesson has a page with figures after page 2').toBeGreaterThan(1);
  expect(g, 'lesson has a later page with its own figures').toBeGreaterThan(f);
  return { page, id, slides, server, go, f, g, own };
}

async function studentRoom(browser: Browser, seat: number) {
  const page = await surface(browser);
  const assets: { path: string; status: number }[] = [];
  page.on('response', (r) => {
    if (r.url().includes('/api/assets/lessons/')) assets.push({ path: new URL(r.url()).pathname.replace('/api/assets/lessons/', ''), status: r.status() });
  });
  await page.goto('/#/student');
  await page.getByLabel('座號').fill(String(seat));
  await page.getByLabel('識別碼').fill(`DEMO${String(seat).padStart(2, '0')}`);
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expect(page.getByTestId('session-slide')).toBeVisible();
  const view = async () => (await (await page.request.get('/api/student/session')).json()) as { session: { slideIndex: number; maxSlide?: number }; lesson: { slides: Slide[]; description: string; objectives: string[] } };
  const asset = async (src: string) => (await page.request.get(`/api/assets/lessons/${src}`)).status();
  return { page, assets, view, asset };
}
/** 學生畫面的進度點：哪幾個是佔位（還沒翻到）。 */
const pendingDots = (page: Page) => page.locator('.slide-dots button').evaluateAll((els) => els.map((el, i) => (el.classList.contains('pending') ? i : -1)).filter((i) => i >= 0));

test('students receive a page only after the teacher reaches it; later figures are 403 and never preloaded', async ({ browser }) => {
  const t = await teacherRoom(browser);
  const st = await studentRoom(browser, 1);
  await expect(progress(st.page)).toHaveText('1');
  let v = await st.view();
  expect(v.lesson.slides).toHaveLength(t.slides.length);
  expect(v.lesson.slides.slice(1).every((s) => s.pending && s.title === '' && !s.figures)).toBe(true);
  expect(v.lesson.description).toBe('');
  expect(v.lesson.objectives).toEqual([]);
  // 頁數、進度點照常；第 2 頁以後是佔位點
  await expect(st.page.locator('.slide-dots button')).toHaveCount(t.slides.length);
  expect(await pendingDots(st.page)).toEqual(t.slides.map((_, i) => i).slice(1));
  await expect(st.page.locator('.room-progress')).toContainText(String(t.slides.length));
  expect(await st.asset(t.slides[t.f].figures![0].src)).toBe(403);
  // 老師翻到第 f-1 頁（f 的前一頁）：f 還沒到，學生不預載 f 的截圖
  await t.go(t.f - 1);
  await expect(progress(st.page)).toHaveText(String(t.f));
  await st.page.waitForTimeout(500);
  const fSrcs = t.slides[t.f].figures!.map((x) => x.src);
  expect(st.assets.filter((a) => fSrcs.includes(a.path))).toEqual([]);
  // 學生畫面上的內容和老師一樣
  await expect(st.page.locator('.slide-head h1')).toHaveText((await t.page.locator('.slide-head h1').textContent())!.trim());
  // 翻到 f：學生收到內容，截圖讀得到
  await t.go(t.f);
  await expect(progress(st.page)).toHaveText(String(t.f + 1));
  await expect(st.page.locator('.slide-head h1')).toHaveText((await t.page.locator('.slide-head h1').textContent())!.trim());
  const imgs = st.page.locator('.textbook-fig img');
  await expect(imgs).toHaveCount(fSrcs.length);
  for (const img of await imgs.all()) await expect.poll(() => img.evaluate((el: HTMLImageElement) => el.complete && el.naturalWidth > 0)).toBe(true);
  v = await st.view();
  expect(v.session.maxSlide).toBe(t.f);
  expect(v.lesson.slides[t.f].title).toBe(t.slides[t.f].title);
  expect(v.lesson.slides[t.f + 1].pending).toBe(true);
  // 學生端從頭到尾沒有任何截圖請求被擋（也就是沒有預載還沒翻到的頁）
  expect(st.assets.filter((a) => a.status === 403)).toEqual([]);
  expect(await st.asset(t.own(t.g)[0].src)).toBe(403);
});

test('a student who reloads or joins mid-lesson gets exactly the reached pages', async ({ browser }) => {
  const t = await teacherRoom(browser);
  const st = await studentRoom(browser, 1);
  await t.go(t.f);
  await expect(progress(st.page)).toHaveText(String(t.f + 1));
  const later = t.slides.map((_, i) => i).filter((i) => i > t.f);
  // 重新整理：還是第 f 頁、前面的頁都在
  await st.page.reload();
  await expect(st.page.getByTestId('session-slide')).toBeVisible();
  await expect(progress(st.page)).toHaveText(String(t.f + 1));
  expect(await pendingDots(st.page)).toEqual(later);
  await expect(st.page.locator('.textbook-fig img').first()).toBeVisible();
  // 中途加入的同學
  const late = await studentRoom(browser, 2);
  await expect(progress(late.page)).toHaveText(String(t.f + 1));
  expect(await pendingDots(late.page)).toEqual(later);
  expect(await late.asset(t.slides[t.f].figures![0].src)).toBe(200);
  expect(await late.asset(t.own(t.g)[0].src)).toBe(403);
});

test('going back does not take reached pages away; later pages stay placeholders', async ({ browser }) => {
  const t = await teacherRoom(browser);
  const st = await studentRoom(browser, 1);
  await t.go(t.f);
  await expect(progress(st.page)).toHaveText(String(t.f + 1));
  await t.go(0);
  await expect(progress(st.page)).toHaveText('1');
  expect((await t.server()).maxSlide).toBe(t.f);
  const v = await st.view();
  expect(v.session.maxSlide).toBe(t.f);
  expect(v.lesson.slides[t.f].title).toBe(t.slides[t.f].title);
  expect(v.lesson.slides[t.f].figures).toEqual(t.slides[t.f].figures);
  expect(await pendingDots(st.page)).toEqual(t.slides.map((_, i) => i).filter((i) => i > t.f));
  expect(await st.asset(t.slides[t.f].figures![0].src)).toBe(200);
  expect(await st.asset(t.own(t.g)[0].src)).toBe(403);
  // 老師端不受影響：看得到全部、讀得到全部
  expect(((await (await t.page.request.get(`/api/sessions/${t.id}`)).json()).lesson.slides as Slide[]).some((s) => s.pending)).toBe(false);
  expect((await t.page.request.get(`/api/assets/lessons/${t.own(t.g)[0].src}`)).status()).toBe(200);
});

test('teacher jumps ahead and straight back: the student still learns the wider range (same current page)', async ({ browser }) => {
  const t = await teacherRoom(browser);
  const st = await studentRoom(browser, 1);
  await expect(progress(st.page)).toHaveText('1');
  // 連續兩個換頁指令（推送會合併）：學生最後收到的快照目前頁沒變，只有可見範圍變大
  for (const index of [t.f, 0]) {
    const r = await t.page.request.post(`/api/sessions/${t.id}/control`, { headers, data: { action: 'slide', index } });
    expect(r.ok(), await r.text()).toBeTruthy();
  }
  await expect.poll(() => pendingDots(st.page)).toEqual(t.slides.map((_, i) => i).filter((i) => i > t.f));
  await expect(progress(st.page)).toHaveText('1');
});

test('free browsing: students can move only within the reached pages', async ({ browser }) => {
  const t = await teacherRoom(browser);
  const st = await studentRoom(browser, 1);
  await t.go(t.f);
  await t.go(1);
  await expect(progress(st.page)).toHaveText('2');
  // 老師切成「學生自主瀏覽」
  await t.page.getByRole('button', { name: '同步翻頁中' }).click();
  await expect(t.page.getByRole('button', { name: '學生自主瀏覽' })).toBeVisible();
  const next = st.page.getByTestId('next-slide');
  await expect(next).toBeEnabled();
  // 往後翻到 f 為止
  for (let i = 2; i <= t.f; i++) {
    await next.click();
    await expect(progress(st.page)).toHaveText(String(i + 1));
    await expect(st.page.locator('.slide-head h1')).not.toHaveText('老師還沒翻到這一頁');
  }
  await expect(next).toBeDisabled();
  // 佔位點不能點
  const dots = st.page.locator('.slide-dots button');
  await expect(dots.nth(t.f + 1)).toBeDisabled();
  await expect(dots.nth(t.f)).toBeEnabled();
  await dots.nth(0).click();
  await expect(progress(st.page)).toHaveText('1');
  // 鍵盤也一樣：到 f 就停
  await dots.nth(t.f).click();
  await st.page.keyboard.press('ArrowRight');
  await expect(progress(st.page)).toHaveText(String(t.f + 1));
  // 老師再往後翻一頁：學生（仍在自主瀏覽）可以多翻一頁
  await t.go(t.f + 1);
  await expect(next).toBeEnabled();
  await next.click();
  await expect(progress(st.page)).toHaveText(String(t.f + 2));
  await expect(st.page.locator('.slide-head h1')).toHaveText((await t.page.locator('.slide-head h1').textContent())!.trim());
});
