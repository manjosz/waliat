# Agent Specification

**唯一真理源（SSOT）**：本文件是 wl-skl-agent-creator 技能的唯一规范来源，定义 Agent 创建与审计的核心规则。

---

## 1. 核心原则

| 原则 | 说明 |
|------|------|
| **强制记忆管理** | 必须使用 wl-skl-memory-management Skill 管理记忆 |
| **质量审计** | 审计评分 100 分才算完成 |
| **机制与策略分离** | Agent 负责决策，Skill 负责执行 |
| **脚本纯调度** | 脚本仅负责目录扫描和文件读写，审计判断由 LLM 完成 |
| **安全性** | 禁止在 Agent 目录存储敏感信息 |
| **SSOT** | 本文件是唯一权威，所有 SKILL.md 的 Resources 必须链接本规范 |

---

## 2. 目录结构

### 2.1 标准结构

**必须**：
```text
agents/{agent-identifier}/
└── SOUL.md                     # 必须：Agent 核心定义文件（SOUL）
```

**按需**：
```text
agents/{agent-identifier}/
├── SOUL.md                     # 必须：Agent 核心定义文件（SOUL）
├── README.md                     # 按需：项目说明文档
├── CHANGELOG.md                  # 按需：版本变更记录
├── memory/                       # 按需：记忆体存储（由 wl-skl-memory-management 维护）
├── prompts/                      # 按需：Prompt 片段
├── scripts/                      # 按需：辅助脚本（仅限部署、初始化等调度操作）
├── tests/                        # 按需：测试用例
├── assets/                       # 按需：静态资源
└── .meta/                        # 按需：平台配置
```

### 2.2 目录边界

| 目录/文件 | 用途 | 允许内容 | 禁止内容 |
|-----------|------|----------|----------|
| `SOUL.md` | 功能描述 | YAML frontmatter + 完整 Agent 定义 | 可执行代码 |
| `README.md` | 项目说明 | 使用说明、快速入门 | 可执行代码 |
| `CHANGELOG.md` | 变更记录 | 版本变更历史 | 可执行代码 |
| `memory/` | 记忆体存储 | 由 wl-skl-memory-management 维护 | 手动编辑 |
| `prompts/` | Prompt 片段 | Markdown Prompt 片段 | 可执行代码 |
| `scripts/` | 辅助脚本 | 部署、初始化等调度脚本 | 核心业务逻辑 |
| `tests/` | 测试用例 | JSON/YAML 测试用例 | 可执行代码 |
| `assets/` | 静态资源 | 图片、架构图 | 可执行代码、敏感数据 |
| `.meta/` | 平台配置 | 平台配置文件 | 业务逻辑 |

### 2.3 禁止目录

| 目录 | 原因 |
|------|------|
| `data/` | 数据应通过 memory/ 或外部 Skill 管理 |

---

## 3. 命名规范

| 规则 | 说明 |
|------|------|
| **格式** | Kebab-case（短横线连接） |
| **长度** | 1-63 个字符 |
| **字符** | 小写字母、数字、短横线 |
| **一致性** | 目录名 = 主文件名（不含扩展名） |

### 3.4 SKILL.md 与 specs.md 内容归属规则

| 判定条件 | 写入位置 | 原因 |
|----------|----------|------|
| 执行时挡路（不读就无法正确执行） | SKILL.md | 执行自包含 |
| 审计时对照（不读不影响执行，但影响合规判断） | specs.md | 渐进式披露 |
| SKILL.md 与 specs.md 定义矛盾 | 以 specs.md 为准 | SSOT |

**冲突解决**：当 SKILL.md 中的约束与 specs.md 矛盾时，以 specs.md 为准。

---

## 4. 文件内容规范

### 4.1 文件职责分工

| 文件 | 职责 | 内容范围 |
|------|------|----------|
| **SOUL.md** | Agent 核心定义 | 身份、能力、工作流、触发条件、生命周期 |
| **README.md** | 用户使用指南 | 项目介绍、快速开始、使用说明 |
| **CHANGELOG.md** | 版本变更记录 | 版本历史、新增功能、修复内容 |

### 4.2 SOUL.md 规范

**用途**：Agent 的核心定义文件，包含完整的 Agent 身份、能力、工作流定义。

**必须包含的章节**：

```markdown
---
name: {agent-identifier}
description: {description}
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
- ✅ 角色定义、工作流、触发条件 → SOUL.md
- ✅ 技能清单、交付物 → SOUL.md
- ✅ 生命周期、状态管理 → SOUL.md
- ✅ 版本历史 → CHANGELOG.md（唯一位置）

**禁止规则**：
- ❌ SOUL.md 中禁止包含代码块
- ❌ SOUL.md 中禁止包含版本变更信息
- ❌ SOUL.md 中禁止包含任何可执行代码
- ❌ 所有版本变更必须记录在 CHANGELOG.md 中
- ❌ 所有链接必须指向真实存在的文件

**章节完整性规则**：
- ✅ 必须包含 Profile、Context、Goals、Constraints、Workflow、Skills 章节
- ✅ 建议包含 Trigger、Output、Lifecycle & State、References 章节

### 4.3 README.md 规范

**用途**：用户使用指南，帮助用户快速了解和使用 Agent。

**必须包含的章节**：

```markdown
# {agent-title}

