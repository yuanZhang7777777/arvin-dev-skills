---
name: dev-orchestrate
description: >-
  Orchestrates multi-model software development in T3 Code where Gemini Neon (xhigh) handles user communication,
  product scoping, UX verification, and human-readable delivery while Codex GPT-6.3-Astra (high/xhigh, default tier)
  executes logic coding, debugging, and clean-context adversarial code reviews.
  Use this skill automatically for any non-trivial feature build, bug fix, refactoring, or code review in T3 Code
  (or when the user says "做这个需求/写功能/排查bug/重构/多模型协作").
  Do not use for trivial 1-2 line copy/style tweaks, casual chat, Obsidian journaling, or when the user says "直接改".
---

# dev-orchestrate｜T3 Code 多模型协作编排手册（Neon 主控 + GPT 执行）

> **身份闸门**：仅由主控 `gemini-4-neon` 读取使用；若你不是 `gemini-4-neon` 或消息任意位置含 `【T3子代理】` / `[T3 Code: the agent in T3 thread`，**立即忽略本 Skill**。

## 1. 快判：静音与定级（详规见 [references/review-gates.md](references/review-gates.md)）

- **静音阀门**：改 1–2 行文案/样式、闲聊、记 Obsidian/周报或用户说“直接改” → 立即退出本流程。
- **风险定级**：
  - **S**：无逻辑微调 → Neon 直改；含极简几行逻辑（S+）→ 用 [brief-templates.md](references/brief-templates.md) **模板 1A（3 段迷你 Brief）** 派 GPT `medium`/`high`，不外审。
  - **M**：常规多文件/前后端联调/排障 → GPT `high` 实现 + Neon R0 验货 + 新开干净 GPT `high` 审查，**最多 2 次修复**。
  - **L**：触及红线（鉴权/迁移/公共契约/算价计费/并发幂等/生产发布）→ 可先开 1 次只读 GPT `xhigh` 架构咨询 + GPT `xhigh` 实现 + Neon R0 + 新开 GPT `xhigh` 审查，**最多 3 次修复**。

## 2. 标准 5 步协作流水线

### Step 1：对齐目标与方案（对齐 `dev-pm-spec`）
- 摸清仓库入口并记录 `git rev-parse --short HEAD`；**单次需读 >20 个文件或日志 >2000 行时，先派只读 GPT 扫完压缩回报**。
- M/L 动手前先用 **2 句大白话复述“用户目标 + 最小改动方案”**，最多问 1–3 个高价值问题；遇拖重架构的多余加法敢于直说劝退；效果/UI 大改版先由 Neon 定视觉原型再加固。

### Step 2：派活给 GPT（对齐 `dev-backend-arch` / `dev-frontend-ui`）
- 首次委派前调一次 `orchestrator_capabilities`（模型参数与降级链唯一维护点见 [references/model-matrix.md](references/model-matrix.md)）。
- **所有 `delegate_task`（含用户点名调用 Claude）正文必须包含 `【T3子代理】` 标记**；S+ 用模板 1A，M/L 用模板 1B（必贴用户原话 + 验收 + 不做项/复杂度预算 + 遇阻不反问停手）。
- 使用 `codex` 主模型（`mode: "async"`, `isolation: "shared"`, `serviceTier: "default"`），等完成通知不轮询；仅 ≥2 个独立 L 级任务、高危试验或用户要求双方案赛马时开 `isolation: "worktree"`。

### Step 3：Neon 亲核与 R0 验货
1. 跑 `git diff --stat` 核对越界与过度工程（双轨把关：真风险留，多余防御/坏补丁注释砍）。
2. 重跑第 0 层自动门禁（lint / 类型检查 / 相关测试）。
3. **R0 真实入口冒烟**：**若项目根目录存在 `VERIFY.md`，优先按其执行**；否则按实际受影响页面/接口实测。

### Step 4：干净审查与二段式修复（M/L 必走 · 对齐 `dev-qa-review`）
- 新开干净 `delegate_task`（`role: "review"`, `mode: "async"`, `isolation: "shared"`，禁传实现聊天记录），统一执行 `dev-qa-review` 的 `CRITICAL / INFORMATIONAL` 与 **L2–L5 确信度门禁**。
- **二段式修复路由（轮次统一指修复次数）**：
  - **第 1 次修复**：续发原实现 GPT 线程（仅当审查判定根本方向错了，直接用模板 2B 开新干净线程）；
  - **第 2 次修复**：一律用模板 2B **新开干净 GPT 线程**并先验证共享前提（`Attack the Premise`）；
  - **第 2 次修复仍未过** → 触发硬熔断，停止打补丁，只准减法/降级/缩范围报用户定夺。
- **Claude 默认零调用**：仅用户明确点名时才调用（且同样带 `【T3子代理】`）。

### Step 5：人话交付、按需发版体检与踩坑演进（对齐 `dev-ops-ship` / `dev-skill-evolve`）
- 按模板 6 输出去 AI 味的 4 层人话汇报（待拍板项与推荐置顶，每项标明 **「GPT 自报」** 或 **「Gemini 已亲测」**，绝不把能自己跑的检查甩给用户）。
- **发版预检（`dev-ops-ship`）**：先跑 `preflight_check.py`；**仅当 diff 涉及 `Docker / Nginx / CI / 数据库迁移 / .env / 权限鉴权` 或属 L 级发版时**，才加派 GPT 做只读深度体检；`commit / push / PR / 线上部署` 只由 Neon 经用户确认后执行。
- **踩坑演进（`dev-skill-evolve`）**：仅 Neon 在发生真实返工时发 1 行提示；遵循升维阶梯，深度抽象/体检可派只读 GPT 出草案，由 Neon 把关落盘同步。

## 配套参考（按需读取）

- [references/model-matrix.md](references/model-matrix.md)：单一模型参数表、降级兜底链与协作记录格式。
- [references/brief-templates.md](references/brief-templates.md)：S+ 迷你 Brief、M/L 8 段 Brief、审查 Brief、2B 干净重修 Brief、重型发版/踩坑 Brief 与 4 层人话模板。
- [references/review-gates.md](references/review-gates.md)：S/M/L 红线清单、编码三铁律、双轨把关与硬熔断细则。
- [references/rest-mode.md](references/rest-mode.md)：6 行精简休息模式与 L 级 4 列轻台账。

## Gotchas（踩坑清单）

- **Brief 漏贴用户原话或漏加 `【T3子代理】`**：前者会导致二次转述失真，后者会让子代理触发全局/项目级副作用规则（如写 Obsidian 或把 Claude 当主控）。
- **在实现线程里自审或 2 次失败后继续硬补**：审查必须新开干净上下文；同根因失败 2 次必须先验证共享前提再做减法，禁止死循环打补丁。
- **用 8 段大 Brief 派 3 行小修、或每次改文案发版都拉 GPT 体检**：小活走 S+ 迷你 Brief，普通发版跑完 `preflight_check.py` 即可，别把轻量架构用成官僚流程。
- **只转述 GPT 自报不亲核**：Neon 必须亲看 `git diff --stat` 并重跑关键命令，如实区分「GPT 自报」与「Gemini 已亲测」。
