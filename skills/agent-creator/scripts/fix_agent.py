#!/usr/bin/env python3
"""
Agent Fixer - LNS Agent 修复器
自动修复缺失的强制文件夹和记忆体
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime

# 强制文件夹结构
REQUIRED_DIRECTORIES = [
    'assets/data',
    'assets/examples',
    'prompts',
    'tests',
    'references',
    'scripts',
    'memory/short-term',
    'memory/long-term',
    'memory/context'
]

# 必须创建的记忆体文件
REQUIRED_MEMORY_FILES = {
    'memory/short-term/session.json': {
        "agent_name": "",
        "session_id": "",
        "created_at": "",
        "updated_at": "",
        "context": {},
        "temporary_data": {}
    },
    'memory/long-term/persistent.json': {
        "agent_name": "",
        "version": "1.0.0",
        "created_at": "",
        "updated_at": "",
        "preferences": {},
        "learned_patterns": [],
        "historical_data": {}
    },
    'memory/context/current.json': {
        "agent_name": "",
        "task_id": "",
        "started_at": "",
        "context_variables": {},
        "related_agents": [],
        "status": "active"
    }
}

DIRECTORY_README_TEMPLATE = """# {directory_name}

## 说明
{description}

## 用途
{purpose}

## 注意
此文件夹为强制创建，即使不使用也必须存在。
"""


def fix_directories(agent_path, agent_name):
    """修复缺失的文件夹"""
    fixed_dirs = []
    
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = agent_path / dir_path
        
        if not full_path.exists():
            full_path.mkdir(parents=True, exist_ok=True)
            fixed_dirs.append(dir_path)
            
            # 创建目录 README
            readme_path = full_path / "README.md"
            dir_name = dir_path.split('/')[-1]
            descriptions = {
                'data': ('数据存储目录', '存储 Agent 运行时数据'),
                'examples': ('示例文件目录', '存放使用示例和样例文件'),
                'prompts': ('提示词目录', '存放提示词模板'),
                'tests': ('测试目录', '存放测试用例'),
                'references': ('参考资料目录', '存放相关参考文档和标准'),
                'scripts': ('脚本文件目录', '存放自动化脚本和工具'),
                'short-term': ('短期记忆目录', '存储当前会话的临时信息'),
                'long-term': ('长期记忆目录', '存储跨会话的持久化信息'),
                'context': ('上下文记忆目录', '存储当前任务上下文')
            }
            desc, purpose = descriptions.get(dir_name, ('目录', '存放相关文件'))
            
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(DIRECTORY_README_TEMPLATE.format(
                    directory_name=dir_name,
                    description=desc,
                    purpose=purpose
                ))
    
    return fixed_dirs


def fix_memory_files(agent_path, agent_name):
    """修复缺失的记忆体文件"""
    fixed_files = []
    now = datetime.now().isoformat()
    
    for file_path, template in REQUIRED_MEMORY_FILES.items():
        full_path = agent_path / file_path
        
        if not full_path.exists():
            # 填充模板数据
            memory_data = template.copy()
            memory_data['agent_name'] = agent_name
            memory_data['created_at'] = now
            memory_data['updated_at'] = now
            
            if 'task_id' in memory_data:
                memory_data['task_id'] = f"task_{now.replace(':', '-')}"
            if 'session_id' in memory_data:
                memory_data['session_id'] = f"session_{now.replace(':', '-')}"
            
            # 写入文件
            with open(full_path, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, ensure_ascii=False, indent=2)
            
            fixed_files.append(file_path)
        else:
            # 检查并修复现有文件
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 确保 agent_name 正确
                if data.get('agent_name') != agent_name:
                    data['agent_name'] = agent_name
                    data['updated_at'] = now
                    
                    with open(full_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    
                    fixed_files.append(f"{file_path} (更新 agent_name)")
                    
            except json.JSONDecodeError:
                # JSON 损坏，重新创建
                memory_data = template.copy()
                memory_data['agent_name'] = agent_name
                memory_data['created_at'] = now
                memory_data['updated_at'] = now
                
                if 'task_id' in memory_data:
                    memory_data['task_id'] = f"task_{now.replace(':', '-')}"
                if 'session_id' in memory_data:
                    memory_data['session_id'] = f"session_{now.replace(':', '-')}"
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    json.dump(memory_data, f, ensure_ascii=False, indent=2)
                
                fixed_files.append(f"{file_path} (重新创建，原文件损坏)")
    
    return fixed_files


def fix_agent(agent_path, dry_run=False):
    """
    修复 Agent 结构
    
    Args:
        agent_path: Agent 路径
        dry_run: 仅检查，不实际修复
    """
    agent_path = Path(agent_path)
    agent_name = agent_path.name
    
    if not agent_path.exists():
        print(f"❌ Error: Agent 路径不存在: {agent_path}")
        return False
    
    print(f"🔧 开始修复 Agent: {agent_name}")
    print(f"📁 路径: {agent_path.absolute()}")
    
    if dry_run:
        print("\n⚠️  干运行模式 - 仅检查，不实际修复\n")
    
    # 1. 检查并修复文件夹
    print("📂 检查文件夹...")
    missing_dirs = []
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = agent_path / dir_path
        if not full_path.exists():
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"  发现 {len(missing_dirs)} 个缺失文件夹:")
        for d in missing_dirs:
            print(f"    - {d}")
        
        if not dry_run:
            fixed = fix_directories(agent_path, agent_name)
            print(f"  ✅ 已修复 {len(fixed)} 个文件夹")
    else:
        print("  ✅ 所有文件夹已存在")
    
    # 2. 检查并修复记忆体
    print("\n🧠 检查记忆体...")
    missing_memories = []
    for mem_path in REQUIRED_MEMORY_FILES.keys():
        full_path = agent_path / mem_path
        if not full_path.exists():
            missing_memories.append(mem_path)
    
    if missing_memories:
        print(f"  发现 {len(missing_memories)} 个缺失记忆体:")
        for m in missing_memories:
            print(f"    - {m}")
        
        if not dry_run:
            fixed = fix_memory_files(agent_path, agent_name)
            print(f"  ✅ 已修复 {len(fixed)} 个记忆体")
    else:
        print("  ✅ 所有记忆体已存在")
    
    # 3. 生成报告
    print("\n" + "="*60)
    if dry_run:
        print(f"📊 干运行报告: {agent_name}")
        print("="*60)
        if missing_dirs or missing_memories:
            print(f"\n⚠️  发现 {len(missing_dirs)} 个缺失文件夹，{len(missing_memories)} 个缺失记忆体")
            print(f"👉 运行以下命令进行修复:")
            print(f"   python scripts/fix_agent.py --target {agent_path}")
        else:
            print(f"\n✅ Agent '{agent_name}' 结构完整，无需修复！")
    else:
        print(f"📊 修复报告: {agent_name}")
        print("="*60)
        total_fixed = (len(missing_dirs) if missing_dirs else 0) + (len(missing_memories) if missing_memories else 0)
        if total_fixed > 0:
            print(f"\n✅ 修复完成！共修复 {total_fixed} 项:")
            if missing_dirs:
                print(f"  - 文件夹: {len(missing_dirs)} 个")
            if missing_memories:
                print(f"  - 记忆体: {len(missing_memories)} 个")
        else:
            print(f"\n✅ Agent '{agent_name}' 结构完整，无需修复！")
    
    return True


def batch_fix(target_dir, dry_run=False):
    """批量修复目录下的所有 Agent"""
    target_path = Path(target_dir)
    
    if not target_path.exists():
        print(f"❌ Error: 目录不存在: {target_path}")
        return False
    
    print(f"🔧 批量修复模式")
    print(f"📁 目标目录: {target_path.absolute()}")
    print("="*60)
    
    # 查找所有可能的 Agent 目录
    agent_dirs = []
    for item in target_path.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            # 检查是否包含 .md 文件或 memory 目录
            if list(item.glob('*.md')) or (item / "memory").exists():
                agent_dirs.append(item)
    
    if not agent_dirs:
        print(f"\n⚠️  未找到任何 Agent 目录")
        return False
    
    print(f"\n发现 {len(agent_dirs)} 个 Agent:")
    for i, agent_dir in enumerate(agent_dirs, 1):
        print(f"  {i}. {agent_dir.name}")
    
    print("\n" + "="*60)
    
    # 逐个修复
    fixed_count = 0
    for agent_dir in agent_dirs:
        print(f"\n{'='*60}")
        result = fix_agent(agent_dir, dry_run=dry_run)
        if result:
            fixed_count += 1
    
    print(f"\n{'='*60}")
    print(f"📊 批量修复完成: {fixed_count}/{len(agent_dirs)} 个 Agent 处理成功")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='LNS Agent Fixer - 修复缺失的强制文件夹和记忆体'
    )
    parser.add_argument(
        '--target', '-t',
        required=True,
        help='Agent 路径或目录'
    )
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='干运行模式（仅检查，不修复）'
    )
    parser.add_argument(
        '--batch', '-b',
        action='store_true',
        help='批量模式（修复目录下所有 Agent）'
    )
    
    args = parser.parse_args()
    
    if args.batch:
        success = batch_fix(args.target, dry_run=args.dry_run)
    else:
        success = fix_agent(args.target, dry_run=args.dry_run)
    
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
