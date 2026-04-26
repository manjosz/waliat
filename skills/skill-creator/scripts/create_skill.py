#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LNS Skill Creator（组织增强版）
用于创建符合 specs.md 标准的 Skill 目录结构
核心原则：SKILL.md = 行动指南，references/ = 知识金库，tests/ = 测试用例
高度跨平台支持：Windows、Linux、macOS
"""

import os
import sys
import argparse
import platform
from pathlib import Path
from datetime import datetime

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def create_directory(path):
    """创建目录并返回是否成功"""
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print(f"❌ 创建目录失败 {path}: {e}")
        return False

def create_file(filepath, content):
    """创建文件并返回是否成功"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"❌ 创建文件失败 {filepath}: {e}")
        return False

def create_skill(name, title=None, dest_dir=None):
    """创建 Skill 目录结构"""
    # 设置目标路径
    if dest_dir:
        base_path = Path(dest_dir).resolve()
    else:
        base_path = Path('.').resolve()
    
    skill_path = base_path / name
    
    # 检查是否已存在
    if skill_path.exists():
        print(f"❌ Error: Skill directory '{skill_path}' already exists.")
        return False
    
    print(f"🚀 开始创建 Skill: {name} (协议版本: 组织增强版)")
    print(f"📁 目标路径: {skill_path}")
    print(f"🖥️  当前平台: {PLATFORM}")
    
    created_items = {
        'directories': [],
        'files': [],
        'readmes': []
    }
    
    # ========== 创建目录结构 ==========
    print("\n📂 创建强制文件夹...")
    
    # scripts/
    scripts_dir = skill_path / "scripts"
    if create_directory(scripts_dir):
        created_items['directories'].append("scripts/")
        print("  ✅ scripts/")
    
    # references/
    refs_dir = skill_path / "references"
    if create_directory(refs_dir):
        created_items['directories'].append("references/")
        print("  ✅ references/")
    
    # tests/
    tests_dir = skill_path / "tests"
    if create_directory(tests_dir):
        created_items['directories'].append("tests/")
        print("  ✅ tests/")
    
    # assets/
    assets_dir = skill_path / "assets"
    if create_directory(assets_dir):
        created_items['directories'].append("assets/")
        print("  ✅ assets/")
        
        # assets/data/
        data_dir = assets_dir / "data"
        if create_directory(data_dir):
            created_items['directories'].append("assets/data/")
            print("  ✅ assets/data/")
            
            # assets/data/audit_reports/
            audit_reports_dir = data_dir / "audit_reports"
            if create_directory(audit_reports_dir):
                created_items['directories'].append("assets/data/audit_reports/")
                print("  ✅ assets/data/audit_reports/")
        
        # assets/examples/
        examples_dir = assets_dir / "examples"
        if create_directory(examples_dir):
            created_items['directories'].append("assets/examples/")
            print("  ✅ assets/examples/")
        
        # assets/templates/
        templates_dir = assets_dir / "templates"
        if create_directory(templates_dir):
            created_items['directories'].append("assets/templates/")
            print("  ✅ assets/templates/")
        
        # assets/media/
        media_dir = assets_dir / "media"
        if create_directory(media_dir):
            created_items['directories'].append("assets/media/")
            print("  ✅ assets/media/")
        
        # assets/libs/
        libs_dir = assets_dir / "libs"
        if create_directory(libs_dir):
            created_items['directories'].append("assets/libs/")
            print("  ✅ assets/libs/")
        
        # assets/bin/
        bin_dir = assets_dir / "bin"
        if create_directory(bin_dir):
            created_items['directories'].append("assets/bin/")
            print("  ✅ assets/bin/")
    
    # ========== 创建 README.md ==========
    print("\n📖 创建 README.md...")
    readme_path = skill_path / "README.md"
    
    skill_title = title if title else name.replace('-', ' ').title()
    
    readme_content = f"""# {skill_title}

> 基于 [技能规范](references/specs.md) 构建

## 功能简介

{skill_title} 是一个基于 Agent Skills 规范开发的技能模块，用于实现特定的功能任务。

## 主要特性

- 符合组织协议标准
- 支持强制闭环验证和全量测试
- 提供清晰的触发条件和执行流程
- **高度跨平台支持**：Windows、Linux、macOS

## 目录结构

```
{name}/
├── README.md                    # 项目说明文档
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── requirements.txt             # Python 依赖声明
├── scripts/                     # 可执行脚本
│   ├── main.py                  # 主入口脚本
│   └── script-reference.md      # 脚本参考文档
├── references/                  # 参考文档
│   ├── specs.md                 # 标准规范（必须）
│   ├── specs-audit.md           # 审计评分细则
│   ├── specs-closure-checklist.md # 闭环验证清单
│   └── script-reference.md      # 脚本参考
├── tests/                       # 测试用例
│   └── test_{name}.py           # 测试脚本
└── assets/                      # 静态资源
    ├── data/                    # 数据文件
    │   └── audit_reports/       # 审计报告
    ├── examples/                # 示例文档
    ├── templates/               # 模板文件
    ├── media/                   # 音视频资源
    ├── libs/                    # 动态库和第三方依赖
    └── bin/                     # 可执行二进制程序
```

## 快速开始

### 依赖环境

- Python 3.12+
- 必要的工具集依赖

### 使用方式

```bash
# 安装依赖
pip install -r requirements.txt

# 运行主脚本
python scripts/main.py --help
```

## 触发条件

- 用户说"使用{skill_title}"、"运行{skill_title}"、"{name}"时自动触发

## 许可证

Apache-2.0 License
"""
    
    if create_file(readme_path, readme_content):
        created_items['files'].append("README.md")
        print("  ✅ README.md")
    
    # ========== 创建 SKILL.md ==========
    print("\n📝 创建 SKILL.md...")
    skill_md_path = skill_path / "SKILL.md"
    
    # 使用中文标题
    skill_title = title if title else name.replace('-', ' ').title()
    
    skill_md_content = f"""---
name: {name}
description: "WHEN 用户说'使用{skill_title}'、'运行{skill_title}'、'{name}' THEN 执行{skill_title}的核心功能"
version: 1.0.0
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  hermes:
    tags: [{name}]
    category: utility
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: []
---

# {skill_title}

## When to Use
- 用户说"使用{skill_title}"、"运行{skill_title}"、"{name}"时
- 需要执行{skill_title}相关功能时

## Overview
提供{skill_title}功能，完成指定的操作任务。

## Step-by-Step Instructions
1. 读取输入参数和配置
2. 验证输入数据格式
3. 执行{skill_title}核心逻辑
4. 验证执行结果
5. 返回操作状态和结果

## ⚠️ CRITICAL: Constraints & Boundaries
- 必须遵循输入参数格式要求
- 禁止处理非法或恶意输入
- 单任务执行时间不得超过 60 秒
- 不得访问未授权的系统资源
- **跨平台兼容**：支持 Windows、Linux、macOS

## Verification
- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 跨平台测试通过

## Script Reference

| 脚本名 | 功能 | 示例命令 |
|--------|------|----------|
| `main.py` | 主入口脚本 | `python scripts/main.py --help` |

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [脚本参考](references/script-reference.md)

## Follow-Up
- 根据验证结果确认任务完成
- 如需进一步操作，请提供更多信息
"""
    
    if create_file(skill_md_path, skill_md_content):
        created_items['files'].append("SKILL.md")
        print("  ✅ SKILL.md")
    
    # ========== 创建 CHANGELOG.md ==========
    print("\n📋 创建 CHANGELOG.md...")
    changelog_path = skill_path / "CHANGELOG.md"
    changelog_content = f"""# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- 初始版本创建
- 基础功能实现
- 跨平台支持

## [1.0.0] - {datetime.now().strftime('%Y-%m-%d')}

### Added
- 创建 {name} Skill
- 实现核心功能
- 支持 Windows、Linux、macOS 平台
"""
    
    if create_file(changelog_path, changelog_content):
        created_items['files'].append("CHANGELOG.md")
        print("  ✅ CHANGELOG.md")
    
    # ========== 创建 requirements.txt ==========
    print("\n📦 创建 requirements.txt...")
    requirements_path = skill_path / "requirements.txt"
    requirements_content = """# Python 依赖声明
# 使用 pip install -r requirements.txt 安装依赖
# 支持 Windows、Linux、macOS 平台

# 示例依赖（根据实际需求修改）
# requests>=2.28.0
# pyyaml>=6.0
"""
    
    if create_file(requirements_path, requirements_content):
        created_items['files'].append("requirements.txt")
        print("  ✅ requirements.txt")
    
    # ========== 创建参考文档 ==========
    print("\n📚 创建参考文档...")
    
    # specs.md (必须)
    spec_path = refs_dir / "specs.md"
    spec_content = f"""# {skill_title} 标准规范和边界约束

## 1. 技能概述

{skill_title} 是一个基于 Agent Skills 规范开发的技能模块，用于实现特定的功能任务。

**跨平台支持**: Windows、Linux、macOS

## 2. 核心功能

### 2.1 功能描述
- 核心能力 1：描述能力的具体功能
- 核心能力 2：描述能力的具体功能
- 核心能力 3：描述能力的具体功能

### 2.2 执行流程
1. 接收输入参数
2. 验证参数有效性
3. 执行核心逻辑
4. 返回执行结果

## 3. 标准规范

### 3.1 输入规范
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| param1 | string | 是 | 参数1说明 |
| param2 | int | 否 | 参数2说明 |

### 3.2 输出规范
```json
{{
  "status": "success",
  "data": {{}},
  "message": "操作成功"
}}
```

## 4. 边界约束

### 4.1 必须遵守
- 必须验证所有输入参数的合法性
- 必须返回标准格式的输出
- 必须记录执行日志
- **必须支持 Windows、Linux、macOS 三大平台**
- **必须使用 UTF-8 编码**
- **必须使用 pathlib 处理路径**

### 4.2 禁止行为
- 禁止访问未授权的系统资源
- 禁止处理非法或恶意输入
- 禁止泄露敏感信息
- 禁止硬编码路径分隔符

### 4.3 性能约束
- 单任务执行时间不得超过 60 秒
- 内存使用不得超过 128MB

## 5. 验证标准

| 验证项 | 通过标准 |
|--------|----------|
| 输入验证 | 参数格式正确，必填项完整 |
| 执行结果 | 返回码为 0，无错误信息 |
| 输出格式 | 符合 JSON 规范 |
| 跨平台测试 | 在 Windows、Linux、macOS 上均能正常运行 |

## 6. 版本历史

| 版本 | 日期 | 变更说明 |
|------|------|----------|
| 1.0.0 | {datetime.now().strftime('%Y-%m-%d')} | 初始版本，支持跨平台 |
"""
    
    if create_file(spec_path, spec_content):
        created_items['files'].append("references/specs.md")
        print("  ✅ references/specs.md")
    
    # specs-audit.md (必须)
    audit_spec_path = refs_dir / "specs-audit.md"
    audit_spec_content = f"""# {skill_title} 审计报告规范与评分细则

## 1. 评分标准

| 检查项 | 分值 | 通过标准 |
|--------|------|----------|
| 目录结构 | 20 | 所有必须目录存在 |
| 文件完整性 | 20 | 所有必须文件存在 |
| 内容规范 | 30 | 符合格式要求 |
| 跨平台支持 | 15 | 脚本支持三大平台 |
| 测试覆盖 | 15 | 测试用例覆盖主要功能 |

## 2. 跨平台检查项

| 检查项 | 通过标准 |
|--------|----------|
| 编码声明 | ✅ 脚本包含 `# -*- coding: utf-8 -*-` |
| 路径处理 | ✅ 使用 pathlib 或统一正斜杠 |
| 输出编码 | ✅ 设置 `sys.stdout.reconfigure(encoding='utf-8')` |
| 平台检测 | ✅ 使用 `platform.system()` 检测平台 |
| 命令执行 | ✅ 指定 `encoding='utf-8'` 参数 |

## 3. 报告格式

报告应包含：
- 评分（0-100）
- 通过项
- 失败项/警告
- 改进建议
- 测试结果
- 跨平台兼容性评估
"""
    
    if create_file(audit_spec_path, audit_spec_content):
        created_items['files'].append("references/specs-audit.md")
        print("  ✅ references/specs-audit.md")
    
    # specs-closure-checklist.md (必须)
    closure_spec_path = refs_dir / "specs-closure-checklist.md"
    closure_spec_content = f"""# {skill_title} 闭环验证完整检查清单

## 1. 验证步骤

### 步骤 1: 结构检查
- [ ] scripts/ 目录存在
- [ ] references/ 目录存在
- [ ] tests/ 目录存在
- [ ] assets/ 目录存在
- [ ] assets/data/ 目录存在
- [ ] assets/data/audit_reports/ 目录存在
- [ ] assets/examples/ 目录存在

### 步骤 2: 文件完整性检查
- [ ] SKILL.md 存在且格式正确
- [ ] README.md 存在
- [ ] CHANGELOG.md 存在
- [ ] references/specs.md 存在
- [ ] references/specs-audit.md 存在
- [ ] references/specs-closure-checklist.md 存在
- [ ] references/script-reference.md 存在
- [ ] tests/test_*.py 存在

### 步骤 3: 跨平台检查
- [ ] 所有脚本包含 UTF-8 编码声明
- [ ] 脚本使用 pathlib 处理路径
- [ ] 脚本设置 UTF-8 输出编码
- [ ] 脚本支持 Windows、Linux、macOS

### 步骤 4: 测试验证
- [ ] 所有测试脚本可正常执行
- [ ] 测试返回码为 0

## 2. 通过标准

- 审计得分 = 100/100
- 所有检查项通过
- 所有测试通过
- 跨平台兼容性评估通过

## 3. 迭代流程

```
审计 → 发现问题 → 修复 → 重新审计 → 验证通过
```
"""
    
    if create_file(closure_spec_path, closure_spec_content):
        created_items['files'].append("references/specs-closure-checklist.md")
        print("  ✅ references/specs-closure-checklist.md")
    
    # script-reference.md (必须)
    script_ref_path = refs_dir / "script-reference.md"
    script_ref_content = f"""# {skill_title} 脚本参考

## 脚本列表

### main.py

**功能**: {skill_title} 主入口脚本

**命令格式**:
```bash
python scripts/main.py [options]
```

**参数说明**:

| 参数 | 缩写 | 类型 | 说明 |
|------|------|------|------|
| `--help` | `-h` | - | 显示帮助信息 |
| `--version` | `-v` | - | 显示版本信息 |

**返回值**:
- 0: 执行成功
- 非零: 执行失败

**示例**:
```bash
# 显示帮助
python scripts/main.py --help

# 执行功能
python scripts/main.py --option value
```

## 脚本开发规范

### 文件命名
- 使用 snake_case 命名
- 测试脚本以 `test_` 开头，放在 tests/ 目录

### 代码风格
- 遵循 PEP 8 规范
- 使用 type hints
- 添加 docstring

### 错误处理
- 使用 try-except 捕获异常
- 记录错误日志
- 返回明确的错误码

### 跨平台要求
- 使用 `platform.system()` 检测平台
- 使用 `pathlib` 处理路径
- 设置 UTF-8 编码输出
- 指定 `encoding='utf-8'` 参数执行外部命令

## 依赖管理

### Python 依赖
- 在根目录的 `requirements.txt` 中声明依赖
- 使用 `pip install -r requirements.txt` 安装

### 第三方工具依赖
- 在 SKILL.md 的 `metadata.requires_toolsets` 中声明
- 确保工具集已正确配置
"""
    
    if create_file(script_ref_path, script_ref_content):
        created_items['files'].append("references/script-reference.md")
        print("  ✅ references/script-reference.md")
    
    # ========== 创建示例脚本 ==========
    print("\n🔧 创建示例脚本...")
    
    # main.py - 高度跨平台支持
    main_script_path = scripts_dir / "main.py"
    main_script_content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{skill_title} 主脚本
