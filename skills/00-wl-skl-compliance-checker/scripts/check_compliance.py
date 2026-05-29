#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工程合规检查主脚本
检查项目是否符合工程规范，生成合规报告
跨平台支持：Windows、Linux、macOS
"""

import sys
import argparse
import re
from pathlib import Path
from datetime import datetime

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

class ComplianceChecker:
    """合规检查器"""
    
    def __init__(self):
        self.issues = {
            'errors': [],
            'warnings': [],
            'info': []
        }
        self.files_scanned = 0
    
    def add_issue(self, level, path, category, message):
        """添加检查项"""
        if level not in self.issues:
            level = 'info'
        self.issues[level].append({
            'path': str(path),
            'category': category,
            'message': message
        })
    
    def check_encoding(self, file_path):
        """检查文件编码"""
        try:
            content = file_path.read_bytes()
            if content.startswith(b'\xef\xbb\xbf'):
                self.add_issue('errors', file_path, '编码', '文件包含 BOM')
            return True
        except Exception as e:
            self.add_issue('errors', file_path, '读取', f'无法读取文件: {e}')
            return False
    
    def check_python_syntax(self, file_path):
        """检查 Python 文件语法"""
        if file_path.suffix != '.py':
            return
        
        try:
            content = file_path.read_text(encoding='utf-8')
            # 检查 shebang
            lines = content.splitlines()
            if lines and lines[0].startswith('#!'):
                if 'python' not in lines[0].lower():
                    self.add_issue('warnings', file_path, '脚本规范', 'shebang 不是 Python')
            else:
                self.add_issue('warnings', file_path, '脚本规范', '缺少 shebang')
            
            # 检查 UTF-8 声明
            has_utf8_decl = any('# -*- coding: utf-8 -*-' in line for line in lines[:5])
            if not has_utf8_decl:
                self.add_issue('info', file_path, '编码', '建议添加 UTF-8 编码声明')
            
            if "sys.version_info" not in content or "(3, 14)" not in content:
                self.add_issue('info', file_path, '脚本规范', '建议添加 Python >= 3.14 版本检查')

        except Exception:
            pass
    
    def check_naming(self, file_path):
        """检查文件命名"""
        filename = file_path.name
        reserved_names = {
            'AGENTS.md',
            'CHANGELOG.md',
            'EXAMPLES.md',
            'README.md',
            'REFERENCE.md',
            'SKILL.md',
            'SOUL.md',
        }
        
        # Python 文件检查
        if file_path.suffix == '.py':
            if any(c.isupper() for c in filename):
                self.add_issue('warnings', file_path, '命名规范', '文件名包含大写字母')
            if '-' in filename:
                self.add_issue('info', file_path, '命名规范', '建议使用下划线代替连字符')
        
        # 文档文件检查
        if file_path.suffix == '.md':
            if filename not in reserved_names and any(c.isupper() for c in filename):
                self.add_issue('info', file_path, '命名规范', '建议使用小写字母')
    
    def check_directory_structure(self, project_path):
        """检查目录结构"""
        expected_dirs = ['agents', 'knowledge', 'records', 'rules', 'scripts', 'skills', 'specs', 'templates', 'tools']
        for dir_name in expected_dirs:
            dir_path = project_path / dir_name
            if not dir_path.exists():
                self.add_issue('errors', dir_path, '结构', f'缺少必需目录')
            elif not dir_path.is_dir():
                self.add_issue('errors', dir_path, '结构', f'不是目录')
    
    def check_skill_structure(self, project_path):
        """检查 Skill 结构"""
        skills_dir = project_path / 'skills'
        if not skills_dir.exists():
            return
        
        for skill_dir in skills_dir.iterdir():
            if skill_dir.is_dir():
                skill_md = skill_dir / 'SKILL.md'
                if not skill_md.exists():
                    self.add_issue('errors', skill_md, 'Skill规范', '缺少 SKILL.md')
    
    def scan(self, project_path):
        """扫描项目"""
        project_path = Path(project_path).resolve()
        
        print(f"开始合规检查: {project_path}")
        print("=" * 60)
        
        # 检查目录结构
        self.check_directory_structure(project_path)
        self.check_skill_structure(project_path)
        
        # 扫描文件
        for file_path in project_path.rglob('*'):
            if file_path.is_file():
                if 'records' in file_path.parts or '.workbuddy' in file_path.parts:
                    continue
                self.files_scanned += 1
                self.check_encoding(file_path)
                self.check_python_syntax(file_path)
                self.check_naming(file_path)
        
        print(f"\n扫描完成，共检查 {self.files_scanned} 个文件")
    
    def generate_report(self, output_path=None):
        """生成合规报告"""
        report = []
        report.append(f"# 合规检查报告")
        report.append(f"")
        report.append(f"**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**扫描文件数**: {self.files_scanned}")
        report.append(f"**错误**: {len(self.issues['errors'])}")
        report.append(f"**警告**: {len(self.issues['warnings'])}")
        report.append(f"**提示**: {len(self.issues['info'])}")
        report.append(f"")
        
        # 错误列表
        if self.issues['errors']:
            report.append(f"## ❌ 错误")
            for issue in self.issues['errors']:
                report.append(f"- **{issue['category']}**: `{issue['path']}` - {issue['message']}")
        
        # 警告列表
        if self.issues['warnings']:
            report.append(f"")
            report.append(f"## ⚠️  警告")
            for issue in self.issues['warnings']:
                report.append(f"- **{issue['category']}**: `{issue['path']}` - {issue['message']}")
        
        # 提示列表
        if self.issues['info']:
            report.append(f"")
            report.append(f"## ℹ️  提示")
            for issue in self.issues['info']:
                report.append(f"- **{issue['category']}**: `{issue['path']}` - {issue['message']}")
        
        # 总结
        report.append(f"")
        report.append(f"## 总结")
        if not self.issues['errors'] and not self.issues['warnings']:
            report.append(f"✅ 项目完全符合工程规范")
        elif self.issues['errors']:
            report.append(f"❌ 发现 {len(self.issues['errors'])} 个错误，需要修复")
        else:
            report.append(f"⚠️  发现 {len(self.issues['warnings'])} 个警告，建议改进")
        
        report_text = '\n'.join(report)
        
        # 输出报告
        print("\n" + "=" * 60)
        print("合规报告:")
        print(report_text)
        
        # 保存到文件
        if output_path:
            output_file = Path(output_path)
            output_file.write_text(report_text, encoding='utf-8')
            print(f"\n报告已保存到: {output_file}")
        
        return report_text
    
    def has_errors(self):
        """是否有错误"""
        return len(self.issues['errors']) > 0

def main():
    parser = argparse.ArgumentParser(description="检查项目是否符合工程规范")
    parser.add_argument("--target", required=True, help="项目目录路径")
    parser.add_argument("--output", help="报告输出路径（可选）")
    
    args = parser.parse_args()
    
    checker = ComplianceChecker()
    checker.scan(args.target)
    checker.generate_report(args.output)
    
    # 返回退出码
    exit_code = 0 if not checker.has_errors() else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
