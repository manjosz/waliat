---
name: readme-auditor
description: WHEN 需要创建或审计 README.md 文档 THEN 使用此 skill 确保符合 CBS-README规范.md 标准，生成审计报告并提供优化建议
disabled: false
---

# README文档审计器

## Overview

提供 README.md 文档的创建和审计能力，确保文档符合 [CBS-README规范.md](references/CBS-README规范.md) 标准，帮助用户创建高质量的项目说明文档。

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **创建 README** | 基于标准模板生成 README.md 文档 | `scripts/create_readme.py` |
| **审计 README** | 检查 README.md 是否符合规范并生成审计报告 | `scripts/audit_readme.py` |
| **获取规范** | 查看 README.md 100分标准规范 | `references/CBS-README规范.md` |

## Constraints
1. **SSOT**: [CBS-README规范.md](references/CBS-README规范.md) 是 README 规范的唯一真理源。
2. **强制标准**: 所有 README.md 必须符合该规范，审计得分必须达到 100/100。
3. **格式要求**: 必须使用 UTF-8 编码和 GFM (GitHub Flavored Markdown) 格式。

## Resources
- **Scripts**: [scripts/README.md](scripts/README.md)
- **标准规范**: [CBS-README规范.md](references/CBS-README规范.md)
- **示例**: [assets/examples/README.md](assets/examples/README.md)

## Verification
Verify output using [CBS-README规范.md](references/CBS-README规范.md).
