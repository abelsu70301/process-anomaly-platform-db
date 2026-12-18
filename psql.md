https://github.com/abelsu70301/process-anomaly-platform-db

# 製程異常分析與可疑因子平台｜資料庫系統實作紀錄

## 專案說明

本文件記錄資料庫系統課程的學習內容、程式實作、
PostgreSQL 操作方式及各階段的驗證方法。

本學期使用 FastAPI、PostgreSQL、SQLAlchemy 與 Alembic，
逐步建立製程異常分析與可疑因子平台的後端及資料庫架構。

目前以 AI4I 2020 Predictive Maintenance Dataset
作為主要專案資料來源。

後續希望將平台發展為自己的機器學習實驗工具，
能夠管理不同的資料集、模型、參數設定及實驗結果，
作為未來論文研究的基礎。

---

## W01：FastAPI 專案架構與基礎 API

### 1. 學習目標

- 建立 Python 後端開發環境。
- 了解 Client 與 Server 的關係。
- 建立 FastAPI 應用程式。
- 練習 GET、POST 與 JSON 資料傳遞。
- 使用 Swagger UI 測試 API。
- 使用 Git 管理專案版本。

### 2. 建立虛擬環境

```powershell
python -m venv venv
```

venv 可以為專案建立獨立的 Python 執行環境，
避免不同專案之間發生套件版本衝突。

安裝 FastAPI 與 Uvicorn：

```powershell
pip install fastapi uvicorn
```

記錄套件版本：

```powershell
pip freeze > requirements.txt
```

重新安裝專案套件：

```powershell
pip install -r requirements.txt
```

### 3. 建立 FastAPI

```python
from fastapi import FastAPI

app = FastAPI()
```

FastAPI 負責處理 HTTP Request、API 路徑、
資料驗證及 Response。

Uvicorn 則是執行 FastAPI 的 ASGI Server。

### 4. GET API

```python
@app.get("/api/health")
def health_check():
    return {"status": "ok"}
```

當 Client 向 `/api/health` 發出 GET Request，
FastAPI 會呼叫 health_check()，
並將 Python dictionary 轉換成 JSON。

回傳結果：

```json
{
    "status": "ok"
}
```

### 5. POST API 與 Pydantic

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float
```

```python
@app.post("/api/items")
def create_item(item: Item):
    return item
```

Pydantic 用來定義 API 接收的資料結構，
並檢查欄位及資料型態。

Request Body 範例：

```json
{
    "name": "Test",
    "price": 100
}
```

### 6. API 執行流程

```text
Client
    ↓
HTTP Request
    ↓
FastAPI Router
    ↓
Python Function
    ↓
HTTP Response
    ↓
JSON
```

### 7. 本週驗收

- FastAPI 可以正常啟動。
- GET API 可以回傳 JSON。
- POST API 可以接收資料。
- Swagger UI 可以進行 API 測試。
- 專案可以透過 Git 進行版本管理。

### 8. 本週心得

透過建立基本 API，我開始了解前端與後端之間
如何透過 HTTP 傳送資料。

FastAPI 負責接收請求及執行對應的函式，
前端則可以根據後端回傳的 JSON 更新畫面。

---

## W02：PostgreSQL、SQLAlchemy 與 Alembic

### 1. 學習目標

- 建立 PostgreSQL 資料庫。
- 使用 Python 連接 PostgreSQL。
- 了解 SQLAlchemy ORM。
- 建立資料表及資料庫 Session。
- 使用 Alembic 管理資料庫版本。

### 2. PostgreSQL 基本操作

| 指令 | 用途 |
|---|---|
| `\l` | 查看所有 Database |
| `\c fastapi_dev` | 切換資料庫 |
| `\dt` | 查看資料表 |
| `\d table_name` | 查看資料表結構 |
| `\du` | 查看資料庫角色 |
| `\dn` | 查看 Schema |
| `\dv` | 查看 View |
| `\df` | 查看 Function |
| `\dp` | 查看物件權限 |
| `\q` | 離開 psql |

目前使用的資料庫：

```text
Database：fastapi_dev
Port：5432
Application User：dev_user
```

### 3. SQLAlchemy

SQLAlchemy 是 Python 與關聯式資料庫之間的操作工具，
可以使用 ORM 或 SQL 進行資料庫查詢。

主要元件：

| 元件 | 說明 |
|---|---|
| Engine | 管理資料庫連線 |
| Session | 執行查詢及交易操作 |
| Base | ORM Model 的共同基底 |
| Model | 對應資料庫資料表 |
| Column | 定義資料表欄位 |

### 4. 建立資料庫連線

檔案：

```text
api/app/core/database.py
```

主要程式：

```python
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")

