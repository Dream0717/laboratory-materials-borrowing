# HIKROBOT 海康机器人 · 实验室物料借用系统

基于 GreaterWMS 定制。

## 快捷启动

任选其一：

1. **桌面快捷方式**：双击「海康机器人WMS」
2. **双击项目根目录** `启动.bat`
3. PowerShell：

```powershell
.\start-local.ps1
```

浏览器打开：http://127.0.0.1:8008/

## 登录账号

| 用户名 | 密码 |
|--------|------|
| `admin` | `admin123` |

首次注册已写入演示主数据（公司、仓库、供应商、客户、商品等）。

## 语言

系统默认 **简体中文**。右上角「更改语言」可切换其他语言；首次打开会自动写入中文偏好。

## 物料借用（新增模块，不影响原 WMS）

左侧菜单 **物料借用**，含：

1. **物料台账**：一物一码（类型+名称+序列号）
2. **批量入库**：批量建档
3. **扫码查询**：扫码枪/粘贴条码快查并借用
4. **我的借用**：提交押金截图、申请归还、延期
5. **审批中心**：押金/借用审批、归还验收
6. **个人中心**：台账与借用统计

流程：台账/扫码发起借用 → 上传押金截图并确认 → 审批通过后出借 → 扫码申请归还 → 管理员验收退押。

## 手动启动

```powershell
cd "E:\ChatGPTItem\Laboratory Materials Borrowing System"
.\.venv\Scripts\activate
daphne -b 0.0.0.0 -p 8008 greaterwms.asgi:application
```

## 环境说明

- Python：3.12（虚拟环境 `.venv`）
- 依赖：优先使用 `requirements-win.txt`（Windows / Python 3.12 可用轮子）
- 数据库：默认 SQLite（`db.sqlite3`）
- 前端：已构建的 Quasar SPA（`templates/dist/spa`），由后端同端口托管
- API 地址：`templates/dist/spa/statics/baseurl.txt` → `http://127.0.0.1:8008`

## 前端开发（可选）

仅在改前端源码时需要：

```powershell
cd templates
npm install
npx quasar dev
# 或打包回 dist：
npx quasar build
```

## 停止服务

```powershell
Get-NetTCPConnection -LocalPort 8008 -ErrorAction SilentlyContinue |
  Select-Object -ExpandProperty OwningProcess -Unique |
  ForEach-Object { Stop-Process -Id $_ -Force }
```
