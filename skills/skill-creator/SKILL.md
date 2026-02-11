---
name: skill-creator
description: WHEN 需要创建、审计、优化或更新 Skills THEN 使用提供的脚本和模板以确保符合 CBS-Agent-Skill 规范，强制创建标准文件夹结构和相关数据。
disabled: false
version: 2.0.0
---

# 技能生成与审计器

## Overview
本 Skill 是 LNS 体系中 Skill 全生命周期管理的 SSOT 工具，提供标准化生成与自动化审计能力，确保所有 Skill 符合 [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) 规范。

## 强制规范

**引用**: [CBS-Agent-Skill.md §1.2 物理层：目录结构与存储](../../rules/baselines/大模型规范/CBS-Agent-Skill.md#L52-L65)

**核心原则**: 无论 Skill 是否使用，**必须**创建所有规定的文件夹和相关数据。

## Workflow

| 步骤 | 场景 | 动作 | 脚本 |
| :--- | :--- | :--- | :--- |
| 1 | **创建新 Skill** | 初始化目录结构和 SKILL.md | `create_skill.py` |
| 2 | **审计 Skill** | 检查合规性 | `audit_engine.py` |
| 3 | **修复 Skill** | 补充缺失的文件夹和文件 | `fix_skill.py` |
| 4 | **升级 Skill** | 升级到最新规范 | `upgrade_skill.py` |
| 5 | **批量审计** | 审计目录下所有 Skills | `batch_auditor.py` |

## Capabilities

| 场景 | 动作 | 资源/脚本 |
| :--- | :--- | :--- |
| **Create** | 生成新 Skill 骨架 | `scripts/create_skill.py` |
| **Audit** | 检查合规性 | `scripts/audit_engine.py` |
| **Fix** | 修复缺失的文件夹和文件 | `scripts/fix_skill.py` |
| **Upgrade** | 升级到最新规范 | `scripts/upgrade_skill.py` |
| **Verify** | 验证质量评分 | `scripts/quality_validator.py` |

## Constraints
-   **SSOT**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) 是唯一权威。
-   **Mandatory Structure**: 无论是否使用，必须创建所有规定的文件夹和辅助文件。
-   **No Exceptions**: 不允许以"不使用"为由省略任何强制文件夹或文件。

## Resources
-   **Scripts**: [scripts/README.md](scripts/README.md)
-   **Standards**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md)
-   **Audit**: [CBS-大模型产物审计](../../rules/baselines/大模型规范/CBS-大模型产物审计.md)

## Version
-   **v2.0.0** (2026-02-11): 添加强制文件夹结构和辅助文件规范。
-   **v1.0.0** (2026-02-10): Initial release.
