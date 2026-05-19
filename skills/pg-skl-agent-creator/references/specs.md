# Agent Specification

**唯一真理源（SSOT）**：本文件是 pg-skl-agent-creator 技能的唯一规范来源，定义 Agent 创建与审计的核心规则。

**跨平台支持**: Windows、Linux、macOS

***

## 1. 核心原则

| 原则          | 说明                                                  |
| ----------- | --------------------------------------------------- |
| **强制记忆管理**  | 必须使用 `.walilns/skills/pg-skl-memory-management` Skill 管理记忆 |
| **质量审计**    | 审计评分 ≥ 85 才算完成                                      |
| **机制与策略分离** | Agent 负责决策，Skill 负责执行                               |
| **安全性**     | 禁止在 Agent 目录存储敏感信息                                  |
| **标准至上**    | 所有决策必须有据可依，遵循 LNS/CBS 标准                            |

***

## 2. 目录结构

### 2.1 标准结构

```text
agents/{agent-identifier}/
├── AGENTS.md                # [必须] Agent 功能描述文件
├── README.md                # [必须] 项目说明文档
├── CHANGELOG.md             # [必须] 版本变更记录
├── {agent-identifier}.md    # [必须] 核心定义文件 (Markdown)
├── memory/                  # [必须] 记忆体存储 - 由 pg-skl-memory-management 维护
├── prompts/                 # [可选] Prompt 片段
├── scripts/                 # [可选] 辅助脚本
├── tests/                   # [可选] 测试用例
├── assets/                  # [可选] 静态资源
└── .meta/                   # [可选] 平台配置
```

### 2.2 目录边界

| 目录/文件                   | 用途        | 允许内容                           | 禁止内容       |
| ----------------------- | --------- | ------------------------------ | ---------- |
| `AGENTS.md`             | 功能描述      | YAML frontmatter + 完整 Agent 定义 | 可执行代码      |
| `README.md`             | 项目说明      | 使用说明、快速入门                      | 可执行代码      |
| `CHANGELOG.md`          | 变更记录      | 版本变更历史                         | 可执行代码      |
| `{agent-identifier}.md` | 核心定义      | 元数据、角色定义、工作流                   | 可执行代码、数据文件 |
| `memory/`               | 记忆体存储     | 由 pg-skl-memory-management 维护的记忆      | 手动编辑       |
| `prompts/`              | Prompt 片段 | Markdown Prompt 片段             | 可执行代码      |
| `scripts/`              | 辅助脚本      | 部署、初始化、测试辅助脚本                  | 核心业务逻辑     |
| `tests/`                | 测试用例      | JSON/YAML 测试用例                 | 可执行代码      |
| `assets/`               | 静态资源      | 图片、架构图                         | 可执行代码、敏感数据 |
| `.meta/`                | 平台配置      | 平台配置文件                         | 业务逻辑       |

***

## 3. 命名规范

| 规则       | 说明                               |
| -------- | -------------------------------- |
| **格式**   | Kebab-case（短横线连接）                |
| **长度**   | 1-63 个字符                         |
| **字符**   | 小写字母、数字、短横线                      |
| **一致性**  | 目录名 = 主文件名（不含扩展名）                |
| **存储位置** | `LNS/agents/{agent-identifier}/` |

***

## 4. 文件内容规范与归并规则

### 4.1 文件职责分工

| 文件 | 职责 | 内容范围 |
|------|------|----------|
| **AGENTS.md** | Agent 核心定义 | 身份、能力、工作流、触发条件、生命周期 |
| **README.md** | 用户使用指南 | 项目介绍、快速开始、使用说明 |
| **CHANGELOG.md** | 版本变更记录 | 版本历史、新增功能、修复内容 |
| **{agent-id}.md** | 核心定义文件 | 同 AGENTS.md（兼容旧版） |

### 4.2 AGENTS.md 规范

**用途**：Agent 的核心定义文件，包含完整的 Agent 身份、能力、工作流定义

**必须包含的章节**：

