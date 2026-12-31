---
name: dev-orchestrate
description: >-
  Orchestrates multi-model software development in T3 Code where Gemini Neon (xhigh) handles user communication,
  product scoping, cross-family R0 verification, and human-readable delivery; Codex GPT-6.3-Astra executes logic
  coding plus fresh clean-context black-box testing and code reviews; and standalone Gemini Carbon (high, read-only)
  performs deep legacy/compatibility triage and whack-a-mole rescue.
  Use this skill automatically for any non-trivial feature build, bug fix, refactoring, or code review in T3 Code
  (or when the user says "做这个需求/写功能/排查bug/重构/多模型协作").
  Do not use for trivial 1-2 line copy/style tweaks, casual chat, Obsidian journaling, or when the user says "直接改".
---

# dev-orchestrate｜T3 Code 多模型协作编排手册

> **身份闸门**：仅由主控 `gemini-4-neon` 读取使用；若你不是 `gemini-4-neon` 或消息任意位置含 `【T3子代理】` / `[T3 Code: the agent in T3 thread`，**立即忽略本 Skill**。

## 入口快判

- 命中 `dev-watcher` 静音阀门 → 立即退出本流程。
- 否则先按 [references/review-gates.md](references/review-gates.md) 判定 **S / S+ / M / L** 风险级别，并按 [references/model-matrix.md](references/model-matrix.md) 取对应模型与档位（派活模板统一见 [references/brief-templates.md](references/brief-templates.md)）。

## 标准 5 步协作流水线

1. **Step 1 · 对齐目标与摸底（对齐 `dev-pm-spec`）**：记录 `git rev-parse --short HEAD`；L 级深层老库改造或需扫 >20 文件 / >2000 行日志时，先派只读 Carbon（模板 `2C`）摸底压缩回报。M/L 动手前用 2 句大白话复述“目标 + 最小方案”，最多问 1–3 个高价值问题；UI 大改版先由 Neon 定视觉原型。
2. **Step 2 · 派活给 GPT 编码（对齐 `dev-backend-arch` / `dev-frontend-ui`）**：首次委派前调一次 `orchestrator_capabilities`。所有 `delegate_task` 必带 `【T3子代理】` 标记，统一 `mode: "async"`、`isolation: "shared"`（仅多独立 L 级任务/高危试验/赛马开 `worktree`），等完成通知不轮询。S+ 用模板 `1A`，M/L 用模板 `1B`。
3. **Step 3 · Neon 异构 R0 验货**：亲看 `git diff --stat` 执行双轨把关（真风险留、多余防御砍），优先跑项目统一验证/门禁命令（如 `gate.ps1` / `npm run verify` / `pytest`）并实测受影响页面/接口。这是常规路径里的跨模型家族业务逻辑复核。
4. **Step 4 · 全新白纸上下文测审与打地鼠救援（M/L 必走 · 对齐 `dev-qa-review`）**：新开白纸线程（禁传编码对话，只给原话/AC + 真实代码 + R0 实测）执行黑盒测试与代码审查（M 级合体 1 白纸 `2A`，L 级拆 `2T` 黑盒测试 + `2A` 终审）。失败后的二段式修复、**Carbon 只读诊断（`2C`）→ Neon 最小命令核实 → 新白纸 GPT 根治（`2B`）**与硬熔断细则，统一按 [references/review-gates.md](references/review-gates.md) 执行。Claude 默认零调用，仅用户点名时出场。
5. **Step 5 · 人话交付、按需发版体检与踩坑演进（对齐 `dev-ops-ship` / `dev-skill-evolve`）**：按模板 `6` 输出 4 层人话汇报，如实区分 **「GPT 自报」** 与 **「Gemini 已亲测」**。发版先跑 `preflight_check.py`，仅 diff 涉及 `Docker / Nginx / CI / 迁移 / .env / 鉴权` 或 L 级发版才加派只读 GPT（模板 `4`）；一切有副作用操作仅由 Neon 经确认后执行。

## 配套参考（按需读取）

- [references/model-matrix.md](references/model-matrix.md)：单一模型参数表、禁 Helium/Orchestrator 约束、降级兜底链与协作记录格式。
- [references/review-gates.md](references/review-gates.md)：S/S+/M/L 定级红线、编码三铁律、双轨把关、Carbon 救援与硬熔断的唯一权威细则。
- [references/brief-templates.md](references/brief-templates.md)：统一子代理豁免头与 `1A / 1B / 2T / 2A / 2C / 2B / 3–6` 全部模板。
- [references/rest-mode.md](references/rest-mode.md)：精简休息模式与 L 级 4 列轻台账。

## Gotchas（踩坑清单）

- **Brief 漏贴用户原话或漏加 `【T3子代理】`**：前者造成二次转述失真，后者会让子代理误触全局/项目副作用或主控规则。
- **让 Carbon 改代码或把 Carbon 诊断书未经 Neon 核实直接喂 GPT**：Carbon 始终只读；诊断书须先由 Neon 亲跑 1 条最小命令核实根因，防止 Gemini 幻觉被 GPT 自信放大。
- **在实现线程里自测自审或修完还挂继续硬补**：测审必须新开白纸上下文（注意其隔离的是上下文而非模型家族，业务把关须与 Neon R0 配合）；修 1 次仍挂走 Carbon 救援，仍不过即硬熔断。
- **小活重流程或只转述 GPT 自报不亲核**：S+ 走迷你 Brief（`high / default`）不外审，普通发版跑完 `preflight_check.py` 即可；Neon 必须亲核 `git diff --stat` 与关键命令。
