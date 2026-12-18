https://github.com/abelsu70301/process-anomaly-platform-db

# AI 使用與問題排查紀錄

本文件記錄製程異常分析平台（Process Anomaly Platform）在資料庫與後端開發過程中，使用 AI 輔助學習、程式設計、錯誤排查及系統架構規劃的過程。

開發過程以課堂教材為基礎，透過 AI 協助理解程式邏輯、分析錯誤訊息及整理實作方向，再由自己進行程式修改、操作測試及結果確認。

## AI 使用方式

- 協助理解課堂教材與程式執行流程。
- 協助分析 Terminal、Uvicorn 與 PostgreSQL 錯誤訊息。
- 協助理解資料表設計與資料之間的關聯。
- 協助將課堂範例調整為符合專案需求的功能。
- 協助檢查 API、SQL 與資料庫實際執行結果。
- 協助整理開發文件與後續改善方向。

## 開發原則

1. 優先使用課堂教授的技術與設計方式。
2. 依照平台需求選擇適合的功能進行實作。
3. 理解 AI 提供的程式碼後再進行修改。
4. 透過實際執行結果確認修改是否正確。
5. 尚未實作的功能不列入已完成項目。
6. 不將密碼、Token、Secret Key 等敏感資訊放入 Git Repository。

---

## W01：FastAPI 開發環境與 Git

### 1. PowerShell 無法啟動虛擬環境

#### 問題

執行虛擬環境啟動指令：

```powershell
.\venv\Scripts\Activate.ps1
```

出現 PowerShell Execution Policy 限制，無法執行指令碼。

#### AI 協助

協助確認問題來自 PowerShell 的指令碼執行政策，並說明不同 Scope 的影響範圍。

使用以下指令暫時調整目前 PowerShell 工作階段：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

重新執行：

```powershell
.\venv\Scripts\Activate.ps1
```

#### 驗證結果

Terminal 出現：

```text
(venv)
```

確認虛擬環境成功啟動。

### 2. 移動專案後 venv 路徑異常

#### 問題

移動專案資料夾後，原本虛擬環境執行 pip 時出現路徑錯誤。

#### AI 協助

說明虛擬環境內部分檔案會記錄原本的 Python 執行路徑，因此移動專案後可能無法正常使用。

在目前專案位置重新建立虛擬環境：

```powershell
python -m venv venv
```

重新啟動虛擬環境並安裝所需套件。

#### 驗證結果

使用以下指令確認套件安裝位置：

```powershell
python -m pip show fastapi
```

確認 FastAPI 安裝於目前專案的虛擬環境。

### 3. Uvicorn 啟動指令格式錯誤

#### 問題

第一次啟動 FastAPI 時使用：

```powershell
uvicorn app.main.app --reload
```

出現 Import String 格式錯誤。

#### AI 協助

說明 Uvicorn 的啟動格式為：

```text
<module>:<attribute>
```

修正為：

```powershell
uvicorn app.main:app --reload
```

其中：

- `app.main`：Python Module。
- `app`：main.py 中建立的 FastAPI Instance。
- `--reload`：程式修改後自動重新載入。

#### 驗證結果

FastAPI 成功啟動，並可開啟 Swagger UI。

### 4. API 與資料驗證測試

透過課堂範例建立：

```text
GET /health
GET /version
POST /items
```

使用 Swagger UI 測試正常及錯誤輸入，觀察 Request 與 Response。

透過 AI 協助理解 FastAPI 如何搭配 Pydantic 進行資料型別及欄位驗證。

### W01 學習心得

本週了解 Python 虛擬環境、FastAPI、Uvicorn 與 Git 的基本用途。

遇到程式無法啟動時，需要先確認目前目錄、Python 執行環境、套件位置及啟動指令，再判斷是否為程式本身的問題。

---

## W02：PostgreSQL、SQLAlchemy 與 Alembic

### 1. ORM 預設值與資料庫預設值不同

#### 問題

在 Note ORM Model 中已設定：

```python
default=False
```

但直接透過 PostgreSQL 執行 INSERT 時，仍需要提供 `is_archived` 欄位。

#### AI 協助

協助比較 SQLAlchemy Model 與 PostgreSQL 實際 Table Schema。

了解到：

| 設定 | 作用位置 |
|---|---|
| default | SQLAlchemy 執行新增資料時 |
| server_default | 資料庫端的預設值 |

Python ORM 中設定的預設值，不一定會成為 PostgreSQL 的欄位預設值。

#### 處理方式

在直接執行 SQL INSERT 時明確提供：

```sql
is_archived = false
```

#### 驗證結果

成功新增測試資料。

### 2. 確認測試資料是否寫入 PostgreSQL

#### 問題

Python 程式執行後沒有出現錯誤，但仍需要確認資料是否真正寫入資料庫。

#### AI 協助

使用 PostgreSQL 直接查詢：

```sql
SELECT * FROM notes;
```

#### 驗證結果

成功查詢到三筆 W02 測試資料。

### 3. 確認 FastAPI 是否讀取 PostgreSQL

#### 問題

資料庫中已有測試資料，需要確認 FastAPI 是否透過資料庫連線取得對應資料。

#### AI 協助

使用 Swagger UI 測試當時建立的 API：

```text
GET /api/note/2
```

並將 API 回傳結果與 PostgreSQL 查詢結果進行比對。

#### 驗證結果

API 回傳：

```text
200 OK
```

並取得資料庫中的 Note 資料。

### 4. Alembic Migration 與 Database 狀態確認

