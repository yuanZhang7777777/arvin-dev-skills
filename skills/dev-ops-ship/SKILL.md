---
name: dev-ops-ship
description: >-
  Manages release preflight checks, secret scanning, safe Git push/PR creation, Docker/Linux deployment verification,
  rollback planning, and Windows/Linux destructive command guardrails.
  Use this skill whenever the user asks to ship changes, prepare a release, create a PR/MR, deploy to a server,
  write Dockerfile/docker-compose/Nginx/CI pipelines, check production safety, or says "准备上线/发版/提PR/打包部署/检查密钥泄露/开启安全防误删",
  even if they do not explicitly mention "DevOps".
  Do not use for initial PRD scoping (use dev-pm-spec), backend business logic design (use dev-backend-arch),
  UI styling (use dev-frontend-ui), or in-depth bug debugging/unit test loops (use dev-qa-review).
---

# dev-ops-ship｜安全发布、运维交付与高危命令护栏

保证每一次打包、提 PR、推送和服务器上线都**可验证、无密钥泄露、可秒级回滚，且绝不误执行不可逆毁灭性命令**。

## 绝对安全红线（Destructive Guardrails — 常驻生效）

执行任何涉及删除、重写 Git 历史、清空数据库、清理容器或线上重启的命令前，先核对 [references/destructive-guardrails.md](references/destructive-guardrails.md)：
- **硬阻断（绝不自动执行）**：递归删根目录/用户目录/系统目录；强推 `main`/`master`（`git push -f`）；磁盘格式化；无 `WHERE` 条件的生产 `DELETE`/`UPDATE`、`DROP DATABASE`/`DROP TABLE`/`TRUNCATE`。
- **必须先停下来请用户明确确认**：
  - Linux/macOS：`rm -rf`（非临时/缓存构建目录）、`git reset --hard`、`git clean -fdx`、`docker system prune`、`docker rm -f`、`kubectl delete`；
  - Windows PowerShell/cmd：`Remove-Item -Recurse -Force`（`ri -r -fo`）、`rd /s /q`、`del /s`、`Clear-Content`、运行未知远端脚本（`irm ... | iex`）。
- **可安全放行的临时目录例外**：仅限当前项目内的构建产物或明确临时缓存（`dist`、`build`、`.next`、`__pycache__`、`.pytest_cache`、明确位于 `/tmp` 或系统临时目录下的单次临时目录，且路径中绝不含 `..`）。

## 5 步安全发布与上线流水线

### Step 1：运行确定性预检脚本（不靠肉眼扫密钥）
在目标项目根目录先运行本 Skill 自带的跨平台预检脚本：

```powershell
python -X utf8 "<SKILL_DIR>/scripts/preflight_check.py" --repo "."
```

脚本会自动核验并输出 JSON 报告：
- 当前分支名与是否处于默认分支/游离 HEAD；
- 未提交改动与未跟踪文件清单；
- 是否误追踪 `.env` / `*.pem` / `*.key` 等敏感文件；
- 当前 diff 中是否命中疑似硬编码 API Key / Token / 私钥块（仅报文件名与行号，绝不回显明文）；
- 变更 `.py` 文件的基础语法编译检查，以及 `.sh` 脚本是否含 Windows CRLF（`\r\n`）换行（已跟踪文件区分索引 `i/crlf` 阻断 vs 仅工作区 `w/crlf` 警告；未跟踪新 `.sh` 按字节阻断；同时自动纳入已提交未推送的 `@{u}...HEAD` 差异与中文路径）。

> **门禁**：若 `secret_findings`、`tracked_sensitive_files`、`python_syntax_errors` 或 `crlf_shell_scripts` 非空，**立即中止发布**，先修复或清理密钥并核查是否需要轮换泄露凭证。

### Step 2：核对测试与审查前置条件
- 确认核心单元测试/构建已通过（如 `pytest` / `npm run build` / `docker build`），且 `dev-qa-review` 未遗留未解决的 `CRITICAL` 问题。
- 涉及版本化发布或对外仓库时，检查 `CHANGELOG.md` / `README.md` / `.env.example` 是否与本次新增配置项同步。

### Step 3：准备发布产物与回滚预案
按部署形态查阅 [references/deploy-checklist.md](references/deploy-checklist.md)：
- **GitHub / GitLab PR/MR**：生成精简清晰的标题与正文（改了什么、为什么改、验证了哪些命令与结果、部署/回滚注意点）。
- **Docker / Linux 服务器部署**：先备份当前运行配置或数据库快照 → 确认 `.env` 变量齐全 → 执行最小停机构建/重启 → **执行上线后健康检查（`/health`、核心日志无 traceback、端口监听正常）** → 明确写出 1 条可立即执行的回滚命令（如回退上一镜像 Tag 或 `git checkout <prev_sha>`）。

### Step 4：显式授权边界（未获指令不擅自外发）
- **本地检查、生成配置、写回滚预案**：可直接完成。
- **执行 `git push`、合并主干、操作生产服务器/数据库重启**：仅在用户明确要求发布/推送/上线时执行；若用户只说“帮我检查能不能发”，停在预检报告即可。

### Step 5：输出上线回执
交付结构化回执：**目标分支/Commit SHA + `preflight_check.py` 结果 + 实测健康检查结果 + 回滚指令**。

## 配套文件（按需读取）

- `scripts/preflight_check.py`：跨平台确定性发布预检脚本（分支、中文路径安全、未提交+已提交未推送差异、敏感文件、正则密钥扫描、Python 语法与 `.sh` CRLF 索引/工作区区分检查）。
- [references/destructive-guardrails.md](references/destructive-guardrails.md)：Windows PowerShell / cmd 与 Linux / SQL / Git / Docker 高危命令完整对照表。
- [references/deploy-checklist.md](references/deploy-checklist.md)：Docker Compose、Linux SSH / Nginx / Systemd 上线检查与回滚操作手册。

## Gotchas（踩坑清单）

- **`.env` 曾提交过一次，后面加进 `.gitignore` 并不会从 Git 历史里消失**：必须用 `git ls-files` 确认已不再被追踪；若曾推过远端，必须立刻轮换密钥。
- **Nginx 反向代理 SSE / WebSocket 时默认缓冲卡住流式输出**：LLM 流式接口必须在 Nginx location 配置 `proxy_buffering off;`、`proxy_read_timeout 300s;` 及 WebSocket `Upgrade`/`Connection` 头。
- **Docker 容器内没设非 root 用户或漏挂持久化卷**：数据库/上传文件未挂命名卷或宿主机目录，容器重建一次直接清库。
- **只看 `docker compose up -d` 返回 0 就以为上线成功**：容器可能 2 秒后因缺环境变量 `CrashLoop` 退出——上线后必须查 `docker compose ps` 与最近 50 行日志 + 真实 HTTP 健康探针。
