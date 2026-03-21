---
name: skl-大模型输出质量审计器
description: WHEN 审计大模型产物内容 OR 大模型输出前检查 THEN 按CBS标准和STANDARDS规范执行审计
disabled: false
---

# 大模型输出质量审计器

## Overview

确保大模型产物和内容符合 CBS-大模型输出质量审计标准 和 STANDARDS.md 所制定的标准规范和约束。

**SSOT**: 
- [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)
- [STANDARDS.md](../../../STANDARDS.md)

## Capabilities

| Scenario | Action | Script |
|:---|:---|:---|
| **审计产物内容** | 审计大模型产物是否符合 CBS 标准和 STANDARDS 规范 | Prompt 驱动 |
| **输出前检查** | 大模型输出前检查是否符合 CBS 标准和 STANDARDS 规范 | Prompt 驱动 |

## Trigger Conditions

| 场景 | 触发条件 |
|:---|:---|
| **审计产物内容** | 审计已有大模型产物、用户要求审计 |
| **输出前检查** | 大模型输出产物前、大模型输出内容前 |

## Core Instructions

| 指令 | 说明 |
|:---|:---|
| **精准 (BE PRECISE)** | 评分必须有理有据，每个扣分项需指明具体位置和原因 |
| **客观 (BE OBJECTIVE)** | 不掺杂个人偏好，严格对照检查项判定 |
| **终局 (BE FINAL)** | 审计结果即为最终结论，不执行修改操作 |

---

## Workflow 1: 审计产物内容

审计大模型产物是否符合 CBS 标准和 STANDARDS 规范。

### A. 幻觉诱发风险 (40% 权重)

详见 [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)。

### B. 潜在风险 & Bug (30% 权重)

详见 [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)。

### C. LLM 友好度 (30% 权重)

详见 [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)。

### D. STANDARDS 核心原则合规

详见 [STANDARDS.md](../../../STANDARDS.md) 第1章。

### E. STANDARDS 技术栈合规

详见 [STANDARDS.md](../../../STANDARDS.md) 第2章。

### F. STANDARDS 命名与归档合规

详见 [STANDARDS.md](../../../STANDARDS.md) 第3章。

### G. STANDARDS 版本管理合规

详见 [STANDARDS.md](../../../STANDARDS.md) 第8章。

### 评分公式

```
总分 = (A × 0.25) + (B × 0.20) + (C × 0.15) + (D × 0.15) + (E × 0.10) + (F × 0.10) + (G × 0.05)
```

### 等级判定

| 等级 | 分数 | 处理建议 |
|:---|:---|:---|
| 符合规范 | 85-100 | 符合 CBS 标准和 STANDARDS 规范 |
| 部分符合 | 60-84 | 需修复违规项 |
| 不符合 | <60 | 需全面整改 |

---

## Workflow 2: 输出前检查

大模型输出产物和内容前，检查是否符合 CBS 标准和 STANDARDS 规范。

### 检查流程

1. **读取待输出内容** - 识别内容类型
2. **执行 A-G 七维度检查** - 按 Workflow 1 标准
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
2. **强制归档**: 正式报告必须存入 `records/audit_reports/`
3. **YAML必填**: 正式报告必须包含 audit_target, total_score, status, timestamp
4. **精准定位**: 问题必须指明具体位置
5. **双重标准**: 必须同时符合 CBS 标准和 STANDARDS 规范

## Resources

- **Scripts**: [scripts/README.md](scripts/README.md)
- **Standards**: [references/README.md](references/README.md)

## Verification

验证标准: [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)、[STANDARDS.md](../../../STANDARDS.md)
