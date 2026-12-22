---
name: dev-qa-review
description: >-
  Performs evidence-backed pre-landing code diff review and disciplined test-reproduce-fix-verify QA loops
  for backend, frontend, API, CLI, and automation projects.
  Use this skill whenever the user asks to review local changes, review a git diff or PR, hunt bugs, run QA,
  verify a fix, debug a stubborn failure, or says "帮我review代码/看看diff有没有坑/做一下测试验收/修这个bug并验证/跑一下回归",
  even if they do not explicitly say "QA".
  Do not use for initial PRD scoping (use dev-pm-spec), greenfield architecture design (use dev-backend-arch),
  pure aesthetic UI redesign (use dev-frontend-ui), or final release push/deployment (use dev-ops-ship).
---

# dev-qa-review｜合并前代码审查与闭环 QA 验证

把 AI 最容易敷衍的“随便夸两句代码不错”和“改完不测直接喊修好了”彻底堵死——坚持**证据说话、先复现后修、分级定责、熔断防改崩**。

## 模式自动判定

根据用户诉求自动切入对应模式（若同时需要审查并修 Bug，先跑 Mode A 锁定问题，再按 Mode B 逐项修复验证）：
- **Mode A：Pre-Landing Diff Review（合并前代码审查）** — 审查未提交改动、当前分支 diff 或 PR。
- **Mode B：QA Test → Fix → Verify（测试与缺陷闭环修复）** — 排查报错、端到端功能验收、写回归测试并修复 Bug。

---

## Mode A：合并前代码审查（Evidence-Backed Review）

详细检查维度见 [references/review-checklist.md](references/review-checklist.md)。

### 1. 先获取完整事实（禁止凭印象审代码）
- 运行 `git status --short` 与 `git diff`（或相对默认分支 `git merge-base` 的 diff），同时查看未跟踪新文件与改动函数的直接调用方。
- 若存在对应 PRD / 计划文档，先做**范围漂移检查（Scope Drift）**：有没有漏掉核心验收项，或偷偷改了无关模块？

### 2. 严格二级分类 + 唯一确信度门禁（L2–L5，单一维护点）
- **`CRITICAL`（阻断合并）**：已追踪验证的真实行为缺陷——会导致测试失败、生产崩溃、数据损坏/算错、密钥泄露、越权/注入、安全校验被静默跳过、或破坏 API/CLI 契约。**已核实的真 Bug 绝不允许降级为 `INFORMATIONAL`。**
- **`INFORMATIONAL`（非阻断建议）**：小瑕疵、文档滞后、可简化复杂度（结构性建议每轮最多 3 条；复核轮非重写区不提新结构异议）——仅提建议，不阻塞交付。
- **唯一确信度门禁（废除打分猜想，按实证分级）**：
  - `L2` 指行号 ｜ `L3` 完整输入与调用链推演 ｜ `L4` 系统临时目录跑一次性只读探针实测目标代码（用完即删、不改工作区） ｜ `L5` 运行态应用复现（严禁口头断言）；
  - **阻断门槛**：普通 `CRITICAL` 必须至少达到 **`L3`**，红线/高风险 `CRITICAL` 必须至少推到 **`L4`** 并先锁定“它之所以安全全靠哪 1 个核心事实”；**达不到门槛的猜测一律降级为疑点或丢弃**，不阻塞交付；**同一根因合并为一条 Finding**。

### 3. Fix-First 还是 Report-Only？
- 若用户要求“只看/先审不改”，只输出结构化审查报告；
- 若处于交互开发流且发现明确低风险 `CRITICAL`（如空指针、漏校验、明显逻辑反了），汇报后可进入 Mode B 修复并跑测试闭环。

---

## Mode B：QA 测试与缺陷修复闭环

完整流程见 [references/qa-loop.md](references/qa-loop.md)，必须严守以下 5 条硬纪律：

1. **脏树保护**：进入批量 QA 修复前先检查 `git status`。如工作区有大量未保存用户改动，先提示风险，**绝不私自执行 `git checkout --` / `git reset --hard` 丢弃用户代码**。
2. **先复现 + 先写失败测试（Regression Test Before Repair）**：
   - 定位根因并做最小复现；**先写一个能稳定复现该 Bug 的自动化测试（Pytest / Vitest / Playwright）并跑出失败**，证明测试真的抓住了缺陷，再改业务代码。
   - **绝不通过删断言、放宽阈值或跳过测试来让 CI 变绿。**
3. **最小精准修复（Minimal Fix）**：只动根因所在文件，不顺手大重构无关代码。
4. **自调节熔断与挑战前提（Self-Regulation & Attack the Premise）**：
   - 修复失败重跑最多重试 1 次；若仍失败或引发新回归，**立即撤回本次修复尝试**并标记 `deferred`；
   - **刹车与挑战前提**：单次 QA 循环中连续触发 **2 次回滚**、**改动范围开始失控蔓延**，或同一根因 2 次撞在同一道门禁时，**立刻停手**——先把两次修复共享的隐含前提白纸黑字写出来直接验证，再向用户汇报根因与减法方案，严禁死循环打补丁。
5. **完成前实测证据门禁（Verification Before Completion）**：
   - 严禁在未实际运行命令的情况下宣称“已修复 / 测试通过”。
   - 最终交付必须附：**执行的确切命令 + 关键通过输出（或浏览器实测结论）+ 剩余未覆盖风险/环境限制**。

## 配套参考（按需读取）

- [references/review-checklist.md](references/review-checklist.md)：代码审查 6 大维度（正确性/边界、安全与脱敏、数据与并发、契约兼容、异常静默、测试有效性）。
- [references/qa-loop.md](references/qa-loop.md)：缺陷分级（Critical/High/Medium/Low）、Pytest/Vitest/Playwright 验证模板与 QA 报告结构。

## Gotchas（踩坑清单）

- **假通过测试（Tautological / Over-Mocked Tests）**：把核心被测函数自己 Mock 掉，导致测试永远绿但线上必炸——只 Mock 外部网络/时钟/第三方收费接口，核心业务逻辑必须真跑。
- **改完代码没重跑全量相关测试**：只跑了单个新测试文件，没跑同模块其他回归用例，修一个 Bug 引入两个新 Bug。
- **在“无问题”结论前没复查隐蔽坑**：宣布 `No issues found` 前，再扫一眼四类高发暗坑：`None`/`0`/`""` 假值误判、环境变量或默认可变参数副作用、异常抛出前的资源/锁释放顺序、过于宽泛的 `try/except`。
- **把环境缺失当代码 Bug 乱改**：依赖没装、数据库没起或端口被占时，先报环境阻塞，不要为了绕过环境报错去魔改业务代码。
- **留下“为临时补丁辩护的注释”**：在代码里用注释合理化一个 `setTimeout`/绕过逻辑，会让后续 Agent 把它当既定规范复制上百遍——要么修根因，要么加明确过期条件与检查。
