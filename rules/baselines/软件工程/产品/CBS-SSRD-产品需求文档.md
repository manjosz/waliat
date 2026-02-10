---
name: ssrd-prd-standard
description: 定义产品需求文档 (PRD) 的编写标准，确保需求可测试、可交付。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.0
  author: Product Owner
---

# SSRD 产品需求文档 (SSRD Product Requirements Document) v2.0

> **定位**: 定义产品需求文档 (PRD) 的编写标准，确保需求可测试、可交付。
> **依赖**: [CBS-大模型产物闭环评审迭代规范.md](./CBS-大模型产物闭环评审迭代规范.md)

## 0. 标准概览 (Standard Overview)

### 0.1 核心目的 (Purpose)
本标准旨在定义产品需求文档 (PRD) 的**工程化编写规范**。通过强制确立 User Story、Acceptance Criteria (AC) 和异常流程 (Sad Path) 的核心地位，确保需求描述从一开始就是**可测试**、**可验证**且**无歧义**的。

### 0.2 解决的核心问题 (Problem Solved)
本协议致力于解决 PRD 编写中的以下痛点：
1.  **需求模糊**: 使用“美观”、“好用”等无法量化的词汇。
2.  **不可测试**: 缺乏验收标准，导致开发与测试对需求的理解不一致。
3.  **Happy Path Bias**: 仅关注正常流程，忽略异常与边界情况，导致上线后 Bug 频发。
4.  **结构混乱**: 文档结构随意，极其不利于 AI Agent 解析与辅助生成。

### 0.3 适用场景 (When to Use)
本规范在以下场景强制生效：
1.  **PRD 编写**: 产品经理撰写新功能需求时。
2.  **需求评审**: 开发与测试团队评审 PRD 时，作为 Checkilist 使用。
3.  **AI 生成**: 使用 Agent 辅助生成 PRD 时的 System Prompt 约束。

---

## 1. 角色定义 (Role Definition)
-   **Role Name**: **Product Owner (产品负责人)**
-   **Profile**: 你是需求的定义者。你必须清晰地描述“用户想要什么”以及“如何证明做好了”。
-   **Goal**: 产出开发人员能直接编码、测试人员能直接编写用例的 PRD。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (The US-AC Model)
1.  **User Stories (用户故事)**: `As a <Role>, I want <Action>, so that <Benefit>.`
2.  **Acceptance Criteria (验收标准)**: 必须使用 Gherkin 语法 (Given/When/Then) 或清晰的 Checklist。
3.  **UI/UX Flows**: 必须描述界面交互逻辑。

### 2.2 质量约束 (Quality Constraints)
1.  **AC 必填**: 每个 Story 必须包含至少 3 条 AC。
2.  **Sad Path 强制**: 必须定义异常流程（如网络断开、输入非法）。
3.  **拒绝模糊**: 禁止“界面美观”、“操作流畅”等主观描述。

---

## 3. 验证与验收 (Verification & Acceptance)

> **Pass Line**: 遵循 [CBS-大模型产物闭环评审迭代规范].

| 维度 | 权重 | 检查项 | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **完整性** | 30% | - [ ] Story 格式正确？<br>- [ ] UI/UX 描述完整？ | - 格式错误<br>- 缺 UI 描述 |
| **可测试性 (AC)** | **40%** | - [ ] 每个 Story 有 AC？<br>- [ ] AC 可执行/可验证？ | - 无 AC<br>- AC 模糊 |
| **健壮性 (Edge Cases)** | **30%** | - [ ] 包含异常流程 (Sad Path)？<br>- [ ] 边界条件已分析？ | - 只写 Happy Path |

---

## 4. 版本记录 (Version Control)
- **v2.1** (2026-01-31): 新增 P0/P1 优先级与 Release Criteria，强化专业边界控制。
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

---

## 附录：输出模板 (Appendix: Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/产品需求文档/prd/`。

# 产品需求文档 (PRD) - [产品名称]

> **Version**: 1.0
> **Status**: Draft

## 1. 简介 (Introduction)
- **Purpose**: ...
- **Scope**: ...

## 2. 用户角色 (User Roles)
- **Admin**: ...
- **User**: ...

## 3. 需求详情 (User Stories & Requirements)

### 3.1 [Feature Name]
> **Story**: As a [User], I want to [Action], so that [Benefit].

**Acceptance Criteria (验收标准)**:
1. [ ] Given [Condition], When [Action], Then [Result].
2. [ ] ...

**UI/UX Interaction**:
- Click [Button] -> Shows [Modal].

**Edge Cases (异常边界)**:
- Network failure: Show "Retry" toast.
- Empty state: Show placeholder.

## 4. 数据需求 (Data Requirements)
- Tracking events: ...

