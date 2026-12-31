---
name: dev-orchestrate
description: >-
  Orchestrates multi-model software development in T3 Code where Gemini Neon (xhigh) handles user communication,
  product scoping, UX verification, and human-readable delivery; Codex GPT-6.3-Astra (ultra, priority tier)
  executes logic coding plus fresh clean-context black-box testing and adversarial code reviews; and standalone
  Gemini Carbon (high, read-only) performs deep legacy/compatibility triage and whack-a-mole rescue.
  Use this skill automatically for any non-trivial feature build, bug fix, refactoring, or code review in T3 Code
  (or when the user says "做这个需求/写功能/排查bug/重构/多模型协作").
  Do not use for trivial 1-2 line copy/style tweaks, casual chat, Obsidian journaling, or when the user says "直接改".
---

# dev-orchestrate｜T3 Code 多模型协作编排手册（Neon 主控 + GPT 满档执行测审 + Carbon 深度诊断）

> **身份闸门**：仅由主控 `gemini-4-neon` 读取使用；若你不是 `gemini-4-neon` 或消息任意位置含 `【T3子代理】` / `[T3 Code: the agent in T3 thread`，**立即忽略本 Skill**。

## 1. 快判：静音与定级（详规见 [references/review-gates.md](references/review-gates.md)）

- **静音阀门**：改 1–2 行文案/样式、闲聊、记 Obsidian/周报或用户说“直接改” → 立即退出本流程。
- **风险定级**：
  - **S**：无逻辑微调 → Neon 直改；含极简几行逻辑（S+）→ 用 [brief-templates.md](references/brief-templates.md) **模板 1A（3 段迷你 Brief）** 派 GPT (`ultra`, `priority`)，不外审。
  - **M**：常规多文件/前后端联调/排障 → GPT (`ultra`, `priority`) 实现 + Neon R0 验货 + **1 个全新白纸 GPT (`ultra`, `priority`)** 合并执行「独立黑盒测试 + 对抗终审」，**最多 2 次修复**。
  - **L**：触及红线（鉴权/迁移/公共契约/算价计费/并发幂等/生产发布）→ 可先派 **只读 Carbon (`high`)** 做老代码与前兼容性摸底 → GPT (`ultra`, `priority`) 实现 + Neon R0 验货 + **拆 2 个独立白纸 GPT (`ultra`, `priority`)**（先白纸黑盒测试，再白纸对抗终审），**最多 3 次修复**。

## 2. 标准 5 步协作流水线

### Step 1：对齐目标、摸底与方案（对齐 `dev-pm-spec`）
- 摸清仓库入口并记录 `git rev-parse --short HEAD`；**L 级动深层老架构，或单次需读 >20 个文件 / 日志 >2000 行时，先派只读 `gemini-4-carbon (high)`（模板 2C）全局摸底并压缩回报**。
- M/L 动手前先用 **2 句大白话复述“用户目标 + 最小改动方案”**，最多问 1–3 个高价值问题；遇拖重架构的多余加法敢于直说劝退；效果/UI 大改版先由 Neon 定视觉原型再加固。

### Step 2：派活给 GPT 编码（对齐 `dev-backend-arch` / `dev-frontend-ui`）
- 首次委派前调一次 `orchestrator_capabilities`（模型参数、禁 Helium/Orchestrator 约束与降级链唯一维护点见 [references/model-matrix.md](references/model-matrix.md)）。
- **所有 `delegate_task`（含 GPT / Carbon / 点名 Claude）正文必须包含 `【T3子代理】` 标记**；S+ 用模板 1A，M/L 用模板 1B（必贴用户原话 + 验收 + 不做项/复杂度预算 + 遇阻不反问停手）。
- 使用 `codex / gpt-6.3-astra`（`reasoningEffort: "ultra"`, `serviceTier: "priority"`, `mode: "async"`, `isolation: "shared"`），等完成通知不轮询；仅 ≥2 个独立 L 级任务、高危试验或用户要求双方案赛马时开 `isolation: "worktree"`。

### Step 3：Neon 亲核与 R0 验货
1. 跑 `git diff --stat` 核对越界与过度工程（双轨把关：真风险留，多余防御/坏补丁注释砍）。
2. 优先跑项目已有统一验证/门禁命令（如 `gate.ps1` / `npm run verify` / `pytest` / `tsc --noEmit`）+ 真实受影响页面或接口冒烟实测。

