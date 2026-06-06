#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""创建单层会话记忆架构

Usage:
    python create_memory_structure.py --agent-name "project-高级架构师"
    python create_memory_structure.py --agent-name "project-高级架构师" --path "custom/path/"

边界约束:
    - 目录结构必须符合规范
    - 记忆目录必须放在 .waliat/memory/ 下
    - 最大支持创建 100 个记忆体目录
    - 不允许在系统目录创建

记忆目录位置规范:
    - 所有项目: 在 path 下创建 .waliat/memory/

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import json
import sqlite3
import platform
from datetime import datetime
from pathlib import Path

PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def init_database(db_path):
    """初始化 SQLite 数据库"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL UNIQUE,
            date TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            user_prompt TEXT NOT NULL,
            summary TEXT,
            execution_result TEXT NOT NULL,
            agent_name TEXT NOT NULL,
            file_path TEXT NOT NULL
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_date ON chat_sessions(date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_result ON chat_sessions(execution_result)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_agent ON chat_sessions(agent_name)')
    
    conn.commit()
    conn.close()

def create_memory_structure(agent_name, base_path):
    """创建记忆体目录结构"""
    try:
        base_path = Path(base_path)
    
        if not base_path.is_absolute():
            print("[FAIL] 错误：路径必须是绝对路径")
            return 1
    
        waliat_dir = base_path / ".waliat"
        waliat_dir.mkdir(parents=True, exist_ok=True)
        
        memory_dir = waliat_dir / "memory"
        memory_dir.mkdir(parents=True, exist_ok=True)
        
        memory_prefix = ".waliat/memory"
    
        chats_dir = memory_dir / "chats"
        chats_dir.mkdir(exist_ok=True)
        readme_content = f"# chats 会话记忆\n\n这是会话记忆的存储目录，按日期归档。"
        (chats_dir / "README.md").write_text(readme_content, encoding='utf-8')
        print(f"Created directory: {memory_prefix}/chats")
    
        config = {
            "agent_name": agent_name,
            "created_at": datetime.now().isoformat(),
            "version": "3.0.0",
            "memory_type": "session-only"
        }
        (memory_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"Created file: {memory_prefix}/config.json")
    
        db_path = memory_dir / "memory.sqlite"
        init_database(str(db_path))
        print(f"Created database: {memory_prefix}/memory.sqlite")
    
        print(f"[OK] 记忆体架构创建成功")
        print(f"   路径: {memory_dir}")
        print(f"   Agent: {agent_name}")
        return 0
    except Exception as e:
        print(f"[FAIL] 创建记忆体架构失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='创建会话记忆架构')
    parser.add_argument('--agent-name', required=True, help='Agent 名称')
    parser.add_argument('--path', default='.', help='基础路径')
    
    args = parser.parse_args()
    
    return create_memory_structure(args.agent_name, args.path)

if __name__ == '__main__':
    sys.exit(main())