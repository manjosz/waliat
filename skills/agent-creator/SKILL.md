---
name: agent-creator
description: WHEN 创建、审计、修复 Agent THEN 按 CBS-Agent 规范执行，强制使用 `.walilns/skills/memory-management` SKILL 管理记忆体，这是个硬性条件，且必须调用 skl-大模型输出质量审计器 进行质量检查
disabled: false
version: 1.0.0
platforms:
  - Windows
  - Linux
  - macOS
---

# Agent 生成与审计器

## When to Use

- **创建 Agent**: 当需要创建新的 Agent 角色时
- **审计 Agent**: 当需要检查 Agent 是否符合 CBS-Agent 规范时
- **修复 Agent**: 当审计发现 Agent 存在问题需要修复时
- **CI/CD 检查**: 当需要在 Git 提交前或发布前进行质量门禁时

## Step-by-Step Instructions

1. 创建新 Agent
```bash
python scripts/create_agent.py --name my-agent --role "角色描述"
```

2. 执行 Agent 审计
```bash
python scripts/audit_agent.py --target ../agents/my-agent
```

3. 执行 Agent 修复
```bash
python scripts/fix_agent.py --target ../agents/my-agent
```

4. 执行 CI/CD 检查
```bash
python scripts/ci_check.py --path ../agents/
```

## ⚠️ CRITICAL: Constraints & Boundaries

### 边界约束

| 约束类型 | 说明 |
|----------|------|
| **记忆管理** | 必须使用 `.walilns/skills/memory-management` SKILL |
| **目录限制** | Agent 目录严禁包含代码和数据文件（memory/ 除外） |
| **禁止目录** | 禁止包含 `scripts/`、`data/` 目录 |
| **可选目录** | 仅允许 `prompts/`、`tests/`、`assets/`、`references/`、`.meta/` |
| **质量审计** | 所有操作必须调用 `skl-大模型输出质量审计器`，评分 ≥ 85 才算完成 |

### 能力边界

- ✅ 支持创建符合 CBS-Agent 规范的 Agent
- ✅ 支持审计 Agent 合规性
- ✅ 支持修复 Agent 结构问题
- ❌ 不支持非标准 Agent 结构
- ❌ 不支持绕过记忆管理 SKILL

## Overview

管理 Agent 全生命周期，确保符合 CBS-Agent 规范，**强制**使用 `.walilns/skills/memory-management` SKILL 管理记忆体。

**质量审计触发时机**：输出前检查、评审时审计

## Capabilities

| Scenario | Action | Script |
|:---|:---|:---|
| **创建 Agent** | 初始化目录结构 | `scripts/create_agent.py` |
| **审计 Agent** | 检查合规性 | `scripts/audit_agent.py` |
| **修复 Agent** | 修复结构问题 | `scripts/fix_agent.py` |
| **CI/CD 检查** | 批量质量门禁 | `scripts/ci_check.py` |

## Constraints

1. **强制记忆管理**: 必须使用 `.walilns/skills/memory-management` SKILL
2. **Thin Agent**: Agent 目录严禁包含代码和数据文件
3. **禁止目录**: 禁止包含 `scripts/`、`data/` 目录（memory/ 除外）
4. **强制质量审计**: 所有操作必须调用 `skl-大模型输出质量审计器`，评分 ≥ 85 才算完成
5. **审计报告单一性**: 创建审计报告时，先删除旧报告，只保留最新的

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `create_agent.py` | 创建新 Agent |
| `audit_agent.py` | 审计 Agent 合规性 |
| `fix_agent.py` | 修复 Agent 问题 |
| `ci_check.py` | CI/CD 质量检查 |

## Resources

- **技能规范（唯一真理源）**: [references/specs.md](references/specs.md)
- **脚本参考**: [references/script-reference.md](references/script-reference.md)
- **审计规范**: [references/specs-audit.md](references/specs-audit.md)
- **闭环验证清单**: [references/specs-closure-checklist.md](references/specs-closure-checklist.md)

## Follow-Up

任务完成后，询问用户："Agent 操作已完成，是否需要验证结果或执行其他操作？"

## Verification

验证标准: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
