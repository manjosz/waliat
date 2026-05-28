---
name: wl-skl-skill-creator
description: "WHEN 需要创建新 Skill、审计现有 Skill、优化 Skill 格式或批量审计时 THEN 使用此 Skill，确保 100% 符合规范标准"
license: Apache-2.0
compatibility: Requires Python 3.12+. Designed for Windows, Linux, and macOS.
allowed-tools: Bash Read Write Edit Glob Grep
metadata:
  version: "7.2.0"
  tags: [infrastructure, quality, audit]
  category: infrastructure
  difficulty: medium
  requires_toolsets: [python_executor, filesystem]
  related_skills: [wl-skl-doc-readme-auditor, wl-skl-doc-changelog-auditor]
---

# 技能创建器

## When to Use
- 用户要求创建新 Skill、审计、修复现有 Skill 格式或进行批量审计时。
- 需要确保 Skill 严格符合 specs.md 并达到 100 分质量时。
- **不适用**：单纯手动编写 Skill 的具体业务逻辑内容或生成非标准格式文档时。

## Overview
为 Skill 提供全生命周期管理（创建、审计、优化、批量审计），确保每个 Skill 100% 符合规范，通过闭环验证达到满分质量。

专业领域专家身份体系（8 个领域）详见 [技能规范](references/specs.md)。

## Step-by-Step Instructions
1. **扫描待审计 Skill**：运行 `python scripts/batch_auditor.py --target <dir>` 获取待审计 Skill 列表
2. **识别领域**：分析目标 Skill 的 description、tags、metadata 确定专业领域，切换到对应专家视角
3. **LLM 审计**：读取目标 Skill 全部文件，按 [specs-audit.md](references/specs-audit.md) 逐项评分，生成审计报告
4. **创建/修复**：LLM 直接创建目录结构、SKILL.md 及配套文件（无需依赖脚本）
5. **闭环验证**：LLM 重新审计，确保得分 = 100/100
6. **迭代修复**：未达 100 分则修复后重复步骤 2-5
7. **生成报告**：输出包含评分和改进建议的审计报告，报告写入 `records/audit_reports/`

### 批量审计模式
1. **扫描目录**：运行 `batch_auditor.py --target <dir>` 获取待审计 Skill 列表。
2. **逐项审计**：对列表中每个 Skill 执行步骤 2-6。
3. **汇总报告**：输出所有 Skill 评分统计。

## Constraints & Boundaries
- **SSOT 原则**：所有规范必须以 [specs.md](references/specs.md) 为唯一真理源——同一内容在多处定义会导致版本不一致，修改时容易遗漏同步。
- **闭环强制**：操作后必须执行闭环验证，未达 100 分禁止视为完成——未经审计的 Skill 可能存在合规缺陷，闭环验证是发现并修复缺陷的唯一机制。
- **审计只读**：审计过程默认只读，未经明确授权不得修改目标 Skill 的原文——审计应是客观评估，修改原文会丧失审计独立性。
- **目录清洁**：每次审计只保留最新一份报告，自动删除旧报告——多份旧报告造成目录污染，且容易混淆最新状态。
- **禁止绕过**：严禁绕过闭环验证直接标记任务完成——闭环验证是质量底线，跳过等于放弃质量保障。
- **脚本确定性**：脚本负责所有确定性操作（机械、固定、可穷举：扫描、校验、提取、转换、统计、模板生成等），语义理解类操作（审计、评分、判断、优化）由 LLM 完成（详见 [specs.md §4.4](references/specs.md)）——确定性操作写成脚本零幻觉零误差，语义操作交给 LLM 才有理解能力。
- **脚本必要性**：只有确定性操作才写脚本，单次简单操作 LLM 直接用内置工具完成（判定规则详见 [specs.md §4.4](references/specs.md)）——冗余脚本增加维护负担却不增加能力，每个脚本都必须有确定性操作的理由。
- **内容归属**：约束写入位置遵循"执行时挡路→SKILL.md，审计时对照→specs.md"（详见 [specs.md §3.4](references/specs.md)）——执行时需要的硬围栏必须内联可见，否则 LLM 会因跳转丢失上下文。
- **解释 why**：Constraints 中不只写"禁止"，而是附带原因说明（详见 [specs.md §5.5](references/specs.md)）——LLM 理解原因比死守规则更有效，僵化的 MUST/NEVER 容易被形式化遵守而精神违背。
- **工具依赖**：README.md 的创建/审计/操作必须通过 `readme-auditor` 工具进行。
- **工具依赖**：CHANGELOG.md 的创建/审计/操作必须通过 `changelog-auditor` 工具进行。
- **本 Skill 自身应遵循 Skill Creator 规范**——SKILL.md 的 frontmatter、章节结构、质量要求应符合本规范（[specs.md](references/specs.md)），不自外于规则

## Verification
- LLM 审计评分报告已生成，得分标注为 **100/100**
- 闭环验证检测项全部通过：链接可达、触发关键词覆盖 When to Use 场景、内容分区正确
- `records/audit_reports/` 下仅保留最新 1 份审计报告（旧报告已清理）
- 本 SKILL.md 自身已通过自身审计流程，符合 specs.md 规范

## Script Reference

### batch_auditor.py

扫描目录下所有 Skill，输出待审计列表供 LLM 使用。确定性操作脚本，负责文件遍历和结构化输出，不含任何审计逻辑。

**参数：**
- `--target`：包含 Skill 的目录路径（必填）

**示例：**
```bash
python scripts/batch_auditor.py --target ../../skills/
```

**输出：**
- 控制台输出：扫描时间、目录路径、发现 Skill 数量及列表

### 工作流程

**标准流程**：创建 Skill → LLM 审计 → 未达 100 分则修复 → 重新审计（闭环迭代）→ 完成

**批量流程**：`batch_auditor.py` 扫描目录 → LLM 逐项审计 → 汇总报告 → LLM 逐项修复 → 重新验证

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [审计报告规范与评分细则](references/specs-audit.md)
