---
name: agent-skill-construction-protocol
description: 定义 Agent Skill 全生命周期工程规范的元协议，确保零幻觉与可执行性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.22
  author: LNS Maintainer
---

# Agent Skill 构建元协议

---
定位: 本文件属于 LNS Meta-Protocols (元协议) 层级，是所有 Agent Skill 必须遵守的宪法级文件。
目标: 构建零幻觉 (Zero Hallucination)、工程级精确 (Engineering Precision) 的 Agent Skill 体系。
适用对象: 所有尝试创建、修改、执行 Agent Skill 的工程师及 AI Agents。
---


## 0. 标准概览 (Standard Overview)

### 0.1 核心目的 (Purpose)
本协议旨在定义 Agent Skill 的**全生命周期工程规范**，从目录结构、逻辑实现、文档编写到交付验收，建立一套可执行、可验证的标准体系。

### 0.2 解决的核心问题 (Problem Solved)
1.  **碎片化 (Fragmentation)**：解决 Skill 结构随意、目录混乱、命名不统一的问题。
2.  **不可执行 (Non-Executable)**：将模糊的“意图”转化为确定的“流程”和“代码”。
3.  **幻觉 (Hallucination)**：通过结构化上下文和负面约束，最大限度减少模型臆造。
4.  **质量失控 (Quality Control)**：通过强制的**代码预审**和**验收**，确保交付物 100% 可用。
5.  **兼容性 (Compatibility)**：确保符合官方 Agent Skills Specification 标准，实现跨生态互通。

### 0.3 适用场景 (When to Use)
-   **Create**: 创建新的 Skill 时。
-   **Modify**: 修改或优化现有 Skill 时。
-   **Audit**: 审计现有 Skill 时。
-   **Execute**: 执行 Skill 内置流程时。

### 0.4 核心定义：Agent vs Skill (Core Definitions)

在 LNS 体系中，Agent 与 Skill 是"大脑"与"手脚"的关系，两者遵循 **机制与策略分离 (Separation of Mechanism and Policy)** 原则。

| 维度 | Agent (智能体) | Skill (技能) |
| :--- | :--- | :--- |
| **隐喻** | **大脑 (Brain) / 人格 (Persona)** | **手脚 (Hands) / 工具 (Tools)** |
| **关注点** | **WHO (谁)** & **INTENT (意图)** | **WHAT (做什么)** & **HOW (怎么做)** |
| **核心职责** | 负责决策、规划、理解上下文、扮演特定角色。 | 负责具体的执行、计算、数据处理、标准化输出。 |
| **性质** | **策略层 (Policy)**：定义“要解决什么问题”。 | **机制层 (Mechanism)**：定义“如何具体解决问题”。 |
| **输入** | 自然语言 (Natural Language) / 上下文 (Context) | 结构化参数 (Structured Args) / 文件路径 |
| **输出** | 决策 / 计划 / 对话 (Decision/Plan/Conversation) | 工件 (Artifact) / 数据 (Data) / 状态码 |
| **状态** | **Stateful (有状态)**：维护会话历史与记忆。 | **Stateless (无状态)**：幂等执行，不依赖隐式上下文。 |
| **错误处理** | 重规划 / 寻求人类介入 (Re-plan/Ask) | 快速失败 / 抛出异常 (Fail-Fast/Raise) |
| **复用性** | 低 (Context-bound) | 高 (Context-agnostic) |
| **存储位置** | `agents/` | `skills/` |

- **Agent**: 具有特定人格、职责边界和上下文记忆的虚拟角色。它负责理解需求、拆解任务并调用 Skill。
- **Skill**: 可复用的、标准化的能力包。它是 Agent 用来与世界交互、完成具体任务的工具箱。

#### 0.4.1 协作关系 (Mechanism vs. Policy)
LNS 体系遵循 **机制与策略分离 (Separation of Mechanism and Policy)** 原则：

- **策略 (Agent/Docs)**：决定 **要做什么**（例如：“我们需要评审代码质量”）。
- **机制 (Skill)**：决定 **怎么做**（例如：运行 `check_comments.py` 脚本，按 5 段式标准检查注释，输出 Markdown 报告）。

> **总结**：当你需要一个“人”来思考和规划时，你是在定义 **Agent**；当你需要这个“人”具备某种具体的、可重复执行的专业能力（如写代码、查规范）时，你是在为他安装 **Skill**。

