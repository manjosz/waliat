#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证记忆系统的完整性

Usage:
    python validate_memory.py --path "."

边界约束:
    - 验证目录必须存在
    - 必须包含 chats 目录
    - 文件编码必须为 UTF-8
    - 必须包含 memory.sqlite 数据库

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import platform
import sqlite3
from pathlib import Path

PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def validate_memory(path):
    """验证记忆系统"""
    base_path = Path(path)
    memory_path = base_path / ".waliat" / "memory"
    
    if not memory_path.exists():
        print("[FAIL] 错误：记忆目录不存在")
        return 1
    
    issues = []
    
    allowed_items = {"memory.sqlite", "config.json", "chats", "backups"}
    for item in memory_path.iterdir():
        if item.name not in allowed_items:
            issues.append(f"多余项: .waliat/memory/{item.name}（不允许的目录或文件）")
    
    required_dirs = ["chats"]
    for dir_name in required_dirs:
        dir_path = memory_path / dir_name
        if not dir_path.exists():
            issues.append(f"缺失目录: .waliat/memory/{dir_name}")
        else:
            readme_path = dir_path / "README.md"
            if not readme_path.exists():
                issues.append(f"缺失文件: .waliat/memory/{dir_name}/README.md")
    
    db_path = memory_path / "memory.sqlite"
    if not db_path.exists():
        issues.append("缺失文件: .waliat/memory/memory.sqlite")
    else:
        try:
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            
            required_tables = ["chat_sessions"]
            for table in required_tables:
                if table not in tables:
                    issues.append(f"数据库缺失表: {table}")
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
            indexes = [row[0] for row in cursor.fetchall()]
            
            required_indexes = ["idx_session_date", "idx_session_result", "idx_session_agent"]
            for idx in required_indexes:
                if idx not in indexes:
                    issues.append(f"数据库缺失索引: {idx}")
            
            conn.close()
        except Exception as e:
            issues.append(f"数据库验证失败: {str(e)}")
    
    for md_file in memory_path.rglob("*.md"):
        try:
            md_file.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            issues.append(f"编码错误: {md_file}")
    
    if issues:
        print("[WARN] 发现问题:")
        for issue in issues:
            print(f"   - {issue}")
        return len(issues)
    else:
        print("[OK] 记忆系统验证通过")
        return 0

def main():
    parser = argparse.ArgumentParser(description='验证记忆系统')
    parser.add_argument('--path', default='.', help='基础路径')
    
    args = parser.parse_args()
    
    return validate_memory(args.path)

if __name__ == '__main__':
    sys.exit(main())