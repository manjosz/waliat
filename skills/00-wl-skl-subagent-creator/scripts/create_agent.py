#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Creator - 纯调度脚本
创建符合 Agent 规范的目录结构和文件。
目录结构定义来自 specs.md，本脚本仅负责文件读写操作。
"""

import sys
import argparse
import re
from pathlib import Path

# 默认配置（基于 specs.md §2.1）
MANDATORY_FILE = "AGENTS.md"
OPTIONAL_DIRS = ["prompts", "scripts", "tests", "assets", ".meta"]
NAMING_PATTERN = r'^[a-z0-9]+(-[a-z0-9]+)*$'

AGENTS_ROOT = Path(__file__).parent.parent.parent.parent / "agents"


def validate_name(name):
    """验证 Agent 名称是否符合 kebab-case 规范"""
    return bool(re.match(NAMING_PATTERN, name)) and 1 <= len(name) <= 63


def create_agent(name, title, description, author="User"):
    """创建 Agent 目录结构和文件"""
    if not validate_name(name):
        print(f"❌ Error: Invalid agent name '{name}'. Use kebab-case, 1-63 chars.")
        return False

    agent_dir = AGENTS_ROOT / name
    if agent_dir.exists():
        print(f"❌ Error: Agent '{name}' already exists at {agent_dir}")
        return False

    # 创建目录
    agent_dir.mkdir(parents=True, exist_ok=True)
    for d in OPTIONAL_DIRS:
        (agent_dir / d).mkdir(parents=True, exist_ok=True)

    # 生成 AGENTS.md
    agents_md = f"""---
name: {name}
description: {description}
---

# {title}

## Profile (个人简介)

- **Author**: {author}
- **Version**: 1.0.0
- **Language**: Chinese
- **Description**: {description}

## Context (背景)

### 核心目的 (Purpose)

TBD: 描述 Agent 的核心目的和背景

## Goals (核心目标)

1. TBD: 核心目标一

## Constraints (行为准则)

### 核心原则

TBD: 定义核心原则

### 职责边界 (CAN DO / CANNOT DO)

TBD: 定义职责边界

## Workflow (工作流程)

1. **Memory Recall**: 主动读取与当前任务相关的记忆
2. TBD: 工作步骤
3. **Memory Storage**: 任务完成后，将关键决策写入记忆

## Skills (核心能力)

- [wl-skl-memory-management](../../skills/00-wl-skl-memory-management/SKILL.md): 记忆管理 - 必须使用此 Skill 管理记忆
"""
    (agent_dir / "AGENTS.md").write_text(agents_md, encoding='utf-8')

    # 生成 README.md
    readme_md = f"""# {title}

{description}

## 快速开始

## 使用说明

详细的使用说明将在此处添加。

## 相关链接

- [wl-skl-memory-management](../../skills/00-wl-skl-memory-management/SKILL.md)
"""
    (agent_dir / "README.md").write_text(readme_md, encoding='utf-8')

    # 生成 CHANGELOG.md
    changelog_md = """# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- 初始版本创建
"""
    (agent_dir / "CHANGELOG.md").write_text(changelog_md, encoding='utf-8')

    print(f"✅ Agent '{name}' created at {agent_dir}")
    print(f"   Files: AGENTS.md, README.md, CHANGELOG.md")
    print(f"   Next: Edit AGENTS.md to complete agent definition")
    return True


def main():
    parser = argparse.ArgumentParser(description="创建符合 Agent 规范的目录结构")
    parser.add_argument("name", help="Agent 目录名 (e.g., my-agent)")
    parser.add_argument("--title", help="Agent 标题", default="New Agent")
    parser.add_argument("--desc", help="描述", default="A new agent")
    parser.add_argument("--author", help="作者名", default="User")

    args = parser.parse_args()
    return 0 if create_agent(args.name, args.title, args.desc, args.author) else 1


if __name__ == "__main__":
    exit(main())
