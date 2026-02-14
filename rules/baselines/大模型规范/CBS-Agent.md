---
name: agent-definition-protocol
description: 定义 Agent (智能体) 的构建、文档化与平台映射规范。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: LNS Architect
---

# Agent 构建与定义规范

**⚠️ 重要变更 (v2.0)**: 
- **记忆存储后端强制使用 PostgreSQL + pgvector**
- **JSON 文件存储已废弃**
- **安装路径规范化为 `{PROJECT_ROOT}/tools/postgresql`**

---
**定位**: 本文件属于 LNS Meta-Protocols (元协议) 层级，是所有 Agent 定义文件必须遵守的规范。
**目标**: 确保 Agent 角色定义清晰、可被系统识别、可跨平台复用，并消除“角色漂移”。
**适用对象**: 所有创建、修改 Agent 的工程师及 AI Agents。
---

## 1. 核心目的 (Purpose)
Agent 是 LNS 体系的决策中枢与执行主体。它是具有特定人格、职责边界和上下文记忆的虚拟角色，通过系统提示词 (System Prompt) 被赋予“生命”。
- **Policy (策略)**: Agent 负责制定策略（要做什么）。
- **Mechanism (机制)**: Agent 调用 Skill (在 `LNS/skills/` 下) 来执行具体操作（怎么做）。

## 2. 解决的核心问题 (Problem Solved)
1.  **角色漂移**: 缺乏明确约束导致 Agent 行为不可控。
2.  **黑盒化**: Prompt 散落在代码中，无法审计和版本管理。
3.  **平台割裂**: 定义文件无法直接映射到 IDE 或 AI 平台的配置界面。
4.  **生命周期缺失**: 缺乏初始化、销毁、状态持久化等工程化定义。

## 3. 适用场景 (When to Use)
-   **生成 (Generation)**: 遵循 `Section 3` 协议，LLM 可零样本生成合规 Agent。
-   **升级 (Upgrade)**: 依据 `Section 2` 结构，支持增量添加 Skills 和 Memory。
-   **纠错 (Correction)**: 对照 `Section 2.2` 反模式，快速定位架构违规。
-   **审计 (Audit)**: 执行 `Section 6` 标准，实现 CI/CD 级质量门禁。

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

#### 2.2.1 目录使用边界（强制）

**⚠️ 强制性要求：每个目录的使用边界必须严格遵守**

