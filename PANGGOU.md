***

name: panggou-project-standards
description: PANGGOU (LLM-Native Agent System) 体系的项目级通用工程标准规范，定义编码、命名、文件格式等
license: Apache-2.0
compatibility: PANGGOU v1.0+
status: Active
effective_date: 2026-04-29
---------------------------

# PANGGOU 项目标准规范 (PANGGOU Project Standards)

**适用范围**: PANGGOU 体系所有项目

***

## 目录

1. [引用标准](#1-引用标准)
2. [技术栈标准](#2-技术栈标准)
3. [文件格式标准](#3-文件格式标准)
4. [合规检查](#4-合规检查)
5. [违规处理](#5-违规处理)
6. [版本与变更管理](#6-版本与变更管理)
7. [实施指南](#7-实施指南)

***

## 1. 引用标准

核心原则详见 [README.md](./README.md)。

### 1.1 机制与策略约束

本约束是对 README.md 中"机制与策略分离"原则的执行细则：

- 文档仅定义"是什么"，不包含可执行代码
- 执行逻辑必须封装在脚本/Skill/Agent 中
- CBS 规范文档仅提供评分标准，不包含阻断逻辑

### 1.2 脚本与文档分离

#### 1.2.1 分离原则

| 要求       | 说明                                                 |
| :------- | :------------------------------------------------- |
| **脚本独立** | 脚本必须存放于 `scripts/` 目录，不嵌入文档，如果是临时的或其他测试脚本，用完必须删除 |
| **文档引用** | 文档仅以 `scripts/*.py` 格式引用脚本                         |
| **职责清晰** | 文档描述职责、输入、输出，不描述实现                                 |

<br />

#### 1.2.2 引用规范

| 格式                           | 状态   | 说明               |
| :--------------------------- | :--- | :--------------- |
| `scripts/memory_create.py`   | ✅ 正确 | 使用相对路径，不含 `.` 前缀 |
| `./scripts/create_memory.py` | ❌ 错误 | 不应包含 `.` 前缀      |
| `create`                     | ❌ 错误 | 模糊引用，必须包含完整路径    |

### 1.3 Agent 命名规范

#### 1.3.1 命名规则

Agent 目录和文件名必须遵循以下规范：

| 类型 | 命名规则 | 示例 |
| --- | --- | --- |
| **Agent 标识符** | 必须添加 `pg-` 前缀 | `pg-agt-gaga` |
| **Agent 目录** | `agents/{pg-agent-id}/` | `agents/pg-agt-gaga/` |
| **Agent 定义文件** | `{name}/AGENTS.md` | `pg-agt-gaga/AGENTS.md` |

#### 1.3.2 命名示例

```bash
# ✅ 正确
agents/pg-agt-gaga/AGENTS.md
agents/pg-skl-git-manager/AGENTS.md

# ❌ 错误
agents/agt-gaga/AGENTS.md      # 缺少 pg- 前缀
agents/gaga-agent/AGENTS.md     # 前缀位置错误
```

***

## 2. 技术栈标准

### 2.1 Python 开发

详见 `skills/python-codex/`。

### 2.2 脚本化强制要求

**强制**：

- 可重复执行的操作必须脚本化
- 脚本必须使用 Python 编写
- 脚本必须存放在所属模块的标准目录：
  - 项目级脚本：`scripts/`
  - Skill 脚本：`skills/{skill-name}/scripts/`
  - Agent 脚本：`agents/{agent-name}/scripts/`
  - 其他模块脚本：`{module-name}/{sub-module}/scripts/`（遵循对应模块结构）

**禁止**：

- 禁止使用 Shell/Batch/PowerShell 脚本
- 禁止脚本散落在非标准目录
- 禁止硬编码敏感信息到脚本

### 2.3 配置文件

| 类型 | 格式        | 说明           |
| :- | :-------- | :----------- |
| 配置 | YAML/JSON | 优先使用 YAML    |
| 文档 | Markdown  | 使用 `.md` 扩展名 |

***

## 3. 文件格式标准

### 3.1 命名规则

| 类型 | 命名风格 | 示例 |
| --- | --- | --- |
| 目录/文件 | Kebab-case | `workflows/`, `文档名称.md` |
| Python 脚本 | snake_case | `memory_create.py` |

### 3.2 文件编码

**强制**：所有文件必须使用 UTF-8 without BOM 编码

**禁止**：GBK、UTF-8 with BOM、其他编码

### 3.3 自描述原则

每个一级目录必须包含 `README.md`，且必须包含以下六个标准章节：

|  序号 | 章节名称      | 说明             |
| :-: | :-------- | :------------- |
|  1  | **概述**    | 定义目录职责与适用范围    |
|  2  | **背景**    | 说明产生该目录的历史原因   |
|  3  | **解决的问题** | 描述该目录要解决的核心问题  |
|  4  | **使用指南**  | 提供目录的使用方法和注意事项 |
|  5  | **示例**    | 包含典型使用场景和代码示例  |
|  6  | **参考**    | 引用相关标准和规范文档    |

### 3.4 中文优先原则

本原则是对 README.md 中"中文优先原则"的执行说明。

**例外场景（可直接使用英文）**：

| 场景           | 示例                                  |
| :----------- | :---------------------------------- |
| **工程工具强制要求** | GitHub Actions workflow 文件、CI/CD 配置 |
| **第三方平台接口**  | GitHub API、AWS CLI、Docker Compose   |
| **编程语言保留字**  | Python 关键字、函数名、变量名                  |
| **协议标准**     | HTTP、TCP/IP、TLS 等标准名称               |
| **开源项目兼容**   | 需与外部项目保持命名的文件                       |
| **国际化场景**    | i18n/L10n 相关文件                      |

**澄清**：

- 目录名使用英文（如 `workflows/`、`skills/`），与 GitHub 生态兼容
- 内容使用中文，注释优先中文
- README 英文摘要允许存在，但必须有中文完整版本
- 编程语言保留字、第三方接口、协议标准等直接使用英文

***

## 4. 合规检查

使用 `panggou-compliance-checker` Skill 进行完整合规检查，详见：`skills/panggou-compliance-checker/`。

Skill 包含：

- 脚本检查（Python 版本、编码、规范）
- 文档检查（命名、引用、结构）
- Skill/Agent 验证
- 生成合规报告

***

## 5. 违规处理

详见 [CONSTITUTION.md](../CONSTITUTION.md#102-高风险操作定义)。

包含：严重违规定义、违规处理流程、例外处理机制。

***

## 6. 版本与变更管理

### 6.1 版本管理原则

**强制**：版本信息统一管理，组件文档不展示版本。

| 信息类型         | 存放位置                            | 说明           |
| :----------- | :------------------------------ | :----------- |
| **工程版本号**    | `README.md`                     | 项目唯一官方版本     |
| **变更记录**     | `CHANGELOG.md`                  | 详细变更记录       |
| **CBS 规范版本** | Front Matter `metadata.version` | 仅 CBS 规范文档允许 |

### 6.2 版本号规范

| 版本格式                 | 说明     |
| :------------------- | :----- |
| `v主版本.次版本.修订号`       | 完整版本格式 |
| `vMAJOR.MINOR.PATCH` | 语义化版本  |

### 6.3 组件文档版本约束

| 文档类型         | 版本信息                    | 说明                     |
| :----------- | :---------------------- | :--------------------- |
| **CBS 规范文档** | ✅ 允许 `metadata.version` | 在 Front Matter 中记录规范版本 |
| **Skill 文档** | ❌ 禁止独立版本                | 引用项目版本                 |
| **Agent 文档** | ❌ 禁止独立版本                | 引用项目版本                 |
| **其他组件文档**   | ❌ 禁止独立版本                | 引用项目版本                 |

**禁止内容（非 CBS 规范文档）**：

- ❌ `version:` YAML 字段
- ❌ `**版本**:` 显示
- ❌ `## 版本历史` 章节
- ❌ `## 变更记录` 章节
- ❌ `历史版本` 中无版本信息

### 6.4 变更分类

| 变更类型         | 说明           | 记录位置         |
| :----------- | :----------- | :----------- |
| **Breaking** | 重大变更，可能影响兼容性 | CHANGELOG.md |
| **Feature**  | 新功能添加        | CHANGELOG.md |
| **Fix**      | 问题修复         | CHANGELOG.md |
| **Optimize** | 优化改进         | CHANGELOG.md |

### 6.5 变更记录要求

所有变更必须记录在 `CHANGELOG.md`：

```markdown
## [版本] - 日期

### 新增
- 功能描述

### 优化
- 优化描述

### 修复
- 修复描述
```

***

## 7. 实施指南

| 工具类型      | Skill 名称                     | 位置                                   | 功能         |
| --------- | ---------------------------- | ------------------------------------ | ---------- |
| Python 开发 | `pg-skl-codex-python`        | `skills/pg-skl-codex-python/`        | 编码规范、工具、模板 |
| Java 开发 | `pg-skl-codex-java`        | `skills/pg-skl-codex-java/`        | 编码规范、工具、模板 |
| Node.js 开发 | `pg-skl-codex-nodejs`        | `skills/pg-skl-codex-nodejs/`        | 编码规范、工具、模板 |
| Go 开发 | `pg-skl-codex-go`        | `skills/pg-skl-codex-go/`        | 编码规范、工具、模板 |
| Qt/C++ 开发 | `pg-skl-codex-qt`        | `skills/pg-skl-codex-qt/`        | 编码规范、工具、模板 |
| 合规检查      | `panggou-compliance-checker` | `skills/panggou-compliance-checker/` | 自动合规检查     |
| 项目初始化     | `panggou-project-init`       | `skills/panggou-project-init/`       | 快速创建新项目    |
| 项目迁移      | `panggou-migration`          | `skills/panggou-migration/`          | 老项目迁移      |

**配置模板**：

- CI 配置：`templates/workflows/panggou-lint.yml`
- ruff 配置：`templates/configs/ruff.toml`

