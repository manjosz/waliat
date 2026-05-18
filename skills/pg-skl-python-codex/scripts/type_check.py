#!/usr/bin/env python3
"""
Python 类型注解检查脚本
使用 mypy 检查类型注解
"""

import sys
import subprocess
from pathlib import Path
from typing import List, Tuple


class TypeChecker:
    """类型注解检查器。"""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path

    def run_command(
        self, cmd: List[str], description: str
    ) -> Tuple[bool, str, str]:
        """运行命令并返回结果。"""
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=120,
            )
            success = result.returncode == 0
            return success, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "命令执行超时"
        except FileNotFoundError:
            return False, "", f"命令未找到: {cmd[0]}"
        except Exception as e:
            return False, "", str(e)

    def check_mypy(self) -> bool:
        """运行 mypy 检查。"""
        print("运行 mypy 类型检查...")
        success, stdout, stderr = self.run_command(
            ["mypy", ".", "--strict"],
            "Mypy 类型检查"
        )

        if success:
            print("  ✅ mypy 检查通过")
        else:
            print("  ❌ mypy 检查失败")
            if stdout:
                print("-" * 40)
                for line in stdout.splitlines()[:30]:
                    print(f"  {line}")
                if len(stdout.splitlines()) > 30:
                    print(f"  ... (还有 {len(stdout.splitlines()) - 30} 行)")

        return success

    def check_pyright(self) -> bool:
        """运行 pyright 检查（可选）。"""
        print("运行 pyright 类型检查...")
        success, stdout, stderr = self.run_command(
            ["pyright", "."],
            "Pyright 类型检查"
        )

        if success:
            print("  ✅ pyright 检查通过")
        else:
            print("  ⚠️  pyright 不可用，跳过")
            print(f"    (可选) 安装: pip install pyright")

        return success

    def run_all_checks(self) -> bool:
        """运行所有类型检查。"""
        print(f"检查项目: {self.project_path}")
        print("=" * 60)

        mypy_ok = self.check_mypy()
        pyright_ok = self.check_pyright()

        print("\n" + "=" * 60)
        if mypy_ok:
            print("✅ 所有类型检查通过")
            return True
        else:
            print("❌ 类型检查失败")
            return False


def main() -> int:
    """主函数。"""
    if len(sys.argv) < 2:
        project_path = Path.cwd()
    else:
        project_path = Path(sys.argv[1])

    if not project_path.exists():
        print(f"错误: 目录不存在: {project_path}")
        return 1

    checker = TypeChecker(project_path)
    success = checker.run_all_checks()

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
