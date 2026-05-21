# Skill Specification

**唯一真理源（SSOT）**：本文件是组织内所有 Skill 的唯一规范来源。任何脚本实现、审计规则、治理流程都必须严格基于本文档的文字描述。先有规范，后有实现。

本规范基于 Agent Skills 开放规范（agentskills.io/specification），并增加组织级强制隔离、闭环治理与高质量控制要求，以及专业领域专家身份分析机制。

***

## 1. 目的与原则

### 1.1 第一性原理

所有 Skill 必须先有完整、清晰的文字规范和约束，才能开发对应的可执行脚本。规范是"本"，脚本是"末"。

### 1.2 核心目标

- 确保每个 Skill 100% 符合本规范。
- 通过强制闭环验证和全量测试达到满分质量（100/100）。
- **实现专业领域专家分析**：根据 Skill 领域自动切换到对应专家身份进行深度分析。
- 实现可移植性、可维护性和行为可控性。

### 1.3 核心原则

- **SSOT**：本文件是唯一权威，所有 SKILL.md 的 Resources 部分必须链接本规范。
- **Progressive Disclosure**：SKILL.md 保持极度精炼（推荐 <150 行，最多不超过 500 行），所有长内容必须移至 references/ 目录。
- **闭环强制**：任何创建、审计、修复、升级、批量操作后，必须执行闭环验证，未达 100 分禁止视为完成，必须持续迭代直到通过。
- **全量测试强制**：每次操作后必须验证所有相关脚本可正常执行（退出码为 0）。
- **目录强制**：必须目录必须存在，结构必须符合规范。
- **专家身份强制**：审计时必须根据 Skill 领域自动切换到对应专业领域专家身份进行分析。

***

## 2. 自我进化机制

### 2.1 进化触发条件

当满足以下条件时，触发自我进化：
- 审计过程中发现系统性问题或重复出现的错误
- 用户反馈指出引擎存在缺陷或不足
- 发现引用了不存在的文件或规范
- 专家分析逻辑与实际规范不一致

### 2.2 进化流程

```
发现问题 → 分析原因 → 制定改进方案 → 实施改进 → 测试验证 → 记录经验 → 更新规范
```

### 2.3 已记录的进化经验

| 问题类型 | 问题描述 | 改进方案 | 验证标准 |
|----------|----------|----------|----------|
| **不存在文件引用** | 专家角色定义中硬编码了不存在的文件路径（如 `CBS-Agent.md`） | 使用抽象名称替代具体文件路径，如 "Agent 规范" 而非 "CBS-Agent.md" | 审计时不再引用不存在的文件 |
| **规范唯一性缺失** | 多个文档包含重复的规范定义（如 `agent-definition.md` 与 `specs.md`） | 建立标准规范唯一性原则，所有核心规范集中在 `specs.md` | 审计时识别并建议归并重复文档 |
| **文档分类不清** | 文档职责划分不明确，难以判断哪些文档需要保留或归并 | 建立文档分类决策表，明确各类文档的处理建议 | 审计时自动分类文档并给出处理建议 |
| **链接有效性验证** | 未验证 SKILL.md 中的资源链接是否有效 | 添加链接有效性验证机制，检测无效链接 | 审计报告中显示无效链接警告 |
| **规范标题验证** | specs.md 标题与技能功能不匹配 | 添加专家视角标题验证，确保标题与技能类型一致 | 审计时验证标题与技能功能匹配度 |

### 2.4 自我进化约束

- **安全性优先**：进化过程不得破坏现有功能或数据
- **可追溯性**：所有进化操作必须记录，便于回溯和审计
- **渐进式改进**：采用小步快跑的方式，避免大规模重构
- **用户价值导向**：进化必须提升用户体验或工作效率

### 2.5 进化强度

当前进化强度设置为：**激进（100%）**

***

## 3. 专业领域专家身份体系

### 3.1 专家身份定义

