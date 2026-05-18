#!/usr/bin/env python3
"""
Python 代码快速检查脚本
检查单个 Python 文件是否符合 PANGGOU 编码规范
"""

import sys
import re
from pathlib import Path
from typing import List, Tuple


class PythonCodeChecker:
    """Python 代码检查器。"""

    def __init__(self) -> None:
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def check_file(self, file_path: Path) -> bool:
        """检查单个 Python 文件。"""
        if not file_path.exists():
            self.errors.append(f"文件不存在: {file_path}")
            return False

        if file_path.suffix != ".py":
            self.warnings.append(f"非 Python 文件: {file_path}")
            return True

        content = file_path.read_text(encoding="utf-8")
        lines = content.splitlines()

        self._check_shebang(file_path, lines)
        self._check_encoding(file_path, content)
        self._check_type_annotations(file_path, lines)
        self._check_docstrings(file_path, content)

        return len(self.errors) == 0

    def _check_shebang(self, file_path: Path, lines: List[str]) -> None:
        """检查 shebang 行。"""
        if not lines:
            self.errors.append(f"{file_path}: 空文件")
            return

        first_line = lines[0]
        if first_line.startswith("#!"):
            if "python" not in first_line:
                self.errors.append(
                    f"{file_path}:1: 缺少正确的 shebang，应为 #!/usr/bin/env python3"
                )
        else:
            self.errors.append(
                f"{file_path}:1: 缺少 shebang，应为 #!/usr/bin/env python3"
            )

    def _check_encoding(self, file_path: Path, content: str) -> None:
        """检查文件编码。"""
        try:
            content.encode("utf-8")
        except UnicodeEncodeError:
            self.errors.append(f"{file_path}: 文件编码错误，应为 UTF-8 without BOM")

    def _check_type_annotations(self, file_path: Path, lines: List[str]) -> None:
        """检查类型注解。"""
        in_function = False
        function_indent = 0

        for i, line in enumerate(lines, 1):
            stripped = line.lstrip()

            if stripped.startswith("def ") and "(" in stripped:
                in_function = True
                function_indent = len(line) - len(stripped)

                if "->" not in stripped:
                    self.warnings.append(
                        f"{file_path}:{i}: 函数缺少返回类型注解"
                    )

            elif in_function:
                current_indent = len(line) - len(stripped)
                if current_indent <= function_indent and stripped:
                    in_function = False

                if stripped.startswith("return ") and ":" in stripped:
                    if not re.search(r"->\s*\w", stripped.split("return")[0]):
                        pass

    def _check_docstrings(self, file_path: Path, content: str) -> None:
        """检查文档字符串。"""
        module_docstring_pattern = r'^"""[\s\S]*?"""'
        if not re.search(module_docstring_pattern, content, re.MULTILINE):
            self.warnings.append(
                f"{file_path}: 模块缺少文档字符串"
            )

    def print_report(self) -> None:
        """打印检查报告。"""
        if self.errors:
            print("❌ 错误:")
            for error in self.errors:
                print(f"  {error}")

        if self.warnings:
            print("⚠️  警告:")
            for warning in self.warnings:
                print(f"  {warning}")

        if not self.errors and not self.warnings:
            print("✅ 检查通过")


def main() -> int:
    """主函数。"""
    if len(sys.argv) < 2:
        print("用法: python check_python.py <文件路径或目录>")
        return 1

    target = Path(sys.argv[1])
    checker = PythonCodeChecker()

    if target.is_file():
        checker.check_file(target)
    elif target.is_dir():
        for py_file in target.rglob("*.py"):
            checker.check_file(py_file)
    else:
        print(f"错误: {target} 不是有效的文件或目录")
        return 1

    checker.print_report()
    return 0 if not checker.errors else 1


if __name__ == "__main__":
    sys.exit(main())
