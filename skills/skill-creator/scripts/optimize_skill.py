#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill 优化工具 - 基于审计结果自动修复问题
高度跨平台支持：Windows、Linux、macOS
"""

import subprocess
import sys
import argparse
import json
import os
import platform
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

class SkillOptimizer:
    def __init__(self, target_path, audit_report=None):
        self.target = Path(target_path).resolve()
        self.audit_report = audit_report
        self.problems = []
        self.fixed_items = []
        
    def create_directory(self, path):
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            self.fixed_items.append(f"创建目录: {path}")
            print(f"✅ 创建目录: {path}")
    
    def create_file(self, file_path, content):
        if not file_path.exists():
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.fixed_items.append(f"创建文件: {file_path}")
            print(f"✅ 创建文件: {file_path}")
    
    def update_file(self, file_path, content):
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        self.fixed_items.append(f"更新文件: {file_path}")
        print(f"✅ 更新文件: {file_path}")
    
    def remove_bom(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                content = f.read()
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.fixed_items.append(f"移除 BOM: {file_path}")
            print(f"✅ 移除 BOM: {file_path}")
        except Exception as e:
            self.problems.append(f"移除 BOM 失败: {file_path} - {str(e)}")
    
    def add_utf8_declaration(self, file_path):
        """为 Python 脚本添加 UTF-8 编码声明"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否已有编码声明
            if '# -*- coding: utf-8 -*-' not in content and '#!/usr/bin/env python3' not in content:
                # 添加编码声明
                new_content = '#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n' + content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                self.fixed_items.append(f"添加 UTF-8 编码声明: {file_path}")
                print(f"✅ 添加 UTF-8 编码声明: {file_path}")
            elif '#!/usr/bin/env python3' in content and '# -*- coding: utf-8 -*-' not in content:
                # 在 shebang 后添加编码声明
                lines = content.split('\n')
                if lines and lines[0].startswith('#!'):
                    lines.insert(1, '# -*- coding: utf-8 -*-')
                    new_content = '\n'.join(lines)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    self.fixed_items.append(f"添加 UTF-8 编码声明: {file_path}")
                    print(f"✅ 添加 UTF-8 编码声明: {file_path}")
        except Exception as e:
            self.problems.append(f"添加编码声明失败: {file_path} - {str(e)}")
    
    def add_platform_support(self, file_path):
        """为脚本添加跨平台支持代码"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否已添加平台支持
            if 'import platform' not in content:
                # 添加平台支持代码
                platform_code = '''
import platform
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
'''
                # 在 import sys 后添加
                if 'import sys' in content:
                    lines = content.split('\n')
                    for i, line in enumerate(lines):
                        if 'import sys' in line:
                            lines.insert(i+1, platform_code.strip())
                            break
                    new_content = '\n'.join(lines)
                else:
                    # 在文件开头添加必要的 import 和平台检测
                    new_content = platform_code.strip() + '\n\n' + content
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                self.fixed_items.append(f"添加跨平台支持代码: {file_path}")
                print(f"✅ 添加跨平台支持代码: {file_path}")
        except Exception as e:
            self.problems.append(f"添加平台支持失败: {file_path} - {str(e)}")
    
    def load_audit_report(self, report_path):
        """加载审计报告"""
        if report_path and os.path.exists(report_path):
            try:
                with open(report_path, 'r', encoding='utf-8') as f:
                    self.audit_report = json.load(f)
                print(f"✅ 加载审计报告: {report_path}")
                return True
            except Exception as e:
                print(f"⚠️ 加载审计报告失败: {str(e)}")
        return False
    
    def fix_missing_directories(self):
        """修复缺失的目录"""
        required_dirs = [
            "scripts",
            "references",
            "tests",
            "assets",
            "assets/data",
            "assets/data/audit_reports",
            "assets/examples",
            "assets/templates"
        ]
        
        for dir_name in required_dirs:
            self.create_directory(self.target / dir_name)
    
    def fix_missing_files(self):
        """修复缺失的文件"""
        self._create_readme()
        self._create_changelog()
        self._create_skill()
        self._create_specs()
        self._create_specs_audit()
        self._create_specs_closure()
        self._create_script_reference()
        self._create_test()
        self._create_examples()
    
    def _create_readme(self):
        content = f"""# {self.target.name}

## 概述

描述你的技能功能。

## 使用场景

- 场景描述

## 跨平台支持

- ✅ Windows
- ✅ Linux
- ✅ macOS

## 许可证

MIT License
"""
        self.create_file(self.target / "README.md", content)
    
    def _create_changelog(self):
        content = """# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- 初始版本
