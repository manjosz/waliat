---
name: wl-skl-test-prompt
description: WHEN 测试提示词触发 OR 测试技能功能 OR 运行测试 THEN 执行测试操作
---

# 测试提示词技能


## When to Use
- 需要审计或优化 wl-skl-test-prompt 时
- 需要创建标准格式的 wl-skl-test-prompt 时
- **不适用**：非 wl-skl-test-prompt 类型的文档或任务

## Overview
测试提示词技能，用于验证提示词触发功能是否正常工作。

## Capabilities
| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| 测试提示词触发 | 执行提示词测试 | `scripts/test_prompt.py` |
| 测试技能功能 | 执行功能测试 | `scripts/test_function.py` |
| 运行测试 | 执行完整测试 | `scripts/test_prompt-skill.py` |

## Constraints
1. **SSOT**: [skill-protocol.md](references/skill-protocol.md) 是技能开发的唯一真理源。
2. **触发条件**: 必须使用准确的提示词才能触发功能。

## Resources
- **Scripts**: [项目脚本规范](../../rules/project_rules.md#263-scripts-项目脚本)
- **Standards**: [项目规范](../../rules/project_rules.md#26-目录核心管理规范)



## Step-by-Step Instructions
1. **明确目标**：确定需要执行的 wl-skl-test-prompt 操作类型
2. **参考规范**：阅读 SKILL.md 和相关参考文档
3. **执行操作**：按规范逐项执行
4. **验证结果**：对照 Verification 标准确认结果
5. **输出交付**：生成最终交付物


## Verification
验证提示词触发是否精准，功能执行是否正确。
