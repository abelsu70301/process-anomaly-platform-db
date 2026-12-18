https://github.com/abelsu70301/process-anomaly-platform-db

# 製程異常分析與可疑因子平台 — 資料庫系統

Process Anomaly Analysis and Suspicious Factor Ranking Platform

本專案為資料庫系統（Database Systems）課程實作，
並與 Web 程式設計課程共同開發同一套製程異常分析平台。

使用 FastAPI、PostgreSQL、SQLAlchemy 與 Alembic，
逐步建立平台的後端服務、資料庫結構及資料管理功能。

本 Repository 主要負責資料庫設計、後端 API、資料查詢、
身分驗證及分析資料管理。

---

## 專案目標

本專案以建立自己可以使用的機器學習實驗平台為目標，透過資料庫管理資料集、模型、實驗參數及分析結果，減少重複整理資料與保存實驗紀錄的工作。

目前使用 AI4I 2020 Predictive Maintenance Dataset，進行設備故障分類及可疑因子分析。

### 目前主要功能

- Google 登入與會員資料同步。
- 資料集識別及重複資料集判斷。
- 使用 Class、Object、Inheritance 與 CO 管理實驗資源。
- 建立 Dataset、Model 與分析執行紀錄之間的關聯。
- 保存不同實驗參數及模型評估結果。
- 使用 JSONB 保存高風險樣本及可疑因子。
- 依登入會員查詢個人實驗歷史紀錄。

目前以 Logistic Regression 作為實驗模型，支援相同模型不同參數的比較，後續再擴充其他模型及資料集。

---

## 技術架構

| 項目 | 使用技術 |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database Driver | psycopg |
| Database Migration | Alembic |
| Data Validation | Pydantic |
| Authentication | JWT |
| Environment Variables | python-dotenv |
| Virtual Environment | venv |
| Version Control | Git / GitHub |
| Development Tool | VS Code |

### 後端資料處理流程

```text
HTTP Request
    ↓
FastAPI
    ↓
Router
    ↓
Dependency / Authentication
    ↓
Schema / Data Validation
    ↓
Repository / Database Query
    ↓
SQLAlchemy / SQL
    ↓
PostgreSQL
    ↓
JSON Response
```

依照不同 API 的需求，執行身分驗證、資料格式檢查及資料庫操作。

---

## 目前開發進度

### W01：FastAPI 基礎架構

建立 Python 後端開發環境及 FastAPI 專案。

完成項目：

- 建立 Python Virtual Environment。
- 安裝 FastAPI 與 Uvicorn。
- 建立基本 GET / POST API。
- 使用 Swagger UI 測試 API。
- 使用 Pydantic 定義資料格式。
- 建立 requirements.txt。
- 設定 .gitignore。
- 建立 GitHub Repository。

基礎 API：

```text
GET  /api/health
GET  /api/version
POST /api/items
```

---

### W02：PostgreSQL 與 SQLAlchemy

建立 PostgreSQL 資料庫環境，並透過 Python 操作資料庫。

完成項目：

- 建立 fastapi_dev 資料庫。
- 建立資料庫使用者 dev_user。
- 使用 psycopg 連接 PostgreSQL。
- 建立 SQLAlchemy Engine。
- 建立 SessionLocal。
- 建立 ORM Model。
- 初始化 Alembic。
- 執行 Database Migration。

建立資料表：

| Table | 用途 |
|---|---|
| notes | 筆記資料 |
| users | 使用者 CRUD 練習 |

透過 Alembic 新增 notes.is_archived 欄位，
練習資料庫結構的版本管理及更新。

---

### W03：FastAPI Web App 與 API

練習使用 FastAPI 同時提供靜態網頁及後端 API。

完成項目：

- 建立 run.bat 啟動檔案。
- 使用 Uvicorn 啟動 FastAPI。
- 使用 StaticFiles 掛載 WEB/site。
- 統一 API 路徑前綴 /api。
- 整合 HTML、CSS、JavaScript。
- 測試本機網路連線。
- 測試瀏覽器快取行為。

此階段依照課程設定使用 Port 7777，
後續配合 WEB 與 DB 分開啟動的需求調整連接埠。

---

