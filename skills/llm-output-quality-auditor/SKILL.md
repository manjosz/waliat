---
name: llm-output-quality-auditor
description: WHEN 需要Prompt预审 OR 需要规范草稿审查 OR 需要示例质量把关 OR 需要日常内容检查 OR 需要大模型输出前检查 THEN 执行此 skill
disabled: false
---

# 大模型输出质量审计器（快速版）

## Overview

确保大模型产物和内容符合 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 所制定的快速审计标准。

**SSOT**:
- [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)
- [STANDARDS.md](../../../STANDARDS.md)

## Capabilities

| Scenario | Action | Script |
|:---|:---|:---|
| **Prompt 预审** | 在正式使用前快速检查 Prompt 质量 | Prompt 驱动 |
| **规范草稿审查** | 规范编写过程中的快速自查 | Prompt 驱动 |
| **示例质量把关** | 提供给模型的示例是否符合要求 | Prompt 驱动 |
| **日常内容检查** | 任何要喂给大模型的文本内容 | Prompt 驱动 |
| **输出前检查** | 大模型输出产物前进行检查 | Prompt 驱动 |

## Trigger Conditions

| 场景 | 触发条件 |
|:---|:---|
| **Prompt 预审** | 用户说"预审Prompt"、"检查Prompt" |
| **规范草稿审查** | 用户说"审查规范"、"检查草稿" |
| **示例质量把关** | 用户说"检查示例"、"审核示例" |
| **日常内容检查** | 用户说"检查内容"、"审计内容" |
| **输出前检查** | 大模型输出前自动触发 |

## Core Instructions

| 指令 | 说明 |
|:---|:---|
| **精准 (BE PRECISE)** | 评分必须有理有据，每个扣分项需指明具体位置和原因 |
| **客观 (BE OBJECTIVE)** | 不掺杂个人偏好，严格对照检查项判定 |
| **终局 (BE FINAL)** | 审计结果即为最终结论，不执行修改操作 |

---

## Workflow 1: 快速审计

使用 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 进行快速检查。

### A. 幻觉诱发风险 (40% 权重)

详见 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 3.1 节。

### B. 潜在风险 & Bug (30% 权重)

详见 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 3.2 节。

### C. LLM 友好度 (30% 权重)

详见 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 3.3 节。

### 评分公式

```
总分 = (A × 0.4) + (B × 0.3) + (C × 0.3)
```

### 等级判定

| 等级 | 分数 | 处理建议 |
|:---|:---|:---|
| 优秀 | 85-100 | 可直接使用 |
| 可接受 | 60-84 | 小修后使用 |
| 需重写 | <60 | 建议大改或重写 |

---

## Workflow 2: 输出前检查

使用 [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md) 在输出前进行检查。

### 检查流程

1. **读取待输出内容** - 识别内容类型
2. **执行三维度检查** - 按 Workflow 1 标准
3. **计算总分** - 判定是否符合规范
4. **输出结果** - 符合则允许输出，不符合则返回修改建议

### 输出判定

| 结果 | 处理 |
|:---|:---|
| 符合规范 (≥85) | 允许输出 |
| 部分符合 (60-84) | 返回修改建议，修改后重新检查 |
| 不符合 (<60) | 阻止输出，返回详细修改建议 |

---

## Constraints

1. **只审计不修改**: 审计结果即为最终结论，不执行修改操作
2. **精准定位**: 问题必须指明具体位置
3. **60分及格**: 快速审计采用宽松标准，60 分即可接受

## Resources

- **Standards**: [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)

## Verification

验证标准: [llm-artifact-audit-standard](references/llm-artifact-audit-standard.md)、[STANDARDS.md](../../../STANDARDS.md)

## 正式审计

如需精准的正式审计，请使用 [llm-output-quality-auditor-full](../llm-output-quality-auditor-full/SKILL.md)。
