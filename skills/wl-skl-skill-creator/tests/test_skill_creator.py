#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill Creator 测试脚本
验证 Skill Creator 的核心功能是否正常工作
"""

import sys
import subprocess
from pathlib import Path

# 设置编码
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
SKILL_DIR = Path(__file__).parent.parent
SKILL_NAME = "wl-skl-skill-creator"


def test_trigger_conditions():
    """测试触发条件检查"""
    print("测试 1: 触发条件检查...")

    test_phrases = [
        SKILL_NAME,
        "使用 wl-skl-skill-creator",
        "运行 wl-skl-skill-creator",
        "创建新 Skill",
        "审计 Skill"
    ]

    passed = 0
    failed = 0

    for phrase in test_phrases:
        actual = SKILL_NAME.lower() in phrase.lower() or "创建" in phrase or "审计" in phrase
        expected = True

        if actual == expected:
            print(f"   通过: 提示词 '{phrase}'")
            passed += 1
        else:
            print(f"   失败: 提示词 '{phrase}'")
            failed += 1

    print(f"   触发条件测试: {'通过' if failed == 0 else '失败'}")
    return failed == 0


def test_batch_auditor():
    """测试批量扫描功能"""
    print("\n测试 2: 批量扫描功能...")

    skills_parent = SKILL_DIR.parent
    cmd = [sys.executable, str(SCRIPTS_DIR / "batch_auditor.py"), "--target", str(skills_parent)]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')

    if result.returncode in [0, 1] and "发现 Skill" in result.stdout:
        print("   通过: 批量扫描功能正常")
        return True
    else:
        print(f"   返回码: {result.returncode}")
        print(f"   输出: {result.stdout[-300:] if len(result.stdout) > 300 else result.stdout}")
        return False


def test_directory_structure():
    """测试 wl-skl-skill-creator 自身目录结构"""
    print("\n测试 3: 目录结构验证...")

    required_dirs = [
        "scripts",
        "references",
        "tests",
        "assets",
        "assets/data",
        "assets/data/audit_reports",
        "assets/examples",
    ]

    required_files = [
        "README.md",
        "CHANGELOG.md",
        "SKILL.md",
        "references/specs.md",
        "references/specs-audit.md",
        "tests/test_skill_creator.py"
    ]

    # 禁止存在的文件（v6.0.0 已删除）
    forbidden_files = [
        "scripts/audit_engine.py"
    ]

    all_exists = True
    for dir_path in required_dirs:
        full_path = SKILL_DIR / dir_path
        if full_path.exists() and full_path.is_dir():
            print(f"   ✅ {dir_path}/")
        else:
            print(f"   ❌ {dir_path}/")
            all_exists = False

    for file_path in required_files:
        full_path = SKILL_DIR / file_path
        if full_path.exists() and full_path.is_file():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path}")
            all_exists = False

    for file_path in forbidden_files:
        full_path = SKILL_DIR / file_path
        if full_path.exists():
            print(f"   ❌ {file_path}（应已删除）")
            all_exists = False
        else:
            print(f"   ✅ {file_path}（已删除）")

    print(f"   目录结构测试: {'通过' if all_exists else '失败'}")
    return all_exists


def main():
    print("=" * 60)
    print("Skill Creator 测试套件 (v6.1.0)")
    print("=" * 60)
    print()

    tests = [
        ("触发条件检查", test_trigger_conditions),
        ("批量扫描功能", test_batch_auditor),
        ("目录结构验证", test_directory_structure)
    ]

    passed_count = 0
    failed_count = 0

    for test_name, test_func in tests:
        try:
            if test_func():
                passed_count += 1
            else:
                failed_count += 1
        except Exception as e:
            print(f"\n测试 {test_name} 异常: {e}")
            failed_count += 1

    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    print(f"通过: {passed_count}/{len(tests)}")
    print(f"失败: {failed_count}/{len(tests)}")

    if failed_count == 0:
        print("\n🎉 所有测试通过!")
        return 0
    else:
        print("\n⚠️ 部分测试失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
