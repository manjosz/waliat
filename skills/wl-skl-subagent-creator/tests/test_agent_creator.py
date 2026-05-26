#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wl-skl-agent-creator 功能测试
测试脚本可执行性和基本功能。
"""

import sys
import subprocess
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"


def run_script(script_name: str, args: list) -> tuple:
    """运行脚本并返回 (returncode, stdout, stderr)"""
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode, result.stdout, result.stderr


def test_skill_md_exists():
    """测试 SKILL.md 存在且格式正确"""
    skill_md = SCRIPTS_DIR.parent / "SKILL.md"
    assert skill_md.exists(), "SKILL.md not found"

    content = skill_md.read_text(encoding='utf-8')
    assert "WHEN" in content and "THEN" in content, "description missing WHEN...THEN format"
    assert "metadata:" in content, "metadata section missing"
    assert "version:" in content, "version missing"
    print("✅ SKILL.md format check passed")


def test_create_agent_help():
    """测试 create_agent.py --help"""
    returncode, stdout, stderr = run_script("create_agent.py", ["--help"])
    assert returncode == 0, f"create_agent.py --help failed: {stderr}"
    assert "name" in stdout, "--help missing 'name' argument"
    print("✅ create_agent.py --help passed")


def test_audit_agent_help():
    """测试 audit_agent.py --help"""
    returncode, stdout, stderr = run_script("audit_agent.py", ["--help"])
    assert returncode == 0, f"audit_agent.py --help failed: {stderr}"
    print("✅ audit_agent.py --help passed")


def test_fix_agent_help():
    """测试 fix_agent.py --help"""
    returncode, stdout, stderr = run_script("fix_agent.py", ["--help"])
    assert returncode == 0, f"fix_agent.py --help failed: {stderr}"
    print("✅ fix_agent.py --help passed")


def test_specs_md_exists():
    """测试 specs.md 存在且无编号重复"""
    specs_md = SCRIPTS_DIR.parent / "references" / "specs.md"
    assert specs_md.exists(), "specs.md not found"

    content = specs_md.read_text(encoding='utf-8')
    # 检查无重复编号
    import re
    sections = re.findall(r'^### (\d+\.\d+)', content, re.MULTILINE)
    seen = set()
    for s in sections:
        assert s not in seen, f"Duplicate section number: {s}"
        seen.add(s)
    print("✅ specs.md section numbering check passed")


def main():
    print("=" * 60)
    print("wl-skl-agent-creator Skill Tests")
    print("=" * 60)

    tests = [
        ("SKILL.md format", test_skill_md_exists),
        ("create_agent.py --help", test_create_agent_help),
        ("audit_agent.py --help", test_audit_agent_help),
        ("fix_agent.py --help", test_fix_agent_help),
        ("specs.md numbering", test_specs_md_exists),
    ]

    passed = 0
    failed = 0

    for name, test_fn in tests:
        try:
            test_fn()
            passed += 1
        except AssertionError as e:
            print(f"❌ {name}: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ {name}: unexpected error: {e}")
            failed += 1

    print(f"\n{'=' * 60}")
    print(f"Results: {passed} passed, {failed} failed")

    if failed > 0:
        sys.exit(1)
    else:
        print("✅ All tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
