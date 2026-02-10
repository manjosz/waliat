---
name: skill-creator
description: WHEN 需要创建或审计 Skills THEN 使用提供的脚本和模板以确保符合 LNS 规范。
disabled: false
---

# 技能生成与审计器

## Overview
本 Skill 是 LNS 体系中 Skill 全生命周期管理的 SSOT 工具，提供标准化生成与自动化审计能力，确保所有 Skill 符合 [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) 规范。

## Workflow
**决策树**:
1.  **创建新 Skill**:
    -   Action: 初始化目录结构和 `SKILL.md`。
    -   Script: `python scripts/create_skill.py <name> --title <title>`
    -   Resource: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md#L149)
2.  **审计现有 Skill**:
    -   Action: 运行自动化审计以检查合规性。
    -   Script: `python scripts/audit_engine.py --target <skill_path>`
3.  **批量审计**:
    -   Action: 审计目录下的所有 Skills。
    -   Script: `python scripts/batch_auditor.py`

## Capabilities
| 场景 | 动作 | 资源/脚本 |
| :--- | :--- | :--- |
| **Create** | 生成新 Skill 骨架 | `scripts/create_skill.py` |
| **Audit** | 检查合规性 | `scripts/audit_engine.py` |
| **Verify** | 验证质量评分 | `scripts/quality_validator.py` |

## Constraints
-   **SSOT**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) 是唯一权威。
-   **Anti-Hallucination**: 所有输出必须使用相对路径和确定性语言。
-   **Output Location**: 所有报告必须保存到 `assets/data/audit_reports/`。

## Resources
-   **Scripts**: [scripts/README.md](scripts/README.md) - 审计和验证工具。
-   **Standards**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) - 元协议。
-   **Templates**: 内置于 scripts 或参考 [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md#L149)

## Verification
使用 `scripts/quality_validator.py` 和 [CBS-大模型产物闭环评审迭代规范](../../rules/baselines/大模型规范/CBS-大模型产物闭环评审迭代规范.md) 验证输出。
