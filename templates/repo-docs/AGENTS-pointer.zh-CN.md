# 仓库根 `AGENTS.md` 极简按需指针

> 将下方片段贴入仓库根目录 `AGENTS.md`，替换 `[待确认]` 槽位。不要把规格正文复制进 `AGENTS.md`，只保留按需阅读指针与可执行门禁。

```markdown
## 常驻规格文档（按需读取）
- 产品范围、非目标与用户不变量：`docs/PRODUCT.md`（改动交互、接口语义或需求边界前先读）。
- 架构拓扑、状态归属与模块边界：`docs/DESIGN.md`（重构、跨模块改动或新增模块前先读）。
- 威胁模型、权限边界与密钥规则：`docs/SECURITY.md`（涉及鉴权、存储、网络、发布脚本前先读）。

## 验证门禁与 Shift-Left
- 快速本地门禁（每次代码改动必跑）：`[待确认：例如 pnpm lint && pnpm test]`
- 完整 / UI / 协议门禁（复核或 PR 前必跑）：`[待确认：例如 pnpm test:e2e]`
- 子系统验证技能：改动子目录时先检查其下是否存在就近 `.agents/skills/verify/SKILL.md`。
- 环境与服务配置：`[待确认：.agents/setup 与 .amp/services.yaml，或填“无”]`

## L0–L3 复核档位映射
- **L0**（门禁通过直出）：`[待确认：例如文档拼写、单文件局部修复]`
- **L1**（合流前集中 `<primary-reasoning-model>` 复核）：`[待确认：例如脚手架、批量机械改动]`
- **L2**（首轮后立即 fresh-eyes `<primary-reasoning-model>` 复核）：`[待确认：例如状态持久化、接口字段、完整 UI 链路]`
- **L3**（叠加 `<flagship-review-model>` 跨模型终审）：`[待确认：例如数据迁移、安全鉴权、核心协议]`
```
