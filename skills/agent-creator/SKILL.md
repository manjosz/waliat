---
name: agent-creator
description: WHEN 需要创建、审计、优化或更新 Agent 时 THEN 调用此工具以确保符合 CBS-Agent 规范，强制创建标准文件夹结构和记忆体。
disabled: false
---

# Agent 生成与审计器

## Overview

基于 CBS-Agent 规范，管理 Agent 全生命周期，强制创建标准目录结构和记忆体。

## Capabilities

| Scenario | Action | Script |
| :--- | :--- | :--- |
| **创建 Agent** | 初始化目录结构和记忆体 | `scripts/create_agent.py` |
| **审计 Agent** | 检查合规性和完整性 | `scripts/audit_agent.py` |
| **修复 Agent** | 补充缺失的目录和文件 | `scripts/fix_agent.py` |
| **CI/CD 检查** | 批量质量门禁 | `scripts/ci_check.py` |

## Workflow

1. **Create**: 创建新 Agent
   - 生成完整目录结构
   - 强制创建所有文件夹和记忆体
   - 初始化 README.md

2. **Audit**: 审计现有 Agent
   - 检查目录结构完整性
   - 验证记忆体存在性
   - 输出合规性报告

3. **Fix**: 修复缺失内容
   - 补充缺失的目录
   - 重建缺失的记忆体
   - 修复权限问题

4. **CI/CD**: 批量检查
   - 检查所有 Agent 合规性
   - 输出质量报告
   - 失败时阻断流水线

## Constraints

1. **SSOT**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
2. **Thin Agent**: Agent 目录严禁包含代码
3. **Sibling Memory**: 记忆托管在 `../skills/` 下
4. **Mandatory Structure**: 无论是否使用，必须创建所有目录
5. **No Exceptions**: 不允许省略任何强制文件夹或记忆体

## Resources

- **Scripts**: [scripts/README.md](scripts/README.md)
- **Standards**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
- **Templates**: [assets/README.md](assets/README.md)