| 目录 | 用途 | 允许内容 | 禁止内容 |
|------|------|----------|----------|
| **{agent-identifier}.md** | Agent 定义入口 | 元数据、角色定义、工作流、配置 | 可执行代码、数据文件 |
| **prompts/** | Prompt 片段 | Markdown 格式的 Prompt 片段 | 可执行代码、数据文件 |
| **tests/** | 测试用例 | JSON/YAML 格式的测试用例 | 可执行代码 |
| **assets/** | 静态资源 | 图片、架构图、文档 | 可执行代码、敏感数据 |
| **.meta/** | 元数据配置 | 平台配置文件 | 业务逻辑、可执行代码 |

#### 2.2.2 脚本语言强制规范（强制，v2.0+）

**⚠️ 强制性要求：Agent 目录中禁止包含任何脚本**

**核心原则**：
- Agent 是"定义"，Skill 是"实现"
- Agent 目录中**禁止**包含任何可执行脚本
- 所有脚本必须封装为 Skill，存放在 `skills/` 目录下

**禁止**：
- ❌ `scripts/` 目录（Agent 目录中）
- ❌ Shell 脚本 (.sh)
- ❌ Batch 脚本 (.bat)
- ❌ PowerShell 脚本 (.ps1)
- ❌ Python 脚本 (.py)（Agent 目录中）
- ❌ 任何其他可执行代码

**必须**：
- ✅ Agent 只包含定义文件（Markdown）
- ✅ 所有脚本封装为 Skill
- ✅ 通过 Skill 调用实现功能

**违规处理流程**：
1. 发现 Agent 目录包含脚本时，**立即标记为违规**
2. 将脚本迁移到 `skills/{skill-name}/scripts/`
3. 创建 Skill 定义文件 `skills/{skill-name}/SKILL.md`
4. 在 Agent 定义中引用该 Skill
5. 删除 Agent 目录中的原脚本

**示例**：
```markdown
## Skills
- [skl-task-runner](../../skills/skl-task-runner/SKILL.md): 任务执行 - 原 scripts/ 中的功能迁移至此
```

#### 2.2.3 数据存储规范（强制）

**⚠️ 强制性要求：Agent 禁止自行管理数据**

**禁止**：
- ❌ `data/` 目录（Agent 目录中）
- ❌ JSON/YAML 数据文件（Agent 目录中）
- ❌ 本地文件存储

**必须**：
- ✅ 使用 `skl-agents-memory` Skill 管理持久化数据
- ✅ 数据存储在 PostgreSQL 中
- ✅ 通过 MemoryManager API 访问数据

**反模式 (Anti-Patterns) - 严禁出现以下目录**:
- ❌ `scripts/`: 代码脚本必须封装为 Skill。
- ❌ `data/`: 持久化数据必须由 Skill 管理 (如 `skl-agents-memory` 存放在 Skill 目录下)。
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
- [skl-agents-memory](../../skills/skl-agents-memory/SKILL.md): 记忆管理 - 所有 Agent 必须使用此 Skill 管理记忆
- {{skill_name}}: {{skill_description}}

## Lifecycle & State (生命周期与状态)
- **Initialization**: 
  - `on_init`: 必须调用 `skl-agents-memory` 读取长期记忆，并加载配置 {{config_file}}。
  - **Retry Policy**: 记忆读取失败时，重试3次（指数退避：1s, 2s, 4s），失败后使用空记忆继续
- **State Management**: 
  - Strategy: {{state_strategy}} (e.g., Stateless, File, Redis)
  - **Default Backend**: File-based (本地JSON文件，适用于单机部署)
  - **Failover**: File → Redis → In-Memory (降级策略)
  - Persistence: {{persistence_path}}
  - **Memory Overflow**: 当工作记忆超过 `max_context_token` 80% 时，自动触发压缩或摘要
- **Resources**: 
  - Max Context Token: {{max_tokens}} (默认: 4000)
  - Timeout: {{timeout_ms}} ms (默认: 30000)
  - **Performance SLA**: 
    - 记忆召回延迟: < 100ms (P95)
    - 状态持久化延迟: < 500ms (P95)
- **Observability**:
  - Metrics: `task_success_rate`, `latency_ms`, `memory_usage_bytes`, `token_utilization`
  - Logging: Structured JSON
  - **Health Check**: 每60秒检测一次状态存储连通性

## Trigger (调用时机)
- 当 {{trigger_condition}} 时调用。
```

#### 2.3.2 字段填写规范 (Field Specifications)
为了确保 Agent 的工程化质量，必须遵循以下详细规范：

**A. Lifecycle Hooks (生命周期)**
- **Initialization**: 必须定义 `on_init` 行为。
    - **Memory Injection**: 必须在此阶段调用记忆 Skill (`skl-agents-memory`) 读取历史上下文。
- **State Persistence**: 必须在 `on_destroy` 阶段将关键决策写入记忆存储。

**B. State & Events (状态与事件)**
- **Stateful**: 若 Agent 需要记忆多轮对话状态，必须声明存储后端 (强制使用 `skl-agents-memory`，后端为 PostgreSQL + pgvector)。
- **Event Subscription**: 必须声明订阅的系统事件 (e.g., `git.commit`, `pipeline.fail`)

**C. Error Handling (错误处理)**
- **Error Codes**: 必须定义标准错误码体系
  - `AGENT_INIT_FAILED` (E1001): Agent 初始化失败
  - `MEMORY_READ_ERROR` (E1002): 记忆读取失败
  - `SKILL_NOT_FOUND` (E2001): Skill 未找到
  - `TIMEOUT_ERROR` (E3001): 任务执行超时
- **Fallback Strategy**: 必须定义降级策略
  - 记忆读取失败 → 使用空记忆继续
  - Skill 调用失败 → 记录错误并跳过

**D. Observability (可观测性)**
- **Metrics**: 必须定义关键指标 (e.g., `task_success_rate`)。
- **Logging**: 必须遵循结构化日志标准。

> **详细实现规范**: 错误处理、并发控制、监控指标的详细实现规范参见 [CBS-Agent-Skill.md](./CBS-Agent-Skill.md)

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
1.  **Extract Role**: 明确 Agent 的核心职责（例如：是"测试者"还是"架构师"？）。
2.  **Identify Trigger**: 确定 Agent 何时被激活（例如：Git Push 时？还是用户主动 @ 时？）。
3.  **Map Skills**: 搜索 `skills/` 目录，找到匹配的能力脚本（禁止幻觉）。

### 3.2 目录与记忆体创建规范 (Directory & Memory Creation Standard)

**⚠️ 强制要求：在生成/优化/升级/审计 Agent 时，必须执行以下操作**

#### 3.2.1 目录层级创建（强制）

每个 Agent **必须** 具有以下完整目录结构：

```
agents/{agent-identifier}/
├── {agent-identifier}.md          # [必须] Agent 定义文件
├── prompts/                        # [可选] Prompt 片段
├── tests/                          # [可选] 测试用例
├── assets/                         # [可选] 静态资源
└── .meta/                          # [可选] 元数据配置
```

**创建命令**：
```bash
# 1. 创建 Agent 目录
mkdir -p agents/{agent-identifier}/{prompts,tests,assets,.meta}

# 2. 创建主定义文件（从模板填充）
touch agents/{agent-identifier}/{agent-identifier}.md
```

#### 3.2.2 记忆体检查（强制）

**每个 Agent 必须拥有独立的记忆体**，由 **skl-agents-memory** Skill 统一管理。

**⚠️ 强制规则**:
- 所有 Agent 记忆 **必须** 由 `skl-agents-memory` Skill 管理
- 禁止每个 Agent 自己管理记忆或使用其他记忆 Skill
- **存储后端强制使用 PostgreSQL + pgvector**（v2.0+）
- `skl-agents-memory` 是 wali-lns 项目的标准记忆基础设施

**记忆体检查流程**（必须执行）：

```bash
# 1. 检查 skl-agents-memory Skill 是否存在
if [ ! -d "skills/skl-agents-memory" ]; then
    echo "❌ 错误: skl-agents-memory Skill 不存在，请先创建"
    exit 1
fi

# 2. 检查 Agent 记忆体是否存在
python skills/skl-agents-memory/scripts/init_agent_memory.py \
    --agent-id {agent-identifier} \
    --check-only

if [ $? -ne 0 ]; then
    echo "📝 初始化 Agent '{agent-identifier}' 的记忆体..."
    python skills/skl-agents-memory/scripts/init_agent_memory.py \
        --agent-id {agent-identifier}
fi
```

> **详细规范**: 记忆体存储后端、安装配置、数据库 Schema 等详见 [CBS-Agent-Memory.md](./CBS-Agent-Memory.md)

#### 3.2.3 OS 级权限设置（强制）

```bash
# Agent 目录权限（仅所有者可读写）
chmod 700 agents/{agent-identifier}/

# PostgreSQL 数据目录权限（仅所有者可读写）
chmod 700 tools/postgresql/data/

# 注意：v2.0+ 使用 PostgreSQL，不再使用 JSON 文件权限控制
```

### 3.3 模板填充 (Template Filling)
-   **Step 1**: 复制 `2.3.1` 中的标准模板。
-   **Step 2**: 填充 `Profile` 和 `Context`。
-   **Step 3**: 编写 `Workflow`，确保每一步都是可执行的动作。
-   **Step 4 (Critical)**: 在 `Skills` 章节建立到真实文件的相对链接，**必须包含记忆体 Skill**。
-   **Step 5**: 定义 `Lifecycle`，注入记忆机制，**必须包含记忆体初始化调用**。

### 3.4 自检 (Self-Correction)
在输出最终 Markdown 前，执行以下检查：
-   [ ] 目录名是否为 Kebab-case？
-   [ ] 是否包含 `scripts/` 目录？（如果有，**立即删除**并迁移到 Skills）。
-   [ ] Skill 链接是否真实存在？
-   [ ] 是否定义了 `on_init` 和 `on_destroy`？
-   [ ] **是否已安装 PostgreSQL 在 `tools/postgresql`？**
-   [ ] **环境变量是否已正确设置？**
-   [ ] **PostgreSQL 数据目录权限是否为 700？**
-   [ ] **Agent 记忆表记录在数据库中是否存在？**

---

## 4. 记忆标准 (Memory Standard)

### 4.1 强制使用 skl-agents-memory

**⚠️ 所有 Agent 必须使用 `skl-agents-memory` Skill 管理记忆**

- `skl-agents-memory` 是 wali-lns 项目的标准记忆基础设施
- 禁止每个 Agent 自己管理记忆或使用其他记忆 Skill
- **存储后端强制使用 PostgreSQL + pgvector**（v2.0+）

### 4.2 核心原则

- **统一性**: 所有 Agent 使用同一 Skill 管理记忆
- **独立性**: 每个 Agent 独立的记忆命名空间
- **隔离性**: Agent 间记忆数据严格隔离
- **主动性**: Agent 主动触发记忆读写

### 4.3 使用方式

在 Agent 定义文件中：

```markdown
## Skills
- [skl-agents-memory](../../skills/skl-agents-memory/SKILL.md): 记忆管理

## Workflow
1. **Memory Recall**: 调用 skl-agents-memory 读取相关记忆
2. ...其他步骤...
3. **Memory Storage**: 调用 skl-agents-memory 写入关键决策
```

> **详细规范**: 存储后端配置、数据库 Schema、接口命令等详见 [CBS-Agent-Memory.md](./CBS-Agent-Memory.md)

---

## 7. 架构原则 (Architecture Principles)
本规范基于 **机制与策略分离 (Separation of Mechanism and Strategy)** 原则设计。

-   **Agent (Strategy)**: 负责“想” (Decision Making)。仅包含 Markdown 定义。
-   **Skill (Mechanism)**: 负责“做” (Execution)。包含代码脚本 (`scripts/`) 和数据 (`data/`)。
-   **Forbidden**: Agent 直接持有代码脚本是严重的架构违规。

---

## 8. 合规与审计 (Compliance & Enforcement)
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
| **记忆体检查** | Agent 必须通过 `skl-agents-memory` 初始化检查 | ❌ **Blocker**: 禁止上线 |

> **基础设施检查**: PostgreSQL 安装、环境变量配置等基础设施检查详见 [CBS-Agent-Memory.md](./CBS-Agent-Memory.md)

### 6.3 审计流程 (Audit Workflow)

**完整审计命令**：
```bash
# 1. 基础合规审计
python skills/agent-creator/scripts/audit_agent.py \
    --target agents/{agent-name} \
    --check-structure \
    --check-content

# 2. 记忆体专项审计（强制）
python skills/skl-agents-memory/scripts/init_agent_memory.py \
    --agent-id {agent-name}  # 如果不存在会自动创建

# 3. 综合报告
python skills/agent-creator/scripts/generate_audit_report.py \
    --agent-id {agent-name} \
    --output records/audit_reports/
```

> **详细审计规范**: 记忆体审计的详细流程参见 [CBS-Agent-Memory.md](./CBS-Agent-Memory.md)

---

## 9. 相关规范 (Related Specifications)

| 规范 | 关系 | 说明 |
|------|------|------|
| [CBS-Glossary.md](./CBS-Glossary.md) | 基础参考 | 统一术语定义，阅读本文档前请先阅读 |
| [CBS-Agent-Skill.md](./CBS-Agent-Skill.md) | 依赖 | Agent 通过调用 Skill 执行具体操作 |
| [CBS-Agent-Memory.md](./CBS-Agent-Memory.md) | 依赖 | Agent 使用记忆体实现状态持久化 |
| [CBS-大模型产物审计.md](./CBS-大模型产物审计.md) | 审计 | 合规性检查标准 |

---

## 10. 版本历史 (Version History)

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.0 | 2024-01-15 | 初始版本，定义 Agent 基本结构和规范 |
| v1.1 | 2024-01-20 | 新增 Lifecycle & State 章节，定义 Init/Destroy 钩子 |
| v1.2 | 2024-01-25 | 新增主动记忆规范，要求 Workflow 第一步必须是 Memory Recall |
| v1.3 | 2024-02-01 | 新增版本升级与迁移协议 |
| v1.4 | 2024-02-12 | 新增性能与扩展性章节，定义性能基准和压力测试要求 |
| v1.5 | 2024-02-12 | **强制记忆体规范**：生成/优化/升级/审计时必须创建/检查记忆体，新增 3.2 目录与记忆体创建规范，新增记忆体专项审计要求 |
| v1.6 | 2026-02-12 | **生产级优化**：新增错误处理机制（标准错误码、降级策略）、并发控制（分布式锁、多实例支持）、监控告警体系（P0/P1/P2分级、Dashboard模板） |
| **v2.0** | **2026-02-12** | **破坏性变更**：强制使用 PostgreSQL + pgvector 作为记忆存储后端，废弃 JSON 文件存储，规范化安装路径为 `tools/postgresql/`，新增语义搜索支持 |
