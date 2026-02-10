#!/usr/bin/env python3
"""
module_validator.py

动机 (Motivation):
验证C++20 Modules的使用是否符合规范，推动模块化开发

核心能力 (Capabilities):
- 检查模块接口文件的使用
- 验证import/export语句
- 检测头文件包含的使用

解决痛点 (Problem Solved):
确保代码使用Modules而非传统头文件，提高编译效率

能力边界 (Out of Scope):
- 重构头文件为Modules
- 构建系统集成

触发时机 (When It Should Be Invoked):
在使用C++20 Modules的代码审查期间运行
"""

import os
import sys
import argparse
import re


def detect_module_declarations(content):
    """
    检测模块声明
    """
    findings = []
    
    # 检测module声明
    module_decl_pattern = r'(export\s+)?module\s+[\w:.]+'
    module_decls = re.findall(module_decl_pattern, content)
    
    if module_decls:
        findings.append(f"检测到 {len(module_decls)} 处模块声明")
    
    return findings


def detect_import_statements(content):
    """
    检测import语句
    """
    findings = []
    
    # 检测import语句
    import_pattern = r'import\s+[\w:.]+'
    imports = re.findall(import_pattern, content)
    
    if imports:
        findings.append(f"检测到 {len(imports)} 处import语句")
    
    return findings


def detect_header_includes(content):
    """
    检测头文件包含，提示可用Modules替代
    """
    suggestions = []
    
    # 检测头文件包含
    header_include_pattern = r'#include\s*[<"](.+?\.(h|hpp|hxx|cuh))[">]'
    header_includes = re.findall(header_include_pattern, content)
    
    if header_includes:
        suggestions.append(f"检测到 {len(header_includes)} 处头文件包含，建议在适用时使用Modules替代")
    
    return suggestions


def check_export_statements(content):
    """
    检查export语句的使用
    """
    findings = []
    
    # 检测export语句
    export_pattern = r'export\s+.*?;'
    exports = re.findall(export_pattern, content)
    
    if exports:
        findings.append(f"检测到 {len(exports)} 处export语句")
    
    return findings


def check_module_partition_usage(content):
    """
    检查模块分区的使用
    """
    findings = []
    
    # 检测模块分区
    partition_pattern = r'module\s+:\s*.*?;'
    partitions = re.findall(partition_pattern, content)
    
    if partitions:
        findings.append(f"检测到 {len(partitions)} 处模块分区声明")
    
    return findings


def analyze_file(filepath):
    """分析单个文件的Modules使用情况"""
    print(f"正在分析文件: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    findings = []
    suggestions = []
    
    findings.extend(detect_module_declarations(content))
    findings.extend(detect_import_statements(content))
    suggestions.extend(detect_header_includes(content))
    findings.extend(check_export_statements(content))
    findings.extend(check_module_partition_usage(content))
    
    return findings, suggestions


def analyze_directory(directory):
    """分析目录下所有C++文件"""
    cpp_extensions = ['.cpp', '.cxx', '.cc', '.c++', '.hpp', '.hxx', '.hh', '.h++', '.h', '.ixx', '.cppm']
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
    parser = argparse.ArgumentParser(description='C++20 Modules验证脚本')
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
        print("\nModules使用情况:")
        print("="*50)
        for filepath, findings in all_findings.items():
            print(f"\n文件: {filepath}")
            for i, finding in enumerate(findings, 1):
                print(f"  {i}. {finding}")
        has_output = True
    
    if all_suggestions:
        print("\nModules优化建议:")
        print("="*50)
        for filepath, suggestions in all_suggestions.items():
            print(f"\n文件: {filepath}")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        has_output = True
    
    if not has_output:
        print("\n未发现Modules相关的问题或建议")
        return 0
    else:
        return 0


if __name__ == "__main__":
    exit(main())