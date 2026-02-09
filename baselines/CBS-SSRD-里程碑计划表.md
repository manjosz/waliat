---
name: ssrd-milestone-standard
description: 定义项目的关键节点与交付物标准。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: Project Manager
---

# SSRD 里程碑计划表 (SSRD Milestone Schedule Table) v2.0

> **定位**: 定义项目的关键节点与交付物标准。
> **适用范围**: 所有项目的进度规划与跟踪。



## 1. 角色定义 (Role Definition)

### 1.1 Project Manager (项目经理)
- **职责**: 规划项目阶段，定义关键交付节点。
- **能力**: 具备时间管理能力，能够拆解复杂任务。
- **Input**: 项目范围 (Scope)、资源计划。
- **Output**: 里程碑计划表 (Milestone Plan)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (D-D-C Model)
所有里程碑必须遵循 **D-D-C** 模型：
1.  **Date (日期)**: 必须是具体日期 (YYYY-MM-DD)，严禁使用 "TBD" (除非处于立项草案阶段)。
2.  **Deliverable (交付物)**: 必须是实体的、可验证的产出（如 "v1.0 Release", "Signed Contract"）。
3.  **Criteria (验收标准)**: 必须明确“怎样才算完成”（如 "All P0 bugs fixed"）。

### 2.2 质量约束
1.  **SMART 原则**: 里程碑必须 Specific, Measurable, Achievable, Relevant, Time-bound。
2.  **Sad Path (延期处理)**: 必须定义如果里程碑 Miss 了，Plan B 是什么（如“砍功能保上线”或“延期发布”）。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **日期明确性** | 30% | - [ ] 是否为具体日期？<br>- [ ] 是否合理可行？ |
| **交付物实体化** | 30% | - [ ] 交付物是否可见？<br>- [ ] 是否非进度百分比？ |
| **验收标准** | 20% | - [ ] 标准是否客观可测？ |
| **延期预案** | 20% | - [ ] 是否包含 Plan B？ |

> **Pass Line**: 100/100 (Refer to Audit Spec). 日期模糊或交付物虚化为 Fatal Error。

## 4. 版本管理
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

## Appendix: 输出模板 (Output Template)
> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/产品需求文档/strategy/`。

# 里程碑文档 (Milestone Doc) - [项目名称]

| Milestone | Target Date | Key Deliverables | Acceptance Criteria | Status |
| :--- | :--- | :--- | :--- | :--- |
| M1: Concept | 2024-01-15 | Project Charter, PRD | Signed off by Stakeholders | Completed |
| M2: Alpha | 2024-03-01 | Source Code v0.1, Test Plan | Core features functional | Pending |
