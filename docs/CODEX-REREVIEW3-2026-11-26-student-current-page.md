# Codex 複審（第 3 次，老師加審 1 輪）：學生端只收到已翻到的頁（2026-11-27）

模型 gpt-6.2-sol、reasoning high、唯讀。只審 c9336ed 中第 2 次複審後的修改。

### 1. 阻擋（合併前必修）

無

### 2. 應修（不擋合併，可列入已知限制）

1. **測驗收起或課堂結束後，舊的交卷確認沒有一致的失效處理。** 學生開著確認框時，老師若收起測驗，點「確定交卷」只會關框，沒有提示。若老師結束整堂課，學生收到等待室狀態後 `view` 會變成 `null`，點確認會在 `closeModal()` 前返回，對話框仍蓋在等待室上。建議讓確認動作在通用 `view` 檢查前處理，先關框，再依狀態提示「測驗已結束」或「測驗已更換」。單純到時或網路延遲時，Worker 仍會核對場次與截止狀態，拒絕失效的交卷。 [src/main.ts:2755](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2755>)、[src/main.ts:3498](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3498>)、[src/main.ts:3726](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:3726>)、[worker/app.ts:2555](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/worker/app.ts:2555>)

2. **作業頁載入期間，關閉對話框仍可能補畫舊課堂。** 若課堂有待補畫的更新，學生開著對話框切到同分頁的作業連結，作業請求回來前 `#app` 仍可能帶著 `student-room`。此時關框會重建舊課堂及白板。作業頁載入完成後會換成 `hw-student`，屆時關框不會補畫。建議進入作業路由時就清掉課堂的待補畫狀態並關閉課堂對話框。 [src/main.ts:159](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:159>)、[src/main.ts:2968](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:2968>)、[src/homework.ts:546](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/homework.ts:546>)

### 3. 建議

- 可將 `assetEpoch` 與 `preloaded` 放在同一處，讓初始化順序更容易核對。現有呼叫都在 `preloaded` 初始化後執行，沒有宣告順序問題。 [src/main.ts:467](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:467>)、[src/main.ts:1222](<C:/Users/User/我的雲端硬碟/2026數學課/_wt/mck-current-page/src/main.ts:1222>)
- 本次唯讀審核以 `c9336ed` 為準。記憶體內的 API 測試確認，含 `--` 的教材與課堂快照都能還原，一般教材儲存仍回 `400`。交卷確認的分支已用記憶體內測試核對，作業頁的切換時序以讀碼判定。

本次第 3 次複審未發現阻擋級問題。