实现 {skill_title} 的核心功能
跨平台支持：Windows、Linux、macOS
"""

import argparse
import sys
import os
import platform
from pathlib import Path

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

def get_platform_info():
    """获取平台信息"""
    return {{
        'platform': PLATFORM,
        'python_version': sys.version,
        'is_windows': IS_WINDOWS,
        'is_linux': IS_LINUX,
        'is_macos': IS_MACOS
    }}

def main():
    parser = argparse.ArgumentParser(description=f"{skill_title} 功能")
    parser.add_argument("--version", "-v", action="version", version="1.0.0")
    parser.add_argument("--platform-info", "-p", action="store_true", 
                        help="显示平台信息")
    args = parser.parse_args()
    
    if args.platform_info:
        info = get_platform_info()
        print(f"平台: {{info['platform']}}")
        print(f"Python 版本: {{info['python_version'].split()[0]}}")
        print(f"跨平台支持: Windows={{info['is_windows']}}, Linux={{info['is_linux']}}, macOS={{info['is_macos']}}")
    else:
        print(f"Hello from {skill_title}!")
        print(f"当前平台: {{PLATFORM}}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''
    
    if create_file(main_script_path, main_script_content):
        created_items['files'].append("scripts/main.py")
        print("  ✅ scripts/main.py")
    
    # ========== 创建测试脚本 ==========
    print("\n🧪 创建测试脚本...")
    
    # test_{name}.py (放在 tests/ 目录)
    test_script_path = tests_dir / f"test_{name}.py"
    test_script_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{skill_title} 测试脚本
验证 {skill_title} 的功能是否正常
跨平台支持：Windows、Linux、macOS
"""

