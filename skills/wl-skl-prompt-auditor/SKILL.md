---
name: wl-skl-prompt-auditor
description: "WHEN 需要审计 提示词 质量、检查 提示词 规范性、评估 提示词 有效性、执行 提示词 优化 THEN 使用此 Skill"
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  version: "1.2.0"
  hermes:
    tags: [prompt, audit, code-quality, evaluation, 本工程]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem]
    related_skills: [wl-skl-doc-readme-auditor, wl-skl-doc-changelog-auditor, wl-skl-test-prompt]
---

# Prompt Auditor

## When to Use

### 显式触发条件
- **审计现有 Prompt 时**：检查 Prompt 质量、规范性和有效性
- **创建新 Prompt 时**：在创建前进行规范检查和最佳实践指导
- **评估 Prompt 效果时**：分析 Prompt 的响应质量和一致性
- **优化 Prompt 时**：提供改进建议和优化方向

### 隐式触发条件
- **检测到新的 Prompt 文件时**：自动进行基本规范性检查
- **提交前阶段**：在提交 Prompt 到版本控制系统前
- **PR/Code Review 阶段**：作为 Prompt 代码审核的一部分
- **LLM 输出异常时**：作为问题排查的一部分

## Overview

提供 本体系下 Prompt 审计的完整标准，由 **LLM 直接根据 specs.md 审计规范** 完成全流程审计：
- **审计规范**：Prompt 质量评估标准、结构规范、清晰度要求
- **评估维度**：完整性、一致性、清晰度、可执行性、结构合理性、LLM 可理解性、输出质量保障、矛盾信号与元数据排查、代码与示例质量
- **审计方式**：LLM 阅读 specs.md 后，逐章对照审计维度检查目标 Prompt
- **优化建议**：问题诊断、改进方向、最佳实践、LLM 注入逆向优化

## References

### 详细规范文档
- **[Prompt 审计规范](references/specs.md)**：完整审计标准和评估维度

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 核心目的](references/specs.md#1-核心目的) | Prompt 审计的背景和目标 | 审计前了解 |
| [§2.1-2.4 基础维度](references/specs.md#21-完整性completeness) | 完整性、一致性、清晰度、可执行性 | 审计时使用 |
| [§2.5-2.7 高级维度](references/specs.md#25-结构合理性structure--organization) | 结构、LLM 可理解性、输出质量 | 评估时使用 |
| [§2.8 矛盾信号与元数据排查](references/specs.md#28-矛盾信号与元数据排查llm-context-injection-audit) | LLM 上下文注入专用审计（含逆向优化） | LLM 优化时 |
| [§2.9 代码与示例质量审计](references/specs.md#29-代码与示例质量审计code--example-quality) | 代码/示例质量审核 | 创建/修改时 |
| [§4 规范要求](references/specs.md#4-规范要求) | Prompt 格式和结构要求 | 创建/修改时 |
| [§3.1-3.2 检查清单](references/specs.md#31-必须通过的检查清单) | 强制和推荐检查项 | 验证时使用 |
| [§3.3 LLM 注入专用检查表](references/specs.md#33-反向验证检查表llm-上下文注入专用) | 上下文注入场景的补充验证 | LLM 注入时 |



## Step-by-Step Instructions
1. **明确目标**：确定需要执行的 wl-skl-prompt-auditor 操作类型
2. **参考规范**：阅读 SKILL.md 和相关参考文档
3. **执行操作**：按规范逐项执行
4. **验证结果**：对照 Verification 标准确认结果
5. **输出交付**：生成最终交付物




## Constraints & Boundaries
- **遵循规范**：所有操作必须以参考规范为唯一标准
- **只读审计**：审计过程不修改目标原文，仅生成报告
- **结果可追溯**：审计报告和操作记录必须完整保存


## Verification

### 检查清单
按 [specs.md - 验证标准](references/specs.md#3-验证标准) 逐项完成：
1. 对照 [§3.1 强制检查表](references/specs.md#31-必须通过的检查清单) 逐项核查
2. 对照 [§3.2 推荐检查表](references/specs.md#32-推荐通过的检查) 逐项评估
3. LLM 上下文注入场景补充 [§3.3 专用检查表](references/specs.md#33-反向验证检查表llm-上下文注入专用)
4. 填写 [审计报告模板](assets/data/audit_reports/audit_report_template.md)

## Resources

### 模板和示例
- [审计报告模板](assets/data/audit_reports/) - 审计报告模板
- [示例 Prompt](assets/examples/) - 符合规范的示例

### 相关文档
- [本项目标准规范](../../AGENTS.md) - 项目级标准
- [Prompt 审计规范](references/specs.md) - 完整审计标准
