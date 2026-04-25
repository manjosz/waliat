#!/usr/bin/env python3
"""
验证记忆系统的完整性

Usage:
    python validate_memory.py --path "memory/"
"""

import os
import sys
import json
import argparse

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def validate_directory_structure(base_path):
    """验证目录结构"""
    required_directories = [
        "memory/long-term/vision",
        "memory/long-term/key_decisions",
        "memory/long-term/lessons_learned",
        "memory/context/current_task",
        "memory/context/related_agents",
        "memory/short-term/session_notes",
        "memory/short-term/pending"
    ]
    
    missing_dirs = []
    for directory in required_directories:
        full_path = os.path.join(base_path, directory)
        if not os.path.exists(full_path):
            missing_dirs.append(directory)
    
    return missing_dirs

def validate_files(base_path):
    """验证文件存在性"""
    required_files = [
        "memory/long-term/persistent.json",
        "memory/long-term/vision/README.md",
        "memory/long-term/key_decisions/README.md",
        "memory/long-term/lessons_learned/README.md",
        "memory/context/current.json",
        "memory/context/current_task/README.md",
        "memory/context/related_agents/README.md",
        "memory/short-term/session.json",
        "memory/short-term/session_notes/README.md",
        "memory/short-term/pending/README.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = os.path.join(base_path, file_path)
        if not os.path.exists(full_path):
            missing_files.append(file_path)
    
    return missing_files

def validate_json_files(base_path):
    """验证 JSON 文件格式"""
    json_files = [
        "memory/long-term/persistent.json",
        "memory/context/current.json",
        "memory/short-term/session.json"
    ]
    
    invalid_json = []
    for json_file in json_files:
        full_path = os.path.join(base_path, json_file)
        if os.path.exists(full_path):
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    json.load(f)
            except json.JSONDecodeError as e:
                invalid_json.append(f"{json_file}: {str(e)}")
    
    return invalid_json

def validate_markdown_files(base_path):
    """验证 Markdown 文件存在性"""
    md_files = [
        "memory/long-term/vision/README.md",
        "memory/long-term/key_decisions/README.md",
        "memory/long-term/lessons_learned/README.md",
        "memory/context/current_task/README.md",
        "memory/context/related_agents/README.md",
        "memory/short-term/session_notes/README.md",
        "memory/short-term/pending/README.md"
    ]
    
    empty_md = []
    for md_file in md_files:
        full_path = os.path.join(base_path, md_file)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            if not content:
                empty_md.append(md_file)
    
    return empty_md

def main():
    parser = argparse.ArgumentParser(description="验证记忆系统的完整性")
    parser.add_argument("--path", default=".", help="记忆系统路径")
    args = parser.parse_args()
    
    base_path = args.path
    
    print(f"开始验证记忆系统: {base_path}")
    
    # 验证目录结构
    missing_dirs = validate_directory_structure(base_path)
    if missing_dirs:
        print("\n❌ 缺少目录:")
        for directory in missing_dirs:
            print(f"  - {directory}")
    else:
        print("\n✅ 目录结构完整")
    
    # 验证文件存在性
    missing_files = validate_files(base_path)
    if missing_files:
        print("\n❌ 缺少文件:")
        for file_path in missing_files:
            print(f"  - {file_path}")
    else:
        print("\n✅ 所有文件存在")
    
    # 验证 JSON 文件格式
    invalid_json = validate_json_files(base_path)
    if invalid_json:
        print("\n❌ JSON 文件格式错误:")
        for error in invalid_json:
            print(f"  - {error}")
    else:
        print("\n✅ JSON 文件格式正确")
    
    # 验证 Markdown 文件内容
    empty_md = validate_markdown_files(base_path)
    if empty_md:
        print("\n❌ Markdown 文件为空:")
        for file_path in empty_md:
            print(f"  - {file_path}")
    else:
        print("\n✅ Markdown 文件内容完整")
    
    # 总结
    all_valid = not (missing_dirs or missing_files or invalid_json or empty_md)
    if all_valid:
        print("\n🎉 记忆系统验证通过！")
    else:
        print("\n⚠️  记忆系统验证失败，请检查以上问题")

if __name__ == "__main__":
    main()