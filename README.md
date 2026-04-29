# Billing & Ledger Practice App（计费与账本练手项目，NG 面试向）

This is a **small-but-complete** practice project tailored for **Toronto NG (New Grad) SDE interviews**.  
这是一个为**多伦多 NG（应届）SDE 面试**定制的**小而全**练手项目。

It focuses on fundamentals you should understand and explain:  
它覆盖你需要“懂原理、会调用、能讲清楚”的后端基础：
- **REST APIs（接口）**
- **Auth / JWT（鉴权/令牌）**
- **Database + Migrations（数据库 + 迁移）**
- **Tests（测试：单元/集成）**
- **Docker deployment（容器化/部署）**
- **Tiny frontend（极简前端调用 API）**

> Scope principle（范围原则）: **wide coverage, shallow depth（全面但不深）**.  
> We keep the domain realistic（业务真实：billing/ledger/reconciliation 计费/账本/对账） but avoid over-engineering（不做过度工程化）.

---

## What you will build（你会做出什么）

A mini B2B billing backend（一个迷你 B2B 计费后端）:
- Users can register/login (JWT)
- Admin can manage customers
- Create invoices, record payments, and generate ledger entries
- Run a simple reconciliation job
- Provide health checks, OpenAPI docs, and a consistent error format

### Why this domain fits Toronto roles（为什么这个业务贴 Toronto 岗位）
- Finance/enterprise systems are common in Toronto, and they care about:
  - **SQL + transactions（事务）**
  - **idempotency（幂等）**
  - **state machines（状态机）**
  - **auditability（可审计）**
  - **reliable APIs + tests（稳定接口 + 测试）**

---

## Tech stack (recommended)（推荐技术栈）

### Backend（后端）
- **Python 3.12**
- **FastAPI** (REST + OpenAPI / Swagger 文档)
- **SQLAlchemy 2.0** (ORM / 对象关系映射)
- **Alembic** (migrations / 数据库迁移)
- **PostgreSQL** (database / 数据库)
- **Pytest** (tests / 测试)
- **Docker + Docker Compose** (local + deploy-friendly / 本地与部署友好)

### Frontend（极简前端，用于练 API 调用）
Pick one (we’ll keep it minimal):
- Option A: **Next.js** (recommended for Toronto NG full-stack postings)
- Option B: **React + Vite**

Frontend goals（前端目标）:
- login（登录）, list invoices（发票列表）, create invoice（创建发票）, record payment（记录付款）
- learn how to call APIs（调用接口）, handle auth headers（鉴权请求头）, and show errors（展示错误）

---

## Architecture (simple layered design)（架构：简单分层）

We’ll use a practical, interview-friendly structure:

- **API layer（接口层）** (`app/api/*`)
  - Routing（路由）, request/response schemas（请求/响应模型）, status codes（状态码）
- **Schema layer（模型/校验层）** (`app/schemas/*`)
  - Pydantic models for validation（校验） + serialization（序列化）
- **Service layer（业务层）** (`app/services/*`)
  - Business logic（业务逻辑）, authorization decisions（鉴权/权限）, transactions（事务）
- **Repository layer（数据访问层）** (`app/repositories/*`)
  - Database reads/writes（读写数据库） (SQLAlchemy queries)
- **Core utilities（公共能力）** (`app/core/*`)
  - config（配置）, logging（日志）, security（安全）, error handling（错误处理）
- **DB（数据库层）** (`app/db/*`)
  - SQLAlchemy session setup（会话）, models（表模型）, Alembic integration（迁移）

Why this architecture（为什么选这套）:
- Clear boundaries（边界清晰） = easy to test（好测） + easy to explain in interviews（好讲）
- Avoids heavy patterns（避免重模式） like DDD/hexagonal（领域驱动/六边形架构） that are overkill for NG prep（对 NG 过度）

---

## Core concepts covered (interview checklist)（面试覆盖点清单）

