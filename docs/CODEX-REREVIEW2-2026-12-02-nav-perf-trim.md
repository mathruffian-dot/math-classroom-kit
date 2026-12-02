第二輪唯讀複審建議**暫緩合併**。上一輪 #1、#3、#7 通過複核。#6 的三個原始案例已修正，但末段自評仍有一處漏擋。

## 【阻擋（合併前必修）】

- **#6 末段 `scale` 自評只把「今天的內容，我掌握了多少？」寫在 `eyebrow` 時，仍可存檔。** 我用記憶體後端測試同一份合成課程，將自評放在課後檢核、單元總測驗、魔王戰、步驟格鬥及十字交乘對戰之前。相同文字放在標題或題幹時，`PUT` 回 `400`，只放在 `eyebrow` 時回 `200`。目前 `eyebrow` 只比對「給自己打分數」和「最後/」，與交接文件所述的檢查範圍不符。請補上比對及回歸測試。上一輪的三個案例均已通過，包括題幹自評、特殊頁前的自評，以及有標準答案的首張「哪一個不一樣」正式題。 [教材驗證](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/validation.ts:452>) · [後端測試](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3735>)

## 【應修／建議（可另案處理）】

- **#1、#3 已解決。** 用延遲回傳驗證，換教師、換路由或換場次時，舊的加入對話框不會顯示。軟失效後會另發請求，較早的強制請求晚回時會得到 `null`，魔王戰錯誤處理也會先失效再重查。可將這些順序案例納入自動回歸測試。 [摘要載入](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:243>) · [學生加入](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4417>) · [魔王戰錯誤處理](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4477>)
- **#7 已補齊全套測試紀錄。** Playwright 原始報告與交接一致，267 項中 **266 通過、0 失敗、1 項依設定跳過**，唯一跳過的是魔王護盾手動截圖工具。報告起始時間晚於本輪程式與測試檔的最後修改時間。Edge channel 由交接中的執行指令載明。本次唯讀複審獨立執行了 TypeScript、`git diff --check`、兩項新增後端測試及 86 份目錄教材的驗證。全套 E2E 與 253 項單元測試的結果沿用既有紀錄。 [Playwright 報告](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/playwright-report/index.html>) · [最終驗證紀錄](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/REVIEW-2026-12-02-nav-perf-trim.md:52>)
- **上一輪建議已核對。** 單獨改變 `s.createdAt` 會改變 `liteDigest`。交接已說明 `{ legacy: true }` 還原同 ID 舊教材後，重新開課會採用還原版。學生讀取輕量摘要及教師讀取他人課程皆有 `403` 測試，可另案補上兩個獨立教師登入後，各自只取得所屬課程、班級與場次的完整驗證。 [摘要比對](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:89>) · [備份還原說明](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/REVIEW-2026-12-02-nav-perf-trim.md:45>) · [權限測試](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3708>)