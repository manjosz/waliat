#!/usr/bin/env python3
"""AGENTS.md 审计脚本"""

import argparse
import re
from pathlib import Path

def check_chapters(content: str):
    """检查必要章节是否存在"""
    required_chapters = [
        "核心身份与价值",
        "任务模式",
        "输出格式",
        "行为准则",
        "任务生命周期",
        "工程执行规范",
        "变更记录规范",
        "权限边界与风险管理",
        "异常与冲突处理",
        "Skill 使用规范",
        "Markdown 文档生成规范",
        "README.md 规范",
        "执行示例",
        "自检清单"
    ]

    missing = []
    for chapter in required_chapters:
        if chapter not in content:
            missing.append(chapter)

    return missing

def check_section_numbers(content: str):
    """检查章节编号是否连续"""
    issues = []
    pattern = r'^##\s*(\d+)\.'
    lines = content.split('\n')
    numbers = []
    for line in lines:
        match = re.match(pattern, line)
        if match:
            numbers.append(int(match.group(1)))

    if numbers:
        expected = list(range(1, len(numbers) + 1))
        if numbers != expected:
            issues.append(f"章节编号不连续: 期望 {expected}, 实际 {numbers}")

    return issues

def audit_agents(file_path: Path):
    """审计 AGENTS.md 文档"""
    result = {
        "file": str(file_path),
        "score": 0,
        "pass": False,
        "missing_chapters": [],
        "number_issues": [],
        "suggestions": []
    }

    try:
        content = file_path.read_text(encoding='utf-8')

        missing = check_chapters(content)
        result["missing_chapters"] = missing

        number_issues = check_section_numbers(content)
        result["number_issues"] = number_issues

        total = 100
        score = total
        if missing:
            score -= len(missing) * 5
        if number_issues:
            score -= len(number_issues) * 10

        result["score"] = max(0, score)
        result["pass"] = result["score"] >= 80

        if missing:
            result["suggestions"].append(f"请补充缺失章节: {', '.join(missing)}")
        if number_issues:
            result["suggestions"].append("请检查和修复章节编号")

    except Exception as e:
        result["suggestions"].append(f"读取文件失败: {e}")

    return result

def main():
    parser = argparse.ArgumentParser(description="审计 AGENTS.md 文档")
    parser.add_argument("--file", required=True, help="要审计的 AGENTS.md 文件路径")
    args = parser.parse_args()

    file_path = Path(args.file)
    result = audit_agents(file_path)

    print(f"\n=== AGENTS.md 审计报告 ===")
    print(f"文件: {result['file']}")
    print(f"得分: {result['score']}/100")
    print(f"状态: {'✅ 通过' if result['pass'] else '❌ 不通过'}")

    if result['missing_chapters']:
        print(f"\n缺失章节:")
        for chap in result['missing_chapters']:
            print(f"  - {chap}")

    if result['number_issues']:
        print(f"\n编号问题:")
        for issue in result['number_issues']:
            print(f"  - {issue}")

    if result['suggestions']:
        print(f"\n建议:")
        for sug in result['suggestions']:
            print(f"  - {sug}")

if __name__ == "__main__":
    main()
