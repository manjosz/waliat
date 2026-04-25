#!/usr/bin/env python3
"""
SKILL Generator - LNS Skill 生成器
强制创建标准文件夹结构和辅助文件
遵循 skill-protocol.md 规范
"""

import os
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# SSOT: This template is derived from skill-protocol.md
SKILL_TEMPLATE = """---
name: {skill_name}
description: WHEN <Scenario> THEN <Action>. (e.g. WHEN 需要审计代码 THEN 运行 audit.py)
disabled: false
---

# {skill_title}

## Overview
[TODO: 1-2 sentences explaining what capabilities this Skill enables. NO "This skill aims to..." self-reference. Default Chinese.]

## {{Pattern Section}} (Choose ONE & Delete others)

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

# 强制文件夹结构（必须创建，即使不使用）
REQUIRED_DIRECTORIES = [
    'scripts',
    'references',
    'assets/data',
    'assets/examples'
]

# 目录 README 模板
DIRECTORY_README_TEMPLATE = """# {directory_name}

## 说明
{description}

## 用途
{purpose}

## 注意
此文件夹为强制创建，即使不使用也必须存在。
"""

# 目录说明映射
DIRECTORY_DESCRIPTIONS = {
    'scripts': ('脚本目录', '存放 Agent 调用的工具脚本和自动化程序'),
    'references': ('参考资料目录', '存放标准、指南、API 文档等参考材料'),
    'data': ('数据目录', '存放运行时数据、配置文件和输出结果'),
    'examples': ('示例目录', '存放使用示例、样例文件和模板')
}


def create_directories(base_path, skill_name):
    """创建所有强制文件夹和 README"""
    created_dirs = []
    
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = base_path / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        created_dirs.append(dir_path)
        
        # 创建目录 README
        readme_path = full_path / "README.md"
        if not readme_path.exists():
            dir_name = dir_path.split('/')[-1]
            desc, purpose = DIRECTORY_DESCRIPTIONS.get(
                dir_name, 
                ('目录', '存放相关文件')
            )
            
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(DIRECTORY_README_TEMPLATE.format(
                    directory_name=dir_name,
                    description=desc,
                    purpose=purpose
                ))
    
    return created_dirs


def create_skill(skill_name, target_dir, title=None):
    """
    Creates a new Skill directory structure and SKILL.md from template.
    强制创建所有规定的文件夹和辅助文件。
    """
    if not title:
        title = skill_name  # Fallback if no Chinese title provided

    # Define paths
    base_path = Path(target_dir) / skill_name
    
    if base_path.exists():
        print(f"❌ Error: Skill directory '{base_path}' already exists.")
        return False

    print(f"🚀 开始创建 Skill: {skill_name}")
    print(f"📁 目标路径: {base_path}")

    try:
        # 1. 创建强制文件夹和 README
        print("\n📂 创建强制文件夹...")
        created_dirs = create_directories(base_path, skill_name)
        for dir_path in created_dirs:
            print(f"  ✅ {dir_path}/")
            print(f"     └── README.md")

        # 2. 创建 SKILL.md
        print("\n📝 创建 SKILL.md...")
        content = SKILL_TEMPLATE.replace("{skill_name}", skill_name)
        content = content.replace("{skill_title}", title)
        
        with open(base_path / "SKILL.md", 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  ✅ SKILL.md")

        # 3. 生成报告
        print("\n" + "="*60)
        print(f"✅ Skill '{skill_name}' 创建成功!")
        print("="*60)
        print(f"\n📊 创建统计:")
        print(f"  - 强制文件夹: {len(created_dirs)} 个")
        print(f"  - 辅助文件: {len(created_dirs)} 个 README.md")
        print(f"  - 主文档: 1 个 (SKILL.md)")
        print(f"\n📁 目录结构:")
        for dir_path in REQUIRED_DIRECTORIES:
            print(f"  {dir_path}/")
            print(f"    └── README.md")
        print(f"\n👉 下一步:")
        print(f"  1. 编辑 {base_path / 'SKILL.md'} 定义 Skill 能力")
        print(f"  2. 在 scripts/ 中添加自动化脚本")
        print(f"  3. 在 references/ 中添加相关规范文档")
        print(f"  4. 在 assets/examples/ 中添加使用示例")
        print(f"\n⚠️  注意: 所有文件夹和 README 为强制创建，即使不使用也不可删除！")
        
        # 4. 执行测试（如果存在测试脚本）
        print("\n🧪 执行测试...")
        test_scripts = list(base_path.glob("scripts/test_*.py"))
        if test_scripts:
            print(f"  发现 {len(test_scripts)} 个测试脚本:")
            for test_script in test_scripts:
                print(f"    - {test_script.name}")
                
                # 执行测试脚本
                cmd = [sys.executable, str(test_script)]
                result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
                
                if result.returncode == 0:
                    print(f"    ✅ {test_script.name} 测试通过")
                else:
                    print(f"    ❌ {test_script.name} 测试失败")
                    print(f"      错误: {result.stderr}")
        else:
            print("  未找到测试脚本，建议添加 test_*.py 测试脚本")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error creating skill: {e}")
        # 清理已创建的目录
        if base_path.exists():
            shutil.rmtree(base_path)
            print(f"🧹 已清理部分创建的目录: {base_path}")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="LNS Skill Creator - 强制创建标准文件夹和辅助文件"
    )
    parser.add_argument(
        "name", 
        help="Skill 目录名 (推荐使用 kebab-case)"
    )
    parser.add_argument(
        "--title", "-t", 
        help="Skill 标题 (推荐使用中文)", 
        default=None
    )
    parser.add_argument(
        "--dest", "-d", 
        help="目标目录 (默认: 当前目录)", 
        default="."
    )
    
    args = parser.parse_args()
    
    # If dest is '.', use current cwd
    dest = args.dest
    if dest == ".":
        dest = os.getcwd()
        
    success = create_skill(args.name, dest, args.title)
    exit(0 if success else 1)
