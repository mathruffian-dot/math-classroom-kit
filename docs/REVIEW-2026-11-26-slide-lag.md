# 審核交接：老師換頁延遲（2026-11-26）

分支 `claude/slide-lag`（worktree `_wt/mck-slide-lag`），基底 `feat/games-area-r2-g8-3-2` 的 8fd92a5。未 commit 前審核；不 push、不部署。

## 需求（已診斷的原因）

1. `src/main.ts` 的 `control()` 先 `await board.flush()`（白板 PUT），再 POST `/sessions/:id/control`，等完整 SessionView 回來才 `renderSession()`。老師按下一頁要等兩次來回，期間按鈕 disabled，多點無效。
2. 課本截圖的 `<img>` 設了 `loading="lazy"`，也沒有預載下一頁。

## 目前的做法（第 7 輪處理後）

**換頁（`src/main.ts`）**
- `teacherMoveSlide`：本機 `mirrorMoveSlide`（鏡像 worker `moveSlide` 的 8 個欄位），draft 清空、editing=false，立即 `renderSession()`；`slidePending = { sessionId, index, seq }`。
- `sendSlides`：同一時間一個換頁請求；回應的序號已不是最新就只 `recordServer`，迴圈再送最新那一頁，直到沒有待送。最新的回應經 `applyView` 套用後 `finishSlideSync()`；失敗也 `finishSlideSync()`＋toast。
- 伺服器真相：`recordServer` 把每份伺服器畫面的原始換頁欄位存在 `rawSlide`，每堂課 revision 最大的一份完整畫面存在 `slideServers`（課堂 ID → 快照）；刪除課堂時 `slideEpochs` 加 1，刪除前送出的換頁回應整份丟掉。換頁失敗記在 `slideFailures`（離開課堂也記、也 toast），下載備份時提醒。`syncPendingSlide(n)`（applyViewNow 開頭與等完 flush 後、`control()` 回應、進入課堂路由的初次 GET）：有待確認換頁就把畫面覆蓋成待確認的頁，否則還原原始值。
- `finishSlideSync`：`slideServers` 裡這一堂的快照比目前畫面新就整份 `applyView`；否則還原換頁欄位（必要時重畫，對話框開著則 `renderStale`，`closeModal` 補畫）；最後 `refreshSlideData()` 依正式資料重畫作答數、統計、座位表、抽籤篩選列、作答清單、批改列、補救練習。
- 待確認的換頁依課堂各自保存（`slidePendings`，以課堂 ID 為 key；`roomId()`：`/session/:id` 與 `/screen/:id` 算同一堂），切大屏照樣接著送；離開課堂後該堂最後一次點的頁照樣送出，但不套用回應。進入課堂路由的初次 GET 若比已收到的同堂畫面舊，改用較新的那份。
- 同步中：`#app.slide-syncing`，作答數顯示「同步中…」，統計、座位表、作答清單、補救練習、批改列、抽籤篩選列 `inert`（`markSlideSyncing`，renderSession、局部更新、`refreshPanelParts` 後都重新標記）。

**其他指令（`control()`）**
- 按下時固定課堂 ID；有這堂課的換頁在送就等它送完；畫面換課了就丟錯誤不送。
- 依頁的指令（`PAGE_ACTIONS`：activity、extend、results、photo、practice-start、practice-end、buzz-open、buzz-reset；抽籤只有篩選不是「全部」時才算）：等完後要停在按下時的那一頁（序號、頁碼都相符、沒有新的待送）才送，並帶 `expectSlide`；不送就丟錯誤（不顯示成功訊息）。
- 回應的 revision 小於目前畫面就不套用（只 `recordServer`）。
- `end`（結束課堂）：先等這一堂的白板佇列存好（最多 15 秒），沒存到就不結束。

**worker（`worker/app.ts`）**
- `control` 可帶 `expectSlide`：和課堂目前的頁不同 → 409，不執行（沒帶照舊）。
- 白板 PUT 回傳寫入後的 `revision`；可帶 `writeId`，每頁記最近 50 次寫入（`inkWrites`），同一個 writeId 重送直接回傳當時的 revision、不覆寫。

