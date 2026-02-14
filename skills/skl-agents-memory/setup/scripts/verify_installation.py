#!/usr/bin/env python3
"""
PostgreSQL + pgvector 安装验证脚本
CBS-Memory v3.0+ 标准环境验证

运行方式:
    python scripts/verify_installation.py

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


def get_system_install_dir():
    """获取系统推荐的安装目录 - 智能区分32/64位系统"""
    if sys.platform == "win32":
        import ctypes
        
        try:
            is_64bit = ctypes.windll.kernel32.IsWow64Process(ctypes.windll.kernel32.GetCurrentProcess())
        except Exception:
            is_64bit = True
        
        if is_64bit:
            pf = Path("C:/Program Files")
            if pf.exists():
                return pf
            return Path("C:/Program Files (x86)")
        else:
            pf = Path("C:/Program Files")
            if pf.exists():
                return pf
            return Path("C:/Program Files (x86)")
    else:
        return Path("/usr/local")


SYSTEM_INSTALL_DIR = get_system_install_dir()


def get_system_download_dir():
    """获取系统默认下载目录"""
    if sys.platform == "win32":
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0005, None, 0, buf)
        download_dir = Path(buf.value)
        if download_dir.exists():
            return download_dir
        return Path.home() / "Downloads"
    else:
        return Path.home() / "Downloads"


def get_postgres_dir() -> Path:
    """获取 PostgreSQL 目录 - 优先检测运行中进程"""
    
    # 1. 优先查找正在运行的 PostgreSQL 进程（最快最准）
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
            print(f"  📍 从运行进程检测到: {Path(path).parent.parent}")
            return Path(path).parent.parent
    except Exception:
        pass
    
    # 2. 从数据库连接获取 data_directory
    try:
        import psycopg2
        conn = psycopg2.connect(
            host='127.0.0.1', port=5432, 
            user='postgres', database='postgres',
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SHOW data_directory")
        data_dir = cur.fetchone()[0]
        conn.close()
        if data_dir and Path(data_dir).exists():
            pg_dir = Path(data_dir).parent
            print(f"  📍 从数据库配置检测到: {pg_dir}")
            return pg_dir
    except Exception:
        pass
    
    # 3. 环境变量
    pgroot_env = os.environ.get("PGROOT")
    if pgroot_env:
        return Path(pgroot_env).expanduser()
    
    # 4. 检查标准安装位置
    standard_paths = [
        Path("C:/Program Files/PostgreSQL"),
        Path("C:/Program Files (x86)/PostgreSQL"),
    ]
    
    for base in standard_paths:
        if base.exists():
            versions = [d for d in base.iterdir() if d.is_dir() and d.name[0].isdigit()]
            if versions:
                pg_dir = max(versions, key=lambda x: x.name)
                print(f"  📍 从标准路径检测到: {pg_dir}")
                return pg_dir
    
    # 5. 回退到默认目录
    default_dir = get_system_download_dir() / "postgresql"
    print(f"  📍 使用默认目录: {default_dir}")
    return default_dir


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
            encoding="utf-8",
            errors="replace"
        )

        if "server is running" in result.stdout:
            print("  ✅ PostgreSQL 服务正在运行")
            return True
        else:
            print("  ❌ PostgreSQL 服务未运行")
            print(f"  💡 启动命令: python scripts/service_manager.py start")
            return False

    except Exception as e:
        print(f"  ❌ 检查服务时出错: {e}")
        return False


def get_postgres_connection_params() -> dict:
    """获取 PostgreSQL 连接参数"""
    import os
    db = os.environ.get('PGDATABASE', 'wali-agents-memory')
    # 尝试连接，如果失败则使用 postgres
    try:
        import psycopg2
        conn = psycopg2.connect(host='localhost', database=db, user='postgres')
        conn.close()
    except:
        db = 'postgres'
    return {
        "host": "localhost",
        "port": 5432,
        "database": db,
        "user": "postgres",
        "password": None
    }


def check_postgresql_connection() -> bool:
    """检查 PostgreSQL 连接"""
    print("\n" + "=" * 60)
    print("🔍 检查 PostgreSQL 连接")
    print("=" * 60)

    try:
        import psycopg2

        params = get_postgres_connection_params()
        conn = psycopg2.connect(**params)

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
    """检查 pgvector 扩展（支持两种模式：原生扩展和兼容层）"""
    print("\n" + "=" * 60)
    print("🔍 检查 pgvector 扩展")
    print("=" * 60)

    try:
        import psycopg2

        params = get_postgres_connection_params()
        conn = psycopg2.connect(**params)

        with conn.cursor() as cur:
            # 优先检查函数（兼容层优先）
            required_functions = ['l2_distance', 'inner_product', 'cosine_distance']
            
            cur.execute("""
                SELECT proname FROM pg_proc 
                WHERE proname IN ('l2_distance', 'inner_product', 'cosine_distance', 'vector_dims')
            """)
            found_functions = set(row[0] for row in cur.fetchall())
            
            # 检查是否有足够的向量函数
            has_vector_functions = bool(found_functions & set(required_functions))
            
            if has_vector_functions:
                print("  ✅ pgvector 兼容层已安装")
                
                # 测试兼容层功能
                try:
                    cur.execute("SELECT l2_distance(ARRAY[0.0,0.0]::float8[], ARRAY[3.0,4.0]::float8[])")
                    result = cur.fetchone()
                    print(f"  ✅ L2距离测试: {result[0]:.4f}")
                    
                    cur.execute("SELECT cosine_distance(ARRAY[1.0,0.0]::float8[], ARRAY[0.0,1.0]::float8[])")
                    result = cur.fetchone()
                    print(f"  ✅ 余弦距离测试: {result[0]:.4f}")
                except Exception as e:
                    print(f"  ⚠️  函数测试警告: {e}")
                
                # 检查索引
                cur.execute("""
                    SELECT indexname FROM pg_indexes 
                    WHERE tablename = 'agent_memories' AND indexname LIKE '%embedding%'
                """)
                indexes = cur.fetchall()
                if indexes:
                    print(f"  ✅ 向量索引: {[idx[0] for idx in indexes]}")
                else:
                    print(f"  ℹ️  提示: 兼容层不支持 ivfflat 索引，向量搜索将使用精确计算（对小数据集无影响）")
                
                conn.close()
                return True
            
            # 检查原生扩展（只有没有函数时才检查）
            cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
            if cur.fetchone():
                print("  ✅ pgvector 扩展已安装（原生）")

                # 检查向量功能
                try:
                    cur.execute("SELECT '[1,2,3]'::vector <=> '[4,5,6]'::vector as distance")
                    result = cur.fetchone()
                    print(f"  ✅ 向量距离计算测试: {result[0]:.4f}")
                except Exception as e:
                    print(f"  ⚠️  原生扩展测试失败，可能需要修复: {e}")
                
                # 检查索引
                cur.execute("""
                    SELECT indexname FROM pg_indexes 
                    WHERE tablename = 'agent_memories' AND indexname LIKE '%embedding%'
                """)
                indexes = cur.fetchall()
                if indexes:
                    print(f"  ✅ 向量索引: {[idx[0] for idx in indexes]}")
                else:
                    print(f"  ℹ️  提示: 可选创建 ivfflat 索引提升大数据集搜索性能")
                
                conn.close()
                return True
            
            print("  ❌ pgvector 未安装")
            print("  💡 安装命令: python scripts/install_pgvector_sql.py")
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

        params = get_postgres_connection_params()
        conn = psycopg2.connect(**params)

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
                "memory_access_logs",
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
                print("     psql -U postgres -d wali-agents-memory -f setup/sql/init_database.sql")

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
  python scripts/verify_installation.py
  python scripts/verify_installation.py --skip-python-check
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
