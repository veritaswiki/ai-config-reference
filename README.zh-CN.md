# Amp AI 代理配置参考架构

[English](README.md) | [简体中文](README.zh-CN.md)

这是一套彻底脱敏、面向工程落地的 [Amp](https://ampcode.com) 个人指令与多代理协作配置参考，涵盖 `puck_instructions`、`global_agent_guidance`、按角色分层模型路由、Fresh-Eyes 独立复核契约、最小盲测消融方案以及确定性校验门禁。

## 核心痛点：为什么长对话里的提示词会失效

在持续迭代的工程对话中，提示词系统通常会沿四条路径退化：

1. **文本膨胀稀释硬约束。** 每次出事故就往系统提示里补一段文字，最终文档长度压过真实源码和工具输出，最先被模型忽略的反而是安全与验收红线。
2. **模板表演挤压工程判断。** 强制要求每轮输出多列大表、维护交互式 HTML 看板或按微操清单报数，消耗的是上下文预算，换来的却是形式主义而非根因修复。
3. **靠自然语言替代确定性门禁。** 用文字叮嘱模型“别超 8000 字”“别漏敏感词”“记得跑 lint”注定间歇性失灵；脚本、类型系统、linter 和 CI 才会稳定拦截。
4. **受污染线程自审引发确认偏误。** 让历经十轮试错的实现线程直接宣布自己“已通过”，会把历史假设、旧 commit 的测试缓存和辩解逻辑一起带入验收环节。

## 四大方法论融合

本参考架构把四条互补的工程原则收束为紧凑的双层配置：

### 1. Lauren Tan (`@poteto`)：反金字塔原则与 Shift-Left

把约束尽量下沉到确定性工具层，让自然语言规则处于最窄的顶端：

```text
          [ 全局用户自然语言指令 ]         <- 最窄层（安全红线、路由边界、复核契约）
         [ 仓库 AGENTS.md 与规格文档 ]      <- 仓库级约定与领域事实
       [ 测试、脚本、CI、verify skill ]     <- 可复现可执行门禁
         [ 架构边界、类型系统、Linter ]      <- 从结构上让非法状态无法表示
```

- **确定性检查优先**：凡能写成脚本的检查（如 `scripts/validate.py`、单测、lint、`.agents/setup`、`.amp/services.yaml`），不消耗 LLM 推理回合。
- **Shift-Left（左移固化）**：同类错误复发或 Orb 缺依赖时，把约束下沉到代码、测试、CI 或仓库配置中，不继续往全局提示词堆条款。
- **原型先行**：遇到不确定的设计分叉，直接派执行线程做最小可运行原型验证假设，而不是写空泛的长篇设计稿。

### 2. Amp 官方架构边界

按 Amp 真实运行时边界拆职责，避免跨层混写：

| 层级 | 运行时能力边界 | 应放置的内容 |
| --- | --- | --- |
| **Puck 协调层**（`puck_instructions`） | 无执行 Orb，不能运行脚本或服务；不加载执行线程全局指令或插件（个人/工作区/内置 Skill 可读不可跑脚本）。 | 目标对齐、线程巡检与弹窗转交、按角色模型路由、Fresh-Eyes 派工、简短实证汇报。 |
| **执行层**（`global_agent_guidance`） | 拥有完整 Orb 工作区、Shell、Git、浏览器自动化及仓库级 `AGENTS.md`。 | 安全与推送红线、Shift-Left 工程纪律、最终代码状态实证、本地浏览器 UI 交互测试、跨线程协作。 |
| **`Task` 子代理隔离** | 独立工作上下文，**不继承** `global_agent_guidance`。 | 调用方必须在每次 `Task` 调用中显式传入合规 `model`、合法 `effort`（先查 `list_models`），并把安全红线、模型排除策略与验证要求直接写入子代理提示。 |

模板同时对齐 Amp 原生协作原语：

- **跨线程传递未推送改动**：统一使用 `download_thread_changes` / `download_thread_file`，不手搓 `git bundle`。
- **UI 复核隔离**：在复核线程自己的 Orb 中本地起服务做真实交互验证，不依赖源 Orb 的 Portal。
- **回调与日程边界**：子线程完工汇报走 `send_thread_message` 回调或 `wait_for_threads` 同步等待（二选一）。严禁用 `set_schedule` 定时轮询等待子线程；外部事件优先使用原生订阅，仅在用户明确要求独立周期维护或提醒时结合 `building-schedules` 建立日程。

### 3. Fresh-Eyes 独立复核契约

只有切断历史噪声，独立复核才具备发现盲区的能力：

- **最小输入闭包**：复核 brief 只包含最终候选产物或最终 commit、目标与用户验收标准、不可破坏边界、已核实的源码/数据事实、可复现的验证命令与原始证据位置。
- **严格排除项**：绝不传入实现线程的历史试错、失败路径、辩解理由、主观进度总结或实现方自称的 `PASS` 结论；若某条事实必须保留，改写为可核查材料并标注出处。
- **逐项实证评级**：复核线程必须在干净环境中独立重跑能区分对错的门禁，逐项标注 `PASS`、`FAIL` 或 `NOT RUN`，并附实际命令、退出码或证据路径。
- **L0–L3 四级复核触发规则**：按改动风险与爆炸半径匹配复核成本，避免一刀切过度复核或漏审：
  - **L0**（纯查询、单文件局部小修、确定性测试覆盖且不改接口/状态）：凭真实门禁输出直出，免开复核线程。
  - **L1**（连续增量小波次、脚手架、探索原型、批量机械改动）：过程靠脚本与原始输出轻审，攒至模块合流或 Ship/PR 前开一次干净上下文 `<primary-reasoning-model>` 集中 fresh-eyes 复核。
  - **L2**（状态写回/持久化/并发、API/协议字段、完整 UI 链路、方案/指令定稿、`NEEDS_FIX` 大返工）：默认主力推理模型（`<primary-reasoning-model>`）两次闭环，首轮后立即开干净上下文独立复核。
  - **L3**（核心架构、跨语言协议、同步/迁移、安全权限边界或复核未收敛难点）：在主力推理模型两次闭环外，叠加一轮旗舰模型（`<flagship-review-model>`，`high`/`xhigh`）跨模型终审。
- **按阶段、职责或失败模式触发（而非消息条数阈值）**：除独立复核外，在跨独立阶段（调研 → 方案 → 实现 → `NEEDS_FIX` 大轮返工 → 新波次/新模块）或触发失败模式（上下文压缩、`invalid_prompt` 报错、遗忘约束、连续两轮修复不收敛）时，一律用 `create_thread` 新开线程；不再按“超过 200 条消息”这类僵硬条数阈值机械重置健康线程。

### 4. Boris Cherny (2026-12) 工作流在 Amp 中的落地

- **判断失准先补真实上下文，再改规则**：代理做错判断时，先检查它缺少哪类一手信息（报错日志、CI 运行结果、源码、MCP 工具），优先补齐信息源与工具，而非继续堆叠提示词条文。
- **区分周期维护日程与轮询反模式**：定期仓库巡检、依赖健康检查等独立周期维护任务适合用 `building-schedules` 建立日程并设定清理条件；等待子线程状态则用回调或 `get_thread_status`。
- **就近嵌套 `verify` skill**：把子系统专属验证流程放在靠近代码的位置（例如 `services/payments/.agents/skills/verify/SKILL.md`），让执行线程仅在改动对应模块时按需加载。
- **仓库级常驻规格文档**：把产品边界、架构决策与安全假设沉淀到各仓库的 `docs/PRODUCT.md`、`docs/DESIGN.md`、`docs/SECURITY.md`，保持用户级全局指令精简且与业务解耦。

## 仓库目录结构

```text
.
├── README.md                                  # 英文主文档
├── README.zh-CN.md                            # 中文完整文档（本文件）
├── LICENSE                                    # MIT 协议
├── .github/workflows/validate.yml             # 自动运行 scripts/validate.py 的 CI 工作流
├── instructions/
│   ├── puck.en.md                             # 脱敏版 Puck 指令（英文，<= 8000 字符）
│   ├── puck.zh-CN.md                          # 脱敏版 Puck 指令（中文，<= 8000 字符）
│   ├── global-agents.en.md                    # 脱敏版全局 AGENTS.md 指令（英文，<= 8000 字符）
│   └── global-agents.zh-CN.md                 # 脱敏版全局 AGENTS.md 指令（中文，<= 8000 字符）
├── settings/
│   ├── model-pins.example.txt                 # 按角色分层模型固定模板
│   ├── dictation-vocabulary.example.txt       # 语音听写专业词表模板
│   └── mode-model-overrides.example.json      # 结构化角色/Effort 覆盖配置示例
├── eval/
│   ├── blind-test-plan.en.md                  # 12 用例最小盲测消融方案（英文）
│   └── blind-test-plan.zh-CN.md               # 12 用例最小盲测消融方案（中文）
├── templates/
│   ├── repo-docs/                             # 中英双语仓库级三件套精简模板（20–50 行）
│   │   ├── PRODUCT.en.md / PRODUCT.zh-CN.md   # 产品范围、明确非目标与用户不变量
│   │   ├── DESIGN.en.md / DESIGN.zh-CN.md     # 系统拓扑、类型防错、验证回路与取舍
│   │   ├── SECURITY.en.md / SECURITY.zh-CN.md # 信任边界、密钥脱敏与 L3 升级条件
│   │   ├── AGENTS-pointer.en.md / .zh-CN.md   # 贴入根 AGENTS.md 的极简按需指针
│   │   └── GENERATE-PROMPT.en.md / .zh-CN.md  # 从现有代码反推三件套草稿的标准提示词
│   └── profiles/
│       ├── profiles.en.md                     # 通用场景预设档（英文：UI / 引擎 / 设施与 CLI）
│       └── profiles.zh-CN.md                  # 通用场景预设档（中文：UI / 引擎 / 设施与 CLI）
└── scripts/
    └── validate.py                            # 确定性校验脚本（长度、反模式、JSON、隐私门禁）
```

## 仓库级三件套模板与场景预设档

为了让全局用户指令始终保持精简且与具体业务解耦，建议按以下三步把项目事实沉淀到各仓库本地：

1. **初始化仓库三件套**：从 `templates/repo-docs/` 复制 `PRODUCT.<lang>.md`、`DESIGN.<lang>.md`、`SECURITY.<lang>.md` 到目标仓库的 `docs/` 目录（每份精简在 20–50 行，只保留硬决策与 `[待确认]` 槽位）。若为存量代码仓，直接在执行线程运行 [templates/repo-docs/GENERATE-PROMPT.zh-CN.md](templates/repo-docs/GENERATE-PROMPT.zh-CN.md) 从真实代码反推草稿。
2. **在根 `AGENTS.md` 写入按需指针**：将 [templates/repo-docs/AGENTS-pointer.zh-CN.md](templates/repo-docs/AGENTS-pointer.zh-CN.md) 贴入仓库根 `AGENTS.md`，只保留按需读取入口与门禁命令，不把三件套正文复制进 `AGENTS.md`。
3. **按项目形态套用场景预设档**：参照 [templates/profiles/profiles.zh-CN.md](templates/profiles/profiles.zh-CN.md)，根据仓库类型（**Desktop / UI App**、**Core Engine / Protocol / Sync Service**、**Infra / MCP / CLI Tooling**）直接落地对应的三件套侧重点、L0–L3 复核档位、验证回路与 Shift-Left 下沉清单。

## 一步步接入你自己的 Amp 账户

> **重要说明：** Amp **不会**自动从 GitHub 仓库拉取个人设置。建议用你的私有仓库或本地克隆作为唯一版本源，经过本地校验后，再显式同步到 Amp 账户。

1. **Fork 或克隆本参考仓库：**
   ```bash
   git clone https://github.com/<your-org>/ai-config-reference.git
   cd ai-config-reference
   ```
2. **本地替换占位符：**
   在 `instructions/` 中选择中文版（`*.zh-CN.md`）或英文版（`*.en.md`），参照下方清单替换所有 `<placeholder>` 占位符。切勿把私有仓库名、内部主机名或个人标识提交到公开仓库。
3. **配置本地私有敏感词表（可选但推荐）：**
   在仓库根目录新建被 `.gitignore` 忽略的 `.privacy-blocklist` 文件（每行一个需要拦截的私有词，不区分大小写），推送前让校验脚本自动挡住误提交。
4. **运行确定性校验脚本：**
   ```bash
   python3 scripts/validate.py
   ```
   确保退出码为 `0` 后再提交或同步。
5. **显式同步到 Amp 设置：**
   - **网页设置页**：将定制后的 `instructions/puck.<lang>.md` 写入 `https://ampcode.com/settings/puck#puck-instructions`，将 `instructions/global-agents.<lang>.md` 写入 `https://ampcode.com/settings/instructions#global-agents-md`。
   - **通过 Amp / Puck 同步**：审阅 diff 后，指示 Amp 调用 `manage_amp`（`topic: "settings"`，`operation: "set"`）更新 `puck_instructions` 与 `global_agent_guidance`。
6. **核对实时模型清单：**
   在 Amp 中调用 `list_models` 获取最新可用模型 ID 及各自合法的 `effort` 档位，再参考 `settings/model-pins.example.txt` 与 `settings/mode-model-overrides.example.json` 填入你自己的配置。
7. **用盲测消融验证重要改动：**
   每次增删核心行为规则时，按 [eval/blind-test-plan.zh-CN.md](eval/blind-test-plan.zh-CN.md) 执行 12 用例 A/B 盲测，确认正例提升且不误伤负例。

## 自定义占位符清单

| 占位符 | 出现位置 | 用途说明 | 本地替换示例 |
| --- | --- | --- | --- |
| `<your-org>` | `README*.md`、`settings/dictation-vocabulary.example.txt` | 你的 GitHub 组织名或用户名 | `acme-eng` |
| `<excluded-models>` | `instructions/*`、`settings/model-pins.example.txt`、`settings/mode-model-overrides.example.json` | 按个人或组织策略排除的模型列表 | `provider-x/*`（或填“无”） |
| `<fast-model>` / `<fast-model-id>` | `instructions/puck.*.md`、`settings/*` | 机械任务与 UI 巡检用的低成本快模型 | 从 `list_models` 获取的精确 ID |
| `<primary-reasoning-model>` / `<primary-reasoning-model-id>` | `instructions/puck.*.md`、`settings/*` | 主力实现、调研与常规复核模型 | 从 `list_models` 获取的精确 ID |
| `<flagship-review-model>` / `<flagship-review-model-id>` | `instructions/puck.*.md`、`settings/*` | 核心架构与跨模型终审用的旗舰模型 | 从 `list_models` 获取的精确 ID |
| `<model-routing-skill>` | `instructions/puck.*.md`、`settings/model-pins.example.txt` | 可选的个人模型路由 Skill 名称 | `model-router` |
| `<protected-paths-or-repos>` | `instructions/*` | 未经明确授权不得改动的受保护仓库或基础设施路径 | `infra/prod-cluster, org/secrets-config` |
| `<restricted-channels>` | `instructions/*` | 不满足隐私或付费数据条款的受限模型通道 | `免费层或非零数据保留通道` |
| `<supported-low-or-default-effort>` | `settings/mode-model-overrides.example.json` | 快模型在 `list_models` 中支持的合法 effort 档位 | `low` 或 `medium` |
| `<your-primary-repo>`、`<your-service-name>`、`<your-cli-binary>` | `settings/dictation-vocabulary.example.txt` | 语音听写自定义项目与服务词表 | `payments-api`、`billing-cli` |

## 自动化校验与 CI 门禁

`scripts/validate.py` 在本地和 `.github/workflows/validate.yml`（每次 `push` 与 `pull_request`）自动运行，任一门禁不通过即返回退出码 `1`：

1. **指令字符上限检查**：`instructions/*.md` 全部必须非空且长度 `<= 8000` 字符（对齐 Amp 设置接口上限）。
2. **已淘汰反模式检查**：拦截指令文件中出现数字消息条数硬阈值（如 `200+ messages` / `超过 200 条消息`）、要求用定时日程轮询等待子线程的规则、以及要求每轮维护交互式 HTML 状态看板的规则。
3. **JSON 语法检查**：解析所有 `settings/*.json` 示例文件，避免配置示例失效。
4. **隐私泄露门禁**：扫描全仓所有非 `.git` 文本文件（不区分大小写），拦截编码后的内置禁用词列表、非占位符格式的真实 Amp 线程 ID，以及可选的本地 `.privacy-blocklist` 条目。
