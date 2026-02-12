#!/usr/bin/env python3
"""
PostgreSQL + pgvector 安装验证脚本
CBS-Memory v3.0+ 标准环境验证

运行方式:
    python setup/scripts/verify_installation.py

检查项:
    1. Python 版本 (>= 3.14.0)
    2. PostgreSQL 服务状态
    3. 数据库连接
    4. pgvector 扩展
    5. 表结构
    6. Python 依赖

Python 版本要求: >= 3.14.0
"""

from __future__ import annotations

import sys
import os
import subprocess
import argparse
from pathlib import Path


def check_python_version() -> bool:
    """检查 Python 版本是否 >= 3.14.0"""
    print("\n" + "=" * 60)
    print("🔍 检查 Python 版本")
    print("=" * 60)

    if sys.version_info >= (3, 14):
        print(f"  ✅ Python {sys.version.split()[0]} (>= 3.14.0)")
        return True
    else:
        print(f"  ❌ Python {sys.version.split()[0]} (需要 >= 3.14.0)")
        return False


def get_postgres_dir() -> Path:
    """获取 PostgreSQL 目录"""
    # 尝试从环境变量获取
    pgroot_env = os.environ.get("PGROOT")
    if pgroot_env:
        return Path(pgroot_env)

    # 尝试自动检测（相对于脚本位置）
    script_dir = Path(__file__).parent.parent
    # setup/scripts/ -> setup/ -> skl-agents-memory/ -> skills/ -> wali-lns/
    project_root = script_dir.parent.parent.parent.parent
    postgres_path = project_root / "tools" / "postgresql"

    return postgres_path


def check_postgresql_service() -> bool:
    """检查 PostgreSQL 服务状态"""
    print("\n" + "=" * 60)
    print("🔍 检查 PostgreSQL 服务")
    print("=" * 60)

    pgroot = get_postgres_dir()
    pg_ctl = pgroot / "bin" / "pg_ctl.exe"

    if not pg_ctl.exists():
        print(f"  ❌ 找不到 pg_ctl: {pg_ctl}")
        return False

    try:
        result = subprocess.run(
            [str(pg_ctl), "status", "-D", str(pgroot / "data")],
            capture_output=True,
            text=True,
            encoding="utf-8"
        )

        if "server is running" in result.stdout:
            print("  ✅ PostgreSQL 服务正在运行")
            return True
        else:
            print("  ❌ PostgreSQL 服务未运行")
            print(f"  💡 启动命令: python setup/scripts/service_manager.py start")
            return False

    except Exception as e:
        print(f"  ❌ 检查服务时出错: {e}")
        return False


def check_postgresql_connection() -> bool:
    """检查 PostgreSQL 连接"""
    print("\n" + "=" * 60)
    print("🔍 检查 PostgreSQL 连接")
    print("=" * 60)

    try:
        import psycopg2

        pgroot = get_postgres_dir()
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="agent_memory",
            user="lns",
            password="lns123"
        )

        with conn.cursor() as cur:
            cur.execute("SELECT version()")
            version = cur.fetchone()[0]
            print(f"  ✅ PostgreSQL 连接成功")
            print(f"  📋 服务器版本: {version[:50]}...")

        conn.close()
        return True

    except ImportError:
        print("  ❌ psycopg2 未安装")
        print("  💡 安装命令: pip install psycopg2-binary")
        return False

    except Exception as e:
        print(f"  ❌ PostgreSQL 连接错误: {e}")
        return False


def check_pgvector_extension() -> bool:
    """检查 pgvector 扩展"""
    print("\n" + "=" * 60)
    print("🔍 检查 pgvector 扩展")
    print("=" * 60)

    try:
        import psycopg2

        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="agent_memory",
            user="lns",
            password="lns123"
        )

        with conn.cursor() as cur:
            cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
            if cur.fetchone():
                print("  ✅ pgvector 扩展已安装")

                # 检查向量功能
                cur.execute("SELECT '[1,2,3]'::vector <=> '[4,5,6]'::vector as distance")
                result = cur.fetchone()
                print(f"  ✅ 向量距离计算测试: {result[0]:.4f}")

                conn.close()
                return True
            else:
                print("  ❌ pgvector 扩展未安装")
                print("  💡 安装命令: python setup/scripts/install_pgvector_sql.py")
                conn.close()
                return False

    except Exception as e:
        print(f"  ❌ pgvector 检查错误: {e}")
        return False


def check_database_schema() -> bool:
    """检查数据库表结构"""
    print("\n" + "=" * 60)
    print("🔍 检查数据库表结构")
    print("=" * 60)

    try:
        import psycopg2

        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="agent_memory",
            user="lns",
            password="lns123"
        )

        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cur.fetchall()]

            required_tables = [
                "agent_memories",
                "memory_history",
                "memory_sessions",
                "memory_system_config"
            ]

            all_exist = True
            for table in required_tables:
                if table in tables:
                    print(f"  ✅ 表 {table} 存在")
                else:
                    print(f"  ❌ 表 {table} 不存在")
                    all_exist = False

            if not all_exist:
                print("\n  💡 请运行初始化脚本:")
                print("     psql -U lns -d agent_memory -f setup/sql/init_database.sql")

        conn.close()
        return all_exist

    except Exception as e:
        print(f"  ❌ 表结构检查错误: {e}")
        return False


def check_python_dependencies() -> bool:
    """检查 Python 依赖"""
    print("\n" + "=" * 60)
    print("🔍 检查 Python 依赖")
    print("=" * 60)

    checks = [
        ("psycopg2", "PostgreSQL 驱动"),
        ("numpy", "数值计算"),
        ("pgvector", "向量操作"),
    ]

    all_ok = True
    for module, description in checks:
        try:
            __import__(module)
            print(f"  ✅ {module}: {description}")
        except ImportError:
            print(f"  ❌ {module}: 未安装 ({description})")
            print(f"     安装命令: pip install {module}-binary" if module == "psycopg2" else f"     安装命令: pip install {module}")
            all_ok = False

    return all_ok


def verify_all(skip_python_check: bool = False) -> bool:
    """运行所有验证"""
    print("\n" + "=" * 70)
    print("🔍 Agent Memory 环境验证")
    print("=" * 70)

    results = []

    # 1. Python 版本
    if not skip_python_check:
        results.append(("Python 版本", check_python_version()))
    else:
        print("\n  ⏭️  跳过 Python 版本检查")
        results.append(("Python 版本", True))

    # 2. PostgreSQL 服务
    results.append(("PostgreSQL 服务", check_postgresql_service()))

    # 3. 数据库连接
    results.append(("数据库连接", check_postgresql_connection()))

    # 4. pgvector 扩展
    results.append(("pgvector 扩展", check_pgvector_extension()))

    # 5. 表结构
    results.append(("数据库表结构", check_database_schema()))

    # 6. Python 依赖
    results.append(("Python 依赖", check_python_dependencies()))

    # 汇总结果
    print("\n" + "=" * 70)
    print("📊 验证结果汇总")
    print("=" * 70)

    all_passed = True
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 所有检查通过！环境已就绪")
    else:
        print("⚠️  部分检查失败，请根据提示修复")
    print("=" * 70)

    return all_passed


def main() -> int:
    """主函数"""
    parser = argparse.ArgumentParser(
        description="验证 Agent Memory 环境安装",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python setup/scripts/verify_installation.py
  python setup/scripts/verify_installation.py --skip-python-check
        """
    )
    parser.add_argument(
        "--skip-python-check",
        action="store_true",
        help="跳过 Python 版本检查"
    )

    args = parser.parse_args()

    success = verify_all(skip_python_check=args.skip_python_check)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
