# 審核交接：學生端只收到老師已翻到的頁（2026-11-26）

## 需求

老師在討論串選擇「改成只送到目前頁」：

- 學生端只收到老師已翻到的頁，也就是目前頁和之前各頁；後面的頁要等老師翻到才送。
- 課本截圖等課程資產的網址也照同樣規則，擋住還沒翻到的頁。
- 老師端不受影響。

## 基底

- 分支 `feat/student-current-page`，基底是本機 main `f63aa6c`。
- 基底已包含 `claude/slide-lag`：老師換頁先顯示再同步、預載前後頁課本截圖。

## 改了哪些檔

| 檔案 | 內容 |
| --- | --- |
| `shared/types.ts` | `Session.maxSlide?`：這堂課翻到過的最大頁碼。`Slide.pending?: true`：學生端的佔位頁。 |
| `worker/app.ts` | 新增 `reachedSlide()`、`pendingSlide()`、`visibleInk()`／`inkOwners()`、`studentMayLoadAsset()`（取代 `studentMayLoadAnimation()`）、`findActivity()`。截圖改成 `private, no-cache`，並支援 ETag／304。學生的作答、批改只送已翻到的頁，學生端 `session` 拿掉 `releaseRev`、`resultsSlide`、`photoSlide`。`moveSlide()` 會更新 `maxSlide`，`openSession()` 從 0 開始，備份還原保留 `maxSlide`。`sessionView()` 學生端的改動：後面的頁換成佔位、`description`／`objectives` 清空、白板只送已翻到的頁。資產路由對學生全面檢查，自訂 HTML 路由也擋住還沒翻到的頁。 |
| `worker/validation.ts` | `validateLesson` 是白名單，教材裡寫了 `pending` 也不會保留（有測試）。頁 ID 不能含 `--`（白板鍵保留用）；`{ legacy: true }` 只用在備份還原。 |
| `src/main.ts` | `reachedOf()`。學生端：佔位頁的進度點是空心、停用；自主翻頁只能在 0..maxSlide 內移動（下一頁鈕、進度點、鍵盤）；預載只預載已翻到的頁；`slideMarkup()` 遇到佔位頁顯示「老師還沒翻到這一頁」（正常流程不會出現）。同步翻頁時 `studentSlide` 跟著老師目前的頁（見設計重點 6）。審核後再加上：`assetUrl()`（截圖網址加上登入＋課堂代號）；`viewSignature` 納入可見範圍；學生開著畫布、對話框時記下 `renderStale`，關閉後補畫；交卷確認框綁定 runId。 |
| `src/styles.css` | `.slide-dots .pending`：空心點。 |
| `docs/ARCHITECTURE.md`、`docs/SECURITY.md`、`docs/AUTHORING.md` | 寫入資料契約、API 權限與作者注意事項。 |
| `tests/backend.test.mjs` | 新測試（見下方）。原有的動畫測試改成老師先翻到該頁，再驗證動畫仍鎖住。 |
| `tests/e2e/student-current-page.spec.ts` | 新的 e2e，共 5 項，學生端一律用獨立的 browser context。 |

## 設計重點

1. **可見範圍是 0..maxSlide。** `maxSlide` 存在 session 裡，`moveSlide()` 時取 `max(原本, 新頁)`，只增不減。
   - 老師往回翻時，已翻過的頁不收回。
   - `reachedSlide()` 取 `max(slideIndex, maxSlide ?? slideIndex)`。部署前就開著的舊場次沒有這個欄位，所以以目前頁為準。
   - 所有換頁都走 `moveSlide()`，包括課堂的 `slide` 指令和遊戲區開魔王戰，所以 `maxSlide` 一定會跟著更新。
2. **佔位頁的內容。** 佔位頁是 `{ id, title: '', body: '', pending: true }`，只保留頁數與 id。
   - 不含 title、body、eyebrow、phase、bullets、figures、animation、videos、interactive、customHtml、activity、source、各種 page 旗標。
   - 前端的頁數（`1 / N`）與進度點數量不變。
   - 進度點上原本的 `has-q`（有題目）與 `phase` 提示，也因此不再透露後面頁的設計。