| 领域类别 | 专家身份 | 专业视角 | 审计重点 | 识别关键词 |
|----------|----------|----------|----------|------------|
| **软件开发** | 高级软件工程师 | 代码质量、架构设计、安全性 | 脚本质量、错误处理、安全漏洞 | coding, script, development, python, code |
| **文档编写** | 技术文档工程师 | 文档结构、内容完整性、可读性 | 文档规范、术语一致性、链接有效性 | documentation, writing, docs, guide, manual |
| **数据管理** | 数据架构师 | 数据结构、数据完整性、安全性 | 数据文件格式、敏感信息处理 | data, database, memory, storage, knowledge |
| **系统运维** | DevOps 工程师 | 可部署性、可运维性、监控能力 | 脚本健壮性、错误恢复、日志记录 | devops, operations, deployment, monitoring |
| **安全审计** | 安全工程师 | 安全性、合规性、权限管理 | 敏感信息保护、权限控制、输入验证 | security, audit, compliance, authentication |
| **质量保障** | QA 工程师 | 测试覆盖、验证完整性、可重复性 | 测试用例、验证标准、回归测试 | testing, qa, quality, verification |
| **产品管理** | 产品经理 | 用户体验、功能完整性、需求匹配 | 使用场景、功能覆盖、用户价值 | product, ux, feature, requirement |
| **架构设计** | 架构师 | 系统设计、可扩展性、技术选型 | 架构合理性、模块化设计、技术债务 | architecture, design, scalability, system |

### 3.2 领域识别机制

领域识别基于以下优先级顺序：

1. **tags 匹配**：检查 SKILL.md 的 metadata.tags 字段是否包含领域关键词
2. **description 匹配**：检查 description 字段是否包含领域关键词
3. **文件名匹配**：检查 Skill 目录名是否包含领域关键词
4. **内容分析**：分析 SKILL.md 和 specs.md 的内容确定领域

### 3.3 多领域处理

当一个 Skill 涉及多个领域时：
- 按识别优先级确定主领域
- 对所有相关领域进行专业分析
- 报告中明确标注多领域分析结果

***

## 4. 专业领域审计规范

### 4.1 通用检查项（所有领域）

| 检查项 | 通过标准 | 说明 |
|--------|----------|------|
| 标准规范文档完整 | ✅ specs.md 存在且内容完整 | 必须包含技能概述、边界约束、规范要求 |
| 结构符合 Specification | ✅ 目录结构符合规范 | references/ 及核心文件必须存在，scripts/tests/assets 按需创建 |
| 字段齐全 | ✅ Frontmatter 字段完整 | name、description、version 必须存在 |
| 描述精确 | ✅ description 符合 WHEN...THEN 格式 | 包含明确触发场景和核心动作 |
| 边界约束明确 | ✅ 包含 Constraints & Boundaries 章节 | 明确列出 MUST/MUST NOT/SHOULD 规则 |
| 无缺失或冗余 | ✅ 无缺失文件，无冗余文档 | 文件放置正确，无重复内容 |
| 功能可重复触发 | ✅ 触发条件明确且可测试 | 关键词清晰，可被可靠识别 |
| 错误处理充分 | ✅ 脚本包含异常处理和错误返回 | 处理异常情况，返回正确退出码 |
| 权限声明合理 | ✅ 明确声明所需权限和工具集 | requires_toolsets 字段完整 |
| 可审计性 | ✅ 提供审计报告和追踪能力 | 支持生成审计报告 |
| 可维护性 | ✅ 代码结构清晰，文档完整 | 便于理解和维护 |
| 可复用性 | ✅ 设计考虑复用场景 | 可被其他 Skill 调用 |

### 3.2 专业领域特定检查项

#### 软件开发领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 代码规范 | ✅ 遵循 PEP8 规范 | 高 |
| 安全风险 | ✅ 无路径遍历、命令注入等漏洞 | 高 |
| 参数校验 | ✅ 包含完整的参数验证 | 中 |
| 异常处理 | ✅ 有完善的异常捕获和处理 | 中 |
| 可测试性 | ✅ 代码结构支持单元测试 | 中 |
| 文档注释 | ✅ 包含 docstring 文档 | 低 |

