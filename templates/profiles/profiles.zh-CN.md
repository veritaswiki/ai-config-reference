# Amp 仓库场景预设档（Scenario Profiles）

[English](profiles.en.md) | [简体中文](profiles.zh-CN.md)

本指南按三类典型工程场景，说明如何组合使用仓库级三件套（`docs/PRODUCT.md`、`docs/DESIGN.md`、`docs/SECURITY.md`）、L0–L3 四级复核、验证回路与 Shift-Left 下沉。

## 三类场景速查矩阵

| 维度 | 1. Desktop / UI App | 2. Core Engine / Protocol / Sync Service | 3. Infra / MCP / CLI Tooling |
| --- | --- | --- | --- |
| **三件套侧重点** | `PRODUCT.md`（交互不变量）+ `DESIGN.md`（状态归属） | `DESIGN.md`（数据模型、协议、并发）+ `SECURITY.md` | `SECURITY.md`（爆炸半径、密钥）+ `PRODUCT.md`（CLI/工具契约） |
| **常规特性复核档位** | **L2**（`<primary-reasoning-model>` fresh-eyes + 本地浏览器实测） | 模块内 **L2**；协议/同步/迁移强制 **L3**（`<flagship-review-model>`） | 只读子命令 **L1**；工具 Schema **L2**；鉴权/发布/生产路径 **L3** |
| **核心验证回路** | 复核 Orb 本地起服务 + 真实浏览器交互（`agent-browser`） | 确定性单测 + 属性/一致性测试 + 回放/迁移测试 | 参数与 Schema 契约测试 + 一次性沙箱集成 + 密钥/隐私扫描 |
| **优先 Shift-Left 下沉** | `.amp/services.yaml`、DOM/视觉断言、就近 UI `verify` skill | 强类型/Schema、模糊与属性测试、跨语言黄金报文夹具 | Schema 校验器、`--dry-run` 模式、CI lint 与隐私门禁 |

---

## 场景一：Desktop / UI App

适用于 Web 应用、Electron/Tauri 桌面端、原生桌面/移动客户端与交互式控制台。

### 三件套侧重点
- **`docs/PRODUCT.md`**：锁定核心用户主链路、离线/延迟预算、键盘与无障碍基线，以及明确非目标，防止代理顺手堆砌多余 UI 元素。
- **`docs/DESIGN.md`**：写清 UI 状态唯一事实源（前端 Store 与服务端/IPC 的写入归属）、渲染边界及设计系统/组件归属。
- **`docs/SECURITY.md`**：明确 CSP/XSS 边界、IPC/preload 暴露白名单、本地存储与系统钥匙串分界，以及日志/截图脱敏字段。

### L0–L3 复核与 Fresh-Eyes 映射
- **L0**：文案微调、样式 Token 修复、或有确定性单测覆盖且不影响布局与状态流转的单文件修复。门禁通过后直出。
- **L1**：新页面脚手架、批量样式迁移、探索性 UI 原型。过程靠脚本与截图轻审，合流或 PR/Ship 前统一开一次干净上下文 `<primary-reasoning-model>` 集中 fresh-eyes 复核。
- **L2**：完整交互链路、表单/状态写回与持久化、路由、IPC/API 联调或 `NEEDS_FIX` 大返工。首轮实现后立即开干净上下文 `<primary-reasoning-model>` 复核。
- **L3**：登录鉴权、凭证存储、原生桥接/preload 权限边界，或连续两轮未收敛的渲染/状态同步缺陷。叠加 `<flagship-review-model>`（`high`/`xhigh`）跨模型终审。

### 验证回路
- 复核线程必须在**自己的 Orb 内本地起服务**，不依赖实现线程的 Portal。
- 使用真实浏览器（如 2x 视口的 `agent-browser` 或原生 UI 运行器）走完鼠标与键盘交互，确认底层状态真正生效、无控制台/运行时报错、无排版漂移或溢出，不止步静态 `?view=` 截图。
- fresh-eyes 证据包附带脱敏后的关键状态截图或短录屏，且不泄露敏感数据。

### Shift-Left 下沉
- 提交 `.amp/services.yaml` 与 `.agents/setup`，确保任意 Orb 都能一键拉起开发服务与测试依赖。
- 在复杂界面目录下放置就近 `verify` skill（例如 `apps/desktop/.agents/skills/verify/SKILL.md`）。
- 用 TypeScript/Swift/Rust 类型、设计系统 lint 规则与 CI 浏览器冒烟测试兜住状态和组件契约。

---

## 场景二：Core Engine / Protocol / Sync Service

适用于存储引擎、CRDT/同步层、跨语言通信协议、编译器/解析器及有状态核心后端服务。

### 三件套侧重点
- **`docs/PRODUCT.md`**：锁定兼容性窗口（客户端/服务端版本错位、文件格式版本）、数据持久性承诺与性能/延迟预算。
- **`docs/DESIGN.md`**：作为最高杠杆文档，明确状态机、类型/Schema 结构性防错、并发锁策略、幂等键与迁移规则。
- **`docs/SECURITY.md`**：写清解析器/反序列化信任边界、租户隔离、加密原语及防重放/防 DoS 上限。

