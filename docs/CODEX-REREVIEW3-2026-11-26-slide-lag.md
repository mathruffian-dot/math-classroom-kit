第 4 輪複審找到 **7 項合併前必修**。已確認白板 PUT 會回傳寫入後的 `revision`，同一個 `writeId` 在保留範圍內重送也會回傳原 revision。剩下的資料遺失發生在前端採用較舊快照、忽略未存草稿，以及重送超出去重範圍時。

審查基準為 `claude/slide-lag` 相對於 `HEAD 8fd92a5`。本輪全程唯讀，`tsc --noEmit` 通過，並在記憶體執行了 `tests/backend.test.mjs` 結尾新增的測試。下列時序以工作樹中的函式及受控回應重演。本輪未重跑瀏覽器 e2e，交接檔的 17/17 是前輪紀錄。

### 1. 合併前必修（阻擋）

1. **切大屏時，晚到的 GET 會把教師畫回舊頁，也能造成單一視窗遺失筆跡。** 重演中，伺服器和教師都已到第 3 頁、revision 3，大屏先前發出的 GET 最後才回來，教師被畫回第 1 頁、revision 1。白板也有同一路徑：畫 A 後切大屏，PUT 完成，較新推送已確認 A 並清掉本機佇列，此時舊 GET 用空白板重畫。再畫 B，送出的兩份快照依序是 `[A]`、`[B]`。建議路由初次 GET 與推送共用同課堂的 revision 檢查，切換版面時用最新完整快照重畫。[src/main.ts:2948](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2948>)、[src/main.ts:4131](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4131>)

2. **另一視窗的新筆跡先於本機 PUT 回應抵達時，下一筆仍會覆寫它。** 甲寫 A，乙看見後加 B。甲先收到 revision 3 的 `[A,B]`，但自己的 PUT 尚在等回應，`keepLocalInk()` 直接把這份快照改成 `[A]`。隨後甲收到 revision 2 的成功回應，再畫 C。重演中送出的是 `[A,C]`，B 消失。建議保留未經本機筆跡覆蓋的伺服器白板，PUT 回應抵達時立即比對已收到的最高 revision，讓下一筆建立在 `[A,B]` 上。[src/main.ts:4087](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4087>)、[src/main.ts:4125](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4125>)

3. **同頁最近 20 個 `writeId` 無法涵蓋自動重試期間。** 實際 worker 測試中，甲寫 A 後遺失回應，乙在同頁完成 20 次新寫入，再重送甲原本的 `writeId`。worker 將它當成新寫入，最後整頁只剩 A。建議每頁保存各寫入端最後接受的遞增序號，或對整頁寫入加入基底版本檢查，遇到衝突時保留草稿供恢復。[worker/app.ts:2743](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2743>)、[worker/app.ts:2750](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2750>)

4. **停止重試的草稿會被登出、備份和自動更新當成已存妥。** 讓白板 PUT 回 413，重演結果是 `seq=1`、`savedSeq=0`，但 `inkSettled()` 回傳 `true`，`inkUnsaved()` 回傳 `false`。此時自動更新會遺失記憶體裡唯一的草稿，下載備份也不會提示缺筆跡。建議用 `savedSeq !== seq` 判定是否仍有未存資料，`dead` 只控制排程。對仍存在的課堂提供重試、匯出或明確捨棄的入口。[src/main.ts:4096](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4096>)、[src/main.ts:4111](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4111>)、[src/main.ts:4472](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4472>)

5. **單頁白板回 404 會丟掉整堂課其他頁的待存筆跡。** 實際 worker 接受頁面 ID 為 `intro--anim` 的教材，但該頁白板 PUT 回 404，此時課堂 GET 仍回 200。前端對任何 404 都呼叫 `dropInk(sessionId)`。重演時，另一頁的 PUT 明明還在途中，佇列已清空，`inkSettled()` 回傳 `true`。建議 worker 區分「課堂不存在」與「白板頁不存在」，只有確認課堂已刪除才清整堂。頁面錯誤只處理該 key，並保留可匯出的草稿。[worker/app.ts:2732](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2732>)、[src/main.ts:4099](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4099>)、[src/main.ts:4118](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4118>)

