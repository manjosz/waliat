---
name: engineering-system-standard
description: LNS (LLM-Native Standards) 体系的底层“操作系统”规范，定义目录结构、命名规范、合规审计标准与自检流程。
license: Apache-2.0
compatibility: LNS v3.0+
compliance: rules/baselines/大模型规范/CBS-大模型产物闭环评审迭代规范.md
metadata:
  version: 2.2
  author: LNS Architect
  status: Published
---

# LNS 体系总纲 (LNS Constitution) v2.2

> **定位**: LNS (LLM-Native Standards) 体系的底层“操作系统”规范与最高宪法。
> **功能**: 定义目录结构、命名规范、合规审计标准与自检流程。
> **强制约束**: 所有 LNS 项目必须以此为工程根基。

---

# 0. 标准概览 (Standard Overview)

## 0.1 核心目的 (Purpose)
建立一套专为 **大语言模型 (LLM)** 与 **人类工程师** 高效协作的 **工程化标准协议栈 (LNS)**。作为 **“中间件” (Middleware)**，通过 **结构化上下文** 与 **声明式约束**，消除人类模糊意图与机器精确执行之间的鸿沟，实现 **Zero-Shot** 高质量交付。

## 0.2 解决的核心问题 (Problem Solved)
1.  **Ambiguity (模糊意图)**: 人类指令 ("写个脚本") 缺乏边界，导致机器执行偏差。
2.  **Inconsistency (非标执行)**: 缺乏统一目录与命名规范，导致项目熵增。
3.  **Hallucination (幻觉风险)**: 缺乏 SSOT (Single Source of Truth) 约束，导致 AI 臆造事实。
4.  **Inefficiency (协作低效)**: 缺乏 "Agent vs Skill" 的明确分工，导致机制与策略耦合。

## 0.3 适用场景 (When to Use)
- **Project Initialization**: 新项目立项时，构建标准目录树。
- **Development**: 编写代码、文档或定义 Agent/Skill 时。
- **Audit**: 执行 `maintain_lns.py` 进行合规性审查时。
- **Collaboration**: 人机协作或多 Agent 协作时，作为最高仲裁标准。

## 0.4 核心概念定义 (Core Concepts)

### Agent vs Skill

在 LNS 体系中，Agent 与 Skill 是"大脑"与"手脚"的关系，两者遵循 **机制与策略分离 (Separation of Mechanism and Policy)** 原则。

#### 1. 协作关系详解 (Mechanism vs. Policy)

- **策略 (Agent/Docs)**：决定 **要做什么**（例如：“我们需要评审代码质量”）。
- **机制 (Skill)**：决定 **怎么做**（例如：运行 `check_comments.py` 脚本，按 5 段式标准检查注释，输出 Markdown 报告）。

#### 2. 核心对比表 (Core Comparison)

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
| **存储位置** | `LNS/agents/` | `LNS/skills/` |

> **协作总结**：当你需要一个“人”来思考和规划时，你是在定义 **Agent**；当你需要这个“人”具备某种具体的、可重复执行的专业能力（如写代码、查规范）时，你是在为他安装 **Skill**。


---

# 1. 结构基准 (Structure Baseline)
> **Intent**: 定义物理存储规范与命名法则。

## 1.1 核心原则 (Core Principles)
1.  **机制与策略分离 (Separation of Mechanism and Policy)**:
    -   **原则**: 严格遵循 `0.4 核心概念定义` 中的分层原则。
    -   **约束**: 标准文档 (Policy) 仅定义“是什么” (静态标准)；执行逻辑 (Mechanism) 必须封装在 Skill/Agent 中，严禁在文档中硬编码具体脚本或命令。
    -   **解耦原则**: 所有非 SSOT 标准文档仅提供评分与验收标准，**严禁**定义“闭环优化到100分才可交付”或“小于100分禁止交付”的强制性阻断逻辑。该逻辑由 `CBS-大模型产物闭环评审迭代规范` 独占。
2.  **中文优先 (Chinese-First)**:
    -   **强制**: 在不影响工程工具（如 Git, CI/CD）兼容性的前提下，文件内容与命名**必须**使用中文，以降低资深母语者的认知成本。
