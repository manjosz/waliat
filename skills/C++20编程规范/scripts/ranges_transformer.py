#!/usr/bin/env python3
"""
ranges_transformer.py

动机 (Motivation):
确保代码使用Ranges管道而非传统循环，提升代码的声明式编程风格

核心能力 (Capabilities):
- 检查std::views的使用
- 验证Ranges管道的正确性
- 检测传统for循环的使用

解决痛点 (Problem Solved):
保持Ranges使用的规范性，推动从命令式向声明式编程的转变

能力边界 (Out of Scope):
- 重构循环为Ranges
- 性能基准测试

触发时机 (When It Should Be Invoked):
在代码审查期间，验证Ranges使用是否符合规范
"""

import os
import sys
import argparse
import re


def detect_ranges_usage(content):
    """
    检测Ranges的使用
    """
    suggestions = []
    
    # 检测std::ranges和std::views的使用
    ranges_patterns = [
        (r'std::ranges::', 'ranges库'),
        (r'std::views::', 'views库'),
        (r'#include\s*<ranges>', 'ranges头文件')
    ]
    
    found_patterns = []
    for pattern, desc in ranges_patterns:
        if re.search(pattern, content):
            found_patterns.append(desc)
    
    if found_patterns:
        suggestions.append(f"检测到Ranges特性使用: {', '.join(found_patterns)}")
    
    return suggestions


def detect_traditional_loops(content):
    """
    检测传统for循环的使用，提示可用Ranges替代
    """
    suggestions = []
    
    # 检测传统for循环
    for_loop_pattern = r'for\s*\(\s*(?:\w+\s+\w+\s*=.*?)?\s*;\s*.*?;\s*.*?\)\s*\{'
    for_loops = re.findall(for_loop_pattern, content)
    
    if for_loops:
        suggestions.append(f"检测到 {len(for_loops)} 处传统for循环，建议使用Ranges管道替代")
    
    # 检测范围for循环中的额外过滤/转换操作
    range_for_with_operations = r'for\s*\(\s*\w+\s+:\s+\w+\s*\)\s*\{[^}]*?(if\s+\(|find\(|count\(|transform\(|filter\()'
    complex_range_fors = re.findall(range_for_with_operations, content)
    
    if complex_range_fors:
        suggestions.append(f"检测到 {len(complex_range_fors)} 处复杂的范围for循环，可能使用Ranges管道更简洁")
    
    return suggestions


def detect_stl_algorithms(content):
    """
    检测STL算法的使用，提示可用Ranges替代
    """
    suggestions = []
    
    # 检测常见的STL算法，这些可以用Ranges管道替代
    stl_algorithms = [
        'std::find_if',
        'std::transform',
        'std::filter',  # 注意：这是假想的，实际是std::copy_if等
        'std::count_if',
        'std::remove_if',
        'std::sort',
        'std::reverse',
        'std::accumulate'
    ]
    
    found_algorithms = []
    for algo in stl_algorithms:
        if algo in content:
            found_algorithms.append(algo)
    
    if found_algorithms:
        suggestions.append(f"检测到STL算法使用: {', '.join(found_algorithms)}，某些情况下可用Ranges管道替代")
    
    return suggestions


def check_ranges_correctness(content):
    """
    检查Ranges使用的正确性
    """
    issues = []
    
    # 检查Ranges管道的链式调用
    ranges_chain_pattern = r'(std::views::\w+\s*\|)+\s*std::views::\w+'
    chains = re.findall(ranges_chain_pattern, content)
    
    if not chains:
        issues.append("未检测到Ranges管道链式调用，可能未充分利用Ranges特性")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的Ranges使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    suggestions = []
    issues = []
    
    suggestions.extend(detect_ranges_usage(content))
    suggestions.extend(detect_traditional_loops(content))
    suggestions.extend(detect_stl_algorithms(content))
    issues.extend(check_ranges_correctness(content))
    
    return suggestions, issues


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h']
    all_suggestions = {}
    all_issues = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in cpp_extensions):
                filepath = os.path.join(root, file)
                suggestions, issues = analyze_file(filepath)
                if suggestions:
                    all_suggestions[filepath] = suggestions
                if issues:
                    all_issues[filepath] = issues
    
    return all_suggestions, all_issues


def main():
    parser = argparse.ArgumentParser(description='C++20 Ranges变换工具')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--analyze-file', type=str, help='要分析的单个文件')
    
    args = parser.parse_args()
    
    all_suggestions = {}
    all_issues = {}
    
    if args.analyze_file:
        if os.path.isfile(args.analyze_file):
            suggestions, issues = analyze_file(args.analyze_file)
            if suggestions:
                all_suggestions[args.analyze_file] = suggestions
            if issues:
                all_issues[args.analyze_file] = issues
    
    if args.source_dir:
        suggestions_temp, issues_temp = analyze_directory(args.source_dir)
        all_suggestions.update(suggestions_temp)
        all_issues.update(issues_temp)
    
    # 输出结果
    has_output = False
    
    if all_suggestions:
        print("\n发现以下转换机会:")
        print("="*50)
        for filepath, suggestions in all_suggestions.items():
            print(f"\n文件: {filepath}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        has_output = True
    
    if all_issues:
        print("\n发现以下问题:")
        print("="*50)
        for filepath, issues in all_issues.items():
            print(f"\n文件: {filepath}")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
        has_output = True
    
    if not has_output:
        print("\n未发现需要改进的Ranges使用情况")
        return 0
    else:
        return 0


if __name__ == "__main__":
    exit(main())