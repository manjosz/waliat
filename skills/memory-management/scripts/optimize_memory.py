#!/usr/bin/env python3
"""
优化记忆系统性能

Usage:
    python optimize_memory.py --path "memory/"
"""

import os
import json
import argparse
from datetime import datetime

def optimize_json_files(base_path):
    """优化 JSON 文件，去除冗余数据"""
    json_files = [
        "memory/long-term/persistent.json",
        "memory/context/current.json",
        "memory/short-term/session.json"
    ]
    
    optimized = 0
    for json_file in json_files:
        full_path = os.path.join(base_path, json_file)
        if os.path.exists(full_path):
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 更新时间戳
                data['updated_at'] = datetime.now().isoformat()
                
                # 优化结构
                if 'summary' in data and isinstance(data['summary'], dict):
                    # 确保 summary 字段完整
                    required_summary_fields = ['total_vision_statements', 'total_decisions', 'total_lessons', 'last_active']
                    for field in required_summary_fields:
                        if field not in data['summary']:
                            data['summary'][field] = 0
                    data['summary']['last_active'] = datetime.now().isoformat()
                
                # 写回文件
                with open(full_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                optimized += 1
                print(f"Optimized: {json_file}")
            except Exception as e:
                print(f"Error optimizing {json_file}: {str(e)}")
    
    return optimized

def clean_empty_files(base_path):
    """清理空文件"""
    md_files = [
        "memory/long-term/vision/README.md",
        "memory/long-term/key_decisions/README.md",
        "memory/long-term/lessons_learned/README.md",
        "memory/context/current_task/README.md",
        "memory/context/related_agents/README.md",
        "memory/short-term/session_notes/README.md",
        "memory/short-term/pending/README.md"
    ]
    
    cleaned = 0
    for md_file in md_files:
        full_path = os.path.join(base_path, md_file)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            if not content:
                # 写入默认内容
                default_content = f"""# {os.path.basename(os.path.dirname(md_file))}

This is a placeholder file. Please update it with relevant content."""
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(default_content)
                cleaned += 1
                print(f"Cleaned empty file: {md_file}")
    
    return cleaned

def optimize_directory_structure(base_path):
    """优化目录结构，确保所有必要的目录存在"""
    required_directories = [
        "memory/long-term/vision",
        "memory/long-term/key_decisions",
        "memory/long-term/lessons_learned",
        "memory/context/current_task",
        "memory/context/related_agents",
        "memory/short-term/session_notes",
        "memory/short-term/pending"
    ]
    
    created = 0
    for directory in required_directories:
        full_path = os.path.join(base_path, directory)
        if not os.path.exists(full_path):
            os.makedirs(full_path, exist_ok=True)
            created += 1
            print(f"Created missing directory: {directory}")
    
    return created

def main():
    parser = argparse.ArgumentParser(description="优化记忆系统性能")
    parser.add_argument("--path", default=".", help="记忆系统路径")
    args = parser.parse_args()
    
    base_path = args.path
    
    print(f"开始优化记忆系统: {base_path}")
    
    # 优化目录结构
    created_dirs = optimize_directory_structure(base_path)
    
    # 优化 JSON 文件
    optimized_json = optimize_json_files(base_path)
    
    # 清理空文件
    cleaned_files = clean_empty_files(base_path)
    
    print(f"\n优化完成！")
    print(f"- 创建了 {created_dirs} 个缺失的目录")
    print(f"- 优化了 {optimized_json} 个 JSON 文件")
    print(f"- 清理了 {cleaned_files} 个空文件")

if __name__ == "__main__":
    main()