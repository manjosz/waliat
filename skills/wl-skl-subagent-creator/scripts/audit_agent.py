#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Scanner - 纯调度脚本
扫描 Agent 目录结构，输出结构化数据供 LLM 审计判断。
所有审计判断由 LLM 完成，本脚本仅负责目录扫描和文件读取。
"""

import sys
import argparse
import json
from pathlib import Path
from datetime import datetime


def scan_agent(agent_dir):
    """
    扫描 Agent 目录，输出结构化数据

    Args:
        agent_dir (str): Agent 目录路径

    Returns:
        dict: Agent 结构化数据
    """
    agent_path = Path(agent_dir).resolve()
    agent_name = agent_path.name

    data = {
        "agent": agent_name,
        "path": str(agent_path),
        "timestamp": datetime.now().isoformat(),
        "directory_exists": agent_path.exists(),
        "directories": [],
        "files": {},
        "agents_md_content": None,
        "agents_md_frontmatter": None,
        "agents_md_sections": [],
        "agents_md_links": [],
        "agents_md_code_blocks": 0,
        "agents_md_has_memory_reference": False,
    }

    if not agent_path.exists():
        data["error"] = f"Agent directory not found: {agent_path}"
        return data

    # 扫描目录
    for item in sorted(agent_path.iterdir()):
        if item.is_dir() and not item.name.startswith('.'):
            data["directories"].append(item.name)

    # 扫描必需文件
    mandatory_files = ["AGENTS.md", "README.md", "CHANGELOG.md"]
    for mf in mandatory_files:
        mf_path = agent_path / mf
        data["files"][mf] = {
            "exists": mf_path.exists(),
            "size": mf_path.stat().st_size if mf_path.exists() else 0,
        }

    # 读取 AGENTS.md 内容
    agt_file = agent_path / "AGENTS.md"
    main_file = agent_path / f"{agent_name}.md"
    target_file = agt_file if agt_file.exists() else main_file

    if target_file.exists():
        try:
            content = target_file.read_text(encoding='utf-8')
            data["agents_md_content"] = content
            data["agents_md_target_file"] = target_file.name

            # 提取 frontmatter
            if content.startswith("---"):
                end = content.find("\n---\n", 3)
                if end != -1:
                    data["agents_md_frontmatter"] = content[3:end].strip()

            # 提取章节
            import re
            sections = re.findall(r'^##\s+(.+)$', content, re.MULTILINE)
            data["agents_md_sections"] = sections

            # 提取链接
            links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
            data["agents_md_links"] = [
                {"text": t, "url": u} for t, u in links
                if not u.startswith(('http://', 'https://', 'mailto:', '#'))
            ]

            # 统计代码块
            code_blocks = re.findall(r'```(\w+)?\s*\n[\s\S]*?```', content)
            data["agents_md_code_blocks"] = len(code_blocks)

            # 检查记忆管理引用
            data["agents_md_has_memory_reference"] = "wl-skl-memory-management" in content
        except Exception as e:
            data["error"] = f"Failed to read AGENTS.md: {e}"

    # 检查是否有重复主定义文件
    data["has_duplicate_main_file"] = agt_file.exists() and main_file.exists()

    # 检查 memory/ 目录
    memory_dir = agent_path / "memory"
    data["memory_directory"] = {
        "exists": memory_dir.exists(),
        "subdirs": [d.name for d in memory_dir.iterdir() if d.is_dir()] if memory_dir.exists() else [],
    } if memory_dir.exists() else {"exists": False}

    # 检查禁止目录
    forbidden_dirs = ["data"]
    data["forbidden_directories_found"] = [d for d in forbidden_dirs if d in data["directories"]]

    # 检查非标准文件
    non_standard_files = ["README.txt", "HISTORY.md", "CHANGELOG.txt", "VERSION"]
    data["non_standard_files_found"] = [f for f in non_standard_files if (agent_path / f).exists()]

    return data


def main():
    parser = argparse.ArgumentParser(description="扫描 Agent 目录结构，输出结构化数据供 LLM 审计")
    parser.add_argument("agent_path", help="Agent 目录路径")
    parser.add_argument("--json", action="store_true", help="输出 JSON 到 stdout")

    args = parser.parse_args()

    try:
        data = scan_agent(args.agent_path)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(f"Agent: {data['agent']}")
        print(f"Path: {data['path']}")
        print(f"Directories: {', '.join(data['directories']) or 'none'}")
        file_summary = ', '.join(
            f"{k}({'Y' if v['exists'] else 'N'})" for k, v in data['files'].items()
        )
        print(f"Files: {file_summary}")
        if data.get('agents_md_sections'):
            print(f"Sections: {', '.join(data['agents_md_sections'])}")
        print(f"Code blocks: {data['agents_md_code_blocks']}")
        print(f"Memory reference: {'yes' if data['agents_md_has_memory_reference'] else 'no'}")

    sys.exit(0)


if __name__ == "__main__":
    main()
