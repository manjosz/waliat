#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pg-skl-agent-creator 测试脚本
跨平台支持：Windows、Linux、macOS
"""

import unittest
import platform
import sys

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

class TestAgentcreator(unittest.TestCase):
    def test_basic(self):
        self.assertTrue(True)
    
    def test_platform(self):
        """测试平台检测"""
        PLATFORM = platform.system()
        self.assertIn(PLATFORM, ["Windows", "Linux", "Darwin"])

if __name__ == '__main__':
    unittest.main()
