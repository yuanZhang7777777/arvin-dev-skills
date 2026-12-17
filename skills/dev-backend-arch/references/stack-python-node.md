# Python / FastAPI 与 Node/TS 后端实战清单

## Python（FastAPI / SQLModel / SQLAlchemy / Asyncio / LLM）
1. **同步与异步隔离**：
   - `async def` 路由中绝不执行阻塞调用（`time.sleep`、同步 `requests`、同步磁盘大文件解析、阻塞数据库驱动）；若底层库无异步版本，用 `def` 路由让 FastAPI 自动丢进线程池，或显式 `asyncio.to_thread()`。
2. **Pydantic v2 边界细节**：
   - 部分更新（PATCH）统一使用 `payload.model_dump(exclude_unset=True)`，正确区分“未传该字段”与“显式传 `None`/`0`/`""`”。
   - 避免把可变对象（`[]` / `{}`）作为函数或类默认参数，统一用 `Field(default_factory=list)`。
3. **数据库 Session 生命周期**：
   - 每个请求独立 Session，用 `yield` 依赖注入确保异常时自动 `rollback()` 且总是 `close()`；避免把 ORM 懒加载对象传出 Session 作用域触发 `DetachedInstanceError`。
4. **LLM / RAG / 外部 API 管线**：
   - 所有外部调用必须显式设置 `timeout`（连接 + 读取超时），禁止无限挂起；
   - 对结构化输出执行 schema 校验与有限次重试（如最多 2 次，区分可重试的 429/5xx 与不可重试的 400/401）；
   - 日志脱敏：绝不打印 `Authorization` Header、API Key、Cookie 或原始密码。
5. **Windows 与 Linux 跨平台坑**：
   - 读写文本文件始终显式写 `encoding="utf-8"`（Windows 默认 GBK 极易触发 `UnicodeDecodeError`）；
   - 路径拼接一律用 `pathlib.Path`，禁止手拼 `\` 或假设 `/` 根路径。

## Node.js / TypeScript 后端
1. **严格类型与边界校验**：开启 TypeScript `strict: true`，禁止到处 `as any`；外部输入（HTTP body / query / env）用 Zod 等运行时校验器解析，因为 TS 类型编译后即消失。
2. **Promise 与错误传播**：绝不遗漏 `await`（悬空 Promise 导致未捕获异常或响应提前返回）；统一在顶层错误中间件集中处理异常，返回结构化 JSON。
3. **环境变量预检**：服务启动时即校验必需环境变量是否存在，缺失立即 fail-fast 退出并报错，不要等到半夜触发某个接口才崩。
