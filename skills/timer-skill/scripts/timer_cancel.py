#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""取消定时任务"""

import argparse
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def main():
    parser = argparse.ArgumentParser(description='取消定时任务')
    parser.add_argument('--task-id', type=str, 
                        help='任务ID')
    parser.add_argument('--name', type=str, 
                        help='任务名称')
    
    args = parser.parse_args()
    
    if not args.task_id and not args.name:
        print("错误: 必须指定 --task-id 或 --name")
        sys.exit(1)
    
    success = timer_manager.cancel_task(task_id=args.task_id, name=args.name)
    
    if success:
        if args.name:
            print(f"✅ 任务 '{args.name}' 已取消")
        else:
            print(f"✅ 任务 ID '{args.task_id}' 已取消")
        sys.exit(0)
    else:
        if args.name:
            print(f"❌ 未找到任务 '{args.name}'")
        else:
            print(f"❌ 未找到任务 ID '{args.task_id}'")
        sys.exit(1)

if __name__ == '__main__':
    main()