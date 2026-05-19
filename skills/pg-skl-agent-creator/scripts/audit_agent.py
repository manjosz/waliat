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
from expert_analyzer import ExpertAnalyzer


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
    
    memory_skill_found = "pg-skl-memory-management" in content
    
    if not memory_skill_found:
        issues.append({
            "level": "CRITICAL", 
            "msg": "记忆管理违规: 未引用记忆管理 Skill。所有 Agent 必须使用 pg-skl-memory-management Skill 管理记忆。"
        })
    else:
        memory_link_pattern = r"\[.*?pg-skl-memory-management.*?\]\((.*?)\)"
        match = re.search(memory_link_pattern, content, re.IGNORECASE)
        if not match:
            issues.append({
                "level": "CRITICAL", 
                "msg": "记忆管理违规: 记忆管理 Skill 未正确链接。"
            })
    
    return issues


def check_code_blocks(content):
    issues = []
    
    code_block_pattern = r"```(\w+)?\s*\n[\s\S]*?```"
    matches = re.findall(code_block_pattern, content)
    
    if matches:
        issues.append({
            "level": "BLOCKER", 
            "msg": f"AGENTS.md 中禁止包含代码块，发现 {len(matches)} 个代码块。代码块应移除或移至其他文件。"
        })
    
    return issues


def check_links(agent_path, content):
    issues = []
    
    link_pattern = r"\[([^\]]+)\]\(([^)]+)\)"
    matches = re.findall(link_pattern, content)
    
    for link_text, link_url in matches:
        if link_url.startswith(('http://', 'https://', 'mailto:', '#')):
            continue
        
        full_path = agent_path / link_url
        if not full_path.exists():
            issues.append({
                "level": "BLOCKER", 
                "msg": f"无效链接: [{link_text}]({link_url}) - 目标文件不存在"
            })
    
    return issues


def check_memory_directory(agent_path):
    issues = []
    
    import subprocess
    
    memory_dir = agent_path / "memory"
    if not memory_dir.exists():
        issues.append({
            "level": "BLOCKER", 
            "msg": "记忆体目录缺失: memory/ 目录不存在，应创建 memory/ 目录用于存储 Agent 记忆"
        })
    else:
        memory_management_script = Path(__file__).resolve().parent.parent.parent / "pg-skl-memory-management" / "scripts" / "validate_memory.py"
        
        if memory_management_script.exists():
            try:
                result = subprocess.run(
                    [sys.executable, str(memory_management_script), 
                     "--path", str(memory_dir)],
                    capture_output=True,
                    text=True,
                    encoding='utf-8'
                )
                
                if result.returncode != 0:
                    error_output = result.stderr.strip() if result.stderr else result.stdout.strip()
                    if error_output:
                        for line in error_output.split('\n'):
                            if line.startswith("[WARN]"):
                                continue
                            if line.startswith("   - "):
                                issues.append({
                                    "level": "BLOCKER", 
                                    "msg": f"记忆体验证失败: {line[4:]}"
                                })
            except Exception as e:
                issues.append({
                    "level": "WARNING", 
                    "msg": f"调用 pg-skl-memory-management 验证失败: {str(e)}"
                })
        else:
            sub_dirs = ["long-term", "context", "short-term"]
            for sub_dir in sub_dirs:
                sub_path = memory_dir / sub_dir
                if not sub_path.exists():
                    issues.append({
                        "level": "BLOCKER", 
                        "msg": f"记忆体目录缺失: {sub_dir}/"
                    })
    
    return issues


def check_workflow_memory(content):
    issues = []
    
    workflow_match = re.search(r"## Workflow \(工作流程\)(.*?)(\n## [^#]|$)", content, re.DOTALL)
    
    if workflow_match:
        wf_text = workflow_match.group(1).lower()
        if not ("memory" in wf_text or "记忆" in wf_text or "pg-skl-memory-management" in wf_text):
            issues.append({
                "level": "ERROR", 
                "msg": "工作流违规: Workflow 必须包含记忆读取/存储步骤。"
            })

    return issues


