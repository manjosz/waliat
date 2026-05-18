---
name: panggou-migration
description: "WHEN 需要将现有项目迁移到 PANGGOU 规范 THEN 使用此 Skill，包含审计评估、违规识别、分批迁移、验证等完整流程"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [migration, refactor, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
---

# PANGGOU 项目迁移器

## When to Use
- 需要将现有项目迁移到 PANGGOU 规范时
- 项目重构以符合标准时

## Overview
提供完整的项目迁移流程，包括：
- 审计评估：识别项目不符合规范的地方
- 违规分类：按优先级（P0/P1/P2）分类违规项
- 分批迁移：提供分批迁移计划
- 验证：每批迁移后验证合规性
- 例外申请：记录无法立即修复的违规项

## Step-by-Step Instructions
1. **评估阶段**：运行 `audit_project.py` 生成审计报告
2. **规划阶段**：根据报告制定迁移计划，优先级排序
3. **执行阶段**：分批迁移，每批后运行合规检查
4. **例外处理**：记录无法立即修复的违规并申请例外
5. **验证阶段**：所有违规修复或申请例外，运行完整 CI

## ⚠️ CRITICAL: Constraints & Boundaries
- 迁移必须分批进行，每批后验证
- 例外申请必须记录并符合 PANGGOU 例外机制
- 重大结构变更必须备份后进行

## Verification
- 审计报告准确识别所有违规项
- 迁移计划合理且优先级正确
- 最终状态：违规修复或例外申请完成
- CI 检查完整通过

## Script Reference
| 脚本名 | 功能 |
|--------|------|
| `audit_project.py` | 审计项目并生成违规报告 |
| `plan_migration.py` | 生成迁移计划 |

## Resources
- [PANGGOU 项目标准规范](../../PANGGOU.md)
- [panggou-compliance-checker](../panggou-compliance-checker/)
