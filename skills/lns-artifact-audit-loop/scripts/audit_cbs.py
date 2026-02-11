# -*- coding: utf-8 -*-
"""
File Overview:
    CBS 合规性检测脚本。
    用于自动检测目标 Markdown 文件是否包含 CBS 规范要求的强制性章节。

Design Rationale:
    依据 CBS-大模型产物审计 1.3 章节，缺失关键要素即为 0 分。
    本脚本提供快速的静态扫描能力，作为 Agent 审计的辅助工具。

Dependencies:
    - python >= 3.14
    - standard libs only

Version Info:
    - 1.0.0: Initial release.
"""

import sys
import re
from pathlib import Path

if sys.version_info < (3, 14):
    print("Warning: This script requires Python 3.14+, currently running " + sys.version)

def audit_file(file_path: str) -> dict:
    """
    Purpose:
        [函数用途] 审计指定文件的 CBS 合规性（强制要素检测）。

    Args:
        file_path (str): 目标文件绝对路径。

    Returns:
        dict: 审计结果字典。
            - score (int): 0 or 100 (preliminary).
            - missing_sections (list): 缺失的章节列表。
            - status (str): 'PASS' or 'FAIL'.
            - message (str): 审计结果描述（中文）。

    Raises:
        FileNotFoundError: 文件不存在时抛出。

    Rationale:
        [实现原理] 使用正则匹配 H2/H3 标题，比对强制列表。
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    content = path.read_text(encoding='utf-8')
    
    # 强制章节 (Mandatory Elements)
    # 依据 SKILL.md 1.3
    mandatory_patterns = [
        (r"0\.1\s+核心目的|0\.1\s+Purpose", "0.1 核心目的"),
        (r"0\.2\s+解决的核心问题|0\.2\s+Problem Solved", "0.2 解决的核心问题"),
        (r"0\.3\s+适用场景|0\.3\s+When to Use", "0.3 适用场景")
    ]

    missing = []
    for pattern, name in mandatory_patterns:
        if not re.search(pattern, content, re.IGNORECASE | re.MULTILINE):
            missing.append(name)

    if missing:
        return {
            "score": 0,
            "missing_sections": missing,
            "status": "FAIL",
            "message": "严重失败：缺失强制性章节 (Critical Failure: Missing mandatory sections)"
        }
    
    return {
        "score": 100, # 仅代表结构合规，内容需进一步人工或LLM评审
        "missing_sections": [],
        "status": "PASS",
        "message": "结构合规性检查通过 (Structure compliance check passed)"
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python audit_cbs.py <file_path>")
        sys.exit(1)
    
    target_file = sys.argv[1]
    try:
        result = audit_file(target_file)
        print(result)
        if result["status"] == "FAIL":
            sys.exit(1)
        sys.exit(0)
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)
