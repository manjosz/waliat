---
name: agent-creator
description: WHEN 需要创建、审计或优化 Agent 时 THEN 调用此工具以确保符合 CBS-Agent 规范。
disabled: false
---

# Agent 生成与审计器

## Overview
本 Skill 是 LNS 体系中 Agent 全生命周期管理的 SSOT 工具，确保所有 Agent 严格遵循 `CBS-Agent.md`，实现全生命周期管理、架构瘦身与记忆隔离。

## Workflow
**决策树**:
1.  **创建新 Agent**:
    -   Action: 初始化目录结构和 `SKILL.md`。
    -   Script: `python scripts/create_agent.py <agent-name>`
2.  **审计现有 Agent**:
    -   Action: 运行自动化审计以检查合规性。
    -   Script: `python scripts/audit_agent.py <agent-path>`
3.  **CI/CD 检查**:
    -   Action: 在流水线中进行质量门禁。
    -   Script: `python scripts/ci_check.py`

## Capabilities
| 场景 | 动作 | 资源/脚本 |
| :--- | :--- | :--- |
| **Create** | 生成新 Agent 骨架 | `scripts/create_agent.py` |
| **Audit** | 检查合规性 | `scripts/audit_agent.py` |
| **CI/CD** | 批量质量门禁 | `scripts/ci_check.py` |

## Constraints
1.  **SSOT**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md) 是唯一权威。
2.  **Thin Agent**: 严禁 Agent 目录包含代码或数据。
3.  **Sibling Memory**: 记忆必须托管在 `../skills/` 下。

## Resources
-   **Standards**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
-   **Templates**: 内置于 scripts 或参考 [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md#L71)

## Verification
使用 `scripts/audit_agent.py` 验证。评分 < 80 或存在 Critical/Blocker 问题视为失败。
-   **v1.0.0** (2026-02-10): Initial release supporting CBS-Agent.