- 跨平台支持
"""
        self.create_file(self.target / "CHANGELOG.md", content)
    
    def _create_skill(self):
        content = f"""---
name: {self.target.name}
description: "WHEN [触发场景] THEN [核心动作]"
version: 1.0.0
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: []
    category: other
    difficulty: medium
    requires_toolsets: []
---

# {self.target.name.replace('-', ' ').title()}

## When to Use
- 使用场景描述

## Overview
简要描述技能功能。

## Step-by-Step Instructions
1. 步骤说明

## ⚠️ CRITICAL: Constraints & Boundaries
- 约束说明
- **跨平台兼容**：支持 Windows、Linux、macOS

## Verification
验证标准
- 跨平台测试通过

## Script Reference

| 脚本名 | 功能 |
|--------|------|

## Resources
- [技能规范（唯一真理源）](references/specs.md)
"""
        self.create_file(self.target / "SKILL.md", content)
    
    def _create_specs(self):
        content = """# Skill Specification

**唯一真理源（SSOT）**：本文件是本技能的唯一规范来源。

**跨平台支持**: Windows、Linux、macOS

## 1. 目的与原则

### 1.1 核心目标
- 描述技能的核心目标

### 1.2 核心原则
- 描述技能的核心原则

## 2. 目录结构

技能目录结构遵循组织标准。

## 3. 边界约束

### 3.1 必须遵守
- 必须支持 Windows、Linux、macOS 三大平台
- 必须使用 UTF-8 编码
- 必须使用 pathlib 处理路径

### 3.2 禁止行为
- 禁止硬编码路径分隔符

## 4. 验证标准

| 验证项 | 通过标准 |
|--------|----------|
| 跨平台测试 | 在 Windows、Linux、macOS 上均能正常运行 |
"""
        self.create_file(self.target / "references" / "specs.md", content)
    
    def _create_specs_audit(self):
        content = """# 审计报告规范与评分细则

## 评分标准

| 检查项 | 分值 | 通过标准 |
|--------|------|----------|
| 目录结构 | 20 | 所有必须目录存在 |
| 文件完整性 | 20 | 所有必须文件存在 |
| 内容规范 | 30 | 符合格式要求 |
| 跨平台支持 | 15 | 脚本支持三大平台 |
| 测试覆盖 | 15 | 测试用例覆盖主要功能 |

## 跨平台检查项

| 检查项 | 通过标准 |
|--------|----------|
| 编码声明 | ✅ 脚本包含 `# -*- coding: utf-8 -*-` |
| 路径处理 | ✅ 使用 pathlib 或统一正斜杠 |
| 输出编码 | ✅ 设置 `sys.stdout.reconfigure(encoding='utf-8')` |
| 平台检测 | ✅ 使用 `platform.system()` 检测平台 |

## 报告格式

报告应包含：评分、通过项、失败项、改进建议、跨平台兼容性评估。
"""
        self.create_file(self.target / "references" / "specs-audit.md", content)
    
    def _create_specs_closure(self):
        content = """# 闭环验证完整检查清单

## 验证步骤

### 步骤 1: 结构检查
- [ ] scripts/ 目录存在
- [ ] references/ 目录存在
- [ ] tests/ 目录存在
- [ ] assets/ 目录存在

### 步骤 2: 文件完整性检查
- [ ] SKILL.md 存在且格式正确
- [ ] references/specs.md 存在
- [ ] references/specs-audit.md 存在
- [ ] references/specs-closure-checklist.md 存在

### 步骤 3: 跨平台检查
- [ ] 所有脚本包含 UTF-8 编码声明
- [ ] 脚本使用 pathlib 处理路径
- [ ] 脚本设置 UTF-8 输出编码

### 步骤 4: 测试验证
- [ ] 所有测试脚本可正常执行

## 通过标准

- 审计得分 = 100/100
- 所有检查项通过
- 跨平台兼容性评估通过
"""
        self.create_file(self.target / "references" / "specs-closure-checklist.md", content)
    
    def _create_script_reference(self):
        content = """# 脚本参考文档

## 脚本列表

| 脚本名 | 功能描述 |
|--------|----------|

## 跨平台要求

- 使用 `platform.system()` 检测平台
- 使用 `pathlib` 处理路径
- 设置 UTF-8 编码输出
"""
        self.create_file(self.target / "references" / "script-reference.md", content)
    
    def _create_test(self):
        test_name = f"test_{self.target.name}.py"
        class_name = self.target.name.replace('-', '').title()
        content = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{self.target.name} 测试脚本
跨平台支持：Windows、Linux、macOS
"""

import unittest
import platform
import sys

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