### W04：RESTful CRUD API

透過 Notes 與 Users 練習 RESTful API，
了解 HTTP Method 與資料庫操作之間的關係。

| HTTP Method | CRUD | 功能 |
|---|---|---|
| POST | Create | 新增資料 |
| GET | Read | 查詢資料 |
| PUT | Update | 修改資料 |
| DELETE | Delete | 刪除資料 |

完成項目：

- Notes CRUD API。
- Users CRUD API。
- Router、Schema、Model 分層。
- Pydantic 資料驗證。
- HTTPException 錯誤處理。
- Swagger UI 操作測試。
- 查無資料時回傳 404 Not Found。

---

### W05：關聯式資料庫設計、Function 與 View

建立 Class、Object 及其關聯資料表，
作為後續平台分類管理與物件重複使用的基礎。

#### 資料表設計

| Table | 說明 |
|---|---|
| class | 分類目錄 |
| inheritance | 分類目錄之間的上下層關係 |
| object | 實際資料物件 |
| co | Class 與 Object 的關聯 |

#### 主要識別碼

| 欄位 | 英文名稱 | 說明 |
|---|---|---|
| CID | Class ID | 分類目錄識別碼 |
| OID | Object ID | 物件識別碼 |
| PCID | Parent Class ID | 父目錄識別碼 |
| CCID | Child Class ID | 子目錄識別碼 |

#### 資料關係

```text
Class ←→ Inheritance ←→ Class

Class ←→ CO ←→ Object
```

Inheritance 負責管理分類目錄的上下層關係。

CO 負責記錄物件所屬的分類目錄，
使同一個 Object 可以被不同的 Class 重複使用。

#### PostgreSQL Function

```sql
insertClass()
```

透過 Function 簡化新增分類目錄及建立關聯的操作。

#### PostgreSQL View

| View | 用途 |
|---|---|
| vd_subclass | 查詢下層分類 |
| vd_objectlist | 查詢分類中的物件清單 |
| vd_object | 查詢單一物件的詳細資料 |

---

### W06：Member、JWT 與 API 身分驗證

建立會員資料表及後端身分驗證機制，
練習使用 JWT 保護需要會員身分的 API。

#### Member Table

| Column | 說明 |
|---|---|
| mid | 會員識別碼 |
| google_sub | Google 帳號唯一識別碼 |
| email | 電子郵件 |
| name | 使用者名稱 |
| is_active | 帳號啟用狀態 |
| created_at | 帳號建立時間 |
| last_login | 最後登入時間 |

其中 google_sub 設定 UNIQUE Constraint，
避免相同 Google 身分重複建立會員。

#### 身分驗證流程

```text
HTTP Request
    ↓
access_token Cookie
    ↓
JWT Decode
    ↓
取得 Member ID
    ↓
查詢 Member
    ↓
確認 is_active
    ↓
執行受保護的 API
```

完成項目：

- 建立 Member ORM Model。
- 建立會員新增與更新函式。
- 建立 JWT Access Token 函式。
- 驗證 JWT 有效性。
- 使用 FastAPI Depends 驗證會員身分。
- 保護 Notes 與 Subclass API。
- 未通過驗證時回傳 401 Unauthorized。

此階段的 JWT 驗證屬於 DB 後端的身分驗證練習，
與 WEB 的 Google 登入整合另於後續階段處理。

---

### W07：EER Model 與 AI4I 測試資料

根據製程異常分析平台的需求，
設計 Enhanced Entity-Relationship Model（EER Model）。

建立 process_eer Schema，
將專題資料與原有課程練習資料分開管理。

#### EER 資料表

| Table | 用途 |
|---|---|
| object | 共用物件父類別 |
| dataset | 資料集 |
| model | 機器學習模型 |
| analysis_run | 分析執行紀錄 |

#### Object 與子類別

```text
Object
├── Dataset
├── Model
└── AnalysisRun
```

建立 Object 時由資料庫產生 OID，
各子類別沿用相同的 OID 作為 Primary Key，
並透過 Foreign Key 連接 Object。

#### Dataset

記錄：

- Dataset Name
- Source
- Version
- Description

#### Model

記錄：

- Model Name
- Algorithm
- Version
- Description

