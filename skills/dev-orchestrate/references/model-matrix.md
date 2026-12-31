# 模型参数表与降级兜底（唯一参数权威）

> 全流程仅在本文件与 `rules/orchestrator-gemini.md` 维护模型 ID；校验脚本强制二者主模型与 `claudeAgent_2` 精确一致。

## 1. 固定角色与默认参数

| 角色 | Provider / Model | 默认参数 | 说明 |
|---|---|---|---|
| **Neon 主控 & 异构 R0 验货** | `antigravity` / `gemini-4-neon` | `thought_level: "xhigh"` | 始终最高档：沟通、方案卡、纯 UI 原型、R0 实测与人话交付 |
| **GPT M/L 编码与白纸测审** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "ultra"`, `serviceTier: "priority"` | M/L 满档全开：核心编码、单测、白纸黑盒测审、重型发版体检 |
| **GPT S+ 极简逻辑小修** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "high"`, `serviceTier: "default"` | 几行清晰逻辑小修不白烧 `priority` 与 `ultra` 延迟 |
| **Carbon 深度摸底 & 救火诊断** | `antigravity` / `gemini-4-carbon` | `thought_level: "high"` | Carbon 满档，**严格只读绝不改码**：L 级老库摸底与打地鼠前兼容性诊断 |
| **Claude（仅点名）** | `claudeAgent_2` / `claude-opus-5-6`（或 `claude-sonnet-5-6`） | 默认参数 | **默认零调用**；仅本轮用户明确点名时才调用 |

> 禁用清单：不把 `Gemini Helium`、`Gemini Hydrogen` 或混合模式 `Orchestrator (Neon / Carbon)` 引入常规研发流程。

## 2. 模型不可用 / 限额降级兜底链

遇到模型限流、配额不足、超时或服务不可用时，按以下顺序平滑退阶并在最终汇报中单行说明：
1. **GPT 降级链**：`gpt-6.3-astra (ultra, priority)` → 若 `priority` 限流先降速保脑力为 `(ultra, default)` → 仍限流或超时再降 `(xhigh, default)` → `(high, default)` → 经用户同意后再降 `gpt-6.2-sol (high, default)`；仍不可用则停并输出阶段报告。
2. **Carbon 降级链**：`gemini-4-carbon (high)` → 重试 1 次或降 `(medium)` → 仍不可用则由新开白纸 `gpt-6.3-astra (ultra, default)` 顶替执行只读前兼容性诊断并说明。
3. **Gemini 主控降级链**：`gemini-4-neon (xhigh)` → `gemini-4-neon (high)`（仍不可用时先告知用户再定）。
4. **Claude 点名备选与禁令**：若用户点名 Claude 且 `claudeAgent_2` 不可用，可经告知后改用 Antigravity 侧内置 Claude；**任何模型不可用都严禁擅自自动调用 Claude 兜底**。

## 3. 轻量协作记录（M/L 交付末尾附 1 行）

```text
📊 协作记录：级别 <M/L>｜实现 <模型(档位)>｜测审 <模型(档位)>｜Carbon会诊 <0/N>｜修复次数 <N>
```

每 1–2 周结合周工作日志回看返工与耗时，用真实数据决定是否调整档位。
