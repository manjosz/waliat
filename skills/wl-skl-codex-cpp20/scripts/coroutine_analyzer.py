#!/usr/bin/env python3
"""
coroutine_analyzer.py

动机 (Motivation):
分析协程的使用是否正确，特别是frame生命周期和潜在的悬挂引用问题

核心能力 (Capabilities):
- 检测co_await和co_return的使用
- 分析协程frame的生命周期
- 检测潜在的悬挂引用问题

解决痛点 (Problem Solved):
防止协程相关的内存安全问题和悬挂引用

能力边界 (Out of Scope):
- 修复协程实现
- 验证协程逻辑的正确性

触发时机 (When It Should Be Invoked):
在审查包含协程的代码时运行
"""

import os
import sys
import argparse
import re


def detect_coroutine_keywords(content):
    """
    检测协程关键字
    """
    issues = []
    
    keywords = ['co_await', 'co_return', 'co_yield']
    found_keywords = []
    
    for keyword in keywords:
        if keyword in content:
            count = len(re.findall(r'\b' + keyword + r'\b', content))
            found_keywords.append(f"{keyword}({count}次)")
    
    if found_keywords:
        issues.append(f"检测到协程关键字: {', '.join(found_keywords)}")
    
    return issues


def check_lifetime_issues(content):
    """
    检查协程中的生命周期问题
    """
    issues = []
    
    # 检查可能的悬挂引用问题
    # 检查局部变量在协程中的使用
    local_ref_pattern = r'(auto&|&)\s+\w+\s*=\s*(\w+)\s*(?=;|\n).*?(co_await|co_return|co_yield)'
    local_refs = re.findall(local_ref_pattern, content, re.DOTALL | re.IGNORECASE)
    
    for ref_type, var_name, coro_keyword in local_refs:
        issues.append(f"检测到可能的悬挂引用问题: 局部变量 '{var_name}' 通过引用被捕获并在协程中使用")
    
    # 检查临时对象的引用
    temp_ref_pattern = r'(auto&|&)\s+\w+\s*=\s*.*?\s*(?=;|\n).*?(co_await|co_return|co_yield)'
    temp_refs = re.findall(temp_ref_pattern, content, re.DOTALL | re.IGNORECASE)
    
    for ref_type, coro_keyword in temp_refs:
        issues.append(f"检测到可能的临时对象引用问题: 可能在协程挂起后引用失效")
    
    return issues


def check_coroutine_return_types(content):
    """
    检查协程返回类型
    """
    issues = []
    
    # 检查是否使用了合适的协程返回类型
    valid_return_types = [r'future<', r'task<', r'generator<', r'async_generator<']
    has_valid_return = any(re.search(pattern, content, re.IGNORECASE) for pattern in valid_return_types)
    
    if not has_valid_return:
        issues.append("未检测到C++20推荐的协程返回类型（如task, generator等），可能存在返回类型不当的问题")
    
    return issues


def check_suspend_points(content):
    """
    检查协程挂起点
    """
    issues = []
    
    # 检查协程挂起点的使用
    suspend_points = re.findall(r'\bco_await\b', content)
    if len(suspend_points) == 0:
        issues.append("协程中未检测到挂起点(co_await)，这可能导致协程无法正确暂停和恢复")
    elif len(suspend_points) > 10:  # 假设阈值
        issues.append(f"检测到过多挂起点({len(suspend_points)}个)，可能影响性能")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的协程使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(detect_coroutine_keywords(content))
    issues.extend(check_lifetime_issues(content))
    issues.extend(check_coroutine_return_types(content))
    issues.extend(check_suspend_points(content))
    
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
    parser = argparse.ArgumentParser(description='C++20 协程分析器')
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
        print("\n所有检查通过，未发现协程使用问题!")
        return 0


if __name__ == "__main__":
    exit(main())