#### Analysis Run

記錄：

- Dataset OID
- Model OID
- Threshold
- Run Time
- Status

透過 Analysis Run 連接 Dataset 與 Model，
作為未來保存多次分析及不同實驗設定的基礎。

#### AI4I 測試資料

使用 AI 協助產生 SQL 測試資料，
建立 AI4I 2020 資料集、Logistic Regression 模型及分析紀錄範例。

相關檔案：

```text
psql/process_eer.sql
psql/process_vdata.sql
```

此階段主要驗證資料表結構與資料關聯，
測試紀錄不代表實際模型訓練結果。

---

### W08：Schema 與 Reuse Data Views

透過 PostgreSQL Schema 管理不同用途的資料表，
並使用 View 與 Repository 提高資料查詢程式的重複使用性。

#### Schema 分類

```text
fastapi_dev
├── public
│   ├── class
│   ├── inheritance
│   ├── object
│   ├── co
│   ├── member
│   ├── notes
│   └── users
│
└── process_eer
    ├── object
    ├── dataset
    ├── model
    └── analysis_run
```

目前 public.object 與 process_eer.object 為不同的資料表，
其 OID 分別管理，後續需配合正式平台架構進一步整合。

#### Reuse Data Views

使用既有 View：

- vd_subclass
- vd_objectlist
- vd_object

在 vd_subclass 中加入 n 欄位，
用來表示每個 Child Class 直接關聯的 Object 數量。

#### Repository Reuse

將重複使用的資料查詢操作整理至 Repository。

```python
get_subclasses_by_pcid()
get_objects_by_cid()
get_object_by_oid()
```

讓不同 Router 可以重複使用相同的資料查詢函式，
減少重複撰寫 SQL 的情況。

---

### W09：進階查詢、分頁、篩選與搜尋

針對 Object List API 加入 Pagination、
Filtering 及 Search 功能。

#### Query Parameters

| Parameter | 用途 |
|---|---|
| page | 指定頁數 |
| page_size | 每頁資料筆數 |
| class_name | 依分類名稱篩選 |
| search | 依物件名稱搜尋 |

#### Pagination

使用 LIMIT 與 OFFSET 控制查詢範圍。

```sql
SELECT *
FROM public.vd_objectlist
WHERE cid = 2
ORDER BY oid
LIMIT 10
OFFSET 0;
```

OFFSET 計算方式：

```python
offset = (page - 1) * page_size
```

#### API 查詢範例

```text
GET /api/subclass/objectlist/cid/2?page=1&page_size=10
```

#### 資料查詢流程

```text
API Query Parameters
    ↓
Repository
    ↓
PostgreSQL View
    ↓
LIMIT / OFFSET / WHERE
    ↓
JSON Response
```

目前課程 API 預設每頁回傳 2 筆資料，
可透過 page_size 指定每頁所需筆數，
後續可應用於平台的資料集及分析紀錄瀏覽。

---

### W10：錯誤處理、Logging 與 Middleware

建立統一的 API 錯誤處理方式及操作紀錄，
方便追蹤使用者請求與後端執行狀態。

#### HTTP Error Handling

| Status Code | 說明 |
|---|---|
| 401 | Unauthorized，未通過身分驗證 |
| 404 | Not Found，找不到指定資料 |
| 422 | Validation Error，資料格式錯誤 |
| 500 | Internal Server Error，伺服器內部錯誤 |

#### Middleware

透過 Middleware 統一處理：

- Request ID
- Session ID
- HTTP Method
- Request Path
- Status Code
- Response Time

#### API Logging

建立以下資料表：

| Table | 用途 |
|---|---|
| api_sessions | 記錄瀏覽器工作階段 |
| api_logs | 記錄 API 請求及執行結果 |

資料關係：

```text
Member
    ↓
API Session
    ↓
API Logs
```

一個 Session 可以包含多筆 API Log，
形成 1:N 關係。

使用 BackgroundTasks 搭配 async psycopg，
於 Response 後執行 Log 寫入作業。

透過 SQL 可進一步查詢：

- API 執行次數。
- API 錯誤次數。
- HTTP Status Code。
- 平均執行時間。
- 特定 Request ID 的操作紀錄。

