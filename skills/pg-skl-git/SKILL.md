---
name: pg-skl-git
description: "WHEN 需要管理 Git 版本控制、执行 Git 操作、查看 Git 相关规范时 THEN 使用此 Skill，提供完整的 Git 操作能力和规范文档"
version: 1.0.0
license: Apache-2.0
metadata:
  requires_toolsets: [python_executor, filesystem]
  tags: [git, version-control, devops]
  category: devops
---

# Git 版本控制技能

## When to Use
- 需要执行 Git 操作（提交、推送、拉取、分支管理等）时
- 需要查看 Git 版本控制规范和最佳实践时
- 需要管理 Git 仓库和子模块时
- **不适用**：非 Git 版本控制系统操作

## Overview
提供完整的 Git 版本控制能力，包括 Git 操作脚本、Git 规范文档、分支策略、提交规范等，确保 Git 操作的一致性和规范性。

## Step-by-Step Instructions
1. **查看 Git 规范**：参考 references/specs.md 了解 Git 分支策略和提交规范
2. **选择合适脚本**：根据需求选择 scripts/ 目录下的对应脚本
3. **执行 Git 操作**：运行相应脚本执行 Git 操作
4. **验证操作结果**：检查 Git 操作是否成功

## ⚠️ CRITICAL: Constraints & Boundaries
- **必须**：使用 Conventional Commits 规范提交信息
- **必须**：主分支为 main，禁止直接推送
- **必须**：所有变更通过 Pull Request 合并
- **禁止**：强制推送（force push）到受保护分支
- **禁止**：提交敏感信息到 Git 仓库

## Verification
- Git 操作成功完成
- 提交信息符合 Conventional Commits 规范
- 分支策略符合规范要求

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `git_operations.py` | 通用 Git 操作工具 |
| `check_git_status.py` | 检查 Git 仓库状态 |

## Resources
- [Git 规范文档（唯一真理源）](references/specs.md)
- [脚本参考文档](references/script-reference.md)
- [审计报告规范](references/specs-audit.md)
- [闭环验证检查清单](references/specs-closure-checklist.md)

## Follow-Up
任务完成后，询问用户："Git 操作已完成，是否需要其他 Git 相关操作？"

