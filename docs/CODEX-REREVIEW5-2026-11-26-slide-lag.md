第 6 輪有 **5 項合併前必修**，都能在單一教師視窗發生。審查基準為 `claude/slide-lag` 相對於 `HEAD 8fd92a5` 的未提交修改。本輪未改檔，`tsc --noEmit`、`git diff --check HEAD` 均通過。我用記憶體版 worker 跑過 `tests/backend.test.mjs` 末尾新增的測試，並用工作樹中的前端函式控制請求順序，重演了下列五種情境。未重跑瀏覽器 e2e。

前五輪修正中，已核對同頁白板 PUT 排序、拆板前收尾筆畫、4xx 保留草稿、捨棄後停止重試、對話框關閉後補畫，以及公布結果與搶答的目標頁檢查。第 5 輪的全班抽籤、登出等待換頁及自動更新保護也已接上。**白板 PUT 確實回傳寫入後的 `revision`**，重送相同 `writeId` 會回傳原 revision，且保留較新的筆跡。仍有缺口的是跨課堂快照、備份還原，以及「結束並保存」的完成條件。

### 1. 合併前必修（阻擋）

1. **「結束並保存」可在最後一筆白板尚未送出時顯示「課堂已結束」。** 同頁畫 A，讓第一個 PUT 等待，再加畫 B 並結束課堂。重演時 `end` 已成功，`[A,B]` 還在記憶體佇列，尚未發出 PUT。老師此時關閉分頁，B 就會遺失。HEAD 的 `control()` 會等白板實際存完。建議讓 `end` 等待**該堂課**所有白板寫入獲得確認；若失敗，保留草稿並讓老師決定是否仍要結束。 [src/main.ts:1182](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1182>)、[src/main.ts:4183](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4183>)、[src/main.ts:3885](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3885>)

2. **甲課堂晚到的回應，能讓乙課堂已存妥的白板被覆寫。** 甲堂換頁回應延遲。老師進乙堂畫 X、切大屏，大屏 GET 先讀到空白板。接著乙堂 PUT 成功，較新的推送確認 X，清掉本機草稿。此時甲堂回應抵達，取代全站唯一的 `slideServer`。乙堂舊 GET 最後抵達便通過檢查。重演中接著畫 Y，送出的兩份快照依序是 `[X]`、`[Y]`，X 被覆寫。建議按課堂 ID 保存最高 revision 的完整快照，讓乙堂 GET 始終能和乙堂已確認的版本比較。 [src/main.ts:3987](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3987>)、[src/main.ts:2951](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2951>)、[src/main.ts:4159](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4159>)

3. **刪除課堂再還原後，刪除前的回應仍可把舊頁放回快取。** 換頁已在伺服器成功，回應尚未抵達。老師返回、刪除課堂，再還原同 ID 的備份。`forgetSession()` 已清除待送項目，但舊回應抵達時，`sendSlides()` 發現項目不符，仍呼叫 `recordServer(next)`。重演中還原資料是第 1 頁、revision 1，重進時卻採用刪除前的第 2 頁、revision 10。這是第 5 輪第 2 項仍未封住的時序。建議為每堂課記錄失效版本，刪除前發出的請求在失效後須整份丟棄；只有同一堂仍有效、被後一次點擊取代的回應才可留作回退。 [src/main.ts:3977](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3977>)、[src/main.ts:4070](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4070>)、[worker/app.ts:3033](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:3033>)

4. **匯入無關備份會取消進行中課堂的最後一次翻頁。** 老師從第 1 頁連按到第 3 頁，往第 2 頁的請求仍在途中。此時返回並匯入另一堂課的備份，成功後的 `forgetSession()` 會清空所有課堂的 `slidePendings`。重演只送出第 2 頁，學生最後停在第 2 頁。worker 的匯入本來會保留已存在的課堂。建議後端回傳實際匯入的課堂 ID，前端只作廢這些 ID 的舊狀態。 [src/main.ts:3345](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3345>)、[src/main.ts:3980](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3980>)、[worker/app.ts:3011](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:3011>)

5. **下載備份會漏掉老師已看到的最後頁碼。** 從第 1 頁連按到第 3 頁，返回後立即下載備份。下載流程只等白板；重演匯出的 `session.slideIndex` 是 `0`，隨後同一堂的換頁佇列成功送到 `2`。日後用這份檔案還原，會開在第 1 頁。建議下載前等待備份範圍內已接受的翻頁完成；若有失敗，下載前明示備份採用哪個已確認頁碼。 [src/main.ts:3335](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3335>)、[worker/app.ts:2853](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2853>)

### 2. 可記為已知限制（應修但不擋合併）

1. **兩個教師視窗同頁書寫仍可能互蓋。** HEAD 已採整頁覆寫。現行 revision 與每頁最近 50 個 `writeId` 能處理一般重送；兩個視窗各自新增筆畫時，仍可能只留下最後抵達的快照。若要支援協作書寫，建議另案做筆畫 ID 合併或頁面版本衝突檢查。 [src/board.ts:78](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:78>)、[worker/app.ts:2745](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2745>)

2. **不同課堂共用發送迴圈，會互相延遲。** 甲堂請求卡住時，乙堂的待送頁雖會保留，仍要等甲堂。可改成每堂各自保存發送中的 Promise。這項效能限制可另案處理；阻擋第 2 項已有實際筆跡覆寫，需獨立修正。 [src/main.ts:4057](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4057>)、[src/api.ts:36](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/api.ts:36>)

### 3. 建議

1. **讓重進課堂的 e2e 確實收到舊 GET。** 現有案例先等伺服器已到第 2 頁，再放行控制回應，最後才 `page.goto()`。即使移除初次 GET 的版本保護，測試也可能通過。建議分別扣住 GET 與 POST 的回應，先擷取舊 GET，最後才放行，並斷言頁碼與筆畫 ID。 [tests/e2e/slide-optimistic.spec.ts:480](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:480>)

2. **讓大屏公布結果與學生預載都有獨立學生端斷言。** 大屏案例目前在同步結束後才找「公布結果」，按鈕不存在還會跳過。建議固定使用有活動的頁面，在同步中按公布，再以獨立學生 context 核對實際揭露的活動 ID。預載則分別測跟隨教師與自主翻頁，核對相鄰課本圖、鎖定動畫與海報的實際請求。 [tests/e2e/slide-optimistic.spec.ts:403](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:403>)、[src/main.ts:1199](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1199>)

結論：不可合併