#### 問題

專案中已有 Migration File，但需要確認資料庫是否真正套用對應的結構。

#### AI 協助

協助區分：

- ORM Model：定義 Python 對應的資料結構。
- Migration File：記錄資料庫結構的變更。
- Database Schema：資料庫目前實際存在的結構。

使用以下指令協助檢查：

```powershell
alembic current
alembic history
```

並透過 PostgreSQL 查看資料表結構：

```sql
\d notes
\d users
```

#### 驗證結果

透過 Migration 紀錄與 PostgreSQL Table Structure 確認資料庫狀態。

### W02 學習心得

本週了解 ORM Model、Migration 與實際資料庫之間的關係。

修改 Python Model 後，仍需要確認資料庫結構是否同步更新，並透過 SQL 查詢及 API 測試確認資料是否正確。

---

## W03：FastAPI、StaticFiles 與 Web App

### 1. run.bat 的 Python 與 Uvicorn 路徑問題

#### 問題

透過批次檔啟動 FastAPI 時，可能因執行目錄或 Python 環境不同而找不到 Uvicorn。

#### AI 協助

協助檢查：

- run.bat 所在位置。
- 目前 Terminal 執行目錄。
- 虛擬環境位置。
- Uvicorn 安裝位置。
- FastAPI Module 路徑。

#### 處理方式

從 DB 專案的 API 目錄執行：

```powershell
cd api
.\run.bat
```

#### 驗證結果

FastAPI 可透過批次檔啟動。

### 2. StaticFiles 設定後首頁仍顯示 Hello World

#### 問題

加入 StaticFiles 後，開啟首頁仍然顯示原本的 Hello World API 回傳內容。

#### AI 協助

協助檢查 FastAPI Route 的註冊順序，以及原本首頁 API 是否與靜態網站使用相同路徑。

原本存在：

```python
@app.get("/")
```

而 StaticFiles 同樣使用根路徑：

```python
app.mount(
    "/",
    StaticFiles(directory=site_dir, html=True),
    name="site"
)
```

#### 處理方式

調整首頁 Route，並將 StaticFiles 掛載於 API Router 註冊之後。

#### 驗證結果

首頁可正常顯示網站內容，API 仍可透過指定路徑進行存取。

### 3. FastAPI 找不到 WEB/site

#### 問題

WEB 與 DB 分別位於不同專案資料夾，使用相對路徑時可能找不到靜態網站目錄。

#### AI 協助

使用 pathlib 取得目前 Python 檔案的實際位置：

```python
from pathlib import Path

site_dir = (
    Path(__file__).resolve().parents[3]
    / "WEB"
    / "site"
)
```

協助理解：

- `__file__`：目前 Python 檔案位置。
- `resolve()`：取得完整路徑。
- `parents`：取得不同層級的上層目錄。

#### 驗證結果

FastAPI 可依照專案資料夾結構找到 WEB/site。

### W03 學習心得

本週了解 FastAPI 除了提供 API，也可以透過 StaticFiles 提供 HTML、CSS 與 JavaScript。

同時理解 Python 檔案所在位置與 Terminal 執行位置可能不同，因此需要正確處理檔案路徑及 Route 註冊順序。

---

## W04：RESTful API 與 CRUD

### 1. notes.py 建立在錯誤目錄

#### 問題

將 CRUD API 從 main.py 拆分時，notes.py 建立在錯誤的資料夾，造成 Module Import 問題。

#### AI 協助

協助整理 FastAPI 專案各目錄的用途。

| 目錄 | 用途 |
|---|---|
| api | 定義 API Router |
| core | 管理共用設定與資料庫連線 |
| models | 定義 ORM Model |
| schemas | 定義 Request 與 Response 資料格式 |

#### 處理方式

將 Notes API 放置於：

```text
api/app/api/notes.py
```

並於 main.py 匯入及註冊 Router。

### 2. FastAPI 啟動出現 NameError

#### 問題

整理 main.py 時誤刪 FastAPI Import，啟動時出現：

```text
NameError: name 'FastAPI' is not defined
```

#### AI 協助

透過 Traceback 找到發生錯誤的檔案與程式行數。

補回：

```python
from fastapi import FastAPI
```

#### 驗證結果

FastAPI 恢復正常啟動。

### 3. 舊 CRUD 與新 Router 架構重複

#### 問題

原本 CRUD 全部寫在 main.py，拆分 Router 後仍保留舊有程式，造成部分功能重複。

#### AI 協助

協助理解 FastAPI 與 APIRouter 的差異。

| 元件 | 用途 |
|---|---|
| FastAPI | 建立及管理整個應用程式 |
| APIRouter | 管理特定功能的 API 路由 |
| include_router | 將各功能的 Router 加入應用程式 |

#### 處理方式

將 Notes 與 Users 的 CRUD 分別放入對應 Router。

main.py 負責整合：

```python
app.include_router(notes.router, prefix="/api")
app.include_router(users.router, prefix="/api")
```

### 4. API Prefix 組合

#### 問題

拆分 Router 後，需要確認 API 的完整網址如何組成。

#### AI 協助

透過以下範例理解路徑組合：

```python
router = APIRouter(prefix="/notes")
```

```python
@router.get("/{note_id}")
```

```python
app.include_router(
    notes.router,
    prefix="/api"
)
```

完整路徑為：

```text
/api/notes/{note_id}
```

### 5. User CRUD 延伸

參考 Notes CRUD 的程式架構，延伸建立 Users 的 Model、Schema 與 API。

