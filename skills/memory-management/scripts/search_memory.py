#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全文检索记忆文档

Usage:
    python search_memory.py --query "关键词"
    python search_memory.py --query "关键词" --layer long-term
    python search_memory.py --query "关键词" --case-sensitive

边界约束:
    - query 不能为空，最小长度 2 字符
    - 支持大小写敏感/不敏感搜索
    - 最多返回 50 个结果
    - 按匹配度排序

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import re
import platform
from pathlib import Path
from datetime import datetime

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def search_memory(query, layer=None, case_sensitive=False):
    """全文检索记忆内容"""
    try:
        # 边界检查
        if not query or len(query) < 2:
            print("[FAIL] 错误：查询关键词至少需要 2 个字符")
            return 1
    
        # 确定搜索范围
        if layer:
            search_paths = [Path("memory") / layer]
        else:
            search_paths = [Path("memory") / l for l in ["long-term", "context", "short-term"]]
    
        results = []
    
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            for md_file in search_path.glob("*.md"):
                try:
                    content = md_file.read_text(encoding='utf-8')
                    
                    # 搜索匹配
                    flags = 0 if case_sensitive else re.IGNORECASE
                    matches = list(re.finditer(re.escape(query), content, flags))
                    
                    if matches:
                        # 计算匹配度（匹配次数 + 位置权重）
                        match_count = len(matches)
                        first_pos = matches[0].start()
                        score = match_count * 100 - first_pos / 10
                        
                        # 获取摘要
                        snippet = ""
                        for match in matches[:3]:  # 最多显示3个匹配
                            start = max(0, match.start() - 30)
                            end = min(len(content), match.end() + 30)
                            snippet += content[start:end].replace('\n', ' ') + "..."
                        
                        results.append({
                            'score': score,
                            'file': md_file,
                            'match_count': match_count,
                            'snippet': snippet.strip()[:200]
                        })
                except Exception as e:
                    continue
    
        # 按匹配度排序
        results.sort(key=lambda x: x['score'], reverse=True)
    
        # 输出结果
        if not results:
            print(f"没有找到包含 '{query}' 的记忆")
            return 0
    
        print(f"找到 {len(results)} 个匹配的记忆:")
        print("-" * 80)
    
        for i, result in enumerate(results[:50], 1):  # 最多显示50个结果
            layer_name = result['file'].parent.name
            print(f"{i}. [{layer_name}] {result['file'].name}")
            print(f"   匹配次数: {result['match_count']}")
            print(f"   摘要: {result['snippet']}")
            print()
    
        return 0
    except Exception as e:
        print(f"[FAIL] 搜索失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='全文检索记忆文档')
    parser.add_argument('--query', required=True, help='搜索关键词')
    parser.add_argument('--layer', choices=['long-term', 'context', 'short-term'], help='限定搜索层级')
    parser.add_argument('--case-sensitive', action='store_true', help='大小写敏感搜索')
    
    args = parser.parse_args()
    
    return search_memory(args.query, args.layer, args.case_sensitive)

if __name__ == '__main__':
    sys.exit(main())