- **REST fundamentals（REST 基础）**: CRUD, status codes（状态码）, pagination（分页）, filtering（过滤）
- **JWT auth（JWT 鉴权）**: login（登录）, protected routes（受保护路由）, role-based access（角色权限，基础版）
- **Input validation（输入校验）**: Pydantic validation + error mapping（错误映射）
- **Consistent error responses（统一错误格式）**: stable error codes（错误码稳定） + request id（请求 ID）
- **Transactions（事务）**: invoice payment creates ledger entries atomically（原子性写入账本）
- **Idempotency（幂等）**: prevent double-payment（防止重复扣款） with an idempotency key（幂等键）
- **Migrations（迁移）**: evolve schema with Alembic（用迁移演进表结构）
- **Testing（测试）**:
  - unit tests（单元测试） for services
  - integration tests（集成测试） with real Postgres（真实数据库） (Docker)
- **Deploy basics（部署基础）**:
  - Dockerfile + docker-compose
  - env vars（环境变量）, health checks（健康检查）
- **Minimal frontend（极简前端）**:
  - calling APIs（调用接口）, storing token（存 token）, handling errors（处理错误）

---

## Domain overview (MVP)（业务概览）

### Entities（实体/表）
- **User**
  - `id`, `email`, `password_hash`, `role` (ADMIN | ACCOUNTANT | CUSTOMER_USER)
- **Customer**
  - `id`, `name`, `status`
- **Invoice**
  - `id`, `customer_id`, `currency`, `amount_cents`, `status`, `due_date`
- **Payment**
  - `id`, `invoice_id`, `amount_cents`, `provider_ref`, `status`, `idempotency_key`
- **LedgerEntry（账本流水）** (append-only / 只追加不修改)
  - `id`, `customer_id`, `invoice_id`, `payment_id`, `type`, `amount_cents`, `created_at`
- **AuditLog**
  - `id`, `actor_user_id`, `action`, `resource_type`, `resource_id`, `meta_json`, `created_at`

### State machines (kept simple)（状态机：保持简单）
- Invoice status:
  - `DRAFT -> SENT -> PAID`
  - `DRAFT -> VOID`
- Payment status:
  - `RECEIVED -> APPLIED`
  - `RECEIVED -> REJECTED` (optional)

---

## API spec (MVP)（接口清单）

Base URL:
- Local backend: `http://localhost:8000`

### Health & meta（健康检查与元信息）
- `GET /health`
  - returns service health and DB connectivity
- `GET /version`
  - returns git sha/version string (simple)

### Auth
- `POST /auth/register`
  - body: `{ email, password }`
  - returns: user + token
- `POST /auth/login`
  - body: `{ email, password }`
  - returns: `{ access_token, token_type }`
- `GET /auth/me`
  - header: `Authorization: Bearer <token>`
  - returns current user

### Customers（客户，ADMIN only / 仅管理员）
- `POST /customers`
- `GET /customers` (pagination)
- `GET /customers/{customerId}`
- `PATCH /customers/{customerId}`

### Invoices（发票）
- `POST /invoices`
  - create invoice (ADMIN/ACCOUNTANT)
- `GET /invoices`
  - list invoices with pagination/filter:
    - `?page=1&pageSize=20&customerId=...&status=SENT&sort=createdAt:desc`
- `GET /invoices/{invoiceId}`
- `PATCH /invoices/{invoiceId}`
  - update DRAFT fields, or move state (e.g. DRAFT->SENT, DRAFT->VOID)

### Payments（支付/收款，idempotent / 幂等）
- `POST /payments`
  - header: `Idempotency-Key: <uuid>`
  - body: `{ invoiceId, amountCents, providerRef }`
  - behavior:
    - creates Payment
    - atomically applies to invoice + creates ledger entry (transaction)

### Ledger（账本）
- `GET /ledger`
  - list ledger entries with filters:
    - `?customerId=...&from=...&to=...&page=...`

