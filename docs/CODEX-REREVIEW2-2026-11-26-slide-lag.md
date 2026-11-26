第 3 輪仍有合併阻擋。最嚴重的兩項都只需要一個教師視窗：切換大屏後，在畫面第 2 頁按「公布結果」可以公布第 3 頁；白板尚在存檔時切換大屏，再寫一筆可以永久覆蓋前一筆。

審查基底為 `claude/slide-lag` 的 `HEAD 8fd92a5`。已核對完整 diff、指定的未追蹤檔案與前兩輪紀錄，並抽取工作樹中的實際函式，在記憶體控制請求與推送順序。`tsc --noEmit`、`git diff --check HEAD` 通過。全程唯讀，未重跑瀏覽器 e2e。交接檔的 15/15 與 223/223 是實作者的驗證紀錄。

**前兩輪逐項核對**

| 輪次 | 本輪核對結果 |
|---|---|
| 第 1 輪 | ② 同視窗同頁 PUT 排序、④ 發送迴圈處理最後一次點擊、⑤ 較新推送勝過舊換頁回應、⑥ 離開後舊回應不畫回儀表板，原案例均已修正。③ 原本的失敗重試與拆板漏筆已修，但重新進入授課畫面仍可丟筆。① 錯頁指令、⑦ 對話框回退、⑧ 舊題統計仍各有下列路徑。預載失敗會移除快取項，延遲請求與延遲回應也已分開測試。 |
| 第 2 輪 | ① 同一路由連翻時的可變參照、② 指令送錯課堂、③ 一般 control 舊回應覆蓋新頁、⑤ 拆板前未抬筆及快照交接，原案例均已修正。④ 已修正誤報成功，但整堂課指令仍會被取消。⑥ 登出會等待、停止重試會保留草稿，但其他入口未完整處理。⑦ 已確認白板 PUT **確實回傳寫入後的 `revision`**，收到確認後的舊 JSON 比對問題已修。⑧ 已保存完整快照並更新主要統計區，大屏仍有遺漏。較新推送的測試已有可觀察的放行條件，獨立學生端驗證仍缺。 |

### 1. 合併前必修（阻擋）

1. **切換大屏後，教師能公布錯頁答案。** 從第 1 頁連按到第 2、3 頁。第 2 頁已在伺服器生效，回應尚未抵達，此時切到大屏，GET 顯示第 2 頁。放行舊回應後，發送迴圈仍送出排隊的第 3 頁，卻因路由版本改變而略過畫面更新。只要推送稍晚，教師就在第 2 頁按下公布，worker 公布第 3 頁。記憶體重演不需要將 POST 倒序。建議一般／大屏共用同課堂的換頁狀態，並讓 `results`、`activity` 等依頁指令攜帶目標頁或活動 ID，由 worker 在變更前核對。[src/main.ts:3950](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3950>)、[src/main.ts:4033](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4033>)、[worker/app.ts:2135](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2135>)

2. **切換大屏或重新進入課堂，可以永久覆蓋尚未存妥的筆跡。** 畫 A，扣住白板 PUT，切到大屏。`renderRoute()` 把 GET 回來的舊快照直接交給 `renderSession()`，新白板從空陣列開始。此時畫 B，再放行 A，同頁佇列會依序送出 `[A]`、`[B]`，最後只剩 B。這個案例只有一個視窗，PUT 順序也完全正確。建議授課路由的初始 GET 在建立白板前也套用 `keepLocalInk()`，讓新板從含 A 的草稿開始。[src/main.ts:2946](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2946>)、[src/main.ts:1179](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1179>)、[src/main.ts:4060](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4060>)

3. **套用完整回退快照時，關掉對話框後仍可停在錯頁。** 從第 1 頁連翻到第 2、3 頁，在第 3 頁開啟對話框。讓第 2 頁成功、第 3 頁失敗，並延後推送。`finishSlideSync()` 走完整快照分支，`applyViewNow()` 因對話框開著而跳過重畫，兩處都沒有設 `renderStale`。重演結果是按 Escape 後，畫面仍為第 3 頁，`view` 已是第 2 頁；下一次按公布就會作用於第 2 頁。建議在完整快照因對話框而略過必要重畫時，一律登記待重畫，關閉時先對齊頁面再接受操作。[src/main.ts:3994](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3994>)、[src/main.ts:2793](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2793>)、[src/main.ts:162](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:162>)

4. **換頁失敗仍會取消「結束課堂」等整堂課指令。** 在換頁等待期間按「結束並保存」，再讓換頁失敗。重演只送出 `slide`，沒有送出 `end`，課堂仍開放。這次已正確顯示錯誤，但 `end`、`danmaku`、`mode` 都被套上與頁碼相符的條件，改變了原有操作。建議所有指令保留課堂與路由檢查，只有確實依賴當頁的指令才等待並核對換頁序號。[src/main.ts:4122](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4122>)、[src/main.ts:3864](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3864>)

