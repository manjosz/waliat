#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Batch Skill Auditor（纯调度版）
扫描目录下所有 Skill，输出待审计列表供 LLM 使用
跨平台支持：Windows、Linux、macOS
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def scan_skills(skills_dir):
    """扫描目录，收集所有包含 SKILL.md 的 Skill 目录"""
    skills_dir = Path(skills_dir).resolve()

    if not skills_dir.exists():
        print(f"目录不存在: {skills_dir}")
        return 1

    skill_dirs = []
    for item in sorted(skills_dir.iterdir()):
        if item.is_dir() and (item / "SKILL.md").exists():
            skill_dirs.append(item)

    if not skill_dirs:
        print("未找到任何 Skill 目录")
        return 1

    # 输出扫描结果
    print(f"扫描时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"扫描目录: {skills_dir}")
    print(f"发现 Skill: {len(skill_dirs)} 个\n")

    for skill_dir in skill_dirs:
        print(f"  - {skill_dir.name}  ({skill_dir})")

    return 0


def main():
    parser = argparse.ArgumentParser(description="扫描目录下所有 Skill，输出待审计列表")
    parser.add_argument("--target", required=True, help="包含 Skill 的目录路径")
    args = parser.parse_args()

    exit_code = scan_skills(args.target)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
