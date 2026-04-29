#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CI Check - LNS Agent 批量审计

遵循 CBS-Agent.md 规范，支持跨平台（Windows、Linux、macOS）批量审计 Agent。

主要功能：
- 扫描 agents 目录下所有 Agent
- 批量执行审计检查
- 输出汇总报告
- 返回适当的退出码供 CI/CD 使用
"""

import os
import sys
import platform
import subprocess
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


def scan_and_audit(root_dir):
    """
    扫描并审计指定目录下的所有 Agent
    
    Args:
        root_dir (Path): 项目根目录路径
        
    Returns:
        int: 失败的 Agent 数量
    """
    try:
        agents_dir = root_dir / "agents"
        if not agents_dir.exists():
            print(f"⚠️  Agents directory not found: {agents_dir}")
            return 0

        failed_agents = []
        total_agents = 0

        print(f"🔍 Scanning agents in {agents_dir}...")
        
        for entry in agents_dir.iterdir():
            try:
                if entry.is_dir():
                    if (entry / f"{entry.name}.md").exists():
                        total_agents += 1
                        print(f"📋 Auditing {entry.name}...")
                        
                        script_path = Path(__file__).parent / "audit_agent.py"
                        if not script_path.exists():
                            print(f"❌ Error: audit_agent.py not found at {script_path}")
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
                            if result.stderr:
                                print(f"   Error: {result.stderr.strip()[:200]}")
                            failed_agents.append(entry.name)
                        else:
                            print(f"✅ PASS: {entry.name}")
                            
            except Exception as e:
                print(f"❌ Error auditing {entry.name}: {str(e)}")
                failed_agents.append(entry.name)

        print("-" * 30)
        print(f"📊 Total Agents: {total_agents}")
        print(f"✅ Passed: {total_agents - len(failed_agents)}")
        print(f"❌ Failed: {len(failed_agents)}")
        
        if failed_agents:
            print(f"\n⚠️  Failed Agents: {', '.join(failed_agents)}")
            
        return len(failed_agents)
        
    except Exception as e:
        print(f"❌ Fatal error during CI check: {str(e)}")
        return -1


if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            root = Path(sys.argv[1])
            if not root.exists():
                print(f"❌ Error: Path does not exist: {root}")
                sys.exit(1)
        else:
            root = Path(__file__).resolve().parent.parent.parent.parent
        
        print("🚀 Starting CI/CD Agent Audit Check...")
        print(f"📁 Root directory: {root}")
        print()
        
        failed_count = scan_and_audit(root)
        
        if failed_count < 0:
            sys.exit(1)
        elif failed_count > 0:
            print(f"\n❌ CI check failed: {failed_count} agent(s) did not pass audit")
            sys.exit(1)
        else:
            print("\n✅ All agents passed audit!")
            sys.exit(0)
            
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        sys.exit(1)
