import os
import sys
import re
import argparse
import json
import shutil
from pathlib import Path
from datetime import datetime

# CBS-Agent Mandatory Sections
MANDATORY_SECTIONS = [
    r"^# Role: .+",
    r"^## Profile \(个人简介\)",
    r"^## Context \(背景\)",
    r"^## Trigger \(调用时机\)",        # Mandatory
    r"^## Goals \(核心目标\)",
    r"^## Constraints \(行为准则\)",
    r"^## Workflow \(工作流程\)",
    r"^## Output \(交付物\)",          # Mandatory
    r"^## Configuration \(配置要求\)",  # Mandatory
    r"^## Skills \(核心能力\)",
    r"^## Lifecycle & State \(生命周期与状态\)",
]

# Forbidden directories for Thin Agent Principle
FORBIDDEN_DIRS = ["scripts", "data", "src", "bin"]

def check_naming_convention(name):
    # Allow strict kebab-case
    if re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', name):
        return True
    # Allow Chinese and mixed case for legacy/localized agents (e.g. SoloPark-ProductManager or 中文Agent)
    if re.match(r'^[A-Za-z0-9\-\u4e00-\u9fff]+$', name):
        return True
    return False

def check_thin_agent(agent_path):
    issues = []
    for item in agent_path.iterdir():
        if item.is_dir() and item.name in FORBIDDEN_DIRS:
             issues.append({"level": "BLOCKER", "msg": f"Thin Agent Violation: Found forbidden directory '{item.name}'. Move code/data to Skills."})
    return issues

def check_sibling_memory(agent_path, content):
    issues = []
    
    # 1. Check for Memory Skill link in content
    # Look for links that point to ../skills/
    # Specifically check if SoloPark-AgentMemory is mentioned and linked correctly
    
    if "SoloPark-AgentMemory" not in content:
         issues.append({"level": "CRITICAL", "msg": "Memory Standard Violation: No reference to 'SoloPark-AgentMemory' found."})
    else:
        # Check if the link is relative and correct
        # Pattern: [SoloPark-AgentMemory](../skills/SoloPark-AgentMemory/...)
        memory_link_pattern = r"\[.*?SoloPark-AgentMemory.*?\]\((.*?)\)"
        match = re.search(memory_link_pattern, content)
        if match:
            link = match.group(1)
            if "skills/" not in link:
                 issues.append({"level": "CRITICAL", "msg": f"Memory Path Violation: Memory skill link '{link}' must contain 'skills/'."})
        else:
             # It might be mentioned but not linked?
             issues.append({"level": "CRITICAL", "msg": "Memory Standard Violation: 'SoloPark-AgentMemory' is mentioned but not properly linked."})

    return issues

def check_proactive_memory(content):
    issues = []
    
    # 1. Check Lifecycle Initialization for Memory Recall
    # Pattern: Must contain 'SoloPark-AgentMemory' AND ('recall' OR 'read' OR '读取' OR '记忆') inside Lifecycle section
    lifecycle_match = re.search(r"## Lifecycle & State \(生命周期与状态\)(.*?)##", content, re.DOTALL)
    if not lifecycle_match:
         lifecycle_match = re.search(r"## Lifecycle & State \(生命周期与状态\)(.*)", content, re.DOTALL)
    
    if lifecycle_match:
        sect_text = lifecycle_match.group(1)
        # Check if Initialization mentions memory
        init_part = re.search(r"Initialization.*?:(.*?)(?:- \*\*|\Z)", sect_text, re.DOTALL)
        if init_part:
            init_text = init_part.group(1).lower()
            if not ("solopark-agentmemory" in init_text or "memory" in init_text or "记忆" in init_text):
                 issues.append({"level": "ERROR", "msg": "Proactive Memory Violation: 'Initialization' phase must explicitly mention reading/recalling memory (e.g., '调用 SoloPark-AgentMemory 读取记忆')."})
        else:
             # Already handled by general lifecycle check, but be safe
             pass

    # 2. Check Workflow for Memory Recall Step
    # Use strict lookahead to avoid stopping at subsections (###)
    workflow_match = re.search(r"## Workflow \(工作流程\)(.*?)(\n## [^#]|$)", content, re.DOTALL)
    
    if workflow_match:
        wf_text = workflow_match.group(1).lower()
        if not ("memory" in wf_text or "recall" in wf_text or "记忆" in wf_text or "solopark-agentmemory" in wf_text):
             issues.append({"level": "ERROR", "msg": "Proactive Memory Violation: 'Workflow' must include a step for Memory Recall/Storage."})

    return issues

