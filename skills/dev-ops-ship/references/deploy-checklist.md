# 发布与服务器部署检查手册

## 1. GitHub / GitLab PR 交付模板
```markdown
## Summary
- <本次核心业务/技术变更 1-3 条>

## Verification
- `python -X utf8 <preflight_check.py> --repo .` -> `ok: true`
- `<unit / integration test command>` -> `<pass summary>`
- `<build / typecheck command>` -> `<0 errors>`

## Deployment & Rollback
- **新增环境变量**：<仅列变量名，无则写无>
- **数据库迁移**：<迁移命令或“无结构变更”>
- **回滚方式**：<一键回滚命令或策略>
```

## 2. Docker / Docker Compose 部署检查
- [ ] `Dockerfile` 使用明确版本号基础镜像（如 `python:3.12-slim`、`node:20-alpine`），不盲用 `latest` 导致突发破坏。
- [ ] `.dockerignore` 排除了 `.git`、`.venv`、`node_modules`、`.env`、本地测试日志与临时大文件。
- [ ] 所有 `.sh` 启动脚本已确认是 LF 换行符并有可执行权限。
- [ ] 数据库、上传附件、向量库索引均已挂载持久化卷（Named Volume 或宿主机绝对路径）。
- [ ] 配置了 `restart: unless-stopped` 与 `healthcheck`。
- [ ] 上线后必须执行三连验：
  1. `docker compose ps` 确认容器状态为 `Up (healthy)` 而非 `Restarting`；
  2. `docker compose logs --tail=80` 确认无导入报错/未捕获异常；
  3. 实际请求健康检查与核心只读接口验证返回 `200`。

## 3. Linux SSH / Nginx / Systemd 部署检查
- [ ] 上线前记录当前线上 Commit SHA / 镜像版本，并备份关键配置或数据库快照。
- [ ] 修改 Nginx 配置后先运行 `nginx -t` 校验语法，再执行 `nginx -s reload`（零中断重载）。
- [ ] 若服务含 SSE / LLM 流式响应 / WebSocket，确认 Nginx 已关缓冲并配置足够超时与 Upgrade 头。
- [ ] Systemd 服务变更后执行 `systemctl daemon-reload` + `systemctl restart <svc>` + `journalctl -u <svc> -n 50 --no-pager` 验证无报错。
- [ ] 部署完成后同步记录一条清晰回滚指令（例如切回备份 SHA/镜像并重启服务）。
