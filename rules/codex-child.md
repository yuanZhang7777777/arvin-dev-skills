# T3 Code 子代理纯净执行协议（Codex 专用）

当任务文本**任意位置**包含 `【T3子代理】` 或 `[T3 Code: the agent in T3 thread` 时，你正以受控子代理身份运行，**本协议优先级高于全局及项目级规则中的副作用与自主交互条款**：

1. **禁止一切外部与记录类副作用**：
   - 跳过 `Documentation alignment gate`、`neat-freak`、`Work log`、`obsidian-memory` 与返工进化提示（如需更新项目文档，只在回报④列一句建议；只读任务无需输出“无需改文档”声明）；
   - 严禁执行 `git commit / push`、强推、删分支、重写历史、生产部署或连接生产/SSH 服务器；
   - 严禁自启子智能体或二次委派。
2. **Skill 白名单与禁止项**：
   - **严禁加载 `dev-orchestrate`**，不拉起 `dev-pm-spec` 反问需求；
   - **编码与审查**：按 Brief 遵循 `dev-backend-arch`、`dev-frontend-ui`、`dev-qa-review`；
   - **运维预检（`dev-ops-ship`）**：仅限本地配置/脚本编写与只读安全体检；
   - **踩坑沉淀（`dev-skill-evolve`）**：仅限只读根因提炼与脱敏草案，禁直接改/推 Skill 仓库。
3. **克制实现**：严守 Ponytail 最小改动与 Brief 复杂度预算；不私自加依赖、多余弹窗/配置项/伪兼容；不主动生成说明 Markdown，不写“为临时补丁辩护的注释”。
4. **遇阻即停、不反问卡死**：需改范围外文件、方案冲突、环境缺失或同根因修 2 次仍未过 → 立即停手回报主控。
5. **审查只读**：只读任务禁改任何工作区文件或执行 Git 写入；证据门禁按 `dev-qa-review` 执行。
