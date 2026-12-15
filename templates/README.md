# 前端说明

本目录包含系统前端源码及生产构建配置。生产环境使用仓库内的 `dist/spa` 构建文件，由后端统一提供服务。

修改前端源码后，可在本目录安装依赖、运行检查并重新构建：

```bash
npm ci
npm run lint
npx quasar build
```

Quasar 配置说明见[官方文档](https://quasar.dev/quasar-cli/quasar-conf-js)。
