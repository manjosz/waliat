#!/usr/bin/env python3
"""
创建标准的三层记忆体架构

Usage:
    python create_memory_structure.py --agent-name "SoloPark-高级架构师"
    python create_memory_structure.py --agent-name "SoloPark-高级架构师" --path "custom/path/"
"""

import os
import json
import argparse
from datetime import datetime

def create_directory_structure(base_path):
    """创建记忆体目录结构"""
    directories = [
        "memory/long-term/vision",
        "memory/long-term/key_decisions",
        "memory/long-term/lessons_learned",
        "memory/context/current_task",
        "memory/context/related_agents",
        "memory/short-term/session_notes",
        "memory/short-term/pending"
    ]
    
    for directory in directories:
        full_path = os.path.join(base_path, directory)
        os.makedirs(full_path, exist_ok=True)
        print(f"Created directory: {full_path}")

def create_persistent_json(base_path, agent_name):
    """创建 long-term/persistent.json"""
    now = datetime.now().isoformat()
    persistent_data = {
        "agent_name": agent_name,
        "version": "2.0.0",
        "created_at": now,
        "updated_at": now,
        "summary": {
            "total_vision_statements": 0,
            "total_decisions": 0,
            "total_lessons": 0,
            "last_active": now
        },
        "references": {
            "vision": "vision/README.md",
            "key_decisions": "key_decisions/README.md",
            "lessons_learned": "lessons_learned/README.md"
        }
    }
    
    file_path = os.path.join(base_path, "memory/long-term/persistent.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(persistent_data, f, indent=2, ensure_ascii=False)
    print(f"Created: {file_path}")

def create_vision_readme(base_path, agent_name):
    """创建 long-term/vision/README.md"""
    content = f"""# 战略愿景

## 使命 (Mission)
作为 {agent_name}，提供专业的技术支持和决策辅助

## 长期目标 (Long-term Goals)
1. 成为项目的核心技术助手
2. 持续优化和提升工作效率
3. 建立完善的记忆管理体系

## 核心价值 (Core Values)
- 智能协作
- 高效执行
- 持续学习
- 安全可靠

## 愿景陈述 (Vision Statement)
打造一个智能、高效、可靠的 AI 协作系统，为项目的成功提供强有力的支持"""
    
    file_path = os.path.join(base_path, "memory/long-term/vision/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_key_decisions_readme(base_path):
    """创建 long-term/key_decisions/README.md"""
    content = """# 关键决策记录

## 决策索引

| 决策ID | 日期 | 标题 | 状态 |
|--------|------|------|------|

---"""
    
    file_path = os.path.join(base_path, "memory/long-term/key_decisions/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_lessons_learned_readme(base_path):
    """创建 long-term/lessons_learned/README.md"""
    content = """# 经验教训记录

## 经验索引

| 教训ID | 日期 | 类别 | 描述 |
|--------|------|------|------|

---"""
    
    file_path = os.path.join(base_path, "memory/long-term/lessons_learned/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_current_json(base_path, agent_name):
    """创建 context/current.json"""
    now = datetime.now().isoformat()
    current_data = {
        "agent_name": agent_name,
        "task_id": f"task_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}",
        "session_id": f"session_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}",
        "version": "2.0.0",
        "created_at": now,
        "updated_at": now,
        "current_task_ref": "current_task/README.md",
        "related_agents_ref": "related_agents/README.md",
        "status": "active",
        "completion_percentage": 0
    }
    
    file_path = os.path.join(base_path, "memory/context/current.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(current_data, f, indent=2, ensure_ascii=False)
    print(f"Created: {file_path}")

def create_current_task_readme(base_path):
    """创建 context/current_task/README.md"""
    content = """# 当前任务

**任务ID**: task_placeholder
**状态**: 待开始
**优先级**: 中
**截止日期**: TBD

## 任务概述

### 标题
任务标题

### 详细描述
任务详细描述

### 类型
- [ ] 功能开发 (feature)
- [ ] 架构规范 (architecture)
- [ ] 缺陷修复 (bugfix)
- [ ] 性能优化 (optimization)
- [ ] 技术研究 (research)

## 进度跟踪

### 完成度
[░░░░░░░░░░] 0%

### 检查点
- [ ] 检查点 1
- [ ] 检查点 2
- [ ] 检查点 3

### 阻塞项
无

## 下一步行动
1. 开始任务
2. 执行任务
3. 完成任务"""
    
    file_path = os.path.join(base_path, "memory/context/current_task/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_related_agents_readme(base_path):
    """创建 context/related_agents/README.md"""
    content = """# 相关 Agent

## 当前任务关联

| Agent | 关系 | 在此任务中的角色 |
|-------|------|----------------|

## 协作历史

"""
    
    file_path = os.path.join(base_path, "memory/context/related_agents/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_session_json(base_path, agent_name):
    """创建 short-term/session.json"""
    now = datetime.now().isoformat()
    session_data = {
        "agent_name": agent_name,
        "session_id": f"session_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}",
        "parent_task_id": f"task_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}",
        "version": "2.0.0",
        "started_at": now,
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
    
    file_path = os.path.join(base_path, "memory/short-term/session.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(session_data, f, indent=2, ensure_ascii=False)
    print(f"Created: {file_path}")

def create_session_notes_readme(base_path):
    """创建 short-term/session_notes/README.md"""
    content = """# 会话笔记

**会话ID**: session_placeholder
**开始时间**: TBD
**状态**: 待开始

## 对话历史

## 关键洞察

## 临时计算区

"""
    
    file_path = os.path.join(base_path, "memory/short-term/session_notes/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def create_pending_readme(base_path):
    """创建 short-term/pending/README.md"""
    content = """# 待处理事项

## 按优先级排序

### 🔴 高优先级

| ID | 事项 | 截止时间 | 状态 |
|----|------|---------|------|

### 🟡 中优先级

| ID | 事项 | 截止时间 | 状态 |
|----|------|---------|------|

### 🟢 低优先级

| ID | 事项 | 截止时间 | 状态 |
|----|------|---------|------|

---"""
    
    file_path = os.path.join(base_path, "memory/short-term/pending/README.md")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {file_path}")

def main():
    parser = argparse.ArgumentParser(description="创建标准的三层记忆体架构")
    parser.add_argument("--agent-name", required=True, help="Agent 名称")
    parser.add_argument("--path", default=".", help="基础路径")
    args = parser.parse_args()
    
    base_path = args.path
    agent_name = args.agent_name
    
    print(f"开始创建记忆体架构 for {agent_name} in {base_path}")
    
    # 创建目录结构
    create_directory_structure(base_path)
    
    # 创建 long-term 层文件
    create_persistent_json(base_path, agent_name)
    create_vision_readme(base_path, agent_name)
    create_key_decisions_readme(base_path)
    create_lessons_learned_readme(base_path)
    
    # 创建 context 层文件
    create_current_json(base_path, agent_name)
    create_current_task_readme(base_path)
    create_related_agents_readme(base_path)
    
    # 创建 short-term 层文件
    create_session_json(base_path, agent_name)
    create_session_notes_readme(base_path)
    create_pending_readme(base_path)
    
    print("\n记忆体架构创建完成！")

if __name__ == "__main__":
    main()