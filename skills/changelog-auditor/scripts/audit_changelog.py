#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHANGELOG.md 审计脚本

基于 Keep a Changelog 规范审计 CHANGELOG.md 文件，生成审计报告
"""

import argparse
import re
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional


class ChangelogAuditor:
    """CHANGELOG.md 审计器"""
    
    # 变更类型的正确顺序
    CHANGE_TYPES = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]
    
    # 评分标准
    SCORING = {
        "file_attributes": 20,
        "title_declaration": 10,
        "version_format": 15,
        "date_format": 10,
        "change_types": 20,
        "entry_quality": 15,
        "no_violations": 10,
    }
    
    def __init__(self, changelog_path: str):
        self.path = Path(changelog_path)
        self.content = ""
        self.lines = []
        self.issues = []
        self.scores = {}
    
    def audit(self) -> Dict:
        """执行完整审计"""
        if not self._load_file():
            return self._generate_report()
        
        self._check_file_attributes()
        self._check_title_declaration()
        self._check_version_format()
        self._check_date_format()
        self._check_change_types()
        self._check_entry_quality()
        self._check_violations()
        
        return self._generate_report()
    
    def _load_file(self) -> bool:
        """加载文件内容"""
        if not self.path.exists():
            self.issues.append({
                "category": "file_attributes",
                "severity": "critical",
                "message": f"文件不存在: {self.path}",
                "suggestion": "请创建 CHANGELOG.md 文件"
            })
            return False
        
        try:
            self.content = self.path.read_text(encoding="utf-8")
            self.lines = self.content.split("\n")
        except UnicodeDecodeError:
            self.issues.append({
                "category": "file_attributes",
                "severity": "critical",
                "message": "文件编码不是 UTF-8",
                "suggestion": "请将文件转换为 UTF-8 编码"
            })
            return False
        
        return True
    
    def _check_file_attributes(self):
        """检查文件基本属性"""
        score = self.SCORING["file_attributes"]
        
        # 检查文件名
        if self.path.name != "CHANGELOG.md":
            self.issues.append({
                "category": "file_attributes",
                "severity": "major",
                "message": f"文件名应为 CHANGELOG.md，当前为 {self.path.name}",
                "suggestion": "重命名文件为 CHANGELOG.md"
            })
            score -= 5
        
        # 检查是否在根目录
        if self.path.parent.name and self.path.parent.name not in [".", ".."]:
            # 不在根目录
            pass  # 仅警告，不扣分
        
        self.scores["file_attributes"] = max(0, score)
    
    def _check_title_declaration(self):
        """检查标题和声明"""
        score = self.SCORING["title_declaration"]
        
        # 检查是否有 Changelog 标题
        if not re.search(r"^#\s+Changelog", self.content, re.MULTILINE | re.IGNORECASE):
            self.issues.append({
                "category": "title_declaration",
                "severity": "major",
                "message": "缺少 '# Changelog' 标题",
                "suggestion": "在文件开头添加 '# Changelog' 标题"
            })
            score -= 5
        
        # 检查是否有 Keep a Changelog 声明
        if "keepachangelog.com" not in self.content.lower():
            self.issues.append({
                "category": "title_declaration",
                "severity": "major",
                "message": "缺少 Keep a Changelog 声明",
                "suggestion": "添加声明: The format is based on [Keep a Changelog](https://keepachangelog.com/)"
            })
            score -= 5
        
        self.scores["title_declaration"] = max(0, score)
    
    def _check_version_format(self):
        """检查版本号格式"""
        score = self.SCORING["version_format"]
        
        # 查找所有版本号
        version_pattern = r"##\s*\[([^\]]+)\]"
        versions = re.findall(version_pattern, self.content)
        
        if not versions:
            self.issues.append({
                "category": "version_format",
                "severity": "critical",
                "message": "未找到任何版本号",
                "suggestion": "添加版本条目，格式: ## [X.Y.Z] - YYYY-MM-DD"
            })
            self.scores["version_format"] = 0
            return
        
        # 检查版本号格式
        semver_pattern = r"^(\d+\.\d+\.\d+(-[a-zA-Z0-9.]+)?|Unreleased)$"
        for version in versions:
            if not re.match(semver_pattern, version, re.IGNORECASE):
                self.issues.append({
                    "category": "version_format",
                    "severity": "major",
                    "message": f"版本号格式不正确: {version}",
                    "suggestion": "使用语义化版本号格式: X.Y.Z (如 1.0.0, 2.1.0-beta.1)"
                })
                score -= 3
        
        # 检查版本排序（最新版本应在最上方）
        valid_versions = [v for v in versions if v.lower() != "unreleased"]
        if len(valid_versions) > 1:
            # 简单检查：第一个非 Unreleased 版本应该是最新版本
            pass  # 复杂的版本比较暂时跳过
        
        self.scores["version_format"] = max(0, score)
    
    def _check_date_format(self):
        """检查日期格式"""
        score = self.SCORING["date_format"]
        
        # 查找所有日期
        date_pattern = r"##\s*\[[^\]]+\]\s*-\s*(\d{4}-\d{2}-\d{2})"
        dates = re.findall(date_pattern, self.content)
        
        if not dates:
            self.issues.append({
                "category": "date_format",
                "severity": "major",
                "message": "未找到任何日期",
                "suggestion": "为每个版本添加日期，格式: YYYY-MM-DD"
            })
            self.scores["date_format"] = 0
            return
        
        # 验证日期格式
        for date_str in dates:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                self.issues.append({
                    "category": "date_format",
                    "severity": "minor",
                    "message": f"日期格式不正确或无效: {date_str}",
                    "suggestion": "使用 ISO 8601 格式: YYYY-MM-DD"
                })
                score -= 2
        
        self.scores["date_format"] = max(0, score)
    
    def _check_change_types(self):
        """检查变更类型"""
        score = self.SCORING["change_types"]
        
        # 查找所有变更类型
        type_pattern = r"###\s*(Added|Changed|Deprecated|Removed|Fixed|Security)"
        found_types = re.findall(type_pattern, self.content, re.IGNORECASE)
        
        if not found_types:
            self.issues.append({
                "category": "change_types",
                "severity": "major",
                "message": "未找到任何变更类型",
                "suggestion": "使用标准变更类型: Added, Changed, Deprecated, Removed, Fixed, Security"
            })
            self.scores["change_types"] = 0
            return
        
        # 检查是否有非标准类型
        valid_types = set(t.lower() for t in self.CHANGE_TYPES)
        for t in found_types:
            if t.lower() not in valid_types:
                self.issues.append({
                    "category": "change_types",
                    "severity": "minor",
                    "message": f"非标准变更类型: {t}",
                    "suggestion": f"使用标准类型: {', '.join(self.CHANGE_TYPES)}"
                })
                score -= 2
        
        self.scores["change_types"] = max(0, score)
    
    def _check_entry_quality(self):
        """检查条目质量"""
        score = self.SCORING["entry_quality"]
        
        # 查找所有条目
        entry_pattern = r"^\s*-\s*(.+)$"
        entries = re.findall(entry_pattern, self.content, re.MULTILINE)
        
        if not entries:
            self.issues.append({
                "category": "entry_quality",
                "severity": "major",
                "message": "未找到任何变更条目",
                "suggestion": "在变更类型下添加条目，格式: - 描述内容"
            })
            self.scores["entry_quality"] = 0
            return
        
        # 检查条目质量
        for entry in entries:
            entry = entry.strip()
            
            # 检查是否为空
            if not entry:
                self.issues.append({
                    "category": "entry_quality",
                    "severity": "minor",
                    "message": "发现空条目",
                    "suggestion": "删除空条目或添加内容"
                })
                score -= 1
                continue
            
            # 检查是否太短
            if len(entry) < 10:
                self.issues.append({
                    "category": "entry_quality",
                    "severity": "minor",
                    "message": f"条目过于简短: {entry}",
                    "suggestion": "提供更具体的描述"
                })
                score -= 1
            
            # 检查是否有 Git commit 风格
            if re.match(r"^(feat|fix|docs|style|refactor|test|chore):", entry, re.IGNORECASE):
                self.issues.append({
                    "category": "entry_quality",
                    "severity": "major",
                    "message": f"条目使用了 Git commit 风格: {entry}",
                    "suggestion": "使用用户视角描述，如 'Added dark mode support' 而非 'feat: add dark mode'"
                })
                score -= 3
        
        self.scores["entry_quality"] = max(0, score)
    
    def _check_violations(self):
        """检查违规内容"""
        score = self.SCORING["no_violations"]
        
        # 检查是否包含代码块（技术细节）
        if re.search(r"```", self.content):
            self.issues.append({
                "category": "no_violations",
                "severity": "minor",
                "message": "发现代码块，CHANGELOG 不应包含技术细节",
                "suggestion": "将代码示例移至文档或 API 参考"
            })
            score -= 3
        
        # 检查是否包含 diff
        if re.search(r"^\+|^-", self.content, re.MULTILINE):
            # 可能是 diff，但也可能是列表项，需要更精确的检查
            pass
        
        # 检查是否包含内部工单号（排除 CVE 编号）
        # CVE 编号格式: CVE-YYYY-NNNNN
        internal_ticket_pattern = r"(?<!CVE-\d{4}-)(?<!CVE-)\b(JIRA-\d+|[A-Z]{2,}-\d+)\b"
        if re.search(internal_ticket_pattern, self.content):
            self.issues.append({
                "category": "no_violations",
                "severity": "minor",
                "message": "发现内部工单号引用",
                "suggestion": "使用公开的 Issue 链接替代内部工单号"
            })
            score -= 2
        
        self.scores["no_violations"] = max(0, score)
    
    def _generate_report(self) -> Dict:
        """生成审计报告"""
        total_score = sum(self.scores.values())
        
        return {
            "path": str(self.path),
            "total_score": total_score,
            "max_score": 100,
            "passed": total_score == 100,
            "scores": self.scores,
            "issues": self.issues,
            "summary": self._generate_summary()
        }
    
    def _generate_summary(self) -> str:
        """生成摘要"""
        total = sum(self.scores.values())
        
        if total == 100:
            return "✅ CHANGELOG.md 完全符合规范"
        elif total >= 80:
            return "⚠️ CHANGELOG.md 基本符合规范，有少量问题需要修复"
        elif total >= 60:
            return "⚠️ CHANGELOG.md 存在一些问题，建议修复"
        else:
            return "❌ CHANGELOG.md 不符合规范，需要重大修改"


def print_report(report: Dict, format: str = "text"):
    """打印审计报告"""
    if format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return
    
    # 文本格式
    print("\n" + "=" * 60)
    print("CHANGELOG.md 审计报告")
    print("=" * 60)
    
    print(f"\n文件: {report['path']}")
    print(f"总分: {report['total_score']}/100")
    print(f"状态: {report['summary']}")
    
    if report['scores']:
        print("\n各项得分:")
        for category, score in report['scores'].items():
            max_score = ChangelogAuditor.SCORING.get(category, 0)
            status = "✅" if score == max_score else "⚠️"
            print(f"  {status} {category}: {score}/{max_score}")
    
    if report['issues']:
        print("\n问题列表:")
        for i, issue in enumerate(report['issues'], 1):
            print(f"\n  [{i}] {issue['message']}")
            print(f"      严重程度: {issue['severity']}")
            print(f"      修复建议: {issue['suggestion']}")
    
    print("\n" + "=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="审计 CHANGELOG.md 文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python audit_changelog.py
  python audit_changelog.py --input /path/to/CHANGELOG.md
  python audit_changelog.py --format json
        """
    )
    parser.add_argument(
        "--input", "-i",
        default="CHANGELOG.md",
        help="输入文件路径 (默认: ./CHANGELOG.md)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json"],
        default="text",
        help="输出格式 (默认: text)"
    )
    
    args = parser.parse_args()
    
    auditor = ChangelogAuditor(args.input)
    report = auditor.audit()
    
    print_report(report, args.format)
    
    return 0 if report['passed'] else 1


if __name__ == "__main__":
    exit(main())
