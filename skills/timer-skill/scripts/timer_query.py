#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查询定时任务列表"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def main():
    tasks = timer_manager.get_task_list()
    
    if not tasks:
        print("当前没有定时任务")
        sys.exit(0)
    
    print(f"当前定时任务列表 ({len(tasks)} 个):")
    print("-" * 60)
    print(f"{'任务ID':<10} {'名称':<20} {'间隔(ms)':<10} {'状态'}")
    print("-" * 60)
    
    for task in tasks:
        status = "运行中" if task['running'] else "已停止"
        print(f"{task['task_id']:<10} {task['name']:<20} {task['interval_ms']:<10} {status}")
    
    sys.exit(0)

if __name__ == '__main__':
    main()