3.  **技术栈锁定 (Tech Stack Locking)**:
    -   **强制**: LNS 体系下所有层级目录、子模块及工具脚本，若涉及脚本编写，**必须**使用 Python。
    -   **版本约束**: **Python >= 3.14**。所有脚本必须包含版本检查逻辑。
    -   **规则**: 遵循 `rules/baselines/软件工程/语言/CBS-Python编程规范.md`。
4.  **Kebab-case 风格**:
    -   **强制**: 目录名和文件名默认使用 **中划线 (-)** 连接。
    -   **LNS 一级目录**: 必须采用 **全小写 (lowercase)** + **Kebab-case** (e.g., `rules`, `workflows`)。
    -   **例外 (Exceptions)**:
        -   **Python 脚本/模块**: 必须使用 **snake_case** (e.g., `lint_lns_global.py`) 以符合 Python 导入规范。
        -   **特定文档**: 遵循 `1.3 命名与归档规范` 中定义的特定格式（如 `CBS-{Description}.md`）。
        -   **Knowledge Base**: `knowledge/` 目录下允许保留原始文件名（包含空格或非标准字符），但新建文件必须遵循 Kebab-case。
5.  **单一真理 (Single Source of Truth)**:
    -   严禁重复定义，必须使用引用。
6.  **文件编码**:
    -   **强制**: **UTF-8 without BOM**。严禁使用 GBK 或 UTF-8 with BOM。
7.  **LNS 至上原则 (LNS Supremacy)**:
    -   **强制**: 任何针对本仓库下文档或文件的操作、优化与维护，**必须严格遵守** 本文档 (`README.md`) 中定义的标准、规范与约束。
    - **记忆点**: `README.md` 是 LNS 体系的最高宪法，具有绝对的解释权与约束力。
8.  **自描述原则 (Self-Description Principle)**:
    -   **强制**: 所有一级目录（`agents`, `rules`, `workflows`, `swarms`, `skills`, `knowledge`, `records`, `scripts`, `templates`）**必须存在**。
    -   **强制**: 每个一级目录必须包含 `README.md` 文档。
    -   **内容要求**: 该文档必须明确定义该目录的上下文与操作边界，且**必须严格包含**以下六个章节（顺序不可颠倒）：
        1.  **为什么要用这个**
        2.  **产生这个的历史背景**
        3.  **解决了什么问题**
        4.  **怎么使用**
        5.  **使用相关示例**
        6.  **参考标准 (Reference)**
    -   **标准自包含 (Standard Self-Containment)**:
        -   **推荐**: 对于仅适用于该特定目录的管理规范（如 Knowledge 的命名、Records 的保留策略），应直接包含在 README 的 **6. 标准与约束** 章节中，以保持文档的自封闭性。
        -   **例外**: 对于跨目录共用的通用标准（如 Python 编程规范），必须在 `rules/baselines/` 中定义 CBS 文档并引用。

## 1.2 标准目录树 (Standard Directory Structure)
仅一级目录强制全英文规范，其他非标准规范规定的目录及文档优先使用 Kebab-case 风格中文命名。

```text
LNS/
├── README.md                         # [Core] 体系总纲 (本文档)
├── agents/                           # [Brain] Agent 定义与系统提示词 (Persona)
│   ├── prompt-manager-agent.md
│   └── ...
├── rules/                        # [Law] 规则与基准 (Rules & Baselines)
│   ├── baselines/                # [Docs] LNS 核心基准标准 (CBS, Core Baseline Standards)
│   │   ├── 软件工程/             #   软件工程类 (产品, 语言)
│   │   ├── 大模型规范/           #   AI/LLM 类
│   │   └── ...
│   └── automation/               # [Code] 机器执行的守则 (Policy as Code)
│       ├── linters/              #   伴生验证器
│       └── ...
├── workflows/                    # [Line] 标准工作流 (Orchestrated Pipelines)
│   ├── release-flow/             #   发布流程 (Lint -> Test -> Build)
│   └── ...
├── swarms/                       # [Mesh] 智能体蜂群 (Collaborative Organizations)
│   ├── dev-team/                 #   研发交付蜂群
│   └── ...
├── knowledge/                        # [Data] 领域知识库 (Domain Knowledge)
│   ├── C++20-高性能流媒体架构实战/
│   └── ...
├── records/                          # [Memory] 运行记录与审计日志 (Runtime Data)
│   ├── chat/                         # 会话日志
│   └── ...
├── skills/                           # [Tools] 可复用的 Agent 技能库 (Executable Capabilities)
│   ├── git-commit-skill/
│   └── ...
├── scripts/                          # [Auto] 自动化维护脚本 (Maintenance)
│   ├── maintain_lns.py
│   └── ...
└── templates/                        # [Tools] 标准化输出模板 (Scaffolding)
    ├── PRD模板.md
    └── ...
```

