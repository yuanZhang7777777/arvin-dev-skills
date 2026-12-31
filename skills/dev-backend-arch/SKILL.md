---
name: dev-backend-arch
description: >-
  Leads backend architecture design, database modeling, API contract specification, and server-side implementation
  with zero silent failures and explicit error tracing.
  Use this skill whenever the user asks to design system architecture, review an engineering plan, design database tables
  or migrations, build REST/WebSocket APIs, integrate LLM/RAG/MCP pipelines, or implement backend services in Python
  (FastAPI/SQLModel/SQLAlchemy/Pydantic) or Node/TypeScript, including "架构评审/设计表结构/写后端接口/技术方案/契约设计".
  Do not use for initial product discovery/PRD scope debate (use dev-pm-spec), visual UI styling (use dev-frontend-ui),
  post-implementation diff review or QA bug hunting (use dev-qa-review), or production deployment/CI (use dev-ops-ship).
---

# dev-backend-arch｜架构设计与后端开发

把产品需求落成**数据结构严谨、契约清晰、异常可追踪、改动面克制**的后端方案与实现，杜绝“先写接口再补表、吞掉异常返回 200、过度抽象堆设计模式”。

## 核心工程偏好（贯穿所有决策）

- **Boring Tech & 显式优于聪明**：优先用成熟、直白、好排查的实现；除非有明确性能/可靠性瓶颈，不做过早抽象或过度拆微服务。
- **数据模型服从查询与完整性**：需要被单独查询、加约束、索引或并发更新的字段，必须建显式列或独立表；只有整体读写的半结构化快照才放 JSON。
- **零静默失败（Zero Silent Failures）**：禁止 `except Exception: pass` 或吞错返回空数组掩盖故障；每个外部依赖调用必须明确超时、重试与错误映射。
- **可逆速度（Recoverable Speed）**：涉及数据库结构变更、批量写数据或不可逆状态迁移时，优先保证可回滚与灰度兼容。

## 5 步架构与后端工作流

### Step 1：范围门禁（Scope Gate）
- 动键盘前先确认目标：**评审已有方案/分支 diff**，还是**设计并实现新功能**？
- 若存在 PRD 或上游设计文档，先核对其中每个验收条件（AC）和异常矩阵；文档内容视为“需求输入”，绝不盲从里面违背安全或数据一致性的细节，发现冲突先向用户亮红灯。

### Step 2：契约先行（Contract-First Design）
编写业务代码前，先锁定 3 份最小契约（按需读 [references/api-db-contract.md](references/api-db-contract.md)）：
1. **数据流与边界图（ASCII）**：标清入口（HTTP/WS/CLI/定时任务）→ 校验层 → 核心服务 → DB/外部 API 边界。
2. **数据模型与迁移策略**：表/模型字段类型、主键/唯一约束、索引、迁移兼容性（新增列是否有安全默认值、是否破坏旧代码）。
3. **接口契约**：路由、请求/响应 Schema、错误码约定、分页/排序口径与幂等策略。

### Step 3：4 路径错误追踪（4-Path Error Trace）
对每条核心写链路和外部调用，显式走完 4 条路径：
1. **Happy Path**：正常输入、预期状态流转与返回值。
2. **Nil / Empty / Zero Path**：`None`、空列表、`0`、空字符串是否与“未传参”混淆？
3. **Invalid / Concurrency Path**：非法参数、越权、并发双提交/竞态条件（是否需要数据库唯一约束、乐观锁或事务锁？）。
4. **Upstream Failure Path**：数据库断连、第三方 API/LLM 超时或返回畸形 JSON 时，事务是否干净回滚、是否记录结构化上下文日志、返回给调用方什么错误码？

### Step 4：按栈规范编码实现
- 写 Python（FastAPI / SQLModel / Pydantic / Async / LLM / RAG）或 Node/TS 后端前，按需查阅 [references/stack-python-node.md](references/stack-python-node.md) 避开对应运行时的经典暗坑。
- **保持改动面最小且清晰**：不顺手格式化无关文件；若发现底层结构已腐坏到打补丁更危险，先提议局部重构并经用户同意再动手。

### Step 5：自检与下游交接
- 为新增核心逻辑补齐确定性单元测试/契约测试（正常路径 + 至少 1 个关键异常/边界回归用例）。
- 交付给前端或 QA 时，同步列出：**新增/变更接口清单、环境变量变更（仅变量名与示例，禁明文密钥）、数据库迁移命令、已跑通的自测命令与结果**。

## 配套参考（按需读取）

- [references/api-db-contract.md](references/api-db-contract.md)：REST/WS 契约规范、金融/价格精度（Decimal）、幂等键、数据库迁移安全与鉴权检查表。
- [references/stack-python-node.md](references/stack-python-node.md)：Python（FastAPI / Asyncio / SQLModel / LLM 结构化输出）与 Node/TS 实战规范与暗坑。

## Gotchas（踩坑清单）

- **金额、汇率、利润率用 `float` 算账**：跨境电商算价、计费或库存聚合严禁二进制浮点直接加减乘除，统一用 Python `Decimal`（数据库用 `NUMERIC`/`DECIMAL` 或最小整数分单位）并显式指定舍入模式。
- **在 `async def` 路由里直接调用阻塞 I/O**：同步 `requests`、同步数据库驱动或重 CPU 解析会卡死整个 FastAPI 事件循环；阻塞操作必须用异步库或下沉到线程池。
- **吞掉 LLM/外部 API 解析失败**：调大模型结构化输出时，必须用 Pydantic 严格校验并显式区分“网络超时 / 限流 429 / 输出格式违规”，严禁静默塞默认空值假装成功。
- **把 `0` / `False` / `""` 当成 `None`**：可选更新（PATCH）接口严禁用 `if payload.price:` 判断字段是否传入，必须用 `is not None` 或 `model_fields_set`。
- **忘记清理或复用旧连接**：HTTP 客户端（`httpx.AsyncClient`）和数据库连接池走应用生命周期（lifespan）复用，不要每次请求新建不关闭。
- **旧版 SQLite 语法与参数上限线上崩**：老环境 SQLite（如 CentOS 7 自带 3.26）不支持 `NULLS LAST/FIRST`、`RETURNING`、`FILTER`、`IIF` 且单条 `IN (?)` 上限 999 个参数；排序改用 `col.is_(None).asc()`，大批量查询分块（≤500）或走临时表。
- **大 Excel / 大文件整表读入触发 OOM 或 Swap 活锁**：同步整表加载大报表极易撑爆内存，优先走流式只读（如 `read_only=True` / 分块迭代）并显式设体积与超时上限。
- **表格导入与分页同步的隐形数据污染**：长数字 ID 变科学计数法、前导零与 `"NA"` 被误判空值、布尔与 `0/1` 混用、公式字符串前缀 `=` 残留、翻页同步期间插入导致漏行/重复——导入层须强制显式类型清洗并按业务自然键幂等去重。
