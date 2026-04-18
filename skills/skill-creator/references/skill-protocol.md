---
name: agent-skill-construction-protocol
description: 定义 Agent Skill 全生命周期工程规范，确保零幻觉与可执行性。
license: Apache-2.0
compatibility: LNS v3.0+
version: 3.41
---

# Agent Skill 构建元协议

## Background

本协议解决零幻觉、不可执行、版本混乱和自改进闭环缺失四大问题，建立可执行、可验证、高兼容的标准体系。

## Overview

本协议定义 Agent Skill 的全生命周期工程规范，从目录结构、文档编写到验收审计。

**适用范围**：所有 Skill 创建、修改、审计与升级。适用于 Hermes 自改进生成的 Skill 的规范化治理。

**协议版本说明**：本协议顶部的 `version: 3.37` 是协议自身的版本号，独立于单个 Skill 的 version 字段。Skill 的 version 用于该 Skill 自身的版本管理，本协议的 version 用于协议本身的迭代升级。

---

## 1. Skill 物理结构

### 1.1 标准目录结构

```
skills/{skill-name-kebab-case}/
├── SKILL.md                  # [Required] 核心定义文件
├── CHANGELOG.md              # [Recommended] 复杂或长期维护的 Skill 必须包含
├── scripts/                  # [Optional] Python 可执行脚本
│   ├── main_execute.py
│   ├── helper_query.py
│   └── ...
├── references/               # [Optional] 参考资料、知识
├── assets/                   # [Optional] 模板、JSON、图片等资源
└── evals/                    # [Optional] 评估测试用例
```

### 1.2 目录说明与边界

#### 1. 目录结构总览

为了统一管理和维护 SKILL 相关的标准、规范和背景知识，需要一个结构化的目录体系。这确保了所有规则和约束都有明确的来源和定义，避免信息散落和歧义。

#### 2. 各目录详细说明

##### SKILL.md
- **用途**：Skill 的核心定义文件，是 Skill 的入口点
- **内容要求**：包含 YAML Frontmatter（元数据）和 Markdown 正文（指令内容）
- **允许内容**：元数据、指令内容、核心流程说明
- **禁止内容**：版本号、变更记录、详细历史、过长的详细内容
- **最佳实践**：保持简洁，只包含核心流程和关键信息

##### CHANGELOG.md
- **用途**：记录 Skill 的版本变更历史
- **内容要求**：按版本号倒序排列，包含 Added/Changed/Fixed 等章节
- **允许内容**：版本号、变更描述、发布日期
- **禁止内容**：非版本相关内容、与技能功能无关的信息
- **适用场景**：复杂或长期维护的 Skill 必须包含，简单或一次性 Skill 可省略

##### scripts/
- **用途**：存放可执行脚本，用于实现 Skill 的具体功能
- **内容要求**：仅包含 Python 脚本文件
- **允许内容**：Python (.py) 文件
- **禁止内容**：Shell/Batch/PowerShell 脚本
- **命名规范**：使用 snake_case 命名，如 `main_execute.py`

##### references/
- **用途**：存放参考资料、知识和详细标准
- **内容要求**：包含 Markdown 文档
- **允许内容**：Markdown 文档、技术白皮书、标准文件
- **禁止内容**：可执行代码、动态生成的数据
- **核心能力**：
  - 存储和管理工程标准与规范
  - 提供权威的知识来源 (Single Source of Truth)
  - 定义 SKILL 的操作规则和约束
  - 索引相关的外部文档和资源
- **推荐内容**：
  - REFERENCE.md: 核心引用索引
  - *.md: 具体的规范文档
  - *.pdf: 相关的技术白皮书或标准文件

##### assets/
- **用途**：存放静态资源，如模板、JSON、图片等
- **内容要求**：包含与 Skill 相关的静态资源文件
- **允许内容**：模板、JSON、图片等静态资源
- **禁止内容**：可执行代码、敏感数据
- **最佳实践**：按资源类型组织子目录

##### evals/
- **用途**：存放评估测试用例，用于验证 Skill 的功能
- **内容要求**：包含测试用例和测试数据
- **允许内容**：测试用例、测试数据
- **禁止内容**：业务敏感数据
- **最佳实践**：按测试类型组织测试用例

#### 3. 目录边界表

