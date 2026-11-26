第 5 輪複審有 **5 項合併前必修**，都能在單一教師視窗發生。審查基準為 `claude/slide-lag` 相對於 `HEAD 8fd92a5` 的未提交修改。

本輪已通過 `tsc --noEmit`，並以記憶體版 worker 執行了 `tests/backend.test.mjs` 結尾的新增測試。確認白板 PUT 首次寫入回傳新 `revision`，重送相同 `writeId` 回傳原 `revision`，錯頁的 `expectSlide` 也會被拒絕。下列前端時序使用工作樹中的函式在記憶體內重演，未重跑瀏覽器 e2e，未修改檔案。

前四輪修正中，同頁白板 PUT 排序、重畫前收尾筆畫、單頁 404 保留其他頁草稿、永久失敗仍算未存、關閉對話框後補畫，以及防止「公布結果」和「搶答」落到後一頁，都可在現行程式找到對應處理。第 4 輪的晚到 GET 已涵蓋同堂切大屏，但重新進入課堂仍有一條漏接成功回應的路徑。

## 1. 合併前必修（阻擋）

1. **重進同一堂課時，已成功的換頁仍可能被舊 GET 畫回去。** 教師從第 1 頁翻到第 2 頁，返回課程後立刻重進。若初次 GET 先讀到第 1 頁，而翻頁成功回應在 GET 回到畫面前抵達，此時 `view` 仍為空，`mine()` 回傳 `false`。`sendSlides()` 已刪除待送項目，卻沒有記錄成功快照。重演結果是伺服器在第 2 頁，教師重新看到第 1 頁。應按課堂 ID 保存每一份成功回應，再判斷是否要更新目前畫面，讓初次 GET 可以和同堂最新 revision 比較。[src/main.ts:4063](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4063>)、[src/main.ts:2951](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2951>)

2. **刪除課堂再還原備份，會重新顯示刪除前的頁面與資料。** 刪除成功只清白板佇列。還原會沿用原課堂 ID，並把 revision 設為 1。重演中，還原資料是第 1 頁、revision 1，重新檢視時卻採用了刪除前的第 3 頁、revision 19。後續推送也會被舊畫面的高 revision 擋下。應在刪除或還原成功時使相關快照失效，並讓刪除前已送出的請求無法重新填回快取。[src/main.ts:3357](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3357>)、[src/main.ts:2951](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2951>)、[worker/app.ts:3018](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:3018>)、[worker/app.ts:3033](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:3033>)

3. **自動更新或登出會吃掉最後一次翻頁。** 連按到第 3 頁，扣住往第 2 頁的請求，此時第 3 頁只存在 `slidePendings`。重演中佇列仍有一項，`unsavedWork()` 卻回傳 `false`。若觸發新版自動重載，第 3 頁永遠不會送出。此時返回課程並登出也有同樣問題，因為登出只等白板，後續翻頁可能在登入失效後才送。應讓自動重載等到待送翻頁清空，並在送出登出請求前完成已接受的翻頁。[src/main.ts:4047](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4047>)、[src/main.ts:4483](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4483>)、[src/main.ts:3207](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3207>)

4. **「全班抽籤」會被下一次翻頁取消。** 依序按「第 2 頁 → 抽籤（全部）→ 第 3 頁」，重演收到的指令只有兩次 `slide`，沒有 `draw`。worker 的「全部」使用全班名單，只有「未作答／答對／答錯」需要目前題目。應依 `extra.filter` 判斷是否核對頁碼，保留全班抽籤原有行為。[src/main.ts:3735](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3735>)、[src/main.ts:4147](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4147>)、[worker/app.ts:2157](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2157>)

5. **教師已確認捨棄的白板草稿仍會重送，可以覆寫重新登入後的新筆跡。** `inkQueue.clear()` 只移除 Map 項目，等待重試的 `pumpInk(e)` 仍持有舊物件。重演中清空佇列後，舊工作又發出一次 PUT。若第一次寫入根本沒到伺服器，教師在重試前重新登入並寫入新筆跡，worker 會把舊 `writeId` 當作首次寫入，以舊快照覆寫整頁。應在捨棄時取消該工作，並在每次重試前確認它仍是佇列中有效的項目。[src/main.ts:3209](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3209>)、[src/main.ts:4096](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4096>)、[src/main.ts:4115](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4115>)

## 2. 可記為已知限制（應修但不擋合併）

1. **舊白板請求的 413 會連帶停止較新的有效快照。** 第一份快照仍在傳送時，教師已刪減筆跡並排入第二份。第一份回 413 後，重演只送出第一份，第二份也被標成 `dead`。最新草稿仍在記憶體，登出保護也有效。建議在套用永久失敗前比較該請求的 `seq`，若已有更新快照就繼續送。[src/main.ts:4091](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4091>)、[src/main.ts:4108](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4108>)

2. **兩個教師視窗同頁書寫仍可能互相覆蓋。** HEAD 已採整頁覆寫，白板有本機編輯時也會略過遠端筆跡。本版的 revision 與最近 50 筆 `writeId` 可處理一般重送，但無法合併兩份各自新增了筆畫的快照。若要支援協作書寫，建議另案以筆畫 ID 合併，或以頁面版本偵測寫入衝突。[src/board.ts:78](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:78>)、[worker/app.ts:2745](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2745>)

3. **不同課堂仍共用一個發送工作。** 第 4 輪已修正甲、乙兩堂互相取代待送頁的問題。但甲堂網路慢時，乙堂翻頁仍要等甲堂請求結束，單次逾時可達 30 秒。建議每堂各自保存發送中的 Promise，讓乙堂的控制只等待乙堂。[src/main.ts:4047](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4047>)、[src/main.ts:4051](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4051>)、[src/api.ts:36](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/api.ts:36>)

## 3. 建議

1. **讓大屏測試必定驗到公布結果。** 現有案例等同步結束才找按鈕，且按鈕不存在時會跳過斷言。建議固定使用有活動的頁面，在同步中按公布，最後以獨立學生 context 核對收到答案的活動 ID。另加入「離開後重進，初次 GET 最後抵達」的順序，以覆蓋阻擋第 1 項。[tests/e2e/slide-optimistic.spec.ts:385](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:385>)、[tests/e2e/slide-optimistic.spec.ts:403](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:403>)

2. **補學生預載的獨立驗證。** 靜態可確認 `preloadNeighbors()` 只走相鄰頁的 `figures`，並排除 `anim-` 與 `.mp4`。現有測試從教師畫面進入。建議在學生跟隨教師與自主翻頁兩種模式下記錄實際請求，核對相鄰課本圖、鎖定動畫與海報。[src/main.ts:1199](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1199>)、[tests/e2e/slide-optimistic.spec.ts:169](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:169>)

結論：不可合併
