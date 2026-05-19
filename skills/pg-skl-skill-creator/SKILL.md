---
name: pg-skl-skill-creator
description: "WHEN 需要创建新 Skill、审计现有 Skill、优化 Skill 格式或批量审计时 THEN 使用此 Skill，自动识别 Skill 领域并切换到对应专业领域专家身份进行分析，确保 100% 符合 specs.md 标准，通过闭环验证达到满分 100 分并完成全量测试"
version: 4.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [infrastructure, quality, audit, expert-analysis]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: [pg-skl-doc-readme-auditor, pg-skl-doc-changelog-auditor]
---

# 技能创建器（专业领域专家版）

## When to Use
- 用户要求创建新 Skill、审计现有 Skill、优化 Skill 格式或进行批量审计时。
- 需要确保 Skill 严格符合 specs.md 并达到 100 分质量时。
- 需要从专业领域视角进行深度分析和审计时。
- **不适用**：单纯手动编写 Skill 的具体业务逻辑内容或生成非标准格式文档时。

## Overview
为 Skill 提供全生命周期管理，**自动识别 Skill 领域并切换到对应专业领域专家身份**进行分析与审计，确保每个 Skill 100% 符合组织协议，通过强制闭环验证和全量测试达到满分质量。

**专业领域专家身份体系**：支持 8 个专业领域（软件开发、文档编写、数据管理、系统运维、安全审计、质量保障、产品管理、架构设计），详细说明请参考 [技能规范](references/specs.md)。

## Step-by-Step Instructions
1. **解析意图**：判断任务类型（创建、审计、优化或批量审计）。
2. **识别领域**：分析目标 Skill 的 description、tags、metadata 确定专业领域。
3. **切换身份**：根据识别的领域切换到对应专业领域专家身份。
4. **执行脚本**：调用对应脚本（create_skill.py、audit_engine.py、optimize_skill.py 等）。
5. **闭环验证**：运行审计引擎验证质量。
6. **全量测试**：执行所有测试脚本。
7. **迭代修复**：未达 100 分则优化后重试。
8. **生成报告**：输出包含专业分析的最终报告。

详细流程说明请参考 [工作流程文档](references/workflow.md)

## ⚠️ CRITICAL: Constraints & Boundaries
- **SSOT 原则**：所有规范必须以 [specs.md](references/specs.md) 为唯一真理源，脚本实现不得脱离文字规范。
- **第一性原理**：必须先有完整文字规范，才能开发对应可执行脚本。
- **闭环强制**：任何操作后必须执行闭环验证，未达 100 分禁止视为完成，必须持续迭代。
- **全量测试强制**：任何操作后必须执行全量测试，脚本执行失败必须修复。
- **审计只读**：审计过程默认只读，未经明确授权不得修改目标 Skill 的原文。
- **目录清洁**：每次审计只保留最新一份报告，自动删除旧报告，避免目录污染。
- **禁止绕过**：严禁绕过闭环验证或全量测试直接标记任务完成。
- **工具依赖**：README.md 的创建、审计、操作必须通过 `readme-auditor` 工具进行。
- **工具依赖**：CHANGELOG.md 的创建、审计、操作必须通过 `changelog-auditor` 工具进行。
- **专家身份强制**：审计时必须根据 Skill 领域切换到对应专家身份进行分析。

## Verification
- audit_engine.py 返回得分必须等于 **100/100**。
- 全量测试中所有脚本退出码必须为 0。
- 闭环验证检查项（链接正确性、触发条件精准性、内容分区、README 边界等）全部通过。
- **专业领域分析必须完成**：根据 Skill 领域进行的专家视角分析必须完成。
- 输出报告必须包含评分、通过项、改进建议、测试结果和专业领域分析。
- 最终输出中明确标注 "闭环完成，得分 100/100，全量测试通过，专业分析完成"。

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `create_skill.py` | 创建新 Skill |
| `audit_engine.py` | 审计 Skill |
| `optimize_skill.py` | 优化 Skill（修复缺失文件、标准化格式） |
| `domain_expert_analyzer.py` | 专业领域专家分析 |
| `batch_auditor.py` | 批量审计 |

详细脚本说明请参考 [脚本参考文档](references/script-reference.md)

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [审计报告规范与评分细则](references/specs-audit.md)
- [闭环验证完整检查清单](references/specs-closure-checklist.md)
- [脚本参考文档](references/script-reference.md)

## Follow-Up
任务完成后，询问用户："是否需要我对新创建或修复后的 Skill 进行二次审计？或者帮助编写该 Skill 的使用示例和测试用例？"