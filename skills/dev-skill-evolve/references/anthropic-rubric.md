# Anthropic Agent Skills 5 项体检标尺

定期按以下 5 条标尺审计 `E:\develop\arvin-dev-skills\skills\*`，确保套件长期保持高信噪比。

## 1. Frontmatter 与触发精度（L1 Metadata）
- YAML frontmatter 严格只保留 `name` 和 `description` 两个标准字段，确保跨 Claude / Codex / Antigravity / Cursor 零兼容故障。
- `name` 小写 kebab-case、≤ 64 字符、与文件夹名完全一致。
- `description` ≤ 1024 字符、第三人称、**稍微主动（pushy）**覆盖常见中文/英文口语触发表达，并写明**负边界（Do not use for...）**防止 7 个 Skill 互相抢触发。

## 2. 渐进式披露与精简篇幅（L2 Body + L3 Resources）
- 每个 `SKILL.md` 主体严格控制在 **500 行以内**（理想 100–220 行）。
- 模板、长检查表、特定语言暗坑全部下沉到 `references/*.md`，并在 `SKILL.md` 里写清“什么情况下去读哪份参考”。
- 凡是**确定性检查/扫描/同步/格式化逻辑**（如密钥扫描、规范校验、多端同步），一律抽成 `scripts/*.py` 直接执行，不靠模型肉眼猜。

## 3. 区分「Capability Uplift」与「Encoded Preference」
- **Capability Uplift（能力补强）**：随着基础模型换代，原本需要手把手教的步骤可能已原生掌握；定期测试“去掉这段规则后模型表现是否一样好”，一样好就删掉瘦身。
- **Encoded Preference（偏好与纪律固化）**：如“先定契约再写代码”“先写复现单测再修”“未实测禁喊完成”“金额用 Decimal”——模型再强也不会替你坚守团队纪律，这类规则长期保值。

## 4. Gotchas 驱动迭代
- Skill 最值钱的部分往往不是开头大道理，而是从真实翻车里攒下来的 `## Gotchas（踩坑清单）`。
- 每条 Gotcha 控制在 1–2 句话：**症状/坑点 + 明确防错做法**，避免写成流水账日记。

## 5. Eval 回归验证
- `evals/trigger_evals.json`：维护正例（该触发）与边界负例（易误触发），每次修改 `description` 后检视是否引入误判。
- `evals/task_evals.json`：维护代表性全栈开发任务和硬断言，模型升级或大幅重构 Skill 后抽测“有 Skill vs 无 Skill”的效果差异。

## 6. 机械优先与删繁就简（No-Prose Discipline）
- 同类错误重复 ≥2 次时，优先升级为架构约束、类型、Lint 或 `scripts/*.py` 确定性检查，而非继续叠写 Markdown。
- 一旦规则已由机械检查强制执行，删除冗余文字条款；严禁顺手产出无人要求的说明文档或为临时补丁辩护的注释。