### L0–L3 复核与 Fresh-Eyes 映射
- **L0**：不涉及协议、存储格式或并发逻辑的纯函数单文件修复，且已有确定性单测覆盖。
- **L1**：严格保行为的内部重构、测试夹具扩充、基准测试脚本搭建。攒至里程碑合流前做一次 `<primary-reasoning-model>` 集中 fresh-eyes 复核。
- **L2**：状态持久化、并发原语、API/协议新增字段，或附带不变量基准对比的性能优化。首轮后立即开 `<primary-reasoning-model>` 独立复核。
- **L3**：核心架构变更、跨语言协议、同步/冲突消解、存储或 Schema 迁移、安全权限边界，或复核未收敛难点。强制叠加 `<flagship-review-model>`（`high`/`xhigh`）跨模型终审。

### 验证回路
- fresh-eyes brief 只提供最终 commit/diff、不可破坏不变量及可复现命令（单测、属性/模糊测试、跨语言一致性测试、迁移与回滚测试），绝不传入历史试错记录或自报 `PASS`。
- 涉及激进性能或延迟目标时，先锁死正确性不变量，再附最终 commit 的前后实证对比数据。

### Shift-Left 下沉
- 把协议与状态机合法性编码进类型系统、Schema 与跨语言黄金报文夹具，让非法状态在编译期或 CI 直接失败。
- 每次修复核心状态机、协议编解码、并发冲突消解或同步缺陷时，优先补成 Property Test（按仓库依赖策略选用 Rust `proptest` / TS `fast-check`，或在严格依赖白名单/零外部依赖约束下使用确定性 seeded PRNG 多 seed 不变量测试）并固定可复现种子，辅以确定性回放测试，防止只补单点用例导致静默回退。
- 在协议/同步子目录就近放置 `verify` skill（例如 `crates/sync/.agents/skills/verify/SKILL.md`），写明精确一致性验证命令。

---

## 场景三：Infra / MCP / CLI Tooling

适用于开发者 CLI、MCP Server、自动化脚本、构建/发布流水线及基础设施配置仓库。

### 三件套侧重点
- **`docs/PRODUCT.md`**：锁定 CLI 参数、退出码、stdout/stderr 格式（机器可读 JSON 与人类可读输出分离），以及脚本与 MCP 工具 Schema 的向后兼容契约。
- **`docs/DESIGN.md`**：写明幂等性保障、外部 API/SDK 依赖、超时与重试策略，以及本地执行与远程副作用的边界。
- **`docs/SECURITY.md`**：作为首要门禁文档，写清最小权限凭证、默认 dry-run/plan 行为、受保护分支与环境、密钥脱敏，以及破坏性或共享状态变更必须先经人工明确授权。

### L0–L3 复核与 Fresh-Eyes 映射
- **L0**：帮助文案、非破坏性参数说明，或有确定性单测覆盖的局部参数解析修复。
- **L1**：低风险只读子命令、新 MCP 工具脚手架、批量机械脚本整理。过程核对原始输出，PR/Ship 前做一次 `<primary-reasoning-model>` 集中 fresh-eyes 复核。
- **L2**：带写操作的命令、MCP 工具 Schema/契约改动、CI 工作流调整或多步自动化流水线。首轮后立即开 `<primary-reasoning-model>` 独立复核。
- **L3**：鉴权与密钥处理、沙箱/权限边界、生产基础设施与部署脚本、发布流程或跨仓同步工具。强制叠加 `<flagship-review-model>`（`high`/`xhigh`）跨模型终审，并在任何真实应用或发布前取得用户显式授权。

### 验证回路
- 仅针对一次性本地夹具、本地 Mock 端点或 `--dry-run` 计划执行验证；严禁把未验证的写操作直接跑向共享或生产环境。
- 在最终 commit 状态上运行确定性契约检查（JSON Schema / CLI 帮助快照、退出码断言、隐私与密钥扫描、`shellcheck`/linter）。

### Shift-Left 下沉
- 维护一个顶层确定性总门禁（如 `scripts/validate.py` 或 `make verify`），接入每次 push 与 PR 的 CI。
- 让密钥/隐私扫描与严格 Schema 校验自动拦截违规，而不是靠自然语言提醒。
- 用 `.agents/setup` 固定 CLI 与运行时版本，保证所有 Orb 的工具链一致。

---

## Monorepo 多场景组合方式

如果单个仓库同时包含多种形态（例如桌面客户端 + 共享同步引擎 + 发布 CLI）：
1. 仓库根目录保留一套精简三件套（`docs/PRODUCT.md`、`docs/DESIGN.md`、`docs/SECURITY.md`），只写跨模块全局不变量。
2. 在各核心子目录下就近放置子级 `AGENTS.md` 与 `.agents/skills/verify/SKILL.md`，分别套用上述对应场景档位。
3. 当单次改动跨越多个子系统边界时，按所涉子系统中**最高**的 L0–L3 复核档位执行。
