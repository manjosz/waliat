#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清空所有定时任务"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def main():
    count = timer_manager.clear_all_tasks()
    print(f"✅ 已取消 {count} 个定时任务")
    sys.exit(0)

if __name__ == '__main__':
    main()