5. **白板 PUT 已寫入但回應遺失時，自動重送會刪掉另一視窗的新筆跡。** 甲寫入 A，回應遺失；乙看到 A 後加上 B，伺服器已有 `[A,B]`。甲即使收到這份推送，仍會在重試時自動送出 `[A]`，worker 接受整頁覆寫。重演中甲完全沒有再動筆。PUT 回傳的 `revision` 能處理已收到確認的情況，無法識別這次重送。建議同一份快照在重試時沿用寫入 ID，由 worker 對重複寫入回傳原結果。對不同快照的過期整頁寫入，再以白板版本檢查衝突。[src/main.ts:4072](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4072>)、[src/main.ts:4105](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4105>)、[worker/app.ts:2736](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2736>)

6. **新版自動重新載入會丟掉待重試筆跡，下載備份也可漏收最後一筆。** 白板 PUT 失敗後，草稿只在記憶體；教師切回前景時若偵測到新版，`unsavedWork()` 對教師只檢查對話框。重演中佇列仍有未存筆跡，程式已呼叫 `location.reload()`。另一條路徑是畫完後返回課程，在慢速 PUT 完成前下載備份，備份只含伺服器舊白板。建議有未確認筆跡時延後自動重載，備份前則等待相關存檔完成，失敗時明示備份缺少哪些草稿。[src/main.ts:4446](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4446>)、[src/main.ts:3318](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3318>)、[worker/app.ts:2842](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2842>)

7. **已刪課堂的一筆失敗存檔，可以讓教師一直無法正常登出。** 有待存白板時刪除該課堂，PUT 收到 404 後停止重試。`inkSettled()` 仍要求整個佇列每一筆都已存妥；重演中已無請求在送，登出檢查仍回傳 `false`，而教師也無法回到已刪頁面再畫一筆。建議在本機確認刪除課堂時一併處理對應草稿；若課堂由另一視窗刪除，提供匯出或明確捨棄該筆草稿的入口。[src/main.ts:4081](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4081>)、[src/main.ts:4097](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:4097>)、[src/main.ts:3200](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3200>)

### 2. 可記為已知限制（應修但不擋合併）

1. **大屏抽籤篩選列可能持續顯示上一題的人數。** 例如第 1 題全班已答，第 2 題無人作答。樂觀切頁先用舊 `roster` 建立大屏的「未作答」數字；確認後座位表會更新，位在 `.class-tools` 的獨立篩選列卻沒有重算。worker 抽籤仍依當題資料執行。建議同步中將這列一併標記，確認後重建篩選人數。[src/main.ts:1270](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:1270>)、[src/main.ts:2394](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2394>)、[src/main.ts:3977](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3977>)

2. **批改列被局部替換後會失去 `inert`。** 同步中若背景批改剛完成，`refreshPanelParts()` 用 `outerHTML` 換掉先前已設 `inert` 的 `#grading-bar`。這條回呼沒有重新標記，CSS 結尾也沒有涵蓋批改列。建議在產生批改列時直接設定 `inert`，或把屬性放在不會被替換的容器。[src/main.ts:2520](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2520>)、[src/main.ts:2542](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:2542>)、[src/styles.css:5866](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/styles.css:5866>)

3. **兩個教師視窗同時操作時，既有 worker 會用收到指令當下的頁碼公布答案。** 即使沒有樂觀換頁，另一個視窗也可能在點擊與請求抵達之間切頁。這個跨視窗問題在 HEAD 已存在；本輪阻擋 1 是新佇列在單視窗造成的錯頁。兩者可共用目標頁檢查修正。[worker/app.ts:2131](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/worker/app.ts:2131>)

### 3. 建議

1. **把錯頁與筆跡斷言補到實際使用端。** 延用現有 `slideGate`，加入「一般模式連翻後切大屏」與「開著對話框套用完整回退快照」，同時斷言教師畫面標題、伺服器頁碼，以及獨立學生 context 實際取得哪一題的答案。白板則補「切大屏後續畫」與「伺服器已寫入但回應遺失」，最後比對筆畫 ID。學生端預載仍應分別驗證跟隨與自主翻頁時的實際資源請求。[tests/e2e/slide-optimistic.spec.ts:42](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:42>)、[tests/e2e/slide-optimistic.spec.ts:169](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:169>)、[tests/e2e/slide-optimistic.spec.ts:266](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/tests/e2e/slide-optimistic.spec.ts:266>)

2. **更新交接檔開頭的實作摘要。** 開頭仍寫 `slidePending.confirmed`、`keepPendingSlide` 與固定 10 秒比對，後文還引用 `restoreServerSlide()`。目前實作入口是 `finishSlideSync()`，新 worker 的白板確認使用 `revision`。建議將現況寫在摘要，歷輪做法保留在審核紀錄，方便下一輪定位。[docs/REVIEW-2026-11-26-slide-lag.md:14](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/docs/REVIEW-2026-11-26-slide-lag.md:14>)、[src/main.ts:3989](</C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-slide-lag/src/main.ts:3989>)

結論：不可合併
