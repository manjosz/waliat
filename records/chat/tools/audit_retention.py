# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 审计并执行聊天记录保留策略。
    扫描 sessions.index.json 索引，检查会话是否已过保留期。
    支持查看过期会话列表和物理删除过期会话。

Design Rationale:
    [设计思路]
    1. 依赖 sessions.index.json 索引文件，避免遍历所有文件系统，提高性能。
    2. 使用 datetime 模块进行日期计算，支持时区感知。
    3. 支持多种保留策略（confidential, internal, standard-2y, public）。
    4. 删除操作默认为 dry-run 模式，需显式添加 --delete 参数才执行物理删除，防止误删。

Dependencies:
    - python >= 3.14
    - standard: json, argparse, datetime, shutil, pathlib
    - internal: index/sessions.index.json

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import os
import json
import argparse
import datetime
import shutil
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    """
    Purpose:
        [函数用途] 主入口函数。解析参数，加载索引，检查保留策略，并根据需要执行删除操作。

    Args:
        None

    Returns:
        None

    Raises:
        SystemExit: 如果索引文件丢失或未发现过期会话时退出。

    Rationale:
        [实现原理] 集中化保留检查逻辑。
        使用 4 级标准策略：
          - confidential: 1 年
          - internal: 2 年 (默认)
          - standard-2y: 2 年
          - public: 10 年
    """
    parser = argparse.ArgumentParser()
    parser.add_argument('--delete', action='store_true')
    args = parser.parse_args()
    
    # [Path Setup] 确定根目录和索引文件路径
    # 使用 pathlib 确保跨平台兼容性
    root = Path(__file__).resolve().parent.parent
    index_path = root / "index" / "sessions.index.json"
    
    # [Pre-check] 验证索引文件是否存在
    if not index_path.exists():
        sys.exit("Index not found. Please run build_sessions_index.py first.")
        
    # [Data Loading] 读取并解析会话索引数据
    sessions = json.loads(index_path.read_text(encoding='utf-8'))
    now = datetime.datetime.now()
    expired = []
    
    # [Traversal] 遍历所有会话进行审计
    for sess in sessions:
        # [Validation] 跳过没有结束时间的活跃会话
        if not sess.get('ended_at'):
            continue
            
        try:
            # [Logic] 解析结束时间
            # fromisoformat 在 Python 3.14+ 中对 ISO 8601 格式有很好的支持
            end = datetime.datetime.fromisoformat(sess['ended_at'])
            
            # [Logic] 计算会话时长（天数）
            # 处理时区感知 (offset-aware) 和非感知 (offset-naive) 时间对象的差异
            if end.tzinfo:
                now_aware = now.astimezone(end.tzinfo)
                age = (now_aware - end).days
            else:
                age = (now - end).days
        except Exception:
            # [Error Handling] 忽略日期解析错误的记录，避免中断审计过程
            continue
            
        # [Policy] 根据策略类型确定保留期限（天数）
        # 默认为 standard-2y (730天)
        policy = sess.get('retention', 'standard-2y')
        limit_days = 730
        
        # [Policy Map] 策略映射表
        if policy == 'confidential': limit_days = 365
        elif policy == 'internal': limit_days = 730
        elif policy == 'standard-2y': limit_days = 730
        elif policy == 'public': limit_days = 3650
        
        # [Decision] 检查是否过期
        if age > limit_days:
            expired.append({
                "id": sess['id'],
                "topic": sess['topic'],
                "ended_at": sess['ended_at'],
                "age_days": age,
                "limit_days": limit_days,
                "path": root / sess['month'] / sess['session_dir']
            })
            
    # [Result] 如果没有过期会话，直接退出
    if not expired:
        print("No expired sessions found.")
        sys.exit(0)
        
    # [Report] 打印过期会话列表
    print(f"Found {len(expired)} expired sessions:")
    print(f"{'ID':<15} {'Topic':<40} {'Ended':<20} {'Age':<5} {'Limit':<5}")
    print("-" * 90)
    for e in expired:
        # 截断过长的 Topic 以保持表格整洁
        print(f"{e['id']:<15} {e['topic'][:38]:<40} {e['ended_at'][:19]:<20} {e['age_days']:<5} {e['limit_days']:<5}")
        
    # [Action] 执行删除操作或提示 Dry-run 信息
    if args.delete:
        for item in expired:
            print(f"Deleting {item['path']}...")
            if item['path'].exists():
                # [Critical] 物理删除目录，不可恢复
                shutil.rmtree(item['path'])
        print("Cleanup complete. Please rebuild index.")
    else:
        # [Safety] 默认 Dry-run 模式，防止误删
        print("Run with --delete to remove these sessions.")

if __name__ == '__main__':
    main()