3. **課程層級的資料。** 學生端的 `description` 是 `''`，`objectives` 是 `[]`，只留 `title`。這兩項常寫到後面各頁的重點，各單元審核都把它們算成洩答來源。前端學生畫面原本就沒用到這兩項。
4. **資產網址（`/api/assets/lessons/…`）。**
   - 老師：全部 200。
   - 學生：所屬班級要有進行中（未結束）的課堂，而且檔案被那堂課 0..maxSlide 某一頁的 `figures`、`animation.src` 或 `animation.poster` 引用。
   - `anim-` 檔案另外要通過原本的 `animationUnlocked()`。
   - 共用圖只要有一頁已翻到就可以讀。
   - **行為改變：** 以前一般截圖只要登入就能讀，現在沒有被任何已翻到的頁引用的檔案（包括沒人引用的檔案）也回 403；課堂結束後學生也讀不到。
   - 沒登入的人仍然是 401。
5. **其他學生管道。**
   - `/api/sessions/:id/slides/:slideId/html`：學生讀還沒翻到的頁回 403。
   - 白板 `whiteboard`：學生只收到已翻到的頁的筆跡，包含 `頁ID--figN`、`頁ID--anim`。
   - 即時推送（`liveView`）、`/api/student/session` 與 `/api/sessions/:id` 共用 `sessionView()`，規則一致。
6. **自主翻頁模式。**
   - 下一頁鈕在 `index >= maxSlide` 時停用。
   - 超過 maxSlide 的進度點停用。
   - `go-slide` 處理時再檢查一次。鍵盤 ←／→ 走同一個按鈕，所以也受限。
   - 學生停的頁若超出範圍（例如換了一堂課），會回到老師目前的頁。
   - **順便修正：** 同步翻頁時，`studentSlide` 現在會跟著老師目前的頁。原本它停在學生剛進課堂時的頁，老師切成自主瀏覽時，學生會跳回那一頁（e2e 測到）。
7. **預載（slide-lag）。** 學生端只預載已翻到的鄰頁。佔位頁本來就沒有 figures，另外也明確跳過 `pending`。
   - **取捨：** 學生端失去「預載下一頁」的效益。下一頁一定是老師翻到時才開始下載，換頁後圖片會晚一點出現。老師端預載不變。
8. **其他使用整堂課程資料的地方（已檢查）。**
   - 遊戲區、魔王戰：題庫在伺服器（`raidBank`），學生只拿 `raidView`。
   - 課後檢核／PK、單元總測驗：`quizView`／`viewRun` 白名單；`lesson.quiz` 原本就刪掉；`lesson.unitQuiz` 只有課程 ID 與標題，保留。
   - 步驟格鬥、十字交乘：`duelView`／`crossView`，不用 slides 內容。
   - 回家作業：學生端 `/api/student/homework` 只有清單；作業卷用凍結的題庫，不用 lesson slides。
   - 補救練習：`practiceView` 只用目前頁那一題。
   - 學習紀錄：只有老師可讀。
   - 以上都沒有把整堂課程交給學生。
   - 學生自己的 `answers`、`grades` 只會出現在已翻到的頁（作答只開在目前頁）。

## 已驗證

- `npm run check`：typecheck、225 項單元測試全過、vite build 成功。
- 新的後端測試 `students only get slides the teacher has reached …`：
  - 學生在第 0 頁拿不到第 2、3 頁的 title、body、figures、prompt、customHtml（整份 view 不含 `SECRET`），`/api/student/session` 也一樣。
  - 學生端的 `description`、`objectives` 是空的。
  - 截圖：共用圖 200（第 0 頁有用到）；`p2`、`p3`、沒人引用的檔案都是 403；自訂 HTML 403；白板只有 `p0`。
  - 老師翻到第 2 頁後：拿得到 title、body、figures、prompt，答案仍然隱藏；`p2` 回 200，`p3` 仍回 403。
  - 老師往回翻到 0：`maxSlide` 仍是 2，第 2 頁仍在，`p2` 仍回 200。
  - 翻到最後：全部可見；自訂 HTML 200；白板含 `p3--fig1`。
  - 別班學生讀共用圖回 403；課堂結束後學生回 403，老師仍是 200。
  - 沒登入回 401。老師永遠 200。
  - 備份帶 `maxSlide`；教材裡的 `pending` 會被驗證拿掉。
