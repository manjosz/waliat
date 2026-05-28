# Prompt Auditor

Prompt Auditor 是一套 Prompt **质量审计标准**，专注于**防止 LLM 幻觉**和**引导高质量输出**。

## 这是什么

当你在编写用于 LLM 上下文注入的 Prompt（如智能体 Skill 文件、规范文档、检查清单）时，Prompt Auditor 帮助你确保这些内容是**高信噪比**、**无矛盾信号**、**可引导 LLM 正确输出**的。

核心方法论：
1. **LLM 全流程审计** — 从章节结构到语义一致性，全部由 LLM 根据审计维度自行判断
2. **9 维审计体系** — 从完整性到代码质量的完整覆盖

## 核心概念

| 概念 | 说明 |
|------|------|
| **审计规范** | 定义 Prompt 质量评估的 9 个维度、质量标准、验证检查表。见 [specs.md](references/specs.md) |
| **Skill 使用说明** | 如何将此标准作为 AI Skill 使用，见 [SKILL.md](SKILL.md) |

## 谁应该使用

- 正在编写 LLM 上下文注入型 Prompt 的开发者
- 需要审计已有的 Prompt 质量并优化
- 希望建立团队级 Prompt 质量标准

## 快速入口

- [SKILL.md](SKILL.md) — 技能定义和使用说明
- [specs.md](references/specs.md) — 完整审计规范（9 维度 + 风险分级 + 反向验证检查表）
