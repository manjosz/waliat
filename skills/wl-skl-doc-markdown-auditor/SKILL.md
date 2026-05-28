---
name: wl-skl-doc-markdown-auditor
description: WHEN 需要审计、创建或优化 Markdown 文档 THEN 使用此 skill 确保文档符合标准规范，检查章节编号、格式、结构和可读性，生成审计报告并提供优化建议
disabled: false
---

# Markdown 文档审计器

## Overview

提供通用 Markdown 文档的审计和优化能力，确保文档结构清晰、格式规范、易于 LLM 阅读理解。

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **审计 Markdown** | 检查文档结构、章节编号、格式规范并生成审计报告 | `scripts/audit_markdown.py` |
| **修复章节编号** | 自动修复文档章节编号连续性问题 | `scripts/fix_section_numbers.py` |
| **获取规范** | 查看 Markdown 文档标准规范 | `references/markdown-specification.md` |

## Constraints

1. **SSOT**: [markdown-specification.md](references/markdown-specification.md) 是 Markdown 规范的唯一真理源
2. **强制标准**: 所有 Markdown 文档应符合该规范，审计得分达到 80/100 以上
3. **格式要求**: 必须使用 UTF-8 编码、GFM (GitHub Flavored Markdown) 格式

## Resources

- **Scripts**: [项目脚本规范](../../rules/project_rules.md#263-scripts-项目脚本)
- **标准规范**: [markdown-specification.md](references/markdown-specification.md)
- **示例**: [assets/examples/sample.md](assets/examples/sample.md)

## Verification

Verify output using [markdown-specification.md](references/markdown-specification.md).
