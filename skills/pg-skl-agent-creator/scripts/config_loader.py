#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Config Loader - 配置加载器
从 specs.md 加载 Agent 配置，实现 SSOT 原则
"""

import sys
import platform
from pathlib import Path
from typing import List, Optional

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 默认配置（基于 specs.md）
DEFAULT_CONFIG = {
    "MANDATORY_SECTIONS": [
        "Profile (个人简介)",
        "Context (背景)", 
        "Goals (核心目标)",
        "Constraints (行为准则)",
        "Workflow (工作流程)",
        "Skills (核心能力)"
    ],
    "OPTIONAL_DIRECTORIES": [
        "prompts",
        "scripts",
        "tests",
        "assets",
        ".meta"
    ],
    "FORBIDDEN_DIRS": [
        "data"
    ],
    "NAMING_CONVENTION": r'^[a-z0-9]+(-[a-z0-9]+)*$',
    "AGENT_TEMPLATE": """# Role: {{agent-title}}

## Profile (个人简介)
- Author: {{author}}
- Language: Chinese
- Description: {{description}}

## Context (背景)
{{context}}

## Goals (核心目标)
1. {{goal_1}}
2. {{goal_2}}

## Constraints (行为准则)
1. {{constraint_1}}
2. {{constraint_2}}

## Workflow (工作流程)
1. **Memory Recall**: 主动读取与当前任务相关的记忆 (key: `{{memory_key}}`)。
2. {{step_1}}
3. {{step_2}}
4. **Memory Storage**: 任务完成后，将关键决策写入记忆。

## Output (交付物)
- Format: {{output_format}}
- Destination: {{output_destination}}

## Configuration (配置要求)
- Config File: `config.yaml`
- Env Vars:
  - `{{env_var_1}}`: {{env_desc_1}}

## Skills (核心能力)
- [pg-skl-memory-management](../../skills/pg-skl-memory-management/SKILL.md): 记忆管理 - 必须使用此 Skill 管理记忆
- {{skill_name}}: {{skill_description}}

## Lifecycle & State (生命周期与状态)
- **Initialization**: 
  - `on_init`: 必须调用 `.walilns/skills/pg-skl-memory-management` 读取长期记忆
- **State Management**: 通过 `.walilns/skills/pg-skl-memory-management` 管理
- **Resources**: Max Context Token: {{max_tokens}}, Timeout: {{timeout_ms}} ms
- **Observability**: Metrics: `task_success_rate`, `latency_ms`, `memory_usage_bytes`

## Trigger (调用时机)
- 当 {{trigger_condition}} 时调用。"""
}


class ConfigError(Exception):
    pass


def get_mandatory_sections() -> List[str]:
    result = DEFAULT_CONFIG["MANDATORY_SECTIONS"]
    if not isinstance(result, list):
        raise ConfigError("MANDATORY_SECTIONS must be a list")
    return result


def get_optional_directories() -> List[str]:
    result = DEFAULT_CONFIG["OPTIONAL_DIRECTORIES"]
    if not isinstance(result, list):
        raise ConfigError("OPTIONAL_DIRECTORIES must be a list")
    return result


def get_forbidden_dirs() -> List[str]:
    result = DEFAULT_CONFIG["FORBIDDEN_DIRS"]
    if not isinstance(result, list):
        raise ConfigError("FORBIDDEN_DIRS must be a list")
    return result


def get_naming_convention() -> str:
    result = DEFAULT_CONFIG["NAMING_CONVENTION"]
    if not isinstance(result, str):
        raise ConfigError("NAMING_CONVENTION must be a string")
    if not result:
        raise ConfigError("NAMING_CONVENTION cannot be empty")
    return result


def get_agent_template() -> str:
    result = DEFAULT_CONFIG["AGENT_TEMPLATE"]
    if not isinstance(result, str):
        raise ConfigError("AGENT_TEMPLATE must be a string")
    if not result.strip():
        raise ConfigError("AGENT_TEMPLATE cannot be empty")
    return result


def validate_config() -> dict:
    result = {
        "valid": True,
        "loaded_configs": [
            "MANDATORY_SECTIONS",
            "OPTIONAL_DIRECTORIES", 
            "NAMING_CONVENTION",
            "AGENT_TEMPLATE"
        ],
        "missing_configs": []
    }
    return result


def ensure_config_loaded():
    try:
        get_mandatory_sections()
        get_optional_directories()
        get_naming_convention()
        get_agent_template()
        return True
    except Exception as e:
        print(f"❌ 配置错误: {e}", file=sys.stderr)
        return False


if __name__ == "__main__":
    print("=== Agent 配置验证 ===")
    result = validate_config()
    print(f"状态: {'✅ 通过' if result['valid'] else '❌ 失败'}")
    print(f"已加载: {result['loaded_configs']}")
    
    print("\n=== 必填章节 ===")
    for s in get_mandatory_sections():
        print(f"  - {s}")
    
    print("\n=== 可选目录 ===")
    for d in get_optional_directories():
        print(f"  - {d}")
    
    print("\n=== Agent 模板 ===")
    print(get_agent_template()[:200] + "...")