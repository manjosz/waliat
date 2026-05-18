---
name: pg-skl-codex-java
description: "WHEN 需要编写 Java 代码、检查代码质量、执行 Java 项目审计 THEN 使用此 Skill，基于 PANGGOU 体系提供完整的 Java 编码标准、代码检查工具和项目模板"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [java, coding-standard, code-quality, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: [panggou-compliance-checker, pg-skl-codex-python]
---

# Java Codex

## When to Use

### 显式触发条件
- **编写新的 Java 代码时**：从头创建新的 Java 类或项目
- **检查现有 Java 代码是否符合规范时**：对现有代码进行合规性检查
- **初始化新的 Java 项目时**：使用模板创建符合规范的项目结构
- **审计 Java 代码质量时**：对代码库进行全面的质量评估

### 隐式触发条件
- **检测到 `.java` 文件被修改或创建时**：自动进行基本检查
- **git 提交前阶段**：在提交前运行代码检查
- **PR/Code Review 阶段**：作为代码审核的一部分
- **CI/CD 流水线中**：在持续集成过程中运行

## Overview

提供 PANGGOU 体系下 Java 开发的完整标准，包括：
- **编码规范**：Java >= 17、UTF-8 without BOM、PascalCase 文件命名
- **代码风格**：Google Java Style Guide 完整支持
- **文档规范**：Javadoc 文档字符串
- **质量工具**：Maven/Gradle、Checkstyle、SpotBugs、PMD
- **项目模板**：快速开始的模板和示例

## References

### 详细规范文档
- **[Java 编码规范](references/coding-standards.md)**：完整编码标准（包含所有规范、约束、工具使用说明）

### 规范内容索引

| 章节 | 内容 | 触发条件 |
|------|------|----------|
| [§1 版本和编码要求](references/coding-standards.md#1-版本和编码要求) | Java >= 17、UTF-8 without BOM | 创建/修改文件时 |
| [§2 文件命名规范](references/coding-standards.md#2-文件命名规范) | PascalCase 文件命名 | 创建/重命名文件时 |
| [§3 命名规则](references/coding-standards.md#3-命名规则) | 类、方法、变量命名规范 | 编写代码时 |
| [§4 Javadoc 文档](references/coding-standards.md#4-javadoc-文档) | Javadoc 文档字符串 | 编写 API 时 |
| [§5 Google Java Style](references/coding-standards.md#5-google-java-style-guide) | 完整代码风格指南 | 编码时 |

## Verification

### 验证命令
```bash
# Maven 项目
mvn checkstyle:check
mvn spotbugs:check
mvn pmd:check

# Gradle 项目
gradle check
gradle spotbugsMain
gradle pmdMain
```

### 必须通过的检查清单
详见 [coding-standards.md - Verification](references/coding-standards.md#verification)

## Scripts

| 脚本名 | 功能 | 触发时机 |
|--------|------|----------|
| `check_java.py` | 快速检查单个文件 | 编码中、文件保存后 |
| `full_check.py` | 完整项目检查 | 编码后、提交前、合并前 |

详细脚本说明：见 [coding-standards.md - 脚本说明](references/coding-standards.md#6-代码质量工具)

## Resources

### 模板和示例
- [代码模板](templates/) - 快速开始的模板
- [示例代码](examples/) - 符合规范的示例

### 配置文件
- [checkstyle.xml](configs/checkstyle.xml) - Checkstyle 检查配置
- [spotbugs-exclude.xml](configs/spotbugs-exclude.xml) - SpotBugs 排除配置
- [pmd-ruleset.xml](configs/pmd-ruleset.xml) - PMD 规则配置

### 相关文档
- [PANGGOU 项目标准规范](../../PANGGOU.md) - 项目级标准
- [Java 编码规范](references/coding-standards.md) - 完整编码标准
