第 7 輪有 **2 項合併前必修**。兩項都能在一位老師、一個視窗內發生。第一項會遺失尚未送出的白板筆跡，第二項會讓備份保留上一頁，而老師只看到下載成功。

### 1. 合併前必修（阻擋）

1. **按「返回課程」後關閉分頁，會遺失最後一筆。** 同頁先畫 A，在 A 的 PUT 已寫入、回應較慢時加畫 B，再按「返回課程」。目前 `board.flush()` 把 `[A,B]` 交給記憶體佇列就完成，因此課程列表可以先出現。老師此時關閉或重新整理分頁，`[A,B]` 甚至還沒送出，伺服器只留 A。我用相同的 A、B 時序比對兩版，HEAD 的離場 `flush()` 仍在等待，目前版本已完成，兩者當時都只送出 A。建議保留翻頁和切大屏的即時反應，在真正離開該堂課時先收尾筆畫，再等該堂最新快照獲得確認。若存檔失敗，應讓老師保留草稿或明確選擇捨棄。[src/main.ts:1182](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1182>)、[src/main.ts:2922](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2922>)、[src/main.ts:4117](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4117>)

2. **離開課堂後最後一次翻頁失敗，下載備份仍只報成功。** 老師連點到第 3 頁，返回課程並下載備份。第 2 頁的請求成功，第 3 頁的請求遇到一次網路錯誤。`sendSlides()` 刪除待送項目，因老師已離開該堂而略過錯誤提示，發送迴圈正常結束。備份等到了迴圈結束，卻無從得知最後一次翻頁失敗。我以目前的發送與備份函式重演，最後顯示第 3 頁，匯出的是 `slideIndex: 1`（第 2 頁），唯一提示是「備份已下載」。建議按課堂保留最後一次翻頁的結果。備份遇到失敗時，可以照實匯出伺服器資料，但要明示「第 3 頁未同步，備份採用第 2 頁」。這樣才涵蓋第六輪第 5 項的失敗路徑。[src/main.ts:4088](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4088>)、[src/main.ts:3336](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3336>)

### 2. 可記為已知限制（應修但不擋合併）

1. **「公布結果」可能早於最後一筆板書送達。** 在同一個 A、B 情境按「公布結果」，目前版本已完成 `POST results`，`[A,B]` 尚未送出。HEAD 會先等白板。學生可能先看到結果，稍後才看到老師剛寫的解法。只要視窗持續開啟且存檔成功，筆跡仍會補上。若要保留原授課順序，建議讓公布結果等候當頁在點擊時已排入的白板快照。[src/main.ts:4190](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4190>)、[src/main.ts:4193](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4193>)

2. **兩個教師視窗同頁書寫仍可能互蓋。** 已核實白板 PUT 首次寫入會回傳新的 `revision`，相同 `writeId` 重送會回傳原 `revision`，也會保留其後已寫入的筆跡。兩個視窗各自修改同一份底稿時，仍會形成兩份不同的整頁快照，後寫入者覆蓋前者。這是 HEAD 已有的多人書寫限制。若日後要支援協作，再採筆畫合併或版本衝突檢查即可。[src/board.ts:78](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:78>)、[worker/app.ts:2743](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2743>)

3. **不同課堂的翻頁仍共用一個發送迴圈。** 甲課堂的慢請求可能延後乙課堂送出，但兩堂各自保留最後目標頁。這符合交接檔列出的限制。若日後需要頻繁跨班切換，再改為每堂各自發送。[src/main.ts:3969](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3969>)、[src/main.ts:4066](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4066>)

### 3. 建議

1. **讓大屏與重進課堂測試固定命中要驗的時序。** 現有大屏案例在同步完成後才按公布，且按鈕不存在時會跳過斷言。重進課堂案例則在第 2 頁已寫入後才重新進入，沒有強制 GET 回傳舊頁。建議固定選有活動的頁面，在同步中按公布，以獨立學生 context 核對實際揭露的活動 ID。重進案例則先扣住舊 GET，再依序放行新 POST 回應與舊 GET。[tests/e2e/slide-optimistic.spec.ts:403](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:403>)、[tests/e2e/slide-optimistic.spec.ts:480](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:480>)

2. **更新交接檔開頭，讓下一輪能直接按現況驗收。** 〈目前的做法〉仍把所有 `draw` 列為依頁指令，實作只有按作答狀態篩選的抽籤才帶 `expectSlide`。快照名稱也仍寫成單數 `slideServer`。建議一併寫明 `end` 等候該堂白板最多 15 秒，以及「返回課程」目前的存檔完成條件。[docs/REVIEW-2026-11-26-slide-lag.md:15](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/docs/REVIEW-2026-11-26-slide-lag.md:15>)、[docs/REVIEW-2026-11-26-slide-lag.md:22](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/docs/REVIEW-2026-11-26-slide-lag.md:22>)、[src/main.ts:4173](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4173>)

**前六輪核對與驗證範圍。** 我核對了 `claude/slide-lag` 相對 `HEAD 8fd92a5` 的修改。前五輪涉及的依頁指令防錯、一般／大屏沿用同堂待送頁、過期回應處理、對話框關閉後補畫、同頁白板寫入排序與失敗保留，都有對應程式路徑。第六輪的結束課堂等候存檔、按堂保存快照、刪除後作廢舊翻頁回應、匯入備份保留既有待送頁，也都已落實。第六輪的備份修正涵蓋成功送達，失敗情境仍如阻擋第 2 項。

本輪全程唯讀。`tsc --noEmit`、`git diff --check HEAD` 及以記憶體 worker 執行的後端新增測試均通過。上述競態用工作樹函式控制請求順序重演，未重跑瀏覽器 e2e。交接檔的 60/60 是前一輪紀錄。

結論：不可合併
