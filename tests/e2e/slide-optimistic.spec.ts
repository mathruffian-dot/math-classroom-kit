// 老師換頁先顯示再同步（2026-11-26）：按下一頁就先換好，換頁請求在背景送。
// 扣住換頁請求時：新頁已經顯示、連點停在最後一下、期間的推送不把頁跳回去；失敗退回原頁、可以再按。
// Codex 第 1 輪：較新的推送勝過扣住的舊回應、失敗時排隊的頁面指令不送、離開課堂不畫回來、白板存檔順序與重試、統計同步中。
// 另外：前後頁的課本截圖會預載，目前這一頁的截圖不用 lazy。
import { test, expect, type APIResponse, type Page, type Route } from '@playwright/test';
import { openAllCourses } from './helpers';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const headers = { Origin: baseURL };
const cleanup: { page: Page; id: string }[] = [];
type Slide = { id: string; figures?: { src: string }[]; animation?: unknown; activity?: { id: string } };

test.afterEach(async () => {
  for (const s of cleanup.splice(0)) await s.page.request.delete(`/api/sessions/${s.id}`, { headers, data: {} }).catch(() => undefined);
});

/** 老師登入、用 2-2(1) 根式的乘除開一堂課（頁碼與截圖從課堂資料讀，不寫死）。 */
async function teacherRoom(page: Page) {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/');
  await page.getByLabel('帳號').fill('teacher');
  await page.getByLabel('密碼').fill('11235813');
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await openAllCourses(page);
  const cl = (await (await page.request.get('/api/dashboard')).json()).classes.find((c: { code: string }) => c.code === 'DEMO801');
  const res = await page.request.post('/api/sessions', { headers, data: { lessonId: 'g8-2-2a', classId: cl.id } });
  expect(res.ok(), await res.text()).toBeTruthy();
  const id = (await res.json()).session.id as string;
  cleanup.push({ page, id });
  await page.goto(`/#/session/${id}`);
  await expect(page.getByTestId('session-slide')).toBeVisible();
  await expect(progress(page)).toHaveText('1');
  const server = async () => (await (await page.request.get(`/api/sessions/${id}`)).json()).session as { slideIndex: number; danmakuOpen?: boolean; activityOpen?: boolean; resultsVisible?: boolean };
  const slides = (await (await page.request.get(`/api/sessions/${id}`)).json()).lesson.slides as Slide[];
  return { id, server, slides };
}
const progress = (page: Page) => page.locator('.room-progress span').first();

/**
 * 攔老師頁面的換頁請求：pass 照送；hold 扣住（還沒送到伺服器）；late 先送到伺服器（伺服器已換頁）、扣住回應；
 * fail 當成網路斷線。release 放行扣住的，abortHeld 讓扣住的變成網路斷線。
 */
async function slideGate(page: Page, id: string) {
  const g = { mode: 'pass' as 'pass' | 'hold' | 'late' | 'fail', held: [] as { route: Route; res?: APIResponse }[], sent: [] as number[] };
  await page.route(new RegExp(`/api/sessions/${id}/control$`), async (route) => {
    let body: { action?: string; index?: number } = {};
    try {
      body = route.request().postDataJSON() || {};
    } catch {
      /* 不是 JSON */
    }
    if (body.action !== 'slide') return route.continue();
    g.sent.push(body.index!);
    if (g.mode === 'fail') return route.abort('failed');
    if (g.mode === 'hold') return void g.held.push({ route });
    if (g.mode === 'late') return void g.held.push({ route, res: await route.fetch() });
    return route.continue();
  });
  const release = async () => {
    g.mode = 'pass';
    for (const h of g.held.splice(0)) await (h.res ? h.route.fulfill({ response: h.res }) : h.route.continue());
  };
  const abortHeld = async () => {
    g.mode = 'pass';
    for (const h of g.held.splice(0)) await h.route.abort('failed');
  };
  return Object.assign(g, { release, abortHeld });
}

test('teacher slide change shows at once while the request is held; the server catches up on release', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await expect(page.getByRole('heading', { level: 1 })).not.toHaveText(/暖身/);
  await expect.poll(() => g.held.length).toBe(1);
  expect((await server()).slideIndex).toBe(0);
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
  await expect(progress(page)).toHaveText('2');
  // 正式狀態套用後再按一次也照常
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3');
  await expect.poll(async () => (await server()).slideIndex).toBe(2);
});

