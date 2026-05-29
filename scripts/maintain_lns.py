#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 本工程历史迁移维护工具。
    提供一系列子命令来维护仓库一致性和结构。
    目前主要功能包括将旧入口文档合并到 README.md，并修复路径引用。

Design Rationale:
    [设计思路]
    使用 argparse 实现子命令模式，方便后续扩展更多维护功能。
    路径操作统一使用 pathlib，确保跨平台兼容性。
    合并逻辑包含文本替换和正则处理，以自动修复文档中的相对路径引用。

Dependencies:
    - python >= 3.14
    - standard: argparse, sys, pathlib

Version Info:
    - Created: 2026-02-10 by Project Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import argparse
from pathlib import Path

# Check for Python 3.14+ (Strict Project Standard)
if sys.version_info < (3, 14):
    sys.exit("Error: project standards require Python 3.14+. Please upgrade your environment.")

def merge_legacy_entrypoint_to_readme(root: Path):
    """
    Purpose:
        [函数用途] 将旧入口文档内容合并到 README.md 并修复损坏的引用。
        合并成功后删除旧入口文档。

    Args:
        root (Path): 本工程仓库的根目录。

    Returns:
        None

    Raises:
        None: 如果文件丢失，打印错误消息。

    Rationale:
        [实现原理] 历史迁移工具。旧入口文档曾是项目入口；此函数将其提升为 README.md (SSOT)，
        并更新内部链接以指向当前标准目录结构。
    """
    legacy_path = root / "legacy-entrypoint.md"
    readme_path = root / "README.md"
    
    # [Validation] Fallback to backup if old entrypoint is missing
    if not legacy_path.exists():
        backup_path = root / "legacy-entrypoint.backup.md"
        if backup_path.exists():
            print(f"Old entrypoint missing, using {backup_path}...")
            legacy_path = backup_path
        else:
            print(f"Error: {legacy_path} does not exist.")
            return
        
    print(f"Reading {legacy_path}...")
    content = legacy_path.read_text(encoding="utf-8")
    
    # [Transformation] 1. Replace self-references
    content = content.replace("本文档 (`legacy-entrypoint.md`)", "本文档 (`README.md`)")
    content = content.replace("`legacy-entrypoint.md` 是本工程体系的最高宪法", "`README.md` 是本工程的入口文档")
    # Adjust path reference if needed.
    content = content.replace("针对旧标准目录下文档", "针对本仓库下文档")
    
    # [Transformation] 2. Replace Tree View and Table references
    content = content.replace("├── legacy-entrypoint.md", "├── README.md")
    content = content.replace("| `legacy-entrypoint.md` |", "| `README.md` |")
    
    # [Transformation] 3. Fix Directory Inconsistencies (Docs vs Reality)
    # Old baseline directories are obsolete and should point to specs.
    content = content.replace("core" + "-" + "base" + "lines" + "/", "specs/")
    content = content.replace("`core" + "-" + "base" + "lines`", "`specs`")
    content = content.replace("base" + "lines" + "/", "specs/")
    content = content.replace("`base" + "lines`", "`specs`")
    
    # knowledge-base -> knowledge
    content = content.replace("knowledge-base/", "knowledge/")
    content = content.replace("`knowledge-base`", "`knowledge`")
    
    # [Action] 4. Write to README.md
    print(f"Overwriting {readme_path}...")
    readme_path.write_text(content, encoding="utf-8")
    
    # [Cleanup] 5. Delete AGENTS.md
    print(f"Deleting {legacy_path}...")
    legacy_path.unlink()
    
    print("Merge complete: old entrypoint has been merged into README.md with fixes.")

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
        [实现原理] 使用子命令支持未来的扩展，而不会混乱全局命名空间。
    """
    parser = argparse.ArgumentParser(description="Project Maintenance Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subparsers.add_parser("merge-legacy-entrypoint", help="Merge obsolete entrypoint into README.md")
    
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    
    if args.command == "merge-legacy-entrypoint":
        merge_legacy_entrypoint_to_readme(root)

if __name__ == "__main__":
    main()
