---
name: skill-creator
description: WHEN 需要创建、审计、优化或升级 Skills THEN 使用本 Skill 确保符合 CBS-Agent-Skill.md 标准和强制目录结构
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.0.0
  author: LNS Architect
  type: infrastructure
---

# 技能创建器

## Overview

为 Skills 提供全生命周期管理，包括创建、审计、优化和升级，确保 100% 符合 CBS-Agent-Skill.md 标准。

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **创建** | 初始化符合标准结构的新 Skill | `create_skill.py` |
| **审计** | 检查是否符合 CBS-Agent-Skill.md | `audit_engine.py` |
| **修复** | 修复缺失的目录和文件 | `fix_skill.py` |
| **升级** | 升级到最新标准版本 | `upgrade_skill.py` |
| **批量审计** | 审计目录下所有 Skills | `batch_auditor.py` |

## Workflow

### 1. 创建新 Skill

```bash
# 创建符合标准结构的新 Skill
python scripts/create_skill.py --name my-skill --description "WHEN ... THEN ..."
```

### 2. 审计现有 Skill

```bash
# 审计单个 Skill
python scripts/audit_engine.py --target ../skl-agents-memory

# 检查得分
# 得分 >= 80: 通过
# 得分 < 80: 失败
```

### 3. 修复 Skill 问题

```bash
# 修复缺失的目录和文件
python scripts/fix_skill.py --target ../skl-agents-memory

# 干运行（仅检查）
python scripts/fix_skill.py --target ../skl-agents-memory --dry-run
```

### 4. 升级 Skill

```bash
# 升级到最新 CBS-Agent-Skill.md 标准
python scripts/upgrade_skill.py --target ../skl-agents-memory
```

### 5. 批量审计

```bash
# 审计目录下所有 Skills
python scripts/batch_auditor.py --target ../../skills/
```

## Constraints

1. **SSOT**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) 是唯一真理源。
2. **强制结构**: 所有 Skill 必须包含 `scripts/`、`references/`、`assets/` 目录。
3. **仅 Python**: 所有脚本必须是 Python 3.14+。
4. **无例外**: 不能省略任何强制目录或文件。

## Resources

- **脚本**: [scripts/README.md](scripts/README.md)
- **标准**: [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md)
- **审计标准**: [CBS-大模型产物审计](../../rules/baselines/大模型规范/CBS-大模型产物审计.md)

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
- 创建: ✅ Skill 结构已创建
- 审计: ✅ 得分 >= 80