透過 AI 協助比較不同資料表的共用邏輯及欄位差異。

### W04 學習心得

本週了解如何將 CRUD 功能從 main.py 拆分至不同 Router。

透過模組化設計，可以降低程式重複程度，也方便後續新增會員、資料集、模型及分析相關功能。

---

## W05：關聯式資料庫設計與 View

### 1. academic.sql 語法與編碼問題

#### 問題

執行 academic.sql 時，遇到 SQL 語法及中文編碼相關錯誤。

#### AI 協助

協助檢查：

- SQL Statement 結尾分號。
- CREATE TABLE 語法。
- Primary Key 與 Foreign Key。
- SQL File 儲存編碼。
- PostgreSQL Client Encoding。

使用：

```sql
SHOW server_encoding;
SHOW client_encoding;
```

確認資料庫與用戶端編碼設定。

#### 處理方式

修正 SQL 語法，並確認 SQL 檔案使用 UTF-8 儲存。

### 2. PostgreSQL psql.exe 路徑錯誤

#### 問題

透過 PowerShell 執行 SQL File 時，找不到指定的 psql.exe。

#### AI 協助

協助確認 PostgreSQL 實際安裝版本與執行檔位置。

目前使用 PostgreSQL 16：

```text
C:\Program Files\PostgreSQL\16\bin\psql.exe
```

執行範例：

```powershell
& 'C:\Program Files\PostgreSQL\16\bin\psql.exe' `
  -U postgres `
  -d fastapi_dev `
  -f .\psql\academic.sql
```

### 3. vd_subclass API 出現 500 Internal Server Error

#### 問題

呼叫分類查詢 API 時出現：

```text
500 Internal Server Error
```

#### AI 協助

透過 Uvicorn Traceback 發現 SQLAlchemy Result 使用了錯誤的方法名稱。

原本：

```python
result.mapping().all()
```

修正為：

```python
result.mappings().all()
```

#### 驗證結果

修正後 API 可正常取得查詢結果。

### 4. View 權限不足

#### 問題

使用 postgres 可以查詢 View，但 FastAPI 使用 dev_user 連線時出現權限不足。

#### AI 協助

協助理解 PostgreSQL Role、Owner 與 Privilege 的差異。

透過 psql 檢查：

```sql
\du
\dp public.*
```

依照 API 查詢需求授予必要權限：

```sql
GRANT SELECT ON public.vd_subclass TO dev_user;
GRANT SELECT ON public.vd_objectlist TO dev_user;
GRANT SELECT ON public.vd_object TO dev_user;
```

#### 驗證結果

dev_user 可查詢需要使用的 View。

### 5. Class、Object 與關聯設計

透過 AI 協助理解課堂資料庫設計的用途。

| 資料表 | 用途 |
|---|---|
| Class | 儲存分類目錄 |
| Object | 儲存具體物件 |
| Inheritance | 記錄分類之間的上下層關係 |
| CO | 記錄分類與物件之間的關係 |

主要識別欄位：

- CID：Class ID。
- OID：Object ID。
- PCID：Parent Class ID。
- CCID：Child Class ID。

透過 CO 關聯表，同一個 Object 可以出現在不同 Class 中，不需要重複建立相同物件。

### W05 學習心得

本週了解關聯式資料庫如何透過 Primary Key、Foreign Key 與關聯表建立資料之間的連接。

另外也了解到 View 可以整理常用查詢結果，讓 API 不需要重複撰寫相同的 JOIN 邏輯。

---

## W06：Authentication、JWT 與會員管理

### 1. Member Table 權限不足

#### 問題

建立會員資料表後，FastAPI 使用 dev_user 存取 member 時發生權限不足。

#### AI 協助

協助確認資料表建立者與應用程式連線帳號是否相同。

使用以下指令檢查：

```sql
\d public.member
\dp public.member
```

依照會員新增、查詢與更新需求設定權限：

```sql
GRANT SELECT, INSERT, UPDATE
ON public.member
TO dev_user;
```

#### 驗證結果

完成會員資料表所需的基本存取權限設定。

### 2. User 與 Member 的用途

#### 問題

專案中已存在 user.py，新增 member.py 時，需要釐清兩者的差異。

#### AI 協助

協助整理目前的功能定位。

| 項目 | User | Member |
|---|---|---|
| 資料表 | users | member |
| 主要用途 | 課堂 CRUD 練習 | 會員身分管理 |
| 使用情境 | 基本資料操作 | 登入與會員識別 |

保留原本的 User CRUD 練習，另外使用 Member 處理會員相關功能。

### 3. JWT 與 Cookie 的運作方式

透過 AI 協助理解 Authentication 的執行流程。

1. 系統確認會員身分。
2. 建立 Access Token。
3. 透過 Cookie 保存 Token。
4. 瀏覽器發送後續 API Request。
5. 後端取得並驗證 Token。
6. 驗證成功後取得目前會員資料。

相關程式：

```text
api/app/api/auth.py
api/app/core/auth.py
api/app/core/security.py
api/app/models/member.py
api/app/repositories/member.py
```

### 4. Protected API 與 Depends

透過 AI 協助理解 FastAPI Dependency Injection。

使用：

```python
Depends(get_current_member)
```

讓需要會員身分的 API，在執行主要功能前先進行身分驗證。

未登入或驗證失敗時，API 可以回傳：

```text
401 Unauthorized
```

### W06 學習心得

本週了解 Authentication、JWT、Cookie 與 Dependency Injection 的關係。

同時區分會員資料儲存、身分驗證及 API 存取控制的不同責任。

本階段主要完成 DB 端的會員與驗證基礎功能，WEB 登入流程整合則於後續階段處理。

---

## W07：EER Model 與 AI Generated Data

### 1. 將課堂 EER Model 套用至製程異常分析平台

#### 問題

需要將課堂教授的 EER Model 設計方式，調整為符合製程異常分析平台的資料結構。

#### AI 協助

協助從平台操作流程整理所需的實體。

| Entity | 用途 |
|---|---|
| Object | 保存物件共用識別資訊 |
| Dataset | 保存資料集資訊 |
| Model | 保存模型資訊 |
| AnalysisRun | 保存分析執行資訊 |

建立獨立 Schema：

```sql
CREATE SCHEMA IF NOT EXISTS process_eer;
```

透過 Superclass 與 Subclass 的方式，讓不同類型的資料共用 Object 的識別碼。

### 2. OID 如何產生及連接

#### 問題

建立 Dataset 或 Model 時，需要理解 Object 與子類別之間如何共用相同的 ID。

#### AI 協助

協助理解 PostgreSQL Identity Column、RETURNING 與 Common Table Expression（CTE）。

新增資料時的基本流程：

1. 先建立 Object。
2. 由 PostgreSQL 產生 OID。
3. 使用 RETURNING 取得 OID。
4. 將相同 OID 寫入對應的子類別資料表。

子類別中的 OID 同時作為 Primary Key 與 Foreign Key。

AnalysisRun 則透過：

- dataset_oid
- model_oid

記錄本次分析使用的資料集及模型。

### 3. process_vdata.sql 誤加入 SECOM 測試資料

#### 問題

使用 AI 產生測試資料時，加入了目前平台尚未使用的 SECOM 資料。

#### AI 協助

重新確認現階段平台使用的資料集與模型，整理測試資料內容。

#### 處理方式

移除不符合目前實作範圍的測試資料，統一使用：

```text
Dataset：AI4I 2020
Model：AI4I Failure Predictor
AnalysisRun：測試分析紀錄
```

#### 驗證結果

確認 Dataset、Model 與 AnalysisRun 的關聯符合目前平台的測試情境。

上述資料用於驗證資料庫結構，並不代表實際模型訓練結果。

### 4. 重複執行 SQL File 造成資料重複

#### 問題

原本的測試資料腳本直接使用 INSERT。

重複執行 process_vdata.sql 時，可能再次新增相同的 Dataset、Model 與 AnalysisRun。

#### AI 協助

將測試資料新增邏輯調整為先確認資料是否存在：

```sql
WHERE NOT EXISTS (...)
```

只有在找不到對應測試資料時，才建立新的 Object 與子類別資料。

#### 驗證方式

重新執行：

```powershell
& 'C:\Program Files\PostgreSQL\16\bin\psql.exe' `
  -U postgres `
  -d fastapi_dev `
  -f .\psql\process_vdata.sql
```

