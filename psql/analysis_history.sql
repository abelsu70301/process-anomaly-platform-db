CREATE SCHEMA IF NOT EXISTS process_eer;

CREATE TABLE IF NOT EXISTS process_eer.web_analysis_history (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_sub text NOT NULL,  /*owner_sub用來記錄哪個登入帳號執行的分析*/
    file_name text NOT NULL,
    engineer_note text NOT NULL DEFAULT '',
    result jsonb NOT NULL,  /*result 直接保存目前 API 回傳的結果*/
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 授予平台執行帳號必要權限
GRANT USAGE ON SCHEMA process_eer TO dev_user;

GRANT SELECT, INSERT
ON TABLE process_eer.web_analysis_history
TO dev_user;
