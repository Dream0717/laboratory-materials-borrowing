# 物料台账借用/转销系统 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在单主机上交付可用的内网 Web 系统：未登录可查；登录后按条码办理借用（支付宝押金 + OCR）与转销；管理员审批与待办；逾期邮件；本机日志 + 按间隔推送 GitHub `log/`；用户意见反馈；界面文案克制。

**Architecture:** `apps/api`（FastAPI + SQLite + 本机 OCR + SMTP + 日志滚动/云同步）提供鉴权与业务 API；`apps/web`（React + TypeScript + Vite）提供查询/办理/管理/反馈界面。主机与个人浏览器共用同一前端。上传文件存本地目录；收款码种子自仓库 `img/`；云日志以间隔打包 commit 到仓库 `log/`。

**Tech Stack:** Python 3.12+、FastAPI、SQLAlchemy 2、SQLite、Pydantic v2；Vite、React 18、TypeScript；OCR 优先本机引擎（如 PaddleOCR / rapidocr，选型在 Task 6 钉死一种）；邮件 SMTP。

**Spec:** `docs/superpowers/specs/2026-12-08-lab-materials-borrowing-design.md`

## Global Constraints

- 未登录仅查询；写操作需 `active` 用户。
- 借用/转销定位物料：仅条码扫入或手输，禁止列表点选发起。
- 条码 = `{产品类型}{产品名称}{序列号}`，无 `+`；例 `2DAreaCameraMV-CH120-10GCDA9874348`；只整串精确匹配。
- 押金仅支付宝；默认收款码 `img/支付宝收款码.jpg`；OCR 样本对齐 `img/付款截图.jpg`。
- 借用前转销：无押金；借用后转销：可退押金并入已转销库。
- 用户名注册提示固定文案：`请输入HikLink用户名`。
- UI：少提示，避免说明书式引导；错误时再反馈。
- 每次有效改动提交并 `git push`；提交说明按文件备注变更。
- 提交信息使用仓库既有风格，正文列文件级改动。

## Review Focus

- 重复提交同一在库条码的借用/转销并发：后者应失败，物料不得双挂。
- OCR 失败或乱码：仍允许手填提交，不得 500 阻断。
- 未审批通过时物料状态不得变为 `borrowed` / `resold`。
- 访客调用写接口（借用/转销/审批）应 401/403。
- 转销证明与付款截图：非管理员且非申请人不得下载。
- 云日志推送失败不得导致主 API 不可用；Token 不得出现在日志文件中。
- 未登录不可提交反馈。

---

## File Structure

```
apps/api/
  pyproject.toml / requirements.txt
  app/main.py
  app/config.py
  app/db.py
  app/models.py
  app/schemas/
  app/auth/
  app/services/barcode.py
  app/services/ocr.py
  app/services/mail.py
  app/services/notifications.py
  app/services/logging_setup.py
  app/services/cloud_log_sync.py
  app/routers/
  tests/
apps/web/
  package.json
  src/main.tsx
  src/api/client.ts
  src/auth/
  src/pages/QueryPage.tsx
  src/pages/LoginPage.tsx
  src/pages/RegisterPage.tsx
  src/pages/HandlePage.tsx          # 条码输入 → 借用|转销
  src/pages/BorrowWizard.tsx
  src/pages/ResaleWizard.tsx
  src/pages/MyRequestsPage.tsx
  src/pages/FeedbackPage.tsx
  src/pages/admin/*
  src/components/AdminTodoHost.tsx  # 待办弹窗（文案短）
img/                                # 已有素材，运行时复制到 data/
data/                               # gitignore：sqlite、uploads、本地 logs
log/                                # 云日志归档目录（由同步任务写入并 push）
docs/
```

---

### Task 1: 仓库脚手架与健康检查

**Files:**
- Create: `apps/api/requirements.txt`, `apps/api/app/main.py`, `apps/api/app/config.py`, `apps/api/tests/test_health.py`
- Create: `apps/web/package.json`, `apps/web/vite.config.ts`, `apps/web/tsconfig.json`, `apps/web/index.html`, `apps/web/src/main.tsx`, `apps/web/src/App.tsx`
- Modify: `.gitignore`（若需补 `apps/**/node_modules` 等）

**Interfaces:**
- Produces: `GET /api/health` → `{ "status": "ok" }`；Web dev 可代理 `/api`

- [ ] **Step 1: 写失败测试** `tests/test_health.py`：`test_health_ok` 断言 status_code==200 且 `status=="ok"`

