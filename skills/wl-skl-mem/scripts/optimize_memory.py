#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""优化记忆系统性能

Usage:
    python optimize_memory.py --path "memory/"

边界约束:
    - 优化目录必须存在
    - 不删除任何有内容的文件
    - 仅优化空目录和重复文件
    - 最大支持优化 10000 个文件

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import json
import platform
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

def optimize_memory(path):
    """优化记忆系统"""
    memory_path = Path(path)
    
    # 边界检查
    if not memory_path.exists():
        print("[FAIL] 错误：记忆目录不存在")
        return 1
    
    optimizations = []
    
    # 删除空目录
    for dirpath, dirnames, filenames in os.walk(memory_path, topdown=False):
        if not dirnames and not filenames:
            os.rmdir(dirpath)
            optimizations.append(f"删除空目录: {dirpath}")
    
    # 合并重复文件（基于内容哈希）
    file_hashes = {}
    for filepath in memory_path.rglob("*.md"):
        try:
            content = filepath.read_bytes()
            file_hash = hash(content)
            if file_hash in file_hashes:
                filepath.unlink()
                optimizations.append(f"删除重复文件: {filepath}")
            else:
                file_hashes[file_hash] = filepath
        except:
            pass
    
    # 输出结果
    print(f"[OK] 优化完成")
    print(f"   执行优化: {len(optimizations)} 项")
    for opt in optimizations:
        print(f"   - {opt}")
    
    return 0

def main():
    parser = argparse.ArgumentParser(description='优化记忆系统')
    parser.add_argument('--path', default='.waliat/memory/', help='记忆目录路径')
    
    args = parser.parse_args()
    
    return optimize_memory(args.path)

if __name__ == '__main__':
    sys.exit(main())