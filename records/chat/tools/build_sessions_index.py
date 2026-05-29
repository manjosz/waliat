# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 构建聊天会话索引。
    扫描 records/chat 下的所有月度目录和会话目录，读取 manifest.json，
    生成全局的 sessions.index.json 索引文件。

Design Rationale:
    [设计思路]
    1. 采用两层遍历结构（YYYY-MM -> SessionDir），符合 waliat-codex 目录规范。
    2. 提取关键元数据（id, topic, time, retention 等）存入索引，加速后续查询和审计。
    3. 容错处理：遇到无效或缺失 manifest 的会话目录会自动跳过，避免中断整个构建过程。

Dependencies:
    - python >= 3.14
    - standard: json, argparse, re, pathlib

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import os
import json
import argparse
import re
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    """
    Purpose:
        [函数用途] 扫描聊天目录并重建会话索引。

    Args:
        None

    Returns:
        None

    Raises:
        None: 单个会话中的错误会被捕获并跳过。

    Rationale:
        [实现原理] 在添加/删除会话或手动编辑清单后，重建索引是必要的。
        保持“搜索”和“审计”工具快速高效。
    """
    # [Path Setup] 确定根目录和索引目录
    # 假设脚本位于 tools/ 目录下，向上两级为根目录
    root = Path(__file__).resolve().parent.parent
    index_dir = root / "index"
    # 确保索引目录存在，如果不存在则创建
    index_dir.mkdir(parents=True, exist_ok=True)
    
    sessions = []
    
    # [Traversal] 遍历 YYYY-MM 月度目录
    for month_dir in root.iterdir():
        # 使用正则匹配确保只处理标准格式的目录
        if month_dir.is_dir() and re.match(r'^\d{4}-\d{2}$', month_dir.name):
            for sess_dir in month_dir.iterdir():
                if sess_dir.is_dir():
                    manifest = sess_dir / "manifest.json"
                    if manifest.exists():
                        try:
                            # [Extraction] 读取 manifest 并提取元数据
                            # 强制使用 UTF-8 编码读取，防止乱码
                            mf = json.loads(manifest.read_text(encoding='utf-8'))
                            sessions.append({
                                "id": mf.get("id"),
                                "topic": mf.get("topic"),
                                "started_at": mf.get("started_at"),
                                "ended_at": mf.get("ended_at"),
                                "timezone": mf.get("timezone"),
                                "participants": mf.get("participants"),
                                "confidentiality": mf.get("confidentiality"),
                                "retention": mf.get("retention"),
                                "tags": mf.get("tags"),
                                "month": month_dir.name,
                                "session_dir": sess_dir.name,
                                "day_file": mf.get("day_file")
                            })
                        except Exception:
                            # [Error Handling] 跳过格式错误的 manifest 文件
                            # 不中断整个构建过程，但可能会记录警告（此处简化为跳过）
                            pass
                            
    # [Output] 写入索引文件
    # 使用 ensure_ascii=False 保证中文正常显示
    out_path = index_dir / "sessions.index.json"
    out_path.write_text(json.dumps(sessions, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Sessions indexed: {len(sessions)}")

if __name__ == '__main__':
    main()