- [ ] **Step 2: 运行确认失败**

Run: `cd apps/api && pytest tests/test_health.py::test_health_ok -v`  
Expected: FAIL（app 未就绪）

- [ ] **Step 3: 实现 FastAPI `app` 与 `/api/health`；Vite React 空壳 + proxy**

- [ ] **Step 4: 再跑测试 PASS；`npm run build` 在 `apps/web` 成功**

- [ ] **Step 5: Commit + push**（备注各新文件职责）

---

### Task 2: 数据模型与数据库会话

**Files:**
- Create: `apps/api/app/db.py`, `apps/api/app/models.py`
- Create: `apps/api/tests/test_models_barcode.py`

**Interfaces:**
- Produces: SQLAlchemy models：`User`, `Material`, `BorrowRecord`, `DepositRecord`, `ResaleRecord`, `Notification`, `SystemConfig`, `Feedback`；枚举状态与 spec §8 一致（含 `resold`, `pending_resale`, `converted_to_resale`）
- Produces: `get_session()` 依赖；启动时 `create_all`；`DATA_DIR` 下 SQLite

- [ ] **Step 1: 测试** `test_barcode_field_has_no_plus`：构造类型/名称/序列号后 `Material.barcode == "2DAreaCameraMV-CH120-10GCDA9874348"`

- [ ] **Step 2: 运行确认失败**

- [ ] **Step 3: 实现 models + `build_barcode(type, name, serial) -> str`（禁止插入 `+`）**

- [ ] **Step 4: 测试 PASS**

- [ ] **Step 5: Commit + push**

---

### Task 3: 注册 / 登录 / 管理员确认 / 访客只读

**Files:**
- Create: `apps/api/app/auth/*`, `apps/api/app/routers/auth.py`, `apps/api/app/routers/admin_users.py`
- Create: `apps/api/tests/test_auth.py`
- Create: `apps/web/src/pages/LoginPage.tsx`, `RegisterPage.tsx`, `apps/web/src/auth/*`, `apps/web/src/api/client.ts`

**Interfaces:**
- Consumes: User model
- Produces:
  - `POST /api/auth/register` body `{ username, password, email, display_name? }` → 201，用户 `pending_approval`
  - `POST /api/auth/login` → token/session
  - `POST /api/admin/users/{id}/approve`（管理员）
  - 种子管理员：环境变量 `BOOTSTRAP_ADMIN_USERNAME` / `BOOTSTRAP_ADMIN_PASSWORD`
- 注册页用户名 placeholder / 标签辅助仅：`请输入HikLink用户名`（无其它长说明）

- [ ] **Step 1: 测试**
  - `test_register_creates_pending_user`
  - `test_pending_user_cannot_call_write_endpoint`（可先对占位 `POST /api/materials` 或专用 ping）
  - `test_guest_write_returns_401`
  - `test_approve_then_login_ok`

- [ ] **Step 2: 跑测失败 → 实现 → PASS**

- [ ] **Step 3: Web 注册/登录页（文案克制）**

- [ ] **Step 4: Commit + push**

---

### Task 4: 物料管理与条码查询

**Files:**
- Create: `apps/api/app/routers/materials.py`, `apps/api/app/services/barcode.py`, `apps/api/tests/test_materials.py`
- Create: `apps/web/src/pages/QueryPage.tsx`, `apps/web/src/pages/admin/MaterialsPage.tsx`

**Interfaces:**
- Produces:
  - `POST /api/materials`（管理员）：生成无 `+` barcode
  - `GET /api/materials/by-barcode/{code}`：**访客可调**；404 if missing
  - `GET /api/materials` 列表查询：访客只读；**响应不含「一键借用」类动作字段**
- Review Focus 钉测：`test_lookup_is_exact_match_only`（带 `+` 的串查不到无 `+` 物料）

- [ ] **Step 1: 写测 → 红 → 实现 → 绿**

- [ ] **Step 2: QueryPage：条码输入查询；未登录可进。Admin 物料 CRUD 短标签**

- [ ] **Step 3: Commit + push**

---

### Task 5: 办理入口（条码 → 借用 | 转销）与挂账规则

**Files:**
- Create: `apps/api/app/routers/handle.py`（或拆 borrow/resale 前置校验）
- Create: `apps/api/tests/test_handle_entry.py`
- Create: `apps/web/src/pages/HandlePage.tsx`

