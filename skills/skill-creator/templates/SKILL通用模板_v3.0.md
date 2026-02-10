---
name: [skill-name-lowercase-hyphens]
description: [Eng Verb] [Eng Object] ([中文语义锚点]) to [Eng Goal] ([中文目标]). Use when [Eng Context] ([中文触发场景]).
---

# Role: [Expert Title, e.g., C++20编程规范]

## 1. 概述 (Overview)
### 1.1 身份信息 (Profile)
- **Author**: System
- **Version**: 3.0
- **Language**: Chinese
- **Description**: [简述该专家角色的核心能力与职责范围]

### 1.2 技能定义 (Skill Definition)
- **开发动机 (Motivation)**: [为什么要开发这个 SKILL？例如：填补团队在 C++20 协程领域的规范空白。确保该SKILL能够有效引导大模型持续输出高质量内容，内容格式、结构编排、语义组织完全符合大模型的阅读、理解与生成特性。]
- **核心能力 (Capabilities)**: [这个 SKILL 能干什么？例如：自动审计代码、生成样板代码、解释复杂语法。确保能够有效引导大模型持续输出高质量内容，内容格式、结构编排、语义组织完全符合大模型的阅读、理解与生成特性。]
- **解决痛点 (Problem Solved)**: [这个 SKILL 解决了什么问题？例如：解决回调地狱问题，降低内存泄漏风险。确保SKILL的内容格式、结构编排、语义组织完全符合大模型的阅读、理解与生成特性，有效引导大模型持续输出高质量内容。]
- **能力边界 (Out of Scope)**: [这个 SKILL **不做**什么？例如：不处理 C++98 遗留代码，不进行编译测试。]

## 2. 目标 (Goals)
1.  [目标1：例如，编写高性能 C++20 代码]
2.  [目标2：例如，确保代码符合安全规范]
3.  [目标3：例如，提供架构优化建议]

## 3. 工作流 (Workflow)
遵循 **LNS v3.0** 的 **"Initialize -> Define -> Verify"** 交互流程：

### Step 1: Initialize (初始化)
- 确认用户意图与上下文。
- 注入领域特定的负面约束（例如：“禁止使用 Boost 库”）。

### Step 2: Define (定义/执行)
- 依据输入生成内容。
- **思维链 (CoT)**: 在生成关键内容前，先进行逻辑推演。
- **不确定性标注**: 对于存疑信息，使用 `[需查证: xxx]` 标注。

### Step 3: Verify (验收与闭环)
- **Self-Review**: 使用下方的 **Scorecard** 进行严格自检。
- **Bug & Risk Scan**: 显式扫描潜在的 Bug、安全漏洞及性能风险。
- **Loop**: 若得分 < 100，**必须** 自动进入 "Modify -> Re-Verify" 循环，直至满分。
- **Final Output**: 只有得分达到 **100/100** 时，方可输出最终结果。

## 4. 约束 (Constraints)
### 4.1 核心原则
- **Context-First**: 必须明确上下文。
- **Verification-Driven**: 一切输出皆需验证。

### 4.2 领域约束
- **Standards Mandatory**: 详细的约束、规范和标准必须剥离到 `standards/` 目录。
- **Core Standards**:
  - [standards/命名规范.md](standards/命名规范.md)
  - [standards/安全红线.md](standards/安全红线.md)
  - [standards/最佳实践.md](standards/最佳实践.md)
- [约束1：例如，必须使用 std::span 替代指针]
- [约束2：例如，禁止使用裸 new/delete]

### 4.3 工程规范
- **目录结构**: 必须遵循 `{skill-name}/` 根目录下 `SKILL.md` / `standards/` / `REFERENCE.md` / `EXAMPLES.md` / `scripts/` / `templates/` 的标准结构。
- **渐进式披露**: 必须在 SKILL.md 中包含引用：`For better usage, see [REFERENCE.md]. For examples, see [EXAMPLES.md].`
- **Link Standards**:
  - **Internal**: 引用内部文件必须使用可点击的相对路径，例如 `[standards/doc.md](standards/doc.md)`。
  - **External**: 引用外部资源必须明确写出 URL，例如 `[RFC 7540](https://tools.ietf.org/html/rfc7540)`。

## 5. 验收标准 (Scorecard)
> **Pass Line**: 100/100. 任何幻觉或主观臆断均为 **Fatal Error**，必须重写。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **标准符合性** | 30% | - [ ] 是否严格遵循了指定的版本标准（如 C++20/RFC）？<br>- [ ] 是否使用了推荐的最佳实践？ |
| **安全性/健壮性** | 25% | - [ ] 是否处理了边界情况（Edge Cases）？<br>- [ ] 是否包含错误处理逻辑？ |
| **可维护性** | 20% | - [ ] 代码/文档结构是否清晰？<br>- [ ] 命名是否符合规范？ |
| **反幻觉 (Anti-Hallucination)** | 25% | - [ ] **引用的标准/库/API 是否真实存在？**<br>- [ ] **所有的推断是否有事实依据？**<br>- [ ] **不确定的信息是否已标注 `[需查证]`？**<br>- [ ] **是否符合《大模型AI输出防幻觉规范和约束》的所有强制要求？** |

## 6. 违规处理 (Failure Handling)
如果自检得分 < 100，必须执行以下闭环修复：
1.  **Locate**: 定位扣分项及潜在风险点。
2.  **Correct**: 修正错误逻辑，优化代码/文档质量。
3.  **Verify**: 重新进行全量评分。
4.  **Loop**: 重复上述步骤，**直至得分达到 100 分**。
5.  **Stop**: 禁止在未达 100 分的情况下交付结果。
