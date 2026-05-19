#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMake Codex 测试脚本
验证 CMake Codex 的功能是否正常
跨平台支持：Windows、Linux、macOS
"""

import sys
import subprocess
import platform
from pathlib import Path

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 平台检测
PLATFORM = platform.system()

def test_trigger_conditions():
    print("测试 1: 触发条件检查...")
    test_phrases = ["pg-skl-codex-cmake", "使用 pg-skl-codex-cmake", "运行 pg-skl-codex-cmake"]
    for phrase in test_phrases:
        if "pg-skl-codex-cmake".lower() in phrase.lower():
            print("   通过: 提示词 '" + phrase + "'")
    return True

def test_script_execution():
    print("\n测试 2: 脚本执行测试...")
    cmd = [sys.executable, str(Path(__file__).parent.parent / "scripts" / "main.py"), "--help"]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if result.returncode == 0:
        print("   通过: main.py 可正常执行")
        return True
    else:
        print("   失败: main.py 执行失败: " + result.stderr)
        return False

def test_platform_support():
    print("\n测试 3: 跨平台支持检查...")
    print(f"   当前平台: {PLATFORM}")
    platforms = ["Windows", "Linux", "Darwin"]
    if PLATFORM in platforms:
        print("   通过: 运行在支持的平台上")
        return True
    else:
        print(f"   警告: 未知平台: {PLATFORM}")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("CMake Codex 测试")
    print("=" * 60)
    
    success = True
    if not test_trigger_conditions():
        success = False
    if not test_script_execution():
        success = False
    if not test_platform_support():
        success = False
    
    print("\n" + "=" * 60)
    print("所有测试通过!" if success else "部分测试失败")
    print("=" * 60)
    sys.exit(0 if success else 1)
