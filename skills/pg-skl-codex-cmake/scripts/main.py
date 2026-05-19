#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMake Codex 主脚本
实现 CMake Codex 的核心功能
跨平台支持：Windows、Linux、macOS
"""

import argparse
import sys
import os
import platform
from pathlib import Path

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

def get_platform_info():
    """获取平台信息"""
    return {
        'platform': PLATFORM,
        'python_version': sys.version,
        'is_windows': IS_WINDOWS,
        'is_linux': IS_LINUX,
        'is_macos': IS_MACOS
    }

def main():
    parser = argparse.ArgumentParser(description=f"CMake Codex 功能")
    parser.add_argument("--version", "-v", action="version", version="1.0.0")
    parser.add_argument("--platform-info", "-p", action="store_true", 
                        help="显示平台信息")
    args = parser.parse_args()
    
    if args.platform_info:
        info = get_platform_info()
        print(f"平台: {info['platform']}")
        print(f"Python 版本: {info['python_version'].split()[0]}")
        print(f"跨平台支持: Windows={info['is_windows']}, Linux={info['is_linux']}, macOS={info['is_macos']}")
    else:
        print(f"Hello from CMake Codex!")
        print(f"当前平台: {PLATFORM}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
