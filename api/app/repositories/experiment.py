import json

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.experiment import ExperimentCreate
from app.repositories.member import get_active_member_by_id

# 取得實驗分析目錄的 CID
def get_experiment_cid(db: Session) -> int:

    sql = text("""
        SELECT cid
        FROM process_eer.v_experiment_directory
        WHERE code = 'experiment_analysis'
    """)

    cid = db.execute(sql).scalar_one_or_none()

    if cid is None:
        raise ValueError("找不到實驗分析目錄")

    return cid

# 查詢目前平台使用的 Logistic Regression 模型
def get_model_oid(db: Session) -> int:

    sql = text("""
        SELECT oid
        FROM process_eer.model
        WHERE model_name = :model_name
          AND algorithm = :algorithm
          AND version = :version
    """)

    model_oid = db.execute(
        sql,
        {
            "model_name": "AI4I Failure Predictor",
            "algorithm": "Logistic Regression",
            "version": "v1"
        }
    ).scalar_one_or_none()

    if model_oid is None:
        raise ValueError("找不到指定的分析模型")

    return model_oid

# 建立新的 Object，並取得資料庫自動產生的 OID
def create_object(db: Session, object_type: str) -> int:

    sql = text("""
        INSERT INTO process_eer.object (
            object_type
        )
        VALUES (
            :object_type
        )
        RETURNING oid
    """)  #代表 PostgreSQL 新增資料後，直接將自動產生的 OID 回傳給 Python

    oid = db.execute(
        sql,
        {
            "object_type": object_type
        }
    ).scalar_one()

    return oid

# 依照 CSV 內容識別碼查詢或建立資料集
def get_or_create_dataset(
    db: Session,
    file_name: str,
    file_hash: str
) -> int:

    # 同一份檔案同時送出時，避免重複建立資料集
    db.execute(
        text("""
            SELECT pg_advisory_xact_lock(
                hashtextextended(:file_hash, 0)
            )
        """),
        {"file_hash": file_hash}
    )  #pg_advisory_xact_lock() : 避免相同檔案同時執行實驗時，兩個請求都判斷資料集不存在，造成重複建立

    # 查詢是否已存在相同內容的資料集
    sql = text("""
        SELECT oid
        FROM process_eer.dataset
        WHERE file_hash = :file_hash
    """)

    dataset_oid = db.execute(
        sql,
        {
            "file_hash": file_hash
        }
    ).scalar_one_or_none()

    # 如果資料集已存在，直接沿用原本的 OID
    if dataset_oid is not None:
        return dataset_oid

    # 如果資料集不存在，先建立 Object
    dataset_oid = create_object(db, "dataset")

    # 使用相同的 OID 建立 Dataset 子類資料
    sql = text("""
        INSERT INTO process_eer.dataset (
            oid,
            dataset_name,
            source,
            version,
            description,
            file_hash
        )
        VALUES (
            :oid,
            :dataset_name,
            :source,
            :version,
            :description,
            :file_hash
        )
    """)

    db.execute(
        sql,
        {
            "oid": dataset_oid,
            "dataset_name": file_name[:100],
            "source": "CSV Upload",
            "version": file_hash[:12],
            "description": "Uploaded AI4I experiment dataset",
            "file_hash": file_hash
        }
    )

    return dataset_oid

# 將 Object 加入指定的 Class 目錄
def add_object_to_class(
    db: Session,
    cid: int,
    oid: int
):

    sql = text("""
        INSERT INTO process_eer.co (
            cid,
            oid
        )
        VALUES (
            :cid,
            :oid
        )
        ON CONFLICT (cid, oid) DO NOTHING
    """)

    db.execute(
        sql,
        {
            "cid": cid,
            "oid": oid
        }
    )

# 建立一次完整的實驗批次
def create_experiment_batch(
    db: Session,
    data: ExperimentCreate,
    cid: int
) -> int:

    sql = text("""
        INSERT INTO process_eer.experiment_batch (
            cid,
            member_id,
            experiment_name,
            file_name,
            random_state,
            n_splits,
            train_size,
            test_size,
            fit_count,
            note
        )
        VALUES (
            :cid,
            :member_id,
            :experiment_name,
            :file_name,
            :random_state,
            :n_splits,
            :train_size,
            :test_size,
            :fit_count,
            :note
        )
        RETURNING batch_id
    """)

    batch_id = db.execute(
        sql,
        {
            "cid": cid,
            "member_id": data.member_id,
            "experiment_name": data.experiment_name,
            "file_name": data.file_name,
            "random_state": data.seed,
            "n_splits": data.n_splits,
            "train_size": data.train_size,
            "test_size": data.test_size,
            "fit_count": data.fit_count,
            "note": data.note
        }
    ).scalar_one()

    return batch_id

