---
name: engineering-system-standard
description: LNS (LLM-Native Standards) 体系的底层“操作系统”规范，定义目录结构、命名规范、合规审计标准与自检流程。
license: Apache-2.0
compatibility: LNS v3.0+
compliance: baselines/CBS-大模型产物闭环评审迭代规范.md
metadata:
  version: 1.4
  author: LNS Architect
  status: Published
---

# LNS 体系总纲 (LNS Constitution) v1.4

> **定位**: LNS (LLM-Native Standards) 体系的底层“操作系统”规范与最高宪法。
> **功能**: 定义目录结构、命名规范、合规审计标准与自检流程。
> **强制约束**: 所有 LNS 项目必须以此为工程根基。

---

# 0. 定义与愿景 (Definition & Vision)

## 0.1 什么是 LNS？
**LNS (LLM-Native Standards)** 是一套专为 **大语言模型 (LLM)** 与 **人类工程师** 高效协作而设计的 **工程化标准协议栈**。它作为 **“中间件” (Middleware)**，通过 **结构化上下文** 与 **声明式约束**，消除人类模糊意图与机器精确执行之间的鸿沟。

## 0.2 核心愿景 (Core Vision)
**从模糊的人类意图 (Vague Intent) 到可执行的机器现实 (Executable Reality)。**
让大模型不仅是“超级实习生”，更成为具备判断力与架构思维的“资深合伙人”，实现 **Zero-Shot** 高质量交付。

---

# 1. 结构基准 (Structure Baseline)
> **Intent**: 定义物理存储规范与命名法则。

## 1.1 核心原则 (Core Principles)
1.  **机制与策略分离 (Separation of Mechanism and Policy)**:
    -   **策略 (Policy/What)**: CBS 文档仅定义静态标准、结构与验收模型。
    -   **机制 (Mechanism/How)**: 执行流程、生成指令与审计逻辑由 Skill/Agent 动态接管，严禁硬编码在标准文档中。
2.  **中文优先 (Chinese-First)**:
    -   **强制**: 在不影响工程工具（如 Git, CI/CD）兼容性的前提下，文件内容与命名**必须**使用中文，以降低资深母语者的认知成本。
3.  **技术栈锁定 (Tech Stack Locking)**:
    -   **强制**: LNS 体系下所有层级目录、子模块及工具脚本，若涉及脚本编写，**必须**使用 Python。
    -   **版本约束**: **Python >= 3.14**。所有脚本必须包含版本检查逻辑。
4.  **Kebab-case 风格**:
    -   **强制**: 目录名和文件名使用 **中划线 (-)** 连接。
    -   **LNS 一级目录**: 必须采用 **全小写 (lowercase)** + **Kebab-case** (e.g., `baselines`)。
    -   **特殊例外**: 遵循 `1.3 命名与归档规范` 中定义的特定命名格式（如 `CBS-{中文描述}.md`）。
5.  **单一真理 (Single Source of Truth)**:
    -   严禁重复定义，必须使用引用。
6.  **文件编码**:
    -   **强制**: **UTF-8 without BOM**。严禁使用 GBK 或 UTF-8 with BOM。
7.  **LNS 至上原则 (LNS Supremacy)**:
    -   **强制**: 任何针对本仓库下文档或文件的操作、优化与维护，**必须严格遵守** 本文档 (`README.md`) 中定义的标准、规范与约束。
    -   **记忆点**: `README.md` 是 LNS 体系的最高宪法，具有绝对的解释权与约束力。

## 1.2 标准目录树 (Standard Directory Structure)
仅一级目录强制全英文规范，其他目录推荐 Kebab-case。

```text
LNS/
├── README.md                         # [Core] 体系总纲 (本文档)
├── agents/                           # [Brain] Agent 定义与系统提示词 (Persona)
│   ├── prompt-manager-agent.md
│   └── ...
├── baselines/                        # [Rule] 核心基准与元协议 (Unified Standards)
│   ├── CBS-Agent-Skill.md            # [Meta] Agent-Skill 构建元协议
│   ├── CBS-SSRD.md                   # [Workflow] SSRD 全栈标准
│   └── ...
├── knowledge/                        # [Data] 领域知识库 (Domain Knowledge)
│   ├── C++20-高性能流媒体架构实战/
│   └── ...
├── records/                          # [Memory] 运行记录与审计日志 (Runtime Data)
│   ├── chat/                         # 会话日志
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
| **CBS基线** | `baselines/` | `CBS-{中文描述}.md` | `CBS-C++20编程规范.md` |
| **领域知识** | `knowledge/` | `{中文描述}.md` 或 目录 | `HTTP协议详解.md` |
| **运行记录** | `records/` | `{type}/{date}/...` | `records/chat/2026-02/...` |
| **脚本** | `scripts/` | `snake_case.py` (Python) | `maintain_lns.py` |
| **模板** | `templates/` | `{中文描述}模板.md` | `PRD模板.md` |

## 1.4 目录详细作用说明 (Directory Specifications)

### 1. `agents/` (The Brain)
- **定位**: 存放 Agent 的“人设”定义、System Prompts 和能力边界描述。
- **作用**: 定义“谁”在执行任务。
- **内容**: 包含 Agent 的 Role, Goals, Constraints, Skills 映射。
- **反例**: 不应包含具体的业务代码（应在 `scripts/` 或独立仓库）或临时对话记录。

### 2. `baselines/` (The Rule)
- **定位**: LNS 体系的“法律法规”库，存放 CBS (Core Baseline Standards)。
- **作用**: 定义“什么是正确”。所有 Agent 的行为和输出必须符合此处的标准。
- **分类**:
    - **Meta**: 元协议（如如何构建 Agent）。
    - **Tech**: 技术规范（如 C++ 编程规范）。
    - **Workflow**: 流程规范（如 SSRD 开发流程）。
    - **Audit**: 审计规范（如合规性检查表）。

### 3. `knowledge/` (The Context)
- **定位**: 静态的领域知识库，作为 Agent 的“长期记忆”或参考书。
- **作用**: 提供上下文增强 (RAG)。当 Agent 缺乏特定领域知识时，检索此处内容。
- **内容**: 技术书籍摘要、协议详解、业务背景资料。

### 4. `records/` (The Memory)
- **定位**: 系统的“运行日志”与“审计痕迹”。
- **作用**: 记录人机协作过程、Chat Session、中间产物和审计报告。
- **特点**: 通常由机器自动生成或追加，具备时间戳和不可篡改性（WORM）。
- **子目录**:
    - `chat/`: 对话日志与索引。
    - `audit/`: 合规性审查报告。

### 5. `scripts/` (The Hands)
- **定位**: 维护 LNS 体系自身的自动化工具。
- **作用**: 执行标准检查 (Linting)、文件迁移、索引构建等任务。
- **约束**: 必须使用 Python (>=3.14)，遵循 `baselines/` 中的编码规范。

### 6. `templates/` (The Mold)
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
位于 `baselines/` 的文档必须具备：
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
- 存放位置: `scripts/`
- 语言要求: Python >= 3.14
- 必须实现: `--help` 参数，清晰的文档字符串。

