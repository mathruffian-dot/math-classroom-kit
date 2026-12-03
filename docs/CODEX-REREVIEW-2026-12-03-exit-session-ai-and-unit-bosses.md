【阻擋（合併前必修）】

1. **升級後仍可能覆寫舊版已編輯或還原的教材。** 舊版儲存和還原都會留下原本的 `catalog` 標記。新版只要看到標記，就會在目錄更新時覆寫該教材。以記憶體中的舊版資料狀態確認，開啟儀表板後自訂標題被覆寫。遷移時應比對已知舊版目錄內容，只自動更新可確認未經修改的教材，並保留來源有疑義的版本。 [worker/app.ts:835](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:835>)

2. **未授權數值題仍會送出僅一人填寫的原始數值。** 未授權照片的 `work`、`text`、`finals` 已排除，但鍵入的錯答仍按原值送出，出現一次也會列入。數字格式無法排除電話或學號等資料。未授權題應只送題級對錯計數，並將安全文件寫明的純數學限制套用到所有對外傳送的數值錯答。 [worker/app.ts:3425](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3425>) · [docs/SECURITY.md:28](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/SECURITY.md:28>)

3. **兩種摘要仍可能直接送出可識別的自由文字。** 白名單已移除 `imageId` 和原始 `ocr` 物件，但逐筆 `text`、`work`、`transcript` 和 `feedback` 只經過樣式遮罩，無法可靠辨識未標註的姓名。應預設只送匿名統計，或先顯示實際將送出的文字，讓教師刪除個資後確認。 [worker/app.ts:3248](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3248>) · [worker/app.ts:3267](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3267>)

4. **同題幹、同選項的不同圖題仍會合併。** 彙整鍵未納入附圖或正解。合成測試中，兩道附圖及正解不同的題目被合成一筆，兩份作答都歸到第一題。應採用涵蓋附圖及正解的題目版本識別，或按測驗場次分開彙整。 [worker/app.ts:3509](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3509>)

5. **36,000 位元組預算只限制抽樣，基礎摘要仍可超限。** 合成測試只含選擇題，假供應商就收到 42,110 位元組的使用者訊息。應先限制題幹、選項及其他基礎欄位，再依剩餘預算取樣，並在扣額度前檢查最終序列化大小。 [worker/app.ts:3542](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3542>) · [worker/app.ts:3752](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3752>)

6. **同堂翻頁時，單題分析視窗仍可能卡在載入中。** 換路由會關閉視窗，但同堂換題只在回應抵達時檢查活動 ID。若另一個教師分頁已翻題，回應會被丟棄，原視窗仍顯示「正在分析…」。應在本機翻頁及收到伺服器換頁時，同步關閉並作廢單題分析視窗。 [src/main.ts:3127](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3127>) · [src/main.ts:3587](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:3587>) · [src/main.ts:4624](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/src/main.ts:4624>)

7. **建置仍會放行部分數學短答出場券。** 原報告的空白及標題案例已補上。本輪確認，「用自己的話說」若只寫在 `phase`，或只出現在結尾檢核的 `activity.prompt`，規則仍會放行。應補齊這兩個判斷，並保留一般課中短答與非數學出場券的通過案例。 [scripts/lesson-rules.mjs:8](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/scripts/lesson-rules.mjs:8>) · [tests/content.test.mjs:120](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/content.test.mjs:120>)

【建議／另案處理】

- **摘要測試已補上多數邊界。** 假供應商測試涵蓋敏感題、未授權短答、照片 `finals`、不同題幹和大量手寫作答，也驗證了全部排除時的提示。建議另加跨教師課堂的 `403` 測試，並確認拒絕時沒有呼叫供應商。 [tests/backend.test.mjs:3773](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3773>)

- **魔王測試已核對各單元的名稱和路徑。** 本輪另確認 20 個題庫的標題與設定相符，`--concurrency 0` 以狀態碼 `2` 拒絕。建議讓回歸測試直接比對 `units.json` 的預期標題。現有測試以題庫自己的標題當期望值，仍可能放過標題誤植。 [tests/raid-art.test.mjs:43](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/raid-art.test.mjs:43>) · [scripts/raid-art/generate-units.mjs:11](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/scripts/raid-art/generate-units.mjs:11>)

- **驗證範圍。** TypeScript 與 4 項相關回歸測試通過。測試以記憶體載入，工作區檔案未修改。60 張 WebP 已核對檔頭。本輪未重跑 Edge E2E、實際 AI 供應商呼叫、圖片解碼或產圖流程。