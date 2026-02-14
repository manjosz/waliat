#!/usr/bin/env python3
r"""
pgvector PostgreSQL 18 兼容性修复脚本

使用方式:
    方式1: 设置环境变量后运行
        export PGVECTOR_DIR="/path/to/pgvector"  # Linux/macOS
        set PGVECTOR_DIR=C:\path\to\pgvector     # Windows
        python fix_pgvector_pg18.py

    方式2: 通过参数指定
        python fix_pgvector_pg18.py --pgvector-dir "C:/path/to/pgvector"

触发条件:
    - 编译 pgvector 0.8.0 时遇到 vacuum_delay_point() 函数签名错误
    - 错误信息: error C2198: "void vacuum_delay_point(bool)": 用于调用的参数太少

Python 版本要求: >= 3.14.0
"""

from __future__ import annotations

import sys
import argparse
import os
from pathlib import Path


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


def get_system_download_dir():
    """获取系统默认下载目录"""
    if sys.platform == "win32":
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0000, None, 0, buf)
        return Path(buf.value)
    else:
        return Path.home() / "Downloads"


def get_pgvector_dir(pgvector_dir: str | None = None) -> Path:
    """获取 pgvector 源码目录"""
    if pgvector_dir:
        return Path(pgvector_dir).expanduser()

    # 1. 从环境变量获取
    pgvector_env = os.environ.get("PGVECTOR_DIR")
    if pgvector_env:
        return Path(pgvector_env).expanduser()

    # 2. 查找正在运行的 PostgreSQL 并推断 pgvector 目录
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", 
             "Get-Process postgres* | Select-Object -First 1 -ExpandProperty Path"],
            capture_output=True,
            text=True,
            timeout=10
        )
        path = result.stdout.strip()
        if path and path.endswith("postgres.exe"):
            pg_root = Path(path).parent.parent
            pgvector_path = pg_root / "pgvector"
            if pgvector_path.exists():
                return pgvector_path
    except Exception:
        pass
    
    # 3. 检查标准安装位置
    standard_paths = [
        Path("C:/Program Files/PostgreSQL"),
        Path("C:/Program Files (x86)/PostgreSQL"),
    ]
    
    for base in standard_paths:
        if base.exists():
            versions = [d for d in base.iterdir() if d.is_dir() and d.name[0].isdigit()]
            if versions:
                pg_root = max(versions, key=lambda x: x.name)
                pgvector_path = pg_root / "pgvector"
                if pgvector_path.exists():
                    return pgvector_path
    
    raise RuntimeError(
        "无法自动检测 pgvector 目录。\n"
        "请使用以下方式之一指定:\n"
        "  1. 设置 PGVECTOR_DIR 环境变量\n"
        "  2. 使用 --pgvector-dir 参数\n"
        "  3. 确保 pgvector 已安装"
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


def prompt_pgvector_directory():
    """交互式询问用户 pgvector 源码目录"""
    print("\n" + "=" * 50)
    print("pgvector 源码目录配置")
    print("=" * 50)
    
    default_dir = get_pgvector_dir()
    print(f"\n自动检测到的 pgvector 目录: {default_dir}")
    print("\n选项:")
    print("  1. 使用自动检测的目录")
    print("  2. 输入自定义目录")
    print("  3. 退出")
    
    choice = input("\n请选择 [1-3]: ").strip()
    
    if choice == "1":
        return str(default_dir)
    elif choice == "2":
        custom_dir = input("\n请输入 pgvector 源码目录路径: ").strip()
        if custom_dir:
            return str(Path(custom_dir).expanduser().resolve())
        else:
            print("未输入有效路径，使用自动检测的目录")
            return str(default_dir)
    elif choice == "3":
        print("退出")
        sys.exit(0)
    else:
        print("无效选择，使用自动检测的目录")
        return str(default_dir)


def main() -> int:
    """主函数"""
    check_python_version()

    parser = argparse.ArgumentParser(
        description="修复 pgvector PostgreSQL 18 兼容性",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python fix_pgvector_pg18.py
  python fix_pgvector_pg18.py --pgvector-dir "C:/path/to/pgvector"
        """
    )
    parser.add_argument(
        "--pgvector-dir",
        help="pgvector 源码目录 (默认从 PGVECTOR_DIR 环境变量或自动检测)"
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="非交互模式，不询问目录"
    )

    args = parser.parse_args()

    pgvector_dir = args.pgvector_dir
    if not pgvector_dir and not args.non_interactive:
        pgvector_dir = prompt_pgvector_directory()

    success = fix_pgvector_pg18(pgvector_dir)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
