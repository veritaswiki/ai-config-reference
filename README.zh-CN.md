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
- **UI 验证与 L1 证据复用**：实现 Orb 必须本地起服务做真实浏览器交互测试，验证底层状态生效且无报错、漂移或溢出。常规 L1 UI 复核允许复用同一最终 commit 的真实浏览器证据或源 Orb Portal；仅在 L2/L3 高风险 UI 改动或实证存疑时，要求复核 Orb 本地起服务重跑全套交互。
- **回调、弹窗与日程边界**：子线程完工汇报走 `send_thread_message` 回调或 `wait_for_threads` 同步等待（二选一）。`awaitingUserInput` 按 `requiresHuman` 区分（为真或用户未明示则 `relay_dialogs: true`；为假且用户已明确意图则按弹窗口径代答并复查恢复运行）。严禁用 `set_schedule` 定时轮询等待子线程；外部事件优先使用原生订阅，仅在用户明确要求独立周期维护或提醒时结合 `building-schedules` 建立日程。

### 3. Fresh-Eyes 独立复核契约与双主力路由拓扑

只有切断历史噪声，独立复核才具备发现盲区的能力：

- **最小输入闭包**：复核 brief 只包含最终候选产物或最终 commit、目标与用户验收标准、不可破坏边界、已核实的源码/数据事实、可复现的验证命令与原始证据位置。
- **严格排除项**：绝不传入实现线程的历史试错、失败路径、辩解理由、主观进度总结或实现方自称的 `PASS` 结论；若某条事实必须保留，改写为可核查材料并标注出处。
- **逐项实证评级**：复核线程必须在干净环境中独立重跑能区分对错的门禁，逐项标注 `PASS`、`FAIL` 或 `NOT RUN`，并附实际命令、退出码或证据路径。
- **双主力角色分工与 Effort 甜品区**：`P`（`<primary-reasoning-model>`）与 `F`（`<flagship-review-model>`）仅指两档推理模型，与机械巡检用的 `<fast-model>` 及脚本化的确定性检查区分：
  - **`P`（`<primary-reasoning-model>`）**：主线指挥（如 `puck: high`、`project-puck: medium`）、许愿式与开放探索、广度调研与非视觉原型、极限性能增强与多轮基准冲刺（锁不变量并附同环境实测对比）、L0/L1 非视觉常规实现、表层清雷及对 `F` 产物的反向门禁/回归复核。Effort：常规实现/调研/常规性能迭代 `medium`，深水区优化/复杂逻辑/复核或裁决环 `high`，隐蔽难点按需 `xhigh`（避免常规编码过思考反跌）。
  - **`F`（`<flagship-review-model>`）**：精准手术刀、高可靠执行者与跨模型把关——视觉/前端/桌面 UI 实现与视觉验收、目标明确的低容错精密核心实现（状态机、并发锁、存储、CRDT/同步、跨语言协议、高风险鉴权/外部契约）、疑难 Bug/`NEEDS_FIX` 定点介入，及 L2/L3 跨模型终审。Effort：默认显式传 `high`（避开可能偏低的原生默认档），仅 `F1` 或简单清晰视觉微调/单模块小改可用 `medium`，极难排障或 L3 安全终审按需 `xhigh`，不用 `max`/`persistent`。
- **L0–L3 风险分级与 9 个拓扑简码**（从左到右为干净线程序列，与 Effort 解耦，用户直接报简码按对应拓扑与默认 Effort 执行）：
  - **L0**：`P1` / `F1` 凭真实门禁输出直出，免开复核线程。
  - **L1**：`PP` / `FP` 合流或 PR/Ship 前集中 fresh-eyes 复核（常规 L1 UI 复核允许复用同 commit 真实浏览器证据或源 Orb Portal）。
  - **L2**：`PF` / `FP` 首轮后立即独立复核；动态升级：冲刺清雷遇硬骨头 `PP → PPF`，安全或高危视觉争议 `FP → FPF`（纯像素/动效争议可临时 `FF`）。
  - **L3**：重大方案走 `PF`（仅实质分歧升 `PFP`）；代码实现由 `P` 主写走 `PPF`、由 `F` 主写走 `FPF`。
  - **防滚雪球与 L3 压轴边界**：L1/L2 首轮独立复核仅剩 P2 或局部细节时，由修复线程补完并附最终状态门禁输出即收口，不开 R2/R3；L3 的 `PPF`/`FPF` 压轴 `F` 环属既定跨模型终审（不算滚雪球），压轴审完仅剩 P2 同样补证收口，不再追加轮次。

| 简码 | 干净线程序列 | 默认适用范围与升级规则 |
| --- | --- | --- |
| `P1` | `P` 单跑 | L0 非视觉查询/单文件小修且有确定性门禁，或纯调研/探索原型。 |
| `F1` | `F` 单跑 | L0 简单视觉微调、低风险单文件 UI 修正，或根因锁死的单点精密小修。 |
| `PP` | `P → P` | L1 非视觉常规/性能合流，或 `P` 多轮冲刺/探索后低成本表层清雷；仅剩 P2 收口，遇 P0/P1 硬骨头或单轮未收敛升 `PPF`。 |
| `PF` | `P → F` | L2 非视觉核心改动、激进性能增强合流终验，及 L3 重大方案终审默认路径；实质分歧升 `PFP`。 |
| `FP` | `F → P` | L1/L2 视觉 UI 主链路，及目标明确的 L2 精密核心实现与常规鉴权/敏感数据流；遇 P0/P1 安全或高危视觉争议升 `FPF`。 |
| `FF` | `F → F` | 非默认，仅纯视觉像素/动效还原争议大且 `P` 判不准观感时临时用。 |
| `PPF` | `P → P → F` | `P` 主写 L3 代码，或 `PP` 遇硬骨头后的精准介入收口。 |
| `FPF` | `F → P → F` | `F` 主写 L3 代码（核心权限边界、沙箱隔离、加密/协议安全模型及 L3 视觉/引擎重构）。 |
| `PFP` | `P → F → P` | 专用于 L3 重大方案实质分歧第 3 环源码/实证双向裁决，不用于代码压轴。 |

- **按职责或失败模式触发干净上下文（而非消息条数阈值）**：同一连贯任务在健康原线程推进；进入独立复核、切换无关模块或目标，或触发失败模式（上下文压缩、`invalid_prompt` 报错、遗忘约束、连续两轮不收敛）时，一律用 `create_thread` 新开线程；不再按“超过 200 条消息”这类僵硬条数阈值机械重置健康线程。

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
| `<fast-model>` / `<fast-model-id>` | `instructions/*`、`settings/*` | 机械任务与轻量巡检用的低成本快模型 | 从 `list_models` 获取的精确 ID |
| `<primary-reasoning-model>` / `<primary-reasoning-model-id>` | `instructions/*`、`templates/*`、`settings/*` | `P` 档主力推理模型：主线统筹、开放探索、调研、极限性能冲刺、L0/L1 非视觉实现、表层清雷与反向复核 | 从 `list_models` 获取的精确 ID |
| `<flagship-review-model>` / `<flagship-review-model-id>` | `instructions/*`、`templates/*`、`settings/*` | `F` 档旗舰精密模型：视觉/UI 实现与验收、精密核心实现、疑难 Bug/`NEEDS_FIX` 定点介入与 L2/L3 跨模型终审 | 从 `list_models` 获取的精确 ID |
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
