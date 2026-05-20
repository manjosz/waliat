#!/usr/bin/env python3
"""AGENTS.md 审计器测试"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from audit_agents import check_section_numbers, check_chapters

def test_section_numbers():
    """测试章节编号检查"""
    content = """## 1. 第一章
内容
## 2. 第二章
内容
"""
    issues = check_section_numbers(content)
    assert len(issues) == 0

    bad_content = """## 1. 第一章
## 3. 第三章
"""
    issues = check_section_numbers(bad_content)
    assert len(issues) > 0

def test_chapters():
    """测试章节检查"""
    content = "核心身份与价值 任务模式 输出格式"
    missing = check_chapters(content)
    assert "核心身份与价值" not in missing

if __name__ == "__main__":
    test_section_numbers()
    test_chapters()
    print("✅ 所有测试通过")
