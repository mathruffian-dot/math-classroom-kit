import { defineConfig, devices } from '@playwright/test';
import os from 'node:os';
import path from 'node:path';

// 自己啟動的測試伺服器用一個全新的暫存資料夾存 Durable Object 資料，不受本機舊課堂影響。
// MCK_PORT 可換連接埠（本機已經有別的開發伺服器在 8787 時用）。
const port = process.env.MCK_PORT || '8787';
// 一律在新的子資料夾：e2e 會把測試題庫（自編假題目）匯入，不能碰到外面指定的資料夾裡既有的題庫
const persistDir = path.join(process.env.MCK_PERSIST_DIR || os.tmpdir(), `mck-e2e-${Date.now()}`);

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 45_000,
  expect: { timeout: 8_000 },
  fullyParallel: false,
  workers: 1,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  webServer: process.env.E2E_BASE_URL ? undefined : {
    command: 'npm run dev',
    // MCK_BANK_SRC：練功坊的測試題庫（自編的假題目）在啟動前匯入暫存的本機 D1／R2
    env: { MCK_PERSIST_DIR: persistDir, MCK_PORT: port, MCK_BANK_SRC: 'tests/fixtures/practice-bank' },
    url: `http://127.0.0.1:${port}/api/config`,
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
  use: {
    baseURL: process.env.E2E_BASE_URL || `http://127.0.0.1:${port}`,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  // 本機可設 PW_CHANNEL=msedge 直接使用已安裝的 Edge，不必下載瀏覽器。
  // PW_BROWSER=webkit：改用 WebKit（先 npx playwright install webkit），例如魔王戰版面檢查 raid-layout.spec.ts。
  projects: [
    process.env.PW_BROWSER === 'webkit'
      ? { name: 'webkit', use: { ...devices['Desktop Safari'] } }
      : { name: 'chromium', use: { ...devices['Desktop Chrome'], channel: process.env.PW_CHANNEL || undefined } },
  ],
});
