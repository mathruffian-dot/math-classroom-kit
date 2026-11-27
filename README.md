# 數感課堂 Math Classroom Kit

**國中數學的觸控互動課堂。** 教師大屏授課、學生 iPad／手機作答，一個畫面就能完成所有操作。

- **可操作的數學圖**：拖拉滑桿、拖曳點、點擊切換，步驟揭示時目前步驟會發光、其他部分反暗。
- **每頁一題 IRS**：單選、多選、量尺、短答、數值（可一次出 3 題換數字題、檢查最簡根式）、操作題、手寫畫布。
- **手寫與拍照作答**：學生在畫布寫、或寫在紙上拍照，再用筆加註。
- **依評量規準 AI 批改**：
  - 第 1 層（預設開啟）：只判斷對錯。
  - 第 2 層：逐項給分並加紅筆批註。
  - 兩層都可平行批改、多次投票、轉寫手寫內容，信心不足的作答會提醒教師覆核。
- **數學排版**：根號、分數、指數以 KaTeX 排成課本樣式；學生輸入的答案也會即時顯示成數學式。
- **課本截圖**：例題與隨堂可附上課本截圖（只截重點），只提供給已登入的師生。
- **數感練功坊**：老師從會考／模擬考題庫篩選、組卷、派卷，學生作答、交卷自動批改、看詳解，老師看成績與逐題答對率。資料存 Cloudflare D1，見 [docs/PRACTICE.md](docs/PRACTICE.md)。

