---
name: wl-skl-project-init
description: "WHEN 需要初始化一个符合 工程规范的新项目 THEN 使用此 Skill，自动创建目录结构、生成模板文件、初始化配置等"
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  version: "1.0.0"
  hermes:
    tags: [project-setup, template, 本工程]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
---

# 本项目初始化器

## When to Use
- 需要从零创建一个符合 工程规范的新项目时
- 为现有项目添加 工程标准目录结构时

## Overview
自动创建符合 工程规范的项目目录结构，包括：
- 标准 本工程 目录（agents/, specs/, rules/, skills/, scripts/ 等）
- README.md 和 AGENTS.md 模板
- CI/CD 配置模板
- ruff.toml 配置
- requirements.txt

## Step-by-Step Instructions
1. **指定项目根目录**：确定新项目的根路径
2. **运行初始化**：执行 `init_project.py` 脚本
3. **填写配置**：根据提示填写项目元数据（名称、描述等）
4. **验证结构**：确认目录和模板文件正确生成

## Constraints & Boundaries
- 必须在空目录或允许覆盖的目录中运行
- 不会删除现有文件，仅在缺失时创建
- 项目名称必须符合工程 命名规范

## Verification
- 所有标准 本工程 目录都已创建
- 所有必要的模板文件都已生成
- 生成的文件符合 UTF-8 without BOM 编码

## Script Reference

### init_project.py

初始化符合工程规范的新项目，创建标准目录结构和模板文件。

**参数：**
- `--target`：项目目标路径（必填）
- `--name`：项目名称（必填）
- `--description`：项目描述（可选，默认："一个符合工程规范的项目"）

**示例：**
```bash
python scripts/init_project.py --target ../new-project --name my-project --description "我的新项目"
```

**输出：**
- 创建标准目录：agents/, specs/, rules/, skills/, scripts/, tests/, docs/, assets/, third-party/
- 创建模板文件：README.md, requirements.txt, .gitignore
- 控制台输出创建结果

## Resources
- [本项目标准规范](../../AGENTS.md)
- [项目模板](../../templates/)
