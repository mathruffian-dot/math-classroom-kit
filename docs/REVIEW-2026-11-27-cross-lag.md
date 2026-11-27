# 審核任務：十字交乘拔河延遲與「伺服器回應格式不正確」（2026-11-27，分支 fix/cross-lag）

## 問題
正式站（Worker 1357152e）上課玩十字交乘紅藍拔河：學生送出、拿下一題延遲很久；學生退出、老師儲存或結束課程時跳出「伺服器回應格式不正確」（src/api.ts 回應不是 JSON），有時遊戲結束幾分鐘後才出現。

## 根因（本機量測）
- 主檔（SessionSplitStore 的 `main` piece）含 `state.lessons`：86 堂課程完整內容，約 6.5 MB。
- 每個 API 請求在 Durable Object 佇列內：`store.read()` 讀出並 JSON.parse 整份主檔，`read()` 再 JSON.stringify 一次算摘要；`store.write()` 又 stringify 一次比對。每 250ms 的推送 `broadcast()` 也整份讀一次。
- 本機 30 人模擬（scratchpad load.mjs：每人拿題→想 3–8 秒→送出）：拿題 p50 752ms／p90 1972ms，送出 p50 556ms，並出現 500「Network connection lost」（非 JSON → 畫面顯示格式錯誤）。正式站資料更多，更嚴重；老師的儲存／結束排在同一條佇列後面。
- 主檔也逼近 `writePiece` 的 8 MiB 上限。

## 修改
1. `worker/storage.ts`
   - 課程分開存：每堂課一份 `lesson:<id>` piece，主檔只留 `lessonIds`。舊格式（主檔含 lessons）照讀，下一次儲存時拆開。
   - 讀過的課程留在記憶體（`lessonCache`），深度凍結後同一個物件給每次請求用；寫入時同一個物件＝沒改，不 stringify；換了物件才比對摘要、有變才寫。只有這個 Durable Object 寫課程，所以記憶體就是最新。
   - `read()` 主檔摘要改用讀到的原始文字算（`readPieceText`），不再 stringify 一次。
   - 用量統計加上課程 piece。
2. `worker/index.ts`：推送兩次至少隔 1 秒（`BROADCAST_GAP`），全班一起作答時佇列不會被推送塞滿。

修改後同一模擬：拿題 p50 27ms／p90 32ms，送出 p50 28ms，沒有錯誤。tsc 通過、`node --test tests/*.test.mjs` 250/250。

## 請審核（請把「合併前必修（阻擋）」和「可記為已知限制」分開列）
- 凍結的課程物件：worker/ 裡有沒有任何路徑會「就地」修改 `state.lessons[...]`（或它底下的 slides、quiz、陣列 sort/push 等）而不是換新物件？有的話凍結會丟 TypeError → 503。請逐一列出檔案與行號。
- `write()` 交易失敗時記憶體快取與儲存是否一致；Durable Object 重啟、還原備份（/api/restore）、刪除課程、Supabase 模式（不經過 SessionSplitStore）、舊格式升級是否正確。
- 1 秒推送間隔會不會讓某些即時功能（搶答、IRS 公布、十字交乘結束畫面）出錯或明顯變慢。
- 其他會讓正式站壞掉的問題。

## 第 1 次審核後的修改（docs/CODEX-REVIEW-2026-11-27-cross-lag.md）
- 阻擋 2 摘要碰撞：換了物件就直接寫，不再靠摘要判斷「沒變」（只有同一個凍結物件才跳過）。
- 阻擋 3 推送積壓：計時、排隊、執行中共用 `broadcastBusy`；期間有變更記 `broadcastDirty`，做完再補推一次；間隔改 500ms（伺服器變快後推送很便宜，縮短 IRS／搶答延遲）。
- 阻擋 4 搶答：學生端「按過」改記「課堂 ID＋rounds.buzz」，跳過中間重設畫面也能按下一輪（src/main.ts `buzzRoundKey`）。
- 阻擋 1 回滾：不採用（記為已知限制）。新格式上線後若要回滾，只能回到含這次修改的版本；舊 Worker 讀不到課程。部署前已告知老師。
- 另外：伺服器變快後，瀏覽器測試裡「拿到題目 0.3 秒內送出」會被最短間隔擋下（429 太快了）。學生端遇到這個 429 會保持「判定中」，0.4 秒後自動再送一次（src/cross-live.ts submit）。cross-live.spec.ts 11/11 通過。

## 複審後的修改（docs/CODEX-REREVIEW-2026-11-27-cross-lag.md）
- 搶答：學生送出帶 `round`（rounds.buzz），伺服器輪次不同回 409，學生端靜靜刷新；舊畫面不帶 round 照舊。
- 429 重送：第二次送出前確認世代、路由、課堂、場次、題目都沒變，離開了就靜靜取消。
- 測試 cross-live.spec.ts 的 wrongOnce 改等「被接受（200）」的送出回應（第一次可能是 429 後自動重送）。
- 回滾（阻擋 1）：老師要求 15:10 前上線，記為已知限制——上線後若要回滾，只能回滾到含這次修改（能讀新格式）的版本；不能直接回滾到 6bd59941 以前的版本。另案：準備舊應用程式＋新儲存的救援版本並演練。
- 結果：tsc 通過、單元測試 250/250、cross-live 11/11、classroom-tools 通過；整班模擬（老師大板＋8 個 iPad 視窗＋25 個機器人、60 秒）拿題 p50 24ms、送出 p50 25ms、iPad 按送出到看到判定 p50 82ms，學生登出、結束對戰、收起、結束課堂都 200，沒有非 JSON 回應。
