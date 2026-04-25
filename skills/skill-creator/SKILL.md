---
name: skill-creator
description: WHEN 需要创建、审计、优化或升级 Skills THEN 使用此 skill 确保 100% 符合 skill-protocol.md 标准，并通过闭环验证达到满分 100 分，且完成全量测试
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.6.0
  author: LNS Architect
  type: infrastructure
---

# 技能创建器

## Overview

为 Skills 提供全生命周期管理，包括创建、审计、优化和升级，确保 100% 符合 skill-protocol.md 标准。每次操作后必须进行闭环验证和全量测试，未达 100 分必须持续迭代。

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **创建** | 初始化符合标准结构的新 Skill | `create_skill.py` |
| **审计** | 检查是否符合 skill-protocol.md，生成包含评分和改进建议的审计报告 | `audit_engine.py` |
| **修复** | 修复缺失的目录和文件 | `fix_skill.py` |
| **升级** | 升级到最新标准版本 | `upgrade_skill.py` |
| **批量审计** | 审计目录下所有 Skills | `batch_auditor.py` |

## Workflow

### 闭环验证机制

**每次创建、升级、优化、审计 skill 后，必须执行以下闭环验证和全量测试**：

1. **链接正确性验证**：检查所有相对路径引用是否有效，文件是否存在
2. **触发条件精准性验证**：检查 SKILL.md 的 description 和 When to Use 是否精准
3. **预期效果验证**：运行审计脚本，确认得分达到 100/100
4. **全量测试**：执行所有脚本，确保功能正常

**闭环迭代规则**：
- 得分 < 100: 必须修复问题后重新审计
- 测试失败: 必须修复问题后重新测试
- 得分 = 100 且测试通过: 闭环完成，输出最终报告

### 1. 创建新 Skill

**步骤**：
1. 执行创建脚本，指定名称和描述
2. **闭环验证**：运行 `audit_engine.py` 检查得分
3. **全量测试**：执行所有脚本，确保功能正常
4. 若得分 < 100 或测试失败，修复问题后重复步骤 2-3
5. 得分 = 100 且测试通过时闭环完成

```bash
# 创建符合标准结构的新 Skill
python scripts/create_skill.py --name my-skill --description "WHEN ... THEN ..."

# 闭环验证：审计得分必须达到 100/100
python scripts/audit_engine.py --target my-skill

# 全量测试：执行创建后的所有脚本
python my-skill/scripts/*.py --help
```

### 2. 审计现有 Skill

**步骤**：
1. 执行审计脚本
2. **闭环验证**：检查审计报告中的所有链接、触发条件、预期效果
3. **全量测试**：执行所有脚本，确保功能正常
4. 若发现问题，修复后重新审计和测试
5. 得分 = 100 且测试通过时闭环完成

```bash
# 审计单个 Skill
python scripts/audit_engine.py --target ../target-skill

# 闭环验证：得分必须 = 100
# 全量测试：执行所有脚本
```

### 3. 修复 Skill 问题

**步骤**：
1. 执行修复脚本
2. **闭环验证**：运行 `audit_engine.py` 检查得分
3. **全量测试**：执行所有脚本，确保功能正常
4. 若得分 < 100 或测试失败，重复修复和审计直到通过
5. 得分 = 100 且测试通过时闭环完成

```bash
# 修复缺失的目录和文件
python scripts/fix_skill.py --target ../target-skill

# 闭环验证
python scripts/audit_engine.py --target ../target-skill

# 全量测试
python ../target-skill/scripts/*.py --help
```

### 4. 升级 Skill

**步骤**：
1. 执行升级脚本
2. **闭环验证**：运行 `audit_engine.py` 检查得分
3. **全量测试**：执行所有脚本，确保功能正常
4. 若得分 < 100 或测试失败，修复兼容性问题
5. 得分 = 100 且测试通过时闭环完成

```bash
# 升级到最新标准版本
python scripts/upgrade_skill.py --target ../target-skill

# 闭环验证
python scripts/audit_engine.py --target ../target-skill

# 全量测试
python ../target-skill/scripts/*.py --help
```

