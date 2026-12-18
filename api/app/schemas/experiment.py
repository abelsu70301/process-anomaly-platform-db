from typing import Literal
from decimal import Decimal

from pydantic import BaseModel, Field


# 定義四項模型評估指標
class ExperimentMetrics(BaseModel):

    accuracy: float = Field(ge=0, le=1)
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)

# 單一可疑因子的資料格式
class ExperimentFactor(BaseModel):

    # 特徵英文名稱
    feature: str = Field(min_length=1, max_length=100)

    # 原始量測值
    value: float = Field(allow_inf_nan=False)

    # 對故障分數的正向貢獻
    contribution: float = Field(gt=0, allow_inf_nan=False)


# 單筆高風險資料的格式
class ExperimentRiskSample(BaseModel):

    # CSV 原始資料序號
    row_id: int = Field(gt=0)

    # 模型故障風險分數
    risk_score: float = Field(ge=0, le=1)

    # 實際故障標籤
    actual_label: Literal[0, 1]

    # 最多保存三項可疑因子
    top_factors: list[ExperimentFactor] = Field(
        max_length=3
    )

# 定義單組實驗結果
class ExperimentRun(BaseModel):

    # 實驗組別
    group: Literal["A", "B", "C", "D", "E"]

    # 目前支援的模型
    model: Literal["logistic_regression"]

    # 判定閾值，對應資料庫 numeric(5,4)
    threshold: Decimal = Field(
        ge=0,
        le=1,
        max_digits=5,
        decimal_places=4
    )

    # 類別權重
    class_weight: Literal["balanced"] | None

    # 五折交叉驗證平均結果
    cv: ExperimentMetrics

    # 2 × 2 混淆矩陣
    matrix: tuple[
        tuple[int, int],
        tuple[int, int]
    ]

    # 最多保存五筆高風險資料
    top_risk_samples: list[ExperimentRiskSample] = Field(
        max_length=5
    )


# 定義 WEB 傳送給 DB 的整批實驗資料
class ExperimentCreate(BaseModel):

    # 登入會員 ID，由 WEB 後端從登入狀態取得
    member_id: int = Field(gt=0)

    # 實驗名稱
    experiment_name: str = Field(
        min_length=1,
        max_length=200
    )

    # 上傳的 CSV 檔案名稱
    file_name: str = Field(
        min_length=1,
        max_length=255
    )

    # CSV 檔案內容的 SHA-256 識別碼
    file_hash: str = Field(
        pattern=r"^[0-9a-f]{64}$"
    )

    # 實驗共用設定
    seed: int = Field(ge=0, le=2147483647)
    n_splits: int = Field(ge=2)

    # 訓練集與保留測試集筆數
    train_size: int = Field(gt=0)
    test_size: int = Field(gt=0)

    # 實際模型訓練次數
    fit_count: int = Field(gt=0)

    # 實驗備註
    note: str = Field(default="", max_length=300)

    # 保存 1～5 組實驗結果
    results: list[ExperimentRun] = Field(
        min_length=1,
        max_length=5
    )


# 定義實驗保存成功後的回傳格式
class ExperimentCreateResponse(BaseModel):

    batch_id: int
    dataset_oid: int
    model_oid: int
    run_oids: list[int]


# 定義修改實驗備註的資料格式
class ExperimentNoteUpdate(BaseModel):

    note: str = Field(max_length=300)