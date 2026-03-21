#!/usr/bin/env python3
"""
Agent Memory 卸载脚本
完全卸载 PostgreSQL + pgvector + Agent Memory
"""

import os
import sys
import argparse
import subprocess
import shutil
from pathlib import Path

FORCE_MODE = False

def confirm(message: str) -> bool:
    """确认提示"""
    if FORCE_MODE:
        return True
    response = input(f"{message} [y/N]: ").strip().lower()
    return response in ('y', 'yes')

def stop_postgres_service():
    """停止 PostgreSQL 服务"""
    print("\n🛑 停止 PostgreSQL 服务...")
    
    # 尝试停止 Windows 服务
    try:
        subprocess.run(["sc", "stop", "postgresql-x64-18"], capture_output=True, timeout=10)
        print("  ✅ 服务已停止")
    except Exception:
        pass
    
    # 尝试通过进程终止
    try:
        subprocess.run(["powershell.exe", "-NoProfile", "-Command", 
                       "Get-Process postgres* | Stop-Process -Force"],
                      capture_output=True)
    except Exception:
        pass

def remove_postgres_directory():
    """删除 PostgreSQL 安装目录"""
    print("\n🗑️  删除 PostgreSQL 安装目录...")
    
    possible_paths = []
    for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
        install_dir = Path(f"{letter}:/wali-lns-install/postgresql")
        if install_dir.exists():
            possible_paths.append(install_dir)
    
    for path in possible_paths:
        if confirm(f"  删除 {path}?"):
            try:
                shutil.rmtree(path)
                print(f"  ✅ 已删除 {path}")
            except Exception as e:
                print(f"  ❌ 删除失败: {e}")
        return
    
    print("  ℹ️  未找到 PostgreSQL 安装目录")

def remove_data_directory():
    """删除数据目录"""
    print("\n🗑️  删除数据目录...")
    
    possible_paths = []
    for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
        data_dir = Path(f"{letter}:/wali-lns-install/postgresql/data")
        if data_dir.exists():
            possible_paths.append(data_dir)
    
    for path in possible_paths:
        if confirm(f"  删除 {path}?"):
            try:
                shutil.rmtree(path)
                print(f"  ✅ 已删除 {path}")
            except Exception as e:
                print(f"  ❌ 删除失败: {e}")
    
    print("  ℹ️  未找到数据目录")

def remove_environment_variables():
    """删除环境变量"""
    print("\n🗑️  清理环境变量...")
    
    env_vars = ["PGROOT", "PGDATA", "PATH"]
    
    for var in env_vars:
        print(f"  ℹ️  请手动删除系统环境变量: {var}")
    
    print("  ℹ️  提示: 在 Windows 上通过 '系统属性' -> '高级' -> '环境变量' 删除")

def remove_postgres_user():
    """删除 PostgreSQL 用户"""
    print("\n🗑️  删除 PostgreSQL 用户...")
    print("  ℹ️  需要手动操作:")
    print("    net user postgres /delete")
    print("  或通过 '计算机管理' -> '本地用户和组' -> '用户' 删除")

def main():
    global FORCE_MODE
    
    parser = argparse.ArgumentParser(description="Agent Memory 卸载脚本")
    parser.add_argument("--all", action="store_true", help="完全卸载 (跳过确认)")
    parser.add_argument("--force", action="store_true", help="强制执行 (跳过所有确认)")
    args = parser.parse_args()
    
    if args.force:
        FORCE_MODE = True
        args.all = True
    
    print("=" * 60)
    print("🔴 Agent Memory 完全卸载")
    print("=" * 60)
    print("\n此脚本将卸载:")
    print("  - PostgreSQL 服务")
    print("  - PostgreSQL 安装目录")
    print("  - PostgreSQL 数据目录")
    print("  - 环境变量 (需手动)")
    print()
    
    if not confirm("确认开始卸载?"):
        print("\n取消卸载")
        return
    
    # 停止服务
    stop_postgres_service()
    
    # 删除目录
    remove_postgres_directory()
    remove_data_directory()
    
    # 提示手动操作
    remove_environment_variables()
    remove_postgres_user()
    
    print("\n" + "=" * 60)
    print("⚠️  卸载完成！")
    print("=" * 60)
    print("\n请手动完成以下操作:")
    print("  1. 删除环境变量 (PGROOT, PGDATA)")
    print("  2. 删除 PostgreSQL 用户 (如果存在)")
    print("  3. 重启计算机")
    print()

if __name__ == "__main__":
    main()
