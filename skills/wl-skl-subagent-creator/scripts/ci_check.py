#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CI Check - 批量扫描 Agent 目录
调用 audit_agent.py 扫描每个 Agent，汇总结果。
审计判断由 LLM 完成，本脚本仅负责调度。
"""

import sys
import json
import subprocess
from pathlib import Path


def scan_and_audit(root_dir):
    """扫描并审计指定目录下的所有 Agent"""
    agents_dir = root_dir / "agents"
    if not agents_dir.exists():
        print(f"⚠️  Agents directory not found: {agents_dir}")
        return 0

    failed_agents = []
    total_agents = 0

    print(f"🔍 Scanning agents in {agents_dir}...")

    for entry in sorted(agents_dir.iterdir()):
        if entry.is_dir() and not entry.name.startswith('.'):
            if list(entry.glob('*.md')):
                total_agents += 1
                print(f"📋 Scanning {entry.name}...")

                script_path = Path(__file__).parent / "audit_agent.py"
                if not script_path.exists():
                    print(f"❌ Error: audit_agent.py not found")
                    failed_agents.append(entry.name)
                    continue

                result = subprocess.run(
                    [sys.executable, str(script_path), str(entry), "--json"],
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace'
                )

                if result.returncode != 0:
                    print(f"❌ FAIL: {entry.name}")
                    failed_agents.append(entry.name)
                else:
                    print(f"✅ PASS: {entry.name}")

    print("-" * 30)
    print(f"📊 Total: {total_agents}, Passed: {total_agents - len(failed_agents)}, Failed: {len(failed_agents)}")

    if failed_agents:
        print(f"⚠️  Failed: {', '.join(failed_agents)}")

    return len(failed_agents)


if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            root = Path(sys.argv[1])
            if not root.exists():
                print(f"❌ Error: Path not found: {root}")
                sys.exit(1)
        else:
            root = Path(__file__).resolve().parent.parent.parent.parent

        failed_count = scan_and_audit(root)

        if failed_count > 0:
            sys.exit(1)
        else:
            sys.exit(0)

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
