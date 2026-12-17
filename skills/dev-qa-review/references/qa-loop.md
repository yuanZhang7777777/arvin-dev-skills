# QA 测试与闭环修复操作手册

## 1. 缺陷分级与处理策略
- **Critical（阻断）**：崩溃、数据丢失/算错、安全漏洞、核心主链路完全不可用 → **必须修复并补回归测试**。
- **High（高优）**：主要功能异常、关键边界报错、API 契约不一致 → **默认修复并验证**。
- **Medium（中等）**：次要交互瑕疵、非阻塞提示不清、边缘兼容问题 → 标准模式修复，快速模式可登记暂缓。
- **Low（轻微）**：文案微调、次要间距审美 → 仅在全面模式处理，避免喧宾夺主。

## 2. 单条 Bug 标准修复节奏（4 步）
1. **Diagnose & Minimal Replay**：写出明确假设 + 最小复现步骤（命令 / HTTP 请求 / 浏览器操作）。
2. **Regression Test First**：在项目现有测试框架里新增最小回归用例，先跑一遍**确认它因该 Bug 失败**（排除导入错误或 Fixture 写错导致的假失败）。
   - Python：`pytest tests/test_xxx.py -k "test_case_name" -q`
   - JS/TS：`npx vitest run ...` 或 `npx jest ...`
   - Web E2E：`npx playwright test ...` 或本地浏览器实测（核对控制台 0 Error + 网络 2xx）
3. **Minimal Fix**：仅修改根因代码。
4. **Re-test & Regression Sweep**：重跑该回归测试 + 相关模块测试套件；若失败仅允许修正思路重试 1 次，仍失败则干净回退并上报阻塞。

## 3. QA 验收报告模板
```markdown
## QA Verification Report

- **测试对象**：<分支 / 模块 / URL / 接口>
- **测试结论**：PASS / PASS_WITH_CONCERNS / BLOCKED

### 执行的验证命令与结果
| 检查项 | 执行命令 | 结果 | 关键输出摘要 |
| --- | --- | --- | --- |
| 单元测试 | `pytest -q` | PASS | 42 passed in 1.8s |
| 类型/构建 | `npm run build` | PASS | 0 errors |
| 端到端/人工探针 | <路径或命令> | PASS/SKIP | <核心链路实测结果> |

### 发现并修复的问题
- `ISSUE-001` [High] `file:line` — <问题> → <根因与修复> → 回归测试 `<test_name>` 已通过。

### 暂缓 / 未覆盖风险
- <明确说明未测到的环境、外部第三方接口或已登记延后的低优项>
```