**白板（`src/board.ts`、`src/main.ts`）**
- `Whiteboard.flush()` 同步呼叫 save（快照當下交出）；`commit()` 收尾還沒抬筆的一筆；`renderSession` 拆白板前 `commit()`＋`flush()`。
- `saveInk`／`pumpInk`：同一堂課同一頁共用存檔佇列，一次送一份最新的，每份一個 `writeId`；網路／5xx 自動重試（2、4、8…秒，最多 8 次）；4xx 或重試用完標 `dead`、停止自動重試（保留在畫面，再畫一筆就再送；仍算未存）。
- `keepLocalInk(n)`：還沒存好的筆跡覆蓋伺服器畫面；存好後 revision 不小於存檔回應的畫面就以伺服器為準。
- 老師離開課堂（不是切一般／大屏）時，換畫面前等這一堂的白板存好（最多 10 秒，沒存到就提示不要關分頁）；有未存筆跡或待送換頁時，關分頁／重新整理會先跳瀏覽器確認。
- 老師登出前、下載備份前等存檔佇列（最多 10 秒；備份也等換頁送完）；登出時沒存到就跳確認（「仍要登出」才丟掉）；備份提示不含未存筆跡；有未存筆跡時不自動重新載入新版；本機刪除課堂時丟掉該堂的佇列。

**預載**：`renderSession` 結尾 `preloadNeighbors(index)`，前後各一頁的 `figures`（排除 `anim-`、`.mp4`）用 `new Image()` 抓，失敗移除快取項。目前這一頁的課本截圖不 lazy。

## 改了哪些檔

`src/main.ts`、`src/board.ts`、`src/styles.css`（結尾同步中樣式）、`worker/app.ts`、`tests/e2e/slide-optimistic.spec.ts`（新）、`tests/backend.test.mjs`（expectSlide、白板 revision 與 writeId）。

## 已驗證

- `npm run typecheck`、`vite build`、`npm test` 224/224。
- e2e（Edge、序列、`MCK_PORT=8797` 自己的伺服器）：`slide-optimistic` 17/17；既有 `classroom`、`classroom-tools`、`radicals`、`practice`、`keypad-reopen`、`board` 38/38（第 2 輪後重跑；最終版另見審核紀錄）。

## 沒驗證

- 完整平行 e2e、14 分鐘 iPad 長測（依指示不跑）。
- 真實學校網路下的體感。
- 學生端預載的 e2e（靜態確認只抓 figures）。

## 審核紀錄

### 第 1 輪：`docs/CODEX-REVIEW-2026-11-26-slide-lag.md`（8 阻擋、1 應修、2 建議，結論不可合併），處理如下

1. 排隊的頁面指令打到別頁 → `control()` 先記下按下當時待確認的換頁（頁、課堂、routeVersion），等換頁送完後，若沒有停在那一頁（失敗退回、又換了頁、離開）就不送，toast「換頁沒有完成」。worker 端核對目標頁（多個老師視窗）列為已知限制。
2. 白板 PUT 倒序覆蓋 → 新的 `saveInk`／`pumpInk`：同一堂課、同一頁 key 共用一個存檔佇列，不論哪一個 Whiteboard 物件送的；一次只送一個、送最新的那份。Whiteboard 的 save 回呼立即返回（只是排入佇列）。
3. 存檔失敗、回退時筆跡遺失 → 佇列保留未存的筆跡並自動重試（2、4、8…最多 30 秒間隔，最多 8 次；4xx 不重試），本機 `view.whiteboard` 一直保留最新筆跡；`renderSession` 拆掉白板前一律先 `flush()`，回退重畫也不會丟掉 350 毫秒內的筆跡。
4. 套用回應期間再翻頁沒送出 → `sendSlides` 不再 `return`，每次處理完都回到迴圈開頭檢查有沒有新的待送換頁；`applyViewNow` 等完 `flush()` 後重新 `syncPendingSlide`。
5. 較新的推送被蓋回舊頁、被取代的回應覆寫 confirmed → 伺服器的換頁欄位另存 `slideServer`（依 revision 取最新）與每份畫面的原值（`rawSlide`）；樂觀的頁只是顯示用覆蓋。換頁送完（成功但回應被 revision 擋掉、或失敗）都用 `restoreServerSlide()` 回到最新的伺服器狀態。
6. 離開課堂後被畫回來 → 待確認的換頁記下 routeVersion 與當時路由，回應用當時的路由套用；路由變了就不套用、不退回。
7. 對話框開著時回退 → 記 `renderStale`，`closeModal()` 時補重畫。
8. 新頁顯示上一題統計 → 待確認期間 `#app` 加 `slide-syncing`：作答數、統計、座位表、作答清單、補救練習淡化且不能點，伺服器確認後恢復。
- 應修 1（預載失敗不再預載）→ `img.onerror` 移除快取項。
- 建議 1 → 新增 e2e：伺服器已處理、回應扣住時另一視窗換頁（較新推送勝出）；換頁失敗時排隊的「開放作答」不送；扣住時離開課堂；白板同頁兩次存檔的順序；白板存檔失敗重試；統計同步中。
- 建議 2（學生端預載範圍）：靜態確認只走 `figures`、排除 `anim-`／`.mp4`；學生的 lesson 本來就由伺服器過濾，未另寫 e2e。

