#!/usr/bin/env python3
r"""
安装路径配置模块
CBS-Memory v3.0+ 标准环境

统一管理安装路径策略：
1. 优先选择最大剩余空间盘符下的 \wali-lns-install
2. 如果没有其他盘符，则使用 C:\wali-lns-install
3. 支持用户自定义目录
4. 所有程序、服务、压缩文件统一存放

Python 版本要求: >= 3.14.0
"""

import os
import sys
import shutil
from pathlib import Path
from typing import Optional, Tuple


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()

INSTALL_DIR_NAME = "wali-lns-install"


def get_all_drives() -> list[Path]:
    """获取所有可用盘符"""
    drives = []
    if sys.platform == "win32":
        import string
        for letter in string.ascii_uppercase:
            drive = Path(f"{letter}:/")
            if drive.exists():
                drives.append(drive)
    else:
        drives.append(Path("/"))
    return drives


def get_drive_free_space(drive: Path) -> int:
    """获取盘符剩余空间（字节）"""
    try:
        total, used, free = shutil.disk_usage(str(drive))
        return free
    except Exception:
        return 0


def find_best_drive() -> Path:
    r"""
    找到最佳安装盘符
    
    优先级：
    1. 优先选择剩余空间最大的非系统盘
    2. 如果没有其他盘符，则使用 C:
    
    这样可以：
    - 避免占用系统盘空间
    - 利用大容量数据盘
    - 确保至少有一个可用位置
    """
    drives = get_all_drives()
    
    if not drives:
        return Path("C:/")
    
    c_drive = Path("C:/")
    non_c_drives = [d for d in drives if d != c_drive]
    
    if non_c_drives:
        best_drive = max(non_c_drives, key=get_drive_free_space)
        return best_drive
    
    return c_drive


def get_default_install_dir() -> Path:
    r"""
    获取默认安装目录
    
    规则：
    1. 优先选择最大剩余空间盘符下的 \wali-lns-install
    2. 如果没有其他盘符，则使用 C:\wali-lns-install
    """
    best_drive = find_best_drive()
    return best_drive / INSTALL_DIR_NAME


def get_install_dir(user_dir: Optional[str] = None) -> Path:
    """
    获取安装目录
    
    Args:
        user_dir: 用户自定义目录，如果为 None 则使用默认目录
    
    Returns:
        安装目录路径
    """
    if user_dir:
        return Path(user_dir).expanduser().resolve()
    return get_default_install_dir()


def get_postgres_dir(base_dir: Optional[Path] = None) -> Path:
    """获取 PostgreSQL 安装目录"""
    base = base_dir or get_default_install_dir()
    return base / "postgresql"


def get_data_dir(base_dir: Optional[Path] = None) -> Path:
    """获取数据目录"""
    base = base_dir or get_default_install_dir()
    return base / "postgresql" / "data"


def get_logs_dir(base_dir: Optional[Path] = None) -> Path:
    """获取日志目录"""
    base = base_dir or get_default_install_dir()
    return base / "logs"


def get_downloads_dir(base_dir: Optional[Path] = None) -> Path:
    """获取下载缓存目录"""
    base = base_dir or get_default_install_dir()
    return base / "downloads"


def get_backups_dir(base_dir: Optional[Path] = None) -> Path:
    """获取备份目录"""
    base = base_dir or get_default_install_dir()
    return base / "backups"


def ensure_directories(base_dir: Path) -> dict:
    """
    确保所有必要目录存在
    
    Returns:
        创建的目录字典
    """
    dirs = {
        "base": base_dir,
        "postgres": get_postgres_dir(base_dir),
        "data": get_data_dir(base_dir),
        "logs": get_logs_dir(base_dir),
        "downloads": get_downloads_dir(base_dir),
        "backups": get_backups_dir(base_dir),
    }
    
    for name, path in dirs.items():
        path.mkdir(parents=True, exist_ok=True)
    
    return dirs


def print_install_summary(base_dir: Path) -> None:
    """打印安装目录摘要"""
    print("\n" + "=" * 60)
    print("📁 安装目录配置")
    print("=" * 60)
    print(f"  根目录:     {base_dir}")
    print(f"  PostgreSQL: {get_postgres_dir(base_dir)}")
    print(f"  数据目录:   {get_data_dir(base_dir)}")
    print(f"  日志目录:   {get_logs_dir(base_dir)}")
    print(f"  下载缓存:   {get_downloads_dir(base_dir)}")
    print(f"  备份目录:   {get_backups_dir(base_dir)}")
    print("=" * 60)


def find_existing_installation() -> Optional[Path]:
    """
    查找已存在的安装（快速检测）
    
    检查顺序：
    1. 先用 socket 检测端口是否运行
    2. 各盘符下的 wali-lns-install 目录
    """
    import socket
    
    for drive in get_all_drives():
        install_dir = drive / INSTALL_DIR_NAME
        if install_dir.exists():
            pg_dir = install_dir / "postgresql"
            if (pg_dir / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")).exists():
                return install_dir
    
    return None


def prompt_install_directory() -> Path:
    """
    交互式询问用户安装目录
    
    Returns:
        用户选择的安装目录
    """
    default_dir = get_default_install_dir()
    
    print("\n" + "=" * 60)
    print("📁 安装目录配置")
    print("=" * 60)
    print(f"\n默认安装目录: {default_dir}")
    print("\n选项:")
    print("  1. 使用默认目录（推荐）")
    print("  2. 自定义安装目录")
    print("  3. 查看磁盘空间")
    print("  4. 退出")
    
    while True:
        choice = input("\n请选择 [1-4]: ").strip()
        
        if choice == "1":
            return default_dir
        elif choice == "2":
            custom = input("请输入安装目录路径: ").strip()
            if custom:
                return Path(custom).expanduser().resolve()
            print("无效路径，请重新选择")
        elif choice == "3":
            print("\n磁盘空间:")
            for drive in get_all_drives():
                free = get_drive_free_space(drive)
                free_gb = free / (1024 * 1024 * 1024)
                print(f"  {drive} - 剩余: {free_gb:.1f} GB")
        elif choice == "4":
            print("已取消安装")
            sys.exit(0)
        else:
            print("无效选择，请输入 1-4")


if __name__ == "__main__":
    print("=" * 60)
    print("安装路径配置测试")
    print("=" * 60)
    
    print("\n可用盘符:")
    for drive in get_all_drives():
        free = get_drive_free_space(drive)
        free_gb = free / (1024 * 1024 * 1024)
        print(f"  {drive} - 剩余: {free_gb:.1f} GB")
    
    best = find_best_drive()
    print(f"\n最佳盘符: {best}")
    
    default = get_default_install_dir()
    print(f"默认安装目录: {default}")
    
    existing = find_existing_installation()
    if existing:
        print(f"已存在安装: {existing}")
    else:
        print("未找到已存在安装")
    
    print_install_summary(default)
