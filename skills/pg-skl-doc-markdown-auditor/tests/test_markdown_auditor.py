#!/usr/bin/env python3
"""Markdown 审计器测试"""

import sys
from pathlib import Path

# 添加 scripts 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from audit_markdown import check_section_numbers


def test_check_section_numbers():
    """测试章节编号检查"""
    good_content = """## 1. 第一章
内容

## 2. 第二章
内容
"""
    ok, issues = check_section_numbers(good_content)
    assert ok is True
    assert len(issues) == 0

    bad_content = """## 1. 第一章
内容

## 3. 第三章
内容
"""
    ok, issues = check_section_numbers(bad_content)
    assert ok is False
    assert len(issues) > 0


if __name__ == "__main__":
    test_check_section_numbers()
    print("✅ 所有测试通过")