## 1.3 命名与归档规范 (Naming & Filing)
| 文件类型 | 归档位置 | 命名规则 | 示例 |
| :--- | :--- | :--- | :--- |
| **总纲** | `LNS/` | `README.md` | `README.md` |
| **Agent定义** | `agents/` | `{agent-name}-agent.md` | `prompt-manager-agent.md` |
| **CBS规则** | `rules/baselines/{领域}/` | `CBS-{中文描述}.md` | `软件工程/语言/CBS-Java编程规范.md` |
| **标准工作流** | `workflows/` | `{flow-name}/` | `release-flow/` |
| **智能体蜂群** | `swarms/` | `{swarm-name}/` | `dev-team/` |
| **领域知识** | `knowledge/` | `{中文描述}.md` 或 目录 | `HTTP协议详解.md` |
| **运行记录** | `records/` | `{type}/{date}/...` | `records/chat/2026-02/...` |
| **技能库** | `skills/` | `{skill-name}/` | `skills/git-commit-skill/` |
| **脚本** | `scripts/` | `snake_case.py` (Python) | `maintain_lns.py` |
| **模板** | `templates/` | `{中文描述}模板.md` | `PRD模板.md` |

## 1.4 目录详细作用说明 (Directory Specifications)

### 1. `agents/` (The Brain)
- **定位**: 存放 Agent 的“人设”定义、System Prompts 和能力边界描述。
- **作用**: 定义“谁”在执行任务。
- **内容**: 包含 Agent 的 Role, Goals, Constraints, Skills 映射。
- **反例**: 不应包含具体的业务代码（应在 `scripts/` 或独立仓库）或临时对话记录。

