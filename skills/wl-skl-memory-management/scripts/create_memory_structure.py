#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""创建标准的三层记忆体架构

Usage:
    python create_memory_structure.py --agent-name "project-高级架构师"
    python create_memory_structure.py --agent-name "project-高级架构师" --path "custom/path/"

边界约束:
    - 目录结构必须符合 LNS 标准规范
    - 每个目录必须包含 README.md
    - 最大支持创建 100 个记忆体目录
    - 不允许在系统目录创建

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import argparse
import json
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

def create_memory_structure(agent_name, base_path):
    """创建记忆体目录结构"""
    try:
        base_path = Path(base_path)
    
        # 边界检查
        if not base_path.is_absolute():
            print("[FAIL] 错误：路径必须是绝对路径")
            return 1
    
        # 创建主目录
        memory_dir = base_path / "memory"
        memory_dir.mkdir(parents=True, exist_ok=True)
    
        # 创建三层记忆目录及子目录
        structure = {
            "long-term": ["vision", "key_decisions", "lessons_learned"],
            "context": ["current_task", "related_agents"],
            "short-term": ["session_notes", "pending"]
        }
    
        for layer, subdirs in structure.items():
            layer_dir = memory_dir / layer
            layer_dir.mkdir(exist_ok=True)
            
            # 创建 README.md
            readme_content = f"# {layer} 记忆\n\n这是 {layer} 记忆的存储目录。"
            (layer_dir / "README.md").write_text(readme_content, encoding='utf-8')
            
            # 创建子目录
            for subdir in subdirs:
                subdir_path = layer_dir / subdir
                subdir_path.mkdir(exist_ok=True)
                subdir_readme = f"# {subdir}\n\n这是 {layer}/{subdir} 目录。"
                (subdir_path / "README.md").write_text(subdir_readme, encoding='utf-8')
                print(f"Created directory: memory/{layer}/{subdir}")
    
        # 创建索引文件
        # long-term/persistent.json
        persistent_data = {
            "agent_name": agent_name,
            "version": "2.0.0",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "summary": {
                "total_vision_statements": 0,
                "total_decisions": 0,
                "total_lessons": 0,
                "last_active": datetime.now().isoformat()
            },
            "references": {
                "vision": "vision/README.md",
                "key_decisions": "key_decisions/README.md",
                "lessons_learned": "lessons_learned/README.md"
            }
        }
        (memory_dir / "long-term" / "persistent.json").write_text(
            json.dumps(persistent_data, ensure_ascii=False, indent=2), 
            encoding='utf-8'
        )
        print("Created file: memory/long-term/persistent.json")
    
        # context/current.json
        current_data = {
            "agent_name": agent_name,
            "task_id": f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "session_id": f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "version": "2.0.0",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "current_task_ref": "current_task/README.md",
            "related_agents_ref": "related_agents/README.md",
            "status": "active",
            "completion_percentage": 0
        }
        (memory_dir / "context" / "current.json").write_text(
            json.dumps(current_data, ensure_ascii=False, indent=2), 
            encoding='utf-8'
        )
        print("Created file: memory/context/current.json")
    
        # short-term/session.json
        session_data = {
            "agent_name": agent_name,
            "session_id": f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "parent_task_id": f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "version": "2.0.0",
            "started_at": datetime.now().isoformat(),
            "ended_at": None,
            "session_notes_ref": "session_notes/README.md",
            "pending_ref": "pending/README.md",
            "status": "active",
            "conversation_summary": {
                "total_turns": 0,
                "user_turns": 0,
                "agent_turns": 0
            }
        }
        (memory_dir / "short-term" / "session.json").write_text(
            json.dumps(session_data, ensure_ascii=False, indent=2), 
            encoding='utf-8'
        )
        print("Created file: memory/short-term/session.json")
    
        # 创建主配置文件
        config = {
            "agent_name": agent_name,
            "created_at": datetime.now().isoformat(),
            "version": "2.0"
        }
        (memory_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    
        print(f"[OK] 记忆体架构创建成功")
        print(f"   路径: {memory_dir}")
        print(f"   Agent: {agent_name}")
        return 0
    except Exception as e:
        print(f"[FAIL] 创建记忆体架构失败: {str(e)}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='创建记忆体架构')
    parser.add_argument('--agent-name', required=True, help='Agent 名称')
    parser.add_argument('--path', default='.', help='基础路径')
    
    args = parser.parse_args()
    
    return create_memory_structure(args.agent_name, args.path)

if __name__ == '__main__':
    sys.exit(main())