執行結果：

```text
SET
INSERT 0 0
INSERT 0 0
INSERT 0 0
```

#### 驗證結果

確認再次執行測試資料腳本時，沒有重複新增原有測試資料。

### 5. BIG5 與 UTF-8 編碼錯誤

#### 問題

透過 psql 執行 SQL File 時，出現 BIG5 與 UTF-8 編碼轉換錯誤。

#### AI 協助

協助檢查：

- SQL File 的儲存編碼。
- PowerShell 的文字顯示方式。
- PostgreSQL 的 Client Encoding。

使用：

```sql
SHOW client_encoding;
```

並依照檔案編碼調整用戶端設定：

```sql
SET client_encoding TO 'UTF8';
```

#### 驗證結果

調整編碼後，SQL File 可正常執行。

### 6. 建立重複的 process_vdata.sql

#### 問題

專案中額外建立了一個空白 SQL File：

```text
api/process_vdata.sql
```

與實際使用的檔案重複。

#### AI 協助

協助確認兩個檔案的內容與用途。

#### 處理方式

移除多餘的空白檔案，保留：

```text
psql/process_vdata.sql
```

### W07 學習心得

本週透過 AI 協助將 EER Model 套用至製程異常分析平台。

了解 Superclass、Subclass、Shared Primary Key 與 Foreign Key 的設計方式，以及如何利用測試資料確認資料表之間的關聯。

同時了解到 AI 產生的測試資料仍需要人工確認，避免加入不符合目前專案需求的內容。

---

## W08：Class、Object 與 Repository 查詢

### 1. SQL 字串拼接缺少空白造成 500

#### 問題

查詢 vd_subclass 時發生：

```text
500 Internal Server Error
```

#### AI 協助

透過 Uvicorn Traceback 檢查實際 SQL 語法。

原本程式：

```python
"SELECT * FROM vd_subclass"
"WHERE pcid = :pcid"
```

Python 會自動串接相鄰字串，造成：

```sql
SELECT * FROM vd_subclassWHERE pcid = :pcid
```

#### 修正方式

```python
text(
    "SELECT * FROM public.vd_subclass "
    "WHERE pcid = :pcid "
    "ORDER BY cid"
)
```

#### 驗證結果

修正 SQL 字串空白後，API 可正常回傳查詢結果。

### 2. Protected API 回傳 401 Unauthorized

#### 問題

測試需要會員驗證的 API 時，回傳：

```text
401 Unauthorized
```

#### AI 協助

協助確認 API 是否使用：

```python
Depends(get_current_member)
```