def audit_agent(agent_dir, report_dir):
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

    # 1. Directory Name Check
    if not check_naming_convention(agent_name):
        report["issues"].append({"level": "FATAL", "msg": f"Directory name '{agent_name}' is not compliant (Must be Kebab-case or contain Chinese/Alphanumeric)."})
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    # 2. File Existence Check
    main_file = agent_path / f"{agent_name}.md"
    if not main_file.exists():
        report["issues"].append({"level": "FATAL", "msg": f"Main definition file '{agent_name}.md' not found."})
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    # 3. Thin Agent Check
    thin_issues = check_thin_agent(agent_path)
    if thin_issues:
        report["issues"].extend(thin_issues)
        report["score"] -= 20 * len(thin_issues)

    # 4. Content Audit
    try:
        content = main_file.read_text(encoding='utf-8')
    except Exception as e:
        report["issues"].append({"level": "FATAL", "msg": f"Cannot read file: {e}"})
        report["score"] = 0
        report["status"] = "FAIL"
        return report

    lines = content.split('\n')
    found_sections = set()
    
    # Check sections
    for line in lines:
        line = line.strip()
        for pattern in MANDATORY_SECTIONS:
            if re.match(pattern, line):
                found_sections.add(pattern)

    # Validate Mandatory Sections
    for pattern in MANDATORY_SECTIONS:
        if pattern not in found_sections:
            report["issues"].append({"level": "BLOCKER", "msg": f"Missing mandatory section matching pattern: {pattern}"})
            report["score"] -= 10

    # 5. Memory & Sibling Check
    memory_issues = check_sibling_memory(agent_path, content)
    if memory_issues:
        report["issues"].extend(memory_issues)
        report["score"] -= 15 * len(memory_issues)

    # 5.1 Proactive Memory Check
    proactive_issues = check_proactive_memory(content)
    if proactive_issues:
        report["issues"].extend(proactive_issues)
        report["score"] -= 10 * len(proactive_issues)

    # 6. Lifecycle Content Check
    # Check Lifecycle & State content if section exists
    lifecycle_found = False
    for pattern in found_sections:
        if "Lifecycle & State" in pattern:
            lifecycle_found = True
            break
            
    if lifecycle_found:
        # Extract section content
        section_match = re.search(r"## Lifecycle & State \(生命周期与状态\)(.*?)##", content, re.DOTALL)
        if not section_match:
             section_match = re.search(r"## Lifecycle & State \(生命周期与状态\)(.*)", content, re.DOTALL)
        
        if section_match:
            sect_text = section_match.group(1)
            if "Initialization" not in sect_text and "on_init" not in sect_text:
                report["issues"].append({"level": "ERROR", "msg": "Lifecycle section missing 'Initialization' or 'on_init'."})
                report["score"] -= 5
            if "State Management" not in sect_text:
                report["issues"].append({"level": "ERROR", "msg": "Lifecycle section missing 'State Management'."})
                report["score"] -= 5
            if "Observability" not in sect_text:
                report["issues"].append({"level": "WARNING", "msg": "Lifecycle section missing 'Observability'."})
                report["score"] -= 2
        else:
             report["issues"].append({"level": "ERROR", "msg": "Could not parse Lifecycle section content."})
             report["score"] -= 5

    # Final Score Calc
    if report["score"] < 0:
        report["score"] = 0
    
    # Status Determination
    critical_levels = ['FATAL', 'BLOCKER', 'CRITICAL']
    if any(i['level'] in critical_levels for i in report['issues']):
        report["status"] = "FAIL"
    elif report["score"] < 80: # Stricter pass threshold
        report["status"] = "WARN"
    
    return report

def main():
    parser = argparse.ArgumentParser(description="Audit LNS Agents against CBS-Agent")
    parser.add_argument("agent_path", help="Path to the agent directory")
    parser.add_argument("--report-dir", default=".", help="Directory to save report")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    
    args = parser.parse_args()
    
    try:
        report = audit_agent(args.agent_path, args.report_dir)
    except Exception as e:
        print(json.dumps({"error": str(e), "status": "FAIL"}, ensure_ascii=False))
        sys.exit(1)
    
    # Determine LNS Root (scripts -> agent-creator -> skills -> wali-lns)
    lns_root = Path(__file__).resolve().parent.parent.parent.parent

    # Auto-Cleanup Legacy Reports
    legacy_path = lns_root / "assets" / "audit_reports"
    if legacy_path.exists():
        try:
            shutil.rmtree(legacy_path)
        except Exception as e:
            pass # Ignore errors during cleanup to avoid blocking the main task

    # Save Report
    if args.report_dir != ".":
        report_dir = Path(args.report_dir)
    else:
        # Standard Location
        report_dir = lns_root / "records" / "audit_reports"
    
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"审计报告_{report['agent']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    report_file.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Audit Complete for {report['agent']}")
        print(f"Score: {report['score']}")
        print(f"Status: {report['status']}")
        for issue in report['issues']:
            print(f"[{issue['level']}] {issue['msg']}")
        print(f"Report saved to: {report_file}")

    if report["status"] == "FAIL":
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
