# 審核交接：數學科取消出場券短答、全堂 AI 整理全班迷思、目錄自動同步與 20 單元專屬魔王圖文

日期：2026-12-03

## 1. 使用者需求摘要

1. **已部署線上環境仍看到「暖身」頁**：追查原因並確保老師免重登即可取得最新目錄（已開啟的舊課堂快照仍保留當時版本，新開課立即生效）。
2. **數學科取消「出場券／用自己的話說（`short`）」打字活動**：課堂時間不足以讓學生逐字輸入長說明；但平台引擎仍需保留 `short` 題型與單頁分析能力，供其他科目使用。
3. **改由整堂作答整理全班迷思**：老師可於課堂互動面板按「AI 整理全班迷思」，彙整該堂課所有選擇題（`single`/`multiple`）、數值題（`numeric`）、已授權手寫／拍照題（`canvas`）、操作題（`manipulate`）與課堂測驗（`quizRuns`）的去識別化作答與答錯分布，不再依賴學生打字出場券。
4. **魔王戰每個單元換專屬名字與專屬圖檔（以 Codex CLI `$imagegen` 繪製）**：原本八年級全部共用 2-2 根號三魔王、九年級全部共用 1-4 相似形三魔王，改為全站 20 個魔王戰單元各有 3 隻專屬命名的魔王與對應去背 WebP 圖檔，並順手修正冒險地圖標題 `3-2 3-2` 單元編號重複顯示問題。

## 2. 主要修改範圍

### 後端與 API
- `worker/app.ts`
  - `syncCatalog(state)` 改為回傳 `boolean`（是否有實際變更）；在 `GET /api/dashboard` 針對教師帳號自動呼叫 `if (user.id === TEACHER_ID && syncCatalog(state)) await store.write(state);`，避免已持有效 Cookie 的老師停留在部署前的舊課程目錄。
  - `POST /api/ai` 新增 `task: 'session-summary'`（純文字回傳，非 JSON），僅限擁有該課堂之教師呼叫（學生與非課堂擁有者回 403）：
    - 嚴格跳過 `activity.sensitive === true` 活動；
    - 嚴格跳過未授權（`!activity.aiAllowed`）的 `canvas` / `short` 自由文本活動，且跳過判斷在累加 `totalAnswers` 之前完成；
    - `numeric` 拍照題僅在 `activity.aiAllowed` 時讀取 `work`/`text`，否則只用系統已判讀的 `grades[id].finals`；
    - 彙整選擇題選項統計、數值題高頻錯答（經 `redact` 去識別化且截斷）、已授權手寫題匿名樣本（不含座號／帳號／PII）與課堂測驗高錯誤率題目（排除電腦座號 `0`）；
    - 無作答時回友善提示；未設定 AI 金鑰時回明確標示「【規則示範分析，未呼叫 AI】」的統計摘要。
  - `task: 'response-summary'` 同步支援選擇題 `optionCounts` 與已授權 `canvas` 匿名摘要，並維持 `sensitive || !aiAllowed` 回 403。
- `worker/ai.ts`：`LESSON_SYSTEM` 提示補上數學科不安排 `short` 打字出場券規則。
- `worker/validation.ts`：**刻意不封鎖 `short`**，確保非數學科目教材可繼續使用 `short` 與單頁「用自己的話說」分析。

### 前端介面
- `src/main.ts`
  - 單題按鈕改為「AI 整理本題迷思」，在 `!screen && a.aiAllowed && ['short', 'numeric', 'canvas', 'single', 'multiple'].includes(a.type)` 時顯示。
  - `.room-options` 新增全堂按鈕「AI 整理全班迷思」（`data-action="summarize-session"`、`data-testid="summarize-session"`），大屏模式不顯示；`analyze()` 支援 `'session-summary'` 並以 `routeVersion` 與 `owner` 防呆避免切頁後舊回應覆蓋畫面。