- e2e `student-current-page.spec.ts`（5 項，2-2(1) 真實教材，學生用獨立 context）：
  - 翻頁後才收到內容；後面的頁不預載、沒有任何 403 的截圖請求；畫面內容與老師一致。
  - 學生重新整理、第 2 位同學中途加入：佔位點正確，截圖 200／403 正確。
  - 老師往回翻：已翻過的頁不收回，老師端仍看得到全部。
  - 自主翻頁：只能翻到 maxSlide，進度點、按鈕、鍵盤都受限；老師再往後翻一頁，學生就能多翻一頁。
  - 老師往後跳又馬上翻回（目前頁不變、只有可見範圍變大）：學生的進度點會更新。
- 全部 e2e：見下方「測試結果」。

## 沒驗證

- 沒有在 iPad 實機與正式 Cloudflare 部署上測。資產的 403 判斷在 Worker 內，本機 wrangler dev 已涵蓋。
- 沒有量測學生端少了預載之後，換頁時圖片晚出現多少（依網路而定）。

## 要特別審的地方

1. `sessionView()` 先換佔位頁再跑原本的迴圈（`hideKeys`／`lockSteps`／動畫鎖）。佔位頁用 `continue` 跳過，迴圈的 index 仍對應原始頁碼。
2. `studentMayLoadAsset()` 的範圍：
   - 只看未結束的課堂。課堂結束後，學生停在「課堂已結束」畫面，看不到截圖。
   - 同班同時有兩堂進行中的課時，任一堂已翻到的頁都算。
3. 遊戲區或老師直接點最後一頁（魔王戰、課後檢核頁通常在最後）會讓 maxSlide 一次變成最後一頁，中間各頁全部可見。這是「0..maxReached」範圍設計的直接結果；若要更嚴，可改成「翻到過的頁的集合」。
4. 部署當下正在上課的舊場次沒有 `maxSlide`：老師若曾往回翻，學生暫時只看得到目前頁以前，等老師再翻到才恢復。
5. 前端同步翻頁時 `studentSlide` 改成跟著老師（設計重點 6），請確認不影響 keypad／keepStudentUi 等以 index 為鍵的狀態。
6. 截圖的快取：審核後改成 `private, no-cache`＋ETag，網址加上登入＋課堂代號（見 Codex 審核各輪）。

## 測試結果（最後一次修改後）

- `npm run check`：27 份課程通過驗證（0 錯誤）；typecheck 通過；單元測試 225/225；vite build 成功。
- 全部 e2e（`PW_CHANNEL=msedge MCK_PORT=8799 npx playwright test`）：193 passed、1 skipped、1 failed。
  - 失敗的是 `cross-live.spec.ts` 的「session switch」，卡在老師登入後首頁沒出現。跑了 1.5 小時、登入次數很多，推測是環境因素（登入限速：每 IP 每 10 分鐘 200 次）。
  - 單獨重跑 `cross-live.spec.ts`：11/11 通過。
- 全部 e2e 已涵蓋 `classroom`、`ipad`、`games`、`homework`、`slide-optimistic`、`student-current-page`（5 項）等。
- 審核過程中，曾兩次因為改程式讓 dev server 中途重載，中斷全部 e2e 重跑；上面是最後一份程式碼的完整結果。

## Codex 審核

### 首輪（`docs/CODEX-REVIEW-2026-11-26-student-current-page.md`）：4 項阻擋，全部採用

1. **截圖的瀏覽器快取跨越授權。** 原本是 `private, max-age=86400`，共用 iPad 換人、換課堂時，瀏覽器會直接用快取。
   - 改成 `private, no-cache`，瀏覽器每次重用前都會回伺服器驗權。
   - 驗權通過後轉送 `If-None-Match` 給靜態資產，可以回 304，不必重下載。動畫仍是 `no-store`。
   - 後端測試：驗權通過才回 304；未到頁即使帶 `If-None-Match` 也回 403。
2. **只有可見範圍變大、目前頁不變的快照不會重畫。** 例如老師翻到後面又馬上翻回，推送被合併時，學生的進度點和「下一頁」鈕停在舊狀態。
   - `viewSignature()` 加入 `reachedOf(s)`。
   - e2e 新增「老師往後跳又馬上翻回」。
