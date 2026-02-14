#!/usr/bin/env python3
r"""
pgvector Windows 编译脚本

使用方式:
    方式1: 设置环境变量后运行
        export PGROOT="/path/to/postgresql"  # Linux/macOS
        set PGROOT=C:\path\to\postgresql     # Windows
        python build_pgvector_windows.py

    方式2: 通过参数指定
        python build_pgvector_windows.py --pgroot "C:/Program Files/PostgreSQL/18"

触发条件:
    - 需要编译 pgvector C 扩展（非编译版）
    - 需要 HNSW/IVFFlat 索引支持
    - 已安装 Visual Studio Build Tools 2022

前置要求:
    - Visual Studio Build Tools 2022 (含 MSVC v143, Windows SDK 10.0.22621)
    - PostgreSQL >= 18.0 已安装
    - 网络连接（下载 pgvector 源码）

Python 版本要求: >= 3.14.0
"""

from __future__ import annotations

import sys
import os
import subprocess
import argparse
import tempfile
import zipfile
from pathlib import Path
from urllib.request import urlretrieve, URLError
from urllib.parse import urlparse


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


def get_postgres_dir(pgroot: str | None = None) -> Path:
    """获取 PostgreSQL 目录"""
    if pgroot:
        return Path(pgroot).expanduser()

    # 1. 从环境变量获取
    pgroot_env = os.environ.get("PGROOT")
    if pgroot_env:
        return Path(pgroot_env).expanduser()

    # 2. 查找正在运行的 PostgreSQL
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
            return Path(path).parent.parent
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
                return max(versions, key=lambda x: x.name)
    
    raise RuntimeError(
        "无法自动检测 PostgreSQL 目录。\n"
        "请使用以下方式之一指定:\n"
        "  1. 设置 PGROOT 环境变量\n"
        "  2. 使用 --pgroot 参数\n"
        "  3. 确保 PostgreSQL 已安装并运行"
    )


def find_vs_buildtools() -> Path | None:
    """查找 Visual Studio Build Tools"""
    vs_paths = [
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise"),
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Professional"),
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community"),
        Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"),
    ]

    for vs_path in vs_paths:
        vcvars_path = vs_path / "VC" / "Auxiliary" / "Build" / "vcvarsall.bat"
        if vcvars_path.exists():
            return vcvars_path

    return None