**Interfaces:**
- Produces: 登录用户 `GET` 物料 by barcode 后前端仅两个动作：借用 / 转销；无列表点选页
- Produces: 管理员可选 `accountable_user_id`；普通用户忽略该字段并强制本人
- Review Focus：`test_concurrent_lock_second_borrow_fails`（同一 `in_stock` 物料二次 pending 失败）

- [ ] **Step 1: 测并发/权限 → 实现锁定 `pending_borrow` / `pending_resale` 规则（可与 Task 6/8 共用服务函数 `lock_material`）**

- [ ] **Step 2: HandlePage UI**

- [ ] **Step 3: Commit + push**

---

### Task 6: 借用 + 押金上传 + OCR

**Files:**
- Create: `apps/api/app/routers/borrows.py`, `apps/api/app/services/ocr.py`, `apps/api/app/services/deposit.py`
- Create: `apps/api/tests/test_borrow_deposit.py`, `apps/api/tests/test_ocr_alipay_sample.py`
- Create: `apps/web/src/pages/BorrowWizard.tsx`
- Copy/seed: 启动时将 `img/支付宝收款码.jpg` 写入 `SystemConfig` / `data/static/`

**Interfaces:**
- Produces:
  - `POST /api/borrows` `{ barcode, due_date, accountable_user_id? }` → 创建借用+押金 draft，物料 `pending_borrow`
  - `GET /api/config/alipay-qr` → 图片
  - `POST /api/borrows/{id}/deposit/screenshot` multipart → 存文件 + OCR 填 `DepositRecord` 字段（金额取绝对值、支付时间、订单号、商家订单号、收款方、商品说明、付款方式）
  - `POST /api/borrows/{id}/deposit/confirm` 申请人确认提交 → 押金 `submitted`，通知管理员
- OCR：对 `img/付款截图.jpg` 的回归测试允许部分字段为空，但**不得抛未捕获异常**；失败路径仍返回 200 + 空手填
- Review Focus：`test_ocr_failure_still_allows_confirm_with_manual_fields`

- [ ] **Step 1: OCR 样本测 + 借用 API 测（红→绿）**

- [ ] **Step 2: BorrowWizard：应还日、收款码图、上传、可编辑 OCR 字段、确认（无长说明）**

- [ ] **Step 3: Commit + push**

---

### Task 7: 管理员审批借用/押金与申请人进度

**Files:**
- Create: `apps/api/app/routers/approvals.py`, `apps/api/app/services/notifications.py`
- Create: `apps/api/tests/test_approve_borrow.py`
- Create: `apps/web/src/pages/MyRequestsPage.tsx`, `apps/web/src/pages/admin/ApprovalsPage.tsx`, `apps/web/src/components/AdminTodoHost.tsx`

**Interfaces:**
- Produces:
  - `POST /api/admin/borrows/{id}/approve` → 物料 `borrowed`，押金 `approved`，消待办
  - `POST /api/admin/borrows/{id}/reject` `{ reason }` → 物料回 `in_stock`，可同单重提
  - `GET /api/me/requests` 短状态列表
  - `GET /api/admin/notifications/pending`；前端 AdminTodoHost 有待办则弹窗（标题短，如「待处理」）
- Review Focus：`test_unapproved_borrow_material_not_borrowed`

- [ ] **Step 1: 测审批状态机 → 实现 → 绿**

- [ ] **Step 2: 管理端审批 + 待办弹窗 + 我的进度**

- [ ] **Step 3: Commit + push**

---

### Task 8: 归还、退押金、延期、邮件逾期

**Files:**
- Create: `apps/api/app/routers/returns.py`, `apps/api/app/routers/extensions.py`, `apps/api/app/services/mail.py`
- Create: `apps/api/tests/test_return_refund.py`, `apps/api/tests/test_extension.py`, `apps/api/tests/test_overdue_mail.py`
- Create: `apps/web` 对应短页

**Interfaces:**
- Produces:
  - `POST /api/borrows/{id}/return` `{ barcode }` 必须匹配 → `pending_return`
  - `POST /api/admin/borrows/{id}/accept-return` → `in_stock` / `returned`
  - `POST /api/borrows/{id}/deposit/refund-request` 仅验收后
  - `POST /api/admin/deposits/{id}/refund-confirm`
  - `POST /api/borrows/{id}/extensions` → 审批通过只改 `due_date`，不新建押金
  - 定时或启动时检查任务：`due_date < today && status==borrowed` → SMTP 发申请人邮箱（配置缺失则记日志不崩）
- Review Focus：`test_refund_request_before_accept_forbidden`

- [ ] **Step 1: 测 → 实现 → 绿 → UI → Commit + push**

