## 結論

**no blocker，可以合併。** 本次審核限於 `feat/semester-g8-g9` 的當頁 IRS 收件修改。公布結果後，新作答在判分和寫入前收到 409。已保存的相同 `submissionId` 仍可重送並取得原紀錄。教師隱藏結果後，活動仍開放且未逾時才會恢復收件。公布與收件走同一個 Durable Object 佇列，以伺服器處理順序為準。 [作答處理](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/worker/app.ts:2297>) · [請求佇列](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/worker/index.ts:83>)

一般 IRS、畫布、拍照的正式送出、自訂 HTML 與離線補送都受同一個 `/answers` 檢查。照片上傳與 OCR 是前置步驟。補救練習與原題重做須由教師另行派發，結果會另存為練習紀錄並納入學習紀錄。魔王戰、PK、步驟格鬥與十字交乘對戰各以自己的場次狀態控制作答。未發現其他會新增當頁 IRS 作答的入口。 [補救練習收件](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/worker/app.ts:2366>) · [學習紀錄](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/worker/homework.ts:118>) · [測驗與對戰入口](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/worker/app.ts:2480>)

## 阻擋

無。

## 應修

1. **學生畫面應跟著公布狀態停止收件。** 活動仍開放且未逾時時，學生即使已看到結果，仍可修改、送出或開始拍照與 OCR。409 的浮出提示會顯示正確的拒收原因，直接送出的表單卻可能留在「正在儲存…」。應在收到 `resultsVisible` 時停用送出與拍照入口，持續顯示「已公布結果，這一題停止收件」，並在競態收到 409 時清掉儲存中的提示。 [作答表單](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/src/main.ts:724>) · [送出與錯誤處理](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/src/main.ts:3036>)

## 建議

2. **用第二位學生補齊後端回歸案例。** 新測試已抓得到公布期間新 ID 被拒、隱藏後恢復收件的回歸，既有數值題測試也已覆蓋公布後重送。建議再以未作答的學生覆蓋交接單描述的首次送出，斷言 409 的訊息與教師端收件數，確認拒收時沒有寫入。 [新增測試](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/tests/backend.test.mjs:90>) · [既有重送測試](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/tests/backend.test.mjs:831>)
3. **補獨立學生瀏覽器情境，並讓暖身測試等收件完成。** 既有 `classroom` 先收件再公布，`api` 在結束課堂後才測拒收，兩者都未驗證「活動仍開放但已公布」的學生流程。`warmup` 第二段在最後一次點送出後立即公布，有機會先鎖住仍在傳送的作答。建議等教師端收件數達預期再公布，並補測未作答學生看到停收提示、隱藏結果後可再次送出的流程。 [課堂](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/tests/e2e/classroom.spec.ts:136>) · [API](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/tests/e2e/api.spec.ts:113>) · [暖身](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/tests/e2e/warmup.spec.ts:93>)

本次唯讀審查已重跑 `tsc --noEmit` 並通過。後端與 Playwright 套件會產生暫存或測試輸出，本次以原始碼審查為主，未重跑這兩組測試。224 項通過是交接單的既有紀錄。 [審核交接](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-semester/docs/REVIEW-2026-11-26-results-lock.md:12>)