6. **進入乙課堂翻頁，會吃掉甲課堂最後一次換頁。** 在甲堂從第 1 頁連按到第 3 頁，扣住往第 2 頁的請求，進入乙堂再翻一頁。因為全站只有一個 `slidePending`，乙堂取代了甲堂待送的第 3 頁。重演中只送出「甲第 2 頁、乙第 2 頁」，甲堂學生最後停在第 2 頁。建議依課堂 ID 保存待送頁與發送中的 Promise，離開課堂後仍完成該堂已接受的最後一次點擊，回應只更新對應課堂。[src/main.ts:3952](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3952>)、[src/main.ts:4028](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4028>)、[src/main.ts:4046](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4046>)

7. **「搶答」會被後按的換頁超車，讓學生在下一頁收到搶答。** 依序按「第 2 頁 → 搶答 → 第 3 頁」，扣住第一個換頁。重演的伺服器順序是「第 2 頁 → 第 3 頁 → 開放搶答」。原有 `moveSlide()` 會關閉上一頁搶答，現在第 3 頁反而開著。建議把 `buzz-open` 綁定點擊時的頁碼與換頁序號，後續翻頁時取消過時指令，或讓發送佇列保留三次操作的先後順序。`end`、`danmaku` 等整堂指令可維持目前處理。[src/main.ts:3729](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3729>)、[src/main.ts:4136](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4136>)、[worker/app.ts:524](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:524>)

### 2. 可記為已知限制（應修但不擋合併）

1. **兩個教師視窗同時操作時，依作答狀況抽籤仍可能抽到另一題的學生。** 甲在第 2 題選「未作答」並抽籤，乙在請求抵達前切到第 3 題，worker 會使用第 3 題的作答紀錄。此競態在 HEAD 已存在。建議對 `filter !== 'all'` 的 `draw` 一併傳 `expectSlide`，保留「全部」抽籤的整堂行為。[src/main.ts:3726](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3726>)、[worker/app.ts:2163](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2163>)

2. **學生端預載仍缺獨立瀏覽器驗證。** 靜態核對可確認預載只走相鄰頁的 `figures`，並排除 `anim-` 與 `.mp4`。現有測試從教師身分進入。建議用獨立學生 context 分別驗證跟隨與自主翻頁，斷言相鄰課本圖有請求、鎖定動畫及海報沒有請求。[src/main.ts:1199](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1199>)、[tests/e2e/slide-optimistic.spec.ts:169](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:169>)

### 3. 建議

1. **把大屏測試的公布結果改成必要斷言。** 現有案例在換頁全部送完後才按公布，按鈕不存在時還會跳過斷言。建議固定選有活動的頁面，在換頁仍待確認時按公布，分別核對教師頁標題、worker 頁碼及獨立學生實際取得答案的活動 ID。另加一次「大屏 GET 最後放行」以涵蓋阻擋 1。[tests/e2e/slide-optimistic.spec.ts:385](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:385>)、[tests/e2e/slide-optimistic.spec.ts:403](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:403>)

2. **讓白板測試區分「等待後成功」與「確實存失敗」。** 現有登出測試在 500 毫秒後放行 PUT，只驗到成功路徑。建議另測永久失敗、單頁 404，以及成功回應晚於另一視窗新筆跡的情境，直接斷言伺服器保留的筆畫 ID。交接檔第 33 行也應隨實際修正更新。[tests/e2e/slide-optimistic.spec.ts:363](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:363>)、[docs/REVIEW-2026-11-26-slide-lag.md:33](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/docs/REVIEW-2026-11-26-slide-lag.md:33>)

前三輪其餘主要修正已對上實作：同課堂連點會續送最後一頁，頁面型 `control` 固定課堂並核對頁碼，較舊的一般指令回應會被擋下，換頁失敗後的 `end` 仍會送出。`renderSession()` 拆板前會收尾並同步交出筆跡，教師對話框關閉時會補畫，大屏篩選列與替換後的批改列也會重新套用 `inert`。上述阻擋集中在這些修正尚未涵蓋的回應順序與失敗分支。

結論：不可合併
