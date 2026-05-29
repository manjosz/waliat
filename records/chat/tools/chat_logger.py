# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] waliat-codex 聊天记录管理核心工具。
    提供初始化会话、记录消息、添加附件、关闭会话等全生命周期管理功能。
    确保所有聊天记录符合 SSOT 结构标准（manifest.json, index.jsonl, index.md）。

Design Rationale:
    [设计思路]
    1. 结构化存储：每个会话一个独立目录，包含元数据、原始数据和可读文档。
    2. 并发安全：使用文件锁机制（.lock）防止多进程写入冲突。
    3. 数据冗余：同时写入 jsonl（机器读）和 md（人读）以及 daily log（汇总）。
    4. 隐私保护：内置敏感信息（API Key）自动脱敏功能。

Dependencies:
    - python >= 3.14
    - standard: json, datetime, shutil, re, argparse, time, pathlib

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet comment standards)
"""
import sys
import os
import json
import datetime
import shutil
import re
import argparse
import time
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def get_chat_root() -> Path:
    """
    Purpose:
        [函数用途] 获取聊天记录的根目录路径。
    
    Args:
        None
    
    Returns:
        Path: records/chat 目录的绝对路径。

    Raises:
        None

    Rationale:
        [实现原理] 假设当前脚本位于 records/chat/tools 目录下，
        向上回溯两级即可得到 records/chat 根目录。
    """
    # [Path Calculation] 获取当前脚本所在目录
    # resolve() 用于获取绝对路径并解析符号链接
    return Path(__file__).resolve().parent.parent

def ensure_month_dir(dt: datetime.datetime) -> Path:
    """
    Purpose:
        [函数用途] 确保指定日期的 YYYY-MM 月度目录存在。
    
    Args:
        dt (datetime.datetime): 需要检查的日期对象。
    
    Returns:
        Path: 月度目录的路径对象。

    Raises:
        None

    Rationale:
        [实现原理] 按月归档是 LNS 的标准目录结构，避免单个目录下文件过多。
        使用 exist_ok=True 避免目录已存在时抛出异常。
    """
    root = get_chat_root()
    # [Format] 格式化为 YYYY-MM
    month = dt.strftime("%Y-%m")
    path = root / month
    # [Filesystem] 创建目录（如果不存在）
    path.mkdir(parents=True, exist_ok=True)
    return path

def new_day_json(dt: datetime.datetime) -> Path:
    """
    Purpose:
        [函数用途] 获取或创建指定日期的每日日志文件 (daily jsonl)。
    
    Args:
        dt (datetime.datetime): 日期对象。
    
    Returns:
        Path: 指向 daily_YYYY-MM-DD.jsonl 的路径对象。

    Raises:
        None

    Rationale:
        [实现原理] 每日日志用于汇总当天的所有会话记录，便于按时间维度的回顾和统计。
        如果文件不存在，则创建一个空文件。
    """
    month_dir = ensure_month_dir(dt)
    day = dt.strftime("%Y-%m-%d")
    jl = month_dir / f"daily_{day}.jsonl"
    
    # [Initialization] 如果文件不存在则创建
    if not jl.exists():
        jl.touch()
    return jl

def start_chat_session(id: str, topic: str, dt: datetime.datetime = None) -> Path:
    """
    Purpose:
        [函数用途] 初始化一个新的聊天会话目录，并生成标准文件。
    
    Args:
        id (str): 会话 ID (例如 20260211-01)。
        topic (str): 简短的会话主题描述。
        dt (datetime, optional): 开始时间。默认为当前时间。
    
    Returns:
        Path: 新创建的会话目录路径。

    Raises:
        None

    Rationale:
        [实现原理]
        1. 立即创建 index.md, index.jsonl 和 manifest.json，确保会话从一开始就是有效的 (SSOT)。
        2. 目录命名规范为 YYYYMMDD-ID-Topic，便于排序和查找。
    """
    # [Default Value] 如果未提供时间，使用当前时间
    if dt is None:
        dt = datetime.datetime.now()
        
    month_dir = ensure_month_dir(dt)
    date_str = dt.strftime('%Y%m%d')
    
    # [Naming Convention] 构造目录名称
    # 如果 ID 已经包含日期前缀，则不再重复添加
    if str(id).startswith(date_str):
        dir_name = f"{id}-{topic}"
    else:
        dir_name = f"{date_str}-{id}-{topic}"
        
    sess_dir = month_dir / dir_name
    # [Filesystem] 创建会话目录
    sess_dir.mkdir(parents=True, exist_ok=True)
    
    # [File Paths] 定义标准文件路径
    index_md = sess_dir / "index.md"
    index_jsonl = sess_dir / "index.jsonl"
    manifest = sess_dir / "manifest.json"
    
    # [Initialization] 创建 index.md (如果不存在)
    if not index_md.exists():
        content = f"""---
