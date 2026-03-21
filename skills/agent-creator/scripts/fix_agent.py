#!/usr/bin/env python3
"""
Agent Fixer - LNS Agent 修复器
遵循 CBS-Agent.md 规范，通过 config_loader 动态加载配置
"""

import os
import argparse
from pathlib import Path
from datetime import datetime

from config_loader import get_optional_directories, get_forbidden_dirs, ensure_config_loaded


def fix_agent(agent_path, dry_run=False):
    agent_path = Path(agent_path)
    agent_name = agent_path.name
    
    if not ensure_config_loaded():
        print("❌ Error: 无法加载 CBS-Agent.md 配置")
        return False
    
    forbidden_dirs = get_forbidden_dirs()
    optional_dirs = get_optional_directories()
    
    if not agent_path.exists():
        print(f"❌ Error: Agent 路径不存在: {agent_path}")
        return False
    
    print(f"🔧 开始修复 Agent: {agent_name}")
    print(f"📁 路径: {agent_path.absolute()}")
    
    if dry_run:
        print("\n⚠️  干运行模式 - 仅检查，不实际修复\n")
    
    has_issues = False
    
    print("🔍 检查禁止目录...")
    forbidden_found = []
    for dir_name in forbidden_dirs:
        forbidden_path = agent_path / dir_name
        if forbidden_path.exists():
            forbidden_found.append(dir_name)
            has_issues = True
    
    if forbidden_found:
        print(f"  ❌ 发现禁止目录: {', '.join(forbidden_found)}")
        print(f"  ⚠️  这些目录违反 CBS-Agent 规范，应手动删除或迁移到 Skill 目录")
    else:
        print("  ✅ 无禁止目录")
    
    print("\n📂 检查可选目录...")
    missing_dirs = []
    for dir_path in optional_dirs:
        full_path = agent_path / dir_path
        if not full_path.exists():
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"  发现 {len(missing_dirs)} 个缺失目录:")
        for d in missing_dirs:
            print(f"    - {d}")
        has_issues = True
        
        if not dry_run:
            for dir_path in missing_dirs:
                full_path = agent_path / dir_path
                full_path.mkdir(parents=True, exist_ok=True)
                print(f"  ✅ 已创建: {dir_path}")
    else:
        print("  ✅ 所有可选目录已存在")
    
    print("\n📝 检查主文档...")
    main_file = agent_path / f"{agent_name}.md"
    if not main_file.exists():
        print(f"  ❌ 主文档缺失: {agent_name}.md")
        has_issues = True
    else:
        print(f"  ✅ 主文档存在: {agent_name}.md")
        
        content = main_file.read_text(encoding='utf-8')
        
        if "skl-agents-memory" not in content:
            print("  ⚠️  未引用 'skl-agents-memory' Skill")
            has_issues = True
        else:
            print("  ✅ 已引用 'skl-agents-memory' Skill")
    
    print("\n" + "="*60)
    if has_issues:
        print(f"📊 检查结果: {agent_name} 存在问题需要修复")
    else:
        print(f"📊 检查结果: {agent_name} 符合 CBS-Agent 规范")
    print("="*60)
    
    return True


def batch_fix(target_dir, dry_run=False):
    target_path = Path(target_dir)
    
    if not target_path.exists():
        print(f"❌ Error: 目录不存在: {target_path}")
        return False
    
    print(f"🔧 批量修复模式")
    print(f"📁 目标目录: {target_path.absolute()}")
    print("="*60)
    
    agent_dirs = []
    for item in target_path.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            if list(item.glob('*.md')):
                agent_dirs.append(item)
    
    if not agent_dirs:
        print(f"\n⚠️  未找到任何 Agent 目录")
        return False
    
    print(f"\n发现 {len(agent_dirs)} 个 Agent:")
    for i, agent_dir in enumerate(agent_dirs, 1):
        print(f"  {i}. {agent_dir.name}")
    
    print("\n" + "="*60)
    
    for agent_dir in agent_dirs:
        print(f"\n{'='*60}")
        fix_agent(agent_dir, dry_run=dry_run)
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='LNS Agent Fixer - 修复 Agent 结构以符合 CBS-Agent 规范'
    )
    parser.add_argument(
        '--target', '-t',
        required=True,
        help='Agent 路径或目录'
    )
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='干运行模式（仅检查，不修复）'
    )
    parser.add_argument(
        '--batch', '-b',
        action='store_true',
        help='批量模式（检查目录下所有 Agent）'
    )
    
    args = parser.parse_args()
    
    if args.batch:
        success = batch_fix(args.target, dry_run=args.dry_run)
    else:
        success = fix_agent(args.target, dry_run=args.dry_run)
    
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
