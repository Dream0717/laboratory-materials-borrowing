# 操作日志归档

本目录用于保存系统上传的操作日志归档文件。

- 数据库保留近期日志，并按角色控制查看范围。
- 后台上传器会将尚未同步的日志写入本目录，文件格式为 `.jsonl`。上传间隔可在系统设置中调整。
- 文件名格式为 `YYYYMMDD_HHMMSS_ops.jsonl`。

## 服务器配置

在服务器环境变量中设置以下配置：

- 优先使用 `CLOUD_LOG_GITHUB_TOKEN`，也可使用 `GITHUB_TOKEN`。
- 可选设置 `CLOUD_LOG_GITHUB_REPO`，默认值为 `Dream0717/laboratory-materials-borrowing`。
- 可选设置 `CLOUD_LOG_GITHUB_BRANCH`，默认值为 `main`。

令牌需要具备该仓库的 `contents: write` 权限。请勿将令牌写入仓库文件。