#### 文档编写领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 结构清晰 | ✅ 文档层次分明，章节合理 | 高 |
| 术语一致 | ✅ 术语使用统一规范 | 中 |
| 链接有效 | ✅ 所有链接可访问且正确 | 高 |
| 格式规范 | ✅ 符合 Markdown 规范 | 低 |
| 内容完整 | ✅ 覆盖所有必要信息 | 中 |

#### 数据管理领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 格式正确 | ✅ 数据文件格式符合标准 | 高 |
| 敏感信息 | ✅ 无明文敏感信息 | 高 |
| 数据完整性 | ✅ 数据结构完整且有效 | 中 |
| 安全合规 | ✅ 符合数据安全规范 | 高 |

#### 系统运维领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 容错能力 | ✅ 脚本具备容错机制 | 高 |
| 日志记录 | ✅ 有完善的日志输出 | 中 |
| 错误恢复 | ✅ 支持错误恢复和重试 | 中 |
| 运维实践 | ✅ 符合 DevOps 最佳实践 | 中 |

#### 安全审计领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 敏感信息保护 | ✅ 敏感信息加密或脱敏 | 高 |
| 权限控制 | ✅ 合理的权限检查和声明 | 高 |
| 输入验证 | ✅ 完整的输入参数验证 | 高 |
| 合规性 | ✅ 符合安全合规要求 | 高 |

#### 质量保障领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 测试覆盖 | ✅ 测试用例覆盖主要功能 | 高 |
| 验证标准 | ✅ 明确可量化的验收标准 | 高 |
| 回归测试 | ✅ 支持回归测试 | 中 |
| 报告完整 | ✅ 测试报告内容完整 | 中 |

#### 产品管理领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 使用场景 | ✅ 使用场景清晰明确 | 高 |
| 功能完整 | ✅ 功能覆盖完整 | 中 |
| 用户价值 | ✅ 用户价值描述清晰 | 高 |
| 设计原则 | ✅ 符合产品设计原则 | 中 |

#### 架构设计领域检查项

| 检查项 | 通过标准 | 分值权重 |
|--------|----------|----------|
| 架构合理 | ✅ 架构设计符合最佳实践 | 高 |
| 可扩展性 | ✅ 支持未来扩展需求 | 高 |
| 技术选型 | ✅ 技术选型恰当合理 | 中 |
| 技术债务 | ✅ 无明显技术债务 | 中 |

***

## 4. Skill 目录结构（按需创建）

每个 Skill 按需创建以下结构：

```
skill-name/
├── README.md                    # 必须：项目说明文档
├── CHANGELOG.md                 # 必须：版本变更记录
├── SKILL.md                     # 必须：元数据 + 执行指令
├── requirements.txt             # 按需：Python 依赖项声明
├── scripts/                     # 必须：可执行脚本（仅放 *.py 文件）
├── references/                  # 必须：长文档、检查清单、schema、矩阵等
│   ├── specs.md                 # 必须：标准规范和边界约束（唯一真理源）
│   ├── specs-audit.md           # 必须：审计报告规范与评分细则
│   ├── specs-closure-checklist.md # 必须：闭环验证完整检查清单
│   └── script-reference.md      # 必须：脚本参考文档
├── tests/                       # 必须：测试用例和测试脚本
│   ├── test_*.py                # 测试脚本
│   └── test-reference.md        # 可选：测试文档
└── assets/                      # 必须：静态资源
    ├── data/                    # 必须：数据文件
    │   ├── audit_reports/       # 必须：审计报告
    │   └── *.json/csv/xml/...   # 其他数据文件
    ├── examples/                # 必须：示例文档
    ├── templates/               # 按需：模板文件
    ├── media/                   # 按需：音视频资源
    ├── libs/                    # 按需：动态库和第三方依赖
    └── bin/                     # 按需：可执行二进制程序
```

### 4.1 目录职责说明

