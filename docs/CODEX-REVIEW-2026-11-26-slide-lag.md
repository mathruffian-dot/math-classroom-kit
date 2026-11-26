在 `claude/slide-lag` 相對 `HEAD`（`8fd92a5`）的修改中，我找到 **8 項合併前必修**。影響最大的是教師可能公布錯題的答案，以及舊白板存檔可能覆蓋新筆跡。已用工作樹中的函式在記憶體模擬延遲、失敗與倒序回應。這次沒有改檔，也沒有重跑瀏覽器 e2e。交接檔所列的 6＋38 項通過是原作者的測試結果。

### 1. 合併前必修（阻擋）

1. **排隊的「公布結果」可能公布另一頁的答案。** 第 1、2 頁都有題目時，教師切到第 2 頁，立即按「公布結果」，接著讓換頁 POST 失敗。`sendSlides()` 退回第 1 頁後正常結束，等待它的 `control()` 便繼續送出 `results`。記憶體模擬確認指令落在第 1 頁。即使沒有斷線，等待期間再翻到第 3 頁也可能開錯題。建議點擊時記錄課堂、目標頁與換頁序號，只在該次換頁成功且目標仍相符時送出頁面指令。若有多個教師視窗，worker 也應核對目標頁再執行。[src/main.ts:4002](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4002>)、[worker/app.ts:2131](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2131>)

2. **同頁兩次白板 PUT 倒序抵達，會永久覆蓋新筆跡。** 在第 1 頁畫 A，換頁並扣住這筆 PUT。返回第 1 頁加畫 B，再讓 `[A,B]` 先存、`[A]` 後存。每次 `renderSession()` 都建立新的 `Whiteboard`，各實例各自排隊，worker 則整頁覆寫。模擬中最後只存到 `[A]`。建議以「課堂 ID＋白板 key」共用跨實例的寫入佇列，在 `flush()` 取快照時同步更新本機草稿；同頁前一次寫入結束後才送最新版。[src/main.ts:1174](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1174>)、[src/board.ts:242](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:242>)、[worker/app.ts:2736](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2736>)

3. **存檔失敗與換頁回退都有筆跡遺失路徑。** 第一種是在第 1 頁畫完就換頁，讓舊頁 PUT 失敗。失敗處理刪掉 `localInk`，可重試的 `pending` 只留在已銷毀的白板實例。第二種是在樂觀顯示的第 2 頁畫完一筆，於 350 毫秒自動存檔前讓換頁失敗；回退直接重畫，`destroy()` 清掉計時器，該筆甚至沒有送出。建議將未確認快照保留到寫入成功，提供失敗重試，並在回退銷毀目前白板前，把該頁筆跡交給共用佇列。[src/main.ts:1178](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1178>)、[src/main.ts:3992](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3992>)、[src/board.ts:346](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/board.ts:346>)

4. **套用成功回應期間再翻頁，最後一下可能永遠沒有送出。** 讓推送在 `applyViewNow()` 等待白板 `flush()`，此時按到第 2 頁。換頁 POST 回來後，`sendSlides()` 清掉 `slidePending`，等待排在推送之後的 `applyView()`。這時再按到第 3 頁，舊的 `slideSending` 仍存在，所以不會啟動新發送；舊發送接著直接 `return`。模擬結果是第 3 頁仍待送、發送器已空、伺服器只收到第 2 頁。建議每次 `await applyView()` 後重新檢查待送序號，直到佇列確實為空才釋放發送器。`applyViewNow()` 在等待 `flush()` 後也應重新核對目前目標。[src/main.ts:3968](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3968>)、[src/main.ts:3983](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3983>)、[src/main.ts:2750](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2750>)

5. **較新的推送已到，教師仍可能停在舊頁。** 教師視窗甲要求第 2 頁，先扣住成功回應；視窗乙再切到第 3 頁。甲收到較新 revision 的推送時，`keepPendingSlide()` 把其中的第 3 頁改成第 2 頁。較舊的成功回應抵達後，程式清除待確認狀態，再由 revision 檢查丟棄回應，甲便保留「新 revision、第 2 頁」，伺服器和學生實際在第 3 頁。另外，已被後續點擊取代的成功回應也能無條件覆寫 `confirmed`，使下一次失敗退回過時頁面。兩種時序均已模擬。建議獨立保存最高 revision 的完整伺服器快照，樂觀頁只用於顯示；成功、失敗及其他 `control()` 回應都透過同一套版本判斷收斂。[src/main.ts:3944](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3944>)、[src/main.ts:3979](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3979>)、[src/main.ts:2734](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2734>)

