# Changelog

所有对本研发 Skill 套件的显著改动均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [1.4.0] - 2026-12-22

### Fixed
- **子代理身份隔离与零串台（P0）**：
  - `rules/orchestrator-gemini.md` 与 `skills/dev-orchestrate/SKILL.md` 首行加入身份闸门（非 `gemini-4-neon` 或消息任意位置含 `【T3子代理】`/`[T3 Code: the agent in T3 thread` 即忽略），彻底防止 Claude / Codex 子代理误读主控规则；
  - `rules/codex-child.md` 改为任意位置匹配子代理标记、优先级覆盖全局**及项目级**副作用条款、明确屏蔽 `dev-orchestrate`、`Documentation alignment gate`、`neat-freak`、`Work log`、`obsidian-memory`；
  - `scripts/sync_skills.py` 改为 `dev-orchestrate` 仅分发到 Gemini 侧与本地 Hub，并自动清理 `~/.agents/skills`、`~/.claude/skills` 历史副本；同步前强制执行校验并如实回报 `ok`。
- **`preflight_check.py` 三项硬伤修复 + 回归测试（P0）**：
  - `run_git` 强制 `-c core.quotepath=off`，彻底修复中文文件名绕过敏感文件/语法/CRLF 扫描的漏洞；
  - 默认扫描范围自动并入相对上游的已提交未推送差异（`@{u}...HEAD`），扫描数为 0 时输出明确警告；
  - 已跟踪 `.sh` 改用 `git ls-files --eol` 区分索引 CRLF（阻断）与 Windows `core.autocrlf=true` 仅工作区 CRLF（降级为警告），消除误报；
  - 新增零依赖标准库单测 `tests/test_preflight.py`（7 个用例全覆盖）。

### Changed
- **大幅 No-Prose 瘦身与口径收口（P1）**：
  - `rules/orchestrator-gemini.md` 从 5.2 KB 精简至约 2.1 KB，审查/重修/熔断/交付细则收口至单一维护点，消除跨文件重复膨胀；
  - 废除混用的 `x/10` 打分，统一为唯一 `L2–L5` 实证确信度门禁（普通 CRITICAL ≥ L3，红线 ≥ L4）；
  - 统一修复路由（第 1 次续发原线程 / 方向错直接走 2B，第 2 次必走 2B 新线程，轮次统一按修复次数计）并恢复 `dev-qa-review` 范围蔓延停手刹车；
  - 新增 S+ 3 段迷你 Brief、限定重型发版条件才派 GPT 体检、量化主控上下文保护阈值（>20 文件或 >2000 行日志）、打通 `VERIFY.md` 触发与 R0 读取、升级 `dev-watcher.md` 提示与 `evolve_skill.py status` 高频 target 聚合；
  - 升级 `scripts/validate_skills.py` 增补 `references/*.md` 断链检查、`tests/*.py` 语法检查、淘汰模型 ID 与跨文件主模型一致性检查。

## [1.3.0] - 2026-12-22

### Added
- 吸收 Lauren Tan (`@poteto`) 演讲《All Code Is Slop (Except Mine)》与 `pstack` 的轻量高杠杆工程实践：
  - **`dev-skill-evolve` 升维阶梯（Encode Lessons in Structure）**：同类踩坑重复 ≥2 次优先升维为架构约束、类型/Lint/确定性脚本、回归测试，最后才写 Markdown 文字，并在新增时顺手裁剪过时或已被脚本覆盖的重复条款（No-Prose）。
  - **`dev-ops-ship/scripts/preflight_check.py` 机械化拦截 `.sh` CRLF 换行**：把原文字 Gotcha 正式升级为确定性阻断检查（新增 `crlf_shell_scripts` 字段与可执行修复提示），同步删除冗余文字 Gotcha。
  - **`dev-qa-review` 5 级确信度 + 核心安全事实 + 实跑取证**：审查方对高风险 `CRITICAL` 优先在系统临时目录跑一次性只读探针推至 `L4/L5`，杜绝静态盲猜；熔断新增 `Attack the Premise`（先验证两次失败共享的隐含前提）。
  - **`dev-orchestrate` 与全局规则升级**：修复轮改为「仅极小笔误续发，首次未过/结构返工直接新开干净 GPT 线程（模板 2B）」；补充 Neon 主控上下文保护（海量扫库下沉只读 GPT）、M/L 开工前 2 句复述目标、直说权、可选 worktree 双方案赛马，以及 `dev-frontend-ui` 长期主力项目 `VERIFY.md` Feature Map 约定。

