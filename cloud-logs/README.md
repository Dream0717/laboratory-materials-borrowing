# Cloud Logs

This folder stores operation logs uploaded by the Laboratory Materials Borrowing System.

- Local DB keeps recent logs for admin/master viewing with role-based visibility.
- A background uploader (interval configurable by **Master**) pushes unsynced logs here as `.jsonl` files.
- File naming: `YYYYMMDD_HHMMSS_ops.jsonl`

## Configuration

Set one of these environment variables on the server:

- `CLOUD_LOG_GITHUB_TOKEN` (preferred) or `GITHUB_TOKEN`
- optional `CLOUD_LOG_GITHUB_REPO` (default: `Dream0717/laboratory-materials-borrowing`)
- optional `CLOUD_LOG_GITHUB_BRANCH` (default: `main`)

Token needs `contents: write` permission on the repository.
