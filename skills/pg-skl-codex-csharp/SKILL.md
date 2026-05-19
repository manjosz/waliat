---
name: pg-skl-codex-csharp
description: "WHEN 需要编写 C# 代码、检查代码质量、执行 C# 项目审计 THEN 使用此 Skill，基于 PANGGOU 体系提供完整的 C# 编码标准、代码检查工具和项目模板"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [csharp, dotnet, coding-standard, code-quality, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [dotnet_executor, filesystem]
    related_skills: [panggou-compliance-checker, pg-skl-codex-python]
---

# C# Codex

## When to Use

### 显式触发条件
- **编写新的 C# 代码时**：从头创建新的 C# 模块或项目
- **检查现有 C# 代码是否符合规范时**：对现有代码进行合规性检查
- **初始化新的 C# 项目时**：使用模板创建符合规范的项目结构
- **审计 C# 代码质量时**：对代码库进行全面的质量评估

### 隐式触发条件
- **检测到 `.cs` 文件被修改或创建时**：自动进行基本检查
- **git 提交前阶段**：在提交前运行代码检查
- **PR/Code Review 阶段**：作为代码审核的一部分
- **CI/CD 流水线中**：在持续集成过程中运行

### 代码质量工具触发场景

#### dotnet format 触发场景
- **文件保存时**：IDE 中保存 `.cs` 文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **PR 审查时**：作为代码审核的一部分
- **手动触发**：编码完成后、代码审查前、提交前

#### StyleCop 触发场景
- **IDE 中实时检查**：Visual Studio 或 Rider 保存时
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：作为质量门禁的一部分
- **代码审查时**：作为审核内容之一
- **手动触发**：重构前、API 变更前

#### xUnit 触发场景
- **CI/CD 流水线**：每次提交自动运行
- **PR 检查**：合并前必须通过测试
- **Git 提交前**：可选的预提交钩子
- **代码保存后**：IDE 中运行相关测试
- **手动触发**：开发过程中、重构后、发布前

## Overview

提供 PANGGOU 体系下 C# 开发的完整标准，包括：
- **编码规范**：.NET >= 8.0、UTF-8 without BOM、PascalCase 文件命名
- **代码风格**：Microsoft C# 编码约定完整支持
- **类型注解**：静态类型强制要求
- **文档规范**：XML 文档注释
- **质量工具**：dotnet format、StyleCop、xUnit
- **项目模板**：快速开始的模板和示例

## References

### 详细规范文档
- **[C# 编码规范](references/coding-standards.md)**：完整编码标准（包含所有规范、约束、工具使用说明）

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 版本和编码要求](references/coding-standards.md#1-版本和编码要求) | .NET >= 8.0、UTF-8 without BOM | 创建/修改文件时 |
| [§1.3 文件命名规范](references/coding-standards.md#13-文件命名规范强制) | PascalCase 文件命名 | 创建/重命名文件时 |
| [§3 命名规则](references/coding-standards.md#3-命名规则) | 函数、类、变量命名规范 | 编写代码时 |
| [§6 文档注释](references/coding-standards.md#6-文档注释) | XML 文档注释 | 编写 API 时 |
| [§7 Microsoft C# 编码约定](references/coding-standards.md#7-microsoft-c-编码约定完整支持) | 完整编码约定支持 | 编码时 |
| [§12.1 dotnet format](references/coding-standards.md#121-dotnet-format---代码格式化和检查) | dotnet format 使用说明和触发条件 | dotnet format 检查时 |
| [§12.2 StyleCop](references/coding-standards.md#122-stylecop---静态代码检查) | StyleCop 使用说明和触发条件 | StyleCop 检查时 |
| [§12.3 xUnit](references/coding-standards.md#123-xunit---测试框架) | xUnit 使用说明和触发条件 | xUnit 测试时 |

## Verification

### 验证命令
```bash
# 快速验证
dotnet format --verify-no-changes

# 完整验证
dotnet build --no-incremental
dotnet test
dotnet format --verify-no-changes

# 仅格式化验证
dotnet format --check
```

### 必须通过的检查清单
详见 [coding-standards.md - Verification](references/coding-standards.md#verification)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `check_csharp.py` | 快速检查单个文件 | 编码中、文件保存后 |
| `full_check.py` | 完整项目检查 | 编码后、提交前、合并前 |
| `format_code.py` | 自动格式化代码 | 编码后、格式化需求时 |

详细脚本说明：见 [coding-standards.md - 脚本说明](references/coding-standards.md#12-代码质量工具)

## Resources

### 模板和示例
- [代码模板](templates/) - 快速开始的模板
- [示例代码](examples/) - 符合规范的示例

### 配置文件
- [.editorconfig](configs/.editorconfig) - 编辑器配置
- [.stylecop.json](configs/.stylecop.json) - StyleCop 检查配置

### 相关文档
- [PANGGOU 项目标准规范](../../PANGGOU.md) - 项目级标准
- [C# 编码规范](references/coding-standards.md) - 完整编码标准