以及 Request 是否包含有效的登入資訊。

了解到 401 代表目前請求未通過身分驗證，需要先確認登入狀態與 Cookie。

### 3. Swagger UI 路徑錯誤

#### 問題

使用 FastAPI 預設的 `/docs` 無法開啟 API 文件。

#### AI 協助

檢查 main.py 中的設定：

```python
docs_url="/api/docs"
```

```python
openapi_url="/api/openapi.json"
```

#### 處理方式

依照目前 FastAPI 執行的 Host 與 Port，使用對應路徑：

```text
/api/docs
/api/openapi.json
```

### 4. API 與 Repository 的分工

透過 AI 協助整理資料查詢流程。

| 檔案 | 用途 |
|---|---|
| api/root.py | 處理根目錄相關 API |
| api/subclass.py | 處理分類及物件查詢請求 |
| repositories/subclass.py | 執行分類與物件相關 SQL |
| core/database.py | 管理資料庫連線 |

分類及物件查詢主要使用：

```text
get_subclasses_by_pcid()
get_objects_by_cid()
get_object_by_oid()
```

查詢流程：

1. 透過 PCID 查詢下層分類。
2. 透過 CID 查詢分類中的物件。
3. 透過 OID 查詢單一物件的詳細資料。

### 5. 課堂資料結構與專案資料結構

整理現有資料庫時，確認目前存在兩組不同用途的 Object。

| 資料表 | 用途 |
|---|---|
| public.object | 課堂 Class 與 Object 分類架構 |
| process_eer.object | 製程異常分析平台 EER 架構 |

目前兩者分屬不同 Schema，尚未建立直接對應關係。

後續需要依照平台的實際操作流程，規劃分類目錄與分析物件之間的整合方式。

### W08 學習心得

本週了解如何透過 Repository 將 SQL 查詢邏輯與 API 路由分開。

另外也理解分類目錄、物件列表及物件詳細資料可以使用共用的查詢方式，減少每個功能都需要重新建立查詢程式的情況。

---

## W09：Pagination、Filtering 與 Search

### 1. Function Parameter 少逗號造成 SyntaxError

#### 問題

新增分頁及搜尋參數時，Function Parameter 之間缺少逗號，造成 FastAPI 無法啟動。

#### AI 協助

透過 Traceback 確認錯誤發生於函式參數定義。

重新檢查參數名稱、型別、逗號及預設值。

修正後的參數結構：

```python
def get_objects_by_cid(
    db: Session,
    cid: int,
    page: int,
    page_size: int,
    class_name: str | None = None,
    search: str | None = None
):
```

#### 驗證結果

修正後 FastAPI 可重新啟動。

### 2. 分頁查詢的 LIMIT 與 OFFSET

#### 問題

需要理解前端傳入的頁碼，如何轉換為 PostgreSQL 查詢範圍。

#### AI 協助

使用以下公式計算：

```python
offset = (page - 1) * page_size
```

假設每頁顯示 2 筆資料：

| page | page_size | offset | 查詢範圍 |
|---|---|---|---|
| 1 | 2 | 0 | 第 1～2 筆 |
| 2 | 2 | 2 | 第 3～4 筆 |
| 3 | 2 | 4 | 第 5～6 筆 |

SQL 查詢：

```sql
ORDER BY oid
LIMIT :page_size
OFFSET :offset
```

透過固定排序欄位，讓分頁查詢具有一致的資料順序。

### 3. SQL 動態字串缺少空白

#### 問題

加入 Filtering 與 Search 後，SQL 字串拼接可能因缺少空白產生語法錯誤。

#### AI 協助

協助檢查 SQL 實際組合後的內容。

例如：

```python
sql += " AND class_name = :class_name "
```

```python
sql += " AND object_title ILIKE :search "
```

每一段動態 SQL 都需要保留適當空白。

#### 後續檢查

除了單獨測試分類篩選與關鍵字搜尋，也需要同時傳入 class_name 與 search，確認組合條件的 SQL 可以正常執行。

### 4. 關鍵字搜尋

透過 AI 協助理解 PostgreSQL LIKE 與 ILIKE 的差異。

| 語法 | 用途 |
|---|---|
| LIKE | 區分英文大小寫的比對 |
| ILIKE | 不區分英文大小寫的比對 |
| % | 代表任意長度的字串 |

使用：

```python
params["search"] = f"%{search}%"
```

搭配：

```sql
object_title ILIKE :search
```

實作物件名稱的關鍵字查詢。

### 5. Query Parameter 驗證

透過 FastAPI Query 限制分頁參數的有效範圍。

例如設定頁碼必須大於或等於 1：

```python
page: int = Query(1, ge=1)
```

避免無效頁碼進入資料庫查詢。

### W09 學習心得

本週了解如何透過 LIMIT、OFFSET、Filtering 與 Search 處理大量資料的查詢需求。

後續可將相同概念應用於平台的資料集列表、CSV 預覽、分析結果及歷史紀錄。

目前課堂查詢範例使用較少的每頁筆數，後續平台 TableView 預計以每頁 10 筆作為預設值。

---

## W10：Error Handling 與 API Logging

### 1. AsyncConnection 使用方式錯誤

#### 問題

將 Logging 改為非同步處理時，出現：

```text
AttributeError: 'str' object has no attribute 'notice_handler'
```

原本程式：

```python
psycopg.AsyncConnection(DATABASE_URL)
```

#### AI 協助

協助確認 psycopg 非同步連線的建立方式。

修正為：

