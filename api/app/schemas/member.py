from pydantic import BaseModel, Field


# WEB 傳送給 DB 的會員資料格式
class MemberSyncRequest(BaseModel):
    google_sub: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=1, max_length=255)
    name: str | None = Field(default=None, max_length=255)


# DB 回傳給 WEB 的會員資料格式
class MemberSyncResponse(BaseModel):
    mid: int
    is_active: bool