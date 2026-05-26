#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""经验记录脚本 - 将经验教训记录到长期记忆

跨平台支持: Windows、Linux、macOS
"""

import argparse
import os
import sys
import json
import platform
from datetime import datetime
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def generate_experience_id():
    """生成经验记录ID"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def get_next_sequence_number(base_path):
    """获取下一个经验记录序号"""
    existing_files = list(base_path.glob("*_*.md"))
    max_seq = 0
    for file in existing_files:
        try:
            seq_str = file.stem.split('_')[0]
            max_seq = max(max_seq, int(seq_str))
        except:
            pass
    return max_seq + 1

def create_experience_record(args):
    """创建经验记录"""
    # 确定存储路径
    base_path = Path(args.path) if args.path else Path("memory/long-term/lessons_learned")
    base_path.mkdir(parents=True, exist_ok=True)
    
    # 生成序号和ID
    seq_num = get_next_sequence_number(base_path)
    experience_id = generate_experience_id()
    
    # 创建文件名
    title_slug = args.title.replace(' ', '_').replace('/', '_')[:50]
    filename = f"{seq_num:03d}_{title_slug}.md"
    file_path = base_path / filename
    
    # 构建内容
    content = f"""## {seq_num}. {args.title}

### 1. 发生时间
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

### 2. 任务来源
{args.source}

### 3. 任务描述
{args.description}

### 4. 执行Agent
{args.agent}

### 5. 使用规则
{args.rules}

### 6. 使用Skill
{args.skills}

### 7. 问题分析
{args.analysis}

### 8. 错误定位
{args.error_location if args.error_location else "无"}

### 9. 解决方案
{args.solution}

### 10. 验证结果
{args.verification}

### 11. 是否建议升级
{args.upgrade_needed}

### 12. 经验沉淀
{args.lessons}

### 13. 升级建议
{args.upgrade_suggestion if args.upgrade_suggestion else "无"}
"""
    
    # 写入文件
    file_path.write_text(content, encoding='utf-8')
    
    print(f"[OK] 经验记录创建成功")
    print(f"   文件路径: {file_path}")
    print(f"   记录ID: {experience_id}")
    print(f"   序号: {seq_num:03d}")
    
    return 0

def list_experience_records(args):
    """列出所有经验记录"""
    base_path = Path(args.path) if args.path else Path("memory/long-term/lessons_learned")
    
    if not base_path.exists():
        print("当前没有经验记录")
        return 0
    
    records = sorted(base_path.glob("*_*.md"))
    if not records:
        print("当前没有经验记录")
        return 0
    
    print(f"经验记录列表 ({len(records)} 条):")
    print("-" * 80)
    print(f"{'序号':<6} {'标题':<40} {'修改时间':<20}")
    print("-" * 80)
    
    for record in records:
        seq_num = record.stem.split('_')[0]
        title = '_'.join(record.stem.split('_')[1:]).replace('_', ' ')
        mtime = record.stat().st_mtime
        mtime_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        print(f"{seq_num:<6} {title[:40]:<40} {mtime_str:<20}")
    
    return 0

def main():
    parser = argparse.ArgumentParser(description='经验记录管理')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 创建记录
    create_parser = subparsers.add_parser('create', help='创建经验记录')
    create_parser.add_argument('--title', required=True, help='经验标题')
    create_parser.add_argument('--source', default='用户', help='任务来源')
    create_parser.add_argument('--description', default='', help='任务描述')
    create_parser.add_argument('--agent', default='project-Agent', help='执行Agent')
    create_parser.add_argument('--rules', default='LNS 标准规范', help='使用规则')
    create_parser.add_argument('--skills', default='wl-skl-memory-management', help='使用Skill')
    create_parser.add_argument('--analysis', default='', help='问题分析')
    create_parser.add_argument('--error-location', default='', help='错误定位')
    create_parser.add_argument('--solution', default='', help='解决方案')
    create_parser.add_argument('--verification', default='', help='验证结果')
    create_parser.add_argument('--upgrade-needed', default='否', help='是否建议升级')
    create_parser.add_argument('--lessons', default='', help='经验沉淀')
    create_parser.add_argument('--upgrade-suggestion', default='', help='升级建议')
    create_parser.add_argument('--path', help='存储路径')
    
    # 列出记录
    list_parser = subparsers.add_parser('list', help='列出经验记录')
    list_parser.add_argument('--path', help='存储路径')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'create':
        return create_experience_record(args)
    elif args.command == 'list':
        return list_experience_records(args)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())