# 保存每一組實驗的 DM 執行紀錄
def create_analysis_runs(
    db: Session,
    data: ExperimentCreate,
    batch_id: int,
    dataset_oid: int,
    model_oid: int
) -> list[int]:

    # 保存本次建立的所有 Run OID
    run_oids = []

    # 逐一處理各組實驗
    for item in data.results:

        # 建立 Analysis Run 的父類 Object
        run_oid = create_object(db, "analysis_run")

        # 整理模型訓練參數
        config = {
            "model": item.model,
            "class_weight": item.class_weight,
            "max_iter": 1000
        }

        # 整理實驗評估結果及可疑因子
        result = {
            "cv": item.cv.model_dump(),
            "matrix": item.matrix,

            # 將 Pydantic 物件轉換成 Dictionary
            "top_risk_samples": [
                sample.model_dump()
                for sample in item.top_risk_samples
            ]
        }

        # 新增 Dataset 與 Model 的執行關係
        sql = text("""
            INSERT INTO process_eer.analysis_run (
                oid,
                dataset_oid,
                model_oid,
                threshold,
                status,
                batch_id,
                group_name,
                config,
                result
            )
            VALUES (
                :oid,
                :dataset_oid,
                :model_oid,
                :threshold,
                :status,
                :batch_id,
                :group_name,
                CAST(:config AS jsonb),
                CAST(:result AS jsonb)
            )
        """)#CAST(:config AS jsonb):將 JSON 字串轉換成 PostgreSQL 的 JSONB 型態保存

        db.execute(
            sql,
            {
                "oid": run_oid,
                "dataset_oid": dataset_oid,
                "model_oid": model_oid,
                "threshold": item.threshold,
                "status": "completed",
                "batch_id": batch_id,
                "group_name": item.group,
                "config": json.dumps(config),  #將 Python Dictionary 轉換成 JSON 字串
                "result": json.dumps(result)
            }
        )

        # 記錄已建立的 Run OID
        run_oids.append(run_oid)

    return run_oids

# 整合實驗保存流程，由 API 負責提交或回滾交易
def save_experiment(
    db: Session,
    data: ExperimentCreate
):

    # 確認目前會員存在且未停用
    member = get_active_member_by_id(
        db,
        data.member_id
    )

    if member is None:
        raise PermissionError("會員不存在或已停用")

    # 避免同一批次出現重複組別
    groups = [item.group for item in data.results]

    if len(groups) != len(set(groups)):
        raise ValueError("實驗組別不可重複")

    # 確認混淆矩陣的數量及總筆數
    for item in data.results:

        counts = [
            value
            for row in item.matrix
            for value in row
        ]

        if min(counts) < 0 or sum(counts) != data.train_size:
            raise ValueError("混淆矩陣與訓練集筆數不符")

    # 查詢實驗目錄 CID
    cid = get_experiment_cid(db)

    # 查詢或建立資料集
    dataset_oid = get_or_create_dataset(
        db,
        data.file_name,
        data.file_hash
    )

    # 查詢模型 OID
    model_oid = get_model_oid(db)

    # 將 Dataset、Model 掛到實驗目錄
    add_object_to_class(db, cid, dataset_oid)
    add_object_to_class(db, cid, model_oid)

    # 建立實驗批次
    batch_id = create_experiment_batch(
        db,
        data,
        cid
    )

    # 建立各組實驗執行紀錄
    run_oids = create_analysis_runs(
        db,
        data,
        batch_id,
        dataset_oid,
        model_oid
    )

    # 回傳資料庫產生的識別碼
    return {
        "batch_id": batch_id,
        "dataset_oid": dataset_oid,
        "model_oid": model_oid,
        "run_oids": run_oids
    }

# 查詢目前會員最近 10 次實驗紀錄
def get_experiment_history(db: Session, member_id: int):

    # 先取得最近 10 個實驗批次
    rows = db.execute(  #WITH recent_batches AS (...):CTE 共用資料表運算式
        text("""
            WITH recent_batches AS (
                SELECT
                    batch_id,
                    experiment_name,
                    file_name,
                    random_state,
                    n_splits,
                    train_size,
                    test_size,
                    fit_count,
                    note,
                    created_at
                FROM process_eer.experiment_batch
                WHERE member_id = :member_id
                ORDER BY created_at DESC, batch_id DESC
                LIMIT 10
            )
            SELECT
                b.*,
                r.group_name,
                r.threshold,
                r.config,
                r.result,
                m.algorithm
            FROM recent_batches b
            JOIN process_eer.analysis_run r
                ON b.batch_id = r.batch_id
            JOIN process_eer.model m
                ON r.model_oid = m.oid
            ORDER BY
                b.created_at DESC,
                b.batch_id DESC,
                r.group_name
        """),
        {"member_id": member_id}
    ).mappings().all()

    # 使用 dictionary 整理相同批次的實驗組別
    batches = {}

    for row in rows:
        batch_id = row["batch_id"]

        # 第一次遇到此批次時，建立批次基本資料
        if batch_id not in batches:
            batches[batch_id] = {
                "batch_id": batch_id,
                "experiment_name": row["experiment_name"],
                "file_name": row["file_name"],
                "seed": row["random_state"],
                "n_splits": row["n_splits"],
                "train_size": row["train_size"],
                "test_size": row["test_size"],
                "fit_count": row["fit_count"],
                "note": row["note"],
                "created_at": row["created_at"],
                "history_saved": True,
                "results": []
            }

        # 讀取 PostgreSQL JSONB 欄位
        config = row["config"] or {}
        result = row["result"] or {}

        # 將各組實驗結果加入所屬批次
        batches[batch_id]["results"].append({
            "group": row["group_name"],
            "model": config.get(
                "model",
                row["algorithm"].lower().replace(" ", "_")
            ),
            "threshold": float(row["threshold"]),
            "class_weight": config.get("class_weight"),
            "cv": result.get("cv", {}),
            "matrix": result.get("matrix"),
            "top_risk_samples": result.get("top_risk_samples")
        })

    # 計算每個批次的實驗組數
    for batch in batches.values():
        batch["experiment_count"] = len(batch["results"])

    return list(batches.values())