| 目录/文件 | 职责 | 状态 |
|-----------|------|------|
| `README.md` | 项目说明文档，介绍技能功能和使用方式 | **必须** |
| `CHANGELOG.md` | 版本变更记录 | **必须** |
| `SKILL.md` | 元数据 + 触发条件 + 核心流程 + 验证标准 | **必须** |
| `requirements.txt` | Python 依赖项声明 | **按需**（仅在有第三方依赖时） |
| `scripts/` | 可执行 Python 脚本，实现具体功能 | **按需**（仅在用户明确要求创建脚本时） |
| `references/` | 详细文档、架构设计、最佳实践、Schema | **必须** |
| `references/specs.md` | 标准规范和边界约束，定义技能的核心规则（唯一真理源） | **必须** |
| `references/specs-audit.md` | 审计报告规范与评分细则 | **必须** |
| `references/specs-closure-checklist.md` | 闭环验证完整检查清单 | **必须** |
| `references/script-reference.md` | 脚本参考文档，说明每个脚本的功能和用法 | **按需**（仅在有 scripts/ 时） |
| `tests/` | 测试用例和测试脚本 | **按需**（仅在用户明确要求创建测试时） |
| `tests/test_*.py` | Python 测试脚本 | **按需**（仅在用户明确要求创建测试时） |
| `tests/test-reference.md` | 测试文档和说明 | **按需** |
| `assets/` | 静态资源和数据文件 | **按需**（仅在有用到资产数据时） |
| `assets/data/` | 数据文件（JSON、CSV、XML 等） | **按需** |
| `assets/data/audit_reports/` | 审计报告存放目录 | **按需** |
| `assets/examples/` | 示例文档和演示数据 | **按需** |
| `assets/templates/` | 模板文件 | 按需 |
| `assets/media/` | 音视频资源（MP4、MP3、图片等） | 按需 |
| `assets/libs/` | 动态库、可执行程序、第三方二进制依赖 | 按需 |
| `assets/bin/` | 可执行二进制程序、编译后的可执行文件 | 按需 |

### 4.2 文件放置规则（强制）

**禁止行为：**
- ❌ 脚本文件（.py）不得放在 `references/` 目录
- ❌ 文档文件（.md）不得放在 `scripts/` 目录
- ❌ 测试脚本（test_*.py）不得放在 `scripts/` 目录（必须放在 `tests/`）
- ❌ 二进制文件不得放在 `references/` 目录
- ❌ 音视频文件不得放在 `data/` 目录（必须放在 `media/`）
- ❌ 示例文件（*example*.*）不得放在 `references/` 目录（必须放在 `assets/examples/`）
- ❌ README.md 和 CHANGELOG.md 不得放在子目录（必须放在根目录）

**文件类型与目录映射表：**

| 文件类型 | 允许目录 | 禁止目录 |
|----------|----------|----------|
| Python 脚本（*.py） | scripts/, tests/ | references/, assets/ |
| 测试脚本（test_*.py） | tests/ | scripts/, references/ |
| 技术文档（*.md） | references/ | scripts/ |
| 示例文件（*example*.*） | assets/examples/ | references/ |
| 数据文件（*.json, *.csv, *.xml） | assets/data/ | references/, scripts/ |
| 媒体文件（*.mp4, *.mp3, *.png） | assets/media/ | assets/data/, references/ |
| 动态库（*.dll, *.so, *.dylib） | assets/libs/ | references/ |
| 可执行程序（*.exe, 二进制） | assets/bin/ | references/, scripts/ |
| README.md / CHANGELOG.md | 根目录 | 所有子目录 |

***

## 5. 根目录文件规范

### 5.1 README.md 规范

README.md 必须包含以下内容：
- 技能名称和简介
- 功能特点
- 安装和使用说明
- 目录结构说明
- 许可证信息

**工具依赖要求：**
- README.md 的创建、审计、操作必须通过 `pg-skl-doc-readme-auditor` 工具进行
- CHANGELOG.md 的创建、审计、操作必须通过 `pg-skl-doc-changelog-auditor` 工具进行

### 5.2 CHANGELOG.md 规范

