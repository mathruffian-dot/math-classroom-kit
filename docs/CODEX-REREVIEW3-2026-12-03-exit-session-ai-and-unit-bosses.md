【阻擋（合併前必修）】

1. **舊版遷移回歸測試會讓 CI 失敗。** 測試執行時用 `git show d2e2618:…` 讀取兩份舊教材。GitHub Actions 的 `actions/checkout@v4` 預設只抓觸發工作流程的提交，因此 `npm run check` 到這個測試時會因缺少 `d2e2618` 而失敗。修法是將該版已組裝的教材存為 `tests/fixtures/` 的固定測試資料，保留舊目錄雜湊、移除 `a-exit` 與保護教師編輯的斷言，再以淺層 checkout 驗證。 [tests/backend.test.mjs:3788](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3788>) · [check.yml:15](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/.github/workflows/check.yml:15>) · [Checkout v4 官方說明](https://github.com/actions/checkout/tree/v4#checkout-v4)

【建議／另案處理】

- **原四項的核心行為均通過指定案例。** 兩版舊目錄各 86 份教材的雜湊配對全數命中，未編輯且有更新的教材可升級，教師改過標題的舊教材獲得保留。以學生作答 API 送入帶區碼及連字號的合成市話，確認單題與全堂摘要均排除該值與只出現一次的原值。預覽憑證通過正常送出、缺少或偽造憑證、跨任務使用的檢查。模擬 DOM 確認跨分頁翻題與本機翻頁回退都會關閉舊分析視窗並重畫，晚到的回應會被丟棄，截斷提示也有顯示。
- **空場次的回傳狀態可與修正紀錄對齊。** 空場次帶偽造憑證及 `confirmedTexts` 時，會先回 `200` 的無作答提示，供應商呼叫與額度消耗均為零。若要落實第 8 節所記載的「一律回 `400`」，可把確認資料的驗證移到空資料分支之前並補測。 [worker/app.ts:3659](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3659>)
- 本輪採唯讀方式完成 TypeScript 檢查、記憶體內教材重建、指定 API 回歸及模擬 DOM 驗證。GitHub Actions、Edge E2E 與真實 AI 供應商均未執行。