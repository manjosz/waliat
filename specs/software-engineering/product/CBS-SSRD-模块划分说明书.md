---
name: ssrd-module-breakdown-standard
description: 定义系统内部模块的职责与边界，确保低耦合高内聚。
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 2.0
  author: Software Engineer
---

# SSRD 模块划分说明书 (SSRD Module Breakdown Document) v2.0

> **定位**: 定义系统内部模块的职责与边界，确保低耦合高内聚。
> **适用范围**: 详细设计阶段的模块拆分。



## 1. 角色定义 (Role Definition)

### 1.1 Software Engineer (软件工程师)
- **职责**: 拆解复杂系统为独立模块，定义接口与依赖。
- **能力**: 深刻理解 SOLID 原则，特别是单一职责 (SRP)。
- **Input**: 架构设计文档 (Containers)、业务逻辑。
- **Output**: 模块设计文档 (Module Spec)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (I-O-D Model)
所有模块必须遵循 **I-O-D** 模型：
1.  **Interface (接口)**: 模块对外暴露的 Public API (Methods/Classes)。
2.  **Output/Responsibility (职责)**: 模块的核心功能与产出（One sentence definition）。
3.  **Dependencies (依赖)**: 模块依赖的其他内部模块或外部库。

### 2.2 质量约束
1.  **单一职责 (SRP)**: 每个模块必须只能因为“一个理由”而修改。
2.  **无循环依赖 (Acyclic)**: 严禁 A -> B -> A 或 A -> B -> C -> A 的依赖关系。必须通过依赖倒置 (DIP) 或事件总线解耦。
3.  **Sad Path (模块失效)**: 当依赖的模块失效时，当前模块应如何反应（Throw? Retry? Fallback?）。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **职责清晰度** | 30% | - [ ] 是否能用一句话概括职责？<br>- [ ] 是否符合 SRP？ |
| **接口定义** | 20% | - [ ] 是否明确了 Public 方法？<br>- [ ] 是否定义了交互协议（同步/异步）？ |
| **依赖管理** | 30% | - [ ] 是否列出了所有依赖？<br>- [ ] **Fatal**: 是否存在循环依赖？ |
| **专业性** | 20% | - [ ] 是否定义了数据所有权？<br>- [ ] 是否分离了实现细节？ |
| **失效处理** | 10% | - [ ] 是否定义了 Sad Path？ |

> **Pass Line**: 遵循 [CBS-大模型产物审计]. 发现循环依赖为 Fatal Error。

## 4. 版本管理
- **v2.1** (2026-01-31): 新增专业性与边界控制章节，强化数据所有权与交互协议约束。
- **v2.0** (2026-01-30): 架构升级，符合 本工程标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/类设计原理/implementation/`。

# 模块划分文档 (Module Breakdown) - [系统名称]

## 1. 模块清单 (Module List)
| Module Name | Responsibility (One Liner) | Owner |
| :--- | :--- | :--- |
| AuthModule | Handles user login and token generation | Team A |

## 2. 详细设计 (Detailed Design)

### 2.1 [Module Name]
- **Description**: ...
- **Interfaces (Public API)**:
    - `functionA(param)`: Returns ...
- **Dependencies**:
    - Depends on: [Module X], [Module Y]
- **Internal Logic**:
    - [Brief logic description]

## 3. 依赖关系 (Dependency Graph)
[Mermaid Diagram recommended]
- Module A -> Module B



