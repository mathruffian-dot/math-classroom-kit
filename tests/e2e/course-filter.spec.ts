// 我的課程：先選類別（年級／其他）、再選單元、再顯示該單元課程；
// 同一單元依 a、b、c… 排；記住上次選的位置；搜尋跨年級；可檢視全部課程。
import { test, expect } from '@playwright/test';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;

test('my courses: pick category, then unit; lessons in order; choice remembered; search across grades', async ({ browser }) => {
  const context = await browser.newContext({ baseURL, viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  await page.goto('/');
  await page.getByLabel('帳號').fill('teacher');
  await page.getByLabel('密碼').fill('11235813');
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();

  // 第一層預設顯示年級類別卡片
  await expect(page.getByTestId('course-grade-8')).toBeVisible();
  await expect(page.getByTestId('course-grade-9')).toBeVisible();
  await expect(page.getByTestId('lesson-card')).toHaveCount(0);

  // 點進九年級 → 第二層顯示單元卡片
  await page.getByTestId('course-grade-9').click();
  await expect(page.getByTestId('course-unit-9-3-1')).toBeVisible();
  await expect(page.getByTestId('lesson-card')).toHaveCount(0);

  // 點進 3-1 單元 → 第三層只顯示 5 堂課
  await page.getByTestId('course-unit-9-3-1').click();
  const titles = await page.getByTestId('lesson-card').locator('h3').allTextContents();
  expect(titles).toHaveLength(5);
  titles.forEach((t, i) => expect(t).toContain(`3-1 證明與推理（${i + 1}）`));
  await expect(page.locator('.course-unit-title')).toHaveCount(1);
  await expect(page.locator('.course-unit-title')).toContainText('九年級 3-1 證明與推理');
  await page.screenshot({ path: 'artifacts/screenshots/course-filter.png' });

  // 重新整理：記住九年級 3-1
  await page.reload();
  await expect(page.getByTestId('lesson-card')).toHaveCount(5);
  await expect(page.locator('.course-unit-title')).toContainText('九年級 3-1 證明與推理');

  // 搜尋跨年級（八上 3-2 的十字交乘）
  await page.getByTestId('course-search').fill('十字交乘');
  await expect(page.getByTestId('lesson-card').first()).toContainText('十字交乘');
  expect(await page.getByTestId('lesson-card').count()).toBeGreaterThanOrEqual(4);
  await page.getByTestId('course-search').fill('沒有這種課程名稱');
  await expect(page.getByTestId('course-empty')).toBeVisible();
  await page.getByTestId('course-search').fill('');

  // 返回單元清單 → 返回課程類別 → 點其他課程
  await page.getByTestId('course-back-grade').click();
  await expect(page.getByTestId('course-unit-9-3-1')).toBeVisible();
  await page.getByTestId('course-back-root').click();
  await expect(page.getByTestId('course-grade-other')).toBeVisible();
  await page.getByTestId('course-grade-other').click();
  await expect(page.locator('.course-unit-title').first()).toContainText('其他課程');
  expect(await page.getByTestId('lesson-card').count()).toBeGreaterThan(0);

  // 返回類別並切換全部課程
  await page.getByTestId('course-back-root').click();
  await page.getByTestId('course-grade-all').click();
  expect(await page.getByTestId('lesson-card').count()).toBeGreaterThan(60);
  await context.close();
});
