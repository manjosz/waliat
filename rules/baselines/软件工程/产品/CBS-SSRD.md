---
name: ssrd-full-stack-standard
description: 定义 SSRD (Software System Research and Development) 全生命周期中所有产出物的核心模型、生成模板与验收标准，以及 AI 协作开发流程。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: LNS Architect
---

# LNS SSRD 全栈开发标准 (LNS SSRD Full-Stack Development Standard) v2.0

## 1. 核心目的 (Purpose)
> **SSRD 全称**: Software System Research and Development (软件系统研究与开发)
> **定位**: LNS 体系下的核心**执行层**标准，定义了从“一个想法”到“一个上线系统”的全过程文档模型与 AI 协作规范。
> **目标**: 定义从需求分析、架构设计到代码实现的闭环标准。

---

# Part 2: LNS SSRD 体系总纲 (The Master Framework)

> **Intent**: 定义项目全生命周期的五大核心阶段与核心哲学。

## 2.1 核心哲学 (Core Philosophy)
1.  **Context-First (上下文优先)**: 所有产出物必须基于前序阶段的上下文生成，严禁断章取义。
2.  **Verification-Driven (验证驱动)**: 每个阶段必须通过 Scorecard 验收才能进入下一阶段 (Stage-Gate)。
3.  **Model-Based (模型驱动)**: 每一类文档都有对应的核心思维模型 (如 User Story, C4, OpenAPI)。
4.  **Separation of Mechanism and Policy (机制与策略分离)**:
    -   **Policy (What)**: CBS 文档只定义“静态标准”（结构、模型、验收标准）。
    -   **Mechanism (How)**: 执行流程（生成、审计、优化）由专门的 Skills 或 Tools 动态接管，不在本标准中硬编码。

## 2.2 阶段与产出物矩阵 (Phase & Artifact Matrix)

| 阶段 (Phase) | 核心产出物 (Artifacts) | 责任角色 (Role) | 核心模型 (Core Model) |
| :--- | :--- | :--- | :--- |
| **Strategy** | `CBS-SSRD-项目定义书.md`<br>`CBS-SSRD-产品及战略可行性分析报告.md` | **Product Manager** | **SSRD Model** (Scope, Stakeholders, Req, Tech, Deliverables) |
| **Definition** | `CBS-SSRD-产品需求文档.md`<br>`CBS-SSRD-市场需求文档.md` | **Product Manager** | **US-AC Model** (User Story, Acceptance Criteria) |
| **Design** | `CBS-SSRD-系统架构设计说明书.md`<br>`CBS-SSRD-接口设计说明书.md`<br>`CBS-SSRD-技术风险评估报告.md` | **System Architect** | **C4 Model** (Context, Container, Component, Code) |
| **Delivery** | `CBS-SSRD-测试计划书.md`<br>`CBS-SSRD-测试用例表.md`<br>`CBS-SSRD-测试验收报告.md` | **QA Lead** | **S-D-C Model** (Summary, Defects, Conclusion) |

## 2.3 目录结构规范 (Directory Structure)

所有产出物必须严格归档至 `ProjectAssets/` (或项目指定资产目录) 下，遵循以下结构：

```text
ProjectAssets/
├── 产品需求文档/
│   ├── strategy/        # [Strategy] 战略规划、项目定义
│   └── prd/             # [Definition] PRD、需求分析
├── 架构设计原理/
│   └── system/          # [Design] 架构设计、技术选型
├── 类设计原理/
│   └── implementation/  # [Development] 详细设计、代码实现
└── 其他杂项/
│   └── test-plans/      # [Delivery] 测试计划、用例、报告
```

---

# Part 3: Strategy Phase (战略阶段)

## 3.1 项目定义 (Project Definition)
-   **标准文档**: `CBS-SSRD-项目定义书.md`
-   **Intent**: 锁定范围，防止蔓延。
-   **Core Model (SSRD 五要素)**:
    1.  **Scope**: In-Scope vs Out-of-Scope (必须显式定义不做的事)。
    2.  **Stakeholders**: Owner, User, Dev。
    3.  **Requirements**: Functional + NFRs (量化指标)。
    4.  **Tech Stack**: 深度选型论证 (对比方案 + 版本锁定)。
    5.  **Deliverables**: 代码库、文档集、Docker 镜像。
