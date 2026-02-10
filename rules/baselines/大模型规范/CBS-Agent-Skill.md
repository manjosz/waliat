---
name: agent-skill-construction-protocol
description: 定义 Agent Skill 全生命周期工程规范的元协议，确保零幻觉与可执行性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.17
  author: LNS Maintainer
---

# Agent Skill 构建元协议 (v3.17)

---
定位: 本文件属于 LNS Meta-Protocols (元协议) 层级，是所有 Agent Skill 必须遵守的宪法级文件。
目标: 构建零幻觉 (Zero Hallucination)、工程级精确 (Engineering Precision) 的 Agent Skill 体系。
适用对象: 所有尝试创建、修改、执行 Agent Skill 的工程师及 AI Agents。
---


## 1. 协议总纲 (Protocol Overview)

### 1.1 核心目的 (Purpose)
本协议旨在定义 Agent Skill 的**全生命周期工程规范**，从目录结构、逻辑实现、文档编写到交付验收，建立一套可执行、可验证的标准体系。

### 1.2 解决的核心问题 (Problem Solved)
1.  **碎片化 (Fragmentation)**：解决 Skill 结构随意、目录混乱、命名不统一的问题。
2.  **不可执行 (Non-Executable)**：将模糊的“意图”转化为确定的“流程”和“代码”。
3.  **幻觉 (Hallucination)**：通过结构化上下文和负面约束，最大限度减少模型臆造。
4.  **质量失控 (Quality Control)**：通过强制的**代码预审**和**闭环验收**，确保交付物 100% 可用。
5.  **兼容性 (Compatibility)**：确保符合官方 Agent Skills Specification 标准，实现跨生态互通。

### 1.3 适用场景 (When to Use)
-   **Create**: 创建新的 Skill 时。
-   **Modify**: 修改或优化现有 Skill 时。
-   **Audit**: 审计现有 Skill 时。
-   **Execute**: 执行 Skill 内置流程时。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心哲学 (Core Philosophy)
遵循 **LNS v3.0** 体系，Skill 的构建必须遵守以下五大原则：
1.  **Context-First (上下文优先)**：一切行为必须先明确 Role 和 Context。
2.  **Deterministic Instructions (指令确定性)**：拒绝模棱两可的形容词，转化为 "Executable Logic"。
3.  **Verification-Driven (验证驱动)**：未经验收不发布，确保输出符合预期。
4.  **In-Place Evolution (原地进化)**：严禁新建 Skill (如 `skill-v2`)，必须在原 SKILL 路径下进行版本迭代。
5.  **Code-First & Iterative Closure (代码优先与闭环迭代)**：
    -   **Priority**: 优先使用 Python 脚本解决问题。
    -   **Review**: 写代码前必须进行 **Pre-Implementation Review**。
    -   **Loop**: 必须执行 **Closed-Loop Iteration** 直到 100 分。

### 2.2 物理层：目录结构与存储 (Directory Structure)
**白名单制 (Whitelist Only)**：为了保持与官方标准的 100% 兼容性，LNS 收敛了目录结构。只允许以下目录存在。
*注：`data/` 和 `templates/` 必须归入 `assets/` 目录。*

```
{skill-name}/
├── SKILL.md          # [核心] Skill 的定义与指南 (Required)
├── references/       # [知识库] 官方标准、RFC (Optional, LNS Standard)
├── scripts/          # [执行部] 可执行代码 (Optional, Official Standard)
└── assets/           # [资源库] 静态资源 (Optional, Official Standard)
    ├── data/         # [数据部] 静态数据/枚举
    ├── templates/    # [约束层] 输出模板
    └── images/       # [图示] 架构图或示例图
```

**存储规范**:
-   **Meta-Protocol**: `LNS/rules/baselines/`
-   **Skill Source**: `LNS/skills/`
-   **Language**: 推荐目录名英文 (e.g., `references/`)，文件名推荐中文 (e.g., `references/参考文档.md`)。

### 2.3 安全层：反幻觉机制 (Anti-Hallucination)
遵循 **[CBS-大模型产物闭环评审迭代规范](./CBS-大模型产物闭环评审迭代规范.md)**，重点检查：
1.  **指令确定性**: 严禁使用“可能”、“尽量”、“视情况”等模糊词。
2.  **上下文强绑**: 引用变量必须使用 `WHEN <Scenario> THEN READ <File>`。
3.  **来源验证**: 所有知识必须有明确的出处引用。
4.  **相对路径**: 所有文件引用必须使用相对路径 (e.g., `assets/data/config.json`)，严禁使用绝对路径。

