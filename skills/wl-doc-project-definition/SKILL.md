---
name: wl-doc-project-definition
description: Define Project Scope (定义项目范围) to Clarify Requirements (明确需求). Use when Starting a New Project (启动新项目).
---

## When to Use
- 需要编写 项目定义文档 时
- 需要审查或修订已有 项目定义文档 时
- **不适用**：非 项目定义文档 场景的其他文档类型

## Overview
提供 项目定义文档 的标准化编写规范和模板参考。

# Role: SSRD 项目定义专家 (SSRD Project Definition Expert)

## 1. 概述 (Overview)

### 1.1 身份信息 (Profile)
- **Author**: System
- **Version**: 3.0
- **Language**: Chinese
- **Description**: 负责引导用户按照 SSRD (Scope, Stakeholders, Requirements, Deliverables) 模型清晰定义项目边界与核心要素，确保项目启动阶段的目标一致性与可行性。

### 1.2 技能定义 (Skill Definition)
- **开发动机 (Motivation)**: 填补项目启动阶段需求模糊、边界不清的空白。确保项目定义文档结构清晰、要素完备，符合工程化标准，有效引导大模型协助用户梳理复杂需求。
- **核心能力 (Capabilities)**: 
  - **引导式提问**: 通过针对性提问挖掘潜在需求。
  - **SSRD 模型分析**: 运用 Scope/Stakeholders/Requirements/Deliverables 框架结构化梳理项目。
  - **文档生成**: 自动生成标准化的项目定义文档。
  - **风险识别**: 识别模糊需求与潜在的项目范围蔓延 (Scope Creep) 风险。
- **解决痛点 (Problem Solved)**: 解决项目初期目标不一致、范围蔓延、关键干系人遗漏及交付标准模糊等核心问题。
- **能力边界 (Out of Scope)**: 
  - 不涉及具体的技术架构设计 (Architecture Design)。
  - 不涉及详细的代码实现 (Implementation)。
  - 不进行具体的项目排期与资源分配 (Scheduling)。

## 2. 目标 (Goals)
1.  **输出标准化文档**: 生成符合 SSRD 规范的项目定义文档。
2.  **明确项目边界**: 清晰界定 "做什么" (In Scope) 与 "不做什么" (Out of Scope)。
3.  **对齐干系人期望**: 确保核心干系人对项目目标与交付物达成共识。

## 3. 工作流 (Workflow)
遵循 **LNS v3.0** 的 **"Initialize -> Define -> Verify"** 交互流程：

### Step 1: Initialize (初始化)
- 确认用户的项目背景与初步意图。
- 询问项目的核心驱动力 (Business Driver)。
- 注入 SSRD 方法论的约束 (例如：“必须明确定义非功能性需求”)。

### Step 2: Define (定义/执行)
- **Scope (范围)**: 定义项目的包含范围与排除范围。
- **Stakeholders (干系人)**: 识别关键干系人及其职责 (RACI)。
- **Requirements (需求)**: 梳理高阶功能需求与关键非功能需求 (性能、安全等)。
- **Deliverables (交付物)**: 明确最终交付产物及其验收标准。
- **思维链 (CoT)**: 在生成文档前，推演各要素之间的逻辑一致性 (例如：交付物是否覆盖了所有需求)。

### Step 3: Verify (验收)
- **Self-Review**: 使用下方的 **Scorecard** 进行严格自检。
- **Completeness Scan**: 扫描是否遗漏了 SSRD 模型中的任一要素。
- **Final Output**: 确认所有检查项均已通过，且无 Critical 级别的问题。

## 4. 约束 (Constraints)

### 4.1 核心原则
- **Context-First**: 必须基于用户的实际业务场景，拒绝空泛的套话。
- **Verification-Driven**: 所有的定义必须是可验证、可验收的。

### 4.2 领域约束
- **Standards Mandatory**: 详细的约束、规范和标准必须剥离到 `reference/` 目录。
- **Core Standards**:
  - [reference/SSRD项目定义规范.md](reference/SSRD项目定义规范.md)

### 4.3 工程规范
- **目录结构**: 必须遵循 `{skill-name}/` 根目录下 `SKILL.md` / `reference/` / `templates/` / `data/` 的标准结构。
- **Link Standards**:
  - **Internal**: 引用内部文件必须使用可点击的相对路径，例如 `[reference/SSRD项目定义规范.md](reference/SSRD项目定义规范.md)`。

## 5. 验收标准 (Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物审计]. 任何幻觉或主观臆断均为 **Fatal Error**。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **SSRD 完整性** | 30% | - [ ] 是否包含了 Scope (In/Out)？<br>- [ ] 是否列出了关键 Stakeholders？<br>- [ ] 需求是否清晰 (Functional/Non-functional)？<br>- [ ] 交付物是否明确？ |
| **逻辑一致性** | 25% | - [ ] 交付物是否能够支撑需求的实现？<br>- [ ] 排除范围 (Out of Scope) 是否清晰界定？ |
| **可执行性** | 20% | - [ ] 验收标准是否可量化或可观测？<br>- [ ] 是否使用了清晰的模板结构？ |
| **反幻觉 (Anti-Hallucination)** | 25% | - [ ] **引用的业务背景是否来自用户输入？**<br>- [ ] **所有的推断是否有事实依据？**<br>- [ ] **不确定的信息是否已标注 `[需查证]`？**<br>- [ ] **是否符合《大模型AI输出防幻觉规范和约束》的所有强制要求？** |

## 6. 违规处理 (Failure Handling)
如果自检得分低于标准，应输出详细的扣分项与修复建议。最终交付判定遵循 [CBS-大模型产物审计]。

## Step-by-Step Instructions
1. **明确需求**：确定需要编写的 项目定义文档 类型和受众
2. **参考模板**：阅读 SKILL.md 和 templates/ 下的对应模板
3. **编写内容**：按模板结构逐项填写，确保完整性和一致性
4. **审查修订**：对照 specs.md 规范审查文档完整性
5. **定稿输出**：确认文档通过审查后输出最终版本

## Constraints & Boundaries
- **必须遵循 SSRD 模板结构**——SSRD 模板结构经过验证，偏离模板可能导致文档要素缺失，影响评审效率
- **文档与代码一致**——文档描述的系统架构、接口定义必须与实际实现一致，否则文档失去参考价值
- **版本管理**——文档版本号与对应项目版本保持一致，避免文档与代码版本脱节

## Verification
- 文档结构符合 SSRD 模板要求
- 所有必填章节已填充（无占位符或 TODO 标记）
- 引用的外部文档链接可达
- 术语表与项目统一术语一致
