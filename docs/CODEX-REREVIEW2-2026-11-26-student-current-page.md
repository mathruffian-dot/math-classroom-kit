# Codex 複審（第 2 次，最後一輪）：學生端只收到已翻到的頁（2026-11-26）

模型 gpt-6.2-sol、reasoning high、唯讀。

### 1. 阻擋（合併前必修）

1. **升級前的截圖快取仍可能跨登入重用。** 一般截圖、放大圖、動畫封面、播放器和預載都已改走 `assetUrl()`，Worker 也會先驗權再回 `304`。但舊版曾以 `private, max-age=86400` 儲存無 `?k` 的網址。在共用裝置上，老師載入截圖後登出，下一位使用者若從舊分頁或瀏覽紀錄再次請求同一網址，尚未過期的回應可能直接由瀏覽器提供。新版的 `no-cache` 要等請求抵達 Worker 才能生效。建議上線時驗證並清除共用裝置的既有快取，並把新網址改用**每次登入新發的代號加課堂 ID**。目前 `user.id` 在同一帳號或座號重新登入時相同，`preloaded` 也會跨登出保留。這項為程式碼與快取規格推理，尚未用 iPad 實機重現。 [src/main.ts:467](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:467>)、[src/main.ts:1216](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1216>)、[worker/app.ts:1559](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1559>)、[RFC 9111 §4](https://www.rfc-editor.org/rfc/rfc9111.html#section-4)。

2. **合法的舊教材可能讓整份備份無法還原。** `inkOwners()` 已修好學生白板過濾。`p0--fig0` 同時可能屬於 `p0` 與 `p0--fig0` 時，兩頁都已到達才會送出。工作樹的 27 份教材也都符合新規則。但唯讀測試確認，基底版接受含 `--` 的頁 ID，新版仍可讀取已存的場次，匯出的備份卻會在還原時回 `400`。即使備份只有場次快照含該 ID，也會拒絕整份匯入。建議新建與編輯繼續採嚴格驗證，還原走相容驗證，沿用 `inkOwners()` 保守過濾舊筆跡。 [worker/validation.ts:448](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/validation.ts:448>)、[worker/app.ts:1073](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1073>)、[worker/app.ts:3045](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3045>)、[worker/app.ts:3088](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3088>)。

3. **舊的交卷確認框可以把新一輪測驗交掉。** 學生在測驗 A 留著「確定交卷？」時，老師開始測驗 B。學生收到新快照後按舊確認鈕，`closeModal()` 會先補畫 B，接著處理器從最新的 `view.quiz` 取出 B 的 ID 送出。伺服器會接受這個 ID 並鎖卷，學生可能在看到新題前就交了空白卷。這個缺陷在基底版已存在，本輪的補畫流程仍會觸發它。建議開框時綁定 `sessionId` 和 `runId`，任一值改變就撤銷舊確認。 [src/main.ts:159](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:159>)、[src/main.ts:3710](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3710>)、[worker/app.ts:2551](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2551>)、[worker/app.ts:2575](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2575>)。

### 2. 應修（不擋合併，可列入已知限制）

- **一般畫布補畫已修好，對話框仍有路由缺口。** 老師換頁時，標準學生路由會在畫布按「完成」或「取消」後補畫。按「完成」會先保存畫布草稿。學生若從網站根路徑重新開啟且登入仍有效，`renderRoute()` 也會載入學生課堂，但 `closeModal()` 只在路徑以 `/student` 開頭時補畫。此時關框會清掉 `renderStale`，畫面可能留在舊頁。建議以實際掛載的課堂與場次判斷。 [src/main.ts:159](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:159>)、[src/main.ts:2974](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2974>)、[src/main.ts:3120](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3120>)。
- **只更新可翻頁範圍也會重建手寫鍵盤。** 教師快速往前翻再返回，學生若只收到最後一份快照，`maxSlide` 改變就會整頁重畫。同題已輸入的答案和鍵盤焦點可恢復，尚未辨識的筆跡會隨手寫板銷毀，進行中的辨識也可能因輸入框被替換而丟棄結果。建議只有可翻範圍改變時，局部更新進度點和翻頁按鈕。 [src/main.ts:854](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:854>)、[src/main.ts:1069](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1069>)、[src/main.ts:2597](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2597>)。
- **上輪其餘應修項目已核對。** 學生快照已移除 `releaseRev`、`resultsSlide`、`photoSlide`，備份測試也已分別驗證 `slideIndex=0` 與 `maxSlide=3`。仍缺三個端到端斷言：用學生自己的有效照片測未到頁 OCR、建立後頁已發回的批改再驗證過濾，以及備份還原 `--anim` 筆跡。現有 OCR 測試會先因照片不存在而回 `404`。 [worker/app.ts:1006](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1006>)、[worker/app.ts:2509](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2509>)、[tests/backend.test.mjs:3523](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3523>)、[tests/backend.test.mjs:3585](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3585>)。

### 3. 建議

- **未到頁的真實 ID 仍會透露少量教材資訊。** 例如 `b-rationalize` 可看出後面會教分母有理化。這符合交接檔保留頁 ID 的設計。若也要隱藏單元提示，佔位改用依頁序產生的 ID 即可。沿學生快照、即時推送、自訂 HTML、白板與資產路由檢查，除上述舊快取外，未發現其他能讀取未到頁正文或受保護檔案的管道。共用圖及同班舊場次已到頁的 HTML 依既定規則仍可讀。 [worker/app.ts:934](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:934>)、[content/lessons/g8-2-2b.json:944](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/content/lessons/g8-2-2b.json:944>)、[docs/SECURITY.md:14](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/docs/SECURITY.md:14>)。
- 本輪唯讀審查涵蓋 `git diff f63aa6c` 與 7 個未追蹤檔。TypeScript、`git diff --check` 與在記憶體內執行的 115 個後端測試均通過，另以獨立測試確認舊備份還原失敗。Playwright、iPad 實機與正式 Cloudflare 環境尚未驗證。

本輪仍有 3 項阻擋級問題，合併前需修正。