- `src/raid-ui.ts`
  - `BOSSES` 由原本 `default` / `g9` 兩組擴充為全站 20 個單元獨立設定（`g8-1-1`～`g8-5` 共 12 單元、`g9-1-1`～`g9-3-2` 共 8 單元，保留 `g8-2-2` 沿用 `/raid`、`g9-1-4` 沿用 `/raid/g9`，其餘 18 單元各對應 `/raid/<unit>`）。
  - 新增 `bossUnitKey(lessonId)`（精準匹配或去掉末尾堂次字母，未知單元回退至 `g8-2-2`／`g9-1-4`）。
  - `raidMapHtml()` 修正 `headTitle`：若 `map.title` 已以 `map.section` 開頭則不再重複前綴。

### 教材、作業、建置驗證與美術管線
- `content/lessons/*.json`（77 檔）與 `scripts/lessons-src/g*.mjs`（20 檔）：移除全部 77 頁數學科 `phase === '出場券' && activity.type === 'short'` 投影片（保留 2 頁 `multiple` 自檢、1 頁 `canvas` 尺規作圖出場券、2 頁課中 `short` 思考題）。
- `content/homework/*.json`（66 檔）與 `scripts/homework-src/*.py`（18 檔）：同步清理 `links.activities` 中指向已移除出場券頁的 66 個懸空連結。
- `scripts/build-lessons.mjs`：新增數學科專屬驗證規則，阻擋數學科教材包含短答出場券／「用自己的話說」頁面；重產 `content/catalog.generated.json`。
- `public/raid/<unit>/boss-{easy,normal,hard}.webp`（18 個新單元 × 3 = 54 張去背 640px RGBA WebP，連同原 6 張共 60 張）與 `scripts/raid-art/{units.json,to-webp.py,generate-units.mjs,PROMPT-*.md}`：全數使用 Codex CLI 內建 `$imagegen` 生成、驗證透明 Alpha 與角落透明度，並逐一拼圖檢視（發現並重繪 `g9-1-3/boss-easy.webp` 誤繼承根號皇冠問題）。
- 文件更新：`AGENTS.md`、`docs/AUTHORING.md`、`docs/ARCHITECTURE.md`。

### 測試更新
- `tests/content.test.mjs`：檢查數學科目錄不含短答出場券，並修正「哪一個不一樣」檢查條件。
- `tests/backend.test.mjs`：新增 `session-summary` 完整測試（權限、空作答、mock 模式、live fetch payload 驗證敏感與未授權手寫排除、無 PII、dashboard 自動同步目錄），驗證非數學科 `short` 仍正常運作，並更新大備份還原測試改用 `canvas`。
- `tests/raid-art.test.mjs`：驗證全部 20 個 `content/raids/*.json` 皆對應不重複的專屬魔王名字與圖檔、60 張 WebP 皆存在且有效、標題無重複前綴。
- `tests/e2e/classroom-tools.spec.ts`：新增點擊 `summarize-session` 驗證彈窗顯示規則彙整。
- `tests/e2e/quiz-figures-g9-3-1.spec.ts`：由已移除之 `a-exit`/`b-exit` 改驗 `a-error`/`b-error` 幾何附圖頁。
- `tests/e2e/raid.spec.ts`：新增 `3-2 十字交乘法` 單元魔王地圖 E2E（驗證專屬名稱、3 張圖 `naturalWidth > 200`、標題無重複 `3-2 3-2`）。

## 3. 已驗證項目

- `npm run check`（`npm run lessons` + `tsc --noEmit` + `node --test tests/*.test.mjs` + `vite build`）：
  - `86 份課程通過驗證，0 份錯誤，20 則提醒`（含 76 份回家作業）
  - `node --test`：**254／254 通過，0 失敗，0 略過**
  - `vite build`：成功
- Edge Playwright E2E（`$env:PW_CHANNEL = "msedge"`）：
  - `api.spec.ts`、`quiz-figures-g9-3-1.spec.ts`、`classroom.spec.ts`（含全部 86 課大屏／iPad／手機一屏驗證）：**全數通過**
  - `classroom-tools.spec.ts`、`raid.spec.ts`（含 `3-2` 單元魔王地圖實拍驗證）：**3／3 通過**
- 視覺品檢：拼接八、九年級全部 60 隻魔王圖於深紫底總覽表逐張檢查，確認透明去背乾淨、無殘留文字與符號，並重繪修正 `g9-1-3/boss-easy.webp`；實拍 `artifacts/screenshots/raid-map-g8-3-2.png` 確認實機渲染正常。

