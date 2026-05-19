---
name: pg-skl-agent-creator
description: "WHEN 创建、审计、修复、优化 Agent THEN 按 CBS-Agent 规范执行"
version: 1.0.0
platforms: [windows, linux, macos]
---

# Agent 生成与审计器

## When to Use

- 创建新的 Agent 角色时
- 检查 Agent 是否符合规范时
- 修复 Agent 存在的问题时
- 在 Git 提交前或发布前进行质量门禁时

## Overview

管理 Agent 全生命周期，确保符合 CBS-Agent 规范，强制使用记忆管理 SKILL。

## Step-by-Step Instructions

1. 读取输入参数和配置
2. 验证输入数据格式
3. 执行对应的操作任务
4. 生成操作状态报告

## ⚠️ CRITICAL: Constraints & Boundaries

- **必须**使用 `.walilns/skills/pg-skl-memory-management` SKILL 管理记忆体
- **禁止** Agent 目录包含 `scripts/`、`data/` 目录
- **约束**审计评分 ≥ 85 才算完成

## Verification

- 操作返回码为 0
- 输出文件存在且格式正确
- 无错误信息输出

## Script Reference

| 脚本 | 功能 |
|------|------|
| `create_agent.py` | 创建 Agent |
| `audit_agent.py` | 审计 Agent |
| `fix_agent.py` | 修复 Agent |
| `ci_check.py` | CI/CD 检查 |

## Resources

- [技能规范](references/specs.md)

## Follow-Up

任务完成后确认操作结果，如需进一步操作请提供更多信息。
