#!/usr/bin/env python3
"""
SKILL 审计引擎 (Compatible)
用于自动化审计 SKILL 文件，确保其符合 LNS 标准 (Context Hygiene & Anti-Hallucination)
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
            "score": 100,  # Start with 100, deduct for errors
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "fixes_applied": []
        }

    def audit_skill(self):
        """执行完整的SKILL审计"""
        print(f"🔍 开始审计 SKILL: {self.skill_name}")
        
        # 确保报告目录存在
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        # 1. 检查目录结构 (Directory Structure)
        self._check_directory_structure()
        
        # 2. 检查SKILL.md文件 (Content & Hygiene)
        self._check_skill_md()
        
        # 3. 检查子目录合规性 (Auxiliary Files)
        self._check_subdirectories()
        
        # 4. 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _check_directory_structure(self):
        """检查目录结构是否完整且无冗余"""
        allowed_dirs = {'scripts', 'references', 'assets'}
        required_files = {'SKILL.md'}
        
        # 检查根目录文件
        root_files = [f.name for f in self.skill_path.iterdir() if f.is_file()]
        if 'SKILL.md' not in root_files:
            self._fail("缺少 SKILL.md 文件", 20)
        
        if 'README.md' in root_files:
            self._fail("根目录存在 README.md (应合并至 SKILL.md)", 10)

        # 检查子目录
        subdirs = [d.name for d in self.skill_path.iterdir() if d.is_dir()]
        for d in subdirs:
            if d in allowed_dirs:
                # Standard directory: must be English (which they are in set)
                self._pass(f"标准目录存在: {d}")
            else:
                # Non-standard directory
                if not d.startswith('.'):
                    # Check if Chinese or kebab-case
                    if self._has_chinese(d):
                        self._pass(f"自定义目录包含中文: {d} (推荐)")
                    else:
                        self._warn(f"自定义目录 '{d}' 建议使用中文命名")

    def _check_skill_md(self):
        """检查SKILL.md文件内容"""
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
                # Check Name (Kebab-case OR Chinese)
                name = fm.get('name', '')
                if self._has_chinese(name):
                    self._pass("Front Matter: name 包含中文 (符合本地化规范)")
                elif re.match(r'^[a-z0-9-]+$', name):
                    self._pass("Front Matter: name 符合 kebab-case")
                else:
                    self._fail("Front Matter: name 必须是中文或 kebab-case (英文)", 10)
                
                # Check Description (WHEN...THEN + Chinese)
                desc = fm.get('description', '')
                if "WHEN" in desc and "THEN" in desc:
                    self._pass("Front Matter: description 使用 WHEN...THEN 格式")
                else:
                    self._fail("Front Matter: description 必须使用 'WHEN...THEN' 格式", 10)
                
                if self._has_chinese(desc):
                    self._pass("Front Matter: description 包含中文")
                else:
                    self._warn("Front Matter: description 建议包含中文")

            except yaml.YAMLError:
                self._fail("Front Matter: YAML 格式错误", 20)
        else:
            self._fail("缺少 YAML Front Matter", 20)

        # 2. H1 Title Check (Chinese)
        h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()
            if self._has_chinese(title):
                self._pass("H1 标题包含中文")
            else:
                self._fail(f"H1 标题 '{title}' 必须是中文", 10)
        else:
            self._fail("缺少 H1 标题", 10)

        # 3. Structural Header Check (Standard English Headers)
        # Standard requires strict English headers for structure
        required_headers = ['Overview', 'Verification']
        for header in required_headers:
            if re.search(rf'^##\s+{header}', content, re.MULTILINE):
                 self._pass(f"Structure: 包含标准标题 '## {header}'")
            else:
                 self._fail(f"Structure: 缺少标准标题 '## {header}'", 10)

        # 4. Context Hygiene Check (No Fluff)
        forbidden_sections = ['Motivation', 'Purpose', 'Goal', 'Problem Solved', 'Background', '动机', '目的', '背景', '痛点', '概览', '验证']
        for section in forbidden_sections:
            if re.search(rf'^##\s+.*{section}', content, re.IGNORECASE | re.MULTILINE):
                self._fail(f"Context Hygiene: 发现禁止的叙述性章节或非标中文标题 '{section}' (请使用 English Headers: Overview, Verification)", 10)
            else:
                self._pass(f"Context Hygiene: 无 '{section}' 章节")

        # 5. Pattern Check
        patterns = ['Workflow', 'Capabilities', 'Index', 'Topics', 'Constraints']
        has_pattern = any(re.search(rf'^##\s+{p}', content, re.MULTILINE) for p in patterns)
        if has_pattern:
            self._pass("Structure: 包含标准 Pattern 章节 (English Header)")
        else:
            self._fail("Structure: 未识别到标准 Pattern 标题 (Workflow/Capabilities/Index/Topics/Constraints)", 10)

        # 6. Numbered Header Check
        if re.search(r'##\s*\d+\.', content):
            self._fail("Structure: 发现带序号的 H2 标题 (如 ## 1. Overview)", 5)
        else:
            self._pass("Structure: H2 标题无序号")
            
        # 7. Verification Content Check
        if "common_scorecard.md" not in content and "CBS-" not in content:
             self._fail("Verification: 未引用 'common_scorecard.md' 或 'CBS-规范'", 10)
        else:
             self._pass("Verification: 引用了标准评分卡/规范")


    def _check_subdirectories(self):
        """检查子目录内容规范"""
        # scripts/ 必须有 README.md (User Guide)
        if (self.skill_path / 'scripts').exists():
            if not (self.skill_path / 'scripts' / 'README.md').exists():
                self._fail("scripts/ 目录缺少 README.md", 5)
            else:
                self._pass("scripts/README.md 存在")

    def _has_chinese(self, text):
        return bool(re.search(r'[\u4e00-\u9fff]', text))

    def _pass(self, msg):
        self.audit_results["passed_checks"].append(f"✅ {msg}")

    def _fail(self, msg, deduction):
        self.audit_results["failed_checks"].append(f"❌ {msg} (-{deduction})")
        self.audit_results["score"] = max(0, self.audit_results["score"] - deduction)

    def _warn(self, msg):
        self.audit_results["warnings"].append(f"⚠️ {msg}")

    def _generate_audit_report(self):
        """生成 Markdown 报告"""
        report_content = [
            f"# SKILL 审计报告: {self.skill_name}",
            f"",
            f"**审计日期**: {self.audit_results['audit_date']}",
            f"**总体得分**: {self.audit_results['score']}/100",
            f"**状态**: {'✅ 通过' if self.audit_results['score'] >= 80 else '❌ 未通过'}",
            f"",
            f"## 审计详情",
            f"",
            f"### 通过的检查项 ({len(self.audit_results['passed_checks'])})",
            "\n".join(self.audit_results['passed_checks']),
            f"",
            f"### 失败的检查项 ({len(self.audit_results['failed_checks'])})",
            "\n".join(self.audit_results['failed_checks']) if self.audit_results['failed_checks'] else "- 无",
            f"",
            f"### 警告 ({len(self.audit_results['warnings'])})",
            "\n".join(self.audit_results['warnings']) if self.audit_results['warnings'] else "- 无",
            f"",
            f"## 总结",
            f"基于 LNS 标准 (Context Hygiene & Anti-Hallucination)。",
            f"请重点修复 '失败的检查项' 中的问题。"
        ]
        
        report_path = self.reports_dir / f"audit_report_{self.skill_name}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(report_content))
        
        print(f"📄 审计报告已生成: {report_path}")
        print(f"\n📊 最终得分: {self.audit_results['score']}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python audit_engine.py <skill_path>")
        sys.exit(1)
    
    auditor = SkillAuditor(sys.argv[1])
    auditor.audit_skill()
