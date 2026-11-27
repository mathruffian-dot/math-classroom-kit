// 我的課程：先選年級、再選單元（老師 2026-11-27：太多單元了要分類）。
// 年級看課程 ID（g8／g9），單元看名稱開頭（「3-1 證明與推理（2）…」）；同一單元依 a、b、c… 排；
// 記住上次選的年級與單元；搜尋跨年級；自建、匯入、範例課程放「其他」。
import { test, expect } from '@playwright/test';

const baseURL = process.env.E2E_BASE_URL || `http://127.0.0.1:${process.env.MCK_PORT || 8787}`;

test('my courses: pick a grade, then a unit; lessons in order; choice remembered; search across grades', async ({ browser }) => {
  const context = await browser.newContext({ baseURL, viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();
  await page.goto('/');
  await page.getByLabel('帳號').fill('teacher');
  await page.getByLabel('密碼').fill('11235813');
  await page.locator('#login-form').getByRole('button', { name: '登入' }).click();
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
  const all = await page.getByTestId('lesson-card').count();
  expect(all).toBeGreaterThan(60); // 預設「全部」：所有課程都在，依年級、單元分組

  await page.getByTestId('course-grade-9').click();
  await expect(page.getByTestId('course-unit-9-3-1')).toBeVisible();
  // 選了九年級：只剩九年級的課程
  const titles9 = await page.getByTestId('lesson-card').locator('h3').allTextContents();
  expect(titles9.length).toBeLessThan(all);
  await page.getByTestId('course-unit-9-3-1').click();
  const titles = await page.getByTestId('lesson-card').locator('h3').allTextContents();
  expect(titles).toHaveLength(5);
  titles.forEach((t, i) => expect(t).toContain(`3-1 證明與推理（${i + 1}）`));
  await expect(page.locator('.course-unit-title')).toHaveCount(1);
  await expect(page.locator('.course-unit-title')).toContainText('九年級 3-1 證明與推理');
  await page.screenshot({ path: 'artifacts/screenshots/course-filter.png' });

  // 重新整理：還是九年級 3-1
  await page.reload();
  await expect(page.getByTestId('course-unit-9-3-1')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByTestId('lesson-card')).toHaveCount(5);

  // 搜尋跨年級（八上 3-2 的十字交乘）
  await page.getByTestId('course-search').fill('十字交乘');
  await expect(page.getByTestId('lesson-card').first()).toContainText('十字交乘');
  expect(await page.getByTestId('lesson-card').count()).toBeGreaterThanOrEqual(4);
  await page.getByTestId('course-search').fill('沒有這種課程名稱');
  await expect(page.getByTestId('course-empty')).toBeVisible();
  await page.getByTestId('course-search').fill('');

  // 其他：不是 g7／g8／g9 專案教材的課程
  await page.getByTestId('course-grade-other').click();
  await expect(page.locator('.course-unit-title').first()).toContainText('其他課程');
  expect(await page.getByTestId('lesson-card').count()).toBeGreaterThan(0);

  // 回到全部
  await page.getByTestId('course-grade-all').click();
  await expect(page.getByTestId('lesson-card')).toHaveCount(all);
  await context.close();
});
