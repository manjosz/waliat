#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 代码注释规范检查工具。
    该脚本用于强制执行 CBS-Python编程规范中定义的严格注释标准。
    它检查文件头和函数文档字符串中是否存在必须包含的章节。

Design Rationale:
    [设计思路]
    使用 Python 的 `ast` 模块可靠地解析代码结构，而不是使用正则表达式。
    这确保我们只检查实际的文档字符串，而忽略注释掉的代码。
    检查非常严格：缺少任何必需的章节都会导致检查失败。

Dependencies:
    - python >= 3.14
    - internal: specs/software-engineering/language/CBS-Python编程规范.md

Version Info:
    - Created: 2026-02-10 by Project Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet standards)
"""

import sys
import ast
import re
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

REQUIRED_FILE_SECTIONS = [
    "File Overview",
    "Design Rationale",
    "Dependencies",
    "Version Info"
]

REQUIRED_FUNC_SECTIONS = [
    "Purpose",
    "Args",
    "Returns",
    "Raises",
    "Rationale"
]

def check_docstring_sections(docstring: str, required_sections: list[str]) -> list[str]:
    """
    Purpose:
        [函数用途] 验证文档字符串是否包含所有必需的章节标题。

    Args:
        docstring (str): 原始文档字符串内容。
        required_sections (list[str]): 需要查找的章节标题列表。

    Returns:
        list[str]: 缺失的章节名称列表。

    Raises:
        None

    Rationale:
        [实现原理] 使用不区分大小写的子字符串搜索，以提高对格式微小差异的鲁棒性。
        虽然标准要求严格匹配，但我们允许标题格式有一定的灵活性（例如 "File Overview:" 或 "File Overview"），
        但必须包含该文本。
    """
    if not docstring:
        return required_sections[:]
    
    missing = []
    for sec in required_sections:
        # Check for "Section:" or "Section" pattern
        if not re.search(f"{re.escape(sec)}[:\\s]", docstring, re.IGNORECASE):
            missing.append(sec)
    return missing

class CommentVisitor(ast.NodeVisitor):
    """
    Purpose:
        [类用途] AST 访问器，用于遍历代码并验证文档字符串。

    Args:
        filename (str): 正在访问的文件名（用于日志记录）。

    Returns:
        N/A (Visitor 模式)

    Raises:
        None

    Rationale:
        [实现原理] 扩展 ast.NodeVisitor 以便轻松遍历 Module（文件级）、FunctionDef 和 AsyncFunctionDef 节点。
    """
    def __init__(self, filename: str):
        """
        Purpose:
            [函数用途] 初始化 Visitor。
        
        Args:
            filename (str): 文件名。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 存储文件名以用于错误报告。
        """
        self.filename = filename
        self.errors = []

    def visit_Module(self, node):
        """
        Purpose:
            [函数用途] 检查文件级文档字符串。
        
        Args:
            node: AST 节点。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 获取模块的 docstring 并验证其章节。
        """
        docstring = ast.get_docstring(node)
        if not docstring:
            self.errors.append(f"{self.filename}: Missing file-level docstring.")
        else:
            missing = check_docstring_sections(docstring, REQUIRED_FILE_SECTIONS)
            if missing:
                self.errors.append(f"{self.filename}: File docstring missing sections: {', '.join(missing)}")
        
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        """
        Purpose:
            [函数用途] 检查函数级文档字符串。
        
        Args:
            node: AST 节点。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 委托给 _check_function 处理。
        """
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        """
        Purpose:
            [函数用途] 检查异步函数级文档字符串。
        
        Args:
            node: AST 节点。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 委托给 _check_function 处理。
        """
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node):
        """
        Purpose:
            [函数用途] 检查单个函数的文档字符串。
        
        Args:
            node: AST 函数节点。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 提取 docstring 并验证所需章节。
        """
        # Skip private functions if needed, but spec says "Every function/method"
        # We will strictly enforce for all functions for now as per user request "Every function/method"
        # However, usually very short helpers might be exempt, but user said "Every".
        
        docstring = ast.get_docstring(node)
        func_name = node.name
        
        if not docstring:
            self.errors.append(f"{self.filename}: Function '{func_name}' missing docstring.")
            return

        missing = check_docstring_sections(docstring, REQUIRED_FUNC_SECTIONS)
        if missing:
            self.errors.append(f"{self.filename}: Function '{func_name}' docstring missing sections: {', '.join(missing)}")


def check_file(file_path: Path) -> list[str]:
    """
    Purpose:
        [函数用途] 解析并检查单个 Python 文件。

    Args:
        file_path (Path): .py 文件的路径。

    Returns:
        list[str]: 文件中发现的验证错误列表。

    Raises:
        Exception: 如果文件读取或解析失败。

    Rationale:
        [实现原理] 将 AST 解析包装在 try-except 块中，以优雅地处理语法错误。
    """
    try:
        content = file_path.read_text(encoding='utf-8')
        tree = ast.parse(content, filename=str(file_path))
        visitor = CommentVisitor(str(file_path.name))
        visitor.visit(tree)
        return visitor.errors
    except Exception as e:
        return [f"{file_path.name}: Failed to parse/read: {e}"]

def main():
    """
    Purpose:
        [函数用途] 注释验证器的主要入口点。

    Args:
        None (隐式使用 sys.argv)

    Returns:
        None (以代码 0 或 1 退出)

    Raises:
        SystemExit

    Rationale:
        [实现原理] 从根目录扫描整个存储库。
    """
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    print(f"Scanning for comment compliance in: {root_dir}")
    
    error_count = 0
    checked_count = 0
    
    # Directories to include in strict checking
    # We focus on scripts, rules/automation, and records/chat/tools as these are the "active" code areas mentioned.
    target_dirs = [
        root_dir / "scripts",
        root_dir / "rules" / "automation",
        root_dir / "records" / "chat" / "tools"
    ]

    for target in target_dirs:
        if not target.exists():
            continue
            
        for py_file in target.rglob("*.py"):
            if ".venv" in py_file.parts:
                continue
                
            checked_count += 1
            errors = check_file(py_file)
            if errors:
                print(f"\n[FAIL] {py_file.relative_to(root_dir)}")
                for err in errors:
                    print(f"  - {err}")
                error_count += 1

    print(f"\nScanned {checked_count} Python files.")
    if error_count > 0:
        print(f"Found issues in {error_count} files.")
        sys.exit(1)
    else:
        print("All files comply with CBS-Code-Comment-Standard! 📚")
        sys.exit(0)

if __name__ == "__main__":
    main()