test('two quick clicks end on the last click, locally and on the server', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(2);
  await expect(progress(page)).toHaveText('3');
  // 一次只送一個請求：第一個回來後才補送最新的那一頁
  expect(g.sent).toEqual([1, 2]);
  // 點頁碼點也一樣
  await page.locator('.slide-dots button').nth(5).click();
  await expect(progress(page)).toHaveText('6', { timeout: 1500 });
  await expect.poll(async () => (await server()).slideIndex).toBe(5);
});

test('a failed slide change rolls back to the confirmed page with the network toast, and can be retried', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'fail';
  await page.getByTestId('next-slide').click();
  await expect(page.locator('#toast.error')).toContainText('網路連線不穩');
  await expect(progress(page)).toHaveText('1');
  expect((await server()).slideIndex).toBe(0);
  g.mode = 'pass';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2');
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
});

test('a push that arrives while the slide request is held does not jump back, but its other data applies', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  // 另一個請求（不經過頁面的 route）在伺服器還在第 1 頁時開彈幕：推送帶著第 1 頁的狀態到老師頁面
  expect((await page.request.post(`/api/sessions/${id}/control`, { headers, data: { action: 'danmaku', value: true } })).ok()).toBeTruthy();
  await expect(page.getByTestId('danmaku-toggle')).toHaveAttribute('aria-pressed', 'true');
  await expect(progress(page)).toHaveText('2');
  await page.waitForTimeout(600);
  await expect(progress(page)).toHaveText('2');
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
  expect((await server()).danmakuOpen).toBe(true);
  await expect(progress(page)).toHaveText('2');
  await expect(page.getByTestId('danmaku-toggle')).toHaveAttribute('aria-pressed', 'true');
});

/** 到第 n 頁（1 起算），等伺服器也到了。 */
async function goTo(page: Page, server: () => Promise<{ slideIndex: number }>, n: number) {
  await page.locator('.slide-dots button').nth(n - 1).click();
  await expect(progress(page)).toHaveText(String(n));
  await expect.poll(async () => (await server()).slideIndex).toBe(n - 1);
}

test('ink drawn just before a slide change is still saved', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  await page.getByTestId('tool-pen').click();
  const box = (await page.getByTestId('whiteboard-canvas').boundingBox())!;
  await page.mouse.move(box.x + 200, box.y + 200);
  await page.mouse.down();
  await page.mouse.move(box.x + 300, box.y + 260, { steps: 6 });
  await page.mouse.up();
  // 不等 350 毫秒的自動存檔，馬上換頁
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  const ink = async () => ((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length;
  await expect.poll(ink).toBe(1);
  // 換回上一頁再換走：筆跡沒有被舊資料蓋掉
  await page.getByRole('button', { name: '上一頁' }).click();
  await expect(progress(page)).toHaveText('2');
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3');
  await expect.poll(async () => (await server()).slideIndex).toBe(2);
  expect(await ink()).toBe(1);
});

test('neighbour textbook figures are preloaded; the current page figures are not lazy', async ({ page }) => {
  const urls: string[] = [];
  page.on('request', (r) => {
    if (r.url().includes('/api/assets/lessons/')) urls.push(new URL(r.url()).pathname);
  });
  const { server, slides } = await teacherRoom(page);
  // 找一頁 k（0 起算）：k 沒有截圖、k+1 有截圖。停在 k 時 k+1 的截圖要先抓好。
  const k = slides.findIndex((s, i) => i > 0 && !s.figures?.length && !s.animation && slides[i + 1]?.figures?.length);
  expect(k, 'lesson has a page without figures followed by one with figures').toBeGreaterThan(0);
  await goTo(page, server, k + 1);
  const want = slides[k + 1].figures!.map((f) => `/api/assets/lessons/${f.src}`);
  await expect.poll(() => urls).toEqual(expect.arrayContaining(want));
  // 換到 k+1：截圖立即顯示（不用 lazy）
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText(String(k + 2));
  const imgs = page.locator('.textbook-fig img');
  await expect(imgs).toHaveCount(want.length);
  for (const img of await imgs.all()) {
    expect(await img.getAttribute('loading')).toBeNull();
    await expect.poll(() => img.evaluate((el: HTMLImageElement) => el.complete && el.naturalWidth > 0)).toBe(true);
  }
  // 動畫影片不預載
  expect(urls.filter((u) => u.endsWith('.mp4'))).toEqual([]);
});

test('the stats panel is marked as syncing while the slide request is held', async ({ page }) => {
  const { id } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await expect(page.locator('#app')).toHaveClass(/slide-syncing/);
  await g.release();
  await expect(page.locator('#app')).not.toHaveClass(/slide-syncing/);
});

test('a newer push from another teacher window wins over an older held response', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'late';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await expect.poll(async () => (await server()).slideIndex).toBe(1); // 伺服器已換頁，回應扣住
  // 另一個老師視窗換到第 4 頁：推送的 revision 比扣住的回應新
  expect((await page.request.post(`/api/sessions/${id}/control`, { headers, data: { action: 'slide', index: 3 } })).ok()).toBeTruthy();
  expect((await page.request.post(`/api/sessions/${id}/control`, { headers, data: { action: 'danmaku', value: true } })).ok()).toBeTruthy();
  // 等這份較新的推送真的到了（彈幕開了）才放行舊的回應
  await expect(page.getByTestId('danmaku-toggle')).toHaveAttribute('aria-pressed', 'true');
  await expect(progress(page)).toHaveText('2');
  await g.release();
  await expect(progress(page)).toHaveText('4');
  await page.waitForTimeout(500);
  await expect(progress(page)).toHaveText('4');
  expect((await server()).slideIndex).toBe(3);
});