### Reconciliation（对账：简单 job 接口）
- `POST /jobs/reconcile`
  - restricted (ADMIN)
  - runs a lightweight reconciliation routine:
    - verifies invoice totals vs ledger sums
    - records a job result

---

## API conventions（接口约定）

### Pagination（分页）
Use query params:
- `page` (default 1)
- `pageSize` (default 20, max 100)

Response:
```json
{
  "data": [],
  "pageInfo": { "page": 1, "pageSize": 20, "total": 123 }
}
```

### Error format (consistent across endpoints)（统一错误格式）
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request",
    "details": [{ "field": "email", "reason": "invalid" }],
    "requestId": "req_abc123"
  }
}
```

Common error codes:
- `VALIDATION_ERROR`
- `UNAUTHORIZED`
- `FORBIDDEN`
- `NOT_FOUND`
- `CONFLICT`
- `INTERNAL_ERROR`

---

## Database design notes (Postgres)（数据库设计要点）

Key constraints/indexes we’ll implement（面试友好）:
- Unique:
  - `users.email`
  - `payments.idempotency_key` (or unique per invoice)
- Index:
  - `invoices(customer_id, created_at)`
  - `ledger_entries(customer_id, created_at)`
- Foreign keys everywhere
- Monetary fields stored as **integer cents（分）** (`amount_cents`) to avoid float issues（避免浮点精度问题）

---

## Testing plan (what matters for NG interviews)（测试计划：NG 最重要的部分）

### Unit tests (fast)（单元测试：快）
Target: `services/*`
- invoice state transitions
- permission checks
- idempotency behavior (same key returns same result)

### Integration tests (realistic)（集成测试：更像真实环境）
Run with Dockerized Postgres:
- migrations apply cleanly
- register/login flow
- create customer -> create invoice -> post payment -> ledger created
- pagination/filtering works
- unauthorized/forbidden behavior

---

## Local development workflow (planned commands)（本地开发流程：计划的命令）

We will add these once code exists:
- `docker compose up -d db`
- `uvicorn app.main:app --reload --port 8000`
- `pytest -q`

OpenAPI docs（接口文档）:
- Swagger UI: `GET /docs`
- OpenAPI JSON: `GET /openapi.json`

---

## Environment variables (planned)（环境变量：计划）

Backend:
- `APP_ENV=dev|test|prod`
- `DATABASE_URL=postgresql+psycopg://...`
- `JWT_SECRET=...`
- `JWT_EXPIRES_MINUTES=60`
- `LOG_LEVEL=INFO`

---

## Deployment basics (Docker)（部署基础：Docker）

Deliverables we’ll add:
- `Dockerfile` (backend)
- `docker-compose.yml` (backend + db)
- Healthcheck wired to `/health`

Goal: make it easy to explain “how I would deploy this” in an NG interview:
- build image, run container, configure env vars, connect to managed Postgres

---

## Minimal frontend (practice only)（极简前端：只为练调用）

Pages:
- `/login` (email/password, store token)
- `/invoices` (list + filters)
- `/invoices/new` (create)
- `/payments/new?invoiceId=...` (record payment)

Key learning points:
- attach `Authorization: Bearer <token>`
- handle error format and show helpful messages

---

## Milestones (execution order)（里程碑/推进顺序）

M0: project skeleton + `/health` + DB connection + migrations baseline  
M1: customers + invoices CRUD + list pagination  
M2: auth + protected routes + roles  
M3: payments + idempotency + ledger entries + transaction  
M4: test suite (unit + integration)  
M5: docker + “deploy story” + tiny frontend calling APIs  

---

## Success criteria (what “done” means)（完成标准）

- All endpoints listed above exist and are documented in `/docs`
- DB migrations are the only way to change schema
- `pytest` covers key flows
- `docker compose up` runs the system locally
- Frontend can login and complete the invoice->payment flow

