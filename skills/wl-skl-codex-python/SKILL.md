---
name: wl-skl-codex-python
description: "WHEN 需要编写 Python 代码、检查代码质量、执行 Python 项目审计 THEN 使用此 Skill，基于 本体系提供完整的 Python 编码标准、代码检查工具和项目模板"
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  version: "1.0.0"
  hermes:
    tags: [python, coding-standard, code-quality, 本工程]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: [wl-skl-compliance-checker]
---

# Python Codex

## When to Use

### 显式触发条件
- **编写新的 Python 代码时**：从头创建新的 Python 模块或项目
- **检查现有 Python 代码是否符合规范时**：对现有代码进行合规性检查
- **初始化新的 Python 项目时**：使用模板创建符合规范的项目结构
- **审计 Python 代码质量时**：对代码库进行全面的质量评估

### 隐式触发条件
- **检测到 `.py` 文件被修改或创建时**：自动进行基本检查
- **git 提交前阶段**：在提交前运行代码检查
- **PR/Code Review 阶段**：作为代码审核的一部分
- **CI/CD 流水线中**：在持续集成过程中运行

### 代码质量工具触发场景

#### ruff 触发场景
- **文件保存时**：IDE 中保存 `.py` 文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **PR 审查时**：作为代码审核的一部分
- **手动触发**：编码完成后、代码审查前、提交前

#### mypy 触发场景
- **IDE 中实时检查**：VS Code 等 IDE 保存时
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：作为质量门禁的一部分
- **代码审查时**：作为审核内容之一
- **手动触发**：重构前、API 变更前、类型注解学习

#### pytest 触发场景
- **CI/CD 流水线**：每次提交自动运行
- **PR 检查**：合并前必须通过测试
- **Git 提交前**：可选的预提交钩子
- **代码保存后**：IDE 中运行相关测试
- **手动触发**：开发过程中、重构后、发布前

## Overview

提供 本体系下 Python 开发的完整标准，包括：
- **编码规范**：Python >= 3.14、UTF-8 without BOM、snake_case 文件命名
- **代码风格**：PEP 8 完整支持
- **类型注解**：Type Hints 强制要求
- **文档规范**：Google Style 文档字符串
- **质量工具**：ruff、mypy、pytest
- **项目模板**：快速开始的模板和示例

## Step-by-Step Instructions
1. **新建项目**（如需）：运行 `python scripts/check_python.py --init PROJ` 初始化项目结构
2. **编写代码**：遵循 PEP 8 规范和类型注解要求编写 Python 代码
3. **格式化代码**：运行 `python scripts/format_code.py FILE` 自动格式化
4. **类型检查**：运行 `python scripts/type_check.py FILE` 检查类型注解完整性
5. **完整检查**：运行 `python scripts/full_check.py DIR` 全量合规审计
6. **修复问题**：根据检查报告修复问题后重新验证

## References

### 详细规范文档
- **[Python 编码规范](references/coding-standards.md)**：完整编码标准（包含所有规范、约束、工具使用说明）

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 版本和编码要求](references/coding-standards.md#1-版本和编码要求) | Python >= 3.14、UTF-8 without BOM | 创建/修改文件时 |
| [§1.3 文件命名规范](references/coding-standards.md#13-文件命名规范强制) | snake_case 文件命名 | 创建/重命名文件时 |
| [§3 命名规则](references/coding-standards.md#3-命名规则) | 函数、类、变量命名规范 | 编写代码时 |
| [§5 类型注解](references/coding-standards.md#5-类型注解) | Type Hints 要求 | 编写函数时 |
| [§6 文档字符串](references/coding-standards.md#6-文档字符串) | Google Style 文档字符串 | 编写 API 时 |
| [§7 PEP 8 编码规范](references/coding-standards.md#7-pep-8-编码规范完整支持) | 完整 PEP 8 支持 | 编码时 |
| [§12.1 ruff](references/coding-standards.md#121-ruff---代码格式化和检查) | ruff 使用说明和触发条件 | ruff 检查时 |
| [§12.2 mypy](references/coding-standards.md#122-mypy---静态类型检查) | mypy 使用说明和触发条件 | mypy 检查时 |
| [§12.3 pytest](references/coding-standards.md#123-pytest---测试框架) | pytest 使用说明和触发条件 | pytest 测试时 |

## Verification

### 验证命令
```bash
# 快速验证
python scripts/check_python.py your_file.py

# 完整验证
python scripts/full_check.py

# 仅类型验证
python scripts/type_check.py

# 格式化验证
python scripts/format_code.py --check
```

### 必须通过的检查清单
详见 [coding-standards.md - Verification](references/coding-standards.md#verification)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `check_python.py` | 快速检查单个文件 | 编码中、文件保存后 |
| `full_check.py` | 完整项目检查 | 编码后、提交前、合并前 |
| `format_code.py` | 自动格式化代码 | 编码后、格式化需求时 |
| `type_check.py` | 类型注解检查 | 类型检查需求时、CI 中 |

详细脚本说明：见 [coding-standards.md - 脚本说明](references/coding-standards.md#12-代码质量工具)

## Resources

### 模板和示例
- [代码模板](templates/) - 快速开始的模板
- [示例代码](examples/) - 符合规范的示例

### 配置文件
- [ruff.toml](configs/ruff.toml) - ruff 检查配置
- [mypy.ini](configs/mypy.ini) - mypy 类型检查配置
- [pytest.ini](configs/pytest.ini) - pytest 测试配置

### 相关文档
- [本项目标准规范](../../AGENTS.md) - 项目级标准
- [Python 编码规范](references/coding-standards.md) - 完整编码标准
