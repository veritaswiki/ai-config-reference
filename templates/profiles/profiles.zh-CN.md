# Amp 仓库场景预设档（Scenario Profiles）

[English](profiles.en.md) | [简体中文](profiles.zh-CN.md)

本指南按三类典型工程场景，说明如何组合使用仓库级三件套（`docs/PRODUCT.md`、`docs/DESIGN.md`、`docs/SECURITY.md`）、L0–L3 四级复核与 `P`/`F` 拓扑简码（`P` = `<primary-reasoning-model>`，`F` = `<flagship-review-model>`，与 `<fast-model>` 区分）、验证回路与 Shift-Left 下沉。

## 三类场景速查矩阵

| 维度 | 1. Desktop / UI App | 2. Core Engine / Protocol / Sync Service | 3. Infra / MCP / CLI Tooling |
| --- | --- | --- | --- |
| **三件套侧重点** | `PRODUCT.md`（交互不变量）+ `DESIGN.md`（状态归属） | `DESIGN.md`（数据模型、协议、并发）+ `SECURITY.md` | `SECURITY.md`（爆炸半径、密钥）+ `PRODUCT.md`（CLI/工具契约） |
| **常规特性复核档位** | **L1/L2** `FP`（`F` 写 → 干净 `P` 审；争议升 `FPF` 或临时 `FF`）；**L3** `FPF` | **L2** `PF`（非视觉核心/性能）或 `FP`（精密核心）；**L3** `PPF`/`FPF`（方案 `PF`，分歧升 `PFP`） | **L1** `PP`；**L2** `PF` 或 `FP`（严格契约/常规鉴权）；**L3** `PPF`/`FPF`（鉴权/沙箱/发布） |
| **核心验证回路** | 实现 Orb 本地起服务 + 真实浏览器交互（`agent-browser`）；L1 复核可复用同 commit 证据/源 Portal，L2/L3 复核 Orb 重跑 | 确定性单测 + 属性/一致性测试 + 回放/迁移测试 + 同环境性能不变量基准 | 参数与 Schema 契约测试 + 一次性沙箱集成 + 密钥/隐私扫描 |
| **优先 Shift-Left 下沉** | `.amp/services.yaml`、DOM/视觉断言、就近 UI `verify` skill | 强类型/Schema、模糊与属性测试、跨语言黄金报文夹具 | Schema 校验器、`--dry-run` 模式、CI lint 与隐私门禁 |

---

## 场景一：Desktop / UI App

适用于 Web 应用、Electron/Tauri 桌面端、原生桌面/移动客户端与交互式控制台。

### 三件套侧重点
- **`docs/PRODUCT.md`**：锁定核心用户主链路、离线/延迟预算、键盘与无障碍基线，以及明确非目标，防止代理顺手堆砌多余 UI 元素。
- **`docs/DESIGN.md`**：写清 UI 状态唯一事实源（前端 Store 与服务端/IPC 的写入归属）、渲染边界及设计系统/组件归属。
- **`docs/SECURITY.md`**：明确 CSP/XSS 边界、IPC/preload 暴露白名单、本地存储与系统钥匙串分界，以及日志/截图脱敏字段。

### L0–L3 复核与 Fresh-Eyes 映射
- **L0（`F1` / `P1`）**：简单视觉微调、样式 Token 修复或低风险单文件 UI 修正（`F1`），或不影响布局与状态流转的单文件非视觉单测修复（`P1`）。门禁通过后直出。
- **L1（`FP` / `PP`）**：新页面脚手架、批量样式迁移、探索性 UI 原型（`FP`；非视觉波次 `PP`）。过程靠脚本与截图轻审，合流或 PR/Ship 前统一做一次集中 fresh-eyes 复核；常规 L1 UI 复核允许复用同一最终 commit 的真实浏览器证据或源 Orb Portal。
- **L2（`FP`）**：完整交互链路、表单/状态写回与持久化、路由、IPC/API 联调或 `NEEDS_FIX` 大返工（`F` 写 → 干净 `P` 审）。遇 P0/P1 安全或高危视觉争议升 `FP → FPF`（仅纯视觉像素/动效争议且 `P` 判不准观感时临时 `FF`）。防滚雪球：首轮复核若仅剩 P2 或局部细节，由修复线程补完并附最终状态门禁输出即收口，不开 R2/R3。
- **L3（`FPF` / `PPF`）**：登录鉴权、凭证存储、原生桥接/preload 权限边界或 L3 视觉/引擎重构（`FPF`）；`P` 主写的 L3 非视觉核心或未收敛缺陷（`PPF`）。压轴 `F` 环属既定跨模型终审，审完仅剩 P2 同样补证收口。

