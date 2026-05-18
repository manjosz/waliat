---
name: panggou-project-init
description: "WHEN 需要初始化一个符合 PANGGOU 规范的新项目 THEN 使用此 Skill，自动创建目录结构、生成模板文件、初始化配置等"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [project-setup, template, panggou]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
---

# PANGGOU 项目初始化器

## When to Use
- 需要从零创建一个符合 PANGGOU 规范的新项目时
- 为现有项目添加 PANGGOU 标准目录结构时

## Overview
自动创建符合 PANGGOU 规范的项目目录结构，包括：
- 标准 PANGGOU 目录（agents/, specs/, rules/, skills/, scripts/ 等）
- README.md 和 PANGGOU.md 模板
- CI/CD 配置模板
- ruff.toml 配置
- requirements.txt

## Step-by-Step Instructions
1. **指定项目根目录**：确定新项目的根路径
2. **运行初始化**：执行 `init_project.py` 脚本
3. **填写配置**：根据提示填写项目元数据（名称、描述等）
4. **验证结构**：确认目录和模板文件正确生成

## ⚠️ CRITICAL: Constraints & Boundaries
- 必须在空目录或允许覆盖的目录中运行
- 不会删除现有文件，仅在缺失时创建
- 项目名称必须符合 PANGGOU 命名规范

## Verification
- 所有标准 PANGGOU 目录都已创建
- 所有必要的模板文件都已生成
- 生成的文件符合 UTF-8 without BOM 编码

## Script Reference
| 脚本名 | 功能 |
|--------|------|
| `init_project.py` | 初始化符合 PANGGOU 规范的项目 |

## Resources
- [PANGGOU 项目标准规范](../../PANGGOU.md)
- [项目模板](../../templates/)
