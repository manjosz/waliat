#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""删除记忆文档

Usage:
    python delete_memory.py --layer long-term --filename "20240101_000000_标题.md"
    python delete_memory.py --layer short-term --all  # 删除该层级所有记忆

边界约束:
    - layer 必须是 long-term、context 或 short-term 之一
    - 删除前需要确认（除非使用 --force）
    - 长期记忆删除需要额外确认
"""

import os
import sys
import argparse
from pathlib import Path

def delete_memory(layer, filename, force=False):
    """删除指定记忆文档"""
    memory_path = Path("memory") / layer / filename
    
    # 边界检查
    if not memory_path.exists():
        print(f"[FAIL] 错误：文件不存在: {memory_path}")
        return 1
    
    # 长期记忆需要额外确认
    if layer == "long-term" and not force:
        confirm = input(f"[WARN] 确定要删除长期记忆 '{filename}' 吗？(y/N): ")
        if confirm.lower() != 'y':
            print("操作已取消")
            return 0
    
    # 确认删除
    if not force:
        confirm = input(f"确定要删除 '{filename}' 吗？(y/N): ")
        if confirm.lower() != 'y':
            print("操作已取消")
            return 0
    
    # 删除文件
    memory_path.unlink()
    
    print(f"[OK] 记忆删除成功")
    print(f"   文件: {filename}")
    return 0

def delete_all_memories(layer, force=False):
    """删除指定层级的所有记忆"""
    memory_path = Path("memory") / layer
    
    if not memory_path.exists():
        print(f"[FAIL] 错误：{layer} 目录不存在")
        return 1
    
    memories = list(memory_path.glob("*.md"))
    
    if not memories:
        print(f"{layer} 层级没有记忆可删除")
        return 0
    
    # 长期记忆需要额外确认
    if layer == "long-term" and not force:
        confirm = input(f"[WARN] 确定要删除所有长期记忆吗？(y/N): ")
        if confirm.lower() != 'y':
            print("操作已取消")
            return 0
    
    # 确认删除
    if not force:
        confirm = input(f"确定要删除 {layer} 层级的 {len(memories)} 个记忆吗？(y/N): ")
        if confirm.lower() != 'y':
            print("操作已取消")
            return 0
    
    # 删除所有文件
    deleted_count = 0
    for memory in memories:
        memory.unlink()
        deleted_count += 1
    
    print(f"[OK] 删除完成，共删除 {deleted_count} 个记忆")
    return 0

def main():
    parser = argparse.ArgumentParser(description='删除记忆文档')
    parser.add_argument('--layer', required=True, choices=['long-term', 'context', 'short-term'], help='记忆层级')
    parser.add_argument('--filename', help='记忆文件名')
    parser.add_argument('--all', action='store_true', help='删除该层级所有记忆')
    parser.add_argument('--force', action='store_true', help='强制删除，跳过确认')
    
    args = parser.parse_args()
    
    if args.all:
        return delete_all_memories(args.layer, args.force)
    elif args.filename:
        return delete_memory(args.layer, args.filename, args.force)
    else:
        parser.print_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())