test('a page command clicked during a slide change that then fails is not sent to the old page', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  // 找連續兩頁都有題目的 k、k+1
  const k = slides.findIndex((s, i) => s.activity && slides[i + 1]?.activity);
  expect(k).toBeGreaterThanOrEqual(0);
  if (k > 0) {
    await page.locator('.slide-dots button').nth(k).click();
    await expect(progress(page)).toHaveText(String(k + 1));
    await expect.poll(async () => (await server()).slideIndex).toBe(k);
  }
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText(String(k + 2), { timeout: 1500 });
  await page.getByTestId('toggle-activity').click(); // 排在換頁之後
  await expect.poll(() => g.held.length).toBe(1);
  await g.abortHeld();
  await expect(progress(page)).toHaveText(String(k + 1));
  await expect(page.locator('#toast.error')).toContainText(/換頁沒有完成|網路連線不穩/);
  await page.waitForTimeout(500);
  const s = await server();
  expect(s.slideIndex).toBe(k);
  expect(s.activityOpen).toBe(false);
});

test('leaving the session while the slide request is held does not draw the classroom back', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await page.getByRole('button', { name: '返回課程' }).click();
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
  await page.waitForTimeout(800);
  await expect(page.getByTestId('session-slide')).toHaveCount(0);
  expect(page.url()).not.toContain('/session/');
});

/** 攔白板 PUT：hold 扣住（還沒送到伺服器）、fail 當成網路斷線一次。 */
async function inkGate(page: Page, id: string) {
  const g = { mode: 'pass' as 'pass' | 'hold' | 'fail', held: [] as Route[], sent: 0 };
  await page.route(new RegExp(`/api/sessions/${id}/whiteboard$`), async (route) => {
    g.sent++;
    if (g.mode === 'fail') {
      g.mode = 'pass';
      return route.abort('failed');
    }
    if (g.mode === 'hold') return void g.held.push(route);
    return route.continue();
  });
  const release = async () => {
    g.mode = 'pass';
    for (const r of g.held.splice(0)) await r.continue();
  };
  return Object.assign(g, { release });
}
async function stroke(page: Page, y: number) {
  await page.getByTestId('tool-pen').click();
  const box = (await page.getByTestId('whiteboard-canvas').boundingBox())!;
  await page.mouse.move(box.x + 200, box.y + y);
  await page.mouse.down();
  await page.mouse.move(box.x + 320, box.y + y + 40, { steps: 6 });
  await page.mouse.up();
}