## 4. 未驗證／已知事項

- 尚未執行全量其餘未受影響之 E2E 檔案（如 `homework.spec.ts`、`duel.spec.ts`、`cross.spec.ts`、`pk-lobby.spec.ts`）。
- 尚未進行線上實際 AI 金鑰（外部 LLM API）端到端呼叫測試（以單元測試攔截 `fetch` 驗證實際送出之 prompt payload 與隱私過濾規則）。
- 本機未 `git push` 或 `npm run deploy`，需待老師確認後再推送部署。

## 6. Codex 初審意見回覆與修正紀錄（2026-12-03）

初審報告見 `docs/CODEX-REVIEW-2026-12-03-exit-session-ai-and-unit-bosses.md`，共列 7 項阻擋項與 2 項建議，已**全數採納並修正**：

1. **阻擋 1（儀表板 `syncCatalog` 覆寫自訂或剛還原教材）**：
   - 修正 `worker/app.ts`：`syncCatalog()` 改為「若同 ID 課程已存在，僅於 `state.catalog[id]` 原已登記為目錄課程且屬預設教師時更新」；並在 `PUT /api/lessons/:id` 與 `restoreBackup()` 寫入課程時移除 `catalog[id]` 標記，確保教師自訂與剛還原課程絕不被自動覆寫。已於 `tests/backend.test.mjs` 補測試。
2. **阻擋 2（全堂摘要未授權拍照題 `finals` 外流與授權規格一致化）**：
   - 修正 `worker/app.ts`：`numeric` 拍照題在 `!a.aiAllowed` 時完全不讀 `work`/`text`/`finals`（僅計入對錯人數）；一般數值題在 `!a.aiAllowed` 時經 `safeMathToken()` 僅保留純數學算式／數值（排除中文或 2 字以上英文自由文字）。
   - 同步更新 `docs/SECURITY.md` 明文定義 `response-summary` 與 `session-summary` 之授權與匿名聚合界線。
3. **阻擋 3（`response-summary` 原始照片欄位外流與去識別強化）**：
   - 修正 `worker/app.ts`：新增共用白名單建構函式 `whitelistCanvasEntry()`，`response-summary` 與 `session-summary` 絕不送出原始物件（`imageId`、`ocr`、`strokes` 徹底隔離）；強化 `redact()` 遮罩信箱、手機、身分證、學號／座號／姓名／班級字樣。
4. **阻擋 4（重開單元總測驗合併不同題目）**：
   - 修正 `worker/app.ts`：`quizMap` 改以 `${run.mode}:${run.unit ? 'unit' : 'lesson'}:${slot.id}:${contentHash(stem + '\0' + options)}` 為鍵，重開總測驗同題位抽到不同題幹時不再合併。
5. **阻擋 5（全堂摘要輸入總大小無上限且扣額度後才檢查）**：
   - 修正 `worker/app.ts`：設定 `SESSION_SUMMARY_BUDGET_BYTES = 36_000`（UTF-8 位元組），優先保留全體統計並在剩餘預算內輪詢抽樣手寫／短答（截斷時標記 `samplesTruncated: true`），且將 `contentSize <= 8_000_000` 移至扣除每日 `aiUsage` 與 `store.write` 之前。
6. **阻擋 6（AI 視窗關閉／換頁／同課切題競態與焦點還原）**：
   - 修正 `src/main.ts`：引入遞增 `aiModalToken` 綁定目前開啟的 AI 對話框、`routeVersion`、`owner`、`sessionId`（單題再綁 `activityId`），關閉視窗或換頁時即作廢在途請求並主動關閉 AI 對話框；回應到達時原地更新同一個對話框內容，保留原本鍵盤焦點還原目標且不重開已關閉視窗。
7. **阻擋 7（數學短答出場券建置檢查可能漏網）**：
   - 新增共用規則模組 `scripts/lesson-rules.mjs`（`isForbiddenMathShortExit`），統一正規化空白並涵蓋 `phase`、`eyebrow`、`title`，由 `scripts/build-lessons.mjs` 與 `tests/content.test.mjs` 共用，並補齊空白繞過、標題寫法、普通課中數學 `short` 與非數學出場券等正反例測試。
