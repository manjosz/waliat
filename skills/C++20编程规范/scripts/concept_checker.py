#!/usr/bin/env python3
"""
concept_checker.py

动机 (Motivation):
C++20强调Concepts的使用，检查代码中Concepts的使用是否符合最佳实践，确保替代SFINAE

核心能力 (Capabilities):
- 检查Concepts的正确定义
- 验证requires子句的使用
- 检测SFINAE模式的使用

解决痛点 (Problem Solved):
确保代码使用Concepts替代SFINAE，提高代码可读性和可维护性

能力边界 (Out of Scope):
- 修复Concepts定义
- 验证业务逻辑的正确性

触发时机 (When It Should Be Invoked):
在代码审查过程中运行，验证Concepts是否符合C++20标准
"""

import os
import sys
import argparse
import re


def check_concept_definitions(content):
    """
    检查Concept定义
    """
    issues = []
    
    # 检查Concept定义模式
    concept_pattern = r'template\s*<.*?>\s*concept\s+(\w+)\s*=\s*(.*?);'
    concepts = re.findall(concept_pattern, content, re.DOTALL)
    
    for name, definition in concepts:
        # 检查定义是否过于简单或复杂
        if len(definition.strip()) < 5:
            issues.append(f"Concept '{name}' 定义过于简单，可能不够具体")
        elif len(definition.strip()) > 200:
            issues.append(f"Concept '{name}' 定义过于复杂，可能难以理解和维护")
    
    return issues


def check_requires_clauses(content):
    """
    检查requires子句的使用
    """
    issues = []
    
    # 检查requires子句
    requires_pattern = r'requires\s+((?:.(?!{|;))*?)\s*(?=\{|;)'
    requires_clauses = re.findall(requires_pattern, content, re.DOTALL)
    
    for clause in requires_clauses:
        # 检查是否使用了有意义的约束
        if 'true' in clause or 'false' in clause:
            issues.append(f"Requires子句包含硬编码的bool值，可能约束不够具体: {clause.strip()[:50]}...")
    
    return issues


def detect_sfinae_patterns(content):
    """
    检测SFINAE模式，提示应该使用Concepts替代
    """
    issues = []
    
    # 检测常见的SFINAE模式
    sfinae_patterns = {
        'std::enable_if': r'std\s*::\s*enable_if',
        'decltype with SFINAE': r'decltype\s*\(\s*.*\s*\)',
        'SFINAE function overload': r'->\s*std::enable_if_t',
        'void_t pattern': r'std::void_t',
        'is_same pattern': r'std::is_same',
        'is_base_of pattern': r'std::is_base_of',
        'is_convertible pattern': r'std::is_convertible'
    }
    
    for pattern_name, pattern in sfinae_patterns.items():
        matches = re.findall(pattern, content)
        if matches:
            issues.append(f"检测到 {len(matches)} 处 '{pattern_name}' SFINAE模式，建议使用Concepts替代")
    
    return issues


def check_concept_usage_in_templates(content):
    """
    检查Concepts在模板中的使用
    """
    issues = []
    
    # 检查是否在模板中使用了Concepts
    template_pattern = r'template\s*<\s*typename\s+\w+\s*>'
    templates = re.findall(template_pattern, content)
    
    # 检查是否使用了Concepts约束的模板
    concept_template_pattern = r'template\s*<\s*(\w+)\s*<\s*\w+\s*>\s*>\s*.*?\s+[\w:]+\s*='
    concept_templates = re.findall(concept_template_pattern, content)
    
    if len(templates) > 0 and len(concept_templates) == 0:
        issues.append(f"检测到 {len(templates)} 个传统模板定义，建议使用Concepts进行约束")
    
    return issues


def analyze_file(filepath):
    """分析单个文件的Concepts使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    issues = []
    issues.extend(check_concept_definitions(content))
    issues.extend(check_requires_clauses(content))
    issues.extend(detect_sfinae_patterns(content))
    issues.extend(check_concept_usage_in_templates(content))
    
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
    parser = argparse.ArgumentParser(description='C++20 Concepts检查器')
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
        print("\n所有检查通过，未发现Concepts使用问题!")
        return 0


if __name__ == "__main__":
    exit(main())