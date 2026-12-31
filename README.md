# arvin-dev-skills

基于 **Anthropic Agent Skills 官方方法论**（*Don't Build Agents, Build Skills Instead* / *Equipping agents for the real world with Agent Skills* / *Lessons from Building Claude Code: How We Use Skills*），对 [garrytan/gstack](https://github.com/garrytan/gstack) 进行深度去耦、精简与二次创作的**全栈研发「产·研·测·运·演进」Agent Skills 工程套件**。

兼容 **Claude Code / OpenAI Codex / Antigravity / Cursor / T3 Code** 等遵循 [agentskills.io](https://agentskills.io) 规范的多端代理环境，零外部运行时依赖（纯 Markdown + Python 3 标准库脚本），原生支持 Windows PowerShell 与 Linux/macOS。

---

## 为什么做二次创作（相对原版 `gstack` 的 5 项重构）

| 维度 | 原版 `gstack` 的痛点 | 本仓库按 Anthropic 规范的重构 |
| --- | --- | --- |
| **体积与聚焦** | 60+ Skill 蔓延（含 iOS、Ubicloud、GBrain 等），易造成路由污染 | 收敛为 **7 个正交核心工序 Skill**（多模型编排 / 产品 / 后端架构 / 前端 UI / 测审合一 / 运维安全 / 跨会话演进） |
| **可移植性** | 强绑定 Claude Code Hooks、Bun 编译二进制、macOS 脚本与私有遥测 | 严格遵循 `agentskills.io` 标准：YAML 仅保留 `name` + `description`，脚本全部纯 Python 3 跨平台 |
| **渐进式披露** | 部分 `SKILL.md` 超 700–1000 行，且依赖模板编译链路 | 严格执行 **3 层渐进式披露**：L1 触发元数据 → L2 精炼主流程（<220 行）→ L3 按需 `references/` 与 `scripts/` |
| **防空洞人设** | 容易流于“你是资深专家”式提示词 | 改写为**明确交接物 + 证据门禁 + 高频 `Gotchas` 踩坑清单**，并针对 Python/FastAPI + React/Vue/TS + Docker/Linux 实战场景优化 |
| **持续演进与评测** | 学习记录散落本机 `.jsonl`，难跨项目同步升级 Skill 本身 | 内置 **`dev-skill-evolve` + `evolve_skill.py` + `evals/`**：在任意项目会话里一句话沉淀踩坑回写本仓库、自动校验、全局同步并 push GitHub |

---

## 7 个核心 Skill 全景图

```text
  [0] dev-orchestrate    T3 Code 多模型协作编排（Gemini Neon xhigh 主控 + GPT-6.3-Astra ultra/priority 编码与白纸测审 + Gemini Carbon high 只读深度诊断）
          │
          ▼
  [1] dev-pm-spec        产品与范围把关（需求澄清 / 4种范围姿态 / 前提质疑 / 精简 PRD）
          │
          ▼  产出：可执行 PRD + 非目标清单 + 验收标准 + ASCII 业务流图
  ┌───────┴───────┐
  ▼               ▼
[2] dev-backend-arch   [3] dev-frontend-ui
架构与后端开发          前端开发与 UI 审查
(契约先行 / 数据模型 /   (设计系统 / 反 AI 味 /
 4路径错误追踪 / 安全)    5态交互 / 响应式与联调)
  └───────┬───────┘
          ▼  产出：通过类型/单测的变更分支
  [4] dev-qa-review      代码审查 & 闭环测试（CRITICAL 证据门禁 / 先复现后修 / 熔断防改崩）
          │
          ▼  产出：零未解决 CRITICAL + 实测证据报告
  [5] dev-ops-ship       发布预检 & 高危命令护栏（preflight_check.py 密钥扫描 / 回滚预案 / Win+Linux 防误删）
          │
          ▼  上线后 / 任意项目踩坑时
  [6] dev-skill-evolve   跨项目持续打磨引擎（沉淀 Gotchas / 收件箱记录 / 校验同步 / 推 GitHub）
```

---

## 目录结构

```text
arvin-dev-skills/
├── README.md
├── CHANGELOG.md
├── EVOLUTION_INBOX.md              # 紧急开发时顺手记一条摩擦/灵感，周末批量打磨
├── rules/
│   ├── dev-watcher.md              # 通用观察哨：按消息意图静音 + Skill 检查清单路由 + 返工举手提示
│   ├── orchestrator-gemini.md      # 仅推 Antigravity/T3：Gemini Neon 主控 + GPT 满档测审 + Carbon 只读诊断
│   └── codex-child.md              # 仅推 Codex：见【T3子代理】标记跳过全局副作用，防串台递归
├── scripts/
│   ├── validate_skills.py          # Anthropic 规范校验（Frontmatter/行数/断链/规则≤20KB/脱敏/Eval）
│   ├── sync_skills.py              # 一键同步 7 个 Skill + 3 份按端分流全局规则到多客户端
│   └── evolve_skill.py             # 跨会话演进 CLI（add-gotcha / inbox / status / release）
├── evals/
│   ├── trigger_evals.json          # 正例 + 易误触发负例测试集（含混合工作区意图路由回归）
│   └── task_evals.json             # 端到端研发任务回归用例与断言
├── tests/
│   └── test_preflight.py           # preflight_check.py 标准库回归单测（中文路径/上游差异/CRLF区分）
└── skills/
    ├── dev-orchestrate/
    ├── dev-pm-spec/
    ├── dev-backend-arch/
    ├── dev-frontend-ui/
    ├── dev-qa-review/
    ├── dev-ops-ship/
    └── dev-skill-evolve/
```

---

## 快速上手

### 1. 校验全部 Skill 规范与安全红线

```powershell
python -X utf8 scripts/validate_skills.py
```

### 2. 同步到本机全部 AI 客户端（Claude / Codex / Antigravity / T3 Code）

```powershell
python -X utf8 scripts/sync_skills.py
```

> 采用实体目录复制而非 Windows NTFS Junction，避免 Go `os.ReadDir` 与 Node 扫描器漏扫符号链接。

### 3. 在任意项目会话中持续打磨（核心机制）

**不要试图一开始就把 Skill 打磨到 100 分！** 真正高分的 Skill 都是从真实项目报错和返工里“长”出来的：

- **忙着写业务时（5 秒低摩擦记录）**：在任意项目会话里说：
  > “帮我用 `dev-skill-evolve` 记一条待优化点：FastAPI 流式响应遇到 Nginx 缓冲被卡住。”
  代理会自动写入本仓库 `EVOLUTION_INBOX.md`，不打断当前业务开发。
- **踩到一个明确硬坑时（30 秒当场热更新）**：在任意项目会话里说：
  > “把这个踩坑补进 `dev-backend-arch` 的 Gotchas，校验同步并 push。”
  代理只修改本 SSOT 仓库（绝不改同步副本），跑 `validate_skills.py` → `sync_skills.py` → `git commit & push` 到 GitHub，下一个会话立即生效。
- **每周 / 每完成一个大项目（15 分钟批量复盘）**：
  清理 `EVOLUTION_INBOX.md`，淘汰已经过时的 Capability Uplift 规则（模型升级后不再需要），对照 `evals/trigger_evals.json` 检查是否有误触发或漏触发。

---

## 致谢与灵感来源

- Anthropic Engineering: *Equipping agents for the real world with Agent Skills* & *Don't Build Agents, Build Skills Instead*
- [agentskills.io](https://agentskills.io) 开放标准与 [anthropics/skills](https://github.com/anthropics/skills)
- [garrytan/gstack](https://github.com/garrytan/gstack) 的研发阶段门禁、范围姿态与证据审查思想
- [obra/superpowers](https://github.com/obra/superpowers) 的复现先行与完成前实测验证纪律