```markdown
---
name: {agent-identifier}
description: {description} - Use when {触发条件}
---

# {agent-title}

## Profile (个人简介)
- **Author**: {author}
- **Version**: {version}
- **Language**: Chinese/English
- **Description**: {详细描述}

## Context (背景)
### 核心目的 (Purpose)
### 解决的核心问题 (Problem Solved)
### 适用场景 (When to Use)

## Trigger (调用时机)
| 场景 | 触发条件 |

## Goals (核心目标)
1. 目标一
2. 目标二

## Constraints (行为准则)
### 核心原则
### 职责边界 (CAN DO / CANNOT DO)

## Workflow (工作流程)
### 阶段 1: ...
### 阶段 2: ...

## Skills (核心能力)
| 技能 | 说明 |

## Output (交付物)
| 交付物 | 说明 |

## Lifecycle & State (生命周期与状态)
| 状态 | 进入条件 | 退出条件 | 超时处理 |

## References (参考依据)
- [规范链接]
```

**内容归并规则**：
- ✅ 角色定义、工作流、触发条件 → AGENTS.md
- ✅ 技能清单、交付物 → AGENTS.md
- ✅ 生命周期、状态管理 → AGENTS.md
- ✅ 版本历史 → CHANGELOG.md（唯一位置）

**禁止规则**：
- ❌ AGENTS.md 中禁止包含代码块（```python、```bash、```等）
- ❌ AGENTS.md 中禁止包含版本变更信息（Version History 章节）
- ❌ AGENTS.md 中禁止包含任何可执行代码
- ❌ 所有版本变更必须记录在 CHANGELOG.md 中
- ❌ 所有链接必须指向真实存在的文件

**链接验证规则**：
- ✅ 所有 Markdown 链接 `[text](url)` 必须指向存在的文件或有效的 URL
- ✅ 相对路径链接必须相对于 AGENTS.md 文件位置
- ✅ 必须定期验证所有链接的有效性

**章节完整性规则**：
- ✅ 必须包含 Profile、Context、Goals、Constraints、Workflow、Skills 章节
- ✅ 建议包含 Trigger、Output、Lifecycle & State、References 章节
- ✅ 章节标题必须符合规范格式

### 4.3 README.md 规范

**用途**：用户使用指南，帮助用户快速了解和使用 Agent

**必须包含的章节**：

```markdown
# {agent-title}

{description}

## 快速开始

```bash
# 使用方法示例
```

## 使用说明

详细的使用说明和注意事项。

## 参数说明

| 参数 | 类型 | 说明 | 默认值 |

## 示例

### 示例 1: 基础用法

## 相关链接

- [相关文档链接]
```

**内容归并规则**：
- ✅ 项目介绍、快速入门 → README.md
- ✅ 使用说明、参数说明 → README.md
- ✅ 使用示例 → README.md

### 4.4 CHANGELOG.md 规范

**用途**：版本变更记录，遵循 Keep a Changelog 格式

**必须包含的结构**：

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- 新增功能

### Changed
- 变更内容

### Deprecated
- 即将移除的功能

### Removed
- 已移除的功能

### Fixed
- 修复的问题

### Security
- 安全相关更新

## [1.0.0] - YYYY-MM-DD
### Added
- 初始版本
```

**内容归并规则**：
- ✅ 版本历史 → CHANGELOG.md
- ✅ 新增功能 → CHANGELOG.md (Added)
- ✅ 修复内容 → CHANGELOG.md (Fixed)
- ✅ 安全更新 → CHANGELOG.md (Security)

### 4.5 文档归并与删除规则

**保留规则**：
- ✅ AGENTS.md - 必须保留（核心定义）
- ✅ README.md - 必须保留（用户指南）
- ✅ CHANGELOG.md - 必须保留（版本记录）
- ✅ {agent-id}.md - 保留（兼容旧版，作为主定义文件）
- ✅ .meta/ - 保留（平台配置）
- ✅ memory/ - 保留（记忆体存储）

**删除规则**：
- ❌ README.txt - 删除（应使用 README.md）
- ❌ HISTORY.md - 删除（应合并到 CHANGELOG.md）
- ❌ CHANGELOG.txt - 删除（应使用 CHANGELOG.md）
- ❌ VERSION - 删除（版本信息应在 AGENTS.md 中）
- ❌ 重复的规范文档 - 删除（保持 SSOT）

