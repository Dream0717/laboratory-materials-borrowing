# 物料台账与借用系统

单主机内网 Web：查询 / 借用（支付宝押金）/ 转销 / 审批 / 反馈 / 日志归档。

## 启动

```bash
# API
cd apps/api
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Web（另开终端）
cd apps/web
npm install
npm run dev
```

默认管理员：`admin` / `admin123`（可用环境变量 `BOOTSTRAP_ADMIN_USERNAME`、`BOOTSTRAP_ADMIN_PASSWORD` 覆盖）。

可选：`GITHUB_LOG_TOKEN`（云日志推送）、SMTP（逾期邮件，后续任务完善）。

## 测试

```bash
cd apps/api
pytest -q
```
