\encoding UTF8
\set ON_ERROR_STOP on

BEGIN;

-- 建立實驗目錄
-- 使用 code 作為程式查詢目錄的固定識別名稱
CREATE UNIQUE INDEX IF NOT EXISTS uq_experiment_directory_code
ON public.class (code)
WHERE code = 'experiment_analysis';  --不寫死，讓後端查當下CID

-- 自動建立實驗分類目錄
DO $$
DECLARE
    parent_cid integer;
    new_cid integer;
    parent_idpath varchar(100);
    parent_namepath varchar(200);
BEGIN

    -- 找出既有的歷史紀錄目錄
    SELECT cid, idpath, namepath
    INTO parent_cid, parent_idpath, parent_namepath
    FROM public.class
    WHERE idpath = '0/1/5';

    -- 如果找不到上層目錄，停止執行
    IF parent_cid IS NULL THEN
        RAISE EXCEPTION 'History directory not found';
    END IF;

    -- 確認實驗目錄是否已經存在
    SELECT cid
    INTO new_cid
    FROM public.class
    WHERE code = 'experiment_analysis';

    -- 如果不存在就建立新的 Class
    IF new_cid IS NULL THEN

        -- 避免既有手動建立的 CID 與 Identity 序號衝突
        LOOP
            INSERT INTO public.class (
                name,
                code,
                des,
                create_at,
                update_at,
                nobject
            )
            VALUES (
                '實驗分析',
                'experiment_analysis',
                '保存機器學習實驗設定及比較結果',
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP,
                0
            )
            ON CONFLICT (cid) DO NOTHING
            RETURNING cid INTO new_cid;

            EXIT WHEN new_cid IS NOT NULL;
        END LOOP;

        -- 使用新產生的 CID 建立目錄路徑
        UPDATE public.class
        SET
            idpath = parent_idpath || '/' || new_cid,
            namepath = parent_namepath || '/實驗分析'
        WHERE cid = new_cid;

    END IF;

    -- 建立歷史紀錄與實驗分析之間的目錄階層
    INSERT INTO public.inheritance (
        pcid,
        ccid
    )
    VALUES (
        parent_cid,
        new_cid
    )
    ON CONFLICT (pcid, ccid) DO NOTHING;

END $$;

-- 將現有 AI4I 資料集掛到實驗目錄
INSERT INTO process_eer.co (cid, oid)
SELECT c.cid, d.oid
FROM public.class c
CROSS JOIN process_eer.dataset d
WHERE c.code = 'experiment_analysis'
  AND d.dataset_name = 'AI4I 2020'
  AND d.version = 'v1'
ON CONFLICT (cid, oid) DO NOTHING;

-- 將現有 Logistic Regression 模型掛到實驗目錄
INSERT INTO process_eer.co (cid, oid)
SELECT c.cid, m.oid
FROM public.class c
CROSS JOIN process_eer.model m
WHERE c.code = 'experiment_analysis'
  AND m.model_name = 'AI4I Failure Predictor'
  AND m.version = 'v1'
ON CONFLICT (cid, oid) DO NOTHING;

-- 新增資料集內容識別碼
ALTER TABLE process_eer.dataset
ADD COLUMN IF NOT EXISTS file_hash varchar(64);  --資料集可重複判斷

-- 避免相同內容的 CSV 重複建立資料集
CREATE UNIQUE INDEX IF NOT EXISTS uq_dataset_file_hash
ON process_eer.dataset (file_hash)
WHERE file_hash IS NOT NULL;

-- 建立實驗目錄查詢 View
CREATE OR REPLACE VIEW process_eer.v_experiment_directory AS
SELECT
    cid,
    name,
    code,
    idpath
FROM public.class
WHERE code = 'experiment_analysis';

-- 允許平台查詢實驗目錄
GRANT SELECT
ON process_eer.v_experiment_directory
TO dev_user;

-- 允許平台新增資料集
GRANT INSERT
ON process_eer.dataset
TO dev_user;

-- 允許平台將資料集掛到目錄
GRANT INSERT
ON process_eer.co
TO dev_user;

COMMIT;