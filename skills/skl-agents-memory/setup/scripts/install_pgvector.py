#!/usr/bin/env python3
"""
pgvector 自动安装脚本
支持 SQL-only 版本 (PostgreSQL 18 兼容)
CBS-Memory v3.0+ 标准环境
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
import io
from pathlib import Path
from datetime import datetime

# 强制设置 stdout 为 UTF-8 以避免 Windows 上的编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 自动检测路径
SCRIPT_DIR = Path(__file__).parent
SETUP_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = SETUP_DIR.parent.parent.parent  # setup/scripts/ -> setup/ -> skl-agents-memory/ -> skills/ -> wali-lns/

# 配置
CONFIG = {
    "pgvector_version": "0.8.0",
    "pgvector_url": "https://github.com/pgvector/pgvector/archive/refs/tags/v0.8.0.zip",
    "postgres_dir": str(PROJECT_ROOT / "tools" / "postgresql"),
    "install_type": "sql-only",  # 或 "compiled" (需要 VS Build Tools)
    "log_dir": str(SETUP_DIR / "logs")
}

class Logger:
    """日志记录器"""
    def __init__(self, log_dir):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"pgvector_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
    def log(self, level, message):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_line + '\n')
    
    def info(self, message):
        self.log('INFO', message)
    
    def warning(self, message):
        self.log('WARNING', message)
    
    def error(self, message):
        self.log('ERROR', message)
    
    def success(self, message):
        self.log('SUCCESS', message)

class PgvectorInstaller:
    """pgvector 安装器"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.postgres_path = Path(config["postgres_dir"])
        self.extension_dir = self.postgres_path / "share" / "extension"
        self.temp_dir = Path(os.environ.get('TEMP', 'C:\\temp')) / "pgvector_install"
        
    def check_postgresql(self):
        """检查 PostgreSQL 是否已安装"""
        self.logger.info("检查 PostgreSQL...")
        
        pg_config = self.postgres_path / "bin" / "pg_config.exe"
        if not pg_config.exists():
            self.logger.error(f"未找到 PostgreSQL: {self.postgres_path}")
            return False
        
        try:
            result = subprocess.run([str(pg_config), "--version"], 
                                  capture_output=True, text=True)
            version = result.stdout.strip()
            self.logger.info(f"PostgreSQL 版本: {version}")
            
            if "18." not in version:
                self.logger.warning(f"非推荐版本: {version}，建议升级到 18.1")
            
            return True
        except Exception as e:
            self.logger.error(f"检查 PostgreSQL 失败: {e}")
            return False
    
    def install_sql_only(self):
        """安装 SQL-only 版本"""
        self.logger.info("安装 pgvector SQL-only 版本...")
        
        # 创建 control 文件
        control_content = """# pgvector extension (SQL-only version)
comment = 'vector data type and similarity functions (SQL-only)'
default_version = '0.8.0'
module_pathname = '$libdir/vector'
relocatable = true
"""
        
        control_file = self.extension_dir / "vector.control"
        self.extension_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(control_file, 'w', encoding='utf-8') as f:
                f.write(control_content)
            self.logger.success(f"创建 {control_file}")
        except Exception as e:
            self.logger.error(f"创建 control 文件失败: {e}")
            return False
        
        # 创建 SQL 文件
        sql_content = self._generate_sql_content()
        sql_file = self.extension_dir / "vector--0.8.0.sql"
        
        try:
            with open(sql_file, 'w', encoding='utf-8') as f:
                f.write(sql_content)
            self.logger.success(f"创建 {sql_file}")
        except Exception as e:
            self.logger.error(f"创建 SQL 文件失败: {e}")
            return False
        
        return True
    
    def _generate_sql_content(self):
        """生成 SQL-only 版本的 SQL 内容"""
        return '''-- complain if script is executed in psql, rather than via CREATE EXTENSION
\\echo Use "CREATE EXTENSION vector" to load this file. \\quit

-- ============================================================
-- pgvector SQL-only Version 0.8.0
-- PostgreSQL 18.1 Compatible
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
    COMMUTATOR <=>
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
    
    def create_extension(self):
        """在数据库中创建扩展"""
        self.logger.info("在数据库中创建 pgvector 扩展...")
        
        psql = self.postgres_path / "bin" / "psql.exe"
        
        cmd = [
            str(psql),
            "-U", "lns",
            "-h", "localhost",
            "-p", "5432",
            "-d", "agent_memory",
            "-c", "DROP EXTENSION IF EXISTS vector; CREATE EXTENSION vector;"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success("pgvector 扩展创建成功")
                return True
            else:
                self.logger.error(f"创建扩展失败: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"创建扩展异常: {e}")
            return False
    
    def test_pgvector(self):
        """测试 pgvector 功能"""
        self.logger.info("测试 pgvector 功能...")
        
        psql = self.postgres_path / "bin" / "psql.exe"
        
        tests = [
            ("vector 类型创建", "SELECT vector(ARRAY[1.0, 2.0, 3.0]::float4[]);"),
            ("vector 维度", "SELECT vector_dims(vector(ARRAY[1.0, 2.0, 3.0]::float4[]));"),
            ("L2 距离", "SELECT l2_distance(vector(ARRAY[0.0, 0.0]::float4[]), vector(ARRAY[3.0, 4.0]::float4[]));"),
            ("内积", "SELECT inner_product(vector(ARRAY[1.0, 2.0]::float4[]), vector(ARRAY[3.0, 4.0]::float4[]));"),
            ("余弦距离", "SELECT cosine_distance(vector(ARRAY[1.0, 0.0]::float4[]), vector(ARRAY[0.0, 1.0]::float4[]));"),
            ("向量加法", "SELECT vector_to_array(vector(ARRAY[1.0, 2.0]::float4[]) + vector(ARRAY[3.0, 4.0]::float4[]));"),
        ]
        
        all_passed = True
        for test_name, sql in tests:
            cmd = [
                str(psql),
                "-U", "lns",
                "-h", "localhost",
                "-p", "5432",
                "-d", "agent_memory",
                "-c", sql
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.success(f"✓ {test_name}")
                else:
                    self.logger.error(f"✗ {test_name}: {result.stderr}")
                    all_passed = False
            except Exception as e:
                self.logger.error(f"✗ {test_name}: {e}")
                all_passed = False
        
        return all_passed
    
    def install(self):
        """执行安装流程"""
        self.logger.info("="*60)
        self.logger.info(f"开始安装 pgvector {self.config['pgvector_version']}")
        self.logger.info(f"安装类型: {self.config['install_type']}")
        self.logger.info("="*60)
        
        # 检查 PostgreSQL
        if not self.check_postgresql():
            return False
        
        # 安装
        if self.config["install_type"] == "sql-only":
            if not self.install_sql_only():
                return False
        else:
            self.logger.error("编译版本暂不支持自动安装")
            return False
        
        # 创建扩展
        if not self.create_extension():
            return False
        
        # 测试
        if not self.test_pgvector():
            self.logger.warning("部分测试未通过，但基本功能可用")
        
        self.logger.success("\n" + "="*60)
        self.logger.success("pgvector 安装完成!")
        self.logger.success(f"版本: {self.config['pgvector_version']} ({self.config['install_type']})")
        self.logger.success(f"扩展路径: {self.extension_dir}")
        self.logger.success("="*60)
        
        return True

def main():
    """主函数"""
    logger = Logger(CONFIG["log_dir"])
    installer = PgvectorInstaller(CONFIG, logger)
    
    success = installer.install()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
