#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""创建记忆文档

Usage:
    python create_memory.py --layer long-term --title "记忆标题" --content "记忆内容"
    python create_memory.py --layer context --title "任务记录" --content "完成了XX任务"

边界约束:
    - layer 必须是 long-term、context 或 short-term 之一
    - title 不能为空，最大长度 100 字符
    - content 最大长度 10000 字符
    - 文件编码必须为 UTF-8
    - 文件名自动生成，格式为 {timestamp}_{title_slug}.md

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

def create_memory(layer, title, content):
    """创建记忆文档"""
    try:
        # 边界检查
        valid_layers = ["long-term", "context", "short-term"]
        if layer not in valid_layers:
            print(f"[FAIL] 错误：layer 必须是 {', '.join(valid_layers)} 之一")
            return 1
        
        if not title:
            print("[FAIL] 错误：title 不能为空")
            return 1
        
        if len(title) > 100:
            print("[FAIL] 错误：title 长度不能超过 100 字符")
            return 1
        
        if len(content) > 10000:
            print("[FAIL] 错误：content 长度不能超过 10000 字符")
            return 1
        
        # 构建路径
        memory_path = Path("memory") / layer
        memory_path.mkdir(parents=True, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        title_slug = title.replace(' ', '_').replace('/', '_')[:50]
        filename = f"{timestamp}_{title_slug}.md"
        file_path = memory_path / filename
        
        # 创建内容
        content = f"""# {title}

创建时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
层级: {layer}

{content}
"""
        
        # 写入文件
        file_path.write_text(content, encoding='utf-8')
        
        print(f"[OK] 记忆创建成功")
        print(f"   路径: {file_path}")
        print(f"   层级: {layer}")
        return 0
    except Exception as e:
        print(f"[FAIL] 创建记忆失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='创建记忆文档')
    parser.add_argument('--layer', required=True, choices=['long-term', 'context', 'short-term'], help='记忆层级')
    parser.add_argument('--title', required=True, help='记忆标题')
    parser.add_argument('--content', required=True, help='记忆内容')
    
    args = parser.parse_args()
    
    return create_memory(args.layer, args.title, args.content)

if __name__ == '__main__':
    sys.exit(main())