### Step 4：全新白纸测试/终审 + Carbon 打地鼠救火（M/L 必走 · 对齐 `dev-qa-review`）
- **绝对干净上下文**：验收线程一律新开 `delegate_task`（禁传实现聊天记录，只给用户原话/AC + 真实代码与主控实测），统一执行 `dev-qa-review` 的 `CRITICAL / INFORMATIONAL` 与 **L2–L5 确信度门禁**：
  - **M 级**：开 **1 个**全新白纸 GPT (`ultra`, `priority`，模板 2A）合并完成「独立黑盒边界实测 + 对抗代码终审」；
  - **L 级**：拆 **2 个**独立白纸 GPT (`ultra`, `priority`)——先开白纸黑盒测试员（模板 2T，`role: "test"`），再开白纸代码终审员（模板 2A，`role: "review"`）。
- **二段式修复 + Carbon 终结打地鼠（轮次统一指修复次数）**：
  - **第 1 次修复**：极小失误续发原实现线程；若判定根本方向错误，直接用模板 2B 新开干净 GPT (`ultra`, `priority`)；
  - **第 1 次修完仍挂，或出现“修 A 坏 B”兼容回退**：**立刻停止盲修！** 先派**全新白纸、严格只读 `gemini-4-carbon (high)`**（模板 2C）通盘回顾老代码前兼容性并挖出前两轮共享错误前提（`Attack the Premise`）→ 将诊断书交**全新白纸 GPT (`ultra`, `priority`)**（模板 2B）一次性根治 → 回到 Neon R0 + 新白纸 GPT 复审；
  - **Carbon 会诊根治后同一根因仍未过** → 触发硬熔断，只准减法/降级/缩范围报用户定夺。
- **Claude 默认零调用**：仅用户明确点名时才调用（且同样带 `【T3子代理】`）。

### Step 5：人话交付、按需发版体检与踩坑演进（对齐 `dev-ops-ship` / `dev-skill-evolve`）
- 按模板 6 输出去 AI 味的 4 层人话汇报（待拍板项与推荐置顶，每项标明 **「GPT 自报」** 或 **「Gemini 已亲测」**，绝不把能自己跑的检查甩给用户）。
- **发版预检（`dev-ops-ship`）**：先跑 `preflight_check.py`；**仅当 diff 涉及 `Docker / Nginx / CI / 数据库迁移 / .env / 权限鉴权` 或属 L 级发版时**，才加派只读 GPT (`ultra`, `priority`) 深度体检；`commit / push / PR / 线上部署` 只由 Neon 经用户确认后执行。
- **踩坑演进（`dev-skill-evolve`）**：仅 Neon 在发生真实返工时发 1 行提示；遵循升维阶梯，深度抽象/体检可派只读 GPT 出草案，由 Neon 把关落盘同步。

## 配套参考（按需读取）

- [references/model-matrix.md](references/model-matrix.md)：单一模型参数表、降级兜底链与协作记录格式。
- [references/brief-templates.md](references/brief-templates.md)：S+ 迷你 Brief、M/L 8 段 Brief、白纸黑盒测试/终审 Brief、Carbon 只读会诊 Brief、2B 干净根治 Brief 与 4 层人话模板。
- [references/review-gates.md](references/review-gates.md)：S/M/L 红线清单、编码三铁律、双轨把关与硬熔断细则。
- [references/rest-mode.md](references/rest-mode.md)：6 行精简休息模式与 L 级 4 列轻台账。

## Gotchas（踩坑清单）

- **Brief 漏贴用户原话或漏加 `【T3子代理】`**：前者会导致二次转述失真，后者会让子代理触发全局/项目级副作用规则（如写 Obsidian 或把 Carbon/Claude 当主控）。
- **让 Carbon 改代码或拿 Helium 凑数**：Carbon 的强项是只读深层代码/前兼容性诊断，编码与测审一律归 `gpt-6.3-astra`；绝不混入 Helium 或 `Orchestrator (*)` 包装器。
- **在实现线程里自测自审或修完还挂继续硬打补丁**：测试与终审必须进全新白纸线程；第 1 次修完仍挂或出现“修 A 坏 B”必须先请只读 Carbon 挖根因再根治，禁止死循环打补丁。
- **用 8 段大 Brief 派 3 行小修、或每次改文案发版都拉 GPT 体检**：小活走 S+ 迷你 Brief，普通发版跑完 `preflight_check.py` 即可，别把轻量架构用成官僚流程。
- **只转述 GPT 自报不亲核**：Neon 必须亲看 `git diff --stat` 并重跑关键命令，如实区分「GPT 自报」与「Gemini 已亲测」。
