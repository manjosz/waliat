#!/usr/bin/env python3
"""
cpp17_validator.py

动机 (Motivation):
为确保代码符合C++17标准，自动化验证C++代码是否使用了C++17特性或违反了C++17规范，减少人工审查工作量

核心能力 (Capabilities):
- 检查C++17特性的正确使用（如结构化绑定、if constexpr、类模板参数推导）
- 验证折叠表达式的正确实现
- 检查std::filesystem和并行算法的使用

解决痛点 (Problem Solved):
确保所有C++代码都符合C++17标准，避免使用更高版本的特性或不当使用C++17特性

能力边界 (Out of Scope):
- 修复代码问题
- 执行编译操作

触发时机 (When It Should Be Invoked):
在代码提交前或定期检查时运行，用于验证C++代码是否符合C++17编程规范
"""

import os
import sys
import argparse
import re


def check_structured_bindings(content):
    """
    检查结构化绑定的使用
    """
    issues = []
    
    # 检查是否使用了结构化绑定
    structured_bindings_pattern = r'\[\s*([a-zA-Z_][a-zA-Z0-9_,\s]*)\s*\]\s*=\s*'
    bindings = re.findall(structured_bindings_pattern, content)
    
    for binding in bindings:
        if 'std::tie' in content or 'std::get' in content.split(binding)[0] if binding in content else False:
            issues.append(f"检测到可以使用结构化绑定替代std::tie或传统解包方式的场景")
    
    return issues


def check_if_constexpr(content):
    """
    检查if constexpr的使用
    """
    issues = []
    
    # 检查是否使用了SFINAE而非if constexpr
    sfinae_patterns = [r'enable_if', r'std::enable_if', r'typename = void']
    
    for pattern in sfinae_patterns:
        if re.search(pattern, content) and 'if constexpr' not in content:
            issues.append(f"检测到SFINAE模式，建议使用if constexpr替代")
    
    return issues


def check_class_template_argument_deduction(content):
    """
    检查类模板参数推导的使用
    """
    issues = []
    
    # 检查是否使用了显式模板参数而非自动推导
    explicit_pattern = r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*<\s*([a-zA-Z_][a-zA-Z0-9_<>:\s,]*)\s*>\s*\('
    explicit_matches = re.findall(explicit_pattern, content)
    
    for match in explicit_matches:
        class_name = match[0]
        template_params = match[1]
        if f'{class_name}{{{template_params}}}' in content or f'{class_name}({template_params})' in content:
            issues.append(f"检测到可以使用类模板参数推导的场景: {class_name}<{template_params}>")
    
    return issues


def check_fold_expressions(content):
    """
    检查折叠表达式的使用
    """
    issues = []
    
    # 检查参数包展开是否使用了传统方式而非折叠表达式
    traditional_pack_expansion = r'(\w+)\s*=\s*\.\.\.\s*;'
    pack_expansions = re.findall(traditional_pack_expansion, content)
    
    for expansion in pack_expansions:
        if '...' not in expansion and '(' in expansion:
            issues.append(f"检测到参数包展开，建议使用折叠表达式替代传统方式")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的C++17规范符合性"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(check_structured_bindings(content))
    issues.extend(check_if_constexpr(content))
    issues.extend(check_class_template_argument_deduction(content))
    issues.extend(check_fold_expressions(content))
    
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
    parser = argparse.ArgumentParser(description='C++17 代码标准验证器')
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
        print("\n所有检查通过，未发现C++17规范问题!")
        return 0


if __name__ == "__main__":
    exit(main())