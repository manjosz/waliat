#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目初始化脚本
创建符合工程规范的项目目录结构和模板文件
跨平台支持：Windows、Linux、macOS
"""

import sys
import os
import argparse
from pathlib import Path
from datetime import datetime

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 标准目录结构
STANDARD_DIRS = [
    'agents/',
    'specs/',
    'rules/',
    'skills/',
    'scripts/',
    'tests/',
    'docs/',
    'assets/',
    'third-party/',
]

# 标准文件模板
TEMPLATE_FILES = {
    'README.md': """# {project_name}

## 概述

{description}

## 功能特点

- 功能一
- 功能二

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行
python scripts/main.py
```

## 目录结构

```
{project_name}/
├── agents/
├── specs/
├── skills/
├── scripts/
└── tests/
```

## 许可证

Apache-2.0 License
""",
    'requirements.txt': """# Python 依赖
Python >= 3.14
""",
    '.gitignore': """# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
.env
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Build
build/
dist/
*.egg-info/
""",
}

def create_directory(path):
    """创建目录，忽略已存在的情况"""
    path.mkdir(parents=True, exist_ok=True)
    print(f"✅ 创建目录: {path}")

def create_file(filepath, content):
    """创建文件，忽略已存在的情况"""
    if not filepath.exists():
        filepath.write_text(content, encoding='utf-8')
        print(f"✅ 创建文件: {filepath}")
    else:
        print(f"⚠️  文件已存在，跳过: {filepath}")

def init_project(project_path, project_name, description):
    """初始化项目"""
    project_path = Path(project_path).resolve()
    
    print(f"初始化项目: {project_name}")
    print(f"目标路径: {project_path}")
    print("=" * 60)
    
    # 创建项目根目录
    create_directory(project_path)
    
    # 创建标准目录
    print("\n--- 创建标准目录 ---")
    for dir_path in STANDARD_DIRS:
        create_directory(project_path / dir_path)
    
    # 创建模板文件
    print("\n--- 创建模板文件 ---")
    for filename, template in TEMPLATE_FILES.items():
        content = template.format(
            project_name=project_name,
            description=description,
            year=datetime.now().year
        )
        create_file(project_path / filename, content)
    
    print("\n" + "=" * 60)
    print("项目初始化完成！")
    print(f"\n项目路径: {project_path}")
    print("\n创建的文件结构:")
    for dir_path in sorted(STANDARD_DIRS):
        print(f"  ├── {dir_path}")
    for filename in sorted(TEMPLATE_FILES.keys()):
        print(f"  ├── {filename}")
    
    return True

def main():
    parser = argparse.ArgumentParser(description="初始化符合工程规范的新项目")
    parser.add_argument("--target", required=True, help="项目目标路径")
    parser.add_argument("--name", required=True, help="项目名称")
    parser.add_argument("--description", default="一个符合工程规范的项目", 
                        help="项目描述")
    
    args = parser.parse_args()
    
    try:
        success = init_project(args.target, args.name, args.description)
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()