#!/usr/bin/env python3
"""
Agent Creator - LNS Agent 生成器
遵循 CBS-Agent.md 规范，通过 config_loader 动态加载配置
"""

import os
import argparse
import re
from pathlib import Path
from datetime import datetime

from config_loader import get_agent_template, get_optional_directories, get_naming_convention, ensure_config_loaded

AGENTS_ROOT = Path(__file__).parent.parent.parent.parent / "agents"


def validate_name(name):
    pattern = get_naming_convention()
    if re.match(pattern, name):
        return True
    return False


def create_agent(name, title, description, author="LNS User"):
    if not ensure_config_loaded():
        print("❌ Error: 无法加载 CBS-Agent.md 配置")
        return False

    if not validate_name(name):
        print(f"❌ Error: Invalid agent name '{name}'. Use kebab-case or Chinese.")
        return False

    agent_dir = AGENTS_ROOT / name
    if agent_dir.exists():
        print(f"❌ Error: Agent '{name}' already exists at {agent_dir}")
        return False

    print(f"🚀 开始创建 Agent: {name}")
    print(f"📁 目标路径: {agent_dir}")
    
    agent_dir.mkdir(parents=True, exist_ok=True)
    
    optional_dirs = get_optional_directories()
    print("\n📂 创建可选目录...")
    for dir_path in optional_dirs:
        full_path = agent_dir / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {dir_path}/")
    
    print("\n📝 创建 Agent 文档...")
    content = get_agent_template()
    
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
    content = content.replace("{{env_var_1}}", "API_KEY")
    content = content.replace("{{env_desc_1}}", "Key for service")
    content = content.replace("{{skill_name}}", "TBD-Skill")
    content = content.replace("{{skill_description}}", "Description")
    content = content.replace("{{state_strategy}}", "Stateless")
    content = content.replace("{{max_tokens}}", "4096")
    content = content.replace("{{timeout_ms}}", "30000")
    content = content.replace("{{trigger_condition}}", "User Request")

    main_file = agent_dir / f"{name}.md"
    main_file.write_text(content, encoding='utf-8')
    print(f"  ✅ {name}.md")

    print("\n" + "="*60)
    print(f"✅ Agent '{name}' 创建成功!")
    print("="*60)
    print(f"\n📊 创建统计:")
    print(f"  - 可选目录: {len(optional_dirs)} 个")
    print(f"  - 主文档: 1 个")
    print(f"\n👉 下一步:")
    print(f"  1. 编辑 {main_file} 完善 Agent 信息")
    print(f"  2. 确保引用 `skl-agents-memory` Skill 管理记忆")
    print(f"\n⚠️  注意: Agent 目录禁止包含 scripts/ 和 data/ 目录！")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="LNS Agent Creator - 创建符合 CBS-Agent 规范的 Agent"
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
