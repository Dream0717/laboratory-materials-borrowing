# 海康机器人实验室物料借用系统

面向实验室物料管理的内部 Web 系统，提供库存查询、借用、归还、延期、转销、申请审批、操作日志和到期邮件提醒。

- 线上系统：[https://dream.bj.cn](https://dream.bj.cn)
- GitHub 仓库：[Dream0717/laboratory-materials-borrowing](https://github.com/Dream0717/laboratory-materials-borrowing)
- 默认语言：简体中文
- 未登录访问：仅可查询库存，业务操作须登录并具备相应权限

> **数据安全提示**：本 GitHub 仓库目前为公开仓库。系统操作日志可能包含用户标识、操作内容和 IP 地址。不要把包含真实业务信息的日志、数据库、上传附件、密钥或账号密码推送到公开仓库。生产环境如需启用 GitHub 日志归档，应将目标仓库设为私有并使用权限受限的访问令牌。仓库历史提交也可能保留已删除文件的旧版本。

## 功能概览

| 模块 | 功能 |
| --- | --- |
| 库存查询 | 查看物料库存和状态；未登录用户仅可使用查询功能 |
| 物料台账 | 按物料名称、类型和序列号维护一物一码台账 |
| 批量入库 | 批量登记物料 |
| 我的借用 | 提交借用申请、上传押金付款截图、查看借用状态、扫码归还和申请延期 |
| 审批中心 | 审批借用、押金、延期、归还和转销申请 |
| 转销管理 | 提交转销申请并上传图片、PDF 等附件，等待审批 |
| 个人中心 | 查看个人物料与借用信息，维护邮箱和密码 |
| 操作日志 | 记录系统业务操作并按权限查看 |
| 邮件提醒 | 发送临近归还日期和逾期提醒，并记录邮件发送结果 |

## 业务流程

1. 在库存台账或扫码查询中选择物料并提交借用申请。
2. 上传押金付款截图并提交。
3. 管理员审批通过后办理借出。
4. 归还时逐件扫描物料码，未扫描的物料仍保持借用状态；需要更多时间时可提交延期申请。
5. 管理员验收归还并确认押金处理，或审批转销申请。

## 技术架构

- 后端使用 Python、Django、Django REST Framework 和 Daphne，HTTP 与 WebSocket 由 ASGI 应用处理。
- 数据库默认使用 SQLite。数据库文件可通过 `DJANGO_DB_NAME` 指定。
- 前端使用 Vue 2、Quasar 1 和 Vue I18n，源码及构建配置位于 `templates/`。
- 生产前端由 Quasar 构建到 `templates/dist/spa/`，后端与反向代理通过同一域名提供页面和 API。
- 用户上传文件保存在媒体目录中。生产环境可通过 `DJANGO_MEDIA_ROOT` 将上传文件放到应用目录之外。
- 生产服务器通过 systemd 管理 `labborrow.service`，由 Nginx 处理 HTTPS 和域名访问。

## 环境要求

本地开发建议使用以下版本：

- Python 3.12
- Node.js 18 和 npm
- Git

Windows 可使用 `requirements-win.txt`，Linux 服务器使用 `requirements.txt`。前端依赖由 `templates/package-lock.json` 锁定，使用 npm 安装。

## 本地运行后端

在项目根目录打开 PowerShell，创建虚拟环境并安装依赖：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-win.txt
```

配置本地开发环境并初始化数据库：

```powershell
$env:DJANGO_DEBUG = "1"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1"
python manage.py migrate
python manage.py check
```

使用 Daphne 启动后端：

```powershell
daphne -b 127.0.0.1 -p 8008 greaterwms.asgi:application
```

后端启动后可访问 [http://127.0.0.1:8008](http://127.0.0.1:8008)。仓库包含前端生产构建文件，因此只需启动后端也可以运行已构建的界面。

如需首次配置本地账户，按系统注册和管理员审批流程操作。仓库不提供可复用的默认生产账号或密码。

## 前端开发与构建

打开另一个终端，在 `templates/` 目录安装依赖：

```powershell
cd templates
npm ci
```

启动前端开发服务器：

```powershell
npx quasar dev
```

开发服务器默认地址为 [http://localhost:8080](http://localhost:8080)。前端 API 地址由 `templates/public/statics/baseurl.txt` 配置。默认值指向本机后端 `http://127.0.0.1:8008`，因此联调时需同时运行后端。

检查和构建前端：

```powershell
npm run lint
npx quasar build
```

构建结果写入 `templates/dist/spa/`。如果使用 Node.js 24 遇到旧版 Webpack 的 OpenSSL 哈希算法错误，可在当前 PowerShell 窗口临时设置兼容选项后重试：

```powershell
$env:NODE_OPTIONS = "--openssl-legacy-provider"
npx quasar build
```

使用 Node.js 18 可避免这项旧版 Webpack 与新版 Node.js 的兼容问题。

## 测试与代码检查

在项目根目录执行后端检查和测试：

```powershell
$env:DJANGO_DEBUG = "1"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,testserver"
python manage.py check
python manage.py test --verbosity=1
```

前端检查和构建命令见上文。当前前端 ESLint 仍会报告部分既有代码风格问题和第三方打包文件告警；持续集成中该步骤暂设为不阻断构建。

GitHub Actions 会执行 Django 检查与测试、前端检查与构建，以及提示性安全扫描。

## 生产部署

生产系统已部署，可通过 [https://dream.bj.cn](https://dream.bj.cn) 访问，无须在域名后添加端口。服务器使用 systemd 管理服务，常用维护命令如下：

```bash
sudo systemctl status labborrow.service
sudo systemctl restart labborrow.service
sudo journalctl -u labborrow.service -n 100 --no-pager
```

生产部署前应备份数据库与上传文件。不要在生产环境使用 `DJANGO_DEBUG=1`，也不要把数据库、上传目录、环境变量文件或服务器凭据提交到 GitHub。`DJANGO_SECRET_KEY` 和 `JWT_SIGNING_KEY` 必须设置为独立且足够随机的值，生产密钥不要写入 README 或代码仓库。

常用环境变量如下：

| 变量 | 用途 |
| --- | --- |
| `DJANGO_DEBUG` | 调试模式，生产环境应为 `0` |
| `DJANGO_SECRET_KEY` | Django 加密密钥，生产环境至少 50 个字符 |
| `JWT_SIGNING_KEY` | JWT 签名密钥，生产环境须与 Django 密钥分开设置 |
| `DJANGO_ALLOWED_HOSTS` | 允许访问的域名列表，多个值用逗号分隔 |
| `DJANGO_DB_NAME` | SQLite 数据库文件路径 |
| `DJANGO_MEDIA_ROOT` | 上传文件存储路径 |
| `CORS_ALLOWED_ORIGINS` | 允许跨域访问的来源，多个值用逗号分隔 |
| `EMAIL_HOST_USER`、`EMAIL_HOST_PASSWORD` | SMTP 邮箱和授权码；也可按系统邮件设置配置 |
| `CLOUD_LOG_GITHUB_TOKEN` | 可选的 GitHub 日志归档令牌，须评估仓库可见范围和日志隐私 |

到期邮件通过 Django 管理命令发送。部署环境需配置 SMTP，并由服务器定时任务按日执行：

```bash
python manage.py send_due_reminders
```

## 目录说明

```text
greaterwms/   Django 项目配置、URL 与 ASGI 入口
labborrow/    物料借用、归还、延期、转销、日志和邮件提醒
staff/        用户、角色和申请审批
userlogin/    登录接口
userprofile/  用户资料模型
utils/        权限、认证及通用工具
templates/src/      Vue 与 Quasar 前端源码
templates/public/   前端公共资源和 API 地址配置
templates/dist/spa/ 前端生产构建文件
img/                项目图片资源
```

## 维护说明

- 本仓库不再包含桌面或本地快捷启动脚本。
- 更新前端源码后，先构建 `templates/dist/spa/`，再运行测试并部署。
- 数据库结构变更需要生成并提交 Django migration 文件。
- 操作日志可能包含个人或业务信息。向 GitHub 同步日志前，确认归档目标为私有仓库，并限制访问令牌权限。
