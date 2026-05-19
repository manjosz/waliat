---
name: pg-skl-prompt-auditor
description: "WHEN 需要审计 Prompt 质量、检查 Prompt 规范性、评估 Prompt 有效性、执行 Prompt 优化 THEN 使用此 Skill，基于 PANGGOU 体系提供完整的 Prompt 审计标准、评估工具和优化建议"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [prompt, audit, code-quality, evaluation, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: [pg-skl-doc-readme-auditor, pg-skl-doc-changelog-auditor, pg-skl-test-prompt]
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

### 审计工具触发场景
- **创建新 Prompt**：使用模板创建前进行规范检查
- **修改现有 Prompt**：检查修改是否遵循规范
- **代码审查时**：作为审核内容之一
- **CI/CD 流水线**：在持续集成过程中自动运行

## Overview

提供 PANGGOU 体系下 Prompt 审计的完整标准，包括：
- **审计规范**：Prompt 质量评估标准、结构规范、清晰度要求
- **评估维度**：完整性、一致性、清晰度、可执行性
- **审计工具**：自动化审计脚本、质量评分系统
- **优化建议**：问题诊断、改进方向、最佳实践

## References

### 详细规范文档
- **[Prompt 审计规范](references/specs.md)**：完整审计标准和评估维度

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 核心目的](references/specs.md#1-核心目的) | Prompt 审计的背景和目标 | 审计前了解 |
| [§2 审计维度](references/specs.md#2-审计维度) | 完整性、一致性、清晰度、可执行性 | 审计时使用 |
| [§3 质量标准](references/specs.md#3-质量标准) | Prompt 质量评估标准 | 评估时使用 |
| [§4 规范要求](references/specs.md#4-规范要求) | Prompt 格式和结构要求 | 创建/修改时 |
| [§5 常见问题](references/specs.md#5-常见问题) | 常见问题和诊断方法 | 问题排查时 |
| [§6 优化建议](references/specs.md#6-优化建议) | 改进方向和最佳实践 | 优化时使用 |

## Verification

### 验证命令
```bash
# 审计单个 Prompt 文件
python scripts/audit_prompt.py your_prompt.md

# 审计多个 Prompt 文件
python scripts/audit_prompt.py prompts/

# 生成审计报告
python scripts/audit_prompt.py --report
```

### 必须通过的检查清单
详见 [specs.md - 验证标准](references/specs.md#7-验证标准)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `audit_prompt.py` | 审计单个或多个 Prompt 文件 | 审计需求时 |
| `batch_audit.py` | 批量审计目录下的所有 Prompt | 批量检查时 |
| `evaluate_prompt.py` | 评估 Prompt 质量评分 | 质量评估时 |

## Resources

### 模板和示例
- [审计报告模板](assets/data/audit_reports/) - 审计报告模板
- [示例 Prompt](assets/examples/) - 符合规范的示例

### 配置文件
- `.prompt-auditrc` - 审计配置

### 相关文档
- [PANGGOU 项目标准规范](../../PANGGOU.md) - 项目级标准
- [Prompt 审计规范](references/specs.md) - 完整审计标准