6. **離開課堂後，舊回應可以把課堂畫面畫回來。** 在甲課堂換頁，扣住回應，按「返回」等儀表板顯示，再放行。`sendSlides()` 傳給 `applyView()` 的是回應抵達當下的 `currentRoute`，路由檢查因此通過；此刻 `view` 已清空，就會重新載入甲課堂。模擬確認路由留在 `/dashboard`，`view` 卻已變回甲課堂。切到乙課堂也有同樣的跨課堂風險。建議請求送出時綁定 `routeVersion` 和課堂 ID，在所有非同步等待後核對，離開時作廢該畫面的待處理工作。[src/main.ts:3983](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3983>)、[src/main.ts:2737](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2737>)、[src/main.ts:2947](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2947>)

7. **對話框開啟時回退，關閉後畫面與實際頁碼不同。** 切到第 2 頁後開啟「清空這頁的筆跡？」對話框，再讓換頁失敗。回退會將 `view.session` 改回第 1 頁，但因有 `.modal` 而跳過重畫；按 Escape 只移除對話框。模擬中最後繪製的是第 2 頁，內部狀態已是第 1 頁，之後按「公布結果」就會操作畫面以外的題目。建議回退時作廢綁定失效頁面的對話框，或記錄待重畫狀態，在 modal／sketch 關閉後先同步畫面，再接受頁面操作。[src/main.ts:3989](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3989>)、[src/main.ts:157](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:157>)

8. **新題會顯示上一題的作答統計與未作答名單。** 第 1 題已有作答，第 2 題尚無人作答。扣住切到第 2 題的 POST，教師會立即看到第 2 題題幹，旁邊卻使用第 1 題的 `aggregate` 和 `roster[].answered`。等待期間的舊頁推送也會重新帶入這些數字。建議在目標頁資料確認前，將作答統計、未作答名單和依此操作的控制項顯示為「同步中」，或依目標 `activityId` 從現有作答重新計算。[src/main.ts:3964](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3964>)、[src/main.ts:1248](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1248>)、[worker/app.ts:929](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:929>)

### 2. 可記為已知限制（應修但不擋合併）

1. **一次預載失敗，後續經過該頁時不會再預載。** 相鄰頁圖片開始下載便加入 `preloaded`。若此時短暫斷線，恢復後再翻到附近，`has(src)` 仍會跳過，直到該項被快取淘汰。正式 `<img>` 仍可在進入該頁時重新載入，影響的是預載效益。建議在 `img.onerror` 移除對應項目。[src/main.ts:1203](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1203>)

### 3. 建議

1. **把「扣住請求」和「伺服器已處理、扣住回應」做成兩種測試。** 現有 `slideGate()` 把請求擋在伺服器之前，測不到較新版推送先於成功回應抵達。建議增加先完成伺服器請求、延後交付回應的測試，並用獨立學生 browser context 核對最後頁碼和實際公布的題目。白板測試也應在第一筆 PUT 尚未完成時回原頁加畫，最後核對伺服器保存的完整兩筆。[tests/e2e/slide-optimistic.spec.ts:38](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:38>)、[tests/e2e/slide-optimistic.spec.ts:150](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:150>)

2. **補驗學生端預載的資源範圍。** 靜態檢查顯示預載只走相鄰頁 `figures`，會略過 `anim-` 和 `.mp4`，worker 也保留動畫授權檢查。現有測試使用教師帳號。建議以學生身分停在含鎖定動畫的相鄰頁，分別在跟隨教師和自由翻頁模式記錄實際請求，核對一般截圖有預載、鎖定動畫及封面均未被請求。[src/main.ts:1198](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1198>)、[worker/app.ts:1501](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:1501>)、[tests/e2e/slide-optimistic.spec.ts:160](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:160>)

結論：不可合併
