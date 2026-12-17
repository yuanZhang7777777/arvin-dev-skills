# Changelog

所有对本研发 Skill 套件的显著改动均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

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
