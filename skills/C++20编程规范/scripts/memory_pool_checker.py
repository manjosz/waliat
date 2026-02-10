#!/usr/bin/env python3
"""
memory_pool_checker.py

动机 (Motivation):
确保代码使用ns_walicpp::memory接口而非裸new/delete，提高内存安全性

核心能力 (Capabilities):
- 检测new/delete的使用
- 验证内存池接口的使用
- 检查安全销毁宏的使用

解决痛点 (Problem Solved):
防止内存管理错误，确保使用安全的内存管理方式

能力边界 (Out of Scope):
- 自动修复内存管理
- 性能分析

触发时机 (When It Should Be Invoked):
在代码审查期间，验证内存管理是否符合安全规范
"""

import os
import sys
import argparse
import re


def detect_raw_memory_operations(content):
    """
    检测裸内存操作
    """
    issues = []
    
    # 检测new和delete的使用
    new_pattern = r'\bnew\b'
    delete_pattern = r'\bdelete\b'
    
    new_matches = re.findall(new_pattern, content)
    delete_matches = re.findall(delete_pattern, content)
    
    if new_matches:
        issues.append(f"检测到 {len(new_matches)} 处 'new' 操作，建议使用 ns_walicpp::memory 接口")
    
    if delete_matches:
        issues.append(f"检测到 {len(delete_matches)} 处 'delete' 操作，建议使用安全销毁宏")
    
    # 检测malloc/free
    malloc_pattern = r'\bmalloc\b|\bcalloc\b|\brealloc\b'
    free_pattern = r'\bfree\b'
    
    malloc_matches = re.findall(malloc_pattern, content)
    free_matches = re.findall(free_pattern, content)
    
    if malloc_matches:
        issues.append(f"检测到 {len(malloc_matches)} 处 C风格内存分配函数，建议使用内存池接口")
    
    if free_matches:
        issues.append(f"检测到 {len(free_matches)} 处 'free' 操作，建议使用安全销毁宏")
    
    return issues


def check_memory_pool_usage(content):
    """
    检查内存池接口的使用
    """
    suggestions = []
    
    # 检查是否使用了内存池接口
    memory_pool_pattern = r'ns_walicpp::memory|libwalicpp|asd_memory_s_'
    pool_matches = re.findall(memory_pool_pattern, content, re.IGNORECASE)
    
    if pool_matches:
        suggestions.append(f"检测到内存池接口使用: {len(pool_matches)} 处")
    else:
        suggestions.append("未检测到内存池接口使用，建议使用 ns_walicpp::memory 接口")
    
    return suggestions


def check_safe_destruction_macros(content):
    """
    检查安全销毁宏的使用
    """
    issues = []
    
    # 检查是否使用了安全销毁宏
    destruction_macro_pattern = r'asd_memory_s_'
    macro_matches = re.findall(destruction_macro_pattern, content)
    
    if not macro_matches:
        issues.append("未检测到安全销毁宏(asd_memory_s_*)的使用，可能存在内存泄漏风险")
    
    return issues


def detect_smart_pointers_usage(content):
    """
    检查智能指针的使用
    """
    suggestions = []
    
    # 检查智能指针的使用
    smart_ptr_pattern = r'std::unique_ptr|std::shared_ptr|std::weak_ptr'
    smart_ptrs = re.findall(smart_ptr_pattern, content)
    
    if smart_ptrs:
        suggestions.append(f"检测到智能指针使用: {len(smart_ptrs)} 处，这是良好的内存管理实践")
    
    return suggestions


def analyze_file(filepath):
    """分析单个文件的内存管理使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    suggestions = []
    
    issues.extend(detect_raw_memory_operations(content))
    suggestions.extend(check_memory_pool_usage(content))
    issues.extend(check_safe_destruction_macros(content))
    suggestions.extend(detect_smart_pointers_usage(content))
    
    return issues, suggestions


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h']
    all_issues = {}
    all_suggestions = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in cpp_extensions):
                filepath = os.path.join(root, file)
                issues, suggestions = analyze_file(filepath)
                if issues:
                    all_issues[filepath] = issues
                if suggestions:
                    all_suggestions[filepath] = suggestions
    
    return all_issues, all_suggestions


def main():
    parser = argparse.ArgumentParser(description='C++20 内存池使用检查器')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--analyze-file', type=str, help='要分析的单个文件')
    
    args = parser.parse_args()
    
    all_issues = {}
    all_suggestions = {}
    
    if args.analyze_file:
        if os.path.isfile(args.analyze_file):
            issues, suggestions = analyze_file(args.analyze_file)
            if issues:
                all_issues[args.analyze_file] = issues
            if suggestions:
                all_suggestions[args.analyze_file] = suggestions
    
    if args.source_dir:
        issues_temp, suggestions_temp = analyze_directory(args.source_dir)
        all_issues.update(issues_temp)
        all_suggestions.update(suggestions_temp)
    
    # 输出结果
    has_output = False
    
    if all_issues:
        print("\n发现以下问题:")
        print("="*50)
        for filepath, issues in all_issues.items():
            print(f"\n文件: {filepath}")
            for i, issue in enumerate(issues, 1):
                print(f"  {i}. {issue}")
        has_output = True
    
    if all_suggestions:
        print("\n发现以下良好实践:")
        print("="*50)
        for filepath, suggestions in all_suggestions.items():
            print(f"\n文件: {filepath}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        has_output = True
    
    if not has_output:
        print("\n未发现内存管理相关的问题或建议")
        return 0
    else:
        return 1 if all_issues else 0


if __name__ == "__main__":
    exit(main())