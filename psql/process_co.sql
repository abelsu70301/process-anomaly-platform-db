\encoding UTF8
\set ON_ERROR_STOP on

BEGIN;

-- 建立分類目錄與製程分析物件的多對多關係
CREATE TABLE IF NOT EXISTS process_eer.co (

    cid integer NOT NULL,
    oid bigint NOT NULL,

    -- 物件在目錄中的排列順序
    rank smallint,

    -- 建立關係的時間
    since timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- 複合主鍵，避免同一物件重複加入同一目錄
    CONSTRAINT pk_process_co
        PRIMARY KEY (cid, oid),

    -- 連接既有的分類目錄
    CONSTRAINT fk_process_co_class
        FOREIGN KEY (cid)  --代表 CID 必須是已經存在的目錄
        REFERENCES public.class (cid),

    -- 連接製程分析物件
    CONSTRAINT fk_process_co_object
        FOREIGN KEY (oid)  --代表 OID 必須是已經存在的製程物件
        REFERENCES process_eer.object (oid)
);

-- 建立 OID 索引，方便反向查詢物件所在的目錄
CREATE INDEX IF NOT EXISTS idx_process_co_oid
ON process_eer.co (oid);

-- 將既有 AI4I 資料集加入資料管理目錄
INSERT INTO process_eer.co (cid, oid)
SELECT c.cid, d.oid
FROM public.class c
CROSS JOIN process_eer.dataset d
WHERE c.idpath = '0/1/2'
  AND c.name = '資料管理'
  AND d.dataset_name = 'AI4I 2020'
  AND d.version = 'v1'
ON CONFLICT (cid, oid) DO NOTHING;  --避免重複新增

-- 將既有模型加入分析設定目錄
INSERT INTO process_eer.co (cid, oid)
SELECT c.cid, m.oid
FROM public.class c
CROSS JOIN process_eer.model m
WHERE c.idpath = '0/1/3'
  AND c.name = '分析設定'
  AND m.model_name = 'AI4I Failure Predictor'
  AND m.version = 'v1'
ON CONFLICT (cid, oid) DO NOTHING;

-- 授予平台執行帳號必要的讀取權限
GRANT USAGE ON SCHEMA process_eer TO dev_user;

GRANT SELECT
ON TABLE
    process_eer.object,
    process_eer.dataset,
    process_eer.model,
    process_eer.co
TO dev_user;

COMMIT;