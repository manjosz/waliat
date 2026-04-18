---
name: skill-creator
description: WHEN 需要创建、审计、优化或升级 Skills THEN 使用本 Skill 确保符合 CBS-Agent-Skill.md 标准和强制目录结构，且必须调用 llm-output-quality-auditor 进行质量检查
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.1.0
  author: LNS Architect
  type: infrastructure
---

# 技能创建器

## Overview

为 Skills 提供全生命周期管理，包括创建、审计、优化和升级，确保 100% 符合 CBS-Agent-Skill.md 标准。

**质量审计触发时机**：
1. **输出前检查**: 生成内容/产物前，**强制迭代**调用 `llm-output-quality-auditor` 检查，确保完全符合规范后才输出
2. **评审时审计**: 审计/评审现有内容时，调用 `llm-output-quality-auditor` 进行检查评分

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **创建** | 初始化符合标准结构的新 Skill | `create_skill.py` |
| **审计** | 检查是否符合 CBS-Agent-Skill.md | `audit_engine.py` |
| **修复** | 修复缺失的目录和文件 | `fix_skill.py` |
| **升级** | 升级到最新标准版本 | `upgrade_skill.py` |
| **批量审计** | 审计目录下所有 Skills | `batch_auditor.py` |

## 质量审计流程

### 触发时机

1. **输出前检查**: 生成内容/产物前，**强制迭代**调用 `llm-output-quality-auditor` 检查，确保完全符合规范后才输出
2. **评审时审计**: 评审现有内容时，调用 `llm-output-quality-auditor` 进行检查评分

### 审计内容

| 场景 | 审计时机 | 审计内容 |
|------|----------|----------|
| **创建** | 生成前 | 新建 Skill 的 SKILL.md 和目录结构 |
| **审计** | 评审时 | 审计结果报告内容 |
| **修复** | 评审时 | 修复后的文件内容 |
| **升级** | 评审时 | 升级后的文件内容 |

## Workflow

### 1. 创建新 Skill

```bash
# 创建符合标准结构的新 Skill
python scripts/create_skill.py --name my-skill --description "WHEN ... THEN ..."
```

> **强制**: 创建前，调用 `llm-output-quality-auditor` 检查新建的 SKILL.md

### 2. 审计现有 Skill

```bash
# 审计单个 Skill
python scripts/audit_engine.py --target ../skl-agents-memory

# 检查得分
# 得分 >= 85: 通过
# 得分 < 85: 失败
```

> **强制**: 评审时，调用 `llm-output-quality-auditor` 检查审计报告

### 3. 修复 Skill 问题

```bash
# 修复缺失的目录和文件
python scripts/fix_skill.py --target ../skl-agents-memory

# 干运行（仅检查）
python scripts/fix_skill.py --target ../skl-agents-memory --dry-run
```

> **强制**: 评审时，调用 `llm-output-quality-auditor` 检查修复后的文件

### 4. 升级 Skill

```bash
# 升级到最新 CBS-Agent-Skill.md 标准
python scripts/upgrade_skill.py --target ../skl-agents-memory
```

> **强制**: 评审时，调用 `llm-output-quality-auditor` 检查升级后的文件

### 5. 批量审计

```bash
# 审计目录下所有 Skills
python scripts/batch_auditor.py --target ../../skills/
```

> **强制**: 评审时，调用 `llm-output-quality-auditor` 检查审计汇总报告

## Constraints

1. **SSOT**: [skill-protocol.md](references/skill-protocol.md) 是技能规范的唯一真理源，[llm-output-quality-auditor](../llm-output-quality-auditor/SKILL.md) 是质量审计的唯一真理源。
2. **强制结构**: 所有 Skill 必须包含 `scripts/`、`references/`、`assets/` 目录。
3. **仅 Python**: 所有脚本必须是 Python 3.12+。
4. **无例外**: 不能省略任何强制目录或文件。
5. **强制质量审计**: 所有操作必须调用 `llm-output-quality-auditor`，评分 ≥ 85 才算完成。

## Resources

- **脚本**: [scripts/README.md](scripts/README.md)
- **技能规范**: [skill-protocol.md](references/skill-protocol.md)
- **质量审计**: [llm-output-quality-auditor](../llm-output-quality-auditor/SKILL.md)

## Verification

验证 skill-creator 功能：

```bash
# 测试创建
python scripts/create_skill.py --name test-skill --description "WHEN 测试 THEN 测试"

# 测试审计
python scripts/audit_engine.py --target test-skill

# 清理
rm -rf test-skill
```

预期输出：
- 创建: ✅ Skill 结构已创建 + 质量审计通过
- 审计: ✅ 得分 >= 85 + 质量审计通过
