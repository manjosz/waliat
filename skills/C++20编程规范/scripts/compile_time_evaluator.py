#!/usr/bin/env python3
"""
compile_time_evaluator.py

动机 (Motivation):
验证代码是否最大化使用编译期计算，提升程序运行时性能

核心能力 (Capabilities):
- 检查consteval和constexpr的使用
- 评估编译期计算的利用率
- 生成性能报告

解决痛点 (Problem Solved):
确保代码充分利用C++20的编译期计算能力

能力边界 (Out of Scope):
- 优化性能问题
- 运行时性能分析

触发时机 (When It Should Be Invoked):
在性能关键代码的开发过程中运行
"""

import os
import sys
import argparse
import re


def check_constexpr_usage(content):
    """
    检查constexpr的使用
    """
    findings = []
    
    # 检查constexpr函数
    constexpr_func_pattern = r'constexpr\s+\w+.*?\s+\w+\s*\([^)]*\)\s*\{'
    constexpr_funcs = re.findall(constexpr_func_pattern, content)
    
    if constexpr_funcs:
        findings.append(f"检测到 {len(constexpr_funcs)} 个constexpr函数定义")
    
    # 检查constexpr变量
    constexpr_var_pattern = r'constexpr\s+\w+.*?\s+\w+\s*='
    constexpr_vars = re.findall(constexpr_var_pattern, content)
    
    if constexpr_vars:
        findings.append(f"检测到 {len(constexpr_vars)} 个constexpr变量定义")
    
    return findings


def check_consteval_usage(content):
    """
    检查consteval的使用（C++20新特性）
    """
    findings = []
    
    # 检查consteval函数
    consteval_pattern = r'consteval\s+\w+.*?\s+\w+\s*\([^)]*\)\s*\{'
    consteval_funcs = re.findall(consteval_pattern, content)
    
    if consteval_funcs:
        findings.append(f"检测到 {len(consteval_funcs)} 个consteval函数定义")
    else:
        findings.append("未检测到consteval函数使用，可能存在编译期计算利用率不足的问题")
    
    return findings


def detect_compile_time_computations(content):
    """
    检测可能的编译期计算机会
    """
    suggestions = []
    
    # 检测可能适合编译期计算的常量表达式
    literal_constant_pattern = r'=s*(\d+\.?\d*|\w+\s*[-+*/]\s*\w+|\w+\s*[-+*/]\s*\d+)'
    literal_constants = re.findall(literal_constant_pattern, content)
    
    # 检测简单的算术运算
    simple_arithmetic_pattern = r'=\s*(\d+\s*[-+*/]\s*\d+(?:\s*[-+*/]\s*\d+)*)'
    arithmetic_ops = re.findall(simple_arithmetic_pattern, content)
    
    if arithmetic_ops:
        suggestions.append(f"检测到 {len(arithmetic_ops)} 处简单算术运算，建议使用constexpr或consteval进行编译期计算")
    
    return suggestions


def evaluate_template_metaprogramming(content):
    """
    评估模板元编程的使用，可能可以用编译期计算替代
    """
    findings = []
    
    # 检测模板特化，可能可以用consteval替代
    template_specialization_pattern = r'template\s*<>\s*\w+.*?\s+\w+\s*\([^)]*\)'
    template_specs = re.findall(template_specialization_pattern, content)
    
    if template_specs:
        findings.append(f"检测到 {len(template_specs)} 处模板特化，部分场景可用consteval函数替代")
    
    return findings


def check_if_constexpr_applicable(content):
    """
    检查是否存在适合使用constexpr的函数
    """
    suggestions = []
    
    # 检查简单的getter函数，适合使用constexpr
    getter_pattern = r'\w+\s+get\w*\s*\([^)]*\)\s*\{\s*return\s+\w+;\s*\}'
    getters = re.findall(getter_pattern, content)
    
    if getters:
        suggestions.append(f"检测到 {len(getters)} 个简单的getter函数，建议使用constexpr修饰")
    
    return suggestions


def analyze_file(filepath):
    """分析单个文件的编译期计算使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    findings = []
    suggestions = []
    
    findings.extend(check_constexpr_usage(content))
    findings.extend(check_consteval_usage(content))
    suggestions.extend(detect_compile_time_computations(content))
    findings.extend(evaluate_template_metaprogramming(content))
    suggestions.extend(check_if_constexpr_applicable(content))
    
    return findings, suggestions


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h']
    all_findings = {}
    all_suggestions = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in cpp_extensions):
                filepath = os.path.join(root, file)
                findings, suggestions = analyze_file(filepath)
                if findings:
                    all_findings[filepath] = findings
                if suggestions:
                    all_suggestions[filepath] = suggestions
    
    return all_findings, all_suggestions


def main():
    parser = argparse.ArgumentParser(description='C++20 编译期计算评估工具')
    parser.add_argument('--source-dir', type=str, help='源代码目录路径')
    parser.add_argument('--analyze-file', type=str, help='要分析的单个文件')
    
    args = parser.parse_args()
    
    all_findings = {}
    all_suggestions = {}
    
    if args.analyze_file:
        if os.path.isfile(args.analyze_file):
            findings, suggestions = analyze_file(args.analyze_file)
            if findings:
                all_findings[args.analyze_file] = findings
            if suggestions:
                all_suggestions[args.analyze_file] = suggestions
    
    if args.source_dir:
        findings_temp, suggestions_temp = analyze_directory(args.source_dir)
        all_findings.update(findings_temp)
        all_suggestions.update(suggestions_temp)
    
    # 输出结果
    has_output = False
    
    if all_findings:
        print("\n编译期计算使用情况:")
        print("="*50)
        for filepath, findings in all_findings.items():
            print(f"\n文件: {filepath}")
            for i, finding in enumerate(findings, 1):
                print(f"  {i}. {finding}")
        has_output = True
    
    if all_suggestions:
        print("\n编译期计算优化建议:")
        print("="*50)
        for filepath, suggestions in all_suggestions.items():
            print(f"\n文件: {filepath}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        has_output = True
    
    if not has_output:
        print("\n未发现编译期计算相关的问题或建议")
        return 0
    else:
        return 0


if __name__ == "__main__":
    exit(main())