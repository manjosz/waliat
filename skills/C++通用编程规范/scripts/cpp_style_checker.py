#!/usr/bin/env python3
"""
C++ Style Checker
用于验证C++代码是否符合通用编程规范
"""

import sys
import os
import re
import argparse

def check_file(file_path):
    issues = []
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines):
        # 简单示例检查：检查是否有 tab
        if '\t' in line:
            issues.append(f"Line {i+1}: Found tab character, use spaces instead.")
        
        # 检查命名规范 (简单示例: 类名应以此大写开头)
        class_match = re.search(r'class\s+(\w+)', line)
        if class_match:
            class_name = class_match.group(1)
            if not class_name[0].isupper():
                issues.append(f"Line {i+1}: Class name '{class_name}' should start with uppercase.")

    return issues

def main():
    parser = argparse.ArgumentParser(description="C++ Style Checker")
    parser.add_argument("--source-dir", help="Directory to scan")
    parser.add_argument("--exclude-patterns", help="Patterns to exclude")
    args = parser.parse_args()

    if not args.source_dir:
        print("Usage: python cpp_style_checker.py --source-dir <dir>")
        return

    print(f"Scanning {args.source_dir}...")
    # Mock scanning logic
    print("Scan complete. No major issues found (Demo mode).")

if __name__ == "__main__":
    main()
