---
name: ssrd-test-plan-standard
description: 定义测试范围、策略与资源，确保测试活动有序进行。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: QA Lead
---

# SSRD 测试计划书 (SSRD Test Plan Document) v2.0

> **定位**: 定义测试范围、策略与资源，确保测试活动有序进行。
> **适用范围**: 所有项目的系统测试 (ST) 与验收测试 (UAT) 阶段。



## 1. 角色定义 (Role Definition)

### 1.1 QA Lead (测试负责人)
- **职责**: 制定测试策略，协调资源，把控上线质量。
- **能力**: 熟悉测试金字塔，具备风险评估能力。
- **Input**: PRD, 架构设计文档, 进度计划。
- **Output**: 测试计划文档 (Test Plan)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (S-E-R Model)
所有测试计划必须遵循 **S-E-R** 模型：
1.  **Scope (范围)**: 明确测什么 (In-Scope) 和不测什么 (Out-of-Scope)。
2.  **Environment (环境)**: 定义测试环境 (Test/Stage/Prod) 及其配置差异。
3.  **Resources (资源)**: 需要的人力、设备、测试数据及工具。

### 2.2 质量约束
1.  **准入准出 (Entry/Exit Criteria)**:
    -   **Entry**: 提测标准（如“冒烟测试通过”）。
    -   **Exit**: 发布标准（如“P0 Bug 清零，P1/P2 < 3”）。
2.  **Sad Path (阻塞处理)**: 当遇到 Block 级 Bug 时，测试活动应如何暂停或调整。
3.  **自动化比例**: 必须声明自动化测试的目标覆盖率（如“API 100%, UI 30%”）。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **范围定义** | 30% | - [ ] In-Scope/Out-of-Scope 是否明确？ |
| **准入准出** | 30% | - [ ] 提测标准是否定义？<br>- [ ] 上线标准是否量化？ |
| **环境资源** | 20% | - [ ] 环境差异是否说明？ |
| **风险管理** | 20% | - [ ] 是否列出潜在风险？ |

> **Pass Line**: 100/100 (Refer to Audit Spec). 无准入准出标准为 Fatal Error。

## 4. 版本管理
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/其他杂项/test-plans/`。

# 测试计划文档 (Test Plan) - [项目名称]

## 1. Scope (测试范围)
- **In-Scope**: Functional testing, API testing, UI testing.
- **Out-of-Scope**: Performance testing (handled separately), Security penetration.

## 2. Test Strategy (测试策略)
- **Unit Test**: Devs responsible, > 80% coverage.
- **Integration Test**: QA responsible.
- **Tools**: Selenium, JUnit, Postman.

## 3. Environment (环境)
- **Test Env**: URL..., DB Snapshot...
- **Browsers**: Chrome, Firefox, Edge.

## 4. Entry/Exit Criteria (准入准出)
- **Entry**: Code freeze, Smoke test pass.
- **Exit**: 0 Critical/Major bugs, 95% Test case pass rate.

## 5. Schedule (排期)
- Cycle 1: YYYY-MM-DD