### 第 2 輪：`docs/CODEX-REREVIEW-2026-11-26-slide-lag.md`（8 阻擋、1 應修、2 建議，結論不可合併），處理如下

1. 第 2 頁按的指令被後續翻頁帶到第 3 頁 → `control()` 按下時複製課堂、routeVersion、待確認頁碼與序號（不留物件參照）；等完後序號變了（又換頁）、頁不對、還有待送換頁就不送。
2. 別堂課的指令送到另一堂 → `control()` 按下時固定課堂 ID 與 routeVersion，URL 用固定的課堂 ID；只等這一堂的換頁；送出前、套用回應前都核對畫面沒換。
3. 一般指令的舊回應把畫面畫回舊頁 → `control()` 的回應 revision 比目前畫面小就不套用（只記錄），大於等於才經 `syncPendingSlide`／`keepLocalInk` 套用。
4. 換頁失敗吞掉指令卻顯示成功 → 不送的時候丟出錯誤（呼叫端 toast 錯誤，不會接著顯示「已延長」「課堂已結束」等成功訊息）。
5. 拆白板時遺失還沒抬筆的一筆、新白板讀不到剛交出的快照 → `Whiteboard.commit()` 收尾進行中的一筆；`flush()` 改成同步呼叫 save（`saveInk` 同步更新 `view.whiteboard` 並排入佇列），新白板建立時就讀得到。
6. 入列被當成存好、停止重試刪掉草稿 → 停止重試時保留佇列項（畫面照樣顯示、老師再畫就再送）；老師登出前等存檔佇列送完（最多 10 秒），沒存到就不登出並提示。
7. 已存好的本機筆跡遮住另一個視窗的新筆跡（JSON 比對遇到四捨五入）→ 白板 PUT 回傳 `revision`；之後 revision 不小於它的畫面一定已包含這次筆跡，就以伺服器為準（不再用 JSON 比對與 10 秒）。舊伺服器沒有 `revision` 時才退回舊判斷。
8. 同步結束後仍顯示上一題資料 → `slideServer` 保存 revision 最大的完整畫面；換頁送完若它比目前畫面新就整份套用；確認後一律依正式資料重畫作答數、統計、座位表、作答清單、批改列、補救練習（`refreshSlideData`）。
- 應修 1 → 同步中作答數顯示「同步中…」，統計、座位表、作答清單、補救練習、批改列設 `inert`（滑鼠、鍵盤都不能操作）；推送的局部更新後重新標記。
- 建議 1 → 「較新推送勝過舊回應」測試改成等推送的可觀察狀態（彈幕開啟）才放行；新增「第 2 頁按公布後又翻到第 3 頁」測試。
- 建議 2（學生端預載 e2e）→ 未做，列為已知限制。

