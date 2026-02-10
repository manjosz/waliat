---
name: agent-definition-protocol
description: 定义 Agent (智能体) 的构建、文档化与平台映射规范。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.3
  author: LNS Architect
---

# Agent 构建与定义规范

---
**定位**: 本文件属于 LNS Meta-Protocols (元协议) 层级，是所有 Agent 定义文件必须遵守的规范。
**目标**: 确保 Agent 角色定义清晰、可被系统识别、可跨平台复用，并消除“角色漂移”。
**适用对象**: 所有创建、修改 Agent 的工程师及 AI Agents。
---

## 1. 规范总纲 (Protocol Overview)

### 1.1 核心定义 (Core Definition)
Agent 是 LNS 体系的决策中枢与执行主体。它是具有特定人格、职责边界和上下文记忆的虚拟角色，通过系统提示词 (System Prompt) 被赋予“生命”。

- **Policy (策略)**: Agent 负责制定策略（要做什么）。
- **Mechanism (机制)**: Agent 调用 Skill (在 `LNS/skills/` 下) 来执行具体操作（怎么做）。

### 1.2 全生命周期覆盖 (Full Lifecycle Coverage)
本规范不仅是静态文档，更是 Agent 全生命周期的操作手册：
- **生成 (Generation)**: 遵循 `Section 3` 协议，LLM 可零样本生成合规 Agent。
- **升级 (Upgrade)**: 依据 `Section 2` 结构，支持增量添加 Skills 和 Memory。
- **纠错 (Correction)**: 对照 `Section 2.2` 反模式，快速定位架构违规。
- **审计 (Audit)**: 执行 `Section 6` 标准，实现 CI/CD 级质量门禁。

### 1.3 解决的核心问题 (Problem Solved)
1.  **角色漂移**: 缺乏明确约束导致 Agent 行为不可控。
2.  **黑盒化**: Prompt 散落在代码中，无法审计和版本管理。
3.  **平台割裂**: 定义文件无法直接映射到 IDE 或 AI 平台的配置界面。
4.  **生命周期缺失**: 缺乏初始化、销毁、状态持久化等工程化定义。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 物理层：存储与命名 (Storage & Naming)
-   **独占目录 (Exclusive Directory)**: 每个 Agent **必须** 独占一个文件夹。
-   **存储位置**: `LNS/agents/{agent-identifier}/`。
-   **命名一致性 (Consistency)**: 文件夹名称 **必须** 与 Agent 定义文件的主文件名（不含扩展名）完全一致。
-   **命名规范**: 必须使用 **Kebab-case** (短横线连接) 的英文或拼音。
-   **文件格式**: Agent 定义文件必须为 Markdown (`.md`) 格式。

### 2.2 标准目录结构 (Standard Directory Structure)
为确保 Agent 轻量化与可维护性，必须严格遵循以下目录结构：

```text
agents/{agent-identifier}/
├── {agent-identifier}.md   # [必须] 核心定义文件 (Markdown)
├── prompts/                # [可选] 拆分的复杂 Prompt 片段 (e.g. system_prompt.md, few_shot.md)
├── tests/                  # [可选] 针对 Prompt 的测试用例 (JSON/YAML)
├── assets/                 # [可选] 静态资源 (图片、架构图等)
└── .meta/                  # [可选] 平台特定的元数据配置 (Hidden)
```

**反模式 (Anti-Patterns) - 严禁出现以下目录**:
- ❌ `scripts/`: 代码脚本必须封装为 Skill。
- ❌ `data/`: 持久化数据必须由 Skill 管理 (如 `SoloPark-AgentMemory` 存放在 Skill 目录下)。
- ❌ `examples/`: 样例应直接写在 Prompt 中或 `tests/` 下。

### 2.3 逻辑层：Markdown 结构 (Markdown Structure)
每个 Agent 定义文件必须包含以下核心章节。

#### 2.3.1 标准模板 (Standard Template)
本模板集成了 **Proactive Memory (主动记忆)** 与 **Lifecycle (生命周期)** 规范。