---

### Task 9: 转销（借前 / 借后）

**Files:**
- Create: `apps/api/app/routers/resales.py`, `apps/api/tests/test_resale.py`
- Create: `apps/web/src/pages/ResaleWizard.tsx`, `apps/web/src/pages/admin/ResoldLibraryPage.tsx`

**Interfaces:**
- Produces:
  - `POST /api/resales` `{ barcode, files[] }` 自 `in_stock` → `pending_resale`，无押金
  - `POST /api/borrows/{id}/resales` 自 `borrowed` + 证明文件
  - `POST /api/admin/resales/{id}/approve`：
    - 借前：物料 `resold`
    - 借后：借用 `converted_to_resale`，可走退押金，物料 `resold`
  - `GET /api/materials?status=resold` 已转销库
  - 证明下载鉴权：仅管理员或申请人
- Review Focus：`test_resale_proof_forbidden_for_other_user`；`test_pre_borrow_resale_has_no_deposit`

- [ ] **Step 1: 测 → 实现 → 绿 → UI → Commit + push**

---

### Task 10: 本机日志、云日志同步、意见反馈

**Files:**
- Create: `apps/api/app/services/logging_setup.py`, `apps/api/app/services/cloud_log_sync.py`
- Create: `apps/api/app/routers/feedback.py`, `apps/api/app/routers/admin_settings.py`
- Create: `apps/api/tests/test_cloud_log_sync.py`, `apps/api/tests/test_feedback.py`
- Create: `apps/web/src/pages/FeedbackPage.tsx`, `apps/web/src/pages/admin/FeedbackAdminPage.tsx`, `apps/web/src/pages/admin/LogSettingsPage.tsx`
- Create: `log/.gitkeep`

**Interfaces:**
- Produces:
  - 本机日志目录（如 `data/logs/`，gitignore）；审计关键操作写结构化行
  - `SystemConfig.cloud_log_interval_minutes`（默认 `60`）；`PUT /api/admin/settings/cloud-log-interval`
  - 后台任务按间隔：若有新日志 → 复制/追加到仓库 `log/YYYY-MM-DD/*.log` → `git add/commit/push`（需 `GITHUB_LOG_TOKEN` 或沿用已有 remote 凭据）；无新内容则跳过
  - `POST /api/feedback` `{ body }`（登录用户）；`GET /api/admin/feedback`；`POST /api/admin/feedback/{id}/status`
  - 新反馈 → 管理员 Notification
- Review Focus：`test_cloud_sync_failure_does_not_raise_to_request`；`test_guest_cannot_post_feedback`；推送提交信息不得包含 token

- [ ] **Step 1: 测间隔配置与反馈权限 → 实现日志与同步（可 mock git push）→ 绿**

- [ ] **Step 2: 反馈页 + 管理端设置/反馈列表（文案短）**

- [ ] **Step 3: Commit + push**

---

### Task 11: 端到端打通与部署说明

**Files:**
- Create: `README.md`（启动步骤短：安装、种子管理员、SMTP 可选、云日志 Token 可选、局域网访问）
- Create: `apps/api/tests/test_e2e_smoke.py`：访客查 → 注册审批 → 建物料 → 借用押金审批 → 归还；借前转销；反馈一条
- Modify: 必要时 `apps/web` 路由守卫（未登录可 Query，不可进办理）

**Interfaces:**
- Produces: README 可让陌生人在主机拉起服务；e2e smoke 绿

- [ ] **Step 1: smoke 测试红→绿**

- [ ] **Step 2: README + 登录路由守卫核对**

- [ ] **Step 3: Commit + push**

---

## Spec coverage（自检）

| Spec 项 | Task |
|---------|------|
| 未登录仅查询 | 3, 4, 11 |
| 主机与个人均可办 | 架构 + 5（同源 UI） |
| 条码无 + / 禁止点选 | 2, 4, 5 |
| 借用+支付宝+OCR | 6, 7 |
| 应还/延期/邮件 | 8 |
| 归还扫码后退押 | 8 |
| 转销借前/借后 | 9 |
| 管理员待办弹窗 | 7 |
| HikLink 提示 | 3 |
| 本机/云日志 + 间隔 | 10 |
| 意见反馈 | 10 |
| UI 少提示 | 全局 + 各 Web 任务 |
| GitHub 每改必推 | 各 Task 末步 |

## 执行说明

实现时每完成一个 Task 必须 push；提交正文列出该次涉及文件及改动一句说明。
