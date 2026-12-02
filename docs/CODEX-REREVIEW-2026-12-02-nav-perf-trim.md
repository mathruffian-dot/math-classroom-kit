**複審結論為暫緩合併。** 前輪 #2、#4、#5 已通過複核。#1、#3、#6 仍可用合成資料重現問題，#7 的最終版全套 E2E 驗收仍待補齊。

## 【阻擋（合併前必修）】

1. **#1 跨教師快取已隔離，但舊回應仍可顯示班級代碼。** 登入與登出都有清除快取，寫入前也會核對世代與教師身分。問題在於核對失敗時，`loadDashboard()` 仍可能把舊資料交回呼叫端。我用延遲回應重現，切換到教師 B 後，教師 A 尚未完成的「學生加入」操作仍會觸發顯示 A 班級代碼的對話框。需作廢舊回應，並在非同步對話框顯示前重驗身分與頁面。 [摘要載入](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:240) · [學生加入](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4398)

2. **#3 舊請求仍可把過期摘要寫回快取。** `force=true` 確實會另發請求，但我重現了兩種順序問題。一般失效處理保留 `dashboardInflight`，後續一般載入會沿用異動前的請求，並把回應當成新資料。兩筆強制請求同時進行時，較早送出的請求也能在晚回後覆蓋較新的摘要。結束課堂、開魔王戰和切換個人識別碼已補上失效處理，`raidGameError` 仍只有強制查詢。背景更新已接上 `#active-sessions`、`#course-list` 和 `renderGamesStage(true)`，兩類遊戲的控制項也有保留處理。需讓失效作廢舊請求，並限制只有同一身分下最新的有效請求能提交結果。 [快取失效](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:76) · [背景更新](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3407) · [魔王戰錯誤處理](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4452)

3. **#6 教材驗證仍有漏擋與誤擋。** NFKC、去空白、中段正課放行、AI 提示和 `legacy` 例外均已接上。我以合成課程驗證，末頁 `scale` 將「今天的內容，我掌握了多少？」寫在題幹時，`PUT` 回 `200`，模擬 AI 回應也會產出可存檔的 `lesson`。自評後若還有課後檢核、單元總測驗和魔王戰，也會落在最後兩頁的判定範圍之外。反過來，首張標為「提取練習」、標題含「哪一個不一樣」且有標準答案的正式數學題會回 `400`。請補上這三個反例，涵蓋題幹並依教學頁判定位置。 [共用驗證](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/validation.ts:430) · [教材組裝](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/scripts/build-lessons.mjs:185) · [AI 輸出驗證](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3425)

4. **#7 最終版仍缺全套 Edge E2E 的通過紀錄。** 已核對受影響的進課流程、頁碼、`warmup.spec.ts`、`classroom.spec.ts`、`cross-*.spec.ts` 和測驗切換，前輪要求登入後直接看到課程卡及首張暖身頁的斷言已修正。交接紀錄載明前一版全套通過 242／267，最終版重測八支規格通過 145／145。本輪能列出全部 267 項測試，唯讀環境無法執行會寫入暫存與測試產物的完整流程。合併前仍需以最終工作樹跑完專案規範要求的全套 Edge E2E。 [專案驗證規範](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/AGENTS.md:25) · [交接測試紀錄](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/REVIEW-2026-12-02-nav-perf-trim.md:53)

## 【應修／建議（可另案處理）】

- **摘要比對仍漏掉課堂紀錄顯示的 `createdAt`。** 我確認只改這個值時，`liteDigest` 完全相同，紀錄頁上的時間因此不會隨背景更新。3 秒 TTL 的用途已在交接中說明，切頁仍會發出背景強制更新。 [摘要比對](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:86) · [課堂紀錄](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:540)
- **權限測試與 API 文件已補上。** 新增測試確認學生讀輕量摘要會回 `403`，教師讀取另一擁有者的課程也會回 `403`。可再用兩個獨立教師登入，分別核對各自的課程、班級和場次摘要。 [權限測試](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3708) · [API 文件](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/ARCHITECTURE.md:43)
- **交接文件應補充舊備份還原後的行為。** 已開始及封存場次保留原教材快照。另以合成備份確認，還原同 ID 的舊課程後重新登入並開課，新場次仍會帶入舊自評頁。「新開課一律採用最新精簡教材」需註明這項 `legacy` 例外。 [備份還原](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3088) · [新場次取用教材](C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:1813)

**已通過複核的三項。** #2 即使摘要沒有新課，編輯路由仍會按 ID 讀取明細並開啟編輯器。#4 離開魔王戰會關閉確認框並作廢原選擇，切回後舊選擇仍失效。#5 已在記憶體重跑三支產生器，14 份輸出與工作樹一致，五筆 `...reflect(...)` 均已移除。重建的 86 課目錄有零頁 `scale` 自評，課後檢核、單元總測驗、魔王戰及十字交乘頁均保留。

本輪另通過 TypeScript、`git diff --check`，以及在記憶體執行的 **122 項後端與內容測試**。複審全程唯讀，工作樹未修改。