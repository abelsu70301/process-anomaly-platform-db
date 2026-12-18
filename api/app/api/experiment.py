import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.core.database import get_db
from app.api.auth import verify_internal_key
from app.schemas.experiment import (
    ExperimentCreate,
    ExperimentCreateResponse
)
from app.repositories.experiment import (
    save_experiment,
    get_experiment_history
)
from app.repositories.member import get_active_member_by_id


logger = logging.getLogger(__name__)


# 建立實驗相關 API Router
router = APIRouter(
    prefix="/experiments",
    tags=["experiments"]
)


# 接收 WEB 後端傳送的實驗結果
@router.post(
    "",
    response_model=ExperimentCreateResponse,
    status_code=201,
    dependencies=[Depends(verify_internal_key)]
)
def create_experiment(
    data: ExperimentCreate,
    db: Session = Depends(get_db)
):

    try:

        # 呼叫 Repository 執行資料庫操作
        result = save_experiment(db, data)

        # 所有資料均成功新增後才正式提交
        db.commit()

        return result

    except PermissionError as error:

        # 會員不存在或已被停用
        db.rollback()

        raise HTTPException(
            status_code=403,
            detail=str(error)
        ) from error

    except ValueError as error:

        # 實驗資料或設定錯誤
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except SQLAlchemyError as error:

        # 資料庫操作失敗，取消本次交易
        db.rollback()

        logger.exception("實驗資料保存失敗")

        raise HTTPException(
            status_code=500,
            detail="實驗資料保存失敗"
        ) from error

# 查詢會員的實驗歷史紀錄
@router.get(
    "",
    dependencies=[Depends(verify_internal_key)]
)
def read_experiment_history(
    member_id: int,
    db: Session = Depends(get_db)
):
    try:
        # 確認會員存在且帳號仍為啟用狀態
        member = get_active_member_by_id(db, member_id)

        if member is None:
            raise HTTPException(
                status_code=403,
                detail="會員不存在或帳號已停用"
            )

        # 呼叫 Repository 查詢歷史紀錄
        items = get_experiment_history(db, member.mid)

        return {
            "items": items
        }

    except SQLAlchemyError as error:
        db.rollback()

        logger.exception("實驗歷史紀錄查詢失敗")

        raise HTTPException(
            status_code=500,
            detail="實驗歷史紀錄查詢失敗"
        ) from error