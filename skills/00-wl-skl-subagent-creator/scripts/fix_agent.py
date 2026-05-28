#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Fixer - 纯调度脚本
修复 Agent 目录结构问题，仅负责文件读写操作。
审计判断由 LLM 完成，本脚本根据 LLM 指令执行修复。
"""

import sys
import re
import argparse
from pathlib import Path


def create_missing_files(agent_path):
    """创建缺失的必需文件，返回创建的文件列表"""
    agent_name = agent_path.name
    created = []

    # AGENTS.md
    agt_file = agent_path / "AGENTS.md"
    if not agt_file.exists():
        content = f"""---
name: {agent_name}
description: Agent {agent_name}
---

# {agent_name.replace('-', ' ').title()}

## Profile (个人简介)

- **Version**: 1.0.0
- **Language**: Chinese

## Context (背景)

### 核心目的 (Purpose)

TBD

## Goals (核心目标)

1. TBD

## Constraints (行为准则)

TBD

## Workflow (工作流程)

1. **Memory Recall**: 主动读取与当前任务相关的记忆
2. TBD
3. **Memory Storage**: 任务完成后写入记忆

## Skills (核心能力)

- [wl-skl-memory-management](../../skills/00-wl-skl-memory-management/SKILL.md): 记忆管理
"""
        agt_file.write_text(content, encoding='utf-8')
        created.append("AGENTS.md")

    # README.md
    readme_file = agent_path / "README.md"
    if not readme_file.exists():
        content = f"# {agent_name.replace('-', ' ').title()}\n\n## 快速开始\n\n## 相关链接\n"
        readme_file.write_text(content, encoding='utf-8')
        created.append("README.md")

    # CHANGELOG.md
    changelog_file = agent_path / "CHANGELOG.md"
    if not changelog_file.exists():
        content = "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- 初始版本创建\n"
        changelog_file.write_text(content, encoding='utf-8')
        created.append("CHANGELOG.md")

    return created


def remove_code_blocks_from_agents_md(agent_path):
    """移除 AGENTS.md 中的代码块，返回是否执行了移除"""
    agt_file = agent_path / "AGENTS.md"
    if not agt_file.exists():
        return False

    content = agt_file.read_text(encoding='utf-8')
    code_block_pattern = r"```(\w+)?\s*\n[\s\S]*?```\s*"
    cleaned = re.sub(code_block_pattern, "", content).strip()

    if cleaned != content.strip():
        agt_file.write_text(cleaned + "\n", encoding='utf-8')
        return True
    return False


def merge_duplicate_main_file(agent_path):
    """归并重复主定义文件，返回是否执行了归并"""
    agent_name = agent_path.name
    agt_file = agent_path / "AGENTS.md"
    main_file = agent_path / f"{agent_name}.md"

    if not (agt_file.exists() and main_file.exists()):
        return False

    agt_content = agt_file.read_text(encoding='utf-8')
    main_content = main_file.read_text(encoding='utf-8')

    # 将 main_file 内容追加到 AGENTS.md
    if "---\nname:" in agt_content:
        yaml_end = agt_content.find("\n---\n") + 5
        new_content = agt_content[:yaml_end] + "\n" + main_content
    else:
        new_content = f"---\nname: {agent_name}\ndescription: Merged\n---\n\n{main_content}"

    agt_file.write_text(new_content, encoding='utf-8')
    main_file.unlink()
    return True


def fix_agent(agent_path, dry_run=False):
    """修复单个 Agent 的结构问题"""
    agent_path = Path(agent_path)
    if not agent_path.exists():
        print(f"❌ Error: Agent path not found: {agent_path}")
        return False

    agent_name = agent_path.name
    actions = []

    if dry_run:
        print(f"⚠️  Dry run mode - checking only\n")

    # 创建缺失文件
    if not dry_run:
        created = create_missing_files(agent_path)
        if created:
            actions.append(f"Created: {', '.join(created)}")
    else:
        for mf in ["AGENTS.md", "README.md", "CHANGELOG.md"]:
            if not (agent_path / mf).exists():
                actions.append(f"Would create: {mf}")

    # 移除代码块
    if not dry_run:
        if remove_code_blocks_from_agents_md(agent_path):
            actions.append("Removed code blocks from AGENTS.md")
    else:
        agt_file = agent_path / "AGENTS.md"
        if agt_file.exists():
            content = agt_file.read_text(encoding='utf-8')
            if re.search(r'```(\w+)?\s*\n[\s\S]*?```', content):
                actions.append("Would remove code blocks from AGENTS.md")

    # 归并重复主定义文件
    if not dry_run:
        if merge_duplicate_main_file(agent_path):
            actions.append(f"Merged {agent_name}.md into AGENTS.md")
    else:
        if (agent_path / "AGENTS.md").exists() and (agent_path / f"{agent_name}.md").exists():
            actions.append(f"Would merge {agent_name}.md into AGENTS.md")

    # 报告禁止目录
    forbidden = ["data"]
    for d in forbidden:
        if d in [item.name for item in agent_path.iterdir() if item.is_dir()]:
            actions.append(f"⚠️  Forbidden directory found: {d}/ - manual action required")

    if actions:
        print(f"🔧 Fix: {agent_name}")
        for a in actions:
            print(f"   {a}")
    else:
        print(f"✅ {agent_name}: No structural issues found")

    return True


def batch_fix(target_dir, dry_run=False):
    """批量修复目录下所有 Agent"""
    target_path = Path(target_dir)
    if not target_path.exists():
        print(f"❌ Error: Directory not found: {target_path}")
        return False

    agent_dirs = [
        item for item in target_path.iterdir()
        if item.is_dir() and not item.name.startswith('.') and list(item.glob('*.md'))
    ]

    for agent_dir in sorted(agent_dirs):
        fix_agent(agent_dir, dry_run=dry_run)

    return True


def main():
    parser = argparse.ArgumentParser(description="修复 Agent 目录结构")
    parser.add_argument('--target', '-t', required=True, help='Agent 路径或目录')
    parser.add_argument('--dry-run', '-d', action='store_true', help='干运行模式')
    parser.add_argument('--batch', '-b', action='store_true', help='批量模式')

    args = parser.parse_args()

    if args.batch:
        return 0 if batch_fix(args.target, dry_run=args.dry_run) else 1
    else:
        return 0 if fix_agent(args.target, dry_run=args.dry_run) else 1


if __name__ == '__main__':
    exit(main())