8. **建議項目同步採納**：
   - `tests/backend.test.mjs` 補齊全部 7 項修正之 JSON payload 解析與邊界測試（含全被排除時回報「目前沒有可供 AI 分析的作答」）。
   - `tests/raid-art.test.mjs` 改為逐一比對 `scripts/raid-art/units.json` 20 個單元的實際名稱、路徑與無重複標題；`scripts/raid-art/generate-units.mjs` 加上 `--concurrency` 合法正整數（1–8）檢查。

## 7. Codex 複審（Round 1 → Round 2）精細修正紀錄（2026-12-03）

複審報告見 `docs/CODEX-REREVIEW-2026-12-03-exit-session-ai-and-unit-bosses.md`，針對 7 項邊界情況與 2 項建議全數完成收斂：

1. **舊版升級遷移防覆寫（`worker/legacy-catalog-hashes.ts` + `worker/app.ts`）**：新增 `state.catalogLessonHash` 記錄同步當下正規化課程雜湊，並從已部署歷史提交（`27612c5`、`d2e2618`）建立 `LEGACY_CATALOG_LESSON_HASHES`。`syncCatalog` 僅在「現存課程雜湊完全符合 `catalogLessonHash[id]` 或 `LEGACY_CATALOG_LESSON_HASHES[id]`」時才允許自動更新；舊版殘留 `catalog` 標記但曾被教師編輯／還原的課程一律保留不覆寫。
2. **未授權數值題零個資外流與純數學限制一致化（`worker/app.ts` + `docs/SECURITY.md`）**：未授權（`!aiAllowed`）數值題完全不送 `topWrong`（僅送題級 `submitted`/`correct`/`wrong`）；已授權數值題與 `response-summary` 數值題統一走 `safeMathToken()`，除排除中文與連續英文字母外，並禁止 7 位以上連續數字（防電話／學號）。
3. **自由文字送出前教師檢視確認機制（`worker/app.ts` + `src/main.ts` + `docs/SECURITY.md`）**：線上模式（已設 AI 金鑰）下，預設絕不未經確認即外傳學生手寫／短答自由文字——`session-summary` 預設只送純匿名統計；呼叫 `preview: true` 或單題 `response-summary`（`canvas`/`short`/`photoWork`）時先回 `mode: 'confirm'` 預覽清單（0 額度消耗、0 供應商呼叫），前端呈現可編輯文字框讓教師確認並刪除未標註姓名後，再選擇「僅用匿名統計分析」或「確認已去個資，送交 AI 分析」（`confirmedTexts`）。
4. **同題幹同選項異圖／異解分離（`worker/app.ts`）**：測驗彙整鍵涵蓋 `JSON.stringify({ s: stem, o: options, a: answer, f: figure || '' })` 雜湊，異圖或異解題不再合併。
5. **全份 `session-summary` 總預算 36,000 UTF-8 位元組硬上限（`worker/app.ts`）**：先截短基礎欄位並逐筆檢查整體 `payload` 序列化位元組，基礎統計本身與教師確認樣本合計嚴格 `<= 36,000` bytes（超限即設 `samplesTruncated: true`），再於扣額度前通過 `contentSize` 檢核。
6. **同堂翻頁同步關閉單題 AI 分析視窗（`src/main.ts`）**：新增 `closeStaleSingleAiModal()`，於本機 `teacherMoveSlide()` 及伺服器推送 `applyView()` 偵測到 `changedSlide` 時立即關閉並作廢單題 `response-summary` 視窗，避免另一分頁翻頁時卡在「正在分析…」。
7. **數學短答出場券規則補齊（`scripts/lesson-rules.mjs` + `tests/content.test.mjs`）**：補上 `phase.includes('用自己的話')` 以及 `activity.prompt` 檢查，並保留普通課中數學 `short` 與非數學出場券正例。
8. **兩項建議同步落地**：`tests/backend.test.mjs` 補跨教師 `403` 且 `fetchCalls === 0` 測試；`tests/raid-art.test.mjs` 改為直接比對 `units.json` 預期標題 `${expected.title}：魔王戰`。

## 8. Codex 第二輪複審（Round 2 → Round 3）最終修正紀錄（2026-12-03）

