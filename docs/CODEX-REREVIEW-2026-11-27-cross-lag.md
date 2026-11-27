**複審結論：仍有 3 項阻擋。** 本機 `main` 指向 `626d848`，它是 `fix/cross-lag` 合入的基底。實際複審的是分支 `e476e5f` 相對於 `626d848` 的差異。

## 合併前必修（阻擋）

1. **首審第 1 項仍阻擋。首次分片寫入後，直接回滾會讓教師儀表板回 503。** 我用 `626d848` 的讀取器讀取新版寫入的資料，確認 `state.lessons` 是 `undefined`，舊版儀表板呼叫 `Object.values` 時會拋錯。Cloudflare 回滾會保留持久資料。**最小可行作法**是用 `626d848` 的應用程式搭配新版 `SessionSplitStore`，準備一個可獨立部署的救援版本。用測試資料演練「新版首次寫入 → 切至救援版 → 開啟儀表板並儲存 → 冷啟動讀回」，通過後記錄可用版本。屆時「更早的 Worker 版本不可直接回滾」才適合列為已知限制。 [新版儲存格式](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/storage.ts:251>) · [儀表板讀取](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:1666>) · [Cloudflare 回滾文件](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/)
2. **搶答按鈕會在下一輪解鎖，但上一輪的請求仍可能拿走下一輪。** `buzzRoundKey` 已修好首審第 4 項的畫面問題。另用實際 API 確認，學生在第 1 輪按下，請求在第 2 輪開放後才抵達，伺服器會把該學生判為第 2 輪得主。這個競態原本就存在，推送合併讓學生可能更久看到舊輪次。最小修正是讓 POST 帶上畫面的 `rounds.buzz`，後端在讀取或設定得主前比對，輪次不同就回 409 並讓學生端刷新。 [前端送出](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4011>) · [後端判定](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:2809>)
3. **429 自動重送可能在學生離開頁面後才發出，讓舊畫面的作答仍進入計分。** 用實際前端處理函式重現了這個時序。路由世代已更新，但頁面切換尚未清掉 `pending`，因此 400 ms 到期時仍會再送一次。最小修正是在第二次 POST **之前**核對路由世代、課堂、場次與題目。任一項已變就取消重送，過期操作也不必顯示錯誤或刷新新頁面。 [重送判斷](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/cross-live.ts:571>) · [路由切換](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3116>)

## 可記為已知限制

- **推送可能多跑一次。** 首審第 3 項的積壓已修好。假時鐘測試確認，佇列堵住時只保留一筆推送，執行期間的新變更會在結束至少 500 ms 後補推。若變更全發生在第一次推送讀取前，`broadcastDirty` 仍會安排一次多餘的讀取與畫面計算。 [推送排程](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/index.ts:276>)
- **快速連續操作可能略過中間畫面。** 佇列空閒、計時器準時時，排程等待為 250–500 ms。若教師在同一窗口結束並收起拔河，學生可能直接看到活動消失。伺服器仍會照常結算。 [推送讀取](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/index.ts:304>)

首審第 2 項已修好。教材物件換新就寫入，交易成功後才更新快取。我用記憶體儲存驗證了交易失敗後仍讀到舊教材，重試成功並冷啟動後則讀到新版。 [教材寫入與快取](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/storage.ts:242>)

`tsc --noEmit` 與 `git diff --check` 均通過。唯讀環境無法建立測試暫存目錄，因此改在記憶體中執行，十字交乘後端既有 23 項與另選的 2 項後端測試均通過。這次未完成全套後端測試，也未複驗 Edge、正式站或 Cloudflare 回滾演練。
