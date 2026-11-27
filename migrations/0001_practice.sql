-- 數感練功坊（第一階段：選擇題全流程）的資料表。資料一律存 D1，不放 Durable Object 的 JSON 快照。
-- 題目正本是 2026數學809/會考題庫/data/questions_*.json，由 scripts/bank-sync.mjs 匯入；網站不改題目內容。
-- 時間一律存毫秒（Date.now()）；分數 0 是合法值，程式不要用 `||` 把 0 當空值。

-- 題庫：一題一列。JSON 陣列欄位（perf、codes、options、steps）存字串。
CREATE TABLE bank_questions (
  id TEXT PRIMARY KEY,                -- 809 題庫的 id，例如 115-01、HL1-N1、S115B-03
  source TEXT NOT NULL,               -- 會考／翰林／科資／自編
  source_set TEXT NOT NULL,           -- 809 的 year 欄位原值（115、HL1、S115B…），同一份卷子同一個值
  source_note TEXT NOT NULL DEFAULT '',
  year INTEGER,                       -- 年度（會考年、翰林學年度；自編沒有就是 NULL）
  num INTEGER NOT NULL,               -- 原卷題號
  book TEXT NOT NULL DEFAULT '',      -- 冊別 B1–B6
  chapter TEXT NOT NULL DEFAULT '',
  section TEXT NOT NULL DEFAULT '',
  topic TEXT NOT NULL DEFAULT '',
  perf TEXT NOT NULL DEFAULT '[]',    -- 108 課綱學習表現代碼
  codes TEXT NOT NULL DEFAULT '[]',   -- 108 課綱學習內容代碼
  difficulty TEXT NOT NULL DEFAULT '',-- 易／中／難
  qtype TEXT NOT NULL CHECK (qtype IN ('choice', 'essay')),
  stem TEXT NOT NULL DEFAULT '',      -- 題幹文字（關鍵字搜尋用；正式題目看圖）
  options TEXT NOT NULL DEFAULT '[]', -- 選擇題選項代號，例如 ["A","B","C","D"]（選項內容在題目圖上）
  answer TEXT NOT NULL,               -- 選擇題：A–D；非選：參考答案文字
  answer_rich TEXT NOT NULL DEFAULT '',
  solution TEXT NOT NULL DEFAULT '',  -- 詳解
  steps TEXT NOT NULL DEFAULT '[]',   -- 逐步引導
  trap TEXT NOT NULL DEFAULT '',      -- 易錯提醒
  image_key TEXT NOT NULL,            -- 題目圖在 R2 的 key：<APP_INSTANCE>/bank/<id>.png
  image_hash TEXT NOT NULL,           -- 圖檔 SHA-256（只重傳改過的圖；網址帶前 12 碼避免快取舊圖）
  solution_image_key TEXT,            -- 詳解圖（有的卷子詳解是切圖）
  solution_image_hash TEXT,
  content_hash TEXT NOT NULL,         -- 整題內容雜湊（匯入時判斷有沒有改）
  active INTEGER NOT NULL DEFAULT 1,  -- 正本刪掉的題目改成 0（不刪列：舊考卷、作答紀錄還指得到）
  updated_at INTEGER NOT NULL
);
CREATE INDEX bank_questions_filter ON bank_questions (active, qtype, book, chapter);
CREATE INDEX bank_questions_set ON bank_questions (source_set, num);

