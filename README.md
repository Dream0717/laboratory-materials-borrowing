# 物料台账与借用系统

单主机内网 Web：查询 / 借用（支付宝押金）/ 转销 / 审批 / 反馈 / 日志归档。

## 启动

前端在 `apps/web`，**不要在仓库根目录直接 `npm install`**（根目录没有前端依赖清单时会报 ENOENT）。

### 方式 A：一键（推荐，Windows）

```powershell
# 首次先装后端依赖
pip install -r apps/api/requirements.txt

# 根目录执行，会分别打开 API(:8000) 与 Web(:5173)
.\start.ps1
```

浏览器打开：http://127.0.0.1:5173

### 方式 B：两个终端

```powershell
# 终端 1 - API
cd apps/api
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 终端 2 - Web
cd apps/web
npm install
npm run dev
```

根目录也可用：

```powershell
npm run install:web
npm run api
npm run dev
```

默认管理员：`admin` / `admin123`（可用环境变量 `BOOTSTRAP_ADMIN_USERNAME`、`BOOTSTRAP_ADMIN_PASSWORD` 覆盖）。

可选：`GITHUB_LOG_TOKEN`（云日志推送）、SMTP（逾期邮件，后续任务完善）。

## 测试

```powershell
cd apps/api
pytest -q
```
