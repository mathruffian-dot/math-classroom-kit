# Codex 複審（第 1 次）：學生端只收到已翻到的頁（2026-11-26）

模型 gpt-6.2-sol、reasoning high、唯讀。

### 1. 阻擋（合併前必修）

1. **共用 iPad 仍可能沿用上一位使用者載入的截圖。** 新的 HTTP 回應會先驗權，再處理 `If-None-Match`，這段順序正確。但舊版已用 `max-age=86400` 保存的同網址回應，在到期前可以直接重用。新版登出也只切換 hash 路由，沿用同一份文件，而瀏覽器可以重用該文件已載入的圖片。老師看過後頁再把裝置交給學生時，學生可能從本機取得這張圖，請求未必會抵達 Worker。建議讓所有截圖入口共用載入邏輯，以版本化網址隔離舊快取，並在身分或課堂切換時隔離圖片及清理預載。上線前用同一個瀏覽器重現「老師已載入 → 登出 → 學生登入」。[worker/app.ts:1540](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1540>)、[src/main.ts:1206](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1206>)、[src/main.ts:3246](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3246>)、[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html#section-4)、[HTML 圖片重用規範](https://html.spec.whatwg.org/multipage/images.html#the-list-of-available-images)

2. **白板鍵碰撞會送出未到頁的筆跡。** 已用記憶體測試重現。教材可同時有已到頁 `p0`（含第 1 張圖）和未到頁 `p0--fig0`。後頁的白板鍵會被寫入端認成 `p0` 的放大圖筆跡，`visibleInk()` 也會用同一解讀放行。學生回應因此同時包含後頁佔位與後頁筆跡。建議讓一般頁、放大圖和動畫使用不會碰撞的鍵，並讓寫入、還原與學生過濾共用同一套解析規則。對既有歧義鍵，應等所有可能的歸屬頁都可見才送出。[worker/validation.ts:79](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/validation.ts:79>)、[worker/app.ts:1070](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1070>)、[worker/app.ts:2788](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2788>)、[worker/app.ts:3157](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3157>)

3. **學生關閉畫布後，可能仍停在舊頁或看到舊的翻頁範圍。** `viewSignature()` 已納入 `reachedOf(s)`，`applyViewNow()` 也會先更新 `studentSlide`。但學生開著作答畫布時，程式會更新 `view`、跳過重畫，而且只替教師記下待重畫狀態。老師此時翻頁，學生按取消關閉畫布後，畫面仍可能停在舊頁。後續同簽章的推送也不會補畫。建議學生端同樣記錄待重畫，並在畫布或對話框關閉後用最新的 `view` 重畫，同時保留同頁草稿。[src/main.ts:159](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:159>)、[src/main.ts:2587](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2587>)、[src/main.ts:2788](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2788>)、[src/main.ts:2805](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2805>)、[src/main.ts:3124](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3124>)

### 2. 應修（不擋合併，可列入已知限制）

- **作答、辨識與批改過濾的實作正確，新增測試有兩個缺口。** `/answers` 與 `/ocr-work` 都在已到頁範圍找題目，未到頁與不存在的活動在各自端點回相同錯誤。舊場次的 `answers`、`grades` 按可見活動過濾，移除 `releaseRev` 也沒有學生前端依賴。現有 OCR 測試在找不到照片時就回 404，未走到題目檢查。舊場次測試也沒有建立已發回的批改。建議用學生自己的有效照片與後頁可辨識題型比較錯誤，並加一筆後頁已發回批改，檢查學生看不到、教師仍看得到。[worker/app.ts:998](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:998>)、[worker/app.ts:2361](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2361>)、[worker/app.ts:2496](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2496>)、[tests/backend.test.mjs:3519](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3519>)、[tests/backend.test.mjs:3564](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3564>)
- **備份測試應讓目前頁與最大到達頁不同。** 一般的放大截圖鍵可隨備份還原。現有測試在第 4 頁結束並備份，此時 `slideIndex` 和 `maxSlide` 都是 `3`。建議在備份前翻回第 1 頁，再驗證兩個值各自保留，並補一筆動畫白板鍵。[worker/app.ts:3085](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3085>)、[tests/backend.test.mjs:3570](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3570>)
- **舊場次仍會帶出少量後頁活動中繼資料。** `session` 整包展開會保留 `resultsSlide` 和 `photoSlide`。舊場次沒有 `maxSlide`、老師又已往回翻時，這兩個值可能指出目前未到頁曾公布結果或派發拍照題。建議從學生回應移除這兩個前端未使用的欄位。[worker/app.ts:1010](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1010>)、[worker/app.ts:1926](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1926>)、[worker/app.ts:2200](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2200>)

### 3. 建議

- **資產、即時推送與文件。** `anim-` 即使被當作 `figures` 引用，仍須通過動畫解鎖。`liveView()` 已有直接測試，`SECURITY.md` 也已寫明「翻到」以伺服器收到的換頁為準，以及同班學生可讀已結束場次的已到頁 HTML。我沿場次查詢、即時推送、教材資產入口、備份與匯出檢查，除上列筆跡、快取與中繼資料外，未在這些程式路徑發現其他未到頁內容或資產出口。[worker/app.ts:913](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:913>)、[worker/app.ts:1266](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1266>)、[worker/index.ts:429](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/index.ts:429>)、[docs/SECURITY.md:14](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/docs/SECURITY.md:14>)
- **驗證範圍。** 本輪唯讀檢查了追蹤差異與 5 個未追蹤檔。TypeScript、`git diff --check` 與記憶體執行的 115 項後端測試通過。`304` 的模擬測試通過，外層 Worker 的狀態與標頭轉送已讀碼核對。Playwright、實機 iPad 和正式 Cloudflare 尚未執行。建議在慢網路量一次預載後重新驗權的延遲，並讓「向前跳再跳回」的 E2E 固定只交付最後一份快照，確保測到合併推送情境。交接檔的 E2E 數量也應從 4 更新為 5。[worker/index.ts:440](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/index.ts:440>)、[tests/e2e/student-current-page.spec.ts:154](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/e2e/student-current-page.spec.ts:154>)、[Cloudflare 靜態資產標頭](https://developers.cloudflare.com/workers/static-assets/headers/)

本輪仍有 3 項阻擋級問題，須在合併前修正。
