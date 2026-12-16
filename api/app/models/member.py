from sqlalchemy import Column, BigInteger, String, Boolean, DateTime, func

from app.core.database import Base


class Member(Base):
    __tablename__ = "member"

    mid = Column(BigInteger, primary_key=True, index=True)  # 平台會員編號
    google_sub = Column(String(255), unique=True, nullable=False, index=True)  # Google 帳號唯一識別碼
    # 會員基本資料
    email = Column(String(255), nullable=False, index=True)
    name = Column(String(255), nullable=True)
    # 帳號是否啟用
    is_active = Column(Boolean, nullable=False, default=True)
    # 帳號建立時間
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    # 最後登入時間
    last_login = Column(DateTime, nullable=True)
