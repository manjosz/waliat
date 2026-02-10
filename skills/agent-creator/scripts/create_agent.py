import os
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

AGENTS_ROOT = Path(__file__).parent.parent.parent.parent / "agents"

def validate_name(name):
    """Validates agent name (kebab-case or Chinese allowed)."""
    if re.match(r'^[A-Za-z0-9\-\u4e00-\u9fff]+$', name):
        return True
    return False

def create_agent(name, title, description, author="LNS User"):
    if not validate_name(name):
        print(f"Error: Invalid agent name '{name}'. Use kebab-case or Chinese.")
        return False

    agent_dir = AGENTS_ROOT / name
    if agent_dir.exists():
        print(f"Error: Agent '{name}' already exists at {agent_dir}")
        return False

    # Create directories
    (agent_dir / "assets").mkdir(parents=True)
    (agent_dir / "prompts").mkdir(parents=True)
    (agent_dir / "tests").mkdir(parents=True)

    # Use embedded template
    content = AGENT_TEMPLATE
    
    # Replace placeholders
    content = content.replace("{{agent-title}}", title)
    content = content.replace("{{author}}", author)
    content = content.replace("{{description}}", description)
    # Default replacements for placeholders to make it runnable immediately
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

    print(f"✅ Agent '{name}' created successfully at {agent_dir}")
    print(f"👉 Next Step: Edit {main_file} to fill in TBD sections.")
    return True

def main():
    parser = argparse.ArgumentParser(description="Create a new LNS Agent")
    parser.add_argument("name", help="Agent directory name (e.g., my-agent)")
    parser.add_argument("--title", help="Agent Title (Role)", default="New Agent")
    parser.add_argument("--desc", help="Description", default="A new LNS agent")
    parser.add_argument("--author", help="Author Name", default="LNS User")

    args = parser.parse_args()
    
    create_agent(args.name, args.title, args.desc, args.author)

if __name__ == "__main__":
    main()