DATABASE_URL = DATABASE_URL.replace(
    "postgresql://",
    "postgresql+psycopg://",
    1
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
```

DATABASE_URL 由 .env 提供，
避免直接將資料庫帳號及密碼寫入程式。

### 5. Database Session

```python
def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
```

透過 yield 將資料庫 Session 提供給 API 使用，
並在操作結束後關閉 Session。

搭配 FastAPI Dependency Injection：

```python
db: Session = Depends(get_db)
```

讓需要操作資料庫的 API 共用相同的 Session 建立方式。

### 6. ORM Model

以 User 為例：

```python
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(
        String(255),
        unique=True,
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )
```

透過 Python Class 定義資料表結構，
欄位則使用 Column 定義型態及限制條件。

### 7. Alembic Migration

Alembic 用來管理資料庫結構的版本變更。

初始化：

```powershell
alembic init alembic
```

產生 Migration：

```powershell
alembic revision --autogenerate -m "create notes table"
```

更新至最新版本：

```powershell
alembic upgrade head
```

查看目前版本：

```powershell
alembic current
```

查看歷史版本：

```powershell
alembic history
```

本專案已進行的 Migration：

- create_notes_table
- create_users_table
- add_is_archived_to_notes

### 8. PostgreSQL 驗證

```sql
SELECT * FROM notes;
```

```sql
SELECT id, email, created_at
FROM users;
```

```sql
SELECT * FROM alembic_version;
```

查看資料表：

```sql
\d notes
\d users
```

### 9. 本週心得

透過 SQLAlchemy 可以使用 Python 操作資料庫，
Alembic 則可以記錄資料表結構的變更。

當專案需要新增欄位時，可以產生新的 Migration，
不需要直接刪除原有資料表重新建立。

---

## W03：FastAPI 同時提供 Web App 與 API

### 1. 學習目標

- 使用 FastAPI 提供前端靜態網頁。
- 了解 StaticFiles 的用途。
- 建立統一的 API 路徑。
- 使用 run.bat 啟動後端。

### 2. 專案目錄配置

```text
Process_Anomaly_Platform/
├── WEB/
│   └── site/
│       ├── index.html
│       ├── css/
│       └── js/
│
└── DB/
    └── api/
        ├── app/
        │   └── main.py
        └── run.bat
```

WEB 與 DB 分別使用不同的 Git Repository，
但共同組成同一個平台。

### 3. StaticFiles

```python
from pathlib import Path
from fastapi.staticfiles import StaticFiles
```

取得前端資料夾位置：

```python
PUBLIC_DIRECTORY = (
    Path(__file__).resolve().parents[3]
    / "WEB"
    / "site"
)
```

Path(__file__) 代表目前 Python 檔案位置，
resolve() 取得完整路徑，
parents[3] 則取得 WEB 與 DB 所在的共同父目錄。

掛載靜態網頁：

```python
app.mount(
    "/",
    StaticFiles(
        directory=PUBLIC_DIRECTORY,
        html=True
    ),
    name="web"
)
```

將靜態網站掛載在 `/`，
使 FastAPI 可以提供 HTML、CSS 及 JavaScript 檔案。

API 路由需先完成註冊，
避免根路徑的 StaticFiles 攔截 API 請求。

### 4. API 路徑規劃

```text
/                → 前端靜態網頁
/api/health      → API 健康檢查
/api/version     → API 版本
/api/docs        → Swagger UI
/api/notes/      → Notes API
/api/users/      → Users API
```

### 5. run.bat

使用 Windows 批次檔簡化 FastAPI 啟動流程。

課程初期啟動方式：

```bat
"%~dp0venv\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 7777 --reload
```

| 指令 | 說明 |
|---|---|
| `%~dp0` | 批次檔所在資料夾 |
| `python.exe` | 指定虛擬環境的 Python |
| `-m uvicorn` | 執行 Uvicorn 模組 |
| `app.main` | 對應 app/main.py |
| `:app` | FastAPI 應用程式物件 |
| `--host` | 監聽的網路介面 |
| `--port` | 伺服器連接埠 |
| `--reload` | 程式修改後自動重新載入 |

後續依 WEB 與 DB 整合需求調整連接埠。

### 6. 本週心得

透過 StaticFiles 掛載前端資料夾，
可以了解 FastAPI 不僅能提供 API，
也可以提供瀏覽器需要的靜態網頁資源。

另外，透過 Path 管理檔案位置，
可以減少程式依賴固定的電腦絕對路徑。

---

## W04：RESTful CRUD API

### 1. 學習目標

- 了解 RESTful API。
- 練習 CRUD 資料庫操作。
- 使用 APIRouter 管理不同功能。
- 使用 Pydantic Schema 驗證資料。
- 處理查無資料的情況。

### 2. CRUD 與 HTTP Method

| CRUD | HTTP Method | SQL | 功能 |
|---|---|---|---|
| Create | POST | INSERT | 新增 |
| Read | GET | SELECT | 查詢 |
| Update | PUT | UPDATE | 修改 |
| Delete | DELETE | DELETE | 刪除 |

### 3. 程式分層

```text
api/app/
├── api/
│   ├── notes.py
│   └── users.py
├── models/
│   ├── note.py
│   └── user.py
├── schemas/
│   ├── note.py
│   └── user.py
└── core/
    └── database.py
```

| 分層 | 用途 |
|---|---|
| Router | 定義 API 路徑及操作 |
| Schema | 定義 Request 和 Response 格式 |
| Model | 對應資料庫資料表 |
| Database | 建立資料庫連線及 Session |

### 4. APIRouter

```python
router = APIRouter(
    prefix="/notes",
    tags=["notes"]
)
```

在 main.py 中註冊：

```python
app.include_router(
    notes.router,
    prefix="/api"
)
```

完整路徑：

```text
/api + /notes + /
= /api/notes/
```

### 5. Pydantic Schema

```python
class NoteCreate(BaseModel):
    title: str
    content: str | None = None
```

用來限制新增筆記時需要提供的資料格式。

```python
class NoteResponse(BaseModel):
    id: int
    title: str
    content: str | None
    created_at: datetime
```

用來定義 API 回傳的資料格式。

### 6. Create：新增資料

```python
db_note = Note(**note.model_dump())

db.add(db_note)
db.commit()
db.refresh(db_note)

return db_note
```

| 程式 | 功能 |
|---|---|
| model_dump() | 將 Pydantic 物件轉為 dictionary |
| db.add() | 將新增物件加入 Session |
| db.commit() | 提交資料庫交易 |
| db.refresh() | 重新取得資料庫產生的欄位值 |

### 7. Read：查詢資料

查詢全部：

```python
db.query(Note).all()
```

查詢單筆：

```python
note = db.query(Note).filter(
    Note.id == note_id
).first()
```

如果找不到指定資料：

```python
if not note:
    raise HTTPException(
        status_code=404,
        detail="Note not found"
    )
```

### 8. Update：修改資料

```python
for key, value in note_data.model_dump().items():
    setattr(note, key, value)

db.commit()
db.refresh(note)
```

透過 setattr() 將接收到的欄位值更新至 ORM 物件。

### 9. Delete：刪除資料

```python
db.delete(note)
db.commit()
```

### 10. 本週驗收

透過 Swagger UI 測試：

```text
POST   /api/notes/
GET    /api/notes/
GET    /api/notes/{note_id}
PUT    /api/notes/{note_id}
DELETE /api/notes/{note_id}
```

並使用 PostgreSQL 查詢資料，
確認 API 操作與實際資料庫內容是否一致。

### 11. 本週心得

CRUD 是後續資料管理功能的基礎。

未來平台中的資料集、模型及實驗紀錄管理，
都可以沿用新增、查詢、修改及刪除的基本概念。

---

## W05：關聯式資料庫設計、Function 與 View

### 1. 學習目標

- 了解 Primary Key 與 Foreign Key。
- 建立分類目錄及物件關係。
- 練習多對多關係。
- 使用 PostgreSQL Function。
- 使用 View 簡化資料查詢。
- 將資料庫 View 串接至 FastAPI。

### 2. Class、Inheritance、Object、CO

本週建立四張主要資料表：

| Table | 說明 |
|---|---|
| class | 分類目錄 |
| inheritance | 分類目錄的上下層關係 |
| object | 實際資料物件 |
| co | 分類與物件的關係 |

可以將 Class 理解為檔案總管中的資料夾，
Object 則是資料夾中的實際物件。

### 3. Class

Class 用來管理平台中的分類目錄。

主要欄位：

| Column | 用途 |
|---|---|
| cid | Class ID |
| name | 分類名稱 |
| des | 分類說明 |
| idpath | 分類 ID 路徑 |
| namepath | 分類名稱路徑 |
| type | 分類類型 |

根目錄資料：

```sql
INSERT INTO class (
    cid,
    name,
    idpath,
    namepath
)
VALUES (
    0,
    '首頁',
    '0',
    '首頁'
)
ON CONFLICT DO NOTHING;
```

使用 CID 0 表示分類階層的根節點。

### 4. Inheritance

Inheritance 用來記錄 Class 與 Class 之間的上下層關係。

| Column | 說明 |
|---|---|
| pcid | Parent Class ID |
| ccid | Child Class ID |

主要限制條件：

```sql
PRIMARY KEY (pcid, ccid)
```

```sql
FOREIGN KEY (pcid)
REFERENCES class(cid)
```

```sql
FOREIGN KEY (ccid)
REFERENCES class(cid)
```

PCID 與 CCID 都來自 Class 的 CID，
不需要另外產生新的識別碼。

透過複合主鍵，避免重複建立相同的父子關係。

### 5. Object

Object 用來保存實際存在的資料物件。

主要欄位：

| Column | 說明 |
|---|---|
| oid | Object ID |
| title | 物件名稱 |
| class | 物件類型 |
| des | 物件說明 |
| sourceurl | 資料來源網址 |

OID 可以透過 PostgreSQL Identity 自動產生。

```sql
ALTER TABLE object
ALTER COLUMN oid
ADD GENERATED BY DEFAULT AS IDENTITY;
```

以上為初始化時的設定，
欄位已具有 Identity 時不需要重複執行。

### 6. CO（Class–Object）

CO 用來記錄 Class 與 Object 之間的多對多關係。

主要欄位：

```text
CID → Class
OID → Object
```

主要限制條件：

```sql
PRIMARY KEY (cid, oid)
```

```sql
FOREIGN KEY (cid)
REFERENCES class(cid)
```

```sql
FOREIGN KEY (oid)
REFERENCES object(oid)
```

一個 Class 可以包含多個 Object，
同一個 Object 也可以出現在不同的 Class 中。

例如，在未來的實驗平台中，
同一份 AI4I 資料集可以同時加入不同的實驗目錄，
不需要重複建立相同的資料物件。

### 7. PostgreSQL Function

建立 insertClass()，簡化新增分類的流程。

```sql
insertClass(pcid, pname, cname)
```

參數：

| Parameter | 說明 |
|---|---|
| pcid | 父目錄 CID |
| pname | 父目錄名稱 |
| cname | 新增的子目錄名稱 |

執行流程：

1. 確認指定的父目錄是否存在。
2. 查詢父目錄下是否已有相同名稱的子目錄。
3. 若不存在，新增 Class。
4. 取得新增的 CID。
5. 建立 Inheritance 關係。
6. 更新分類路徑。
7. 回傳子目錄 CID。

使用 RETURNING 取得資料庫產生的識別碼：

```sql
INSERT INTO class (name)
VALUES ($3)
RETURNING cid INTO v_ccid;
```

### 8. PostgreSQL View

View 可以將重複使用的 SQL 查詢整理成可重複查詢的介面。

本週建立：

| View | 用途 |
|---|---|
| vd_subclass | 查詢下層目錄 |
| vd_objectlist | 查詢目錄中的物件 |
| vd_object | 查詢單一物件的詳細資料 |

查詢下層分類：

```sql
SELECT *
FROM public.vd_subclass
WHERE pcid = 0;
```

查詢目錄物件：

```sql
SELECT *
FROM public.vd_objectlist
WHERE cid = 2;
```

查詢物件詳細資料：

```sql
SELECT *
FROM public.vd_object
WHERE oid = 1;
```

### 9. FastAPI 與 View

建立對應 API：

```text
GET /api/subclass/pcid/{id}
GET /api/subclass/objectlist/cid/{id}
GET /api/subclass/object/{id}
```

透過 SQLAlchemy 的 text() 執行 SQL。

```python
result = db.execute(
    text(
        "SELECT * FROM public.vd_subclass "
        "WHERE pcid = :pcid "
        "ORDER BY cid"
    ),
    {"pcid": pcid}
)

return result.mappings().all()
```

mappings() 可以將查詢結果以欄位名稱對應資料值的方式取得，
方便 FastAPI 回傳 JSON。

### 10. 資料庫權限

授予 dev_user 查詢 View 的權限。

```sql
GRANT SELECT
ON public.vd_subclass
TO dev_user;
```

```sql
GRANT SELECT
ON public.vd_objectlist
TO dev_user;
```

```sql
GRANT SELECT
ON public.vd_object
TO dev_user;
```

### 11. 本週心得

Class、Object 與 CO 的設計，
讓分類方式與實際資料可以分開管理。

當同一個物件需要被不同分類使用時，
只需要建立新的關聯，不需要重複複製資料。

這個概念可以應用在後續的資料集管理、
模型管理及實驗目錄設計。

---

## W06：Authentication、JWT 與受保護 API

### 1. 學習目標

- 了解 Authentication 與 Authorization。
- 建立 Member 資料表。
- 練習 JWT 建立及驗證。
- 透過 Cookie 傳遞 Access Token。
- 使用 Depends 保護 API。
- 使用 Repository 管理會員資料庫操作。

### 2. Authentication 與 Authorization

| 名稱 | 中文 | 用途 |
|---|---|---|
| Authentication | 身分驗證 | 確認使用者是誰 |
| Authorization | 授權 | 確認使用者可以使用哪些功能 |

例如：

使用者成功登入代表完成身分驗證，
但是否可以讀取其他使用者的實驗資料，
仍需要另外進行權限判斷。

### 3. OAuth、OIDC 與 JWT

| 技術 | 用途 |
|---|---|
| OAuth 2.0 | 授權應用程式存取資源 |
| OpenID Connect | 在 OAuth 2.0 基礎上提供身分驗證 |
| JWT | 用來傳遞具有簽章等保護的資訊 |

本階段練習 DB 後端的 JWT 身分驗證機制。

### 4. Member Table

```sql
CREATE TABLE IF NOT EXISTS member (
    mid bigint GENERATED BY DEFAULT AS IDENTITY,
    google_sub varchar(255) NOT NULL,
    email varchar(255) NOT NULL,
    name varchar(255),
    is_active boolean NOT NULL DEFAULT true,
    created_at timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login timestamp,

    CONSTRAINT pk_member
        PRIMARY KEY (mid),

    CONSTRAINT uq_member_google_sub
        UNIQUE (google_sub)
);
```

欄位說明：

| Column | 用途 |
|---|---|
| mid | 平台內部會員編號 |
| google_sub | Google 帳號識別碼 |
| email | 電子郵件 |
| name | 使用者名稱 |
| is_active | 會員啟用狀態 |
| created_at | 建立時間 |
| last_login | 最後登入時間 |

google_sub 用來辨識相同的 Google 身分，
mid 則是平台內部使用的會員識別碼。

### 5. Member Repository

檔案：

```text
api/app/repositories/member.py
```

主要函式：

```python
upsert_member()
```

執行邏輯：

```text
取得 google_sub
    ↓
查詢 Member
    ↓
是否已有會員？
    ├── 否：INSERT 新增會員
    └── 是：UPDATE 會員資料
    ↓
Commit
    ↓
Refresh
    ↓
回傳 Member
```

查詢會員：

```python
member = (
    db.query(Member)
    .filter(Member.google_sub == google_sub)
    .first()
)
```

查詢啟用中的會員：

```python
get_active_member_by_id()
```

主要條件：

```python
Member.mid == member_id
Member.is_active.is_(True)
```

### 6. Member Database 權限

```sql
GRANT SELECT, INSERT, UPDATE
ON TABLE public.member
TO dev_user;
```

一般應用程式需要新增、查詢及更新會員，
不需要因此取得資料庫管理員權限。

查看權限：

```sql
\dp public.member
```

### 7. JWT（JSON Web Token）

JWT 主要包含三個部分：

```text
Header.Payload.Signature
```

| 組成 | 用途 |
|---|---|
| Header | Token 類型及簽章演算法 |
| Payload | 需要傳遞的資訊 |
| Signature | 驗證 Token 是否遭到竄改 |

本專案 DB 的 JWT Payload 包含：

| 欄位 | 說明 |
|---|---|
| sub | Member ID |
| iat | Token 建立時間 |
| exp | Token 到期時間 |

建立 Token：

```python
payload = {
    "sub": str(member_id),
    "iat": now,
    "exp": now + timedelta(
        seconds=ACCESS_TOKEN_EXPIRE_SECONDS
    ),
}

token = jwt.encode(
    payload,
    JWT_SECRET_KEY,
    algorithm=JWT_ALGORITHM,
)
```

驗證 Token：

```python
payload = jwt.decode(
    token,
    JWT_SECRET_KEY,
    algorithms=[JWT_ALGORITHM],
)
```

JWT_SECRET_KEY 由環境變數提供。

### 8. Cookie 與目前登入會員

從 Request Cookie 取得 Access Token：

```python
token = request.cookies.get("access_token")
```

未取得 Token 時回傳：

```python
raise HTTPException(
    status_code=401,
    detail="Not authenticated"
)
```

get_current_member() 主要執行以下檢查：

1. 是否具有 access_token Cookie。
2. JWT 簽章是否正確。
3. Token 是否已經過期。
4. Member ID 是否存在。
5. 會員帳號是否啟用。

通過驗證後，將會員編號暫存於：

```python
request.state.member_id = member_id
```

此資料只屬於目前這一次 Request。

### 9. Depends 與 Router 保護

```python
router = APIRouter(
    prefix="/notes",
    tags=["notes"],
    dependencies=[Depends(get_current_member)]
)
```

設定於 Router 層級後，
其下的 API 都需要先通過 get_current_member()。

目前 DB 身分查詢 API：

```text
GET /api/auth/me
```

透過 Depends 取得目前登入會員：

```python
current_member: Member = Depends(get_current_member)
```

### 10. 本週驗收

- 建立 Member 資料表。
- 建立 JWT 產生及驗證函式。
- 建立 get_current_member()。
- 使用 Depends 保護 API。
- 測試未登入時的 401 回應。
- 確認 Member 資料表權限。

### 11. 本週心得

身分驗證不能只依靠前端是否顯示登入按鈕，
後端也需要確認每一次受保護的 API Request。

另外，Google 提供的外部身分識別碼，
與平台內部管理會員所使用的 MID，
具有不同的用途。

---

## W07：EER Model 與 AI4I 測試資料

### 1. 學習目標

- 了解 Enhanced Entity-Relationship Model。
- 建立 PostgreSQL Schema。
- 練習父類別與子類別設計。
- 使用 Shared Primary Key。
- 建立 Dataset、Model 及 AnalysisRun。
- 使用 AI 協助產生 SQL 測試資料。

### 2. Database 與 Schema

Database 是資料庫本身，
Schema 用來管理同一個 Database 中不同用途的資料表與物件。

```text
fastapi_dev
├── public
└── process_eer
```

建立專題 Schema：

```sql
CREATE SCHEMA IF NOT EXISTS process_eer;
```

設定查詢順序：

```sql
SET search_path TO process_eer, public;
```

查看目前設定：

```sql
SHOW search_path;
```

當 SQL 沒有指定 Schema 時，
PostgreSQL 會依照 search_path 順序尋找對應物件。

因此，在具有相同資料表名稱的情況下，
可以直接指定完整名稱。

```sql
SELECT * FROM public.object;
```

```sql
SELECT * FROM process_eer.object;
```

### 3. EER Model

EER Model 在 ER Model 的基礎上，
加入父類別、子類別及繼承等概念。

本週實作的專題資料表：

```text
Object
├── Dataset
├── Model
└── AnalysisRun
```

Object 負責保存共用的物件識別碼及建立時間，
子類別則保存各自的專屬屬性。

### 4. Object Table

```sql
CREATE TABLE IF NOT EXISTS process_eer.object (
    oid bigint GENERATED BY DEFAULT AS IDENTITY,
    object_type varchar(50) NOT NULL,
    created_at timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_object
        PRIMARY KEY (oid)
);
```

OID 由 PostgreSQL 自動產生。

### 5. Shared Primary Key

子類別沿用父類別的 OID，
作為自己的 Primary Key 及 Foreign Key。

例如：

```text
Object
OID = 101

Dataset
OID = 101
```

兩筆資料描述的是相同物件，
只是分別保存共用屬性及專屬屬性。

因此，不需要另外建立一組新的 Dataset 識別碼。

### 6. Dataset Table

```sql
CREATE TABLE IF NOT EXISTS process_eer.dataset (
    oid bigint NOT NULL,
    dataset_name varchar(100) NOT NULL,
    source varchar(100),
    version varchar(50),
    description text,

    CONSTRAINT pk_dataset
        PRIMARY KEY (oid),

    CONSTRAINT fk_dataset_object
        FOREIGN KEY (oid)
        REFERENCES process_eer.object (oid)
);
```

主要記錄資料集名稱、來源、版本及說明。

目前測試資料集：

```text
AI4I 2020
```

### 7. Model Table

```sql
CREATE TABLE IF NOT EXISTS process_eer.model (
    oid bigint NOT NULL,
    model_name varchar(100) NOT NULL,
    algorithm varchar(100) NOT NULL,
    version varchar(50),
    description text,

    CONSTRAINT pk_model
        PRIMARY KEY (oid),

    CONSTRAINT fk_model_object
        FOREIGN KEY (oid)
        REFERENCES process_eer.object (oid)
);
```

主要記錄模型名稱、演算法、版本及說明。

目前測試模型：

```text
AI4I Failure Predictor
Logistic Regression
```

### 8. AnalysisRun Table

```sql
CREATE TABLE IF NOT EXISTS process_eer.analysis_run (
    oid bigint NOT NULL,
    dataset_oid bigint NOT NULL,
    model_oid bigint NOT NULL,
    threshold numeric(5,4),
    run_time timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status varchar(50),

    CONSTRAINT pk_analysis_run
        PRIMARY KEY (oid),

    CONSTRAINT fk_analysis_run_object
        FOREIGN KEY (oid)
        REFERENCES process_eer.object (oid),

    CONSTRAINT fk_analysis_run_dataset
        FOREIGN KEY (dataset_oid)
        REFERENCES process_eer.dataset (oid),

    CONSTRAINT fk_analysis_run_model
        FOREIGN KEY (model_oid)
        REFERENCES process_eer.model (oid)
);
```

欄位說明：

| Column | 用途 |
|---|---|
| oid | 本次分析執行識別碼 |
| dataset_oid | 使用的資料集 |
| model_oid | 使用的模型 |
| threshold | 分類門檻值 |
| run_time | 執行時間 |
| status | 執行狀態 |

### 9. Dataset 與 Model 的關係

同一份資料集可以搭配不同模型，
同一個模型也可以應用於不同且相容的資料集。

因此 Dataset 與 Model 概念上為多對多關係，
並透過 AnalysisRun 記錄每一次執行。

```text
Dataset 1 ── N AnalysisRun N ── 1 Model
```

即使使用相同的 Dataset 與 Model，
仍可以透過不同的 AnalysisRun OID 保存多次分析。

### 10. 使用 RETURNING 取得 OID

```sql
WITH new_object AS (
    INSERT INTO process_eer.object (object_type)
    VALUES ('dataset')
    RETURNING oid
)
INSERT INTO process_eer.dataset (
    oid,
    dataset_name,
    version
)
SELECT
    oid,
    'Example Dataset',
    'v1'
FROM new_object;
```

以上為操作示例。

透過 RETURNING oid 取得新增物件的識別碼，
再將相同的 OID 寫入 Dataset。

### 11. JOIN 驗證資料關係

```sql
SELECT
    r.oid AS run_oid,
    d.dataset_name,
    m.model_name,
    r.threshold,
    r.run_time,
    r.status
FROM process_eer.analysis_run AS r
JOIN process_eer.dataset AS d
    ON r.dataset_oid = d.oid
JOIN process_eer.model AS m
    ON r.model_oid = m.oid
ORDER BY r.run_time DESC;
```

透過 JOIN，可以同時取得：

- 分析執行編號。
- 資料集名稱。
- 模型名稱。
- 分類門檻值。
- 執行時間。
- 執行狀態。

### 12. AI Gen Data

使用 AI 協助建立 SQL 測試資料：

```text
psql/process_eer.sql
psql/process_vdata.sql
```

process_eer.sql 負責建立 Schema 及資料表。

process_vdata.sql 負責新增資料集、
模型及分析執行測試紀錄。

透過 WHERE NOT EXISTS，
在依序重新執行測試資料腳本時，
減少重複新增相同測試資料的情況。

這些測試資料主要用來驗證資料表關聯，
並非實際機器學習模型的訓練結果。

### 13. Encoding

在部分 SQL Script 開頭設定：

```sql
\encoding UTF8
```

確認 psql 使用 UTF-8 解讀檔案，
並搭配編輯器的 UTF-8 檔案編碼，
避免中文內容出現亂碼。

### 14. 本週驗收

```sql
\dt process_eer.*
```

```sql
SELECT * FROM process_eer.object;
```

```sql
SELECT * FROM process_eer.dataset;
```

```sql
SELECT * FROM process_eer.model;
```

```sql
SELECT * FROM process_eer.analysis_run;
```

透過資料表查詢及 JOIN，
確認父類別、子類別及外鍵關係。

### 15. 本週心得

EER Model 可以將不同類型的資料，
透過共同的 Object 架構進行管理。

當資料集、模型及分析紀錄都具有自己的物件識別碼時，
就可以透過外鍵將相關資料連接起來。

這樣的設計也為後續重複執行實驗、
保存不同設定及比較結果提供基礎。

---

## W08：Schema 與 Reuse Data Views

### 1. 學習目標

- 了解 PostgreSQL Schema 管理方式。
- 使用 View 整理重複查詢。
- 計算分類下的物件數量。
- 使用 Repository 重複利用查詢函式。
- 建立 Root API。

### 2. Schema 查詢

查看所有 Schema：

```sql
\dn
```

查看指定 Schema 的資料表：

```sql
\dt public.*
```

```sql
\dt process_eer.*
```

查看指定 Schema 的 View：

```sql
\dv public.*
```

查看目前的 Database：

```sql
SELECT current_database();
```

查看目前使用者：

```sql
SELECT current_user;
```

### 3. public 與 process_eer

| Schema | 主要用途 |
|---|---|
| public | 課程基礎資料表、會員、分類及物件管理 |
| process_eer | 製程異常分析平台的 EER 實作 |

目前兩個 Schema 中都有名稱為 object 的資料表，
但實際上是兩張不同的資料表。

```text
public.object
process_eer.object
```

即使兩張資料表中的 OID 數字相同，
也不代表它們是同一個物件。

後續需要配合正式平台設計，
統一物件識別或建立明確的對應關係。

### 4. 更新 vd_subclass

本週在原有下層分類查詢中，
加入各分類直接關聯的 Object 數量。

查詢邏輯：

```sql
SELECT
    p.cid AS pcid,
    p.name AS parent_name,
    c.cid,
    c.name AS child_name,
    COUNT(co.cid) AS n
FROM public.class AS p
JOIN public.inheritance AS i
    ON p.cid = i.pcid
JOIN public.class AS c
    ON c.cid = i.ccid
LEFT JOIN public.co AS co
    ON c.cid = co.cid
GROUP BY
    p.cid,
    p.name,
    c.cid,
    c.name;
```

其中：

```sql
COUNT(co.cid) AS n
```

表示每個 Child Class 直接關聯的物件數量。

使用 LEFT JOIN 的原因是，
即使某個分類尚未加入任何 Object，
仍然需要顯示該分類。

沒有物件時：

```text
n = 0
```

此查詢只計算直接放在該分類中的物件，
不包含更下層目錄中的物件。

原課程筆記已記錄 n 欄位的 View 更新方式，
重新建立資料庫時需確認實際 View 定義是否已同步更新。

### 5. Repository Reuse

檔案：

```text
api/app/repositories/subclass.py
```

將資料庫查詢邏輯集中至 Repository：

```python
get_subclasses_by_pcid()
```

依照 PCID 取得下層分類。

```python
get_objects_by_cid()
```

依照 CID 取得該分類中的物件清單。

```python
get_object_by_oid()
```

依照 OID 取得單一物件詳細資料。

### 6. Root API

檔案：

```text
api/app/api/root.py
```

```python
@router.get("")
def get_root(db: Session = Depends(get_db)):
    return get_subclasses_by_pcid(db, 0)
```

因為 Root 的 CID 為 0，
所以可以直接重複使用原本的分類查詢函式。

完整 API：

```text
GET /api/root
```

### 7. View 與 Repository 的分工

| 元件 | 用途 |
|---|---|
| View | 整理資料庫中的關聯及查詢結果 |
| Repository | 管理 Python 資料庫操作 |
| Router | 接收 API 請求及參數 |
| FastAPI | 回傳 JSON Response |

### 8. 本週心得

Reuse 的概念不只應用在資料庫物件，
也可以應用在 Python 程式中。

例如 Root API 和 Subclass API 都需要查詢子目錄，
因此可以共用 get_subclasses_by_pcid()，
不需要在不同的 Router 重複撰寫相同 SQL。

---

## W09：進階查詢、分頁、篩選與搜尋

### 1. 學習目標

- 使用 LIMIT 與 OFFSET 進行分頁。
- 使用 Query Parameters 傳遞查詢條件。
- 使用 WHERE 進行篩選。
- 使用 ILIKE 進行關鍵字搜尋。
- 使用 SQL Parameter Binding。

### 2. Pagination（分頁）

當資料筆數增加時，
一次回傳全部資料可能增加資料傳輸及前端顯示負擔。

因此，透過 LIMIT 與 OFFSET，
每次只取得指定範圍的資料。

```sql
SELECT *
FROM public.vd_objectlist
WHERE cid = 2
ORDER BY oid
LIMIT 10
OFFSET 0;
```

| SQL | 功能 |
|---|---|
| ORDER BY | 指定資料排列順序 |
| LIMIT | 限制回傳筆數 |
| OFFSET | 略過前面指定筆數 |

### 3. OFFSET 計算方式

```python
offset = (page - 1) * page_size
```

假設每頁顯示 10 筆：

| Page | Page Size | Offset | 資料範圍 |
|---|---|---|---|
| 1 | 10 | 0 | 1～10 |
| 2 | 10 | 10 | 11～20 |
| 3 | 10 | 20 | 21～30 |

### 4. FastAPI Query Parameters

```python
page: int = Query(1, ge=1)

page_size: int = Query(2, ge=1, le=100)
```

| 設定 | 說明 |
|---|---|
| 1 | page 預設從第 1 頁開始 |
| 2 | 目前課程範例預設每頁 2 筆 |
| ge=1 | 不得小於 1 |
| le=100 | 不得大於 100 |

API 呼叫範例：

```text
GET /api/subclass/objectlist/cid/2?page=1&page_size=10
```

當輸入不符合限制的參數時，
FastAPI 會進行資料驗證並回傳 422。

### 5. Filtering（篩選）

透過 class_name 指定分類名稱。

```sql
SELECT *
FROM public.vd_objectlist
WHERE cid = 2
AND class_name = '資料管理'
ORDER BY oid;
```

API 範例：

```text
GET /api/subclass/objectlist/cid/2?class_name=資料管理
```

### 6. Search（搜尋）

使用 PostgreSQL ILIKE 進行不區分大小寫的搜尋。

```sql
SELECT *
FROM public.vd_objectlist
WHERE object_title ILIKE '%資料%';
```

百分比符號 `%` 表示可以包含任意長度的字元。

API 範例：

```text
GET /api/subclass/objectlist/cid/2?search=資料
```

### 7. Parameter Binding

透過 SQLAlchemy 的參數綁定方式傳遞資料。

```python
sql = """
    SELECT *
    FROM public.vd_objectlist
    WHERE cid = :cid
    ORDER BY oid
    LIMIT :page_size
    OFFSET :offset
"""

params = {
    "cid": cid,
    "page_size": page_size,
    "offset": offset
}

result = db.execute(text(sql), params)

return result.mappings().all()
```

將 SQL 指令與查詢值分開傳遞，
避免直接將使用者輸入的內容拼接成 SQL 指令。

### 8. 分頁、篩選及搜尋整合

API 設計範例：

```text
GET /api/subclass/objectlist/cid/2?page=1&page_size=10&class_name=資料管理&search=資料
```

執行流程：

```text
取得 Query Parameters
    ↓
驗證 page 與 page_size
    ↓
計算 OFFSET
    ↓
加入篩選及搜尋條件
    ↓
執行 SQL
    ↓
回傳指定範圍的資料
```

### 9. 本週心得

分頁功能可以應用在後續的 CSV 資料預覽、
資料集清單及實驗歷史紀錄。

透過後端控制每次回傳的資料量，
讓前端不需要一次取得全部資料再進行分頁。

---

## W10：錯誤處理、Logging 與 Middleware

### 1. 學習目標

- 統一 API 錯誤回傳格式。
- 了解 Middleware 的執行流程。
- 建立 Request ID。
- 建立 API Session。
- 將 API 操作紀錄保存至 PostgreSQL。
- 使用 SQL 分析錯誤及 API 執行時間。

### 2. Exception Handling

常見 HTTP Status Code：

| Code | 說明 |
|---|---|
| 200 | Request 成功 |
| 401 | 未通過身分驗證 |
| 403 | 沒有操作權限 |
| 404 | 找不到指定資源 |
| 422 | Request 資料驗證失敗 |
| 500 | 伺服器內部錯誤 |

建立共用錯誤回傳格式：

```python
def error_response(
    request: Request,
    status: int,
    code: str,
    message: str
):
    request.state.error_code = code
    request.state.error_message = message

    return JSONResponse(
        status_code=status,
        content={
            "success": False,
            "error": {
                "code": code,
                "message": message
            }
        }
    )
```

錯誤回傳範例：

```json
{
    "success": false,
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "請求參數驗證失敗"
    }
}
```

讓前端可以使用一致的方式處理錯誤內容。

### 3. Middleware

Middleware 可以在 Request 進入 API 前，
以及 Response 回傳前執行共用處理。

主要執行流程：

```text
Request
    ↓
