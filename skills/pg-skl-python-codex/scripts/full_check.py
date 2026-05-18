#!/usr/bin/env python3
"""
Python 项目完整检查脚本
运行所有代码质量检查工具
"""

import sys
import subprocess
from pathlib import Path
from typing import List, Tuple


class ProjectChecker:
    """项目完整检查器。"""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path
        self.results: List[Tuple[str, bool, str]] = []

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

    def check_ruff(self) -> bool:
        """检查 ruff。"""
        print("运行 ruff 检查...")
        success, output = self.run_command(
            ["ruff", "check", "."],
            "Ruff 代码检查"
        )
        self.results.append(("Ruff 检查", success, output))
        return success

    def check_mypy(self) -> bool:
        """检查 mypy。"""
        print("运行 mypy 类型检查...")
        success, output = self.run_command(
            ["mypy", "."],
            "Mypy 类型检查"
        )
        self.results.append(("Mypy 检查", success, output))
        return success

    def check_pytest(self) -> bool:
        """检查 pytest。"""
        print("运行 pytest 测试...")
        success, output = self.run_command(
            ["pytest", "-v"],
            "Pytest 测试"
        )
        self.results.append(("Pytest 测试", success, output))
        return success

    def check_encoding(self) -> bool:
        """检查文件编码。"""
        print("检查文件编码...")
        errors = []
        for py_file in self.project_path.rglob("*.py"):
            try:
                content = py_file.read_text(encoding="utf-8")
                content.encode("utf-8")
            except UnicodeDecodeError:
                errors.append(f"{py_file}: 文件编码错误")
            except UnicodeEncodeError:
                errors.append(f"{py_file}: 编码转换错误")

        success = len(errors) == 0
        output = "\n".join(errors) if errors else "所有文件编码正确"
        self.results.append(("编码检查", success, output))
        return success

    def check_shebang(self) -> bool:
        """检查 shebang。"""
        print("检查 shebang...")
        errors = []
        for py_file in self.project_path.rglob("*.py"):
            content = py_file.read_text(encoding="utf-8", errors="ignore")
            lines = content.splitlines()
            if lines and lines[0].startswith("#!"):
                if "python" not in lines[0]:
                    errors.append(f"{py_file}: shebang 缺少 python")
            else:
                errors.append(f"{py_file}: 缺少 shebang")

        success = len(errors) == 0
        output = "\n".join(errors) if errors else "所有文件 shebang 正确"
        self.results.append(("Shebang 检查", success, output))
        return success

    def run_all_checks(self) -> bool:
        """运行所有检查。"""
        print(f"检查项目: {self.project_path}")
        print("=" * 60)

        self.check_ruff()
        self.check_mypy()
        self.check_pytest()
        self.check_encoding()
        self.check_shebang()

        return all(result[1] for result in self.results)

    def print_report(self) -> None:
        """打印检查报告。"""
        print("\n" + "=" * 60)
        print("检查报告")
        print("=" * 60)

        passed = 0
        failed = 0

        for name, success, output in self.results:
            status = "✅ 通过" if success else "❌ 失败"
            print(f"\n{status}: {name}")

            if output and not success:
                print("-" * 40)
                for line in output.splitlines()[:20]:
                    print(f"  {line}")
                if len(output.splitlines()) > 20:
                    print(f"  ... (还有 {len(output.splitlines()) - 20} 行)")

            if success:
                passed += 1
            else:
                failed += 1

        print("\n" + "=" * 60)
        print(f"总结: {passed} 通过, {failed} 失败")
        print("=" * 60)


def main() -> int:
    """主函数。"""
    if len(sys.argv) < 2:
        project_path = Path.cwd()
    else:
        project_path = Path(sys.argv[1])

    if not project_path.exists():
        print(f"错误: 目录不存在: {project_path}")
        return 1

    checker = ProjectChecker(project_path)
    all_passed = checker.run_all_checks()
    checker.print_report()

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
