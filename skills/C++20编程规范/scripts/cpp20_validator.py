#!/usr/bin/env python3
"""
cpp20_validator.py

动机 (Motivation):
为确保代码符合C++20标准，自动化验证C++代码是否使用了C++20特性或违反了C++20规范，减少人工审查工作量

核心能力 (Capabilities):
- 检查C++20特性的正确使用（如Concepts、Coroutines、Modules、Ranges）
- 验证consteval和constexpr的使用
- 检查std::format和std::span的使用

解决痛点 (Problem Solved):
确保所有C++代码都符合C++20标准，避免使用更高版本的特性或不当使用C++20特性

能力边界 (Out of Scope):
- 修复代码问题
- 执行编译操作

触发时机 (When It Should Be Invoked):
在代码提交前或定期检查时运行，用于验证C++代码是否符合C++20编程规范
"""

import os
import sys
import argparse
import re


def check_concepts_usage(content):
    """
    检查Concepts的使用
    """
    issues = []
    
    # 检查Concepts定义
    concept_pattern = r'concept\s+(\w+)\s*=\s*.*?;'
    concepts = re.findall(concept_pattern, content)
    
    # 检查requires子句
    requires_pattern = r'requires\s+.*?\{'
    requires_clauses = re.findall(requires_pattern, content)
    
    if not concepts and not requires_clauses:
        issues.append("代码中未使用C++20 Concepts，仍可能使用SFINAE模式")
    
    return issues


def check_coroutines_usage(content):
    """
    检查Coroutines的使用
    """
    issues = []
    
    # 检查协程关键字
    coroutine_keywords = ['co_await', 'co_return', 'co_yield']
    found_keywords = []
    
    for keyword in coroutine_keywords:
        if keyword in content:
            found_keywords.append(keyword)
    
    if found_keywords:
        issues.append(f"检测到协程关键字使用: {', '.join(found_keywords)}")
    
    return issues


def check_ranges_usage(content):
    """
    检查Ranges的使用
    """
    issues = []
    
    # 检查Ranges库的使用
    ranges_patterns = [r'std::ranges::', r'std::views::', r'#include\s*<ranges>']
    found_ranges = []
    
    for pattern in ranges_patterns:
        if re.search(pattern, content):
            found_ranges.append(pattern)
    
    if not found_ranges:
        issues.append("代码中未使用C++20 Ranges库，可能仍使用传统循环")
    
    return issues


def check_modules_usage(content):
    """
    检查Modules的使用
    """
    issues = []
    
    # 检查模块导入
    module_imports = ['import ', 'module ']
    found_modules = []
    
    for imp in module_imports:
        if imp in content:
            found_modules.append(imp)
    
    if found_modules:
        issues.append(f"检测到Modules使用: {', '.join(found_modules)}")
    
    return issues


def check_consteval_usage(content):
    """
    检查consteval的使用
    """
    issues = []
    
    # 检查consteval关键字
    if 'consteval' in content:
        issues.append("检测到consteval关键字使用")
    else:
        issues.append("代码中未使用consteval，可能未充分利用C++20编译期计算")
    
    return issues


def check_format_usage(content):
    """
    检查std::format的使用
    """
    issues = []
    
    # 检查std::format的使用
    if 'std::format' in content:
        issues.append("检测到std::format使用")
    elif 'printf' in content or 'sprintf' in content:
        issues.append("检测到传统C风格格式化函数，建议使用std::format")
    
    return issues


def check_span_usage(content):
    """
    检查std::span的使用
    """
    issues = []
    
    # 检查std::span的使用
    if 'std::span' in content:
        issues.append("检测到std::span使用")
    else:
        # 检查是否使用了原始指针+长度的模式
        raw_pointer_pattern = r'\w+\s*\*\s*\w+\s*,\s*std::size_t'
        raw_pointers = re.findall(raw_pointer_pattern, content)
        if raw_pointers:
            issues.append(f"检测到 {len(raw_pointers)} 处原始指针+长度模式，建议使用std::span")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的C++20规范符合性"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(check_concepts_usage(content))
    issues.extend(check_coroutines_usage(content))
    issues.extend(check_ranges_usage(content))
    issues.extend(check_modules_usage(content))
    issues.extend(check_consteval_usage(content))
    issues.extend(check_format_usage(content))
    issues.extend(check_span_usage(content))
    
    return issues


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h', '.ixx', '.cppm']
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
    parser = argparse.ArgumentParser(description='C++20 代码标准验证器')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--exclude-patterns', nargs='*', default=[], help='排除模式')
    parser.add_argument('files', nargs='*', help='要检查的文件')
    
    args = parser.parse_args()
    
    if not args.files and not args.source_dir:
        print("错误: 请提供要检查的文件或源代码目录")
        sys.exit(1)
    
    all_issues = {}
    
    if args.files:
        for filepath in args.files:
            if os.path.isfile(filepath):
                issues = analyze_file(filepath)
                if issues:
                    all_issues[filepath] = issues
    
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
        print("\n所有检查通过，未发现C++20规范问题!")
        return 0


if __name__ == "__main__":
    exit(main())