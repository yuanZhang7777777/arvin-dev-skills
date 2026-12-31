---
name: dev-skill-evolve
description: >-
  Maintains, refines, validates, syncs, and pushes Arvin's personal full-stack development skills in the single-source-of-truth
  GitHub repository (E:\develop\arvin-dev-skills) from ANY active project session.
  Use this skill whenever the user wants to record a coding gotcha into their dev skills, capture workflow friction mid-project,
  upgrade or audit dev-orchestrate / dev-pm-spec / dev-backend-arch / dev-frontend-ui / dev-qa-review / dev-ops-ship
  and global multi-model routing rules (rules/*.md), prune stale skill rules,
  or says "优化我的开发skill/把刚才这个坑补进skill/记一条skill改进点/复盘升级一下我的skill/更新模型编排规则/同步推送开发skill".
  Do not use for recording personal life reflections to Obsidian (use obsidian-memory) or syncing project code to company GitLab.
---

# dev-skill-evolve｜跨项目会话 Skill 持续打磨引擎

解决“以后在十几个不同项目会话里，怎么一边干活一边把自己的开发 Skill 越磨越锋利”的核心机制。

## 单源真相原则（Single Source of Truth）

- **唯一允许修改的源码仓库**：`E:\develop\arvin-dev-skills`（对应专属 GitHub 仓库）。
- **严禁直接编辑同步副本**：`~/.claude/skills/`、`~/.gemini/config/skills/`、`~/.agents/skills/`、`~/.codex/skills/`、`E:\develop\Skills/` 下的 7 个 `dev-*` 目录，以及各客户端内的全局插件/标记规则副本均为只读分发副本，任何修改都必须落在 `E:\develop\arvin-dev-skills\` 再通过脚本统一分发，否则下次同步会被覆盖。
- **演进范围（通用能力 + 全局编排一并演进，单项目私货留在本项目）**：
  - **纳入本仓库演进**：全部 7 个通用 `dev-*` Skill（含 `dev-orchestrate`）以及 `rules/` 下 3 份全局规则（模型版本/强度档位调整、Neon 与 GPT 派活/审查配合摩擦、跨项目通用技术暗坑）。
  - **不进本仓库**：单个业务项目独有的目录结构、内部业务术语或私有配置，应沉淀在该项目自己的 `AGENTS.md` / `CLAUDE.md`，保持本仓库纯净的跨项目通用性。
- **绝不污染当前业务项目的 Git 历史**：即便当前会话工作目录在某个业务项目里，所有 `git commit / push` 都显式限定在 `E:\develop\arvin-dev-skills` 内执行。

## 踩坑升维阶梯（Encode Lessons in Structure — 先机械拦截，最后才写文字）

同一类踩坑或返工出现 **≥ 2 次** 时，按强制力从高到低处理，**绝不把所有坑都堆成 Markdown 文字祈祷模型自觉遵守**：
1. **改架构 / API**：消除坏路径或清理仓库里的旧坏样本（Code is memory，留一份烂补丁就会被后续 Agent 复制百遍）；
2. **加类型 / Lint / 确定性脚本**：写进项目 lint 或 `dev-ops-ship/scripts/preflight_check.py`，且报错信息里直接给出正确替代写法；
3. **补行为回归测试**：保证破坏行为时测试必红；
4. **最后才是文字规则**：只把无法机械检查的“判断类”经验沉淀进 Skill，并在新增时顺手删掉已被脚本或新模型覆盖的旧文字（以删促精，绝不在机械检查旁边留重复废话）。

## 3 种演进节奏（按当下忙闲自动选）

### 节奏 A：忙着赶需求时——5 秒丢进演进收件箱（不打断业务流）
用户随口提了一句摩擦或踩坑、但眼下还要继续改业务代码时，直接记进 `EVOLUTION_INBOX.md`：

```powershell
python -X utf8 "E:\develop\arvin-dev-skills\scripts\evolve_skill.py" inbox --target "<dev-backend-arch等>" --project "<项目名>" --note "<一句话描述踩坑或改进点>"
```

### 节奏 B：刚踩到一个确定性硬坑——30 秒当场热更新并推 GitHub
问题根因清晰、跨项目复用价值高时（例如某框架坑、新接口红线、前端常见状态漏项）：
1. 判断归属哪个 Skill（`dev-orchestrate` / `dev-pm-spec` / `dev-backend-arch` / `dev-frontend-ui` / `dev-qa-review` / `dev-ops-ship`）或全局规则（`rules/*.md`），优先以一句话**追加到 `## Gotchas（踩坑清单）`**，或沉淀进对应 `references/*.md`（严禁把 `SKILL.md` 撑爆 500 行）。
2. 可直接用 CLI 追加 Gotcha 并自动完成**规范校验 → 全局多端同步 → Git 提交推送**：
   ```powershell
   python -X utf8 "E:\develop\arvin-dev-skills\scripts\evolve_skill.py" add-gotcha --skill "<skill-name>" --title "<踩坑标题>" --detail "<触发条件与明确防错做法>" --sync --push
   ```
3. 若做的是结构性改写（修改工作流、参考文档或 `description` 触发词），手工编辑 `E:\develop\arvin-dev-skills\skills\<skill-name>\...` 后，依次运行：
   ```powershell
   python -X utf8 "E:\develop\arvin-dev-skills\scripts\validate_skills.py"
   python -X utf8 "E:\develop\arvin-dev-skills\scripts\sync_skills.py"
   python -X utf8 "E:\develop\arvin-dev-skills\scripts\evolve_skill.py" release --message "<feat/fix/gotcha(skill): 简述改动>" --push
   ```

### 节奏 C：项目收尾 / 每周 15 分钟——批量复盘、评测与裁剪（Prune）
对照 [references/anthropic-rubric.md](references/anthropic-rubric.md) 对 7 个 Skill 与 3 份全局规则做定期体检：
1. 查看状态、待处理收件箱与近期周工作日志（`status` 会自动按 `target` 聚合统计，并在 `repeated_targets` 高亮出现 ≥2 次的高频目标，提示优先走升维阶梯；忙着交付时收件箱常为空，可一并回溯近 1–2 周工作日志挖掘跨项目重复踩坑）：
   ```powershell
   python -X utf8 "E:\develop\arvin-dev-skills\scripts\evolve_skill.py" status
   ```
2. 把 `EVOLUTION_INBOX.md` 里反复出现的真痛点合并进对应 Skill（一次性偶发小事直接丢弃，不堆垃圾规则）。
3. **淘汰过期规则与删废话（Prune & No-Prose）**：
   - 区分 **Capability Uplift**（补旧模型短板的繁琐碎步骤，若新模型已经原生做得很好，果断删掉减负）与 **Encoded Preference**（团队/个人长期硬规范，保留打磨）。
   - 凡已升级为脚本/Lint/类型检查的条款，**彻底删除对应的重复文字**；清理彼此冲突的规则，确保同一条红线只在一个主责 Skill 里维护。
4. **同步更新评测集**：若曾发生“该触发没触发”或“不该触发乱触发”，把真实原话补进 `evals/trigger_evals.json`，再精调 `description`。

## 脱敏硬门禁（公开仓库安全红线）

由于 `arvin-dev-skills` 是长期沉淀的个人工程仓库（默认可公开分享）：
- **绝不写入**任何公司内网 IP、域名、真实员工姓名、账号、Token、私有业务表名或商业机密；
- 沉淀工作踩坑时一律**抽象为通用工程模式**（例如把具体公司业务表抽象为“多币种算价与汇率快照表”）。

## 配套参考（按需读取）

- [references/anthropic-rubric.md](references/anthropic-rubric.md)：Anthropic 官方 5 项 Skill 质量体检标准（渐进披露、触发描述优化、能力补强 vs 偏好固化、Gotchas、Eval 闭环）。

## Gotchas（踩坑清单）

- **直接修改 `~/.claude/skills/dev-*` 副本**：下次执行 `sync_skills.py` 会把副本直接覆写回旧版，所有心血白费——任何修改必须走 `E:\develop\arvin-dev-skills`。
- **把一次性项目特有细节塞进全局开发 Skill**：只属于单个仓库的目录路径、业务术语应留在那个项目自己的 `AGENTS.md` / `CLAUDE.md`，不要污染全局通用开发 Skill。
- **不断往上叠加规则却从不删旧规则**：Skill 越写越长会稀释模型注意力，每次新增 3 条规则时顺手检查能否合并或删除 1 条过时规则。
- **写新 Skill 前未对齐真实运行条件就把流程写死**：动手前先核清真实环境与不可违背边界，只锁致命红线、保留创意与实现自由区，避免过度手把手导致反复推倒大改版。