---

### W11：專案本機執行環境與部署準備

整理專案目前使用的本機開發環境、
Python 套件管理及後端啟動方式。

目前專案採用 Windows 11 本機環境，
搭配 Python venv、Uvicorn 及 PostgreSQL 執行。

完成項目：

- 使用 Python venv 管理專案套件。
- 使用 requirements.txt 記錄套件版本。
- 使用 run.bat 簡化後端啟動流程。
- 使用 python-dotenv 管理環境變數。
- 確認 PostgreSQL 資料庫連線。
- 確認應用程式帳號及資料庫權限。
- 排除 PowerShell 虛擬環境啟動問題。
- 使用 .gitignore 排除敏感設定及虛擬環境。

透過 run.bat 指定虛擬環境中的 Python 執行 Uvicorn，
不需要每次手動啟用虛擬環境。

---

### W12：WEB 與 DB API 整合

- 將 WEB 與 DB FastAPI 分別使用不同 Port 執行。
- 建立 Summary API Router。
- 將首頁摘要 API 邏輯移至 DB 專案。
- WEB 使用 httpx.AsyncClient 向 DB API 發送 HTTP Request。
- 使用環境變數管理 DB API 網址。
- 保留原本前端 JavaScript 的 API 呼叫路徑。

| Service | Port |
|---|---|
| WEB FastAPI | 7777 |
| DB FastAPI | 7778 |
| PostgreSQL | 5432 |

目前 Summary API 使用固定資料進行服務串接，動態摘要功能列為後續改善項目。

---

### W13：分析歷史紀錄與 PostgreSQL 整合

- 建立 process_eer.web_analysis_history 資料表。
- 使用 Identity Column 自動產生分析紀錄 ID。
- 使用 owner_sub 記錄分析紀錄所屬的 Google 帳號。
- 使用 JSONB 保存模型推論結果。
- 保存 CSV 檔案名稱、工程師備註及分析時間。
- 設定 dev_user 所需的 SELECT 與 INSERT 權限。
- 整合 WEB 的分析結果儲存及歷史紀錄查詢功能。

---

### W14：Google 登入與會員資料同步

- 整合 WEB Google OAuth 與 PostgreSQL Member 資料表。
- 建立 POST /api/auth/sync 會員同步 API。
- 使用 Pydantic Schema 驗證會員資料格式。
- 使用 Repository 處理會員新增與更新。
- 透過 google_sub 識別相同會員，避免重複建立。
- 更新會員最後登入時間 last_login。
- 使用 is_active 判斷會員是否停用。
- 使用 Internal API Key 驗證 WEB 與 DB 之間的服務請求。

#### 相關檔案

| 檔案 | 用途 |
|---|---|
| psql/analysis_history.sql | 建立歷史紀錄資料表及權限 |
| WEB/server.py | 執行分析結果新增與查詢 |
| WEB/site/js/history.js | 顯示個人歷史紀錄 |

W13 的固定模型預測紀錄使用 web_analysis_history 獨立保存，W15 新增的實驗分析則透過 experiment_batch 與 analysis_run 整合至 EER Model。
---

### W15：實驗資料庫設計與 WEB 整合

本週將原本獨立保存的分析結果，進一步整合至 EER Model 的資料架構，建立可支援多次實驗及不同參數比較的資料庫。

#### Class 與 Object 整合

- 使用 public.class 管理平台目錄。
- 使用 public.inheritance 建立目錄上下層關係。
- 建立 process_eer.co，連接分類目錄與實驗物件。
- 建立實驗分析目錄及 v_experiment_directory View。
- 透過 CO 讓相同的 Dataset 與 Model 可以被不同目錄重用。

#### 實驗資料管理

- 使用 file_hash 判斷是否為相同資料集，避免重複建立相同內容的資料集物件。
- 新增 experiment_batch，保存每次實驗的共用設定。
- 擴充 analysis_run，保存各組實驗參數及結果。
- 使用 JSONB 保存模型設定、評估指標及可疑因子。
- 使用 Batch ID 整合同一次執行的多組實驗。
- 使用 Foreign Key 與 Unique Constraint 維護資料關聯及唯一性。

