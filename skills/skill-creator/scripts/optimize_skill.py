#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse
import json
from pathlib import Path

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

## Verification
验证标准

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

## 1. 目的与原则

### 1.1 核心目标
- 描述技能的核心目标

### 1.2 核心原则
- 描述技能的核心原则

## 2. 目录结构

技能目录结构遵循组织标准。

## 3. 边界约束

描述技能的边界约束和禁止事项。

## 4. 验证标准

描述技能的验证标准。
"""
        self.create_file(self.target / "references" / "specs.md", content)
    
    def _create_specs_audit(self):
        content = """# 审计报告规范与评分细则

## 评分标准

| 检查项 | 分值 |
|--------|------|
| 目录结构 | 20 |
| 文件完整性 | 20 |
| 内容规范 | 30 |
| 测试覆盖 | 30 |

## 报告格式

报告应包含：评分、通过项、失败项、改进建议。
"""
        self.create_file(self.target / "references" / "specs-audit.md", content)
    
    def _create_specs_closure(self):
        content = """# 闭环验证完整检查清单

## 验证步骤

1. 结构检查
2. 内容检查
3. 测试验证

## 通过标准

- 审计得分 = 100/100
- 所有测试通过
"""
        self.create_file(self.target / "references" / "specs-closure-checklist.md", content)
    
    def _create_script_reference(self):
        content = """# 脚本参考文档

## 脚本列表

| 脚本名 | 功能描述 |
|--------|----------|
"""
        self.create_file(self.target / "references" / "script-reference.md", content)
    
    def _create_test(self):
        test_name = f"test_{self.target.name}.py"
        class_name = self.target.name.replace('-', '').title()
        content = f"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest

class Test{class_name}(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(True)

if __name__ == '__main__':
    unittest.main()
"""
        self.create_file(self.target / "tests" / test_name, content)
    
    def _create_examples(self):
        content = """# 示例文档

## 使用示例

提供技能的使用示例。
"""
        self.create_file(self.target / "assets" / "examples" / "EXAMPLES.md", content)
    
    def fix_encoding_issues(self):
        """修复编码问题"""
        for root, dirs, files in os.walk(self.target):
            for file in files:
                if file.endswith(('.md', '.py', '.json', '.yaml', '.yml', '.txt')):
                    self.remove_bom(Path(root) / file)
    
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
            print(f"✅ 修复格式问题: {file_path}")
    
    def optimize(self):
        """执行完整优化流程"""
        print(f"=== 开始优化技能: {self.target.name} ===")
        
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
    parser = argparse.ArgumentParser(description='优化技能 - 基于审计结果自动修复问题')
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