```python
async with await psycopg.AsyncConnection.connect(
    DATABASE_URL
) as conn:
```

透過 connect() 建立非同步資料庫連線。

### 2. SQL Placeholder 數量不一致

#### 問題

加入 session_id 後出現：

```text
the query has 5 placeholders but 6 parameters were passed
```

#### AI 協助

協助比對 SQL Statement 與 Python 傳入的參數。

需要確認：

- INSERT 欄位數量。
- VALUES 中的 `%s` 數量。
- Python 傳入的參數數量。
- 各參數的對應順序。

#### 處理方式

調整 SQL Placeholder 與對應參數，使兩者數量及順序一致。

### 3. INSERT 欄位最後多逗號

#### 問題

執行 INSERT 時出現：

```text
syntax error at or near ")"
```

原本程式：

```sql
INSERT INTO public.api_sessions (
    id,
    mid,
    ip,
)
```

#### AI 協助

確認最後一個欄位後方多出逗號。

修正為：

```sql
INSERT INTO public.api_sessions (
    id,
    mid,
    ip
)
```

### 4. 500 Exception 中斷 Middleware Logging

#### 問題

測試 RuntimeError 時，Exception 從以下程式直接往外拋出：

```python
await call_next(request)
```

導致後續 Logging 無法繼續執行。

#### AI 協助

在 Middleware 中加入例外處理：

```python
try:
    response = await call_next(request)

except Exception:
    response = error_response(
        request,
        500,
        "INTERNAL_ERROR",
        "伺服器內部錯誤"
    )
```

讓 API 發生未預期錯誤後，仍可繼續執行後續紀錄流程。

### 5. 公開 API 將 Session 的 mid 覆蓋為 NULL

#### 問題

會員登入後，api_sessions 已保存會員 ID。

例如：

```text
mid = 1
```

但後續呼叫公開 API 時，mid 又變成 NULL。

#### AI 協助

檢查原本的資料更新方式：

```sql
mid = EXCLUDED.mid
```

由於公開 API 未取得會員資料，因此可能使用 NULL 覆蓋原本的會員 ID。

修正為：

```sql
mid = COALESCE(
    EXCLUDED.mid,
    api_sessions.mid
)
```

當新的 mid 為 NULL 時，保留原本已存在的會員 ID。

### 6. Swagger UI 未真正送出無效參數

#### 問題

使用 Swagger UI 測試：

```text
page = 0
```

Swagger UI 可能先阻擋不符合條件的參數，導致 Request 沒有真正送至 FastAPI。

#### AI 協助

改用瀏覽器網址列傳入不符合資料型別的參數：

```text
page=abc
```

#### 驗證結果

成功觸發：

```text
422 VALIDATION_ERROR
```

確認後端資料驗證與錯誤處理流程。

### 7. Request ID、Session ID 與 Member ID

透過 AI 協助理解不同識別碼的用途。

| 識別碼 | 用途 |
|---|---|
| Request ID | 識別單次 API Request |
| Session ID | 識別一段操作期間的請求 |
| Member ID | 識別會員資料 |

每次 API 請求產生 Request ID，並透過 Response Header 回傳：

```text
X-Request-ID
```

API Logging 使用的 Session ID 用於整理相關請求紀錄，會員登入驗證則由 Authentication 機制負責。

### 8. BackgroundTasks 與 Logging

透過 AI 協助理解 Middleware 與 BackgroundTasks 的分工。

主要執行流程：

1. 接收 API Request。
2. 建立 Request ID。
3. 取得 Session 相關資訊。
4. 執行 API。
5. 整理 Response 與執行時間。
6. 加入背景工作。
7. 依序執行 save_session() 與 save_log()。

相關檔案：

```text
api/app/main.py
api/app/logging_db.py
```

### W10 學習心得

本週了解 API 除了正常回傳資料，也需要考慮錯誤處理、請求追蹤及操作紀錄。

透過 Middleware 統一處理共用功能，可以減少每支 API 重複撰寫相同程式。

另外也了解到 Swagger UI 的前端驗證與 FastAPI 的後端驗證不同，需要透過不同測試方式確認請求是否真正到達後端。

---

## W11：專案執行環境與啟動方式整理

### 1. 確認目前平台的執行環境

#### 問題

隨著 WEB 與 DB 專案功能增加，需要重新整理目前實際使用的開發環境、啟動方式及各服務之間的關係。

#### AI 協助

協助盤點目前平台使用的技術與執行方式。

| 項目 | 目前使用方式 |
|---|---|
| 作業系統 | Windows |
| 開發工具 | Visual Studio Code |
| Terminal | PowerShell |
| Python 環境 | venv |
| API Framework | FastAPI |
| Application Server | Uvicorn |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database Driver | psycopg |
| Migration | Alembic |
| 版本控制 | Git / GitHub |

目前以本機開發環境執行平台。

### 2. WEB 與 DB 的虛擬環境

#### 問題

WEB 與 DB 分別具有自己的 Python 套件與啟動程式，需要確認目前使用的虛擬環境是否正確。

#### AI 協助

協助整理兩個專案的執行位置。

| 專案 | 虛擬環境位置 | 套件清單 |
|---|---|---|
| WEB | WEB/venv | WEB/requirements.txt |
| DB | DB/api/venv | DB/api/requirements.txt |

需要安裝套件時，先進入對應的專案目錄，再執行：

```powershell
python -m pip install -r requirements.txt
```

執行前應確認目前 Python 指向正確的虛擬環境。

### 3. PowerShell 無法執行 Activate.ps1