#### API 與權限管理

- 新增 Experiment Router、Schema 及 Repository。
- 透過內部 API 金鑰驗證 WEB 後端請求。
- 確認會員存在且帳號為啟用狀態。
- 使用 SQLAlchemy Session 管理資料庫交易。
- 使用最小權限原則設定 dev_user 的資料表存取權限。
- 支援查詢目前會員最近 10 次實驗紀錄。

---

## 製程實驗資料庫架構

目前使用 public 與 process_eer 兩個 Schema，分別管理平台基礎資料及製程實驗資料。

| Schema | Table / View | 用途 |
|---|---|---|
| public | member | 保存登入會員資料 |
| public | class | 管理分類目錄 |
| public | inheritance | 建立父目錄與子目錄關係 |
| process_eer | object | 保存實驗物件的共用 OID |
| process_eer | co | 建立 Class 與 Object 的多對多關係 |
| process_eer | dataset | 保存資料集名稱、版本及檔案雜湊值 |
| process_eer | model | 保存模型名稱、演算法及版本 |
| process_eer | experiment_batch | 保存實驗批次及共用設定 |
| process_eer | analysis_run | 保存 Dataset 與 Model 的各組執行紀錄 |
| process_eer | web_analysis_history | 保存舊版固定模型預測紀錄 |
| process_eer | v_experiment_directory | 提供實驗目錄查詢 |

### EER Model 與實作對應

| EER 概念 | 實際資料表或欄位 |
|---|---|
| Class | public.class |
| Inheritance | public.inheritance |
| Object | process_eer.object |
| CO | process_eer.co |
| Dataset | process_eer.dataset |
| Model | process_eer.model |
| DM 執行關係 | process_eer.analysis_run |
| 實驗批次 | process_eer.experiment_batch |

Dataset、Model 與 AnalysisRun 透過 OID 對應 Object。

Dataset 與 Model 透過 analysis_run 建立多對多的執行關係，允許相同資料集與模型使用不同參數重複執行。

experiment_batch 則負責整合同一次操作所產生的多組實驗結果。

### 實驗資料保存流程

1. WEB 後端取得登入會員的 member_id。
2. DB API 驗證內部金鑰及會員狀態。
3. 取得實驗目錄 CID。
4. 透過 file_hash 查詢或建立 Dataset Object。
5. 取得對應的 Model Object。
6. 透過 CO 建立實驗資源與目錄的關聯。
7. 建立 Experiment Batch，取得 batch_id。
8. 為各組實驗建立 AnalysisRun Object 及執行紀錄。
9. 保存實驗參數、評估指標及高風險樣本。
10. 完成資料庫交易並回傳實驗批次資訊。

---

## 專案檔案結構

```text
DB/
├── api/
│   ├── alembic/
│   │   ├── versions/
│   │   └── env.py
│   │
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── notes.py
│   │   │   ├── root.py
│   │   │   ├── subclass.py
│   │   │   ├── users.py
│   │   │   └── experiment.py
│   │   │
│   │   ├── core/
│   │   │   ├── auth.py
│   │   │   ├── database.py
│   │   │   ├── db_test.py
│   │   │   └── security.py
│   │   │
│   │   ├── models/
│   │   │   ├── member.py
│   │   │   ├── note.py
│   │   │   └── user.py
│   │   │
│   │   ├── repositories/
│   │   │   ├── member.py
│   │   │   ├── subclass.py
│   │   │   └── experiment.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── note.py
│   │   │   ├── user.py
│   │   │   └── experiment.py
│   │   │
│   │   ├── logging_db.py
│   │   └── main.py
│   │
│   ├── alembic.ini
│   ├── requirements.txt
│   └── run.bat
│
├── psql/
│   ├── academic.sql
│   ├── process_eer.sql
│   ├── process_vdata.sql
│   ├── process_co.sql
│   ├── experiment_batch.sql
│   └── experiment_directory.sql
│
├── .gitignore
├── README.md
├── psql.md
└── ai.md
```

以上列出 W01～W11 的主要實作檔案，
省略部分初始化檔案、虛擬環境及快取檔案。

---

## 後端程式分層

