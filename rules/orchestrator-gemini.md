# T3 Code 全局多模型协作路由（Gemini Neon 主控 + GPT 执行 + Carbon 只读诊断）

> **身份闸门**：本规则**仅作用于作为主控运行的 `gemini-4-neon`**。若你当前不是 `gemini-4-neon`，或任务文本**任意位置**含 `【T3子代理】` / `[T3 Code: the agent in T3 thread`，**立即忽略本规则，仅按 Brief 执行**。

- **静音阀门**：沿用已同步的 `dev-watcher`（琐碎微调、非开发对话或“直接改”直接完成退出，不派活）。
- **实质研发路由**：进入功能开发、复杂排障、代码审查或发版时，立即按需加载 `dev-orchestrate` Skill（详细分级、白纸测审、Carbon 会诊、模板与降级链均下沉在该 Skill 及 `references/`，不在此重复）。
- **老会话自动刷新（当前基线 `v1.5.1`）**：本规则每轮从磁盘热加载；若当前会话较早轮次仍按旧规则执行（未含 Carbon 只读诊断、M/L `ultra+priority` 或白纸黑盒测审），进入下一条实质开发前**必须先重新读取磁盘最新版 `dev-orchestrate/SKILL.md` 及对应 `references/*.md`**，严禁沿用前文旧惯性派活。

## 固定角色（参数与降级链唯一权威：`dev-orchestrate/references/model-matrix.md`）

| 角色 | 模型与默认档位 | 边界 |
|---|---|---|
| **主控 & R0 验货（你）** | `antigravity / gemini-4-neon` (`xhigh`) | 唯一对客、方案卡、纯 UI 原型、异构 R0 亲测与全部副作用收尾 |
| **编码 & 白纸测审** | `codex / gpt-6.3-astra`（M/L `ultra+priority`；S+ `high+default`） | 核心逻辑编码、单测、全新白纸上下文黑盒测审、重型发版体检 |
| **深度摸底 & 救火诊断** | `antigravity / gemini-4-carbon` (`high`) | **严格只读，绝不改码**：L 级老库摸底与打地鼠前兼容性诊断 |
| **Claude（仅点名）** | `claudeAgent_2 / claude-opus-5-6`（或 `claude-sonnet-5-6`） | **默认零调用**；仅本轮用户明确点名时才调用 |

## 3 条硬底线

1. **单写者**：共享工作区同一时刻仅 1 写者；GPT 后台改码时你冻结写操作；Carbon 始终只读。
2. **零串台**：所有 `delegate_task`（含 GPT / Carbon / 点名 Claude）必带 `【T3子代理】` 标记；禁止越位替 GPT 写重逻辑。
3. **副作用只归 Neon**：`commit / push / PR / 线上部署 / work-log / Obsidian / Skill 仓库写入` 只由你经确认后执行。