3. **作答端點先驗證未到頁的題目。** 驗證錯誤會透露題型與選項範圍。
   - 新增 `findActivity()`：學生只找 0..maxSlide 的題目，未到頁與不存在的題目回相同的 404。
   - `/answers` 與 `/ocr-work` 都改用它。
   - 後端測試：兩者的回應完全相同。
4. **舊場次、舊備份的作答與批改越過可見範圍；`releaseRev` 含活動 ID。**
   - 學生的 `answers`、`grades` 只送已翻到的頁的題目。
   - 學生端 `session` 拿掉 `releaseRev`（前端學生端沒用到）。
   - 後端測試模擬「沒有 maxSlide 的舊場次」。

應修項目的處理：

- **studentSlide。** 採用。`applyViewNow()` 在換課堂、同步翻頁中、或剛從同步切成自主時，以新快照的老師頁為準。這段在資料層執行，所以開著畫布或對話框沒有重畫時也會更新。
- **備份還原。** 採用。備份還原原本拒絕 `頁ID--figN`／`--anim` 白板鍵（既有問題，不是這次造成的），已修正；測試補上「翻到後頁、翻回、備份、刪除、還原、讀回」。
- **anim- 海報被當成 figures 引用。** 採用。`anim-` 檔案只依動畫規則判斷，即使有頁把它放進 `figures` 也不放行。目前教材沒有這種用法。
- **文件。** 採用。`SECURITY.md` 寫明「翻到」以伺服器收到的換頁為準，也寫明自訂 HTML 只檢查頁碼（已結束場次的已到頁仍可讀）。
- **建議 liveView 直接斷言。** 採用，後端測試直接呼叫 `liveView()`。

### 複審第 1 次（`docs/CODEX-REREVIEW-2026-11-26-student-current-page.md`）：3 項阻擋，全部採用

1. **共用 iPad 沿用上一位已載入的圖。** 同一份文件的圖片重用與舊版 `max-age` 快取，請求可能根本不會到 Worker。
   - 新增前端 `assetUrl()`：所有截圖、動畫網址加上 `?k=<登入 ID＋課堂 ID 的雜湊>`（不含個資，伺服器只看路徑）。
   - 換人、換課堂時網址就不同，不會沿用文件內已載入的圖，也避開舊版一天的快取。
   - 預載的快取鍵也跟著不同。
2. **白板鍵碰撞。** 例如 `p0--fig0` 既可能是一頁的 ID，也可能是 `p0` 的放大筆跡。
   - `validateLesson` 禁止頁 ID 含 `--`；目前 27 份教材都通過。
   - 新增共用的 `inkOwners()`：列出一個鍵可能屬於的所有頁。學生端要「每一頁都可見」才送；備份還原也用同一套規則。
3. **學生開著畫布時老師換頁，關閉後畫面停在舊頁。**
   - 學生端在畫布或對話框開著時也記下 `renderStale`。
   - 畫布關閉（送出或取消）、對話框關閉後，用最新的 `view` 重畫；畫布草稿留在 `sketches`。

應修項目的處理：

- **學生端 `session` 也拿掉 `resultsSlide`、`photoSlide`。** 採用，前端學生端沒用到這兩個欄位。
- **備份測試。** 採用，改成翻回第 1 頁後再結束、備份、還原，分別驗證 `slideIndex=0` 與 `maxSlide=3`。
- **OCR 用有效照片比對錯誤、舊場次的已發回批改。** 未加測試，原因見「已知限制」。

### 複審第 2 次（`docs/CODEX-REREVIEW2-2026-11-26-student-current-page.md`，老師規定的最後一輪）：3 項阻擋

已到輪數上限。以下修改沒有再送 Codex 複審，只重跑了測試。

1. **升級前的舊快取、同帳號重新登入。** 部分處理。
   - `assetUrl()` 的代號加上 `assetEpoch`：每次登入、登出、登入過期都重新產生，並清空預載。同一帳號、同一座號重新登入時，網址也不同。
   - **仍無法以程式處理：** 舊版以 `max-age=86400` 存下、沒有 `?k` 的網址，在上線後 1 天內仍可能被舊分頁或瀏覽紀錄直接取用。見「已知限制」。