```markdown
# Role: {{agent-title}}

## Profile (个人简介)
- Author: {{author}}
- Version: 1.0.0
- Language: Chinese
- Description: {{description}}

## Context (背景)
{{context}}

## Goals (核心目标)
1. {{goal_1}}
2. {{goal_2}}

## Constraints (行为准则)
1. {{constraint_1}}
2. {{constraint_2}}

## Workflow (工作流程)
1. **Memory Recall**: 主动读取与当前任务相关的记忆 (key: `{{memory_key}}`)。
2. {{step_1}}
3. {{step_2}}
4. **Memory Storage**: 任务完成后，将关键决策写入记忆。

## Output (交付物)
- Format: {{output_format}} (e.g., Markdown, JSON)
- Destination: {{output_destination}}
- Example:
  ```text
  {{output_example}}
  ```

## Configuration (配置要求)
- Config File: `config.yaml`
- Env Vars:
  - `{{env_var_1}}`: {{env_desc_1}}

## Skills (核心能力)
- [SoloPark-AgentMemory](../skills/SoloPark-AgentMemory/SKILL.md): 记忆管理
- {{skill_name}}: {{skill_description}}

## Lifecycle & State (生命周期与状态)
- **Initialization**: 
  - `on_init`: 必须调用 `SoloPark-AgentMemory` 读取长期记忆，并加载配置 {{config_file}}。
- **State Management**: 
  - Strategy: {{state_strategy}} (e.g., Stateless, Redis, File)
  - Persistence: {{persistence_path}}
- **Resources**: 
  - Max Context Token: {{max_tokens}}
  - Timeout: {{timeout_ms}} ms
- **Observability**:
  - Metrics: `task_success_rate`, `latency_ms`
  - Logging: Structured JSON

## Trigger (调用时机)
- 当 {{trigger_condition}} 时调用。
```

#### 2.3.2 字段填写规范 (Field Specifications)
为了确保 Agent 的工程化质量，必须遵循以下详细规范：

**A. Lifecycle Hooks (生命周期)**
- **Initialization**: 必须定义 `on_init` 行为。
    - **Memory Injection**: 必须在此阶段调用记忆 Skill (e.g. `SoloPark-AgentMemory`) 读取历史上下文。
- **State Persistence**: 必须在 `on_destroy` 阶段将关键决策写入记忆存储。

**B. State & Events (状态与事件)**
- **Stateful**: 若 Agent 需要记忆多轮对话状态，必须声明存储后端 (默认推荐 `SoloPark-AgentMemory`)。
- **Event Subscription**: 必须声明订阅的系统事件 (e.g., `git.commit`, `pipeline.fail`)。

**C. Observability (可观测性)**
- **Metrics**: 必须定义关键指标 (e.g., `task_success_rate`)。
- **Logging**: 必须遵循结构化日志标准。

### 2.4 映射层：元数据标准 (Metadata Mapping Standard)
为确保 Agent 定义文件能被 IDE 或 AI 平台正确解析和加载，必须遵循以下元数据映射规范：

| 平台配置字段 (Platform Field) | LNS Markdown 对应要素 (LNS Mapping) | 规范要求 |
| :--- | :--- | :--- |
| **名称 (Name)** | **文件标题 (Title)** | 对应 Markdown 第一行，如 `# Role: SoloPark 项目总监`。 |
| **英文标识名 (Identifier)** | **目录名 (Directory Name)** | 映射为 Agent 根目录名称。命名规范强制遵循 **2.1 物理层** 定义。 |
| **提示词 (Prompt)** | **正文内容 (Body)** | 包含 `Profile`, `Goals`, `Constraints` 等所有章节，这就是 Agent 的“灵魂”。 |
| **何时调用 (When to call)** | **Trigger / Context** | 优先读取 `## Trigger` 章节，若无则回退到 `## Context`。 |
| **可被调用 (Callable)** | **目录位置** | 只要符合 **2.2 标准目录结构**，即自动具备被调用资格。 |
| **生命周期 (Lifecycle)** | **Lifecycle & State** | [v1.1] 定义 Init/Destroy 钩子及状态存储配置。 |

> **最佳实践**: 在编写 Agent 定义文件时，建议显式包含 `## Trigger (调用时机)` 章节，以便路由系统能精准识别。

---

## 3. 生成协议 (Generation Protocol for LLMs)
当大模型（如你）被要求创建或修改 Agent 时，**必须** 严格遵循以下算法逻辑：

### 3.1 意图解析 (Intent Analysis)
1.  **Extract Role**: 明确 Agent 的核心职责（例如：是“测试者”还是“架构师”？）。
2.  **Identify Trigger**: 确定 Agent 何时被激活（例如：Git Push 时？还是用户主动 @ 时？）。
3.  **Map Skills**: 搜索 `skills/` 目录，找到匹配的能力脚本（禁止幻觉）。

### 3.2 模板填充 (Template Filling)
-   **Step 1**: 复制 `2.3.1` 中的标准模板。
-   **Step 2**: 填充 `Profile` 和 `Context`。
-   **Step 3**: 编写 `Workflow`，确保每一步都是可执行的动作。
-   **Step 4 (Critical)**: 在 `Skills` 章节建立到真实文件的相对链接。
-   **Step 5**: 定义 `Lifecycle`，注入记忆机制。

### 3.3 自检 (Self-Correction)
在输出最终 Markdown 前，执行以下检查：
-   [ ] 目录名是否为 Kebab-case？
-   [ ] 是否包含 `scripts/` 目录？（如果有，**立即删除**并迁移到 Skills）。
-   [ ] Skill 链接是否真实存在？
-   [ ] 是否定义了 `on_init` 和 `on_destroy`？

---

