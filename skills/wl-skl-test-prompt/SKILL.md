---
name: wl-skl-test-prompt
description: WHEN 测试提示词触发 OR 测试技能功能 OR 运行测试 THEN 执行测试操作
---

# 测试提示词技能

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

## Verification
验证提示词触发是否精准，功能执行是否正确。
