#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定时器守护进程 - 保持定时任务持续运行"""

import argparse
import subprocess
import threading
import time
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def run_daemon(tasks):
    """运行守护进程"""
    print("🚀 定时器守护进程已启动")
    print(f"📋 已加载 {len(tasks)} 个定时任务")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⏹️  正在停止定时器守护进程...")
        timer_manager.clear_all_tasks()
        print("✅ 所有定时任务已停止")

def main():
    parser = argparse.ArgumentParser(description='定时器守护进程')
    parser.add_argument('--add', action='append', nargs=3, 
                        metavar=('NAME', 'INTERVAL', 'COMMAND'),
                        help='添加定时任务: name interval_ms command')
    
    args = parser.parse_args()
    
    if not args.add:
        print("错误: 至少需要添加一个定时任务")
        parser.print_help()
        sys.exit(1)
    
    # 添加所有任务
    for task_spec in args.add:
        name, interval_ms, command = task_spec
        try:
            interval_ms = int(interval_ms)
            def create_callback(cmd):
                def callback():
                    subprocess.run(cmd, shell=True)
                return callback
            
            task_id = timer_manager.create_task(name, interval_ms, create_callback(command))
            print(f"✅ 添加任务: {name} (ID: {task_id}, 间隔: {interval_ms}ms)")
        except ValueError as e:
            print(f"❌ 添加任务失败 '{name}': {e}")
    
    # 启动守护进程
    run_daemon(args.add)

if __name__ == '__main__':
    main()