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

def get_chat_root():
    # Assumes script is in tools/ and root is parent of tools/
    return Path(__file__).resolve().parent.parent

def ensure_month_dir(dt):
    root = get_chat_root()
    month = dt.strftime("%Y-%m")
    path = root / month
    path.mkdir(parents=True, exist_ok=True)
    return path

def new_day_json(dt):
    month_dir = ensure_month_dir(dt)
    day = dt.strftime("%Y-%m-%d")
    jl = month_dir / f"daily_{day}.jsonl"
    if not jl.exists():
        jl.touch()
    return jl

def start_chat_session(id, topic, dt=None):
    if dt is None:
        dt = datetime.datetime.now()
    month_dir = ensure_month_dir(dt)
    date_str = dt.strftime('%Y%m%d')
    if str(id).startswith(date_str):
        dir_name = f"{id}-{topic}"
    else:
        dir_name = f"{date_str}-{id}-{topic}"
    sess_dir = month_dir / dir_name
    sess_dir.mkdir(parents=True, exist_ok=True)
    
    index_md = sess_dir / "index.md"
    index_jsonl = sess_dir / "index.jsonl"
    manifest = sess_dir / "manifest.json"
    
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
        
    if not index_jsonl.exists():
        index_jsonl.touch()
        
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
        manifest.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')
        
    return sess_dir

def get_next_message_id(index_jsonl_path):
    if not index_jsonl_path.exists():
        return "m1"
    try:
        lines = index_jsonl_path.read_text(encoding='utf-8').splitlines()
        count = len(lines)
        return f"m{count + 1}"
    except:
        return "m1"

def detect_tags(content):
    tags = []
    if re.search(r'(?i)cmake', content): tags.append("cmake")
    if re.search(r'(?i)msvc', content): tags.append("msvc")
    if re.search(r'(?i)clang', content): tags.append("clang")
    if re.search(r'建议|proposal', content): tags.append("proposal")
    if re.search(r'结论|decision', content): tags.append("decision")
    if re.search(r'TODO|待办', content): tags.append("todo")
    if re.search(r'风险|risk', content): tags.append("risk")
    return tags

def redact(content):
    c = re.sub(r'([A-Za-z0-9_]{20,})', '[REDACTED:SECRET]', content)
    c = re.sub(r'(?i)apikey\s*[:=]\s*\S+', '[REDACTED:APIKEY]', c)
    return c

def get_relative_path(base_dir, target_path):
    try:
        # Handle file:// prefix
        t = str(target_path)
        if t.lower().startswith('file://'):
            t = t[7:]
        
        target = Path(t).resolve()
        base = Path(base_dir).resolve()
        
        try:
            rel = target.relative_to(base)
            return str(rel).replace('\\', '/')
        except ValueError:
            # If not relative, return name only as fallback or keep strict?
            # PS script did Split-Path -Leaf as fallback
            return target.name
    except Exception:
        return Path(target_path).name

def normalize_references(sess_dir, refs):
    # refs is list of dicts
    out = []
    for r in refs:
        u = str(r.get('uri', ''))
        if re.match(r'^(?i)https?://', u):
            out.append(r)
        else:
            if re.match(r'^(?i)file://', u):
                u = re.sub(r'^(?i)file://', '', u)
            
            # Check if absolute path
            p = Path(u)
            if p.is_absolute():
                rel = get_relative_path(sess_dir, u)
                r['uri'] = rel
            out.append(r)
    return out

def acquire_lock(dir_path):
    lock = Path(dir_path) / ".lock"
    wait = 0
    while lock.exists() and wait < 50:
        time.sleep(0.1)
        wait += 1
    lock.touch()
    return lock

def release_lock(lock_path):
    if lock_path.exists():
        lock_path.unlink()

