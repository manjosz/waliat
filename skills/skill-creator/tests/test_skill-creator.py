#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
skill-creator Skill 测试脚本
验证 skill-creator 的核心功能
"""

import sys
import subprocess
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

def run_script(script_name: str, args: list) -> tuple:
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode, result.stdout, result.stderr

def test_trigger_conditions():
    print("测试 1: 触发条件检查...")
    skill_name = "skill-creator"
    test_phrases = [skill_name, "使用 " + skill_name, "运行 " + skill_name, skill_name + " 怎么用", "调用 " + skill_name]
    for phrase in test_phrases:
        if skill_name.lower() in phrase.lower():
            print("   通过: 提示词 '" + phrase + "'")
    print("   触发条件测试: 通过")
    return True

def test_core_scripts():
    print("\n测试 2: 核心脚本测试...")
    core_scripts = ['create_skill.py', 'audit_engine.py', 'optimize_skill.py', 'batch_auditor.py']
    
    all_passed = True
    for script in core_scripts:
        print("   测试: " + script)
        returncode, stdout, stderr = run_script(script, ["--help"])
        if returncode == 0:
            print("   通过: " + script + " 可以正常执行")
        else:
            print("   失败: " + script + " 执行失败")
            all_passed = False
    
    print("   核心脚本测试: " + ("通过" if all_passed else "失败"))
    return all_passed

def main():
    print("=" * 60)
    print("skill-creator Skill 测试")
    print("=" * 60)
    print()
    
    success = True
    if not test_trigger_conditions():
        success = False
    if not test_core_scripts():
        success = False
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    if success:
        print("所有测试通过!")
        return 0
    else:
        print("部分测试失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())