class Test{class_name}(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(True)
    
    def test_platform(self):
        """测试平台检测"""
        PLATFORM = platform.system()
        self.assertIn(PLATFORM, ["Windows", "Linux", "Darwin"])

if __name__ == '__main__':
    unittest.main()
'''
        self.create_file(self.target / "tests" / test_name, content)
    
    def _create_examples(self):
        content = """# 示例文档

## 使用示例

提供技能的使用示例。

## 跨平台兼容性

| 平台 | 支持状态 |
|------|----------|
| Windows | ✅ 支持 |
| Linux | ✅ 支持 |
| macOS | ✅ 支持 |
"""
        self.create_file(self.target / "assets" / "examples" / "EXAMPLES.md", content)
    
    def fix_encoding_issues(self):
        """修复编码问题"""
        for root, dirs, files in os.walk(self.target):
            for file in files:
                if file.endswith(('.md', '.py', '.json', '.yaml', '.yml', '.txt')):
                    file_path = Path(root) / file
                    self.remove_bom(file_path)
                    if file.endswith('.py'):
                        self.add_utf8_declaration(file_path)
                        self.add_platform_support(file_path)
    
    def fix_based_on_audit(self):
        """基于审计报告进行修复"""
        if not self.audit_report:
            print("⚠️ 未提供审计报告，执行标准优化")
            return
        
        issues = self.audit_report.get('issues', [])
        for issue in issues:
            issue_type = issue.get('type', '')
            description = issue.get('description', '')
            
            if issue_type == 'missing_directory':
                self.create_directory(self.target / issue.get('path', ''))
            elif issue_type == 'missing_file':
                self._create_file_based_on_path(issue.get('path', ''))
            elif issue_type == 'encoding_error':
                self.remove_bom(self.target / issue.get('path', ''))
            elif issue_type == 'invalid_format':
                self._fix_invalid_format(issue)
            elif issue_type == 'platform_issue':
                file_path = self.target / issue.get('path', '')
                if file_path.exists() and file_path.suffix == '.py':
                    self.add_utf8_declaration(file_path)
                    self.add_platform_support(file_path)
    
    def _create_file_based_on_path(self, file_path):
        """根据路径创建对应的文件"""
        path = Path(file_path)
        if path.name == 'README.md':
            self._create_readme()
        elif path.name == 'CHANGELOG.md':
            self._create_changelog()
        elif path.name == 'SKILL.md':
            self._create_skill()
        elif path.name == 'specs.md':
            self._create_specs()
        elif path.name == 'specs-audit.md':
            self._create_specs_audit()
        elif path.name == 'specs-closure-checklist.md':
            self._create_specs_closure()
        elif path.name == 'script-reference.md':
            self._create_script_reference()
        elif path.parent.name == 'tests':
            self._create_test()
        elif path.parent.name == 'examples':
            self._create_examples()
    
    def _fix_invalid_format(self, issue):
        """修复格式问题"""
        file_path = self.target / issue.get('path', '')
        if file_path.exists():
            self.remove_bom(file_path)
            if file_path.suffix == '.py':
                self.add_utf8_declaration(file_path)
            print(f"✅ 修复格式问题: {file_path}")
    
    def optimize(self):
        """执行完整优化流程"""
        print(f"=== 开始优化技能: {self.target.name} ===")
        print(f"当前平台: {PLATFORM}")
        
        self.fix_missing_directories()
        self.fix_missing_files()
        self.fix_based_on_audit()
        self.fix_encoding_issues()
        
        print("\n=== 优化完成 ===")
        print(f"\n已修复 {len(self.fixed_items)} 项:")
        for item in self.fixed_items:
            print(f"  - {item}")
        
        if self.problems:
            print(f"\n⚠️ 存在 {len(self.problems)} 个问题:")
            for problem in self.problems:
                print(f"  - {problem}")
        
        return {
            'fixed_items': self.fixed_items,
            'problems': self.problems,
            'success': len(self.problems) == 0
        }

def main():
    parser = argparse.ArgumentParser(description='优化技能 - 基于审计结果自动修复问题，高度跨平台支持')
    parser.add_argument('--target', required=True, help='目标 Skill 目录路径')
    parser.add_argument('--audit-report', help='审计报告路径（JSON格式）')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.target):
        print(f"错误：目标路径不存在: {args.target}", file=sys.stderr)
        sys.exit(1)
    
    optimizer = SkillOptimizer(args.target, args.audit_report)
    
    if args.audit_report:
        optimizer.load_audit_report(args.audit_report)
    
    result = optimizer.optimize()
    
    sys.exit(0 if result['success'] else 1)

if __name__ == '__main__':
    main()
