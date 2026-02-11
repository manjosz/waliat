#!/usr/bin/env python3
"""
Agent Creator - LNS Agent 生成器
强制创建标准文件夹结构和记忆体
遵循 CBS-Agent.md 规范
"""

import os
import json
import argparse
import re
from pathlib import Path
from datetime import datetime

# SSOT: This template is derived from CBS-Agent.md
AGENT_TEMPLATE = """# Role: {{agent-title}}

## Profile (个人简介)
- Author: {{author}}
- Version: 1.0.0
- Language: Chinese
- Description: {{description}}

## Context (背景)
{{context}}

## Goals (核心目标)
1. {{goal_1}}
2. {{goal_2}}

## Constraints (行为准则)
1. {{constraint_1}}
2. {{constraint_2}}

## Workflow (工作流程)
1. **Memory Recall**: 主动读取与当前任务相关的记忆 (key: `{{memory_key}}`)。
2. {{step_1}}
3. {{step_2}}
4. **Memory Storage**: 任务完成后，将关键决策写入记忆。

## Output (交付物)
- Format: {{output_format}} (e.g., Markdown, JSON)
- Destination: {{output_destination}}
- Example:
  ```text
  {{output_example}}
  ```

## Configuration (配置要求)
- Config File: `config.yaml`
- Env Vars:
  - `{{env_var_1}}`: {{env_desc_1}}

## Skills (核心能力)
- [SoloPark-AgentMemory](../skills/SoloPark-AgentMemory/SKILL.md): 记忆管理
- {{skill_name}}: {{skill_description}}

## Lifecycle & State (生命周期与状态)
- **Initialization**: 
  - `on_init`: 必须调用 `SoloPark-AgentMemory` 读取长期记忆，并加载配置 {{config_file}}。
- **State Management**: 
  - Strategy: {{state_strategy}} (e.g., Stateless, Redis, File)
  - Persistence: {{persistence_path}}
- **Resources**: 
  - Max Context Token: {{max_tokens}}
  - Timeout: {{timeout_ms}} ms
- **Observability**:
  - Metrics: `task_success_rate`, `latency_ms`
  - Logging: Structured JSON

## Trigger (调用时机)
- 当 {{trigger_condition}} 时调用。
"""

# 强制文件夹结构（必须创建，即使不使用）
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

# 目录 README 模板
DIRECTORY_README_TEMPLATE = """# {directory_name}

## 说明
{description}

## 用途
{purpose}

## 注意
此文件夹为强制创建，即使不使用也必须存在。
"""

AGENTS_ROOT = Path(__file__).parent.parent.parent.parent / "agents"


def validate_name(name):
    """Validates agent name (kebab-case or Chinese allowed)."""
    if re.match(r'^[A-Za-z0-9\-\u4e00-\u9fff]+$', name):
        return True
    return False


def create_directories(agent_dir, agent_name):
    """创建所有强制文件夹"""
    created_dirs = []
    
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = agent_dir / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        created_dirs.append(dir_path)
        
        # 创建目录 README
        readme_path = full_path / "README.md"
        if not readme_path.exists():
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
    
    return created_dirs


def create_memory_files(agent_dir, agent_name):
    """创建所有强制记忆体文件"""
    created_files = []
    now = datetime.now().isoformat()
    
    for file_path, template in REQUIRED_MEMORY_FILES.items():
        full_path = agent_dir / file_path
        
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
        
        created_files.append(file_path)
    
    return created_files


def create_agent(name, title, description, author="LNS User"):
    if not validate_name(name):
        print(f"❌ Error: Invalid agent name '{name}'. Use kebab-case or Chinese.")
        return False

    agent_dir = AGENTS_ROOT / name
    if agent_dir.exists():
        print(f"❌ Error: Agent '{name}' already exists at {agent_dir}")
        return False

    print(f"🚀 开始创建 Agent: {name}")
    print(f"📁 目标路径: {agent_dir}")
    
    # 1. 创建强制文件夹
    print("\n📂 创建强制文件夹...")
    created_dirs = create_directories(agent_dir, name)
    for dir_path in created_dirs:
        print(f"  ✅ {dir_path}")
    
    # 2. 创建强制记忆体
    print("\n🧠 初始化记忆体...")
    created_memories = create_memory_files(agent_dir, name)
    for mem_path in created_memories:
        print(f"  ✅ {mem_path}")
    
    # 3. 创建主文档
    print("\n📝 创建 Agent 文档...")
    content = AGENT_TEMPLATE
    
    # Replace placeholders
    content = content.replace("{{agent-title}}", title)
    content = content.replace("{{author}}", author)
    content = content.replace("{{description}}", description)
    content = content.replace("{{context}}", "TBD: Add Context")
    content = content.replace("{{goal_1}}", "TBD: Add Goal 1")
    content = content.replace("{{goal_2}}", "TBD: Add Goal 2")
    content = content.replace("{{constraint_1}}", "TBD: Add Constraint 1")
    content = content.replace("{{constraint_2}}", "TBD: Add Constraint 2")
    content = content.replace("{{step_1}}", "TBD: Step 1")
    content = content.replace("{{step_2}}", "TBD: Step 2")
    content = content.replace("{{output_format}}", "Markdown")
    content = content.replace("{{output_destination}}", "stdout")
    content = content.replace("{{output_example}}", "Result")
    content = content.replace("{{env_var_1}}", "API_KEY")
    content = content.replace("{{env_desc_1}}", "Key for service")
    content = content.replace("{{skill_name}}", "TBD-Skill")
    content = content.replace("{{skill_description}}", "Description")
    content = content.replace("{{config_file}}", "config.yaml")
    content = content.replace("{{state_strategy}}", "Stateless")
    content = content.replace("{{persistence_path}}", "None")
    content = content.replace("{{max_tokens}}", "4096")
    content = content.replace("{{timeout_ms}}", "30000")
    content = content.replace("{{trigger_condition}}", "User Request")
    content = content.replace("{{memory_key}}", "task_context")

    # Write main file
    main_file = agent_dir / f"{name}.md"
    main_file.write_text(content, encoding='utf-8')
    print(f"  ✅ {name}.md")

    # 4. 生成报告
    print("\n" + "="*60)
    print(f"✅ Agent '{name}' 创建成功!")
    print("="*60)
    print(f"\n📊 创建统计:")
    print(f"  - 强制文件夹: {len(created_dirs)} 个")
    print(f"  - 记忆体文件: {len(created_memories)} 个")
    print(f"  - 主文档: 1 个")
    print(f"\n👉 下一步:")
    print(f"  1. 编辑 {main_file} 完善 Agent 信息")
    print(f"  2. 在 references/ 中添加相关规范文档")
    print(f"  3. 在 prompts/ 中添加提示词模板")
    print(f"\n⚠️  注意: 所有文件夹和记忆体为强制创建，即使不使用也不可删除！")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="LNS Agent Creator - 强制创建标准文件夹和记忆体"
    )
    parser.add_argument("name", help="Agent 目录名 (e.g., my-agent)")
    parser.add_argument("--title", help="Agent 标题 (Role)", default="New Agent")
    parser.add_argument("--desc", help="描述", default="A new LNS agent")
    parser.add_argument("--author", help="作者名", default="LNS User")

    args = parser.parse_args()
    
    success = create_agent(args.name, args.title, args.desc, args.author)
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
