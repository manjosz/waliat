#!/usr/bin/env python3
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "setup.py"],
    cwd=r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory\setup",
    input=b"1\n",
    capture_output=False
)
sys.exit(result.returncode)