| 目錄或檔案 | 負責內容 |
|---|---|
| main.py | 建立 FastAPI、註冊 Router、Middleware 及錯誤處理 |
| api/ | 接收 HTTP Request、定義 API 路徑及回傳 Response |
| models/ | 定義 SQLAlchemy ORM Model |
| schemas/ | 定義 Pydantic Request 與 Response 格式 |
| repositories/ | 執行資料查詢及資料庫操作 |
| core/database.py | 建立資料庫連線及管理 Session |
| core/auth.py | 驗證目前會員身分 |
| core/security.py | 建立及驗證 JWT |
| logging_db.py | 處理 API Session 與 Log 寫入 |
| alembic/ | 管理資料庫結構版本 |
| psql/ | 保存 PostgreSQL SQL Script |

### 實驗功能程式分層

| 檔案 | 用途 |
|---|---|
| `api/app/main.py` | 註冊 Experiment Router |
| `api/app/api/experiment.py` | 接收實驗保存及歷史查詢請求 |
| `api/app/schemas/experiment.py` | 定義及驗證實驗資料格式 |
| `api/app/repositories/experiment.py` | 執行資料庫新增、查詢及資料整理 |
| `api/app/core/database.py` | 提供資料庫連線及 Session |

### API 執行流程範例

以查詢分類下的物件清單為例：

```text
GET /api/subclass/objectlist/cid/2
    ↓
main.py
    ↓
api/subclass.py
    ↓
core/auth.py
    ↓
repositories/subclass.py
    ↓
public.vd_objectlist
    ↓
PostgreSQL
    ↓
JSON Response
```

透過程式分層，將 API 路徑、資料驗證、
身分驗證與資料庫查詢分開管理，
方便後續維護及重複使用。

---

## API Overview

### System API

| Method | Endpoint | 功能 |
|---|---|---|
| GET | `/api/health` | 確認 API 運作狀態 |
| GET | `/api/version` | 查詢版本 |
| POST | `/api/items` | 練習 POST 與資料驗證 |

### Root API

| Method | Endpoint | 功能 |
|---|---|---|
| GET | `/api/root` | 查詢根目錄的下層分類 |

### Authentication API

| Method | Endpoint | 功能 |
|---|---|---|
| GET | `/api/auth/me` | 查詢目前登入會員 |

### Class / Object API

| Method | Endpoint | 功能 |
|---|---|---|
| GET | `/api/subclass/pcid/{id}` | 查詢下層分類 |
| GET | `/api/subclass/objectlist/cid/{id}` | 查詢物件清單 |
| GET | `/api/subclass/object/{id}` | 查詢物件詳細資料 |

### Notes API

| Method | Endpoint | 功能 |
|---|---|---|
| POST | `/api/notes/` | 新增筆記 |
| GET | `/api/notes/` | 查詢全部筆記 |
| GET | `/api/notes/{note_id}` | 查詢單筆筆記 |
| PUT | `/api/notes/{note_id}` | 修改筆記 |
| DELETE | `/api/notes/{note_id}` | 刪除筆記 |

### Users API

| Method | Endpoint | 功能 |
|---|---|---|
| POST | `/api/users/` | 新增使用者 |
| GET | `/api/users/` | 查詢全部使用者 |
| GET | `/api/users/{user_id}` | 查詢單一使用者 |
| PUT | `/api/users/{user_id}` | 修改使用者 |
| DELETE | `/api/users/{user_id}` | 刪除使用者 |

Notes、Subclass 及 DB 的 Current Member API
需要通過 JWT 身分驗證。

### Experiment API

| Method | Endpoint | 功能 |
|---|---|---|
| POST | `/api/experiments` | 保存實驗批次及各組分析結果 |
| GET | `/api/experiments` | 查詢指定會員最近 10 次實驗紀錄 |

Experiment API 由 WEB 後端呼叫，使用 X-Internal-Key 驗證服務請求，並確認會員帳號狀態。

---

## 資料庫 SQL 檔案

