---
name: agent-creator
description: WHEN 创建、审计、修复 Agent THEN 按 CBS-Agent 规范执行，强制使用 `.walilns/skills/memory-management` SKILL 管理记忆体，这是个硬性条件，且必须调用 skl-大模型输出质量审计器 进行质量检查
disabled: false
---

# Agent 生成与审计器

## Overview

管理 Agent 全生命周期，确保符合 CBS-Agent 规范，**强制**使用 `.walilns/skills/memory-management` SKILL 管理记忆体。

**质量审计触发时机**：
1. **输出前检查**: 生成内容/产物前，**强制迭代**调用 `skl-大模型输出质量审计器` 检查，确保完全符合规范后才输出
2. **评审时审计**: 评审现有内容时，调用 `skl-大模型输出质量审计器` 进行检查评分

## Capabilities

| Scenario | Action | Script |
|:---|:---|:---|
| **创建 Agent** | 初始化目录结构 | `scripts/create_agent.py` |
| **审计 Agent** | 检查合规性 | `scripts/audit_agent.py` |
| **修复 Agent** | 修复结构问题 | `scripts/fix_agent.py` |
| **CI/CD 检查** | 批量质量门禁 | `scripts/ci_check.py` |

## Trigger Conditions

| 场景 | 触发条件 |
|:---|:---|
| **创建 Agent** | 用户请求创建新 Agent、项目需要新角色 |
| **审计 Agent** | CI/CD 流水线、代码审查、定期合规检查 |
| **修复 Agent** | 审计发现违规、结构不完整 |
| **批量检查** | Git 提交前、发布前质量门禁 |

## 质量审计流程

### 触发时机

1. **输出前检查**: 生成内容/产物前，**强制迭代**调用 `skl-大模型输出质量审计器` 检查，确保完全符合规范后才输出
2. **评审时审计**: 评审现有内容时，调用 `skl-大模型输出质量审计器` 进行检查评分

### 审计内容

| 场景 | 审计时机 | 审计内容 |
|------|----------|----------|
| **创建** | 生成前 | 新建 Agent 的定义文件和目录结构 |
| **审计** | 评审时 | 审计结果报告内容 |
| **修复** | 评审时 | 修复后的文件内容 |

## Workflow

### 1. 创建新 Agent

```bash
python scripts/create_agent.py --name my-agent --role "角色描述"
```

> **强制**: 创建前，调用 `skl-大模型输出质量审计器` 检查新建的 Agent 定义

### 2. 审计现有 Agent

```bash
python scripts/audit_agent.py --target ../agents/my-agent
```

> **强制**: 评审时，调用 `skl-大模型输出质量审计器` 检查审计报告

### 3. 修复 Agent 问题

```bash
python scripts/fix_agent.py --target ../agents/my-agent
```

> **强制**: 评审时，调用 `skl-大模型输出质量审计器` 检查修复后的文件

## Constraints

1. **强制记忆管理**: 必须使用 `.walilns/skills/memory-management` SKILL 管理记忆体，这是创建、升级、审计 Agent 的硬性条件，禁止使用其他方式存储和管理记忆
2. **记忆一级目录**: `memory/` 是 Agent 的一级标准目录结构之一，必须在创建 Agent 时一并创建，由 `.walilns/skills/memory-management` SKILL 负责维护
3. **Thin Agent**: Agent 目录严禁包含代码和数据文件
4. **禁止目录**: Agent 目录禁止包含 `scripts/`、`data/` 目录（memory/ 除外）
5. **可选目录**: 仅创建 `prompts/`、`tests/`、`assets/`、`references/`、`.meta/`
6. **强制质量审计**: 所有操作必须调用 `skl-大模型输出质量审计器`，评分 ≥ 85 才算完成
7. **审计报告单一性**: 创建审计报告时，必须先删除已存在的旧审计报告文档，只保留最新的审计文档，避免目录被污染

## Resources

- **脚本**: [scripts/README.md](scripts/README.md)
- **质量审计**: [skl-大模型输出质量审计器](../../.trae/skills/skl-大模型输出质量审计器/SKILL.md)

## Verification

验证标准: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
