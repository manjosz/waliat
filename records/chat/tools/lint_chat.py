# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 聊天记录格式校验工具。
    检查所有聊天会话目录的结构完整性和数据合规性。
    重点检查 manifest.json, index.jsonl, index.md 的存在性及其字段完整性。

Design Rationale:
    [设计思路]
    1. 采用 Fail-Fast 机制，收集所有错误一次性输出，便于批量修复。
    2. 严格检查路径引用，禁止使用 file:// 和绝对路径，确保可移植性。
    3. 验证 JSONL 每一行的格式，确保数据完整性。

Dependencies:
    - python >= 3.14
    - standard: json, re, pathlib

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import os
import json
import re
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

errors = []

def add_err(msg: str):
    """
    Purpose:
        [函数用途] 添加错误消息到全局错误列表。
    
    Args:
        msg (str): 错误描述。

    Returns:
        None

    Raises:
        None

    Rationale:
        [实现原理] 使用全局列表收集所有错误，而不是遇到错误立即退出。
        这允许用户一次性查看并修复所有问题。
    """
    errors.append(msg)

def check_relative_path(name: str, path_str: str, context: str):
    """
    Purpose:
        [函数用途] 验证路径是否为相对路径且安全（无 file://，无绝对路径）。
    
    Args:
        name (str): 会话名称或 ID，用于错误上下文。
        path_str (str): 需要检查的路径字符串。
        context (str): 路径来源说明（例如 "asset", "reference"）。
    
    Returns:
        None: 如果路径无效，会将错误添加到全局列表。

    Raises:
        None

    Rationale:
        [实现原理]
        1. 允许 HTTP/HTTPS URL。
        2. 禁止 file:// URI，因为它们通常指向特定机器的绝对路径。
        3. 禁止绝对路径 (Windows 盘符或 Linux 根路径)。
        4. 禁止路径遍历 (..) 以确保安全性和自包含性。
    """
    # [Check] 允许网络链接
    if re.match(r'^(?i)https?://', path_str):
        return
        
    # [Check] 禁止 file:// URI
    if re.match(r'^(?i)file://', path_str):
        add_err(f"{context} must not use file URI: {name}:{path_str}")
        return
    
    p = Path(path_str)
    # [Check] 禁止绝对路径
    if p.is_absolute():
         add_err(f"{context} path must be relative: {name}:{path_str}")
         return
         
    # [Check] 禁止路径遍历 (..)
    if '..' in path_str.split(os.sep) or '..' in path_str.split('/'):
         add_err(f"{context} path must not contain .. segments: {name}:{path_str}")

def main():
    """
    Purpose:
        [函数用途] 主 Lint 函数。遍历所有会话并验证结构。
    
    Args:
        None
    
    Returns:
        None
    
    Raises:
        SystemExit: 如果发现错误则以 1 退出，否则以 0 退出。

    Rationale:
        [实现原理]
        1. 遍历 YYYY-MM 目录下的所有会话。
        2. 验证目录名称格式。
        3. 检查关键文件 (index.md, index.jsonl, manifest.json) 的存在性。
        4. 深入验证 manifest.json 的字段完整性。
        5. 逐行验证 index.jsonl 的 JSON 格式和必需字段。
        6. 验证 index.md 中的 Markdown 链接是否为相对路径。
    """
    root = Path(__file__).resolve().parent.parent
    
    # [Traversal] 遍历月度目录
    for month_dir in root.iterdir():
        if month_dir.is_dir() and re.match(r'^\d{4}-\d{2}$', month_dir.name):
            # [Traversal] 遍历会话目录
            for sess_dir in month_dir.iterdir():
                if not sess_dir.is_dir():
                    continue
                    
                name = sess_dir.name
                # [Validation] 检查会话目录命名规范
                if not re.match(r'^\d{8}-\d{2,}-[a-z0-9-]+$', name):
                    add_err(f"bad session dir name: {name}")
                    
                index_md = sess_dir / "index.md"
                index_jsonl = sess_dir / "index.jsonl"
                manifest = sess_dir / "manifest.json"
                
                # [Validation] 检查必需文件是否存在
                if not index_md.exists(): add_err(f"missing index.md: {name}")
                if not index_jsonl.exists(): add_err(f"missing index.jsonl: {name}")
                if not manifest.exists(): 
                    add_err(f"missing manifest.json: {name}")
                else:
                    try:
                        # [Validation] 检查 manifest.json 内容
                        mf = json.loads(manifest.read_text(encoding='utf-8'))
                        if not mf.get("id"): add_err(f"missing id in manifest: {name}")
                        if not mf.get("topic"): add_err(f"missing topic in manifest: {name}")
                        if not mf.get("timezone"): add_err(f"missing timezone in manifest: {name}")
                        if not mf.get("participants"): add_err(f"missing participants in manifest: {name}")
                        
                        # [Validation] 检查 assets 路径
                        for a in mf.get("assets", []):
                            check_relative_path(name, str(a), "asset")
                    except Exception:
                        add_err(f"invalid manifest json: {name}")
                        
                # [Validation] 检查 index.jsonl 内容
                if index_jsonl.exists():
                    try:
                        lines = index_jsonl.read_text(encoding='utf-8').splitlines()
                        for i, ln in enumerate(lines, 1):
                            if not ln.strip(): continue
                            try:
                                obj = json.loads(ln)
                                # [Check] 必需字段
                                if not obj.get("message_id"): add_err(f"missing message_id: {name}#{i}")
                                if not obj.get("session_id"): add_err(f"missing session_id: {name}#{i}")
                                if not obj.get("timestamp"): add_err(f"missing timestamp: {name}#{i}")
                                if not obj.get("role"): add_err(f"missing role: {name}#{i}")
                                if not obj.get("content"): add_err(f"missing content: {name}#{i}")
                                
                                # [Check] 引用路径
                                for r in obj.get("references", []):
                                    check_relative_path(name, str(r.get("uri", "")), f"reference {i}")
                            except json.JSONDecodeError:
                                add_err(f"invalid json syntax: {name}#{i}")
                    except Exception:
                        pass

                # [Validation] 检查 index.md 内容
                if index_md.exists():
                    try:
                        md_lines = index_md.read_text(encoding='utf-8').splitlines()
                        for j, ln in enumerate(md_lines, 1):
                            # [Regex] 匹配 Markdown 链接 [text](url) 或 ![alt](url)
                            matches = re.findall(r'!\[[^\]]*\]\(([^)]+)\)|\[[^\]]*\]\(([^)]+)\)', ln)
                            for m in matches:
                                url = m[0] or m[1]
                                if not url or not url.strip(): continue
                                # [Check] 链接路径
                                check_relative_path(name, url, f"markdown link {j}")
                    except Exception:
                        pass

    # [Result] 报告错误并退出
    if errors:
        for e in errors:
            print(e)
        print(f"errors: {len(errors)}")
        sys.exit(1)
    else:
        print("lint ok")

if __name__ == '__main__':
    main()
