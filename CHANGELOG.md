# Changelog

所有对本研发 Skill 套件的显著改动均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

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