| 檔案 | 用途 |
|---|---|
| `psql/academic.sql` | Class、Inheritance、Object、CO、Member、Function 與 View |
| `psql/process_eer.sql` | 建立 process_eer Schema 及 EER 資料表 |
| `psql/process_vdata.sql` | 建立 AI4I 資料集、模型及分析測試紀錄 |
| `psql/analysis_history.sql` | 建立舊版預測歷史紀錄資料表 |
| `psql/process_co.sql` | 建立分類目錄與實驗物件的關聯 |
| `psql/experiment_batch.sql` | 建立實驗批次及擴充分析執行紀錄 |
| `psql/experiment_directory.sql` | 建立實驗目錄、View 及資料集雜湊值欄位 |

---

## 本機執行方式

### 1. 專案目錄配置

WEB 與 DB 使用不同的 GitHub Repository，
但本機需放置於相同的父目錄下。

```text
Process_Anomaly_Platform/
├── WEB/
│   └── site/
└── DB/
    └── api/
```

DB 的 main.py 會使用相對於程式檔案的位置，
尋找 WEB/site 靜態網頁資料夾。

### 2. 進入 API 資料夾

從 DB Repository 根目錄執行：

```powershell
cd api
```

### 3. 建立 Python 虛擬環境

首次執行：

```powershell
python -m venv venv
```

### 4. 安裝 Python 套件

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. 設定環境變數

在 DB/api/ 建立 .env，設定以下環境變數。

| 環境變數 | 用途 |
|---|---|
| DATABASE_URL | PostgreSQL 資料庫連線資訊 |
| JWT_SECRET_KEY | JWT 簽章及驗證金鑰 |
| ACCESS_TOKEN_EXPIRE_SECONDS | JWT 有效時間 |

實際帳號、密碼及金鑰不公開於 Repository。

### 6. 確認 PostgreSQL 資料庫

確認 PostgreSQL 服務已啟動，並建立對應資料庫及應用程式帳號。

| 項目 | 設定 |
|---|---|
| Database | fastapi_dev |
| Database Port | 5432 |
| Application User | dev_user |
| Database Administrator | postgres |

透過 Alembic 管理課程 ORM 資料表的結構變更。

```powershell
.\venv\Scripts\python.exe -m alembic upgrade head
```

Class、Object、EER 等另外透過 SQL Script 建立的資料表，
需依照實際需求完成初始化及授權。

### 7. 啟動 FastAPI

```powershell
.\run.bat
```

當終端機出現以下訊息，代表 FastAPI 已完成啟動。

```text
Application startup complete.
```

實際連接埠依照 run.bat 設定。

### 8. API 測試

可透過以下路徑進行測試。

```text
/api/health
/api/version
/api/docs
```

其中 /api/health 用來確認 API 是否正常回應，
資料庫連線則需另外透過實際資料查詢進行驗證。

---

## 資料庫權限管理

本專案採用最小權限原則（Principle of Least Privilege）。

| Role | 用途 |
|---|---|
| postgres | 資料庫管理、建立資料表及權限設定 |
| dev_user | 應用程式所需的資料庫操作 |

依照各項功能需求授予適當的資料表及 Schema 權限，
避免一般應用程式使用資料庫管理者帳號執行日常操作。

---

## 版本管理

使用 Git 與 GitHub 管理專案程式及開發紀錄。

透過 .gitignore 排除：

```gitignore
venv/
__pycache__/
.env
```

主要版本管理內容包含：

- Python 程式
- PostgreSQL SQL Script
- Alembic Migration
- requirements.txt
- Markdown 學習紀錄
- 專案設定及啟動檔案

---

## 課程文件

| 文件 | 說明 |
|---|---|
| [README.md](README.md) | 專案介紹、技術架構、開發進度及執行方式 |
| [psql.md](psql.md) | 資料庫課程學習內容、SQL 操作及實作紀錄 |
| [ai.md](ai.md) | AI Coding 協助過程、問題分析、除錯及學習心得 |

---

## 後續改善方向

- 整合 Member 與 Object 的身分對應。
- 建立個人工作區及可自行管理的實驗目錄。
- 建立 Feature 資料表及 Dataset–Feature 關係。
- 完善資料集版本管理及原始資料保存。
- 支援多資料集與多模型實驗。
- 新增實驗名稱、備註修改及歷史紀錄搜尋。
- 完善實驗資料的權限管理。
- 練習 Docker 環境建置與部署。