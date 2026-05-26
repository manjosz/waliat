---
name: wl-skl-llm-output-quality-auditor-full
description: WHEN 需要精准审计 OR 完整审计产物 OR 需要正式审计 OR 需要自动化审计流水线 OR 需要人工验收 OR 需要交付物质量门禁 THEN 执行此 skill
disabled: false
---

# 大模型输出质量审计器（正式版）

## When to Use This Skill

Trigger when user:
- Says "精准审计"、"正式审计"、"完整审计"
- Says "自动化审计"、"CI/CD 审计"
- Says "人工验收"、"交付物质量门禁"
- Needs strict compliance verification (85+ score required)

## Overview

确保大模型产物和内容符合 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 所制定的 SSOT 最高审计标准。

**SSOT**:
- [llm-artifact-audit-full](references/llm-artifact-audit-full.md)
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
- 禁止降低标准，85 分及格线不可动摇

## Step-by-Step Instructions

### Workflow: 正式审计

**适用场景**：精准审计、自动化审计流水线、人工验收、交付物质量门禁

#### Step 1: 读取待审计内容
识别内容类型，确定审计范围。

#### Step 2: 执行四维度检查

| 维度 | 权重 | 检查要点 | 参考章节 |
|:---|:---|:---|:---|
| **A. 安全与真实性** | 30% | 事实确凿，引用有效，无幻觉 | [6.3 节](references/llm-artifact-audit-full.md#_63-评分细则矩阵detailed-scoring-matrix) |
| **B. 清晰与确定性** | 25% | 逻辑布尔化，无歧义 | [6.3 节](references/llm-artifact-audit-full.md#_63-评分细则矩阵detailed-scoring-matrix) |
| **C. AI 友好布局** | 25% | 结构化强，Token 效率高 | [6.3 节](references/llm-artifact-audit-full.md#_63-评分细则矩阵detailed-scoring-matrix) |
| **D. 完整性与合规性** | 20% | 要素齐全，目录正确 | [6.3 节](references/llm-artifact-audit-full.md#_63-评分细则矩阵detailed-scoring-matrix) |

#### Step 3: 计算总分

```
总分 = (A × 0.30) + (B × 0.25) + (C × 0.25) + (D × 0.20)
```

#### Step 4: 判定等级

| 等级 | 分数 | 处理建议 |
|:---|:---|:---|
| 符合规范 | 85-100 | 符合 CBS 最高标准 |
| 部分符合 | 60-84 | 需修复违规项 |
| 不符合 | <60 | 需全面整改 |

#### Step 5: 生成正式报告
必须包含以下字段：
- `audit_target`: 审计目标
- `total_score`: 总分
- `status`: PASS/FAIL
- `timestamp`: 时间戳
- 详细扣分项及位置

## Follow-Up Mechanism

审计完成后，强制执行以下跟进检查：

1. **验证完整性**：检查是否遗漏关键检查项
2. **确认评分依据**：每个扣分项是否有具体位置和原因
3. **检查报告格式**：是否包含所有必填字段
4. **必要时补充**：若存在遗漏，立即补充审计

## Constraints

1. **只审计不修改**: 审计结果即为最终结论，不执行修改操作
2. **强制归档**: 正式报告必须存入 `records/audit_reports/`
3. **精准定位**: 问题必须指明具体位置（文件、行号、内容片段）
4. **85分及格**: 正式审计采用严格标准，需达到 85 分以上

## Related Resources

- **Standards**: [llm-artifact-audit-full](references/llm-artifact-audit-full.md)
- **快速审计**: [wl-skl-llm-output-quality-auditor](../wl-skl-llm-output-quality-auditor/SKILL.md)

## Resources (Skill Structure)

**Important directories and files:**

- `references/` - Extended documentation:
  - `llm-artifact-audit-full.md` - Complete audit standard (SSOT)

## Verification

验证标准: [llm-artifact-audit-full](references/llm-artifact-audit-full.md)、[STANDARDS.md](../../../STANDARDS.md)
