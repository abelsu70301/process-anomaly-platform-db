import os
import secrets

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.core.auth import get_current_member
from app.core.database import get_db
from app.models.member import Member
from app.repositories.member import upsert_member
from app.schemas.member import MemberSyncRequest, MemberSyncResponse


router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


# 驗證是否為持有內部金鑰的後端服務
def verify_internal_key(
    x_internal_key: str | None = Header(default=None)  #取得 HTTP Request Header 中的 X-Internal-Key
):
    internal_key = os.getenv("INTERNAL_API_KEY")  #讀取 DB 的 .env 裡面設定的金鑰

    if not internal_key:
        raise HTTPException(
            status_code=500,
            detail="尚未設定內部 API 金鑰"
        )

    if not x_internal_key or not secrets.compare_digest(x_internal_key, internal_key):  #比對 WEB 傳過來的金鑰與 DB 保存的金鑰是否相同
        raise HTTPException(
            status_code=403,
            detail="內部 API 驗證失敗"
        )


# Google 登入後同步會員資料
@router.post(
    "/sync",  #	會員同步路徑
    response_model=MemberSyncResponse,  #限制回傳資料格式
    dependencies=[Depends(verify_internal_key)]  #執行前先驗證內部金鑰
)
def sync_member(
    data: MemberSyncRequest,  #使用剛剛新增的 Schema 接收會員資料
    db: Session = Depends(get_db)  #取得 SQLAlchemy 資料庫 Session
):
    member = upsert_member(  #呼叫之前寫好的 Repository，負責新增或更新會員
        db=db,
        google_sub=data.google_sub,
        email=data.email,
        name=data.name
    )

    if not member.is_active:
        raise HTTPException(
            status_code=403,
            detail="此帳號已停用"
        )

    return {
        "mid": member.mid,
        "is_active": member.is_active
    }

# 查詢目前登入的會員
@router.get("/me")
def read_current_member(
    current_member: Member = Depends(get_current_member)  #FastAPI 在真正執行 /me 前，會先跑：get_current_member()
):
    return {
        "mid": current_member.mid,
        "email": current_member.email,
        "name": current_member.name,
    }