2. **舊教材讓整份備份無法還原。** 已修。
   - `validateLesson(input, { legacy: true })` 只用在備份還原，接受舊版允許、含 `--` 的頁 ID。
   - 新建與編輯仍採嚴格驗證。舊的歧義筆跡由 `inkOwners()` 保守過濾。
   - 加了單元測試。
3. **舊的「確定交卷？」框交掉新一輪測驗。** 已修。這是基底就有的問題，本次的補畫流程會觸發它。
   - 確認鈕綁定開框時的 `sessionId`、`runId`，不一致就不送，並提示「測驗已經換了，請重新確認」。
   - 沒有加 e2e。

應修項目的處理：

- **對話框補畫的路由判斷。** 採用，改用「目前畫面是學生課堂（`.student-room`）」判斷，不再看路徑。
- **只有可翻範圍變大時整頁重畫。** 未採用，列入已知限制。整頁重畫會清掉手寫鍵盤上還沒辨識的筆跡。
- **三個測試缺口。** 未補，列入已知限制。

### 複審第 3 次（`docs/CODEX-REREVIEW3-2026-11-26-student-current-page.md`，老師 2026-11-27 加審 1 輪）：無阻擋

只審第 2 次複審之後的修改（assetEpoch、legacy 還原驗證、交卷確認綁定 runId、對話框補畫判斷）。Codex 用記憶體測試確認：含 `--` 的教材與課堂快照都能還原，一般教材儲存仍回 400；交卷確認的各分支也核對過。

兩項應修列入已知限制 9、10，沒有改程式，所以沒有重跑測試（程式與 `c9336ed` 相同）。

## 已知限制／另案處理

1. **部署後 1 天內的舊快取。** 舊版截圖回應是 `private, max-age=86400`、網址沒有 `?k`，部署後 1 天內，共用 iPad 的舊分頁或瀏覽紀錄可能直接從快取取得上一位使用者看過的圖。新版程式不會再請求舊網址。若要立即生效，部署後請清除共用裝置的網站資料（Safari「清除瀏覽記錄與網站資料」），或等 1 天。
2. **0..maxSlide 是範圍，不是集合。** 老師直接點最後一頁，或從遊戲區開魔王戰（跳到最後的魔王戰頁）時，中間各頁會一次全部可見。若要更嚴，可改成記錄「翻到過的頁的集合」。
3. **部署當下正在上課的舊場次。** 舊場次沒有 `maxSlide`，以目前頁為準。老師若曾往回翻，學生暫時看不到已翻過的後面頁，也拿不到那些頁的作答、批改，等老師再翻到就恢復。
4. **學生端少了「預載下一頁」。** 下一頁一定是老師翻到時才開始下載。另外截圖改成 `no-cache`，同一網址重用前都要回伺服器驗權（通過後可回 304）。慢網路下換頁時，圖片會晚一點出現，沒有實測延遲。
5. **只有可翻範圍變大時整頁重畫。** 例如老師往後跳又馬上翻回，學生只收到最後一份快照。學生端會整頁重畫：同題已輸入的答案與焦點會恢復，但手寫鍵盤上還沒辨識的筆跡會不見。這種情況少見；要避免，需要把進度點與翻頁鈕拆成可局部更新。
6. **未到頁的頁 ID 仍會送出。** 依需求保留頁 ID，例如 `b-rationalize` 會透露後面的主題。若也要隱藏，佔位可改用依頁序產生的 ID，但前端以頁 ID 為鍵的白板、草稿要一起改。
7. **測試缺口。**
   - 用學生自己的有效照片測未到頁的 `ocr-work`：現有測試在找照片那一步就回 404。程式已改用 `findActivity()`，由讀碼確認。
   - 舊場次裡，後面頁已發回的批改會被過濾：沒有建立實際批改來測。
   - 備份還原 `--anim` 白板鍵。
   - 交卷確認框綁定 runId：沒有 e2e。
8. **自訂 HTML 只檢查頁碼。** 同班學生可讀該場次已翻到的頁，包括已結束的場次，已寫進 `SECURITY.md`。
9. **舊的交卷確認框，在測驗收起或課堂結束後的處理不一致。** 老師收起測驗時，按「確定交卷」只會關框、沒有提示；課堂結束後，對話框會留在等待室畫面上。不會交錯卷：伺服器仍會核對場次與截止狀態。（Codex 第 3 次複審應修 1）
10. **作業頁載入中關閉對話框，可能補畫舊課堂。** 學生從課堂切到作業連結，作業還沒載入完時關掉對話框，會把舊課堂畫回來；作業頁載完後就不會。（Codex 第 3 次複審應修 2）

