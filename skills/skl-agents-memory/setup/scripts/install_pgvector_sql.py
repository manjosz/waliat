#!/usr/bin/env python3
"""
pgvector SQL-only 版本自动安装脚本

CBS-Memory v3.0+ 标准环境

Python 版本要求: >= 3.14.0

使用方式:
    方式1: 自动检测 PostgreSQL 目录
        python install_pgvector_sql.py

    方式2: 通过参数指定
        python install_pgvector_sql.py --pgroot "C:/Program Files/PostgreSQL/18"

触发条件:
    - 选择使用 SQL-only 版本的 pgvector（非编译版）
    - 不需要 HNSW/IVFFlat 索引支持
    - 希望快速部署，无需编译环境

特点:
    - 无需 Visual Studio Build Tools
    - 安装时间 < 1分钟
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


def get_system_download_dir():
    """获取系统默认下载目录"""
    if sys.platform == "win32":
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0000, None, 0, buf)
        return Path(buf.value)
    else:
        return Path.home() / "Downloads"


# pgvector 0.8.0 SQL-only 完整定义
SQL_CONTENT = '''-- complain if script is executed in psql, rather than via CREATE EXTENSION
\\echo Use "CREATE EXTENSION vector" to load this file. \\quit

-- ============================================================
-- pgvector SQL-only Version 0.8.0
-- PostgreSQL >= 18.0 Compatible
-- CBS-Memory v3.0+ Standard
-- ============================================================

-- Create composite type for vector
CREATE TYPE vector AS (data float4[]);

-- ============================================================
-- Vector Constructor Functions
-- ============================================================

CREATE OR REPLACE FUNCTION vector(float4[])
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_to_array(vector)
RETURNS float4[]
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT $1.data;
$$;

-- ============================================================
-- Vector Properties
-- ============================================================

CREATE OR REPLACE FUNCTION vector_dims(vector)
RETURNS int
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT array_length($1.data, 1);
$$;

CREATE OR REPLACE FUNCTION vector_norm(vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sqrt(sum((x)^2))::float8 FROM unnest($1.data) AS x;
$$;

-- ============================================================
-- Vector Arithmetic Operators
-- ============================================================

CREATE OR REPLACE FUNCTION vector_add(vector, vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data + $2.data)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_subtract(vector, vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data - $2.data)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_multiply(vector, float4)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data * $2)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_divide(vector, float4)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data / $2)::vector;
$$;

-- Create operators
CREATE OPERATOR + (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_add,
    COMMUTATOR = +
);

CREATE OPERATOR - (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_subtract
);

CREATE OPERATOR * (
    LEFTARG = vector,
    RIGHTARG = float4,
    PROCEDURE = vector_multiply,
    COMMUTATOR = *
);

CREATE OPERATOR / (
    LEFTARG = vector,
    RIGHTARG = float4,
    PROCEDURE = vector_divide
);

-- ============================================================
-- Distance Functions
-- ============================================================

-- L2 Distance (Euclidean)
CREATE OR REPLACE FUNCTION l2_distance(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sqrt(sum(power(a.val - b.val, 2)))::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Inner Product
CREATE OR REPLACE FUNCTION inner_product(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sum(a.val * b.val)::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Cosine Distance
CREATE OR REPLACE FUNCTION cosine_distance(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT
        CASE
            WHEN sqrt(sum(power(a.val, 2))) * sqrt(sum(power(b.val, 2))) = 0
            THEN 1
            ELSE 1 - sum(a.val * b.val) / (sqrt(sum(power(a.val, 2))) * sqrt(sum(power(b.val, 2))))
        END::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Negative Inner Product (for <-> operator)
CREATE OR REPLACE FUNCTION vector_negative_inner_product(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT -inner_product($1, $2);
$$;

-- Create distance operators
CREATE OPERATOR <-> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = l2_distance,
    COMMUTATOR = <->
);

CREATE OPERATOR <#> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_negative_inner_product,
    COMMUTATOR = <#>
);

CREATE OPERATOR <=> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = cosine_distance,
    COMMUTATOR = <=>
);

-- ============================================================
-- Casts
-- ============================================================

CREATE CAST (float4[] AS vector) WITH FUNCTION vector(float4[]);
CREATE CAST (vector AS float4[]) WITH FUNCTION vector_to_array(vector);

-- ============================================================
-- Utility Functions
-- ============================================================

-- Normalize vector
CREATE OR REPLACE FUNCTION vector_normalize(vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT
        CASE
            WHEN vector_norm($1) = 0 THEN $1
            ELSE vector_divide($1, vector_norm($1)::float4)
        END;
$$;

-- Create random vector (for testing)
CREATE OR REPLACE FUNCTION random_vector(dims integer)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT (
        SELECT ROW(array_agg(random()::float4))::vector
        FROM generate_series(1, dims)
    );
$$;

-- ============================================================
-- Comments
-- ============================================================

COMMENT ON TYPE vector IS 'Vector data type for similarity search';
COMMENT ON FUNCTION l2_distance(vector, vector) IS 'Euclidean distance between two vectors';
COMMENT ON FUNCTION inner_product(vector, vector) IS 'Inner product of two vectors';
COMMENT ON FUNCTION cosine_distance(vector, vector) IS 'Cosine distance between two vectors';
'''

CONTROL_CONTENT = '''# pgvector extension (SQL-only version)
comment = 'vector data type and similarity functions (SQL-only)'
default_version = '0.8.0'
module_pathname = '$libdir/vector'
relocatable = true
'''


def get_postgres_dir(pgroot: str = None) -> Path:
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


def install_pgvector_sql_only(pgroot: str = None) -> bool:
    """安装 pgvector SQL-only 版本"""

    postgres_dir = get_postgres_dir(pgroot)
    extension_dir = postgres_dir / "share" / "extension"

    print("=" * 50)
    print("pgvector SQL-only 版本安装")
    print("=" * 50)
    print(f"PostgreSQL 目录: {postgres_dir}")
    print(f"扩展目录: {extension_dir}")
    print()

    # 验证目录存在
    if not postgres_dir.exists():
        print(f"❌ 错误: PostgreSQL 目录不存在: {postgres_dir}")
        return False

    # 确保扩展目录存在
    extension_dir.mkdir(parents=True, exist_ok=True)

    # 创建 control 文件
    control_file = extension_dir / "vector.control"
    try:
        with open(control_file, 'w', encoding='utf-8') as f:
            f.write(CONTROL_CONTENT)
        print(f"✓ 创建: {control_file}")
    except Exception as e:
        print(f"❌ 创建 control 文件失败: {e}")
        return False

    # 创建 SQL 文件
    sql_file = extension_dir / "vector--0.8.0.sql"
    try:
        with open(sql_file, 'w', encoding='utf-8') as f:
            f.write(SQL_CONTENT)
        print(f"✓ 创建: {sql_file}")
    except Exception as e:
        print(f"❌ 创建 SQL 文件失败: {e}")
        return False

    print()
    print("=" * 50)
    print("✓ pgvector SQL-only 版本安装完成!")
    print("=" * 50)
    print()
    print("使用方法:")
    print("  1. 启动 PostgreSQL 服务")
    print("  2. 连接到数据库: psql -U postgres -d wali-agents-memory")
    print("  3. 创建扩展: CREATE EXTENSION vector;")
    print()

    return True


def prompt_postgres_directory():
    """交互式询问用户 PostgreSQL 目录"""
    print("\n" + "=" * 50)
    print("PostgreSQL 目录配置")
    print("=" * 50)
    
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


def main():
    parser = argparse.ArgumentParser(
        description="安装 pgvector SQL-only 版本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python install_pgvector_sql.py
  python install_pgvector_sql.py --pgroot "C:/Program Files/PostgreSQL/18"
        """
    )
    parser.add_argument(
        "--pgroot",
        help="PostgreSQL 安装目录 (默认从 PGROOT 环境变量或自动检测)"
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

    success = install_pgvector_sql_only(pgroot)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