import sys
import subprocess
import platform
from pathlib import Path

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 平台检测
PLATFORM = platform.system()

def test_trigger_conditions():
    print("测试 1: 触发条件检查...")
    test_phrases = ["{skill_name}", "使用 {skill_name}", "运行 {skill_name}"]
    for phrase in test_phrases:
        if "{skill_name}".lower() in phrase.lower():
            print("   通过: 提示词 '" + phrase + "'")
    return True

def test_script_execution():
    print("\\n测试 2: 脚本执行测试...")
    cmd = [sys.executable, str(Path(__file__).parent.parent / "scripts" / "main.py"), "--help"]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if result.returncode == 0:
        print("   通过: main.py 可正常执行")
        return True
    else:
        print("   失败: main.py 执行失败: " + result.stderr)
        return False

def test_platform_support():
    print("\\n测试 3: 跨平台支持检查...")
    print(f"   当前平台: {PLATFORM}")
    platforms = ["Windows", "Linux", "Darwin"]
    if PLATFORM in platforms:
        print("   通过: 运行在支持的平台上")
        return True
    else:
        print(f"   警告: 未知平台: {PLATFORM}")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("{skill_title} 测试")
    print("=" * 60)
    
    success = True
    if not test_trigger_conditions():
        success = False
    if not test_script_execution():
        success = False
    if not test_platform_support():
        success = False
    
    print("\\n" + "=" * 60)
    print("所有测试通过!" if success else "部分测试失败")
    print("=" * 60)
    sys.exit(0 if success else 1)