Middleware
    ↓
建立 Request ID
    ↓
取得 Session ID
    ↓
執行 API
    ↓
取得 Response
    ↓
計算執行時間
    ↓
安排背景紀錄
    ↓
Response
```

### 4. Request ID

每一次 Request 都會產生新的 UUID。

```python
request.state.request_id = uuid.uuid4()
```

將 Request ID 加入 Response Header。

```python
response.headers["X-Request-ID"] = str(
    request.state.request_id
)
```

當 API 發生問題時，
可以透過 Request ID 尋找對應的 Log。

### 5. Session ID

從 Cookie 取得目前的 Session ID：

```python
session_id = request.cookies.get("api_session")
```

如果沒有 Session ID，則建立新的 UUID。

```python
if session_id is None:
    session_id = str(uuid.uuid4())
```

將 Session ID 儲存至 Cookie：

```python
response.set_cookie(
    key="api_session",
    value=session_id,
    httponly=True,
    samesite="lax"
)
```

Request ID 與 Session ID 的差異：

| 識別碼 | 用途 |
|---|---|
| Request ID | 識別單一次 HTTP Request |
| Session ID | 識別同一個瀏覽器工作階段 |
| Member ID | 識別平台會員 |

api_session 主要用於操作紀錄追蹤，
不等同於 JWT Access Token。

### 6. API 執行時間

```python
start = time.perf_counter()
```

執行 API：

```python
response = await call_next(request)
```

計算經過時間：

```python
duration = (time.perf_counter() - start) * 1000
```

將秒數轉換成毫秒，
用來觀察 API 的執行時間。

### 7. PostgreSQL API Logging

使用以下資料表：

```text
public.api_sessions
public.api_logs
```

api_sessions 主要記錄：

- Session ID
- Member ID
- IP
- Last Seen Time

api_logs 主要記錄：

- Session ID
- Request ID
- HTTP Method
- Request Path
- Status Code
- Duration
- Error Code
- Message

資料關係：

```text
Member
    1
    │
    N
