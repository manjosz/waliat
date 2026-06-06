#!/usr/bin/env python3
import os
import sys
import json
import sqlite3
from datetime import datetime

def get_memory_root(base_path="."):
    """获取记忆根目录"""
    return os.path.join(base_path, ".waliat", "memory")

def query_sessions(date=None, agent_name=None, result=None, base_path="."):
    """查询会话记录"""
    memory_root = get_memory_root(base_path)
    db_path = os.path.join(memory_root, "memory.sqlite")
    
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}", file=sys.stderr)
        return 1
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    query = '''
        SELECT session_id, date, timestamp, user_prompt, summary, execution_result, agent_name, file_path
        FROM chat_sessions
        WHERE 1=1
    '''
    params = []
    
    if date:
        query += ' AND date = ?'
        params.append(date)
    
    if agent_name:
        query += ' AND agent_name = ?'
        params.append(agent_name)
    
    if result:
        query += ' AND execution_result = ?'
        params.append(result)
    
    query += ' ORDER BY timestamp DESC'
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    
    sessions = []
    for row in results:
        session_id, date, timestamp, user_prompt, summary, execution_result, agent_name, file_path = row
        
        full_path = file_path
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            # 支持数组格式（同一文件多条交互记录）
            if isinstance(session_data, list):
                for item in session_data:
                    item['file_path'] = file_path
                    sessions.append(item)
                continue
        else:
            session_data = {
                'session_id': session_id,
                'date': date,
                'timestamp': timestamp,
                'user_prompt': user_prompt,
                'summary': summary,
                'execution_result': execution_result,
                'agent_name': agent_name,
                'file_path': file_path,
                'error': '会话文件不存在'
            }
        
        sessions.append(session_data)
    
    conn.close()
    
    print(json.dumps(sessions, ensure_ascii=False, indent=2))
    return 0

def list_dates(base_path="."):
    """列出所有有会话记录的日期"""
    memory_root = get_memory_root(base_path)
    db_path = os.path.join(memory_root, "memory.sqlite")
    
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}", file=sys.stderr)
        return 1
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT date FROM chat_sessions ORDER BY date DESC')
    dates = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    
    print(json.dumps(dates, ensure_ascii=False))
    return 0

def get_session_by_id(session_id, base_path="."):
    """根据会话ID获取会话详情"""
    memory_root = get_memory_root(base_path)
    db_path = os.path.join(memory_root, "memory.sqlite")
    
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}", file=sys.stderr)
        return 1
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT file_path FROM chat_sessions WHERE session_id = ?', (session_id,))
    row = cursor.fetchone()
    
    conn.close()
    
    if row:
        file_path = row[0]
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            # 数组格式直接返回所有交互
            if isinstance(session_data, list):
                for item in session_data:
                    item['file_path'] = file_path
                result_data = session_data
            else:
                result_data = session_data
            print(json.dumps(result_data, ensure_ascii=False, indent=2))
        else:
            print(f"错误：会话文件不存在: {file_path}", file=sys.stderr)
            return 1
    else:
        print(f"错误：未找到会话: {session_id}", file=sys.stderr)
        return 1
    
    return 0

def main():
    import argparse
    parser = argparse.ArgumentParser(description='查询会话记录')
    parser.add_argument('--date', help='按日期查询 (格式: YYYY-MM-DD)')
    parser.add_argument('--agent', help='按 Agent 名称查询')
    parser.add_argument('--result', help='按执行结果查询 (成功/失败)')
    parser.add_argument('--list-dates', action='store_true', help='列出所有有记录的日期')
    parser.add_argument('--session-id', help='按会话ID查询')
    parser.add_argument('--path', default='.', help='基础路径')
    
    args = parser.parse_args()
    
    if args.list_dates:
        return list_dates(args.path)
    
    if args.session_id:
        return get_session_by_id(args.session_id, args.path)
    
    return query_sessions(args.date, args.agent, args.result, args.path)

if __name__ == "__main__":
    sys.exit(main())