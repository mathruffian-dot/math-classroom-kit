【阻擋（合併前必修）】

1. **未修改的舊版教材無法自動升級。** `validateLesson()` 每次都重建 `updatedAt`，遷移比對卻把它算進雜湊。以 `27612c5`、`d2e2618` 重建的目錄各有 86 份教材，兩版的儲存內容雜湊皆為 0／86 命中。實測 `g8-1-1a` 的同步分支直接跳過，從 `27612c5` 升級時仍保留暖身頁。應排除 `updatedAt`，重建舊版對照表，並用既有 `catalog` 標記對應同一版的內容雜湊。回歸測試須同時涵蓋未修改教材成功升級，以及已編輯或還原教材受到保護。 [worker/validation.ts:596](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/validation.ts:596>) · [worker/app.ts:843](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:843>) · [worker/legacy-catalog-hashes.ts:3](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/legacy-catalog-hashes.ts:3>)

2. **已授權數值題仍會原樣外傳只出現一次的電話格式作答。** 未授權題已排除原值。以合成資料經學生作答 API 送入帶區碼及連字號的市話格式，單題與全堂摘要都把完整字串送給模擬供應商，次數為 1。現行規則只封鎖連續長數字，連字號可通過。應在截斷前排除帶分隔符的電話及識別碼格式，兩條摘要路徑都應抑制低頻原值，只保留題級計數，並以實際送出的內容補測。 [worker/app.ts:3275](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3275>) · [worker/app.ts:3420](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3420>) · [worker/app.ts:3508](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3508>)

3. **自由文字的預覽確認只由前端流程保證。** 後端以 `confirmedTexts` 是陣列作為確認依據。實測在從未取得預覽、課堂也無符合資格的手寫或短答時，全堂摘要仍把該欄位的文字送給模擬供應商。應由伺服器核發綁定教師、場次、分析類型及單題活動的短效確認憑證，在扣額度和送出前驗證，並只在有合格預覽樣本時接受確認文字。 [worker/app.ts:3397](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3397>) · [worker/app.ts:3431](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3431>) · [worker/app.ts:3625](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3625>) · [worker/app.ts:3660](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3660>)

4. **另一教師分頁翻題後，分析視窗已關閉，課堂卻停在舊題。** `applyViewNow()` 在關窗前記下 `busy`，關窗後仍依舊值延後重畫。用實際函式搭配模擬 DOM 重現，內部頁碼已前進，畫面仍留在原頁，再收到相同頁碼的推送也沒有補畫。應在關窗後重新判斷畫布或對話框是否仍開啟，並讓本機翻頁失敗回退也走同一套視窗失效流程。 [src/main.ts:3125](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3125>) · [src/main.ts:3157](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3157>) · [src/main.ts:3173](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3173>) · [src/main.ts:4662](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4662>)

【建議／另案處理】

- 前輪第 4、5、7 項的指定案例已通過。異圖異解題分開彙整，基礎統計受 36,000 UTF-8 位元組上限約束，短答出場券規則也涵蓋 `phase` 與 `activity.prompt`。建議在 AI 分析視窗標示資料截斷，讓教師知道草稿涵蓋的範圍。
- 前輪兩項建議均已落地。跨教師請求回 `403` 且供應商呼叫為零，20 個魔王戰題庫的標題已直接與 `units.json` 比對。
- 本輪唯讀驗證包含 TypeScript、4 項相關回歸測試、記憶體內的 86 份教材建置驗證，以及 60 張 WebP 檔頭檢查。前端競態以模擬 DOM 驗證，本輪未執行 Edge E2E、真實 AI 供應商呼叫或圖片解碼。