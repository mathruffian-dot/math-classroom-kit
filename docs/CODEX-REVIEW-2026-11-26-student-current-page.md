# Codex 審核（首輪）：學生端只收到已翻到的頁（2026-11-26）

模型 gpt-6.2-sol、reasoning high、唯讀。審核範圍 `git diff f63aa6c`。

### 1. 阻擋（合併前必修）

1. **一般截圖的瀏覽器快取會跨越課堂授權。** `private, max-age=86400` 允許同一瀏覽器在一天內直接重用回應。共用 iPad 上，老師預載的後頁截圖可能在登出後仍可讀取。同一學生進入新場次時，也可能沿用上一堂的截圖。這兩種情況都可能在 Worker 有機會回 `401` 或 `403` 前就取得圖片。建議讓資產每次重用前重新驗權，例如採用 `private, no-cache` 並在授權後才處理條件式回應，再用同一瀏覽器驗證換身分、換場次及教師預載。位置：[worker/app.ts:1544](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1544>)、[src/main.ts:1207](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1207>)。

2. **老師往前翻再翻回時，學生可能一直看見舊的佔位進度。** `viewSignature()` 沒有納入 `maxSlide`。如果學生最後畫在第 1 頁，老師快速翻到第 3 頁再回第 1 頁，而學生只收到最後一份快照，前端會更新 `view`，卻沿用原本的進度點和停用的「下一頁」。WebSocket 本身也會合併短時間內的更新，因此穩定連線時也可能碰到。建議把 `reachedOf(s)` 納入學生端重畫判斷，並測試當前頁相同、只有可見範圍擴大的快照。位置：[src/main.ts:2587](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2587>)、[src/main.ts:2805](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2805>)、[worker/index.ts:268](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/index.ts:268>)。

3. **作答端點會先驗證未到頁的活動，再檢查是否開放。** `/answers` 從完整教材找活動並呼叫 `validateAnswer()`，之後才檢查目前頁和作答狀態。驗證錯誤會透露題型特徵、選項範圍或數值題的小題數，即使該頁在學生快照中是佔位。建議先用已到頁範圍查活動，對未到頁與未知活動回相同的通用錯誤，再做題型驗證。已到頁的合法重送可繼續沿用原本的去重流程。位置：[worker/app.ts:2336](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2336>)、[worker/app.ts:2365](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2365>)、[worker/validation.ts:726](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/validation.ts:726>)。

4. **舊場次與舊備份的作答、批改仍可能越過可見範圍。** 舊場次沒有 `maxSlide`，老師曾在後頁收作答並發回批改，再翻回前頁時，該後頁依相容規則成為佔位。`sessionView()` 仍會送出學生在該頁的作答、教師評語與批註，以及原始 `session.releaseRev` 中的活動 ID。舊備份還原也會保留這些作答和批改，且同班學生可按場次 ID 讀取。建議以同一份已到頁活動 ID 集合過濾 `answers`、`grades` 和重送回應，並從學生檢視移除教師控制用的 `releaseRev`。位置：[worker/app.ts:989](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:989>)、[worker/app.ts:2363](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2363>)、[worker/app.ts:3064](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3064>)。

### 2. 應修（不擋合併，可列入已知限制）

- **換課堂與切換自主瀏覽時，應在接收快照時更新 `studentSlide`。** 新場次若直接以自主模式送達，舊頁碼只要仍在新場次的可見範圍內，就會被沿用。老師換頁時若學生開著畫布或對話框，`busy` 也可能跳過更新 `studentSlide` 的 `renderSession()`。建議以場次 ID 判斷重置，在同步轉自主時以新快照的老師頁碼為起點，並在關閉覆蓋層後套用延後的重畫。位置：[src/main.ts:1123](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1123>)、[src/main.ts:2749](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2749>)、[src/main.ts:2803](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2803>)。
- **備份測試只驗證寫出 `maxSlide`。** 新測試沒有呼叫還原。若直接還原同一份測試備份，既有驗證會拒絕其中的 `p3--fig1`，因為它只接受投影片本身的 ID。建議加入「翻到後頁、翻回、備份、還原、讀回」的測試，並讓還原、寫入與學生端過濾共用白板鍵的辨識規則。位置：[tests/backend.test.mjs:3556](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/tests/backend.test.mjs:3556>)、[worker/app.ts:3136](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:3136>)。
- **動畫海報的共用規則需要明訂。** `figures` 可引用 `anim-` 海報，一旦有已到頁把它當一般截圖引用，資產檢查就會直接放行。若延續原本的 `anim-` 解鎖規則，應在 validator 保留這個檔名前綴。若允許教材刻意把海報提早展示，應把此取捨寫進作者文件並補測試。位置：[worker/app.ts:913](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:913>)、[worker/validation.ts:484](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/validation.ts:484>)。
- **文件應說清楚「翻到」以伺服器收到的換頁為準。** 一般換頁和遊戲區跳轉都經過 `moveSlide()`，教師的樂觀顯示照常。教師快速連點時，待送的頁碼可能被更晚的一次點擊取代，因此只在教師畫面短暫顯示的頁面可能沒有計入 `maxSlide`。另外，安全文件將自訂 HTML 寫成也要求有進行中的課堂，實作仍允許同班學生讀取已結束場次的已到頁 HTML。建議在文件分別寫明這兩個行為。位置：[src/main.ts:4077](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:4077>)、[worker/app.ts:1784](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1784>)、[worker/app.ts:1586](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:1586>)、[docs/SECURITY.md:14](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/docs/SECURITY.md:14>)。

### 3. 建議

- 把後端測試中「即時推送共用 `sessionView`」的註解補成直接驗證 `liveView()` 的斷言。瀏覽器測試可加上快照合併、切換場次、同一瀏覽器換身分，以及實際 Worker 資產綁定下的公開路徑檢查。現有的獨立瀏覽器 context 適合驗證角色隔離，同一瀏覽器的案例則能覆蓋快取。 [Cloudflare 靜態資產綁定](https://developers.cloudflare.com/workers/static-assets/binding/)
- 本輪唯讀審核涵蓋 `git diff f63aa6c` 與未追蹤的審核文件和 E2E 檔。TypeScript 型別檢查、`git diff --check`，以及在記憶體執行的兩個相關後端測試皆通過。Playwright 與正式 Cloudflare 環境本輪未重跑。

仍有 4 項阻擋級問題，合併前必修。