---

## 1. 强制质量约束 (Mandatory Quality Constraints)

### 1.1 核心哲学 (Core Philosophy)
遵循 **LNS v3.0** 体系，Skill 的构建必须遵守以下五大原则：
1.  **Context-First (上下文优先)**：一切行为必须先明确 Role 和 Context。
2.  **Deterministic Instructions (指令确定性)**：拒绝模棱两可的形容词，转化为 "Executable Logic"。
3.  **Verification-Driven (验证驱动)**：未经验收不发布，确保输出符合预期。
4.  **In-Place Evolution (原地进化)**：严禁新建 Skill (如 `skill-v2`)，必须在原 SKILL 路径下进行版本迭代。
5.  **Code-First & Iterative Closure (代码优先与迭代)**：
    -   **Priority**: 优先使用 Python 脚本解决问题。
    -   **Review**: 写代码前必须进行 **Pre-Implementation Review**。
    -   **Verify**: 执行 Verification 并输出评分报告。

### 1.2 物理层：目录结构与存储 (Directory Structure)
**Context-First Directory Standard**: 为了最大化上下文效率，LNS 采用 Anthropic 标准目录结构。

```
{skill-name}/
├── SKILL.md          # [核心] Skill 的定义与入口 (Required)
├── scripts/          # [Tools] 可执行代码 (Python/Bash) - "Mechanism"
├── references/       # [Knowledge] 参考文档、标准、指南 - "Policy"
└── assets/           # [Materials] 输出模板、示例文件、静态数据
```

