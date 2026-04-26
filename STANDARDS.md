***

name: lns-project-standards
description: LNS (LLM-Native Standards) 体系的项目级通用工程标准规范，定义编码、命名、文件格式等
license: Apache-2.0
compatibility: LNS v3.0+
status: Active
effective\_date: 2026-02-12

***

## 概述

本文档是 LNS 体系的项目级通用工程标准规范，定义编码、命名、文件格式等技术标准，适用于 LNS 体系所有项目。

## 背景

随着 LNS 体系项目数量增长，需要统一的技术标准来保证项目间协作效率和代码一致性。原分散在多个文档中的规范需要整合为一份可执行的 Standards 文档。

## 解决的问题

| 问题      | 解决方案               |
| :------ | :----------------- |
| 编码风格不统一 | 强制 PEP 8 + ruff 检查 |
| 目录边界模糊  | 合并版目录边界表           |
| 规范查找困难  | 单一文档集中管理           |
| 违规处理无据  | 明确的违规清单和处理流程       |

## 使用指南

1. **阅读顺序**：建议先读 README.md 理解理念，再读本文档执行细节
2. **实施检查**：使用 `scripts/lint_check.py` 进行合规检查
3. **违规处理**：遵循 6.x 违规处理流程
4. **例外申请**：特殊场景按 6.5 例外机制申请

## 示例

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def hello():
    """打招呼函数"""
    print("你好，LNS！")