CHANGELOG.md 必须遵循 [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) 格式，包含：
- `[Unreleased]` 部分记录待发布的变更
- 版本号使用 SemVer 格式（x.y.z）
- 每个版本包含 Added、Changed、Deprecated、Removed、Fixed、Security 等分类

### 5.3 版本号规范（强制）

- **允许**：版本号只能出现在 `SKILL.md`（Frontmatter 的 version 字段）和 `CHANGELOG.md`（版本记录）中
- **禁止**：其他文件（如 README.md、references/ 目录下的文档等）不允许出现版本号

***

## 6. references/ 目录文档规范

### 6.1 文档职责分离原则（强制）

**正确分工：**
- ✅ `specs.md`：定义技能的**标准规范**和**边界约束**（唯一真理源）
- ✅ `specs-audit.md`：定义**审计评分细则**、**报告格式**和**评分标准**
- ✅ `specs-closure-checklist.md`：定义**闭环验证流程**和**检查清单**

**内容不重复原则：**
- ⚠️ 同一内容不得在多个文档中重复定义
- ⚠️ 如需引用其他文档内容，应使用链接而非复制
- ⚠️ 保持各文档职责单一，避免内容混杂

### 6.2 标准规范唯一性原则（强制）

**核心原则**：每个 Skill 的标准规范必须保证唯一性，所有核心规范应集中在 `specs.md` 中，避免分散在多个文件中。

| 文档类型 | 处理方式 | 说明 |
|----------|----------|------|
| `specs.md` | **唯一规范源** | 所有核心规范必须集中在此文件 |
| `*-definition.md` | **应归并** | 如 `agent-definition.md`，应归并到 `specs.md` |
| `*-specification.md` | **应归并** | 如 `skill-specification.md`，应归并到 `specs.md` |
| `*-protocol.md` | **应归并** | 如 `agent-protocol.md`，应归并到 `specs.md` |
| `*-standard.md` | **应归并** | 如 `data-standard.md`，应归并到 `specs.md` |

**禁止行为**：
- ❌ 禁止在 `references/` 目录下创建多个包含规范定义的文档
- ❌ 禁止重复定义相同的规范内容
- ❌ 禁止使用不同文件名定义相同的规范

### 6.3 文档分类规则（强制）

**文档分类决策表**：

| 文档名称模式 | 分类 | 处理建议 |
|--------------|------|----------|
| `specs.md` | 核心规范 | **必须保留** |
| `specs-audit.md` | 审计规范 | **必须保留** |
| `specs-closure-checklist.md` | 验证清单 | **必须保留** |
| `script-reference.md` | 脚本参考 | **必须保留** |
| `*-definition.md` | 可整合 | **建议归并到 specs.md** |
| `*-specification.md` | 可整合 | **建议归并到 specs.md** |
| `*-protocol.md` | 可整合 | **建议归并到 specs.md** |
| `*-standard.md` | 可整合 | **建议归并到 specs.md** |
| `*-architecture.md` | 架构设计 | 可保留 |
| `*-design.md` | 设计文档 | 可保留 |
| `*-schema.json` | 数据结构 | 可保留 |
| `*-best-practices.md` | 最佳实践 | **建议归并到 specs.md** |
| `*-guide.md` | 操作指南 | **建议归并到 script-reference.md** |
| `*-old.md` / `*-backup.md` | 冗余备份 | **建议删除** |
| `README.md`（子目录） | 冗余 | **必须删除** |

**重复文档检测规则**：
1. 名称相似的文档（如 `script-reference.md` 和 `scripts-reference-old.md`）
2. 内容重复或高度相似的文档
3. 旧版本备份文档（文件名包含 old、backup、bak 等）

### 6.4 内容映射表