API Session
    1
    │
    N
API Log
```

一位會員可以具有多次 Session，
一個 Session 可以包含多筆 Request 紀錄。

尚未登入的 Session 可以沒有對應的 Member ID。

### 8. Background Logging

檔案：

```text
api/app/logging_db.py
```

使用 BackgroundTasks：

```python
tasks = BackgroundTasks()

tasks.add_task(
    save_session,
    session_id,
    client_ip,
    request.state.member_id
)

tasks.add_task(
    save_log,
    log_data
)

response.background = tasks
```

先安排 Session 保存，
再安排 API Log 寫入。

透過背景工作，
讓紀錄操作可以在送出 Response 後執行。

### 9. Session 更新

使用 PostgreSQL ON CONFLICT，
避免同一個 Session 重複新增資料。

```sql
INSERT INTO public.api_sessions (
    id,
    mid,
    ip
)
VALUES (%s, %s, %s)
ON CONFLICT (id)
DO UPDATE SET
    mid = COALESCE(
        EXCLUDED.mid,
        api_sessions.mid
    ),
    last_seen_at = NOW();
```

以上為 psycopg 使用的參數化 SQL。

| 關鍵字 | 用途 |
|---|---|
| ON CONFLICT | 發生唯一性衝突時進行指定處理 |
| EXCLUDED | 本次原本準備新增的資料 |
| COALESCE | 取得第一個非 NULL 的值 |
| NOW() | 取得目前交易時間 |

### 10. API Log 查詢

查詢最近 20 筆 API 紀錄：

```sql
SELECT *
FROM public.api_logs
ORDER BY created_at DESC
LIMIT 20;
```

查詢錯誤紀錄：

```sql
SELECT *
FROM public.api_logs
WHERE status_code >= 400
ORDER BY created_at DESC;
```

統計各 API 的錯誤次數：

```sql
SELECT
    path,
    status_code,
    COUNT(*) AS error_count