-- 考卷：題目清單與順序。派出去之後就不能再改題目（要改請另存新卷），學生作答中不會換題。
CREATE TABLE practice_exams (
  id TEXT PRIMARY KEY,
  owner_id TEXT NOT NULL,             -- 老師的 user.id
  title TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX practice_exams_owner ON practice_exams (owner_id, updated_at);
CREATE TABLE practice_exam_items (
  exam_id TEXT NOT NULL REFERENCES practice_exams (id) ON DELETE CASCADE,
  position INTEGER NOT NULL,          -- 第幾題，從 1 起算
  question_id TEXT NOT NULL REFERENCES bank_questions (id),
  points REAL NOT NULL DEFAULT 1,     -- 配分
  PRIMARY KEY (exam_id, position)
);
CREATE INDEX practice_exam_items_question ON practice_exam_items (question_id);

-- 派卷：一個班一列（派給三個班就是三列）。
CREATE TABLE practice_assignments (
  id TEXT PRIMARY KEY,
  exam_id TEXT NOT NULL REFERENCES practice_exams (id),
  owner_id TEXT NOT NULL,
  class_id TEXT NOT NULL,             -- 數感課堂的班級 ID（Durable Object 裡的 classroom.id）
  title TEXT NOT NULL,                -- 派卷當下的考卷名稱
  opens_at INTEGER NOT NULL,
  due_at INTEGER NOT NULL,
  reveal TEXT NOT NULL DEFAULT 'submit' CHECK (reveal IN ('submit', 'due')), -- 交卷後就看詳解，或截止後才看
  created_at INTEGER NOT NULL
);
CREATE INDEX practice_assignments_class ON practice_assignments (class_id, opens_at);
CREATE INDEX practice_assignments_owner ON practice_assignments (owner_id, created_at);

-- 作答：一位學生一份派卷一列（座號已去前導零，存整數）。
CREATE TABLE practice_attempts (
  id TEXT PRIMARY KEY,
  assignment_id TEXT NOT NULL REFERENCES practice_assignments (id) ON DELETE CASCADE,
  class_id TEXT NOT NULL,
  seat INTEGER NOT NULL,
  started_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL,
  submitted_at INTEGER,               -- NULL＝還在作答
  submit_token TEXT,                  -- 交卷那一次請求的編號：同時交兩次時只有一次寫進逐題結果
  auto_submitted INTEGER NOT NULL DEFAULT 0, -- 1＝截止後由系統收卷
  score REAL,                         -- 交卷後才有；0 是合法分數
  max_score REAL,
  correct_count INTEGER,
  total_count INTEGER,
  UNIQUE (assignment_id, seat)
);
CREATE INDEX practice_attempts_assignment ON practice_attempts (assignment_id, submitted_at);

-- 作答中暫存的答案（可中途離開再回來接續）：一題一列，交卷後不再改。
CREATE TABLE practice_drafts (
  attempt_id TEXT NOT NULL REFERENCES practice_attempts (id) ON DELETE CASCADE,
  position INTEGER NOT NULL,
  answer TEXT NOT NULL,
  updated_at INTEGER NOT NULL,
  PRIMARY KEY (attempt_id, position)
);

-- 逐題結果：交卷時寫入，同時凍結當下的正解（題庫之後修答案也不會改到已交的卷）。
-- status：auto＝自動批改；pending＝非選題待老師批改（第二階段，一律老師覆核才發回）。
CREATE TABLE practice_results (
  attempt_id TEXT NOT NULL REFERENCES practice_attempts (id) ON DELETE CASCADE,
  position INTEGER NOT NULL,
  question_id TEXT NOT NULL,
  answer TEXT NOT NULL DEFAULT '',    -- 學生的答案（空字串＝沒作答）
  correct_answer TEXT NOT NULL,
  is_correct INTEGER,                 -- 1／0；非選題待批改時 NULL
  points REAL NOT NULL,
  earned REAL,                        -- 0 是合法值
  status TEXT NOT NULL DEFAULT 'auto' CHECK (status IN ('auto', 'pending', 'reviewed')),
  PRIMARY KEY (attempt_id, position)
);
CREATE INDEX practice_results_question ON practice_results (question_id);

-- 108 課綱代碼對照（篩選選單顯示敘述用），由 bank-sync 從 curriculum_108.json 匯入。
CREATE TABLE bank_codes (
  code TEXT PRIMARY KEY,
  kind TEXT NOT NULL CHECK (kind IN ('perf', 'content')),
  text TEXT NOT NULL DEFAULT ''
);
