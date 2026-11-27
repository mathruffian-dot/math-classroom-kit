# 審核交接：公布結果後停止收件（2026-11-26）

## 需求

多個單元的 Codex 複審都指出：老師按「公布結果」後，正解與解析已送到學生端，但還沒作答的學生仍可第一次送出並計分（照抄就得分）。

## 修改

- `worker/app.ts` 學生作答 `POST /api/sessions/:id/answers`：在原有「活動開放、時間未到、最多 20 次」檢查之後，加上 `session.resultsVisible` 時拒收（409「已公布結果，這一題停止收件」）。老師收回公布（results=false）即可重新開放。已送出的作答與相同 submissionId 的重送（冪等）不受影響，因為那段判斷在前面。
- `tests/backend.test.mjs`：公布後新的 submissionId 回 409；收回公布後 200。

## 驗證

`tsc --noEmit` 通過；`node --test tests/*.test.mjs` 224/224（含 backend 114）。

## 要審的地方

- 是否有其他作答入口（補救練習 practice、原題重做 original、拍照作答、魔王戰、PK）也該一併處理，或刻意不該處理。
- 前端學生畫面在 409 時的提示是否合理（沿用既有的錯誤顯示）。
- e2e 是否有在公布後才作答的流程。