### 验证回路
- 实现 Orb 必须**本地起服务**，使用真实浏览器（如 2x 视口的 `agent-browser` 或原生 UI 运行器）走完鼠标与键盘交互，确认底层状态真正生效、无控制台/运行时报错、无排版漂移或溢出，不止步静态 `?view=` 截图。
- 常规 **L1 UI 复核**允许复用同一最终 commit 的真实浏览器证据或源 Orb Portal；**L2/L3 高风险 UI 改动**或实证存疑时，复核线程必须在自己的 Orb 内本地起服务重跑全套交互。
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
- **L0（`P1` / `F1`）**：不涉及协议、存储格式或并发逻辑的纯函数单文件修复且有确定性单测覆盖（`P1`），或根因锁死的单点精密小修（`F1`）。
- **L1（`PP`）**：严格保行为的内部重构、测试夹具扩充、基准测试脚本搭建，或冲刺后的表层清雷。里程碑合流前做一次集中 fresh-eyes 复核；仅剩 P2 收口，遇 P0/P1 硬骨头或单轮未收敛升 `PP → PPF`。
- **L2（`PF` / `FP`）**：非视觉核心改动及锁不变量附同环境实测对比的激进性能优化（`PF`）；目标明确的精密核心实现，如状态机、并发锁、存储、CRDT/同步（`FP`）。防滚雪球：首轮仅剩 P2 或局部细节即补证收口，不开 R2/R3。
- **L3（`PF` / `PFP` / `PPF` / `FPF`）**：重大方案走 `PF`（仅实质分歧升 `PFP` 做第 3 环源码/实证双向裁决，不用于代码压轴）；代码实现由 `P` 主写走 `PPF`，由 `F` 主写（跨语言协议、同步/冲突消解、存储或 Schema 迁移、核心安全/沙箱/加密边界、引擎重构）走 `FPF`。压轴 `F` 环仅剩 P2 同样补证收口。

### 验证回路
- fresh-eyes brief 只提供最终 commit/diff、不可破坏不变量及可复现命令（单测、属性/模糊测试、跨语言一致性测试、迁移与回滚测试），绝不传入历史试错记录或自报 `PASS`。
- 涉及激进性能或延迟目标时，先锁死正确性不变量，再附最终 commit 的同环境前后实证对比数据。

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
- **L0（`P1` / `F1`）**：帮助文案、非破坏性参数说明或有确定性单测覆盖的局部参数解析修复（`P1`），或根因锁死的单点精密小修（`F1`）。
- **L1（`PP`）**：低风险只读子命令、新 MCP 工具脚手架、批量机械脚本整理。过程核对原始输出，PR/Ship 前做一次集中 fresh-eyes 复核。
- **L2（`PF` / `FP`）**：带写操作的命令、CI 工作流调整或多步自动化流水线（`PF`）；严格 MCP/外部契约或常规鉴权/敏感数据流（`FP`，遇 P0/P1 安全争议升 `FP → FPF`）。防滚雪球：仅剩 P2 补证收口不开 R2/R3。
- **L3（`PPF` / `FPF`）**：`P` 主写的 L3 基础设施/同步工具走 `PPF`，`F` 主写的 L3 鉴权与密钥处理、沙箱/权限边界、生产部署与发布流程走 `FPF`，并在任何真实应用或发布前取得用户显式授权。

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
