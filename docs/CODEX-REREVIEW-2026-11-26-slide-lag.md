第 2 輪複審仍有合併阻擋。在單一教師視窗就能重現：教師在第 2 頁按「公布結果」，接著翻到第 3 頁，排隊的指令最後會公布第 3 頁的答案。另一個獨立時序會把乙課堂按下的「結束課堂」送到丙課堂。

審查基底為 `claude/slide-lag` 的 `HEAD 8fd92a5`。我讀過兩份審核文件、完整 diff、未追蹤的測試，以及未修改的白板與 worker 實作。`tsc --noEmit` 通過。以下競態以工作樹中的函式搭配模擬回應時序，在記憶體重演。全程未改檔，未重跑瀏覽器 e2e。

**第一輪逐項核對**：第 2 項的單視窗、同頁 PUT 排序已修；第 4 項的發送迴圈會繼續處理最後一次點擊；第 6 項原本「離開後放行舊換頁回應」的情境已有路由保護；第 7 項原本「回退後按 Escape」的情境已有補畫。第 1、3、5、8 項仍有下列路徑，第 6 項另有一般指令跨課堂的問題。預載失敗後會清除快取項，第一輪應修項已處理。兩項測試建議中，已加入延後回應與白板排序案例，獨立學生視窗的驗證仍缺。

## 1. 合併前必修（阻擋）

1. **第 2 頁按下的「公布結果」會公布第 3 頁。** `want = livePending()` 留下同一個物件的參照，下一次翻頁會直接改寫它的 `index` 和 `seq`。我扣住切到第 2 頁的請求，依序按公布、翻到第 3 頁，再放行，重演結果是 `results` 在第 3 頁送出。應在點擊時複製課堂、路由版本、頁碼及序號，任一失效即取消。頁面指令也應帶預期頁碼或活動 ID，由 worker 在執行當下核對，才能涵蓋另一個教師視窗同時翻頁的情境。[src/main.ts:3980](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3980>)、[src/main.ts:4067](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4067>)、[worker/app.ts:2135](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2135>)

2. **乙課堂的指令可以送到丙課堂。** 甲課堂有慢速換頁時，進入乙課堂按「結束並保存」，接著切到丙課堂。乙的 `want` 為空，卻仍等待甲的全域 `slideSending`；恢復時用當下的 `view.session.id` 組 URL。記憶體重演收到的是 `/sessions/C/control` 的 `end`。應在點擊時固定目標課堂，只等待該課堂的工作，並在送出和套用回應前各核對一次路由版本。[src/main.ts:3855](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3855>)、[src/main.ts:4068](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4068>)、[src/main.ts:4075](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4075>)

3. **一般 `control()` 的舊回應仍會把教師畫回舊頁。** 第 1 頁開彈幕，扣住已成功的回應，再翻到第 2 頁並完成同步，最後放行彈幕回應。重演時教師回到第 1 頁、revision 2，伺服器在第 2 頁、revision 3。`recordServer()` 雖然留住 revision 3，`control()` 已把整個 `view` 換成舊回應，接著照常重畫。應讓一般指令回應也經過同一個課堂、路由與 revision 檢查，再更新畫面。[src/main.ts:2733](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2733>)、[src/main.ts:3957](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3957>)、[src/main.ts:4075](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4075>)

4. **換頁失敗會吞掉整堂課的指令，並顯示成功。** 在換頁等待期間按「結束並保存」，再讓換頁失敗。重演中僅送出 `slide`，`control('end')` 卻正常返回，呼叫端隨即顯示「課堂已結束」，學生實際仍可繼續上課。頁碼核對應只套用於依賴當頁的動作；取消或失敗必須明確傳回呼叫端，成功提示只能在伺服器確認後顯示。[src/main.ts:4070](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4070>)、[src/main.ts:3856](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3856>)

5. **切頁回退與同頁重畫仍有遺失筆跡的窗口。** 若老師正在樂觀顯示的頁面書寫，換頁失敗時筆尖尚未抬起，`pending` 仍為 `false`，`flush()` 會略過這一筆就拆掉畫布。即使已抬筆，同頁重畫也會在 `save(snapshot)` 的 Promise 回呼之前建立新白板。我用實際 `flush()` 重演，舊板有 A，新板初始化讀到空陣列；這時再畫 B 就可能整頁覆寫 A。應在拆板前收尾進行中的筆畫，並**同步**把快照放入按頁保存的草稿，再用該草稿建立新白板。[src/board.ts:176](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:176>)、[src/board.ts:238](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:238>)、[src/main.ts:1106](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1106>)、[src/main.ts:1177](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1177>)

