【阻擋（合併前必修）】

無

【建議／另案處理】

- **第三輪的淺層 CI 阻擋已解除。** 回歸測試直接讀取固定 fixture，執行時已移除對 `git show d2e2618` 的依賴。唯讀重跑確認，fixture 的雜湊符合 Worker 的舊版配對，未修改的舊課程會升級並移除 `a-exit`，教師改過的同版課程則會保留。 [測試第 3789 行](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3789>) · [舊版 fixture](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/fixtures/legacy-g8-1-1a-d2e2618.json>)
- **空場次的回應符合第 9 節。** Worker 在無作答的 `200` 回應之前檢查確認資料。空場次帶 `confirmedTexts` 時，會因缺少合格樣本而回 `400`。以模擬供應商補驗，缺少或偽造 `confirmToken` 均回 `400`，供應商呼叫為零且額度未變，正常空場次仍回 `200`。 [Worker 第 3659 行](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/worker/app.ts:3659>) · [測試第 3843 行](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/tests/backend.test.mjs:3843>) · [審核紀錄第 9 節](<C:/Users/User/我的雲端硬碟/2026數學課/math-classroom-kit/docs/REVIEW-2026-12-03-exit-session-ai-and-unit-bosses.md:113>)
- **驗證範圍。** 本輪在記憶體內重建教材並執行指定後端測試，未修改檔案，未實跑 GitHub Actions 淺層 checkout。fixture 與 `worker/legacy-catalog-hashes.ts` 目前仍是未追蹤檔，提交時須一併納入。