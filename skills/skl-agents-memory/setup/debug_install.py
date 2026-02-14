import subprocess
import sys

result = subprocess.run(
    [sys.executable, "scripts/install_postgres.py", "--non-interactive"],
    cwd=r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory\setup",
    capture_output=True,
    encoding='utf-8',
    errors='replace'
)
print("STDOUT:", result.stdout)
print("STDERR:", result.stderr)
print("Return code:", result.returncode)
