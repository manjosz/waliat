#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证记忆系统的完整性

Usage:
    python validate_memory.py --path "memory/"

边界约束:
    - 验证目录必须存在
    - 必须包含三层记忆目录结构
    - 每个目录必须包含 README.md
    - 文件编码必须为 UTF-8

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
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

def validate_memory(path):
    """验证记忆系统"""
    memory_path = Path(path)
    
    # 边界检查
    if not memory_path.exists():
        print("[FAIL] 错误：记忆目录不存在")
        return 1
    
    issues = []
    
    # 检查三层目录结构
    required_dirs = ["long-term", "context", "short-term"]
    for dir_name in required_dirs:
        dir_path = memory_path / dir_name
        if not dir_path.exists():
            issues.append(f"缺失目录: {dir_name}")
        else:
            # 检查 README.md
            readme_path = dir_path / "README.md"
            if not readme_path.exists():
                issues.append(f"缺失文件: {dir_name}/README.md")
    
    # 检查文件编码
    for md_file in memory_path.rglob("*.md"):
        try:
            md_file.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            issues.append(f"编码错误: {md_file}")
    
    # 输出结果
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
    parser.add_argument('--path', default='memory/', help='记忆目录路径')
    
    args = parser.parse_args()
    
    return validate_memory(args.path)

if __name__ == '__main__':
    sys.exit(main())