test('ink saves for the same page stay in order across slide changes (an older save never overwrites a newer one)', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  const ink = async () => ((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length;
  const w = await inkGate(page, id);
  w.mode = 'hold';
  await stroke(page, 150); // A
  await page.getByTestId('next-slide').click(); // A 的存檔扣住
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await expect.poll(() => w.held.length).toBe(1);
  await page.getByRole('button', { name: '上一頁' }).click();
  await expect(progress(page)).toHaveText('2');
  await stroke(page, 300); // B：本機保留 A，存的是 [A, B]
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await page.waitForTimeout(400);
  expect(w.held.length).toBe(1); // 同一頁一次只送一個
  await w.release();
  await expect.poll(ink).toBe(2);
  await page.waitForTimeout(600);
  expect(await ink()).toBe(2);
});

test('a failed ink save is retried after the slide changed', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  const w = await inkGate(page, id);
  w.mode = 'fail';
  await stroke(page, 200);
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await expect(page.locator('#toast.error')).toContainText('白板筆跡還沒存到');
  await expect.poll(async () => ((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length, { timeout: 10_000 }).toBe(1);
  expect(w.sent).toBeGreaterThanOrEqual(2);
});

test('results clicked on one page while the slide request is held are not sent after a further slide change', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  // 連續三頁都有題目的 k、k+1、k+2
  const k = slides.findIndex((s, i) => s.activity && slides[i + 1]?.activity && slides[i + 2]?.activity);
  expect(k).toBeGreaterThanOrEqual(0);
  if (k > 0) await goTo(page, server, k + 1);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText(String(k + 2), { timeout: 1500 });
  await page.getByRole('button', { name: '公布結果' }).click(); // 想公布第 k+2 頁
  await page.getByTestId('next-slide').click(); // 又換到第 k+3 頁
  await expect(progress(page)).toHaveText(String(k + 3), { timeout: 1500 });
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(k + 2);
  await expect(page.locator('#toast.error')).toContainText('換頁沒有完成');
  await page.waitForTimeout(500);
  expect(((await server()) as { resultsVisible?: boolean }).resultsVisible).toBe(false);
  await expect(progress(page)).toHaveText(String(k + 3));
});

test('after the slide is confirmed the panel shows the new question data (not the syncing marks)', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  const k = slides.findIndex((s, i) => s.activity && slides[i + 1]?.activity);
  if (k > 0) await goTo(page, server, k + 1);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(page.locator('#answer-count')).toHaveText('同步中…');
  expect(await page.locator('#seat-map').evaluate((el) => (el as HTMLElement).inert)).toBe(true);
  await g.release();
  await expect(page.locator('#answer-count')).toHaveText(/^\d+ \/ \d+$/);
  expect(await page.locator('#seat-map').evaluate((el) => (el as HTMLElement).inert)).toBe(false);
});

// 登出等白板：離開課堂時已經等過（見 leaving the classroom…）；存不到時登出要確認（見 ink that can never be saved…）。
test('switching to the big screen while slide changes are in flight keeps the pending page and ends on the server page', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'late'; // 伺服器先處理、回應扣住
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
  await page.getByRole('button', { name: '大屏' }).click();
  await expect(page).toHaveURL(/#\/screen\//);
  await expect(progress(page)).toHaveText('3'); // 還在送的換頁照樣顯示
  await g.release(); // 第 2 頁的舊回應放行 → 接著送第 3 頁
  await expect.poll(async () => (await server()).slideIndex).toBe(2);
  await expect(progress(page)).toHaveText('3');
  await expect(page.locator('#app')).not.toHaveClass(/slide-syncing/);
  // 在畫面上的這一頁公布結果：伺服器公布的也是這一頁
  const results = page.getByRole('button', { name: '公布結果' });
  if (await results.count()) {
    await results.click();
    await expect.poll(async () => ((await server()) as { resultsVisible?: boolean }).resultsVisible).toBe(true);
    expect((await server()).slideIndex).toBe(2);
  }
});

test('ink still being saved survives a switch to the big screen; a new stroke there keeps the earlier one', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  const w = await inkGate(page, id);
  w.mode = 'hold';
  await stroke(page, 150); // A
  await expect.poll(() => w.held.length).toBe(1);
  await page.getByRole('button', { name: '大屏' }).click();
  await expect(page).toHaveURL(/#\/screen\//);
  await stroke(page, 300); // B
  await w.release();
  await expect.poll(async () => ((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length).toBe(2);
});

test('buzz clicked between two slide changes is not opened on the later page', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await page.getByTestId('buzz-open').click(); // 想在第 2 頁搶答
  await page.getByTestId('next-slide').click(); // 又換到第 3 頁
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await g.release();
  await expect.poll(async () => (await server()).slideIndex).toBe(2);
  await expect(page.locator('#toast.error')).toContainText('換頁沒有完成');
  await page.waitForTimeout(500);
  expect(((await server()) as { buzzOpen?: boolean }).buzzOpen).toBe(false);
});

test('ink that can never be saved keeps the logout behind a confirmation', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  await goTo(page, server, 2);
  // 白板 PUT 一律 413：不重試、保留筆跡
  await page.route(new RegExp(`/api/sessions/${id}/whiteboard$`), (route) => route.fulfill({ status: 413, contentType: 'application/json', body: JSON.stringify({ error: '筆跡太多' }) }));
  await stroke(page, 200);
  await expect(page.locator('#toast.error')).toContainText('白板筆跡沒有存到');
  await page.getByRole('button', { name: '返回課程' }).click();
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
  await page.getByRole('button', { name: '登出' }).first().click();
  await expect(page.getByRole('heading', { name: '白板筆跡還沒存到伺服器' })).toBeVisible({ timeout: 12_000 });
  await expect(page.getByTestId('lesson-card').first()).toBeVisible(); // 還沒登出
  await page.getByRole('button', { name: '仍要登出' }).click();
  await expect(page.getByLabel('帳號')).toBeVisible();
  await page.request.post('/api/login', { headers, data: { role: 'teacher', account: 'teacher', password: '11235813' } });
});