驗證：`slide-optimistic` 15/15；`npm test` 223/223；typecheck 通過。

### 第 3 輪：`docs/CODEX-REREVIEW2-2026-11-26-slide-lag.md`（7 阻擋、3 應修、2 建議，結論不可合併），處理如下

1. 切大屏後按公布打到別頁 → 待確認換頁改綁課堂（`roomId()`，一般／大屏同一堂），切大屏照樣接著送、套用；依頁指令帶 `expectSlide`，worker 頁不同回 409 不執行（也涵蓋兩個老師視窗，應修 3）。
2. 切大屏／重新進入時新白板讀不到未存筆跡 → 課堂路由的初次 GET 先 `syncPendingSlide`＋`keepLocalInk` 再畫。
3. 完整快照因對話框略過重畫 → `applyViewNow` 老師端有對話框而略過重畫時記 `renderStale`，關掉對話框補畫。
4. 換頁失敗取消整堂課指令 → 只有 `PAGE_ACTIONS` 核對換頁；其他指令（結束課堂、彈幕、模式等）等換頁送完後照常送出。
5. 回應遺失後重送覆蓋別視窗的新筆跡 → 每份筆跡一個 `writeId`，worker 記每頁最近 20 次，重送同一份直接回傳原結果。
6. 自動重新載入、下載備份漏筆跡 → `unsavedWork()` 老師端有未存筆跡就不自動重載；備份前等佇列（10 秒），沒存到就提示備份不含。
7. 已刪課堂的失敗筆跡卡住登出 → 404 丟掉該堂佇列；本機刪除課堂也丟掉；其他放棄重試的標 `dead`，登出檢查不計。
- 應修 1（大屏抽籤篩選列）→ 同步中一起 `inert`，確認後重建。應修 2（批改列替換後失去 inert）→ `refreshPanelParts` 結尾重新標記。應修 3 → 見 1。
- 建議 1 → 新增 e2e：連翻後切大屏（伺服器先處理、回應扣住）、存檔扣住時切大屏再畫一筆；後端測 `expectSlide`、白板 `revision` 與 `writeId` 重送。學生端預載 e2e 仍未做（已知限制）。建議 2 → 本文件開頭改寫成目前做法。

驗證：`npm test` 224/224；`slide-optimistic` 17/17；typecheck 通過。

### 第 4 輪：`docs/CODEX-REREVIEW3-2026-11-26-slide-lag.md`（7 阻擋、2 應修、2 建議，結論不可合併），處理如下

1. 切大屏晚到的 GET 畫回舊頁、舊白板 → 初次 GET 比 `slideServer`（同堂已收到最新的完整畫面）舊就改用 `slideServer.view`。
2. 另一個老師視窗的新筆跡在本機 PUT 回應前到達，下一筆覆寫它 → **列為已知限制**：白板是整頁覆寫，兩個老師視窗同時在同一頁寫字，在 HEAD 也會互相覆蓋（HEAD 的 `setRemote` 在 pending／inFlight 時同樣忽略遠端）。要根治需要筆畫層級的合併（另案）。
3. writeId 只記 20 次 → 改記 50 次。重試最多 8 次約 2.5 分鐘；其間同一頁有超過 50 次別的寫入才會漏判（同樣是多視窗情境），列為已知限制。
4. 放棄重試的筆跡被當成已存 → `inkUnsaved` 只看 `savedSeq !== seq`（含 dead）；登出跳確認對話框，「仍要登出」才丟掉；備份提示；自動更新不重載。
5. 單頁 404 丟掉整堂佇列 → 不再依 404 丟整堂；任何 4xx 只把那一頁標 dead。本機刪除課堂才丟整堂。
6. 進別堂課翻頁吃掉這一堂最後一次換頁 → 待送換頁改成依課堂 ID 各自保存（`slidePendings`），發送迴圈逐堂送完。
7. 搶答被後按的換頁超車 → `buzz-open`、`buzz-reset`、`draw` 列入依頁指令（核對換頁序號、帶 `expectSlide`）。
- 應修 1（兩個視窗的抽籤）→ 見 7，`draw` 也帶 `expectSlide`。應修 2（學生端預載 e2e）→ 仍列已知限制。
- 建議 → 新增 e2e：搶答夾在兩次換頁之間不會在後一頁開；白板永遠存不到（413）時登出要確認。多堂課同時待送沒有寫 e2e（同一班開新課會取代舊課，需要兩個班級的測試資料），以程式審查為準。

