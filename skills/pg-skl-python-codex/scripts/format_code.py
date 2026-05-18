#!/usr/bin/env python3
"""
Python 代码自动格式化脚本
使用 black 和 isort 格式化代码
"""

import sys
import subprocess
from pathlib import Path
from typing import List, Tuple


class CodeFormatter:
    """代码格式化器。"""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path

    def run_command(
        self, cmd: List[str], description: str
    ) -> Tuple[bool, str]:
        """运行命令并返回结果。"""
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=60,
            )
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            return success, output
        except subprocess.TimeoutExpired:
            return False, "命令执行超时"
        except FileNotFoundError:
            return False, f"命令未找到: {cmd[0]}"
        except Exception as e:
            return False, str(e)

    def format_isort(self) -> bool:
        """运行 isort 格式化导入。"""
        print("运行 isort 格式化导入...")
        success, output = self.run_command(
            ["isort", "."],
            "isort 格式化"
        )
        if success:
            print("  ✅ isort 完成")
        else:
            print(f"  ❌ isort 失败: {output}")
        return success

    def format_black(self) -> bool:
        """运行 black 格式化代码。"""
        print("运行 black 格式化代码...")
        success, output = self.run_command(
            ["black", "."],
            "black 格式化"
        )
        if success:
            print("  ✅ black 完成")
        else:
            print(f"  ❌ black 失败: {output}")
        return success

    def format_all(self) -> bool:
        """格式化所有代码。"""
        print(f"格式化项目: {self.project_path}")
        print("=" * 60)

        isort_ok = self.format_isort()
        black_ok = self.format_black()

        print("\n" + "=" * 60)
        if isort_ok and black_ok:
            print("✅ 所有格式化完成")
            return True
        else:
            print("❌ 部分格式化失败")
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

    formatter = CodeFormatter(project_path)
    success = formatter.format_all()

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