name: session-{id}
description: Chat Session Record for {topic}
id: {id}
date: {dt.strftime("%Y-%m-%d")}
timezone: UTC+8
participants: ["user","assistant"]
topic: {topic}
tags: []
summary: ""
confidentiality: internal
retention: standard-2y
---
# 目录
"""
        index_md.write_text(content, encoding='utf-8')
        
    # [Initialization] 创建 index.jsonl (如果不存在)
    if not index_jsonl.exists():
        index_jsonl.touch()
        
    # [Initialization] 创建 manifest.json (如果不存在)
    if not manifest.exists():
        day_jl = new_day_json(dt)
        obj = {
            "id": id,
            "topic": topic,
            "started_at": dt.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
            "ended_at": None,
            "timezone": "UTC+8",
            "participants": ["user", "assistant"],
            "confidentiality": "internal",
            "retention": "standard-2y",
            "assets": [],
            "day_file": {"jsonl": day_jl.name}
        }
        # 使用 ensure_ascii=False 保证中文正常显示
        manifest.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')
        
    return sess_dir

def get_next_message_id(index_jsonl_path: Path) -> str:
    """
    Purpose:
        [函数用途] 基于现有记录数量生成下一个消息 ID (m1, m2, ...)。
    
    Args:
        index_jsonl_path (Path): index.jsonl 文件路径。
    
    Returns:
        str: 下一个消息 ID 字符串。

    Raises:
        None

    Rationale:
        [实现原理] 通过计算文件行数来确定 ID，简单且足以保证单会话内的唯一性。
    """
    if not index_jsonl_path.exists():
        return "m1"
    try:
        # [Counting] 读取并计算行数
        lines = index_jsonl_path.read_text(encoding='utf-8').splitlines()
        count = len(lines)
        return f"m{count + 1}"
    except:
        # [Fallback] 如果读取失败，回退到 m1
        return "m1"

def detect_tags(content: str) -> list[str]:
    """
    Purpose:
        [函数用途] 基于内容关键词自动检测标签。
    
    Args:
        content (str): 消息内容。
    
    Returns:
        list[str]: 检测到的标签列表。

    Raises:
        None

    Rationale:
        [实现原理] 使用简单的正则匹配关键词。这是一种轻量级的自动分类辅助，
        不追求 100% 准确，但能减少人工打标的工作量。
    """
    tags = []
    # [Keyword Matching] 匹配常见技术栈和业务关键词
    if re.search(r'(?i)cmake', content): tags.append("cmake")
    if re.search(r'(?i)msvc', content): tags.append("msvc")
    if re.search(r'(?i)clang', content): tags.append("clang")
    if re.search(r'建议|proposal', content): tags.append("proposal")
    if re.search(r'结论|decision', content): tags.append("decision")
    if re.search(r'TODO|待办', content): tags.append("todo")
    if re.search(r'风险|risk', content): tags.append("risk")
    return tags

def redact(content: str) -> str:
    """
    Purpose:
        [函数用途] 对内容中的敏感信息进行脱敏处理。
    
    Args:
        content (str): 原始内容。
    
    Returns:
        str: 净化后的内容。

    Raises:
        None

    Rationale:
        [实现原理] 使用正则匹配长字符串（可能是 Key）和明确的 API Key 模式。
        这是防止敏感信息泄露到 Git 或共享存储的基本防御层。
    """
    # [Pattern] 匹配连续 20 个以上的字母数字下划线，可能是 Token/Secret
    c = re.sub(r'([A-Za-z0-9_]{20,})', '[REDACTED:SECRET]', content)
    # [Pattern] 匹配显式的 APIKey 赋值
    c = re.sub(r'(?i)apikey\s*[:=]\s*\S+', '[REDACTED:APIKEY]', c)
    return c

def get_relative_path(base_dir: Path, target_path: str) -> str:
    """
    Purpose:
        [函数用途] 计算从 base_dir 到 target_path 的相对路径。
    
    Args:
        base_dir (Path): 基准目录。
        target_path (str): 目标路径字符串（可能包含 file:// 前缀）。
    
    Returns:
        str: 使用正斜杠的相对路径字符串。

    Raises:
        None

    Rationale:
        [实现原理] 
        1. 清理 file:// 前缀。
        2. 使用 pathlib 的 relative_to 方法计算相对路径。
        3. 强制使用正斜杠 (/) 以保证跨平台一致性（Windows/Linux）。
    """
    try:
        # [Sanitization] 处理 file:// 前缀
        t = str(target_path)
        if t.lower().startswith('file://'):
            t = t[7:]
        
        target = Path(t).resolve()
        base = Path(base_dir).resolve()
        
        try:
            # [Calculation] 尝试计算相对路径
            rel = target.relative_to(base)
            return str(rel).replace('\\', '/')
        except ValueError:
            # [Fallback] 如果不在同一驱动器或无法计算相对路径，返回文件名
            # 这种策略在 PowerShell 脚本中也有体现，主要用于保证路径简洁
            return target.name
    except Exception:
        # [Error Handling] 发生任何错误时，保守地返回原始名称
        return Path(target_path).name

def normalize_references(sess_dir: Path, refs: list[dict]) -> list[dict]:
    """
    Purpose:
        [函数用途] 标准化引用列表中的文件路径为相对于会话目录的路径。
    
    Args:
        sess_dir (Path): 会话目录。
        refs (list[dict]): 原始引用对象列表。
    
    Returns:
        list[dict]: 标准化后的引用列表。

    Raises:
        None

    Rationale:
        [实现原理] 确保所有 file 类型的引用都使用相对路径，
        这是实现“可移植会话记录”的关键，使得目录移动后链接依然有效。
    """
    # refs is list of dicts
    out = []
    for r in refs:
        u = str(r.get('uri', ''))
        # [Validation] 跳过 HTTP/HTTPS 链接
        if re.match(r'^(?i)https?://', u):
            out.append(r)
        else:
            # [Normalization] 移除 file:// 前缀
            if re.match(r'^(?i)file://', u):
                u = re.sub(r'^(?i)file://', '', u)
            
            # [Check] 如果是绝对路径，转换为相对路径
            p = Path(u)
            if p.is_absolute():
                rel = get_relative_path(sess_dir, u)
                r['uri'] = rel
            out.append(r)
    return out

def acquire_lock(dir_path: Path) -> Path:
    """
    Purpose:
        [函数用途] 获取目录的简单文件锁。
    
    Args:
        dir_path (Path): 需要锁定的目录。
    
    Returns:
        Path: 锁文件路径。

    Raises:
        None

    Rationale:
        [实现原理] 使用自旋锁 (Spin-lock) 机制防止多进程并发写入导致的数据竞争。
        最大等待 5 秒 (50 * 0.1s)，超时后强制获取（虽然可能不安全，但避免死锁）。
    """
    lock = Path(dir_path) / ".lock"
    wait = 0
    # [Wait Loop] 自旋等待
    while lock.exists() and wait < 50:
        time.sleep(0.1)
        wait += 1
    # [Acquire] 创建锁文件
    lock.touch()
    return lock

def release_lock(lock_path: Path):
    """
    Purpose:
        [函数用途] 释放文件锁。
    
    Args:
        lock_path (Path): 锁文件路径。
    
    Returns:
        None

    Raises:
        None

    Rationale:
        [实现原理] 简单地删除锁文件。
    """
    if lock_path.exists():
        lock_path.unlink()

def add_chat_message(sess_dir: Path, role: str, content: str, extra_tags=None, references=None, model=None, write_daily=True) -> str:
    """
    Purpose:
        [函数用途] 向聊天会话添加一条新消息。
    
    Args:
        sess_dir (Path): 会话目录。
        role (str): 角色，"user" 或 "assistant"。
        content (str): 消息内容。
        extra_tags (list, optional): 额外的标签列表。
        references (list, optional): 引用列表。
        model (str, optional): 模型名称（仅 assistant 需要）。
        write_daily (bool): 是否同时写入每日日志。默认为 True。
    
    Returns:
        str: 分配的消息 ID (例如 m1, m2)。
    
    Raises:
        Exception: 如果会话未初始化（缺少 index.jsonl 或 manifest.json）。

    Rationale:
        [实现原理]
        1. 获取文件锁，保证并发安全。
        2. 自动生成消息 ID、时间戳，并进行脱敏和标签检测。
        3. 同时写入 index.jsonl (结构化数据) 和 index.md (可读文档)。
        4. 可选写入 daily log，用于全局汇总。
    """
    sess_dir = Path(sess_dir)
    index_md = sess_dir / "index.md"
    index_jsonl = sess_dir / "index.jsonl"
    manifest = sess_dir / "manifest.json"
    
    # [Validation] 确保会话已初始化
    if not index_jsonl.exists() or not manifest.exists():
        raise Exception("Session not initialized.")
        
    # [Concurrency] 获取文件锁
    lock = acquire_lock(sess_dir)
    try:
        # [Preparation] 读取 manifest，生成 ID 和时间戳
        mf = json.loads(manifest.read_text(encoding='utf-8'))
        msg_id = get_next_message_id(index_jsonl)
        ts = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
        
        # [Processing] 标签检测与合并
        tags = detect_tags(content)
        if extra_tags:
            tags.extend(extra_tags)
        tags = list(set(tags))
        
        # [Processing] 内容脱敏与引用标准化
        safe = redact(content)
        norm_refs = normalize_references(sess_dir, references or [])
        
        obj = {
            "message_id": msg_id,
            "session_id": mf.get("id"),
            "timestamp": ts,
            "role": role,
            "content": safe,
            "tags": tags,
            "references": norm_refs,
            "tools_used": [],
            "model": model
        }
        
        # [Storage] 追加写入 index.jsonl
        with open(index_jsonl, 'a', encoding='utf-8') as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            
        # [Storage] 追加写入 index.md
        with open(index_md, 'a', encoding='utf-8') as f:
            f.write(f"## {msg_id}\n{ts} [{role}]\n{safe}\n\n")
            
        # [Storage] 写入每日日志 (如果配置)
        if write_daily and mf.get("day_file") and mf["day_file"].get("jsonl"):
            day_jl_path = sess_dir.parent / mf["day_file"]["jsonl"]
            if day_jl_path.exists(): # Should exist but check safety
                with open(day_jl_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    
    finally:
        # [Concurrency] 释放文件锁
        release_lock(lock)
        
    return msg_id

def close_chat_session(sess_dir: Path):
    """
    Purpose:
        [函数用途] 标记会话为已结束。
    
    Args:
        sess_dir (Path): 会话目录。

    Returns:
        None

    Raises:
        None

    Rationale:
        [实现原理] 更新 manifest.json 中的 ended_at 字段。
        这对于计算会话保留期 (Retention) 至关重要。
    """
    sess_dir = Path(sess_dir)
    manifest = sess_dir / "manifest.json"
    # [Update] 读取并更新结束时间
    mf = json.loads(manifest.read_text(encoding='utf-8'))
    mf['ended_at'] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
    manifest.write_text(json.dumps(mf, indent=2, ensure_ascii=False), encoding='utf-8')

def add_session_asset(sess_dir: Path, source_path_or_url: str, message_id=None, dest_name=None):
    """
    Purpose:
        [函数用途] 向会话添加附件（文件或 URL）。
    
    Args:
        sess_dir (Path): 会话目录。
        source_path_or_url (str): 源文件路径或 URL。
        message_id (str, optional): 关联的消息 ID，用于文件名前缀。
        dest_name (str, optional): 指定目标文件名。
    
    Returns:
        None

    Raises:
        Exception: 如果 manifest 丢失或尝试注册 file:// URI。

    Rationale:
        [实现原理]
        1. 如果是 URL，直接添加到 assets 列表。
        2. 如果是文件，将其复制到会话目录，并更新 manifest。
        3. 支持使用 message_id 作为前缀，明确附件的归属。
    """
    sess_dir = Path(sess_dir)
    manifest = sess_dir / "manifest.json"
    if not manifest.exists():
        raise Exception("Session manifest not found.")
        
    mf = json.loads(manifest.read_text(encoding='utf-8'))
    if "assets" not in mf:
        mf["assets"] = []
        
    p = str(source_path_or_url)
    # [Logic] 处理 URL 资源
    if re.match(r'^(?i)https?://', p):
        mf["assets"].append(p)
    else:
        # [Validation] 禁止使用 file:// URI 作为附件源（应使用本地路径）
        if re.match(r'^(?i)file://', p):
            raise Exception("Do not register file:// URIs for assets.")
            
        # [Naming] 确定目标文件名
        leaf = dest_name if dest_name else Path(p).name
        if message_id:
            leaf = f"{message_id}_{leaf}"
            
        dest = sess_dir / leaf
        # [Action] 复制文件（如果目标不存在）
        if not dest.exists():
            shutil.copy2(p, dest)
            
        # [Update] 记录到 manifest
        mf["assets"].append(leaf)
        
    manifest.write_text(json.dumps(mf, indent=2, ensure_ascii=False), encoding='utf-8')

def add_message_with_assets(sess_dir: Path, role: str, content: str, asset_paths_or_urls=None, references=None, extra_tags=None, model=None, write_daily=True, link_assets=True):
    """
    Purpose:
        [函数用途] 包装函数，用于添加消息并自动处理附件和引用。
    
    Args:
        sess_dir (Path): 会话目录。
        role (str): 角色。
        content (str): 内容。
        asset_paths_or_urls (list): 附件路径列表。
        references (list): 引用列表。
        extra_tags (list): 标签列表。
        model (str): 模型名称。
        write_daily (bool): 是否写入每日日志。
        link_assets (bool): 是否将附件自动链接到消息引用中。默认为 True。
    
    Returns:
        None

    Raises:
        None

    Rationale:
        [实现原理]
        1. 预先计算 message_id，以便正确命名前缀附件。
        2. 依次调用 add_session_asset 处理附件。
        3. 自动构建引用列表，指向刚添加的附件。
        4. 最后调用 add_chat_message 提交消息。
    """
    sess_dir = Path(sess_dir)
    index_jsonl = sess_dir / "index.jsonl"
    # [Preparation] 预计算 ID
    msg_id = get_next_message_id(index_jsonl)
    
    final_refs = references or []
    
    if asset_paths_or_urls:
        for a in asset_paths_or_urls:
            # [Action] 添加附件
            add_session_asset(sess_dir, a, message_id=msg_id)
            if link_assets:
                # [Logic] 构建引用
                if not re.match(r'^(?i)https?://', a):
                    leaf = Path(a).name
                    # [Correction] 修正引用路径
                    # Add-SessionAsset 会使用 msg_id 作为前缀重命名文件
                    # 因此引用 URI 必须包含该前缀，否则会指向不存在的文件
                    real_leaf = f"{msg_id}_{leaf}"
                    final_refs.append({"type": "file", "uri": real_leaf})
                else:
                    final_refs.append({"type": "url", "uri": a})

    # [Action] 添加消息
    add_chat_message(sess_dir, role, content, extra_tags, final_refs, model, write_daily)

def main():
    """
    Purpose:
        [函数用途] 命令行入口函数。
    
    Args:
        None (Uses argparse).

    Returns:
        None

    Raises:
        None

    Rationale:
        [实现原理] 使用 argparse 子命令模式支持 init, log, add-asset, close 等操作。
        这种设计使得工具易于扩展和集成到自动化脚本中。
    """
    parser = argparse.ArgumentParser(description="Chat Logger Tool")
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # [Command] init - 初始化新会话
    p_init = subparsers.add_parser('init')
    p_init.add_argument('--id', required=True)
    p_init.add_argument('--topic', required=True)
    
    # [Command] log - 记录消息
    p_log = subparsers.add_parser('log')
    p_log.add_argument('--sess-dir', required=True)
    p_log.add_argument('--role', required=True)
    p_log.add_argument('--content', required=True)
    p_log.add_argument('--assets', nargs='*', default=[])
    p_log.add_argument('--tags', nargs='*', default=[])
    p_log.add_argument('--refs', type=json.loads, default=[]) # Expecting JSON string for refs
    p_log.add_argument('--model')
    p_log.add_argument('--no-daily', action='store_true')
    
    # [Command] add-asset - 添加附件
    p_asset = subparsers.add_parser('add-asset')
    p_asset.add_argument('--sess-dir', required=True)
    p_asset.add_argument('--path', required=True)
    p_asset.add_argument('--msg-id')
    p_asset.add_argument('--dest-name')

    # [Command] close - 关闭会话
    p_close = subparsers.add_parser('close')
    p_close.add_argument('--sess-dir', required=True)
    
    args = parser.parse_args()
    
    # [Dispatch] 根据子命令分发到对应的处理函数
    if args.command == 'init':
        path = start_chat_session(args.id, args.topic)
        print(path)
        
    elif args.command == 'log':
        add_message_with_assets(
            args.sess_dir, 
            args.role, 
            args.content, 
            args.assets, 
            args.refs, 
            args.tags, 
            args.model, 
            not args.no_daily
        )
        
    elif args.command == 'add-asset':
        add_session_asset(args.sess_dir, args.path, args.msg_id, args.dest_name)
        
    elif args.command == 'close':
        close_chat_session(args.sess_dir)

if __name__ == '__main__':
    main()