複審報告見 `docs/CODEX-REREVIEW2-2026-12-03-exit-session-ai-and-unit-bosses.md`，針對 4 項阻擋項與截斷提示建議全數完成修正：

1. **排除 `updatedAt` 讓未修改舊版目錄 100% 命中並自動升級（`worker/app.ts` + `worker/legacy-catalog-hashes.ts`）**：新增 `lessonContentHash()` 排除 `ownerId` 與 `updatedAt`，重建 `LEGACY_CATALOG_LESSON_HASHES` 儲存 `{ catalogHash, lessonHash }` 同版配對；`syncCatalog` 比對同版配對，實測 `d2e2618` 舊版 `g8-1-1a`（帶舊時間戳且無 `catalogLessonHash`）開啟儀表板即成功自動升級並移除 `a-exit`，而舊版已編輯或還原課程維持受保護不覆寫。
2. **數值題帶連字號電話／識別碼排除與低頻單人原值抑制（`worker/app.ts` + `docs/SECURITY.md`）**：`safeMathToken()` 改以 `s.replace(/\D/g, '').length >= 7` 封鎖任何帶分隔符或區碼之 7 位以上電話／學號（`redact()` 亦補市話樣式），且 `response-summary` 與 `session-summary` 兩條數值路徑皆僅保留 `count >= 2` 之共同錯答模式，徹底抑制單人低頻原值。
3. **後端強制驗證短效 HMAC 預覽確認憑證（`worker/app.ts` + `src/main.ts` + `docs/SECURITY.md`）**：`mode: 'confirm'` 預覽回應由伺服器以 `state.secret` 核發 15 分鐘短效 `confirmToken`（綁定教師、場次、任務類型與單題活動 ID）；送出 `confirmedTexts` 時於扣額度與呼叫 AI 前強制驗簽，並要求該場次／題目確實存在合格的已授權自由文字樣本，未預覽或偽造憑證一律回 `400` 且 0 額度消耗、0 供應商呼叫。
4. **另一教師分頁翻頁關窗後立即重畫＋本機翻頁失敗回退關窗＋截斷標示（`src/main.ts`）**：`applyViewNow()` 在 `closeStaleSingleAiModal()` 後重新計算 `stillBusy`，確保關掉過期單題 AI 視窗後立刻重畫到新頁；本機翻頁失敗回退（`rollbackSlide`）亦同步呼叫 `closeStaleSingleAiModal()`；AI 回應含 `truncated: true` 時於視窗顯示「資料已依上限截斷」標記。

## 9. Codex 第三輪複審（Round 3 → Final）收尾修正（2026-12-03）

1. **移除測試對 `git show d2e2618` 的依賴，改用靜態 fixture（`tests/fixtures/legacy-g8-1-1a-d2e2618.json` + `tests/backend.test.mjs`）**：避免 GitHub Actions `actions/checkout@v4` 淺層複製時找不到歷史 commit 導致 CI 失敗。
2. **空場次亦先驗證 `confirmedTexts`／`confirmToken`（`worker/app.ts` + `tests/backend.test.mjs`）**：將 `hasConfirmed` 驗簽移至空場次提早返回之前，對齊第 8 節「一律回 `400`」規格並補測。


1. `worker/app.ts` 中 `GET /api/dashboard` 呼叫 `syncCatalog(state)` 的時機、寫入條件與既有資料／還原備份的互動安全性（會不會意外覆蓋教師自編課程或造成不必要寫入）。
2. `worker/app.ts` `session-summary` 的權限檢查、敏感題／未授權 `canvas`／`short`／`numeric.photoWork` 過濾、PII 去識別化、以及大課堂作答量下的 payload 上限控制與邊界情況。
3. `src/main.ts` 全堂 AI 整理按鈕與 `analyze()` 的競態條件、錯誤處理與大屏隱藏邏輯。
4. `src/raid-ui.ts` `bossUnitKey()` 與 20 個單元對應是否涵蓋所有 `content/raids/*.json`，以及 `raidMapHtml()` 去重邏輯有無邊界漏洞（例如 `section` 為 `"5"` 與 `"5 統計資料處理：魔王戰"`）。
5. 數學科移除 77 頁短答出場券與 66 處作業連結清理是否有一致性疏漏，以及非數學科 `short` 支援是否真正保留完整。
