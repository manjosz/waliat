#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Config Loader - 从 CBS-Agent.md 动态加载配置
实现 SSOT 原则：CBS-Agent.md 是唯一配置源
"""

import re
import sys
import platform
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
from pathlib import Path
from typing import List, Optional


CBS_AGENT_PATH = Path(__file__).parent.parent.parent.parent / "rules" / "baselines" / "大模型规范" / "CBS-Agent.md"

_config_cache = {}


class ConfigError(Exception):
    pass


def load_cbs_content() -> str:
    if not CBS_AGENT_PATH.exists():
        raise ConfigError(f"CBS-Agent.md not found: {CBS_AGENT_PATH}")
    return CBS_AGENT_PATH.read_text(encoding="utf-8")


def extract_config(config_name: str) -> Optional[str]:
    if config_name in _config_cache:
        return _config_cache[config_name]
    
    content = load_cbs_content()
    pattern = rf"<!-- @CONFIG:{config_name}\s*-->\s*\n(.*?)\n<!-- @END_CONFIG -->"
    match = re.search(pattern, content, re.DOTALL)
    if match:
        result = match.group(1).strip()
        _config_cache[config_name] = result
        return result
    return None


def _parse_list_config(config: Optional[str]) -> List[str]:
    if not config:
        return []
    items = []
    for line in config.split("\n"):
        line = line.strip()
        if line:
            items.append(line)
    return items


def get_mandatory_sections() -> List[str]:
    config = extract_config("MANDATORY_SECTIONS")
    if not config:
        raise ConfigError("MANDATORY_SECTIONS not found in CBS-Agent.md")
    return _parse_list_config(config)


def get_forbidden_dirs() -> List[str]:
    config = extract_config("FORBIDDEN_DIRS")
    if not config:
        raise ConfigError("FORBIDDEN_DIRS not found in CBS-Agent.md")
    return _parse_list_config(config)


def get_optional_directories() -> List[str]:
    config = extract_config("OPTIONAL_DIRECTORIES")
    if not config:
        raise ConfigError("OPTIONAL_DIRECTORIES not found in CBS-Agent.md")
    return _parse_list_config(config)


def get_naming_convention() -> str:
    config = extract_config("NAMING_CONVENTION")
    if not config:
        raise ConfigError("NAMING_CONVENTION not found in CBS-Agent.md")
    lines = config.split("\n")
    return lines[0].strip() if lines else ""


def get_agent_template() -> str:
    config = extract_config("AGENT_TEMPLATE")
    if not config:
        raise ConfigError("AGENT_TEMPLATE not found in CBS-Agent.md")
    
    lines = config.split("\n")
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def validate_cbs_config() -> dict:
    result = {
        "valid": True,
        "missing_configs": [],
        "loaded_configs": []
    }
    
    configs = ["MANDATORY_SECTIONS", "FORBIDDEN_DIRS", "OPTIONAL_DIRECTORIES", "NAMING_CONVENTION", "AGENT_TEMPLATE"]
    
    for config_name in configs:
        value = extract_config(config_name)
        if value:
            result["loaded_configs"].append(config_name)
        else:
            result["missing_configs"].append(config_name)
            result["valid"] = False
    
    return result


def ensure_config_loaded():
    try:
        get_mandatory_sections()
        get_forbidden_dirs()
        get_optional_directories()
        get_naming_convention()
        get_agent_template()
        return True
    except ConfigError as e:
        print(f"❌ 配置错误: {e}", file=sys.stderr)
        return False


if __name__ == "__main__":
    print("=== CBS-Agent.md 配置验证 ===")
    result = validate_cbs_config()
    print(f"状态: {'✅ 通过' if result['valid'] else '❌ 失败'}")
    print(f"已加载: {result['loaded_configs']}")
    if result['missing_configs']:
        print(f"缺失: {result['missing_configs']}")
        sys.exit(1)
    
    print("\n=== 必填章节 ===")
    for s in get_mandatory_sections():
        print(f"  - {s}")
    
    print("\n=== 禁止目录 ===")
    for d in get_forbidden_dirs():
        print(f"  - {d}")
    
    print("\n=== 可选目录 ===")
    for d in get_optional_directories():
        print(f"  - {d}")
    
    print("\n=== Agent 模板 ===")
    print(get_agent_template()[:200] + "...")
