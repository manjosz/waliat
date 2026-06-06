#!/usr/bin/env python3
import os
import sys
import json
import sqlite3
from datetime import datetime

def get_memory_root(base_path="."):
    """获取记忆根目录"""
    return os.path.join(base_path, ".waliat", "memory")

def ensure_directory(path):
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)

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
    return conn

def record_session(data, base_path="."):
    """记录会话到文件和数据库"""
    memory_root = get_memory_root(base_path)
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
    session_id = data.get('session_id', f"session_{now.strftime('%Y%m%d_%H%M%S')}")
    
    required_fields = [
        'user_prompt', 'optimized_prompt', 'llm_thinking', 
        'agent_execution', 'execution_result', 'agent_name', 'summary',
        'llm_name', 'llm_version'
    ]
    
    for field in required_fields:
        if field not in data:
            print(f"错误：缺少必填字段: {field}", file=sys.stderr)
            return 1
    
    session_data = {
        "date": date_str,
        "timestamp": timestamp_str,
        "session_id": session_id,
        "user_prompt": data['user_prompt'],
        "optimized_prompt": data.get('optimized_prompt', ''),
        "llm_thinking": data.get('llm_thinking', ''),
        "agent_execution": data.get('agent_execution', ''),
        "execution_result": data['execution_result'],
        "error_summary": data.get('error_summary', ''),
        "summary": data['summary'],
        "user_input_tokens": data.get('user_input_tokens', 0),
        "llm_output_tokens": data.get('llm_output_tokens', 0),
        "execution_time_ms": data.get('execution_time_ms', 0),
        "agent_name": data['agent_name'],
        "skills_used": data.get('skills_used', []),
        "llm_name": data['llm_name'],
        "llm_version": data['llm_version']
    }
    
    year = now.strftime("%Y")
    month = now.strftime("%m")
    day = now.strftime("%d")
    
    chats_dir = os.path.join(memory_root, "chats", year, month, day)
    ensure_directory(chats_dir)
    
    file_name = f"{session_id}.json"
    file_path = os.path.join(chats_dir, file_name)
    
    if os.path.exists(file_path):
        # 文件已存在（同一 session 的多次交互），追加到已有文件
        with open(file_path, 'r', encoding='utf-8') as f:
            existing = json.load(f)
        
        # 单条记录转为数组，再追加新交互
        if isinstance(existing, dict):
            existing = [existing]
        existing.append(session_data)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
        
        print(f"会话已追加到已有文件: {file_path} (#{len(existing)})")
    else:
        # 新文件，写入单条记录
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)
        
        print(f"会话记录成功: {file_path}")
    
    db_path = os.path.join(memory_root, "memory.sqlite")
    ensure_directory(os.path.dirname(db_path))
    
    conn = init_database(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO chat_sessions (session_id, date, timestamp, user_prompt, summary, execution_result, agent_name, file_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (session_id, date_str, timestamp_str, data['user_prompt'], data['summary'], data['execution_result'], data['agent_name'], file_path))
    
    conn.commit()
    conn.close()
    
    return 0

def main():
    if len(sys.argv) < 2:
        print("用法: python record_session.py <json_data> 或 python record_session.py --file <json_file>")
        return 1
    
    base_path = "."
    if len(sys.argv) > 3:
        base_path = sys.argv[3]
    
    if sys.argv[1] == '--file':
        if len(sys.argv) < 3:
            print("错误：缺少 JSON 文件路径", file=sys.stderr)
            return 1
        with open(sys.argv[2], 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        try:
            data = json.loads(sys.argv[1])
        except json.JSONDecodeError as e:
            print(f"JSON 解析错误: {e}", file=sys.stderr)
            return 1
    
    return record_session(data, base_path)

if __name__ == "__main__":
    sys.exit(main())