驗證：`npm test` 224/224；`slide-optimistic` 19/19；既有相關 e2e（第 3 輪版本）55/55 含聚焦測試。

### 第 5 輪：`docs/CODEX-REREVIEW4-2026-11-26-slide-lag.md`（5 阻擋、3 應修、2 建議，結論不可合併），處理如下

1. 重進同一堂時舊 GET 蓋過已成功的換頁 → 換頁成功回應不論還在不在畫面都 `recordServer`，初次 GET 比它舊就用它。
2. 刪除課堂後還原備份顯示刪除前的畫面 → 刪除課堂、還原備份成功後 `forgetSession()` 作廢記下的畫面與待送換頁。
3. 自動更新、登出吃掉最後一次換頁 → 有待送換頁時 `unsavedWork()` 為真（不自動重載）；登出前先等換頁送完。
4. 全班抽籤被後按的換頁取消 → 抽籤只有篩選不是「全部」時才算依頁指令。
5. 捨棄的筆跡仍會重送 → `pumpInk` 每次送之前、失敗之後都確認這一份還在佇列，不在就停。
- 應修 1（舊快照 4xx 連帶停掉新快照）→ 已有更新的一份就繼續送新的。應修 2（多視窗白板）→ 已知限制。應修 3（不同課堂共用一個發送工作，別堂慢會拖到這一堂）→ 已知限制。
- 建議 → 新增 e2e：全班抽籤夾在兩次換頁之間照樣送出；換頁回應在離開課堂後才到，重進課堂顯示確認後的頁。學生端預載 e2e 仍未做。

驗證：`slide-optimistic` 21/21；typecheck 通過。

### 第 6 輪：`docs/CODEX-REREVIEW5-2026-11-26-slide-lag.md`（5 阻擋、2 應修、2 建議，結論不可合併），處理如下

1. 結束課堂時最後一筆白板還沒存 → `control('end')` 先等這一堂的白板佇列（最多 15 秒），沒存到就不結束、提示再按一次。
2. 別堂課的晚到回應取代唯一的快照 → 快照改成依課堂保存（`slideServers`，每堂 revision 最大的一份）。
3. 刪除前送出的換頁回應在刪除＋還原後回填快照 → 每堂課有版本號（`slideEpochs`），刪除課堂時加 1；版本不同的換頁回應整份丟掉（不記、不套用）。
4. 匯入無關備份取消進行中的換頁 → 還原備份只清記下的快照，不動待送換頁（worker 的匯入不覆蓋現有課堂）。
5. 下載備份漏掉最後的頁碼 → 下載前先等換頁送完。
- 應修 1、2 → 已知限制（見下）。建議 1（重進課堂的 e2e 要確實讓舊 GET 晚到）、建議 2（學生端 e2e）→ 未做，列已知限制。
- 新增 e2e：結束課堂會等這一堂的白板存好。

驗證（第 6 輪當時）：`slide-optimistic` 22/22 與既有相關 e2e 共 60/60（序列、同一個伺服器）；`npm test` 224/224；typecheck 通過。

### 第 7 輪：`docs/CODEX-REREVIEW6-2026-11-26-slide-lag.md`（2 阻擋、3 應修、2 建議，結論不可合併），處理如下

