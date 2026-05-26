#!/usr/bin/env python3
"""Markdown 文档审计脚本"""

import argparse
import re
from pathlib import Path


def check_section_numbers(content: str) -> tuple[bool, list[str]]:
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
    return len(issues) == 0, issues


def check_heading_hierarchy(content: str) -> tuple[bool, list[str]]:
    """检查标题层级是否正确"""
    issues = []
    pattern = r'^(#{2,4})\s+(\d+)?\.?\s*(.+)'
    lines = content.split('\n')
    prev_level = 0
    for line in lines:
        match = re.match(pattern, line)
        if match:
            level = len(match.group(1))
            if level > prev_level + 1 and prev_level > 0:
                issues.append(f"标题层级跳跃: 从 h{prev_level} 跳到 h{level}")
            prev_level = level
    return len(issues) == 0, issues


def audit_markdown(file_path: Path) -> dict:
    """审计 Markdown 文档"""
    result = {
        "file": str(file_path),
        "score": 0,
        "pass": False,
        "issues": [],
        "suggestions": []
    }

    try:
        content = file_path.read_text(encoding='utf-8')

        # 检查章节编号
        ok, issues = check_section_numbers(content)
        result["issues"].extend(issues)

        # 检查标题层级
        ok, issues = check_heading_hierarchy(content)
        result["issues"].extend(issues)

        # 计算得分
        total_checks = 2
        passed = total_checks - (len(result["issues"]) // 2)
        result["score"] = max(0, (passed / total_checks) * 100)
        result["pass"] = result["score"] >= 80

        if result["score"] < 100:
            result["suggestions"].append("运行 fix_section_numbers.py 修复章节编号")

    except Exception as e:
        result["issues"].append(f"无法读取文件: {e}")

    return result


def main():
    parser = argparse.ArgumentParser(description="审计 Markdown 文档")
    parser.add_argument("--file", required=True, help="要审计的 Markdown 文件路径")
    args = parser.parse_args()

    file_path = Path(args.file)
    result = audit_markdown(file_path)

    print(f"\n=== Markdown 审计报告 ===")
    print(f"文件: {result['file']}")
    print(f"得分: {result['score']:.0f}/100")
    print(f"状态: {'✅ 通过' if result['pass'] else '❌ 不通过'}")

    if result['issues']:
        print("\n发现的问题:")
        for issue in result['issues']:
            print(f"  - {issue}")

    if result['suggestions']:
        print("\n建议:")
        for suggestion in result['suggestions']:
            print(f"  - {suggestion}")


if __name__ == "__main__":
    main()