本專案從 [health-classroom-kit](https://github.com/mathruffian-dot/health-classroom-kit) 延伸而來，沿用它的安全設計：同網域 API、Durable Object 序列化、學生資料不外流。

## 五分鐘開始（本機）

需要 Node.js 22.12+。

```sh
npm ci
npm run dev
```

打開 http://127.0.0.1:8787：

| 角色 | 登入方式 |
| ---- | -------- |
| 教師 | 帳號 `teacher`，密碼 `11235813`（本機示範） |
| 學生 | 班級 `DEMO801`、座號 `1`–`40`；識別碼預設停用，班級頁開啟後用 `DEMO01`–`DEMO40` |

請用不同瀏覽器或無痕視窗分別扮演教師與學生。

## 正式部署（Cloudflare，免 Supabase）

1. 登入 Cloudflare：

   ```sh
   npx wrangler login
   ```

2. 設定教師帳號（填你的 Cloudflare 帳號信箱）：

   ```sh
   npx wrangler secret put TEACHER_ACCOUNT --env production
   ```

3. 部署：

   ```sh
   npm run deploy
   ```

4. 用「帳號＝你的 Cloudflare 信箱、密碼＝11235813」登入。**第一次登入後立刻修改密碼**（設定 → 教師密碼）。

5. 在「設定 → AI 批改」輸入 API key。預設為 OpenAI `gpt-6-luna`，也可改用 Gemini、Claude 或其他 OpenAI 相容 API。

**資料存放位置**：課堂資料與 API key 存在 Cloudflare Durable Object；練功坊（題庫、考卷、派卷、作答）存在 Cloudflare D1，題目圖存在 R2（上線前要先建 D1、匯入題庫，見 [docs/PRACTICE.md](docs/PRACTICE.md)〈上線前步驟〉）；作答照片與回家作業照片存在 Cloudflare R2（2026-11-24 起，之前的照片仍在 Durable Object，照樣讀得到）。詳見 [部署指南](docs/DEPLOYMENT.md)，含免費額度與費用估算。

## 教材怎麼做

**正式教材由 agent 在專案裡製作與修改：**

1. 依 [docs/AUTHORING.md](docs/AUTHORING.md) 在 `content/lessons/` 新增或修改 JSON。重複使用的視覺化可寫成產生器，例如 `scripts/lessons-src/g8-2-2.mjs`。
2. 執行 `npm run lessons` 驗證格式，並取得認知科學檢查提醒。
3. 啟動或部署後，教師登入就會在「我的課程」看到標示「專案教材」的課程。

網站上的「AI 快速草稿」只是實驗功能，產出的草稿存在網站上，不會回寫到專案。

目前內建的課程：

| 課程 | 頁數 | 檔案 |
| ---- | ---- | ---- |
| 八上 1-1 和的平方公式 | 10 | `content/lessons/g8-1-1-sum-square.json` |
| 八上 2-2 根式的運算（1）根式的乘除 | 12 | `content/lessons/g8-2-2a.json` |
| 八上 2-2 根式的運算（2）最簡根式與分母有理化 | 13 | `content/lessons/g8-2-2b.json` |
| 八上 2-2 根式的運算（3）根式的加減與混合運算 | 13 | `content/lessons/g8-2-2c.json` |
| 八上 2-2 根式的運算（4）乘法公式與根式 | 12 | `content/lessons/g8-2-2d.json` |
| 八上 1-1 乘法公式（1）分配律 | 14 | `content/lessons\g8-1-1a.json` |
| 八上 1-1 乘法公式（2）和的平方公式 | 13 | `content/lessons\g8-1-1b.json` |
| 八上 1-1 乘法公式（3）差的平方公式 | 13 | `content/lessons\g8-1-1c.json` |
| 八上 1-1 乘法公式（4）平方差公式 | 14 | `content/lessons\g8-1-1d.json` |
| 八上 1-2 多項式的加減（1）多項式、項與係數 | 11 | `content/lessons\g8-1-2a.json` |
| 八上 1-2 多項式的加減（2）次數、升冪與降冪、同類項 | 13 | `content/lessons\g8-1-2b.json` |
| 八上 1-2 多項式的加減（3）多項式的加法 | 13 | `content/lessons\g8-1-2c.json` |
| 八上 1-2 多項式的加減（4）多項式的減法與加減混合 | 14 | `content/lessons\g8-1-2d.json` |
| 八上 1-3 多項式的乘除（1）單項式的乘法與一次式相乘 | 13 | `content/lessons\g8-1-3a.json` |
| 八上 1-3 多項式的乘除（2）直式乘法與乘法公式 | 13 | `content/lessons\g8-1-3b.json` |
| 八上 1-3 多項式的乘除（3）周長與面積、乘除互逆 | 12 | `content/lessons\g8-1-3c.json` |
| 八上 1-3 多項式的乘除（4）多項式的直式除法 | 12 | `content/lessons\g8-1-3d.json` |
| 八上 1-3 多項式的乘除（5）商式有分數、缺項補零 | 12 | `content/lessons\g8-1-3e.json` |
| 八上 1-3 多項式的乘除（6）被除式＝除式×商式＋餘式 | 13 | `content/lessons\g8-1-3f.json` |
| 八上 2-1 平方根的意義（1）根號與 √a 的意義 | 13 | `content/lessons\g8-2-1a.json` |
| 八上 2-1 平方根的意義（2）√(a²) 的值與完全平方數 | 14 | `content/lessons\g8-2-1b.json` |
| 八上 2-1 平方根的意義（3）利用質因數分解求根號的值 | 11 | `content/lessons\g8-2-1c.json` |
| 八上 2-1 平方根的意義（4）十分逼近法與計算機 | 11 | `content/lessons\g8-2-1d.json` |
| 八上 2-1 平方根的意義（5）平方根的意義 | 13 | `content/lessons\g8-2-1e.json` |
| 八上 2-1 平方根的意義（6）平方根的應用與總複習 | 11 | `content/lessons\g8-2-1f.json` |
| 八上 4-1 因式分解法解一元二次方程式（1）一元二次方程式的意義與解 | 14 | `content/lessons\g8-4-1a.json` |
| 八上 4-1 因式分解法解一元二次方程式（2）A×B＝0 與提公因式 | 14 | `content/lessons\g8-4-1b.json` |
| 八上 4-1 因式分解法解一元二次方程式（3）乘法公式與十字交乘法 | 13 | `content/lessons\g8-4-1c.json` |
| 八上 4-1 因式分解法解一元二次方程式（4）係數化簡與求另一解 | 13 | `content/lessons\g8-4-1d.json` |
| 八上 4-2 配方法與公式解（1）平方根解法 | 13 | `content/lessons\g8-4-2a.json` |
| 八上 4-2 配方法與公式解（2）x²＋mx 的配方 | 13 | `content/lessons\g8-4-2b.json` |
| 八上 4-2 配方法與公式解（3）配方法解方程式（二次項係數為 1） | 14 | `content/lessons\g8-4-2c.json` |
| 八上 4-2 配方法與公式解（4）二次項係數不為 1、重根與無解 | 13 | `content/lessons\g8-4-2d.json` |
| 八上 4-2 配方法與公式解（5）公式解與判別式 | 12 | `content/lessons\g8-4-2e.json` |
| 八上 4-2 配方法與公式解（6）重根、無解與係數為分數或負數 | 12 | `content/lessons\g8-4-2f.json` |
| 八上 4-3 應用問題（1）解題步驟、支付與整數問題 | 15 | `content/lessons\g8-4-3a.json` |
| 八上 4-3 應用問題（2）路寬與收費問題 | 13 | `content/lessons\g8-4-3b.json` |
| 八上 4-3 應用問題（3）利用計算機求解的近似值 | 11 | `content/lessons\g8-4-3c.json` |
| 八上 5 統計資料處理（1）相對次數分配表與折線圖 | 12 | `content/lessons\g8-5a.json` |
| 八上 5 統計資料處理（2）累積次數分配表與折線圖 | 11 | `content/lessons\g8-5b.json` |
| 八上 5 統計資料處理（3）累積次數分配折線圖的判讀 | 12 | `content/lessons\g8-5c.json` |
| 八上 5 統計資料處理（4）累積相對次數分配表與折線圖 | 14 | `content/lessons\g8-5d.json` |
| 九上 1-1 連比例（1）連比與由兩個比求連比 | 15 | `content/lessons\g9-1-1a.json` |
| 九上 1-1 連比例（2）由兩數關係求連比、連比例式 | 14 | `content/lessons\g9-1-1b.json` |
| 九上 1-1 連比例（3）連比例式的運算與應用 | 14 | `content/lessons\g9-1-1c.json` |
| 九上 1-2 比例線段（1）面積與底邊、平行線截比例線段 | 14 | `content/lessons\g9-1-2a.json` |
| 九上 1-2 比例線段（2）性質②與判斷平行 | 14 | `content/lessons\g9-1-2b.json` |
| 九上 1-2 比例線段（3）三角形兩邊中點連線段 | 12 | `content/lessons\g9-1-2c.json` |
| 九上 1-2 比例線段（4）平行線截比例線段的應用 | 14 | `content/lessons\g9-1-2d.json` |
| 九上 1-3 縮放與相似（1）縮放圖形 | 14 | `content/lessons\g9-1-3a.json` |
| 九上 1-3 縮放與相似（2）相似多邊形 | 14 | `content/lessons\g9-1-3b.json` |
| 九上 1-3 縮放與相似（3）相似三角形的判別：角 | 12 | `content/lessons\g9-1-3c.json` |
| 九上 1-3 縮放與相似（4）SAS 與 SSS 相似性質 | 14 | `content/lessons\g9-1-3d.json` |
| 九上 3-1 證明與推理（1）幾何證明的意義與寫法 | 12 | `content/lessons\g9-3-1a.json` |
| 九上 3-1 證明與推理（2）全等與相似性質的應用 | 10 | `content/lessons\g9-3-1b.json` |
| 九上 3-1 證明與推理（3）判別平行四邊形與特殊三角形 | 11 | `content/lessons\g9-3-1c.json` |
| 九上 3-1 證明與推理（4）代數證明：奇數與偶數 | 11 | `content/lessons\g9-3-1d.json` |
| 九上 3-1 證明與推理（5）代數證明：倍數與大小 | 10 | `content/lessons\g9-3-1e.json` |
| 九上 3-2 三角形的外心、內心與重心（1）外心的意義與性質 | 11 | `content/lessons\g9-3-2a.json` |
| 九上 3-2 三角形的外心、內心與重心（2）鈍角、直角、等腰三角形的外心 | 13 | `content/lessons\g9-3-2b.json` |
| 九上 3-2 三角形的外心、內心與重心（3）內心的意義與性質 | 11 | `content/lessons\g9-3-2c.json` |
| 九上 3-2 三角形的外心、內心與重心（4）內心與面積、內切圓半徑 | 13 | `content/lessons\g9-3-2d.json` |
| 九上 3-2 三角形的外心、內心與重心（5）重心的意義與性質 | 12 | `content/lessons\g9-3-2e.json` |
| 九上 3-2 三角形的外心、內心與重心（6）重心與面積、應用 | 14 | `content/lessons\g9-3-2f.json` |

**課本截圖**：放在 `public/lesson-assets/`。截圖有著作權，所以**不進 git**，只放在專案資料夾，部署時會一起上傳。重製方式見 `scripts/textbook-crops/`。

## 開發與測試

```sh
npm run check
PW_CHANNEL=msedge npm run test:e2e
```

- `npm run check`：課程驗證、TypeScript 型別檢查、單元測試與建置。
- 練功坊的本機題庫：`node scripts/bank-sync.mjs --local`（從 `../2026數學809/會考題庫` 匯入本機 D1／R2；`npm run dev` 會自動套用 D1 migrations）。
- `npm run test:e2e`：用獨立的師生瀏覽器跑完整課堂流程，並檢查每份課程在投影機、iPad、手機上都不用捲動頁面。若已安裝 Edge，加上 `PW_CHANNEL=msedge` 就不必另外下載瀏覽器。

## 文件

- [教材格式與認知科學設計](docs/AUTHORING.md)
- [數感練功坊（題庫練習）](docs/PRACTICE.md)
- [部署](docs/DEPLOYMENT.md)
- [架構](docs/ARCHITECTURE.md)
- [安全](docs/SECURITY.md)
- [驗收紀錄](docs/VALIDATION.md)
- [教師一頁指南](docs/TEACHER-QUICKSTART.md)
- [HTML 擴充](docs/HTML-BRIDGE.md)
- [給 agent 的規則](AGENTS.md)

## 授權

程式採 [MIT](LICENSE)。課本截圖與教材內容的著作權屬原出版社。請勿把含課本截圖或學生資料的版本放到公開的 GitHub repository 或公開網站。
