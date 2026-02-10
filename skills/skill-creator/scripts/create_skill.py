#!/usr/bin/env python3
"""
SKILL Generator
Standardized tool to create new Skills compliant with LNS Standard.
"""

import os
import argparse
import shutil
from pathlib import Path

# SSOT: This template is derived from CBS-Agent-Skill.md
SKILL_TEMPLATE = """---
name: {skill_name}
description: WHEN <Scenario> THEN <Action>. (e.g. WHEN 需要审计代码 THEN 运行 audit.py)
disabled: false
---

# {Skill Title (Chinese)}

## Overview
[TODO: 1-2 sentences explaining what capabilities this Skill enables. NO "This skill aims to..." self-reference. Default Chinese.]

## {Pattern Section} (Choose ONE & Delete others)

### Option 1: Workflow (For complex processes)
**Decision Tree**:
1.  **Step 1**: ...
    -   Action: ...
    -   Script: ...
2.  **Step 2**: ...

### Option 2: Capabilities (For toolsets)
| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **Case A** | Do Something | `scripts/a.py` |
| **Case B** | Do Else | `scripts/b.py` |

### Option 3: Index (For references)
-   [Topic A](references/topic_a.md)
-   [Topic B](references/topic_b.md)

## Constraints
1.  **SSOT**: [Reference to Standard] is the single source of truth.
2.  **Constraint 2**: ...

## Resources
-   **Scripts**: [scripts/README.md](scripts/README.md)
-   **Standards**: [references/README.md](references/README.md)
-   **Templates**: [assets/template.md](assets/template.md)

## Verification
Verify output using [references/common_scorecard.md](references/common_scorecard.md) and [CBS-大模型产物审计](../../../rules/baselines/大模型规范/CBS-大模型产物审计.md).
"""

def create_skill(skill_name, target_dir, title=None):
    """
    Creates a new Skill directory structure and SKILL.md from template.
    """
    if not title:
        title = skill_name  # Fallback if no Chinese title provided

    # Define paths
    base_path = Path(target_dir) / skill_name
    
    if base_path.exists():
        print(f"Error: Skill directory '{base_path}' already exists.")
        return False

    print(f"Creating Skill: {skill_name} at {base_path}...")

    # 1. Create Directory Structure
    dirs = ['assets', 'scripts', 'references']
    try:
        base_path.mkdir(parents=True, exist_ok=True)
        for d in dirs:
            (base_path / d).mkdir(parents=True, exist_ok=True)
            
            # Create standard READMEs
            if d == 'scripts':
                 with open(base_path / d / "README.md", 'w', encoding='utf-8') as f:
                     f.write("# Scripts\n\nPlace automation scripts here.\n")
            elif d == 'references':
                 with open(base_path / d / "README.md", 'w', encoding='utf-8') as f:
                     f.write("# References\n\nPlace reference documents here.\n")

        # 2. Process and Write SKILL.md
        content = SKILL_TEMPLATE

        # Replace placeholders
        content = content.replace("{skill_name}", skill_name)
        content = content.replace("{Skill Title (Chinese)}", title)
        
        # Write new file
        with open(base_path / "SKILL.md", 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ Skill '{skill_name}' created successfully.")
        print(f"👉 Next steps: Edit '{base_path / 'SKILL.md'}' to define capabilities.")
        return True

    except Exception as e:
        print(f"❌ Error creating skill: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a new LNS Skill")
    parser.add_argument("name", help="Skill directory name (kebab-case preferred)")
    parser.add_argument("--title", "-t", help="Skill Title (Chinese preferred)", default=None)
    parser.add_argument("--dest", "-d", help="Destination directory (default: current dir)", default=".")
    
    args = parser.parse_args()
    
    # If dest is '.', use current cwd
    dest = args.dest
    if dest == ".":
        dest = os.getcwd()
        
    create_skill(args.name, dest, args.title)
