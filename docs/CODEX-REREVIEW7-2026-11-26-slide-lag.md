第 8 輪有 **1 項合併前必修**。一位老師在同一個分頁按「返回課程」，等待存檔時又切回原課堂，舊的路由工作會拆掉剛建立的白板。我用工作樹與 `HEAD 8fd92a5` 的函式重演相同操作，只有工作樹遺失第二筆。

### 1. 合併前必修（阻擋）

1. **離開課堂的存檔等待結束後，會拆掉老師已經切回來使用的新白板。** 老師畫 A，按「返回課程」。白板 PUT 尚未回覆，授課畫面仍可見。此時用瀏覽器上一頁回到同一堂課，或按畫面上的「大屏」，新白板已可書寫。老師接著畫 B，A 的存檔回覆到達後，先前的 `renderRoute()` 恢復執行，直接呼叫全域 `board.destroy()`。如果 B 還在 350 毫秒的存檔等待期，`destroy()` 會清掉計時器，B 就不會送出。現有的 `routeVersion` 檢查在拆板之後才執行。記憶體重演中，工作樹只送出一次 PUT，最後只存 A，畫面上的白板也被移除。HEAD 送出兩次，最後保有 A、B。**建議在等待 `flush()` 或 `inkSettled()` 後、碰觸全域 `board` 或 `viz` 前先核對路由版本，並只拆除這次離開時捕捉的白板實例。** [src/main.ts:2926](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2926>)、[src/main.ts:2953](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2953>)、[src/board.ts:234](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:234>)、[src/board.ts:358](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:358>)

### 2. 可記為已知限制（應修但不擋合併）

1. **備份警告可能報錯頁碼。** 若伺服器已從第 2 頁換到第 3 頁，只有 POST 回應遺失，`slideFailures` 會記住失敗當下最後確認的第 2 頁。下載時即使備份實際是第 3 頁，提示仍可能說「備份裡是第 2 頁」。第七輪原本「只報下載成功」的問題已處理，剩下的是提示的準確性，匯出資料仍取自伺服器。建議取得 `/backup` 回應後，以該堂 `session.slideIndex` 組成提示，並在刪除課堂時清除對應的失敗紀錄。[src/main.ts:3343](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3343>)、[src/main.ts:3991](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3991>)、[src/main.ts:4102](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4102>)

2. **公布結果可能早於最後一筆板書抵達學生端。** `results` 等到筆跡入列就送出，`end` 則會等該堂白板取得存檔確認。網路慢時，學生可能先看到答案，稍後才看到解題筆跡。這符合交接檔已列的限制。若課堂需要固定揭示順序，可只讓「公布結果」等待按下當時的白板快照。[src/main.ts:4202](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4202>)

3. **兩個教師視窗同頁書寫仍可能互蓋。** 已確認白板 PUT 首次成功會回傳寫入後的 `revision`，相同 `writeId` 重送會回傳原 `revision` 並保留後來的筆跡。兩個視窗各自新增不同筆畫時，仍是兩份整頁覆寫。這是 HEAD 既有的協作限制。若未來支援雙窗共寫，再按筆畫 ID 合併，或加入白板版本衝突檢查。[worker/app.ts:2743](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2743>)、[tests/backend.test.mjs:3471](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/backend.test.mjs:3471>)

### 3. 建議

1. **把「等待離開時又回到同一堂」補成回歸測試。** 現有案例驗到放行 A 後才顯示課程列表。建議加一個分支，在 A 的 PUT 被扣住時返回原課堂，等新白板出現、畫 B，再放行 A。最後同時斷言白板仍可操作，且伺服器保存 A、B 兩個筆畫 ID。[tests/e2e/slide-optimistic.spec.ts:483](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:483>)

2. **讓大屏公布與舊 GET 的測試確實命中目標時序。** 大屏案例在同步結束後才按公布，按鈕不存在時還會略過斷言。重進案例則在換頁已寫入後才發 GET。建議前者固定使用有活動的頁面，在同步中按公布，並以獨立學生 context 核對揭露的活動 ID；後者先扣住載有舊頁的 GET，等新版回應套用後才放行。[tests/e2e/slide-optimistic.spec.ts:379](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:379>)、[tests/e2e/slide-optimistic.spec.ts:453](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:453>)

本輪唯讀核對了前七輪處理紀錄與目前差異。依頁指令的 `expectSlide`、全班抽籤的例外、一般／大屏共用同堂待送頁、舊 revision 回應處理、對話框關閉後補畫、同頁白板寫入排序，以及結束課堂前等待存檔，均有對應實作。`tsc --noEmit`、`git diff --check HEAD` 與以記憶體 worker 執行的後端新增測試均通過。本輪未重跑瀏覽器 e2e；交接檔的 60/60 是前次執行紀錄。

結論：不可合併