1. 「返回課程」後立刻關分頁遺失最後一筆 → 離開課堂（不是切一般／大屏）時先 `commit()`＋`flush()`，等這一堂的白板佇列確認（最多 10 秒，沒存到就提示不要關分頁、草稿保留）；另外有未存筆跡或待送換頁時 `beforeunload` 請瀏覽器確認。
2. 離開後最後一次換頁失敗、備份只報成功 → `slideFailures` 記每堂最後一次換頁失敗（離開課堂也 toast）；下載備份的訊息寫明哪一頁沒送到、備份裡是哪一頁。
- 應修 1（公布結果早於最後一筆板書送達）→ 已知限制：筆跡照樣會補上；HEAD 是先等白板存完。
- 應修 2、3 → 已知限制（同前）。建議 1 → 未做（見已知限制）。建議 2 → 本文件〈目前的做法〉已更新。
- e2e：新增「離開課堂會等白板存好」；原本「登出等白板」的測試被它取代（離開時已經等過），存不到時登出要確認的測試保留。

驗證：e2e 60/60（`slide-optimistic` 22＋既有 38，序列）；`npm test` 224/224；typecheck 通過。

### 第 8 輪：`docs/CODEX-REREVIEW7-2026-11-26-slide-lag.md`（1 阻擋、3 應修、2 建議，結論不可合併），處理如下

1. 離開課堂等存檔期間又切回來，舊的路由工作拆掉新白板 → `renderRoute` 一開始記下這次要拆的白板／視覺化，等完存檔後先核對 `routeVersion`，換過路由就什麼都不動；只拆記下的那一個，全域變數還是它才清掉。
- 應修 1（備份提示的頁碼可能不準）→ 刪除課堂時一併清掉 `slideFailures`；提示文字的頁碼準確度列已知限制。應修 2、3 → 已知限制（同前）。
- 建議 1 → 新增 e2e：離開時 A 還在存、切回同一堂畫 B，新白板保留、伺服器存到 A、B。建議 2 → 未做（已知限制）。

驗證：`slide-optimistic` 23/23；typecheck 通過。

### 第 9 輪：`docs/CODEX-REREVIEW8-2026-11-26-slide-lag.md`（0 阻擋、5 應修、2 建議，**結論：可以合併**）

依停止條件（沒有阻擋就停）不再複審。順手處理兩項便宜的應修（未再送審，typecheck 與 e2e 重跑通過）：
- 應修 1（換頁回應本文讀壞時一直「同步中」）→ 回應沒有正確的課堂 ID 與 revision 就當成網路失敗，不先清掉待送換頁。
- 應修 2（離開時在舊白板補一筆可能漏存）→ 離開前把舊白板切成「操作」工具，等存檔期間不再接受書寫。
- 應修 3～5、建議 1～2 → 列在下方〈已知限制〉。

最終驗證：`npm run typecheck`、`vite build`、`npm test` 224/224；e2e（Edge、序列、`MCK_PORT=8797`）`slide-optimistic` 23＋既有 `classroom`、`classroom-tools`、`radicals`、`practice`、`keypad-reopen`、`board` 38，共 61/61。

## 已知限制／另案處理

- 下載備份時「換頁沒送到」的提示用失敗當下最後確認的頁，伺服器之後若已換頁，提示的頁碼可能不準（備份內容取自伺服器，正確）。
- 「公布結果」不等白板：學生可能先看到結果，老師剛寫的筆跡稍後才出現（HEAD 會先等白板存完）。
- 兩個老師視窗同時在同一頁寫白板：整頁覆寫，可能互相蓋掉（HEAD 既有）。
- writeId 去重只涵蓋每頁最近 50 次寫入。
- 學生端預載沒有獨立的 e2e（靜態確認只抓相鄰頁 figures，排除 `anim-`、`.mp4`）。
- 多堂課同時有待送換頁沒有 e2e；重進課堂的 e2e 沒有強制讓初次 GET 晚到。
- 待送的換頁與課堂快照以課堂 ID 為 key；舊快照用 revision 比較，刪除後還原的課堂靠版本號區分。
- 換頁請求逾時沿用 `api` 的 30 秒，最壞情況老師看到樂觀的頁 30 秒後才退回。
- 不同課堂的換頁共用一個發送迴圈：別堂的換頁請求卡住時，這一堂要等它結束（最多 30 秒）。
- 大屏公布結果、重進課堂的 e2e 沒有強制命中「同步中按公布」「舊 GET 最後到」的時序（以程式審查與記憶體重演為準）。
