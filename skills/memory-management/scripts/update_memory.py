#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""更新记忆文档

Usage:
    python update_memory.py --layer long-term --filename "20240101_000000_标题.md" --content "新内容"
    python update_memory.py --layer context --filename "xxx.md" --title "新标题"

边界约束:
    - layer 必须是 long-term、context 或 short-term 之一
    - filename 必须存在
    - title 最大长度 100 字符
    - content 最大长度 10000 字符

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import platform
from datetime import datetime
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def update_memory(layer, filename, title=None, content=None):
    """更新记忆文档"""
    try:
        memory_path = Path("memory") / layer / filename
        
        # 边界检查
        if not memory_path.exists():
            print(f"[FAIL] 错误：文件不存在: {memory_path}")
            return 1
        
        if not title and not content:
            print("[FAIL] 错误：至少需要提供 --title 或 --content")
            return 1
        
        if title and len(title) > 100:
            print("[FAIL] 错误：title 长度不能超过 100 字符")
            return 1
        
        if content and len(content) > 10000:
            print("[FAIL] 错误：content 长度不能超过 10000 字符")
            return 1
        
        # 读取现有内容
        existing_content = memory_path.read_text(encoding='utf-8')
        
        # 更新内容
        if title:
            # 替换标题
            lines = existing_content.split('\n')
            if lines and lines[0].startswith('# '):
                lines[0] = f"# {title}"
            existing_content = '\n'.join(lines)
        
        if content:
            # 替换正文内容（保留元数据部分）
            lines = existing_content.split('\n')
            # 找到第一个空行后的内容
            body_start = 0
            for i, line in enumerate(lines):
                if line == '' and i > 0:
                    body_start = i + 1
                    break
            
            # 构建新内容
            metadata = '\n'.join(lines[:body_start]) if body_start > 0 else ''
            new_content = f"""{metadata}

{content}
"""
            existing_content = new_content
        
        # 添加更新时间
        update_note = f"\n\n更新时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}"
        existing_content += update_note
        
        # 写入文件
        memory_path.write_text(existing_content, encoding='utf-8')
        
        print(f"[OK] 记忆更新成功")
        print(f"   路径: {memory_path}")
        return 0
    except Exception as e:
        print(f"[FAIL] 更新记忆失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='更新记忆文档')
    parser.add_argument('--layer', required=True, choices=['long-term', 'context', 'short-term'], help='记忆层级')
    parser.add_argument('--filename', required=True, help='记忆文件名')
    parser.add_argument('--title', help='新标题')
    parser.add_argument('--content', help='新内容')
    
    args = parser.parse_args()
    
    return update_memory(args.layer, args.filename, args.title, args.content)

if __name__ == '__main__':
    sys.exit(main())