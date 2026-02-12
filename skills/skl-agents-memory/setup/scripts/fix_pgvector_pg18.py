#!/usr/bin/env python3
"""
pgvector PostgreSQL 18 兼容性修复脚本

使用方式:
    方式1: 设置环境变量后运行
        export PGVECTOR_DIR="<项目根目录>/tools/pgvector"  # Linux/macOS
        set PGVECTOR_DIR=<项目根目录>\tools\pgvector       # Windows
        python fix_pgvector_pg18.py

    方式2: 通过参数指定
        python fix_pgvector_pg18.py --pgvector-dir "<项目根目录>/tools/pgvector"

触发条件:
    - 编译 pgvector 0.8.0 时遇到 vacuum_delay_point() 函数签名错误
    - 错误信息: error C2198: "void vacuum_delay_point(bool)": 用于调用的参数太少

Python 版本要求: >= 3.14.0
"""

from __future__ import annotations

import sys
import argparse
from pathlib import Path


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


def get_pgvector_dir(pgvector_dir: str | None = None) -> Path:
    """获取 pgvector 源码目录"""
    if pgvector_dir:
        return Path(pgvector_dir)

    # 尝试从环境变量获取
    import os
    pgvector_env = os.environ.get("PGVECTOR_DIR")
    if pgvector_env:
        return Path(pgvector_env)

    # 尝试自动检测（相对于脚本位置）
    script_dir = Path(__file__).parent.parent
    # setup/scripts/ -> setup/ -> skl-agents-memory/ -> skills/ -> wali-lns/
    project_root = script_dir.parent.parent.parent.parent
    pgvector_path = project_root / "tools" / "pgvector"

    if pgvector_path.exists():
        return pgvector_path

    raise RuntimeError(
        "无法自动检测 pgvector 目录。\n"
        "请使用以下方式之一指定:\n"
        "  1. 设置 PGVECTOR_DIR 环境变量\n"
        "  2. 使用 --pgvector-dir 参数\n"
        "  3. 确保 pgvector 源码在 <项目根目录>/tools/pgvector"
    )


def fix_source_file(file_path: Path, macro_def: str) -> bool:
    """修复单个源文件"""
    if not file_path.exists():
        print(f"  警告: 文件不存在: {file_path}")
        return False

    content = file_path.read_text(encoding="utf-8")

    # 检查是否已经修复
    if "vacuum_delay_point_call" in content:
        print(f"  跳过: {file_path.name} (已修复)")
        return True

    # 在第一个 #include 后添加宏定义
    lines = content.split("\n")
    new_lines: list[str] = []
    include_found = False

    for line in lines:
        new_lines.append(line)
        if not include_found and line.strip().startswith("#include"):
            include_found = True
            new_lines.append("")
            new_lines.append(macro_def)

    # 替换函数调用
    new_content = "\n".join(new_lines)
    new_content = new_content.replace("vacuum_delay_point()", "vacuum_delay_point_call()")
    new_content = new_content.replace("vacuum_delay_point(false)", "vacuum_delay_point_call()")

    file_path.write_text(new_content, encoding="utf-8")
    print(f"  ✓ 已修复: {file_path.name}")
    return True


def fix_pgvector_pg18(pgvector_dir: str | None = None) -> bool:
    """修复 pgvector PostgreSQL 18 兼容性"""

    pgvector_path = get_pgvector_dir(pgvector_dir)
    src_dir = pgvector_path / "src"

    print("=" * 50)
    print("pgvector PostgreSQL 18 兼容性修复")
    print("=" * 50)
    print(f"目标目录: {pgvector_path}")
    print()

    if not pgvector_path.exists():
        print(f"❌ 错误: pgvector 目录不存在: {pgvector_path}")
        return False

    if not src_dir.exists():
        print(f"❌ 错误: src 目录不存在: {src_dir}")
        return False

    # 定义宏定义内容
    macro_def = """#if PG_VERSION_NUM >= 180000
#define vacuum_delay_point_call() vacuum_delay_point()
#else
#define vacuum_delay_point_call() vacuum_delay_point(false)
#endif"""

    # 修复文件列表
    files_to_fix = [
        src_dir / "hnswvacuum.c",
        src_dir / "ivfvacuum.c"
    ]

    print("修复文件:")
    fixed_count = 0
    for file_path in files_to_fix:
        if fix_source_file(file_path, macro_def):
            fixed_count += 1

    print()
    print("=" * 50)
    if fixed_count > 0:
        print("✓ 修复完成! 现在可以重新编译 pgvector:")
        print("  nmake /f Makefile.win clean")
        print("  nmake /f Makefile.win")
    else:
        print("⚠ 没有文件需要修复")
    print("=" * 50)

    return True


def main() -> int:
    """主函数"""
    check_python_version()

    parser = argparse.ArgumentParser(
        description="修复 pgvector PostgreSQL 18 兼容性",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python fix_pgvector_pg18.py
  python fix_pgvector_pg18.py --pgvector-dir "C:/projects/wali-lns/tools/pgvector"
        """
    )
    parser.add_argument(
        "--pgvector-dir",
        help="pgvector 源码目录 (默认从 PGVECTOR_DIR 环境变量或自动检测)"
    )

    args = parser.parse_args()

    success = fix_pgvector_pg18(args.pgvector_dir)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