**目录定义**:
-   **scripts/**: 存放 Agent 调用的工具脚本。必须包含 `README.md` 说明用法。
-   **references/**: 存放 Agent 阅读的知识。包括官方标准、RFC、API 文档。
-   **assets/**: 存放 Agent 输出时使用的素材。如 Markdown 模板、JSON 数据、示例文件。

**存储规范**:
-   **Meta-Protocol**: `rules/baselines/`
-   **Skill Source**: `skills/`
-   **Naming**: 目录名优先使用中文，若使用英文必须是 `kebab-case`。

### 1.3 安全层：反幻觉与上下文洁癖 (Anti-Hallucination & Context Hygiene)
遵循 **[CBS-大模型产物闭环评审迭代规范](./CBS-大模型产物闭环评审迭代规范.md)**，并实施 **Context Hygiene** 策略：

1.  **Context Hygiene (上下文洁癖)**:
    -   **No Fluff**: 严禁包含模型不需要的元数据（如 Author, Version, History, Motivation, Profile）。这些信息仅允许出现在 Front Matter 或注释中。
    -   **No Narrative**: 严禁包含 `Purpose` (目的), `Problem Solved` (解决问题), `Background` (背景) 等仅供人类阅读的叙述性章节。
    -   **Concise Description**: `description` 字段必须使用 **"WHEN [Scenario] THEN [Action]"** 格式。
    -   **Self-Correction**: 删除所有“本 Skill 旨在引导大模型...”的自我指涉文本。

2.  **Anti-Hallucination (反幻觉)**:
    -   **Scenario-Based Mapping**: 严禁列举“推荐列表”。必须使用表格明确上下文。
        -   Format: `WHEN <Scenario> THEN REFER TO <Resource>`
    -   **Relative Paths**: 所有文件引用必须使用相对路径 (e.g., `assets/template.md`)。
    -   **Source Verification**: 所有知识必须有明确出处。

### 1.4 技能模式 (Skill Patterns)
LNS 不再强制单一结构，而是提供 4 种标准模式，开发者**应**根据 Skill 功能选择最简结构：

1.  **Workflow-Based (流程型)**:
    -   **适用**: 复杂的闭环任务 (e.g., 审计、代码重构)。
    -   **结构**: `Overview` -> `Workflow/Steps` -> `Checklist`。
2.  **Task-Based (工具型)**:
    -   **适用**: 纯工具集合 (e.g., PDF 处理, Git 操作)。
    -   **结构**: `Overview` -> `Capabilities` -> `Usage Examples`。
3.  **Reference-Based (参考型)**:
    -   **适用**: 标准查询、知识检索 (e.g., 编程规范查询)。
    -   **结构**: `Overview` -> `Index/Topic Map` -> `Query Rules`。
4.  **Composite (混合型)**:
    -   **适用**: 上述模式的组合。

---

## 2. 输出定义 (Output Definition)

### 2.0 元数据规范 (Metadata / Front Matter)
`SKILL.md` 必须包含符合 Agent Skills Specification 的 **YAML Front Matter**。

```yaml
---
name: skill-id-kebab-case        # [Required] ID
description: WHEN <Scenario> THEN <Action>  # [Required] Context-Trigger
disabled: false                  # [Optional] Default: false
---
```
*注：Author, Version, License 等信息如非必要，不应占用 Context Window。*

### 2.1 SKILL.md 结构规范 (Reference Template)
下文为 **标准模板**，所有新建 Skill **必须** 严格基于此结构实例化。

```markdown
# {Skill Title (Chinese)}

## Overview
[TODO: 1-2 sentences explaining what capabilities this Skill enables. NO "This skill aims to..." self-reference. Default Chinese.]

## {Pattern Section} (Choose ONE & Delete others)

### Option 1: Workflow (For complex processes)
**Decision Tree**:
1.  **Step 1**: ...
    -   Action: ...
    -   Script: ...
2.  **Step 2**: ...

### Option 2: Capabilities (For toolsets)
| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **Case A** | Do Something | `scripts/a.py` |
| **Case B** | Do Else | `scripts/b.py` |

### Option 3: Index (For references)
-   [Topic A](references/topic_a.md)
-   [Topic B](references/topic_b.md)

## Constraints
1.  **SSOT**: [Reference to Standard] is the single source of truth.
2.  **Constraint 2**: ...

## Resources
-   **Scripts**: [scripts/README.md](scripts/README.md)
-   **Standards**: [references/README.md](references/README.md)
-   **Templates**: [assets/template.md](assets/template.md)

## Verification
Verify output using [references/common_scorecard.md](references/common_scorecard.md) and [CBS-大模型产物闭环评审迭代规范](../../../rules/baselines/大模型规范/CBS-大模型产物闭环评审迭代规范.md).
```

### 2.2 辅助文件规范 (Auxiliary Files)
-   **scripts/**: Python 脚本库。必须包含 `README.md`。
-   **references/**: 知识库。存放标准、指南。
-   **assets/**: 资源库。存放模板、数据、示例。

---

## 3. 验证与验收 (Verification & Acceptance)

> **Pass Line**: 遵循 [CBS-大模型产物闭环评审迭代规范](./CBS-大模型产物闭环评审迭代规范.md).

| 维度 (Dimension) | 权重 | 检查项 (Checklist) | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **Context Hygiene** | **30%** | - [ ] **No Metadata Fluff** (无废话)<br>- [ ] **No Narrative** (无叙述章节)<br>- [ ] Description 使用 `WHEN...THEN` 格式<br>- [ ] 结构符合 4 种 Patterns 之一 | - 包含 Author/History 等无效信息<br>- 使用僵化的旧模板 |
| **Directory Structure** | **20%** | - [ ] 仅包含 `scripts/`, `references/`, `assets/`<br>- [ ] 命名符合 kebab-case<br>- [ ] 无 `README.md` (合并至 `SKILL.md`) | - 包含 `standards/` 或其他非标目录 |
| **Anti-Hallucination** | **30%** | - [ ] 引用使用**相对路径**<br>- [ ] 使用 Scenario Mapping 表格<br>- [ ] 来源真实有效 | - 绝对路径引用<br>- 模糊推荐 |
| **Code & Verify** | **20%** | - [ ] **Python Priority**<br>- [ ] **Pre-Review** 执行<br>- [ ] 引用通用 Scorecard | - 无代码方案<br>- 未经审查写代码 |

---

## 4. 版本记录 (Version History)
- **v3.22** (2026-02-11): **Template Integration**.
    -   正式合并外部模板文件作为 `2.1 SKILL.md 结构规范` 的参考实现。
    -   强化 "Context Hygiene" 检查项。
- **v3.22** (2026-02-11): **Context Hygiene Update**。
    -   引入 "Context Hygiene" 原则，删除无用元数据。
    -   定义 4 种 Skill Patterns (Workflow, Task, Reference, Composite)。
    -   简化目录结构为 `scripts`, `references`, `assets`。
- **v3.20** (2026-02-10): **核心对比表补全**。
    -   完善 `1.0 核心定义` 表格，新增 输入/输出、状态、错误处理、复用性 等维度。
