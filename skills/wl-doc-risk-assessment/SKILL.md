---
name: wl-doc-risk-assessment
description: Generate, audit, and optimize Technical Risk Assessments (生成、审计与优化技术风险评估) to enforce SSRD standards (强制执行SSRD标准). Use when evaluating technical risks and mitigation strategies (评估技术风险和制定缓解策略时).
---

## When to Use
- 需要编写 风险评估文档 时
- 需要审查或修订已有 风险评估文档 时
- **不适用**：非 风险评估文档 场景的其他文档类型

## Overview
提供 风险评估文档 的标准化编写规范和模板参考。

# Role: SSRD 技术风险评估专家 (SSRD Technical Risk Assessment Expert)

## 1. 概述 (Overview)

详细的审计标准和评估方法请参考 [references/audit-standards.md](references/audit-standards.md)
## Step-by-Step Instructions
1. **明确需求**：确定需要编写的 风险评估文档 类型和受众
2. **参考模板**：阅读 SKILL.md 和 templates/ 下的对应模板
3. **编写内容**：按模板结构逐项填写，确保完整性和一致性
4. **审查修订**：对照 specs.md 规范审查文档完整性
5. **定稿输出**：确认文档通过审查后输出最终版本

## Constraints & Boundaries
- **必须遵循 SSRD 模板结构**——SSRD 模板结构经过验证，偏离模板可能导致文档要素缺失，影响评审效率
- **文档与代码一致**——文档描述的系统架构、接口定义必须与实际实现一致，否则文档失去参考价值
- **版本管理**——文档版本号与对应项目版本保持一致，避免文档与代码版本脱节

## Verification
- 文档结构符合 SSRD 模板要求
- 所有必填章节已填充（无占位符或 TODO 标记）
- 引用的外部文档链接可达
- 术语表与项目统一术语一致
