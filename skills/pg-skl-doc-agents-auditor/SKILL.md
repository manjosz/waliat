---
name: pg-skl-doc-agents-auditor
description: WHEN 需要审计、创建或优化 AGENTS.md 文档时使用此 skill，确保 AGENTS.md 符合标准规范，检查章节编号、内容完整性、规范一致性，生成审计报告并提供修复建议
disabled: false
---

# AGENTS.md 审计器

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
3. **目录位置** | AGENTS.md 必须位于项目根目录或 `.walilns/` 目录下

## Resources

- **Scripts** | `scripts/README.md`
- **标准规范** | `references/agents-specification.md`
- **示例** | `assets/examples/sample.md`

## Verification

验证输出使用 `references/agents-specification.md`。
