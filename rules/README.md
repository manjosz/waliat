# 规则与基准 (Rules & Baselines)

## 1. 核心目的 (Purpose)
无规矩不成方圆。Rules 目录是 LNS 体系的“立法机构”，定义了所有 Agent 和人类工程师必须遵守的最高标准与行为准则。

## 2. 解决的核心问题 (Problem Solved)
-   **标准不一**: 统一了代码风格、文档规范、评审标准。
-   **执行偏差**: 将模糊的“最佳实践”转化为可执行的 Checklists 和 Validators。
-   **幻觉控制**: 通过 CBS (Core Baseline Standards) 约束 LLM 的输出，减少幻觉。

### 1.1 历史背景 (Background)
随着工程复杂度增加，口头约定和散落的文档无法保证协作的一致性。AI Agent 的加入更要求规则必须显性化、结构化，甚至代码化。

## 3. 适用场景 (When to Use)
1.  **查阅**: 根据领域查阅 `baselines/` 下的 Markdown 文档（Human/LLM 通用）。
    -   `软件工程/`: 包含产品需求 (`产品/`) 与技术标准 (`语言/`)
    -   `协作/`: 流程与协作规范
    -   `大模型规范/`: 智能体与 Prompt 规范
2.  **引用**: Agent 在 System Prompt 中引用相关 Baseline 文档作为行为约束。
3.  **执行**: 使用 `automation/` 下的脚本或 Prompts 进行自动化检查。

## 5. 使用相关示例
-   **Standard**: 阅读 `baselines/软件工程/语言/CBS-TypeScript前端规范.md` 了解代码风格。
-   **Automation**: 运行 `automation/linters/check_python_style.py` 自动检查代码。
-   **Agent**: "You must strictly follow the rules defined in `rules/baselines/软件工程/产品/CBS-SSRD.md`."

## 6. 标准与约束 (Standards & Constraints)

### 6.1 核心原则 (Core Principles)
1.  **SSOT (Single Source of Truth)**: `rules/baselines/` 下的文档是唯一真理来源。任何口头约定或散落在代码中的规则均为无效。
2.  **Code is Law**: 尽可能将规则转化为自动化验证脚本 (`rules/automation/`)。

### 6.2 目录分类体系
-   `baselines/`: **立法层**。LNS 核心基准标准 (Core Baseline Standards)，供 LLM 读取与人类查阅。
-   `automation/`: **执法层**。机器执行的 Validators 和 Prompts。

### 6.3 司法与行政分离原则 (Separation of Judicial and Administrative)
LNS 体系严格区分“规则验证”与“工程运维”：

#### 6.3.1 司法层 (`rules/automation`)
-   **定义**: **Policy as Code (规则即代码)**。
-   **职责**: 特定 `baselines` 的**伴生验证器**。存在纯粹是为了验证某条规则是否被遵守。
-   **生命周期**: 与规则共生。如果规则（法条）被废除，对应的验证脚本也应删除。
-   **示例**: `linters/check_python_style.py` (验证 Python 规范)。

#### 6.3.2 行政/工程层 (`scripts/`)
-   **定义**: **Engineering Automation (工程自动化)**。
-   **职责**: 仓库级**通用运维工具**。关注构建、部署、环境初始化、数据迁移等“动作”，而非“合规性”。
-   **示例**: `build.py` (构建), `deploy.py` (部署), `migrate_data.py` (迁移)。

#### 6.3.3 协作模式
CI/CD 流水线（工程层）通常会**调用**验证脚本（司法层）作为质量卡点（Quality Gate）。

### 6.4 变更流程
-   修改核心规则必须经过 RFC (Request for Comments) 流程（如有）。
-   禁止在未更新 Baseline 文档的情况下直接修改 Automation 脚本。