**归并规则**：
- 📥 角色定义 → AGENTS.md（主定义文件）
- 📥 版本历史 → CHANGELOG.md
- 📥 使用说明 → README.md  
- 📥 配置文件 → .meta/

**主文件归并规则**：
- 如果同时存在 `{agent-id}.md` 和 `AGENTS.md`，应将 `{agent-id}.md` 的内容归并到 `AGENTS.md`
- 归并后应删除 `{agent-id}.md`（保留 AGENTS.md 作为唯一主定义文件）
- AGENTS.md 应包含完整的 Agent 定义，包括 Profile、Context、Goals、Constraints、Workflow、Skills 等

### 4.6 必需章节结构（AGENTS.md）

```markdown
---
name: {agent-identifier}
description: {description}
---

# {agent-title}

## Profile (个人简介)
## Context (背景)
## Trigger (调用时机)
## Goals (核心目标)
## Constraints (行为准则)
## Workflow (工作流程)
## Skills (核心能力)
## Output (交付物)
## Lifecycle & State (生命周期与状态)
## References (参考依据)
```

### 4.2 YAML Frontmatter

| 字段            | 类型     | 说明                    |
| ------------- | ------ | --------------------- |
| `name`        | string | Agent 标识符（kebab-case） |
| `description` | string | Agent 功能描述，包含触发条件     |

### 4.3 Profile (个人简介)

| 字段              | 说明                  |
| --------------- | ------------------- |
| **Author**      | 作者信息                |
| **Version**     | 版本号（遵循 SemVer）      |
| **Language**    | 语言（Chinese/English） |
| **Description** | Agent 的详细描述         |

### 4.4 Context (背景)

| 子章节                          | 说明              |
| ---------------------------- | --------------- |
| **核心目的 (Purpose)**           | Agent 的核心目标和背景  |
| **解决的核心问题 (Problem Solved)** | Agent 解决的关键问题列表 |
| **适用场景 (When to Use)**       | Agent 的适用场景列表   |

### 4.5 Trigger (调用时机)

| 字段       | 说明       |
| -------- | -------- |
| **场景**   | 触发场景名称   |
| **触发条件** | 具体触发条件描述 |

### 4.6 Goals (核心目标)

每个目标应包含：

- 目标名称
- 目标描述
- 具体子目标（可选）

### 4.7 OKR（可选）

| 子章节                   | 说明              |
| --------------------- | --------------- |
| **项目愿景 (North Star)** | 项目的北极星目标        |
| **项目定位**              | 不同场景下的形态和说明     |
| **目标用户**              | 用户类型、使用场景、核心需求  |
| **Objectives**        | 目标列表，包含责任人、关键结果 |

### 4.8 Constraints (行为准则)

| 子章节      | 说明                              |
| -------- | ------------------------------- |
| **核心原则** | Agent 的基本原则                     |
| **职责边界** | 允许范围 (CAN DO) 和禁止范围 (CANNOT DO) |
| **领域约束** | 决策权、执行权、调用权的边界                  |

### 4.9 Workflow (工作流程)

使用步骤化描述，每个步骤包含：

- 步骤名称
- 具体操作（可使用代码块或列表）

### 4.10 Skills (核心能力)

| 字段       | 说明   |
| -------- | ---- |
| **技能名称** | 技能标识 |
| **说明**   | 技能描述 |

### 4.11 Output (交付物)

| 字段        | 说明    |
| --------- | ----- |
| **交付物名称** | 交付物标识 |
| **说明**    | 交付物描述 |

### 4.12 Lifecycle & State (生命周期与状态)

| 字段       | 说明       |
| -------- | -------- |
| **状态**   | 状态名称     |
| **进入条件** | 进入此状态的条件 |
| **退出条件** | 退出此状态的条件 |
| **超时处理** | 超时处理策略   |

### 4.13 References (参考依据)

列出相关参考文档的链接。

***

## 5. 边界约束

### 5.1 必须遵守

| 约束   | 说明                                    |
| ---- | ------------------------------------- |
| 跨平台  | 支持 Windows、Linux、macOS                |
| 编码   | UTF-8                                 |
| 路径处理 | 使用 pathlib                            |
| 记忆管理 | 必须引用并使用 pg-skl-memory-management Skill            |
| 记忆体操作 | 创建/审计/修复 Agent 时，必须调用 pg-skl-memory-management 的标准脚本操作记忆体 |
| 版本号  | 遵循 SemVer（如 1.0.0）                    |
| 必需文件 | AGENTS.md、README.md、CHANGELOG.md 必须存在 |

