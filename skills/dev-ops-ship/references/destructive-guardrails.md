# 跨平台高危命令护栏（Windows PowerShell / cmd & Linux Bash）

执行系统命令前，按“链式子命令”逐段核查（包括 `&&`、`;`、`|`、`sudo`、`xargs`、`bash -c`、`powershell -c` 内部）。

## 1. HIGH 级红线（硬阻断，绝不自动执行）
- 递归删除根目录、用户主目录、系统目录或 `~/.ssh` 等核心个人凭证目录。
- 对 `main` / `master` / 默认主干分支执行 `git push -f`（强制覆盖远端历史）。
- 磁盘格式化或底层覆写：`dd of=/dev/...`、`mkfs`、`Format-Volume`、`Clear-Disk`。
- 生产数据库无备份直接 `DROP DATABASE`、`DROP TABLE`、`TRUNCATE`、`FLUSHALL` 或无 `WHERE` 条件的 `DELETE FROM` / `UPDATE`。

## 2. ASK 级高危操作（必须先列出影响面并获用户确认）

### 通用 Linux / macOS / Git / 容器
| 风险类别 | 典型高危命令 |
| --- | --- |
| 递归或跨目录删除 | `rm -rf <非临时目录>`、`find ... -delete`、`rsync --delete` |
| Git 丢弃工作成果 | `git reset --hard`、`git checkout -- <path>`、`git clean -fdx`、`git stash drop`、`git push --force-with-lease`、删除远端分支 |
| Git 历史改写 | `git filter-branch`、`git filter-repo`、`git reflog expire --expire=now` |
| 数据库重置 | `prisma migrate reset`、`dropdb`、`alembic downgrade`（涉及删列/删表） |
| 容器与云资源销毁 | `docker rm -f`、`docker volume rm`、`docker system prune`、`kubectl delete`、`terraform destroy` |

### Windows PowerShell / cmd 专项
| 风险类别 | 典型高危命令（含常见别名与短参数） |
| --- | --- |
| 强制/递归删除 | `Remove-Item` / `rm` / `ri` / `del` / `erase` / `rd` / `rmdir` 搭配 `-Recurse` (`-r`) 或 `-Force` (`-fo`) |
| cmd 静默目录删除 | `rd /s /q <dir>`、`rmdir /s`、`del /s` |
| 文件清空与 .NET 直删 | `Clear-Content`、`[IO.Directory]::Delete(...)`、`[IO.File]::Delete(...)` |
| 不透明动态执行 | `powershell -EncodedCommand`、`irm <url> \| iex`、`Invoke-Expression` |

## 3. 安全临时目录例外（无需反复打扰确认）
仅当删除目标**全部**位于以下安全范围、且路径不含 `..` 时，可视为常规清理：
- 系统临时目录（`/tmp/...`、`$env:TEMP/...`）内由本次任务创建的临时文件；
- 项目内可一键重新生成的构建/缓存产物：`dist`、`build`、`.next`、`__pycache__`、`.pytest_cache`、`node_modules`、`.venv`。
