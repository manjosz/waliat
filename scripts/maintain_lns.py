# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] LNS 仓库维护工具。
    提供一系列子命令来维护 LNS 仓库的一致性和结构。
    目前主要功能包括将 LNS.md 合并到 README.md，并修复路径引用。

Design Rationale:
    [设计思路]
    使用 argparse 实现子命令模式，方便后续扩展更多维护功能。
    路径操作统一使用 pathlib，确保跨平台兼容性。
    合并逻辑包含文本替换和正则处理，以自动修复文档中的相对路径引用。

Dependencies:
    - python >= 3.14
    - standard: argparse, sys, pathlib

Version Info:
    - Created: 2026-02-10 by LNS Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import argparse
from pathlib import Path

# Check for Python 3.14+ (Strict LNS Standard)
if sys.version_info < (3, 14):
    sys.exit("Error: LNS standards require Python 3.14+. Please upgrade your environment.")

def merge_lns_to_readme(root: Path):
    """
    Purpose:
        [函数用途] 将 LNS.md 内容合并到 README.md 并修复损坏的引用。
        合并成功后删除 LNS.md。

    Args:
        root (Path): LNS 仓库的根目录。

    Returns:
        None

    Raises:
        None: 如果文件丢失，打印错误消息。

    Rationale:
        [实现原理] 历史迁移工具。LNS.md 是旧的入口点；此函数将其提升为 README.md (SSOT)，
        并更新内部链接以指向新的标准目录结构（例如，core-baselines -> rules/baselines）。
    """
    lns_path = root / "LNS.md"
    readme_path = root / "README.md"
    
    # [Validation] Fallback to backup if LNS.md is missing
    if not lns_path.exists():
        backup_path = root / "LNS - 副本.md"
        if backup_path.exists():
            print(f"LNS.md missing, using {backup_path}...")
            lns_path = backup_path
        else:
            print(f"Error: {lns_path} does not exist.")
            return
        
    print(f"Reading {lns_path}...")
    content = lns_path.read_text(encoding="utf-8")
    
    # [Transformation] 1. Replace self-references
    content = content.replace("本文档 (`LNS.md`)", "本文档 (`README.md`)")
    content = content.replace("`LNS.md` 是 LNS 体系的最高宪法", "`README.md` 是 LNS 体系的最高宪法")
    # Adjust path reference if needed (assuming standards/LNS was old context)
    content = content.replace("针对 `standards/LNS` 目录下文档", "针对本仓库下文档")
    
    # [Transformation] 2. Replace Tree View and Table references
    content = content.replace("├── LNS.md", "├── README.md")
    content = content.replace("| `LNS.md` |", "| `README.md` |")
    
    # [Transformation] 3. Fix Directory Inconsistencies (Docs vs Reality)
    # core - baselines -> rules/baselines
    content = content.replace("core" + "-baselines" + "/", "rules/baselines/")
    content = content.replace("`core" + "-baselines`", "`rules/baselines`")
    content = content.replace("baselines" + "/", "rules/baselines/")
    content = content.replace("`baselines`", "`rules/baselines`")
    
    # knowledge-base -> knowledge
    content = content.replace("knowledge-base/", "knowledge/")
    content = content.replace("`knowledge-base`", "`knowledge`")
    
    # [Action] 4. Write to README.md
    print(f"Overwriting {readme_path}...")
    readme_path.write_text(content, encoding="utf-8")
    
    # [Cleanup] 5. Delete LNS.md
    print(f"Deleting {lns_path}...")
    lns_path.unlink()
    
    print("Merge complete: LNS.md has been merged into README.md with fixes.")

def main():
    """
    Purpose:
        [函数用途] 维护工具的主要入口点。
        解析命令行参数并分发给特定的处理程序。

    Args:
        None

    Returns:
        None

    Raises:
        None
    
    Rationale:
        [实现原理] 使用子命令（merge-lns）支持未来的扩展，而不会混乱全局命名空间。
    """
    parser = argparse.ArgumentParser(description="LNS Maintenance Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subparsers.add_parser("merge-lns", help="Merge LNS.md into README.md")
    
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    
    if args.command == "merge-lns":
        merge_lns_to_readme(root)

if __name__ == "__main__":
    main()
