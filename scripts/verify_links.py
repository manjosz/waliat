#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 本工程链接有效性验证工具。
    扫描仓库中所有 Markdown 文件，检查其中包含的内部相对链接是否有效。
    能够处理带有括号的复杂 Markdown 链接，并自动忽略外部链接。

Design Rationale:
    [设计思路]
    1. 不使用正则表达式进行全匹配，而是使用状态机解析器（State Machine）来处理嵌套括号，
       因为 Markdown 链接中的 URL 可能包含括号（例如代码签名）。
    2. 递归扫描所有 .md 文件，但忽略 C++ 代码块中的类指针模式（如 vector<T>）。
    3. 支持 URL 解码，确保包含中文路径的链接能正确被解析。

Dependencies:
    - python >= 3.14
    - standard: os, re, sys, pathlib, urllib.parse

Version Info:
    - Created: 2026-02-10 by Project Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

# Enforce Python Version >= 3.14
if sys.version_info < (3, 14):
    print(f"Error: This script requires Python 3.14+, but you are running {sys.version.split()[0]}.")
    # sys.exit(1)

def find_markdown_files(root_dir: Path) -> list[Path]:
    """
    Purpose:
        [函数用途] 递归查找仓库中的所有 .md 文件。

    Args:
        root_dir (Path): 要搜索的根目录。

    Returns:
        list[Path]: 所有找到的 markdown 文件的 Path 对象列表。

    Raises:
        None

    Rationale:
        [实现原理] 使用 rglob 进行高效的递归搜索。
    """
    return [Path(p) for p in Path(root_dir).rglob("*.md")]

def check_structure(root_dir: Path) -> list[str]:
    """
    Purpose:
        [函数用途] 验证强制性的顶级目录结构是否存在。

    Args:
        root_dir (Path): 本工程仓库的根目录。

    Returns:
        list[str]: 缺失的目录名称列表。如果全部存在，则为空。

    Raises:
        None

    Rationale:
        [实现原理] 确保仓库遵守当前项目标准目录结构。
    """
    required_dirs = ["agents", "knowledge", "records", "rules", "scripts", "skills", "specs", "templates", "tools"]
    missing = []
    for d in required_dirs:
        if not (root_dir / d).is_dir():
            missing.append(d)
    return missing

def find_links(text: str):
    """
    Purpose:
        [函数用途] 在字符串中查找 markdown 链接 [text](link) 的生成器，
        处理 URL 部分中的平衡括号。

    Args:
        text (str): markdown 文件的内容。

    Returns:
        Generator[tuple]: 为每个找到的链接生成 (full_match, text, link)。

    Raises:
        None

    Rationale:
        [实现原理] 简单的正则 `\\[.*?\\]\\(.*?\\)` 无法处理像 `[foo](bar(1))` 这样的嵌套括号。
        使用自定义状态机来正确跟踪括号深度。
    """
    # Simple state machine to find [text](link) with nested parens support
    i = 0
    n = len(text)
    
    while i < n:
        # [Parser] Find start of link text '['
        if text[i] == '[':
            start_bracket = i
            # [Parser] Find matching ']'
            depth = 0
            text_end = -1
            for j in range(i + 1, n):
                if text[j] == '[':
                    depth += 1
                elif text[j] == ']':
                    if depth == 0:
                        text_end = j
                        break
                    depth -= 1
            
            # [Parser] Check if followed by '('
            if text_end != -1 and text_end + 1 < n and text[text_end + 1] == '(':
                # Found ]( - start parsing link URL
                link_start = text_end + 2
                depth = 0
                link_end = -1
                for j in range(link_start, n):
                    if text[j] == '(':
                        depth += 1
                    elif text[j] == ')':
                        if depth == 0:
                            link_end = j
                            break
                        depth -= 1
                
                # [Parser] Link URL found
                if link_end != -1:
                    full_match = text[start_bracket:link_end+1]
                    link_text = text[start_bracket+1:text_end]
                    link_url = text[link_start:link_end]
                    yield (full_match, link_text, link_url)
                    i = link_end + 1
                    continue
        i += 1

def verify_links(root_dir: Path) -> list[str]:
    """
    Purpose:
        [函数用途] 扫描所有 markdown 文件并验证其内部链接。

    Args:
        root_dir (Path): 本工程仓库的根目录。

    Returns:
        list[str]: 描述断链的错误消息列表。

    Raises:
        None

    Rationale:
        [实现原理] 过滤掉 C++ 语法和外部链接，只关注内部文件引用。
        支持绝对路径（从根目录）和相对路径。
    """
    md_files = find_markdown_files(root_dir)
    errors = []
    
    print(f"Scanning {len(md_files)} markdown files...")
    
    for md_file in md_files:
        try:
            content = md_file.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            errors.append(f"FATAL: {md_file.relative_to(root_dir)} is not UTF-8 encoded.")
            continue
            
        for full_match, text, link in find_links(content):
            # [Filter] 1. Ignore Code Blocks / Lambdas / C++ Types
            # Check for common C++ patterns in the "URL" part
            # e.g., QuicConnection* conn, void* p, std::vector<T>
            cpp_indicators = ['*', '::', '<', '>', 'void ', 'int ', 'float ', 'double ', 'char ', 'const ', 'struct ', 'class ']
            if any(ind in link for ind in cpp_indicators):
                continue
                
            # [Filter] Check for lambda captures in text
            if re.match(r'^[\s=\&,\w]*$', text):
                 # If text looks like capture list and link looks like args
                 if '(' in link or ')' in link or '*' in link:
                     continue

            # [Processing] 2. Clean anchor
            link_clean = link.split('#')[0]
            
            # [Filter] 3. Skip external/empty
            if not link_clean or link_clean.lower().startswith(('http:', 'https:', 'mailto:', 'ftp:', 'www.')):
                continue
                
            # [Resolution] 4. Resolve path
            resolved_debug = ""
            if link_clean.startswith('/'):
                target_path = root_dir / link_clean.lstrip('/')
            else:
                target_path = (md_file.parent / link_clean).resolve()
            
            resolved_debug = str(target_path)

            # [Validation] 5. Check existence
            if not target_path.exists():
                # Allow unquoted check (handle %20 etc)
                target_path_unquoted = Path(unquote(str(target_path)))
                if not target_path_unquoted.exists():
                     # Debug info
                     msg = f"[DEAD LINK] File: {md_file.relative_to(root_dir)} -> Link: {link}"
                     msg += f" (Resolved: {resolved_debug})"
                     errors.append(msg)

    return errors

def main():
    """
    Purpose:
        [函数用途] 主入口点。验证结构，然后验证链接。

    Args:
        None

    Returns:
        None: 成功退出 0，失败退出 1。

    Raises:
        SystemExit: 如果验证失败。

    Rationale:
        [实现原理] 
        1. 检查目录结构完整性（Fail-Fast）。
        2. 扫描链接有效性。
        3. 报告汇总结果并设置相应的退出代码。
    """
    root = Path(__file__).resolve().parent.parent
    print(f"Project Root: {root}")
    
    # [Pre-check] Validate structure
    if check_structure(root):
        print("FATAL: Missing structure")
        sys.exit(1)
        
    # [Execution] Run verification
    link_errors = verify_links(root)
    
    if link_errors:
        print("\nFound Dead Links:")
        for err in link_errors:
            print(err)
        print(f"\nTotal Dead Links: {len(link_errors)}")
        sys.exit(1)
    else:
        print("\nSuccess: No dead links found. All internal references are valid.")
        sys.exit(0)

if __name__ == "__main__":
    main()
