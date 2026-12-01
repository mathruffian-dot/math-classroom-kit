-- 2026-12-01：同步會考破解 358 題覆核分析的全國通過率與實測難度分層。
ALTER TABLE bank_questions ADD COLUMN pass_rate REAL;
ALTER TABLE bank_questions ADD COLUMN empirical_difficulty TEXT NOT NULL DEFAULT '';
