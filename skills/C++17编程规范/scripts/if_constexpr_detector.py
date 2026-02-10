#!/usr/bin/env python3
"""
if_constexpr_detector.py

动机 (Motivation):
C++17的if constexpr特性允许在编译时进行条件判断，检测代码中是否正确使用了这一特性，避免使用复杂的SFINAE技巧

核心能力 (Capabilities):
- 检测if constexpr的使用
- 识别可以使用if constexpr替代SFINAE的场景
- 检查if constexpr语法的正确性

解决痛点 (Problem Solved):
确保代码使用更简洁的if constexpr替代复杂的SFINAE技巧，提高代码可读性和可维护性

能力边界 (Out of Scope):
- 修复代码中的SFINAE到if constexpr的转换
- 验证编译时条件逻辑的正确性

触发时机 (When It Should Be Invoked):
在代码审查过程中运行，验证if constexpr的使用是否符合C++17标准
"""

import os
import sys
import argparse
import re


def detect_if_constexpr_usage(content):
    """
    检测if constexpr的使用
    """
    issues = []
    
    # 检测if constexpr的使用
    if_constexpr_pattern = r'if\s+constexpr\s*\('
    matches = re.findall(if_constexpr_pattern, content)
    
    if matches:
        issues.append(f"检测到 {len(matches)} 处 if constexpr 使用")
    
    return issues


def detect_sfinae_patterns(content):
    """
    检测SFINAE模式，提示可以使用if constexpr替代
    """
    issues = []
    
    # 检测常见的SFINAE模式
    sfinae_patterns = [
        r'enable_if',
        r'std::enable_if',
        r'typename = void',
        r'declval',
        r'is_same',
        r'is_base_of',
        r'internal::detector',
    ]
    
    for pattern in sfinae_patterns:
        matches = re.findall(r'\b' + pattern + r'\b', content)
        if matches:
            issues.append(f"检测到 {len(matches)} 处 '{pattern}' 模式，建议使用if constexpr替代SFINAE")
    
    return issues


def check_if_constexpr_syntax(content):
    """
    检查if constexpr语法的正确性
    """
    issues = []
    
    # 查找if constexpr语句块
    if_constexpr_blocks = re.findall(r'if\s+constexpr\s*\(([^)]+)\)\s*\{?[^}]*\}?', content)
    
    for block in if_constexpr_blocks:
        # 检查条件是否是编译时常量表达式
        if 'sizeof' not in block and 'std::is_' not in block and 'decltype' not in block:
            issues.append(f"if constexpr条件可能不是编译时常量表达式: {block[:50]}...")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的if constexpr使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(detect_if_constexpr_usage(content))
    issues.extend(detect_sfinae_patterns(content))
    issues.extend(check_if_constexpr_syntax(content))
    
    return issues


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h']
    all_issues = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in cpp_extensions):
                filepath = os.path.join(root, file)
                issues = analyze_file(filepath)
                if issues:
                    all_issues[filepath] = issues
    
    return all_issues


def main():
    parser = argparse.ArgumentParser(description='C++17 if constexpr检测器')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--analyze-file', type=str, help='要分析的单个文件')
    
    args = parser.parse_args()
    
    all_issues = {}
    
    if args.analyze_file:
        if os.path.isfile(args.analyze_file):
            issues = analyze_file(args.analyze_file)
            if issues:
                all_issues[args.analyze_file] = issues
    
    if args.source_dir:
        all_issues.update(analyze_directory(args.source_dir))
    
    # 输出结果
    if all_issues:
        print("\n发现以下问题:")
        print("="*50)
        for filepath, issues in all_issues.items():
            print(f"\n文件: {filepath}")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
        
        print(f"\n总共发现 {sum(len(v) for v in all_issues.values())} 个问题")
        return 1
    else:
        print("\n所有检查通过，未发现if constexpr使用问题!")
        return 0


if __name__ == "__main__":
    exit(main())