FROM public.api_logs
WHERE status_code >= 400
GROUP BY path, status_code
ORDER BY error_count DESC;
```

統計 API 平均執行時間：

```sql
SELECT
    path,
    COUNT(*) AS requests,
    ROUND(
        AVG(duration_ms)::numeric,
        2
    ) AS avg_ms
FROM public.api_logs
GROUP BY path
ORDER BY avg_ms DESC;
```

### 11. 本週驗收

- API 能回傳統一格式的錯誤訊息。
- 每一次 Request 具有 Request ID。
- 可以透過 Session ID 追蹤不同 API Request。
- PostgreSQL 可以保存 API Session 及 Log。
- 可以查詢錯誤次數及平均執行時間。

### 12. 本週心得

Middleware 可以將多個 API 都需要執行的工作集中管理，
例如產生 Request ID、計算執行時間及建立操作紀錄。

當平台出現問題時，
除了查看終端機的錯誤訊息，
也可以透過 PostgreSQL 中保存的 Log，
進一步確認發生問題的 API 及時間。

---

## W11：專案本機執行環境與部署準備

### 1. 學習目標

- 整理目前專案執行環境。
- 確認 Python 套件管理方式。
- 確認 PostgreSQL 資料庫連線。
- 使用環境變數管理應用程式設定。
- 簡化 FastAPI 啟動流程。
- 為後續 WEB 與 DB 整合做準備。

### 2. 本機執行環境

| 項目 | 使用技術 |
|---|---|
| Operating System | Windows 11 |
| Programming Language | Python 3.12 |
| Virtual Environment | venv |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database Driver | psycopg |
| Development Tool | VS Code |

目前專案採用本機執行方式，
尚未導入 Docker 容器化部署。

### 3. Python Virtual Environment

建立虛擬環境：

```powershell
python -m venv venv
```

安裝套件：

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

查看目前虛擬環境的 Python 版本：

```powershell
.\venv\Scripts\python.exe --version
```

查看已安裝套件：

```powershell
.\venv\Scripts\python.exe -m pip list
```

直接指定虛擬環境中的 Python，
可以在尚未執行 Activate.ps1 的情況下使用該環境。

### 4. Environment Variables

透過 python-dotenv 載入環境變數。

```python
import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
```

DB 專案使用的環境變數包含：

| 環境變數 | 用途 |
|---|---|
| DATABASE_URL | PostgreSQL 連線資訊 |
| JWT_SECRET_KEY | JWT 簽章與驗證金鑰 |
| ACCESS_TOKEN_EXPIRE_SECONDS | Token 有效時間 |

將程式與環境設定分開管理，
更換電腦或資料庫環境時，
可以調整設定而不需要直接修改程式內容。

### 5. 使用 run.bat 啟動後端

進入 DB/api 目錄：

```powershell
cd api
```

執行：

```powershell
.\run.bat
```

run.bat 透過 %~dp0 找到批次檔所在位置，
並使用該專案 venv 中的 Python 啟動 Uvicorn。

當終端機出現：

```text
Application startup complete.
```

代表 FastAPI 已完成應用程式啟動。

### 6. PostgreSQL 連線確認

查看目前 Database：

```sql
SELECT current_database();
```

查看目前資料庫使用者：

```sql
SELECT current_user;
```

查看資料庫角色：

```sql
\du
```

查看會員資料表：

```sql
\d public.member
```

查看會員資料表權限：

```sql
\dp public.member
```

查看專題 Schema：

```sql
\dt process_eer.*
```

### 7. 最小權限原則

本專案將資料庫管理者與一般應用程式帳號分開。

| Role | 用途 |
|---|---|
| postgres | 資料庫管理及權限設定 |
| dev_user | 應用程式資料操作 |

常見資料庫權限：

| Privilege | 用途 |
|---|---|
| SELECT | 查詢資料 |
| INSERT | 新增資料 |
| UPDATE | 更新資料 |
| DELETE | 刪除資料 |
| USAGE | 使用指定 Schema 等物件 |

根據 API 實際功能需求，
只授予必要的資料庫操作權限。

### 8. Git 版本管理

透過 .gitignore 排除以下檔案：

```gitignore
venv/
__pycache__/
.env
```

| 項目 | 排除原因 |
|---|---|
| venv | 可透過 requirements.txt 重新建立 |
| __pycache__ | Python 自動產生的快取 |
| .env | 包含資料庫連線及金鑰等設定 |

確認 .env 是否受到 Git 忽略：

```powershell
git check-ignore -v api/.env
```

以上指令從 DB Repository 根目錄執行。

### 9. 本週驗收

- DB 可以透過 run.bat 啟動。
- FastAPI 可以正常載入 app.main:app。
- Python 虛擬環境可以正常執行。
- PostgreSQL 可以正常連線及查詢。
- 應用程式可以讀取環境變數。
- Git 版本管理排除 .env。

### 10. 本週心得

透過整理專案執行環境，
我進一步了解 Python venv、FastAPI、Uvicorn、
SQLAlchemy 與 PostgreSQL 之間的分工。

在實際開發過程中，也發現啟動方式、
套件版本、環境變數及資料庫權限，
都會影響系統能否正常運作。

因此，除了完成功能之外，
也需要建立清楚的環境設定及啟動流程，
方便後續進行前後端整合與其他電腦的環境重建。

---

---

## W12：WEB 與 DB API 整合

### 1. 服務分離

為了讓 WEB 與 DB FastAPI 可以同時執行，調整服務 Port。

| Service | Port | 用途 |
|---|---|---|
| WEB | 7777 | 網站與前端請求處理 |
| DB API | 7778 | 後端 API 與資料存取 |
| PostgreSQL | 5432 | 資料儲存 |

### 2. 建立 Summary Router

新增檔案：

```text
api/app/api/summary.py
```

使用 APIRouter 管理摘要相關 API。

```python
router = APIRouter(
    prefix="/summary",
    tags=["summary"]
)
```

於 main.py 註冊：

```python
app.include_router(summary.router, prefix="/api")
```

### 3. API Endpoints

| Method | Endpoint | 功能 |
|---|---|---|
| GET | /api/summary | 取得首頁摘要卡片 |
| GET | /api/summary/{element_id} | 取得指定卡片詳細資訊 |

### 4. WEB 與 DB 串接流程

1. summarycard.js 使用 fetch() 發送請求。
2. WEB/server.py 接收請求。
3. 呼叫 fetch_db_api()。
4. 透過 httpx.AsyncClient 向 DB API 發送請求。
5. DB 的 main.py 將請求交由 Summary Router 處理。
6. summary.py 回傳 JSON。
7. WEB 將資料回傳至瀏覽器。
8. JavaScript 更新 DOM。

### 5. 目前實作範圍

本階段主要完成 WEB 與 DB API 的服務串接。

Summary API 目前使用 Python Dictionary 提供固定摘要資料，尚未直接查詢 PostgreSQL。

---

## W13：分析歷史紀錄與 PostgreSQL 整合

### 1. 建立分析歷史紀錄資料表

新增檔案：

```text
psql/analysis_history.sql
```

建立於 process_eer Schema。

```sql
CREATE TABLE IF NOT EXISTS process_eer.web_analysis_history (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_sub text NOT NULL,
    file_name text NOT NULL,
    engineer_note text NOT NULL DEFAULT '',
    result jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### 2. 欄位設計

| Column | Data Type | 說明 |
|---|---|---|
| run_id | bigint | 分析紀錄唯一識別碼 |
| owner_sub | text | Google 帳號識別碼 |
| file_name | text | 上傳的 CSV 檔案名稱 |
| engineer_note | text | 工程師備註 |
| result | jsonb | 模型推論結果 |
| created_at | timestamptz | 紀錄建立時間 |

run_id 由 PostgreSQL 自動產生，每次成功保存分析結果時建立一筆新的紀錄。

### 3. JSONB 分析結果

由於分析結果包含一般數值、陣列及巢狀資料，因此使用 JSONB 保存目前模型推論的結果。

主要內容包含：

| 欄位 | 說明 |
|---|---|
| row_count | 分析資料筆數 |
| flagged_count | 疑似故障筆數 |
| threshold | 判定門檻 |
| top_flagged | 優先排查紀錄 |
| top_factors | 可疑因子與量測值，位於個別排查紀錄內 |

查詢 JSONB 欄位範例：

```sql
SELECT
    run_id,
    file_name,
    result ->> 'row_count' AS row_count,
    result ->> 'flagged_count' AS flagged_count,
    result ->> 'threshold' AS threshold
FROM process_eer.web_analysis_history
ORDER BY run_id DESC;
```

### 4. 資料庫權限設定

依照最小權限原則，授予應用程式帳號必要的操作權限。

```sql
GRANT USAGE ON SCHEMA process_eer TO dev_user;

GRANT SELECT, INSERT
ON TABLE process_eer.web_analysis_history
TO dev_user;
```

| Permission | 用途 |
|---|---|
| USAGE | 存取指定 Schema |
| SELECT | 查詢歷史紀錄 |
| INSERT | 新增分析紀錄 |

目前未額外授予此資料表的 UPDATE 與 DELETE 權限。

### 5. 新增分析紀錄

WEB/server.py 使用 psycopg 連接 PostgreSQL。

透過環境變數 HISTORY_DATABASE_URL 取得資料庫連線設定。

相關函式：

```python
save_analysis_history(
    owner_sub,
    file_name,
    engineer_note,
    result
)
```

執行 SQL：

```sql
INSERT INTO process_eer.web_analysis_history
    (owner_sub, file_name, engineer_note, result)
VALUES
    (%s, %s, %s, %s)
RETURNING run_id;
```

透過 Jsonb(result) 將 Python Dictionary 轉換為 PostgreSQL JSONB 可接受的資料格式。

使用 RETURNING run_id 取得資料庫自動產生的分析紀錄 ID。

### 6. 查詢個人歷史紀錄

API Endpoint：

```http
GET /api/analysis/history
```

透過 Depends(require_google_login) 確認使用者登入狀態。

從 Session 中取得 Google 帳號識別碼：

```python
request.session["google_sub"]
```

執行參數化查詢：

```sql
SELECT
    run_id,
    file_name,
    engineer_note,
    result,
    created_at
FROM process_eer.web_analysis_history
WHERE owner_sub = %s
ORDER BY run_id DESC
LIMIT 20;
```

查詢目前登入者最近保存的 20 筆分析紀錄。

### 7. 分析結果儲存狀態

模型推論完成後，系統嘗試將結果保存至 PostgreSQL。

| 回傳欄位 | 說明 |
|---|---|
| history_saved | 是否成功保存分析紀錄 |
| run_id | 成功保存後取得的識別碼 |

若歷史紀錄資料庫未設定或儲存失敗，仍可回傳模型推論結果，並透過 history_saved 告知前端儲存狀態。

### 8. 資料庫驗證

查看資料表結構：

```sql
\d process_eer.web_analysis_history
```

查看資料表權限：

```sql
\dp process_eer.web_analysis_history
```

查看最近五筆分析紀錄：

```sql
SELECT
    run_id,
    file_name,
    created_at
FROM process_eer.web_analysis_history
ORDER BY run_id DESC
LIMIT 5;
```

透過網站執行分析後，再使用 PostgreSQL 查詢最新紀錄，確認資料成功保存。

### 9. 後續改善方向

目前 web_analysis_history 為獨立的分析紀錄資料表，由 WEB FastAPI 直接存取 PostgreSQL。

後續將配合平台 EER Model，整合 Dataset、Model 與 DM Relation，使每次分析能夠對應實際使用的資料集、模型、實驗參數及結果。

---

## W14：Google 登入與會員資料同步

### 1. 會員資料表

使用 public.member 保存 Google 登入會員資訊。

| Column | Data Type | 說明 |
|---|---|---|
| mid | bigint | 會員唯一識別碼（PK） |
| google_sub | varchar(255) | Google 帳號識別碼（Unique） |
| email | varchar(255) | 會員電子信箱 |
| name | varchar(255) | 會員名稱 |
| is_active | boolean | 帳號啟用狀態 |
| created_at | timestamp | 建立時間 |
| last_login | timestamp | 最後登入時間 |

### 2. 後端程式分工

| 檔案 | 用途 |
|---|---|
| api/app/api/auth.py | 會員同步 API 與內部金鑰驗證 |
| api/app/schemas/member.py | Request 與 Response 資料格式 |
| api/app/models/member.py | Member ORM Model |
| api/app/repositories/member.py | 會員新增、查詢及更新 |
| api/app/core/database.py | 資料庫連線與 Session 管理 |

### 3. 會員同步 API

```http
POST /api/auth/sync
```

WEB 完成 Google 身分驗證後，透過 HTTP Request 傳送會員資料。

Request：

```json
{
    "google_sub": "example_google_sub",
    "email": "example@example.com",
    "name": "Example"
}
```

Response 範例：

```json
{
    "mid": 2,
    "is_active": true
}
```

使用 MemberSyncRequest 與 MemberSyncResponse 定義資料格式。

### 4. Internal API Key

透過 HTTP Header 傳送 X-Internal-Key。

DB 使用 verify_internal_key() 及 secrets.compare_digest() 比對環境變數中的金鑰。

若金鑰不正確，回傳 403 Forbidden。

### 5. 會員新增與更新

使用 upsert_member() 處理會員資料。

```python
member = (
    db.query(Member)
    .filter(Member.google_sub == google_sub)
    .first()
)
```

- 會員不存在：新增 Member，由 PostgreSQL 產生 mid。
- 會員已存在：沿用原本 mid，更新基本資料及 last_login。
- 會員已停用：不更新會員資料，由 API 拒絕登入。

新增或更新後透過 db.commit() 提交交易，並使用 db.refresh() 取得最新資料。

### 6. 資料庫驗證

```sql
SELECT mid, is_active, created_at, last_login
FROM public.member
ORDER BY mid;
```

確認相同 Google 帳號重新登入後，會員編號維持不變，並更新最後登入時間。

### 7. 後續整合

目前 Member 負責平台登入身分管理，後續將依照 EER Model 設計，建立會員與 Object、個人工作區及分析資源之間的對應關係。

## W15：實驗資料庫設計與 WEB 整合

### 1. 資料庫架構調整

根據課堂 Demo 回饋，將原本固定模型預測的平台調整為可自行設定參數的實驗平台，因此資料庫也需要支援相同資料集與模型的多次實驗紀錄。

本週新增以下 SQL 檔案：

| 檔案 | 用途 |
|---|---|
| process_co.sql | 建立分類目錄與實驗物件的關聯 |
| experiment_batch.sql | 建立實驗批次及擴充分析執行紀錄 |
| experiment_directory.sql | 建立實驗目錄及資料集識別機制 |

### 2. EER Model 與物件重用

沿用課堂所學的 Class、Object、Inheritance 與 CO 架構，管理平台的分類目錄及實驗資源。

| 資料表 | 用途 |
|---|---|
| public.class | 保存分類目錄及 CID |
| public.inheritance | 建立父目錄與子目錄關係 |
| process_eer.object | 保存實驗物件及 OID |
| process_eer.co | 建立 Class 與 Object 的多對多關係 |
| process_eer.dataset | 保存資料集資訊 |
| process_eer.model | 保存模型資訊 |

透過 CO 將 Dataset 與 Model 放入實驗分析目錄，讓相同物件可以被不同目錄重用，不需要重複建立資料。

查詢分類目錄與物件的關聯：

```sql
SELECT
    c.cid,
    c.name,
    o.oid,
    o.object_type
FROM process_eer.co co
JOIN public.class c ON co.cid = c.cid
JOIN process_eer.object o ON co.oid = o.oid
ORDER BY c.cid, o.oid;
```

透過 CID 與 OID 連接目錄及物件，確認同一個物件可以出現在不同目錄中。

另外，使用 file_hash 判斷上傳的資料集內容是否相同，若已存在相同雜湊值的資料集，則沿用原本的 Dataset OID。

### 3. 實驗批次與分析執行紀錄

為了支援一次執行多組實驗，新增 experiment_batch，並擴充原本的 analysis_run。

| 資料表 | 用途 |
|---|---|
| experiment_batch | 保存會員、實驗時間、資料切分及共用設定 |
| analysis_run | 保存各組使用的資料集、模型、參數及結果 |

Dataset 與 Model 透過 analysis_run 建立多對多的執行關係，對應 EER Model 中規劃的 DM 關係。

例如使用同一份 AI4I 資料集與 Logistic Regression 模型，分別設定三組不同的實驗參數，系統會建立一個實驗批次及三筆分析執行紀錄。

各組實驗具有獨立的 OID，並透過相同的 batch_id 識別為同一次實驗。

另外使用 PostgreSQL JSONB 保存模型參數、評估指標、高風險樣本及可疑因子，保留後續擴充不同模型的彈性。

### 4. FastAPI 與 WEB 整合

依照課堂的後端分層架構，新增實驗相關程式。

| 檔案 | 用途 |
|---|---|
| api/experiment.py | 接收 API 請求及回傳結果 |
| schemas/experiment.py | 定義及驗證實驗資料格式 |
| repositories/experiment.py | 執行資料庫新增及查詢 |
| main.py | 註冊 Experiment Router |

新增以下 API：

| Method | Endpoint | 功能 |
|---|---|---|
| POST | `/api/experiments` | 保存實驗資料 |
| GET | `/api/experiments` | 查詢實驗歷史紀錄 |

WEB 後端取得登入會員的 member_id，透過內部 API 金鑰呼叫 DB FastAPI。

DB 確認會員狀態後，由 Repository 執行資料庫操作，並透過 commit 及 rollback 管理交易，避免只保存部分實驗資料。

### 5. EER Model 與目前實作範圍

本學期依照原先規劃的 EER Model，優先完成實驗平台所需的分類目錄、物件管理及分析紀錄保存。

目前已實作 Class、Inheritance、Object、CO、Dataset 及 Model，並透過 analysis_run 實現 Dataset 與 Model 之間的 DM 執行關係。

另外，為了支援一次比較多組實驗參數，新增 experiment_batch，將共同的實驗設定與各組分析結果分開管理。

目前會員資料由 public.member 管理，透過 member_id 連接實驗批次；可疑因子則以 JSONB 保存於各組分析結果中。

後續配合研究需求，預計逐步擴充：

- User 與 Object 的繼承關係。
- Feature Object 與 Dataset、Feature 之間的 DF 關係。
- 個人工作區及自訂實驗目錄。
- 多資料集與多模型的交叉實驗。

透過上述設計，未來可以進一步比較不同來源資料集的共同特徵，並提高資料與模型的重用性。

### 6. 實際驗證與學習心得

透過網站執行多組實驗，再使用 PostgreSQL 及 Repository 查詢保存結果。

| Batch ID | 資料集 | 實驗組數 | 訓練次數 |
|---|---|---:|---:|
| 3 | ai4i2020.csv | 3 | 10 |
| 2 | ai4i2020.csv | 2 | 10 |
| 1 | ai4i2020.csv | 2 | 10 |

歷史紀錄依會員編號查詢最近 10 次實驗批次，再取得各批次底下的實驗設定及結果，讓網站可以重新呈現過去的實驗內容。

本週透過實際平台整合，讓我更了解 EER Model 如何應用在資料庫設計中，以及如何透過資料表之間的關聯達到物件重用。

另外，將實驗批次與個別執行紀錄分開管理，也讓後續進行不同參數及模型比較時，可以保留完整的實驗紀錄。