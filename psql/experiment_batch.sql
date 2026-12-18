\encoding UTF8
\set ON_ERROR_STOP on

BEGIN;

-- 建立實驗批次表，每次執行實驗建立一筆 Batch
CREATE TABLE IF NOT EXISTS process_eer.experiment_batch (

    batch_id bigint GENERATED ALWAYS AS IDENTITY,

    -- 所屬實驗目錄
    cid integer NOT NULL,

    -- 執行實驗的登入會員
    member_id bigint NOT NULL,

    -- 實驗基本資訊
    experiment_name varchar(200) NOT NULL,
    file_name text NOT NULL,

    -- 實驗共用參數
    random_state integer NOT NULL DEFAULT 32631,
    n_splits integer NOT NULL DEFAULT 5,

    -- 資料切分後的筆數
    train_size integer NOT NULL,
    test_size integer NOT NULL,

    -- 實際模型訓練次數
    fit_count integer NOT NULL,

    -- 實驗備註
    note text NOT NULL DEFAULT '',

    -- 實驗建立時間
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_experiment_batch
        PRIMARY KEY (batch_id),

    -- 連接分類目錄
    CONSTRAINT fk_experiment_batch_class
        FOREIGN KEY (cid)
        REFERENCES public.class (cid),

    -- 連接登入會員
    CONSTRAINT fk_experiment_batch_member
        FOREIGN KEY (member_id)
        REFERENCES public.member (mid),

    -- 檢查參數合法性
    CONSTRAINT ck_experiment_batch_splits
        CHECK (n_splits >= 2),

    CONSTRAINT ck_experiment_batch_train_size
        CHECK (train_size > 0),

    CONSTRAINT ck_experiment_batch_test_size
        CHECK (test_size > 0),

    CONSTRAINT ck_experiment_batch_fit_count
        CHECK (fit_count > 0),

    CONSTRAINT ck_experiment_batch_note
        CHECK (char_length(note) <= 300)
);

-- 擴充原本的 Analysis Run，保留 W07 範例資料
ALTER TABLE process_eer.analysis_run

    -- 所屬實驗批次
    ADD COLUMN IF NOT EXISTS batch_id bigint
        REFERENCES process_eer.experiment_batch (batch_id),

    -- 實驗組別 A、B、C、D、E
    ADD COLUMN IF NOT EXISTS group_name varchar(10),

    -- 保存模型參數
    ADD COLUMN IF NOT EXISTS config jsonb,

    -- 保存交叉驗證結果及混淆矩陣
    ADD COLUMN IF NOT EXISTS result jsonb;

-- 同一批次不可重複出現相同實驗組別
CREATE UNIQUE INDEX IF NOT EXISTS uq_analysis_run_batch_group
ON process_eer.analysis_run (batch_id, group_name);

-- 加速會員實驗歷史查詢
CREATE INDEX IF NOT EXISTS idx_experiment_batch_member
ON process_eer.experiment_batch (
    member_id,
    created_at DESC
);

-- 加速目錄下的實驗批次查詢
CREATE INDEX IF NOT EXISTS idx_experiment_batch_cid
ON process_eer.experiment_batch (cid);

-- 授予平台必要的查詢及新增權限
GRANT SELECT, INSERT
ON TABLE process_eer.experiment_batch
TO dev_user;

-- 只允許修改實驗名稱及備註
GRANT UPDATE (experiment_name, note)
ON TABLE process_eer.experiment_batch
TO dev_user;

-- 允許建立新的執行物件
GRANT INSERT
ON TABLE process_eer.object
TO dev_user;

-- 允許新增及查詢實驗執行紀錄
GRANT SELECT, INSERT
ON TABLE process_eer.analysis_run
TO dev_user;

COMMIT;