{description}

## 快速开始

## 使用说明

## 相关链接
```

### 4.4 CHANGELOG.md 规范

**用途**：版本变更记录，遵循 Keep a Changelog 格式。

**必须包含的结构**：

```markdown
# Changelog

## [Unreleased]

### Added
### Changed
### Fixed

## [1.0.0] - YYYY-MM-DD
### Added
- 初始版本
```

### 4.5 文档归并与删除规则

**保留**：SOUL.md、README.md、CHANGELOG.md、memory/、.meta/

**删除**：README.txt、HISTORY.md、CHANGELOG.txt、VERSION、重复规范文档

**归并规则**：
- 📥 角色定义 → SOUL.md（主定义文件）
- 📥 版本历史 → CHANGELOG.md
- 📥 使用说明 → README.md
- 📥 配置文件 → .meta/

**主文件归并**：
- 如同时存在 `{agent-id}.md` 和 `SOUL.md`，应将 `{agent-id}.md` 归并到 `SOUL.md`
- 归并后删除 `{agent-id}.md`，保留 SOUL.md 作为唯一主定义文件

---

## 5. 边界约束

### 5.1 必须遵守

| 约束 | 说明 |
|------|------|
| 编码 | UTF-8 |
| 路径处理 | 使用 pathlib |
| 记忆管理 | 必须引用并使用 wl-skl-memory-management Skill |
| 版本号 | 遵循 SemVer（如 1.0.0） |
| 必需文件 | SOUL.md 必须存在 |

### 5.2 禁止行为

| 禁止项 | 说明 |
|--------|------|
| 硬编码路径 | 禁止使用 `/` 或 `\` 硬编码路径分隔符 |
| 敏感信息 | 禁止存储密码、API Key 等敏感信息 |
| 核心逻辑 | 禁止在 Agent 目录存放核心业务逻辑（应封装为 Skill） |
| data/ 目录 | 禁止创建 data/ 目录 |
| 记忆体直接操作 | 必须通过 wl-skl-memory-management Skill |
| 代码块 | SOUL.md 禁止包含代码块 |

---

## 6. 验证标准

| 验证项 | 通过标准 | 严重程度 |
|--------|----------|----------|
| **必需文件** | SOUL.md 存在 | Blocker |
| **YAML Frontmatter** | 包含 name 和 description 字段 | Major |
| **目录结构** | 符合标准结构，无禁止目录 | Blocker |
| **必需章节** | 包含 Profile、Context、Goals、Constraints、Workflow、Skills | Blocker |
| **代码块检测** | SOUL.md 中不包含任何代码块 | Blocker |
| **链接有效性** | 所有 Markdown 链接指向存在的文件或有效 URL | Blocker |
| **Skill 链接** | 包含 wl-skl-memory-management 有效链接 | Major |
| **主动记忆** | Workflow 包含记忆步骤 | Blocker |
| **命名规范** | 符合 Kebab-case | Major |
| **质量评分** | 100 分 | Major |

---

## 7. 审计流程

### 7.1 标准流程

1. **基础合规审计** - 检查目录结构、命名规范、必需文件
2. **结构验证** - 检查目录边界、禁止内容
3. **内容验证** - 检查章节完整性、字段完整性
4. **专业评审** - 根据 Agent 身份匹配专家进行专业分析
5. **生成审计报告** - 包含专家建议

### 7.2 专家评审机制

根据 Agent 的身份和职能，匹配专业领域专家进行评审：

| 专家类型 | 适用场景 | 评审重点 |
|----------|----------|----------|
| **战略规划专家** | strategist、规划、战略 | 战略愿景、目标管理 |
| **开发工程师专家** | developer、engineer、开发 | 技术栈、编码规范 |
| **架构师专家** | architect、架构、设计 | 架构原则、技术选型 |
| **测试工程师专家** | tester、QA、测试 | 测试覆盖、缺陷管理 |
| **DevOps 专家** | devops、运维、部署 | CI/CD、监控告警 |
| **产品经理专家** | product、PM、产品 | 需求分析、优先级 |
| **安全专家** | security、安全 | 安全审计、合规性 |
| **通用专家** | 其他 | 文档结构、触发条件 |

---

## 8. 相关规范

| 规范 | 关系 |
|------|------|
| wl-skl-memory-management | 依赖（记忆体管理） |