6. **白板入列被當成存檔完成，停止重試時還會刪掉未存草稿。** 白板回呼呼叫 `saveInk()` 後立即返回，所以 `await board.flush()` 可在 PUT 尚未確認時完成。短暫離線後返回課程、登出，登出可先於重試完成；重試遇到 401 或達上限，便刪掉整筆佇列，下一份伺服器畫面會蓋回舊筆跡。應分開「快照已入列」和「伺服器已存妥」兩種完成條件。翻頁可只等入列，登出等依賴存妥的操作應等待確認或保留可恢復的草稿；終止自動重試時仍應保留最新版供重送。[src/main.ts:1180](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1180>)、[src/main.ts:3196](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3196>)、[src/main.ts:4041](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4041>)

7. **已存妥的本機筆跡會遮住另一個教師視窗的新筆跡，接著可永久覆寫它。** worker 會把座標四捨五入到小數第 4 位，`keepLocalInk()` 卻以完整 JSON 判斷相等。甲存好 A，乙再加 B；即使甲已收到 `[A,B]` 的新推送，10 秒內仍可把它蓋成 `[A]`。重演確認本機只留下 A，此時甲再加 C，整頁 PUT 會寫成 `[A,C]`。應讓 PUT 回傳寫入版本，以版本辨別舊快照與後續更新，並讓過期的整頁寫入可被偵測。[src/main.ts:4060](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4060>)、[worker/validation.ts:911](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/validation.ts:911>)、[worker/app.ts:2736](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2736>)

8. **同步結束後，教師仍可能看到或操作上一題的資料。** 第 1 頁連翻到第 2、3 頁，若第 2 頁成功、第 3 頁失敗，且推送尚未到達，被取代的成功回應只留下換頁欄位。重演結果是頁碼回到第 2 頁，作答數仍屬第 1 頁，同步樣式已移除。即使正常換頁，若作答總筆數、批改與練習狀態相同，局部更新也可略過補救練習區，讓有待補救學生的題目缺少派發按鈕。應保留並套用最高 revision 的**完整**伺服器畫面；目標頁首次確認時，重算所有依該題作答狀態產生的區塊。[src/main.ts:3998](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3998>)、[src/main.ts:3961](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3961>)、[src/main.ts:1335](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1335>)、[src/main.ts:2834](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2834>)

## 2. 可記為已知限制（應修但不擋合併）

1. **同步中的統計缺少明確提示，鍵盤仍可操作。** `opacity: 0.35` 仍顯示上一題的數字，`pointer-events: none` 也擋不住以 Tab、Enter 操作區內按鈕。建議資料到齊前以「正在同步本題作答」取代數字，並用 `inert` 或原生 `disabled` 暫停相關控制項。這可和阻擋 8 的資料更新一起修。[src/styles.css:5866](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/styles.css:5866>)、[src/main.ts:1247](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1247>)

## 3. 建議

1. **讓推送早於回應的測試能證明事件順序。** 現有案例用固定 500 毫秒等待後放行，較新的推送即使在放行後才到，也可能通過最終頁碼斷言。建議用該次推送獨有的可觀察狀態作為放行條件，並加入「第 2 頁公布後再翻第 3 頁」案例，以獨立學生 context 核對實際揭露哪一題。[tests/e2e/slide-optimistic.spec.ts:205](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:205>)、[tests/e2e/slide-optimistic.spec.ts:222](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:222>)

2. **補驗學生預載，並更新交接檔的測試範圍。** 現有預載案例使用教師帳號。建議以學生身分分別走跟隨教師、自主翻頁，核對相鄰課本圖有請求、鎖定動畫及封面沒有請求。目前測試檔已有 12 個案例，交接檔仍只記載先前的 6/6；本輪新增案例的執行結果應另列。[tests/e2e/slide-optimistic.spec.ts:164](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:164>)、[docs/REVIEW-2026-11-26-slide-lag.md:28](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/docs/REVIEW-2026-11-26-slide-lag.md:28>)

結論：不可合併
