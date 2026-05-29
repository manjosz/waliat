#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""创建定时任务"""

import argparse
import subprocess
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def main():
    parser = argparse.ArgumentParser(description='创建定时任务')
    parser.add_argument('--interval', type=int, required=True, 
                        help='执行间隔（毫秒）')
    parser.add_argument('--command', type=str, 
                        help='要执行的命令')
    parser.add_argument('--script', type=str, 
                        help='要执行的Python脚本路径')
    parser.add_argument('--name', type=str, required=True,
                        help='任务名称（必须唯一）')
    
    args = parser.parse_args()
    
    if not args.command and not args.script:
        print("错误: 必须指定 --command 或 --script")
        sys.exit(1)
    
    if args.interval < 10:
        print("错误: 最小间隔为10毫秒")
        sys.exit(1)
    
    def callback():
        if args.command:
            subprocess.run(args.command, shell=True)
        elif args.script:
            script_path = os.path.abspath(args.script)
            if os.path.exists(script_path):
                subprocess.run([sys.executable, script_path])
            else:
                print(f"错误: 脚本文件不存在: {script_path}")
    
    try:
        task_id = timer_manager.create_task(args.name, args.interval, callback)
        print(f"✅ 定时任务创建成功")
        print(f"   任务ID: {task_id}")
        print(f"   任务名称: {args.name}")
        print(f"   执行间隔: {args.interval} 毫秒")
        if args.command:
            print(f"   执行命令: {args.command}")
        elif args.script:
            print(f"   执行脚本: {args.script}")
        sys.exit(0)
    except ValueError as e:
        print(f"❌ 创建失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()