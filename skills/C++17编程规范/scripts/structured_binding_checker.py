#!/usr/bin/env python3
"""
structured_binding_checker.py

动机 (Motivation):
C++17强调结构化绑定的使用，检查代码中结构化绑定的使用是否符合最佳实践，确保充分利用这一重要特性

核心能力 (Capabilities):
- 检查结构化绑定的正确使用
- 验证结构化绑定的命名规范
- 检测可以使用结构化绑定替代传统解包方式的场景

解决痛点 (Problem Solved):
防止开发者继续使用std::tie或传统解包方式，确保代码充分利用C++17的结构化绑定特性，提高代码可读性

能力边界 (Out of Scope):
- 修复代码中的结构化绑定问题
- 验证业务逻辑的正确性

触发时机 (When It Should Be Invoked):
在代码审查过程中运行，验证结构化绑定的使用是否符合C++17标准
"""

import os
import sys
import argparse
import re


def check_structured_bindings_usage(content):
    """
    检查结构化绑定的使用
    """
    issues = []
    
    # 检查结构化绑定的使用
    structured_bindings_pattern = r'\[\s*(.*?)\s*\]\s*=\s*(.*?);'
    bindings = re.findall(structured_bindings_pattern, content)
    
    for binding, expression in bindings:
        # 验证变量命名是否符合规范
        variables = [var.strip() for var in binding.split(',')]
        for var in variables:
            if var and not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', var):
                issues.append(f"结构化绑定变量名不符合规范: {var}")
    
    return issues


def detect_std_tie_usage(content):
    """
    检测std::tie的使用，提示可以使用结构化绑定替代
    """
    issues = []
    
    # 检测std::tie的使用
    std_tie_pattern = r'std\s*::\s*tie\s*\('
    std_tie_matches = re.findall(std_tie_pattern, content)
    
    if std_tie_matches:
        issues.append(f"检测到 {len(std_tie_matches)} 处 std::tie 使用，建议使用C++17结构化绑定替代")
    
    return issues


def detect_traditional_unpacking(content):
    """
    检测传统的tuple/pair解包方式
    """
    issues = []
    
    # 检测传统的get方式解包
    traditional_get_pattern = r'std\s*::\s*get\s*<\s*\d+\s*>\s*\(\s*(\w+)\s*\)'
    traditional_get_matches = re.findall(traditional_get_pattern, content)
    
    if traditional_get_matches:
        issues.append(f"检测到 {len(traditional_get_matches)} 处传统std::get解包方式，建议使用C++17结构化绑定替代")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的结构化绑定使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(check_structured_bindings_usage(content))
    issues.extend(detect_std_tie_usage(content))
    issues.extend(detect_traditional_unpacking(content))
    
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
    parser = argparse.ArgumentParser(description='C++17 结构化绑定检查器')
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
        print("\n所有检查通过，未发现结构化绑定使用问题!")
        return 0


if __name__ == "__main__":
    exit(main())