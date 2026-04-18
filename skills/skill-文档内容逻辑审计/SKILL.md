---
name: skill-document-content-audit
description: "WHEN 需要审计文档内容的可读性、逻辑性、完整性或一致性 THEN 执行系统性内容审计"
license: Apache-2.0
version: 1.0.0
---

# 文档内容逻辑审计

## When to Use

- 用户说"审计文档"、"检查内容质量"、"审核可读性"时
- 提交新文档前需要进行质量检查
- 发现文档存在理解困难或信息混乱问题

## Overview

用于审计文档内容的可读性、逻辑性、完整性和一致性的技能框架，确保内容对大模型的可读性与评估标准的清晰传达。

## Step-by-Step Instructions

1. **读取目标文档**：获取需要审计的文档内容
2. **执行三维度检查**：
   - 内容可读性与秩序检查
   - 内容一致性与完整性检查
   - 外联与技术要素检查
3. **生成审计报告**：根据标准模板输出审计结果

详细的审计标准和评估方法请参考 [references/audit-standards.md](references/audit-standards.md)

## Verification

### 评分等级

| 等级 | 定义 |
|:---|:---|
| **优秀** | 完全符合标准，无需任何修改 |
| **合格** | 存在轻微问题，但不影响整体理解和使用 |
| **不合格** | 存在严重问题，必须修改后才能使用 |

## Capabilities

| 能力 | 描述 |
|------|------|
| **内容可读性检查** | 审计文档逻辑混乱、篇章结构等问题 |
| **内容一致性检查** | 排查内容矛盾、信息遗漏、重复冗余等问题 |
| **外联技术要素检查** | 核查链接引用、多媒体与特殊代码块等问题 |

## Constraints

1. **审计范围**：仅针对文档内容的逻辑和结构，不涉及内容的专业正确性
2. **语言支持**：支持中英文文档审计
3. **输出格式**：审计报告必须使用标准模板格式

## Resources

- [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md)
- [STANDARDS.md](../../STANDARDS.md)
- [CHANGELOG.md](CHANGELOG.md)