-   **Audit Criteria (评分标准)**:
    -   [ ] Out-of-Scope 是否明确？
    -   [ ] 技术选型是否有竞品对比？
    -   [ ] NFRs 是否量化 (e.g., QPS > 1000)?

## 3.2 可行性分析 (Feasibility Study)
-   **标准文档**: `CBS-SSRD-产品及战略可行性分析报告.md`
-   **Intent**: 论证“能不能做”。
-   **Core Model (T-E-L)**:
    1.  **Technical**: 技术可行性 (POC 验证)。
    2.  **Economic**: 经济可行性 (ROI 分析)。
    3.  **Legal**: 合规性 (许可证、数据隐私)。

---

# Part 4: Definition Phase (定义阶段)

## 4.1 产品需求文档 (Product Requirements Document)
-   **标准文档**: `CBS-SSRD-产品需求文档.md`
-   **Intent**: 明确“做什么”和“验收标准”。
-   **Core Model (US-AC)**:
    1.  **User Story**: `As a <Role>, I want <Action>, so that <Benefit>.`
    2.  **Acceptance Criteria (AC)**: Gherkin 语法 (Given/When/Then)。
    3.  **Edge Cases**: 异常流程 (Sad Path) 分析。
-   **Audit Criteria**:
    -   [ ] 每个 Story 都有 AC？
    -   [ ] 包含 Sad Path (如断网、非法输入)？
    -   [ ] 无模糊形容词 (如“美观”)？

## 4.2 市场需求文档 (MRD)
-   **标准文档**: `CBS-SSRD-市场需求文档.md`
-   **Intent**: 分析“为什么做”。
-   **Core Model**: Target Audience, Competitor Analysis, Market Size。

---

# Part 5: Design Phase (设计阶段)

## 5.1 架构设计 (Architecture Design)
-   **标准文档**: `CBS-SSRD-系统架构设计说明书.md`
-   **Intent**: 蓝图绘制。
-   **Core Model (C4)**:
    1.  **System Context**: 系统边界。
    2.  **Containers**: 服务、数据库。
    3.  **Components**: 模块、接口。
    4.  **Code**: 类图 (关键逻辑)。
-   **Audit Criteria**:
    -   [ ] 包含数据流图 (Data Flow)？
    -   [ ] 关键决策有 ADR (Architecture Decision Record)？

## 5.2 接口设计 (API Design)
-   **标准文档**: `CBS-SSRD-接口设计说明书.md`
-   **Intent**: 前后端契约。
-   **Core Model (OpenAPI)**: Path, Method, Request, Response, Error Codes。
-   **Audit Criteria**:
    -   [ ] 包含 Example Value？
    -   [ ] 错误码枚举完整？

## 5.3 风险评估 (Risk Assessment)
-   **标准文档**: `CBS-SSRD-技术风险评估报告.md`
-   **Intent**: 预警。
-   **Core Model (R-P-I-M)**: Risk, Probability, Impact, Mitigation (缓解措施)。

---

# Part 6: Delivery Phase (交付阶段)

## 6.1 测试计划 (Test Plan)
-   **标准文档**: `CBS-SSRD-测试计划书.md`
-   **Intent**: 测什么，怎么测。
-   **Core Model**: Scope, Resources, Schedule, Entry/Exit Criteria。

## 6.2 测试用例 (Test Case)
-   **标准文档**: `CBS-SSRD-测试用例表.md`
-   **Intent**: 执行脚本。
-   **Core Model**: Pre-condition, Steps, Expected Result, Actual Result。

## 6.3 测试验收 (Test Acceptance)
-   **标准文档**: `CBS-SSRD-测试验收报告.md`
-   **Intent**: 发布决策。
-   **Core Model (S-D-C)**:
    1.  **Summary**: 通过率、耗时。
    2.  **Defects**: Bug 统计 (P0/P1 分布)。
    3.  **Conclusion**: GO / NO-GO。
-   **Audit Criteria**:
    -   [ ] 结论明确 (无“可能”)？
    -   [ ] 遗留 Bug 已披露？
