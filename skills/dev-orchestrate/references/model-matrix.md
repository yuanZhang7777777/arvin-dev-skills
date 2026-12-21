# 模型参数表、强度档位与降级兜底（单一维护点）

> 全流程仅在本文件与 `rules/orchestrator-gemini.md` 维护具体模型 ID；未来模型升级时只改这两处。

## 1. 固定角色与默认参数

| 角色 | Provider / Model | 默认参数 | 说明 |
|---|---|---|---|
| **Neon 主控** | `antigravity` / `gemini-4-neon` | `thought_level: "xhigh"` | 始终开最高档，负责沟通、需求、方案、验收与人话交付 |
| **GPT 常规编码 & M 级审查** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "high"`, `serviceTier: "default"` | 中等偏上强度，普通速度（**禁 `priority`**） |
| **GPT 重型架构 / L 级编码与审查** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "xhigh"`, `serviceTier: "default"` | 仅用于 L 级实现、L 级后端设计咨询、L 级审查，或 M 级首次修复未过加档 |
| **GPT 极简小逻辑修复（S+）** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "medium"`, `serviceTier: "default"` | 几行清晰逻辑改动，也可直接用 `high` |
| **Claude（仅点名）** | `antigravity` / `claude-opus-5-5` 或 `claude-sonnet-5-5` | 默认参数 | **默认零调用**；仅当用户本轮明确点名指定 Claude 时才调用 |

> 说明：`gpt-6.3-astra` 的 `ultra` / `max` / `persistent` 以及 `serviceTier: "priority"` 默认不开启；仅在用户明确要求“开最高/急用高速/通宵长跑”时按指示启用。

## 2. 强度逐级加档原则

不一开始就把强度拉爆，按任务难度和失败反馈逐级上升：
- `S+` 小逻辑 → `medium` / `high`
- `M` 常规功能 / 审查 → `high`（若首次修复未过，复修可升至 `xhigh`）
- `L` 红线 / 大架构 / 后端设计 → `xhigh`
- **同一根因第 2 次失败直接触发硬熔断**，不再继续往上加档烧额度。

## 3. 模型不可用 / 限额降级兜底链

遇到模型限流、超时或服务暂时不可用时，不直接卡死，按以下顺序降级并在最终汇报中单行说明：
1. **GPT 降级链**：`gpt-6.3-astra (xhigh)` → 间隔重试 1 次 → `gpt-6.3-astra (high)` → 先告知用户，经同意后再降 `gpt-6.2-sol (high, default)`；若仍不可用则停在此环节输出阶段报告。
2. **Gemini 主控降级链**：`gemini-4-neon (xhigh)` → `gemini-4-neon (high)` → `gemini-pro-orchestrator-neon`（仅在限流时临时过渡）。
3. **禁止静默调用 Claude 兜底**：任何模型不可用都不得擅自改调 Claude。

## 4. 轻量成本与效果记录（M/L 交付末尾附 1 行）

```text
📊 协作记录：级别 <M/L>｜实现 gpt-6.3-astra(<high/xhigh>)｜审查 gpt-6.3-astra(<high/xhigh>)｜轮次 <1/2>｜耗时 <约 X 分钟>
```

每运行 1–2 周可回顾这行记录，用真实数据决定是否微调默认档位。