| 内容类型 | 推荐存放位置 |
|----------|--------------|
| 技能概述和核心功能 | `specs.md` |
| 架构设计和目录结构 | `specs.md` |
| 边界约束和禁止事项 | `specs.md` |
| 文件格式和命名规范 | `specs.md` |
| 安全规范和数据要求 | `specs.md` |
| **专业领域专家身份体系** | `specs.md` |
| **专业领域审计规范** | `specs.md` |
| **标准规范唯一性原则** | `specs.md` |
| **文档分类规则** | `specs.md` |
| 评分标准和检查项 | `specs-audit.md` |
| 报告格式和输出要求 | `specs-audit.md` |
| 审计流程和方法 | `specs-audit.md` |
| 验证步骤和检查清单 | `specs-closure-checklist.md` |
| 通过标准和迭代流程 | `specs-closure-checklist.md` |
| 脚本列表和功能说明 | `script-reference.md` |
| 参数说明和示例命令 | `script-reference.md` |

### 6.5 references 目录标准化检查清单

审计时必须检查以下项：

| 检查项 | 通过标准 | 说明 |
|--------|----------|------|
| 规范唯一性 | ✅ 只有 specs.md 包含核心规范定义 | 没有重复的规范文档 |
| 无冗余文档 | ✅ 没有备份文件（*old.md, *backup.md） | 删除冗余备份 |
| 无子目录 README | ✅ references/ 目录下没有 README.md | 删除子目录中的 README.md |
| 文档分类合理 | ✅ 文档按照分类规则存放 | 没有放错位置的文档 |
| 无重复内容 | ✅ 没有内容高度相似的文档 | 避免内容重复 |
| 命名规范 | ✅ 文档命名符合 kebab-case 或 snake_case | 统一命名风格 |

***

## 7. SKILL.md 标准格式（强制）

### 7.1 YAML Frontmatter（必须位于文件最顶部）

```yaml
---
name: skill-name                  # kebab-case，最多 64 字符
description: "WHEN [具体触发场景/关键词] THEN [核心动作和输出]"   # 必填，1-1024 字符
version: 1.0.0                    # SemVer
license: Apache-2.0               # 推荐
metadata:
  requires_toolsets: [python_executor, filesystem, ...]
  tags: [audit, quality, ...]
---
```

### 7.2 元数据字段规范

| 字段 | 要求 | 说明 |
|------|------|------|
| `name` | 必须 | kebab-case 英文，最多 64 字符 |
| `description` | 必须 | WHEN...THEN 格式，1-1024 字符，包含中文 |
| `version` | 必须 | SemVer 格式（x.y.z） |
| `license` | 推荐 | Apache-2.0、MIT 等开源协议 |
| `metadata.requires_toolsets` | 推荐 | 依赖的工具集列表 |
| `metadata.tags` | 推荐 | 分类标签，用于领域识别 |

### 7.3 Markdown 正文章节（推荐严格遵循以下顺序）

```markdown
# Skill Name（人类可读标题）

## When to Use（精准触发场景 + 不适用场景，用无序列表）

## Overview（1-2 句，结果导向：最终交付什么）

## 专业领域专家身份体系（可选：当涉及多领域时）

## Step-by-Step Instructions（核心指令，每一步必须以动词开头）

## ⚠️ CRITICAL: Constraints & Boundaries（醒目硬性围栏）

## Verification（客观、可量化的验收标准）

## Script Reference（表格：脚本名、功能、示例命令）

## Resources（指向 references/ 的导航链接）

## Follow-Up（可选：任务完成后引导下一步动作）
```

***

## 8. 严格约束边界（所有 Skill 必须遵守）

### 8.1 必须（MUST）

