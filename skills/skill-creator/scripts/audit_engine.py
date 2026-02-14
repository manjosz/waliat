#!/usr/bin/env python3
"""
SKILL 审计引擎 v3.0
用于自动化审计 SKILL 文件，确保其符合 CBS-Agent-Skill.md 标准
"""

import os
import re
import yaml
import sys
import shutil
from pathlib import Path
from datetime import datetime

class SkillAuditor:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path)
        self.skill_name = self.skill_path.name
        self.reports_dir = self.skill_path / "assets" / "data" / "audit_reports"
        self.audit_results = {
            "skill_name": self.skill_name,
            "audit_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "score": 100,
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "fixes_applied": []
        }

    def audit_skill(self):
        """执行完整的SKILL审计"""
        print(f"🔍 开始审计 SKILL: {self.skill_name}")
        
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        # 1. 检查目录结构
        self._check_directory_structure()
        
        # 2. 检查SKILL.md文件
        self._check_skill_md()
        
        # 3. 检查子目录合规性
        self._check_subdirectories()
        
        # 4. 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _check_directory_structure(self):
        """检查目录结构是否符合 CBS-Agent-Skill.md 标准"""
        allowed_dirs = {'scripts', 'references', 'assets'}
        
        # 检查根目录文件
        root_files = [f.name for f in self.skill_path.iterdir() if f.is_file()]
        if 'SKILL.md' not in root_files:
            self._fail("缺少 SKILL.md 文件", 20)
        else:
            self._pass("SKILL.md 文件存在")
        
        # 检查子目录
        subdirs = [d.name for d in self.skill_path.iterdir() if d.is_dir()]
        for d in subdirs:
            if d.startswith('.'):
                continue
            if d in allowed_dirs:
                self._pass(f"标准目录存在: {d}")
            else:
                self._warn(f"非标准目录 '{d}'，建议使用 scripts/, references/, assets/")

    def _check_skill_md(self):
        """检查SKILL.md文件内容是否符合 CBS-Agent-Skill.md 标准"""
        skill_md_path = self.skill_path / "SKILL.md"
        if not skill_md_path.exists():
            return

        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. Front Matter Check
        yaml_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL | re.MULTILINE)
        if yaml_match:
            try:
                fm = yaml.safe_load(yaml_match.group(1))
                
                # Check Name (kebab-case English)
                name = fm.get('name', '')
                if re.match(r'^[a-z0-9-]+$', name):
                    self._pass("Front Matter: name 符合 kebab-case 英文")
                else:
                    self._fail("Front Matter: name 必须是 kebab-case 英文", 10)
                
                # Check Description (WHEN...THEN format + Chinese)
                desc = fm.get('description', '')
                if "WHEN" in desc and "THEN" in desc:
                    if self._has_chinese(desc):
                        self._pass("Front Matter: description 使用 WHEN...THEN 格式且包含中文")
                    else:
                        self._fail("Front Matter: description 必须使用中文 (WHEN 场景 THEN 动作)", 15)
                else:
                    self._fail("Front Matter: description 必须使用 'WHEN...THEN' 格式", 10)
                    
            except yaml.YAMLError:
                self._fail("Front Matter: YAML 格式错误", 20)
        else:
            self._fail("缺少 YAML Front Matter", 20)

        # 2. H1 Title Check (Must be Chinese)
        h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()
            if self._has_chinese(title):
                self._pass(f"H1 标题使用中文: '{title}'")
            else:
                self._fail(f"H1 标题 '{title}' 必须使用中文", 15)
        else:
            self._fail("缺少 H1 标题", 10)

        # 3. Required Sections Check (CBS-Agent-Skill.md standard)
        required_sections = {
            'Overview': r'^##\s+Overview',
            'Capabilities|Workflow|Index|Topics': r'^##\s+(Capabilities|Workflow|Index|Topics)',
            'Constraints': r'^##\s+Constraints',
            'Resources': r'^##\s+Resources',
            'Verification': r'^##\s+Verification'
        }
        
        for section_name, pattern in required_sections.items():
            if re.search(pattern, content, re.MULTILINE):
                self._pass(f"Structure: 包含标准章节 '## {section_name}'")
            else:
                self._fail(f"Structure: 缺少标准章节 '## {section_name}'", 10)

        # 4. Overview Content Check (Must be Chinese)
        overview_match = re.search(r'^##\s+Overview\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if overview_match:
            overview_content = overview_match.group(1).strip()
            if overview_content and self._has_chinese(overview_content):
                self._pass("Overview 内容使用中文")
            else:
                self._fail("Overview 内容必须使用中文描述功能", 10)

        # 5. Forbidden Sections Check
        forbidden_sections = ['Motivation', 'Purpose', 'Goal', 'Background', '动机', '目的', '背景', '概览']
        for section in forbidden_sections:
            if re.search(rf'^##\s+.*{section}', content, re.IGNORECASE | re.MULTILINE):
                self._fail(f"Context Hygiene: 发现禁止的章节 '{section}' (请使用标准英文标题)", 10)

        # 6. Path Reference Check (relative paths only)
        abs_path_pattern = r'\b[A-Za-z]:\\|\/home\/|\/Users\/'
        if re.search(abs_path_pattern, content):
            self._warn("发现绝对路径引用，建议使用相对路径")
        else:
            self._pass("使用相对路径引用")

    def _check_subdirectories(self):
        """检查子目录内容"""
        # Check scripts/
        scripts_dir = self.skill_path / "scripts"
        if scripts_dir.exists():
            py_files = list(scripts_dir.glob("*.py"))
            if py_files:
                self._pass(f"scripts/ 包含 {len(py_files)} 个 Python 脚本")
            else:
                self._warn("scripts/ 目录为空，建议添加脚本或 README.md")
            
            readme = scripts_dir / "README.md"
            if readme.exists():
                self._pass("scripts/README.md 存在")
            else:
                self._warn("scripts/ 缺少 README.md")

        # Check references/
        refs_dir = self.skill_path / "references"
        if refs_dir.exists():
            md_files = list(refs_dir.glob("*.md"))
            if md_files:
                self._pass(f"references/ 包含 {len(md_files)} 个文档")

        # Check assets/
        assets_dir = self.skill_path / "assets"
        if assets_dir.exists():
            self._pass("assets/ 目录存在")

    def _generate_audit_report(self):
        """生成审计报告"""
        report_path = self.reports_dir / f"audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"# SKILL 审计报告: {self.skill_name}\n\n")
            f.write(f"**审计时间**: {self.audit_results['audit_date']}\n")
            f.write(f"**总分**: {self.audit_results['score']}/100\n\n")
            
            f.write("## ✅ 通过项\n\n")
            for item in self.audit_results['passed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ❌ 失败项\n\n")
            for item in self.audit_results['failed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ⚠️ 警告\n\n")
            for item in self.audit_results['warnings']:
                f.write(f"- {item}\n")
        
        print(f"\n📊 审计报告已保存: {report_path}")
        print(f"最终得分: {self.audit_results['score']}/100")

    def _pass(self, message):
        self.audit_results['passed_checks'].append(message)

    def _fail(self, message, deduction):
        self.audit_results['failed_checks'].append(message)
        self.audit_results['score'] -= deduction

    def _warn(self, message):
        self.audit_results['warnings'].append(message)

    def _has_chinese(self, text):
        return bool(re.search(r'[\u4e00-\u9fff]', text))


def main():
    import argparse
    parser = argparse.ArgumentParser(description="审计 SKILL 合规性")
    parser.add_argument("--target", required=True, help="SKILL 路径")
    args = parser.parse_args()
    
    auditor = SkillAuditor(args.target)
    results = auditor.audit_skill()
    
    sys.exit(0 if results['score'] >= 80 else 1)


if __name__ == "__main__":
    main()
