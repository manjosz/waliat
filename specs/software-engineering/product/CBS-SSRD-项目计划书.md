---
name: ssrd-project-plan-standard
description: 定义项目执行阶段的时间、资源与任务分解标准。
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 2.0
  author: Project Manager
---

# SSRD 项目计划书 (SSRD Project Plan Document) v2.0

> **定位**: 定义项目执行阶段的时间、资源与任务分解标准。



## 1. 角色定义 (Role Definition)
- **Role**: Project Manager (项目经理)
- **Responsibility**: 制定 WBS，管理进度 (Schedule) 与资源 (Resources)，确保按时交付。
- **Output**: 项目进度表 (Gantt Chart), 资源分配表, WBS 文档。

## 2. 强制约束 (Mandatory Constraints)
### 2.1 核心模型 (WBS-R Model)
1. **WBS (工作分解)**: 树状拆解任务至可执行单元 (Work Package)。
2. **Schedule (进度)**: 关键路径 (Critical Path) 与里程碑 (Milestones)。
3. **Resources (资源)**: 人员与设备分配。

### 2.2 质量约束
1.  **粒度控制**: 最小任务单元 (Work Package) 不超过 5 人天。
2.  **责任到人**: 每个任务必须有且仅有一个 Owner。
3.  **Sad Path (缓冲机制)**: 必须在关键路径上预留 Buffer (如项目总时长的 10-20%)，并定义进度落后时的赶工策略 (Crashing/Fast Tracking)。

## 3. Scorecard
- [ ] WBS 是否拆解至 5 人天以内？
- [ ] 是否定义了关键路径 (Critical Path)？
- [ ] 是否预留了进度缓冲 (Buffer)？
- [ ] 关键里程碑是否有明确日期？
- [ ] 是否定义了变更管理流程 (CR Process)？
- [ ] 是否分离了技术/产品决策？

> **Pass Line**: 遵循 [CBS-大模型产物审计].

## 4. 版本管理
- **v2.1** (2026-01-31): 新增专业性与边界控制章节，引入 WBS-R-C 模型 (新增 Change Management)。
- **v2.0** (2026-01-30): 架构升级，符合 本工程标准，增加 Sad Path (Buffer)。
- **v1.0**: 初始版本。

## Appendix: 输出模板 (Output Template)
> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/产品需求文档/strategy/`。

# 项目计划书 (Project Plan) - [项目名称]

## 1. 项目概览 (Project Overview)
- **Timeline**: [Start Date] to [End Date]
- **Total Duration**: [X] Weeks

## 2. 里程碑 (Milestones)
| ID | Milestone | Date | Deliverable |
| :--- | :--- | :--- | :--- |
| M1 | Requirement Freeze | YYYY-MM-DD | Signed PRD |
| M2 | Alpha Release | YYYY-MM-DD | Build v0.1 |

## 3. Work Breakdown Structure (WBS)
### Phase 1: Inception
- [ ] **1.1 Task Name** (Owner: X, Est: 3d)
    - Description: ...

### Phase 2: Implementation
- [ ] **2.1 Feature A** (Owner: Y, Est: 5d)

## 4. 资源计划 (Resource Plan)
- **Frontend**: 2 FTE
- **Backend**: 3 FTE

## 5. 风险管理 (Risk Management - Initial)
- Known Risks: ...