## [1.2.0] - 2026-12-21

### Added
- 新增 T3 Code 全局多模型编排 Skill `skills/dev-orchestrate/`（含 4 份按需加载参考文档：`model-matrix.md`、`brief-templates.md`、`review-gates.md`、`rest-mode.md`），实现 **Gemini Neon (`xhigh`) 唯一对客沟通把关 + Codex GPT-6.3-Astra (`high`/`xhigh`, `default`) 承接重编码、干净上下文审查、发版前深度安全体检/运维脚本编写与踩坑根因提炼 + Claude 仅按点名调用** 的全流程轻量化闭环。
- 新增按端分流的全局规则文件：
  - `rules/orchestrator-gemini.md`（≤4 KB，仅同步到 Antigravity / T3 Code 插件 `arvin-dev-orchestrator`，杜绝推给 Codex 触发递归派活）；
  - `rules/codex-child.md`（≤1.5 KB，仅同步到 `~/.codex/AGENTS.md` 独立标记块，通过 `【T3子代理】` 首行标记隔离全局副作用）。

### Changed
- 升级 `rules/dev-watcher.md`：静音阀门明确按“当前消息意图”判定（不按工作区一刀切），并将 6 个 `dev-*` Skill 与多模型编排对齐为检查清单与交接契约，返工提示仅由主控发出。
- 升级 `scripts/sync_skills.py` 与 `scripts/validate_skills.py`：支持 7 个 Skill + 3 份规则按端精准分发，并新增单规则文件 ≤20 KB 安全红线检查（低于 Antigravity 24 KB 截断上限）。
- 扩充 `evals/trigger_evals.json` 与 `evals/task_evals.json`，覆盖混合工作区意图路由与多模型协作端到端断言。

## [1.1.0] - 2026-12-17

### Added
- 新增轻量全局观察哨规则 `rules/dev-watcher.md`（免背 Skill 名称自动按实质开发任务路由 + 小改动/非开发场景强制静音 + 4 大真实返工信号自动举手提示优化）。
- 升级 `scripts/sync_skills.py`：同步 6 个 Skill 的同时，自动将 `rules/dev-watcher.md` 无损注入到 Codex（`~/.codex/AGENTS.md`）、Claude Code（`~/.claude/CLAUDE.md`）与 Antigravity / T3 Code 全局规则插件（`plugins/arvin-dev-watcher/rules/AGENTS.md`），支持 `--no-watcher` 参数按需关闭。
- 升级 `scripts/validate_skills.py`：新增 `rules/dev-watcher.md` 存在性与篇幅上限检查。

## [1.0.0] - 2026-12-17

### Added
- 基于 Anthropic Agent Skills 官方规范对 `garrytan/gstack` 核心研发流完成二次创作，发布首批 6 个正交核心 Skill：
  - `dev-pm-spec`：产品需求澄清、4 种范围姿态（Expansion / Selective / Hold / Reduction）、前提质疑与可执行 PRD 交付。
  - `dev-backend-arch`：架构与后端契约先行设计、数据模型完整性准则、4 路径错误追踪与 Python/FastAPI/Node 实战规范。
  - `dev-frontend-ui`：设计系统约束、反 AI 模板味视觉准则、5 态交互验收与安全浏览器联调规范。
  - `dev-qa-review`：合并前证据门禁审查（`CRITICAL` vs `INFORMATIONAL` + 置信度校准）与“先写复现单测再修复”的 QA 自调节闭环。
  - `dev-ops-ship`：上线预检流水线、跨平台（Windows PowerShell + Linux Bash）高危命令护栏、回滚预案，以及确定性预检脚本 `preflight_check.py`。
  - `dev-skill-evolve`：跨项目会话单源真相（SSOT）演进引擎，解决多项目并行时如何无缝沉淀踩坑并同步推送 GitHub。
- 新增工具链脚本：`scripts/validate_skills.py`、`scripts/sync_skills.py`、`scripts/evolve_skill.py`。
- 新增 Anthropic 风格评测集：`evals/trigger_evals.json`（触发正负例）与 `evals/task_evals.json`（端到端工程断言）。
- 新增跨会话轻量收件箱：`EVOLUTION_INBOX.md`。
