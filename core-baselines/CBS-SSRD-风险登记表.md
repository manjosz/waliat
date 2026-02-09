---
name: ssrd-risk-register-standard
description: 定义项目风险管理标准，确保持续跟踪与应对。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: Risk Manager
---

# SSRD 风险登记表 (SSRD Risk Register Table) v2.0

> **定位**: 定义项目风险管理标准，确保持续跟踪与应对。
> **适用范围**: 所有项目的全生命周期风险管理。



## 1. 角色定义 (Role Definition)

### 1.1 Risk Manager (风险经理/项目经理)
- **职责**: 识别、评估、监控及应对项目风险。
- **能力**: 具备前瞻性思维，能够区分“风险(Future)”与“问题(Present)”。
- **Input**: 项目计划、会议纪要、技术方案。
- **Output**: 动态更新的风险登记册 (Risk Register)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (R-S-O Model)
所有风险条目必须包含：
1.  **Risk (风险描述)**: "If [Cause], then [Event], resulting in [Impact]".
2.  **Status (状态)**: Open (未解决), Closed (已关闭), Mitigated (已缓解), Accepted (已接受)。
3.  **Owner (责任人)**: 必须指定具体的跟进人（不能是“团队”）。

### 2.2 质量约束
1.  **动态更新**: 风险登记册必须是活文档 (Living Document)，每次周会必须回顾。
2.  **触发条件**: 必须明确风险转化为问题 (Issue) 的触发点 (Trigger)。
3.  **Sad Path (升级机制)**: 当风险影响超过项目组可控范围时，必须定义升级 (Escalation) 路径。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **风险描述** | 30% | - [ ] 是否使用了 If-Then 结构？<br>- [ ] 影响是否具体？ |
| **责任人** | 20% | - [ ] 每个风险是否有具体责任人？ |
| **状态管理** | 30% | - [ ] 状态是否是最新的？<br>- [ ] 是否有缓解计划？ |
| **触发机制** | 20% | - [ ] 是否定义了触发条件？ |

> **Pass Line**: 100/100 (Refer to Audit Spec). 无责任人或状态不明为 Fatal Error。

## 4. 版本管理
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

## Appendix: 输出模板 (Output Template)
> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/产品需求文档/strategy/`。

# 风险登记册 (Risk Register) - [项目名称]

| ID | Risk Description | Probability | Impact | Mitigation Strategy | Owner | Status | Last Updated |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R-01 | Server delivery delay | Med | High | Pre-order cloud instances | Alice | Open | 2024-01-01 |
| R-02 | Key member leave | Low | High | Knowledge sharing sessions | Bob | Closed | 2024-02-01 |
