-- 逐題結果記下交卷當下的題目內容雜湊：題庫之後修正過（答案、詳解），學生結果頁可以標示「題目後來修正過」。
ALTER TABLE practice_results ADD COLUMN question_hash TEXT;