## 4. 记忆标准 (Memory Standard) [新增]
为了赋予 Agent 独立且持久的上下文能力，必须遵循以下记忆标准：

### 4.1 核心原则 (Core Principles)
-   **独立性 (Isolation)**: 每个 Agent 必须拥有独立的记忆存储文件，严禁混用。
-   **同级托管 (Sibling Managed)**: 记忆数据必须托管在与 `agents/` 目录 **同级** 的 `skills/` 目录下。即物理路径关系必须为 `../skills/{SkillName}/data/`（相对于 Agent 目录）。**严禁** 存放在 Agent 内部或随处散落。
-   **可读性 (Readability)**: 存储格式必须为人类可读的 JSON/YAML，便于调试与人工修正。
-   **主动性 (Proactivity)**: Agent 必须在生命周期中**主动**触发记忆读写，而非被动等待。

### 4.2 存储规范 (Storage Specification)
-   **Root Structure**:
    ```text
    ProjectRoot/
    ├── agents/                 # Agent Definitions
    └── skills/                 # [Must be Sibling]
        └── {MemorySkillName}/
            └── data/           # Memory Storage
                └── {agent-id}.json
    ```
-   **File Path**: `skills/{MemorySkillName}/data/{agent-identifier}.json`
-   **Schema Standard**:
    ```json
    {
      "agent": "{agent-identifier}",
      "last_active": "ISO-8601-Timestamp",
      "memory": {
        "key_concept": {
          "value": "content",
          "timestamp": "ISO-8601-Timestamp",
          "access_count": 0
        }
      }
    }
    ```

### 4.3 交互接口 (Interaction Interface)
Agent 必须通过 Skill 提供的标准化 CLI 接口操作记忆：
-   **Write**: `remember <key> <value>`
-   **Read**: `recall <key>`
-   **List**: `list_memories`

### 4.4 主动触发标准 (Proactive Trigger Standard) [Mandatory]
Agent 必须在定义文件中显式声明记忆触发点：
1.  **Lifecycle Trigger**: 在 `## Lifecycle & State` 的 `on_init` 中声明调用 `SoloPark-AgentMemory`。
2.  **Workflow Trigger**: 在 `## Workflow` 的第一步必须是 **Memory Recall**，最后一步建议是 **Memory Storage**。

### 4.5 约束与限制 (Constraints & Limits)
为了防止记忆膨胀影响性能，必须实施以下约束：
-   **Size Limit (容量限制)**: 单个 Agent 的记忆文件大小不得超过 **500KB**。
-   **Item Limit (条目限制)**: 记忆条目 (Key-Value Pairs) 数量建议控制在 **50 个**以内。
-   **Privacy Policy (隐私策略)**:
    -   ❌ **Forbidden**: 严禁明文存储密码、API Key 等敏感信息。
    -   ❌ **Forbidden**: 严禁存储二进制数据 (Base64) 或过长的原始文本。
-   **Eviction Policy (淘汰策略)**: 当达到限制时，Skill 必须支持 LRU (Least Recently Used) 机制自动淘汰旧记忆。

---

## 5. 架构原则 (Architecture Principles)
本规范基于 **机制与策略分离 (Separation of Mechanism and Strategy)** 原则设计。

-   **Agent (Strategy)**: 负责“想” (Decision Making)。仅包含 Markdown 定义。
-   **Skill (Mechanism)**: 负责“做” (Execution)。包含代码脚本 (`scripts/`) 和数据 (`data/`)。
-   **Forbidden**: Agent 直接持有代码脚本是严重的架构违规。

---

## 6. 合规与审计 (Compliance & Enforcement)
为确保规范的严肃性，所有 Agent 定义必须通过自动化审计。

### 6.1 审计工具 (Audit Tool)
- **SSOT**: `audit_agent.py` 是合规性检查的唯一真理来源。
- **执行方式**:
  ```bash
  python skills/agent-creator/scripts/audit_agent.py --target agents/{agent-name}
  ```

### 6.2 验收标准 (Acceptance Criteria)
| 检查项 (Check Item) | 判定规则 (Rule) | 失败后果 (Failure Impact) |
| :--- | :--- | :--- |
| **目录结构** | 必须严格匹配 `2.2` 树状结构 | ❌ **Blocker**: 禁止上线 |
| **瘦身原则** | 目录内无 `scripts/` 等违禁子目录 | ❌ **Blocker**: 禁止上线 |
| **Skill 链接** | `Skills` 章节必须包含有效的 Markdown 相对链接 | ⚠️ **Major**: 警告，建议修复 |
| **主动记忆** | `Workflow` 与 `Lifecycle` 包含 Memory Recall 步骤 | ❌ **Blocker**: 禁止上线 |
| **元数据完整性** | 包含 `Profile`, `Trigger`, `Goals` 等必填章节 | ❌ **Blocker**: 平台无法加载 |