def add_chat_message(sess_dir, role, content, extra_tags=None, references=None, model=None, write_daily=True):
    sess_dir = Path(sess_dir)
    index_md = sess_dir / "index.md"
    index_jsonl = sess_dir / "index.jsonl"
    manifest = sess_dir / "manifest.json"
    
    if not index_jsonl.exists() or not manifest.exists():
        raise Exception("Session not initialized.")
        
    lock = acquire_lock(sess_dir)
    try:
        mf = json.loads(manifest.read_text(encoding='utf-8'))
        msg_id = get_next_message_id(index_jsonl)
        ts = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
        
        tags = detect_tags(content)
        if extra_tags:
            tags.extend(extra_tags)
        tags = list(set(tags))
        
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
        
        with open(index_jsonl, 'a', encoding='utf-8') as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
            
        with open(index_md, 'a', encoding='utf-8') as f:
            f.write(f"## {msg_id}\n{ts} [{role}]\n{safe}\n\n")
            
        if write_daily and mf.get("day_file") and mf["day_file"].get("jsonl"):
            day_jl_path = sess_dir.parent / mf["day_file"]["jsonl"]
            if day_jl_path.exists(): # Should exist but check safety
                with open(day_jl_path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    
    finally:
        release_lock(lock)
        
    return msg_id

def close_chat_session(sess_dir):
    sess_dir = Path(sess_dir)
    manifest = sess_dir / "manifest.json"
    mf = json.loads(manifest.read_text(encoding='utf-8'))
    mf['ended_at'] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
    manifest.write_text(json.dumps(mf, indent=2, ensure_ascii=False), encoding='utf-8')

def add_session_asset(sess_dir, source_path_or_url, message_id=None, dest_name=None):
    sess_dir = Path(sess_dir)
    manifest = sess_dir / "manifest.json"
    if not manifest.exists():
        raise Exception("Session manifest not found.")
        
    mf = json.loads(manifest.read_text(encoding='utf-8'))
    if "assets" not in mf:
        mf["assets"] = []
        
    p = str(source_path_or_url)
    if re.match(r'^(?i)https?://', p):
        mf["assets"].append(p)
    else:
        if re.match(r'^(?i)file://', p):
            raise Exception("Do not register file:// URIs for assets.")
            
        leaf = dest_name if dest_name else Path(p).name
        if message_id:
            leaf = f"{message_id}_{leaf}"
            
        dest = sess_dir / leaf
        if not dest.exists():
            shutil.copy2(p, dest)
            
        mf["assets"].append(leaf)
        
    manifest.write_text(json.dumps(mf, indent=2, ensure_ascii=False), encoding='utf-8')

def add_message_with_assets(sess_dir, role, content, asset_paths_or_urls=None, references=None, extra_tags=None, model=None, write_daily=True, link_assets=True):
    sess_dir = Path(sess_dir)
    index_jsonl = sess_dir / "index.jsonl"
    msg_id = get_next_message_id(index_jsonl)
    
    final_refs = references or []
    
    if asset_paths_or_urls:
        for a in asset_paths_or_urls:
            add_session_asset(sess_dir, a, message_id=msg_id)
            if link_assets:
                if not re.match(r'^(?i)https?://', a):
                    leaf = Path(a).name
                    # Note: Add-SessionAsset might prefix with msg_id, we need to match that logic if we want exact ref
                    # In PS script logic:
                    # $leaf = if ($destName) { $destName } else { Split-Path $p -Leaf }
                    # if ($messageId) { $leaf = "{0}_{1}" -f $messageId, $leaf }
                    # But in Add-MessageWithAssets PS script:
                    # $leaf = Split-Path $a -Leaf
                    # $references += @{ type = "file"; uri = $leaf }
                    # Wait, the PS script Add-MessageWithAssets didn't account for the prefixing in the reference URI!
                    # It added the original leaf name to references, but Add-SessionAsset created a prefixed file.
                    # This might be a bug in the PS script or intended.
                    # If I look closely at PS:
                    # Add-SessionAsset ... -messageId $msgId
                    # Then: $leaf = Split-Path $a -Leaf; $references += ... uri = $leaf
                    # The file on disk will be msgId_leaf. The reference will point to leaf. This is a broken link!
                    # I should fix this in Python version.
                    
                    real_leaf = f"{msg_id}_{leaf}"
                    final_refs.append({"type": "file", "uri": real_leaf})
                else:
                    final_refs.append({"type": "url", "uri": a})

    add_chat_message(sess_dir, role, content, extra_tags, final_refs, model, write_daily)

def main():
    parser = argparse.ArgumentParser(description="Chat Logger Tool")
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # init
    p_init = subparsers.add_parser('init')
    p_init.add_argument('--id', required=True)
    p_init.add_argument('--topic', required=True)
    
    # log
    p_log = subparsers.add_parser('log')
    p_log.add_argument('--sess-dir', required=True)
    p_log.add_argument('--role', required=True)
    p_log.add_argument('--content', required=True)
    p_log.add_argument('--assets', nargs='*', default=[])
    p_log.add_argument('--tags', nargs='*', default=[])
    p_log.add_argument('--refs', type=json.loads, default=[]) # Expecting JSON string for refs
    p_log.add_argument('--model')
    p_log.add_argument('--no-daily', action='store_true')
    
    # add-asset
    p_asset = subparsers.add_parser('add-asset')
    p_asset.add_argument('--sess-dir', required=True)
    p_asset.add_argument('--path', required=True)
    p_asset.add_argument('--msg-id')
    p_asset.add_argument('--dest-name')

    # close
    p_close = subparsers.add_parser('close')
    p_close.add_argument('--sess-dir', required=True)
    
    args = parser.parse_args()
    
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