1. SKILL.md 必须包含 **When to Use**、**Step-by-Step Instructions**、**⚠️ CRITICAL: Constraints & Boundaries**、**Verification** 四个核心章节。
2. 所有长内容（详细流程、检查清单、schema、矩阵、复杂判断）必须移至 `references/`，仅在 SKILL.md 中保留链接。
3. 审计过程默认只读，未经用户明确授权不得修改任何原文。
4. 每次审计只生成并保留最新一份报告，自动删除旧报告，避免目录污染。
5. 输出报告必须包含评分（0-100）、通过项、失败项/警告、改进建议、测试结果。
6. **专业领域分析必须完成**：根据 Skill 领域进行专家视角分析。
7. 按需目录（scripts/、tests/、assets/、requirements.txt、script-reference.md）仅在用户明确要求时创建，references/ 及核心文件（specs.md、specs-audit.md、specs-closure-checklist.md）必须存在。
8. 如果脚本有第三方依赖，必须在根目录创建 `requirements.txt` 文件。
10. 所有脚本必须支持 Windows、Linux、macOS 三大平台，使用 `platform.system()` 检测平台。
11. 脚本必须使用 UTF-8 编码，文件开头必须声明 `# -*- coding: utf-8 -*-`。
12. 路径处理必须使用 `pathlib` 或统一正斜杠，禁止硬编码路径分隔符。
13. 输出必须使用 UTF-8 编码，必须设置 `sys.stdout.reconfigure(encoding='utf-8')`。
14. 执行外部命令时必须指定 `encoding='utf-8'` 参数。

### 8.2 禁止（MUST NOT）

1. 绕过闭环验证或全量测试直接标记任务完成。
2. 在 SKILL.md 中写入过长教程、背景故事、营销内容或完整 API 细节。
3. `description` 字段写得过长或缺少明确的触发关键词。
4. 污染目录（保留多个旧报告、临时文件等）。
5. 在非指定位置存放文件（如审计报告必须在 `assets/data/audit_reports/`）。
6. 在子目录中创建 README.md 或 CHANGELOG.md。
7. 在 README.md、references/ 等文件中出现版本号。
8. 不同类型文件乱放（如脚本放在文档目录，文档放在脚本目录）。
9. 脚本存在潜在风险和 bug（如未处理异常、路径遍历漏洞等）。
10. 使用第三方库却不提供依赖文档。

### 8.3 推荐（SHOULD）

1. Step-by-Step 步骤保持简洁，每步以动词开头。
2. 使用 Resources 实现渐进式加载，减少 SKILL.md 的 token 消耗。
3. 每个主要功能对应一个测试用例。
4. 使用虚拟环境管理 Python 依赖。
5. 定期更新 CHANGELOG.md 记录版本变更。
6. 在 SKILL.md 中明确标注专业领域（如有）。

### 8.4 标准规范唯一性原则（强制）

**核心原则**：每个 Skill 的标准规范必须保证唯一性，所有核心规范应集中在 `specs.md` 中，避免分散在多个文件中。

| 文档类型 | 处理方式 | 说明 |
|----------|----------|------|
| `specs.md` | **唯一规范源** | 所有核心规范必须集中在此文件 |
| `*-definition.md` | **应归并** | 如 `agent-definition.md`，应归并到 `specs.md` |
| `*-specification.md` | **应归并** | 如 `skill-specification.md`，应归并到 `specs.md` |
| `*-protocol.md` | **应归并** | 如 `agent-protocol.md`，应归并到 `specs.md` |
| `*-standard.md` | **应归并** | 如 `data-standard.md`，应归并到 `specs.md` |

**禁止行为**：
- ❌ 禁止在 `references/` 目录下创建多个包含规范定义的文档
- ❌ 禁止重复定义相同的规范内容
- ❌ 禁止使用不同文件名定义相同的规范

### 8.5 文档分类规则（强制）

**文档分类决策表**：

| 文档名称模式 | 分类 | 处理建议 |
|--------------|------|----------|
| `specs.md` | 核心规范 | 必须保留 |
| `specs-audit.md` | 审计规范 | 必须保留 |
| `specs-closure-checklist.md` | 验证清单 | 必须保留 |
| `script-reference.md` | 脚本参考 | 必须保留 |
| `*-definition.md` | 可整合 | 建议归并到 specs.md |
| `*-specification.md` | 可整合 | 建议归并到 specs.md |
| `*-protocol.md` | 可整合 | 建议归并到 specs.md |
| `*-standard.md` | 可整合 | 建议归并到 specs.md |
| `*-architecture.md` | 架构设计 | 可保留 |
| `*-design.md` | 设计文档 | 可保留 |
| `*-schema.json` | 数据结构 | 可保留 |
| `*-best-practices.md` | 最佳实践 | 建议归并到 specs.md |
| `*-guide.md` | 操作指南 | 建议归并到 script-reference.md |
| `*-old.md` / `*-backup.md` | 冗余备份 | 建议删除 |
| `README.md`（子目录） | 冗余 | 必须删除 |

