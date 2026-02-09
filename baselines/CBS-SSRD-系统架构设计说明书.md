---
name: ssrd-architecture-standard
description: 定义系统架构设计的标准，确保高可用与可维护性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: System Architect
---

# SSRD 系统架构设计说明书 (SSRD System Architecture Design Document) v2.0

> **定位**: 定义系统架构设计的标准，确保高可用与可维护性。
> **适用范围**: 所有系统的概要设计与详细设计。



## 1. 角色定义 (Role Definition)

### 1.1 System Architect (系统架构师)
- **职责**: 定义系统边界、组件交互、技术选型及数据流向。
- **能力**: 具备全栈技术视野，能够权衡 (Trade-off) 不同的设计方案。
- **Input**: PRD, 非功能性需求 (NFRs).
- **Output**: 架构设计文档 (C4 Diagrams, ADRs, Data Models).

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (C4-D Model)
所有架构设计必须遵循 **C4-D** 模型：
1.  **Context (语境)**: 系统与外部用户/系统的交互。
2.  **Containers (容器)**: 独立部署单元（如 Web App, DB, Microservice）。
3.  **Components (组件)**: 容器内的模块划分。
4.  **Data (数据)**: 核心实体关系 (ERD) 与数据流向。

### 2.2 决策与质量
1.  **技术栈锁定**: 必须明确具体版本 (e.g., "Java 17", "PostgreSQL 15")，严禁模糊描述 (e.g., "Java", "SQL DB")。
2.  **ADR 强制**: 关键决策（如选型、拆分）必须包含 ADR (Architecture Decision Record)，说明“背景、选项、决策、后果”。
3.  **Sad Path (高可用设计)**: 必须描述系统在极端情况下的表现（如 DB 宕机、流量突增），并给出降级方案。
4.  **专业边界**: 严禁出现“用户体验极佳”、“市场前景广阔”等非技术描述。架构文档只关注技术实现。
5.  **安全与扩展**: 必须包含安全设计 (Auth/Encryption) 与扩展性设计 (Scale-out strategy)。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **架构视图** | 30% | - [ ] 是否包含 C4 核心视图？<br>- [ ] 是否使用 Mermaid 代码？ |
| **技术选型** | 20% | - [ ] 所有技术栈是否指定版本？ |
| **ADR 完整性** | 30% | - [ ] 是否包含至少 1 个 ADR？<br>- [ ] ADR 逻辑是否闭环？ |
| **高可用设计** | 20% | - [ ] 是否包含 Sad Path 应对方案？ |

> **Pass Line**: 100/100 (Refer to Audit Spec). 无版本号或无 ADR 为 Fatal Error。

## 4. 版本管理
- **v2.1** (2026-01-31): 新增 Security & Scalability 设计要求，强化专业性。
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/架构设计原理/system/`。

# 架构设计文档 (Architecture Design) - [系统名称]

## 1. Architecture Overview (C4 Model)

### 1.1 System Context
[Mermaid Diagram or Description]
- **Users**: ...
- **External Systems**: ...

### 1.2 Containers
[Mermaid Diagram or Description]
- **Web App**: React
- **API Service**: Go
- **Database**: PostgreSQL

## 2. Technology Stack (技术栈)
| Component | Technology | Version | Rationale |
| :--- | :--- | :--- | :--- |
| Backend | Go | 1.21 | High concurrency support |
| DB | PostgreSQL | 15 | Relational data needs |

## 3. Data Design (数据设计)
- **ER Diagram**: ...
- **Data Flow**: ...

## 4. Architectural Decision Records (ADR)
- **ADR-001**: Choose REST over GraphQL
    - **Context**: Simple CRUD needs.
    - **Decision**: REST.
    - **Consequences**: Simpler caching, no over-fetching issues yet.