def audit_agent(agent_dir, report_dir):
    if not ensure_config_loaded():
        raise RuntimeError("无法加载 CBS-Agent.md 配置")

    mandatory_sections = get_mandatory_sections()
    mandatory_patterns = [s for s in mandatory_sections]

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
    agt_file = agent_path / "AGENTS.md"
    
    if not main_file.exists() and not agt_file.exists():
        report["issues"].append({
            "level": "FATAL", 
            "msg": f"文件缺失: 主定义文件 '{agent_name}.md' 或 'AGENTS.md' 不存在。"
        })
        report["score"] = 0
        report["status"] = "FAIL"
        return report
    
    main_file = agt_file if agt_file.exists() else main_file

    mandatory_files = ["AGENTS.md", "README.md", "CHANGELOG.md"]
    missing_files = []
    for mf in mandatory_files:
        mf_path = agent_path / mf
        if not mf_path.exists():
            missing_files.append(mf)
    
    if missing_files:
        report["issues"].append({
            "level": "BLOCKER", 
            "msg": f"必需文件缺失: {', '.join(missing_files)}。AGENTS.md 包含 Agent 功能描述，README.md 包含使用说明，CHANGELOG.md 包含版本变更记录。"
        })
        report["score"] -= 15 * len(missing_files)

    for mf in mandatory_files:
        mf_path = agent_path / mf
        if mf_path.exists():
            content = mf_path.read_text(encoding='utf-8')
            if mf == "AGENTS.md":
                if not content.startswith("---"):
                    report["issues"].append({
                        "level": "ERROR", 
                        "msg": "AGENTS.md 缺少 YAML frontmatter，应以 '---' 开头"
                    })
                    report["score"] -= 5
                if "Profile" not in content:
                    report["issues"].append({
                        "level": "ERROR", 
                        "msg": "AGENTS.md 缺少必需章节 'Profile (个人简介)'"
                    })
                    report["score"] -= 5
                if re.search(r"^##\s*(Version History|版本历史)\s*$", content, re.MULTILINE):
                        report["issues"].append({
                            "level": "WARNING", 
                            "msg": "AGENTS.md 不应包含版本历史章节，版本变更应记录在 CHANGELOG.md 中"
                        })
                        report["score"] -= 5
            elif mf == "README.md":
                if "# " not in content[:100]:
                    report["issues"].append({
                        "level": "WARNING", 
                        "msg": "README.md 缺少标题"
                    })
                    report["score"] -= 3
            elif mf == "CHANGELOG.md":
                if "## [Unreleased]" not in content:
                    report["issues"].append({
                        "level": "WARNING", 
                        "msg": "CHANGELOG.md 缺少 '[Unreleased]' 章节"
                    })
                    report["score"] -= 3

    forbidden_files = ["README.txt", "HISTORY.md", "CHANGELOG.txt", "VERSION"]
    for ff in forbidden_files:
        ff_path = agent_path / ff
        if ff_path.exists():
            report["issues"].append({
                "level": "WARNING", 
                "msg": f"发现非标准文件 '{ff}'，应删除或归并到标准文件"
            })
            report["score"] -= 5

    old_main_file = agent_path / f"{agent_name}.md"
    agt_file = agent_path / "AGENTS.md"
    if old_main_file.exists() and agt_file.exists():
        report["issues"].append({
            "level": "WARNING", 
            "msg": f"发现重复主定义文件: '{agent_name}.md' 和 'AGENTS.md'。应将内容归并到 AGENTS.md，然后删除 '{agent_name}.md'"
        })
        report["score"] -= 10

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
        for i, section in enumerate(mandatory_sections):
            escaped_section = re.escape(section)
            if re.match(r'^##\s*' + escaped_section + r'\s*$', line):
                found_sections.add(i)

    for i, section in enumerate(mandatory_sections):
        if i not in found_sections:
            report["issues"].append({
                "level": "BLOCKER", 
                "msg": f"章节缺失: 缺少必要章节 '{section}'"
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

    code_block_issues = check_code_blocks(content)
    if code_block_issues:
        report["issues"].extend(code_block_issues)
        report["score"] -= 20 * len(code_block_issues)

    link_issues = check_links(agent_path, content)
    if link_issues:
        report["issues"].extend(link_issues)
        report["score"] -= 10 * len(link_issues)

    memory_dir_issues = check_memory_directory(agent_path)
    if memory_dir_issues:
        report["issues"].extend(memory_dir_issues)
        for issue in memory_dir_issues:
            if issue["level"] == "BLOCKER":
                report["score"] -= 15
            else:
                report["score"] -= 3

    if report["score"] < 0:
        report["score"] = 0
    
    critical_levels = ['FATAL', 'BLOCKER', 'CRITICAL']
    if any(i['level'] in critical_levels for i in report['issues']):
        report["status"] = "FAIL"
    elif report["score"] < 80:
        report["status"] = "WARN"
    
    analyzer = ExpertAnalyzer()
    expert_result = analyzer.analyze(agent_name, content)
    report["expert_analysis"] = expert_result
    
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