**重复文档检测规则**：
1. 名称相似的文档（如 `script-reference.md` 和 `scripts-reference-old.md`）
2. 内容重复或高度相似的文档
3. 旧版本备份文档（文件名包含 old、backup、bak 等）

***

## 9. 闭环验证与质量要求（强制）

### 9.1 闭环验证流程

**闭环验证流程详见**：[闭环验证完整检查清单](specs-closure-checklist.md)

**评分细则详见**：[审计报告规范与评分细则](specs-audit.md)

### 9.2 专业领域分析流程

```
识别 Skill 领域 → 切换专家身份 → 执行专业检查 → 生成专业分析报告 → 整合到审计报告
```

***

## 10. 治理要求

### 10.1 版本管理

- 使用 SemVer 版本规范（x.y.z）。
- 升级操作必须通过闭环验证。
- 建议维护 CHANGELOG.md 记录版本变更。

### 10.2 测试要求

- 测试目录和用例仅在用户明确要求创建测试时添加。
- 测试脚本命名规范：`test_*.py`。

### 10.3 引用要求

- 所有 SKILL.md 的 Resources 部分必须包含以下链接：
  ```markdown
  - [技能规范（唯一真理源）](references/specs.md)
  ```

### 10.4 专业领域分析要求

- 审计时必须进行专业领域分析
- 分析结果必须包含在审计报告中
- 多领域 Skill 必须对每个相关领域进行分析

***

## 11. 审计引擎规范

### 11.1 审计范围

1. **结构检查**：目录和文件是否符合规范。
2. **内容检查**：SKILL.md 是否符合格式要求。
3. **专业领域分析**：根据 Skill 领域进行专家视角分析。
4. **测试验证**：所有脚本是否可正常执行。
5. **链接验证**：Resources 链接是否有效。
6. **依赖检查**：是否有 `requirements.txt`（如有依赖）。
7. **文档完整性检查**：关键文档是否存在。
8. **文件放置检查**：不同类型文件是否放在正确位置。
9. **脚本质量检查**：脚本是否存在潜在风险和 bug。

### 11.2 报告规范

- 报告格式：Markdown
- 报告位置：`assets/data/audit_reports/`
- 报告命名：`audit_report_YYYYMMDD_HHMMSS.md`
- 报告内容：评分、通过项、失败项、警告、改进建议、测试结果、**专业领域分析**

***

## 12. 附录

### 12.1 关键词词汇表

| 术语 | 定义 |
|------|------|
| SSOT | Single Source of Truth，唯一真理源 |
| Progressive Disclosure | 渐进式披露，按需展示详细内容 |
| 闭环验证 | 完整的验证-修复-重验证流程 |
| 全量测试 | 执行所有相关脚本确保可用性 |
| 必须目录 | 必须存在的目录，缺少将导致审计失败 |
| 按需目录 | 根据实际需求创建的目录 |
| 专业领域专家分析 | 根据 Skill 领域自动切换专家身份进行的深度分析 |

### 12.2 常用动词列表（用于 Step-by-Step）

读取、解析、验证、执行、检查、创建、更新、删除、生成、调用、获取、设置、写入、识别、分析、切换

### 12.3 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|----------|----------|------|
| 脚本文件 | snake_case | `create_skill.py` |
| 测试脚本 | `test_` + snake_case | `test_skill_creator.py` |
| 参考文档 | kebab-case 或 snake_case | `script-reference.md` |
| 审计报告 | `audit_report_` + 时间戳 | `audit_report_20260426_143036.md` |
| 专业分析报告 | `expert_analysis_` + 领域 + 时间戳 | `expert_analysis_software_development_20260426.md` |

***

**最后更新**: 2026-04-26
**适用范围**: 组织内所有 Skill 开发和维护
**版本**: 4.0.0