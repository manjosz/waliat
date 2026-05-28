---
name: wl-skl-doc-agents-auditor
description: WHEN 需要审计、创建或优化 AGENTS.md 文档时使用此 skill，确保 AGENTS.md 符合标准规范，检查章节编号、内容完整性、规范一致性，生成审计报告并提供修复建议
disabled: false
---

# AGENTS.md 审计器


## When to Use
- 需要审计或优化 wl-skl-doc-agents-auditor 时
- 需要创建标准格式的 wl-skl-doc-agents-auditor 时
- **不适用**：非 wl-skl-doc-agents-auditor 类型的文档或任务

## Overview

提供 AGENTS.md 文档的审计和优化能力，确保 Agent 宪法文档结构清晰、内容完整、符合标准规范。

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **审计 AGENTS.md** | 检查 AGENTS.md 章节编号、内容完整性、规范一致性，生成审计报告 | `scripts/audit_agents.py` |
| **获取规范** | 查看 AGENTS.md 标准规范 | `references/agents-specification.md` |

## Constraints

1. **唯一标准** | `references/agents-specification.md` 是 AGENTS.md 规范的唯一真理源
2. **强制使用** | 对 AGENTS.md 进行任何修改时，必须调用此 skill
3. **目录位置** | AGENTS.md 必须位于项目根目录下

## Resources

- **Scripts** | `../../rules/project_rules.md`
- **标准规范** | `references/agents-specification.md`
- **示例** | `assets/examples/sample.md`



## Step-by-Step Instructions
1. **明确目标**：确定需要执行的 wl-skl-doc-agents-auditor 操作类型
2. **参考规范**：阅读 SKILL.md 和相关参考文档
3. **执行操作**：按规范逐项执行
4. **验证结果**：对照 Verification 标准确认结果
5. **输出交付**：生成最终交付物


## Verification

验证输出使用 `references/agents-specification.md`。
