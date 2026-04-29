#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Auditor - LNS Agent 审计器
遵循 CBS-Agent.md 规范，通过 config_loader 动态加载配置
"""

import os
import sys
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
import re
import argparse
import json
import shutil
from pathlib import Path
from datetime import datetime

from config_loader import get_mandatory_sections, get_forbidden_dirs, get_naming_convention, ensure_config_loaded


def check_naming_convention(name):
    pattern = get_naming_convention()
    if re.match(pattern, name):
        return True
    return False


def check_thin_agent(agent_path):
    issues = []
    forbidden_dirs = get_forbidden_dirs()
    for item in agent_path.iterdir():
        if item.is_dir() and item.name in forbidden_dirs:
            issues.append({
                "level": "BLOCKER", 
                "msg": f"Thin Agent 违规: 发现禁止目录 '{item.name}'。Agent 目录禁止包含 scripts/、data/、memory/ 目录。"
            })
    return issues


def check_memory_skill(content):
    issues = []
    
    if "skl-agents-memory" not in content:
        issues.append({
            "level": "CRITICAL", 
            "msg": "记忆管理违规: 未引用 'skl-agents-memory' Skill。所有 Agent 必须使用此 Skill 管理记忆。"
        })
    else:
        memory_link_pattern = r"\[.*?skl-agents-memory.*?\]\((.*?)\)"
        match = re.search(memory_link_pattern, content, re.IGNORECASE)
        if not match:
            issues.append({
                "level": "CRITICAL", 
                "msg": "记忆管理违规: 'skl-agents-memory' 未正确链接。"
            })
    
    return issues


def check_workflow_memory(content):
    issues = []
    
    workflow_match = re.search(r"## Workflow \(工作流程\)(.*?)(\n## [^#]|$)", content, re.DOTALL)
    
    if workflow_match:
        wf_text = workflow_match.group(1).lower()
        if not ("memory" in wf_text or "记忆" in wf_text or "skl-agents-memory" in wf_text):
            issues.append({
                "level": "ERROR", 
                "msg": "工作流违规: Workflow 必须包含记忆读取/存储步骤。"
            })

    return issues


def audit_agent(agent_dir, report_dir):
    if not ensure_config_loaded():
        raise RuntimeError("无法加载 CBS-Agent.md 配置")

    mandatory_sections = get_mandatory_sections()
    mandatory_patterns = [re.escape(s) for s in mandatory_sections]

    agent_path = Path(agent_dir).resolve()
    agent_name = agent_path.name
    
    report = {
        "agent": agent_name,
        "path": str(agent_path),
        "timestamp": datetime.now().isoformat(),
        "score": 100,
        "issues": [],
        "status": "PASS"
    }

    if not check_naming_convention(agent_name):
        report["issues"].append({
            "level": "FATAL", 
            "msg": f"命名违规: 目录名 '{agent_name}' 不符合规范 (kebab-case 或中文)。"
        })
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    main_file = agent_path / f"{agent_name}.md"
    if not main_file.exists():
        report["issues"].append({
            "level": "FATAL", 
            "msg": f"文件缺失: 主定义文件 '{agent_name}.md' 不存在。"
        })
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    thin_issues = check_thin_agent(agent_path)
    if thin_issues:
        report["issues"].extend(thin_issues)
        report["score"] -= 20 * len(thin_issues)

    try:
        content = main_file.read_text(encoding='utf-8')
    except Exception as e:
        report["issues"].append({"level": "FATAL", "msg": f"无法读取文件: {e}"})
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    lines = content.split('\n')
    found_sections = set()
    
    for line in lines:
        line = line.strip()
        for i, pattern in enumerate(mandatory_patterns):
            if re.search(pattern, line):
                found_sections.add(i)

    for i, pattern in enumerate(mandatory_patterns):
        if i not in found_sections:
            report["issues"].append({
                "level": "BLOCKER", 
                "msg": f"章节缺失: 缺少必要章节 '{mandatory_sections[i]}'"
            })
            report["score"] -= 10

    memory_issues = check_memory_skill(content)
    if memory_issues:
        report["issues"].extend(memory_issues)
        report["score"] -= 15 * len(memory_issues)

    workflow_issues = check_workflow_memory(content)
    if workflow_issues:
        report["issues"].extend(workflow_issues)
        report["score"] -= 10 * len(workflow_issues)

    if report["score"] < 0:
        report["score"] = 0
    
    critical_levels = ['FATAL', 'BLOCKER', 'CRITICAL']
    if any(i['level'] in critical_levels for i in report['issues']):
        report["status"] = "FAIL"
    elif report["score"] < 80:
        report["status"] = "WARN"
    
    return report


def main():
    parser = argparse.ArgumentParser(description="审计 LNS Agent 是否符合 CBS-Agent 规范")
    parser.add_argument("agent_path", help="Agent 目录路径")
    parser.add_argument("--report-dir", default=".", help="报告保存目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON 到 stdout")
    
    args = parser.parse_args()
    
    try:
        report = audit_agent(args.agent_path, args.report_dir)
    except Exception as e:
        print(json.dumps({"error": str(e), "status": "FAIL"}, ensure_ascii=False))
        sys.exit(1)
    
    lns_root = Path(__file__).resolve().parent.parent.parent.parent

    legacy_path = lns_root / "assets" / "audit_reports"
    if legacy_path.exists():
        try:
            shutil.rmtree(legacy_path)
        except Exception:
            pass

    if args.report_dir != ".":
        report_dir = Path(args.report_dir)
    else:
        report_dir = lns_root / "records" / "audit_reports"
    
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"审计报告_{report['agent']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    report_file.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"审计完成: {report['agent']}")
        print(f"评分: {report['score']}")
        print(f"状态: {report['status']}")
        for issue in report['issues']:
            print(f"[{issue['level']}] {issue['msg']}")
        print(f"报告已保存: {report_file}")

    if report["status"] == "FAIL":
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