def setup_vs_environment(vcvars_path: Path) -> dict[str, str]:
    """设置 Visual Studio 编译环境"""
    # 调用 vcvarsall.bat 并获取环境变量
    result = subprocess.run(
        ["cmd", "/c", str(vcvars_path), "x64", "&&", "set"],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    env_vars = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            env_vars[key] = value

    return env_vars


def download_with_retry(url: str, dest: Path, max_retries: int = 3) -> bool:
    """带重试机制的下载"""
    urls_to_try = [
        url,
        f"https://ghproxy.com/{url}",
        f"https://mirror.ghproxy.com/{url}"
    ]

    for attempt, try_url in enumerate(urls_to_try):
        try:
            print(f"  尝试下载 ({attempt + 1}/{len(urls_to_try)}): {urlparse(try_url).netloc}")
            urlretrieve(try_url, dest)
            return True
        except URLError as e:
            print(f"    失败: {e}")
            continue

    return False


def download_pgvector(version: str, temp_dir: Path) -> Path:
    """下载 pgvector 源码"""
    zip_url = f"https://github.com/pgvector/pgvector/archive/refs/tags/v{version}.zip"
    zip_path = temp_dir / f"pgvector-{version}.zip"

    if zip_path.exists():
        print(f"  使用已下载的文件: {zip_path}")
    else:
        print(f"  正在下载: {zip_url}")
        if not download_with_retry(zip_url, zip_path):
            raise RuntimeError("下载 pgvector 源码失败")

    # 解压
    extract_dir = temp_dir / f"pgvector-{version}"
    if extract_dir.exists():
        import shutil
        shutil.rmtree(extract_dir)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(temp_dir)

    return extract_dir


def run_nmake(source_dir: Path, pgroot: Path, command: str = "all") -> bool:
    """运行 nmake 命令"""
    env = os.environ.copy()
    env["PGROOT"] = str(pgroot)
    env["PG_CONFIG"] = str(pgroot / "bin" / "pg_config.exe")

    # 查找 nmake
    nmake_paths = [
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Tools\MSVC"),
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Tools\MSVC"),
        Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC"),
        Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC"),
    ]

    nmake_exe = None
    for base_path in nmake_paths:
        if base_path.exists():
            # 查找最新版本的 MSVC
            versions = sorted([d for d in base_path.iterdir() if d.is_dir()], reverse=True)
            if versions:
                nmake_exe = versions[0] / "bin" / "Hostx64" / "x64" / "nmake.exe"
                if nmake_exe.exists():
                    break

    if not nmake_exe or not nmake_exe.exists():
        print("❌ 错误: 找不到 nmake.exe")
        return False

    result = subprocess.run(
        [str(nmake_exe), "/f", "Makefile.win", command],
        cwd=source_dir,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    if result.returncode != 0:
        print(f"❌ {command} 失败:")
        print(result.stderr)
        return False

    return True


def build_pgvector(
    pgroot: str | None = None,
    version: str = "0.8.0",
    skip_pg18_fix: bool = False
) -> bool:
    """编译 pgvector"""

    pgroot_path = get_postgres_dir(pgroot)
    pgconfig_path = pgroot_path / "bin" / "pg_config.exe"

    print("=" * 50)
    print(f"pgvector {version} Windows 编译")
    print("=" * 50)
    print(f"PostgreSQL: {pgroot_path}")
    print()

    # 验证 PostgreSQL
    if not pgroot_path.exists():
        print(f"❌ 错误: PostgreSQL 目录不存在: {pgroot_path}")
        return False

    if not pgconfig_path.exists():
        print(f"❌ 错误: 找不到 pg_config.exe: {pgconfig_path}")
        return False

    # 1. 检查 Visual Studio
    print("[1/6] 检查 Visual Studio Build Tools...")
    vcvars_path = find_vs_buildtools()
    if not vcvars_path:
        print("❌ 错误: 未找到 Visual Studio Build Tools!")
        print("请从以下地址下载安装:")
        print("  https://aka.ms/vs/17/release/vs_buildtools.exe")
        print("安装时需选择:")
        print("  - MSVC v143 - VS 2022 C++ x64/x86 生成工具")
        print("  - Windows 11 SDK (10.0.22621.0)")
        return False
    print(f"  ✓ 找到: {vcvars_path.parent.parent.parent.name}")

    # 2. 设置环境
    print("\n[2/6] 设置编译环境...")
    vs_env = setup_vs_environment(vcvars_path)
    for key, value in vs_env.items():
        os.environ[key] = value
    print("  ✓ 环境设置完成")

    # 3. 下载源码
    print("\n[3/6] 下载 pgvector 源码...")
    temp_dir = Path(tempfile.gettempdir()) / f"pgvector_build_{version}"
    temp_dir.mkdir(parents=True, exist_ok=True)

    try:
        source_dir = download_pgvector(version, temp_dir)
        print(f"  ✓ 源码已解压到: {source_dir}")
    except RuntimeError as e:
        print(f"❌ {e}")
        return False

    # 4. 修复 PostgreSQL 18 兼容性
    if not skip_pg18_fix:
        print("\n[4/6] 应用 PostgreSQL 18 兼容性修复...")
        fix_script = Path(__file__).parent / "fix_pgvector_pg18.py"
        if fix_script.exists():
            result = subprocess.run(
                [sys.executable, str(fix_script), "--pgvector-dir", str(source_dir)],
                capture_output=True,
                text=True,
                encoding="utf-8"
            )
            if result.returncode == 0:
                print("  ✓ 兼容性修复完成")
            else:
                print(f"  ⚠ 修复脚本执行失败，继续尝试编译...")
        else:
            print(f"  ⚠ 未找到修复脚本: {fix_script}")
    else:
        print("\n[4/6] 跳过 PostgreSQL 18 兼容性修复 (--skip-pg18-fix)")

    # 5. 编译
    print("\n[5/6] 编译 pgvector...")
    if not run_nmake(source_dir, pgroot_path, "clean"):
        print("  ⚠ 清理失败，继续尝试编译...")

    if not run_nmake(source_dir, pgroot_path, "all"):
        return False
    print("  ✓ 编译成功")

    # 6. 安装
    print("\n[6/6] 安装 pgvector...")
    if not run_nmake(source_dir, pgroot_path, "install"):
        return False
    print("  ✓ 安装成功")

    # 验证
    print("\n" + "=" * 50)
    print("✓ pgvector 编译安装完成!")
    print("=" * 50)
    print(f"\n安装位置:")
    print(f"  - {pgroot_path / 'lib' / 'vector.dll'}")
    print(f"  - {pgroot_path / 'share' / 'extension' / 'vector.control'}")
    print(f"\n使用方法:")
    print("  1. 重启 PostgreSQL 服务（如果正在运行）")
    print("  2. 在 psql 中运行: CREATE EXTENSION vector;")

    return True


def prompt_postgres_directory():
    """交互式询问用户 PostgreSQL 目录"""
    print("\n" + "=" * 60)
    print("PostgreSQL 目录配置")
    print("=" * 60)
    
    default_dir = get_postgres_dir()
    print(f"\n自动检测到的 PostgreSQL 目录: {default_dir}")
    print("\n选项:")
    print("  1. 使用自动检测的目录")
    print("  2. 输入自定义目录")
    print("  3. 退出")
    
    choice = input("\n请选择 [1-3]: ").strip()
    
    if choice == "1":
        return str(default_dir)
    elif choice == "2":
        custom_dir = input("\n请输入 PostgreSQL 安装目录路径: ").strip()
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
        description="编译安装 pgvector Windows 版本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python build_pgvector_windows.py
  python build_pgvector_windows.py --pgroot "C:/Program Files/PostgreSQL/18"
  python build_pgvector_windows.py --skip-pg18-fix
        """
    )
    parser.add_argument(
        "--pgroot",
        help="PostgreSQL 安装目录 (默认从 PGROOT 环境变量或自动检测)"
    )
    parser.add_argument(
        "--version",
        default="0.8.0",
        help="pgvector 版本 (默认: 0.8.0)"
    )
    parser.add_argument(
        "--skip-pg18-fix",
        action="store_true",
        help="跳过 PostgreSQL 18 兼容性修复"
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="非交互模式，不询问目录"
    )

    args = parser.parse_args()

    pgroot = args.pgroot
    if not pgroot and not args.non_interactive:
        pgroot = prompt_postgres_directory()

    success = build_pgvector(
        pgroot=pgroot,
        version=args.version,
        skip_pg18_fix=args.skip_pg18_fix
    )
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
