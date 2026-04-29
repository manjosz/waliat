#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读取记忆文档

Usage:
    python read_memory.py --layer long-term --filename "20240101_000000_标题.md"
    python read_memory.py --layer context --list  # 列出该层级所有记忆

边界约束:
    - layer 必须是 long-term、context 或 short-term 之一
    - filename 必须存在
    - 仅支持 Markdown 文件

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import platform
from datetime import datetime
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def list_memories(layer):
    """列出指定层级的所有记忆"""
    try:
        memory_path = Path("memory") / layer
        
        if not memory_path.exists():
            print(f"[FAIL] 错误：{layer} 目录不存在")
            return 1
        
        memories = sorted(memory_path.glob("*.md"))
        
        if not memories:
            print(f"当前 {layer} 层级没有记忆")
            return 0
        
        print(f"{layer} 层级的记忆列表:")
        print("-" * 80)
        print(f"{'序号':<6} {'文件名':<40} {'修改时间':<20}")
        print("-" * 80)
        
        for i, memory in enumerate(memories, 1):
            mtime = memory.stat().st_mtime
            mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
            print(f"{i:<6} {memory.name[:40]:<40} {mtime_str:<20}")
        
        return 0
    except Exception as e:
        print(f"[FAIL] 列出记忆失败: {str(e)}")
        return 1

def read_memory(layer, filename):
    """读取指定记忆文档"""
    try:
        memory_path = Path("memory") / layer / filename
        
        # 边界检查
        if not memory_path.exists():
            print(f"[FAIL] 错误：文件不存在: {memory_path}")
            return 1
        
        if not memory_path.suffix == '.md':
            print("[FAIL] 错误：仅支持 Markdown 文件")
            return 1
        
        # 读取内容
        content = memory_path.read_text(encoding='utf-8')
        
        print(f"[OK] 记忆内容:")
        print("-" * 80)
        print(content)
        print("-" * 80)
        
        return 0
    except Exception as e:
        print(f"[FAIL] 读取记忆失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='读取记忆文档')
    parser.add_argument('--layer', required=True, choices=['long-term', 'context', 'short-term'], help='记忆层级')
    parser.add_argument('--filename', help='记忆文件名')
    parser.add_argument('--list', action='store_true', help='列出该层级所有记忆')
    
    args = parser.parse_args()
    
    if args.list:
        return list_memories(args.layer)
    elif args.filename:
        return read_memory(args.layer, args.filename)
    else:
        parser.print_help()
        return 1

if __name__ == '__main__':
    sys.exit(main())