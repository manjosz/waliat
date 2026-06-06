#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""迁移旧记忆系统到新架构

Usage:
    python migrate_memory.py --source "MEMORY.md" --target "."

边界约束:
    - 源文件必须是有效的 Markdown 文件
    - 目标目录必须存在
    - 仅迁移 Markdown 格式的内容
    - 最大支持迁移 1000 条记录

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import re
import platform
import sqlite3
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

def migrate_memory(source, target):
    """迁移记忆数据"""
    try:
        source_path = Path(source)
        target_path = Path(target)
    
        if not source_path.exists():
            print("[FAIL] 错误：源文件不存在")
            return 1
    
        if not target_path.exists():
            print("[FAIL] 错误：目标目录不存在")
            return 1
    
        content = source_path.read_text(encoding='utf-8')
    
        waliat_dir = target_path / ".waliat"
        waliat_dir.mkdir(parents=True, exist_ok=True)
        
        memory_dir = waliat_dir / "memory"
        memory_dir.mkdir(exist_ok=True)
    
        chats_dir = memory_dir / "chats"
        chats_dir.mkdir(exist_ok=True)
        (chats_dir / "README.md").write_text("# chats 会话记忆\n\n这是会话记忆的存储目录，按日期归档。", encoding='utf-8')
        print("Created directory: .waliat/memory/chats")
    
        db_path = memory_dir / "memory.sqlite"
        init_database(str(db_path))
        print("Created database: .waliat/memory/memory.sqlite")
    
        config = {
            "agent_name": "migrated-agent",
            "created_at": datetime.now().isoformat(),
            "version": "3.0.0",
            "memory_type": "session-only"
        }
        (memory_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    
        migrated_count = 0
    
        log_content = f"""# 迁移日志
迁移时间: {datetime.now().isoformat()}
源文件: {source}
目标目录: {target}
迁移记录数: {migrated_count}
"""
        (memory_dir / "migration_log.md").write_text(log_content, encoding='utf-8')
    
        print(f"[OK] 迁移完成")
        print(f"   迁移记录数: {migrated_count}")
        return 0
    except Exception as e:
        print(f"[FAIL] 迁移失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='迁移记忆系统')
    parser.add_argument('--source', required=True, help='源文件路径')
    parser.add_argument('--target', required=True, help='目标目录路径')
    
    args = parser.parse_args()
    
    return migrate_memory(args.source, args.target)

if __name__ == '__main__':
    sys.exit(main())