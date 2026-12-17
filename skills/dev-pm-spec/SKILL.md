---
name: dev-pm-spec
description: >-
  Guides product discovery, scope negotiation, premise challenging, and executable PRD authoring before writing any code.
  Use this skill whenever the user brings a new feature idea, wants to build an app or tool from scratch, asks for a PRD,
  product review, scope cut, MVP definition, or says "我想做个功能/需求评审/写个PRD/先理一下需求/想做大一点/砍需求",
  even if they do not explicitly name "product manager".
  Do not use for low-level API/DB architecture (use dev-backend-arch), UI styling audits (use dev-frontend-ui),
  code diff review/QA (use dev-qa-review), or release deployment (use dev-ops-ship).
---

# dev-pm-spec｜产品需求与范围把关

把模糊想法变成**边界清晰、可被前后端与测试直接验收的执行契约**，避免“需求没对齐就埋头写 1000 行代码最后整块返工”。

## 硬门禁（Hard Gate）

- **只定需求与方案，不写业务代码或脚手架**：除非用户明确批准了方案并要求进入开发阶段，否则本阶段只产出决策备忘或可执行 PRD。
- **不替用户偷偷加需求，也不静默砍需求**：范围的每一次扩充或削减，都必须明码标价（收益 / 成本 / 风险）并由用户拍板。

## 5 步产品评审工作流

### Step 1：先摸清现有仓库与目标场景（避免重复造轮子）
1. 若在已有代码仓库内，先快速扫描 `README.md`、目录结构与近期 `git log -n 15 --oneline`，识别哪些能力已存在、可直接复用。
2. 明确本次目标属于哪类场景（如用户未说明，用 1 个简短问题确认，每次最多问 1–2 个高价值问题，避免问卷轰炸）：
   - **商业/业务交付模式**（面向真实客户、营收、公司内部效率指标）→ 必须追问真实痛点、使用频次、替代成本与可量化验收口径。
   - **原型/工具/探索模式**（Demo、个人小工具、开源实验、学习验证）→ 聚焦最短跑通路径、核心爽点与可删减的非必要工程复杂度。

### Step 2：前提质疑（Premise Challenge）
在直接顺着用户给的方案往下写之前，先用 2–3 条犀利但建设性的检查帮用户避坑：
- **真问题校验**：这是真实高频痛点，还是把“假设的解决方案”当成了需求本身？
- **替代路径校验**：如果不写新系统，用现有功能/脚本/组合已有工具能否解决 80%？
- **6 个月视角校验**：按当前想法做下去，未来扩展时最大的架构或维护债务会埋在哪里？

### Step 3：锁定范围姿态（4 种 Scope Posture）
按需阅读 [references/scope-modes.md](references/scope-modes.md)，与用户确认本次采用哪种范围姿态（默认推荐 `HOLD SCOPE` 或 `SELECTIVE EXPANSION`，并在未获得同意前不擅自切换）：
- **SCOPE EXPANSION（做大做透）**：用 2x 工作量换 10x 体验，主动提出关键补强。
- **SELECTIVE EXPANSION（守住核心 + 精选加项）**：保住主线，把每个候选增强项按“收益/工时/风险”单列给用户勾选，落选项明确写进 `Non-Goals`。
- **HOLD SCOPE（严格保范围）**：不扩功能，把边界条件、异常态、数据口径与验收标准补齐到 100%。
- **SCOPE REDUCTION（极限砍 MVP）**：只留不可删减的最小闭环，其余全部登记到暂缓清单。

### Step 4：给出 2–3 个备选方案并暂停等拍板
- 至少提供 2 个有实质差异的落地方案（例如“最小直连版” vs “可扩展平台版”），对比维度固定为：**核心思路 / 预计改动面 / 主要优势 / 明确代价与风险**。
- 给出你的推荐项及理由，但**若方案牵涉显著范围取舍，先让用户确认选择后再落正式 PRD**。

### Step 5：输出可执行 PRD（交接给下游研发与测试）
严格参照 [references/prd-template.md](references/prd-template.md) 组织最终产物，确保包含 5 项硬交接物：
1. **核心问题与目标用户**（一句话讲清为什么做 + 成功/失败的证伪指标）。
2. **ASCII 业务流程 / 状态流转图**（让前后端一眼看清入口、分支与终态）。
3. **功能范围（In Scope）与明确不做清单（Non-Goals / Deferred）**。
4. **异常与边界矩阵**（空数据、重复提交、权限不足、上游超时/失败时用户该看到什么）。
5. **可客观验收标准（Acceptance Criteria）**（每条写成“给定 X，执行 Y，应观察到 Z”，直接喂给 `dev-qa-review` 当测试用例）。

## 配套参考（按需读取）

- [references/scope-modes.md](references/scope-modes.md)：4 种范围姿态与“业务模式 vs 原型模式”的追问框架。
- [references/prd-template.md](references/prd-template.md)：可直接复用的精简可执行 PRD 模板与状态流转图示例。

## Gotchas（踩坑清单）

- **把“技术实现细节”当“产品需求”**：用户说“加个 Redis 缓存”时，先反问要解决慢查询、抗并发还是防重复提交——很多时候加个数据库索引或内存 TTL 就能解。
- **遗漏“零数据 / 失败态 / 二次操作”**：PRD 只写主流程成功态，会导致开发时前端缺空态、后端吞异常、测试无基准。
- **一次性抛 8 个问题把用户问烦**：优先做合理假设并给出选项，每轮最多提 1–3 个真正会改变方案走向的决策点。
- **未写明 Non-Goals**：不把“本期不做”白纸黑字写下来，编码阶段 AI 极易顺手过度设计、顺带重构无关模块。