```

## 参考

| 规范        | 路径                                                                   |
| :-------- | :------------------------------------------------------------------- |
| LNS 体系总纲  | [README.md](./README.md)                                             |
| Agent 规范  | [specs/大模型规范/CBS-Agent.md](./specs/大模型规范/CBS-Agent.md)               |
| Skill 规范  | [specs/大模型规范/CBS-Agent-Skill.md](./specs/大模型规范/CBS-Agent-Skill.md)   |
| Memory 规范 | [specs/大模型规范/CBS-Agent-Memory.md](./specs/大模型规范/CBS-Agent-Memory.md) |

***

# LNS 项目标准规范 (LNS Project Standards)

**适用范围**: LNS 体系所有项目

***

## 目录

1. [核心原则](#1-核心原则)
2. [技术栈标准](#2-技术栈标准)
3. [命名与归档规范](#3-命名与归档规范)
4. [文件格式标准](#4-文件格式标准)
5. [合规检查清单](#5-合规检查清单)
6. [违规处理](#6-违规处理)
7. [相关规范](#7-相关规范)
8. [版本与变更管理](#8-版本与变更管理)
9. [实施指南](#9-实施指南)

***

## 1. 核心原则

### 1.1 机制与策略分离

| 层级                  | 职责      | 内容               |
| :------------------ | :------ | :--------------- |
| **策略层 (Policy)**    | 定义"做什么" | 标准、规范、约束         |
| **机制层 (Mechanism)** | 定义"怎么做" | 脚本实现、Skill、Agent |

**约束**：

- 文档仅定义"是什么"，不包含可执行代码
- 执行逻辑必须封装在脚本/Skill/Agent 中
- CBS 规范文档仅提供评分标准，不包含阻断逻辑

### 1.2 中文优先原则

**强制**：文件内容与命名（除工程工具兼容性要求外）必须使用中文。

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

### 1.3 单一真理 (SSOT)

信息只在一个地方定义，其他地方通过引用获取，严禁重复定义。

### 1.4 LNS 至上原则

**强制**：所有操作必须严格遵守 LNS 体系定义的标准与约束。

### 1.5 脚本与文档分离

#### 1.5.1 分离原则

| 要求       | 说明                          |
| :------- | :-------------------------- |
| **脚本独立** | 脚本必须存放于 `scripts/` 目录，不嵌入文档 |
| **文档引用** | 文档仅以 `scripts/*.py` 格式引用脚本  |
| **职责清晰** | 文档描述职责、输入、输出，不描述实现          |

#### 1.5.2 引用规范

```
正确：scripts/memory_create.py
错误：./scripts/create_memory.py（相对路径）
错误：create（模糊引用）
```

***

## 2. 技术栈标准

### 2.1 脚本语言

| 要求     | 标准                            |
| :----- | :---------------------------- |
| **语言** | Python >= 3.12                |
| **格式** | 仅 `.py` 文件                    |
| **头部** | 必须包含 `#!/usr/bin/env python3` |
| **依赖** | 使用 requirements.txt 声明        |

**禁止**：

- ❌ Shell/Batch/PowerShell 脚本
- ❌ Ruby/Perl 等其他脚本语言

### 2.2 数据库

**强制**：所有持久化存储必须使用 PostgreSQL + pgvector

| 组件         | 版本                  |
| :--------- | :------------------ |
| PostgreSQL | >= 14.0             |
| pgvector   | >= 0.5.0 (SQL-only) |

**补充说明**：

- 允许 Redis/Memcached 作为缓存层辅助存储
- 禁止使用非向量存储（如纯 MySQL、SQLite）作为唯一存储

### 2.3 配置文件

| 类型 | 格式        | 说明           |
| :- | :-------- | :----------- |
| 配置 | YAML/JSON | 优先使用 YAML    |
| 文档 | Markdown  | 使用 `.md` 扩展名 |

### 2.4 依赖管理

**requirements.txt 标准格式**：

```
# 注释使用中文
包名>=版本号
```

### 2.5 敏感信息处理

**强制**：

- API Key、密码、Token 使用环境变量
- 严禁提交 `.env` 文件
- 敏感信息加密存储

### 2.6 代码质量

**推荐工具**：

- ruff（代码格式化和检查）
- mypy（类型检查）
- pytest（测试框架）

**代码风格**：

- 遵循 PEP 8 规范
- 使用类型注解（Type Hints）
- 文档字符串使用 Google Style

### 2.7 脚本命名规则

| 命名模式                       | 职责范围     |
| :------------------------- | :------- |
| `*_create.py`              | 创建操作     |
| `*_query.py` / `*_read.py` | 读取查询操作   |
| `*_update.py`              | 更新修改操作   |
| `*_delete.py`              | 删除操作     |
| `*_search.py`              | 搜索操作     |
| `*_build.py`               | 构建/初始化操作 |
| `*_verify.py`              | 验证/检查操作  |
| `*_backup.py`              | 备份操作     |
| `*_restore.py`             | 恢复操作     |

**职责边界**：

- 单一职责：每个脚本只完成一个原子功能
- 无重叠：脚本之间功能无交集
- 可组合：支持通过组合完成复杂任务
- 可独立测试：每个脚本可独立运行和测试

**冲突仲裁**：
当两个脚本功能存在交集时，按以下规则仲裁：

1. 优先保留更通用的脚本
2. 专用脚本可调用通用脚本，不得反向调用
3. 无法判断时，由项目维护者决定
4. 仲裁结果记录到 `scripts/README.md`

### 2.8 脚本化强制要求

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

***

## 3. 命名与归档规范

### 3.1 命名规则

| 类型        | 命名风格        | 示例                      |
| :-------- | :---------- | :---------------------- |
| 目录/文件     | Kebab-case  | `workflows/`, `文档名称.md` |
| Python 脚本 | snake\_case | `memory_create.py`      |
| CBS 文档    | CBS-{中文}.md | `CBS-Agent-Skill.md`    |

### 3.2 目录结构

```
{project}/
├── README.md              # 体系总纲
├── STANDARDS.md           # 项目标准
├── agents/                # Agent 定义
├── specs/                 # 技术规范（如何写/如何实现）
├── standards/             # 行业标准（必须一致的要求）
├── rules/                 # 验证规则（是否符合要求）
├── workflows/             # 标准工作流
├── swarms/                # 智能体蜂群
├── knowledge/             # 领域知识
├── records/               # 运行记录
├── skills/                # 技能库
├── scripts/               # 自动化脚本
├── templates/             # 输出模板
└── tools/                 # 工具安装
```

### 3.3 目录边界（合并版）

| 目录             | 功能说明            | 允许内容                                  | 禁止内容                   | 使用场景                      | 边界冲突解决                                 |
| :------------- | :-------------- | :------------------------------------ | :--------------------- | :------------------------ | :------------------------------------- |
| **agents/**    | Agent 角色定义与行为约束 | Markdown 定义、`.meta/` 配置               | 可执行代码、数据文件             | 定义 Agent 角色、行为约束、触发条件     | 存储 Agent 运行时数据、日志 → 移至 records/        |
| **specs/**     | 定义结构与格式的技术规范    | CBS-\*.md 规范文档、结构模板                   | 可执行代码、业务数据             | 定义如何写/如何实现的技术规范、文档结构、代码组织 | 行业标准、协议规范 → 移至 standards/              |
| **standards/** | 由权威机构制定的行业统一准则  | 协议标准、数据格式标准、接口规范                      | 项目特定规范、可执行代码           | 定义行业必须一致的要求、协议标准、数据格式     | 项目特定规范 → 移至 specs/                     |
| **rules/**     | 可执行的具体判断逻辑      | 验证脚本、自动检查工具、automation/               | 纯规范文档（移至 specs/）       | 定义是否符合要求、验证逻辑、自动检查        | 规范定义 → 移至 specs/                       |
| **skills/**    | Skill 技能定义与脚本   | SKILL.md、scripts/、references/、assets/ | 非 Python 脚本、敏感数据       | 定义 Skill 能力、工作流、脚本工具      | 存储运行时状态、缓存 → 移至 records/               |
| **scripts/**   | 项目级自动化脚本        | Python 脚本 (.py)、requirements.txt      | Shell/Batch/PowerShell | 项目级维护脚本、CI/CD 脚本          | Skill 专用脚本 → 移至 skills/{name}/scripts/ |
| **knowledge/** | 领域知识与参考资料       | Markdown 文档、示例代码片段                    | 可执行脚本、生产数据             | 领域知识、技术文档、参考资料            | 项目规范、CBS 标准 → 移至 specs/                |
| **records/**   | 运行记录与审计报告       | 审计报告、会话日志、运行数据                        | 可执行代码、敏感配置             | 审计报告、会话日志、运行记录            | 规范文档、配置文件 → 移至 specs/                  |
| **workflows/** | 标准工作流定义         | 工作流 Markdown 文档                       | 可执行代码                  | 定义跨 Agent/Skill 协作流程      | 单一 Skill 内部流程 → 移至 skills/{name}/      |
| **swarms/**    | 智能体蜂群配置         | 蜂群定义、协作规则                             | 可执行代码                  | 多 Agent 协作配置、蜂群行为定义       | 单一 Agent 定义 → 移至 agents/               |
| **templates/** | 输出模板文件          | 模板 Markdown、配置模板                      | 可执行代码、业务数据             | 文档模板、代码模板、配置模板            | 最终输出文档 → 直接输出                          |
| **tools/**     | 工具安装与配置         | 安装脚本、工具配置                             | 业务数据、敏感信息              | 第三方工具安装、环境配置              | 项目代码、业务逻辑 → 移至对应目录                     |

### 3.4 Specs vs Standards vs Rules 定位

| 目录             | 定义                 | 描述内容             | 定位原则            |
| -------------- | ------------------ | ---------------- | --------------- |
| **specs/**     | **定义结构与格式的技术规范**   | 描述 **如何写/如何实现**  | 告诉你"应该怎么做才对"    |
| **standards/** | **由权威机构制定的行业统一准则** | 描述 **行业必须一致的要求** | 告诉你"必须这么做才符合行业" |
| **rules/**     | **可执行的具体判断逻辑**     | 描述 **是否符合要求**    | 自动检查你"做得对不对"    |

### 3.5 归档规则

| 文件类型     | 归档位置                         | 命名规则                                   |
| :------- | :--------------------------- | :------------------------------------- |
| Agent 定义 | agents/                      | `{name}-agent.md` 或 `{name}/{name}.md` |
| CBS 规范   | specs/{领域}/                  | `CBS-{中文描述}.md`                        |
| 技术规范     | specs/{领域}/                  | `{描述}.md`                              |
| 行业标准     | standards/{领域}/              | `{标准名称}.md`                            |
| Skill 定义 | skills/{skill-name}/         | `SKILL.md`                             |
| Skill 脚本 | skills/{skill-name}/scripts/ | `snake_case.py`                        |
| 验证脚本     | rules/automation/linters/    | `snake_case.py`                        |
| 项目脚本     | scripts/                     | `snake_case.py`                        |
| 领域知识     | knowledge/{领域}/              | `{主题}.md`                              |
| 审计报告     | records/audit\_reports/      | `审计报告_{对象}_{日期}.md`                    |
| 会话日志     | records/chat/{年-月}/          | `{日期}-{序号}-{主题}/`                      |
| 工作流定义    | workflows/                   | `{工作流名称}.md`                           |
| 蜂群配置     | swarms/{swarm-name}/         | `SWARM.md`                             |
| 输出模板     | templates/                   | `{中文描述}模板.md`                          |
| 工具配置     | tools/{tool-name}/           | `README.md`、安装脚本                       |

***

## 4. 文件格式标准

### 4.1 文件编码

**强制**：所有文件必须使用 UTF-8 without BOM 编码

**禁止**：GBK、UTF-8 with BOM、其他编码

### 4.2 自描述原则

每个一级目录必须包含 `README.md`，且必须包含以下六个标准章节：

|  序号 | 章节名称      | 说明             |
| :-: | :-------- | :------------- |
|  1  | **概述**    | 定义目录职责与适用范围    |
|  2  | **背景**    | 说明产生该目录的历史原因   |
|  3  | **解决的问题** | 描述该目录要解决的核心问题  |
|  4  | **使用指南**  | 提供目录的使用方法和注意事项 |
|  5  | **示例**    | 包含典型使用场景和代码示例  |
|  6  | **参考**    | 引用相关标准和规范文档    |

***

## 5. 合规检查清单

### 5.1 脚本检查

- [ ] Python 文件 (.py)
- [ ] Python >= 3.12
- [ ] 包含 `#!/usr/bin/env python3`
- [ ] 遵循 PEP 8 规范
- [ ] 包含文档字符串

### 5.2 文档检查

- [ ] UTF-8 without BOM 编码
- [ ] 符合命名规范
- [ ] 脚本使用 `scripts/*.py` 引用
- [ ] 文档包含职责描述和调用示例

### 5.3 Skill/Agent 检查

| 类型        | 规范引用                                |
| :-------- | :---------------------------------- |
| **Skill** | 遵循 `specs/大模型规范/CBS-Agent-Skill.md` |
| **Agent** | 遵循 `specs/大模型规范/CBS-Agent.md`       |

***

## 6. 违规处理

### 6.1 严重违规（阻止合并）

- ❌ 使用非 Python 脚本
- ❌ Python 版本 < 3.12
- ❌ 违反 Skill/Agent 规范（参见 CBS 文档）
- ❌ 使用非 PostgreSQL 数据库
- ❌ 文件编码非 UTF-8 without BOM
- ❌ 提交敏感信息

### 6.2 处理流程

1. **标记违规** → 代码审查中标记
2. **创建 Issue** → 记录详情和修复计划
3. **制定方案** → 按违规类型制定修复方案
4. **执行修复** → 在指定时间内完成
5. **验证合规** → 重新检查确保合规

***

## 6.3 例外处理机制

### 6.3.1 例外申请场景

以下情况可申请例外：

| 场景        | 示例              | 有效期   |
| :-------- | :-------------- | :---- |
| **技术兼容性** | 嵌入式工具强制要求特定脚本语言 | 长期    |
| **临时调试**  | 一次性调试脚本         | 单次    |
| **外部依赖**  | 第三方工具的配置文件      | 按依赖周期 |
| **历史兼容**  | 老项目迁移时的过渡方案     | 有限期   |

### 6.3.2 申请流程

1. **提交 Issue** → 说明违规原因和替代方案
2. **评审** → 由维护者评估是否批准
3. **记录** → 获批后记录到 `EXCEPTIONS.md`
4. **执行** → 在批准范围内实施

### 6.3.3 例外记录格式

```markdown
## 例外记录

| 日期 | 申请人 | 违规条款 | 原因 | 有效期 | 批准人 |
|:---|:---|:---|:---|:---|:---|
| 2026-01-15 | 张三 | Python>=3.14 | 嵌入式设备限制 | 长期 | 李四 |
```

### 6.3.4 例外限制

- 例外不得违反 L1（README）核心原则
- 例外需明确有效期，到期必须合规或续期
- 累计 3 次违规未申请例外，触发强制合规审查

***

## 7. 相关规范

| 规范        | 路径                                                                   |
| :-------- | :------------------------------------------------------------------- |
| LNS 体系总纲  | [README.md](./README.md)                                             |
| Agent 规范  | [specs/大模型规范/CBS-Agent.md](./specs/大模型规范/CBS-Agent.md)               |
| Skill 规范  | [specs/大模型规范/CBS-Agent-Skill.md](./specs/大模型规范/CBS-Agent-Skill.md)   |
| Memory 规范 | [specs/大模型规范/CBS-Agent-Memory.md](./specs/大模型规范/CBS-Agent-Memory.md) |

***

## 8. 版本与变更管理

### 8.1 版本管理原则

**强制**：版本信息统一管理，组件文档不展示版本。

| 信息类型         | 存放位置                            | 说明           |
| :----------- | :------------------------------ | :----------- |
| **工程版本号**    | `README.md`                     | 项目唯一官方版本     |
| **变更记录**     | `CHANGELOG.md`                  | 详细变更记录       |
| **CBS 规范版本** | Front Matter `metadata.version` | 仅 CBS 规范文档允许 |

### 8.2 版本号规范

| 版本格式                 | 说明     |
| :------------------- | :----- |
| `v主版本.次版本.修订号`       | 完整版本格式 |
| `vMAJOR.MINOR.PATCH` | 语义化版本  |

### 8.3 组件文档版本约束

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

### 8.4 变更分类

| 变更类型         | 说明           | 记录位置         |
| :----------- | :----------- | :----------- |
| **Breaking** | 重大变更，可能影响兼容性 | CHANGELOG.md |
| **Feature**  | 新功能添加        | CHANGELOG.md |
| **Fix**      | 问题修复         | CHANGELOG.md |
| **Optimize** | 优化改进         | CHANGELOG.md |

### 8.5 变更记录要求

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

### 8.6 合规检查

- [ ] CBS 规范文档版本信息在 Front Matter `metadata.version`
- [ ] 非CBS组件文档无独立版本信息
- [ ] 版本信息指向项目 `README.md` / `CHANGELOG.md`

***

## 9. 实施指南

### 9.1 推荐的 CI 检查脚本

在项目根目录创建 `.github/workflows/lint.yml`：

```yaml
name: LNS 合规检查
on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: 设置 Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: 安装依赖
        run: pip install ruff ruff-lint
      - name: 运行 ruff 检查
        run: ruff check .
      - name: 检查文件编码
        run: python scripts/check_encoding.py
```

### 9.2 推荐的 ruff 配置

在项目根目录创建 `ruff.toml`：

```toml
# 基础配置
line-length = 120
target-version = "py312"

# 忽略规则
ignore = [
    "E501",  # 行长度由 black 处理
]

# 规则启用
select = [
    "E",     # pycodestyle errors
    "W",     # pycodestyle warnings
    "F",     # pyflakes
    "I",     # isort
    "N",     # pep8-naming
]
```

### 9.3 pre-commit hook 配置

创建 `.pre-commit-config.yaml`：

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

### 9.4 新项目应用 LNS

1. **复制项目模板**
   ```bash
   git clone https://github.com/your-org/lns-project-template.git your-project
   ```
2. **安装依赖**
   ```bash
   cd your-project
   pip install -r requirements.txt
   ```
3. **初始化项目**
   ```bash
   python scripts/init_project.py --name "你的项目名"
   ```
4. **验证合规**
   ```bash
   ruff check .
   python scripts/lint_check.py
   ```

### 9.5 老项目迁移指南

1. **评估阶段**
   - 运行 `scripts/audit_project.py` 生成审计报告
   - 识别不符合规范的文件和代码
2. **规划阶段**
   - 根据审计报告制定迁移计划
   - 优先处理高优先级违规（P0/P1）
3. **执行阶段**
   - 分批迁移，每批后运行合规检查
   - 记录无法立即修复的违规，申请例外
4. **验证阶段**
   - 所有违规修复或申请例外
   - 运行完整 CI 检查确认通过

### 9.6 审计频率建议

| 项目类型 | 审计频率 | 说明       |
| :--- | :--- | :------- |
| 新项目  | 每周   | 早期发现早期修复 |
| 活跃项目 | 每月   | 常规维护     |
| 稳定项目 | 每季度  | 确认持续合规   |
| 老旧项目 | 迁移时  | 一次性审计    |

### 9.7 日常开发流程

| 阶段 | 动作 | 检查点 |
|:---|:---|:---|
| **编码前** | 查看 CBS 规范 | 确保符合评分标准 |
| **编码中** | 使用中文注释 | 遵循中文优先原则 |
| **提交前** | 运行 ruff check | 格式和语法检查 |
| **合并前** | CI 检查通过 | 完整合规验证 |

### 9.8 scripts/lint_check.py 参考实现

```python
#!/usr/bin/env python3
"""LNS 合规检查脚本"""

import sys
from pathlib import Path

def check_encoding(file_path):
    """检查文件编码"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            f.read()
        return True
    except UnicodeDecodeError:
        return False

def check_main():
    """主检查逻辑"""
    issues = []
    for md_file in Path('.').rglob('*.md'):
        if not check_encoding(md_file):
            issues.append(f"编码错误: {md_file}")
    
    if issues:
        print("发现以下问题:")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    print("✓ 所有文件编码检查通过")
    return 0

if __name__ == '__main__':
    sys.exit(check_main())
```

