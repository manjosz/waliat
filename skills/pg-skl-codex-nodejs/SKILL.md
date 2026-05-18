---
name: pg-skl-codex-nodejs
description: "WHEN 需要编写 Node.js 代码、检查代码质量、执行 JavaScript/TypeScript 项目审计 THEN 使用此 Skill，基于 PANGGOU 体系提供完整的 Node.js 编码标准、代码检查工具和项目模板"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [nodejs, javascript, typescript, coding-standard, code-quality, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: [panggou-compliance-checker, pg-skl-codex-python]
---

# Node.js Codex

## When to Use

### 显式触发条件
- **编写新的 Node.js 代码时**：从头创建新的 JavaScript/TypeScript 模块或项目
- **检查现有 Node.js 代码是否符合规范时**：对现有代码进行合规性检查
- **初始化新的 Node.js 项目时**：使用模板创建符合规范的项目结构
- **审计 Node.js 代码质量时**：对代码库进行全面的质量评估

### 隐式触发条件
- **检测到 `.js` / `.ts` 文件被修改或创建时**：自动进行基本检查
- **git 提交前阶段**：在提交前运行代码检查
- **PR/Code Review 阶段**：作为代码审核的一部分
- **CI/CD 流水线中**：在持续集成过程中运行

### 代码质量工具触发场景

#### ESLint 触发场景
- **文件保存时**：IDE 中保存文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **PR 审查时**：作为代码审核的一部分
- **手动触发**：编码完成后、代码审查前、提交前

#### Prettier 触发场景
- **文件保存时**：IDE 中保存文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **手动触发**：代码格式化需求时

#### Jest 触发场景
- **CI/CD 流水线**：每次提交自动运行
- **PR 检查**：合并前必须通过测试
- **Git 提交前**：可选的预提交钩子
- **代码保存后**：IDE 中运行相关测试
- **手动触发**：开发过程中、重构后、发布前

## Overview

提供 PANGGOU 体系下 Node.js 开发的完整标准，包括：
- **编码规范**：Node.js >= 18、UTF-8 without BOM、camelCase/kebab-case 文件命名
- **代码风格**：ESLint + Prettier 完整支持
- **类型支持**：TypeScript >= 5.0 完整支持
- **文档规范**：JSDoc 文档字符串
- **质量工具**：ESLint、Prettier、Jest
- **项目模板**：快速开始的模板和示例

## References

### 详细规范文档
- **[JavaScript/TypeScript 编码规范](references/coding-standards.md)**：完整编码标准（包含所有规范、约束、工具使用说明）

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 版本和编码要求](references/coding-standards.md#1-版本和编码要求) | Node.js >= 18、UTF-8 without BOM | 创建/修改文件时 |
| [§2 文件命名规范](references/coding-standards.md#2-文件命名规范) | camelCase/kebab-case 文件命名 | 创建/重命名文件时 |
| [§3 命名规则](references/coding-standards.md#3-命名规则) | 函数、类、变量命名规范 | 编写代码时 |
| [§4 JSDoc 文档](references/coding-standards.md#4-jsdoc-文档) | JSDoc 文档字符串 | 编写 API 时 |
| [§5 ESLint + Prettier](references/coding-standards.md#5-eslint--prettier) | 代码风格配置 | 编码时 |

## Verification

### 验证命令
```bash
# 代码检查
npm run lint

# 代码格式化
npm run format

# 类型检查
npm run type-check

# 完整检查
npm run full-check

# 测试
npm test
```

### 必须通过的检查清单
详见 [coding-standards.md - Verification](references/coding-standards.md#verification)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `check_nodejs.py` | 快速检查单个文件 | 编码中、文件保存后 |
| `full_check.py` | 完整项目检查 | 编码后、提交前、合并前 |
| `format_code.py` | 自动格式化代码 | 编码后、格式化需求时 |

详细脚本说明：见 [coding-standards.md - 脚本说明](references/coding-standards.md#6-代码质量工具)

## Resources

### 模板和示例
- [代码模板](templates/) - 快速开始的模板
- [示例代码](examples/) - 符合规范的示例

### 配置文件
- [.eslintrc.json](configs/.eslintrc.json) - ESLint 检查配置
- [.prettierrc](configs/.prettierrc) - Prettier 格式化配置
- [tsconfig.json](configs/tsconfig.json) - TypeScript 类型检查配置

### 相关文档
- [PANGGOU 项目标准规范](../../PANGGOU.md) - 项目级标准
- [JavaScript/TypeScript 编码规范](references/coding-standards.md) - 完整编码标准
