#!/usr/bin/env python3
"""
structured_binding_converter.py

动机 (Motivation):
自动将代码中的传统解包方式（如std::tie, std::get）转换为C++17的结构化绑定，提升代码可读性和现代C++特性使用

核心能力 (Capabilities):
- 检测std::tie和std::get的传统解包方式
- 提供转换为结构化绑定的建议
- 分析转换的可行性

解决痛点 (Problem Solved):
简化从传统C++代码迁移到C++17结构化绑定的过程，减少手动重构工作量

能力边界 (Out of Scope):
- 自动重写源代码文件
- 验证转换后的代码功能正确性

触发时机 (When It Should Be Invoked):
当需要将代码中的tuple解包转换为结构化绑定时调用
"""

import os
import sys
import argparse
import re


def detect_std_tie_patterns(content):
    """
    检测std::tie模式
    """
    suggestions = []
    
    # 检测std::tie模式
    std_tie_pattern = r'(std\s*::\s*tie\s*\([^)]+\))\s*=\s*(.+?);'
    matches = re.findall(std_tie_pattern, content)
    
    for tie_expr, assignment in matches:
        suggestion = f"建议将 {tie_expr} 转换为结构化绑定: auto [{tie_expr.replace('std :: tie', '').replace('(', '').replace(')', '')}] = {assignment};"
        suggestions.append(suggestion)
    
    return suggestions


def detect_std_get_patterns(content):
    """
    检测std::get模式
    """
    suggestions = []
    
    # 检测连续的std::get访问同一对象的模式
    # 匹配多个std::get访问同一变量的情况
    get_pattern = r'std\s*::\s*get\s*<\s*(\d+)\s*>\s*\(\s*(\w+)\s*\)'
    matches = re.findall(get_pattern, content)
    
    # 检查是否有多个不同的索引访问同一个变量
    var_indices = {}
    for idx, var in matches:
        if var not in var_indices:
            var_indices[var] = []
        var_indices[var].append(idx)
    
    for var, indices in var_indices.items():
        if len(indices) > 1:  # 如果有多个不同的索引访问
            indices_sorted = sorted(set(indices))
            vars_list = [f"val_{idx}" for idx in indices_sorted]
            vars_str = ", ".join(vars_list)
            suggestion = f"建议将多个std::get({var})访问转换为结构化绑定: auto [{vars_str}] = {var};"
            suggestions.append(suggestion)
    
    return suggestions


def detect_pair_decomposition(content):
    """
    检测pair分解模式
    """
    suggestions = []
    
    # 检测std::make_pair或pair的分解
    pair_pattern = r'(\w+)\.first\s*;\s*(\w+)\.second\s*;'
    matches = re.findall(pair_pattern, content)
    
    for first_var, second_var in matches:
        suggestion = f"如果可以从源头获取pair对象，建议使用结构化绑定: auto [{first_var}, {second_var}] = pair_object;"
        suggestions.append(suggestion)
    
    return suggestions


def analyze_file(filepath):
    """分析单个文件的结构化绑定转换机会"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    suggestions = []
    suggestions.extend(detect_std_tie_patterns(content))
    suggestions.extend(detect_std_get_patterns(content))
    suggestions.extend(detect_pair_decomposition(content))
    
    return suggestions


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h']
    all_suggestions = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in cpp_extensions):
                filepath = os.path.join(root, file)
                suggestions = analyze_file(filepath)
                if suggestions:
                    all_suggestions[filepath] = suggestions
    
    return all_suggestions


def main():
    parser = argparse.ArgumentParser(description='C++17 结构化绑定转换工具')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--analyze-file', type=str, help='要分析的单个文件')
    
    args = parser.parse_args()
    
    all_suggestions = {}
    
    if args.analyze_file:
        if os.path.isfile(args.analyze_file):
            suggestions = analyze_file(args.analyze_file)
            if suggestions:
                all_suggestions[args.analyze_file] = suggestions
    
    if args.source_dir:
        all_suggestions.update(analyze_directory(args.source_dir))
    
    # 输出结果
    if all_suggestions:
        print("\n发现以下转换机会:")
        print("="*50)
        for filepath, suggestions in all_suggestions.items():
            print(f"\n文件: {filepath}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        
        print(f"\n总共发现 {sum(len(v) for v in all_suggestions.values())} 个转换机会")
        return 0
    else:
        print("\n未发现需要转换为结构化绑定的机会")
        return 0


if __name__ == "__main__":
    exit(main())