### 2. `rules/` (The Law)
- **定位**: LNS 体系的“法律法规”库，存放 CBS (Core Baseline Standards) 和机器执行守则。
- **作用**: 定义“什么是正确”。
- **分类**:
    - **human/**: 人类阅读的 Markdown 标准 (SSOT)。
    - **machine/**: 机器执行的 Validators (Lint Rules) 和 Evaluators (Judge Prompts)。

### 3. `workflows/` (The Line)
- **定位**: 确定性的标准作业流程 (SOP)。
- **作用**: 定义刚性的步骤序列 (Step-by-Step)，如发布流程、代码评审流程。
- **特点**: 强编排 (Orchestration)、有向无环图 (DAG)。

### 4. `swarms/` (The Mesh)
- **定位**: 动态的智能体协作组织 (Collaborative Organizations)。
- **作用**: 定义 Agent 之间的协作架构与路由逻辑 (Router)。
- **特点**: 去中心化、任务交接 (Handoffs)、涌现 (Emergent)。

### 5. `knowledge/` (The Context)
- **定位**: 静态的领域知识库，作为 Agent 的“长期记忆”或参考书。
- **作用**: 提供上下文增强 (RAG)。当 Agent 缺乏特定领域知识时，检索此处内容。
- **内容**: 技术书籍摘要、协议详解、业务背景资料。

### 6. `records/` (The Memory)
- **定位**: 系统的“运行日志”与“审计痕迹”。
- **作用**: 记录人机协作过程、Chat Session、中间产物和 审计报告。
- **特点**: 通常由机器自动生成或追加，具备时间戳和不可篡改性（WORM）。
- **子目录**:
    - `chat/`: 对话日志与索引。
    - `audit/`: 合规性审查报告。

### 7. `skills/` (The Tools)
- **定位**: 可复用的 Agent 技能库 (Executable Capabilities)。
- **作用**: 封装特定的任务处理逻辑，供 Agent 调用。
- **结构**: 每个 Skill 为独立目录，包含定义 (`SKILL.md`)、代码 (`scripts/`) 和资源 (`assets/`)。
- **规范**: 严格遵循 `rules/baselines/大模型规范/CBS-Agent-Skill.md`。

### 8. `scripts/` (The Hands)
- **定位**: 维护 LNS 体系自身的自动化工具。
- **作用**: 执行标准检查 (Linting)、文件迁移、索引构建等任务。
- **约束**: 严格遵循 `1.1 核心原则` 中的技术栈锁定与命名规范。

### 9. `templates/` (The Mold)
- **定位**: 标准化的输出模具。
- **作用**: 确保 Agent 输出的文档结构统一、要素齐全。
- **用法**: Agent 在生成特定文档（如 PRD）前，必须读取并遵循对应模板。

---

# 2. 审计基准 (Audit Baseline)
> **Intent**: 定义“合规”的最高标准 (Meta-Protocol)。

## 2.1 核心哲学 (Core Philosophy)
**What-Only Principle**: 标准文档应仅关注“是什么”。
1.  **高内聚**: 标准不依赖具体 Agent 实现，仅允许 CBS 间互相引用。
2.  **通用性**: 建立人机通用的工程规范，消除 AI 专用术语。
3.  **纯净度**: 严禁包含冗余的“系统指令”或 CoT 引导。

## 2.2 强制约束 (Mandatory Constraints)
1.  **反幻觉 (Anti-Hallucination)**: 所有断言必须有出处，严禁臆造。
2.  **拒绝模糊 (No Ambiguity)**: 禁止 "适当"、"灵活" 等词，必须量化。
3.  **关键要素 (Mandatory Elements)**: 必须包含 `Purpose`, `Problem Solved`, `When to Use`。
4.  **100分原则 (100-Point Rule)**: 任何 Fatal Error (如死链、伪造数据) = 0分。

## 2.3 文档能力标准 (Document Capability Standards)
位于 `rules/baselines/` 的文档必须具备：
1.  **结构化定义**: 清晰的模型定义与结构模板。
2.  **审计与修复能力**: 定义“验收标准 (Scorecard)”和“违规案例”。
3.  **认知可读性**: 结构扁平，低认知负荷。

---

# 3. 验收基准 (Acceptance Baseline)
> **Intent**: 具体的评分卡 (Scorecard)。

| 维度 | 权重 | 检查项 (Checklist) | 致命伤 |
| :--- | :--- | :--- | :--- |
| **结构合规** | 30% | - [ ] 目录/命名符合 Part 1<br>- [ ] 编码为 UTF-8 without BOM | - 目录混乱<br>- 命名含下划线<br>- 使用 GBK |
| **内容真实** | 40% | - [ ] 无幻觉 (有出处)<br>- [ ] 引用有效 (无死链) | - 伪造数据<br>- 引用无效 |
| **逻辑闭环** | 30% | - [ ] 无模糊词<br>- [ ] 具备 Prompt/Scorecard 能力 | - 逻辑断裂<br>- 无法执行 |

---

# 4. 维护与自动化 (Maintenance & Automation)
> **Intent**: 标准的自我维护机制。

## 4.1 自动化原则
所有重复性维护工作（如重命名、格式检查、索引构建）必须通过脚本自动化，严禁依赖人工操作。

## 4.2 脚本规范
- **必须实现**: `--help` 参数，清晰的文档字符串。
- **编码规范**: 遵循 `rules/baselines/` 中的 Python 编程规范（如有）。

---

# 5. 版本管理 (Version Control)
- **v2.2**: 重构 Section 0，对齐 `CBS-大模型产物闭环评审迭代规范` (v3.2)，引入 Purpose/Problem/When 三要素，明确 Agent vs Skill 核心定义。
- **v2.1**: 定义 Agent vs Skill 协作关系与核心对比表。
- **v2.0**: 确立 LNS 体系总纲，定义目录结构与核心原则。

