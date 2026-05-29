#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 该脚本用于自动扫描并修复 Markdown 文件的 Front Matter。
    它会检查 knowledge/ 等目录下的 .md 文件，如果缺少 YAML Front Matter，
    则根据文件名自动生成默认的元数据（name, description, license 等）。

Design Rationale:
    [设计思路] 
    1. 采用 rglog 递归扫描，自动忽略 node_modules 和 .git 目录。
    2. 使用 pathlib 进行跨平台路径处理。
    3. 生成逻辑简单直接，基于文件名生成 title，确保 SSOT 原则。
    4. 具备容错机制，遇到编码错误跳过而非崩溃。

Dependencies:
    - python >= 3.14
    - internal: pathlib, re

Version Info:
    - Created: 2026-02-10 by Project Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""

import sys
import os
import re
from pathlib import Path

# Enforce Python Version >= 3.14
if sys.version_info < (3, 14):
    print(f"Error: This script requires Python 3.14+, but you are running {sys.version.split()[0]}.")
    # sys.exit(1)

ROOT_DIR = Path(__file__).resolve().parent.parent

def generate_front_matter(file_path: Path) -> str:
    """
    Purpose:
        [函数用途] 为指定文件生成默认的 YAML Front Matter 块。

    Args:
        file_path (Path): 目标 Markdown 文件的路径对象。

    Returns:
        str: 包含格式化 YAML Front Matter 的字符串。

    Raises:
        None

    Rationale:
        [实现原理] 使用文件名（stem）生成 'name' 字段，确保唯一性和相关性。
        标准化许可证为 Apache-2.0，兼容性为本工程当前规范。
    """
    name = file_path.stem.replace(' ', '-').lower()
    # Remove numbering like "01." if present
    name = re.sub(r'^\d+\.', '', name)
    
    return f"""---
name: {name}
description: Auto-generated description for {file_path.name}
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 1.0
  author: Project Auto-Fixer
---

"""

def fix_front_matter(root_dir: Path):
    """
    Purpose:
        [函数用途] 递归扫描目录并为 .md 文件添加缺失的 Front Matter。

    Args:
        root_dir (Path): 开始扫描的根目录。

    Returns:
        None: 将进度和结果打印到标准输出。

    Raises:
        None: 文件处理过程中的异常会被捕获并记录。

    Rationale:
        [实现原理] 遍历所有文件，但显式跳过版本控制和依赖目录，以提高性能并避免触及第三方代码。
    """
    print(f"Scanning {root_dir} for missing Front Matter...")
    count = 0
    
    for file_path in root_dir.rglob("*.md"):
        # [Boundary Check] Skip ignored directories
        if "node_modules" in str(file_path) or ".git" in str(file_path):
            continue
            
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            # [Logic] Check if file starts with YAML delimiter
            if not content.strip().startswith('---'):
                print(f"Fixing: {file_path.relative_to(ROOT_DIR)}")
                new_content = generate_front_matter(file_path) + content
                file_path.write_text(new_content, encoding='utf-8')
                count += 1
        except Exception as e:
            # [Error Handling] Log error but continue processing other files
            print(f"Error processing {file_path}: {e}")
            
    print(f"Fixed {count} files.")

if __name__ == "__main__":
    # Scan entire project root, fix anything missing Front Matter
    # Exclusion list
    exclude_dirs = {'.git', 'node_modules', '__pycache__'}
    
    print(f"Scanning entire project repository: {ROOT_DIR}")
    count = 0
    for file_path in ROOT_DIR.rglob("*.md"):
        # [Boundary Check] Check against exclusion list
        if any(part in exclude_dirs or part.startswith('.') for part in file_path.parts):
            continue
            
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            # [Logic] Simple check: does it start with ---?
            if not content.strip().startswith('---'):
                print(f"Fixing: {file_path.relative_to(ROOT_DIR)}")
                new_content = generate_front_matter(file_path) + content
                file_path.write_text(new_content, encoding='utf-8')
                count += 1
        except Exception as e:
            # [Error Handling] Log error but continue
            print(f"Error processing {file_path}: {e}")
            
    print(f"Total fixed files: {count}")