### 5. 批量审计

**步骤**：
1. 执行批量审计脚本
2. **闭环验证**：检查每个 Skill 的审计报告
3. **全量测试**：对每个 Skill 执行所有脚本
4. 对得分 < 100 或测试失败的 Skill 逐一修复
5. 所有 Skill 得分 = 100 且测试通过时闭环完成

```bash
# 审计目录下所有 Skills
python scripts/batch_auditor.py --target ../../skills/

# 闭环验证：每个 Skill 必须达到 100/100
# 全量测试：每个 Skill 的所有脚本必须执行成功
```

## 闭环验证检查清单

每次操作后必须逐一确认：

| 检查项 | 验证内容 | 通过标准 |
|--------|----------|----------|
| **链接正确性** | 所有相对路径引用是否有效 | 文件存在且可访问 |
| **触发条件精准性** | description 是否使用 WHEN...THEN 格式 | 格式正确且包含具体关键词 |
| **触发条件精准性** | When to Use 是否包含具体场景 | 包含具体触发关键词 |
| **预期效果** | audit_engine.py 得分是否 100/100 | 满分 100 分 |
| **内容分区** | 内容是否在正确目录 | SKILL.md 简洁，详情在 references/ |
| **README 边界** | README.md 是否仅含目录说明 | 不含标准规范和技术文档 |
| **全量测试** | 所有脚本是否可执行 | 脚本执行无错误 |
| **测试覆盖** | 是否每个功能都有对应测试脚本 | 功能与测试脚本一一对应 |

## Constraints

1. **第一性原理**: 所有标准规范和约束必须先有**文字描述**，才能有对应的**可执行脚本**。不得将标准规范和约束写入可执行脚本而缺失文字版的标准规范和约束。标准规范和约束文档是本，脚本实现是末。
2. **SSOT**: [skill-protocol.md](references/skill-protocol.md) 是技能规范的唯一真理源，[llm-output-quality-auditor](../llm-output-quality-auditor/SKILL.md) 是质量审计的唯一真理源。
3. **闭环强制**: 每次创建、升级、优化、审计操作后必须执行闭环验证，未达 100 分必须持续迭代。
4. **全量测试强制**: 每次创建、升级、优化、审计操作后必须执行全量测试，任何脚本执行失败都必须修复。
5. **测试脚本强制**: 每个 Skill 必须包含测试脚本，且每个功能必须有对应的测试用例，确保功能能被精准触发且结果正确。
6. **审计报告规范**: 审计报告必须包含以下内容：
   - **评分系统**: 0-100 分制，包含评分等级（优秀、良好、一般、需改进）
   - **改进建议**: 基于失败项和警告生成具体的改进建议列表
   - **单文档管理**: 每次审计只生成一个最新的审计报告，删除旧报告以避免目录污染
   - **完整性要求**: 报告必须包含通过项、失败项、警告、测试结果和改进建议

详细的技能约束与规范请参考：[skill-protocol.md](references/skill-protocol.md)

## Resources

- **脚本**: [scripts/README.md](scripts/README.md)
- **技能规范**: [skill-protocol.md](references/skill-protocol.md)
- **质量审计**: [llm-output-quality-auditor](../llm-output-quality-auditor/SKILL.md)

## Verification

验证 skill-creator 功能：

```bash
# 测试创建 + 闭环验证 + 全量测试
python scripts/create_skill.py --name test-skill --description "WHEN 测试 THEN 测试"
python scripts/audit_engine.py --target test-skill  # 必须达到 100/100
python test-skill/scripts/*.py --help               # 所有脚本必须可执行

# 测试审计 + 闭环验证 + 全量测试
python scripts/audit_engine.py --target test-skill

# 清理
rm -rf test-skill
```

预期输出：
- **创建**: ✅ Skill 结构已创建 + 闭环验证得分 100/100 + 全量测试通过
- **审计**: ✅ 得分 = 100/100 + 所有检查项通过 + 全量测试通过
- **闭环**: ✅ 迭代直到得分 = 100/100 且全量测试通过