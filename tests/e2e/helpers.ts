import { expect, type Page } from '@playwright/test';

/** 確認已進入教師「我的課程」首頁（年級分類根層或課程清單）。 */
export async function expectTeacherHome(page: Page) {
  await expect(page.getByTestId('course-filter')).toBeVisible();
}

/** 切到「全部課程」並確認課程卡已顯示，讓舊有依標題啟動課堂的 E2E 測試不需硬寫年級／單元階層。 */
export async function openAllCourses(page: Page) {
  await expectTeacherHome(page);
  const allBtn = page.getByTestId('course-grade-all');
  if (await allBtn.isVisible()) {
    await allBtn.click();
  } else if (!(await page.getByTestId('lesson-card').first().isVisible())) {
    const backBtn = page.getByTestId('course-back-root');
    if (await backBtn.isVisible()) await backBtn.click();
    await page.getByTestId('course-grade-all').click();
  }
  await expect(page.getByTestId('lesson-card').first()).toBeVisible();
}

/** 進入「遊戲區」後點開「十字交乘對戰」分類卡片。 */
export async function openCrossGames(page: Page) {
  const crossCard = page.getByTestId('game-cross');
  const catBtn = page.getByTestId('game-category-cross');
  const backBtn = page.getByTestId('game-back-root');
  await expect(crossCard.or(catBtn).or(backBtn)).toBeVisible();
  if (await crossCard.isVisible()) return;
  if (await backBtn.isVisible()) await backBtn.click();
  await catBtn.click();
  await expect(crossCard).toBeVisible();
}