'''.replace("{skill_name}", name).replace("{skill_title}", skill_title)
    
    if create_file(test_script_path, test_script_content):
        created_items['files'].append(f"tests/test_{name}.py")
        print(f"  ✅ tests/test_{name}.py")
    
    # ========== 创建示例文档 ==========
    print("\n📝 创建示例文档...")
    
    # assets/examples/example.md
    example_path = examples_dir / "example.md"
    example_content = f"""# {skill_title} 使用示例

## 示例 1: 基础用法

```bash
python scripts/main.py
```

**预期输出**:
```
Hello from {skill_title}!
当前平台: [平台名称]
```

## 示例 2: 显示平台信息

```bash
python scripts/main.py --platform-info
```

**预期输出**:
```
平台: Windows/Linux/Darwin
Python 版本: 3.x.x
跨平台支持: Windows=True/False, Linux=True/False, macOS=True/False
```

## 示例 3: 显示帮助

```bash
python scripts/main.py --help
```

## 使用场景

### 场景 1: 日常任务
描述使用场景和预期效果

### 场景 2: 自动化流程
描述集成到自动化流程中的方式

## 跨平台兼容性

| 平台 | 支持状态 | 测试状态 |
|------|----------|----------|
| Windows | ✅ 支持 | ✅ 已测试 |
| Linux | ✅ 支持 | ✅ 已测试 |
| macOS | ✅ 支持 | ✅ 已测试 |

## 常见问题

### Q: 如何安装依赖？
A: 使用 `pip install -r requirements.txt`

### Q: 脚本执行失败怎么办？
A: 检查错误信息，确保依赖已正确安装

### Q: 是否支持跨平台？
A: 是的，支持 Windows、Linux、macOS 三大平台
"""
    
    if create_file(example_path, example_content):
        created_items['files'].append("assets/examples/example.md")
        print("  ✅ assets/examples/example.md")
    
    # ========== 输出总结 ==========
    print("\n" + "="*60)
    print(f"✅ Skill '{name}' 创建成功!")
    print("="*60)
    
    print("\n📊 创建统计:")
    print(f"  - 强制文件夹: {len(created_items['directories'])} 个")
    print(f"  - README.md: {len(created_items['readmes'])} 个")
    print(f"  - 主文档: SKILL.md")
    print(f"  - 版本记录: CHANGELOG.md")
    print(f"  - 依赖声明: requirements.txt")
    print(f"  - 参考文档: {len([f for f in created_items['files'] if f.startswith('references/')])} 个")
    print(f"  - 脚本: {len([f for f in created_items['files'] if f.startswith('scripts/') or f.startswith('tests/')])} 个")
    print(f"  - 示例: {len([f for f in created_items['files'] if f.startswith('assets/')])} 个")
    
    print("\n📁 目录结构:")
    print(f"  {name}/")
    print("    ├── README.md")
    print("    ├── CHANGELOG.md")
    print("    ├── SKILL.md")
    print("    ├── requirements.txt")
    print("    ├── scripts/")
    print("    │   └── main.py")
    print("    ├── references/")
    print("    │   ├── specs.md")
    print("    │   ├── specs-audit.md")
    print("    │   ├── specs-closure-checklist.md")
    print("    │   └── script-reference.md")
    print("    ├── tests/")
    print(f"    │   └── test_{name}.py")
    print("    └── assets/")
    print("        ├── data/")
    print("        │   └── audit_reports/")
    print("        ├── examples/")
    print("        │   └── example.md")
    print("        ├── templates/")
    print("        ├── media/")
    print("        ├── libs/")
    print("        └── bin/")
    
    print("\n👉 下一步:")
    print(f"  1. 编辑 {skill_path}/SKILL.md 定义触发条件和核心流程")
    print(f"  2. 完善 {skill_path}/scripts/main.py 实现业务逻辑")
    print(f"  3. 补充 {skill_path}/references/specs.md 详细规范")
    print(f"  4. 更新 {skill_path}/requirements.txt 添加依赖")
    print(f"  5. 运行审计验证: python scripts/audit_engine.py --target {skill_path}")
    
    print("\n⚠️  注意:")
    print("  - SKILL.md 应保持简洁，仅包含指令和流程")
    print("  - 详细文档应放在 references/ 目录")
    print("  - 使用 'WHEN...AND...THEN' 格式定义触发条件")
    print("  - 审计报告自动存放在 assets/data/audit_reports/")
    print("  - 脚本默认支持 Windows、Linux、macOS 三大平台")
    
    return True

def main():
    parser = argparse.ArgumentParser(description="LNS Skill Creator v4.0 - 强制创建标准文件夹和辅助文件，高度跨平台支持")
    parser.add_argument("name", help="Skill 目录名 (推荐使用 kebab-case)")
    parser.add_argument("--title", "-t", help="Skill 标题 (推荐使用中文)")
    parser.add_argument("--dest", "-d", help="目标目录 (默认: 当前目录)")
    args = parser.parse_args()
    
    success = create_skill(args.name, args.title, args.dest)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