| 目录 | 用途 | 允许 | 禁止 |
|:---|:---|:---|:---|
| **SKILL.md** | 定义入口 | 元数据、指令内容 | 版本号、变更记录、详细历史 |
| **CHANGELOG.md** | 版本变更记录 | 版本号、变更描述 | 非版本相关内容 |
| **scripts/** | 可执行脚本 | 仅 Python (.py) | Shell/Batch/PowerShell |
| **references/** | 参考知识 | Markdown 文档 | 可执行代码 |
| **assets/** | 静态资源 | 模板、JSON、图片 | 可执行代码、敏感数据 |
| **evals/** | 评估测试用例 | 测试用例、测试数据 | 业务敏感数据 |

### 1.3 命名规范

| 类型 | 规范 | 示例 |
|:---|:---|:---|
| Skill 目录 | kebab-case | `skill-document-audit` |
| SKILL.md name | 与目录一致 | `skill-document-audit` |
| Python 脚本 | snake_case | `main_execute.py` |
| 参考文档 | kebab-case | `audit-standards.md` |
| CHANGELOG.md | 固定文件名 | `CHANGELOG.md` |

---

## 2. SKILL.md 格式

SKILL.md 分为 **YAML Frontmatter** 和 **Markdown 正文** 两大部分。

### 2.1 YAML Frontmatter（必需）

```yaml
---
name: skill-name-kebab-case
description: "当 [场景] 时，执行 [动作]。推荐包含具体触发关键词，便于 Agent 自动匹配"
version: 1.2.0                          # 必需（语义化版本）
author: Hermes Agent / 张三               # 可选
license: Apache-2.0                     # 可选
platforms: [linux, macos, windows]      # 可选

metadata:
  hermes:                               # Hermes 专用扩展，强烈推荐
    tags: [automation, devops, python]
    category: devops
    difficulty: medium                  # 可选：easy / medium / hard
    requires_toolsets: [terminal, file]
    fallback_for_toolsets: [web]
    related_skills: [code-review, git-commit]
---

# Skill 名称（建议与 name 字段一致或更易读）
```

**重要规则**：

- `version` 字段**必须**存在于 Frontmatter 中
- SKILL.md 正文**禁止**写入版本号和变更记录

### 2.2 Markdown 正文结构（推荐模板）

```markdown
# Skill 名称

## When to Use
- 触发条件：用户说 "xxx" 时、任务类型为 xxx 时
- 优先级：优先于/后于其他 Skill

## Overview
一句话说明这个 Skill 的整体目标和价值。

## Step-by-Step Instructions
1. 第一步：做什么 + 为什么 + 注意事项
2. 第二步：...
   - 子步骤
   - 边缘情况处理

## Best Practices
- 推荐做法
- 常见坑点及避免方法

## Examples
### 示例 1：简单场景
**输入**：...
**预期输出**：...

### 示例 2：复杂场景
**输入**：...
**预期输出**：...

## ⚠️ Critical Notes（关键注意事项）
用醒目标记强调必须遵守的关键规则，避免常见错误。

```markdown
## ⚠️ CRITICAL: 关键注意事项
- **禁止 [行为]**：违反后果说明
- **必须 [行为]**：否则会导致...
- **Never [行为]**：绝对禁止，否则...
```

## Follow-Up Mechanism（跟进机制）
对于需要确保完整性的 Skill，定义跟进机制。

```markdown
## Follow-Up Mechanism（关键）
任务完成后，强制执行以下跟进检查：
1. **验证完整性**：检查是否遗漏关键步骤
2. **确认用户意图**：是否满足用户原始需求
3. **必要时追问**：若存在遗漏，立即追问或补充
```

## Script Reference（脚本参考）
如果有 scripts/ 目录，必须包含此章节。

```markdown
## Script Reference

### 核心脚本
| 脚本 | 功能 | 命令 |
|:---|:---|:---|
| `main.py` | 主入口 | `python scripts/run.py main.py` |

**注意**：禁止直接调用脚本，必须通过 `run.py` Wrapper。
```

## Resources (Skill Structure)
定义 Skill 的目录结构，帮助使用者快速定位文件。

```markdown
## Resources (Skill Structure)

**Important directories and files:**

- `scripts/` - All automation scripts (ask_question.py, notebook_manager.py, etc.)
- `data/` - Local storage for authentication and notebook library
- `references/` - Extended documentation:
  - `api_reference.md` - Detailed API documentation for all scripts
  - `troubleshooting.md` - Common issues and solutions
  - `usage_patterns.md` - Best practices and workflow examples
- `.venv/` - Isolated Python environment (auto-created on first run)
- `.gitignore` - Protects sensitive data from being committed
```

**格式规范**：
- 每个顶层目录占一行
- 子目录/文件使用缩进 + `-` 前缀
- 紧随其后用简短英文描述功能
- 无 scripts/ 时可省略，但必须有 `references/`

## Verification
如何判断 Skill 执行成功？（输出检查标准、质量要求）

## Related Resources
- [references/README.md](references/README.md)
- [CHANGELOG.md](CHANGELOG.md)
- 关联 Skill：`skill-xxx`
```

### 2.3 Progressive Disclosure（渐进式披露）

| Level | 内容 | Token 消耗 |
|:---|:---|:---|
| **Level 0** | Skill 列表（name + description + version） | ~50 tokens |
| **Level 1** | 完整 SKILL.md | ~200-1000 tokens |
| **Level 2** | CHANGELOG.md、references/、scripts/ 等细节 | 按需加载 |

### 2.4 version 字段意义

`version` 字段是 Skill 的核心元数据，具有以下五大作用：

#### 1. 版本标识与显示

- **Skill 列表展示**：在 skills_list() 或 Skills Hub 中，显示 `name + description + version`
- **用户快速识别**：让用户和开发者快速知道当前加载的是哪个版本，避免混淆
- **调试友好**：在 TUI（终端界面）和日志中体现版本信息，便于调试

#### 2. 自改进（Self-Improvement）闭环中的版本控制

- **判断是否升级**：当 Agent 发现更好的执行路径时，递增版本（例如 1.0.0 → 1.1.0）
- **防止盲目覆盖**：部分实现会检查版本或标记"locked"技能，防止覆盖用户手动编辑的内容
- **迭代记录**：版本递增代表 Skill 已历经优化迭代，这是"越用越聪明"的关键机制

#### 3. 兼容性与条件加载支持

- **平台特定版本**：某些版本可能只支持特定平台（macOS/Linux/Windows）
- **环境决策**：`requires_toolsets`、`fallback_for_toolsets` 与 version 结合，决定是否加载该 Skill
- **版本过滤**：如果版本过旧或不兼容当前环境，Agent 可以选择不加载或优先加载更高版本

#### 4. Progressive Disclosure（渐进式披露）中的辅助作用

- **Level 0 即可见**：在 Skill 列表中就能看到 version，便于快速决策
- **加载优先级**：`version` 帮助 Agent 判断"这个 Skill 是否值得完整加载"或"是否需要检查更新"
- **按需加载**：避免加载过时的 Skill 版本，节省 token 消耗

#### 5. 与其他系统/社区的互操作性

- **开放标准兼容**：完全兼容 agentskills.io 开放标准（推荐 SemVer）
- **跨框架移植**：Skill 可以在不同 Agent 框架间移植（Hermes、Claude Code、Cursor 等）
- **社区协作标识**：区分"官方版 vs 社区改进版"的重要标识

### 2.5 与 Hermes 自学习集成

Hermes 自改进生成的 Skill 需经过以下验证流程才能符合本协议：

1. **生成**：Hermes 发现更好的执行路径，生成或更新 Skill
2. **版本递增**：更新 `version` 字段（如 1.0.0 → 1.1.0）
3. **写入 CHANGELOG.md**：记录本次变更内容
4. **自检**：确保 SKILL.md 正文无版本号和变更记录
5. **发布**：符合本协议规范的 Skill 即可发布使用

---

## 3. CHANGELOG.md 格式（推荐）

每个复杂或长期维护的 Skill 建议包含 `CHANGELOG.md` 文件。

### 3.1 文件要求

- **复杂或长期维护的 Skill**：必须包含 CHANGELOG.md
- **简单或一次性 Skill**：可以省略，但建议保留以便后续迭代
- **自改进生成的 Skill**：初始可为空或仅含初始版本记录

### 3.2 CHANGELOG.md 结构

```markdown
# Changelog

## [1.2.0] - 2026-04-18
### Added
- 新增对 xxx 的支持

### Changed
- 优化 Step-by-Step 流程

### Fixed
- 修复边缘情况下的空指针问题
```

### 3.3 版本号规范

- 遵循语义化版本（Semantic Versioning）：`主版本.次版本.修订号`
- `主版本`：不兼容的 API 变更
- `次版本`：向后兼容的功能新增
- `修订号`：向后兼容的问题修复

---

## 4. 质量审计标准

### 4.1 三维度检查

| 维度 | 权重 | 检查项 | 致命伤 |
|:---|:---:|:---|:---|
| **A. 幻觉诱发风险** | 40% | 概念/路径显式定义、无模糊词、引用可验证、有边界条件 | 未定义实体、无效引用 |
| **B. 潜在风险 & Bug** | 30% | 逻辑一致、条件明确、无安全隐患、覆盖边缘Case | 逻辑矛盾、安全隐患 |
| **C. LLM 友好度** | 30% | 结论前置、结构化、精确无歧义、简洁高密度 | 大段纯文本、信息散落 |

### 4.2 评分规则

```
总分 = (A × 0.4) + (B × 0.3) + (C × 0.3)
```

| 等级 | 分数 | 处理 |
|:---|:---:|:---|
| **优秀** | 85-100 | 可直接发布 |
| **可接受** | 60-84 | 小修后发布 |
| **需重写** | <60 | 必须重构 |

### 4.3 Skill 特定检查

| 维度 | 权重 | 检查项 |
|:---|:---:|:---|
| **Context Hygiene** | 30% | Frontmatter 格式正确、包含 version、正文无版本号和变更记录 |
| **Directory Structure** | 20% | 命名规范正确、复杂 Skill 包含 CHANGELOG.md |
| **Anti-Hallucination** | 30% | When to Use 明确、相对路径引用 |
| **Code & Verify** | 20% | Python 优先、有 Verification 章节 |

---

## 5. 最佳实践

### 5.1 单一职责
一个 Skill 只解决一类问题，保持专注和内聚。

### 5.2 清晰触发条件
在 "When to Use" 中用具体短语或模式匹配，便于自动触发。

### 5.3 边缘情况处理
包含失败处理和边缘情况，让 Skill 更鲁棒。

### 5.4 自包含 + 可组合
优先引用其他 Skill，而不是重复逻辑。

### 5.5 安全性
不要在 Skill 中硬编码敏感信息，使用 config 或环境变量。

### 5.6 版本管理
- `version` 字段**必须**存在于 SKILL.md Frontmatter 中
- SKILL.md 正文**禁止**包含版本号和变更记录
- 所有版本变更记录在 `CHANGELOG.md` 中（复杂或长期维护的 Skill 必须包含）
- 每次发布新版本时，更新 `CHANGELOG.md`

### 5.7 内容组织
- **核心流程优先**：SKILL.md 应保持简洁，只包含核心流程和关键信息，避免包含过长的详细内容
- **详细标准分离**：必须将以下内容移至 `references/` 目录：
  - 详细的审计标准和评估方法
  - 完整的报告模板
  - 复杂的审计逻辑说明
  - 过长的步骤详解（超过1000字符）
- **目录要求**：对于包含详细内容的技能，`references/` 目录为必需
- **文件命名**：references 中的文件应使用 kebab-case 命名，如 `audit-standards.md`
- **分层加载**：利用 Progressive Disclosure 机制，让 Agent 按需加载详细内容
- **引用规范**：在 SKILL.md 中使用相对路径引用 references 中的详细内容，格式为 `[references/filename.md](references/filename.md)`

---

## 6. 完整 Skill 示例

### 6.1 目录结构

```
skills/skill-document-audit/
├── SKILL.md
├── CHANGELOG.md
├── scripts/
│   └── audit_runner.py
└── references/
    └── audit-checklist.md
```

### 6.2 SKILL.md 示例

```yaml
---
name: skill-document-audit
description: "当需要审计文档质量时，执行系统性内容审计并生成改进建议"
version: 1.0.0
author: Hermes Agent
license: Apache-2.0
platforms: [linux, macos, windows]

metadata:
  hermes:
    tags: [documentation, audit, quality]
    category: content-quality
    difficulty: medium
    requires_toolsets: [filesystem]
    related_skills: [skill-code-review]
---

# skill-document-audit

## When to Use
- 用户说"审计文档"、"检查内容质量"时
- 提交新文档前需要进行质量检查

## Overview
用于审计文档内容可读性、逻辑性、完整性和一致性的技能框架。

## Step-by-Step Instructions
1. 读取目标文档内容
2. 执行三维度检查（可读性、一致性、辅助要素）
3. 生成审计报告

## Best Practices
- 优先检查文档结构和逻辑流
- 对关键结论进行交叉验证
- 审计结果需具体可操作

## Examples
### 示例 1：简单场景
**输入**：用户提交 README.md 进行审计
**预期输出**：包含评分和具体改进建议的审计报告

## Verification
审计报告包含评分（0-100）和具体改进建议列表。

## Related Resources
- [references/audit-checklist.md](references/audit-checklist.md)
- [CHANGELOG.md](CHANGELOG.md)
```

### 6.3 CHANGELOG.md 示例

```markdown
# Changelog

## [1.1.0] - 2026-04-15
### Added
- 新增多媒体检查功能

### Changed
- 优化审计报告模板格式

### Fixed
- 修复大文档解析超时问题

## [1.0.0] - 2026-04-10
### Added
- 初始版本发布
- 三大审计维度：内容可读性、内容一致性、外联技术要素
- 七大检查项：逻辑混乱、篇章结构、内容矛盾、关键遗漏、重复冗余、链接引用、多媒体代码
```
