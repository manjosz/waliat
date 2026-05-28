#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目审计脚本
检查项目是否符合工程规范，生成违规报告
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

# 违规类型定义
VIOLATION_TYPES = {
    'P0': {
        'name': '严重',
        'description': '可能导致安全问题或构建失败',
        'color': '❌'
    },
    'P1': {
        'name': '高',
        'description': '违反核心规范，影响代码质量',
        'color': '🔴'
    },
    'P2': {
        'name': '中',
        'description': '建议改进，提升一致性',
        'color': '🟡'
    }
}

class ProjectAuditor:
    """项目审计器"""
    
    def __init__(self):
        self.violations = []
        self.files_scanned = 0
    
    def add_violation(self, path, category, message, priority='P2'):
        """添加违规记录"""
        self.violations.append({
            'path': str(path),
            'category': category,
            'message': message,
            'priority': priority
        })
    
    def check_encoding(self, file_path):
        """检查文件编码是否为 UTF-8 without BOM"""
        try:
            content = file_path.read_bytes()
            if content.startswith(b'\xef\xbb\xbf'):
                self.add_violation(file_path, '编码', '文件包含 BOM', 'P1')
            return True
        except Exception as e:
            self.add_violation(file_path, '读取', f'无法读取文件: {e}', 'P1')
            return False
    
    def check_python_shebang(self, file_path):
        """检查 Python 文件的 shebang"""
        if file_path.suffix != '.py':
            return
        
        try:
            content = file_path.read_text(encoding='utf-8')
            lines = content.splitlines()
            if lines:
                first_line = lines[0]
                if first_line.startswith('#!'):
                    if 'python' not in first_line.lower():
                        self.add_violation(file_path, '脚本规范', 'shebang 不是 Python', 'P1')
                else:
                    self.add_violation(file_path, '脚本规范', '缺少 shebang', 'P2')
        except Exception:
            pass
    
    def check_naming_convention(self, file_path):
        """检查文件命名规范"""
        filename = file_path.name
        
        # 检查是否包含大写字母（脚本文件）
        if file_path.suffix in ('.py', '.sh', '.bat'):
            if any(c.isupper() for c in filename):
                self.add_violation(file_path, '命名规范', '文件名包含大写字母', 'P2')
        
        # 检查连字符使用
        if '-' in filename and file_path.suffix == '.py':
            self.add_violation(file_path, '命名规范', 'Python 文件使用连字符，建议使用下划线', 'P2')
    
    def check_directory_structure(self, project_path):
        """检查目录结构"""
        required_dirs = ['agents', 'specs', 'skills', 'scripts']
        for dir_name in required_dirs:
            if not (project_path / dir_name).exists():
                self.add_violation(project_path / dir_name, '结构', f'缺少必需目录 {dir_name}', 'P1')
    
    def scan_project(self, project_path):
        """扫描整个项目"""
        project_path = Path(project_path).resolve()
        
        print(f"开始审计项目: {project_path}")
        print("=" * 60)
        
        # 检查目录结构
        self.check_directory_structure(project_path)
        
        # 扫描所有文件
        for file_path in project_path.rglob('*'):
            if file_path.is_file():
                self.files_scanned += 1
                self.check_encoding(file_path)
                self.check_python_shebang(file_path)
                self.check_naming_convention(file_path)
        
        print(f"\n扫描完成，共检查 {self.files_scanned} 个文件")
    
    def generate_report(self, output_path=None):
        """生成审计报告"""
        report = []
        report.append(f"# 项目审计报告")
        report.append(f"")
        report.append(f"**审计时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**扫描文件数**: {self.files_scanned}")
        report.append(f"**违规总数**: {len(self.violations)}")
        report.append(f"")
        report.append(f"## 违规统计")
        
        # 按优先级统计
        priority_counts = {'P0': 0, 'P1': 0, 'P2': 0}
        for v in self.violations:
            priority_counts[v['priority']] += 1
        
        report.append(f"| 优先级 | 数量 | 说明 |")
        report.append(f"|--------|------|------|")
        for p in ['P0', 'P1', 'P2']:
            report.append(f"| {p} ({VIOLATION_TYPES[p]['name']}) | {priority_counts[p]} | {VIOLATION_TYPES[p]['description']} |")
        
        # 详细违规列表
        if self.violations:
            report.append(f"")
            report.append(f"## 违规详情")
            
            for p in ['P0', 'P1', 'P2']:
                violations_by_priority = [v for v in self.violations if v['priority'] == p]
                if violations_by_priority:
                    report.append(f"")
                    report.append(f"### {p} - {VIOLATION_TYPES[p]['name']}优先级")
                    for v in violations_by_priority:
                        report.append(f"- {VIOLATION_TYPES[p]['color']} **{v['category']}**: `{v['path']}` - {v['message']}")
        
        # 总结
        report.append(f"")
        report.append(f"## 总结")
        if not self.violations:
            report.append(f"✅ 项目符合工程规范，未发现违规项")
        else:
            report.append(f"⚠️  发现 {len(self.violations)} 个违规项，建议按优先级依次修复")
        
        report_text = '\n'.join(report)
        
        # 输出报告
        print("\n" + "=" * 60)
        print("审计报告:")
        print(report_text)
        
        # 保存到文件
        if output_path:
            output_file = Path(output_path)
            output_file.write_text(report_text, encoding='utf-8')
            print(f"\n报告已保存到: {output_file}")
        
        return report_text

def main():
    parser = argparse.ArgumentParser(description="审计项目是否符合工程规范")
    parser.add_argument("--target", required=True, help="项目目录路径")
    parser.add_argument("--output", help="报告输出路径（可选）")
    
    args = parser.parse_args()
    
    auditor = ProjectAuditor()
    auditor.scan_project(args.target)
    auditor.generate_report(args.output)
    
    # 返回退出码
    exit_code = 0 if not auditor.violations else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()