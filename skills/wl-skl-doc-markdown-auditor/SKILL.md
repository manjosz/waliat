---
name: wl-skl-doc-markdown-auditor
description: WHEN 需要审计、创建或优化 Markdown 文档 THEN 使用此 skill 确保文档符合标准规范，检查章节编号、格式、结构和可读性，生成审计报告并提供优化建议
disabled: false
---

# Markdown 文档审计器


## When to Use
- 需要审计或优化 wl-skl-doc-markdown-auditor 时
- 需要创建标准格式的 wl-skl-doc-markdown-auditor 时
- **不适用**：非 wl-skl-doc-markdown-auditor 类型的文档或任务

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



## Step-by-Step Instructions
1. **明确目标**：确定需要执行的 wl-skl-doc-markdown-auditor 操作类型
2. **参考规范**：阅读 SKILL.md 和相关参考文档
3. **执行操作**：按规范逐项执行
4. **验证结果**：对照 Verification 标准确认结果
5. **输出交付**：生成最终交付物


## Verification

Verify output using [markdown-specification.md](references/markdown-specification.md).