### 5.2 禁止行为

| 禁止项   | 说明                              |
| ----- | ------------------------------- |
| 硬编码路径 | 禁止使用 `/` 或 `\` 硬编码路径分隔符         |
| 敏感信息  | 禁止存储密码、API Key 等敏感信息            |
| 核心逻辑  | 禁止在 Agent 目录存放核心业务逻辑            |
| 数据存储  | 禁止直接创建 data/ 目录或 JSON/YAML 数据文件 |
| 记忆体直接操作 | 禁止在 pg-skl-agent-creator 中直接创建记忆体目录结构，必须通过 pg-skl-memory-management Skill |
| 错误技能引用 | 禁止引用 pg-skl-agents-memory，必须使用 pg-skl-memory-management |

***

## 6. 验证标准

| 验证项                  | 通过标准                                                 | 严重程度    |
| -------------------- | ---------------------------------------------------- | ------- |
| **必需文件**             | AGENTS.md、README.md、CHANGELOG.md 存在                  | Blocker |
| **YAML Frontmatter** | 包含 name 和 description 字段                             | Major   |
| **目录结构**             | 符合标准结构                                               | Blocker |
| **必需章节**             | 包含 Profile、Context、Goals、Constraints、Workflow、Skills | Blocker |
| **代码块检测**           | AGENTS.md 中不包含任何代码块（```python、```bash等）            | Blocker |
| **链接有效性**           | 所有 Markdown 链接指向存在的文件或有效 URL                   | Blocker |
| **Skill 链接**         | 包含有效链接                                               | Major   |
| **主动记忆**             | Workflow 包含记忆步骤                                      | Blocker |
| **元数据完整**            | 包含所有必填字段                                             | Blocker |
| **记忆体检查**            | 引用 pg-skl-memory-management                                 | Blocker |
| **记忆体目录**           | 存在 memory/ 目录及其子目录                                  | Blocker |
| **命名规范**             | 符合 Kebab-case                                        | Major   |
| **质量评分**             | ≥ 85                                                 | Major   |

***

## 7. 审计流程

### 7.1 标准流程

1. **基础合规审计** - 检查目录结构、命名规范、必需文件
2. **结构验证** - 检查目录边界、禁止内容
3. **内容验证** - 检查章节完整性、字段完整性
4. **专业评审** - 根据 Agent 身份匹配专家进行专业分析
5. **测试验证** - 执行自动化测试
6. **生成审计报告** - 包含专家建议

### 7.2 专家评审机制

根据 Agent 的身份和职能，自动匹配专业领域专家进行评审：

| 专家类型 | 适用场景 | 评审重点 |
|----------|----------|----------|
| **战略规划专家** | strategist、director、规划、战略 | 战略愿景、目标管理、资源调度 |
| **开发工程师专家** | developer、engineer、开发、编程 | 技术栈、编码规范、测试策略 |
| **架构师专家** | architect、架构、设计 | 架构原则、技术选型、可扩展性 |
| **测试工程师专家** | tester、QA、测试、质量 | 测试覆盖、自动化测试、缺陷管理 |
| **DevOps 专家** | devops、运维、部署、CI/CD | CI/CD 流水线、容器化、监控告警 |
| **产品经理专家** | product、PM、产品、需求 | 用户画像、需求优先级、产品路线图 |
| **安全专家** | security、安全、保密 | 安全审计、漏洞管理、合规性 |
| **通用专家** | 其他类型 | 文档结构、触发条件、交付物定义 |

### 7.3 专家建议类型

| 类型 | 说明 |
|------|------|
| **enhancement** | 功能增强建议 |
| **correction** | 修正建议 |
| **warning** | 警告提示 |
| **info** | 信息性建议 |

***

## 8. 相关规范

| 规范                                                           | 关系 |
| ------------------------------------------------------------ | -- |
| [pg-skl-memory-management](../../skills/pg-skl-memory-management/SKILL.md) | 依赖 |

***