test('a draw for the whole class clicked between two slide changes is still sent', async ({ page }) => {
  const { id } = await teacherRoom(page);
  const g = await slideGate(page, id);
  const draws: string[] = [];
  page.on('request', (r) => {
    if (r.url().endsWith(`/api/sessions/${id}/control`) && r.method() === 'POST' && (r.postDataJSON() || {}).action === 'draw') draws.push(String((r.postDataJSON() || {}).filter));
  });
  g.mode = 'hold';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await page.getByTestId('draw-seat').click();
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('3', { timeout: 1500 });
  await g.release();
  await expect.poll(() => draws.length).toBeGreaterThan(0);
});

test('re-entering the session while a slide change is in flight shows the confirmed page, not an older GET', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  const g = await slideGate(page, id);
  g.mode = 'late';
  await page.getByTestId('next-slide').click();
  await expect(progress(page)).toHaveText('2', { timeout: 1500 });
  await expect.poll(async () => (await server()).slideIndex).toBe(1);
  await page.getByRole('button', { name: '返回課程' }).click();
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
  await g.release();
  await page.goto(`/#/session/${id}`);
  await expect(progress(page)).toHaveText('2');
});

test('ending the class waits until this class ink is saved', async ({ page }) => {
  const { id, server } = await teacherRoom(page);
  await goTo(page, server, 2);
  const w = await inkGate(page, id);
  w.mode = 'hold';
  await stroke(page, 200);
  await expect.poll(() => w.held.length).toBe(1);
  await page.getByRole('button', { name: '結束課堂' }).click();
  await page.getByRole('button', { name: '結束並保存' }).click();
  await page.waitForTimeout(600);
  expect(((await server()) as { ended?: boolean }).ended).toBe(false); // 筆跡還沒存到，先不結束
  await w.release();
  await expect.poll(async () => ((await server()) as { ended?: boolean }).ended).toBe(true);
  await expect(page.locator('#toast')).toContainText('課堂已結束');
});

test('leaving the classroom waits until its ink is saved (closing the tab right after does not lose it)', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  const w = await inkGate(page, id);
  w.mode = 'hold';
  await stroke(page, 200);
  await expect.poll(() => w.held.length).toBe(1);
  await page.getByRole('button', { name: '返回課程' }).click();
  await page.waitForTimeout(600);
  await expect(page.getByTestId('lesson-card')).toHaveCount(0); // 還在等存檔
  await w.release();
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
  expect(((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length).toBe(1);
});

test('going back into the classroom while leaving still waits for ink keeps the new board and both strokes', async ({ page }) => {
  const { id, server, slides } = await teacherRoom(page);
  await goTo(page, server, 2);
  const w = await inkGate(page, id);
  w.mode = 'hold';
  await stroke(page, 150); // A
  await expect.poll(() => w.held.length).toBe(1);
  await page.getByRole('button', { name: '返回課程' }).click(); // 等 A 存好才離開
  await page.waitForTimeout(300);
  await page.evaluate((sid) => (location.hash = `#/session/${sid}`), id); // 又回到同一堂
  await expect(page.getByTestId('whiteboard-canvas')).toBeVisible();
  await stroke(page, 300); // B
  w.mode = 'pass';
  await w.release();
  await page.waitForTimeout(800);
  await expect(page.getByTestId('whiteboard-canvas')).toBeVisible(); // 新白板沒有被舊的路由工作拆掉
  await expect.poll(async () => ((await (await page.request.get(`/api/sessions/${id}`)).json()).whiteboard[slides[1].id] || []).length).toBe(2);
});
