---
name: ssrd-tech-risk-standard
description: 评估技术方案的风险与可行性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: Technical Lead
---

# SSRD 技术风险评估报告 (SSRD Tech Risk Assessment Report) v2.0

> **定位**: 评估技术方案的风险与可行性。



## 1. 角色定义 (Role Definition)
- **Role**: Technical Lead (技术负责人)
- **Responsibility**: 识别技术瓶颈，制定缓解措施，验证可行性 (POC)。
- **Output**: 技术风险评估报告 (Risk Assessment Report), POC 验证结果。

## 2. 强制约束 (Mandatory Constraints)
### 2.1 核心模型 (P-I-M Model)
1. **Probability (概率)**: 风险发生的可能性 (Low/Med/High)。
2. **Impact (影响)**: 对项目的影响程度 (Low/Med/High)。
3. **Mitigation (缓解)**: 应对措施 (Plan A / Plan B)。

### 2.2 质量约束
1.  **POC 要求**: 所有 "High" 风险项必须要求 POC (Proof of Concept) 验证。
2.  **技术债务**: 必须显式声明引入的技术债务及其偿还计划。
3.  **Sad Path (退出机制)**: 必须定义如果 POC 失败或风险不可控时的 "熔断机制" (如更换技术栈或终止项目)。

## 3. Scorecard
- [ ] 是否识别了关键技术风险？
- [ ] 所有 High 风险项是否都有 POC 计划？
- [ ] 是否定义了 POC 失败后的熔断机制 (Sad Path)？
- [ ] 缓解措施是否具体可执行 (Plan A/B)？
- [ ] 是否评估了缓解措施的成本 (Cost)？
- [ ] 是否分离了非技术风险（如市场风险）？

> **Pass Line**: 100/100 (Refer to Audit Spec).

## 4. 版本管理
- **v2.1** (2026-01-31): 新增专业性与边界控制章节，引入 P-I-M-C 模型 (新增 Cost)。
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准，增加 Sad Path。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/架构设计原理/system/`。

# 技术风险评估报告 (Technical Risk Assessment) - [项目名称]

## 1. Overview
- **Risk Level**: [High/Medium/Low]

## 2. Risk Matrix (风险矩阵)
| Risk ID | Description | Probability | Impact | Mitigation (Plan A/B) |
| :--- | :--- | :--- | :--- | :--- |
| TR-01 | Third-party API rate limits | High | High | Plan A: Implement caching. Plan B: Upgrade tier. |
| TR-02 | New DB tech learning curve | Med | Med | Training session + External consultant. |

## 3. POC Requirements (POC 计划)
- **POC-01**: Verify Redis Cluster failover.
    - **Goal**: Ensure < 1s downtime.
    - **Deadline**: YYYY-MM-DD.

## 4. Technical Debt (技术债务)
- Current Compromises: ...


