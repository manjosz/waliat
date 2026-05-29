# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 聊天记录搜索工具。
    基于 sessions.index.json 索引文件提供快速的会话搜索功能。
    支持按 topic 关键词、ID 和 tag 标签搜索，并支持直接打开匹配的会话。

Design Rationale:
    [设计思路]
    1. 索引优先：直接读取预构建的 JSON 索引，而非实时遍历文件系统，实现毫秒级响应。
    2. 多维度搜索：支持关键词（Topic/ID）和标签（Tag）组合过滤。
    3. 交互集成：支持 --open 参数，自动调用系统默认程序打开匹配的会话（index.md）。

Dependencies:
    - python >= 3.14
    - standard: json, argparse, subprocess, pathlib

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import os
import json
import argparse
import subprocess
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    """
    Purpose:
        [函数用途] 搜索会话并可选择打开。

    Args:
        None (Uses argparse).

    Returns:
        None

    Raises:
        SystemExit: 如果索引文件丢失则退出。

    Rationale:
        [实现原理]
        1. 加载 sessions.index.json 索引文件。
        2. 应用 Query 和 Tag 过滤器。
        3. 打印格式化的结果表格。
        4. 如果指定了 --open，则使用系统默认程序打开最匹配的会话（index.md）。
    """
    parser = argparse.ArgumentParser()
    parser.add_argument('--query', '-q')
    parser.add_argument('--tag', '-t')
    parser.add_argument('--open', action='store_true')
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    index_path = root / "index" / "sessions.index.json"
    
    # [Pre-check] 验证索引文件是否存在
    if not index_path.exists():
        sys.exit("Index not found. Please run build_sessions_index.py first.")
        
    # [Data Loading] 加载索引
    sessions = json.loads(index_path.read_text(encoding='utf-8'))
    
    # [Filter] 根据查询词过滤（匹配 Topic 或 ID）
    if args.query:
        q = args.query.lower()
        sessions = [s for s in sessions if q in s.get('topic', '').lower() or q in s.get('id', '').lower()]
        
    # [Filter] 根据标签过滤
    if args.tag:
        t = args.tag.lower()
        sessions = [s for s in sessions if t in (tag.lower() for tag in s.get('tags', []) if tag)]
        
    # [Output] 显示搜索结果
    print(f"{'ID':<15} {'Topic':<40} {'Month':<10} {'Started':<20}")
    print("-" * 90)
    for s in sessions:
        print(f"{s.get('id', ''):<15} {s.get('topic', '')[:38]:<40} {s.get('month', ''):<10} {s.get('started_at', '')[:19]:<20}")
        
    # [Action] 如果请求打开，则打开最近的一个匹配项
    if args.open and sessions:
        # [Sorting] 按开始时间降序排列
        sessions.sort(key=lambda x: x.get('started_at', ''), reverse=True)
        target = sessions[0]
        
        if len(sessions) > 1:
            print(f"Warning: Multiple matches found. Opening the most recent one: {target['id']} - {target['topic']}")
            
        sess_path = root / target['month'] / target['session_dir']
        index_md = sess_path / "index.md"
        
        # [Logic] 优先打开 index.md，如果不存在则打开目录
        path_to_open = index_md if index_md.exists() else sess_path
        
        # [Platform] 根据操作系统选择打开命令
        if sys.platform == 'win32':
            os.startfile(path_to_open)
        elif sys.platform == 'darwin':
            subprocess.call(['open', str(path_to_open)])
        else:
            subprocess.call(['xdg-open', str(path_to_open)])

if __name__ == '__main__':
    main()
