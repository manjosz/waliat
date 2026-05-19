#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Fixer - LNS Agent 修复器

遵循 CBS-Agent.md 规范，通过 config_loader 动态加载配置，
支持跨平台（Windows、Linux、macOS）修复 Agent 结构问题。

主要功能：
- 检查并修复 Agent 目录结构
- 删除禁止的目录（scripts/、data/）
- 创建必需的目录
- 修复 SKILL.md 文件格式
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

from config_loader import get_optional_directories, get_forbidden_dirs, ensure_config_loaded


def remove_code_blocks(content):
    code_block_pattern = r"```(\w+)?\s*\n[\s\S]*?```\s*"
    cleaned_content = re.sub(code_block_pattern, "", content)
    return cleaned_content.strip()


def create_memory_directory(agent_path):
    agent_path = Path(agent_path)
    agent_name = agent_path.name
    
    import subprocess
    
    memory_management_script = Path(__file__).resolve().parent.parent.parent / "pg-skl-memory-management" / "scripts" / "create_memory_structure.py"
    
    if not memory_management_script.exists():
        print(f"  ❌ Error: pg-skl-memory-management 脚本不存在: {memory_management_script}")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, str(memory_management_script), 
             "--agent-name", agent_name, 
             "--path", str(agent_path)],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0:
            print(f"  ✅ 已创建记忆体架构")
            print(f"     {result.stdout.strip()}")
            return True
        else:
            print(f"  ❌ 创建记忆体架构失败: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"  ❌ 调用 pg-skl-memory-management 失败: {str(e)}")
        return False


def fix_agent(agent_path, dry_run=False):
    """
    修复单个 Agent 的结构问题
    
    Args:
        agent_path (str or Path): Agent 路径
        dry_run (bool): 是否为干运行模式
        
    Returns:
        bool: 修复是否成功
    """
    try:
        agent_path = Path(agent_path)
        agent_name = agent_path.name
        
        if not ensure_config_loaded():
            print("❌ Error: 无法加载 CBS-Agent.md 配置")
            return False
        
        try:
            forbidden_dirs = get_forbidden_dirs()
            optional_dirs = get_optional_directories()
        except Exception as e:
            print(f"❌ Error: 加载配置失败: {str(e)}")
            return False
        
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
        try:
            for dir_name in forbidden_dirs:
                forbidden_path = agent_path / dir_name
                if forbidden_path.exists():
                    forbidden_found.append(dir_name)
                    has_issues = True
        except Exception as e:
            print(f"⚠️  检查禁止目录时出错: {str(e)}")
        
        if forbidden_found:
            print(f"  ❌ 发现禁止目录: {', '.join(forbidden_found)}")
            print(f"  ⚠️  这些目录违反 CBS-Agent 规范，应手动删除或迁移到 Skill 目录")
        else:
            print("  ✅ 无禁止目录")
        
        print("\n📂 检查可选目录...")
        missing_dirs = []
        try:
            for dir_path in optional_dirs:
                full_path = agent_path / dir_path
                if not full_path.exists():
                    missing_dirs.append(dir_path)
        except Exception as e:
            print(f"⚠️  检查可选目录时出错: {str(e)}")
        
        if missing_dirs:
            print(f"  发现 {len(missing_dirs)} 个缺失目录:")
            for d in missing_dirs:
                print(f"    - {d}")
            has_issues = True
            
            if not dry_run:
                try:
                    for dir_path in missing_dirs:
                        full_path = agent_path / dir_path
                        full_path.mkdir(parents=True, exist_ok=True)
                        print(f"  ✅ 已创建: {dir_path}")
                except PermissionError:
                    print(f"❌ Error: 没有权限创建目录")
                    has_issues = True
                except Exception as e:
                    print(f"❌ Error: 创建目录失败: {str(e)}")
                    has_issues = True
        else:
            print("  ✅ 所有可选目录已存在")
        
        print("\n📋 检查必需文件...")
        mandatory_files = ["AGENTS.md", "README.md", "CHANGELOG.md"]
        missing_files = []
        
        for mf in mandatory_files:
            mf_path = agent_path / mf
            if not mf_path.exists():
                missing_files.append(mf)
        
        if missing_files:
            print(f"  发现 {len(missing_files)} 个缺失文件:")
            for f in missing_files:
                print(f"    - {f}")
            has_issues = True
            
            if not dry_run:
                try:
                    main_file = agent_path / f"{agent_name}.md"
                    description = "A Wali-LNS Agent"
                    if main_file.exists():
                        content = main_file.read_text(encoding='utf-8')
                        desc_match = re.search(r"Description:\s*(.+)", content)
                        if desc_match:
                            description = desc_match.group(1).strip()
                    
                    agt_content = "---\nname: " + agent_name + "\ndescription: " + description + "\n---\n\n# " + agent_name.replace('-', ' ').title() + "\n\n## Profile (个人简介)\n\n- **Author**: Wali-LNS User\n- **Version**: 1.0.0\n- **Language**: Chinese\n- **Description**: " + description + "\n\n## Context (背景)\n\n### 核心目的 (Purpose)\n\nTBD: 描述 Agent 的核心目的和背景\n\n## Goals (核心目标)\n\n1. TBD: 核心目标一\n2. TBD: 核心目标二\n\n## Skills (核心能力)\n\n- [pg-skl-memory-management](../../skills/pg-skl-memory-management/SKILL.md): 记忆管理 - 必须使用此 Skill 管理记忆\n"
                    
                    agt_file = agent_path / "AGENTS.md"
                    agt_file.write_text(agt_content, encoding='utf-8')
                    print(f"  ✅ 已创建: AGENTS.md")
                    
                    readme_content = "# " + agent_name.replace('-', ' ').title() + "\n\n" + description + "\n\n## 快速开始\n\n```bash\n# 使用方法\n```\n\n## 使用说明\n\n详细的使用说明将在此处添加。\n\n## 相关链接\n\n- [pg-skl-memory-management](../../skills/pg-skl-memory-management/SKILL.md)\n"
                    
                    readme_file = agent_path / "README.md"
                    readme_file.write_text(readme_content, encoding='utf-8')
                    print(f"  ✅ 已创建: README.md")
                    
                    changelog_content = "# Changelog\n\nAll notable changes to this project will be documented in this file.\n\nThe format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),\nand this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).\n\n## [Unreleased]\n\n### Added\n\n- 初始版本创建\n"
                    
                    changelog_file = agent_path / "CHANGELOG.md"
                    changelog_file.write_text(changelog_content, encoding='utf-8')
                    print(f"  ✅ 已创建: CHANGELOG.md")
                    
                except PermissionError:
                    print(f"❌ Error: 没有权限创建文件")
                    has_issues = True
                except Exception as e:
                    print(f"❌ Error: 创建文件失败: {str(e)}")
                    has_issues = True
        else:
            print("  ✅ 所有必需文件已存在")
        
        print("\n📝 检查主文档...")
        main_file = agent_path / f"{agent_name}.md"
        agt_file = agent_path / "AGENTS.md"
        
        if not main_file.exists():
            print(f"  ❌ 主文档缺失: {agent_name}.md")
            has_issues = True
        else:
            print(f"  ✅ 主文档存在: {agent_name}.md")
            
            try:
                content = main_file.read_text(encoding='utf-8')
                
                if "pg-skl-memory-management" not in content:
                    print("  ⚠️  未引用 'pg-skl-memory-management' Skill")
                    has_issues = True
                else:
                    print("  ✅ 已引用 'pg-skl-memory-management' Skill")
            except PermissionError:
                print(f"❌ Error: 没有权限读取文件: {main_file}")
                has_issues = True
            except Exception as e:
                print(f"❌ Error: 读取文件失败: {str(e)}")
                has_issues = True
        
        print("\n🔍 检查 AGENTS.md 代码块...")
        if agt_file.exists():
            try:
                agt_content = agt_file.read_text(encoding='utf-8')
                code_block_pattern = r"```(\w+)?\s*\n[\s\S]*?```"
                if re.search(code_block_pattern, agt_content):
                    print("  ⚠️  检测到代码块")
                    has_issues = True
                    if not dry_run:
                        cleaned_content = remove_code_blocks(agt_content)
                        agt_file.write_text(cleaned_content, encoding='utf-8')
                        print("  ✅ 已移除代码块")
                else:
                    print("  ✅ 无代码块")
            except Exception as e:
                print(f"❌ Error: 检查代码块失败: {str(e)}")
                has_issues = True
        
        print("\n🗂️ 检查记忆体目录...")
        memory_dir = agent_path / "memory"
        if not memory_dir.exists():
            print("  ⚠️  memory/ 目录不存在")
            has_issues = True
            if not dry_run:
                create_memory_directory(agent_path)
        else:
            print("  ✅ memory/ 目录存在")
        
        if main_file.exists() and agt_file.exists():
            print("\n🔄 检测到重复主定义文件，执行归并...")
            if not dry_run:
                try:
                    main_content = main_file.read_text(encoding='utf-8')
                    agt_content = agt_file.read_text(encoding='utf-8')
                    
                    if "---\nname:" in agt_content:
                        yaml_end = agt_content.find("\n---\n") + 5
                        new_agt_content = agt_content[:yaml_end] + "\n" + main_content
                    else:
                        new_agt_content = "---\nname: " + agent_name + "\ndescription: Merged content\n---\n\n" + main_content
                    
                    agt_file.write_text(new_agt_content, encoding='utf-8')
                    main_file.unlink()
                    print(f"  ✅ 已将 '{agent_name}.md' 归并到 'AGENTS.md'")
                    print(f"  ✅ 已删除旧文件: {agent_name}.md")
                except PermissionError:
                    print(f"❌ Error: 没有权限执行归并操作")
                    has_issues = True
                except Exception as e:
                    print(f"❌ Error: 归并失败: {str(e)}")
                    has_issues = True
            else:
                print(f"  ⚠️  检测到需要归并的文件: '{agent_name}.md' → 'AGENTS.md'")
                has_issues = True
        
        print("\n" + "="*60)
        if has_issues:
            print(f"📊 检查结果: {agent_name} 存在问题需要修复")
        else:
            print(f"📊 检查结果: {agent_name} 符合 CBS-Agent 规范")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"❌ Unexpected error fixing agent: {str(e)}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return False


def batch_fix(target_dir, dry_run=False):
    """
    批量修复目录下所有 Agent
    
    Args:
        target_dir (str or Path): 目标目录
        dry_run (bool): 是否为干运行模式
        
    Returns:
        bool: 是否成功
    """
    try:
        target_path = Path(target_dir)
        
        if not target_path.exists():
            print(f"❌ Error: 目录不存在: {target_path}")
            return False
        
        print(f"🔧 批量修复模式")
        print(f"📁 目标目录: {target_path.absolute()}")
        print("="*60)
        
        agent_dirs = []
        try:
            for item in target_path.iterdir():
                if item.is_dir() and not item.name.startswith('.'):
                    if list(item.glob('*.md')):
                        agent_dirs.append(item)
        except PermissionError:
            print(f"❌ Error: 没有权限访问目录: {target_path}")
            return False
        except Exception as e:
            print(f"❌ Error: 遍历目录失败: {str(e)}")
            return False
        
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
        
    except Exception as e:
        print(f"❌ Unexpected error in batch fix: {str(e)}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return False


def main():
    """主入口函数"""
    try:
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
        
    except argparse.ArgumentError as e:
        print(f"❌ 参数错误: {str(e)}")
        parser.print_help()
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return 1


if __name__ == '__main__':
    exit(main())
