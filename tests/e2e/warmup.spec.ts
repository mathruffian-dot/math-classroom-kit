// 確認課前暖身／課後自評頁已全面移除，並保留「數值容許誤差＋全班 80% 達標慶祝」與「無正解單選不計達標條」行為驗證。
import { test, expect, type Page, type Browser, type BrowserContext } from '@playwright/test';
import { openAllCourses } from './helpers';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;
const contexts: BrowserContext[] = [];
const cleanup: { context: BrowserContext; id: string }[] = [];
let tempLessonId = '';

async function surface(browser: Browser, width: number, height: number, touch = false) {
  const context = await browser.newContext({ baseURL, viewport: { width, height }, hasTouch: touch, deviceScaleFactor: 1 });
  contexts.push(context);
  return { context, page: await context.newPage() };
}
async function loginStudent(page: Page, seat: number) {
  await page.goto('/#/student');
  await page.getByLabel('座號').fill(String(seat));
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expect(page.getByTestId('session-slide')).toBeVisible();
}
async function answerTab(page: Page) {
  const tab = page.locator('.phone-tabs [data-tab="answer"]');
  if (await tab.isVisible()) await tab.click();
}

test.afterEach(async () => {
  for (const r of cleanup.splice(0)) await r.context.request.delete(`/api/sessions/${r.id}`, { headers: { Origin: baseURL }, data: {} });
  if (tempLessonId && contexts[0]) {
    await contexts[0].request.delete(`/api/lessons/${tempLessonId}`, { headers: { Origin: baseURL }, data: {} }).catch(() => {});
    tempLessonId = '';
  }
  await Promise.all(contexts.splice(0).map((c) => c.close()));
});

test('intro warmup and outro self-rating slides are removed; tolerance and class-goal bar work on regular slides', async ({ browser }) => {
  test.setTimeout(180_000);
  const teacher = await surface(browser, 1440, 900);
  const tp = teacher.page;
  await tp.goto('/');
  await tp.getByLabel('帳號').fill('teacher');
  await tp.getByLabel('密碼').fill('11235813');
  await tp.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await openAllCourses(tp);

  const dash = await (await tp.request.get('/api/dashboard')).json();
  const cl = dash.classes.find((c: { code: string }) => c.code === 'DEMO801');
  await tp.request.patch(`/api/classes/${cl.id}`, { headers: { Origin: baseURL }, data: { requireCode: false } });

  // 1. 確認 2-2(1) 與 2-2(2) 已移除「估一估／哪一個不一樣／暖身」開頭頁與「給自己打分數／後設認知」結尾頁
  for (const lid of ['g8-2-2a', 'g8-2-2b']) {
    const res = await tp.request.get(`/api/lessons/${lid}`);
    expect(res.ok()).toBeTruthy();
    const { lesson } = await res.json();
    expect(lesson.slides[0].phase).not.toBe('暖身');
    expect(lesson.slides[0].title).not.toMatch(/估一估|哪一個不一樣/);
    expect(lesson.slides.some((s: { phase?: string; title: string }) => s.phase === '後設認知' || /給自己打分數|掌握了多少/.test(s.title))).toBe(false);
  }

  // 2. 建立暫時測試課程驗證容許誤差、80% 達標慶祝條與無正解單選題
  tempLessonId = `e2e-goal-${Date.now()}`;
  const putRes = await tp.request.put(`/api/lessons/${tempLessonId}`, {
    headers: { Origin: baseURL },
    data: {
      lesson: {
        schemaVersion: 1,
        id: tempLessonId,
        title: 'E2E 達標條與容許誤差測試課',
        description: '驗證數值容許誤差與全班 80% 達標慶祝條',
        subject: '數學',
        duration: 45,
        objectives: ['估算近似值'],
        slides: [
          {
            id: 'est-num',
            phase: '精熟練習',
            eyebrow: '01 / 數值估算',
            title: '求 2√3 的近似值',
            body: '在計算題中先估算 2√3 的大小，答對接近 3.464（誤差 0.1 內）就算通過。',
            activity: {
              id: 'est-q',
              type: 'numeric',
              prompt: '2√3 大約是多少？',
              answer: '3.464',
              tolerance: 0.1,
            },
          },
          {
            id: 'open-single',
            phase: '概念討論',
            eyebrow: '02 / 開放討論',
            title: '你比較習慣哪一種化簡順序？',
            body: '選出你的作法，沒有唯一標準答案。',
            activity: {
              id: 'open-q',
              type: 'single',
              prompt: '選一種比較順手的順序',
              options: ['先約分再開根號', '先乘除再化簡', '先各自化簡', '視數字大小決定'],
            },
          },
        ],
      },
    },
  });
  expect(putRes.ok(), await putRes.text()).toBeTruthy();

  await tp.reload();
  await openAllCourses(tp);
  await tp.getByTestId('lesson-card').filter({ hasText: 'E2E 達標條與容許誤差測試課' }).getByRole('button', { name: '開始上課' }).click();
  await tp.locator('#start-form select').selectOption('demo-class');
  await tp.locator('#start-form').getByRole('button', { name: '開始上課' }).click();
  await expect(tp.getByTestId('session-slide')).toBeVisible();
  cleanup.push({ context: teacher.context, id: tp.url().split('/session/')[1] });

  const students = [];
  for (const [seat, w, h] of [[36, 390, 844], [37, 1080, 810], [38, 1080, 810]] as const) {
    const s = await surface(browser, w, h, true);
    await loginStudent(s.page, seat);
    students.push(s.page);
  }
  await tp.getByTestId('toggle-activity').click();
  for (const [i, s] of students.entries()) {
    await answerTab(s);
    await s.locator('#numeric-answer').fill(['3.5', '3.4', '3.46'][i]);
    await s.getByTestId('submit-answer').click();
    if (i === 0) await expect(tp.getByTestId('class-goal')).toBeVisible();
  }
  await expect(tp.getByTestId('class-goal')).toHaveClass(/hit/);
  await expect(tp.getByTestId('class-goal')).toContainText('全班達標');
  await expect(tp.locator('.confetti-layer')).toHaveCount(1);
  await tp.getByRole('button', { name: '公布結果' }).click();
  await expect(students[0].getByTestId('class-goal')).toContainText('3／3 人答對');

  // 第 2 頁：無正解單選題（不顯示達標條）
  await tp.locator('.slide-dots button').nth(1).click();
  await expect(tp.locator('.room-progress span').first()).toHaveText('2');
  await tp.getByTestId('toggle-activity').click();
  for (const [i, s] of students.entries()) {
    await answerTab(s);
    await s.locator('.answer-option').nth(i).click();
    await s.getByTestId('submit-answer').click();
  }
  await tp.getByRole('button', { name: '公布結果' }).click();
  await expect(tp.getByTestId('class-goal')).toHaveCount(0);
});
