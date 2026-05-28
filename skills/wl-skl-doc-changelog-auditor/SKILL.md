---
name: wl-skl-doc-changelog-auditor
description: WHEN 需要创建或审计 CHANGELOG.md 文档 THEN 使用此 skill 确保符合 Keep a Changelog 规范，生成审计报告并提供优化建议
disabled: false
---

# CHANGELOG 文档审计器

## Overview

提供 CHANGELOG.md 文档的创建和审计能力，确保文档符合 [Keep a Changelog](https://keepachangelog.com/) 规范，帮助用户创建清晰、结构化的版本变更记录。

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **创建 CHANGELOG** | 基于标准模板生成 CHANGELOG.md 文档 | `scripts/create_changelog.py` |
| **审计 CHANGELOG** | 检查 CHANGELOG.md 是否符合规范并生成审计报告 | `scripts/audit_changelog.py` |
| **添加版本条目** | 为现有 CHANGELOG 添加新版本条目 | `scripts/add_version.py` |
| **获取规范** | 查看 CHANGELOG.md 标准规范 | `references/changelog-specification.md` |

## Constraints

1. **SSOT**: [changelog-specification.md](references/changelog-specification.md) 是 CHANGELOG 规范的唯一真理源
2. **强制标准**: 所有 CHANGELOG.md 必须符合该规范，审计得分必须达到 100/100
3. **格式要求**: 必须使用 UTF-8 编码、GFM (GitHub Flavored Markdown) 格式
4. **版本号规范**: 必须遵循 [Semantic Versioning](https://semver.org/) 语义化版本规范

## Resources

- **Scripts**: [项目脚本规范](../../rules/project_rules.md#263-scripts-项目脚本)
- **标准规范**: [changelog-specification.md](references/changelog-specification.md)
- **示例**: [assets/examples/CHANGELOG.md](assets/examples/CHANGELOG.md)

## Verification

Verify output using [changelog-specification.md](references/changelog-specification.md).