#### 問題

重新開啟 PowerShell 後，執行：

```powershell
.\venv\Scripts\Activate.ps1
```

再次出現：

```text
PSSecurityException
UnauthorizedAccess
```

#### AI 協助

協助理解虛擬環境的啟動原理。

Activate.ps1 主要用於調整目前 Terminal 的環境變數，也可以直接指定虛擬環境內的 Python 執行程式。

例如在 WEB 目錄執行：

```powershell
.\venv\Scripts\python.exe -m uvicorn server:app --reload --host 0.0.0.0 --port 7777
```

如此可以直接使用指定虛擬環境中的 Python 與套件。

#### 驗證結果

網站可正常啟動。

### 4. DB API 的啟動位置

#### 問題

專案包含多層資料夾，在不同目錄執行 run.bat 時可能找不到檔案或 Python Module。

#### AI 協助

確認 DB API 的啟動檔案位於：

```text
DB/api/run.bat
```

從 Process_Anomaly_Platform 根目錄執行：

```powershell
cd DB\api
.\run.bat
```

#### 驗證方式

透過 Terminal 確認：

- Uvicorn 是否成功啟動。
- Application Startup 是否完成。
- API 文件是否可以開啟。
- 是否出現 Module Import 或 Database Connection 錯誤。

### 5. 環境變數與敏感資訊管理

#### 問題

專案需要使用資料庫連線資訊及身分驗證相關設定，若直接寫入程式碼，會增加後續維護與版本管理的困難。

#### AI 協助

協助理解 `.env` 與 `.gitignore` 的用途。

| 檔案 | 用途 |
|---|---|
| .env | 保存本機環境變數 |
| .gitignore | 排除不需要提交的檔案 |
| requirements.txt | 記錄專案所需套件 |

DB 透過環境變數管理資料庫連線設定，例如：

```text
DATABASE_URL
```

實際密碼與連線內容不寫入開發文件及 Git Repository。

### 6. 確認資料庫帳號與權限

#### 問題

需要確認資料庫管理帳號與應用程式使用帳號的差異。

#### AI 協助

協助整理 PostgreSQL 不同角色的用途。

| Role | 用途 |
|---|---|
| postgres | 建立資料表、管理 Schema 與授予權限 |
| dev_user | 執行應用程式需要的資料操作 |

使用以下 psql 指令確認目前角色與資料表權限：

```sql
\du
\dt public.*
\dp public.*
\dt process_eer.*
\dp process_eer.*
```

應用程式依照實際功能需求取得必要權限，避免直接使用管理員帳號執行一般資料操作。

### 7. Docker 與目前專案的適用性

本週課堂包含 Docker 相關內容。

透過 AI 協助了解 Docker、Container 與本機虛擬環境的差異。

| 項目 | venv | Docker |
|---|---|---|
| 主要用途 | 隔離 Python 套件 | 封裝應用程式執行環境 |
| 執行方式 | 本機 Python | Container |
| 目前專案狀態 | 已使用 | 尚未導入 |

考量目前專案開發進度，優先完成資料庫、API、網站及分析功能的整合。

目前平台維持 Windows、venv、Uvicorn 與 PostgreSQL 的本機執行方式。

Docker 相關內容列為後續練習項目：

- Dockerfile。
- Docker Image 與 Container。
- Docker Compose。
- PostgreSQL Container。
- Volume 資料持久化。
- WEB 與 DB 服務容器化。

### W11 學習心得

本週重新整理平台目前的執行環境與啟動流程，了解虛擬環境、應用程式服務、資料庫及環境變數之間的關係。

透過 AI 協助比較不同的執行方式後，依照目前平台需求及開發時程，決定先維持本機開發環境，將容器化列為後續改善項目。

同時了解到，系統開發除了完成功能，也需要讓專案具有清楚的安裝方式、啟動流程與環境設定，方便日後重新執行及維護。

---

## W12：WEB 與 DB API 整合

### 1. FastAPI 與 APIRouter 使用問題

#### 問題

將 Summary API 從 WEB 移至 DB 時出現：

```text
NameError: name 'app' is not defined
```

#### AI 協助

透過 Traceback 確認 summary.py 使用了：

```python
@app.get("")
```

但目前檔案建立的是 APIRouter，因此修改為：

```python
@router.get("")
```

並於 main.py 使用 include_router() 註冊。

#### 學習內容

FastAPI 負責管理整個應用程式，APIRouter 負責管理特定功能的 API 路由。

### 2. WEB 與 DB 使用相同 Port

#### 問題

重新開啟網站後出現 401 Unauthorized，且無法正常確認登入狀態。

#### AI 協助

檢查兩個專案的服務設定，發現 WEB 與 DB 原本使用相同 Port，部分 API 路徑也相同。

為避免服務衝突，重新分配 Port：

- WEB：7777
- DB API：7778

並同步修改 run.bat 與 WEB 的環境變數設定。

### 3. 使用 httpx 串接不同 FastAPI 服務

透過 AI 協助理解瀏覽器與後端服務發送 HTTP Request 的差異。

| 工具 | 用途 |
|---|---|
| fetch() | JavaScript 向 WEB 發送請求 |
| httpx.AsyncClient | WEB 向 DB API 發送非同步請求 |

透過 fetch_db_api() 集中處理 DB API 的請求及錯誤處理。

### W12 學習心得

本週了解不同 FastAPI 服務之間如何透過 HTTP Request 傳遞資料，以及 Port、Router 與 API Endpoint 之間的關係。