### 2.4 性能与最佳实践 (Performance & Best Practices)
遵循 **Progressive Disclosure (渐进式披露)** 原则：
-   **Metadata**: 保持精简 (~100 tokens)，便于 Agent 快速扫描。
-   **Instructions**: `SKILL.md` 正文建议控制在 5000 tokens 以内 (约 500 行)。
-   **On-Demand Loading**: 详细的参考文档、模板、数据应放入子目录，仅在需要时通过文件引用加载。

---

## 3. 输出定义 (Output Definition)

### 3.0 元数据规范 (Metadata / Front Matter)
`SKILL.md` 必须包含符合 Agent Skills Specification 的 **YAML Front Matter** 头部。

```yaml
---
name: skill-id-kebab-case        # [必填] 必须与父目录名完全一致！仅限小写字母、数字、连字符 (a-z, 0-9, -)，禁止连续连字符。
description: A brief summary...  # [必填] 简要描述 (推荐中英双语)，建议 < 1024 字符。
license: Apache-2.0              # [可选] 许可证
compatibility: python >= 3.14    # [可选] 环境兼容性
allowed-tools: Bash(git:*) Read  # [可选] 预批准工具列表 (空格分隔)
metadata:
  version: 1.0.0                 # [可选] 语义化版本号
  author: User Name              # [可选] 作者标识
---
```

### 3.1 SKILL.md 五要素 (Five Elements)
`SKILL.md` 正文按以下顺序编写（推荐使用中文标题）：
1.  **协议总纲 (Protocol Overview)**: 包含 **核心目的 (Purpose)**, **解决的核心问题 (Problem Solved)**, **适用场景 (When to Use)** (强制三要素)。
2.  **角色定义 (Role)**: 包含 **Author**, **Version**, **Description** (定义人格锚点，防止漂移)。
3.  **强制约束 (Constraints)**: 包含 **反幻觉 (Anti-Hallucination)**, **无模糊词 (No Vague Terms)**。
4.  **工作流 (Workflow)**: 包含 **一步步指令 (Step-by-Step Instructions/CoT)**。
5.  **定义 (Definition)**: 包含 **输出模板 (Output Template)**。

### 3.2 辅助文件规范 (Auxiliary Files)
-   **references/**: 存放所有参考文档、官方标准、RFC。原 `REFERENCE.md` 内容移动到 `references/README.md`。
-   **scripts/**: Python 脚本库，必须包含 `index.json` 和 `README.md`。
-   **assets/**: 静态资源根目录。
    -   **assets/data/**: 存放静态数据。
    -   **assets/templates/**: 存放所有输出模板、结构化约束文件。
    -   **assets/examples/**: 存放 Few-Shot Examples (原 `examples/` 目录迁移至此)。

---

## 4. 验证与验收 (Verification & Acceptance)

> **Pass Line**: 100/100 (Refer to Audit Spec).

| 维度 (Dimension) | 权重 | 检查项 (Checklist) | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **目录规范性** | **20%** | - [ ] 位于 `LNS/skills/`<br>- [ ] **仅包含 references/scripts/assets**<br>- [ ] **Name 与目录名一致** | - 存在非标一级目录<br>- Name 不匹配目录名 |
| **元数据合规性** | **20%** | - [ ] Frontmatter 结构正确<br>- [ ] Name 符合正则且无连续连字符<br>- [ ] 包含 allowed-tools (如需) | - YAML 格式错误<br>- 字段位置错误 |
| **五要素完整性** | **20%** | - [ ] Role/Constraints/Workflow/Def 齐全<br>- [ ] Description 简练有效 | - 缺要素<br>- 新建技能 |
| **LNS路径引用** | **10%** | - [ ] 引用 `rules/baselines/` 而非旧目录 `baselines` | - 引用旧路径 |
| **反幻觉与性能** | **20%** | - [ ] 引用使用**相对路径**<br>- [ ] Token 消耗合理 (Body < 5000)<br>- [ ] 来源真实有效 | - 绝对路径引用<br>- 内容冗长无拆分 |
| **代码化规范** | **10%** | - [ ] **Python Priority** 已实现<br>- [ ] **Pre-Review** 执行<br>- [ ] **Closed-Loop** 达 100 分 | - 无代码方案<br>- 未经审查写代码<br>- 存在 Bug |
| **专业性与边界** | **10%** | - [ ] **No Decision Logic** (无决策逻辑)<br>- [ ] **Stateless** (无状态)<br>- [ ] **Error Handling** (错误处理明确) | - 包含业务决策<br>- 隐式状态依赖 |

---

## 5. 版本记录 (Version History)
- **v3.17** (2026-01-31): **What/How 分离重构**。
    -   移除执行工作流 (How) 与角色定义。
    -   仅保留静态工程规范 (What)。
- **v3.16** (2026-01-31): **基准合并 (Baseline Merge)**。
    -   合并 `LNS-Agent-Skill-核心基准.md` 的核心价值。