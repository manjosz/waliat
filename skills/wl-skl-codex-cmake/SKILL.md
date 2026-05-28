---
name: wl-skl-codex-cmake
description: "WHEN 用户说'使用CMake Codex'、'运行CMake Codex'、'wl-skl-codex-cmake' THEN 执行CMake Codex的核心功能"
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  version: "1.0.0"
  hermes:
    tags: [wl-skl-codex-cmake]
    category: utility
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
    related_skills: []
---

# CMake Codex

## When to Use
- 用户说"使用CMake Codex"、"运行CMake Codex"、"wl-skl-codex-cmake"时
- 需要执行CMake Codex相关功能时

## Overview
提供CMake Codex功能，完成指定的操作任务。

## Step-by-Step Instructions
1. 读取输入参数和配置
2. 验证输入数据格式
3. 执行CMake Codex核心逻辑
4. 验证执行结果
5. 返回操作状态和结果

## ⚠️ CRITICAL: Constraints & Boundaries
- 必须遵循输入参数格式要求
- 禁止处理非法或恶意输入
- 单任务执行时间不得超过 60 秒
- 不得访问未授权的系统资源
- **跨平台兼容**：支持 Windows、Linux、macOS

## Verification
- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 跨平台测试通过

## Script Reference

| 脚本名 | 功能 | 示例命令 |
|--------|------|----------|
| `main.py` | 主入口脚本 | `python scripts/main.py --help` |

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [脚本参考](references/script-reference.md)

## Follow-Up
- 根据验证结果确认任务完成
- 如需进一步操作，请提供更多信息