透過實際串接過程，也了解到 API 回傳成功與資料庫實際查詢是不同的驗證項目，目前先完成服務串接，後續再依照平台需求擴充動態資料。

---

## W13：分析歷史紀錄與資料庫整合

### 1. 分析結果的儲存方式

模型推論結果包含分析筆數、判定門檻、優先排查清單及可疑因子等資料。

透過 AI 協助比較一般資料欄位與 JSONB 的差異，將固定資訊使用獨立欄位保存，巢狀分析結果則使用 JSONB 儲存。

使用 psycopg 提供的 Jsonb(result) 將 Python Dictionary 寫入 PostgreSQL。

### 2. 資料庫連線與權限設定

整合 WEB 與 DB 時，發現兩個專案的資料庫連線帳號不同，因此透過 AI 協助確認 Host、Port、Database Name 與 Username。

使用以下指令檢查資料庫角色及權限：

```sql
\du
\dt process_eer.*
\dp process_eer.*
```

依照最小權限原則，授予 dev_user 所需的 USAGE、SELECT 與 INSERT 權限。

透過網站執行分析後，再使用 PostgreSQL 查詢，確認最新分析紀錄已成功保存。

### 3. 個人歷史紀錄查詢

透過 AI 協助理解如何區分不同登入者的分析紀錄。

新增紀錄時，將 Google 登入取得的 google_sub 保存至 owner_sub，查詢時透過後端 Session 取得使用者識別碼，再使用 WHERE 條件篩選個人紀錄。

### W13 學習心得

本週了解如何將網站的分析結果保存至 PostgreSQL，以及 JSONB、資料庫權限與使用者身分識別的應用。

透過實際操作確認資料庫寫入及查詢結果，完成分析歷史紀錄的整合。

---

## W14：會員同步與身分驗證整合

### 1. User 與 Member 的用途

整合 Google 登入時，發現專案中已有 User Model，因此透過 AI 協助釐清兩者的用途。

User 保留課堂 CRUD 練習，Member 則負責平台實際登入會員的資料管理。

### 2. 避免重複建立會員

透過 AI 協助理解如何使用 google_sub 作為會員識別依據。

使用 upsert_member() 先查詢會員是否存在，再決定新增或更新資料，並保留原本的 mid。

### 3. WEB 與 DB 之間的驗證

透過 AI 協助理解使用者登入驗證與內部服務驗證的差異。

WEB 負責 Google OAuth 與白名單驗證，DB 則透過 Internal API Key 確認會員同步請求。

另外調整停用會員的判斷順序，避免登入遭拒時仍更新 last_login。

### W14 學習心得

本週了解 API、Schema、Model 與 Repository 在會員同步流程中的分工，以及如何將網站登入身分與 PostgreSQL 會員資料建立對應。

---

## W15：實驗資料庫設計與平台整合

### 1. EER Model 與資料庫設計

根據老師的課堂回饋，與 AI 討論如何將原本的 EER Model 實際應用於製程異常分析平台。

透過 Class、Object、Inheritance 與 CO 建立實驗目錄及資源之間的關聯，讓相同的資料集與模型可以被不同目錄重用。

另外，使用 file_hash 判斷資料集內容是否相同，避免重複建立相同的資料集物件。

### 2. 多組實驗資料保存

原本的分析紀錄主要保存單次模型預測結果，調整為實驗平台後，需要支援一次執行多組不同參數的實驗。

與 AI 討論後，將實驗資料分為兩個部分：

- experiment_batch：保存同一次實驗的共用資訊。
- analysis_run：保存各組實驗的模型、參數及結果。

透過 batch_id 連接同一次實驗的多筆執行紀錄，並使用 JSONB 保存不同的參數及評估結果。

### 3. API 串接與問題排查

透過 AI 協助確認 WEB 與 DB 之間的資料傳遞流程，並依照課堂的 Router、Schema 與 Repository 架構建立實驗保存及查詢功能。

在測試歷史查詢時，曾遇到 ImportError 無法匯入函式的問題，透過檢查檔案位置、函式名稱及匯入路徑進行排查。

最後使用 PostgreSQL 查詢、Python 函式測試及網站實際操作，確認實驗資料可以正常保存及重新讀取。

### W15 學習心得

本週透過 AI 協助將 EER Model 與實際網站功能進行整合，讓我更了解資料庫設計需要配合使用者的操作流程。

在實作過程中，也逐漸理解如何透過資料表關聯減少重複資料，以及如何依照不同功能的需求設計資料保存與查詢方式。

---

## AI Coding 學習整理

透過本學期的開發過程，AI 主要協助我進行以下工作：

1. 理解 FastAPI 與 PostgreSQL 的運作方式。
2. 分析 Python Traceback 與 SQL Error。
3. 理解 ORM、Migration 與資料庫結構的關係。
4. 拆分 API Router 與 Repository 的責任。
5. 理解 Class、Object 與 EER Model 的資料設計。
6. 協助設計資料查詢、分頁與搜尋功能。
7. 協助建立錯誤處理與 API Logging 機制。
8. 整理專案執行環境及後續開發方向。

在使用 AI 的過程中，我需要先說明目前的專案結構、資料格式、預期功能與實際錯誤，再依照 AI 提供的分析進行修改。

修改後仍需要透過 PostgreSQL、Swagger UI、Terminal 及實際網站操作確認結果。

目前的開發目標是逐步將課堂所學應用於製程異常分析平台，並建立未來可以用於研究實驗的資料庫與後端基礎。