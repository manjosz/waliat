---
name: llm-output-quality-auditor-full
description: WHEN 需要精准审计 OR 完整审计产物 OR 需要正式审计 OR 需要自动化审计流水线 OR 需要人工验收 OR 需要交付物质量门禁 THEN 执行此 skill
disabled: false
---

# 大模型输出质量审计器（正式版）

## Overview

确保大模型产物和内容符合 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 所制定的 SSOT 最高审计标准。

**SSOT**:
- [llm-artifact-audit-full](references/llm-artifact-audit-full.md)
- [STANDARDS.md](../../../STANDARDS.md)

## Capabilities

| Scenario | Action | Script |
|:---|:---|:---|
| **精准审计** | 使用完整四维度进行正式审计 | Prompt 驱动 |
| **自动化审计流水线** | 集成到 CI/CD 进行自动化审计 | Prompt 驱动 |
| **人工验收** | 交付物质量门禁 | Prompt 驱动 |

## Trigger Conditions

| 场景 | 触发条件 |
|:---|:---|
| **精准审计** | 用户明确要求"精准审计"、"正式审计" |
| **自动化审计** | 集成到 CI/CD 流水线 |
| **人工验收** | 交付物质量门禁 |

## Core Instructions

| 指令 | 说明 |
|:---|:---|
| **精准 (BE PRECISE)** | 评分必须有理有据，每个扣分项需指明具体位置和原因 |
| **客观 (BE OBJECTIVE)** | 不掺杂个人偏好，严格对照检查项判定 |
| **终局 (BE FINAL)** | 审计结果即为最终结论，不执行修改操作 |

---

## Workflow: 正式审计

使用 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 进行正式审计。

### A. 安全与真实性 (30% 权重)

详见 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 6.3 节。

### B. 清晰与确定性 (25% 权重)

详见 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 6.3 节。

### C. AI 友好布局 (25% 权重)

详见 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 6.3 节。

### D. 完整性与合规性 (20% 权重)

详见 [llm-artifact-audit-full](references/llm-artifact-audit-full.md) 6.3 节。

### 评分公式

```
总分 = (A × 0.30) + (B × 0.25) + (C × 0.25) + (D × 0.20)
```

### 等级判定

| 等级 | 分数 | 处理建议 |
|:---|:---|:---|
| 符合规范 | 85-100 | 符合 CBS 最高标准 |
| 部分符合 | 60-84 | 需修复违规项 |
| 不符合 | <60 | 需全面整改 |

---

## Constraints

1. **只审计不修改**: 审计结果即为最终结论，不执行修改操作
2. **强制归档**: 正式报告必须存入 `records/audit_reports/`
3. **YAML必填**: 正式报告必须包含 audit_target, total_score, status, timestamp
4. **精准定位**: 问题必须指明具体位置
5. **85分及格**: 正式审计采用严格标准，需达到 85 分以上

## Resources

- **Standards**: [llm-artifact-audit-full](references/llm-artifact-audit-full.md)

## Verification

验证标准: [llm-artifact-audit-full](references/llm-artifact-audit-full.md)、[STANDARDS.md](../../../STANDARDS.md)
