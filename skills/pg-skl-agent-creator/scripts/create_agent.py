#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Creator - LNS Agent 生成器

遵循 CBS-Agent.md 规范，通过 config_loader 动态加载配置，
支持跨平台（Windows、Linux、macOS）创建符合规范的 Agent 目录结构。

主要功能：
- 创建符合 CBS-Agent 规范的 Agent 目录结构
- 自动生成 SKILL.md 文件
- 创建必需的目录和文件
- 强制使用 pg-skl-memory-management SKILL 管理记忆体
"""

import sys
import os
import platform
import argparse
import re
from pathlib import Path
from datetime import datetime

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from config_loader import get_agent_template, get_optional_directories, get_naming_convention, ensure_config_loaded

AGENTS_ROOT = Path(__file__).parent.parent.parent.parent / "agents"


def validate_name(name):
    """
    验证 Agent 名称是否符合命名规范
    
    Args:
        name (str): Agent 名称
        
    Returns:
        bool: 是否符合规范
    """
    try:
        pattern = get_naming_convention()
        if re.match(pattern, name):
            return True
        return False
    except Exception as e:
        print(f"⚠️  命名验证出错: {str(e)}")
        return False


def create_agent(name, title, description, author="LNS User"):
    """
    创建 Agent 目录结构和文件
    
    Args:
        name (str): Agent 目录名
        title (str): Agent 标题
        description (str): Agent 描述
        author (str): 作者名
        
    Returns:
        bool: 创建是否成功
    """
    try:
        if not ensure_config_loaded():
            print("❌ Error: 无法加载 CBS-Agent.md 配置")
            return False

        if not validate_name(name):
            print(f"❌ Error: Invalid agent name '{name}'. Use kebab-case or Chinese.")
            return False

        agent_dir = AGENTS_ROOT / name
        if agent_dir.exists():
            print(f"❌ Error: Agent '{name}' already exists at {agent_dir}")
            return False

        print(f"🚀 开始创建 Agent: {name}")
        print(f"📁 目标路径: {agent_dir}")
        
        try:
            agent_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            print(f"❌ Error: 没有权限创建目录: {agent_dir}")
            return False
        except Exception as e:
            print(f"❌ Error: 创建目录失败: {str(e)}")
            return False
        
        try:
            optional_dirs = get_optional_directories()
            print("\n📂 创建可选目录...")
            for dir_path in optional_dirs:
                full_path = agent_dir / dir_path
                full_path.mkdir(parents=True, exist_ok=True)
                print(f"  ✅ {dir_path}/")
        except Exception as e:
            print(f"❌ Error: 创建目录失败: {str(e)}")
            return False
        
        print("\n📝 创建必需文件...")
        
        agents_md_content = f"""---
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
2. TBD: 核心目标二

## Skills (核心能力)

- [pg-skl-memory-management](../../skills/pg-skl-memory-management/SKILL.md): 记忆管理 - 必须使用此 Skill 管理记忆
"""
        
        agents_md_file = agent_dir / "AGENTS.md"
        agents_md_file.write_text(agents_md_content, encoding='utf-8')
        print(f"  ✅ AGENTS.md")
        
        readme_md_content = f"""# {title}

{description}

## 快速开始

```bash
# 使用方法
```

## 使用说明

详细的使用说明将在此处添加。

## 相关链接

- [pg-skl-memory-management](../pg-skl-memory-management/SKILL.md)
"""
        
        readme_md_file = agent_dir / "README.md"
        readme_md_file.write_text(readme_md_content, encoding='utf-8')
        print(f"  ✅ README.md")
        
        changelog_md_content = f"""# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- 初始版本创建
"""
        
        changelog_md_file = agent_dir / "CHANGELOG.md"
        changelog_md_file.write_text(changelog_md_content, encoding='utf-8')
        print(f"  ✅ CHANGELOG.md")

        print("\n📝 创建 Agent 核心定义文档...")
        try:
            content = get_agent_template()
        except Exception as e:
            print(f"❌ Error: 获取模板失败: {str(e)}")
            return False
        
        content = content.replace("{{agent-title}}", title)
        content = content.replace("{{author}}", author)
        content = content.replace("{{description}}", description)
        content = content.replace("{{context}}", "TBD: Add Context")
        content = content.replace("{{goal_1}}", "TBD: Add Goal 1")
        content = content.replace("{{goal_2}}", "TBD: Add Goal 2")
        content = content.replace("{{constraint_1}}", "TBD: Add Constraint 1")
        content = content.replace("{{constraint_2}}", "TBD: Add Constraint 2")
        content = content.replace("{{step_1}}", "TBD: Step 1")
        content = content.replace("{{step_2}}", "TBD: Step 2")
        content = content.replace("{{output_format}}", "Markdown")
        content = content.replace("{{output_destination}}", "stdout")
        content = content.replace("{{env_var_1}}", "API_KEY")
        content = content.replace("{{env_desc_1}}", "Key for service")
        content = content.replace("{{skill_name}}", "TBD-Skill")
        content = content.replace("{{skill_description}}", "Description")
        content = content.replace("{{state_strategy}}", "Stateless")
        content = content.replace("{{max_tokens}}", "4096")
        content = content.replace("{{timeout_ms}}", "30000")
        content = content.replace("{{trigger_condition}}", "User Request")

        main_file = agent_dir / f"{name}.md"
        try:
            main_file.write_text(content, encoding='utf-8')
            print(f"  ✅ {name}.md")
        except PermissionError:
            print(f"❌ Error: 没有权限写入文件: {main_file}")
            return False
        except Exception as e:
            print(f"❌ Error: 写入文件失败: {str(e)}")
            return False

        print("\n" + "="*60)
        print(f"✅ Agent '{name}' 创建成功!")
        print("="*60)
        print(f"\n📊 创建统计:")
        print(f"  - 必需文件: 4 个 (AGENTS.md, README.md, CHANGELOG.md, {name}.md)")
        print(f"  - 可选目录: {len(optional_dirs)} 个")
        print(f"\n👉 下一步:")
        print(f"  1. 编辑 {main_file} 完善 Agent 信息")
        print(f"  2. 编辑 AGENTS.md 添加功能描述")
        print(f"  3. 确保引用 `pg-skl-memory-management` Skill 管理记忆")
        print(f"\n⚠️  注意: Agent 目录允许包含 scripts/ 目录（仅用于辅助功能），但核心业务逻辑必须封装为 Skill！")
        
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error creating agent: {str(e)}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return False


def main():
    """主入口函数"""
    try:
        parser = argparse.ArgumentParser(
            description="LNS Agent Creator - 创建符合 CBS-Agent 规范的 Agent"
        )
        parser.add_argument("name", help="Agent 目录名 (e.g., my-agent)")
        parser.add_argument("--title", help="Agent 标题 (Role)", default="New Agent")
        parser.add_argument("--desc", help="描述", default="A new LNS agent")
        parser.add_argument("--author", help="作者名", default="LNS User")

        args = parser.parse_args()
        
        success = create_agent(args.name, args.title, args.desc, args.author)
        return 0 if success else 1
        
    except argparse.ArgumentError as e:
        print(f"❌ 参数错误: {str(e)}")
        parser.print_help()
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return 1


if __name__ == "__main__":
    exit(main())