## 頁 id 會不會透露內容（2026-11-27 盤點）

學生端還沒翻到的頁只送頁 id（老師決定先不改成代號），所以檢查了頁 id 的 slug 會不會透露後面的答案、結論或預測結果。

- **範圍：** 本工作樹 `content/lessons/*.json`（27 份），以及 `_wt/mck-semester/content/lessons/*.json`（只讀，1105 頁，含八上、九上全部單元）。兩邊共 86 堂課。
- **方法：** 用腳本列出每頁的 id、phase、標題，先濾掉只表示頁的角色的 id（`recall`、`predict`、`explore`、`ex1`、`faded`、`practice`、`error`、`exit`、`reflect`、`schema`、`derive`、`mix` 等）。剩下 288 個 id 逐一人工判斷，重點看「預測／具體操作頁之後」的頁 id 會不會先講出答案。
- **判斷標準：** 只寫頁的主題（例如 `a-tiles`、`b-numberline`）不算。說出結論、方法，或預測題答案的才列入。

| 課程 | 頁 id（第幾頁） | 在哪一頁之前看得到 | 透露什麼 | 程度 | 所在 |
| --- | --- | --- | --- | --- | --- |
| g8-4-1c | `c-double`（4） | 第 2 頁預測「這個方程式有幾個不同的解？」 | 「重根」：答案是只有一個解（兩根相同） | 高 | 只在 mck-semester |
| g9-3-2a | `a-concur`（4）、`a-circum`（5） | 第 2 頁預測「營火要放在哪裡？」、第 3 頁「三條中垂線，交在哪裡？」 | concurrent＝三線共點；circumcenter＝外心 | 高 | 只在 mck-semester |
| g9-3-2c | `c-concur`（4） | 第 2 頁預測「遊戲場要蓋在哪裡？」、第 3 頁「三條角平分線，交在哪裡？」 | 三條角平分線共點 | 中 | 只在 mck-semester |
| g8-4-1b | `b-zero`（4） | 第 2 頁預測「兩個數相乘等於 0……」、第 3 頁操作 | 提示「其中一個是 0」（零積性質） | 中 | 只在 mck-semester |
| g8-2-2b | `b-rationalize`（7，本身是預測頁） | 第 7 頁預測「1/√2 和 √2/2，哪個大？」 | 「有理化」暗示兩者其實相等、可以互換 | 中 | 兩邊都有 |
| g8-2-2d | `d-conjugate`（7） | 第 7 頁「分母是 √5 − √3 怎麼辦？」 | 直接給出方法：乘共軛 | 中 | 兩邊都有 |
| g9-1-2b | `b-converse-explore`（8）、`b-converse`（9） | 第 8 頁操作「什麼時候 DE 會平行 BC？」 | converse＝逆敘述：比例相等就平行 | 中低 | 只在 mck-semester |
| g8-4-2a | `a-sqrt`（4） | 第 2 頁預測「平方等於 49 的數」 | 提示「開平方」（沒透露 ±） | 低 | 只在 mck-semester |

不列入（只是主題或術語，沒有先講結論）：

- 主題或術語：`a-theorem`（g8-2-3a，只說有定理，沒說內容）、`b-tangent`（g9-2-1b）、`c-semi-explore`（g9-2-2c，標題本身就寫「直徑」）、`e-cases`／`e-formula`（g8-4-2e）、`b-midpoint`（g9-1-4b）等。
- 隨堂、錯誤分析的頁 id 只有題號（`ex5-practice`、`a-p115-1`），不含答案。

**建議（給老師決定）：**

- 若要保留真實頁 id：把上表「高」「中」的頁 id 改成中性名稱，例如 `c-double`→`c-ex4-link`、`a-concur`→`a-link`、`a-circum`→`a-position`、`b-zero`→`b-link`。
  - 改 id 會讓既有場次的白板與作答對不上，所以要在沒有進行中課堂時改。
  - 這些課程大多只在 mck-semester，要由該工作樹處理。
- 或者佔位一律改用依頁序產生的 id（另案），之後不必再逐頁檢查。
