# 模型参数表、强度档位与降级兜底（单一维护点）

> 全流程仅在本文件与 `rules/orchestrator-gemini.md` 维护具体模型 ID；未来模型升级时只改这两处。

## 1. 固定角色与默认参数

| 角色 | Provider / Model | 默认参数 | 说明 |
|---|---|---|---|
| **Neon 主控 & R0 验货** | `antigravity` / `gemini-4-neon` | `thought_level: "xhigh"` | 始终开最高档，负责沟通、需求、方案、纯 UI 原型、R0 实测与人话交付 |
| **GPT 编码 & 白纸测审** | `codex` / `gpt-6.3-astra` | `reasoningEffort: "ultra"`, `serviceTier: "priority"` | 满档全开：S+/M/L 核心逻辑编码、独立白纸黑盒测试、白纸对抗终审、重型发版体检 |
| **Carbon 深度摸底 & 救火会诊** | `antigravity` / `gemini-4-carbon` | `thought_level: "high"` | Carbon 最高档，**严格只读绝不改码**：专攻 L 级深层老代码摸底与“重复打地鼠”前兼容性/隐含前提诊断 |
| **Claude（仅点名）** | `claudeAgent_2` / `claude-opus-5-6`（或 `claude-sonnet-5-6`；备选 `antigravity` / `claude-opus-5-5`） | 默认参数 | **默认零调用**；仅当用户本轮明确点名指定 Claude 时才调用 |

> 说明：
> - **明确禁用**：不把 `Gemini Helium`、`Gemini Hydrogen` 或混合模式 `Orchestrator (Neon / Carbon)` 引入常规研发流程；
> - `gpt-6.3-astra` 的 `persistent` 仅在用户明确要求跨小时/通宵长跑自主任务时启用。

## 2. 满档与精准唤醒原则

- **GPT 默认全程满档**：编码、白纸测试、白纸终审均直接启用 `gpt-6.3-astra (ultra, priority)`，不再人工低档试探浪费轮次。
- **Carbon 按需精准唤醒**：日常顺畅的 S / M 级任务**不唤醒 Carbon**；仅在「L 级老库大范围摸底（或 >20 文件/>2000 行日志）」或「第 1 次修复后仍挂 / 修 A 坏 B 打地鼠」时作为严格只读 CT 机进场。
- **同一根因经 Carbon 会诊并根治后仍未通过，直接触发硬熔断**，不再继续烧额度打补丁。

## 3. 模型不可用 / 限额降级兜底链

遇到模型限流、配额不足、超时或服务暂时不可用时，不直接卡死，按以下顺序平滑退阶并在最终汇报中单行说明：
1. **GPT 降级链**：`gpt-6.3-astra (ultra, priority)` → 若 `priority` 限流/不可用先降速保脑力为 `(ultra, default)` → 仍限流或超时再降 `(xhigh, default)` → `(high, default)` → 先告知用户，经同意后再降 `gpt-6.2-sol (high, default)`；若仍不可用则停在此环节输出阶段报告。
2. **Carbon 降级链**：`gemini-4-carbon (high)` → 重试 1 次或降 `(medium)` → 若 Carbon 不可用，则由新开干净白纸 `gpt-6.3-astra (ultra, default)` 顶替执行只读前兼容性诊断并说明。
3. **Gemini 主控降级链**：`gemini-4-neon (xhigh)` → `gemini-4-neon (high)`（仍不可用时先告知用户再切临时过渡方案）。
4. **禁止静默调用 Claude 兜底**：任何模型不可用都不得擅自改调 Claude。

## 4. 轻量成本与效果记录（M/L 交付末尾附 1 行）

```text
📊 协作记录：级别 <M/L>｜实现 <模型(档位)>｜测审 <模型(档位)>｜Carbon会诊 <0/N>｜修复次数 <N>
```

每运行 1–2 周可结合周工作日志回顾这行记录，用真实返工与耗时数据决定是否微调默认档位。
