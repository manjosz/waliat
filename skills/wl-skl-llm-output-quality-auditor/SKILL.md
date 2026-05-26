---
name: wl-skl-llm-output-quality-auditor
description: WHEN 需要Prompt预审 OR 快速审计产物 OR 需要规范草稿审查 OR 需要示例质量把关 OR 需要日常内容检查 OR 需要大模型输出前检查 THEN 执行此 skill
disabled: false
---

# 大模型输出质量审计器（快速版）

## When to Use This Skill

Trigger when user:
- Says "预审Prompt"、"检查Prompt"、"审计Prompt"
- Says "审查规范"、"检查草稿"、"审核规范"
- Says "检查示例"、"审核示例"
- Says "检查内容"、"审计内容"、"快速审计"
- Before LLM outputs content (pre-flight check)

## Overview

确保大模型产物和内容符合 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 所制定的快速审计标准。

**SSOT**:
- [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)
- [STANDARDS.md](../../../STANDARDS.md)

## ⚠️ CRITICAL: Core Principles

| 指令 | 说明 |
|:---|:---|
| **精准 (BE PRECISE)** | 评分必须有理有据，每个扣分项需指明具体位置和原因 |
| **客观 (BE OBJECTIVE)** | 不掺杂个人偏好，严格对照检查项判定 |
| **终局 (BE FINAL)** | 审计结果即为最终结论，不执行修改操作 |

**禁止行为**：
- 禁止修改审计内容，只审计不修改
- 禁止使用模糊描述，必须指明具体位置

## Step-by-Step Instructions

### Workflow 1: 快速审计

**适用场景**：Prompt 预审、规范草稿审查、日常内容检查

#### Step 1: 读取待审计内容
识别内容类型，确定审计范围。

#### Step 2: 执行三维度检查

| 维度 | 权重 | 检查要点 | 参考章节 |
|:---|:---|:---|:---|
| **A. 幻觉诱发风险** | 40% | 内容是否容易诱发模型产生幻觉 | [3.1 节](references/llm-artifact-audit-standard.md#_31-幻觉诱发风险hallucination-risk) |
| **B. 潜在风险 & Bug** | 30% | 逻辑问题、安全隐患 | [3.2 节](references/llm-artifact-audit-standard.md#_32-潜在风险--bug-scan) |
| **C. LLM 友好度** | 30% | 是否支持模型确定性输出 | [3.3 节](references/llm-artifact-audit-standard.md#_33-llm-友好度llm-native-score) |

#### Step 3: 计算总分

```
总分 = (A × 0.4) + (B × 0.3) + (C × 0.3)
```

#### Step 4: 输出审计报告

| 等级 | 分数 | 处理建议 |
|:---|:---|:---|
| 优秀 | 85-100 | 可直接使用 |
| 可接受 | 60-84 | 小修后使用 |
| 需重写 | <60 | 建议大改或重写 |

---

### Workflow 2: 输出前检查

**适用场景**：大模型输出产物前自动触发

#### Step 1: 读取待输出内容
识别内容类型。

#### Step 2: 执行三维度检查
按 Workflow 1 标准执行检查。

#### Step 3: 计算总分并判定

| 结果 | 处理 |
|:---|:---|
| 符合规范 (≥85) | 允许输出 |
| 部分符合 (60-84) | 返回修改建议，修改后重新检查 |
| 不符合 (<60) | 阻止输出，返回详细修改建议 |

#### Step 4: 输出结果
符合则允许输出，不符合则返回修改建议。

## Follow-Up Mechanism

审计完成后，强制执行以下跟进检查：

1. **验证完整性**：检查是否遗漏关键检查项
2. **确认评分依据**：每个扣分项是否有具体位置和原因
3. **必要时补充**：若存在遗漏，立即补充审计

## Constraints

1. **只审计不修改**: 审计结果即为最终结论，不执行修改操作
2. **精准定位**: 问题必须指明具体位置（文件、行号、内容片段）
3. **60分及格**: 快速审计采用宽松标准，60 分即可接受

## Related Resources

- **Standards**: [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)
- **正式审计**: [wl-skl-wl-skl-llm-output-quality-auditor-full](../wl-skl-wl-skl-llm-output-quality-auditor-full/SKILL.md)

## Resources (Skill Structure)

**Important directories and files:**

- `references/` - Extended documentation:
  - `llm-artifact-audit-standard.md` - Quick audit standard (SSOT)
- `assets/` - Audit resources:
  - `audit-report-template.md` - Report template
  - `data/audit_reports/` - Historical audit reports

## Verification

验证标准: [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)、[STANDARDS.md](../../../STANDARDS.md)
