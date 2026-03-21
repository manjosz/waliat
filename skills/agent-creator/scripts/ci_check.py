#!/usr/bin/env python3
"""
CI Check - LNS Agent 批量审计
遵循 CBS-Agent.md 规范
"""

import os
import sys
import subprocess
from pathlib import Path

def scan_and_audit(root_dir):
    agents_dir = Path(root_dir) / "agents"
    if not agents_dir.exists():
        print(f"Agents directory not found: {agents_dir}")
        return 0

    failed_agents = []
    total_agents = 0

    print(f"Scanning agents in {agents_dir}...")
    
    for entry in agents_dir.iterdir():
        if entry.is_dir():
            # Check if it looks like an agent (has .md file with same name)
            if (entry / f"{entry.name}.md").exists():
                total_agents += 1
                print(f"Auditing {entry.name}...")
                
                # Run audit_agent.py
                script_path = Path(__file__).parent / "audit_agent.py"
                result = subprocess.run(
                    [sys.executable, str(script_path), str(entry), "--json"],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    print(f"❌ FAIL: {entry.name}")
                    print(result.stderr)
                    failed_agents.append(entry.name)
                else:
                    print(f"✅ PASS: {entry.name}")

    print("-" * 30)
    print(f"Total Agents: {total_agents}")
    print(f"Passed: {total_agents - len(failed_agents)}")
    print(f"Failed: {len(failed_agents)}")
    
    if failed_agents:
        print(f"Failed Agents: {', '.join(failed_agents)}")
        sys.exit(1)
    
    sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
    else:
        # Assume script is in skills/agent-creator/scripts/
        # Root is ../../../
        root = Path(__file__).resolve().parent.parent.parent.parent
    
    scan_and_audit(root)
