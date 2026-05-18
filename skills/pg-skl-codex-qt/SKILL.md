---
name: pg-skl-codex-qt
description: "WHEN 需要编写 Qt/C++ 代码、检查代码质量、执行 Qt 项目审计 THEN 使用此 Skill，基于 PANGGOU 体系提供完整的 Qt 编码标准、代码检查工具和项目模板"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [qt, cpp, coding-standard, code-quality, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem]
    related_skills: [panggou-compliance-checker, pg-skl-codex-python, cpp-universal-coding-standard]
---

# Qt Codex

## When to Use

### 显式触发条件
- **编写新的 Qt/C++ 代码时**：从头创建新的 Qt 类或模块
- **检查现有 Qt 代码是否符合规范时**：对现有代码进行合规性检查
- **初始化新的 Qt 项目时**：使用模板创建符合规范的项目结构
- **审计 Qt 代码质量时**：对代码库进行全面的质量评估

### 隐式触发条件
- **检测到 `.cpp`、`.h`、`.qml` 文件被修改或创建时**：自动进行基本检查
- **git 提交前阶段**：在提交前运行代码检查
- **PR/Code Review 阶段**：作为代码审核的一部分
- **CI/CD 流水线中**：在持续集成过程中运行

### 代码质量工具触发场景

#### clang-format 触发场景
- **文件保存时**：IDE 中保存 `.cpp`、`.h` 文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **手动触发**：编码完成后、代码审查前、提交前

#### clang-tidy 触发场景
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：作为质量门禁的一部分
- **代码审查时**：作为审核内容之一
- **手动触发**：重构前、API 变更前

#### qmllint 触发场景
- **QML 文件保存时**：IDE 中保存 `.qml` 文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **手动触发**：QML 编码完成后

## Overview

提供 PANGGOU 体系下 Qt/C++ 开发的完整标准，包括：
- **编码规范**：Qt 6 / C++17、UTF-8 without BOM、Qt 命名风格
- **文件命名**：snake_case 源文件、PascalCase 类名
- **信号与槽**：Qt5 新语法（函数指针）优先
- **文档规范**：Doxygen 文档字符串
- **质量工具**：clang-format、clang-tidy、qmllint
- **项目模板**：CMake + Qt Quick 模板

## References

### 详细规范文档
- **[Qt 编码规范](references/coding-standards.md)**：完整编码标准（包含所有规范、约束、工具使用说明）

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 版本和编码要求](references/coding-standards.md#1-版本和编码要求) | Qt >= 6、C++17、UTF-8 without BOM | 创建/修改文件时 |
| [§2 文件命名规范](references/coding-standards.md#2-文件命名规范) | snake_case 源文件、PascalCase 类名 | 创建/重命名文件时 |
| [§3 命名规则](references/coding-standards.md#3-命名规则) | 类、方法、变量、信号/槽命名规范 | 编写代码时 |
| [§4 Qt 特性规范](references/coding-standards.md#4-qt-特性规范) | 信号与槽、属性系统、内存管理 | 使用 Qt 特性时 |
| [§5 Doxygen 文档](references/coding-standards.md#5-doxygen-文档) | Doxygen 文档字符串 | 编写 API 时 |
| [§6 CMake 规范](references/coding-standards.md#6-cmake-规范) | CMake 构建配置 | 管理构建系统时 |

## Verification

### 验证命令
```bash
# 代码格式化检查
clang-format --dry-run --Werror src/**/*.cpp src/**/*.h

# 静态分析
clang-tidy src/**/*.cpp -- -std=c++17 -I./include

# QML 检查
qmllint ui/**/*.qml

# CMake 构建检查
cmake --build build --target all
```

### 必须通过的检查清单
详见 [coding-standards.md - Verification](references/coding-standards.md#verification)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `check_qt.py` | 快速检查单个文件 | 编码中、文件保存后 |
| `full_check.py` | 完整项目检查 | 编码后、提交前、合并前 |
| `format_code.py` | 自动格式化代码 | 编码后、格式化需求时 |

详细脚本说明：见 [coding-standards.md - 代码质量工具](references/coding-standards.md#7-代码质量工具)

## Resources

### 相关文档
- [PANGGOU 项目标准规范](../../PANGGOU.md) - 项目级标准
- [Qt 编码规范](references/coding-standards.md) - 完整编码标准
