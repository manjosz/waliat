#!/usr/bin/env python3
"""
Environment Setup Script for Agent Memory

CBS-Memory v3.0+ 标准环境

Python 版本要求: >= 3.14.0

使用方法:
    python scripts/set_env.py

设置 PostgreSQL 连接的环境变量（仅当前会话生效）。
"""

import os
import sys
import argparse
from pathlib import Path


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()


def setup_environment(pg_password: str = "postgres", pg_port: int = 5432, pg_host: str = "localhost", pg_database: str = "wali-agents-memory"):
    """设置环境变量"""
    env_vars = {
        "AGENT_MEMORY_BACKEND": "postgresql",
        "PG_HOST": pg_host,
        "PG_PORT": str(pg_port),
        "PG_DATABASE": pg_database,
        "PG_USER": "postgres",
        "PG_PASSWORD": pg_password,
    }
    
    print("设置环境变量...")
    for key, value in env_vars.items():
        os.environ[key] = value
        print(f"  {key}={value}")
    
    print("\n环境变量已设置（仅当前会话生效）。")
    print("如需永久生效，请将上述变量添加到系统环境变量中。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="设置 Agent Memory 环境变量")
    parser.add_argument("--password", default="postgres", help="PostgreSQL 密码")
    parser.add_argument("--port", type=int, default=5432, help="PostgreSQL 端口")
    parser.add_argument("--host", default="localhost", help="PostgreSQL 主机")
    parser.add_argument("--database", default="wali-agents-memory", help="数据库名称")
    args = parser.parse_args()
    setup_environment(args.password, args.port, args.host, args.database)
